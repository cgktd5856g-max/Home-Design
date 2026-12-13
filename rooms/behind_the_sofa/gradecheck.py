"""Grade a preview MP4 like mkvideo_png.py --grade, then report hh_metrics, per-second brightness and near-still stretches.
usage: python3 gradecheck.py <in.mp4> <out_graded.mp4> SAT,WARM[,GAMMA] [audio.wav]"""
import os
import subprocess
import sys

import cv2
import numpy as np

src, dst, g = sys.argv[1], sys.argv[2], tuple(float(v) for v in sys.argv[3].split(','))
audio = sys.argv[4] if len(sys.argv) > 4 else None
cap = cv2.VideoCapture(src)
fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
frames = []
while True:
    ok, f = cap.read()
    if not ok:
        break
    f = f.astype(np.float32)
    yl = (0.114 * f[..., 0] + 0.587 * f[..., 1] + 0.299 * f[..., 2])[..., None]
    f = yl + (f - yl) * g[0]
    f[..., 2] *= 1 + g[1]; f[..., 0] *= 1 - g[1]
    if len(g) > 2:
        f = 255.0 * (np.clip(f, 0, 255) / 255.0) ** (1.0 / g[2])
    frames.append(np.clip(f, 0, 255).astype(np.uint8))
h, w = frames[0].shape[:2]
tmp = dst + '.tmp.mp4'
vw = cv2.VideoWriter(tmp, cv2.VideoWriter_fourcc(*'mp4v'), fps, (w, h))
for f in frames:
    vw.write(f)
vw.release()
cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp]
if audio:
    cmd += ['-i', audio, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-shortest']
cmd += ['-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', dst]
subprocess.run(cmd, check=True)
os.remove(tmp)
here = os.path.dirname(os.path.abspath(__file__))
print(subprocess.run([sys.executable, os.path.join(here, '..', '..', 'research', 'hh_metrics.py'), dst], capture_output=True,
                     text=True).stdout)
lum = np.array([cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).mean() for f in frames])
n = int(len(frames) / fps + 0.999)
print('per-second brightness:', ' '.join(f'{int(s)}:{lum[int(s * fps):int((s + 1) * fps)].mean():.0f}' for s in range(n)))
print('min second:', min(lum[int(s * fps):int((s + 1) * fps)].mean() for s in range(n) if len(lum[int(s * fps):int((s + 1) * fps)])))
small = [cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (45, 80), interpolation=cv2.INTER_AREA).astype(np.float32) for f in frames]
step = int(round(fps * 0.2))
still, run, start = [], 0, 0
for i in range(step, len(small), step):
    d = np.abs(small[i] - small[i - step]).mean()
    if d < 10:
        if run == 0:
            start = (i - step) / fps
        run += 1
    else:
        if run >= 3:
            still.append((round(start, 1), round(run * 0.2, 1)))
        run = 0
if run >= 3:
    still.append((round(start, 1), round(run * 0.2, 1)))
print('near-still stretches >= 0.6 s (start, length):', still)
