"""How Do You Build Your Own Lake? (V13): a narrated explainer, about 40 s, realism kit, outdoors, a cut-block valley.

A floating square block of river valley (green hills, low-poly pines, clean rock layers in the cut faces). The river runs
north to south (upstream is +y); the gorge (the narrowest spot) is at y = 0, the town sits downstream in the south.
0 Hook (teaser): the finished dam, the spillway surging at the lens; a fast pull back and up; a rewind to the empty valley.
1 The valley: pines and houses pop in; a ghost dam marks the narrowest spot.
2 X-ray: the east hill fades, the diversion tunnel bores through it; the river swings in; the old bed drains dry.
3 Money shot: the dam rises block by block in a checkerboard of pour lifts.
4 A fresh block steams; the next lands on top; x-ray cooling pipes glow inside.
5 A section slice (a separate diagram block): thick at the bottom; pressure arrows grow with depth.
6 A gate slams over the tunnel; the valley fills in time-lapse.
7 X-ray: water runs down the penstocks, the turbines spin; a glow pulse runs along the power lines.
8 Payoff: the town's windows pop on in a cascade; a family waves from the jetty; a drifting final wide.

Units: metres. x = east, y = north, z = up; the valley floor is at z = 0.
    ROOM_REST=1 ...   the finished valley; the camera steps through the stations (start poses; ROOM_END=1 end poses)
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
DUR = 40.2 if not REST else 30.0
BPM = 120.0
CAPTIONS = []                                    # no on-screen text
I4 = np.eye(4)

# ------------------------------------------------------------------------------------------- the valley
BX0, BX1, BY0, BY1, BZ = -30.0, 30.0, -34.0, 36.0, -7.0
GRID = 0.5
LAKE = 12.4                                      # the full lake level
RIV_Z = -0.25                                    # the river surface
BED = -0.9                                       # the riverbed
HDRI = 'kloofendal_48d_partly_cloudy_puresky'
SUN_AZ = 150.0


def sst(u):
    u = np.clip(u, 0.0, 1.0)
    return u * u * (3 - 2 * u)


def rx(y):
    """The river's centre line x(y): gentle bends, straighter through the gorge."""
    y = np.asarray(y, float)
    return 1.7 * np.sin(y / 8.0 + 0.5) * (1 - 0.55 * np.exp(-(y / 7.0) ** 2)) + 0.6 * np.sin(y / 3.1 + 1.0) * (np.abs(y) > 14)


def wf(y):
    """Half-width of the flat valley floor."""
    y = np.asarray(y, float)
    up = 5.0 + 9.0 * sst((y - 5.0) / 9.0)
    dn = 5.0 + 12.0 * sst((-y - 5.0) / 9.0)
    return np.where(y > 0, up, dn)


def hh(y):
    y = np.asarray(y, float)
    return np.where(y > 0, 16.0 + 1.0 * np.exp(-(y / 8.0) ** 2), 10.0 + 7.0 * np.exp(-(y / 9.0) ** 2))


def wsl(y):
    y = np.asarray(y, float)
    return 8.5 + 3.0 * sst((np.abs(y) - 4.0) / 10.0)


XT = 12.0                                        # the diversion tunnel axis (x) and its centre height
ZT, RT = 0.75, 1.15


def terrain0(x, y):
    x = np.asarray(x, float); y = np.asarray(y, float)
    d = np.abs(x - rx(y))
    u = (d - wf(y)) / wsl(y)
    z = hh(y) * sst(u)
    roll = (1.3 * np.sin(x / 5.3 + 0.7 * np.cos(y / 6.1)) * np.cos(y / 4.7 + 0.3) + 0.8 * np.sin((x + y) / 3.3)
            + 0.5 * np.cos(x / 2.1 - y / 2.9))
    z = z + roll * sst(u * 1.6) * (0.35 + 0.65 * sst((u - 0.6) / 0.8))
    z = z + 0.18 * np.sin(x * 0.9 + y * 0.6) * sst((d - wf(y) + 1.0) / 2.0)
    bed = BED * (1 - sst((d - 1.7) / 1.3))
    return z + bed


def portal_ys():
    """Where the tunnel axis leaves the hill (terrain over the axis drops to 2.9)."""
    ys = np.linspace(-16, 16, 641)
    zz = terrain0(np.full_like(ys, XT), ys)
    inside = zz > 2.9
    idx = np.where(inside)[0]
    return float(ys[idx[0]]), float(ys[idx[-1]])


Y_OUT, Y_IN = portal_ys()


def terrain(x, y):
    """The valley with the portal aprons cut flat in front of the tunnel ends."""
    x = np.asarray(x, float); y = np.asarray(y, float)
    z = terrain0(x, y)
    ax = np.abs(x - XT)
    outside = (y > Y_IN) | (y < Y_OUT)
    along = np.where(y > Y_IN, y - Y_IN, Y_OUT - y)
    wall = 0.05 + 30.0 * sst((ax - 2.2) / 3.0) + 30.0 * sst((along - 6.0) / 3.0)
    return np.where(outside, np.minimum(z, wall), z)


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
    """Face normals for a triangle soup (flat shading)."""
    fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    fn /= (np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12)
    return P, np.repeat(fn[:, None, :], 3, axis=1)


def quad(a, b, c, d, n):
    return oriented((np.array([[a, b, c], [a, c, d]], float), None), n)


def cat(parts):
    parts = [p for p in parts if p is not None and len(p[0])]
    return np.concatenate([p[0] for p in parts]), np.concatenate([p[1] for p in parts])


def card(inst, m):
    add(inst, (np.array([[[-0.5, 0, -0.5], [0.5, 0, -0.5], [0.5, 0, 0.5]], [[-0.5, 0, -0.5], [0.5, 0, 0.5], [-0.5, 0, 0.5]]]),
               np.array([[[0, -1.0, 0]] * 3] * 2)), m)


def tri_sel(P, N, keep):
    return P[keep], N[keep]


# ------------------------------------------------------------------------------------------- materials
DUSTY = (112, 140, 168)
PINE = (68, 120, 58)


def materials():
    mat('grass', tex=3, col=srgb(112, 168, 80), p=(0.10,))
    mat('grass2', tex=3, col=srgb(124, 176, 86), p=(0.10,))
    mat('cliff', tex=3, col=srgb(196, 196, 190), p=(0.10,))
    mat('bed', tex=3, col=srgb(206, 198, 180), p=(0.12,))
    mat('hillx', tex=3, col=srgb(112, 168, 80), p=(0.10,))        # the east hill over the tunnel (fades in x-ray)
    mat('pocket', tex=3, col=srgb(214, 208, 192), p=(0.08,))
    mat('soil', tex=3, col=srgb(178, 164, 140), p=(0.06,))          # the thin topsoil band of the cut faces
    mat('rock_g', tex=3, col=srgb(196, 198, 196), p=(0.08,))        # light grey strata
    mat('rock_s', tex=3, col=srgb(222, 210, 184), p=(0.06,))        # pale sand strata
    mat('base', col=srgb(212, 224, 234), rough=0.9)
    mat('conc', tex=3, col=srgb(222, 222, 218), p=(0.04,))          # the dam blocks
    mat('conc_c', tex=3, col=srgb(222, 222, 218), p=(0.04,))        # the cooling block (x-ray)
    mat('conc_p', tex=3, col=srgb(222, 222, 218), p=(0.04,))        # the penstock columns (x-ray)
    mat('conc_s', tex=3, col=srgb(222, 222, 218), p=(0.04,))        # the section slice
    mat('fresh', tex=3, col=srgb(196, 198, 198), p=(0.04,))         # a fresh, wet pour
    mat('wet', col=srgb(150, 154, 158), rough=0.18, f0=0.05, glossy=True)
    mat('road', tex=3, col=srgb(226, 222, 212), p=(0.04,))
    mat('rail', col=srgb(236, 238, 238), rough=0.35, f0=0.05, glossy=True)
    mat('gate', col=srgb(*DUSTY), rough=0.40, f0=0.05, glossy=True)   # the accent: spillway gates, turbine casings
    mat('steel', col=srgb(170, 176, 182), rough=0.28, f0=0.3, glossy=True)
    mat('wall_w', col=srgb(244, 244, 242), rough=0.7)
    mat('roof', col=srgb(196, 200, 204), rough=0.6)
    mat('roof2', col=srgb(214, 208, 198), rough=0.6)
    mat('door', col=srgb(206, 176, 134), rough=0.6)
    mat('winoff', col=srgb(150, 170, 184), rough=0.08, f0=0.06, glossy=True)
    mat('winon', col=srgb(255, 240, 210), rough=0.5, emis=(11.0, 9.0, 6.2))
    mat('hedge', col=srgb(72, 118, 58), rough=0.85)
    mat('ph_x', col=srgb(244, 244, 242), rough=0.7)                 # the powerhouse shell (x-ray)
    mat('pine', col=srgb(*PINE), rough=0.75)
    mat('pine2', col=srgb(60, 110, 56), rough=0.75)
    mat('trunk', col=srgb(120, 100, 84), rough=0.8)
    mat('water', col=srgb(70, 190, 200), rough=0.04, f0=0.03, glossy=True)
    mat('river', col=srgb(70, 180, 196), rough=0.04, f0=0.03, glossy=True)
    mat('wsec', col=srgb(150, 220, 230), rough=0.1)
    mat('rsec', col=srgb(120, 200, 214), rough=0.1)
    mat('foam', col=srgb(236, 248, 250), rough=0.2)
    mat('spray', col=srgb(246, 250, 252), rough=0.9)
    mat('dust', col=srgb(222, 214, 196), rough=0.95)
    mat('steam', col=srgb(248, 250, 252), rough=0.95)
    mat('tun', col=srgb(214, 222, 228), rough=0.5, emis=(0.18, 0.30, 0.38))
    mat('tunrim', col=srgb(120, 210, 255), rough=0.5, emis=(0.35, 1.2, 2.2))
    mat('flow', col=srgb(60, 200, 255), rough=0.3, emis=(0.2, 1.6, 3.6))
    mat('cool', col=srgb(80, 180, 255), rough=0.3, emis=(0.2, 0.9, 2.4))
    mat('pen', col=srgb(232, 236, 238), rough=0.35, f0=0.05, glossy=True)
    mat('glow', col=srgb(255, 246, 226), rough=0.5, emis=(9.0, 8.2, 6.4))
    mat('arrow', col=srgb(120, 196, 240), rough=0.4, emis=(0.25, 0.75, 1.3))
    mat('ghost', col=srgb(170, 214, 240), rough=0.4, emis=(0.5, 0.9, 1.3))
    mat('gwater', col=srgb(110, 200, 220), rough=0.1)
    mat('deck', col=srgb(206, 180, 146), rough=0.7)
    mat('helmet', col=srgb(246, 246, 244), rough=0.3, f0=0.05, glossy=True)
    mat('cable', col=srgb(92, 96, 102), rough=0.5)
    mat('pylon', col=srgb(196, 200, 204), rough=0.45, f0=0.05, glossy=True)
    mat('leaf', col=srgb(92, 140, 72), rough=0.8)
    mat('sky', col=(0, 0, 0), emis=(0.78, 0.86, 0.98))
    mat('mtn', col=srgb(164, 182, 204), rough=0.9)
    mat('mtn2', col=srgb(150, 176, 178), rough=0.9)
    mat('snow', col=srgb(242, 246, 250), rough=0.6)
    mat('pulse', col=srgb(170, 236, 255), rough=0.5, emis=(1.6, 3.6, 4.6))
    mat('boat_b', col=srgb(*DUSTY), rough=0.35, f0=0.05, glossy=True)
    mat('boat_y', col=srgb(238, 214, 140), rough=0.35, f0=0.05, glossy=True)
    mat('boat_s', col=srgb(150, 178, 140), rough=0.35, f0=0.05, glossy=True)
    mat('boat_w', col=srgb(244, 244, 240), rough=0.35, f0=0.05, glossy=True)
    mat('roof_s', col=srgb(172, 192, 166), rough=0.6)
    mat('roof_b', col=srgb(146, 166, 188), rough=0.6)
    mat('fl_y', col=srgb(242, 214, 96), rough=0.8)
    mat('fl_l', col=srgb(176, 152, 204), rough=0.8)
    mat('fl_w', col=srgb(248, 248, 244), rough=0.8)
    mat('fl_c', col=srgb(236, 132, 106), rough=0.8)
    mat('gtree', col=srgb(96, 150, 70), rough=0.8)


def kit_looks():
    if ph is None or not KIT:
        return
    for m, c in (('grass', (112, 166, 80)), ('grass2', (124, 176, 86)), ('hillx', (112, 166, 80))):
        ph.texture(m, 'grass_ground', tile=3.0, tint=srgb(*c), tint_amount=0.6, detail=0.7, rough=0.95)
    ph.texture('cliff', 'aerial_rocks_02', tile=14.0, tint=srgb(204, 204, 198), tint_amount=0.8, detail=0.6)
    ph.texture('bed', 'dry_riverbed_rock', tile=2.5, tint=srgb(210, 202, 186), tint_amount=0.8, detail=0.7)
    ph.texture('pocket', 'gray_rocks', tile=3.0, tint=srgb(214, 208, 194), tint_amount=0.85, detail=0.5)
    ph.texture('rock_g', 'gray_rocks', tile=3.5, tint=srgb(198, 200, 198), tint_amount=0.85, detail=0.55)
    ph.texture('rock_s', 'coast_sand_03', tile=3.0, tint=srgb(224, 212, 188), tint_amount=0.85, detail=0.55)
    ph.texture('soil', 'brown_mud_dry', tile=2.0, tint=srgb(178, 164, 142), tint_amount=0.85, detail=0.5)
    for m in ('conc', 'conc_c', 'conc_p', 'conc_s'):
        ph.texture(m, 'concrete_layers_02', tile=2.4, tint=srgb(228, 228, 224), tint_amount=0.88, detail=0.75, normal=1.2)
    ph.texture('fresh', 'concrete_floor_02', tile=2.0, tint=srgb(188, 190, 192), tint_amount=0.9, detail=0.5)
    ph.texture('road', 'concrete_pavement', tile=2.0, tint=srgb(226, 222, 212), tint_amount=0.9, detail=0.35)
    ph.texture('wall_w', 'white_plaster_02', tile=2.0, tint=srgb(244, 244, 242), tint_amount=0.95, detail=0.18)
    ph.texture('ph_x', 'white_plaster_02', tile=2.0, tint=srgb(244, 244, 242), tint_amount=0.95, detail=0.18)
    ph.texture('deck', 'wood_floor_deck', tile=2.0, rot=90, tint=srgb(206, 184, 152), tint_amount=0.85, detail=0.45)


# ------------------------------------------------------------------------------------------- the block
PATCH = (XT - 4.0, XT + 4.0, Y_OUT - 0.6, Y_IN + 0.6)        # the x-ray patch over the tunnel (x0, x1, y0, y1)
STRATA = [(BZ - 1, -4.0, 'rock_g'), (-4.0, -1.5, 'rock_s'), (-1.5, 3.0, 'rock_g'), (3.0, 7.0, 'rock_s'), (7.0, 11.0, 'rock_g'),
          (11.0, 40.0, 'rock_s')]


def in_patch(x, y):
    return (x > PATCH[0]) & (x < PATCH[1]) & (y > PATCH[2]) & (y < PATCH[3])


