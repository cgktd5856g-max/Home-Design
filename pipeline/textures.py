"""Bake roomkit procedural textures (same maths as pt.cpp) into numpy images for Blender.

All colours are linear RGB. Images are returned as (rows, cols, 3) float32 with row 0 at the BOTTOM
(Blender's image origin), sampled over a rectangle of the material's rest-space plane.
"""
import math

import numpy as np

U = np.uint32


def _pcg(v):
    s = v * U(747796405) + U(2891336453)
    w = ((s >> ((s >> U(28)) + U(4))) ^ s) * U(277803737)
    return (w >> U(22)) ^ w


def _u32(a):
    return np.asarray(a).astype(np.int64).astype(np.uint32)


def hashf(x, y, z):
    with np.errstate(over='ignore'):
        h = (_u32(x) * U(73856093)) ^ (_u32(y) * U(19349663)) ^ (_u32(z) * U(83492791))
        h = _pcg(h)
    return (h >> U(8)).astype(np.float32) * np.float32(1.0 / 16777216.0)


def vnoise(px, py, pz):
    px, py, pz = (np.asarray(a, np.float64) for a in (px, py, pz))
    px, py, pz = np.broadcast_arrays(px, py, pz)
    fx, fy, fz = np.floor(px), np.floor(py), np.floor(pz)
    ix, iy, iz = fx.astype(np.int64), fy.astype(np.int64), fz.astype(np.int64)
    tx, ty, tz = px - fx, py - fy, pz - fz
    tx = tx * tx * (3 - 2 * tx); ty = ty * ty * (3 - 2 * ty); tz = tz * tz * (3 - 2 * tz)
    c000, c100 = hashf(ix, iy, iz), hashf(ix + 1, iy, iz)
    c010, c110 = hashf(ix, iy + 1, iz), hashf(ix + 1, iy + 1, iz)
    c001, c101 = hashf(ix, iy, iz + 1), hashf(ix + 1, iy, iz + 1)
    c011, c111 = hashf(ix, iy + 1, iz + 1), hashf(ix + 1, iy + 1, iz + 1)
    a = c000 + (c100 - c000) * tx; b = c010 + (c110 - c010) * tx
    c = c001 + (c101 - c001) * tx; d = c011 + (c111 - c011) * tx
    e = a + (b - a) * ty; f = c + (d - c) * ty
    return e + (f - e) * tz


def fbm(px, py, pz, octaves):
    a, s, n = 0.5, 0.0, 0.0
    for _ in range(octaves):
        s = s + a * vnoise(px, py, pz); n += a
        px, py, pz = px * 2.03, py * 2.03, pz * 2.03; a *= 0.5
    return s / n


def _plane(rect, axes, fixed, res):
    """rect = (u0, u1, v0, v1) on rest axes (au, av); fixed = (axis, value). Returns x, y, z arrays (rows, cols)."""
    u0, u1, v0, v1 = rect
    nu, nv = res
    uu = u0 + (np.arange(nu) + 0.5) / nu * (u1 - u0)
    vv = v0 + (np.arange(nv) + 0.5) / nv * (v1 - v0)
    V, Uu = np.meshgrid(vv, uu, indexing='ij')           # row = v (bottom first), col = u
    P = [None, None, None]
    P[axes[0]] = Uu; P[axes[1]] = V; P[fixed[0]] = np.full_like(Uu, fixed[1])
    return P


def marble(P, rec):
    c, c2 = rec[1:4], rec[4:7]
    sc, vw, seed, vd = rec[13], rec[14], rec[15], rec[16]
    qx, qy, qz = P[0] * sc + seed * 3.1, P[1] * sc + seed * 1.7, P[2] * sc + seed * 2.3
    w1 = fbm(qx * 0.8, qy * 0.8, qz * 0.8, 5)
    w2 = fbm(qx * 2.4 + 5.2, qy * 2.4 + 1.3, qz * 2.4 + 2.8, 4)
    t = qx * 0.6 + qy * 0.55 + qz * 0.8 + 2.8 * w1 + 0.7 * w2
    v = np.abs(np.sin(t * 1.7))
    thick = vw * (0.25 + 1.0 * fbm(qx * 0.45 + 11, qy * 0.45 + 3, qz * 0.45 + 6, 3))
    ev = np.clip(1 - v / thick, 0, 1)
    vein = np.clip(ev * ev * (3 - 2 * ev) * 1.5, 0, 1)
    t2 = (qy * 0.9 - qx * 0.4 - qz * 0.5) * 1.3 + 2.2 * fbm(qx * 1.5 + 9.1, qy * 1.5 + 4.4, qz * 1.5 + 7.7, 4)
    v2 = np.abs(np.sin(t2 * 2.6))
    vein2 = np.clip(1 - v2 / (vw * 0.22), 0, 1) ** 1.2 * 0.55
    cloud = fbm(qx * 0.7 + 2, qy * 0.7 + 8, qz * 0.7 + 1, 3)
    k = np.clip(np.maximum(vein, vein2) * vd, 0, 1)[..., None]
    base = np.asarray(c)[None, None] * (0.95 + 0.07 * (cloud - 0.5))[..., None]
    return base * (1 - k) + np.asarray(c2)[None, None] * k


