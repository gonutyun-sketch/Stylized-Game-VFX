# SPDX-License-Identifier: GPL-3.0-or-later
# Lightning Strike - procedural sound design, synced to the Blender scene.
# Every sound is synthesised here from noise and impulses (no samples, no recordings).
#   Thunder: line-source N-wave model (Ribner & Roy) over the real bolt path of each strike.
#   Electricity: stochastic spark clicks, doublets, buzz and sizzle driven by the effect envelopes.
# Needs Python 3 with NumPy and SciPy. Data from sound_extract.py.
# Usage: python sound_synth.py <sync.json> <chan.json> <fx.py> <out.wav> [showcase | oneshot7 | oneshot8]
import ast, json, sys, wave
import numpy as np
import scipy.signal as ss

SR = 48000
DUR = 6.0
N = int(SR * DUR)
LOOP = 3.0
T0_VIDEO = 0.2          # video time of effect t=0 in the first loop (frame 13)
C_AIR = 343.0

sync = json.load(open(sys.argv[1]))
chan = json.load(open(sys.argv[2]))
src = open(sys.argv[3], encoding='utf-8').read()
ENV = next(ast.literal_eval(n.value) for n in ast.parse(src).body
           if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'ENV')
OUT = sys.argv[4] if len(sys.argv) > 4 else 'x.wav'

CAM = np.array(sync['cam'])
CAM_POS = CAM[:3, 3]
CAM_RIGHT = CAM[:3, 0] / np.linalg.norm(CAM[:3, 0])
GROUND_POS = [np.array(p) for p in sync['frames'][54]['L_pos'].values()]


# ---------------------------------------------------------------- helpers
def smoothstep(a, b, x):
    k = np.clip((x - a) / (b - a), 0.0, 1.0)
    return k * k * (3 - 2 * k)


def env(name, t):
    ns = dict(t=t, smoothstep=smoothstep, exp=np.exp, max=np.maximum,
              clamp=lambda x, a, b: np.clip(x, a, b), pow=np.power)
    return np.asarray(eval(ENV[name], {'__builtins__': {}}, ns), float) * np.ones_like(t)


def sos(kind, f, order=2):
    return ss.butter(order, f, btype=kind, fs=SR, output='sos')


def filt(x, kind, f, order=2):
    return ss.sosfilt(sos(kind, f, order), x)


def pan_gains(p):
    a = (np.clip(p, -1, 1) + 1) * np.pi / 4
    return np.cos(a), np.sin(a)


def pan_of(pos, spread=1.6):
    d = np.asarray(pos) - CAM_POS
    return float(np.clip(np.dot(d, CAM_RIGHT) / np.linalg.norm(d) * spread, -1, 1))


def add(buf, sig, i0, p=0.0, gain=1.0):
    """Add a mono signal to the stereo buffer at sample i0 with equal-power pan p."""
    if i0 >= buf.shape[1] or i0 + len(sig) <= 0:
        return
    s0 = max(0, -i0); i0 = max(0, i0)
    seg = sig[s0:s0 + buf.shape[1] - i0]
    gl, gr = pan_gains(p)
    buf[0, i0:i0 + len(seg)] += seg * gl * gain
    buf[1, i0:i0 + len(seg)] += seg * gr * gain


def add2(buf, sig, i0):
    """Add a stereo signal to the stereo buffer at sample i0."""
    n = min(sig.shape[1], buf.shape[1] - i0)
    if n > 0:
        buf[:, i0:i0 + n] += sig[:, :n]


def poisson_times(rate, rng):
    """Event times (s) of an inhomogeneous Poisson process with per-sample rate (1/s)."""
    lam = np.cumsum(rate) / SR
    k = rng.exponential(1.0, int(lam[-1] * 1.3) + 10).cumsum()
    k = k[k < lam[-1]]
    return np.searchsorted(lam, k) / SR