def build_terrain():
    xs = np.arange(BX0, BX1 + 1e-6, GRID); ys = np.arange(BY0, BY1 + 1e-6, GRID)
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    Z = terrain(X, Y)
    V = np.stack([X, Y, Z], -1)
    # smooth normals from the height field
    gx, gy = np.gradient(Z, GRID, GRID)
    Nn = np.stack([-gx, -gy, np.ones_like(Z)], -1); Nn /= np.linalg.norm(Nn, axis=2, keepdims=True)
    P, N = gtri(V, Nn)
    nq = (len(xs) - 1) * (len(ys) - 1)
    cx = 0.5 * (X[:-1, :-1] + X[1:, 1:]).reshape(-1); cy = 0.5 * (Y[:-1, :-1] + Y[1:, 1:]).reshape(-1)
    slope = np.hypot(gx, gy)
    sl = 0.25 * (slope[:-1, :-1] + slope[1:, :-1] + slope[1:, 1:] + slope[:-1, 1:]).reshape(-1)
    d = np.abs(cx - rx(cy))
    cx2, cy2, sl2, d2 = [np.concatenate([a, a]) for a in (cx, cy, sl, d)]
    patch = in_patch(cx2, cy2)
    bedm = d2 < 2.35
    cliffm = (sl2 > 1.30) & ~bedm
    rng = np.random.default_rng(5)
    g2 = (np.sin(cx2 / 4.0) * np.cos(cy2 / 5.0) + 0.3 * rng.standard_normal(len(cx2))) > 0.35
    for nm, sel, m in (('terr', ~patch & bedm, 'bed'), ('terr', ~patch & cliffm, 'cliff'), ('terr', ~patch & ~bedm & ~cliffm & ~g2, 'grass'),
                       ('terr', ~patch & ~bedm & ~cliffm & g2, 'grass2'), ('hillx', patch, 'hillx')):
        if sel.any():
            add(nm, (P[sel], N[sel]), m)
    # the cut faces: strata bands under a thin topsoil band
    def face(line, normal):
        (xa, ya), (xb, yb) = line
        n = int(round(max(abs(xb - xa), abs(yb - ya)) / GRID)) + 1
        lx = np.linspace(xa, xb, n); ly = np.linspace(ya, yb, n)
        zt = terrain(lx, ly)
        top_soil = zt - 0.55
        for z0, z1, m in STRATA:
            lo = np.clip(np.full(n, z0), BZ, top_soil); hi = np.clip(np.full(n, z1), BZ, top_soil)
            lo = np.maximum(lo, BZ)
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
    # the pale ground far below, and a sky box for the code renderer
    add('base', quad((-500, -500, BZ - 14), (500, -500, BZ - 14), (500, 500, BZ - 14), (-500, 500, BZ - 14), (0, 0, 1)), 'base')


def build_pocket():
    """The x-ray pocket under the hill patch: pale rock walls and floor, seen only while the patch is faded."""
    x0, x1, y0, y1 = PATCH
    zb = -1.4
    for (xa, ya), (xb, yb), n in (((x0, y0), (x1, y0), (0, 1, 0)), ((x0, y1), (x1, y1), (0, -1, 0)),
                                  ((x0, y0), (x0, y1), (1, 0, 0)), ((x1, y0), (x1, y1), (-1, 0, 0))):
        m = int(round(max(abs(xb - xa), abs(yb - ya)) / GRID)) + 1
        lx = np.linspace(xa, xb, m); ly = np.linspace(ya, yb, m)
        zt = terrain(lx, ly) - 0.02
        Vf = np.zeros((m, 2, 3)); Vf[:, 0] = np.stack([lx, ly, np.full(m, zb)], 1); Vf[:, 1] = np.stack([lx, ly, zt], 1)
        add('pocket', oriented(gtri(Vf), n), 'pocket')
    add('pocket', quad((x0, y0, zb), (x1, y0, zb), (x1, y1, zb), (x0, y1, zb), (0, 0, 1)), 'pocket')


