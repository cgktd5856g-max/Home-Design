"""The painting on the secret door: an original, abstract landscape (soft hills, a lake and a sky in sage, dusty blue,
butter and white). Drawn from simple shapes with numpy + OpenCV: no figures, signature, letters or known artwork.

usage: paint_art.py <out.png>    (or import make(path))
"""
import os
import sys

import numpy as np


def make(path, w=760, h=1440, seed=7):
    import cv2
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u, v = xx / w, yy / h
    img = np.zeros((h, w, 3), np.float32)                       # RGB 0..1
    # sky: pale dusty blue at the top to near-white at the horizon
    top, hor = np.array([150, 180, 210]) / 255, np.array([246, 244, 236]) / 255
    s = np.clip(v / 0.46, 0, 1)[..., None]
    img[:] = top * (1 - s) + hor * s
    # a butter sun, soft
    d = np.hypot((u - 0.70) * w, (v - 0.20) * h) / w
    img += (np.array([250, 222, 150]) / 255 - img) * np.clip(1.15 - d / 0.085, 0, 1)[..., None] ** 1.6
    # clouds: a few soft white blobs
    for cx, cy, rx, ry in ((0.25, 0.14, 0.20, 0.035), (0.42, 0.10, 0.14, 0.025), (0.82, 0.32, 0.16, 0.03), (0.15, 0.30, 0.12, 0.02)):
        g = np.exp(-(((u - cx) / rx) ** 2 + ((v - cy) / ry) ** 2))
        img += (np.array([252, 252, 250]) / 255 - img) * (0.85 * g)[..., None]

    def hill(base, amp, freq, phase, col, soft=0.004, tilt=0.0):
        nonlocal img
        line = base + tilt * (u - 0.5) + amp * (np.sin(2 * np.pi * (freq * u + phase)) * 0.6
                                               + 0.4 * np.sin(2 * np.pi * (2.3 * freq * u + phase * 1.7)))
        m = np.clip((v - line) / soft, 0, 1)[..., None]
        shade = 1.0 - 0.10 * np.clip((v - line) / 0.25, 0, 1)[..., None]       # a little darker down the slope
        img = img * (1 - m) + (np.array(col) / 255 * shade) * m
    hill(0.44, 0.030, 0.8, 0.10, (196, 208, 196), tilt=-0.03)                   # far hills, hazy
    hill(0.49, 0.040, 0.6, 0.55, (168, 192, 164), tilt=0.04)
    # the lake: dusty blue with a pale reflection band
    lake_top = 0.60
    e = ((u - 0.44) / 0.50) ** 2 + ((v - lake_top - 0.012 * np.sin(u * 9)) / 0.042) ** 2
    m = (e < 1.0).astype(np.float32) * (v > lake_top - 0.018).astype(np.float32)
    m = cv2.GaussianBlur(m, (0, 0), 2.0)[..., None]
    lake_col = np.array([128, 160, 196]) / 255 * (1 - 0.15 * ((v - lake_top) / 0.06)[..., None])
    img = img * (1 - m) + lake_col * m
    refl = np.exp(-(((u - 0.70) / 0.05) ** 2)) * m[..., 0] * 0.5
    img += (np.array([240, 236, 220]) / 255 - img) * refl[..., None]
    hill(0.66, 0.045, 0.5, 0.30, (150, 178, 146), tilt=-0.08)                   # near hills, sage
    hill(0.78, 0.050, 0.42, 0.80, (128, 160, 124), tilt=0.10)
    hill(0.90, 0.035, 0.7, 0.15, (112, 146, 110), tilt=-0.05)
    # a butter meadow band in the foreground
    band = np.clip((v - 0.84 - 0.02 * np.sin(u * 5)) / 0.02, 0, 1) * np.clip((0.90 - 0.02 * np.sin(u * 5) - v) / 0.02, 0, 1) * (0.5 + 0.5 * np.sin(u * 7 + 1.0))
    img += (np.array([230, 210, 140]) / 255 - img) * (0.55 * band)[..., None]
    # painterly touch: brush-stroke noise along x and a canvas weave
    n = rng.normal(0, 1, (h // 6, w // 18)).astype(np.float32)
    n = cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)
    img *= (1 + 0.025 * n)[..., None]
    weave = 0.012 * (np.sin(xx * 1.9) * np.sin(yy * 1.9))
    img *= (1 + weave)[..., None]
    img = np.clip(img, 0, 1)
    out = (img[..., ::-1] * 255).astype(np.uint8)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    cv2.imwrite(path, out)
    return path


if __name__ == '__main__':
    make(sys.argv[1] if len(sys.argv) > 1 else 'painting.png')
