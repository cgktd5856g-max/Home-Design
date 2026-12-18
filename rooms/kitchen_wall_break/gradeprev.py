"""Map a code-renderer preview to the Blender look (calib.npy: per-channel quadratic fit to Blender test stills), then apply
the final grade (SAT,WARM[,GAMMA] as in mkvideo_png.py). usage: gradeprev.py in.mp4 calib.npy out.mp4 1.35,0.02[,1.0]"""
import subprocess, sys
import numpy as np
src, cal, out, g = sys.argv[1], sys.argv[2], sys.argv[3], [float(v) for v in sys.argv[4].split(',')]
C = np.load(cal)
w, h = [int(v) for v in subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                                       '-of', 'csv=p=0', src], capture_output=True, text=True).stdout.strip().split(',')]
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', '25', '-i', '-',
                        '-i', src, '-map', '0:v', '-map', '1:a?', '-c:a', 'copy', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', out],
                       stdin=subprocess.PIPE)
n = w * h * 3
while True:
    b = dec.stdout.read(n)
    if len(b) < n:
        break
    x = np.frombuffer(b, np.uint8).reshape(h, w, 3).astype(np.float32) / 255
    y = np.stack([C[c][0] * x[..., c] ** 2 + C[c][1] * x[..., c] + C[c][2] for c in range(3)], -1) * 255
    yl = (y @ np.array([0.299, 0.587, 0.114], np.float32))[..., None]
    y = yl + (y - yl) * g[0]
    y[..., 0] *= 1 + g[1]; y[..., 2] *= 1 - g[1]
    if len(g) > 2:
        y = 255.0 * (np.clip(y, 0, 255) / 255.0) ** (1.0 / g[2])
    enc.stdin.write(np.clip(y, 0, 255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait()
print('wrote', out)
