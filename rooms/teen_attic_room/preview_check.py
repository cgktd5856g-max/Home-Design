#!/usr/bin/env python3
"""Grade a code-renderer preview toward the final Blender look, then measure it.

usage: python3 preview_check.py <preview.mp4> [--eq gamma=0.80:saturation=1.4:contrast=1.06]
Writes <preview>_graded.mp4, runs research/hh_metrics.py on it, then prints the mean brightness of every second
and every near-still stretch (mean change on hh_metrics' 45x80 grid under 4 for 0.6 s or more).
"""
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')
src = sys.argv[1]
eq = sys.argv[sys.argv.index('--eq') + 1] if '--eq' in sys.argv else 'gamma=0.80:saturation=1.4:contrast=1.06'
out = src[:-4] + '_graded.mp4'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vf', f'eq={eq}', '-c:v', 'libx264', '-crf', '18', '-c:a', 'copy', out],
               check=True)
print(subprocess.run([sys.executable, os.path.join(ROOT, 'research', 'hh_metrics.py'), out], capture_output=True, text=True).stdout)
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', out, '-vf', 'fps=5,scale=45:80', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                     capture_output=True, check=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, 80, 45, 3).astype(np.float32)
lum = F.mean(axis=(1, 2, 3))
per_s = [lum[i * 5:(i + 1) * 5].mean() for i in range(len(lum) // 5)]
print('brightness per second:', ' '.join(f'{i}:{v:.0f}' for i, v in enumerate(per_s)))
print('seconds under 140:', [i for i, v in enumerate(per_s) if v < 140])
d = np.abs(np.diff(F, axis=0)).mean(axis=(1, 2, 3))
still, runs, start = d < 4.0, [], None
for i, s in enumerate(still):
    if s and start is None:
        start = i
    if (not s or i == len(still) - 1) and start is not None:
        if (i - start) * 0.2 >= 0.6:
            runs.append((start * 0.2, i * 0.2))
        start = None
print('near-still stretches >= 0.6 s:', [(round(a, 1), round(b, 1)) for a, b in runs])
