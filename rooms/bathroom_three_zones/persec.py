"""Per-second mean brightness (luma) of a video and its near-still stretches. usage: persec.py video.mp4"""
import subprocess, sys, numpy as np
p = sys.argv[1]
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-vf', 'fps=5,scale=45:80', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                     capture_output=True, check=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, 80, 45, 3).astype(np.float32)
Y = F @ np.array([0.299, 0.587, 0.114])
lum = Y.mean(axis=(1, 2))
print('per-second brightness:', ' '.join(f'{int(s)}s:{lum[s*5:(s+1)*5].mean():.0f}' for s in range(len(lum) // 5)))
print('min second:', min(lum[s*5:(s+1)*5].mean() for s in range(len(lum) // 5)))
d = np.abs(np.diff(Y, axis=0)).mean(axis=(1, 2))
still = d < 4.0
runs, cur, start = [], 0, 0
for i, s in enumerate(still):
    if s:
        if cur == 0: start = i
        cur += 1
    else:
        if cur: runs.append((cur * 0.2, start * 0.2)); cur = 0
if cur: runs.append((cur * 0.2, start * 0.2))
print('near-still stretches (s, starting at):', sorted(runs, reverse=True)[:5])