# ---------------------------------------------------------------- spark click bank
def make_bank(rng):
    bank = {'tick': [], 'snap': [], 'pop': []}
    for _ in range(48):     # very short bright ticks
        n = int(SR * rng.uniform(0.0002, 0.0007)) + 8
        x = rng.standard_normal(n) * np.exp(-np.arange(n) / (n / 4))
        x = filt(np.pad(x, (0, 64)), 'highpass', rng.uniform(2500, 5000))
        bank['tick'].append(x / np.abs(x).max())
    for _ in range(48):     # spark snaps with a resonant body
        n = int(SR * rng.uniform(0.0008, 0.003)) + 16
        x = rng.standard_normal(n) * np.exp(-np.arange(n) / (n / 5))
        x[0] += 3.0
        x = np.pad(x, (0, 400))
        fc = rng.uniform(1800, 6500)
        b, a = ss.iirpeak(fc, rng.uniform(1.5, 5), fs=SR)
        y = ss.lfilter(b, a, x) * 0.6 + filt(x, 'highpass', 1500) * 0.6
        body = filt(x, 'bandpass', (rng.uniform(250, 500), rng.uniform(800, 1400))) * rng.uniform(0.2, 0.6)
        y = y + body
        bank['snap'].append(y / np.abs(y).max())
    for _ in range(32):     # heavier pops with low thump
        n = int(SR * rng.uniform(0.003, 0.008))
        x = rng.standard_normal(n) * np.exp(-np.arange(n) / (n / 6))
        x[:3] += 4.0
        x = np.pad(x, (0, 1600))
        y = filt(x, 'highpass', 900) * 0.7 + filt(x, 'bandpass', (90, rng.uniform(300, 600))) * 1.8
        bank['pop'].append(y / np.abs(y).max())
    return bank


def sparks(buf, rng, bank, t_ev, kind_p, amp_fn, pan_fn, offset, doublet=0.35):
    """Place clicks at event times; heavy-tailed amplitudes; arcs often fire as doublets."""
    kinds = list(kind_p)
    probs = np.array([kind_p[k] for k in kinds], float); probs /= probs.sum()
    for t in t_ev:
        k = kinds[rng.choice(len(kinds), p=probs)]
        a = amp_fn(t) * min(rng.pareto(2.2) * 0.35 + 0.15, 1.6)
        p = pan_fn(t)
        clip = bank[k][rng.integers(len(bank[k]))]
        i0 = int((t + offset) * SR)
        add(buf, clip, i0, p, a * rng.choice([-1, 1]))
        if rng.random() < doublet:
            add(buf, bank[k][rng.integers(len(bank[k]))], i0 + int(SR * rng.uniform(0.0003, 0.003)),
                p, a * rng.uniform(0.3, 0.8))


