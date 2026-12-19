# SPDX-License-Identifier: GPL-3.0-or-later
# Explosion - procedural sound design, synced to the effect's timing (EXP_Timing.json).
# Every sound is synthesised here from noise, impulses and sine sweeps. No samples or recordings
# are used, so the result carries no third-party rights.
#   Layers: anticipation pressure build, impact crack, sub thump, band-split blast body that darkens as it
#   decays, turbulent fireball roar, debris crackle, spark sizzle, low rumble tail, synthetic room.
# Needs Python 3 with NumPy and SciPy.
# Usage:
#   python sound_synth.py showcase <out.wav>          6 s track for the 360-frame showcase video
#   python sound_synth.py oneshot <out.wav> [seed]    4 s one-shot, effect start at 0 s, impact at 0.15 s
import sys, wave
import numpy as np
import scipy.signal as ss

SR = 48000
IMPACT = 0.15           # effect time of the detonation (matches the Blender scene and Unity prefab)
LOOP = 3.0
T0_VIDEO = 0.2          # video time of effect t=0 in the first loop (start_frame 13 at 60 fps)


def sos(kind, f, order=2):
    return ss.butter(order, f, btype=kind, fs=SR, output='sos')


def filt(x, kind, f, order=2):
    return ss.sosfilt(sos(kind, f, order), x)


def brown(n, rng):
    x = np.cumsum(rng.standard_normal(n))
    x = filt(x, 'highpass', 18.0, 2)
    return x / (np.std(x) + 1e-9)


def white(n, rng):
    return rng.standard_normal(n)


def norm(x):
    return x / (np.max(np.abs(x)) + 1e-9)


def smooth_noise(n, rate_hz, rng):
    """Slow random modulation in [0, 1] (turbulence of the fireball)."""
    k = max(int(n * rate_hz / SR) + 4, 4)
    pts = rng.random(k)
    x = np.linspace(0, k - 3, n)
    i = np.floor(x).astype(int); f = x - i
    f = f * f * (3 - 2 * f)
    return pts[i] * (1 - f) + pts[i + 1] * f


def stereo(mono_l, mono_r):
    return np.stack([mono_l, mono_r])


