#!/usr/bin/env bash
# Run on a disposable copy. Generated outputs are overwritten.
set -eu
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=5
mkdir -p renders
blender -b --python-exit-code 1 -P Source/build.py -- plate
blender -b HealingVFX.blend --python-exit-code 1 -P Source/export.py
g++ -O3 -ffast-math -march=native -fopenmp Source/finish.cpp -o renders/finish
(
 cd renders
 convert plate.png -depth 8 rgb:plate.rgb
 ./finish 2 $(seq 31 190)
 FX_ONLY=1 ./finish 2 $(python3 -c 'print(*[round(31+n*159/63) for n in range(64)])')
)
python3 Source/atlas.py
python3 Source/compose.py