def floor_tile(P, rec):
    c, c2, c3 = np.asarray(rec[1:4]), np.asarray(rec[4:7]), np.asarray(rec[20:23])
    ts, fr, gw, dm = rec[13], rec[14], rec[15], rec[16]
    x, y, z = P
    fx, fy = x / ts, y / ts
    ix, iy = np.floor(fx), np.floor(fy)
    rx, ry = fx - ix, fy - iy
    tone = hashf(ix, iy, 31)
    alb = c[None, None] * (0.975 + 0.035 * tone + 0.03 * (fbm(x * 25, y * 25, z * 25, 2) - 0.5))[..., None]
    g = np.minimum(np.minimum(rx, 1 - rx) * ts, np.minimum(ry, 1 - ry) * ts)
    alb = np.where((g < gw * 0.5)[..., None], c[None, None] * 0.84, alb)
    cxn, cyn = np.floor(fx + 0.5), np.floor(fy + 0.5)
    dx, dy = x - cxn * ts, y - cyn * ts
    r, th = np.hypot(dx, dy), np.arctan2(dy, dx)
    rr = fr * (0.20 + 0.80 * np.abs(np.cos(2 * th)) ** 0.6)
    a = ((cxn.astype(np.int64) + cyn.astype(np.int64)) & 1) == 0
    n160 = vnoise(x * 160, y * 160, z * 160)
    fl = np.where(a[..., None], c2[None, None], c3[None, None]) * (0.92 + 0.12 * n160)[..., None]
    fl = np.where((r < fr * 0.15)[..., None], fl * 0.78, fl)
    alb = np.where((r < rr)[..., None], fl, alb)
    d1 = np.abs(x - (ix + 0.5) * ts) + np.abs(y - cyn * ts)
    d2 = np.abs(x - cxn * ts) + np.abs(y - (iy + 0.5) * ts)
    alb = np.where((np.minimum(d1, d2) < dm)[..., None], c3[None, None] * (0.95 + 0.1 * n160)[..., None], alb)
    grout = (g < gw * 0.5).astype(np.float32)
    return alb, grout


def backdrop(P, rec):
    x, z = (P[1] if rec[14] > 0.5 else P[0]), P[2]
    hz = rec[13]
    t = np.clip((z - hz) / 2.2, 0, 1)[..., None]
    dusk = len(rec) > 15 and rec[15] > 0.5          # p[2] = 1: soft lavender-peach evening sky
    if dusk:
        sky = np.array([1.0, 0.78, 0.64]) * (1 - t) + np.array([0.74, 0.70, 0.90]) * t
    else:
        sky = np.array([1.0, 1.0, 1.0]) * (1 - t) + np.array([0.66, 0.78, 1.0]) * t
    col = sky.copy()
    bi = np.floor(x / 0.11)
    bh = 0.06 + 0.34 * hashf(bi, 5, 2) ** 2.2 + 0.10 * vnoise(x * 0.8, 1.0, 2.0)
    col = np.where((z < hz + bh)[..., None], np.array([0.58, 0.65, 0.76]) * 0.9 + sky * 0.1, col)
    bi2 = np.floor((x + 0.05) / 0.19)
    bh2 = 0.02 + 0.20 * hashf(bi2, 9, 4)
    col = np.where((z < hz + bh2)[..., None], np.array([0.44, 0.51, 0.62]) * 0.92 + sky * 0.08, col)
    th = hz - 0.02 + 0.30 * fbm(x * 2.3, 3.0, 1.0, 3) + 0.05 * vnoise(x * 22, 0.0, 5.0)
    s = (0.75 + 0.5 * vnoise(x * 30, z * 30, 2.0))[..., None]
    col = np.where((z < th)[..., None], np.array([0.20, 0.29, 0.21]) * s * 0.9 + sky * 0.1, col)
    if dusk:
        col = np.where((z < hz + bh)[..., None] & ~(z < th)[..., None], col * np.array([0.62, 0.55, 0.70]), col)
    return col


