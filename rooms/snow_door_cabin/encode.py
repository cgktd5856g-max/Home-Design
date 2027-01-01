#!/usr/bin/env python3
"""Encode the Blender frames: a ramped gamma lift on any dim stretch, then mkvideo_png.py (grade, punch, sharpen), then a
re-encode at a chosen crf with the audio copied.

usage: encode.py <frames_dir> <fps> <frames.json> <audio.wav> <out.mp4> [--grade S,W,G] [--crf 20] [--target 148] [--vf FILTER]
    [--window T0,T1,G]  extra gamma lift G over T0-T1 seconds, ramped in and out over 0.4 s
"""
import glob
import os
import subprocess
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PIPE = os.path.join(HERE, '..', '..', 'pipeline')


def opt(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def main():
    fdir, fps, fj, audio, out = sys.argv[1:6]
    grade = opt('--grade', '1.30,0.0,1.10')
    crf = opt('--crf', '20')
    target = float(opt('--target', '148'))
    vf = opt('--vf', None)
    files = sorted(glob.glob(os.path.join(fdir, 'f_*.png')))
    sat, warm, gam = (float(v) for v in grade.split(','))
    means = []
    for f in files:
        im = cv2.imread(f, cv2.IMREAD_REDUCED_COLOR_4).astype(np.float32)
        im = 255.0 * (np.clip(im, 0, 255) / 255.0) ** (1.0 / gam)
        means.append(float((0.114 * im[..., 0] + 0.587 * im[..., 1] + 0.299 * im[..., 2]).mean()))
    means = np.array(means)
    k = max(1, int(round(float(fps) * 0.5)))
    sm = np.convolve(np.pad(means, k, mode='edge'), np.ones(2 * k + 1) / (2 * k + 1), 'valid')
    lift = np.ones(len(files))
    for i, m in enumerate(sm):
        if m < target:
            lift[i] = min(1.28, 1.0 + (target - m) / 120.0)
    lift = np.convolve(np.pad(lift, k, mode='edge'), np.ones(2 * k + 1) / (2 * k + 1), 'valid')
    win = opt('--window', None)
    if win:
        t0, t1, g = (float(v) for v in win.split(','))
        t = (np.arange(len(files)) + 0.5) / float(fps)
        w = np.clip(np.minimum((t - t0) / 0.4, (t1 - t) / 0.4), 0.0, 1.0)
        lift = lift * (1.0 + (g - 1.0) * w)
    ldir = fdir.rstrip('/') + '_lift'
    os.makedirs(ldir, exist_ok=True)
    n_l = 0
    for i, f in enumerate(files):
        dst = os.path.join(ldir, os.path.basename(f))
        if os.path.lexists(dst):
            os.remove(dst)
        if lift[i] > 1.004:
            im = cv2.imread(f).astype(np.float32)
            im = 255.0 * (im / 255.0) ** (1.0 / lift[i])
            cv2.imwrite(dst, np.clip(im, 0, 255).astype(np.uint8))
            n_l += 1
        else:
            os.symlink(os.path.abspath(f), dst)
    print(f'lifted {n_l} of {len(files)} frames (max gamma {lift.max():.3f})', flush=True)
    tmp = out[:-4] + '_q.mp4'
    subprocess.run([sys.executable, os.path.join(PIPE, 'mkvideo_png.py'), ldir, fps, fj, tmp, '1080', '1920', audio,
                    '--grade', grade], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp] + (['-vf', vf] if vf else []) + ['-c:v', 'libx264', '-crf', crf, '-preset', 'medium',
                    '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-c:a', 'copy', out], check=True)
    os.remove(tmp)
    print('wrote', out, os.path.getsize(out) // 1000000, 'MB')


if __name__ == '__main__':
    main()
