"""Why Do Train Wires Zigzag? (V17): a narrated explainer, about 41 s, realism kit, outdoors, a cut-block railway.

A floating block of green countryside (48 x 132 m) carries a two-track electric railway running north (+y). Pale-grey
masts stand every 12 m on the outside of each track; each holds the catenary (messenger) wire, the droppers and the
contact wire, which is pulled left and right of the track centre at every mast (the stagger, exaggerated to 0.55 m).
A white train with a dusty-blue stripe runs on the west track; its pantograph carries a dark carbon strip.
0 Hook: low at the wire, the pantograph head sweeps at the lens with a spark; a fast pull up over the zigzag; rewind.
1 The train slides in and stops; the pantograph unfolds and rises to the wire.
2 The carbon strip: a pale-blue outline; the wire slides along it.
3 What-if (cool tint, in the encode): the wire snaps straight, one gold spot rubs, a groove cuts in steps, it catches.
4 Money shot: the masts pop in one by one and the zigzag draws itself in pale blue.
5 The contact point sweeps across the strip; an even pale-blue wear band. The stagger wide.
6 The weights: summer sag, the weight stack drops; winter, it rises.
7 Payoff: the train glides through the countryside; a drifting final wide.

Units: metres. x = east, y = north, z = up; the field is at z = 0.
    ROOM_REST=1 ...   the finished line; the camera steps through the stations (start poses; ROOM_END=1 end poses)
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'pipeline'))
import roomkit as rk
from roomkit import (srgb, mat, add, box, lathe, tube, ellipsoid, T, S, R, about, xform, rect_light, spot_rect)
from animkit import Timeline, c01, eoc, eob, smooth
from camkit import lerp_cam
import figure as fg
try:
    import polyhaven as ph
except Exception:
    ph = None

REST = os.environ.get('ROOM_REST') == '1'
REST_END = os.environ.get('ROOM_END') == '1'
KIT = os.environ.get('NOKIT') != '1'
BLENDER_RUN = 'bpy' in sys.modules

FPS = 25
DUR = 40.8 if not REST else 30.0
BPM = 120.0
CAPTIONS = []                                    # no on-screen text
I4 = np.eye(4)

# ------------------------------------------------------------------------------------------- the line
BX0, BX1, BY0, BY1, BZ = -24.0, 24.0, -66.0, 66.0, -5.0
HDRI = 'kloofendal_48d_partly_cloudy_puresky'
SUN_AZ = 300.0                                   # from the north-west, so the south-looking shots are front-lit
SUN_EL = 52.0
ZB = 0.42                                        # ballast top
Z_RAIL = 0.76                                    # rail head
TX = (-2.25, 2.25)                               # track centres (the train runs on track 0)
MX = (-5.6, 5.6)                                 # mast lines
SPAN = 12.0
MAST_Y = [-60.0 + SPAN * k for k in range(11)]
A_ST = 0.55                                      # the stagger (exaggerated about 2x)
Z_CW = 6.35                                      # contact wire
R_CW = 0.022
Z_MW = 7.55                                      # messenger at the masts
MW_SAG = 0.42
Z_REG = 6.78                                     # registration tube
AX, AY = -5.6, 64.6                              # the tension (weights) mast, north end, west side
YOKE = (-3.5, 62.6, 6.75)
WHEEL = (-5.25, 64.6, 6.95)                      # the pulley centre (wheel in the y-z plane)
WHEEL_R = 0.34
W_Z0 = 3.2                                       # the weight stack's top at rest


def sst(u):
    u = np.clip(u, 0.0, 1.0)
    return u * u * (3 - 2 * u)


def sgn(k):
    return 1.0 if k % 2 == 0 else -1.0


def wire_x(trk, y, a=1.0):
    """The contact wire's x at y (piecewise linear between masts; a scales the stagger)."""
    tx = TX[trk]
    ys = [MAST_Y[0] - SPAN] + MAST_Y + [MAST_Y[-1] + SPAN]
    xs = [tx + A_ST * a * sgn(k) for k in range(-1, 12)]
    return float(np.interp(y, ys, xs))


def terrain(x, y):
    """Flat fields with a gentle swell away from the line."""
    x = np.asarray(x, float); y = np.asarray(y, float)
    far = sst((np.abs(x) - 11.0) / 10.0)
    return far * (0.35 * np.sin(x / 5.0 + 1.3) * np.cos(y / 9.0) + 0.25 * np.sin(y / 13.0 + 0.4) + 0.2)


# ------------------------------------------------------------------------------------------- mesh helpers
def gtri(V, Nn=None):
    V = np.asarray(V, float)
    if Nn is None:
        du = np.gradient(V, axis=0); dv = np.gradient(V, axis=1)
        Nn = np.cross(du, dv)
        Nn /= (np.linalg.norm(Nn, axis=2, keepdims=True) + 1e-12)
    a, b, c, d = V[:-1, :-1], V[1:, :-1], V[1:, 1:], V[:-1, 1:]
    na, nb, nc, nd = Nn[:-1, :-1], Nn[1:, :-1], Nn[1:, 1:], Nn[:-1, 1:]
    P = np.concatenate([np.stack([a, b, c], 2).reshape(-1, 3, 3), np.stack([a, c, d], 2).reshape(-1, 3, 3)])
    N = np.concatenate([np.stack([na, nb, nc], 2).reshape(-1, 3, 3), np.stack([na, nc, nd], 2).reshape(-1, 3, 3)])
    return P, N


def oriented(PN, want):
    P, N = PN
    want = np.array(want, float)
    fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    flip = (fn @ want) < 0
    P = P.copy(); P[flip] = P[flip][:, [0, 2, 1]]
    N = np.tile(want / np.linalg.norm(want), (len(P), 3, 1))
    return P, N


def flat(P):
    fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    fn /= (np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12)
    return P, np.repeat(fn[:, None, :], 3, axis=1)


def quad(a, b, c, d, n):
    return oriented((np.array([[a, b, c], [a, c, d]], float), None), n)


def cat(parts):
    parts = [p for p in parts if p is not None and len(p[0])]
    return np.concatenate([p[0] for p in parts]), np.concatenate([p[1] for p in parts])