def explosion(seed, dur=4.6):
    """One explosion, stereo, t = 0 is the start of the effect (anticipation)."""
    rng = np.random.default_rng(seed)
    n = int(SR * dur)
    t = np.arange(n) / SR
    out = np.zeros((2, n))
    ti = t - IMPACT                          # time since detonation
    post = (ti >= 0).astype(float)
    tp = np.maximum(ti, 0.0)
    attack = np.clip(ti / 0.004, 0.0, 1.0) * post

    # 1. anticipation: a short, low pressure build with no pitch, so nothing "whooshes" up before
    #    the blast; it only primes the ear for the detonation
    pre = np.clip(t / IMPACT, 0.0, 1.0) * (1.0 - post)
    for ch in range(2):
        lo = filt(brown(n, rng), 'lowpass', 160.0, 3)
        lo = lo / (np.std(lo) + 1e-9)
        out[ch] += lo * pre ** 2.5 * 0.1

    # 2. crack: a very short broadband transient with a little stereo offset
    for ch in range(2):
        w = white(n, rng)
        crack = filt(w, 'highpass', 700.0, 2) * np.exp(-tp / 0.006) * attack
        crack += filt(w, 'bandpass', (180.0, 2500.0), 2) * np.exp(-tp / 0.02) * attack * 0.8
        out[ch] += np.roll(crack, ch * int(SR * 0.0007)) * 1.25

    # 3. sub thump: pitch-dropping sine, felt more than heard
    f = 32.0 + 95.0 * np.exp(-tp / 0.07)
    ph = 2 * np.pi * np.cumsum(f) / SR
    thump = np.sin(ph) * np.exp(-tp / 0.42) * np.clip(ti / 0.003, 0, 1) * post
    # driven into saturation so its harmonics still carry the punch on small phone speakers
    thump = np.tanh(thump * 3.0) / np.tanh(3.0)
    out += thump * 0.7

    # 4. blast body: noise split into bands; high bands die fast, low bands last, so the boom
    #    darkens naturally as it decays
    bands = ((20.0, 140.0, 1.15, 1.0), (140.0, 520.0, 0.55, 1.0), (520.0, 1800.0, 0.26, 0.95),
             (1800.0, 6000.0, 0.1, 0.55), (6000.0, 15000.0, 0.035, 0.25))
    for ch in range(2):
        base = brown(n, rng) * 0.6 + white(n, rng) * 0.4
        for lo, hi, tau, g in bands:
            b = filt(base, 'bandpass', (lo, hi), 2)
            b = b / (np.std(b) + 1e-9)
            out[ch] += b * np.exp(-tp / tau) * attack * g * 0.32

    # 5. fireball roar: turbulent low-mid noise that swells with the fireball and fades with it
    swell = np.clip(tp / 0.12, 0, 1) ** 1.5 * np.exp(-np.maximum(tp - 0.25, 0) / 0.55) * post
    for ch in range(2):
        r = filt(white(n, rng), 'bandpass', (90.0, 900.0), 2)
        r = r / (np.std(r) + 1e-9)
        flutter = 0.45 + 0.55 * smooth_noise(n, 14.0, rng)
        slow = 0.6 + 0.4 * smooth_noise(n, 3.0, rng)
        out[ch] += r * swell * flutter * slow * 0.3

    # 6. debris crackle and spark pops: sparse clicks, dense right after the blast, thinning out
    for ch in range(2):
        tt = 0.0
        while True:
            rate = 160.0 * np.exp(-tt / 0.35) + 10.0 * np.exp(-tt / 1.4) + 0.5
            tt += rng.exponential(1.0 / rate)
            if tt > 2.6:
                break
            i0 = int((IMPACT + 0.01 + tt) * SR)
            ln = int(SR * rng.uniform(0.0008, 0.004))
            if i0 + ln >= n:
                break
            fc = rng.uniform(900.0, 7000.0)
            click = filt(white(ln + 64, rng), 'bandpass', (fc * 0.7, min(fc * 1.4, 20000.0)), 2)[64:]
            click *= np.exp(-np.arange(ln) / (ln * 0.3))
            amp = rng.uniform(0.15, 1.0) ** 2 * (0.5 * np.exp(-tt / 0.8) + 0.08)
            out[ch, i0:i0 + ln] += click / (np.max(np.abs(click)) + 1e-9) * amp * 0.35

    # 7. sizzle: thin high hiss of the sparks flying out
    siz = np.clip(tp / 0.05, 0, 1) * np.exp(-np.maximum(tp - 0.1, 0) / 0.5) * post
    for ch in range(2):
        h = filt(white(n, rng), 'highpass', 6500.0, 2)
        h = h / (np.std(h) + 1e-9)
        out[ch] += h * siz * (0.4 + 0.6 * smooth_noise(n, 25.0, rng)) * 0.035

    # 8. rumble tail: low rolling noise that outlasts the fireball
    tail = np.clip(tp / 0.2, 0, 1) * np.exp(-tp / 1.25) * post
    for ch in range(2):
        rb = filt(brown(n, rng), 'lowpass', 110.0, 3)
        rb = rb / (np.std(rb) + 1e-9)
        out[ch] += rb * tail * (0.7 + 0.3 * smooth_noise(n, 1.5, rng)) * 0.28

    # 9. synthetic room: decaying, decorrelated noise impulse response (no recorded IR)
    rt = 1.7
    ln = int(SR * rt)
    ti_ir = np.arange(ln) / SR
    wet = np.zeros_like(out)
    for ch in range(2):
        ir = white(ln, rng) * np.exp(-ti_ir * 6.9 / rt)
        ir = filt(ir, 'lowpass', 3500.0, 2)
        ir[:int(SR * 0.012)] = 0.0            # pre-delay
        ir /= np.sqrt(np.sum(ir ** 2))
        wet[ch] = ss.fftconvolve(out[ch], ir)[:n]
    out = out * 0.82 + wet * 0.38
    return out


def master(x, fade_out=0.3):
    x = filt(x, 'highpass', 22.0, 2)
    x = np.tanh(x * 1.15)                       # gentle saturation, keeps peaks round
    x = x / (np.max(np.abs(x)) + 1e-9) * 10 ** (-3.0 / 20)   # peak -3 dBFS, headroom for AAC encoding
    nf = int(SR * fade_out)
    if nf:
        x[:, -nf:] *= np.linspace(1.0, 0.0, nf) ** 2
    return x


def write_wav(path, x):
    pcm = (np.clip(x, -1, 1) * 32767).astype('<i2').T.reshape(-1)
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(pcm.tobytes())


if __name__ == '__main__':
    mode, path = sys.argv[1], sys.argv[2]
    if mode == 'showcase':
        dur = 6.0
        buf = np.zeros((2, int(SR * dur)))
        for k, seed in enumerate((11, 23)):
            e = explosion(seed, dur=4.6)
            i0 = int((T0_VIDEO + k * LOOP) * SR)
            m = min(e.shape[1], buf.shape[1] - i0)
            buf[:, i0:i0 + m] += e[:, :m]
        write_wav(path, master(buf, 0.35))
    else:
        seed = int(sys.argv[3]) if len(sys.argv) > 3 else 11
        write_wav(path, master(explosion(seed, dur=4.0), 0.25))
    print('WROTE', path)
