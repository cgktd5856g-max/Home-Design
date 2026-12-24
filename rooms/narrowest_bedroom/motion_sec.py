"""Per-second motion (hh_metrics grid: 45x80 every 0.2 s): median change and share of clear changes (>10). usage: motion_sec.py video.mp4"""
import subprocess, sys, numpy as np
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', sys.argv[1], '-vf', 'fps=5,scale=45:80:flags=bilinear', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                     capture_output=True, check=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, 80, 45, 3).astype(np.float32)
d = np.abs(np.diff(F, axis=0)).mean(axis=(1, 2, 3))
for s in range(0, len(d) // 5):
    w = d[s * 5:(s + 1) * 5]
    print(f'{s:2d}s med {np.median(w):5.1f} clear {np.mean(w > 10):.1f} ' + '#' * int(np.median(w)))