# ---------------------------------------------------------------- thunder (line-source N-wave model)
def channel(center, rng, KC=95.0):
    """Scale the bolt path to a real-size channel and add tortuosity below the visual scale."""
    C = np.array(center)[::-1] * KC              # ground -> top
    seg = np.linalg.norm(np.diff(C, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    ds = 0.5
    sq = np.arange(0, s[-1], ds)
    P = np.stack([np.interp(sq, s, C[:, i]) for i in range(3)], 1)
    for scale, amp in ((24.0, 5.0), (9.0, 2.2), (3.5, 0.9), (1.5, 0.35)):
        knots = np.arange(0, sq[-1] + scale, scale)
        for i in range(3):
            off = rng.standard_normal(len(knots)) * amp * (0.5 if i == 2 else 1.0)
            off[0] = 0
            P[:, i] += np.interp(sq, knots, off)
    P[:, 2] = np.maximum(P[:, 2], 0.0)
    w = np.ones(len(P)) * (1.0 - 0.45 * P[:, 2] / P[:, 2].max())   # current falls with height
    parts = [(P, w)]
    for _ in range(rng.integers(7, 11)):                           # branches, weaker current
        j = rng.integers(int(len(P) * 0.25), len(P) - 10)
        L = rng.uniform(60, 260)
        n = int(L / ds)
        d = np.array([rng.normal(), rng.normal(), -rng.uniform(0.6, 1.4)])
        steps = np.cumsum(np.tile(d / np.linalg.norm(d), (n, 1)) * ds + rng.standard_normal((n, 3)) * 0.45, 0)
        B = P[j] + steps
        keep = B[:, 2] > 5
        B = B[keep]
        if len(B) > 10:
            parts.append((B, np.linspace(1, 0.2, len(B)) * rng.uniform(0.2, 0.45)))
    return parts


def thunder(parts, listener, amp, nwave_ms, rng, length_s=5.0):
    """Sum N-waves from every 0.5 m element of the channel, arriving by distance (relative to first)."""
    allP = np.concatenate([p for p, _ in parts]); allw = np.concatenate([w for _, w in parts])
    r = np.linalg.norm(allP - listener, axis=1)
    r0 = r.min()
    t_arr = (r - r0) / C_AIR
    a = allw * 0.5 / r
    rel = allP - listener
    pan = np.clip(np.dot(rel, LIS_RIGHT) / r * 1.4, -1, 1)
    n = int(length_s * SR)
    out = np.zeros((2, n))
    edges = np.quantile(r, np.linspace(0, 1, 7))
    for bi in range(6):
        for pb in (-1, 0, 1):
            pm = (pan < -0.33) if pb == -1 else ((pan > 0.33) if pb == 1 else (np.abs(pan) <= 0.33))
            m = (r >= edges[bi]) & (r <= edges[bi + 1]) & pm
            if not m.any():
                continue
            imp = np.zeros(n)
            idx = (t_arr[m] * SR).astype(int)
            ok = idx < n
            np.add.at(imp, idx[ok], a[m][ok])
            rm = r[m].mean()
            T = nwave_ms * 1e-3 * (rm / r0) ** 0.25          # N-waves lengthen with distance
            k = int(T * SR)
            kern = np.linspace(1, -1, k)
            kern = np.convolve(kern, np.hanning(max(int(SR * 0.0004), 3)), 'same')
            sig = ss.fftconvolve(imp, kern)[:n]
            fc = min(16000.0, 14000.0 * (140.0 / rm) ** 1.1)  # air absorption
            sig = filt(sig, 'lowpass', fc, 2)
            gl, gr = pan_gains(np.mean(pan[m]))
            out[0] += sig * gl; out[1] += sig * gr
    out = filt(out, 'highpass', 18, 2)
    return out * amp / (np.abs(out).max() + 1e-12)


def cloud_rumble(rng, amp, length_s):
    """Distant in-cloud discharge: long horizontal tortuous channel high above, heard far away."""
    n_pts = 5000
    walk = np.cumsum(rng.standard_normal((n_pts, 3)) * [1.0, 1.0, 0.3] + [0.5, 0.15, 0], 0) * 0.8
    P = walk + np.array([-1200, 1500, 900])
    parts = [(P, np.ones(n_pts) * 0.6)]
    lis = np.zeros(3) + [0, 0, 1.7]
    x = thunder(parts, lis, 1.0, 18, rng, length_s)
    x = filt(x, 'lowpass', 900, 2)
    tt = np.arange(x.shape[1]) / SR
    x = x * smoothstep(0.0, 0.45, tt)          # rolls in from far away
    return x * amp / (np.abs(x).max() + 1e-12)


# ---------------------------------------------------------------- reverb
def make_ir(rng, length=2.6):
    n = int(length * SR); t = np.arange(n) / SR
    ir = np.zeros((2, n))
    for ch in range(2):
        tail = np.zeros(n)
        for (lo, hi), rt in (((20, 250), 1.7), ((250, 1500), 1.2), ((1500, 5000), 0.7), ((5000, 16000), 0.35)):
            nz = filt(rng.standard_normal(n), 'bandpass', (lo, hi), 2)
            tail += nz * np.exp(-6.91 * t / rt)
        tail *= smoothstep(0.015, 0.08, t)
        ir[ch] = tail
        for _ in range(9):                     # sparse echoes from distant terrain
            d = rng.uniform(0.09, 1.1)
            e = np.zeros(int(SR * 0.05)); e[0] = 1
            e = filt(e, 'lowpass', rng.uniform(900, 3500))
            i = int(d * SR)
            ir[ch, i:i + len(e)] += e[:n - i] * rng.uniform(0.15, 0.45) * np.exp(-d / 0.9)
    return ir / np.sqrt((ir ** 2).sum() / 2)


def reverb(x, ir):
    return np.stack([ss.fftconvolve(x[c], ir[c])[:x.shape[1]] for c in range(2)])


# ---------------------------------------------------------------- one loop of the effect
LIS_DIR = CAM_POS * np.array([1, 1, 0]); LIS_DIR /= np.linalg.norm(LIS_DIR)
LISTENER = LIS_DIR * 150.0 + [0, 0, 1.7]
LIS_RIGHT = CAM_RIGHT


def loop_sound(center, seed, bank_rng_seed=99):
    rng = np.random.default_rng(seed)
    bank = make_bank(np.random.default_rng(bank_rng_seed))
    L = int(6.0 * SR)
    t = np.arange(L) / SR
    dry_hard = np.zeros((2, L))     # thunder and impact (more reverb)
    dry_elec = np.zeros((2, L))     # electrical detail (less reverb)
    E = {k: env(k, t) for k in ENV}
    E['shock'] = E['shock'] * (t < 3.0)

    # --- 1. distant cloud rumble while the sky charges
    cr = cloud_rumble(rng, 0.10, 4.0)
    add2(dry_hard, cr, int(0.04 * SR))

    # --- 2. charge: ionisation hiss, accelerating crackle, stepped-leader zipping
    hiss = filt(rng.standard_normal(L), 'bandpass', (3500, 14000), 2)
    flutter = np.abs(filt(rng.standard_normal(L), 'lowpass', 40, 2)); flutter /= flutter.max()
    hiss *= (0.02 * E['precharge'] ** 2) * (0.5 + flutter)
    dry_elec += np.stack([hiss, np.roll(hiss, 23)])
    rate = 50 * E['precharge'] ** 2 + 260 * E['front'] * (t < 0.6) + 120 * E['arcs'] * (t < 0.6)
    ev = poisson_times(rate, rng)
    sparks(dry_elec, rng, bank, ev, {'tick': 3, 'snap': 2},
           lambda x: 0.08 + 0.2 * float(env('front', np.array([x]))[0]),
           lambda x: rng.uniform(-0.45, 0.45), 0.0)
    # stepped leader: bursts every 15-40 ms as the front descends
    tt = 0.40
    while tt < 0.592:
        f = float(env('front', np.array([tt]))[0])
        ev = tt + np.sort(rng.uniform(0, 0.006, rng.integers(3, 9)))
        sparks(dry_elec, rng, bank, ev, {'snap': 3, 'tick': 1}, lambda x: 0.12 + 0.35 * f,
               lambda x: rng.uniform(-0.25, 0.25), 0.0, doublet=0.5)
        tt += rng.uniform(0.015, 0.04) * (1.2 - 0.6 * f)
    # rising air pressure before the strike (band-limited noise sweep, not a tone)
    sw = rng.standard_normal(L)
    rise = E['front'] * (t < 0.598)
    lo = filt(sw, 'bandpass', (60, 400), 2) * rise ** 2 * 0.08
    hi = filt(sw, 'bandpass', (900, 4000), 2) * rise ** 3 * 0.05
    dry_hard += np.stack([lo + hi, lo + hi])

    # --- 3. return stroke: thunder from the real channel + restrike + re-illumination
    parts = channel(center, rng)
    th = thunder(parts, LISTENER, 1.0, 5.5, rng, 5.5)
    add2(dry_hard, th, int(0.598 * SR))
    th2 = thunder(parts, LISTENER, 0.62, 4.5, rng, 4.2)
    add2(dry_hard, th2, int(1.236 * SR))
    th3 = thunder(parts, LISTENER, 0.18, 4.0, rng, 3.0)
    add2(dry_hard, th3, int(0.700 * SR))

    # close crack: steep broadband pressure front and tearing air at the impact
    for t_hit, g in ((0.598, 1.0), (1.236, 0.72)):
        n = int(0.09 * SR)
        x = rng.standard_normal(n) * np.exp(-np.arange(n) / (SR * 0.012))
        x[:20] += np.linspace(6, 0, 20)
        crack = filt(x, 'highpass', 700, 2) * 0.55 + filt(x, 'bandpass', (120, 900), 2) * 0.9
        tear = filt(rng.standard_normal(int(0.35 * SR)), 'bandpass', (1500, 9000), 2)
        tear *= np.exp(-np.arange(len(tear)) / (SR * 0.07)) * (1 + 3 * (rng.random(len(tear)) < 0.02))
        add(dry_hard, crack * g * 1.25, int(t_hit * SR))
        add(dry_hard, tear * g * 0.12, int(t_hit * SR) + 40, 0.1)
        # sub-bass body of the blast
        nb = int(0.9 * SR)
        sub = filt(rng.standard_normal(nb), 'lowpass', 85, 4)
        sub *= (1 - np.exp(-np.arange(nb) / (SR * 0.004))) * np.exp(-np.arange(nb) / (SR * 0.22))
        add(dry_hard, sub / np.abs(sub).max() * 0.6 * g, int(t_hit * SR))

    # --- 4. ground discharge frying + upward zaps (panned to the three ground arms)
    gp = [pan_of(p) for p in GROUND_POS]
    rate = 900 * E['ground'] / 1.5
    ev = poisson_times(rate, rng)
    sparks(dry_elec, rng, bank, ev, {'snap': 5, 'tick': 3, 'pop': 0.6},
           lambda x: 0.10 + 0.14 * float(env('ground', np.array([x]))[0]),
           lambda x: gp[rng.integers(3)] + rng.normal(0, 0.12), 0.0)
    zaps = poisson_times(9 * E['upward'], rng)
    for z in zaps:
        n = rng.integers(6, 30); dur = rng.uniform(0.02, 0.09)
        ev = z + np.sort(rng.uniform(0, dur, n))
        p = gp[rng.integers(3)]
        g = 0.12 + 0.2 * float(env('upward', np.array([z]))[0])
        sparks(dry_elec, rng, bank, ev, {'snap': 4, 'pop': 1}, lambda x: g, lambda x: p, 0.0, doublet=0.6)
    fry = filt(rng.standard_normal(L), 'bandpass', (2500, 11000), 2)
    am = np.abs(filt(rng.standard_normal(L), 'lowpass', 120, 2)); am /= am.max()
    fry *= (E['ground'] / 1.5) * am ** 2 * 0.05
    dry_elec += np.stack([fry, np.roll(fry, 31)])

    # --- 5. micro arcs on the bolt: crackle + arc buzz (jittered pulse train)
    ev = poisson_times(320 * E['arcs'] * (t > 0.59), rng)
    sparks(dry_elec, rng, bank, ev, {'tick': 2, 'snap': 3}, lambda x: 0.07,
           lambda x: rng.uniform(-0.35, 0.35), 0.0)
    buzz = np.zeros(L); tt = 0.59
    while tt < 2.2:
        a = float(env('arcs', np.array([tt]))[0])
        if a > 0.02:
            i = int(tt * SR); k = bank['tick'][rng.integers(48)]
            buzz[i:i + len(k)] += k[:L - i] * a * rng.uniform(0.4, 1.0)
        tt += 1 / rng.normal(118, 6)
    buzz = filt(buzz, 'bandpass', (300, 7000), 2) * 0.018
    dry_elec += np.stack([buzz, buzz])

    # --- 6. shockwave: air blast sweeping down + blown grit
    n = int(0.55 * SR); ti = np.arange(n) / SR
    x = rng.standard_normal(n)
    hiN = filt(x, 'bandpass', (900, 3500), 2) * np.exp(-ti / 0.05)
    midN = filt(x, 'bandpass', (250, 1200), 2) * np.exp(-ti / 0.12)
    lowN = filt(x, 'bandpass', (40, 260), 2) * np.exp(-ti / 0.25)
    blast = (hiN * 0.35 + midN * 0.5 + lowN * 0.9) * (1 - np.exp(-ti / 0.006))
    add(dry_hard, blast / np.abs(blast).max() * 0.35, int(0.622 * SR))
    gr = poisson_times(1800 * np.exp(-np.maximum(t - 0.63, 0) / 0.22) * (t > 0.63) * (t < 2.0), rng)
    for g in gr:
        n = rng.integers(20, 120)
        k = rng.standard_normal(n) * np.exp(-np.arange(n) / (n / 4))
        add(dry_elec, filt(k, 'lowpass', 5000) * rng.uniform(0.003, 0.02), int(g * SR), rng.uniform(-0.9, 0.9))

    # --- 7. sparks thrown out, bouncing ticks
    ev = poisson_times(160 * np.exp(-np.maximum(t - 0.6, 0) / 0.3) * (t > 0.6), rng)
    ev = np.concatenate([ev, poisson_times(14 * smoothstep(0.75, 0.9, t) * (1 - smoothstep(1.4, 1.9, t)), rng)])
    sparks(dry_elec, rng, bank, ev, {'tick': 4, 'snap': 1}, lambda x: 0.05, lambda x: rng.uniform(-0.95, 0.95), 0.0)

    # --- 8. residual energy: sparse crackle and sizzle
    ev = poisson_times(30 * E['residue'], rng)
    sparks(dry_elec, rng, bank, ev, {'snap': 2, 'tick': 3}, lambda x: 0.06,
           lambda x: rng.uniform(-0.6, 0.6), 0.0)
    hum = 0.0
    siz = filt(rng.standard_normal(L), 'bandpass', (3000, 9000), 2) * E['residue'] * 0.006
    dry_elec += np.stack([hum + siz, hum + np.roll(siz, 17)])

    return dry_hard, dry_elec


# ---------------------------------------------------------------- timeline
if __name__ == '__main__':
    centers = {s: chan[k]['c'] for k, s in (('49', 7), ('229', 8))}
    ir = make_ir(np.random.default_rng(5))
    MODE = sys.argv[5] if len(sys.argv) > 5 else 'showcase'
    if MODE == 'showcase':
        # 6 s soundtrack of the showcase video; seamless when looped
        hard = np.zeros((2, N + SR * 9)); elec = np.zeros_like(hard)
        PAD = SR * 3          # buffer starts 3 s before the video so the loop-0 tail can wrap in
        for k, (start, seed, cseed) in enumerate(((T0_VIDEO - LOOP, 8, 8), (T0_VIDEO, 7, 7), (T0_VIDEO + LOOP, 8, 8))):
            h, e = loop_sound(centers[cseed], seed)
            i0 = PAD + int(round(start * SR))
            hard[:, i0:i0 + h.shape[1]] += h[:, :hard.shape[1] - i0]
            elec[:, i0:i0 + e.shape[1]] += e[:, :elec.shape[1] - i0]
            print('LOOP', k, 'seed', seed, 'at', round(start, 3))
    else:
        # one-shot for games: starts at effect time 0 (the impact lands at 0.598 s), seed 7 or 8
        seed = int(MODE.replace('oneshot', ''))
        hard, elec = loop_sound(centers[seed], seed)
        PAD = 0; N = int(4.0 * SR)
        print('ONESHOT seed', seed)

    # phone-speaker translation: harmonics of the rumble in the 150-1800 Hz range (parallel saturation)
    pk = np.abs(hard).max() + 1e-9
    growl = filt(np.tanh(hard / pk * 4.0), 'bandpass', (150, 1800), 2) * pk * 0.22
    hard = hard + growl
    mix = hard * 1.0 + elec * 1.0 + reverb(hard, ir) * 0.2 + reverb(elec, ir) * 0.1
    mix = mix[:, PAD:PAD + N]
    mix = filt(filt(mix, 'highpass', 28, 2), 'lowpass', 17000, 4)

    # gentle feed-forward compressor
    lev = np.sqrt(ss.lfilter([1 - np.exp(-1 / (SR * 0.01))], [1, -np.exp(-1 / (SR * 0.01))], (mix ** 2).mean(0)) + 1e-12)
    db = 20 * np.log10(lev)
    thr, ratio = -16.0, 2.0
    gdb = np.minimum(0, (thr - db) * (1 - 1 / ratio))
    gdb = ss.lfilter([1 - np.exp(-1 / (SR * 0.12))], [1, -np.exp(-1 / (SR * 0.12))], gdb)
    mix *= 10 ** (gdb / 20)
    if MODE != 'showcase':
        fade = int(0.4 * SR)
        mix[:, -fade:] *= np.cos(np.linspace(0, np.pi / 2, fade)) ** 2


    def lufs(x):
        b1, a1 = [1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, 0.73248077421585]
        b2, a2 = [1.0, -2.0, 1.0], [1, -1.99004745483398, 0.99007225036621]
        y = ss.lfilter(b2, a2, ss.lfilter(b1, a1, x, axis=1), axis=1)
        blk, hop = int(0.4 * SR), int(0.1 * SR)
        ms = np.array([(y[:, i:i + blk] ** 2).mean(1).sum() for i in range(0, y.shape[1] - blk, hop)])
        l = -0.691 + 10 * np.log10(ms + 1e-12)
        g = ms[l > -70]
        rel = -0.691 + 10 * np.log10(g.mean()) - 10
        g = ms[(l > -70) & (l > rel)]
        return -0.691 + 10 * np.log10(g.mean())


    def true_peak(x):
        return np.abs(ss.resample_poly(x, 4, 1, axis=1)).max()


    # loudness to about -14 LUFS, soft-limited under -1 dBTP
    mix *= 10 ** ((-13.5 - lufs(mix)) / 20)
    ceil = 10 ** (-1.2 / 20)
    for _ in range(3):
        over = np.abs(mix) / ceil
        k = np.where(over > 0.7, 0.7 + 0.3 * np.tanh((over - 0.7) / 0.3), over)
        mix = np.sign(mix) * k * ceil
        tp = true_peak(mix)
        if tp <= ceil * 1.001:
            break
        mix *= ceil / tp
    print('LUFS', round(lufs(mix), 2), 'TRUE_PEAK_dB', round(20 * np.log10(true_peak(mix)), 2),
          'SAMPLE_PEAK_dB', round(20 * np.log10(np.abs(mix).max()), 2))

    dith = (np.random.default_rng(1).random(mix.shape) - np.random.default_rng(2).random(mix.shape)) / 32768
    pcm = np.clip(np.round((mix + dith) * 32767), -32768, 32767).astype('<i2').T.copy()
    with wave.open(OUT, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    print('WAV', OUT, pcm.shape)