# ------------------------------------------------------------------------------------------- water
def ribbon(pts, w, z):
    """A flat water ribbon along a polyline (x, y) of width w at height z."""
    pts = np.asarray(pts, float)
    d = np.gradient(pts, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-12
    nrm = np.stack([-d[:, 1], d[:, 0]], 1)
    L = pts + nrm * w / 2; Rr = pts - nrm * w / 2
    V = np.zeros((len(pts), 2, 3))
    V[:, 0, :2] = Rr; V[:, 1, :2] = L; V[:, :, 2] = z
    return oriented(gtri(V), (0, 0, 1))


def river_pts(y0, y1, step=0.5):
    ys = np.arange(y0, y1 + 1e-6, step)
    return np.stack([rx(ys), ys], 1)


DIV_IN = None
DIV_OUT = None


def build_water():
    global DIV_IN, DIV_OUT
    add('riv_up', ribbon(river_pts(14.0, BY1), 5.0, RIV_Z), 'river')
    add('riv_ma', ribbon(river_pts(-9.0, 14.0), 5.0, RIV_Z), 'river')
    add('riv_mb', ribbon(river_pts(-15.5, -9.0), 5.0, RIV_Z), 'river')
    add('riv_dn', ribbon(river_pts(BY0, -15.5), 5.0, RIV_Z), 'river')
    # the river's cut sections on the south and north faces (aquarium look)
    for y, n in ((BY0, (0, -1, 0)), (BY1, (0, 1, 0))):
        xs = np.linspace(float(rx(y)) - 2.5, float(rx(y)) + 2.5, 21)
        zt = terrain(xs, np.full_like(xs, y))
        Vf = np.zeros((len(xs), 2, 3)); Vf[:, 0] = np.stack([xs, np.full_like(xs, y), np.minimum(zt, RIV_Z)], 1)
        Vf[:, 1] = np.stack([xs, np.full_like(xs, y), np.full_like(xs, RIV_Z)], 1)
        add('rsec_s' if y == BY0 else 'rsec_n', oriented(gtri(Vf), n), 'rsec')
    # the diversion: from the river into the intake apron, and from the outlet apron back to the river
    t = np.linspace(0, 1, 24)
    a = np.array([float(rx(Y_IN + 5.5)), Y_IN + 5.5]); b = np.array([XT, Y_IN - 0.2]); c1 = np.array([XT - 1.0, Y_IN + 5.0])
    DIV_IN = np.array([(1 - u) ** 2 * a + 2 * u * (1 - u) * c1 + u * u * b for u in t])
    a = np.array([XT, Y_OUT + 0.2]); b = np.array([float(rx(Y_OUT - 5.0)), Y_OUT - 5.0]); c1 = np.array([XT - 0.6, Y_OUT - 4.0])
    DIV_OUT = np.array([(1 - u) ** 2 * a + 2 * u * (1 - u) * c1 + u * u * b for u in t])
    add('div_in', ribbon(DIV_IN, 2.6, 0.07), 'river')
    add('div_out', ribbon(DIV_OUT, 2.6, 0.07), 'river')
    # the lake: a flat sheet (moved to the level), upstream of the dam; its north cut-face section is masked by the level
    xs = np.linspace(BX0, BX1, 121)
    ys_up = np.array([dam_y(min(abs(x), XD), DAM_R) + 0.05 for x in xs])
    V = np.zeros((len(xs), 2, 3))
    V[:, 0] = np.stack([xs, ys_up, np.zeros_like(xs)], 1); V[:, 1] = np.stack([xs, np.full_like(xs, BY1), np.zeros_like(xs)], 1)
    add('lake', oriented(gtri(V), (0, 0, 1)), 'water')
    xs = np.linspace(BX0, BX1, 121)
    zt = terrain(xs, np.full_like(xs, BY1))
    top = np.full_like(xs, LAKE + 0.02)
    Vf = np.zeros((len(xs), 2, 3)); Vf[:, 0] = np.stack([xs, np.full_like(xs, BY1), np.minimum(zt, top)], 1)
    Vf[:, 1] = np.stack([xs, np.full_like(xs, BY1), top], 1)
    add('lsec', oriented(gtri(Vf), (0, 1, 0)), 'wsec')
    # the tailrace: from the powerhouse to the river
    pts = np.array([(PH[0] + 0.5 * (PH[1] - PH[0]), PH[2] - 0.2), (PH[0] + 2.0, PH[2] - 2.0), (float(rx(-19.0)) - 0.5, -19.0)])
    tt = np.linspace(0, 1, 16)
    tp = np.array([(1 - u) ** 2 * pts[0] + 2 * u * (1 - u) * pts[1] + u * u * pts[2] for u in tt])
    add('tail', ribbon(tp, 2.4, 0.06), 'river')


# ------------------------------------------------------------------------------------------- the tunnel
TUN_SEG = 8


def build_tunnel():
    L0, L1 = Y_OUT - 0.3, Y_IN + 0.3
    edges = np.linspace(L0, L1, TUN_SEG + 1)
    for k in range(TUN_SEG):
        a, b = edges[k], edges[k + 1]
        nm = f'tun{k}'
        add(nm, tube([(XT, a, ZT), (XT, b, ZT)], RT, n=18, caps=False), 'tun')
        add(nm, tube([(XT, a, ZT), (XT, b, ZT)], RT * 0.92, n=18, caps=False), 'tun')
        for yy in (a + 0.06, b - 0.06):
            prof = [(RT + 0.06 + 0.05 * math.cos(q), 0.05 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 8)]
            P, N = lathe(prof, n=24)
            add(nm, xform((P, N), T(XT, yy, ZT) @ R('x', math.pi / 2)), 'tunrim')
    # water in the tunnel (a flat strip low in the bore) and its flow beads
    add('tunw', quad((XT - 0.75, L0, ZT - 0.62), (XT + 0.75, L0, ZT - 0.62), (XT + 0.75, L1, ZT - 0.62), (XT - 0.75, L1, ZT - 0.62), (0, 0, 1)), 'flow')
    for k in range(10):
        add(f'tfl{k}', ellipsoid((0, 0, 0), (0.32, 0.75, 0.18), 8), 'flow')
    # portal headwalls (concrete) at both ends, facing out
    for yy, sg in ((Y_IN, 1), (Y_OUT, -1)):
        nm = 'portal'
        w, h = 2.4, 2.6
        y0, y1 = (yy, yy + 0.5 * sg) if sg > 0 else (yy + 0.5 * sg, yy)
        add(nm, box(XT - w - 0.6, y0, -0.3, XT - RT - 0.08, y1, ZT + RT + 0.9), 'conc')
        add(nm, box(XT + RT + 0.08, y0, -0.3, XT + w + 0.6, y1, ZT + RT + 0.9), 'conc')
        add(nm, box(XT - RT - 0.08, y0, ZT + RT + 0.08, XT + RT + 0.08, y1, ZT + RT + 0.9), 'conc')
    # the closure gate (slides down over the intake)
    add('tgate', box(XT - RT - 0.3, Y_IN + 0.55, -0.4, XT + RT + 0.3, Y_IN + 0.8, ZT + RT + 0.3), 'gate')
    for xx in (XT - RT - 0.45, XT + RT + 0.3):
        add('tguide', box(xx, Y_IN + 0.52, -0.3, xx + 0.15, Y_IN + 0.85, ZT + RT + 3.45), 'steel')
    add('tguide', box(XT - RT - 0.45, Y_IN + 0.52, ZT + RT + 3.45, XT + RT + 0.45, Y_IN + 0.85, ZT + RT + 3.6), 'steel')


# ------------------------------------------------------------------------------------------- the dam
DAM_R = 40.0
DAM_C = (0.0, -DAM_R)
ZL = [-1.4, 0.6, 2.6, 4.6, 6.6, 8.6, 10.6, 12.4, 14.0]      # lift edges
NCOL = 11
XD = 16.5
SPILL = (4, 5, 6)                                           # spillway columns
CREST = 14.0
SPILL_TOP = 12.4
BLOCKS = []                                                 # dict(name, i, k, x, y, z0, z1)


def dam_y(x, r):
    return DAM_C[1] + math.sqrt(max(r * r - x * x, 1e-6))


def th(z):
    """Dam thickness at height z: thickest at the bottom."""
    return 2.6 + 7.6 * (max(0.0, CREST - z) / (CREST - ZL[0])) ** 1.25


def polar(r, a, z):
    return (DAM_C[0] + r * math.sin(a), DAM_C[1] + r * math.cos(a), z)


COL_A = [math.asin(x / DAM_R) for x in np.linspace(-XD, XD, NCOL + 1)]


def block_mesh(a0, a1, z0, z1, gap=0.014, r_out=None, n=5):
    """A curved pour block between angles a0..a1 and heights z0..z1 (upstream face at r = DAM_R)."""
    ga = gap / DAM_R
    a0, a1 = a0 + ga, a1 - ga
    z0g, z1g = z0 + gap, z1 - gap
    ro = DAM_R if r_out is None else r_out
    ri0, ri1 = ro - th(z0g) * (ro / DAM_R), ro - th(z1g) * (ro / DAM_R)
    As = np.linspace(a0, a1, n)
    parts = []
    # top and bottom
    for z, ri, nz in ((z1g, ri1, 1), (z0g, ri0, -1)):
        V = np.array([[polar(ri, a, z), polar(ro, a, z)] for a in As])
        parts.append(oriented(gtri(V), (0, 0, nz)))
    # upstream face (r = ro) and the sloped downstream face
    V = np.array([[polar(ro, a, z0g), polar(ro, a, z1g)] for a in As])
    P, N = gtri(V)
    fn = np.array(polar(1, 0.5 * (a0 + a1), 0)) - np.array(polar(0, 0, 0))
    parts.append(oriented((P, N), (fn[0], fn[1], 0)))
    V = np.array([[polar(ri0, a, z0g), polar(ri1, a, z1g)] for a in As])
    P, N = gtri(V)
    dz = th(z0g) - th(z1g)
    parts.append(oriented((P, N), (-fn[0], -fn[1], dz / max(z1g - z0g, 1e-3) * 0.6)))
    # the two side faces
    for a, sg in ((a0, -1), (a1, 1)):
        Pq = quad(polar(ri0, a, z0g), polar(ro, a, z0g), polar(ro, a, z1g), polar(ri1, a, z1g), (math.cos(a) * sg, -math.sin(a) * sg, 0))
        parts.append(Pq)
    P, N = cat(parts)
    return flat(P)


def col_ground(i):
    """Lowest terrain along column i (over its upstream and downstream faces)."""
    a0, a1 = COL_A[i], COL_A[i + 1]
    zs = []
    for a in np.linspace(a0, a1, 7):
        for r in (DAM_R, DAM_R - 3.0, DAM_R - 7.0):
            x, y, _ = polar(r, a, 0)
            zs.append(float(terrain0(x, y)))
    return min(zs), max(zs)


def build_dam():
    BLOCKS.clear()
    for i in range(NCOL):
        gmin, gmax = col_ground(i)
        top = SPILL_TOP if i in SPILL else CREST
        below = False
        for k in range(len(ZL) - 1):
            z0, z1 = ZL[k], min(ZL[k + 1], top)
            if z1 <= z0 + 0.1:
                continue
            if z1 < gmin + 0.35:                              # buried in the gorge wall
                continue
            zb = z0
            if not below and k > 0:                            # first block on a high wall: reach down into the rock
                zb = max(ZL[0], min(z0, gmin) - 0.6)
            below = True
            nm = f'db{i}_{k}'
            m = 'conc'
            if (i, k) == COOL_BLOCK:
                m = 'conc_c'
            elif i in PEN_COLS:
                m = 'conc_p'
            add(nm, block_mesh(COL_A[i], COL_A[i + 1], zb, z1), m)
            a = 0.5 * (COL_A[i] + COL_A[i + 1])
            x, y, _ = polar(DAM_R - 0.5 * th(0.5 * (z0 + z1)), a, 0)
            BLOCKS.append(dict(name=nm, i=i, k=k, x=x, y=y, z0=zb, z1=z1))
    # spillway piers, the bridge deck on top, railings along the crest
    aL, aR = COL_A[SPILL[0]], COL_A[SPILL[-1] + 1]
    for a in np.linspace(aL, aR, 4):
        da = 0.38 / DAM_R
        add('piers', block_mesh(a - da, a + da, SPILL_TOP - 0.05, CREST - 0.32, gap=0.0, r_out=DAM_R + 0.5, n=2), 'conc')
    # training walls down the spillway face, one per pier (they split the chute into three)
    for a in np.linspace(aL, aR, 4):
        da = 0.24 / DAM_R
        zs = np.linspace(SPILL_TOP - 0.05, 0.3, 22)
        rows_in = [DAM_R - th(z) + 0.25 for z in zs]
        rows_out = [DAM_R - th(z) - 1.1 for z in zs]
        parts = []
        for aa, sg in ((a - da, -1), (a + da, 1)):
            V = np.array([[polar(ri, aa, z), polar(ro, aa, z)] for z, ri, ro in zip(zs, rows_in, rows_out)])
            parts.append(oriented(gtri(V), (math.cos(aa) * sg, -math.sin(aa) * sg, 0)))
        V = np.array([[polar(ro, a - da, z), polar(ro, a + da, z)] for z, ro in zip(zs, rows_out)])
        parts.append(oriented(gtri(V), (-math.sin(a), -math.cos(a), 0.5)))
        z = zs[-1]; ri, ro = rows_in[-1], rows_out[-1]
        parts.append(quad(polar(ri, a - da, z), polar(ro, a - da, z), polar(ro, a + da, z), polar(ri, a + da, z), (0, 0, -1)))
        add('piers', cat(parts), 'conc')
    # the crest road over the spillway (a thin deck between the piers' tops)
    add('bridge', block_mesh(aL + 0.001, aR - 0.001, CREST - 0.30, CREST, gap=0.0, r_out=DAM_R - 0.4, n=9), 'conc')
    # railings on both edges of the crest (posts + rail)
    for r in (DAM_R - 0.15, DAM_R - th(CREST) + 0.15):
        As = np.linspace(COL_A[0] + 0.02, COL_A[-1] - 0.02, 60)
        pts = [polar(r, a, CREST + 1.05) for a in As]
        add('rails', tube(pts, 0.035, n=6), 'rail')
        for a in As[::3]:
            x, y, z = polar(r, a, CREST)
            add('rails', tube([(x, y, z), (x, y, z + 1.05)], 0.03, n=5, caps=False), 'rail')
    # the radial gates (pivot at the downstream top of the piers; they swing up to open)
    for g in range(3):
        a0 = aL + (aR - aL) * g / 3 + 0.40 / DAM_R
        a1 = aL + (aR - aL) * (g + 1) / 3 - 0.40 / DAM_R
        As = np.linspace(a0, a1, 7)
        prof = [(DAM_R + 0.35 - 0.0 * s, SPILL_TOP + 0.02 + 1.75 * s) for s in np.linspace(0, 1, 5)]
        V = np.array([[polar(rr, a, zz) for a in As] for rr, zz in prof])
        P, N = gtri(V)
        fn = np.array(polar(1, 0.5 * (a0 + a1), 0)) - np.array(polar(0, 0, 0))
        add(f'gate{g}', oriented((P, N), (fn[0], fn[1], 0)), 'gate')
        V2 = V.copy()
        V2[..., 0] -= fn[0] * 0.12; V2[..., 1] -= fn[1] * 0.12
        add(f'gate{g}', oriented(gtri(V2), (-fn[0], -fn[1], 0)), 'gate')
        for a in (a0 + 0.004, a1 - 0.004):
            add(f'gate{g}', tube([polar(DAM_R + 0.3, a, SPILL_TOP + 1.7), polar(DAM_R - 1.6, a, SPILL_TOP + 1.9)], 0.07, n=6), 'gate')
    # the spillway chute sheet (hook) over the downstream faces of the spillway columns, and the surge front
    As = np.linspace(aL + 0.4 / DAM_R, aR - 0.4 / DAM_R, 13)
    zs = np.linspace(SPILL_TOP + 0.45, 0.2, 26)
    rows = []
    for z in zs:
        ri = DAM_R - th(z) - 0.14
        if z > SPILL_TOP - 0.2:
            ri = DAM_R - th(SPILL_TOP) * (SPILL_TOP + 0.45 - z) / 0.65 - 0.05
        rows.append([polar(ri, a, z) for a in As])
    # then the flip lip: a short upturn at the toe, throwing the water toward the lens
    ri_t = DAM_R - th(0.2) - 0.14
    for s in (0.35, 0.8, 1.4, 2.1):
        rows.append([polar(ri_t - s, a, 0.2 + 0.25 * s * s) for a in As])
    V = np.array(rows)
    P, N = gtri(V)
    add('chute', oriented((P, N), (0, -1, 0.4)), 'foam')


COOL_BLOCK = (5, 5)
PEN_COLS = (1, 2)
PEN_X = (-11.2, -8.6)
PH = (-13.2, -6.8, -17.8, -13.4)                           # powerhouse x0, x1, y0, y1
PH_H = 4.4


def build_wet():
    i, k = 5, 4
    a0, a1 = COL_A[i] + 0.02 / DAM_R, COL_A[i + 1] - 0.02 / DAM_R
    z = ZL[k + 1] - 0.014 + 0.012
    ri, ro = DAM_R - th(z) + 0.03, DAM_R - 0.03
    As = np.linspace(a0, a1, 6)
    V = np.array([[polar(ri, a, z), polar(ro, a, z)] for a in As])
    add('wet', oriented(gtri(V), (0, 0, 1)), 'wet')


def build_cooling():
    """A serpentine of cool-blue pipes inside the cooling block (seen in x-ray)."""
    i, k = COOL_BLOCK
    a0, a1 = COL_A[i] + 0.004, COL_A[i + 1] - 0.004
    z0, z1 = ZL[k], ZL[k + 1]
    for zz in (z0 + 0.55, z0 + 1.35):
        pts = []
        ro = DAM_R - 0.45; ri = DAM_R - th(zz) + 0.45
        rs = np.linspace(ro, ri, 5)
        for q, r in enumerate(rs):
            As = np.linspace(a0 + 0.008, a1 - 0.008, 8)
            if q % 2:
                As = As[::-1]
            pts += [polar(r, a, zz) for a in As]
        add('coolp', tube(pts, 0.09, n=8), 'cool')
    for k2 in range(8):
        add(f'cfl{k2}', ellipsoid((0, 0, 0), (0.08, 0.08, 0.08), 8), 'glow')


def pen_path(x):
    yu = dam_y(x, DAM_R)
    pts = [(x, yu + 0.8, 5.2), (x, yu - 1.0, 5.2), (x, PH[3] + 2.0, 1.6), (x, PH[3] - 0.8, 1.0), (x, PH[3] - 1.9, 1.0)]
    return np.array(pts, float)


def build_powerhouse():
    x0, x1, y0, y1 = PH
    t = 0.2
    add('phs', box(x0, y0, 0.0, x1, y0 + t, PH_H), 'ph_x')
    add('phs', box(x0, y1 - t, 0.0, x1, y1, PH_H), 'ph_x')
    add('phs', box(x0, y0 + t, 0.0, x0 + t, y1 - t, PH_H), 'ph_x')
    add('phs', box(x1 - t, y0 + t, 0.0, x1, y1 - t, PH_H), 'ph_x')
    add('phs', box(x0 - 0.15, y0 - 0.15, PH_H, x1 + 0.15, y1 + 0.15, PH_H + 0.3), 'ph_x')
    add('phfloor', box(x0 + t, y0 + t, 0.0, x1 - t, y1 - t, 0.12), 'road')
    # penstocks: from the intake on the upstream face, down through the dam into the powerhouse
    for j, x in enumerate(PEN_X):
        P = pen_path(x)
        add('pens', tube([tuple(p) for p in P], 0.5, n=14), 'pen')
        add('pens', tube([tuple(P[0] + np.array([0, 0.25, 0])), tuple(P[0] + np.array([0, -0.2, 0]))], 0.78, n=14), 'gate')
        for k in range(8):
            add(f'pfl{j}_{k}', ellipsoid((0, 0, 0), (0.36, 0.55, 0.36), 8), 'flow')
        # the turbine: a dusty-blue spiral casing, a steel runner, a generator drum above
        cx, cy = x, PH[3] - 2.3
        prof = [(0.75 + 0.42 * math.cos(q), 0.9 + 0.42 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 12)]
        add('casing', lathe(prof, n=28, c=(cx, cy)), 'gate')
        add(f'runner{j}', lathe([(0.0, 0.62), (0.26, 0.62), (0.26, 1.22), (0.0, 1.22)], n=16, c=(0, 0)), 'steel')
        for b in range(8):
            a = 2 * math.pi * b / 8
            Pb = box(0.2, -0.05, 0.66, 0.68, 0.05, 1.18)
            add(f'runner{j}', xform(Pb, R('z', a) @ R('x', 0.35)), 'steel')
        add('gens', lathe([(0.0, 2.0), (0.78, 2.0), (0.82, 2.2), (0.82, 3.0), (0.6, 3.15), (0.0, 3.15)], n=24, c=(cx, cy)), 'gate')
        add('gens', tube([(cx, cy, 1.22), (cx, cy, 2.0)], 0.12, n=10), 'steel')


PYLONS = [(-8.0, -20.0), (-10.5, -23.6), (-13.0, -27.2), (-15.5, -30.8)]
PY_H = 6.5


def pylon_mesh(x, y, h=PY_H):
    parts = []
    legs = [(-0.7, -0.5), (0.7, -0.5), (0.7, 0.5), (-0.7, 0.5)]
    for lx, ly in legs:
        parts.append(tube([(x + lx, y + ly, 0.0), (x + lx * 0.25, y + ly * 0.25, h)], 0.06, n=5, caps=False))
    for z in np.linspace(0.8, h - 0.6, 5):
        f = 1 - 0.75 * z / h
        for (ax, ay), (bx, by) in zip(legs, legs[1:] + legs[:1]):
            parts.append(tube([(x + ax * f, y + ay * f, z), (x + bx * f, y + by * f, z)], 0.035, n=4, caps=False))
    parts.append(box(x - 1.5, y - 0.08, h - 0.9, x + 1.5, y + 0.08, h - 0.75))
    parts.append(box(x - 1.1, y - 0.08, h - 0.2, x + 1.1, y + 0.08, h - 0.05))
    return cat(parts)


def cable_points():
    """The two cables' polylines from the powerhouse roof through the pylons to the town."""
    ends = [(PH[0] + 1.0, PH[2] + 0.5, PH_H + 0.4)] + [(x, y, PY_H - 0.8) for x, y in PYLONS]
    out = []
    for off in (-1.35, 1.35):
        pts = []
        for (ax, ay, az), (bx, by, bz) in zip(ends, ends[1:]):
            for u in np.linspace(0, 1, 12)[:-1]:
                sag = 0.55 * 4 * u * (1 - u)
                pts.append((ax + (bx - ax) * u + off * 0.6, ay + (by - ay) * u, az + (bz - az) * u - sag))
        bx, by, bz = ends[-1]
        pts.append((bx + off * 0.6, by, bz))
        out.append(np.array(pts))
    return out


CABLES = None


def build_power():
    global CABLES
    for k, (x, y) in enumerate(PYLONS):
        add(f'pyl{k}', pylon_mesh(x, y), 'pylon')
    CABLES = cable_points()
    for c in CABLES:
        add('cables', tube([tuple(p) for p in c], 0.03, n=5), 'cable')
    for k in range(2):
        for j in range(5):
            r = 0.15 * (1 - 0.22 * j)
            add(f'glw{k}_{j}', ellipsoid((0, 0, 0), (r, r, r), 10), 'pulse')
    for k in range(len(PYLONS)):
        add(f'pflash{k}', ellipsoid((0, 0, 0), (0.22, 0.22, 0.22), 8), 'pulse')


# ------------------------------------------------------------------------------------------- the town
HOUSES = []                                               # dict(name, x, y, yaw, w, d, h)


def house_mesh(x, y, yaw, w, d, h, roofm):
    M = T(x, y, 0.0) @ R('z', -math.radians(yaw))
    parts = []
    walls = box(-w / 2, -d / 2, -0.3, w / 2, d / 2, h)
    # gable roof: a prism along the local x axis
    o = 0.22
    rz = h + 0.45 * d
    P = np.array([[[-w / 2 - o, -d / 2 - o, h - 0.05], [w / 2 + o, -d / 2 - o, h - 0.05], [w / 2 + o, 0.0, rz]],
                  [[-w / 2 - o, -d / 2 - o, h - 0.05], [w / 2 + o, 0.0, rz], [-w / 2 - o, 0.0, rz]],
                  [[-w / 2 - o, d / 2 + o, h - 0.05], [-w / 2 - o, 0.0, rz], [w / 2 + o, 0.0, rz]],
                  [[-w / 2 - o, d / 2 + o, h - 0.05], [w / 2 + o, 0.0, rz], [w / 2 + o, d / 2 + o, h - 0.05]],
                  [[-w / 2 - o, -d / 2 - o, h - 0.05], [-w / 2 - o, 0.0, rz], [-w / 2 - o, d / 2 + o, h - 0.05]],
                  [[w / 2 + o, -d / 2 - o, h - 0.05], [w / 2 + o, d / 2 + o, h - 0.05], [w / 2 + o, 0.0, rz]]], float)
    roof = flat(P)
    # thickness for the roof: a second, lower skin (so the eaves are not paper thin)
    P2 = P.copy(); P2[..., 2] -= 0.12
    roof2 = flat(P2[:, [0, 2, 1]])
    gab = []
    for sx in (-1, 1):
        gab.append(flat(np.array([[[sx * w / 2, -d / 2, h], [sx * w / 2, d / 2, h], [sx * w / 2, 0.0, rz - 0.1]]], float)))
    door = box(-0.42, -d / 2 - 0.05, 0.0, 0.42, -d / 2 + 0.01, 1.9)
    return M, walls, roof, roof2, gab, door


def build_town():
    HOUSES.clear()
    rng = np.random.default_rng(11)
    spots = []
    for gy in np.arange(-31.0, -19.0, 4.1):
        for gx in np.arange(-25.0, 20.0, 4.6):
            x = gx + rng.uniform(-0.8, 0.8) + (1.6 if int((gy + 40) / 4.1) % 2 else 0.0)
            y = gy + rng.uniform(-0.6, 0.6)
            if abs(x - float(rx(y))) < 4.6 or abs(x - float(rx(y))) > 15.5:
                continue
            if PH[0] - 2.5 < x < PH[1] + 2.5 and y > -21.5:
                continue
            if any(math.hypot(x - px, y - py) < 2.6 for px, py in PYLONS):
                continue
            if float(terrain(x, y)) > 0.6:
                continue
            spots.append((x, y))
    rng.shuffle(spots)
    spots = spots[:26]
    for k, (x, y) in enumerate(spots):
        w = rng.uniform(3.0, 4.0); d = rng.uniform(2.5, 3.1); h = rng.uniform(2.2, 2.8)
        yaw = float(rng.choice([0.0, 90.0, 180.0, 270.0])) + rng.uniform(-6, 6)
        nm = f'hs{k}'
        M, walls, roof, roof2, gab, door = house_mesh(x, y, yaw, w, d, h, 'roof')
        add(nm, xform(walls, M), 'wall_w')
        for g in gab:
            add(nm, xform(g, M), 'wall_w')
        rm = ('roof_s', 'roof', 'roof_b', 'roof', 'roof2')[k % 5]
        add(nm, xform(roof, M), rm)
        add(nm, xform(roof2, M), rm)
        add(nm, xform(door, M), 'door')
        # windows: two on the front, two on the back, one on each end; lit panes ride just in front
        wins = []
        for sy in (-1, 1):
            for wx in (-w * 0.3, w * 0.3):
                if sy < 0 and abs(wx) < 0.7:
                    continue
                wins.append(((wx - 0.46, sy * (d / 2 + 0.012), 0.85), (wx + 0.46, sy * (d / 2 + 0.012), 1.85), sy))
        for sx in (-1, 1):
            wins.append(((sx * (w / 2 + 0.012), -0.46, 0.85), (sx * (w / 2 + 0.012), 0.46, 1.85), 0))
        for (ax, ay, az), (bx, by, bz), sy in wins:
            if sy == 0:
                Pw = quad((ax, ay, az), (ax, by, az), (ax, by, bz), (ax, ay, bz), (np.sign(ax), 0, 0))
                Pl = quad((ax * 1.004, ay, az), (ax * 1.004, by, az), (ax * 1.004, by, bz), (ax * 1.004, ay, bz), (np.sign(ax), 0, 0))
            else:
                Pw = quad((ax, ay, az), (bx, ay, az), (bx, ay, bz), (ax, ay, bz), (0, sy, 0))
                Pl = quad((ax, ay * 1.006, az), (bx, ay * 1.006, az), (bx, ay * 1.006, bz), (ax, ay * 1.006, bz), (0, sy, 0))
            add(nm, xform(Pw, M), 'winoff')
            add(f'wl{k}', xform(Pl, M), 'winon')
        # a little garden: a hedge along one side
        hx = 1 if k % 2 else -1
        hedge = box(hx * (w / 2 + 0.5), -d / 2 - 0.6, 0.0, hx * (w / 2 + 0.85), d / 2 + 0.6, 0.75)
        add(nm, xform(hedge, M), 'hedge')
        fm = ('fl_y', 'fl_l', 'fl_w', 'fl_y', 'fl_c')[k % 5]
        bed = box(-w / 2, -d / 2 - 0.75, 0.0, w / 2 * 0.2, -d / 2 - 0.25, 0.32)
        add(nm, xform(bed, M), 'hedge')
        for q in range(7):
            fx = -w / 2 + 0.2 + q * (0.6 * w - 0.4) / 6
            add(nm, xform(ellipsoid((fx, -d / 2 - 0.5, 0.40), (0.16, 0.16, 0.10), 6), M), fm)
        if k % 2 == 0:
            tx = -hx * (w / 2 + 1.1)
            add(nm, xform(tube([(tx, d / 2 + 0.6, 0.0), (tx, d / 2 + 0.6, 1.2)], 0.07, n=5), M), 'trunk')
            add(nm, xform(ellipsoid((tx, d / 2 + 0.6, 1.9), (0.8, 0.8, 0.9), 8), M), 'gtree')
        HOUSES.append(dict(name=nm, x=x, y=y, yaw=yaw, w=w, d=d, h=h))
    # roads: a main road down the west side of the valley and one on the east, with cross lanes
    ys = np.arange(-33.8, -14.0, 0.5)
    for off in (-8.2, 8.0):
        add('roads', ribbon(np.stack([rx(ys) + off, ys], 1), 1.8, 0.03), 'road')
    for y in (-29.0, -24.9, -20.8):
        xs = np.linspace(-26.0, float(rx(y)) - 4.0, 30)
        add('roads', ribbon(np.stack([xs, np.full_like(xs, y)], 1), 1.3, 0.025), 'road')
        xs = np.linspace(float(rx(y)) + 4.0, 21.0, 30)
        add('roads', ribbon(np.stack([xs, np.full_like(xs, y)], 1), 1.3, 0.025), 'road')
    # a small bridge over the river on the middle lane
    y = -24.9
    add('roads', box(float(rx(y)) - 4.2, y - 0.75, 0.0, float(rx(y)) + 4.2, y + 0.75, 0.35), 'conc')


# ------------------------------------------------------------------------------------------- pines
PINE_CL = []                                             # dict(name, x, y, z)


def pine_mesh(x, y, z, h, rng):
    parts = [tube([(x, y, z - 0.2), (x, y, z + h * 0.3)], 0.08 * h / 3, n=5, caps=False)]
    cones = []
    for q, (zb, rr, zt) in enumerate(((0.14, 0.22, 0.48), (0.32, 0.19, 0.66), (0.50, 0.15, 0.84), (0.68, 0.10, 1.0))):
        cones.append(lathe([(0.0, z + h * zb - 0.02), (rr * h, z + h * zb), (0.0, z + h * zt)], n=7, c=(x, y),
                           a0=rng.uniform(0, 1)))
    return cat(parts), cat(cones)


def build_pines():
    PINE_CL.clear()
    rng = np.random.default_rng(9)
    pts = []
    tries = 0
    while len(pts) < 420 and tries < 60000:
        tries += 1
        x = rng.uniform(BX0 + 0.8, BX1 - 0.8); y = rng.uniform(BY0 + 0.8, BY1 - 0.8)
        z = float(terrain(x, y))
        d = abs(x - float(rx(y)))
        if d < wf(y) + 0.8:                                       # not on the valley floor
            continue
        if in_patch(x, y) or (PATCH[0] - 1.5 < x < PATCH[1] + 1.5 and PATCH[2] - 1.5 < y < PATCH[3] + 1.5):
            continue
        if y > -12.0 and y < 5.0 and abs(x) < XD + 3.0:           # keep the dam and its abutments clear
            continue
        if y > -2.0 and z < LAKE + 0.8:                           # nothing under the future lake
            continue
        if -34 < y < -12 and z < 1.2:
            continue
        gz = terrain(np.array([x + 0.4, x - 0.4, x, x]), np.array([y, y, y + 0.4, y - 0.4]))
        if abs(gz[0] - gz[1]) / 0.8 > 1.25 or abs(gz[2] - gz[3]) / 0.8 > 1.25:
            continue
        if any((x - a) ** 2 + (y - b) ** 2 < 1.6 ** 2 for a, b, _ in pts):
            continue
        if -24.5 < y < -15.0 and -24.0 < x < -6.5 and z < 3.0:
            continue
        if JX0 - 7.0 < x < JX0 + 2.5 and JY - 4.0 < y < JY + 9.0:        # the family shot's sight line
            continue
        pts.append((x, y, z))
    # cluster on a coarse grid (one piece per cell)
    cells = {}
    for x, y, z in pts:
        cells.setdefault((int((x - BX0) // 9.0), int((y - BY0) // 9.0)), []).append((x, y, z))
    for k, (key, lst) in enumerate(sorted(cells.items())):
        nm = f'pine{k}'
        tr_p, cn_p = [], []
        for x, y, z in lst:
            h = rng.uniform(3.6, 6.2)
            tr, cn = pine_mesh(x, y, z, h, rng)
            tr_p.append(tr); cn_p.append(cn)
        add(nm, cat(tr_p), 'trunk')
        cn = cat(cn_p)
        add(nm, flat(cn[0]), 'pine' if k % 2 else 'pine2')
        c = np.mean(np.array(lst), 0)
        PINE_CL.append(dict(name=nm, x=float(c[0]), y=float(c[1]), z=float(min(p[2] for p in lst)), n=len(lst)))


# ------------------------------------------------------------------------------------------- the jetty, ghost dam, section slice, fx
def shore_x(y, level=LAKE, west=True):
    xs = np.linspace(float(rx(y)), BX0 if west else BX1, 400)
    zz = terrain(xs, np.full_like(xs, y))
    i = int(np.argmax(zz > level))
    return float(xs[i])


JY = 19.0
JX0 = shore_x(JY) - 0.8


def build_jetty():
    z = LAKE + 0.45
    add('jetty', box(JX0, JY - 0.85, z - 0.12, JX0 + 6.5, JY + 0.85, z), 'deck')
    for xx in np.arange(JX0 + 0.6, JX0 + 6.6, 1.6):
        for yy in (JY - 0.75, JY + 0.75):
            add('jetty', tube([(xx, yy, z - 0.12), (xx, yy, LAKE - 1.6)], 0.09, n=6), 'deck')


def build_ghost():
    """A translucent pale-blue dam silhouette at the narrowest spot (line 2)."""
    parts = []
    for i in range(NCOL):
        top = SPILL_TOP if i in SPILL else CREST
        gmin, _ = col_ground(i)
        parts.append(block_mesh(COL_A[i], COL_A[i + 1], max(ZL[0], gmin - 1.0), top, gap=0.0, n=4))
    add('ghostdam', cat(parts), 'ghost')


SX = 200.0                                               # the section slice diagram (far from the valley)


def build_slice():
    """A 3 m thick slice through the dam at the spillway-free column, on its own strata block, seen along +x."""
    x0, x1 = SX - 1.5, SX + 1.5
    # the dam profile: upstream face at y = 0, downstream face at y = -th(z); lift slabs with joints
    for k in range(len(ZL) - 1):
        z0, z1 = ZL[k] + 0.03, ZL[k + 1] - 0.03
        if k == 0:
            z0 = -1.4
        t0, t1 = th(z0), th(z1)
        P = []
        v = lambda x, y, z: (x, y, z)
        parts = [quad(v(x0, 0, z0), v(x0, -t0, z0), v(x0, -t1, z1), v(x0, 0, z1), (-1, 0, 0)),
                 quad(v(x1, 0, z0), v(x1, -t0, z0), v(x1, -t1, z1), v(x1, 0, z1), (1, 0, 0)),
                 quad(v(x0, 0, z1), v(x1, 0, z1), v(x1, -t1, z1), v(x0, -t1, z1), (0, 0, 1)),
                 quad(v(x0, 0, z0), v(x1, 0, z0), v(x1, -t0, z0), v(x0, -t0, z0), (0, 0, -1)),
                 quad(v(x0, 0, z0), v(x1, 0, z0), v(x1, 0, z1), v(x0, 0, z1), (0, 1, 0)),
                 quad(v(x0, -t0, z0), v(x1, -t0, z0), v(x1, -t1, z1), v(x0, -t1, z1), (0, -1, (t0 - t1) / (z1 - z0)))]
        add(f'sl{k}', cat(parts), 'conc_s')
    # the ground block under it: strata, with a riverbed dip; grass on top
    gy0, gy1 = -16.0, 14.0
    for z0, z1, m in ((-7.0, -4.0, 'rock_g'), (-4.0, -1.5, 'rock_s')):
        add('slg', box(x0 - 0.6, gy0, z0, x1 + 0.6, gy1, z1), m)
    add('slg', box(x0 - 0.6, gy0, -1.5, x1 + 0.6, gy1, -1.0), 'soil')
    add('slg', box(x0 - 0.6, gy0, -1.0, x1 + 0.6, -th(-1.4) - 0.02, -0.98), 'grass')
    add('slg', box(x0 - 0.6, 0.02, -1.0, x1 + 0.6, gy1, -0.98), 'bed')
    # the ghost water on the upstream side (rises) and its pressure arrows
    add('slw', box(x0 - 0.3, 0.03, -0.98, x1 + 0.3, gy1 - 0.2, LAKE), 'gwater')
    for q in range(5):
        L = 0.8 + 3.2 * (q / 4.0) ** 1.2
        add(f'arw{q}', arrow_mesh(L), 'arrow')


ARROW_Z = [11.0, 8.6, 6.2, 3.8, 1.3]


def arrow_mesh(L):
    """An arrow pointing -y, tip at the origin, length L (a flat, chunky shape, thick in x)."""
    hw, sw, hl = 0.30 + 0.22 * L, 0.12 + 0.08 * L, 0.35 + 0.22 * L
    pts2 = [(0.0, 0.0), (hl, hw), (hl, sw), (L, sw), (L, -sw), (hl, -sw), (hl, -hw)]
    parts = []
    xa, xb = -0.2, 0.2
    # front and back faces (x = xa / xb): fan triangulation of the outline (convex pieces)
    tri = [(0, 1, 6), (2, 3, 4), (2, 4, 5)]
    for xx, n in ((xa, (-1, 0, 0)), (xb, (1, 0, 0))):
        P = np.array([[(xx, pts2[a][0], pts2[a][1]), (xx, pts2[b][0], pts2[b][1]), (xx, pts2[c][0], pts2[c][1])] for a, b, c in tri], float)
        parts.append(oriented((P, None), n))
    for (ay, az), (by, bz) in zip(pts2, pts2[1:] + pts2[:1]):
        nrm = (0.0, bz - az, -(by - ay))
        parts.append(quad((xa, ay, az), (xb, ay, az), (xb, by, bz), (xa, by, bz), nrm if np.linalg.norm(nrm) > 0 else (0, 1, 0)))
    P, N = cat(parts)
    # the outline normals above point either way; force outward by testing against the centre
    c = np.array([0.0, L * 0.5, 0.0])
    fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    cen = P.mean(1)
    flip = np.einsum('ij,ij->i', fn, cen - c) < 0
    P = P.copy(); P[flip] = P[flip][:, [0, 2, 1]]
    return flat(P)


N_SPRAY = 22
N_STEAM = 8
N_DUST = 8
N_SPARK = 14


def build_mountains():
    rng = np.random.default_rng(31)
    for k in range(30):
        a = 2 * math.pi * k / 30 + rng.uniform(-0.06, 0.06)
        r = rng.uniform(300, 380); h = rng.uniform(55, 120); rad = rng.uniform(70, 110)
        cx, cy = r * math.sin(a), r * math.cos(a)
        zb = BZ - 14.5
        prof = [(rad, zb), (rad * 0.55, zb + h * 0.45), (rad * 0.26, zb + h * 0.75), (0.0, zb + h)]
        P, N = lathe(prof[:3], n=7, c=(cx, cy), a0=rng.uniform(0, 1))
        add('mtns', flat(P), 'mtn')
        P, N = lathe(prof[2:], n=7, c=(cx, cy), a0=rng.uniform(0, 1))
        add('mtns', flat(P), 'snow')
    for k in range(22):
        a = 2 * math.pi * (k + 0.5) / 22 + rng.uniform(-0.05, 0.05)
        r = rng.uniform(170, 230); h = rng.uniform(18, 34); rad = rng.uniform(45, 70)
        cx, cy = r * math.sin(a), r * math.cos(a)
        if math.hypot(cx - SX, cy) < 70:
            continue
        zb = BZ - 14.5
        P, N = lathe([(rad, zb), (rad * 0.7, zb + h * 0.5), (rad * 0.3, zb + h * 0.92), (0.0, zb + h)], n=9, c=(cx, cy))
        add('mtns', (P, N), 'mtn2')


BOATS = [(-6.0, 14.0, 20, 'boat_b'), (3.5, 22.0, 100, 'boat_y'), (-11.5, 26.0, 60, 'boat_w'), (8.0, 11.0, 150, 'boat_s')]


def build_boats():
    for k, (x, y, yaw, m) in enumerate(BOATS):
        prof = [(0.0, -0.18), (0.32, -0.12), (0.42, 0.10), (0.44, 0.22)]
        P, N = lathe(prof, n=14)
        M = T(x, y, LAKE) @ R('z', math.radians(yaw)) @ S(1.0, 3.4, 1.0)
        add(f'boat{k}', xform((P, N), M), m)
        add(f'boat{k}', xform(box(-0.36, -0.08, 0.08, 0.36, 0.08, 0.16), T(x, y, LAKE) @ R('z', math.radians(yaw))), 'deck')


def build_fx():
    for k in range(N_SPRAY):
        if BLENDER_RUN:
            card(f'spr{k}', 'spray')
        else:
            add(f'spr{k}', ellipsoid((0, 0, 0), (0.5, 0.5, 0.5), 6), 'spray')
    for k in range(N_STEAM):
        if BLENDER_RUN:
            card(f'stm{k}', 'steam')
        else:
            add(f'stm{k}', ellipsoid((0, 0, 0), (0.5, 0.5, 0.5), 6), 'steam')
    for k in range(N_DUST):
        if BLENDER_RUN:
            card(f'dst{k}', 'dust')
        else:
            add(f'dst{k}', ellipsoid((0, 0, 0), (0.5, 0.5, 0.5), 6), 'dust')
    for k in range(N_SPARK):
        add(f'spk{k}', ellipsoid((0, 0, 0), (0.09, 0.09, 0.09), 6), 'glow')


def add_helmet(fig):
    p = fig.p
    hx, hy, hz = p['head']
    zc = p['neck'] + 0.6 * hz
    prof = [(0.0, zc + hz * 1.02), (hx * 0.6, zc + hz * 0.95), (hx * 1.0, zc + hz * 0.55), (hx * 1.12, zc + hz * 0.12),
            (hx * 1.30, zc + hz * 0.02), (hx * 1.30, zc - hz * 0.02), (hx * 1.05, zc + hz * 0.04)]
    P, N = lathe(prof, n=24, c=(0.0, 0.010))
    add(f'{fig.inst}_head', xform((P, N), fig.bind['head']), 'helmet')


BUILDER1 = dict(skin=(206, 160, 128), top=(206, 224, 72), bottom=(64, 78, 104), shoes=(70, 64, 58), sole=(60, 58, 56),
                hair=(70, 54, 42), hair_style='short', sleeves='long')
BUILDER2 = dict(skin=(232, 196, 170), top=(224, 214, 76), bottom=(84, 92, 108), shoes=(70, 64, 58), sole=(60, 58, 56),
                hair=(110, 78, 52), hair_style='short', sleeves='long')
MOM = dict(skin=(226, 186, 156), top=(140, 170, 132), bottom=(236, 232, 224), shoes=(236, 236, 232), sole=(220, 220, 216),
           hair=(92, 62, 42), hair_style='long', sleeves='short')
DAD = dict(skin=(200, 150, 118), top=(238, 238, 234), bottom=(72, 92, 122), shoes=(92, 80, 70), sole=(70, 66, 62),
           hair=(50, 40, 34), hair_style='short', sleeves='short')
KID = dict(skin=(232, 196, 170), top=(236, 132, 106), bottom=(*DUSTY,), shoes=(236, 236, 232), sole=(220, 220, 216),
           hair=(120, 84, 52), hair_style='pony', sleeves='short')
PEOPLE = {}


def build():
    materials()
    build_terrain()
    build_pocket()
    build_dam()
    build_water()
    build_tunnel()
    build_cooling()
    build_wet()
    build_powerhouse()
    build_power()
    build_town()
    build_pines()
    build_jetty()
    build_ghost()
    build_slice()
    build_fx()
    build_mountains()
    build_boats()
    if not BLENDER_RUN:
        for bb in (box(-900, 900, -40, 900, 902, 300), box(-900, -902, -40, 900, -900, 300), box(-902, -900, -40, -900, 900, 300),
                   box(900, -900, -40, 902, 900, 300), box(-900, -900, 298, 900, 900, 300)):
            add('skybox', bb, 'sky')
    add('_t', (np.array([[[0, 0, -60.0], [0.001, 0, -60.0], [0, 0.001, -60.0]]]), np.array([[[0, 0, 1.0]] * 3])), 'base')
    PEOPLE['b1'] = fg.Person('b1', 'man', look=BUILDER1).build('stand', at=(0.0, 0.0, 180.0))
    PEOPLE['b2'] = fg.Person('b2', 'man', look=BUILDER2).build('stand', at=(0.0, 0.0, 180.0))
    add_helmet(PEOPLE['b1']); add_helmet(PEOPLE['b2'])
    PEOPLE['mom'] = fg.Person('mom', 'woman', look=MOM).build('stand', at=(JX0 + 5.0, JY - 0.45, 128.0), floor=LAKE + 0.45)
    PEOPLE['dad'] = fg.Person('dad', 'man', look=DAD).build('stand', at=(JX0 + 4.6, JY + 0.40, 122.0), floor=LAKE + 0.45)
    PEOPLE['kid'] = fg.Person('kid', 'girl', look=KID).build('stand', at=(JX0 + 5.7, JY + 0.05, 132.0), floor=LAKE + 0.45)
    if ph is not None and KIT:
        kit_looks()
        for k, (x, y, s, yaw) in enumerate(((float(rx(-27.5)) + 3.3, -27.5, 1.1, 30), (float(rx(22.0)) - 3.4, 22.0, 1.3, 120))):
            ph.model(f'rock{k}', 'boulder_01', at=(x, y, float(terrain(x, y)) - 0.15), height=s, yaw=yaw, proxy_mat='cliff')
        x, y = float(rx(-31.0)) - 3.6, -31.0
        ph.model('rock2', 'namaqualand_boulder_04', at=(x, y, float(terrain(x, y)) - 0.2), height=1.2, yaw=70, proxy_mat='cliff')
        xs = shore_x(JY + 3.2) - 1.6
        ph.model('picnic', 'wooden_picnic_table', at=(xs, JY + 3.2, float(terrain(xs, JY + 3.2))), size=2.6, yaw=80, proxy_mat='deck')
        for k, h in enumerate(HOUSES[:4]):
            hx = h['x'] + (h['w'] / 2 + 1.4) * math.cos(math.radians(h['yaw']))
            hy = h['y'] - (h['w'] / 2 + 1.4) * math.sin(math.radians(h['yaw']))
            ph.model(f'shrub{k}', 'shrub_02' if k % 2 else 'tree_small_02', at=(hx, hy, 0.0), height=1.0 if k % 2 else 3.2,
                     yaw=40 * k, proxy_mat='leaf')
        ph.credits(HERE)
    _win_rank()


# ------------------------------------------------------------------------------------------- beat sheet (seconds)
VO = [(0.08, 2.26), (2.48, 6.68), (6.90, 10.40), (10.62, 14.69), (14.91, 22.08), (22.30, 25.76), (25.98, 29.37),
      (29.59, 34.32), (34.80, 38.13)]
HOOK_END = 2.10                                  # the teaser state holds until here, then the rewind
REW_END = 2.46
END_S = 39.6                                     # the story time the hook shows (the finished valley)
PINE_T = (2.56, 3.70)
HOUSE_T = (3.72, 4.50)
GHOST_T = 5.55
XRAY1 = (6.95, 7.35, 10.58)                      # fade out, fully faded, back
BORE_T0, BORE_DT = 7.40, 0.15
DIVERT_T = 8.80
DRAIN = (9.25, 10.25)
LIFT_T = {0: (10.78, 11.50), 1: (11.62, 12.44), 2: (12.56, 13.42), 3: (13.54, 14.48), 4: (14.93, 16.55), 5: (17.45, 18.55),
          6: (20.70, 21.15), 7: (21.24, 21.62)}
TOPS_T = 21.72                                   # piers, bridge, rails, gates
FRESH_T = 14.93                                  # the fresh (steaming) block lands (lift 4, column 5)
NEXT_T = 17.45                                   # the next block lands on top of it
COOL_X = (18.80, 19.10, 20.55)
SLICE_T = (22.30, 25.90)
SW_T = (22.40, 23.55)                            # the ghost water rises on the slice
ARW_T0, ARW_DT = 23.45, 0.30
GATE_T = 26.35
FILL = (27.30, 29.30)
XRAY2 = (29.62, 29.98, 32.05)
PEN_T = 29.98
SPIN = (30.30, 31.80)
TAIL_T = 30.55
GLOW = (32.30, 33.95)
MUTE = (34.55, 34.80)
WIN_T = (34.86, 36.10)
FINAL_T = 38.20


def ST(t):
    """Story time: the hook shows the finished valley, then rewinds fast to the empty valley at REW_END."""
    if REST:
        return END_S
    if t < HOOK_END:
        return END_S
    if t < REW_END:
        u = smooth((t - HOOK_END) / (REW_END - HOOK_END))
        return END_S + (REW_END - END_S) * u
    return t


# ------------------------------------------------------------------------------------------- camera
def P_(x, y, z, yaw, pitch, vf=55.0):
    return dict(pos=(x, y, z), yaw=yaw, pitch=pitch, vf=vf)


def look(x, y, z, tx, ty, tz, vf=55.0):
    dx, dy, dz = tx - x, ty - y, tz - z
    return P_(x, y, z, math.degrees(math.atan2(dx, dy)), math.degrees(math.atan2(dz, math.hypot(dx, dy))), vf)


WIDE_A = look(14.0, -66.0, 70.0, 0.0, 4.0, 0.0, 48)
WIDE_B = look(4.0, -68.0, 72.0, 0.0, 4.0, 0.0, 48)

# (t0, t1, (start, end), hard cut into this station)
ST_ = [
    (0.00, 0.85, (look(1.8, -14.2, 1.6, 0.0, -9.5, 2.0, 66), look(2.6, -18.0, 2.0, 0.0, -5.0, 8.0, 62)), False),    # 0 hook: the surge
    (0.85, 2.46, (look(2.6, -18.0, 2.0, 0.0, -5.0, 8.0, 62), WIDE_A), False),                                       # 1 pull back and up
    (2.48, 4.56, (look(-14.0, -62.0, 32.0, 4.0, -10.0, 2.0, 52), look(-10.0, -53.0, 29.0, 5.0, -4.0, 3.0, 52)), True),       # 2 along the river
    (4.56, 6.86, (look(-8.0, -60.0, 34.0, 0.0, 0.0, 5.0, 46), look(-4.5, -52.0, 30.0, 0.0, 0.0, 6.0, 46)), True),     # 3 the narrowest spot
    (6.90, 8.70, (look(18.0, -16.0, 36.0, XT, -1.5, 4.0, 52), look(16.0, -9.5, 37.5, XT, 0.5, 4.0, 52)), True),        # 4 x-ray: the tunnel bores
    (8.70, 10.56, (look(3.0, -20.0, 30.0, 6.5, 0.0, 0.0, 54), look(1.0, -13.5, 31.5, 6.5, 1.5, 0.0, 54)), True),     # 5 the river swings in
    (10.62, 14.84, (look(-10.0, -40.0, 19.0, 0.0, -2.0, 5.0, 48), look(-2.0, -37.5, 22.5, 0.0, -2.0, 6.5, 48)), True),  # 6 money shot
    (14.91, 15.85, (look(2.2, -11.2, 12.6, 0.0, -1.4, 8.9, 56), look(1.3, -10.2, 12.0, 0.0, -1.4, 8.9, 56)), True),
    (15.85, 16.80, (look(-6.6, -6.8, 10.8, 0.5, -1.6, 9.6, 54), look(-5.4, -7.8, 10.5, 0.5, -1.6, 9.6, 54)), True),   # 7b side: steam     # 7 the fresh block
    (16.80, 18.75, (look(-8.5, -14.0, 12.5, 0.0, -1.2, 9.0, 52), look(-6.0, -13.0, 14.0, 0.0, -1.2, 9.6, 52)), True),  # 8 next block on top
    (18.75, 20.62, (look(4.2, -7.4, 12.6, 0.0, -1.0, 9.6, 48), look(3.0, -6.2, 11.8, 0.0, -1.0, 9.6, 48)), True),     # 9 x-ray: cooling pipes
    (20.62, 22.22, (look(-20.0, -33.0, 12.0, 0.0, -2.0, 8.0, 52), look(-15.0, -35.0, 22.0, 0.0, -2.0, 7.0, 52)), True),  # 10 the dam completes
    (22.30, 24.10, (look(SX - 29.0, 6.0, 10.0, SX, 1.4, 5.8, 58), look(SX - 25.0, 2.0, 7.0, SX, 1.0, 5.6, 58)), True),
    (24.10, 25.90, (look(SX - 20.0, 7.0, 2.2, SX, -1.5, 3.6, 56), look(SX - 17.5, 3.5, 4.6, SX, -2.0, 4.2, 56)), True),  # 11b the base  # 11 the section
    (25.98, 27.25, (look(3.0, Y_IN + 14.0, 7.5, XT, Y_IN + 0.5, 1.2, 56), look(5.5, Y_IN + 10.0, 5.0, XT, Y_IN + 0.5, 1.2, 56)), True),  # 12 gate
    (27.25, 28.40, (look(-30.0, 56.0, 38.0, 0.0, 10.0, 2.0, 50), look(-24.0, 51.0, 34.0, 0.0, 8.0, 3.0, 50)), True),   # 13 the fill
    (28.40, 29.52, (look(-7.0, 11.0, 11.2, 1.0, -1.0, 8.0, 58), look(-5.5, 8.5, 14.6, 1.0, -1.0, 10.0, 58)), True),   # 13b up the dam face
    (29.59, 32.12, (look(3.5, -21.5, 6.0, -9.9, -14.0, 2.2, 54), look(1.8, -19.8, 4.8, -9.9, -14.5, 1.8, 54)), True),  # 14 x-ray: turbines
    (32.12, 34.50, (look(3.0, -41.0, 16.0, -11.0, -22.0, 3.0, 54), look(0.5, -37.0, 14.5, -11.0, -22.0, 3.0, 54)), True),  # 15 the power lines
    (34.80, 36.62, (look(-3.0, -39.0, 7.5, -11.0, -27.5, 1.5, 54), look(-5.0, -36.5, 6.2, -11.0, -27.5, 1.5, 54)), True),  # 16 windows
    (36.62, FINAL_T, (look(JX0 + 4.0, JY + 7.5, LAKE + 2.8, JX0 + 5.2, JY, LAKE + 1.3, 52),
                      look(JX0 + 5.6, JY + 6.6, LAKE + 2.4, JX0 + 5.2, JY, LAKE + 1.3, 52)), True),  # 17 the family, 3/4
    (FINAL_T, DUR, (WIDE_A, WIDE_B), True),                                                                         # 18 final wide
]
PAN = 10.0
SHAKES = []                                      # (t, amplitude)


def _pose(a, b, s):
    c = lerp_cam(a, b, s, lift=0.0)
    c['vfov'] = a['vf'] + (b['vf'] - a['vf']) * s
    return c


def shake(c, t):
    for t0, amp in SHAKES:
        tau = t - t0
        if 0 < tau < 0.45:
            k = amp * math.exp(-tau / 0.09)
            p = np.array(c['pos']) + 0.05 * k * np.array([math.sin(2 * math.pi * 17 * tau), 0.4 * math.cos(2 * math.pi * 13 * tau),
                                                            math.sin(2 * math.pi * 23 * tau + 0.6)])
            c = dict(c); c['pos'] = tuple(p); c['pitch'] = c['pitch'] + 0.6 * k * math.sin(2 * math.pi * 19 * tau)
    return c


def pan_of(i):
    if ST_[i][0] in (0.0, 0.85, SLICE_T[0], FINAL_T) or i == len(ST_) - 1:
        return 0.0
    return PAN * (1 if i % 2 else -1)


def camera(t):
    if os.environ.get('OL_CAM'):                          # debug: a fixed camera "x,y,z,tx,ty,tz,vf"
        v = [float(q) for q in os.environ['OL_CAM'].split(',')]
        c = look(*v); c['vfov'] = c.pop('vf')
        return c
    if REST:
        st = ST_[min(len(ST_) - 1, int(t))][2]
        c = dict(st[1] if REST_END else st[0])
        c['vfov'] = c.pop('vf')
        return c
    for i, (t0, t1, (a, b), _) in enumerate(ST_):
        if t < t1 or i == len(ST_) - 1:
            u = c01((t - t0) / (t1 - t0))
            if i == 1:                                    # the pull back: fast out, easing into the wide
                s = 1 - (1 - u) ** 3
            elif i == len(ST_) - 1:
                s = 0.6 * u + 0.4 * math.sin(math.pi * u / 2)
            elif i == 0:                                  # the hook: a fast tilt up from the white water
                s = 1 - (1 - u) ** 2.4
            else:
                s = 0.55 * u + 0.45 * (1 - (1 - u) ** 3)
            c = _pose(a, b, s)
            c['yaw'] += pan_of(i) * (s - 0.5)
            return shake(c, t)
        n0, _, (na, nb), cut = ST_[i + 1]
        if t < n0:                                        # keep gliding until the cut
            return shake(_pose(a, b, 1.0 + (t - t1) / (t1 - t0) * 0.5), t)
    return _pose(*ST_[-1][2], 1.0)


CUTS = [s[0] for s in ST_ if s[3]]


# ------------------------------------------------------------------------------------------- lights (fixed slots)
LSKY = (2.4, 2.6, 3.0)
LSUN = (26000.0, 25000.0, 23000.0)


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
    Ls.append(rect_light((-900.0, -900.0, 290.0), (0.0, 1800.0, 0.0), (1800.0, 0.0, 0.0), kk(LSKY, pv), always=1))     # 0 sky
    sd = np.array([math.sin(math.radians(SUN_AZ)) * math.cos(math.radians(50)),
                   math.cos(math.radians(SUN_AZ)) * math.cos(math.radians(50)), math.sin(math.radians(50))])
    sc = np.array([0.0, 0.0, 0.0]) + sd * 80.0
    Ls.append(spot_rect(tuple(sc), tuple(-sd), 1.6, kk(LSUN, pv * 2.2), 0.0))                                 # 1 sun
    fx1 = 1.0 if XRAY1[0] - 0.1 < t < XRAY1[2] else 0.0
    Ls.append(facing((XT, 0.0, 4.0), (0, 0, -1), 7.0, 22.0, kk((2.2, 2.3, 2.4), fx1)))                        # 2 tunnel pocket
    fx2 = 1.0 if XRAY2[0] - 0.1 < t < XRAY2[2] else 0.0
    Ls.append(facing((-10.0, -14.5, 3.6), (0.2, 0.1, -1), 6.0, 5.0, kk((2.4, 2.4, 2.4), fx2)))               # 3 powerhouse
    fs = 1.0 if SLICE_T[0] - 0.1 < t < SLICE_T[1] + 0.1 else 0.0
    Ls.append(facing((SX - 14.0, -1.5, 8.0), (1, 0, -0.35), 16.0, 14.0, kk((1.4, 1.4, 1.45), fs)))          # 4 the slice
    ft = 1.0 if 32.0 < t < 34.6 else 0.0
    Ls.append(facing((-6.0, -30.0, 14.0), (-0.2, 0.3, -1), 24.0, 20.0, kk((1.6, 1.6, 1.62), ft)))            # 5 town fill
    return Ls


BLENDER = dict(
    exposure=-0.25,
    persistent=False,
    look='AgX - Medium High Contrast',
    separate=[],
    glass=[],
    translucent={},
    fill_lights=[2, 3, 4, 5],
    bake_px={},
    shutter=0.25,
    geo_bevel=0.004,
    geo_bevel_skip=('terr', 'hillx', 'cut', 'base', 'pocket', 'riv', 'rsec', 'div', 'lake', 'lsec', 'tail', 'tun', 'tfl', 'portal',
                    'tgate', 'tguide', 'db', 'piers', 'bridge', 'rails', 'gate', 'chute', 'coolp', 'cfl', 'phs', 'phfloor', 'pens',
                    'pfl', 'casing', 'runner', 'gens', 'pyl', 'cables', 'glw', 'pflash', 'hs', 'wl', 'roads', 'pine', 'jetty',
                    'ghostdam', 'sl', 'slg', 'slw', 'arw', 'spr', 'stm', 'dst', 'spk', 'b1', 'b2', 'mom', 'dad', 'kid', 'rock',
                    'picnic', 'shrub', 'skybox', '_t', 'wet', 'mtns', 'boat'),
    transparent_bounces=16,
)


# ------------------------------------------------------------------------------------------- motion helpers
def billboard(t, c, g, squash=1.0):
    cp = np.array(camera(t)['pos'])
    d = cp - c; d /= np.linalg.norm(d) + 1e-9
    yaw = math.atan2(d[0], -d[1])
    pitch = math.atan2(d[2], math.hypot(d[0], d[1]))
    return T(*c) @ R('z', yaw) @ R('x', pitch) @ S(g, g, g * squash)


def pop_s(t, t0, dur=0.24):
    """A pop-in scale (0 -> overshoot -> 1)."""
    if t < t0:
        return 0.0
    u = c01((t - t0) / dur)
    return float(eob(u, 1.7))


def drop_z(t, t1, h=2.6, dur=0.30):
    """Height above rest for a block falling onto its spot at t1 with a crisp settle (no rubber)."""
    if t < t1 - dur:
        return None
    if t < t1:
        u = (t - (t1 - dur)) / dur
        return h * (1 - u * u)
    tau = t - t1
    return 0.05 * math.exp(-tau / 0.05) * abs(math.sin(math.pi * tau / 0.10))


def level(t):
    """The lake level (story time)."""
    s = ST(t) if not REST else END_S
    if s < FILL[0]:
        return -3.0
    u = c01((s - FILL[0]) / (FILL[1] - FILL[0]))
    return -0.6 + (LAKE + 0.6) * (1 - (1 - u) ** 1.5)


def xray1(t):
    """Opacity of the hill over the tunnel (real time)."""
    if t < XRAY1[0] or t >= XRAY1[2]:
        return 1.0
    return 1.0 - 0.65 * smooth(c01((t - XRAY1[0]) / (XRAY1[1] - XRAY1[0])))


def xray_cool(t):
    if t < COOL_X[0] or t >= COOL_X[2]:
        return 1.0
    return 1.0 - 0.80 * smooth(c01((t - COOL_X[0]) / (COOL_X[1] - COOL_X[0])))


def xray2(t):
    if t < XRAY2[0] or t >= XRAY2[2]:
        return 1.0
    return 1.0 - 0.90 * smooth(c01((t - XRAY2[0]) / (XRAY2[1] - XRAY2[0])))


def lift_order(k):
    cols = sorted({b['i'] for b in BLOCKS if b['k'] == k})
    ev_ = [c for c in cols if c % 2 == 1]
    od = [c for c in cols if c % 2 == 0]
    ev_.sort(key=lambda c: abs(c - 5)); od.sort(key=lambda c: abs(c - 5))
    order = ev_ + od
    if k == 4:                                       # the fresh block first, then the builders' two, then the rest
        order = [5] + [c for c in (4, 6) if c in cols] + [c for c in order if c not in (5, 4, 6)]
    if k == 5:
        order = [5] + [c for c in order if c not in (5, 4, 6)] + [c for c in (4, 6) if c in cols]
    return order


def block_times():
    """The landing time of every pour block."""
    tt = {}
    for k, (a, b) in LIFT_T.items():
        order = lift_order(k)
        n = len(order)
        for q, c in enumerate(order):
            if k == 4:
                t1 = FRESH_T - 0.40 + 0.12 * q if q in (1, 2) else (FRESH_T if q == 0 else 15.75 + (b - 15.75) * (q - 3) / max(1, n - 4))
            elif k == 5:
                t1 = NEXT_T if q == 0 else (a + 0.35 + (b - a - 0.35) * (q - 1) / max(1, n - 4) if c not in (4, 6) else 18.85 + 0.12 * (c == 6))
            else:
                t1 = a + (b - a) * q / max(1, n - 1)
            tt[(c, k)] = t1
    return tt


BUILDER_SPOTS = [(4, 4, 0.55), (6, 4, -0.40)]            # (column, lift under the feet, offset across the block)


# ------------------------------------------------------------------------------------------- timeline
def timeline():
    tl = Timeline(rk, FPS)
    tl.custom('_t', lambda t: (T(t, 0, 0), False))
    ev = tl.ev

    def evd(t, name, strength, kind, **kw):
        ev(t, name, strength, kind)
        tl.events[-1].update(kw)

    def cst(name, fn):
        tl.custom(name, lambda t: fn(ST(t)))

    hide = lambda t: (I4, False)
    if REST:
        for nm in ('ghostdam', 'pocket', 'tunw', 'chute', 'div_in', 'div_out', 'coolp') + tuple(
                n for n in rk.ORDER if n.startswith(('spr', 'stm', 'dst', 'spk', 'tfl', 'pfl', 'cfl', 'glw', 'pflash', 'arw', 'b1', 'b2'))):
            tl.custom(nm, hide)
        tl.custom('lake', lambda t: (T(0, 0, LAKE), True))
        tl.custom('riv_ma', hide)
        for p in ('mom', 'dad', 'kid'):
            PEOPLE[p].animate(tl, pose=lambda t, p=p: fam_pose(p, 37.5))
        for p in ('b1', 'b2'):
            PEOPLE[p].animate(tl, visible=False)
        return tl

    # ================= hook + rewind sounds
    ev(0.05, 'hook_hit', 1.0, 'hit')
    evd(0.02, 'hook_roar', 0.8, 'bp_rush', dur=1.9)
    evd(0.30, 'hook_whoosh', 0.6, 'cut', len=0.3)
    evd(HOOK_END, 'rewind_r', 0.8, 'riser', len=1.0)
    evd(HOOK_END + 0.02, 'rewind', 0.9, 'hs_rewind', dur=0.38)
    for tc in CUTS:
        evd(tc, f'cut{tc:.2f}', 0.45, 'cut', len=0.22)

    # ================= the spillway surge (hook only) and the gates
    def chute(t):
        return I4, t < HOOK_END
    tl.custom('chute', chute)
    for g in range(3):
        aL, aR = COL_A[SPILL[0]], COL_A[SPILL[-1] + 1]
        ac = aL + (aR - aL) * (g + 0.5) / 3
        pv = np.array(polar(DAM_R - 1.6, ac, SPILL_TOP + 1.9))
        axis_a = ac

        def gate_fn(t, pv=pv, axis_a=axis_a, g=g):
            s = ST(t)
            if t < HOOK_END:
                ang = 38.0
            elif s < TOPS_T + 0.1 * g:
                return I4, False
            else:
                ang = 0.0
                # land: drop in from just above
                dz = drop_z(s, TOPS_T + 0.12 + 0.1 * g, h=2.0, dur=0.25)
                if dz is not None and s < TOPS_T + 0.12 + 0.1 * g:
                    return T(0, 0, dz), True
            M = T(*pv) @ R('z', -axis_a) @ R('x', math.radians(ang)) @ R('z', axis_a) @ T(*(-pv))
            return M, True
        tl.custom(f'gate{g}', gate_fn)
        evd(TOPS_T + 0.12 + 0.1 * g, f'gate_land{g}', 0.6, 'clunk')
    spray_specs = []
    rng = np.random.default_rng(4)
    for k in range(N_SPRAY):
        x = rng.uniform(-4.0, 4.0)
        spray_specs.append((rng.uniform(-0.5, 1.6), x, rng.uniform(0.3, 0.75), rng.uniform(0, 2 * math.pi)))

    def spray_fn(k):
        t0, x, g, ph_ = spray_specs[k]

        def f(t):
            if t >= HOOK_END:
                return I4, False
            period = 0.9
            a = ((t - t0) % period) / period
            p = np.array([x * (1 - 0.3 * a), -11.2 - 2.0 * a, 0.25 + 0.9 * a - 0.8 * a * a])
            sz = g * (0.5 + 0.9 * a)
            return billboard(t, p, sz), True
        return f
    for k in range(N_SPRAY):
        tl.custom(f'spr{k}', spray_fn(k))

    # ================= pines and houses pop in; roads; the ghost dam
    cl = sorted(PINE_CL, key=lambda c: (c['y'] - (-34.0)) + 0.35 * abs(c['x']))
    n = len(cl)
    for q, c in enumerate(cl):
        t0 = PINE_T[0] + (PINE_T[1] - PINE_T[0]) * q / max(1, n - 1)
        ctr = np.array([c['x'], c['y'], c['z']])

        def pf(s, t0=t0, ctr=ctr):
            g = pop_s(s, t0)
            if g <= 0.01:
                return I4, False
            return about(tuple(ctr), S(g, g, g)), True
        cst(c['name'], pf)
        evd(t0 + 0.05, f'pinepop{q}', 0.35 + 0.15 * (q % 3), 'pop', f0=300 + 18 * (q % 9))
    hs = sorted(HOUSES, key=lambda h: -h['y'] + 0.1 * abs(h['x']))
    n = len(hs)
    for q, h in enumerate(hs):
        t0 = HOUSE_T[0] + (HOUSE_T[1] - HOUSE_T[0]) * q / max(1, n - 1)

        def hf(s, t0=t0, h=h):
            g = pop_s(s, t0, 0.22)
            if g <= 0.01:
                return I4, False
            return about((h['x'], h['y'], 0.0), S(g, g, g)), True
        cst(h['name'], hf)
        if q % 2 == 0:
            evd(t0 + 0.04, f'housepop{q}', 0.45, 'pop', f0=420 + 20 * (q % 7))
        k = int(h['name'][2:])

        def wf_(s, k=k, q=q):
            tw = WIN_T[0] + (WIN_T[1] - WIN_T[0]) * WIN_RANK[k]
            return I4, s >= tw
        cst(f'wl{k}', wf_)
    cst('roads', lambda s: (I4, s >= HOUSE_T[0] - 0.1))
    cst('ghostdam', lambda s: (about((0, -2.0, 0.0), S(1, 1, pop_s(s, GHOST_T, 0.3))), GHOST_T <= s < 6.88))
    evd(GHOST_T + 0.05, 'ghost_pop', 0.7, 'pop', f0=520)
    evd(GHOST_T + 0.10, 'ghost_ding', 0.7, 'ding', note=84)

    # ================= the tunnel: x-ray pocket, bore steps, the diversion
    cst('pocket', lambda s: (I4, XRAY1[0] - 0.05 <= s < XRAY1[2]))
    for k in range(TUN_SEG):
        tk = BORE_T0 + BORE_DT * k

        def tf(s, tk=tk):
            if s < tk:
                return I4, False
            g = 0.5 + 0.5 * eob(c01((s - tk) / 0.16), 1.6)
            return about((XT, 0.0, ZT), S(1, 1, 1)) @ about((XT, 0, ZT), S(g, 1, g)) if s < tk + 0.16 else I4, True
        cst(f'tun{k}', tf)
        evd(tk, f'bore{k}', 0.5 + 0.03 * k, 'thud', f0=95 - 3 * k)
    dust_specs = [(BORE_T0 + BORE_DT * k, Y_OUT + (Y_IN - Y_OUT) * (k + 1) / TUN_SEG) for k in range(N_DUST)]
    for k, (t0, yy) in enumerate(dust_specs):
        def df(s, t0=t0, yy=yy):
            a = s - t0
            if a < 0 or a > 0.55:
                return I4, False
            g = 0.9 + 2.2 * a
            return billboard(s, np.array([XT, yy, ZT + 0.2 + 0.8 * a]), g), True
        cst(f'dst{k}', df)
    cst('portal', lambda s: (I4, s >= BORE_T0 - 0.05))
    evd(BORE_T0 - 0.04, 'portal_pop', 0.5, 'pop', f0=380)
    cst('tunw', lambda s: (I4, DIVERT_T <= s < GATE_T + 0.4))
    L0, L1 = Y_OUT - 0.3, Y_IN + 0.3
    for k in range(10):
        def tfl(s, k=k):
            if not (DIVERT_T <= s < GATE_T + 0.3) or not (XRAY1[0] <= s < XRAY1[2]):
                return I4, False
            y = L1 - ((s - DIVERT_T) * 9.0 + k * (L1 - L0) / 10) % (L1 - L0)
            return T(XT, y, ZT - 0.5), True
        cst(f'tfl{k}', tfl)

    def div_fn(nm, t_on):
        def f(s):
            if s < t_on or s >= GATE_T + 0.5:
                return I4, False
            g = smooth(c01((s - t_on) / 0.35))
            return T(0, 0, -0.5 * (1 - g)), True
        return f
    cst('div_in', div_fn('div_in', DIVERT_T))
    cst('div_out', div_fn('div_out', DIVERT_T + 0.25))
    evd(DIVERT_T + 0.02, 'divert_rush', 0.6, 'bp_rush', dur=1.5)
    evd(DIVERT_T, 'divert_swish', 0.5, 'swish')

    def drain(s):
        if s < DRAIN[0]:
            return I4, True
        u = smooth(c01((s - DRAIN[0]) / (DRAIN[1] - DRAIN[0])))
        return T(0, 0, -0.85 * u), u < 0.999
    cst('riv_ma', drain)

    def drain_b(s):
        if s < DRAIN[0]:
            return I4, True
        if s >= TAIL_T:
            g = smooth(c01((s - TAIL_T) / 0.6))
            return T(0, 0, -0.85 * (1 - g)), True
        u = smooth(c01((s - DRAIN[0]) / (DRAIN[1] - DRAIN[0])))
        return T(0, 0, -0.85 * u), u < 0.999
    cst('riv_mb', drain_b)
    evd(DRAIN[0] + 0.05, 'drain', 0.6, 'bp_drain', dur=1.1)

    # ================= the dam: pour blocks, piers, bridge, rails
    bt = block_times()
    f0s = {}
    allt = sorted(bt.values())
    for q, tt1 in enumerate(allt):
        f0s[tt1] = 52 + 60 * q / max(1, len(allt) - 1)
    for b in BLOCKS:
        t1 = bt[(b['i'], b['k'])]
        h = 2.8 if b['k'] < 6 else 2.2

        def bf(s, t1=t1, h=h):
            dz = drop_z(s, t1, h=h, dur=0.30)
            if dz is None:
                return I4, False
            return T(0, 0, dz), True
        cst(b['name'], bf)
        strong = (b['i'], b['k']) in ((5, 4), (5, 5))
        evd(t1, f"land_{b['name']}", 0.8 if strong else 0.55, 'thud', f0=f0s[t1])
        if b['k'] == 0 and b['i'] in (5,):
            SHAKES.append((t1, 0.6))
    SHAKES.append((NEXT_T, 0.5))
    evd(NEXT_T + 0.02, 'next_ding', 0.6, 'ding', note=88)
    evd(FRESH_T + 0.03, 'fresh_pour', 0.5, 'bp_pour', dur=0.7)
    for nm, t0 in (('piers', TOPS_T - 0.15), ('bridge', TOPS_T - 0.02), ('rails', TOPS_T + 0.40)):
        def tf2(s, t0=t0):
            dz = drop_z(s, t0, h=2.0, dur=0.22)
            if dz is None:
                return I4, False
            return T(0, 0, dz), True
        cst(nm, tf2)
    evd(TOPS_T - 0.15, 'piers_land', 0.6, 'thud', f0=120)
    evd(TOPS_T - 0.02, 'bridge_land', 0.5, 'clack')
    evd(TOPS_T + 0.40, 'rails_land', 0.45, 'tink')
    evd(TOPS_T + 0.50, 'dam_done', 0.6, 'ding', note=91)

    # steam wisps over the fresh block
    i5, k5 = 5, 4
    a5 = 0.5 * (COL_A[i5] + COL_A[i5 + 1])
    ctop = np.array(polar(DAM_R - 0.5 * th(ZL[k5 + 1]), a5, ZL[k5 + 1]))
    rngs = np.random.default_rng(8)
    for k in range(N_STEAM):
        t0 = FRESH_T + 0.1 + k * 0.28
        off = np.array([rngs.uniform(-1.0, 1.0), rngs.uniform(-1.6, 1.6), 0.0])

        def sf(s, t0=t0, off=off):
            a = s - t0
            if a < 0 or a > 1.9 or s > NEXT_T - 0.05:
                return I4, False
            p = ctop + off + np.array([0.15 * a, 0.0, 0.2 + 0.9 * a])
            return billboard(s, p, 1.2 + 1.3 * a), True
        cst(f'stm{k}', sf)
    evd(FRESH_T + 0.35, 'steam_hiss', 0.4, 'bs_hiss', dur=1.6)
    cst('wet', lambda s: (T(0, 0, drop_z(s, FRESH_T, h=2.8, dur=0.30) or 0.0), FRESH_T - 0.30 <= s < NEXT_T - 0.02))

    # the cooling pipes (x-ray of the block on top of the fresh one) and their glow beads
    cst('coolp', lambda s: (I4, COOL_X[0] <= s < COOL_X[2]))
    evd(COOL_X[0] + 0.05, 'cool_swish', 0.45, 'swish')
    evd(COOL_X[1] + 0.02, 'cool_ding', 0.6, 'ding', note=86)
    ic, kc = COOL_BLOCK
    zc = ZL[kc] + 0.95
    for k in range(8):
        def cf(s, k=k):
            if not (COOL_X[1] <= s < COOL_X[2]):
                return I4, False
            u = ((s - COOL_X[1]) * 0.45 + k / 8.0) % 1.0
            a = COL_A[ic] + 0.02 + (COL_A[ic + 1] - COL_A[ic] - 0.04) * (0.5 + 0.5 * math.sin(2 * math.pi * 2.5 * u))
            r = DAM_R - 0.45 - (th(zc) - 0.9) * u
            return T(*polar(r, a, ZL[kc] + (0.55 if k % 2 else 1.35))), True
        cst(f'cfl{k}', cf)

    # ================= the section slice: lifts present; ghost water rises; arrows pop, bigger with depth
    for k in range(len(ZL) - 1):
        cst(f'sl{k}', lambda s: (I4, SLICE_T[0] - 0.1 <= s < SLICE_T[1] + 0.1))
    cst('slg', lambda s: (I4, SLICE_T[0] - 0.1 <= s < SLICE_T[1] + 0.1))

    def slw(s):
        if not (SW_T[0] <= s < SLICE_T[1] + 0.1):
            return I4, False
        u = smooth(c01((s - SW_T[0]) / (SW_T[1] - SW_T[0])))
        g = max(0.02, u)
        return about((SX, 0, -0.98), S(1, 1, g)), True
    cst('slw', slw)
    evd(SW_T[0] + 0.05, 'slw_swish', 0.5, 'swish')
    for q in range(5):
        t0 = ARW_T0 + ARW_DT * q

        def af(s, t0=t0, q=q):
            if not (t0 <= s < SLICE_T[1] + 0.1):
                return I4, False
            g = pop_s(s, t0, 0.22)
            push = 0.35 * (1 + q * 0.35) * abs(math.sin(2 * math.pi * 1.3 * (s - t0))) if s > t0 + 0.3 else 0.0
            return T(SX - 2.1, 0.08 + push, ARROW_Z[q]) @ S(1, g, g), True
        cst(f'arw{q}', af)
        evd(t0 + 0.03, f'arw_pop{q}', 0.45 + 0.1 * q, 'pop', f0=520 - 50 * q)
    evd(ARW_T0 + ARW_DT * 4 + 0.35, 'push_riser', 0.6, 'riser', len=1.2)
    evd(ARW_T0 + ARW_DT * 4 + 0.36, 'push_hit', 0.5, 'thud', f0=60)

    # ================= the gate over the tunnel, the fill, sparkles
    def tgate(s):
        if s < GATE_T - 0.5:
            return T(0, 0, RT * 2 + 0.9), s >= BORE_T0
        dz = drop_z(s, GATE_T, h=RT * 2 + 0.9, dur=0.22)
        if dz is None:
            return T(0, 0, RT * 2 + 0.9), True
        return T(0, 0, dz), True
    cst('tgate', tgate)
    cst('tguide', lambda s: (I4, s >= BORE_T0))
    evd(GATE_T, 'gate_clunk', 0.9, 'clunk')
    ev(GATE_T + 0.01, 'gate_hit', 0.7, 'hit')
    SHAKES.append((GATE_T, 0.7))
    evd(FILL[1], 'fill_riser', 0.7, 'riser', len=1.6)
    evd(FILL[0] + 0.05, 'fill_rush', 0.5, 'bp_rush', dur=2.0)

    def lake(s):
        lv = level(s) if False else None
        if s < FILL[0]:
            return T(0, 0, -3.0), False
        u = c01((s - FILL[0]) / (FILL[1] - FILL[0]))
        z = -0.6 + (LAKE + 0.6) * (1 - (1 - u) ** 1.5)
        return T(0, 0, z), True
    cst('lake', lake)
    cst('lsec', lambda s: (I4, s >= FILL[0]))
    rngk = np.random.default_rng(12)
    for k in range(N_SPARK):
        t0 = FILL[0] + 0.2 + k * 0.13
        px, py = rngk.uniform(-10, 12), rngk.uniform(4, 30)

        def kf(s, t0=t0, px=px, py=py):
            a = s - t0
            if a < 0 or a > 0.5 or s >= FILL[1] + 0.3:
                return I4, False
            u = c01((s - FILL[0]) / (FILL[1] - FILL[0]))
            z = -0.6 + (LAKE + 0.6) * (1 - (1 - u) ** 1.5)
            g = math.sin(math.pi * a / 0.5) * 2.2
            return T(px, py, z + 0.08) @ S(g, g, g), True
        cst(f'spk{k}', kf)
        if k % 3 == 0:
            evd(t0 + 0.2, f'spark{k}', 0.25, 'pop', f0=900 + 40 * k)

    # ================= penstocks, turbines, tailrace, power lines
    cst('phs', lambda s: (I4, True))
    for j, x in enumerate(PEN_X):
        P = pen_path(x)
        seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
        cum = np.concatenate([[0], np.cumsum(seg)])
        Ltot = cum[-1]
        for k in range(8):
            def pf2(s, k=k, P=P, cum=cum, Ltot=Ltot):
                if not (PEN_T <= s < XRAY2[2]):
                    return I4, False
                d = ((s - PEN_T) * 7.0 + k * Ltot / 8) % Ltot
                i = int(np.searchsorted(cum, d) - 1); i = max(0, min(i, len(seg) - 1))
                u = (d - cum[i]) / max(seg[i], 1e-6)
                p = P[i] + (P[i + 1] - P[i]) * u
                return T(*p), True
            cst(f'pfl{j}_{k}', pf2)
        cx, cy = x, PH[3] - 2.3

        def rf(s, cx=cx, cy=cy, j=j):
            if s < PH_ON:
                return I4, False
            if s < SPIN[0]:
                ang = 0.0
            else:
                a = s - SPIN[0]
                dur = SPIN[1] - SPIN[0]
                w_max = 2 * math.pi * 3.0
                ang = (0.5 * w_max / dur * a * a) if a < dur else (0.5 * w_max * dur + w_max * (a - dur))
            return T(cx, cy, 0) @ R('z', ang + 0.4 * j), True
        cst(f'runner{j}', rf)
    evd(PEN_T + 0.02, 'pen_rush', 0.6, 'bp_rush', dur=1.6)
    evd(XRAY2[0] + 0.05, 'xray2_swish', 0.45, 'swish')
    evd(SPIN[0], 'turbine_hum', 0.7, 'hum', dur=3.4)
    evd(SPIN[1], 'turbine_riser', 0.6, 'riser', len=1.4)
    evd(SPIN[1] + 0.02, 'turbine_ding', 0.55, 'ding', note=88)
    cst('tail', lambda s: (T(0, 0, -0.4 * (1 - smooth(c01((s - TAIL_T) / 0.5)))), s >= TAIL_T))
    evd(TAIL_T + 0.05, 'tail_gush', 0.45, 'hs_gush')
    # glow pulse along both cables; pylon flashes
    cl_len = []
    for c in CABLES:
        seg = np.linalg.norm(np.diff(c, axis=0), axis=1)
        cl_len.append((c, seg, np.concatenate([[0], np.cumsum(seg)])))
    py_d = []
    c0, seg0, cum0 = cl_len[0]
    for x, y in PYLONS:
        d2 = np.hypot(c0[:, 0] - x, c0[:, 1] - y)
        py_d.append(float(cum0[int(np.argmin(d2))]))
    for k in range(2):
        c, seg, cum = cl_len[k]

        for j in range(5):
          def gf(s, c=c, seg=seg, cum=cum, j=j):
            if not (GLOW[0] <= s < GLOW[1] + 0.15):
                return I4, False
            u = c01((s - GLOW[0]) / (GLOW[1] - GLOW[0]))
            d = max(0.0, cum[-1] * u - 0.30 * j)
            i = int(np.searchsorted(cum, d) - 1); i = max(0, min(i, len(seg) - 1))
            w = (d - cum[i]) / max(seg[i], 1e-6)
            p = c[i] + (c[i + 1] - c[i]) * w
            return T(*p), True
          cst(f'glw{k}_{j}', gf)
    for k, (x, y) in enumerate(PYLONS):
        tk = GLOW[0] + (GLOW[1] - GLOW[0]) * py_d[k] / cum0[-1]

        def pff(s, tk=tk, x=x, y=y):
            a = s - tk
            if a < 0 or a > 0.35:
                return I4, False
            g = 1.6 * math.sin(math.pi * a / 0.35)
            return T(x, y, PY_H - 0.8) @ S(g, g, g), True
        cst(f'pflash{k}', pff)
        evd(tk, f'pylon_tink{k}', 0.6, 'tink')
    evd(GLOW[0], 'glow_swish', 0.4, 'swish')

    # ================= the payoff: windows cascade
    for q in range(len(HOUSES)):
        k = WIN_ORDER[q]
        tw = WIN_T[0] + (WIN_T[1] - WIN_T[0]) * WIN_RANK[k]
        evd(tw + 0.01, f'win_pop{q}', 0.4 + 0.2 * (q % 2), 'pop', f0=340 + 30 * (q % 8))
    ev(MUTE[1], 'payoff_hit', 0.9, 'hit')

    people(tl)
    # static pieces gated on their parents
    for nm in ('casing', 'gens', 'pens', 'phfloor'):
        cst(nm, lambda s: (I4, s >= PH_ON))
    cst('phs', lambda s: (about((PH[0], PH[2], 0.0), S(1, 1, pop_s(s, PH_ON, 0.24) or 1e-3)), s >= PH_ON))
    evd(PH_ON + 0.03, 'ph_pop', 0.6, 'thud', f0=110)
    for k in range(len(PYLONS)):
        t0 = PWR_ON + 0.12 * k
        cst(f'pyl{k}', lambda s, t0=t0, k=k: (about((PYLONS[k][0], PYLONS[k][1], 0.0), S(1, 1, pop_s(s, t0, 0.24) or 1e-3)), s >= t0))
    cst('cables', lambda s: (I4, s >= PWR_ON + 0.5))
    cst('jetty', lambda s: (I4, s >= FILL[1] - 0.2))
    for k in range(len(BOATS)):
        cst(f'boat{k}', lambda s, k=k: (T(0, 0, 0.04 * math.sin(2 * math.pi * 0.5 * s + k)), s >= FILL[1] + 0.1))
    cst('mtns', lambda s: (I4, True))
    for nm in [n for n in rk.ORDER if n.startswith(('rock', 'picnic', 'shrub'))]:
        cst(nm, lambda s: (I4, s >= HOUSE_T[0]))
    return tl


PH_ON = 21.90                                   # the powerhouse lands once the dam is done (seen in the dam-done wide)
PWR_ON = 22.00
WIN_RANK = {}
WIN_ORDER = []


def _win_rank():
    d = [(math.hypot(h['x'] - PYLONS[-1][0], h['y'] - PYLONS[-1][1]), int(h['name'][2:])) for h in HOUSES]
    d.sort()
    WIN_ORDER.clear(); WIN_ORDER.extend(k for _, k in d)
    for q, k in enumerate(WIN_ORDER):
        WIN_RANK[k] = q / max(1, len(WIN_ORDER) - 1)


# ------------------------------------------------------------------------------------------- people
def stand_idle(t, look_=0.0, ph_=0.0):
    q = dict(fg.POSES['stand'])
    w = math.sin(2 * math.pi * 0.3 * t + ph_)
    q['hip_l'] = 3 + 2 * w; q['knee_l'] = 6 + 3 * w; q['spine_side'] = 1.5 * w
    q['elbow_l'] = 24; q['elbow_r'] = 20; q['sh_l'] = 8; q['sh_r'] = 10; q['sh_l_out'] = 9; q['sh_r_out'] = 8
    q['spine'] = 6; q['neck'] = 10; q['neck_turn'] = look_
    return q


def fam_pose(who, t):
    if who == 'kid':
        q = stand_idle(t, 18.0, 1.0)
        # a relaxed half-raised wave (elbow bent, hand at head height), waving gently
        w = math.sin(2 * math.pi * 1.6 * t)
        q['sh_r'] = 70; q['sh_r_out'] = 38; q['elbow_r'] = 95 + 12 * w; q['sh_r_rot'] = 60
        return q
    if who == 'dad':
        q = stand_idle(t, 22.0, 2.0)
        q['sh_r'] = 14; q['sh_r_out'] = 24; q['elbow_r'] = 30               # a hand on the kid's shoulder side
        return q
    q = stand_idle(t, -14.0, 0.5)
    w = math.sin(2 * math.pi * 1.3 * t + 0.7)
    q['sh_l'] = 64; q['sh_l_out'] = 32; q['elbow_l'] = 88 + 10 * w; q['sh_l_rot'] = 55
    return q


def builder_state(who, t):
    """(pose, M, visible) for builder 'b1' / 'b2' standing on the finished lift beside the fresh block."""
    idx = 0 if who == 'b1' else 1
    col, k, off = BUILDER_SPOTS[idx]
    fig = PEOPLE[who]
    if not (14.88 <= t < 18.70):
        return 'stand', I4, False
    a = 0.5 * (COL_A[col] + COL_A[col + 1])
    ztop = ZL[k + 1]
    r = DAM_R - 0.5 * th(ztop) + off
    x, y, _ = polar(r, a, 0)
    # face the fresh block (column 5)
    af = 0.5 * (COL_A[5] + COL_A[6])
    fx, fy, _ = polar(DAM_R - 0.5 * th(ztop), af, 0)
    yaw = math.degrees(math.atan2(fx - x, fy - y)) + (25 if idx == 0 else -30)
    q = stand_idle(t, 10.0 if idx == 0 else -12.0, idx * 1.7)
    if idx == 1:                                       # holding a vibrator poker down into the fresh concrete direction
        q['sh_r'] = 32; q['elbow_r'] = 40; q['sh_r_out'] = 6; q['spine'] = 14
    return q, fig.root(q, (x, y, yaw), floor=ztop), True


def people(tl):
    caches = {}

    def mk(who, fn):
        cache = caches.setdefault(who, {})

        def g(t):
            if t not in cache:
                if len(cache) > 64:
                    cache.clear()
                cache[t] = fn(who, t)
            return cache[t]
        return g
    for who in ('b1', 'b2'):
        sb = mk(who, lambda w, t: builder_state(w, ST(t)))
        PEOPLE[who].animate(tl, pose=lambda t, sb=sb: sb(t)[0], M=lambda t, sb=sb: sb(t)[1], visible=lambda t, sb=sb: sb(t)[2])
    for who in ('mom', 'dad', 'kid'):
        PEOPLE[who].animate(tl, pose=lambda t, who=who: fam_pose(who, ST(t)), visible=lambda t: ST(t) >= 36.50)


def music_cfg():
    M = dict(drop_at=0, chords=[[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62]],
             roots=[45, 41, 43, 40], pluck_bars=[0, 1], riser=False)
    M.update(pluck_bars='all', mute=[list(MUTE)])
    return dict(bpm=BPM, MUSIC=M)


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


def _water_shader(m, nfr, fps, col=(0.0, 0.30, 0.38), tcol=(0.24, 0.72, 0.80), mixf=0.52, speed=(0.12, 0.07, 0.05)):
    nt, N, L = _nodes(m)
    N.clear()
    o = N.new('ShaderNodeOutputMaterial')
    pr = N.new('ShaderNodeBsdfPrincipled')
    pr.inputs['Base Color'].default_value = (*col, 1.0)
    pr.inputs['Roughness'].default_value = 0.03
    for nm_, v in (('IOR', 1.33), ('Specular IOR Level', 0.6)):
        if nm_ in pr.inputs:
            pr.inputs[nm_].default_value = v
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping')
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.35; nz.inputs['Detail'].default_value = 5.0
    nz2 = N.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = 1.7; nz2.inputs['Detail'].default_value = 2.0
    L.new(tc.outputs['Object'], mp.inputs['Vector']); L.new(mp.outputs['Vector'], nz.inputs['Vector'])
    L.new(mp.outputs['Vector'], nz2.inputs['Vector'])
    ad = N.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = 0.4
    L.new(nz2.outputs['Fac'], ad.inputs[0]); L.new(nz.outputs['Fac'], ad.inputs[2])
    bu = N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = 0.14; bu.inputs['Distance'].default_value = 0.04
    L.new(ad.outputs['Value'], bu.inputs['Height']); L.new(bu.outputs['Normal'], pr.inputs['Normal'])
    for f in (0, nfr - 1):                            # the ripples drift gently
        t = f / fps
        mp.inputs['Location'].default_value = (speed[0] * t, speed[1] * t, speed[2] * t)
        mp.inputs['Location'].keyframe_insert('default_value', frame=f + 1)
    tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (*tcol, 1.0)
    mx = N.new('ShaderNodeMixShader'); mx.inputs['Fac'].default_value = mixf
    L.new(tr.outputs['BSDF'], mx.inputs[1]); L.new(pr.outputs['BSDF'], mx.inputs[2])
    lp = N.new('ShaderNodeLightPath')
    mxm = N.new('ShaderNodeMath'); mxm.operation = 'MAXIMUM'
    L.new(lp.outputs['Is Shadow Ray'], mxm.inputs[0]); L.new(lp.outputs['Is Diffuse Ray'], mxm.inputs[1])
    tr2 = N.new('ShaderNodeBsdfTransparent')
    mx2 = N.new('ShaderNodeMixShader')
    L.new(mxm.outputs['Value'], mx2.inputs['Fac']); L.new(mx.outputs['Shader'], mx2.inputs[1]); L.new(tr2.outputs['BSDF'], mx2.inputs[2])
    L.new(mx2.outputs['Shader'], o.inputs['Surface'])


def _level_mask(N, L, lv_sock_fn):
    geo = N.new('ShaderNodeNewGeometry'); sep = N.new('ShaderNodeSeparateXYZ')
    L.new(geo.outputs['Position'], sep.inputs['Vector'])
    val = N.new('ShaderNodeValue')
    lt = N.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'
    L.new(sep.outputs['Z'], lt.inputs[0]); L.new(val.outputs['Value'], lt.inputs[1])
    lv_sock_fn(val.outputs['Value'])
    return lt.outputs['Value'], sep


def _wsec_shader(m, nfr, fps, lvl=None, col=(0.22, 0.66, 0.78), emis=(0.02, 0.44, 0.62)):
    nt, N, L = _nodes(m)
    N.clear()
    o = N.new('ShaderNodeOutputMaterial')
    tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (*col, 1.0)
    em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*emis, 1.0); em.inputs['Strength'].default_value = 0.42
    ad = N.new('ShaderNodeAddShader')
    L.new(tr.outputs['BSDF'], ad.inputs[0]); L.new(em.outputs['Emission'], ad.inputs[1])
    df = N.new('ShaderNodeBsdfDiffuse'); df.inputs['Color'].default_value = (0.18, 0.62, 0.72, 1.0)
    mxd = N.new('ShaderNodeMixShader'); mxd.inputs['Fac'].default_value = 0.35
    L.new(ad.outputs['Shader'], mxd.inputs[1]); L.new(df.outputs['BSDF'], mxd.inputs[2])
    lp = N.new('ShaderNodeLightPath')
    tr2 = N.new('ShaderNodeBsdfTransparent')
    mx2 = N.new('ShaderNodeMixShader')
    L.new(lp.outputs['Is Camera Ray'], mx2.inputs['Fac']); L.new(tr2.outputs['BSDF'], mx2.inputs[1]); L.new(mxd.outputs['Shader'], mx2.inputs[2])
    if lvl is None:
        L.new(mx2.outputs['Shader'], o.inputs['Surface'])
        return
    keys = []
    mask, _ = _level_mask(N, L, keys.append)
    mx3 = N.new('ShaderNodeMixShader')
    tr3 = N.new('ShaderNodeBsdfTransparent')
    L.new(mask, mx3.inputs['Fac']); L.new(tr3.outputs['BSDF'], mx3.inputs[1]); L.new(mx2.outputs['Shader'], mx3.inputs[2])
    L.new(mx3.outputs['Shader'], o.inputs['Surface'])
    _key_series(keys[0].node.outputs[0], lvl, nfr, fps)


def _card_shader(m, col, emis, k_alpha=0.75, noise=4.0):
    nt, N, L = _nodes(m)
    N.clear()
    o = N.new('ShaderNodeOutputMaterial'); tr = N.new('ShaderNodeBsdfTransparent')
    df = N.new('ShaderNodeBsdfPrincipled')
    df.inputs['Base Color'].default_value = (*col, 1.0); df.inputs['Roughness'].default_value = 1.0
    df.inputs['Emission Color'].default_value = (*col, 1.0); df.inputs['Emission Strength'].default_value = emis
    tc = N.new('ShaderNodeTexCoord')
    ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 0.5
    mr.inputs['To Min'].default_value = 1.0; mr.inputs['To Max'].default_value = 0.0
    pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 1.6
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = noise; nz.inputs['Detail'].default_value = 4.0
    m1 = N.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'
    m2 = N.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; m2.inputs[1].default_value = 1.4 * k_alpha
    mc = N.new('ShaderNodeMath'); mc.operation = 'MINIMUM'; mc.inputs[1].default_value = 0.92
    mx = N.new('ShaderNodeMixShader')
    L.new(tc.outputs['Object'], ln.inputs[0]); L.new(ln.outputs['Value'], mr.inputs['Value'])
    L.new(mr.outputs['Result'], pw.inputs[0]); L.new(tc.outputs['Object'], nz.inputs['Vector'])
    L.new(pw.outputs['Value'], m1.inputs[0]); L.new(nz.outputs['Fac'], m1.inputs[1])
    L.new(m1.outputs['Value'], m2.inputs[0]); L.new(m2.outputs['Value'], mc.inputs[0])
    L.new(mc.outputs['Value'], mx.inputs['Fac'])
    L.new(tr.outputs['BSDF'], mx.inputs[1]); L.new(df.outputs['BSDF'], mx.inputs[2])
    L.new(mx.outputs['Shader'], o.inputs['Surface'])


def _fade(m, fn, nfr, fps):
    """Wrap a material's surface in Mix(Transparent, surface) with a keyed opacity fn(t)."""
    nt, N, L = _nodes(m)
    out = next((n for n in N if n.type == 'OUTPUT_MATERIAL'), None)
    if out is None or not out.inputs['Surface'].links:
        return
    src = out.inputs['Surface'].links[0].from_socket
    tr = N.new('ShaderNodeBsdfTransparent')
    mx = N.new('ShaderNodeMixShader')
    L.new(tr.outputs['BSDF'], mx.inputs[1]); L.new(src, mx.inputs[2])
    L.new(mx.outputs['Shader'], out.inputs['Surface'])
    _key_series(mx.inputs['Fac'], fn, nfr, fps)


def _foam_shader(m, nfr, fps):
    """The spillway sheet: bright turquoise-white water with foam streaks scrolling down the chute."""
    nt, N, L = _nodes(m)
    N.clear()
    o = N.new('ShaderNodeOutputMaterial')
    pr = N.new('ShaderNodeBsdfPrincipled')
    pr.inputs['Roughness'].default_value = 0.15
    geo = N.new('ShaderNodeNewGeometry')
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.4, 0.5, 0.5)
    L.new(geo.outputs['Position'], mp.inputs['Vector'])
    for f in (0, nfr - 1):
        t = f / fps
        mp.inputs['Location'].default_value = (0.0, 0.0, 9.0 * t)
        mp.inputs['Location'].keyframe_insert('default_value', frame=f + 1)
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.2; nz.inputs['Detail'].default_value = 6.0
    L.new(mp.outputs['Vector'], nz.inputs['Vector'])
    cr = N.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].position = 0.42; cr.color_ramp.elements[0].color = (0.02, 0.50, 0.58, 1.0)
    cr.color_ramp.elements[1].position = 0.70; cr.color_ramp.elements[1].color = (0.92, 0.98, 1.0, 1.0)
    L.new(nz.outputs['Fac'], cr.inputs['Fac'])
    L.new(cr.outputs['Color'], pr.inputs['Base Color'])
    pr.inputs['Emission Color'].default_value = (0.7, 0.9, 0.95, 1.0)
    pr.inputs['Emission Strength'].default_value = 0.25
    bu = N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = 0.5
    L.new(nz.outputs['Fac'], bu.inputs['Height']); L.new(bu.outputs['Normal'], pr.inputs['Normal'])
    L.new(pr.outputs['BSDF'], o.inputs['Surface'])


def _ghost_shader(m, col=(0.55, 0.80, 0.95), alpha=0.45, emis=0.6):
    nt, N, L = _nodes(m)
    N.clear()
    o = N.new('ShaderNodeOutputMaterial')
    tr = N.new('ShaderNodeBsdfTransparent')
    em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*col, 1.0); em.inputs['Strength'].default_value = emis
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    mr = N.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = alpha * 0.5; mr.inputs['To Max'].default_value = min(1.0, alpha * 1.8)
    L.new(lw.outputs['Facing'], mr.inputs['Value'])
    mx = N.new('ShaderNodeMixShader')
    L.new(mr.outputs['Result'], mx.inputs['Fac']); L.new(tr.outputs['BSDF'], mx.inputs[1]); L.new(em.outputs['Emission'], mx.inputs[2])
    L.new(mx.outputs['Shader'], o.inputs['Surface'])