def seg_M(p0, p1):
    """Matrix taking a unit segment along local +y (0..1) to the segment p0 -> p1 in the x-y plane (z kept)."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    th = math.atan2(-dx, dy)
    return T(p0[0], p0[1], 0.0) @ R('z', th) @ S(1.0, L, 1.0)


def segx_M(p0, p1, grow=1.0):
    """Matrix taking a unit segment along local +x (0..1) to p0 -> p1 in the x-z plane (y = p0's y)."""
    dx, dz = p1[0] - p0[0], p1[2] - p0[2]
    L = math.hypot(dx, dz)
    th = math.atan2(dz, dx)
    return T(*p0) @ R('y', -th) @ S(max(L * grow, 1e-4), 1.0, 1.0)


# ------------------------------------------------------------------------------------------- materials
DUSTY = (112, 140, 168)
LEAF = (64, 114, 50)


def materials():
    mat('grass', tex=3, col=srgb(116, 170, 82), p=(0.10,))
    mat('grass2', tex=3, col=srgb(128, 178, 88), p=(0.10,))
    mat('path', tex=3, col=srgb(222, 212, 190), p=(0.08,))
    mat('ballast', tex=3, col=srgb(196, 194, 188), p=(0.2,))
    mat('sleeper', col=srgb(214, 212, 206), rough=0.8)
    mat('rail', col=srgb(150, 148, 146), rough=0.35, f0=0.4, glossy=True)
    mat('railtop', col=srgb(214, 216, 220), rough=0.15, f0=0.6, glossy=True)
    mat('soil', tex=3, col=srgb(186, 172, 150), p=(0.06,))
    mat('rock_g', tex=3, col=srgb(200, 202, 200), p=(0.08,))
    mat('rock_s', tex=3, col=srgb(224, 214, 190), p=(0.06,))
    mat('base', col=srgb(150, 184, 118), rough=0.9, emis=(0.05, 0.08, 0.035))
    mat('field2', col=srgb(170, 196, 126), rough=0.9, emis=(0.07, 0.10, 0.04))
    mat('field3', col=srgb(132, 172, 104), rough=0.9, emis=(0.04, 0.07, 0.03))
    mat('mast', col=srgb(206, 210, 214), rough=0.45, f0=0.05, glossy=True)
    mat('mastd', col=srgb(170, 176, 182), rough=0.45, f0=0.08, glossy=True)
    mat('insul', col=srgb(232, 234, 236), rough=0.25, f0=0.05, glossy=True)
    mat('cw', col=srgb(92, 88, 84), rough=0.38, f0=0.35, glossy=True)          # contact and messenger wires
    mat('drop', col=srgb(96, 100, 106), rough=0.3, f0=0.4, glossy=True)
    mat('trace', col=srgb(170, 214, 250), rough=0.5, emis=(1.1, 2.2, 3.6))    # the zigzag's pale-blue x-ray line
    mat('train_w', col=srgb(246, 246, 246), rough=0.18, f0=0.05, glossy=True)
    mat('train_r', col=srgb(204, 208, 212), rough=0.4, f0=0.05, glossy=True)
    mat('train_b', col=srgb(*DUSTY), rough=0.25, f0=0.05, glossy=True)
    mat('train_u', col=srgb(92, 96, 102), rough=0.6)
    mat('win', col=srgb(84, 104, 122), rough=0.08, f0=0.06, glossy=True)
    mat('cab', col=srgb(60, 76, 92), rough=0.05, f0=0.08, glossy=True)
    mat('lamp', col=srgb(255, 252, 244), rough=0.3, emis=(6.0, 6.0, 5.6))
    mat('bell', col=srgb(120, 124, 130), rough=0.7)
    mat('wheel', col=srgb(110, 112, 116), rough=0.35, f0=0.4, glossy=True)
    mat('pant', col=srgb(168, 174, 182), rough=0.35, f0=0.1, glossy=True)
    mat('carbon', col=srgb(58, 60, 64), rough=0.6)
    mat('outline', col=srgb(170, 220, 255), rough=0.5, emis=(1.4, 2.8, 4.4))
    mat('cglow', col=srgb(236, 246, 255), rough=0.5, emis=(4.0, 4.8, 6.0))
    mat('gspot', col=srgb(250, 214, 140), rough=0.5, emis=(1.5, 1.0, 0.3))
    mat('ctrl', col=srgb(250, 246, 236), rough=0.5, emis=(1.4, 1.35, 1.2))
    mat('wear', col=srgb(170, 214, 250), rough=0.5, emis=(0.9, 1.8, 3.0))
    mat('spark', col=srgb(236, 246, 255), rough=0.5, emis=(14.0, 16.0, 20.0))
    mat('weight', col=srgb(212, 212, 208), rough=0.7)
    mat('rope', col=srgb(88, 92, 98), rough=0.4, f0=0.3, glossy=True)
    mat('trunk', col=srgb(118, 100, 84), rough=0.85)
    mat('leaf', col=srgb(*LEAF), rough=0.8)
    mat('leaf2', col=srgb(74, 124, 56), rough=0.8)
    mat('leaf3', col=srgb(84, 130, 60), rough=0.8)
    mat('hedge', col=srgb(70, 118, 56), rough=0.85)
    mat('fence', col=srgb(206, 184, 150), rough=0.7)
    mat('wall_w', col=srgb(244, 244, 242), rough=0.7)
    mat('roof', col=srgb(190, 196, 202), rough=0.6)
    mat('roof_b', col=srgb(146, 166, 188), rough=0.6)
    mat('winoff', col=srgb(150, 170, 184), rough=0.08, f0=0.06, glossy=True)
    mat('hill', col=srgb(120, 160, 100), rough=0.9, emis=(0.05, 0.09, 0.04))
    mat('hill2', col=srgb(134, 168, 130), rough=0.9, emis=(0.06, 0.10, 0.06))
    mat('hill3', col=srgb(150, 172, 170), rough=0.9, emis=(0.08, 0.11, 0.11))
    mat('plateau', col=srgb(128, 170, 96), rough=0.9, emis=(0.04, 0.08, 0.03))
    mat('sky', col=(0, 0, 0), emis=(0.78, 0.86, 0.98))
    mat('vest', col=srgb(214, 226, 92), rough=0.7)


def window_png():
    """The side windows: pale pillars, glass with a sky-reflection gradient and soft passenger silhouettes (no text)."""
    import cv2
    d = os.path.join(HERE, '..', '..', '.render', 'train_wires_zigzag', 'tex')
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, 'windows.png')
    W, H = 1200, 250                                     # 4.0 m x 0.83 m
    rng = np.random.default_rng(5)
    img = np.zeros((H, W, 3), np.float32)
    v = np.linspace(0, 1, H)[:, None]
    glass = np.array([150, 128, 104], np.float32) * (1 - v[..., None]) + np.array([118, 98, 80], np.float32) * v[..., None]   # BGR
    img[:] = glass
    sil = np.zeros((H, W), np.float32)
    for k in range(7):
        cx = rng.uniform(40, W - 40); hy = rng.uniform(0.38, 0.48) * H
        cv2.ellipse(sil, (int(cx), int(hy)), (26, 32), 0, 0, 360, 1.0, -1)
        cv2.ellipse(sil, (int(cx), int(hy + 95)), (62, 60), 0, 180, 360, 1.0, -1)
        cv2.rectangle(sil, (int(cx - 62), int(hy + 95)), (int(cx + 62), H), 1.0, -1)
    sil = cv2.GaussianBlur(sil, (0, 0), 9)
    img = img * (1 - 0.32 * sil[..., None])
    # a diagonal sheen of reflected sky
    yy, xx = np.mgrid[0:H, 0:W]
    sheen = np.clip(1 - np.abs(((xx * 0.35 + yy) % 520) - 140) / 90.0, 0, 1) * 0.18
    img = img + sheen[..., None] * 255
    # pillars and a frame (pale, like the body)
    frame = np.zeros((H, W), bool)
    for x0 in (0, 600):
        frame[:, x0:x0 + 60] = True
    frame[:14, :] = True; frame[-14:, :] = True
    img[frame] = (238, 240, 240)
    edge = cv2.dilate(frame.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    img[edge & ~frame] = (70, 74, 78)
    cv2.imwrite(p, np.clip(img, 0, 255).astype(np.uint8))
    return p


def kit_looks():
    if ph is None or not KIT:
        return
    ph.image('win', window_png(), tile=(4.0, 0.83), rough=0.12, centre=(0.0, Z_FLOOR + 1.465))
    for m, c in (('grass', (116, 168, 82)), ('grass2', (128, 178, 88))):
        ph.texture(m, 'grass_ground', tile=3.0, tint=srgb(*c), tint_amount=0.6, detail=0.7, rough=0.95)
    ph.texture('ballast', 'gravel_stones', tile=1.2, tint=srgb(198, 196, 190), tint_amount=0.85, detail=0.9, normal=1.4)
    ph.texture('sleeper', 'concrete_floor_02', tile=1.4, tint=srgb(214, 212, 206), tint_amount=0.9, detail=0.55, normal=0.8)
    ph.texture('path', 'coast_sand_03', tile=2.0, tint=srgb(222, 212, 190), tint_amount=0.85, detail=0.5)
    ph.texture('rock_g', 'gray_rocks', tile=3.0, tint=srgb(200, 202, 200), tint_amount=0.85, detail=0.55)
    ph.texture('rock_s', 'coast_sand_03', tile=3.0, tint=srgb(226, 216, 192), tint_amount=0.85, detail=0.55)
    ph.texture('soil', 'brown_mud_dry', tile=2.0, tint=srgb(186, 172, 150), tint_amount=0.85, detail=0.5)
    ph.texture('weight', 'concrete_floor_02', tile=0.8, tint=srgb(212, 212, 208), tint_amount=0.9, detail=0.6, normal=0.9)
    ph.texture('fence', 'oak_veneer_01', tile=0.9, tint=srgb(206, 184, 150), tint_amount=0.85, rough=0.85, normal=0.6, grain=2)
    ph.texture('wall_w', 'white_plaster_02', tile=2.0, tint=srgb(244, 244, 242), tint_amount=0.95, detail=0.18)
    ph.texture('carbon', 'concrete_floor_02', tile=0.5, tint=srgb(58, 60, 64), tint_amount=0.9, detail=0.35, normal=0.7)
    ph.shade('train_w', coat=0.6)
    ph.shade('train_b', coat=0.6)


# ------------------------------------------------------------------------------------------- the block
STRATA = [(BZ - 1, -3.4, 'rock_g'), (-3.4, -1.8, 'rock_s'), (-1.8, -0.5, 'rock_g')]


def build_ground():
    g = 0.5
    xs = np.arange(BX0, BX1 + 1e-6, g); ys = np.arange(BY0, BY1 + 1e-6, g)
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    Z = terrain(X, Y)
    emb = (np.abs(X) < 7.6)                                      # the track bed is its own mesh
    Z = np.where(emb, 0.0, Z)
    V = np.stack([X, Y, Z], -1)
    gx, gy = np.gradient(Z, g, g)
    Nn = np.stack([-gx, -gy, np.ones_like(Z)], -1); Nn /= np.linalg.norm(Nn, axis=2, keepdims=True)
    P, N = gtri(V, Nn)
    cx = 0.5 * (X[:-1, :-1] + X[1:, 1:]).reshape(-1); cy = 0.5 * (Y[:-1, :-1] + Y[1:, 1:]).reshape(-1)
    cx2, cy2 = np.concatenate([cx, cx]), np.concatenate([cy, cy])
    keep = np.abs(cx2) > 7.55
    pathm = (np.abs(cx2 - 10.6) < 0.9)
    g2 = (np.sin(cx2 / 3.2 + 0.5) + 0.35 * np.sin(cy2 / 7.0)) > 0.55
    for sel, m in ((keep & pathm, 'path'), (keep & ~pathm & ~g2, 'grass'), (keep & ~pathm & g2, 'grass2')):
        add('terr', (P[sel], N[sel]), m)
    # the track bed: grass verge strips, the ballast shoulders
    for x0, x1 in ((-7.5, -5.9), (5.9, 7.5)):
        add('terr', quad((x0, BY0, 0), (x1, BY0, 0), (x1, BY1, 0), (x0, BY1, 0), (0, 0, 1)), 'grass2')
    prof = [(-5.9, 0.0), (-4.7, ZB), (4.7, ZB), (5.9, 0.0)]
    for (xa, za), (xb, zb) in zip(prof, prof[1:]):
        n = np.array([-(zb - za), 0.0, xb - xa]); n /= np.linalg.norm(n)
        add('terr', quad((xa, BY0, za), (xb, BY0, zb), (xb, BY1, zb), (xa, BY1, za), tuple(n)), 'ballast')

    def face(line, normal):
        (xa, ya), (xb, yb) = line
        n = int(round(max(abs(xb - xa), abs(yb - ya)) / g)) + 1
        lx = np.linspace(xa, xb, n); ly = np.linspace(ya, yb, n)
        zt = np.where(np.abs(lx) < 7.6, 0.0, terrain(lx, ly))
        if abs(normal[1]) > 0.5:                                  # the ballast shoulder on the north and south faces
            zt = np.maximum(zt, np.interp(lx, [-5.9, -4.7, 4.7, 5.9], [0.0, ZB, ZB, 0.0]))
        top_soil = zt - 0.45
        for z0, z1, m in STRATA:
            lo = np.clip(np.full(n, z0), BZ, top_soil); hi = np.clip(np.full(n, z1), BZ, top_soil)
            if np.all(hi - lo < 1e-3):
                continue
            Vf = np.zeros((n, 2, 3)); Vf[:, 0] = np.stack([lx, ly, lo], 1); Vf[:, 1] = np.stack([lx, ly, hi], 1)
            add('cut', oriented(gtri(Vf), normal), m)
        Vf = np.zeros((n, 2, 3)); Vf[:, 0] = np.stack([lx, ly, top_soil], 1); Vf[:, 1] = np.stack([lx, ly, zt], 1)
        add('cut', oriented(gtri(Vf), normal), 'soil')
    face(((BX0, BY0), (BX1, BY0)), (0, -1, 0))
    face(((BX0, BY1), (BX1, BY1)), (0, 1, 0))
    face(((BX0, BY0), (BX0, BY1)), (-1, 0, 0))
    face(((BX1, BY0), (BX1, BY1)), (1, 0, 0))
    add('cut', quad((BX0, BY0, BZ), (BX1, BY0, BZ), (BX1, BY1, BZ), (BX0, BY1, BZ), (0, 0, -1)), 'rock_g')
    add('base', quad((-3000, -3000, BZ - 14), (3000, -3000, BZ - 14), (3000, 3000, BZ - 14), (-3000, 3000, BZ - 14), (0, 0, 1)), 'base')
    rng = np.random.default_rng(8)
    fp = {'field2': [], 'field3': []}
    for i in range(-6, 6):
        for j in range(-6, 6):
            r = rng.random()
            if r < 0.45:
                continue
            x0, y0 = i * 70.0 + rng.uniform(-6, 6), j * 70.0 + rng.uniform(-6, 6)
            fp['field2' if r < 0.72 else 'field3'].append(quad((x0 + 2, y0 + 2, BZ - 13.98), (x0 + 66, y0 + 2, BZ - 13.98),
                                                               (x0 + 66, y0 + 66, BZ - 13.98), (x0 + 2, y0 + 66, BZ - 13.98), (0, 0, 1)))
    for m_, lst in fp.items():
        add('base', cat(lst), m_)


def build_track():
    sl, rl, rt = [], [], []
    for tx in TX:
        y = BY0 + 0.35
        while y < BY1 - 0.3:
            sl.append(box(tx - 1.25, y - 0.13, ZB - 0.04, tx + 1.25, y + 0.13, 0.60))
            y += 0.65
        for s in (-1, 1):
            xr = tx + s * 0.7175
            rl.append(box(xr - 0.07, BY0 + 0.02, 0.60, xr + 0.07, BY1 - 0.02, 0.625))      # foot
            rl.append(box(xr - 0.022, BY0 + 0.02, 0.625, xr + 0.022, BY1 - 0.02, 0.725))   # web
            rt.append(box(xr - 0.036, BY0 + 0.02, 0.725, xr + 0.036, BY1 - 0.02, Z_RAIL))  # head
    add('track', cat(sl), 'sleeper')
    add('track', cat(rl), 'rail')
    add('track', cat(rt), 'railtop')


# ------------------------------------------------------------------------------------------- masts and wires
def mast_geo(trk, k):
    """One mast with its cantilever, built in place (the pop scales it from its foot)."""
    xm = MX[trk]; y = MAST_Y[k]
    tx = TX[trk]
    inw = 1.0 if xm < 0 else -1.0                              # towards the track
    parts_m, parts_d, parts_i = [], [], []
    # an H-section pole: two flanges and a web (butting, not overlapping)
    fl, wd = 0.16, 0.26
    x0 = xm - 0.13
    parts_m.append(box(x0, y - fl, ZB, x0 + 0.03, y + fl, 8.35))
    parts_m.append(box(x0 + 0.23, y - fl, ZB, x0 + 0.26, y + fl, 8.35))
    parts_m.append(box(x0 + 0.03, y - 0.012, ZB, x0 + 0.23, y + 0.012, 8.35))
    parts_d.append(box(xm - 0.24, y - 0.24, ZB - 0.05, xm + 0.24, y + 0.24, ZB + 0.16))   # the foot plate
    # the cantilever: a top tube (messenger support), a registration tube, a diagonal stay
    x_face = xm + inw * 0.14
    x_far = tx - inw * 1.05
    parts_m.append(tube([(x_face, y, Z_MW + 0.10), (x_far, y, Z_MW + 0.10)], 0.045, n=10))
    parts_m.append(tube([(x_face, y, Z_REG), (x_far, y, Z_REG)], 0.04, n=10))
    parts_m.append(tube([(x_face, y, Z_REG + 0.02), (tx - inw * 0.2, y, Z_MW + 0.08)], 0.03, n=8, caps=False))
    parts_m.append(tube([(x_far, y, Z_REG - 0.02), (x_far, y, Z_MW + 0.12)], 0.028, n=8))
    # insulators (ribbed discs) near the mast
    for zc in (Z_MW + 0.10, Z_REG):
        for q in range(4):
            xc = x_face + inw * (0.18 + 0.06 * q)
            P, N = lathe([(0.0, -0.02), (0.07, -0.015), (0.07, 0.015), (0.0, 0.02)], n=12)
            parts_i.append(xform((P, N), T(xc, y, zc) @ R('y', math.pi / 2)))
    # the messenger clamp on the top tube
    return cat(parts_m), cat(parts_d), cat(parts_i)


def span_ends(trk, k, a=1.0):
    """Span k runs from mast k to mast k + 1 (k = -1: from the south edge; the last: to the north edge or the yoke)."""
    y0 = BY0 + 0.05 if k < 0 else MAST_Y[k]
    if k + 1 < len(MAST_Y):
        y1 = MAST_Y[k + 1]
        x1 = wire_x(trk, y1, a)
    elif trk == 0:
        return (wire_x(trk, y0, a), y0), (YOKE[0], YOKE[1]), True
    else:
        y1 = BY1 - 0.05
        x1 = wire_x(trk, y1, a)
    return (wire_x(trk, y0, a), y0), (x1, y1), False


def span_geo(to_yoke=False, sag=0.0, ndrop=5):
    """A span in the unit frame (local y 0..1 along the span): contact wire, messenger, droppers."""
    n = 24
    u = np.linspace(0.0, 1.0, n)
    if to_yoke:                                                  # the anchor run: both wires converge on the yoke
        zc = Z_CW + (YOKE[2] - Z_CW) * sst(u * 1.2 - 0.2) - sag * 0.8 * np.sin(np.pi * u)
        zm = Z_MW + (YOKE[2] + 0.05 - Z_MW) * sst(u * 1.2 - 0.2) - MW_SAG * 0.6 * np.sin(np.pi * u) * (1 - u)
    else:
        zc = Z_CW - sag * np.sin(np.pi * u)
        zm = Z_MW - MW_SAG * 4 * u * (1 - u) - 0.6 * sag * np.sin(np.pi * u)
    cw = tube([(0.0, a, b) for a, b in zip(u, zc)], R_CW, n=8, caps=False)
    mw = tube([(0.0, a, b) for a, b in zip(u, zm)], 0.022, n=7, caps=False)
    drops = []
    for j in range(ndrop):
        uj = (j + 0.5) / ndrop
        if to_yoke and uj > 0.55:
            continue
        zcj = float(np.interp(uj, u, zc)); zmj = float(np.interp(uj, u, zm))
        drops.append(box(-0.006, uj - 0.002, zcj + R_CW * 0.6, 0.006, uj + 0.002, zmj - 0.01))
    return cw, mw, cat(drops) if drops else None


def build_wires():
    for trk in (0, 1):
        for k in range(11):
            m, d, i = mast_geo(trk, k)
            add(f'mast{trk}_{k}', m, 'mast')
            add(f'mast{trk}_{k}', d, 'mastd')
            add(f'mast{trk}_{k}', i, 'insul')
            # the steady arm (unit segment along local x)
            add(f'sa{trk}_{k}', tube([(0.0, 0.0, 0.0), (1.0, 0.0, 0.0)], 0.018, n=8), 'mastd')
            add(f'sa{trk}_{k}', box(0.96, -0.03, -0.03, 1.02, 0.03, 0.02), 'mastd')
        for k in range(-1, 11):
            (_, _), (_, _), yoke = span_ends(trk, k)
            cw, mw, dr = span_geo(to_yoke=yoke)
            nm = f'span{trk}_{k}'
            add(nm, cw, 'cw'); add(nm, mw, 'cw')
            if dr is not None:
                add(nm, dr, 'drop')
            add(f'trace{trk}_{k}', tube([(0.0, 0.0, Z_CW), (0.0, 1.0, Z_CW)], 0.11, n=8), 'trace')
    for yy in np.arange(BY0 + 0.5, BY1 - 0.5, 1.6):
        add('ctr', tube([(TX[0], yy, Z_CW - 0.6), (TX[0], yy + 0.8, Z_CW - 0.6)], 0.05, n=6), 'ctrl')
    # summer sag stages for the last span of the train track and the anchor run
    for j, s in enumerate((0.25, 0.50, 0.80)):
        cw, mw, dr = span_geo(sag=s)
        add(f'sag9_{j}', cw, 'cw'); add(f'sag9_{j}', mw, 'cw'); add(f'sag9_{j}', dr, 'drop')
        (x0, y0), (x1, y1), _ = span_ends(0, 10)
        u = np.linspace(0.0, 1.0, 20)
        xs = x0 + (x1 - x0) * u; ys = y0 + (y1 - y0) * u
        zc = Z_CW + (YOKE[2] - Z_CW) * sst(u * 1.2 - 0.2) - s * 0.45 * np.sin(np.pi * u)
        zm = Z_MW + (YOKE[2] + 0.05 - Z_MW) * sst(u * 1.2 - 0.2) - 0.6 * s * np.sin(np.pi * u)
        add(f'sagy_{j}', tube(list(zip(xs, ys, zc)), R_CW, n=8, caps=False), 'cw')
        add(f'sagy_{j}', tube(list(zip(xs, ys, zm)), 0.022, n=7, caps=False), 'cw')


def build_anchor():
    """The tension mast: a pole, the pulley wheel, the rope and the weight stack."""
    x0 = AX - 0.15
    add('amast', box(x0, AY - 0.17, ZB, x0 + 0.30, AY + 0.17, 8.0), 'mast')
    add('amast', box(AX - 0.26, AY - 0.26, ZB - 0.05, AX + 0.26, AY + 0.26, ZB + 0.16), 'mastd')
    add('amast', tube([(AX + 0.15, AY, WHEEL[2]), (WHEEL[0] + 0.05, AY, WHEEL[2])], 0.035, n=8), 'mastd')     # axle arm
    # the tension wire from the yoke to the top of the wheel
    add('amast', tube([YOKE, (WHEEL[0], WHEEL[1] - 0.02, WHEEL[2] + WHEEL_R)], 0.02, n=7), 'rope')
    add('amast', ellipsoid(YOKE, (0.09, 0.09, 0.09), 8), 'mastd')
    # the guide rod the weights ride on
    add('amast', tube([(WHEEL[0], AY + WHEEL_R, 1.0), (WHEEL[0], AY + WHEEL_R, WHEEL[2] - 0.2)], 0.018, n=6), 'mastd')
    # the wheel: a grooved disc in the y-z plane with spokes (spins about x)
    prof = [(0.0, -0.045), (WHEEL_R * 0.35, -0.045), (WHEEL_R * 0.38, -0.025), (WHEEL_R * 0.92, -0.025), (WHEEL_R, -0.05),
            (WHEEL_R * 0.94, 0.0), (WHEEL_R, 0.05), (WHEEL_R * 0.92, 0.025), (WHEEL_R * 0.38, 0.025), (WHEEL_R * 0.35, 0.045), (0.0, 0.045)]
    P, N = lathe(prof, n=28)
    add('wheel', xform((P, N), T(*WHEEL) @ R('y', math.pi / 2)), 'mast')
    for q in range(4):
        a = q * math.pi / 4
        p0 = np.array(WHEEL) + np.array([0.05, 0.0, 0.0])
        d = np.array([0.0, math.cos(a), math.sin(a)]) * WHEEL_R * 0.88
        add('wheel', tube([tuple(p0 - d), tuple(p0 + d)], 0.016, n=6), 'mastd')
    add('wheel', box(WHEEL[0] + 0.02, WHEEL[1] - 0.05, WHEEL[2] + WHEEL_R * 0.55, WHEEL[0] + 0.08, WHEEL[1] + 0.05,
                     WHEEL[2] + WHEEL_R * 0.7), 'train_b')                                 # a marker so the spin reads
    # the weight stack: round concrete discs on a rod, hanging from the rope
    wx, wy = WHEEL[0], AY + WHEEL_R
    parts = []
    for q in range(7):
        z1 = W_Z0 - 0.02 - 0.19 * q
        parts.append(lathe([(0.0, z1 - 0.17), (0.22, z1 - 0.17), (0.24, z1 - 0.15), (0.24, z1 - 0.02), (0.22, z1), (0.0, z1)],
                           n=20, c=(wx, wy)))
    add('weights', cat(parts), 'weight')
    add('weights', tube([(wx, wy, W_Z0 - 1.40), (wx, wy, W_Z0 + 0.18)], 0.025, n=6), 'mastd')
    add('weights', ellipsoid((wx, wy, W_Z0 + 0.2), (0.05, 0.05, 0.05), 6), 'mastd')
    # the rope from the wheel's far side down to the stack (unit length, stretched by the timeline)
    add('rope', tube([(wx, wy, 0.0), (wx, wy, 1.0)], 0.016, n=6, caps=False), 'rope')


# ------------------------------------------------------------------------------------------- the train
TRAIN_HW = 1.45
Z_FLOOR = Z_RAIL + 1.12
Z_ROOF = Z_RAIL + 3.95
CARS = [(-6.6, 9.4, 'front'), (-23.0, -6.9, None), (-39.6, -23.3, 'rear')]
NOSE = 4.2
HINGE = (TX[0], 0.0, Z_ROOF + 0.30)
ARM_L = 1.55
HEAD_OFF = 0.10                                  # head pivot above the hinge at rest
STRIP_TOP = 0.11                                 # the strip's top above the head pivot


def ring_pts():
    """The car body cross-section (x, z) around the body, anticlockwise from the bottom centre, with band edges as
    vertices so the stripe and the windows are exact faces (no coplanar overlays)."""
    hw = TRAIN_HW
    pts = [(0.0, Z_FLOOR - 0.05)]
    pts.append((hw - 0.18, Z_FLOOR - 0.05))
    for a in np.linspace(-math.pi / 2, 0.0, 4)[1:]:
        pts.append((hw - 0.18 + 0.18 * math.cos(a), Z_FLOOR + 0.13 + 0.18 * math.sin(a)))
    for z in (Z_FLOOR + 0.42, Z_FLOOR + 0.68, Z_FLOOR + 1.05, Z_FLOOR + 1.88, Z_FLOOR + 2.22):
        pts.append((hw, z))
    rc = 0.62
    for a in np.linspace(0.0, math.pi / 2, 6)[1:]:
        pts.append((hw - rc + rc * math.cos(a), Z_ROOF - rc + rc * math.sin(a)))
    pts.append((0.0, Z_ROOF))
    return pts + [(-x, z) for x, z in reversed(pts[1:-1])]


def band_of(z, x):
    if z < Z_FLOOR + 0.10:
        return 'train_u'
    if Z_FLOOR + 0.42 <= z < Z_FLOOR + 0.68:
        return 'train_b'
    if Z_FLOOR + 1.05 <= z < Z_FLOOR + 1.88:
        return 'win'
    if z > Z_ROOF - 0.22:
        return 'train_r'
    return 'train_w'


def loft(ring, ys, scale_fn, add_name):
    """Loft the ring along ys; scale_fn(y) -> (sx, z_top_cut, z_lift) shapes the nose. Faces get band materials."""
    ring = np.array(ring)
    m = len(ring)
    V = np.zeros((len(ys), m + 1, 3))
    for i, y in enumerate(ys):
        sx, zc, zl = scale_fn(y)
        for j in range(m + 1):
            x, z = ring[j % m]
            zz = z
            if zz > zc:
                zz = zc + (zz - zc) * 0.25
            zz = max(zz, Z_FLOOR - 0.05 + zl) if z < Z_FLOOR + 0.2 else zz
            V[i, j] = (x * sx, y, zz)
    P, N = gtri(V)
    # face material by the ring band of its first vertex
    nq = (len(ys) - 1) * m
    jj = np.tile(np.arange(m), len(ys) - 1)
    zmid = 0.5 * (ring[jj, 1] + ring[(jj + 1) % m, 1])
    xmid = ring[jj, 0]
    mats_ = np.array([band_of(z, x) for z, x in zip(zmid, xmid)] * 2)
    # the sides faces must face outward: gtri orientation follows (dy x dring)
    for mname in set(mats_):
        sel = mats_ == mname
        add(add_name, (P[sel], N[sel]), mname)
    return V


def build_train():
    ring = ring_pts()
    for ci, (y0, y1, end) in enumerate(CARS):
        nm = 'train'
        ys = list(np.linspace(y0, y1, 3))
        if end == 'front':
            ys = list(np.linspace(y0, y1 - NOSE, 3)) + list(y1 - NOSE + NOSE * np.sin(np.linspace(0, math.pi / 2, 9)[1:]))
        if end == 'rear':
            ys = list(y0 + NOSE - NOSE * np.sin(np.linspace(math.pi / 2, 0, 9)[:-1])) + list(np.linspace(y0 + NOSE, y1, 3))

        def shape(y, y0=y0, y1=y1, end=end):
            if end == 'front' and y > y1 - NOSE:
                s = (y - (y1 - NOSE)) / NOSE
            elif end == 'rear' and y < y0 + NOSE:
                s = ((y0 + NOSE) - y) / NOSE
            else:
                return 1.0, 99.0, 0.0
            sx = 1.0 - 0.30 * s ** 2.2
            zc = Z_ROOF - (Z_ROOF - (Z_FLOOR + 1.25)) * s ** 1.6
            return sx, zc, 0.25 * s ** 2
        V = loft(ring, np.array(ys), shape, nm)
        # end caps: the tip face (the cab front) and the inter-car ends
        for which in (0, -1):
            Vr = V[which]
            c = Vr.mean(0)
            Pc = np.array([[c, Vr[j], Vr[j + 1]] for j in range(len(Vr) - 1)])
            nrm = (0, 1, 0) if (which == -1) else (0, -1, 0)
            tip = (end == 'front' and which == -1) or (end == 'rear' and which == 0)
            add(nm, oriented((Pc, None), nrm), 'cab' if tip else 'train_u')
        # the windscreen: a dark glossy shell just over the nose top (separate, offset 1 cm)
        if end in ('front', 'rear'):
            sgn_ = 1 if end == 'front' else -1
            yt = y1 if end == 'front' else y0
            pts = []
            for s in np.linspace(0.15, 0.95, 9):
                yy = yt - sgn_ * NOSE * (1 - s)
                sx = 1.0 - 0.30 * s ** 2.2
                zc = Z_ROOF - (Z_ROOF - (Z_FLOOR + 1.25)) * s ** 1.6
                pts.append((yy, sx, zc))
            Vw = np.zeros((len(pts), 9, 3))
            for i, (yy, sx, zc) in enumerate(pts):
                for j, xx in enumerate(np.linspace(-0.82, 0.82, 9)):
                    Vw[i, j] = (xx * TRAIN_HW * sx, yy + sgn_ * 0.012, zc + 0.012 - 0.06 * xx * xx)
            P, N = gtri(Vw)
            add(nm, (P, N if sgn_ > 0 else -N), 'cab')
            # headlights
            for sx_ in (-1, 1):
                add(nm, ellipsoid((sx_ * 0.9, yt + sgn_ * 0.05, Z_FLOOR + 0.55), (0.16, 0.05, 0.08), 8), 'lamp')
        # bogies and wheels
        for yb in (y0 + 3.2, y1 - 3.2):
            add(nm, box(-1.05, yb - 1.35, Z_RAIL + 0.28, 1.05, yb + 1.35, Z_FLOOR - 0.1), 'train_u')
            for s in (-1, 1):
                for dy in (-0.9, 0.9):
                    P, N = lathe([(0.0, -0.06), (0.43, -0.06), (0.45, 0.0), (0.43, 0.06), (0.0, 0.06)], n=16)
                    add(nm, xform((P, N), T(s * 0.7175, yb + dy, Z_RAIL + 0.43) @ R('y', math.pi / 2)), 'wheel')
        # roof equipment
        if end is None:
            add(nm, box(-0.6, y0 + 3.0, Z_ROOF - 0.05, 0.6, y0 + 6.5, Z_ROOF + 0.32), 'train_r')
            add(nm, box(-0.45, y1 - 6.0, Z_ROOF - 0.05, 0.45, y1 - 3.5, Z_ROOF + 0.26), 'train_r')
        if end == 'rear':
            add(nm, box(-0.55, y1 - 7.0, Z_ROOF - 0.05, 0.55, y1 - 3.6, Z_ROOF + 0.3), 'train_r')
    # bellows between the cars
    for ya, yb in ((-6.9, -6.6), (-23.3, -23.0)):
        add('train', box(-1.2, ya - 0.02, Z_FLOOR + 0.1, 1.2, yb + 0.02, Z_ROOF - 0.25), 'bell')
    # the roof cable and the pantograph base
    add('train', tube([(0.35, -1.9, Z_ROOF + 0.12), (0.35, -6.2, Z_ROOF + 0.12), (0.35, -6.9, Z_ROOF - 0.2)], 0.035, n=6), 'train_u')
    hx, hy, hz = HINGE
    add('train', box(hx - 0.55, hy - 0.5, Z_ROOF + 0.18, hx + 0.55, hy + 1.6, Z_ROOF + 0.24), 'pant')
    for sx_ in (-0.45, 0.45):
        for yy in (hy - 0.35, hy + 1.45):
            P, N = lathe([(0.0, Z_ROOF - 0.02), (0.06, Z_ROOF - 0.02)] + [(0.06 + 0.03 * (q % 2), Z_ROOF + 0.02 + 0.03 * q) for q in range(5)]
                         + [(0.0, Z_ROOF + 0.18)], n=10, c=(hx + sx_, yy))
            add('train', (P, N), 'insul')
    add('train', box(hx - 0.2, hy - 0.2, Z_ROOF + 0.24, hx + 0.2, hy + 0.2, hz), 'pant')
    # the body was built around x = 0: shift it onto track 0 (the pantograph base already sits at the hinge's x)
    shift = np.array([TX[0], 0.0, 0.0])
    keep = {rk.MATIDX['pant'], rk.MATIDX['insul']}
    rk.INST['train'] = [(P if m in keep else P + shift, N, m) for (P, N, m) in rk.INST['train']]


def build_pantograph():
    hx, hy, hz = HINGE
    # the lower arm: a tapered tube from the hinge along +y (rest: lying flat), plus a thin tie rod
    add('pl', tube([(hx, hy, hz), (hx, hy + ARM_L * 0.5, hz + 0.01), (hx, hy + ARM_L, hz)], [0.065, 0.055, 0.045], n=10), 'pant')
    add('pl', tube([(hx + 0.12, hy + 0.1, hz - 0.08), (hx + 0.12, hy + ARM_L - 0.15, hz - 0.02)], 0.018, n=6), 'pant')
    add('pl', ellipsoid((hx, hy, hz), (0.11, 0.11, 0.11), 8), 'pant')
    # the upper arm: a V of two slim tubes from the knee back to the head
    kn = (hx, hy + ARM_L, hz)
    add('pu', ellipsoid(kn, (0.06, 0.06, 0.06), 8), 'pant')
    for s in (-1, 1):
        add('pu', tube([kn, (hx + s * 0.36, hy + 0.02, hz + 0.0)], 0.028, n=6), 'pant')
    # the head (pivot at (hx, hy, hz + HEAD_OFF)); the strip top sits STRIP_TOP above it
    zp = hz + HEAD_OFF
    add('ph', box(hx - 0.62, hy - 0.05, zp - 0.02, hx + 0.62, hy + 0.05, zp + 0.05), 'pant')
    for s in (-1, 1):
        add('ph', tube([(hx + s * 0.36, hy, zp - 0.1), (hx + s * 0.36, hy, zp + 0.03)], 0.03, n=6), 'pant')
        # the horns: curved ends that bend down
        pts = [(hx + s * (0.80 + 0.22 * math.sin(a)), hy, zp + STRIP_TOP - 0.02 - 0.22 * (1 - math.cos(a))) for a in np.linspace(0, 1.35, 8)]
        add('ph', tube(pts, 0.02, n=6), 'pant')
        add('ph', box(hx + s * 0.62 - (0.18 if s > 0 else 0.0), hy - 0.045, zp + 0.05, hx + s * 0.62 + (0.0 if s > 0 else 0.18),
                      hy + 0.045, zp + STRIP_TOP - 0.045), 'pant')
    # the strip holder under the carbon
    add('ph', box(hx - 0.80, hy - 0.05, zp + 0.05, hx + 0.80, hy + 0.05, zp + STRIP_TOP - 0.045), 'pant')
    # the carbon strip: the normal strip and the groove stages (a notch at the centre, deepening)
    zt = zp + STRIP_TOP
    zb = zt - 0.045
    add('strip', box(hx - 0.80, hy - 0.035, zb, hx + 0.80, hy + 0.035, zt), 'carbon')
    for j in range(1, 5):
        dep = 0.045 * j / 4.0
        gw = 0.06 + 0.014 * j
        parts = [box(hx - 0.80, hy - 0.035, zb, hx - gw, hy + 0.035, zt), box(hx + gw, hy - 0.035, zb, hx + 0.80, hy + 0.035, zt)]
        if j < 4:
            parts.append(box(hx - gw, hy - 0.035, zb, hx + gw, hy + 0.035, zt - dep))
        add(f'groove{j}', cat(parts), 'carbon')
        zf = zt - dep if j < 4 else zb
        ol = [box(hx - gw - 0.004, hy + 0.036, zf, hx - gw + 0.002, hy + 0.040, zt),
              box(hx + gw - 0.002, hy + 0.036, zf, hx + gw + 0.004, hy + 0.040, zt),
              box(hx - gw, hy + 0.036, zf - 0.003, hx + gw, hy + 0.040, zf + 0.002)]
        add(f'groove{j}', cat(ol), 'outline')
    # the glows and bands (all riding the head)
    sh = []
    for (xa, xb, ya, yb, za, zb_) in ((-0.83, 0.83, -0.062, -0.052, zb - 0.005, zt + 0.012), (-0.83, 0.83, 0.052, 0.062, zb - 0.005, zt + 0.012),
                                       (-0.83, -0.82, -0.062, 0.062, zb - 0.005, zt + 0.012), (0.82, 0.83, -0.062, 0.062, zb - 0.005, zt + 0.012)):
        sh.append(box(hx + xa, hy + ya, za, hx + xb, hy + yb, zb_))
    add('outline', cat(sh), 'outline')
    add('arc', ellipsoid((hx, hy, zt + 0.02), (0.045, 0.03, 0.03), 10), 'cglow')
    add('cglow', ellipsoid((hx, hy, zt + 0.004), (0.07, 0.05, 0.022), 10), 'cglow')
    add('gspot', ellipsoid((hx, hy, zt + 0.002), (0.05, 0.04, 0.004), 12), 'gspot')
    add('wear', box(hx - 0.5, hy - 0.036, zt - 0.004, hx + 0.5, hy + 0.036, zt + 0.0035), 'wear')


# ------------------------------------------------------------------------------------------- scenery
TREES = []


def tree_mesh(x, y, z, h, rng):
    tr = tube([(x, y, z - 0.2), (x, y, z + h * 0.45)], 0.07 * h / 3.0 + 0.05, n=6, caps=False)
    blobs = []
    for q in range(3):
        cx = x + rng.uniform(-0.35, 0.35) * h * 0.3; cy = y + rng.uniform(-0.35, 0.35) * h * 0.3
        cz = z + h * (0.55 + 0.15 * q)
        r = h * (0.30 - 0.05 * q) * rng.uniform(0.9, 1.1)
        P, N = ellipsoid((cx, cy, cz), (r, r, r * 0.85), 9)
        d = P - np.array([cx, cy, cz])
        nz = 1.0 + 0.10 * np.sin(d[..., 0] * 7.1 / r + q) * np.sin(d[..., 1] * 6.3 / r) * np.cos(d[..., 2] * 5.7 / r)
        blobs.append((np.array([cx, cy, cz]) + d * nz[..., None], N))
    return tr, cat(blobs)


def build_trees():
    rng = np.random.default_rng(12)
    pts = []
    # a hedgerow with trees along the west edge, a copse in the north-east, single trees in the fields
    for y in np.arange(BY0 + 3, BY1 - 3, 4.6):
        pts.append((BX0 + 2.0 + rng.uniform(-0.6, 0.6), y + rng.uniform(-1, 1), rng.uniform(4.0, 6.5)))
    for _ in range(16):
        pts.append((rng.uniform(15, 22.5), rng.uniform(26, 63), rng.uniform(4.5, 7.5)))
    for _ in range(9):
        pts.append((rng.uniform(15, 22.5), rng.uniform(-63, -40), rng.uniform(4.0, 6.5)))
    for x, y in ((-14.0, -30.0), (-16.5, 8.0), (-12.5, 40.0), (17.0, -8.0)):
        pts.append((x, y, rng.uniform(5.0, 7.0)))
    cells = {}
    for x, y, h in pts:
        cells.setdefault((int((x - BX0) // 12.0), int((y - BY0) // 12.0)), []).append((x, y, h))
    for k, (key, lst) in enumerate(sorted(cells.items())):
        nm = f'tree{k}'
        trs, bls = [], []
        for x, y, h in lst:
            z = float(terrain(x, y))
            tr, bl = tree_mesh(x, y, z, h, rng)
            trs.append(tr); bls.append(bl)
        add(nm, cat(trs), 'trunk')
        add(nm, cat(bls), ('leaf', 'leaf2', 'leaf3')[k % 3])
        TREES.append(nm)
    # a low hedge along the east path
    hp = []
    for y0 in np.arange(BY0 + 1.0, BY1 - 1.0, 6.0):
        if -22 < y0 < -8:
            continue
        P, N = ellipsoid((12.4, y0 + 2.6, 0.35), (0.55, 2.8, 0.6), 5)
        hp.append(flat(P))
    add('hedge', cat(hp), 'hedge')


def build_fence():
    parts = []
    for y in np.arange(-22.0, -7.9, 2.0):
        parts.append(box(9.52, y - 0.06, 0.0, 9.64, y + 0.06, 1.15))
    for zc in (0.55, 1.05):
        parts.append(box(9.50, -22.1, zc - 0.05, 9.66, -7.9, zc + 0.05))
    add('fence', cat(parts), 'fence')


HOUSES = []


def house_mesh(x, y, yaw, w, d, h, roofm):
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    M = T(x, y, 0.0) @ R('z', math.radians(yaw))
    body = xform(box(-w / 2, -d / 2, -0.5, w / 2, d / 2, h), M)
    ridge = h + 0.45 * d
    V = np.array([[-w / 2 - 0.2, -d / 2 - 0.25, h], [w / 2 + 0.2, -d / 2 - 0.25, h], [w / 2 + 0.2, 0.0, ridge], [-w / 2 - 0.2, 0.0, ridge],
                  [-w / 2 - 0.2, d / 2 + 0.25, h], [w / 2 + 0.2, d / 2 + 0.25, h]])
    Pr = np.array([[V[0], V[1], V[2]], [V[0], V[2], V[3]], [V[4], V[3], V[2]], [V[4], V[2], V[5]],
                   [V[0], V[3], V[4]], [V[1], V[5], V[2]]])
    roof = xform(flat(Pr), M)
    wins = []
    for s in (-1, 1):
        for q in (-1, 1):
            wins.append(xform(box(q * w * 0.25 - 0.35, s * (d / 2 + 0.02) - 0.02, h * 0.45, q * w * 0.25 + 0.35, s * (d / 2 + 0.02) + 0.02,
                                  h * 0.45 + 0.9), M))
    return body, roof, cat(wins)


VIL = (-190.0, 330.0)


def build_village():
    rng = np.random.default_rng(21)
    zb = BZ - 14.0
    P, N = lathe([(95.0, zb), (88.0, zb + 6.0), (60.0, zb + 11.0), (0.0, zb + 12.0)], n=28, c=VIL)
    add('vplat', (P, N), 'plateau')
    zt = zb + 12.0
    bodies, roofs, roofs_b, wins = [], [], [], []
    for k in range(22):
        a = rng.uniform(0, 2 * math.pi); r = 55.0 * math.sqrt(rng.uniform(0.02, 1.0))
        x = VIL[0] + r * math.cos(a); y = VIL[1] + r * math.sin(a)
        w, d, h = rng.uniform(7, 11), rng.uniform(6, 8), rng.uniform(4.5, 7)
        b, rf, wn = house_mesh(x, y, rng.uniform(0, 180), w, d, h, 'roof')
        bodies.append(xform(b, T(0, 0, zt))); wins.append(xform(wn, T(0, 0, zt)))
        (roofs_b if k % 3 == 0 else roofs).append(xform(rf, T(0, 0, zt)))
    # a small church-like tower (plain white, no cross or sign)
    bodies.append(box(VIL[0] - 3, VIL[1] - 3, zt - 0.5, VIL[0] + 3, VIL[1] + 3, zt + 18))
    P, N = lathe([(4.2, zt + 18), (0.0, zt + 26)], n=4, c=VIL, a0=math.pi / 4)
    roofs.append(flat(P))
    add('village', cat(bodies), 'wall_w')
    add('village', cat(roofs), 'roof')
    add('village', cat(roofs_b), 'roof_b')
    add('village', cat(wins), 'winoff')
    # trees around the village
    trs, bls = [], []
    for k in range(40):
        a = rng.uniform(0, 2 * math.pi); r = rng.uniform(40, 85)
        x = VIL[0] + r * math.cos(a); y = VIL[1] + r * math.sin(a)
        h = rng.uniform(7, 11)
        zz = zt if r < 60 else zt - (r - 60) * 0.4
        tr, bl = tree_mesh(x, y, zz, h, rng)
        trs.append(tr); bls.append(bl)
    add('vtrees', cat(trs), 'trunk')
    add('vtrees', cat(bls), 'leaf')


def build_hills():
    rng = np.random.default_rng(31)
    zb = BZ - 14.5
    for k in range(34):
        a = 2 * math.pi * k / 34 + rng.uniform(-0.05, 0.05)
        r = rng.uniform(420, 560); h = rng.uniform(40, 90); rad = rng.uniform(90, 150)
        cx, cy = r * math.sin(a), r * math.cos(a)
        P, N = lathe([(rad, zb), (rad * 0.75, zb + h * 0.45), (rad * 0.35, zb + h * 0.88), (0.0, zb + h)], n=10, c=(cx, cy),
                     a0=rng.uniform(0, 1))
        add('hills', (P, N), 'hill3')
    for k in range(26):
        a = 2 * math.pi * (k + 0.5) / 26 + rng.uniform(-0.05, 0.05)
        r = rng.uniform(230, 320); h = rng.uniform(16, 32); rad = rng.uniform(60, 90)
        cx, cy = r * math.sin(a), r * math.cos(a)
        if math.hypot(cx - VIL[0], cy - VIL[1]) < 120:
            continue
        P, N = lathe([(rad, zb), (rad * 0.7, zb + h * 0.5), (rad * 0.3, zb + h * 0.92), (0.0, zb + h)], n=12, c=(cx, cy))
        add('hills', (P, N), 'hill' if k % 2 else 'hill2')
    # tree clumps on the near hills
    trs, bls = [], []
    for k in range(60):
        a = rng.uniform(0, 2 * math.pi); r = rng.uniform(150, 240)
        x, y = r * math.sin(a), r * math.cos(a)
        if math.hypot(x - VIL[0], y - VIL[1]) < 100:
            continue
        h = rng.uniform(8, 13)
        tr, bl = tree_mesh(x, y, zb, h, rng)
        trs.append(tr); bls.append(bl)
    add('ftrees', cat(trs), 'trunk')
    add('ftrees', cat(bls), 'leaf2')


N_SPARK = 10


def build_fx():
    for k in range(N_SPARK):
        add(f'spk{k}', ellipsoid((0, 0, 0), (0.006, 0.07, 0.006), 5), 'spark')


WORKER = dict(skin=(206, 160, 128), top=(214, 226, 92), bottom=(64, 78, 104), shoes=(70, 64, 58), sole=(60, 58, 56),
              hair=(70, 54, 42), hair_style='short', sleeves='long')
MOM = dict(skin=(226, 186, 156), top=(*DUSTY,), bottom=(236, 232, 224), shoes=(236, 236, 232), sole=(220, 220, 216),
           hair=(92, 62, 42), hair_style='long', sleeves='long')
KID = dict(skin=(232, 196, 170), top=(236, 214, 120), bottom=(84, 100, 128), shoes=(236, 236, 232), sole=(220, 220, 216),
           hair=(120, 84, 52), hair_style='short', sleeves='short')
PEOPLE = {}
MOM_AT = (10.55, -14.2, -96.0)
KID_AT = (10.35, -12.9, -84.0)
WK_AT = (AX + 2.5, AY - 1.6, -62.0)


def build():
    materials()
    build_ground()
    build_track()
    build_wires()
    build_anchor()
    build_train()
    build_pantograph()
    build_trees()
    build_fence()
    build_village()
    build_hills()
    build_fx()
    if not BLENDER_RUN:
        for bb in (box(-1500, 1500, -40, 1500, 1502, 400), box(-1500, -1502, -40, 1500, -1500, 400), box(-1502, -1500, -40, -1500, 1500, 400),
                   box(1500, -1500, -40, 1502, 1500, 400), box(-1500, -1500, 398, 1500, 1500, 400)):
            add('skybox', bb, 'sky')
    add('_t', (np.array([[[0, 0, -60.0], [0.001, 0, -60.0], [0, 0.001, -60.0]]]), np.array([[[0, 0, 1.0]] * 3])), 'base')
    PEOPLE['mom'] = fg.Person('mom', 'woman', look=MOM).build('stand', at=MOM_AT)
    PEOPLE['kid'] = fg.Person('kid', 'boy', look=KID).build('stand', at=KID_AT)
    PEOPLE['wk'] = fg.Person('wk', 'man', look=WORKER).build('stand', at=WK_AT, floor=0.0)
    if ph is not None and KIT:
        kit_looks()
        ph.model('rock0', 'boulder_01', at=(-10.0, -40.0, float(terrain(-10.0, -40.0)) - 0.1), height=0.9, yaw=30, proxy_mat='rock_g')
        ph.model('rock1', 'namaqualand_boulder_04', at=(16.0, 14.0, float(terrain(16.0, 14.0)) - 0.15), height=1.0, yaw=70, proxy_mat='rock_g')
        ph.model('picnic', 'wooden_picnic_table', at=(13.6, -4.0, float(terrain(13.6, -4.0))), size=2.4, yaw=80, proxy_mat='fence')
        for k, (x, y, kind, h) in enumerate(((-9.0, -18.0, 'shrub_02', 1.1), (9.0, 30.0, 'shrub_02', 1.0), (-9.4, 52.0, 'tree_small_02', 3.4),
                                             (11.4, -30.0, 'tree_small_02', 3.2))):
            ph.model(f'shrub{k}', kind, at=(x, y, float(terrain(x, y))), height=h, yaw=40 * k, proxy_mat='leaf')
        ph.credits(HERE)


# ------------------------------------------------------------------------------------------- beat sheet (seconds)
VO = [(0.08, 2.32), (2.54, 6.36), (6.58, 10.29), (10.51, 14.10), (14.31, 16.41), (16.62, 18.65), (18.87, 22.56),
      (22.78, 27.09), (27.31, 29.19), (29.41, 33.68), (34.15, 38.76)]
REW = (2.16, 2.48)                               # the hook rewinds
PY = 3.0                                         # the pantograph's stop position
STOP_T = 3.95
RAISE = (4.45, 5.35)
OUTL = (6.72, 7.9)                               # the strip outline
CREEP = 7.55
WHATIF = (10.51, 18.87)                          # the cool-tinted world
SNAP = (10.78, 11.08)                            # the wire snaps straight
GROOVE_T = [14.52, 14.92, 15.32, 15.72]          # the groove deepens in steps
CRACK_T = 16.05
CATCH_T = 16.62
REWIND2 = (18.45, 18.87)
MAST_T = [18.95] + [19.0 + 3.1 * ((k - 1) / 9.0) ** 0.8 for k in range(1, 11)]
RUN2 = 22.6                                      # the train runs again
WEAR0 = 22.78
DING_T = 26.35
SAG_T = (31.55, 32.0)                            # summer: the wire sags
DROP_T = (32.0, 32.45)                           # the weights drop and pull it tight
RISE_T = (32.8, 33.45)                           # winter: the weights rise
SUMMER = (31.50, 32.60)
WINTER = (32.60, 33.78)
MUTE = (33.86, 34.11)
PAY_T = 34.15
FINAL_T = 38.30


# ------------------------------------------------------------------------------------------- the train's motion
def _vel(t):
    """Train speed in m/s (real time), used only inside the running stretches."""
    if t < REW[0]:
        return 14.0
    if CREEP <= t < WHATIF[0]:
        return 1.2 * (t - CREEP)
    if WHATIF[0] <= t < CATCH_T:
        v0 = 1.2 * (WHATIF[0] - CREEP)
        if t < 11.3:
            return v0
        return v0 + (5.0 - v0) * smooth((t - 11.3) / 1.2)
    if CATCH_T <= t < 18.4:
        return 5.0 * (1 - smooth((t - CATCH_T) / 1.6))
    if RUN2 <= t < 29.3:
        return 3.6
    if t >= PAY_T - 0.5:
        return 9.0
    return 0.0


_YT = None


def _ytab():
    global _YT
    if _YT is None:
        ts = np.arange(0.0, 45.0, 0.001)
        y = np.zeros_like(ts)
        cur = 10.0
        for i, t in enumerate(ts):
            if abs(t - REW[1]) < 5e-4:
                cur = -40.0
            if abs(t - CREEP) < 5e-4:
                cur = PY
            if abs(t - RUN2) < 5e-4:
                cur = -34.0
            if abs(t - (PAY_T - 0.5)) < 5e-4:
                cur = -20.0
            y[i] = cur
            cur += _vel(t) * 0.001
        _YT = (ts, y)
    return _YT


def train_y(t):
    """The pantograph's y (the train's origin) at real time t; None when the train is hidden."""
    if REST:
        return PY
    if t < REW[0]:
        return float(np.interp(t, *_ytab()))
    if t < REW[1]:                                            # rewind: it whips back out of the south edge
        y0 = float(np.interp(REW[0], *_ytab()))
        u = smooth((t - REW[0]) / (REW[1] - REW[0]))
        return y0 + (-120.0 - y0) * u
    if t < CREEP:                                             # the arrival: slides in and stops at PY
        if t < 2.54:
            return None
        u = c01((t - 2.54) / (STOP_T - 2.54))
        return -34.0 + (PY + 34.0) * (1 - (1 - u) ** 3)
    if t < REWIND2[1]:
        if t >= REWIND2[0]:
            y0 = float(np.interp(REWIND2[0], *_ytab()))
            return y0 + (PY - y0) * smooth((t - REWIND2[0]) / (REWIND2[1] - REWIND2[0]))
        return float(np.interp(t, *_ytab()))
    if t < RUN2:
        return None
    if t < 29.32:
        return float(np.interp(t, *_ytab()))
    if t < PAY_T - 0.5:
        return None
    return float(np.interp(t, *_ytab()))


def stagger_a(t):
    """The stagger factor: 1 in the real world, 0 in the what-if (straight wire)."""
    if REST or not (WHATIF[0] <= t < REWIND2[1]):
        return 1.0
    if t < SNAP[0]:
        return 1.0
    if t < SNAP[1]:
        u = (t - SNAP[0]) / (SNAP[1] - SNAP[0])
        return 1.0 - u * u                                    # snaps in fast
    if t >= REWIND2[0]:
        return smooth((t - REWIND2[0]) / (REWIND2[1] - REWIND2[0]))
    tau = t - SNAP[1]                                          # a small twang settle
    return 0.08 * math.exp(-tau / 0.08) * math.sin(2 * math.pi * tau / 0.11)


def arm_angle(t):
    """The pantograph's lower-arm angle (degrees): folded 3, raised so the strip presses the wire."""
    up = math.degrees(math.asin((Z_CW - R_CW - HINGE[2] - HEAD_OFF - STRIP_TOP) / (2 * ARM_L)))
    if REST:
        return up
    if t < REW[1]:
        return up
    if t < RAISE[0]:
        return 3.0
    if t < RAISE[1]:
        u = (t - RAISE[0]) / (RAISE[1] - RAISE[0])
        return 3.0 + (up - 3.0) * smooth(u) ** 1.2
    tau = t - RAISE[1]
    a = up
    if tau < 0.5:                                              # a springy press: a little bounce as it meets the wire
        a = up - 0.9 * math.exp(-tau / 0.09) * abs(math.sin(2 * math.pi * tau / 0.16))
    if CATCH_T <= t < REWIND2[0]:                              # the catch: it is yanked down and back
        k = smooth((t - CATCH_T) / 0.18) + 1.2 * smooth((t - CATCH_T - 0.3) / 0.6)
        a = up - 6.0 * k + 2.0 * math.exp(-(t - CATCH_T) / 0.2) * math.sin(2 * math.pi * (t - CATCH_T) / 0.13)
    if REWIND2[0] <= t < REWIND2[1]:
        a = up - 13.2 * (1 - smooth((t - REWIND2[0]) / (REWIND2[1] - REWIND2[0])))
    return a


def head_tilt(t):
    if CATCH_T <= t < REWIND2[0]:
        return -14.0 * smooth((t - CATCH_T) / 0.12) + 4.0 * math.exp(-(t - CATCH_T) / 0.15) * math.sin(2 * math.pi * (t - CATCH_T) / 0.1)
    if REWIND2[0] <= t < REWIND2[1]:
        return -14.0 * (1 - smooth((t - REWIND2[0]) / (REWIND2[1] - REWIND2[0])))
    return 0.0


def contact_x(t):
    """The contact point on the strip, relative to the strip's centre (m)."""
    y = train_y(t)
    if y is None:
        return 0.0
    return wire_x(0, y, stagger_a(t)) - TX[0]


def groove_stage_t(t):
    if REST or not (GROOVE_T[0] <= t < REWIND2[1]):
        return 0
    return sum(1 for g in GROOVE_T if t >= g)


def groove_dep(t):
    """As the strip wears, the springy arm pushes the head up: the wire sinks into the notch (stages 1-3)."""
    j = min(groove_stage_t(t), 3)
    return 0.045 * j / 4.0 * 0.9 if t < CATCH_T + 0.05 else 0.0


def weight_dz(t):
    """The weight stack's height change (m): summer drops it, winter lifts it."""
    if REST:
        return 0.0
    d = 0.0
    if t >= DROP_T[0]:
        d -= 1.00 * smooth((t - DROP_T[0]) / (DROP_T[1] - DROP_T[0]))
    if t >= RISE_T[0]:
        d += 1.80 * smooth((t - RISE_T[0]) / (RISE_T[1] - RISE_T[0]))
    for t0 in (DROP_T[1], RISE_T[1]):                           # a crisp settle
        if t > t0:
            tau = t - t0
            d += 0.025 * math.exp(-tau / 0.06) * math.sin(2 * math.pi * tau / 0.12)
    return d


def sag_amt(t):
    """The summer sag (m) in the last span: grows in the heat, taken up as the weights drop."""
    if REST or t < SAG_T[0]:
        return 0.0
    s = 0.80 * smooth((t - SAG_T[0]) / (SAG_T[1] - SAG_T[0]))
    if t >= DROP_T[0]:
        s *= 1 - smooth((t - DROP_T[0]) / (DROP_T[1] - DROP_T[0]))
    return s


# ------------------------------------------------------------------------------------------- camera
def P_(x, y, z, yaw, pitch, vf=55.0):
    return dict(pos=(x, y, z), yaw=yaw, pitch=pitch, vf=vf)


def look(x, y, z, tx, ty, tz, vf=55.0):
    dx, dy, dz = tx - x, ty - y, tz - z
    return P_(x, y, z, math.degrees(math.atan2(dx, dy)), math.degrees(math.atan2(dz, math.hypot(dx, dy))), vf)


t0x = TX[0]
ZH = Z_CW - R_CW                                  # the strip top when pressed
PULL_TGT = (t0x, 30.0, 2.0)
# (t0, t1, (start, end), hard cut, ride): ride = follow the train along y
ST_ = [
    (0.00, 0.45, (look(t0x + 2.2, 2.9, 6.20, t0x, 0.0, 5.85, 58), look(t0x + 1.9, -0.6, 6.55, t0x, 0.0, 6.0, 60)), False, True),  # 0 hook (rides)
    (0.45, 2.48, (look(t0x + 1.9, 16.3 - 0.6, 6.55, t0x, 16.3, 6.0, 60), look(t0x + 7.0, -14.0, 23.0, *PULL_TGT, 52)), False, False),  # 1 pull up
    (2.54, 4.30, (look(t0x + 9.2, PY + 8.5, 3.0, t0x, PY - 1.0, 3.4, 50), look(t0x + 8.2, PY + 6.6, 3.6, t0x, PY, 3.8, 50)), True, False),  # 2 arrival
    (4.30, 6.52, (look(t0x + 2.7, 3.7, 6.15, t0x, 0.5, 5.45, 54), look(t0x + 2.2, 2.9, 6.65, t0x, 0.3, 5.85, 54)), True, True),  # 3 raise
    (6.58, 8.30, (look(t0x + 1.75, 1.45, 6.95, t0x + 0.1, -0.05, 6.29, 46), look(t0x + 1.10, 0.90, 6.70, t0x + 0.1, -0.05, 6.29, 44)), True, True),  # 4 the strip
    (8.30, 10.45, (look(t0x + 1.50, 0.42, 6.42, t0x - 0.4, -0.02, 6.31, 44), look(t0x + 1.30, 0.30, 6.40, t0x - 0.4, 0.0, 6.31, 44)), True, True),  # 5 grazing
    (10.51, 12.30, (look(t0x + 3.0, 26.0, 4.2, t0x, 60.0, 7.0, 50), look(t0x + 2.2, 32.0, 5.0, t0x, 64.0, 7.0, 48)), True, False),  # 6 the snap
    (12.30, 14.27, (look(t0x - 1.35, 1.05, 6.88, t0x - 0.05, -0.05, 6.29, 44), look(t0x - 0.85, 0.65, 6.66, t0x - 0.05, -0.05, 6.29, 42)), True, True),  # 7 one spot
    (14.31, 16.56, (look(t0x + 0.34, 0.60, 6.335, t0x, 0.0, 6.312, 26), look(t0x + 0.26, 0.46, 6.330, t0x, 0.0, 6.312, 26)), True, True),  # 8 the groove
    (16.62, 18.82, (look(t0x + 6.5, 6.5, 9.2, t0x, -1.0, 5.6, 52), look(t0x + 3.4, 3.0, 7.6, t0x, -0.5, 5.9, 50)), True, True),  # 9 the catch
    (18.87, 20.75, (look(t0x - 6.5, -64.0, 16.0, t0x, -40.0, 4.0, 52), look(t0x - 6.5, -44.0, 16.8, t0x, -20.0, 4.0, 52)), True, False),  # 10 money
    (20.75, 22.62, (look(t0x - 6.5, -44.0, 16.8, t0x, -20.0, 4.0, 52), look(t0x - 6.5, -24.0, 17.6, t0x, 0.0, 4.0, 52)), False, False),  # 11 the cascade
    (22.78, 24.90, (look(t0x - 1.55, -1.70, 7.55, t0x + 0.05, 0.05, 6.30, 46), look(t0x - 1.20, -1.30, 7.35, t0x + 0.05, 0.05, 6.30, 46)), True, True),  # 12 from above, behind
    (24.90, 27.25, (look(t0x + 1.5, 1.1, 6.9, t0x, -0.05, 6.3, 44), look(t0x + 9.0, 12.0, 14.0, t0x, -6.0, 5.0, 50)), True, True),  # 13 even wear: crane out
    (27.31, 29.36, (look(t0x + 0.4, -14.0, 26.0, t0x + 0.2, -4.0, 4.0, 54), look(t0x + 0.4, -10.0, 30.0, t0x + 0.2, 0.0, 4.0, 54)), True, True),  # 14 the stagger (overhead, riding)
    (29.41, 31.50, (look(AX + 4.2, AY - 5.6, 2.2, AX + 0.2, AY + 0.3, 2.9, 50), look(AX + 3.6, AY - 5.2, 5.6, AX + 0.2, AY + 0.3, 6.0, 50)), True, False),  # 15 weights
    (31.50, 33.84, (look(AX + 6.6, AY - 11.5, 2.4, AX + 1.0, AY - 1.5, 3.9, 38), look(AX + 4.6, AY - 9.6, 2.9, AX + 1.0, AY - 1.5, 4.1, 38)), True, False),  # 16 summer/winter
    (34.15, 36.30, (look(13.4, -19.0, 2.1, 4.0, -6.0, 4.4, 50), look(13.9, -16.5, 2.3, 4.0, -3.0, 4.8, 50)), True, False),  # 17 payoff
    (36.30, FINAL_T, (look(t0x + 22.0, -20.0, 15.0, t0x, 8.0, 3.0, 50), look(t0x + 23.0, -16.0, 18.0, t0x, 10.0, 3.0, 50)), True, True),  # 18 chase
    (FINAL_T, DUR, (look(28.0, -30.0, 22.0, -1.0, 22.0, 2.0, 48), look(16.0, -38.0, 24.0, -1.0, 22.0, 2.0, 48)), True, False),  # 19 final wide
]
SHAKES = [(0.52, 0.8), (CATCH_T, 1.0), (PAY_T, 0.4)]


def _pose(a, b, s):
    c = lerp_cam(a, b, s, lift=0.0)
    c['vfov'] = a['vf'] + (b['vf'] - a['vf']) * s
    return c


def shake(c, t):
    for t0, amp in SHAKES:
        tau = t - t0
        if 0 < tau < 0.45:
            k = amp * math.exp(-tau / 0.09)
            p = np.array(c['pos']) + 0.02 * k * np.array([math.sin(2 * math.pi * 17 * tau), 0.4 * math.cos(2 * math.pi * 13 * tau),
                                                            math.sin(2 * math.pi * 23 * tau + 0.6)])
            c = dict(c); c['pos'] = tuple(p); c['pitch'] = c['pitch'] + 0.5 * k * math.sin(2 * math.pi * 19 * tau)
    return c


PAN = 8.0
NO_PAN = (0, 1, 10, 11, 12, 19)


def pan_of(i):
    if i in NO_PAN:
        return 0.0
    return PAN * (1 if i % 2 else -1)


def _ride(c, i, t):
    if not ST_[i][4]:
        return c
    y = train_y(t)
    if y is None:
        return c
    dy = y
    c = dict(c); p = c['pos']; c['pos'] = (p[0], p[1] + dy, p[2])
    return c


def camera(t):
    if os.environ.get('TW_CAM'):                          # debug: a fixed camera "x,y,z,tx,ty,tz,vf"
        v = [float(q) for q in os.environ['TW_CAM'].split(',')]
        c = look(*v); c['vfov'] = c.pop('vf')
        return c
    if REST:
        st = ST_[min(len(ST_) - 1, int(t))][2]
        c = dict(st[1] if REST_END else st[0])
        c['vfov'] = c.pop('vf')
        return c
    for i, (t0, t1, (a, b), _, _) in enumerate(ST_):
        if t < t1 or i == len(ST_) - 1:
            u = c01((t - t0) / (t1 - t0))
            if i == 1:
                s = 1 - (1 - u) ** 2.2
            elif i == len(ST_) - 1:
                s = 0.6 * u + 0.4 * math.sin(math.pi * u / 2)
            elif i in (0, 10, 11):
                s = u
            else:
                s = 0.55 * u + 0.45 * (1 - (1 - u) ** 3)
            c = _pose(a, b, s)
            if i == 1:                                    # the pull: keep the train in frame while the camera flies back
                y = train_y(t)
                if y is not None and t < REW[0]:
                    ta = np.array([t0x, y + 2.0, 5.8]); tb = np.array(PULL_TGT)
                    tg = ta + (tb - ta) * (s ** 1.6)
                    c2 = look(*c['pos'], *tg, c['vfov']); c['yaw'], c['pitch'] = c2['yaw'], c2['pitch']
            c['yaw'] += pan_of(i) * (s - 0.5)
            return shake(_ride(c, i, t), t)
        n0 = ST_[i + 1][0]
        if t < n0:
            c = _pose(a, b, 1.0 + (t - t1) / (t1 - t0) * 0.5)
            c['yaw'] += pan_of(i) * 0.5
            return shake(_ride(c, i, t), t)
    return _pose(*ST_[-1][2], 1.0)


CUTS = [s[0] for s in ST_ if s[3]]


# ------------------------------------------------------------------------------------------- lights (fixed slots)
LSKY = (2.4, 2.6, 3.0)
LSUN = (26000.0, 25000.0, 23500.0)


def kk(L, f):
    return tuple(v * f for v in L)


def facing(center, normal, w, h, L, always=0):
    n = np.array(normal, float); n /= np.linalg.norm(n)
    up = np.array([0, 0, 1.0]) if abs(n[2]) < 0.9 else np.array([0, 1.0, 0])
    eu = np.cross(up, n); eu /= np.linalg.norm(eu)
    ev = np.cross(n, eu)
    if np.dot(np.cross(eu, ev), n) < 0:
        eu = -eu
    c = np.array(center, float) - eu * w / 2 - ev * h / 2
    return rect_light(tuple(c), tuple(eu * w), tuple(ev * h), L, always=always)


def lights(mats4, vis):
    pv = 0.0 if BLENDER_RUN else 1.0
    t = mats4['_t'][0, 3]
    Ls = []
    Ls.append(rect_light((-1400.0, -1400.0, 390.0), (0.0, 2800.0, 0.0), (2800.0, 0.0, 0.0), kk(LSKY, pv), always=1))   # 0 sky
    sd = np.array([math.sin(math.radians(SUN_AZ)) * math.cos(math.radians(SUN_EL)),
                   math.cos(math.radians(SUN_AZ)) * math.cos(math.radians(SUN_EL)), math.sin(math.radians(SUN_EL))])
    Ls.append(spot_rect(tuple(sd * 120.0), tuple(-sd), 2.4, kk(LSUN, pv * 2.2), 0.0))                             # 1 sun
    # 2 a soft fill on the roof close-ups (from the camera side, high)
    y = train_y(t)
    yy = PY if y is None else y
    fr = 1.0 if (6.5 < t < 18.9 or 22.7 < t < 27.3) else 0.0
    Ls.append(facing((TX[0] + 3.0, yy + 2.5, 9.0), (-0.45, -0.35, -1), 2.0, 2.0, kk((3.2, 3.2, 3.3), fr)))
    # 3 a fill on the weights
    fw = 1.0 if 29.3 < t < 33.9 else 0.0
    Ls.append(facing((AX + 4.0, AY - 4.0, 6.0), (-0.6, 0.6, -0.5), 3.0, 3.0, kk((2.2, 2.2, 2.25), fw)))
    return Ls


BLENDER = dict(
    exposure=-0.45,
    persistent=False,
    look='AgX - Medium High Contrast',
    separate=[],
    glass=[],
    translucent={},
    fill_lights=[2, 3],
    bake_px={},
    shutter=0.2,
    geo_bevel=0.004,
    geo_bevel_skip=('terr', 'cut', 'base', 'track', 'span', 'sag', 'trace', 'ctr', 'sa', 'mast', 'amast', 'wheel', 'weights', 'rope', 'train',
                    'pl', 'pu', 'ph', 'strip', 'groove', 'outline', 'arc', 'cglow', 'gspot', 'wear', 'tree', 'hedge', 'village', 'vplat',
                    'vtrees', 'hills', 'ftrees', 'spk', 'mom', 'kid', 'wk', 'rock', 'picnic', 'shrub', 'skybox', '_t'),
    transparent_bounces=4,
)


# ------------------------------------------------------------------------------------------- motion helpers
def pop_s(t, t0, dur=0.22):
    if t < t0:
        return 0.0
    u = c01((t - t0) / dur)
    return float(eob(u, 1.6))


def hidden(t):
    return I4, False


def masts_shown(t):
    """Masts and wires exist except during the money shot, where they pop in one by one."""
    return not (MAST_T[0] - 0.2 - 0.05 < t < 23.0) if not REST else True


def mast_state(k, t):
    """(scale, visible) of mast pair k."""
    if REST:
        return 1.0, True
    if not (18.87 <= t < 22.75):
        return 1.0, True
    g = pop_s(t, MAST_T[k] - 0.22)
    return g, g > 0.01


def span_draw(trk, k, t):
    """How much of span k's wire is drawn (0..1) during the money shot (1 elsewhere)."""
    if REST or not (18.87 <= t < 22.75):
        return 1.0
    ka = max(k, 0)
    kb = min(k + 1, 10)
    tb = MAST_T[kb] if k + 1 <= 10 else MAST_T[10] + 0.25
    if k < 0:
        tb = MAST_T[0]
    return float(smooth(c01((t - tb) / 0.26)))


def trace_level(t):
    """Opacity driver of the pale-blue zigzag trace: on in the money shot and the stagger wide."""
    if 18.87 <= t < 22.75:
        return 1.0
    if 10.51 <= t < 12.30:
        return 0.75
    if 1.2 <= t < REW[0]:
        return 0.8 * smooth(c01((t - 1.2) / 0.4))
    if t >= FINAL_T - 2.0:
        return 0.7 * smooth(c01((t - (FINAL_T - 2.0)) / 0.5))
    if 27.31 <= t < 29.36:
        return 0.9 * smooth(c01((t - 27.45) / 0.4))
    return 0.0


# ------------------------------------------------------------------------------------------- timeline
def timeline():
    tl = Timeline(rk, FPS)
    tl.custom('_t', lambda t: (T(t, 0, 0), False))
    ev = tl.ev

    def evd(t, name, strength, kind, **kw):
        ev(t, name, strength, kind)
        tl.events[-1].update(kw)

    # ---------------- the train and its pantograph
    def train_M(t):
        y = train_y(t)
        if y is None:
            return None
        return T(0.0, y, 0.0)

    def tr_fn(t):
        M = train_M(t)
        return (I4, False) if M is None else (M, True)
    tl.custom('train', tr_fn)
    hx, hy, hz = HINGE

    def pl_fn(t):
        M = train_M(t)
        if M is None:
            return I4, False
        a = math.radians(arm_angle(t))
        return M @ about((hx, hy, hz), R('x', a)), True
    tl.custom('pl', pl_fn)

    def pu_fn(t):
        M = train_M(t)
        if M is None:
            return I4, False
        a = math.radians(arm_angle(t))
        K0 = np.array([hx, hy + ARM_L, hz])
        K = np.array([hx, hy + ARM_L * math.cos(a), hz + ARM_L * math.sin(a)])
        return M @ T(*K) @ R('x', -a) @ T(*(-K0)), True
    tl.custom('pu', pu_fn)

    def head_M(t):
        M = train_M(t)
        if M is None:
            return None
        a = math.radians(arm_angle(t))
        lift = 2 * ARM_L * math.sin(a) + groove_dep(t)
        piv = (hx, hy, hz + HEAD_OFF)
        return M @ T(0, 0, lift) @ about(piv, R('x', math.radians(head_tilt(t))))

    def head_fn(t):
        M = head_M(t)
        return (I4, False) if M is None else (M, True)
    tl.custom('ph', head_fn)

    def groove_stage(t):
        if REST or not (GROOVE_T[0] <= t < REWIND2[1]):
            return 0
        return sum(1 for g in GROOVE_T if t >= g)

    def strip_fn(t):
        M = head_M(t)
        return (I4, False) if (M is None or groove_stage(t) > 0) else (M, True)
    tl.custom('strip', strip_fn)
    for j in range(1, 5):
        def gf(t, j=j):
            M = head_M(t)
            return (I4, False) if (M is None or groove_stage(t) != j) else (M, True)
        tl.custom(f'groove{j}', gf)

    def outl_fn(t):
        M = head_M(t)
        if M is None or REST or not (OUTL[0] <= t < OUTL[1]):
            return I4, False
        g = pop_s(t, OUTL[0], 0.2)
        if t > OUTL[1] - 0.25:
            g *= c01((OUTL[1] - t) / 0.25)
        zt = hz + HEAD_OFF + STRIP_TOP
        return M @ about((hx, hy, zt - 0.02), S(1.0, 0.6 + 0.4 * g, 0.6 + 0.4 * g)), g > 0.02
    tl.custom('outline', outl_fn)

    def cglow_fn(t):
        """The pale blue-white contact glow (real world, pressed against the wire)."""
        M = head_M(t)
        if M is None or REST or (REW[0] <= t < RAISE[1]) or (WHATIF[0] <= t < REWIND2[1]):
            return I4, False
        x = contact_x(t)
        pul = 1.0 + 0.18 * math.sin(2 * math.pi * 7.0 * t)
        return M @ T(x, 0, 0) @ about((hx, hy, hz + HEAD_OFF + STRIP_TOP), S(pul, 1.0, 1.0)), True
    tl.custom('cglow', cglow_fn)

    def arc_fn(t):
        M = head_M(t)
        if M is None or REST or t >= 0.17:
            return I4, False
        g = 1.0 + 0.3 * math.sin(2 * math.pi * 17 * t)
        return M @ T(contact_x(t), 0, 0) @ about((hx, hy, hz + HEAD_OFF + STRIP_TOP), S(g, g, g)), True
    tl.custom('arc', arc_fn)

    def gspot_fn(t):
        M = head_M(t)
        if M is None or REST or not (SNAP[1] + 0.6 <= t < REWIND2[0]):
            return I4, False
        g = c01((t - SNAP[1] - 0.6) / 1.5)
        g = 0.6 + 0.35 * g + 0.08 * math.sin(2 * math.pi * 9 * t)
        if t > CATCH_T:
            g *= 1.0 - c01((t - CATCH_T) / 0.6)
        dep = 0.045 * groove_stage(t) / 4.0
        if groove_stage(t) > 0:
            g *= 0.45
        return M @ T(0, 0, -dep) @ about((hx, hy, hz + HEAD_OFF + STRIP_TOP), S(g, 1.0, g)), g > 0.05
    tl.custom('gspot', gspot_fn)

    def wear_fn(t):
        """The even-wear band: it grows to cover everywhere the contact point has swept (line 7)."""
        M = head_M(t)
        if M is None or REST or not (WEAR0 <= t < 27.3):
            return I4, False
        ts = np.linspace(WEAR0, t, max(2, int((t - WEAR0) * 50) + 2))
        xs = [contact_x(q) for q in ts]
        x0, x1 = min(xs) - 0.06, max(xs) + 0.06
        w = max(0.02, (x1 - x0) / 1.0)
        return M @ T((x0 + x1) / 2, 0, 0) @ about((hx, hy, hz), S(w, 1.0, 1.0)), True
    tl.custom('wear', wear_fn)

    # ---------------- masts, steady arms, spans, traces
    def sa_pts(trk, k, t):
        a = stagger_a(t)
        xw = wire_x(trk, MAST_Y[k], a)
        inw = 1.0 if MX[trk] < 0 else -1.0
        xa = TX[trk] + A_ST * sgn(k) + (-1.0 if MX[trk] < 0 else 1.0) * 0.75
        return (xa, MAST_Y[k], Z_REG - 0.02), (xw, MAST_Y[k], Z_CW + 0.02)

    for trk in (0, 1):
        for k in range(11):
            base = (MX[trk], MAST_Y[k], ZB)

            def mf(t, k=k, base=base):
                g, v = mast_state(k, t)
                if not v:
                    return I4, False
                return about(base, S(1.0, 1.0, g) if g < 1.0 else I4), True
            tl.custom(f'mast{trk}_{k}', mf)

            def saf(t, trk=trk, k=k):
                g, v = mast_state(k, t)
                if not v or g < 0.95:
                    return I4, False
                p0, p1 = sa_pts(trk, k, t)
                return segx_M(p0, p1), True
            tl.custom(f'sa{trk}_{k}', saf)
        for k in range(-1, 11):
            def spf(t, trk=trk, k=k):
                d = span_draw(trk, k, t)
                if d < 0.02:
                    return I4, False
                if trk == 0 and k in (9, 10) and sag_amt(t) > 0.02:
                    return I4, False
                a = stagger_a(t)
                p0, p1, _ = span_ends(trk, k, a)
                M = seg_M(p0, p1)
                if d < 1.0:
                    M = M @ S(1.0, d, 1.0)
                return M, True
            tl.custom(f'span{trk}_{k}', spf)

            def trf(t, trk=trk, k=k):
                lv = trace_level(t)
                if lv <= 0.01:
                    return I4, False
                d = span_draw(trk, k, t)
                if d < 0.02:
                    return I4, False
                a = stagger_a(t)
                if 10.51 <= t < 12.30:
                    a = 1.0                                   # the ghost of the zigzag beside the straight wire
                p0, p1, yoke = span_ends(trk, k, a)
                if yoke:
                    return I4, False
                M = seg_M(p0, p1)
                th = 0.35 + 0.65 * lv
                return M @ S(1.0, d, 1.0) @ about((0, 0, Z_CW), S(th, 1.0, th)), True
            tl.custom(f'trace{trk}_{k}', trf)
    tl.custom('ctr', lambda t: (I4, (not REST) and 18.87 <= t < 22.62))
    for j in range(3):
        def sgf(t, j=j):
            s = sag_amt(t)
            if s <= 0.02:
                return I4, False
            jj = 0 if s < 0.37 else (1 if s < 0.65 else 2)
            if jj != j:
                return I4, False
            p0, p1, _ = span_ends(0, 9)
            return seg_M(p0, p1), True
        tl.custom(f'sag9_{j}', sgf)

        def sgy(t, j=j):
            s = sag_amt(t)
            if s <= 0.02:
                return I4, False
            jj = 0 if s < 0.37 else (1 if s < 0.65 else 2)
            if jj != j:
                return I4, False
            return I4, True
        tl.custom(f'sagy_{j}', sgy)

    # ---------------- the weights
    def wt_fn(t):
        return T(0, 0, weight_dz(t)), True
    tl.custom('weights', wt_fn)
    wx, wy = WHEEL[0], AY + WHEEL_R

    def rope_fn(t):
        z0 = W_Z0 + 0.2 + weight_dz(t)
        z1 = WHEEL[2]
        return T(0, 0, z0) @ about((wx, wy, 0.0), S(1.0, 1.0, z1 - z0)), True
    tl.custom('rope', rope_fn)

    def wheel_fn(t):
        ang = -weight_dz(t) / WHEEL_R
        return about(WHEEL, R('x', ang)), True
    tl.custom('wheel', wheel_fn)

    # ---------------- sparks: the hook arc, the first touch, the catch
    rng = np.random.default_rng(3)
    specs = [(rng.uniform(0, 2 * math.pi), rng.uniform(0.6, 1.4), rng.uniform(-0.3, 0.3)) for _ in range(N_SPARK)]
    BURSTS = [(0.30, 0.25, 0.6), (RAISE[1], 0.22, 0.5), (CATCH_T, 0.55, 1.8), (CRACK_T, 0.20, 0.7)] + [(g, 0.14, 0.35) for g in GROOVE_T] + [(12.55 + 0.33 * q, 0.16, 0.3) for q in range(6)]

    def spk_fn(k):
        ang, sp, dt0 = specs[k]

        def f(t):
            if REST:
                return I4, False
            if t < 0.17:                                      # the hook: a crisp 6-point spark star, 4 frames
                M = head_M(t)
                if M is None or k >= 6:
                    return I4, False
                th = 2 * math.pi * k / 6 + 0.4
                d = np.array([math.cos(th), 0.0, math.sin(th)])
                base = np.array([hx + contact_x(t), hy, hz + HEAD_OFF + STRIP_TOP + 0.02])
                fl = 1.0 + 0.35 * math.sin(2 * math.pi * 23 * t + k)
                L = (1.3 if k % 2 else 0.8) * fl
                p = base + d * 0.07 * L
                yaw = math.atan2(-d[0], d[1]); pit = math.asin(d[2])
                return M @ T(*p) @ R('z', yaw) @ R('x', pit) @ S(0.6, 1.5 * L, 0.6), True
            for tb, du, amp in BURSTS:
                tt = t - tb - (0.02 * (k % 4) if tb > 1 else 0.0)
                per = 0.16
                if 0 <= tt < du:
                    M = head_M(t)
                    if M is None:
                        return I4, False
                    a = (tt % per) / per
                    x = contact_x(t) if tb != CATCH_T else 0.0
                    if GROOVE_T[0] <= t < REWIND2[0] + 0.01:
                        x = 0.0
                    base = np.array([hx + x, hy, hz + HEAD_OFF + STRIP_TOP + 0.01])
                    d = np.array([math.cos(ang) * 0.6, -0.9, 0.25 + 0.6 * abs(math.sin(ang))])
                    d /= np.linalg.norm(d)
                    p = base + d * (0.05 + 0.6 * a * sp * amp)
                    yaw = math.atan2(-d[0], d[1]); pit = math.asin(d[2])
                    g = (1 - a) * amp
                    return M @ T(*p) @ R('z', yaw) @ R('x', pit) @ S(g, g, g) @ T(0, 0, 0), g > 0.05
            return I4, False
        return f
    for k in range(N_SPARK):
        tl.custom(f'spk{k}', spk_fn(k))

    # ---------------- people
    def stand_idle(t, ph_=0.0, look_=0.0):
        p = dict(fg.POSES['stand'])
        p['neck'] = p.get('neck', 0) + 2.0 * math.sin(0.8 * t + ph_)
        p['spine'] = p.get('spine', 0) + 1.0 * math.sin(0.6 * t + ph_ + 1.0)
        p['sh_l'] = p.get('sh_l', 0) + 4.0; p['sh_r'] = p.get('sh_r', 0) + 4.0
        p['elbow_l'] = p.get('elbow_l', 0) + 12.0; p['elbow_r'] = p.get('elbow_r', 0) + 12.0
        p['neck_turn'] = look_
        return p
    PEOPLE['mom'].animate(tl, pose=lambda t: stand_idle(t, 0.0, -14.0), visible=lambda t: REST or t >= PAY_T - 0.2)
    PEOPLE['kid'].animate(tl, pose=lambda t: stand_idle(t, 1.7, -20.0), visible=lambda t: REST or t >= PAY_T - 0.2)

    def wk_pose(t):
        p = stand_idle(t, 0.6, 18.0)
        p['neck'] = p.get('neck', 0) - 14.0                       # looking up at the weights
        return p
    PEOPLE['wk'].animate(tl, pose=wk_pose, visible=lambda t: REST or 29.3 <= t < 33.9)

    if REST:
        return tl

    # ================= sounds
    ev(0.05, 'hook_hit', 1.0, 'hit')
    evd(0.03, 'hook_zap', 0.9, 'none', tw='zap', dur=0.5)
    evd(0.45, 'hook_whoosh', 0.8, 'cut', len=0.42)
    evd(0.40, 'hook_clack', 0.6, 'none', tw='clack', dur=1.9, rate=7.0)
    evd(REW[1], 'rewind_r', 0.6, 'riser', len=0.9)
    evd(REW[0] + 0.02, 'rewind', 0.9, 'hs_rewind', dur=0.34)
    for tc in CUTS:
        if tc in (REW[1],):
            continue
        evd(tc, f'cut{tc:.2f}', 0.45, 'cut', len=0.22)
    evd(2.62, 'arrive_swish', 0.7, 'swish')
    evd(2.6, 'arrive_clack', 0.5, 'none', tw='clack', dur=1.3, rate=4.0, slow=True)
    ev(STOP_T, 'stop_clunk', 0.7, 'clunk')
    evd(RAISE[0] + 0.05, 'raise_whoosh', 0.35, 'cut', len=0.5)
    ev(RAISE[1], 'raise_click', 0.75, 'click')
    evd(RAISE[1] + 0.01, 'raise_zap', 0.35, 'none', tw='zap', dur=0.18)
    evd(OUTL[0] + 0.02, 'outline_pop', 0.6, 'pop', f0=420)
    ev(8.85, 'slide_tink', 0.55, 'tink')
    evd(8.0, 'slide_hum', 0.3, 'none', tw='hiss', dur=2.3)
    # what-if
    evd(SNAP[0] - 0.03, 'snap_whoosh', 0.6, 'cut', len=0.28)
    evd(SNAP[1], 'snap_twang', 0.8, 'none', tw='twang')
    evd(11.3, 'wi_clack', 0.45, 'none', tw='clack', dur=5.2, rate=6.0)
    evd(12.35, 'rasp1', 0.5, 'none', tw='rasp', dur=1.9, rise=0.5)
    for j, g in enumerate(GROOVE_T):
        evd(g, f'groove{j}', 0.45 + 0.1 * j, 'none', tw='rasp', dur=0.36, rise=0.8 + 0.2 * j)
        ev(g, f'groove_tk{j}', 0.35, 'tick')
    ev(CRACK_T, 'crack', 0.9, 'kw_crack')
    ev(CATCH_T, 'catch_hit', 1.0, 'hit')
    evd(CATCH_T + 0.01, 'catch_zap', 1.0, 'none', tw='zap', dur=0.5)
    ev(CATCH_T + 0.05, 'catch_clank', 0.8, 'clank')
    evd(17.0, 'power_down', 0.6, 'none', tw='down', dur=1.2)
    evd(REWIND2[0], 'rewind2', 0.9, 'hs_rewind', dur=0.40)
    # money shot
    evd(MAST_T[0] - 0.5, 'money_riser', 0.5, 'riser', len=1.0)
    for k, tm in enumerate(MAST_T):
        ev(tm, f'mast_thud{k}', 0.62 - 0.025 * k, 'thud')
        evd(tm + 0.2, f'mast_tink{k}', 0.5, 'tink', f0=900 + 160 * k)
        evd(tm + 0.38, f'mast_tink2_{k}', 0.35, 'tink', f0=980 + 160 * k)
        evd(tm - 0.02, f'mast_pop{k}', 0.4, 'pop', f0=300 + 50 * k)
    # even wear
    evd(22.9, 'run_clack', 0.4, 'none', tw='clack', dur=6.3, rate=5.0)
    for k in range(4):
        evd(23.3 + 1.0 * k, f'sweep{k}', 0.3, 'cut', len=0.6)
    evd(DING_T, 'even_ding', 0.7, 'ding', note=84)
    evd(27.55, 'stagger_pop', 0.5, 'pop', f0=360)
    evd(28.0, 'stagger_ding', 0.5, 'ding', note=88)
    # weights
    ev(30.4, 'weights_clank', 0.5, 'clank')
    evd(SAG_T[0], 'heat_hiss', 0.35, 'none', tw='hiss', dur=0.5)
    ev(DROP_T[1], 'drop_clunk', 0.85, 'clunk')
    evd(DROP_T[0], 'drop_creak', 0.5, 'creak', dur=0.45)
    evd(RISE_T[0], 'rise_creak', 0.5, 'creak', dur=0.6)
    ev(RISE_T[1], 'rise_clunk', 0.8, 'clunk')
    evd(32.7, 'frost_tink', 0.4, 'tink', f0=2200)
    # payoff
    ev(PAY_T, 'pay_hit', 0.9, 'hit')
    evd(PAY_T + 0.05, 'pay_clack', 0.5, 'none', tw='clack', dur=6.5, rate=6.5)
    evd(36.9, 'pay_ding', 0.45, 'ding', note=88)
    return tl


# ------------------------------------------------------------------------------------------- audio extras (tw_ sounds, project-only)
def music_cfg():
    M = dict(drop_at=0, chords=[[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62]],
             roots=[45, 41, 43, 40], pluck_bars=[0, 1], riser=False)
    M.update(pluck_bars='all', mute=[list(MUTE)])
    return dict(bpm=BPM, MUSIC=M)


def tw_sounds(events, sr, dur):
    """Project-only sounds (events with kind 'none' and a 'tw' key): zap, clack (rail clatter), rasp, twang, hiss, down."""
    from scipy.signal import butter, sosfilt
    N = int(sr * dur) + sr
    out = np.zeros(N)
    rng = np.random.default_rng(17)

    def bp(x, f1, f2):
        return sosfilt(butter(2, [f1, min(f2, sr * 0.45)], 'band', fs=sr, output='sos'), x)

    def lp(x, f):
        return sosfilt(butter(2, f, 'low', fs=sr, output='sos'), x)

    def put(sig, t0, g):
        i = int(t0 * sr)
        if i >= N:
            return
        j = min(N, i + len(sig))
        out[i:j] += g * sig[:j - i]
    for e in events:
        kind = e.get('tw')
        if not kind:
            continue
        t0 = e['t']; g = e.get('strength', 0.5)
        d = e.get('dur', 0.4)
        n = int(d * sr); tt = np.arange(n) / sr
        if kind == 'zap':                                      # an electric arc: buzzy crackle with a bright snap
            buzz = np.sign(np.sin(2 * math.pi * 100 * tt)) * 0.3 + np.sin(2 * math.pi * 1400 * tt + 3 * np.sin(2 * math.pi * 61 * tt)) * 0.4
            crack = rng.standard_normal(n) * (rng.random(n) < 0.02) * 3.0
            sig = bp(buzz + bp(rng.standard_normal(n), 2500, 9000) * 0.6 + crack, 180, 11000)
            env = np.exp(-tt / (d * 0.35)) * (1 - np.exp(-tt / 0.002))
            put(sig * env, t0, 0.55 * g)
        elif kind == 'clack':                                  # rail joints: pairs of soft knocks at a steady rate
            rate = e.get('rate', 6.0)
            k = 0
            tk = 0.0
            while tk < d:
                for off in (0.0, 0.085):
                    m = int(0.06 * sr); t2 = np.arange(m) / sr
                    knock = (np.sin(2 * math.pi * 190 * t2) * 0.6 + bp(rng.standard_normal(m), 600, 2600) * 0.5) * np.exp(-t2 / 0.018)
                    fade = min(1.0, (d - tk) / 0.4, (tk + 0.3) / 0.3)
                    put(knock, t0 + tk + off, 0.33 * g * fade)
                k += 1
                tk = k / rate * (1.0 + (0.6 * k / max(1, d * rate) if e.get('slow') else 0.0))
        elif kind == 'rasp':                                   # filtered noise rubbing, building in pitch and level
            rise = e.get('rise', 0.5)
            nz = rng.standard_normal(n)
            mod = 1 + 0.5 * np.sin(2 * math.pi * (14 + 10 * rise) * tt)
            sig = bp(nz, 900 + 900 * rise, 3200 + 2600 * rise) * mod
            env = np.clip(tt / (0.6 * d), 0, 1) ** 1.5 * np.clip((d - tt) / 0.06, 0, 1)
            put(sig * env, t0, 0.42 * g)
        elif kind == 'twang':                                  # a taut wire snapping straight: a falling metallic ring
            n = int(0.7 * sr); tt = np.arange(n) / sr
            f = 520 * np.exp(-tt / 0.5) + 180
            ph_ = 2 * math.pi * np.cumsum(f) / sr
            sig = (np.sin(ph_) + 0.5 * np.sin(2.01 * ph_) + 0.25 * np.sin(3.03 * ph_)) * np.exp(-tt / 0.22)
            put(sig, t0, 0.35 * g)
        elif kind == 'hiss':                                   # a soft electric hiss
            sig = bp(rng.standard_normal(n), 3000, 9000) * np.clip(tt / 0.2, 0, 1) * np.clip((d - tt) / 0.3, 0, 1)
            put(sig, t0, 0.12 * g)
        elif kind == 'down':                                   # power-down: a falling hum
            f = 240 * np.exp(-tt / 0.5) + 30
            ph_ = 2 * math.pi * np.cumsum(f) / sr
            sig = (np.sin(ph_) + 0.3 * np.sin(2 * ph_)) * np.exp(-tt / 0.6)
            put(sig, t0, 0.4 * g)
    return out[:int(sr * dur)]


def tw_mix(workdir):
    """Add the tw_ sounds into music.wav and sfx_only.wav (run after music.py, before voice.py mix)."""
    import wave
    fj = json.load(open(os.path.join(workdir, 'frames.json')))
    for nm in ('music.wav', 'sfx_only.wav'):
        p = os.path.join(workdir, nm)
        with wave.open(p, 'rb') as w:
            sr = w.getframerate(); ch = w.getnchannels()
            x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64).reshape(-1, ch) / 32767.0
        extra = tw_sounds(fj['events'], sr, x.shape[0] / sr)
        extra = extra[:x.shape[0]]
        y = x + extra[:, None] * 0.8
        pk = np.max(np.abs(y)) + 1e-9
        if pk > 0.95:
            y = np.tanh(y * 1.1) / np.tanh(1.1)
            y *= 0.92 / (np.max(np.abs(y)) + 1e-9)
        with wave.open(p, 'wb') as w:
            w.setnchannels(ch); w.setsampwidth(2); w.setframerate(sr)
            w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
    print('tw_mix: added project sounds')


# ------------------------------------------------------------------------------------------- tints (applied in the encode)
def tint(t):
    """(amount, mul_rgb, add_rgb, sat) per frame: the what-if's cool pale-blue world, the summer and winter tints."""
    a = 0.0; mul = (1, 1, 1); addc = (0, 0, 0); sat = 1.0
    if WHATIF[0] <= t < REWIND2[1]:
        a = 1.0
        if t >= REWIND2[0]:
            a = 1.0 - smooth((t - REWIND2[0]) / (REWIND2[1] - REWIND2[0]))
        return a, (0.90, 0.98, 1.10), (0.02, 0.04, 0.07), 0.62
    if SUMMER[0] <= t < SUMMER[1]:
        a = smooth(c01((t - SUMMER[0]) / 0.15)) * (1 - smooth(c01((t - (SUMMER[1] - 0.15)) / 0.15)))
        return 0.25 * a, (1.02, 1.0, 0.97), (0.0, 0.0, 0.0), 1.0
    if WINTER[0] <= t < WINTER[1]:
        a = smooth(c01((t - WINTER[0]) / 0.15))
        if t > WINTER[1] - 0.06:
            a *= c01((WINTER[1] - t) / 0.06)
        return 0.9 * a, (0.92, 1.0, 1.09), (0.05, 0.07, 0.09), 0.72
    return 0.0, mul, addc, sat


# ------------------------------------------------------------------------------------------- Blender shading (world_hook)
def _nodes(m):
    nt = m.node_tree
    return nt, nt.nodes, nt.links


def _key_series(sock, fn, nfr, fps, eps=1e-4):
    last = None
    for f in range(nfr):
        v = round(float(fn(f / fps)), 4)
        nxt = round(float(fn((f + 1) / fps)), 4) if f < nfr - 1 else v
        if last is None or abs(v - last) > eps or abs(nxt - v) > eps or f == nfr - 1:
            sock.default_value = v
            sock.keyframe_insert('default_value', frame=f + 1)
        last = v


def _find_bsdf(m):
    return next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)


def world_hook(bpy, sc, world):
    """Blender only: HDRI sky, the wire's summer and winter glow, the window glow, per-shot exposure."""
    fps = sc.render.fps
    nfr = sc.frame_end
    if sc.camera is not None:
        sc.camera.data.clip_end = 4000.0
        sc.camera.data.clip_start = 0.02
    if ph is not None:
        path = os.path.join(ph.ASSETS, 'hdri', f'{HDRI}_1k.hdr')
        if not os.path.exists(path):
            os.makedirs(os.path.dirname(path), exist_ok=True)
            url = ph._pick(ph.files(HDRI)['hdri'], '1k')['hdr']['url']
            ph._get(url, path)
        img = bpy.data.images.load(path)
        px = np.array(img.pixels[:], np.float32).reshape(img.size[1], img.size[0], 4)[..., :3].sum(-1)
        iy, ix = np.unravel_index(int(px.argmax()), px.shape)
        u = (ix + 0.5) / img.size[0]
        sun_az_img = 180.0 - (u - 0.5) * 360.0
        want = 90.0 - SUN_AZ
        rot = math.radians(sun_az_img - want)
        nt = world.node_tree
        bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
        env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = img
        mp = nt.nodes.new('ShaderNodeMapping'); tc = nt.nodes.new('ShaderNodeTexCoord')
        mp.inputs['Rotation'].default_value = (0.0, 0.0, rot)
        nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
        nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
        wt = float(os.environ.get('TW_WARM', '1.4'))
        lp = nt.nodes.new('ShaderNodeLightPath'); mulc = nt.nodes.new('ShaderNodeMix'); mulc.data_type = 'RGBA'
        mulc.blend_type = 'MULTIPLY'; mulc.inputs['Factor'].default_value = 1.0
        mulc.inputs[7].default_value = (1.0 + 0.14 * wt, 1.0 + 0.01 * wt, 1.0 - 0.16 * wt, 1.0)
        mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
        nt.links.new(env.outputs['Color'], mulc.inputs[6])
        nt.links.new(lp.outputs['Is Diffuse Ray'], mix.inputs['Factor'])
        nt.links.new(env.outputs['Color'], mix.inputs[6]); nt.links.new(mulc.outputs[2], mix.inputs[7])
        sky = nt.nodes.new('ShaderNodeMix'); sky.data_type = 'RGBA'; sky.blend_type = 'MULTIPLY'
        sky.inputs['Factor'].default_value = 1.0; sky.inputs[7].default_value = (0.64, 0.68, 0.74, 1.0)
        nt.links.new(mix.outputs[2], sky.inputs[6])
        cam = nt.nodes.new('ShaderNodeMix'); cam.data_type = 'RGBA'
        nt.links.new(lp.outputs['Is Camera Ray'], cam.inputs['Factor'])
        nt.links.new(mix.outputs[2], cam.inputs[6]); nt.links.new(sky.outputs[2], cam.inputs[7])
        nt.links.new(cam.outputs[2], bg.inputs['Color'])
        bg.inputs['Strength'].default_value = float(os.environ.get('TW_HDRI', '1.5'))
        print(f'world_hook: {HDRI}, rotation {math.degrees(rot):.1f} deg', flush=True)
    m = bpy.data.materials.get('trace')
    if m is not None:
        nt, N, L = _nodes(m)
        N.clear()
        o = N.new('ShaderNodeOutputMaterial'); tr = N.new('ShaderNodeBsdfTransparent')
        em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (0.62, 0.82, 1.0, 1.0); em.inputs['Strength'].default_value = 4.0
        lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
        mr = N.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 0.0; mr.inputs['To Max'].default_value = 1.0
        pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 0.6
        inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
        L.new(lw.outputs['Facing'], inv.inputs[1]); L.new(inv.outputs[0], pw.inputs[0])
        mx = N.new('ShaderNodeMixShader')
        L.new(pw.outputs[0], mx.inputs['Fac']); L.new(tr.outputs['BSDF'], mx.inputs[1]); L.new(em.outputs['Emission'], mx.inputs[2])
        L.new(mx.outputs['Shader'], o.inputs['Surface'])
    m = bpy.data.materials.get('win')
    if m is not None:
        b = _find_bsdf(m)
        if b is not None:
            def wglow(t):
                if CATCH_T + 0.1 <= t < REWIND2[1]:
                    tau = t - CATCH_T - 0.1
                    if tau < 0.5:
                        return 0.9 if int(tau / 0.09) % 2 else 0.0
                    return 0.0
                return 0.9
            nt, N, L = _nodes(m)
            v = N.new('ShaderNodeValue'); _key_series(v.outputs[0], wglow, nfr, fps)
            b.inputs['Emission Color'].default_value = (1.0, 0.95, 0.85, 1.0)
            L.new(v.outputs[0], b.inputs['Emission Strength'])
    # the wires: a soft warm glow in the summer heat, a pale frost glow in the winter cold
    m = bpy.data.materials.get('cw')
    if m is not None:
        b = _find_bsdf(m)
        if b is not None:
            def heat(t):
                if SUMMER[0] + 0.05 <= t < SUMMER[1]:
                    return 0.75 + 0.25 * math.sin(2 * math.pi * 7.0 * t)
                return 0.0

            def cold(t):
                return 1.0 if WINTER[0] + 0.05 <= t < WINTER[1] else 0.0
            nt, N, L = _nodes(m)
            vh = N.new('ShaderNodeValue'); vc = N.new('ShaderNodeValue')
            _key_series(vh.outputs[0], heat, nfr, fps); _key_series(vc.outputs[0], cold, nfr, fps)
            c1 = N.new('ShaderNodeMix'); c1.data_type = 'RGBA'
            c1.inputs[6].default_value = (1.0, 0.88, 0.62, 1.0); c1.inputs[7].default_value = (0.70, 0.90, 1.0, 1.0)
            L.new(vc.outputs[0], c1.inputs['Factor'])
            add_ = N.new('ShaderNodeMath'); add_.operation = 'ADD'
            L.new(vh.outputs[0], add_.inputs[0]); L.new(vc.outputs[0], add_.inputs[1])
            mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 0.9
            L.new(add_.outputs[0], mul.inputs[0])
            L.new(c1.outputs[2], b.inputs['Emission Color'])
            L.new(mul.outputs[0], b.inputs['Emission Strength'])
    base = BLENDER['exposure']
    for f in range(nfr):
        t = f / fps
        sc.view_settings.exposure = base + exposure_extra(t)
        sc.keyframe_insert(data_path='view_settings.exposure', frame=f + 1)


EXPO = [(0.0, 0.0), (34.10, 0.0), (34.15, 0.18), (36.25, 0.18), (36.3, 0.0), (38.25, 0.0), (38.3, -0.15)]                              # (t, extra exposure) keys, tuned on look tests


def exposure_extra(t):
    ks = EXPO
    if t <= ks[0][0]:
        return ks[0][1]
    for (a, va), (b, vb) in zip(ks, ks[1:]):
        if t < b:
            return va + (vb - va) * smooth((t - a) / (b - a))
    return ks[-1][1]


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(out, exist_ok=True)
    build()
    rk.write_scene(os.path.join(out, 'scene.bin'))
    timeline().export(DUR, camera, lights, out, subframes=int(os.environ.get('ROOM_SUB', '1')))
    json.dump(music_cfg(), open(os.path.join(out, 'music.json'), 'w'))