def night(P, rec):
    x, z = (P[1] if rec[14] > 0.5 else P[0]), P[2]
    hz = rec[13]
    t = np.clip((z - hz) / 2.5, 0, 1)[..., None]
    sky = np.array([0.10, 0.12, 0.24]) * (1 - t) + np.array([0.025, 0.035, 0.09]) * t
    sky = sky + np.array([0.20, 0.11, 0.05]) * (np.exp(-np.maximum(z - hz, 0) / 0.35) * 0.6)[..., None]
    col = sky.copy()
    bi = np.floor(x / 0.16)
    bh = 0.10 + 0.55 * hashf(bi, 3, 7) ** 1.8 + 0.08 * vnoise(x * 0.6, 4.0, 1.0)
    inb = z < hz + bh
    wx, wz = x / 0.022, (z - hz) / 0.03
    ix, iz = np.floor(wx), np.floor(wz)
    rx, rz = wx - ix, wz - iz
    lit = (rx > 0.25) & (rx < 0.75) & (rz > 0.3) & (rz < 0.75) & (hashf(ix, iz, bi) > 0.72)
    win = np.array([1.0, 0.72, 0.38]) * (0.6 + 0.6 * hashf(ix, iz, 5))[..., None]
    col = np.where(inb[..., None], np.where(lit[..., None], win, np.array([0.012, 0.014, 0.024])), col)
    bi2 = np.floor((x + 0.07) / 0.26)
    bh2 = 0.03 + 0.22 * hashf(bi2, 11, 2)
    col = np.where((z < hz + bh2)[..., None], np.array([0.006, 0.007, 0.012]), col)
    return col


def planks(P, rec):
    """Floor planks along y (same maths as pt.cpp tex 1). Returns colour and a gap mask for the bump."""
    c, c2 = np.asarray(rec[1:4]), np.asarray(rec[4:7])
    pw, pl = rec[13], rec[14]
    x, y = P[0], P[1]
    fx = x / pw; ix = np.floor(fx); rx = fx - ix
    off = hashf(ix, 7, 1) * pl
    fy = (y + off) / pl; iy = np.floor(fy); ry = fy - iy
    tone, tone2 = hashf(ix, iy, 3), hashf(ix, iy, 11)
    g = fbm(x * 42 + tone * 50, y * 2.4 + tone2 * 20, tone * 9, 4)
    g2 = vnoise(x * 190, y * 11, tone * 10)
    k = (0.74 + 0.40 * tone + 0.30 * (g - 0.5) + 0.10 * (g2 - 0.5))[..., None]
    base = c[None, None] * (1 - tone2 * 0.5)[..., None] + c2[None, None] * (tone2 * 0.5)[..., None]
    alb = base * k
    gap = np.minimum(np.minimum(rx, 1 - rx) * pw, np.minimum(ry, 1 - ry) * pl)
    alb = alb * np.where(gap < 0.0016, 0.40 + 0.60 * gap / 0.0016, 1.0)[..., None]
    return alb, (gap < 0.0012).astype(np.float32)


def bake(tex, rec, rect, axes, fixed, res):
    P = _plane(rect, axes, fixed, res)
    if tex == 11:
        return marble(P, rec), None
    if tex == 1:
        return planks(P, rec)
    if tex == 13:
        return floor_tile(P, rec)
    if tex == 9:
        return backdrop(P, rec), None
    if tex == 16:
        return night(P, rec), None
    raise ValueError(f'no baker for tex {tex}')


# ------------------------------------------------------------------------------------------- realism kit: prints
# Colourful abstract printed patterns for packaging, clothes and book spines. No letters or numbers, ever: only
# shapes. Images tile seamlessly (every shape is drawn wrapped around the edges). Saved as sRGB PNGs in
# .render/assets/gen/ and put on a material with polyhaven.image(mat, path, tile=...).
PRINT_KINDS = ('confetti', 'waves', 'geo', 'stripes', 'dots', 'leaves', 'check', 'spine', 'motif', 'melange')

