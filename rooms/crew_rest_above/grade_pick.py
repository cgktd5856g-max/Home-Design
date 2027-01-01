#!/usr/bin/env python3
"""Pick the grade's warmth so the final frames land as warm as the tuned preview (the final often reads cooler).

usage: grade_pick.py <final_frames_dir> <preview_frames_dir> [sat] [preview_warm]
Prints the warmth value (0.05-0.10) for mkvideo_png's --grade SAT,WARM,1.0.
"""
import glob, sys
import cv2, numpy as np


def est(files, sat, w):
    v = []
    for f in files:
        im = cv2.imread(f, cv2.IMREAD_REDUCED_COLOR_4).astype(np.float32)
        yl = 0.114 * im[..., 0:1] + 0.587 * im[..., 1:2] + 0.299 * im[..., 2:3]
        im = yl + (im - yl) * sat
        im[..., 2] *= 1 + w; im[..., 0] *= 1 - w
        im = np.clip(im, 0, 255)
        v.append(float((im[..., 2] - im[..., 0]).mean()))
    return float(np.mean(v))


fin = sorted(glob.glob(sys.argv[1] + '/f_*.png'))[::10]
prv = sorted(glob.glob(sys.argv[2] + '/f_*.png'))[::2]
sat = float(sys.argv[3]) if len(sys.argv) > 3 else 1.6
pw = float(sys.argv[4]) if len(sys.argv) > 4 else 0.07
ref = est(prv, sat, pw)
pick = 0.10
for w in np.arange(0.05, 0.1001, 0.005):
    if est(fin, sat, w) >= ref:
        pick = float(w)
        break
print(f'{pick:.3f}')
print(f'preview ref {ref:.1f}, final at pick {est(fin, sat, pick):.1f}', file=sys.stderr)