def world_hook(bpy, sc, world):
    """Blender only: HDRI sky, water, sections, x-ray fades, foam, soft cards, per-shot exposure."""
    fps = sc.render.fps
    nfr = sc.frame_end
    if sc.camera is not None:
        sc.camera.data.clip_end = 3000.0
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
        wt = float(os.environ.get('OL_WARM', '0.9'))           # warm only the light that falls on surfaces
        lp = nt.nodes.new('ShaderNodeLightPath'); mulc = nt.nodes.new('ShaderNodeMix'); mulc.data_type = 'RGBA'
        mulc.blend_type = 'MULTIPLY'; mulc.inputs['Factor'].default_value = 1.0
        mulc.inputs[7].default_value = (1.0 + 0.14 * wt, 1.0 + 0.01 * wt, 1.0 - 0.16 * wt, 1.0)
        mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
        nt.links.new(env.outputs['Color'], mulc.inputs[6])
        nt.links.new(lp.outputs['Is Diffuse Ray'], mix.inputs['Factor'])
        nt.links.new(env.outputs['Color'], mix.inputs[6]); nt.links.new(mulc.outputs[2], mix.inputs[7])
        sky = nt.nodes.new('ShaderNodeMix'); sky.data_type = 'RGBA'; sky.blend_type = 'MULTIPLY'
        sky.inputs['Factor'].default_value = 1.0; sky.inputs[7].default_value = (0.50, 0.58, 0.70, 1.0)
        nt.links.new(mix.outputs[2], sky.inputs[6])
        cam = nt.nodes.new('ShaderNodeMix'); cam.data_type = 'RGBA'
        nt.links.new(lp.outputs['Is Camera Ray'], cam.inputs['Factor'])
        nt.links.new(mix.outputs[2], cam.inputs[6]); nt.links.new(sky.outputs[2], cam.inputs[7])
        nt.links.new(cam.outputs[2], bg.inputs['Color'])
        bg.inputs['Strength'].default_value = float(os.environ.get('OL_HDRI', '1.5'))
        print(f'world_hook: {HDRI}, rotation {math.degrees(rot):.1f} deg', flush=True)
    for nm, kw in (('water', {}), ('river', dict(speed=(0.0, -0.6, 0.05), mixf=0.45))):
        m = bpy.data.materials.get(nm)
        if m is not None:
            _water_shader(m, nfr, fps, **kw)
    m = bpy.data.materials.get('wsec')
    if m is not None:
        _wsec_shader(m, nfr, fps, lvl=lambda t: level(t))
    m = bpy.data.materials.get('rsec')
    if m is not None:
        _wsec_shader(m, nfr, fps)
    m = bpy.data.materials.get('foam')
    if m is not None:
        _foam_shader(m, nfr, fps)
    m = bpy.data.materials.get('ghost')
    if m is not None:
        _ghost_shader(m)
    m = bpy.data.materials.get('gwater')
    if m is not None:
        _ghost_shader(m, col=(0.20, 0.62, 0.78), alpha=0.80, emis=0.55)
    for nm, fn in (('hillx', xray1), ('conc_c', xray_cool), ('conc_p', xray2), ('ph_x', xray2)):
        m = bpy.data.materials.get(nm)
        if m is not None:
            _fade(m, fn, nfr, fps)
    for nm, col, em, ka in (('spray', (0.95, 0.98, 1.0), 0.55, 0.55), ('dust', (0.80, 0.76, 0.68), 0.30, 0.8),
                            ('steam', (0.97, 0.98, 1.0), 0.6, 0.9)):
        m = bpy.data.materials.get(nm)
        if m is not None:
            _card_shader(m, col, em, ka)
    base = BLENDER['exposure']
    for f in range(nfr):
        t = f / fps
        sc.view_settings.exposure = base + exposure_extra(t)
        sc.keyframe_insert(data_path='view_settings.exposure', frame=f + 1)


EXPO = [(0.0, 0.0), (29.55, 0.0), (29.6, 0.35), (32.08, 0.35), (32.12, 0.55), (34.5, 0.55), (34.55, -0.20), (36.6, -0.20), (36.65, 0.0)]                                     # (t, extra exposure) keys, tuned on look tests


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
