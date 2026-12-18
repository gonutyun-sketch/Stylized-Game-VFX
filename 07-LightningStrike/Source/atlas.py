# SPDX-License-Identifier: GPL-3.0-or-later
# Lightning Strike - packs the flipbook frames into transparent PNG atlases.
# Usage: python atlas.py <frames folder> <output folder>
# Frames are emission on black. Alpha = brightness (max channel); colour is stored straight
# (un-premultiplied), so alpha blending and additive blending both reproduce the render.
import sys
from pathlib import Path

import numpy as np
from PIL import Image

SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
BOOKS = {'Bolt': (8, 4, (256, 512)), 'GroundDecal': (8, 8, (256, 256))}

for name, (cols, rows, cell) in BOOKS.items():
    files = sorted((SRC / name).glob('*.png'))
    assert len(files) == cols * rows, (name, len(files))
    atlas = np.zeros((rows * cell[1], cols * cell[0], 4), np.float32)
    for i, f in enumerate(files):
        im = Image.open(f).convert('RGB').resize(cell, Image.LANCZOS)
        rgb = np.asarray(im, np.float32) / 255.0
        a = np.clip(rgb.max(axis=2, keepdims=True), 0.0, 1.0)
        col = np.where(a > 1e-4, rgb / np.maximum(a, 1e-4), 0.0)
        r, c = divmod(i, cols)
        atlas[r * cell[1]:(r + 1) * cell[1], c * cell[0]:(c + 1) * cell[0]] = np.concatenate([col, a], 2)
    img = Image.fromarray((np.clip(atlas, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA')
    fn = OUT / f'LightningStrike_{name}_{cols}x{rows}.png'
    img.save(fn, optimize=True)
    print('ATLAS', fn.name, img.size, len(files))
