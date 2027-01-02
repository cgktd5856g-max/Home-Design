#!/usr/bin/env python3
"""Encode the Blender frames: the project's per-frame tints (the what-if's cool world, summer and winter), a ramped
gamma lift on any dim stretch, then mkvideo_png.py (grade, punch, sharpen), then a re-encode at a chosen crf with the
audio copied.

usage: encode.py <frames_dir> <fps> <frames.json> <audio.wav> <out.mp4> [--grade S,W,G] [--crf 20] [--target 148]
                 [--size 1080x1920] [--toe 0.0]
"""
import glob
import os
import subprocess
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PIPE = os.path.join(HERE, '..', '..', 'pipeline')
sys.path.insert(0, HERE)
import project as P                                   # noqa: E402  (tint(t) only; nothing is built on import)


def opt(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def apply_tint(im, t):
    a, mul, add, sat = P.tint(t)
    if a <= 1e-3:
        return im
    x = im.astype(np.float32) / 255.0                    # BGR
    g = (0.114 * x[..., 0] + 0.587 * x[..., 1] + 0.299 * x[..., 2])[..., None]
    y = g + (x - g) * sat
    y = y * np.array(mul[::-1], np.float32) + np.array(add[::-1], np.float32)
    y = x + (y - x) * a
    return np.clip(y * 255.0, 0, 255).astype(np.uint8)


def main():
    fdir, fps, fj, audio, out = sys.argv[1:6]
    fpsf = float(fps)
    grade = opt('--grade', '1.30,0.02,1.10')
    crf = opt('--crf', '20')
    target = float(opt('--target', '148'))
    W, H = opt('--size', '1080x1920').split('x')
    toe = float(opt('--toe', '0.0'))
    files = sorted(glob.glob(os.path.join(fdir, 'f_*.png')))
    sat, warm, gam = (float(v) for v in grade.split(','))
    means = []
    for f in files:
        im = cv2.imread(f, cv2.IMREAD_REDUCED_COLOR_4).astype(np.float32)
        im = 255.0 * (np.clip(im, 0, 255) / 255.0) ** (1.0 / gam)
        means.append(float((0.114 * im[..., 0] + 0.587 * im[..., 1] + 0.299 * im[..., 2]).mean()))
    means = np.array(means)
    k = max(1, int(round(fpsf * 0.5)))
    sm = np.convolve(np.pad(means, k, mode='edge'), np.ones(2 * k + 1) / (2 * k + 1), 'valid')
    lift = np.ones(len(files))
    for i, m in enumerate(sm):
        if m < target:
            lift[i] = min(1.28, 1.0 + (target - m) / 120.0)
    lift = np.convolve(np.pad(lift, k, mode='edge'), np.ones(2 * k + 1) / (2 * k + 1), 'valid')
    ldir = fdir.rstrip('/') + '_enc'
    os.makedirs(ldir, exist_ok=True)
    n_l = n_t = 0
    lut = None
    if toe > 0:
        xs = np.arange(256) / 255.0
        lut = np.clip(255.0 * np.interp(xs, [0.0, 0.25, 1.0], [toe, 0.25 + toe * 0.35, 1.0]), 0, 255).astype(np.uint8)
    for i, f in enumerate(files):
        dst = os.path.join(ldir, os.path.basename(f))
        if os.path.lexists(dst):
            os.remove(dst)
        t = i / fpsf
        a = P.tint(t)[0]
        if lift[i] > 1.004 or a > 1e-3 or lut is not None:
            im = cv2.imread(f)
            if lift[i] > 1.004:
                im = np.clip(255.0 * (im.astype(np.float32) / 255.0) ** (1.0 / lift[i]), 0, 255).astype(np.uint8)
                n_l += 1
            if a > 1e-3:
                im = apply_tint(im, t)
                n_t += 1
            if lut is not None:
                im = cv2.LUT(im, lut)
            cv2.imwrite(dst, im)
        else:
            os.symlink(os.path.abspath(f), dst)
    print(f'lifted {n_l}, tinted {n_t} of {len(files)} frames (max gamma {lift.max():.3f})', flush=True)
    tmp = out[:-4] + '_q.mp4'
    subprocess.run([sys.executable, os.path.join(PIPE, 'mkvideo_png.py'), ldir, fps, fj, tmp, W, H, audio,
                    '--grade', grade], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-c:v', 'libx264', '-crf', crf, '-preset', 'medium',
                    '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-c:a', 'copy', out], check=True)
    os.remove(tmp)
    print('wrote', out, os.path.getsize(out) // 1000000, 'MB')


if __name__ == '__main__':
    main()
