#!/usr/bin/env python3
"""Per-second grey-luma brightness, near-still stretches and the black-patch share of an MP4.

usage: bright.py <video.mp4>
"""
import subprocess
import sys

import numpy as np


def main():
    path = sys.argv[1]
    W, H = 90, 160
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vf', f'fps=10,scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3).astype(np.float32)
    y = 0.299 * fr[..., 0] + 0.587 * fr[..., 1] + 0.114 * fr[..., 2]
    per = y.reshape(len(y), -1).mean(1)
    secs = [float(per[i:i + 10].mean()) for i in range(0, len(per), 10)]
    print('per-second brightness:', ' '.join(f'{i}:{v:.0f}' for i, v in enumerate(secs)))
    print('min second: %d at %d s' % (min(secs), int(np.argmin(secs))))
    d = np.abs(np.diff(y, axis=0)).reshape(len(y) - 1, -1).mean(1)
    still = d < 2.0
    runs, s0 = [], None
    for i, v in enumerate(still):
        if v and s0 is None:
            s0 = i
        if (not v or i == len(still) - 1) and s0 is not None:
            if (i - s0) / 10 >= 0.8:
                runs.append((s0 / 10, i / 10))
            s0 = None
    print('near-still stretches (>= 0.8 s):', ', '.join(f'{a:.1f}-{b:.1f}' for a, b in runs) or 'none')
    dark = (y < 12).reshape(len(y), -1).mean(1)
    print('frames with luma<12 over 0.5%%: %d (worst %.2f%%)' % (int((dark > 0.005).sum()), 100 * dark.max()))


if __name__ == '__main__':
    main()
