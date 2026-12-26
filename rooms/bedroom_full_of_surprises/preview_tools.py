"""Preview helpers for this room: map the code-renderer preview to the Blender look, then grade it like the final.

    python3 preview_tools.py calib <probe_dir> <blender_test_dir> <out.npy> t1,t2,...    # fit a per-channel quadratic
    python3 preview_tools.py frames <workdir> <calib.npy> <out_png_dir>                  # calibrated PNG frames
    python3 preview_tools.py persec <video.mp4>                                          # grey-luma brightness per second

The PNG frames then go through pipeline/mkvideo_png.py with the final grade, so the preview is measured the way the
final will be. Probe frames use the same post.grade() as the preview frames.
"""
import glob
import json
import os
import subprocess
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'pipeline'))
from post import load_dn, grade, to_bgr8


def calib(probe_dir, bl_dir, out, times):
    j = json.load(open(os.path.join(probe_dir, '..', 'frames.json')))
    xs, ys = [], []
    for t in times:
        r = j['frames'][min(int(round(t * j['fps'])), j['nframes'] - 1)][0]
        a = to_bgr8(grade(load_dn(os.path.join(probe_dir, f'd_{r:04d}.bin'))))
        b = cv2.imread(os.path.join(bl_dir, f'test_{t:.2f}.png'))
        a = cv2.resize(a, (27, 48), interpolation=cv2.INTER_AREA).reshape(-1, 3) / 255.0
        b = cv2.resize(b, (27, 48), interpolation=cv2.INTER_AREA).reshape(-1, 3) / 255.0
        xs.append(a); ys.append(b)
    X, Y = np.concatenate(xs), np.concatenate(ys)
    C = np.array([np.polyfit(X[:, c], Y[:, c], 2) for c in range(3)])
    err = np.abs(np.stack([np.polyval(C[c], X[:, c]) for c in range(3)], 1) - Y).mean() * 255
    print('coeffs (BGR):', C.round(3).tolist(), 'mean abs error', round(err, 1),
          'means before/after/target:', round(X.mean() * 255, 1),
          round(np.stack([np.polyval(C[c], X[:, c]) for c in range(3)], 1).mean() * 255, 1), round(Y.mean() * 255, 1))
    np.save(out, C)


def frames(workdir, cal, outdir):
    C = np.load(cal)
    j = json.load(open(os.path.join(workdir, 'frames.json')))
    os.makedirs(outdir, exist_ok=True)
    lut = np.stack([np.clip(np.polyval(C[c], np.arange(256) / 255.0), 0, 1) * 255 for c in range(3)], 1).astype(np.uint8)
    for f, recs in enumerate(j['frames']):
        hdr = None
        for r in recs:
            h = load_dn(os.path.join(workdir, 'dn_preview', f'd_{r:04d}.bin'))
            hdr = h if hdr is None else hdr + h
        img = to_bgr8(grade(hdr / len(recs)))
        for c in range(3):
            img[..., c] = lut[img[..., c], c]
        cv2.imwrite(os.path.join(outdir, f'f_{f:04d}.png'), img)
    print('wrote', len(j['frames']), 'frames to', outdir)


def persec(video):
    cmd = ['ffmpeg', '-v', 'error', '-i', video, '-vf', 'fps=5,scale=45:80', '-f', 'rawvideo', '-pix_fmt', 'gray', '-']
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    g = np.frombuffer(raw, np.uint8).reshape(-1, 80, 45).astype(np.float32)
    m = g.reshape(len(g), -1).mean(1)
    sec = [m[i:i + 5].mean() for i in range(0, len(m), 5)]
    print('brightness per second:', ' '.join(f'{k}:{v:.0f}' for k, v in enumerate(sec)))
    print('min', round(min(sec), 1), 'at', int(np.argmin(sec)), 's; seconds under 140:', [k for k, v in enumerate(sec) if v < 140])


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'calib':
        calib(sys.argv[2], sys.argv[3], sys.argv[4], [float(t) for t in sys.argv[5].split(',')])
    elif mode == 'frames':
        frames(sys.argv[2], sys.argv[3], sys.argv[4])
    elif mode == 'persec':
        persec(sys.argv[2])
