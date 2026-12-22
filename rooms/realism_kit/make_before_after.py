"""Before/after sheet: for each still, the old frame (left) and the realism-kit frame (right), side by side.
usage: python3 make_before_after.py <old_dir> <new_dir> <out.jpg> t1,t2,..."""
import sys

import cv2
import numpy as np

old, new, out, ts = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4].split(',')
rows = []
for t in ts:
    a, b = (cv2.imread(f'{d}/test_{float(t):.2f}.png') for d in (old, new))
    gap = np.full((a.shape[0], 12, 3), 255, np.uint8)
    rows.append(np.hstack([a, gap, b]))
sep = np.full((12, rows[0].shape[1], 3), 255, np.uint8)
sheet = rows[0]
for r in rows[1:]:
    sheet = np.vstack([sheet, sep, r])
cv2.imwrite(out, sheet, [cv2.IMWRITE_JPEG_QUALITY, 88])
