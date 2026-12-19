# SPDX-License-Identifier: GPL-3.0-or-later
# Explosion - texture tools (Python 3 + numpy + Pillow, no Blender needed).
#   python make_textures.py atlas <Flipbooks dir> <out dir>   -> <name>_8x8.png atlases (2048 px)
#   python make_textures.py maps <out dir>                    -> distortion normal / vector maps and masks
import sys, os
import numpy as np
from PIL import Image


def fill_specks(im):
    """Fill the thin holes the ember holdouts leave in a flipbook frame (see export_assets.py).

    A pixel counts as a hole when its alpha or its premultiplied brightness is well below the median
    of its 7x7 neighbourhood; it then takes the neighbourhood median of every channel. Soft cloud edges are left alone."""
    from scipy.ndimage import median_filter, binary_dilation
    a = np.asarray(im.convert('RGBA')).astype(np.float32)
    med = np.stack([median_filter(a[..., c], size=7, mode='nearest') for c in range(4)], -1)
    lum = a[..., :3].mean(-1) * a[..., 3] / 255.0
    lum_med = med[..., :3].mean(-1) * med[..., 3] / 255.0
    hole = ((med[..., 3] - a[..., 3]) > 16.0) | ((lum_med - lum) > 14.0)
    hole = binary_dilation(hole, iterations=1)      # the anti-aliased rim of each streak too
    a[hole] = med[hole]
    return Image.fromarray(np.clip(a + 0.5, 0, 255).astype(np.uint8), 'RGBA'), int(hole.sum())


def atlas(src, out):
    os.makedirs(out, exist_ok=True)
    for name in sorted(os.listdir(src)):
        d = os.path.join(src, name)
        frames = sorted(f for f in os.listdir(d) if f.endswith('.png'))
        if len(frames) != 64:
            raise SystemExit(f'{name}: expected 64 frames, found {len(frames)}')
        cell = Image.open(os.path.join(d, frames[0])).size[0]
        sheet = Image.new('RGBA', (cell * 8, cell * 8), (0, 0, 0, 0))
        filled = 0
        for i, f in enumerate(frames):
            # Unity's texture sheet animation reads rows top to bottom, left to right
            frame, n = fill_specks(Image.open(os.path.join(d, f)))
            filled += n
            sheet.paste(frame, ((i % 8) * cell, (i // 8) * cell))
        sheet.save(os.path.join(out, f'{name}_8x8.png'), optimize=True)
        print('ATLAS', name, sheet.size, 'filled pixels', filled)


def tile_noise(n, octaves, seed):
    """Tileable value-noise fBm in [0,1] built from periodic random lattices."""
    rng = np.random.default_rng(seed)
    acc = np.zeros((n, n)); amp = 1.0; tot = 0.0
    for o in range(octaves):
        g = 4 * 2 ** o
        lat = rng.random((g, g))
        x = np.arange(n) * g / n
        i0 = np.floor(x).astype(int); f = x - i0; i1 = (i0 + 1) % g
        f = f * f * (3 - 2 * f)
        a = lat[np.ix_(i0, i0)]; b = lat[np.ix_(i0, i1)]; c = lat[np.ix_(i1, i0)]; d = lat[np.ix_(i1, i1)]
        fy, fx = f[:, None], f[None, :]
        acc += amp * ((a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy)
        tot += amp; amp *= 0.5
    return acc / tot


def maps(out):
    os.makedirs(out, exist_ok=True)
    n = 512
    h = tile_noise(n, 5, 11)
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5 * n / 16.0
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5 * n / 16.0
    nz = np.ones_like(h)
    L = np.sqrt(gx ** 2 + gy ** 2 + nz ** 2)
    nm = np.stack([-gx / L, gy / L, nz / L], -1) * 0.5 + 0.5
    Image.fromarray((nm * 255).astype(np.uint8), 'RGB').save(os.path.join(out, 'EXP_Distortion_Normal.png'))
    # radial vector map for a refraction ring: RG = outward direction * band profile (0.5 = no offset)
    y, x = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]
    r = np.sqrt(x ** 2 + y ** 2) + 1e-6
    band = np.clip(np.sin(np.clip((r - 0.72) / 0.26, 0, 1) * np.pi), 0, 1) ** 1.5
    vec = np.stack([x / r * band, -y / r * band], -1) * 0.5 + 0.5
    rgb = np.concatenate([vec, np.full((n, n, 1), 0.5)], -1)
    Image.fromarray((rgb * 255).astype(np.uint8), 'RGB').save(os.path.join(out, 'EXP_Shockwave_Vector.png'))
    # masks: soft radial, ring band, ember streak (head right, tail left)
    soft = np.clip(1 - r, 0, 1) ** 2
    Image.fromarray((soft * 255).astype(np.uint8), 'L').save(os.path.join(out, 'EXP_Mask_Soft.png'))
    Image.fromarray((band * 255).astype(np.uint8), 'L').save(os.path.join(out, 'EXP_Mask_Ring.png'))
    u = (x + 1) * 0.5
    streak = np.clip(1 - np.abs(y) * 6, 0, 1) ** 2 * np.clip(u, 0, 1) ** 1.5 * np.clip((1 - u) * 8, 0, 1)
    Image.fromarray((streak * 255).astype(np.uint8), 'L').save(os.path.join(out, 'EXP_Mask_Streak.png'))
    print('MAPS', out)


if __name__ == '__main__':
    if sys.argv[1] == 'atlas':
        atlas(sys.argv[2], sys.argv[3])
    else:
        maps(sys.argv[2])