PALETTES = {
    'snack': [(236, 92, 72), (252, 196, 60), (64, 160, 210), (250, 246, 236), (120, 190, 110)],
    'berry': [(206, 60, 110), (250, 170, 190), (120, 60, 150), (250, 244, 240), (255, 205, 90)],
    'fresh': [(70, 170, 130), (250, 245, 235), (255, 200, 80), (60, 120, 190), (240, 120, 90)],
    'pastel': [(170, 200, 230), (240, 190, 190), (200, 225, 190), (250, 238, 200), (250, 250, 248)],
    'navy': [(40, 60, 110), (240, 240, 236), (220, 90, 80), (120, 160, 210)],
    'earth': [(196, 120, 90), (236, 222, 200), (120, 140, 100), (70, 80, 90), (230, 180, 100)],
    'kids': [(250, 120, 100), (90, 170, 230), (255, 210, 70), (130, 200, 130), (250, 250, 250)],
    'mono': [(230, 230, 228), (60, 62, 68), (160, 162, 166)],
}


def _wrap_draw(img, fn, x, y, px):
    for dx in (-px, 0, px):
        for dy in (-px, 0, px):
            fn(img, x + dx, y + dy)


def make_print(kind, seed=0, palette='snack', px=512, bg=None, path=None):
    """Draw a seamless abstract print. kind in PRINT_KINDS; palette is a PALETTES name or a list of sRGB tuples
    (the first colour is the background unless bg is given). Returns the path of the PNG (cached by its arguments)."""
    import cv2
    import os
    pal = PALETTES.get(palette, palette) if isinstance(palette, str) else palette
    pal = [tuple(int(c) for c in p) for p in pal]
    key = f'{kind}_{palette if isinstance(palette, str) else "c" + str(abs(hash(tuple(pal))) % 10**8)}_{seed}_{px}' + (f'_{bg[0]}-{bg[1]}-{bg[2]}' if bg else '')
    if path is None:
        root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.render', 'assets', 'gen')
        os.makedirs(root, exist_ok=True)
        path = os.path.abspath(os.path.join(root, key + '.png'))
    if os.path.exists(path):
        return path
    rng = np.random.default_rng(seed)
    back = tuple(bg) if bg else pal[0]
    fg_ = [c for c in pal if c != back] or pal
    S = 4                                                 # draw at 4x for clean anti-aliased edges
    W = px * S
    img = np.zeros((W, W, 3), np.uint8); img[:] = back
    pick = lambda: fg_[int(rng.integers(len(fg_)))]
    bgr = lambda c: (int(c[2]), int(c[1]), int(c[0]))
    img[:] = bgr(back)
    if kind == 'confetti':
        for _ in range(70):
            x, y = rng.uniform(0, W, 2); r = rng.uniform(0.02, 0.07) * W; c = bgr(pick())
            a = rng.uniform(0, 180); e = rng.uniform(0.55, 1.0)  # round blobs only: crossing bars can read as letters
            _wrap_draw(img, lambda im, X, Y, r=r, a=a, e=e, c=c: cv2.ellipse(im, (int(X), int(Y)), (int(r), int(r * e)), a, 0, 360, c, -1, cv2.LINE_AA), x, y, W)
    elif kind == 'waves':
        n = int(rng.integers(4, 7)); xs = np.arange(W)
        for i in range(n):
            amp, ph, fr = rng.uniform(0.03, 0.08) * W, rng.uniform(0, 6.28), int(rng.integers(1, 4))
            yc = (i + 0.5) / n * W; th = rng.uniform(0.04, 0.09) * W; c = bgr(pick())
            ys = yc + amp * np.sin(2 * np.pi * fr * xs / W + ph)
            for dy in (-W, 0, W):
                top = np.stack([xs, ys - th / 2 + dy], 1); bot = np.stack([xs[::-1], ys[::-1] + th / 2 + dy], 1)
                cv2.fillPoly(img, [np.concatenate([top, bot]).astype(np.int32)], c, cv2.LINE_AA)
    elif kind == 'geo':
        for _ in range(40):
            x, y = rng.uniform(0, W, 2); r = rng.uniform(0.04, 0.10) * W; c = bgr(pick()); k = int(rng.integers(3))
            a0 = rng.uniform(0, 6.28)
            def shape(im, X, Y, r=r, c=c, k=k, a0=a0):
                if k == 0:
                    pts = np.array([(X + r * math.cos(a0 + j * 2.094), Y + r * math.sin(a0 + j * 2.094)) for j in range(3)])
                    cv2.fillPoly(im, [pts.astype(np.int32)], c, cv2.LINE_AA)
                elif k == 1:
                    cv2.ellipse(im, (int(X), int(Y)), (int(r), int(r)), math.degrees(a0), 0, 180, c, -1, cv2.LINE_AA)
                else:
                    cv2.circle(im, (int(X), int(Y)), int(r * 0.8), c, int(r * 0.25), cv2.LINE_AA)
            _wrap_draw(img, shape, x, y, W)
    elif kind == 'stripes':
        n = int(rng.choice([4, 6, 8])); seq = [pick() for _ in range(n)]; ws = rng.uniform(0.5, 1.5, n); ws = ws / ws.sum() * W
        x0 = 0.0
        for c, w in zip(seq, ws):                          # diagonal stripes that wrap
            for d in (-W, 0, W):
                pts = np.array([(x0 + d, 0), (x0 + w + d, 0), (x0 + w + d + W, W), (x0 + d + W, W)])
                for e in (-W, 0):
                    cv2.fillPoly(img, [(pts + (e, 0)).astype(np.int32)], bgr(c), cv2.LINE_AA)
            x0 += w
    elif kind == 'dots':
        n = int(rng.choice([6, 8])); r = W / n * rng.uniform(0.18, 0.3); c = bgr(pick())
        for i in range(n):
            for j in range(n):
                X = (i + 0.5 * (j % 2)) * W / n; Y = (j + 0.5) * W / n
                _wrap_draw(img, lambda im, X, Y: cv2.circle(im, (int(X), int(Y)), int(r), c, -1, cv2.LINE_AA), X, Y, W)
    elif kind == 'leaves':
        for _ in range(36):
            x, y = rng.uniform(0, W, 2); L = rng.uniform(0.06, 0.13) * W; a = rng.uniform(0, 180); c = bgr(pick())
            _wrap_draw(img, lambda im, X, Y, L=L, a=a, c=c: cv2.ellipse(im, (int(X), int(Y)), (int(L), int(L * 0.38)), a, 0, 360, c, -1, cv2.LINE_AA), x, y, W)
    elif kind == 'check':
        n = int(rng.choice([4, 6, 8])); c1, c2 = bgr(pick()), bgr(pick()); w = W // n
        for i in range(n):
            img[:, i * w:i * w + w // 3] = (np.array(img[:, i * w:i * w + w // 3], float) * 0.4 + np.array(c1) * 0.6).astype(np.uint8)
            img[i * w:i * w + w // 3, :] = (np.array(img[i * w:i * w + w // 3, :], float) * 0.4 + np.array(c2) * 0.6).astype(np.uint8)
    elif kind == 'spine':                                  # a book spine: plain cloth with one or two bands, no text
        c = bgr(pick())
        for k in range(int(rng.integers(1, 3))):
            y = rng.uniform(0.08, 0.3) * W if k == 0 else rng.uniform(0.7, 0.9) * W
            h = rng.uniform(0.02, 0.06) * W
            img[int(y):int(y + h)] = c
    elif kind == 'motif':                                  # one bold abstract graphic in the middle (a T-shirt print)
        cx = cy = W / 2; r = W * 0.22
        c1, c2, c3 = bgr(pick()), bgr(pick()), bgr(pick())
        cv2.circle(img, (int(cx), int(cy)), int(r), c1, -1, cv2.LINE_AA)
        cv2.ellipse(img, (int(cx), int(cy + r * 0.15)), (int(r * 1.25), int(r * 0.45)), 0, 0, 180, c2, -1, cv2.LINE_AA)
        xs = np.linspace(cx - r * 1.3, cx + r * 1.3, 200)
        ys = cy - r * 0.6 + r * 0.12 * np.sin(np.linspace(0, 4 * np.pi, 200))
        cv2.polylines(img, [np.stack([xs, ys], 1).astype(np.int32)], False, c3, int(W * 0.018), cv2.LINE_AA)
    elif kind == 'melange':                                # heathered cotton: fine random speckle of two tones
        n = rng.normal(0, 1, (W // 4, W // 4))
        c2 = np.array(bgr(pick()), float)
        k = np.clip(n * 0.25 + 0.15, 0, 1)[..., None]
        small = (np.array(bgr(back), float) * (1 - k) + c2 * k).astype(np.uint8)
        img = cv2.resize(small, (W, W), interpolation=cv2.INTER_NEAREST)
    im = cv2.resize(img, (px, px), interpolation=cv2.INTER_AREA)
    cv2.imwrite(path, im)
    return path
