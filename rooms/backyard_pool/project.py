"""How a Hole in Your Yard Becomes a Swimming Pool (V7): a narrated explainer, 40 s, realism kit, outdoors.

A bright back garden on a cut block of soil (topsoil, clay, gravel). The block's south face is a section that cuts the
pool lengthwise, so the hole, the steel cage, the sprayed shell, the pipes and finally the water read in section.
1 Hook: sod blocks burst out of the lawn past the lens; the pool-shaped hole opens.
2 The excavator digs, column by column: shallow at the west end, deep at the east end.
3 The steel cage snaps in, floor rows then walls.
4 Money shot: the builder sprays concrete over the cage (half speed), the shell builds strip by strip.
5 The pump and filter land; the pipes pop in along the section; a blue flow pulse runs through them.
6 Coping stones clack in round the edge; the tile line clicks on; white plaster wipes on.
7 A garden hose drops in; a time-lapse fill.
8 A kid runs from the house and cannonballs in; the section shows the splash underwater; a drifting final wide.

Units: metres. x = east, y = north, z = up, lawn at z = 0. The section is the plane y = 0 (the block's south face).

    ROOM_REST=1 ...   the finished garden; the camera steps through the stations (start poses; ROOM_END=1 end poses)
    ROOM_WORK=1       with ROOM_REST: the dug hole with the cage (no shell, no water)
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'pipeline'))
import roomkit as rk
from roomkit import (srgb, mat, add, box, lathe, tube, ellipsoid, rbox, T, S, R, about, xform, rect_light, spot_rect)
from animkit import Timeline, c01, eoc, eob, smooth
from camkit import lerp_cam
import figure as fg
try:
    import polyhaven as ph
except Exception:
    ph = None

REST = os.environ.get('ROOM_REST') == '1'
REST_END = os.environ.get('ROOM_END') == '1'
REST_WORK = os.environ.get('ROOM_WORK') == '1'
KIT = os.environ.get('NOKIT') != '1'
BLENDER_RUN = 'bpy' in sys.modules

FPS = 25
DUR = 40.0 if not REST else 30.0
BPM = 120.0
CAPTIONS = []                                    # no on-screen text
I4 = np.eye(4)

# ------------------------------------------------------------------------------------------- the site
BX0, BX1, BY0, BY1, BZ = -8.0, 8.0, 0.0, 13.0, -3.0     # the cut block
TOPSOIL, CLAY = -0.30, -1.50                     # layer bottoms (gravel below)
PX0, PX1, PY1 = -4.0, 4.0, 3.6                   # pool interior (the section y = 0 is its south edge)
FL_SH, FL_DP = -1.10, -2.00                      # interior floor: shallow (west) and deep (east)
SL0, SL1 = -1.0, 1.0                             # the floor slopes between these x
SHELL = 0.25
EX0, EX1, EY1 = PX0 - SHELL, PX1 + SHELL, PY1 + SHELL   # the excavation
PLA = 0.02                                       # plaster thickness (inside the shell)
WATER_TOP = -0.13
HOUSE = (-6.4, 3.2, 9.4, 12.6)                   # x0, x1, y0, y1
HOUSE_H = 3.3
DECK = (-6.8, 3.6, 6.9, 9.4, 0.16)               # x0, x1, y0, y1, top
PAD = (5.3, 7.5, 0.35, 1.85)                     # equipment pad x0, x1, y0, y1
SUN_AZ, SUN_EL = 152.0, 52.0                     # sun from the south-south-east: the section face is sunlit
_sd = np.array([math.sin(math.radians(SUN_AZ)) * math.cos(math.radians(SUN_EL)),
                math.cos(math.radians(SUN_AZ)) * math.cos(math.radians(SUN_EL)), math.sin(math.radians(SUN_EL))])
SUN_DIR = -_sd
HDRI = 'kloofendal_48d_partly_cloudy_puresky'


def floor_z(x):
    """Interior floor height at x (without plaster)."""
    u = np.clip((np.asarray(x, float) - SL0) / (SL1 - SL0), 0, 1)
    return FL_SH + (FL_DP - FL_SH) * (u * u * (3 - 2 * u))


def ex_floor(x):
    return floor_z(x) - SHELL


def shell_floor(x):
    return floor_z(x) - PLA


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


def quad(a, b, c, d, n):
    return oriented((np.array([[a, b, c], [a, c, d]], float), None), n)


def cat(parts):
    return np.concatenate([p[0] for p in parts]), np.concatenate([p[1] for p in parts])


def hexa(x0, x1, y0, y1, zb0, zb1, zt0, zt1):
    """A box whose bottom (zb0 at x0, zb1 at x1) and top (zt0, zt1) may slope along x."""
    v = lambda x, y, z: (x, y, z)
    parts = [quad(v(x0, y0, zt0), v(x1, y0, zt1), v(x1, y1, zt1), v(x0, y1, zt0), np.cross([x1 - x0, 0, zt1 - zt0], [0, 1, 0])),
             quad(v(x0, y0, zb0), v(x1, y0, zb1), v(x1, y1, zb1), v(x0, y1, zb0), -np.cross([x1 - x0, 0, zb1 - zb0], [0, 1, 0])),
             quad(v(x0, y0, zb0), v(x1, y0, zb1), v(x1, y0, zt1), v(x0, y0, zt0), (0, -1, 0)),
             quad(v(x0, y1, zb0), v(x1, y1, zb1), v(x1, y1, zt1), v(x0, y1, zt0), (0, 1, 0)),
             quad(v(x0, y0, zb0), v(x0, y1, zb0), v(x0, y1, zt0), v(x0, y0, zt0), (-1, 0, 0)),
             quad(v(x1, y0, zb1), v(x1, y1, zb1), v(x1, y1, zt1), v(x1, y0, zt1), (1, 0, 0))]
    P, N = cat(parts)
    # the top / bottom normals from the cross products above
    return P, N


def card(inst, m):
    add(inst, (np.array([[[-0.5, 0, -0.5], [0.5, 0, -0.5], [0.5, 0, 0.5]], [[-0.5, 0, -0.5], [0.5, 0, 0.5], [-0.5, 0, 0.5]]]),
               np.array([[[0, -1.0, 0]] * 3] * 2)), m)


def layer_of(z):
    return 'topsoil' if z > TOPSOIL else ('clay' if z > CLAY else 'gravel')


def band_face(xs, zlo, zhi, y, normal, name, suffix=''):
    """A vertical face in the plane y = const from zlo(x) to zhi(x), split into soil-layer bands."""
    for z0, z1, m in ((CLAY - 9, CLAY, 'gravel'), (CLAY, TOPSOIL, 'clay'), (TOPSOIL, 0.0, 'topsoil')):
        lo = np.clip(zlo(xs), z0, z1); hi = np.clip(zhi(xs), z0, z1)
        if np.all(hi - lo < 1e-4):
            continue
        V = np.zeros((len(xs), 2, 3))
        V[:, 0] = np.stack([xs, np.full_like(xs, y), lo], 1); V[:, 1] = np.stack([xs, np.full_like(xs, y), hi], 1)
        add(name, oriented(gtri(V), normal), m + suffix)


def band_face_x(ys, zlo, zhi, x, normal, name):
    for z0, z1, m in ((CLAY - 9, CLAY, 'gravel'), (CLAY, TOPSOIL, 'clay'), (TOPSOIL, 0.0, 'topsoil')):
        lo = np.clip(zlo(ys), z0, z1); hi = np.clip(zhi(ys), z0, z1)
        if np.all(hi - lo < 1e-4):
            continue
        V = np.zeros((len(ys), 2, 3))
        V[:, 0] = np.stack([np.full_like(ys, x), ys, lo], 1); V[:, 1] = np.stack([np.full_like(ys, x), ys, hi], 1)
        add(name, oriented(gtri(V), normal), m)


# ------------------------------------------------------------------------------------------- materials
DUSTY = (112, 140, 168)


def materials():
    mat('grass', tex=3, col=srgb(118, 176, 84), p=(0.10,))
    mat('topsoil', tex=3, col=srgb(176, 138, 100), p=(0.06,))
    mat('clay', tex=3, col=srgb(218, 182, 138), p=(0.05,))
    mat('gravel', tex=3, col=srgb(212, 202, 184), p=(0.18,))
    mat('dirt_in', tex=3, col=srgb(206, 170, 126), p=(0.05,))           # the hole's dug faces (a touch darker)
    mat('base', col=srgb(236, 236, 234), rough=0.9)
    mat('conc', tex=3, col=srgb(196, 198, 198), p=(0.05,))              # sprayed concrete (gunite grey)
    mat('conc_wet', tex=3, col=srgb(168, 170, 172), p=(0.05,))
    mat('rebar', col=srgb(124, 92, 74), rough=0.45, f0=0.06, glossy=True)
    mat('plaster', col=srgb(244, 246, 246), rough=0.55)
    mat('tile', tex=12, col=srgb(88, 142, 190), col2=srgb(236, 240, 242), p=(0.094, 0.094, 0.004, 1, 0.0), rough=0.25, f0=0.04, glossy=True)
    mat('tile_x', tex=12, col=srgb(88, 142, 190), col2=srgb(236, 240, 242), p=(0.094, 0.094, 0.004, 0, 0.0), rough=0.25, f0=0.04, glossy=True)
    mat('coping', tex=3, col=srgb(226, 220, 208), p=(0.04,))
    mat('pave', tex=3, col=srgb(222, 218, 210), p=(0.04,))
    mat('deck', tex=1, col=srgb(214, 184, 146), col2=srgb(196, 164, 126), p=(0.14, 1.8), rough=0.6)
    mat('wall_w', col=srgb(244, 244, 242), rough=0.7)
    mat('trim', col=srgb(70, 74, 80), rough=0.5)
    mat('glass', col=srgb(196, 214, 222), rough=0.05, f0=0.06, glossy=True)
    mat('int_w', col=srgb(238, 236, 232), rough=0.8)
    mat('int_floor', col=srgb(214, 190, 158), rough=0.6)
    mat('sofa', col=srgb(214, 210, 202), rough=0.9)
    mat('cush', col=srgb(*DUSTY), rough=0.85)                           # loungers (the accent)
    mat('frame_w', col=srgb(240, 240, 238), rough=0.4, f0=0.04, glossy=True)
    mat('pump', col=srgb(*DUSTY), rough=0.40, f0=0.05, glossy=True)    # the pump housing (the accent)
    mat('filt', col=srgb(226, 228, 228), rough=0.35, f0=0.05, glossy=True)
    mat('pad', tex=3, col=srgb(214, 214, 210), p=(0.04,))
    mat('pipe', col=srgb(236, 238, 238), rough=0.35, f0=0.05, glossy=True)
    mat('flow', col=srgb(60, 170, 255), rough=0.3, emis=(0.10, 0.85, 2.4))
    mat('hose', col=srgb(92, 150, 108), rough=0.45, f0=0.04, glossy=True)
    mat('exc_w', col=srgb(242, 242, 240), rough=0.35, f0=0.05, glossy=True)
    mat('exc_b', col=srgb(*DUSTY), rough=0.40, f0=0.05, glossy=True)
    mat('exc_d', col=srgb(78, 82, 88), rough=0.7)
    mat('exc_g', col=srgb(150, 176, 194), rough=0.08, f0=0.06, glossy=True)
    mat('steel', col=srgb(150, 156, 162), rough=0.3, f0=0.3, glossy=True)
    mat('helmet', col=srgb(246, 246, 244), rough=0.3, f0=0.05, glossy=True)
    mat('water', col=srgb(70, 190, 200), rough=0.04, f0=0.03, glossy=True)
    mat('wsec', col=srgb(150, 220, 230), rough=0.1)
    mat('spray', col=srgb(196, 198, 198), rough=0.95)
    mat('jet', col=srgb(214, 216, 216), rough=0.9)
    mat('chalk', col=srgb(250, 250, 250), rough=0.8)
    mat('dust', col=srgb(214, 182, 140), rough=0.95)
    mat('splash', col=srgb(246, 250, 252), rough=0.9)
    mat('foam', col=srgb(244, 250, 252), rough=0.15, f0=0.04, glossy=True)
    mat('ring', col=srgb(238, 118, 96), rough=0.25, f0=0.05, glossy=True)
    mat('drop', col=srgb(230, 246, 250), rough=0.1, emis=(0.15, 0.17, 0.18))
    mat('bubble', col=srgb(236, 250, 255), rough=0.1, emis=(0.35, 0.40, 0.42))
    mat('leaf', col=srgb(92, 140, 72), rough=0.8)
    mat('pot', col=srgb(232, 228, 220), rough=0.6)
    mat('towel', col=srgb(244, 244, 240), rough=0.95)
    mat('sky', col=(0, 0, 0), emis=(0.78, 0.86, 0.98))
    mat('dark', col=srgb(60, 62, 66), rough=0.6)


def kit_looks():
    if ph is None or not KIT:
        return
    ph.texture('grass', 'grass_ground', tile=2.2, tint=srgb(128, 184, 92), tint_amount=0.62, detail=0.75, rough=0.95)
    ph.texture('topsoil', 'brown_mud_dry', tile=1.4, tint=srgb(172, 144, 116), tint_amount=0.85, detail=0.55, rough=0.95)
    ph.texture('clay', 'excavated_soil_wall', tile=2.4, tint=srgb(222, 196, 164), tint_amount=0.85, detail=0.55, rough=0.95)
    ph.texture('dirt_in', 'excavated_soil_wall', tile=2.0, tint=srgb(210, 186, 156), tint_amount=0.85, detail=0.6, rough=0.95)
    ph.texture('gravel', 'sandy_gravel', tile=1.1, tint=srgb(196, 188, 174), tint_amount=0.85, detail=1.0)
    for m, c in (('conc', (190, 192, 194)), ('conc_wet', (170, 172, 174)), ('pad', (214, 214, 210))):
        ph.texture(m, 'concrete_floor_02', tile=1.6, tint=srgb(*c), tint_amount=0.92, detail=0.6, normal=0.9,
                   rough=0.55 if m == 'conc' else None)
    ph.texture('plaster', 'white_plaster_02', tile=2.0, tint=srgb(244, 246, 246), tint_amount=0.95, detail=0.18)
    ph.texture('wall_w', 'white_plaster_02', tile=2.0, tint=srgb(244, 244, 242), tint_amount=0.95, detail=0.18)
    ph.texture('coping', 'white_sandstone_blocks_02', tile=1.2, tint=srgb(228, 222, 210), tint_amount=0.9, detail=0.45)
    ph.texture('pave', 'white_sandstone_blocks_02', tile=1.2, tint=srgb(224, 220, 212), tint_amount=0.9, detail=0.45)
    ph.texture('deck', 'wood_floor_deck', tile=2.2, rot=90, tint=srgb(206, 186, 160), tint_amount=0.88, detail=0.45)
    ph.texture('int_floor', 'wood_floor_deck', tile=1.6, rot=90, tint=srgb(214, 190, 158), tint_amount=0.75, detail=0.5)
    ph.texture('cush', 'rough_linen', tile=0.3, tint=srgb(*DUSTY), tint_amount=0.9, detail=0.5)
    ph.texture('sofa', 'rough_linen', tile=0.3, tint=srgb(214, 210, 202), tint_amount=0.9, detail=0.5)
    ph.texture('towel', 'knitted_fleece', tile=0.2, tint=srgb(244, 244, 240), tint_amount=0.9, detail=0.5)


# ------------------------------------------------------------------------------------------- the block
def build_block():
    # lawn top: the block minus the excavation (four rectangles), slightly inset where the block edge is
    for (x0, x1, y0, y1) in ((BX0, BX1, EY1, BY1), (BX0, EX0, BY0, EY1), (EX1, BX1, BY0, EY1)):
        add('lawn', quad((x0, y0, 0.0), (x1, y0, 0.0), (x1, y1, 0.0), (x0, y1, 0.0), (0, 0, 1)), 'grass')
    xs_out_w = np.linspace(BX0, EX0, 9); xs_out_e = np.linspace(EX1, BX1, 9)
    xs_in = np.linspace(EX0, EX1, 69)
    bz = lambda x: np.full_like(x, BZ)
    top = lambda x: np.zeros_like(x)
    # the section face (y = 0): full depth outside the excavation, below the dug floor inside it
    band_face(xs_out_w, bz, top, BY0, (0, -1, 0), 'sec')
    band_face(xs_out_e, bz, top, BY0, (0, -1, 0), 'sec')
    band_face(xs_in, bz, ex_floor, BY0, (0, -1, 0), 'sec')
    # the other cut faces
    ys = np.linspace(BY0, BY1, 14)
    band_face_x(ys, lambda y: np.full_like(y, BZ), lambda y: np.zeros_like(y), BX1, (1, 0, 0), 'sec')
    band_face_x(ys, lambda y: np.full_like(y, BZ), lambda y: np.zeros_like(y), BX0, (-1, 0, 0), 'sec')
    xs = np.linspace(BX0, BX1, 17)
    band_face(xs, bz, top, BY1, (0, 1, 0), 'sec')
    # the hole's dug faces (north wall, end walls, floor) in the dug-dirt material
    V = np.zeros((len(xs_in), 2, 3))
    V[:, 0] = np.stack([xs_in, np.full_like(xs_in, EY1), ex_floor(xs_in)], 1); V[:, 1] = np.stack([xs_in, np.full_like(xs_in, EY1), np.zeros_like(xs_in)], 1)
    add('hole', oriented(gtri(V), (0, -1, 0)), 'dirt_in')
    for x, n in ((EX0, (1, 0, 0)), (EX1, (-1, 0, 0))):
        z0 = float(ex_floor(x))
        add('hole', quad((x, 0.0, z0), (x, EY1, z0), (x, EY1, 0.0), (x, 0.0, 0.0), n), 'dirt_in')
    V = np.zeros((len(xs_in), 2, 3))
    V[:, 0] = np.stack([xs_in, np.zeros_like(xs_in), ex_floor(xs_in)], 1); V[:, 1] = np.stack([xs_in, np.full_like(xs_in, EY1), ex_floor(xs_in)], 1)
    add('hole', oriented(gtri(V), (0, 0, 1)), 'dirt_in')
    # the layout paint line round the dig (frame 1: the pool's outline)
    w, o = 0.13, 0.03
    for (x0, y0, x1, y1) in ((EX0 - o - w, EY1 + o, EX1 + o + w, EY1 + o + w), (EX0 - o - w, 0.0, EX0 - o, EY1 + o),
                             (EX1 + o, 0.0, EX1 + o + w, EY1 + o)):
        add('chalk', quad((x0, y0, 0.004), (x1, y0, 0.004), (x1, y1, 0.004), (x0, y1, 0.004), (0, 0, 1)), 'chalk')
    # the pale ground round the block
    add('base', quad((-80, -80, BZ - 0.02), (80, -80, BZ - 0.02), (80, 80, BZ - 0.02), (-80, 80, BZ - 0.02), (0, 0, 1)), 'base')


# the dirt blocks that fill the excavation
COLS_X = np.linspace(EX0, EX1, 9)                 # 8 columns along x
ROWS_Y = np.linspace(0.0, EY1, 4)                 # 3 rows along y
SLAB_Z = [0.0, TOPSOIL, -0.75, -1.20, -1.65, -2.10, -2.6]
GAP = 0.012
BLOCKS = []                                       # dict(name, i, j, k, x0, x1, y0, y1, z0, z1)


def slab(xa, xb, ya, yb, zbot, ztop, n=6):
    """A dirt block from zbot(x) (sampled, so it follows a sloped floor) up to a flat top."""
    xs = np.linspace(xa, xb, n)
    zb = np.array([float(zbot(x)) for x in xs])
    parts = []
    for y, nn in ((ya, (0, -1, 0)), (yb, (0, 1, 0))):
        V = np.zeros((n, 2, 3)); V[:, 0] = np.stack([xs, np.full(n, y), zb], 1); V[:, 1] = np.stack([xs, np.full(n, y), np.full(n, ztop)], 1)
        parts.append(oriented(gtri(V), nn))
    V = np.zeros((n, 2, 3)); V[:, 0] = np.stack([xs, np.full(n, ya), zb], 1); V[:, 1] = np.stack([xs, np.full(n, yb), zb], 1)
    parts.append(oriented(gtri(V), (0, 0, -1)))
    for x, z, nn in ((xa, zb[0], (-1, 0, 0)), (xb, zb[-1], (1, 0, 0))):
        parts.append(quad((x, ya, z), (x, yb, z), (x, yb, ztop), (x, ya, ztop), nn))
    top = quad((xa, ya, ztop), (xb, ya, ztop), (xb, yb, ztop), (xa, yb, ztop), (0, 0, 1))
    return cat(parts), top


def build_plug():
    for i in range(8):
        x0, x1 = COLS_X[i], COLS_X[i + 1]
        fmax = max(float(ex_floor(x)) for x in np.linspace(x0, x1, 7))
        for j in range(3):
            y0, y1 = ROWS_Y[j], ROWS_Y[j + 1]
            ya = y0 + (GAP if j > 0 else 0.0); yb = y1 - (GAP if j < 2 else 0.0)
            xa = x0 + (GAP if i > 0 else 0.0); xb = x1 - (GAP if i < 7 else 0.0)
            for k in range(len(SLAB_Z) - 1):
                zt, zb = SLAB_Z[k], SLAB_Z[k + 1]
                last = zb <= fmax + 0.15
                zta = zt - (GAP if k > 0 else 0.0)
                zbot = ex_floor if last else (lambda x, zb=zb: zb)
                nm = f'pb{i}_{j}_{k}'
                sides, top = slab(xa, xb, ya, yb, zbot, zta)
                m_side = layer_of(0.5 * (zta + (fmax if last else zb)))
                add(nm, top, 'grass' if k == 0 else m_side)
                add(nm, sides, 'topsoil' if k == 0 else m_side)
                BLOCKS.append(dict(name=nm, i=i, j=j, k=k, x0=xa, x1=xb, y0=ya, y1=yb, z0=(fmax if last else zb), z1=zta, last=last))
                if last:
                    break


# ------------------------------------------------------------------------------------------- the cage
CAGE_GROUPS = []                                  # [(name, kind)] in build order


def build_cage():
    r = 0.016
    off = 0.11                                    # from the dug face
    gi = 0
    # floor: bars along y at x steps, grouped by x (west to east), then cross bars along x
    xs = np.arange(EX0 + 0.16, EX1 - 0.1, 0.30)
    groups = np.array_split(xs, 8)
    for g in groups:
        nm = f'rb{gi}'; gi += 1
        for x in g:
            z = float(ex_floor(x)) + off
            add(nm, tube([(x, 0.02, z), (x, EY1 - off, z)], r, n=5, caps=False), 'rebar')
        x0, x1 = g[0] - 0.15, g[-1] + 0.15
        xx = np.linspace(x0, x1, 7)
        for y in np.arange(0.12, EY1 - off, 0.30):
            add(nm, tube([(x, y, float(ex_floor(x)) + off + 0.03) for x in xx], r * 0.9, n=5, caps=False), 'rebar')
        CAGE_GROUPS.append((nm, 'floor'))
    # north wall: vertical bars grouped by x, then horizontal rows
    yw = EY1 - off
    for g in np.array_split(xs, 5):
        nm = f'rb{gi}'; gi += 1
        for x in g:
            add(nm, tube([(x, yw, float(ex_floor(x)) + off), (x, yw, -0.06)], r, n=5, caps=False), 'rebar')
        CAGE_GROUPS.append((nm, 'wallv'))
    for zrow in np.array_split(np.arange(-0.15, FL_DP - 0.1, -0.30), 3):
        nm = f'rb{gi}'; gi += 1
        for z in zrow:
            pts = [(x, yw - 0.03, z) for x in np.linspace(EX0 + off, EX1 - off, 25) if ex_floor(x) + off < z - 0.02]
            if len(pts) >= 2:
                add(nm, tube(pts, r * 0.9, n=5, caps=False), 'rebar')
        CAGE_GROUPS.append((nm, 'wallh'))
    # end walls (x = EX0 + off, EX1 - off)
    for xe, sg in ((EX0 + off, 1), (EX1 - off, -1)):
        nm = f'rb{gi}'; gi += 1
        zf = float(ex_floor(xe))
        for y in np.arange(0.12, EY1 - off, 0.30):
            add(nm, tube([(xe, y, zf + off), (xe, y, -0.06)], r, n=5, caps=False), 'rebar')
        for z in np.arange(-0.15, zf + off, -0.30):
            add(nm, tube([(xe + sg * 0.03, 0.02, z), (xe + sg * 0.03, yw, z)], r * 0.9, n=5, caps=False), 'rebar')
        CAGE_GROUPS.append((nm, 'end'))


# ------------------------------------------------------------------------------------------- shell, steps, plaster, tiles, coping
SHELL_STRIPS = []                                 # (name, kind, x0, x1) in spray order
STEP_X = [PX0, PX0 + 0.42, PX0 + 0.84, PX0 + 1.26]
STEP_Z = [-0.30, -0.58, -0.86]


def build_shell():
    # north wall strips (x), sprayed west to east; end walls; floor strips east to west
    xs = np.linspace(EX0, EX1, 9)
    for i in range(8):
        x0, x1 = xs[i], xs[i + 1]
        nm = f'sw{i}'
        xx = np.linspace(x0, x1, 6)
        V = np.zeros((len(xx), 2, 3)); W = np.zeros((len(xx), 2, 3))
        inner_y = PY1 + PLA
        for a, x in enumerate(xx):
            zf = float(shell_floor(x))
            V[a, 0] = (x, inner_y, zf); V[a, 1] = (x, inner_y, 0.0)
        add(nm, oriented(gtri(V), (0, -1, 0)), 'conc')
        add(nm, quad((x0, inner_y, 0.0), (x1, inner_y, 0.0), (x1, EY1, 0.0), (x0, EY1, 0.0), (0, 0, 1)), 'conc')
        # the cut end at y = 0 is the floor strip's job; the wall's own section face is at x ends (hidden)
        SHELL_STRIPS.append((nm, 'north', x0, x1))
    for nm, xa, xb, n in (('se0', EX0, PX0 - PLA, (1, 0, 0)), ('se1', PX1 + PLA, EX1, (-1, 0, 0))):
        xi = xb if n[0] > 0 else xa
        zf = float(shell_floor(xi))
        add(nm, quad((xi, 0.0, zf), (xi, PY1 + PLA, zf), (xi, PY1 + PLA, 0.0), (xi, 0.0, 0.0), n), 'conc')
        add(nm, quad((xa, 0.0, 0.0), (xb, 0.0, 0.0), (xb, EY1, 0.0), (xa, EY1, 0.0), (0, 0, 1)), 'conc')
        zfo = float(ex_floor(xi))
        add(nm, quad((xa, 0.0, zfo), (xb, 0.0, zfo), (xb, 0.0, 0.0), (xa, 0.0, 0.0), (0, -1, 0)), 'conc')
        SHELL_STRIPS.append((nm, 'end', xa, xb))
    for i in range(8):
        x0, x1 = xs[i], xs[i + 1]
        x0i, x1i = max(x0, PX0 - PLA), min(x1, PX1 + PLA)
        nm = f'sf{i}'
        xx = np.linspace(x0i, x1i, 6)
        V = np.zeros((len(xx), 2, 3))
        for a, x in enumerate(xx):
            V[a, 0] = (x, 0.0, float(shell_floor(x))); V[a, 1] = (x, PY1 + PLA, float(shell_floor(x)))
        add(nm, oriented(gtri(V), (0, 0, 1)), 'conc')
        # the section face of the shell at y = 0: floor slab band (and wall band under the end walls)
        xx2 = np.linspace(x0i, x1i, 6)
        V = np.zeros((len(xx2), 2, 3))
        for a, x in enumerate(xx2):
            zt = float(shell_floor(x))
            V[a, 0] = (x, 0.0, float(ex_floor(x))); V[a, 1] = (x, 0.0, zt)
        add(nm, oriented(gtri(V), (0, -1, 0)), 'conc')
        SHELL_STRIPS.append((nm, 'floor', x0, x1))
    # the steps (west end): solid concrete, section face at y = 0, plaster on later
    for k in range(3):
        x0, x1, zt = STEP_X[0], STEP_X[k + 1], STEP_Z[k]
        nm = f'st{k}'
        zb = STEP_Z[k + 1] if k < 2 else float(shell_floor(STEP_X[3])) + 0.004
        zb = (STEP_Z[k - 1] if k > 0 else 0.0)
        top = zt
        bot = float(shell_floor(x1))
        # a step k: from the floor up to its tread, between x0 and x1 (a stack of three overlapping would seam:
        # each step owns the slice x in [STEP_X[k], STEP_X[k+1]] from floor to tread)
        xa, xb = STEP_X[k] - (PLA if k == 0 else 0.0), STEP_X[k + 1]
        add(nm, box(xa + 0.002, 0.0, bot + 0.002, xb, PY1 + PLA - 0.002, top), 'conc')


PLASTER = []                                      # (name, x0, x1)
TILES = []
COPING = []


def build_finish():
    # plaster: thin panels on the shell's inner faces (north wall + floor per x strip, the end walls)
    xs = np.linspace(PX0, PX1, 9)
    for i in range(8):
        x0, x1 = xs[i], xs[i + 1]
        nm = f'pl{i}'
        xx = np.linspace(x0, x1, 6)
        V = np.zeros((len(xx), 2, 3))
        for a, x in enumerate(xx):
            V[a, 0] = (x, PY1, float(floor_z(x))); V[a, 1] = (x, PY1, -0.20)
        add(nm, oriented(gtri(V), (0, -1, 0)), 'plaster')
        V = np.zeros((len(xx), 2, 3))
        for a, x in enumerate(xx):
            V[a, 0] = (x, 0.0, float(floor_z(x))); V[a, 1] = (x, PY1, float(floor_z(x)))
        if x1 > STEP_X[3] + 1e-6:
            add(nm, oriented(gtri(V), (0, 0, 1)), 'plaster')
        PLASTER.append((nm, x0, x1))
    for nm, x, n in (('ple0', PX0, (1, 0, 0)), ('ple1', PX1, (-1, 0, 0))):
        zf = float(floor_z(x))
        add(nm, quad((x, 0.0, zf), (x, PY1, zf), (x, PY1, -0.20), (x, 0.0, -0.20), n), 'plaster')
        PLASTER.append((nm, x, x))
    for k in range(3):                             # plaster on the step treads and risers
        nm = f'pls{k}'
        xa, xb, zt = STEP_X[k], STEP_X[k + 1], STEP_Z[k]
        add(nm, quad((xa, 0.0, zt + 0.003), (xb, 0.0, zt + 0.003), (xb, PY1, zt + 0.003), (xa, PY1, zt + 0.003), (0, 0, 1)), 'plaster')
        zb = STEP_Z[k + 1] if k < 2 else float(floor_z(xb))
        add(nm, quad((xb + 0.003, 0.0, zb), (xb + 0.003, PY1, zb), (xb + 0.003, PY1, zt), (xb + 0.003, 0.0, zt), (1, 0, 0)), 'plaster')
        PLASTER.append((nm, xa, xb))
    # the tile line: a pale-blue band at the top of the walls
    for i in range(8):
        x0, x1 = xs[i], xs[i + 1]
        nm = f'tl{i}'
        add(nm, quad((x0, PY1 - 0.004, -0.20), (x1, PY1 - 0.004, -0.20), (x1, PY1 - 0.004, -0.012), (x0, PY1 - 0.004, -0.012), (0, -1, 0)), 'tile')
        TILES.append(nm)
    for nm, x, n in (('tle0', PX0 + 0.004, (1, 0, 0)), ('tle1', PX1 - 0.004, (-1, 0, 0))):
        add(nm, quad((x, 0.0, -0.20), (x, PY1, -0.20), (x, PY1, -0.012), (x, 0.0, -0.012), n), 'tile_x')
        TILES.append(nm)
    # coping stones: north edge, then the end edges, 0.06 thick, overhanging the wall by 3 cm
    w = 0.34
    n_n = 14
    xs_c = np.linspace(PX0 - 0.03 - w, PX1 + 0.03 + w, n_n + 1)
    for i in range(n_n):
        nm = f'cp{len(COPING)}'
        add(nm, rbox(((xs_c[i] + xs_c[i + 1]) / 2, PY1 - 0.03 + w / 2, 0.035), (xs_c[i + 1] - xs_c[i] - 0.008, w, 0.06), 0.008), 'coping')
        COPING.append((nm, (xs_c[i] + xs_c[i + 1]) / 2, PY1 + w / 2))
    for xe, sg in ((PX0, -1), (PX1, 1)):
        ys_c = np.linspace(0.0, PY1 - 0.03, 6)
        for i in range(5):
            nm = f'cp{len(COPING)}'
            cx = xe + sg * (w / 2 - 0.03)
            y0 = ys_c[i] + (0.004 if i else 0.0); y1 = ys_c[i + 1] - 0.004
            add(nm, rbox((cx, (y0 + y1) / 2, 0.035), (w, y1 - y0, 0.06), 0.008), 'coping')
            COPING.append((nm, cx, (y0 + y1) / 2))


# ------------------------------------------------------------------------------------------- water
def build_water():
    e = 0.006
    add('wtop', quad((PX0 + e, 0.004, 0.0), (PX1 - e, 0.004, 0.0), (PX1 - e, PY1 - e, 0.0), (PX0 + e, PY1 - e, 0.0), (0, 0, 1)), 'water')
    # the section face (y = 0.004): from the floor (and steps) up to the full level; Blender masks it by the level
    xs = np.linspace(PX0 + e, PX1 - e, 81)
    def fz(x):
        z = floor_z(x)
        for k in range(3):
            z = np.where((x >= STEP_X[k]) & (x < STEP_X[k + 1]), STEP_Z[k], z)
        return z
    V = np.zeros((len(xs), 2, 3))
    V[:, 0] = np.stack([xs, np.full_like(xs, 0.004), fz(xs) + 0.004], 1)
    V[:, 1] = np.stack([xs, np.full_like(xs, 0.004), np.full_like(xs, WATER_TOP)], 1)
    add('wsec', oriented(gtri(V), (0, -1, 0)), 'wsec')


# ------------------------------------------------------------------------------------------- pipes and pad
PIPE_S = [(3.0, -2.0), (3.0, -2.55), (6.15, -2.55), (6.15, 0.10)]          # suction: main drain to the pump (x, z on y = 0)
PIPE_R = [(6.55, 0.10), (6.55, -0.62), (PX1 + 0.05, -0.62)]                 # return: filter down and into the deep-end wall
PIPE_RAD = 0.065


def build_pad():
    x0, x1, y0, y1 = PAD
    add('pad', box(x0, y0, 0.001, x1, y1, 0.12), 'pad')
    # the pump: a dusty-blue housing with a round strainer lid, a motor at the back
    add('pump', rbox((6.0, 0.95, 0.32), (0.62, 0.42, 0.40), 0.06), 'pump')
    add('pump', lathe([(0.0, 0.52), (0.16, 0.52), (0.16, 0.62), (0.0, 0.62)], n=18, c=(5.85, 0.95)), 'filt')
    add('pump', lathe([(0.16, 0.12), (0.16, 0.52)], n=18, c=(5.85, 0.95)), 'pump')
    add('pump', tube([(6.25, 0.95, 0.32), (6.62, 0.95, 0.32)], 0.13, n=14), 'pump')
    # the filter: a pale tall tank with a dome and a valve
    add('filter', lathe([(0.0, 0.12), (0.30, 0.12), (0.32, 0.18), (0.32, 0.92), (0.26, 1.06), (0.12, 1.13), (0.0, 1.14)], n=24, c=(6.95, 1.10)), 'filt')
    add('filter', lathe([(0.0, 1.13), (0.07, 1.13), (0.07, 1.24), (0.0, 1.24)], n=12, c=(6.95, 1.10)), 'pump')
    add('filter', box(6.92, 0.70, 0.52, 6.98, 0.80, 0.70), 'pump')
    # the short connecting pipes on the pad
    add('padp', tube([(6.15, 0.08, 0.10), (6.15, 0.08, 0.30), (6.15, 0.95, 0.30)], PIPE_RAD, n=10), 'pipe')
    add('padp', tube([(6.62, 0.95, 0.32), (6.62, 1.10, 0.32), (6.70, 1.10, 0.32)], PIPE_RAD, n=10), 'pipe')
    add('padp', tube([(6.95, 0.80, 0.60), (6.95, 0.40, 0.60), (6.55, 0.40, 0.60), (6.55, 0.08, 0.60), (6.55, 0.08, 0.10)], PIPE_RAD, n=10), 'pipe')


PIPE_SEGS = []


def build_pipes():
    # pipes along the section face: centre at y = 0.0 (half proud of the face), segment by segment
    yc = -0.005
    for path, tag in ((PIPE_S, 's'), (PIPE_R, 'r')):
        for k in range(len(path) - 1):
            (xa, za), (xb, zb) = path[k], path[k + 1]
            nm = f'pp{tag}{k}'
            add(nm, tube([(xa, yc, za), (xb, yc, zb)], PIPE_RAD, n=12), 'pipe')
            add(nm, ellipsoid((xb, yc, zb), (PIPE_RAD * 1.25,) * 3, 10), 'pipe')      # the elbow
            PIPE_SEGS.append(nm)
    add('drain', lathe([(0.0, -1.995), (0.16, -1.995), (0.16, -1.985), (0.0, -1.985)], n=20, c=(3.0, 0.22)), 'filt')
    add('jetf', tube([(PX1 + 0.004, 1.8, -0.62), (PX1 - 0.04, 1.8, -0.62)], 0.045, n=10), 'filt')


N_PULSE = 12


def build_flow():
    for k in range(N_PULSE):
        add(f'fl{k}', ellipsoid((0, 0, 0), (0.13, 0.13, 0.13), 10), 'flow')


def pipe_path():
    pts = [(x, -0.005, z) for x, z in PIPE_S] + [(6.15, 0.95, 0.30), (6.62, 0.95, 0.32), (6.95, 1.10, 0.60),
                                                (6.95, 0.40, 0.60), (6.55, 0.08, 0.60)] + [(x, -0.005, z) for x, z in PIPE_R]
    P = np.array(pts, float)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    return P, L


PPATH, PLEN = None, None


def along(s):
    """A point on the pipe path at arc length s."""
    s = float(np.clip(s, 0, PLEN[-1]))
    i = int(np.searchsorted(PLEN, s, 'right') - 1)
    i = min(i, len(PPATH) - 2)
    u = (s - PLEN[i]) / max(PLEN[i + 1] - PLEN[i], 1e-9)
    return PPATH[i] + (PPATH[i + 1] - PPATH[i]) * u


# ------------------------------------------------------------------------------------------- the garden
def build_house():
    x0, x1, y0, y1 = HOUSE
    t = 0.2
    H = HOUSE_H
    # south facade with a big opening (glass doors) between gx0 and gx1
    gx0, gx1, gz1 = -4.6, 1.4, 2.45
    add('house', box(x0, y0, 0.0, gx0, y0 + t, H), 'wall_w')
    add('house', box(gx1, y0, 0.0, x1, y0 + t, H), 'wall_w')
    add('house', box(gx0, y0, gz1, gx1, y0 + t, H), 'wall_w')
    add('house', box(x0, y1 - t, 0.0, x1, y1, H), 'wall_w')
    add('house', box(x0, y0 + t, 0.0, x0 + t, y1 - t, H), 'wall_w')
    add('house', box(x1 - t, y0 + t, 0.0, x1, y1 - t, H), 'wall_w')
    add('house', box(x0 - 0.35, y0 - 0.55, H, x1 + 0.35, y1 + 0.2, H + 0.22), 'wall_w')          # roof slab with an overhang
    add('house', box(x0 + t, y0 + t, 0.0, x1 - t, y1 - t, 0.02), 'int_floor')
    add('house', box(x0 + t, y0 + t, H - 0.02, x1 - t, y1 - t, H - 0.001), 'int_w')
    # door frames (dark, slim) and three glass panes (single surfaces)
    for gx in np.linspace(gx0, gx1, 4):
        add('house', box(gx - 0.03, y0 + 0.06, 0.02, gx + 0.03, y0 + 0.14, gz1), 'trim')
    add('house', box(gx0, y0 + 0.06, gz1 - 0.06, gx1, y0 + 0.14, gz1), 'trim')
    add('house', box(gx0, y0 + 0.06, 0.0, gx1, y0 + 0.14, 0.04), 'trim')
    xs = np.linspace(gx0, gx1, 4)
    for k in (0, 2):                                # the middle pane is slid open
        add('glass', quad((xs[k] + 0.03, y0 + 0.10, 0.04), (xs[k + 1] - 0.03, y0 + 0.10, 0.04), (xs[k + 1] - 0.03, y0 + 0.10, gz1 - 0.06),
                          (xs[k] + 0.03, y0 + 0.10, gz1 - 0.06), (0, -1, 0)), 'glass')
    # a hint of a living room: a sofa, a rug, a lamp
    add('house', rbox((-1.6, 11.6, 0.22), (2.4, 0.9, 0.42), 0.08), 'sofa')
    add('house', rbox((-1.6, 11.95, 0.55), (2.4, 0.22, 0.45), 0.08), 'sofa')
    add('house', box(-3.0, 10.0, 0.021, -0.2, 11.0, 0.03), 'towel')
    # small side window on the east facade (frame only; glass pale)
    add('house', box(x1 - 0.02, 10.4, 1.0, x1 + 0.01, 11.6, 2.2), 'glass')


def build_deck():
    x0, x1, y0, y1, zt = DECK
    add('deck', box(x0, y0, 0.002, x1, y1, zt), 'deck')
    add('deck', box(-2.1, y0 - 0.42, 0.002, -0.3, y0, zt * 0.5), 'deck')                # one step down to the lawn
    # stepping-stone path from the deck step to the coping
    for k, y in enumerate(np.linspace(y0 - 0.85, PY1 + 0.75, 3)):
        add('path', rbox((-1.2 + 0.12 * math.sin(k * 1.7), y, 0.018), (0.78, 0.46, 0.035), 0.01), 'pave')
    # loungers west of the pool (dusty-blue cushions on white frames), a side table with a towel
    for k, (lx, ly) in enumerate(((-6.4, 1.3), (-5.2, 1.3))):
        nm = f'lng{k}'
        add(nm, box(lx - 0.32, ly - 0.95, 0.24, lx + 0.32, ly + 0.95, 0.29), 'frame_w')
        for sx in (-0.28, 0.28):
            for sy in (-0.85, 0.85):
                add(nm, box(lx + sx - 0.025, ly + sy - 0.025, 0.0, lx + sx + 0.025, ly + sy + 0.025, 0.24), 'frame_w')
        add(nm, rbox((lx, ly - 0.25, 0.34), (0.6, 1.35, 0.10), 0.04), 'cush')
        # the raised back rest (towards +y)
        P, N = rbox((0, 0, 0), (0.6, 0.62, 0.10), 0.04)
        add(nm, xform((P, N), T(lx, ly + 0.66, 0.50) @ R('x', math.radians(38))), 'cush')
        add(nm, xform(box(-0.3, -0.03, -0.3, 0.3, 0.03, 0.3), T(lx, ly + 0.80, 0.45) @ R('x', math.radians(38 - 90))), 'frame_w')
    add('lng0', rbox((-5.8, 2.55, 0.25), (0.44, 0.44, 0.04), 0.01), 'frame_w')
    add('lng0', box(-5.82, 2.53, 0.0, -5.78, 2.57, 0.23), 'frame_w')
    add('lng0', rbox((-5.8, 2.55, 0.29), (0.30, 0.22, 0.05), 0.02), 'towel')


def build_excavator():
    """A compact excavator built facing -y (south) at the origin; its arm is a separate piece (pivot ARM_PIV)."""
    for sx in (-0.62, 0.62):
        add('exc', rbox((sx, 0.0, 0.24), (0.38, 2.1, 0.48), 0.14), 'exc_d')
    add('exc', rbox((0.0, 0.05, 0.66), (1.5, 1.6, 0.42), 0.08), 'exc_w')
    add('exc', rbox((0.30, 0.10, 1.25), (0.85, 0.95, 0.80), 0.08), 'exc_w')
    add('exc', box(-0.135, -0.38, 0.95, 0.735, -0.37, 1.55), 'exc_g')
    add('exc', box(-0.14, -0.36, 0.95, -0.13, 0.50, 1.55), 'exc_g')
    add('exc', rbox((0.0, 0.92, 0.85), (1.4, 0.36, 0.52), 0.1), 'exc_b')
    add('exc', box(0.25, -0.40, 1.66, 0.80, 0.60, 1.68), 'exc_b')
    # arm: boom up and out to the south, stick down, bucket
    bx = -0.35
    add('excarm', tube([(bx, -0.55, 0.85), (bx, -1.55, 1.95), (bx, -2.55, 1.85)], 0.12, n=10), 'exc_b')
    add('excarm', tube([(bx, -2.55, 1.85), (bx, -2.85, 0.65)], 0.09, n=10), 'exc_b')
    add('excarm', tube([(bx - 0.06, -1.3, 1.25), (bx - 0.06, -2.2, 1.85)], 0.04, n=8), 'steel')
    P, N = rbox((0, 0, 0), (0.55, 0.42, 0.40), 0.08)
    add('excarm', xform((P, N), T(bx, -2.95, 0.42) @ R('x', math.radians(-25))), 'exc_d')


ARM_PIV = (-0.35, -0.55, 0.85)


def add_helmet(fig):
    p = fig.p
    hx, hy, hz = p['head']
    zc = p['neck'] + 0.6 * hz
    prof = [(0.0, zc + hz * 1.02), (hx * 0.6, zc + hz * 0.95), (hx * 1.0, zc + hz * 0.55), (hx * 1.12, zc + hz * 0.12),
            (hx * 1.30, zc + hz * 0.02), (hx * 1.30, zc - hz * 0.02), (hx * 1.05, zc + hz * 0.04)]
    P, N = lathe(prof, n=24, c=(0.0, 0.010))
    add(f'{fig.inst}_head', xform((P, N), fig.bind['head']), 'helmet')


def build_tools():
    # the shotcrete hose and nozzle (rides the builder's right forearm; placed at the origin, see timeline)
    add('nozzle', tube([(0, 0, 0), (0, 0.55, 0.0)], 0.035, n=10), 'steel')
    add('nozzle', tube([(0, 0.55, 0.0), (0, 0.66, 0.0)], 0.05, n=10), 'dark')
    add('shose', tube([(0, 0, 0), (0, 1, 0)], 0.035, n=8, caps=False), 'dark')
    add('shose2', tube([(0, 0, 0), (0, 1, 0)], 0.035, n=8, caps=False), 'dark')
    add('jet', lathe([(0.0, 0.0), (0.04, 0.0), (0.12, 0.5), (0.26, 1.0), (0.0, 1.0)], n=12), 'jet')
    # the garden hose: from the tap on the house, across the lawn, over the coping and down to the water
    pts = [(3.15, 9.6, 0.55), (3.6, 9.2, 0.05), (3.4, 7.0, 0.20), (2.6, 5.0, 0.03), (1.9, 4.1, 0.05), (1.6, PY1 + 0.05, 0.09),
           (1.5, PY1 - 0.25, -0.05), (1.45, PY1 - 0.45, -0.45)]
    add('ghose', tube(pts, 0.022, n=8), 'hose')
    add('gstream', tube([(1.45, PY1 - 0.47, -0.48), (1.45, PY1 - 0.47, -1.48)], 0.03, n=8), 'drop')
    add('tap', box(3.1, 9.40, 0.45, 3.2, 9.46, 0.62), 'steel')


SPLASH_SPEC = []                                  # (t, x, y, z, size)
DUST_SPEC = []
N_DROPS = 14
N_SPRAY = 28
N_BUB = 12


def build_fx():
    for k in range(len(SPLASH_SPEC)):
        if BLENDER_RUN:
            card(f'spl{k}', 'splash')
        else:
            add(f'spl{k}', ellipsoid((0, 0, 0), (0.5, 0.5, 0.3), 8), 'splash')
        for j in range(N_DROPS):
            add(f'spd{k}_{j}', ellipsoid((0, 0, 0), (0.04, 0.04, 0.055), 6), 'drop')
    for k in range(len(DUST_SPEC)):
        if BLENDER_RUN:
            card(f'dst{k}', 'dust')
        else:
            add(f'dst{k}', ellipsoid((0, 0, 0), (0.5, 0.5, 0.3), 8), 'dust')
    for k in range(N_SPRAY):
        if BLENDER_RUN:
            card(f'spr{k}', 'spray')
        else:
            add(f'spr{k}', ellipsoid((0, 0, 0), (0.5, 0.5, 0.5), 6), 'spray')
    for k in range(N_BUB):
        add(f'bub{k}', ellipsoid((0, 0, 0), (0.035, 0.035, 0.035), 8), 'bubble')
    # the kid's swim ring (a coral colour pop at the surface)
    prof = [(0.30 + 0.085 * math.cos(a), 0.085 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 14)]
    add('ring', lathe(prof, n=28), 'ring')
    # the cannonball's splash crown: a thin flared ring of water, plus a centre column
    rngc = np.random.default_rng(21)
    for k in range(18):
        a_ = 2 * math.pi * k / 18 + rngc.uniform(-0.1, 0.1)
        h = rngc.uniform(0.55, 1.0); lean = math.radians(rngc.uniform(18, 34))
        M = T(0.5 * math.cos(a_), 0.5 * math.sin(a_), 0.0) @ R('z', a_) @ R('y', lean)
        add('crown', xform(ellipsoid((0, 0, h / 2), (0.045, 0.045, h / 2), 8), M), 'foam')
        add('crown', xform(ellipsoid((0, 0, h + 0.07), (0.05, 0.05, 0.06), 6), M), 'foam')
    add('crown', ellipsoid((0, 0, 0.6), (0.13, 0.13, 0.62), 10), 'foam')
    add('crown', lathe([(0.0, 0.0), (0.62, 0.0), (0.55, 0.10), (0.0, 0.16)], n=24), 'foam')


BUILDER = dict(skin=(206, 160, 128), top=(206, 224, 72), bottom=(64, 78, 104), shoes=(70, 64, 58), sole=(60, 58, 56),
               hair=(70, 54, 42), hair_style='short', sleeves='long')
KID = dict(skin=(232, 196, 170), top=(236, 132, 106), bottom=(*DUSTY,), shoes=(232, 196, 170), sole=(222, 186, 160),
           hair=(96, 66, 44), hair_style='short', sleeves='short')
BD = KD = None


def build():
    global BD, KD, PPATH, PLEN
    materials()
    build_block()
    build_plug()
    build_cage()
    build_shell()
    build_finish()
    build_water()
    build_pad()
    build_pipes()
    build_flow()
    PPATH, PLEN = pipe_path()
    build_house()
    build_deck()
    build_excavator()
    build_tools()
    fx_specs()
    build_fx()
    if not BLENDER_RUN:
        for bb in (box(-400, 600, -40, 400, 602, 300), box(-400, -602, -40, 400, -600, 300), box(-402, -600, -40, -400, 600, 300),
                   box(400, -600, -40, 402, 600, 300), box(-400, -600, 298, 400, 600, 300)):
            add('skybox', bb, 'sky')
    add('_t', (np.array([[[0, 0, -60.0], [0.001, 0, -60.0], [0, 0.001, -60.0]]]), np.array([[[0, 0, 1.0]] * 3])), 'base')
    BD = fg.Person('bd', 'man', look=BUILDER).build('stand', at=(2.0, 5.0, 200.0))
    add_helmet(BD)
    KD = fg.Person('kid', 'boy', look=KID).build('stand', at=(-1.0, 9.0, 180.0), floor=DECK[4])
    if ph is not None and KIT:
        kit_looks()
        ph.model('tree0', 'island_tree_02', at=(-7.0, 11.0, 0.0), height=4.8, yaw=30, proxy_mat='leaf')
        ph.model('tree1', 'tree_small_02', at=(6.4, 9.8, 0.0), height=3.6, yaw=200, proxy_mat='leaf')
        ph.model('shrub0', 'shrub_02', at=(4.6, 8.0, 0.0), height=0.9, yaw=60, proxy_mat='leaf')
        ph.model('shrub1', 'shrub_02', at=(-7.3, 6.4, 0.0), height=0.8, yaw=140, proxy_mat='leaf')
        ph.model('plant0', 'potted_plant_04', at=(2.8, 8.9, DECK[4]), height=0.9, yaw=20, proxy_mat='leaf')
        ph.model('table0', 'outdoor_table_chair_set_01', at=(-4.6, 8.0, DECK[4]), size=1.9, yaw=10, proxy_mat='frame_w')
        ph.credits(HERE)
    else:
        add('tree0', lathe([(0.0, 1.2), (1.6, 2.2), (0.0, 4.8)], n=10, c=(-7.0, 11.0)), 'leaf')
        add('tree1', lathe([(0.0, 1.0), (1.1, 1.8), (0.0, 3.6)], n=10, c=(6.4, 9.8)), 'leaf')


# ------------------------------------------------------------------------------------------- beat sheet (seconds)
VO = [(0.08, 3.02), (3.24, 7.51), (7.73, 11.89), (12.11, 17.96), (18.18, 23.00), (23.22, 26.95), (27.17, 31.57),
      (31.79, 33.30), (34.30, 37.09)]
SOD = (-0.30, 2.55)                               # the sod wave: first and last launch
DIG0, DIG_DT, N_SCOOP = 3.32, 0.40, 10            # the excavator's scoops
EXC_OUT = 7.62
CAGE_T0, CAGE_T1 = 7.80, 11.70
SPRAY = (12.20, 17.35)                            # nozzle on / off
STEPS_T = (16.95, 17.25, 17.55)
PAD_T = (18.40, 18.72, 19.02)                     # pad, pump, filter land
PIPE_T0, PIPE_DT = 19.30, 0.20
PULSE = (20.65, 22.85)
COPE_T0, COPE_DT = 23.32, 0.064
TILE_T0, TILE_DT = 25.10, 0.085
PLAST_T0, PLAST_DT = 25.85, 0.085
HOSE_T = 27.35
FILL = (27.75, 31.50)
KID_T = dict(out=31.60, edge=33.45, splash=34.30, deep=34.85, rise=34.95, surf=35.75)
FINAL_T = 36.20


def fx_specs():
    SPLASH_SPEC.clear(); DUST_SPEC.clear()
    SPLASH_SPEC.append((HOSE_T + 0.42, 1.45, PY1 - 0.47, 1.0))                  # 0: the hose stream hits the floor
    SPLASH_SPEC.append((KID_T['splash'], 0.4, 2.0, 3.0))                        # 1: the cannonball
    SPLASH_SPEC.append((KID_T['surf'] + 0.05, 0.8, 2.0, 0.9))                   # 2: the kid surfaces
    for s in range(N_SCOOP):
        i = scoop_cols(s)[0]
        DUST_SPEC.append((DIG0 + s * DIG_DT + 0.02, 0.5 * (COLS_X[i] + COLS_X[i + 1]), 1.8, 1.3))


def scoop_cols(s):
    """The two columns scoop s digs (pairs of columns, west to east)."""
    p = min(3, s * 4 // N_SCOOP)
    return (2 * p, 2 * p + 1)


# ------------------------------------------------------------------------------------------- camera
def P_(x, y, z, yaw, pitch, vf=60.0):
    return dict(pos=(x, y, z), yaw=yaw, pitch=pitch, vf=vf)


def look(x, y, z, tx, ty, tz, vf=60.0):
    dx, dy, dz = tx - x, ty - y, tz - z
    return P_(x, y, z, math.degrees(math.atan2(dx, dy)), math.degrees(math.atan2(dz, math.hypot(dx, dy))), vf)


# (t0, t1, (start, end), hard cut into this station)
ST = [
    (0.00, 1.25, (look(-6.4, -3.0, 2.3, -0.4, 2.0, -0.4, 60), look(-5.7, -2.3, 2.1, -0.2, 2.0, -0.5, 58)), False),       # 0 hook
    (1.55, 3.16, (look(5.5, -8.6, 6.2, -0.2, 3.0, -0.6, 50), look(6.6, -9.8, 7.4, 0.0, 3.4, -0.6, 48)), False),          # 1 wide
    (3.24, 5.05, (look(-9.0, -3.6, 4.0, -1.2, 3.2, -0.9, 50), look(-8.2, -4.8, 3.6, -0.4, 3.0, -1.0, 50)), True),        # 2 dig 3/4
    (5.05, 7.62, (look(-3.4, -8.8, 0.8, -1.2, 1.6, -1.2, 44), look(2.6, -8.8, 0.6, 1.6, 1.6, -1.4, 44)), True),          # 3 section slide
    (7.73, 9.85, (look(-5.0, -3.6, 7.2, -0.6, 2.0, -1.6, 54), look(1.6, -5.6, 5.4, 0.6, 2.2, -1.5, 54)), True),          # 4 cage orbit, high
    (9.85, 11.98, (look(1.6, -5.6, 5.4, 0.6, 2.2, -1.5, 54), look(6.0, -2.2, 1.4, 1.6, 3.0, -1.3, 56)), False),         # 5 cage orbit, down low
    (12.11, 14.30, (look(0.9, -0.9, 1.45, -2.6, 3.2, -1.1, 52), look(1.2, -0.4, 1.25, -1.8, 3.2, -1.1, 52)), True),     # 6 spray, side-rear
    (14.30, 16.25, (look(7.8, -6.0, 5.0, 0.0, 2.6, -1.1, 50), look(5.8, -7.0, 3.8, -0.4, 2.6, -1.2, 50)), True),        # 7 spray wide
    (16.25, 18.06, (look(-7.0, -4.6, 2.6, -2.8, 1.6, -0.9, 52), look(-4.4, -5.4, 2.2, -1.6, 1.6, -1.1, 52)), True),    # 8 section: steps
    (18.18, 19.25, (look(8.6, -1.6, 0.4, 6.4, 1.1, 0.4, 54), look(8.0, -2.4, 1.1, 6.4, 1.1, 0.3, 54)), True),           # 9 the pad lands
    (19.25, 20.58, (look(3.2, -5.6, 1.0, 5.2, 0.8, -0.9, 56), look(4.0, -5.2, 0.8, 5.4, 0.8, -1.0, 56)), True),        # 10 pipes pop in
    (20.58, 23.06, (look(4.0, -5.2, 0.8, 5.2, 0.8, -1.0, 56), look(5.4, -4.0, 0.4, 5.6, 0.8, -0.8, 54)), True),        # 11 the pulse
    (23.22, 24.20, (look(-6.4, -3.4, 5.6, -0.4, 2.4, -0.4, 52), look(-4.4, -5.0, 6.4, 0.0, 2.2, -0.5, 52)), True),      # 12 coping, high
    (24.20, 25.04, (look(5.6, -2.6, 2.8, 1.0, 2.6, -0.6, 54), look(4.2, -3.4, 2.4, 0.0, 2.6, -0.7, 54)), True),         # 13 coping, east
    (25.04, 26.00, (look(-2.4, 0.7, 0.95, 0.0, 3.6, -0.35, 54), look(-0.8, 0.7, 0.85, 1.6, 3.6, -0.35, 54)), True),     # 14 tiles
    (26.00, 27.06, (look(3.4, -1.6, 1.4, 0.4, 3.0, -0.8, 56), look(1.6, -2.2, 1.9, -0.6, 3.0, -0.8, 56)), True),       # 15 plaster wipe
    (27.17, 28.50, (look(-0.6, 0.6, 1.5, 1.5, 3.4, -0.7, 58), look(0.0, 1.1, 1.2, 1.5, 3.4, -0.9, 58)), True),          # 16 the hose
    (28.50, 30.10, (look(2.0, -3.6, -0.6, 1.8, 1.6, -1.4, 54), look(-0.8, -2.6, -0.1, -0.4, 1.6, -1.0, 54)), True),      # 17 water rising (section)
    (30.10, 31.66, (look(5.6, -7.6, 3.6, 0.0, 1.8, -0.9, 48), look(2.4, -9.4, 2.4, 0.0, 1.8, -0.9, 48)), True),         # 18 the fill, wide
    (31.79, 33.36, (look(2.6, 4.6, 1.3, -1.0, 8.0, 0.6, 58), look(2.2, 3.2, 1.2, -0.8, 5.0, 0.6, 58)), True),           # 19 the kid runs
    (33.36, 34.30, (look(3.8, 2.2, 0.55, -0.2, 3.0, 0.6, 68), look(3.5, 1.9, 0.50, 0.0, 2.6, 0.3, 68)), True),          # 20 the jump
    (34.30, 34.95, (look(3.0, -1.2, 0.55, 0.4, 2.0, 0.2, 56), look(2.7, -0.9, 0.50, 0.4, 2.0, 0.2, 56)), True),         # 21 the splash crown
    (34.95, 36.30, (look(1.4, -4.2, -0.5, 0.4, 1.6, -0.7, 52), look(-0.6, -3.0, -0.9, 0.8, 1.6, -0.9, 52)), True),     # 22 aquarium: kid swims up
    (36.36, 37.86, (look(3.4, -2.4, 1.7, 0.8, 2.0, -0.2, 54), look(2.2, -1.2, 1.1, 0.8, 2.0, -0.3, 52)), True),          # 23 the kid surfaces
    (37.96, DUR, (look(4.2, -5.6, 2.8, -0.2, 3.0, -0.6, 54), look(8.8, -9.4, 6.6, -0.6, 3.8, -0.4, 46)), True),          # 24 final drift
]
PAN = 9.0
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
            p = np.array(c['pos']) + 0.03 * k * np.array([math.sin(2 * math.pi * 17 * tau), 0.4 * math.cos(2 * math.pi * 13 * tau),
                                                            math.sin(2 * math.pi * 23 * tau + 0.6)])
            c = dict(c); c['pos'] = tuple(p); c['pitch'] = c['pitch'] + 0.7 * k * math.sin(2 * math.pi * 19 * tau)
    return c


def pan_of(i):
    if i in (0, 19, 20, len(ST) - 1):
        return 0.0
    return PAN * (1 if i % 2 else -1)


def camera(t):
    if REST:
        st = ST[min(len(ST) - 1, int(t))][2]
        c = dict(st[1] if REST_END else st[0])
        c['vfov'] = c.pop('vf')
        return c
    for i, (t0, t1, (a, b), _) in enumerate(ST):
        if t < t1 or i == len(ST) - 1:
            u = c01((t - t0) / (t1 - t0))
            if i == len(ST) - 1:
                s = 0.6 * u + 0.4 * math.sin(math.pi * u / 2)
            else:
                s = 0.55 * u + 0.45 * (1 - (1 - u) ** 3)
            c = _pose(a, b, s)
            c['yaw'] += pan_of(i) * (s - 0.5)
            if i in (19, 20):                             # track the running and jumping kid
                c = kid_track(c, t)
            if i == 6:                                    # ride along with the builder as he sprays
                bx, by = BD_SPOT_CACHE(t)
                p = np.array(c['pos']); p[0] = bx + 2.0 + 0.3 * (s - 0.5); p[1] -= 1.3; p[2] += 0.35
                c = dict(c); c['pos'] = tuple(p)
                d = np.array([bx + 0.45, 3.0, -1.0]) - p
                c['yaw'] = math.degrees(math.atan2(d[0], d[1])); c['pitch'] = math.degrees(math.atan2(d[2], math.hypot(d[0], d[1])))
            return shake(c, t)
        n0, _, (na, nb), cut = ST[i + 1]
        if t < n0:
            if cut:                                       # keep gliding until the cut
                return shake(_pose(a, b, 1.0 + (t - t1) / (t1 - t0) * 0.6), t)
            u = smooth((t - t1) / (n0 - t1))
            A, Bc = _pose(a, b, 1.0), _pose(na, nb, 0.0)
            A['yaw'] += pan_of(i) * 0.5
            Bc['yaw'] -= pan_of(i + 1) * 0.5
            c = lerp_cam(A, Bc, u, lift=2.0)
            c['vfov'] = A['vfov'] + (Bc['vfov'] - A['vfov']) * u
            return c
    return _pose(*ST[-1][2], 1.0)


def kid_track(c, t):
    x, y, z = kid_pos(t)
    p = np.array(c['pos'])
    d = np.array([x, y, z + 0.6]) - p
    c = dict(c)
    c['yaw'] = math.degrees(math.atan2(d[0], d[1]))
    c['pitch'] = math.degrees(math.atan2(d[2], math.hypot(d[0], d[1])))
    return c


# ------------------------------------------------------------------------------------------- lights (fixed slots)
LSKY = (2.4, 2.6, 3.0)
LSUN = (26000.0, 25000.0, 23000.0)
LFILL = (1.9, 1.9, 1.9)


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
    Ls = []
    Ls.append(rect_light((-600.0, -600.0, 290.0), (0.0, 1200.0, 0.0), (1200.0, 0.0, 0.0), kk(LSKY, pv), always=1))     # 0 sky
    sc = np.array([0.0, 2.0, 0.0]) - SUN_DIR * 60.0
    Ls.append(spot_rect(tuple(sc), tuple(SUN_DIR), 1.2, kk(LSUN, pv), 0.0))                                   # 1 sun
    Ls.append(facing((0.0, 1.8, 1.6), (0, -0.15, -1), 8.0, 3.6, kk(LFILL, 1.1)))                            # 2 pit fill
    Ls.append(facing((0.0, -6.0, -1.0), (0, 1, 0.05), 16.0, 4.0, kk(LFILL, 0.55)))                          # 3 section fill
    Ls.append(facing((-1.6, 10.6, 2.9), (0, 0, -1), 3.0, 1.6, kk(LFILL, 1.2)))                              # 4 living room
    return Ls


BLENDER = dict(
    exposure=-0.30,
    persistent=False,
    look='AgX - Medium High Contrast',
    separate=[],
    glass=[],
    translucent={},
    fill_lights=[2, 3, 4],
    bake_px={},
    shutter=0.35,
    geo_bevel=0.004,
    geo_bevel_skip=('lawn', 'sec', 'hole', 'base', 'pb', 'rb', 'sw', 'se', 'sf', 'st', 'pl', 'tl', 'wtop', 'wsec', 'pp', 'drain',
                    'jetf', 'fl', 'house', 'jet', 'chalk', 'crown', 'ring', 'glass', 'deck', 'path', 'exc', 'nozzle', 'shose', 'ghose', 'gstream', 'tap', 'spl',
                    'spd', 'dst', 'spr', 'bub', 'bd', 'kid', 'tree', 'shrub', 'plant', 'table', 'skybox', '_t', 'padp'),
    transparent_bounces=8,
)


# ------------------------------------------------------------------------------------------- motion helpers
def land_z(t, t1, dur, h, bounce=0.04):
    if t < t1:
        u = c01((t - (t1 - dur)) / dur)
        return h * (1 - u * u)
    tau = t - t1
    return bounce * h * math.exp(-tau / 0.06) * abs(math.sin(math.pi * tau / 0.11))


def settle_s(t, t1, amp=0.03):
    tau = t - t1
    if tau < 0:
        return 1.0
    return 1 + amp * math.exp(-tau / 0.07) * math.sin(2 * math.pi * tau / 0.15)


def billboard(t, c, g, squash=0.75):
    cp = np.array(camera(t)['pos'])
    d = cp - c; d /= np.linalg.norm(d) + 1e-9
    yaw = math.atan2(d[0], -d[1])
    pitch = math.atan2(d[2], math.hypot(d[0], d[1]))
    return T(*c) @ R('z', yaw) @ R('x', pitch) @ S(g, g, g * squash)


def line_M(p, q, r=1.0):
    """The unit piece (0,0,0)-(0,1,0) stretched from p to q."""
    p, q = np.array(p, float), np.array(q, float)
    d = q - p
    L = float(np.linalg.norm(d)) + 1e-9
    yv = d / L
    xv = np.cross(yv, [0, 0, 1.0])
    if np.linalg.norm(xv) < 1e-6:
        xv = np.array([1.0, 0, 0])
    xv /= np.linalg.norm(xv)
    zv = np.cross(xv, yv)
    M = np.eye(4); M[:3, 0] = xv * r; M[:3, 1] = yv * L; M[:3, 2] = zv * r; M[:3, 3] = p
    return M


def level(t):
    """The water level."""
    if REST:
        return WATER_TOP if not REST_WORK else -9.0
    if t < FILL[0]:
        return -9.0
    u = c01((t - FILL[0]) / (FILL[1] - FILL[0]))
    lv = FL_DP + (WATER_TOP - FL_DP) * (1 - (1 - u) ** 1.6)
    if t > KID_T['splash']:                           # the splash wave
        tau = t - KID_T['splash']
        lv += 0.05 * math.exp(-tau / 0.4) * math.sin(2 * math.pi * tau / 0.5)
    return lv


# ------------------------------------------------------------------------------------------- the dig plan
def block_schedule():
    """Each block's launch time and flight: sod in the hook wave, the rest scoop by scoop."""
    sched = {}
    rng = np.random.default_rng(3)
    sods = [b for b in BLOCKS if b['k'] == 0]
    # the hook wave starts at the near corner (west, front) close to the lens and runs east and north
    sods.sort(key=lambda b: -(0.5 * (b['y0'] + b['y1'])) * 1.2 + (0.5 * (b['x0'] + b['x1']) - EX0) * 0.22)
    n = len(sods)
    for q, b in enumerate(sods):
        u = q / max(n - 1, 1)
        t0 = SOD[0] + (SOD[1] - SOD[0]) * (u ** 0.85)
        sched[b['name']] = dict(t0=t0, kind='sod', spin=rng.uniform(-1, 1, 3), v=rng.uniform(0.9, 1.2))
    rest = [b for b in BLOCKS if b['k'] > 0]
    for s in range(N_SCOOP):
        cols = scoop_cols(s)
        same = [s2 for s2 in range(N_SCOOP) if scoop_cols(s2) == cols]
        rank = same.index(s)
        mine = sorted([b for b in rest if b['i'] in cols], key=lambda b: b['k'])
        ks = sorted(set(b['k'] for b in mine))
        nk = len(ks)
        lay = ks[rank * nk // len(same):(rank + 1) * nk // len(same)] if rank < len(same) - 1 else ks[rank * nk // len(same):]
        ts = DIG0 + s * DIG_DT
        for b in mine:
            if b['k'] in lay and b['name'] not in sched:
                sched[b['name']] = dict(t0=ts + 0.02 * b['j'], kind='dig', spin=rng.uniform(-1, 1, 3), v=rng.uniform(0.9, 1.2))
    for b in rest:                                    # anything left goes with the last scoop
        if b['name'] not in sched:
            sched[b['name']] = dict(t0=DIG0 + (N_SCOOP - 1) * DIG_DT, kind='dig', spin=rng.uniform(-1, 1, 3), v=1.0)
    return sched


def exc_x(t):
    """The excavator's x along the north lawn (it moves east as it digs)."""
    xs = [0.5 * (COLS_X[scoop_cols(s)[0]] + COLS_X[scoop_cols(s)[1] + 1]) for s in range(N_SCOOP)]
    if t < DIG0 - 0.3:
        return xs[0] - 0.2
    for s in range(N_SCOOP - 1):
        a, b = DIG0 + s * DIG_DT, DIG0 + (s + 1) * DIG_DT
        if t < b:
            return xs[s] + (xs[s + 1] - xs[s]) * smooth(c01((t - a - 0.2) / 0.2))
    return xs[-1]


EXC_Y = EY1 + 1.9


# ------------------------------------------------------------------------------------------- timeline
def timeline():
    tl = Timeline(rk, FPS)
    tl.custom('_t', lambda t: (T(t, 0, 0), False))
    ev = tl.ev

    def evd(t, name, strength, kind, **kw):
        ev(t, name, strength, kind)
        tl.events[-1].update(kw)

    if REST:
        rest_poses(tl)
        return tl

    # ================= the dirt blocks
    sched = block_schedule()
    for b in BLOCKS:
        sp = sched[b['name']]
        c = np.array([0.5 * (b['x0'] + b['x1']), 0.5 * (b['y0'] + b['y1']), 0.5 * (b['z0'] + b['z1'])])

        def blk(t, sp=sp, c=c):
            a = t - sp['t0']
            if a < 0:
                return I4, True
            if sp['kind'] == 'sod':
                dur = 0.95
                if a > dur:
                    return I4, False
                cam = np.array(camera(min(1.2, max(0.0, sp['t0'] + 0.3)))['pos'])
                out = np.array([c[0] - 0.0, c[1] - 1.8, 0.0]); out /= np.linalg.norm(out) + 1e-9
                tc = cam - c; tc[2] = 0.0; tc /= np.linalg.norm(tc) + 1e-9
                w = 0.0          # the first ones burst toward the lens
                hd = (out * (1 - w) + tc * w); hd /= np.linalg.norm(hd) + 1e-9
                u = a / dur
                reach = 1.5 * sp['v']
                p = c + hd * reach * u + np.array([0, 0, (1.9 * sp['v']) * 4 * u * (1 - u) * 0.85 + 0.5 * u])
                rot = R('x', sp['spin'][0] * 2.6 * u) @ R('y', sp['spin'][1] * 2.6 * u)
                s = 1.0 - smooth(c01((u - 0.75) / 0.25))
            else:
                dur = 0.70
                if a > dur:
                    return I4, False
                ex = np.array([exc_x(sp['t0']) - 0.35, EXC_Y + 1.5, 3.2])
                u = a / dur
                p = c + (ex - c) * eoc(u) + np.array([0, 0, 1.0 * math.sin(math.pi * u)])
                rot = R('x', sp['spin'][0] * 1.6 * u) @ R('z', sp['spin'][2] * 1.6 * u)
                s = 1.0 - smooth(c01((u - 0.55) / 0.45))
            if s < 0.02:
                return I4, False
            return T(*p) @ rot @ S(s, s, s) @ T(*(-c)), True
        tl.custom(b['name'], blk)
    pops = sorted(sp['t0'] for sp in sched.values() if sp['kind'] == 'sod')
    for q, t0 in enumerate(pops):
        if t0 >= 0.0:
            evd(t0 + 0.03, f'sod{q}', 0.45 + 0.2 * (q % 2), 'pop', f0=260 + 22 * (q % 7))
    ev(0.05, 'hook_hit', 1.0, 'hit')
    ev(2.62, 'hole_open', 0.7, 'deep')
    ev(1.55, 'swoop', 0.4, 'swish')
    SHAKES.extend([(0.05, 1.2)])

    tl.custom('chalk', lambda t: (I4, t < 7.62))

    # ================= the excavator
    def excm(t):
        if t > EXC_OUT:
            return I4, False
        return T(exc_x(t), EXC_Y, 0.0) @ R('z', math.radians(0.0)), True
    tl.custom('exc', excm)

    def excarm(t):
        M, v = excm(t)
        if not v:
            return M, v
        a = 0.0
        for s in range(N_SCOOP):
            ts = DIG0 + s * DIG_DT
            u = c01((t - (ts - 0.22)) / 0.40)
            a += math.sin(math.pi * u) * 32.0
        a += 4.0 * math.sin(2 * math.pi * 0.6 * t) * (t < DIG0 - 0.2)
        return M @ about(ARM_PIV, R('x', math.radians(a))), True
    tl.custom('excarm', excarm)
    for s in range(N_SCOOP):
        ts = DIG0 + s * DIG_DT
        ev(ts, f'scoop{s}', 0.65, 'thud')
        if s % 2 == 0:
            evd(ts - 0.12, f'scr{s}', 0.4, 'scrape', len=0.3)
    evd(DIG0 - 0.1, 'engine', 0.4, 'rumble', len=1.2)

    # ================= the cage
    ng = len(CAGE_GROUPS)
    cage_t = {}
    for g, (nm, kind) in enumerate(CAGE_GROUPS):
        t1 = CAGE_T0 + (CAGE_T1 - CAGE_T0) * g / (ng - 1)
        cage_t[nm] = t1

        def cg(t, t1=t1, kind=kind):
            if t < t1 - 0.16:
                return I4, False
            dz = land_z(t, t1, 0.16, 0.6 if kind == 'floor' else 0.0, 0.05)
            dy = 0.0
            if kind != 'floor':
                dy = -0.5 * (1 - eoc(c01((t - (t1 - 0.16)) / 0.16))) if t < t1 else 0.0
            return T(0, dy, dz), True
        tl.custom(nm, cg)
        ev(t1, f'cage{g}', 0.6, 'tink')
        ev(t1 + 0.05, f'cage{g}b', 0.35, 'tink')
    ev(CAGE_T1 + 0.12, 'cage_done', 0.5, 'chime2')

    # ================= the shell (sprayed strip by strip)
    nst = len(SHELL_STRIPS)
    shell_t = {}
    for q, (nm, kind, x0, x1) in enumerate(SHELL_STRIPS):
        t1 = SPRAY[0] + 0.25 + (SPRAY[1] - SPRAY[0] - 0.7) * q / (nst - 1)
        shell_t[nm] = t1
        if kind == 'north':
            piv, ax = (0, EY1, 0), 1
        elif kind == 'end':
            piv, ax = ((EX0 if x0 < 0 else EX1), 0, 0), 0
        else:
            piv, ax = (0, 0, BZ + 0.5), 2

        dts = (SPRAY[1] - SPRAY[0] - 0.7) / (nst - 1) * 1.05
        if kind == 'end':
            wp, wa = (0, 0, 0), 1                     # wipe along y from the section
        else:
            wp, wa = (x0, 0, 0), 0                    # wipe along x, west to east

        def sh(t, t1=t1, wp=wp, wa=wa, dts=dts):
            if t < t1 - dts:
                return I4, False
            u = c01((t - (t1 - dts)) / dts)
            sc = [1.0, 1.0, 1.0]
            sc[wa] = max(0.02, u)
            return about(wp, S(*sc)), True
        tl.custom(nm, sh)
        if q % 2 == 0:
            ev(t1, f'shell{q}', 0.3, 'thud')
    for k, ts in enumerate(STEPS_T):
        tl.custom(f'st{k}', lambda t, ts=ts: (T(0, 0, land_z(t, ts, 0.2, 1.2, 0.03)), t >= ts - 0.2))
        ev(ts, f'step{k}', 0.6, 'clunk')
    evd(SPRAY[0], 'hiss', 0.7, 'bs_hiss', dur=SPRAY[1] - SPRAY[0])
    evd(SPRAY[0] - 0.02, 'riser_sp', 0.5, 'riser', len=1.1)
    evd(SPRAY[1] + 0.15, 'shell_done', 0.6, 'ding', note=79)

    # the nozzle and its stream
    def spray_target(t):
        """Where the stream hits: the strip being sprayed."""
        q = (t - SPRAY[0] - 0.25 + 0.14) / max((SPRAY[1] - SPRAY[0] - 0.7) / (nst - 1), 1e-6)
        q = float(np.clip(q, 0, nst - 1))
        i = int(q); f = q - i
        nm, kind, x0, x1 = SHELL_STRIPS[i]
        x = x0 + (x1 - x0) * f
        wob = 0.35 * math.sin(2 * math.pi * 1.3 * t)
        if kind == 'north':
            return np.array([x, PY1 + 0.05, -1.0 + wob + 0.2 * (floor_z(x) + 1.5)])
        if kind == 'end':
            return np.array([x0 + 0.05 if x0 > 0 else x1 - 0.05, 1.8 + 1.0 * math.sin(2 * math.pi * 0.8 * t), -0.9 + wob])
        return np.array([x, 1.6 + 1.2 * math.sin(2 * math.pi * 0.9 * t), float(shell_floor(x)) + 0.02])

    def bd_spot(t):
        tg = spray_target(t)
        x = float(np.clip(tg[0] - 0.3, PX0 + 1.5, PX1 - 0.6))
        return x, 1.15

    nozzle_tip = {}

    def nozzle_M(t):
        if not (SPRAY[0] - 0.6 <= t < SPRAY[1] + 0.4):
            return None
        x, y = BD_SPOT_CACHE(t)
        hand = np.array([x + 0.18, y + 0.42, float(ex_floor(x)) + SHELL - 0.08 + 0.98])
        tg = spray_target(t)
        d = tg - hand; d /= np.linalg.norm(d)
        nozzle_tip[round(t, 4)] = hand + d * 0.66
        return line_M(hand, hand + d, 1.0)

    def noz(t):
        M = nozzle_M(t)
        if M is None:
            return I4, False
        return M, True
    tl.custom('nozzle', noz)

    def hose_knee(t):
        x, y = BD_SPOT_CACHE(t)
        return np.array([x + 0.55, y - 0.45, float(ex_floor(x)) + SHELL + 0.02])

    def shose(t):
        M = nozzle_M(t)
        if M is None:
            return I4, False
        return line_M(hose_knee(t), M[:3, 3], 1.0), True

    def shose2(t):
        M = nozzle_M(t)
        if M is None:
            return I4, False
        return line_M(np.array([PX1 - 0.15, 0.5, float(ex_floor(PX1)) + SHELL + 0.02]), hose_knee(t), 1.0), True
    tl.custom('shose', shose)
    tl.custom('shose2', shose2)

    def jet(t):
        if not (SPRAY[0] <= t < SPRAY[1]):
            return I4, False
        M = nozzle_M(t)
        if M is None:
            return I4, False
        d = M[:3, 1] / np.linalg.norm(M[:3, 1])
        tip = M[:3, 3] + d * 0.66
        tg = spray_target(t)
        u = c01((t - SPRAY[0]) / 0.15)
        q = tip + (tg - tip) * u
        w = 1.0 + 0.12 * math.sin(2 * math.pi * 13 * t)
        # lathe axis is z: build a frame with z along the jet
        zv = q - tip; L = float(np.linalg.norm(zv)) + 1e-9; zv /= L
        xv = np.cross(zv, [0, 0, 1.0]);
        if np.linalg.norm(xv) < 1e-6:
            xv = np.array([1.0, 0, 0])
        xv /= np.linalg.norm(xv); yv = np.cross(zv, xv)
        Mj = np.eye(4); Mj[:3, 0] = xv * w; Mj[:3, 1] = yv * w; Mj[:3, 2] = zv * L; Mj[:3, 3] = tip
        return Mj, True
    tl.custom('jet', jet)
    rng = np.random.default_rng(11)
    sp_ph = rng.uniform(0, 1, N_SPRAY)
    sp_j = rng.uniform(-1, 1, (N_SPRAY, 3))
    for k in range(N_SPRAY):
        def spr(t, k=k):
            if not (SPRAY[0] <= t < SPRAY[1]):
                return I4, False
            M = nozzle_M(t)
            if M is None:
                return I4, False
            tip = M[:3, 3] + M[:3, 1] / np.linalg.norm(M[:3, 1]) * 0.66
            tg = spray_target(t)
            u = (t * 2.2 + sp_ph[k]) % 1.0
            if k % 4 == 0:                        # spatter round the hit point
                c = tg + sp_j[k] * 0.35 * u + np.array([0, -0.15 * u, 0])
                g = 0.25 + 0.5 * u
            else:
                c = tip + (tg - tip) * u + sp_j[k] * 0.10 * u
                g = 0.18 + 0.70 * u
            if BLENDER_RUN:
                return billboard(t, c, g, 1.0), True
            return T(*c) @ S(g * 0.4, g * 0.4, g * 0.4), True
        tl.custom(f'spr{k}', spr)

    # ================= pad, pipes, flow
    tl.custom('pad', lambda t: (T(0, 0, land_z(t, PAD_T[0], 0.22, 1.6, 0.03)), t >= PAD_T[0] - 0.22))
    tl.custom('pump', lambda t: (T(0, 0, land_z(t, PAD_T[1], 0.22, 1.8, 0.04)), t >= PAD_T[1] - 0.22))
    tl.custom('filter', lambda t: (T(0, 0, land_z(t, PAD_T[2], 0.24, 2.2, 0.04)), t >= PAD_T[2] - 0.24))
    ev(PAD_T[0], 'pad', 0.7, 'thud'); ev(PAD_T[1], 'pump', 0.6, 'clunk'); ev(PAD_T[2], 'filter', 0.7, 'thud')
    for k, nm in enumerate(PIPE_SEGS + ['padp']):
        tp = PIPE_T0 + PIPE_DT * k

        def pp(t, tp=tp, nm=nm):
            if t < tp - 0.12:
                return I4, False
            c = 0.5 * (np.array(rk.bounds(nm)[0]) + np.array(rk.bounds(nm)[1]))
            s = settle_s(t, tp, 0.05) * (0.3 + 0.7 * eoc(c01((t - (tp - 0.12)) / 0.12)))
            return about(c, S(s, s, s)), True
        tl.custom(nm, pp)
        evd(tp, f'pipe{k}', 0.55, 'pop', f0=300 + 30 * k)
    for nm in ('drain', 'jetf'):
        tl.custom(nm, lambda t: (I4, t >= PIPE_T0 - 0.1))
    L = PLEN[-1]
    for k in range(N_PULSE):
        def fl(t, k=k):
            if not (PULSE[0] <= t < PULSE[1] + 0.5):
                return I4, False
            s = (t - PULSE[0]) / (PULSE[1] - PULSE[0]) * (L + 2.6) - k * 0.22
            if s < 0 or s > L:
                return I4, False
            p = along(s)
            g = 1.0 - 0.05 * k
            return T(*p) @ S(g, g, g), True
        tl.custom(f'fl{k}', fl)
    i_pump = PLEN[4] / L
    i_filt = PLEN[6] / L
    ev(PULSE[0] + 0.02, 'pulse_on', 0.5, 'swish')
    evd(PULSE[0] + 0.04, 'pump_hum', 0.5, 'hum', dur=2.4)
    evd(PULSE[0] + (PULSE[1] - PULSE[0]) * i_filt * L / (L + 2.6), 'filter_ding', 0.6, 'ding', note=84)
    evd(PULSE[1] - 0.10, 'return_ding', 0.5, 'ding', note=88)

    # ================= finish: coping, tiles, plaster
    for k, (nm, cx, cy) in enumerate(COPING):
        tc = COPE_T0 + COPE_DT * k
        tl.custom(nm, lambda t, tc=tc: (T(0, 0, land_z(t, tc, 0.14, 0.7, 0.05)), t >= tc - 0.14))
        evd(tc, f'cope{k}', 0.5, 'clack', f0=700 + 40 * (k % 6))
    for k, nm in enumerate(TILES):
        tt = TILE_T0 + TILE_DT * k
        def tile(t, tt=tt, nm=nm):
            if t < tt - 0.1:
                return I4, False
            c = 0.5 * (np.array(rk.bounds(nm)[0]) + np.array(rk.bounds(nm)[1]))
            u = eoc(c01((t - (tt - 0.1)) / 0.1))
            return about(c, S(0.2 + 0.8 * u, 0.2 + 0.8 * u, 0.2 + 0.8 * u)), True
        tl.custom(nm, tile)
        ev(tt, f'tile{k}', 0.45, 'click')
    order = [p for p in PLASTER]
    for k, (nm, x0, x1) in enumerate(order):
        tp = PLAST_T0 + PLAST_DT * k
        def plw(t, tp=tp, x0=x0, x1=x1):
            if t < tp - PLAST_DT:
                return I4, False
            u = c01((t - (tp - PLAST_DT)) / PLAST_DT)
            if x1 - x0 < 1e-6:
                return about((x0, 0, 0), S(1, max(0.02, u), 1)), True
            return about((x0, 0, 0), S(max(0.02, u), 1, 1)), True
        tl.custom(nm, plw)
        if k % 2 == 0:
            ev(tp, f'plast{k}', 0.35, 'swish')
    ev(PLAST_T0 + PLAST_DT * len(order) + 0.05, 'plast_done', 0.5, 'chime2')

    # ================= hose and fill
    tl.custom('ghose', lambda t: (T(0, 0, land_z(t, HOSE_T, 0.25, 1.5, 0.03)), HOSE_T - 0.25 <= t < FILL[1] + 0.2))
    tl.custom('tap', lambda t: (I4, True))

    def gstream(t):
        if not (HOSE_T + 0.32 <= t < FILL[1]):
            return I4, False
        lv = max(level(t), float(floor_z(1.45)))
        top = -0.48
        Lz = max(top - lv, 0.02)
        w = 1.0 + 0.1 * math.sin(2 * math.pi * 11 * t)
        return about((1.45, PY1 - 0.47, top), S(w, w, Lz / 1.0)), True
    tl.custom('gstream', gstream)
    ev(HOSE_T, 'hose', 0.45, 'thud')
    evd(HOSE_T + 0.35, 'gush', 0.6, 'hs_gush')
    evd(FILL[0], 'fill', 0.55, 'bp_pour', dur=FILL[1] - FILL[0])
    evd(FILL[1] - 0.02, 'riser_fill', 0.55, 'riser', len=1.3)
    ev(FILL[1] + 0.06, 'full', 0.6, 'chime2')

    def wtop(t):
        lv = level(t)
        return T(0, 0, lv), lv > FL_DP + 0.01
    tl.custom('wtop', wtop)
    tl.custom('wsec', lambda t: (I4, level(t) > FL_DP + 0.01))

    # ================= splashes, drops, dust
    rng = np.random.default_rng(7)
    for k, (t0, x, y, sz) in enumerate(SPLASH_SPEC):
        def spl(t, t0=t0, x=x, y=y, sz=sz):
            a = t - t0
            if a < 0 or a > 1.0:
                return I4, False
            g = sz * (0.45 + 1.0 * eoc(c01(a / 0.35))) * (1 - smooth(c01((a - 0.35) / 0.6)))
            zb = max(level(t), -1.6)
            c = np.array([x, y, zb + 0.12 + 0.55 * sz * math.sin(math.pi * c01(a / 1.0))])
            if g < 0.03:
                return I4, False
            if BLENDER_RUN:
                return billboard(t, c, g, 0.95), True
            return T(*c) @ S(g * 0.5, g * 0.5, g * 0.4), True
        tl.custom(f'spl{k}', spl)
        for j in range(N_DROPS):
            ang = rng.uniform(0, 2 * math.pi); vh = rng.uniform(0.6, 1.8) * sz / 1.6; vz = rng.uniform(2.6, 4.6) * (sz / 1.6) ** 0.5
            def drop(t, t0=t0, x=x, y=y, ang=ang, vh=vh, vz=vz):
                a = t - t0 - 0.02
                if a < 0:
                    return I4, False
                zb = max(level(t0 + 0.05), -1.6)
                z = zb + 0.1 + vz * a - 4.9 * a * a
                if z < zb - 0.05:
                    return I4, False
                return T(x + vh * a * math.cos(ang), y + vh * a * math.sin(ang), z), True
            tl.custom(f'spd{k}_{j}', drop)
    for k, (t0, x, y, sz) in enumerate(DUST_SPEC):
        def dust(t, t0=t0, x=x, y=y, sz=sz):
            a = t - t0
            if a < 0 or a > 0.9:
                return I4, False
            g = sz * (0.4 + 1.0 * eoc(c01(a / 0.5))) * (1 - 0.95 * smooth(c01((a - 0.35) / 0.55)))
            c = np.array([x, y, -0.6 + 0.6 * eoc(c01(a / 0.9))])
            if BLENDER_RUN:
                return billboard(t, c, g), True
            return T(*c) @ S(g * 0.5, g * 0.5, g * 0.35), True
        tl.custom(f'dst{k}', dust)
    def crown(t):
        a = t - KID_T['splash']
        if a < 0 or a > 0.85:
            return I4, False
        up = math.sin(math.pi * c01(a / 0.85)) ** 0.7
        r = 0.42 + 0.70 * eoc(c01(a / 0.6))
        zb = level(t) - 0.05
        return T(0.4, 2.0, zb) @ S(r, r, max(0.02, 1.15 * up)), True
    tl.custom('crown', crown)

    def ring(t):
        if t < KID_T['surf'] - 0.12:
            return I4, False
        x, y, z = kid_pos(t)
        s_ = eob(c01((t - (KID_T['surf'] - 0.12)) / 0.25), 1.6)
        return T(x, y, level(t) + 0.02) @ S(s_, s_, s_), True
    tl.custom('ring', ring)
    evd(KID_T['surf'] - 0.12 + 0.25, 'ring_pop', 0.6, 'pop', f0=360)
    ev(KID_T['splash'], 'splash_hit', 1.0, 'hit')
    evd(KID_T['splash'] + 0.02, 'splash', 0.95, 'bp_splash')
    evd(KID_T['surf'] + 0.05, 'surf_spl', 0.4, 'bp_splash')
    ev(37.96 + 0.05, 'final_chime', 0.45, 'chime2')
    SHAKES.append((KID_T['splash'], 0.9))
    rngb = np.random.default_rng(13)
    for k in range(N_BUB):
        t0 = KID_T['splash'] + 0.05 + 0.10 * k
        ox, oy = rngb.uniform(-0.35, 0.35), rngb.uniform(-0.3, 0.3)
        vz = rngb.uniform(0.7, 1.2)

        def bub(t, t0=t0, ox=ox, oy=oy, vz=vz):
            a = t - t0
            if a < 0:
                return I4, False
            x, y, z = kid_pos(t0)
            zz = z + 0.4 + vz * a
            if zz > level(t) - 0.03 or a > 2.0:
                return I4, False
            return T(x + ox + 0.05 * math.sin(9 * a + ox * 10), max(y + oy, 0.12), zz), True
        tl.custom(f'bub{k}', bub)

    # ================= cuts: a whoosh into every hard cut
    for i, (t0, t1, st, cut) in enumerate(ST):
        if cut:
            evd(t0, f'cut{i}', 0.5, 'cut', len=0.22)
    people(tl)
    return tl


def rest_poses(tl):
    hide = ['nozzle', 'shose', 'shose2', 'jet', 'chalk', 'crown', 'ring', 'gstream', 'exc', 'excarm'] + [b['name'] for b in BLOCKS]
    hide += [nm for nm in rk.ORDER if nm.startswith(('spl', 'spd', 'dst', 'spr', 'bub', 'fl'))]
    if REST_WORK:
        hide += [nm for nm in rk.ORDER if nm.startswith(('sw', 'se', 'sf', 'st', 'pl', 'tl', 'cp', 'wtop', 'wsec', 'ghose', 'pp', 'pad',
                                                         'pump', 'filter', 'drain', 'jetf'))]
    else:
        hide += ['ghose']
    for nm in hide:
        tl.custom(nm, lambda t: (I4, False))
    tl.custom('wtop', lambda t: (T(0, 0, WATER_TOP), not REST_WORK))
    BD.animate(tl, visible=False)
    KD.animate(tl, visible=False)


# ------------------------------------------------------------------------------------------- people
def stand_idle(t, look=0.0):
    q = dict(fg.POSES['stand'])
    w = math.sin(2 * math.pi * 0.3 * t)
    q['hip_l'] = 3 + 2 * w; q['knee_l'] = 6 + 3 * w; q['spine_side'] = 1.5 * w
    q['elbow_l'] = 24; q['elbow_r'] = 20; q['sh_l'] = 8; q['sh_r'] = 10; q['sh_l_out'] = 9; q['sh_r_out'] = 8
    q['spine'] = 6; q['neck'] = 10; q['neck_turn'] = look
    return q


def spray_pose(t):
    q = stand_idle(t, -8.0)
    q['sh_r'] = 34; q['elbow_r'] = 46; q['sh_r_out'] = 10
    q['sh_l'] = 40; q['elbow_l'] = 58; q['sh_l_out'] = 0; q['spine_twist'] = -16
    q['hip_r'] = 18; q['knee_r'] = 22; q['spine'] = 12; q['neck'] = 4
    return q


def tie_pose(t):
    q = dict(fg.POSES['crouch'])
    w = math.sin(2 * math.pi * 1.6 * t)
    q['sh_r'] = 62 + 8 * w; q['elbow_r'] = 70; q['sh_l'] = 55 - 6 * w; q['elbow_l'] = 64
    q['spine'] = 34; q['neck'] = 22; q['neck_turn'] = -12
    return q


def bd_state(t):
    """Returns (pose, M, visible) for the builder."""
    if t < 3.24:                                     # the hook: watching from the far side of the hole
        q = stand_idle(t, 20.0); q['sh_r'] = 30; q['elbow_r'] = 75; q['sh_r_out'] = 10
        return q, BD.root(q, (2.6, EY1 + 1.2, 208.0)), True
    if 9.80 <= t < 11.98:                            # tying the cage (crouched on the dug floor, deep end)
        q = tie_pose(t)
        x = 2.2
        return q, BD.root(q, (x, 2.6, 0.0), floor=float(ex_floor(x)) + 0.13), True
    if SPRAY[0] - 0.6 <= t < SPRAY[1] + 0.4:
        q = spray_pose(t)
        x, y = BD_SPOT_CACHE(t)
        return q, BD.root(q, (x, y, 8.0), floor=float(ex_floor(x)) + SHELL - 0.08), True
    if 18.18 <= t < 23.06:                           # by the pad as the pump starts
        q = stand_idle(t, 30.0)
        return q, BD.root(q, (7.95, 2.3, 215.0)), True
    return 'stand', I4, False


def _strip_x(t):
    nst = len(SHELL_STRIPS)
    q = (t - SPRAY[0] - 0.25 + 0.14) / max((SPRAY[1] - SPRAY[0] - 0.7) / (nst - 1), 1e-6)
    q = float(np.clip(q, 0, nst - 1))
    i = int(q); f = q - i
    nm, kind, x0, x1 = SHELL_STRIPS[i]
    if kind == 'end':
        return (PX0 + 1.3) if x0 < 0 else (PX1 - 1.3)
    return x0 + (x1 - x0) * f


def BD_SPOT_CACHE(t):
    """The builder walks along with the strip he sprays (smoothed), staying about 1.2 m west of it."""
    xs = [_strip_x(t - d) for d in np.linspace(0.0, 0.4, 5)]
    x = float(np.clip(np.mean(xs) - 0.6, PX0 + 0.9, PX1 - 1.0))
    return x, 1.15


# the kid's run: out of the glass doors, across the deck, down the path to the coping, the jump
KID_PATH = [(KID_T['out'], (-1.0, 9.6, 180.0)), (32.55, (-1.15, 7.0, 182.0)), (KID_T['edge'], (-0.6, PY1 + 0.42, 170.0))]


def kid_pos(t):
    """The kid's pelvis position (x, y, z) through the run, jump and swim."""
    if t < KID_T['edge']:
        for (ta, pa), (tb, pb) in zip(KID_PATH, KID_PATH[1:]):
            if t < tb:
                u = c01((t - ta) / (tb - ta))
                x = pa[0] + (pb[0] - pa[0]) * u; y = pa[1] + (pb[1] - pa[1]) * u
                z = DECK[4] if y > DECK[2] else 0.0
                return x, y, z + 0.62
        x, y = KID_PATH[-1][1][:2]
        return x, y, 0.62
    if t < KID_T['splash']:
        u = (t - KID_T['edge']) / (KID_T['splash'] - KID_T['edge'])
        x0, y0 = KID_PATH[-1][1][:2]
        x1, y1 = 0.4, 2.0
        z = 0.62 + (WATER_TOP + 0.1 - 0.62) * u + 1.15 * 4 * u * (1 - u)
        return x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, z
    if t < KID_T['deep']:
        u = eoc((t - KID_T['splash']) / (KID_T['deep'] - KID_T['splash']))
        return 0.4, 2.0, WATER_TOP + 0.1 + (KID_DEEP - WATER_TOP - 0.1) * u
    if t < KID_T['rise']:
        return 0.4, 2.0, KID_DEEP
    if t < KID_T['surf']:
        u = smooth((t - KID_T['rise']) / (KID_T['surf'] - KID_T['rise']))
        return 0.4 + 0.4 * u, 2.0, KID_DEEP + (KID_FLOAT - KID_DEEP) * u
    a = t - KID_T['surf']
    return 0.8 + 0.22 * math.sin(0.8 * a), 2.0, KID_FLOAT + 0.035 * math.sin(2 * math.pi * 0.7 * t) + 0.05 * math.exp(-a / 0.25)


KID_DEEP = -0.85
KID_FLOAT = WATER_TOP - 0.34                   # head and shoulders above the water


def run_pose(phase):
    p = fg.walk_pose(phase, 1.0)
    q = {}
    for k, v in p.items():
        q[k] = v * 1.5 if k.startswith(('hip_', 'sh_l', 'sh_r')) and not k.endswith('_out') else v
    for s in ('l', 'r'):
        q[f'knee_{s}'] = p[f'knee_{s}'] * 1.4 + 8
        q[f'elbow_{s}'] = 70
    q['spine'] = 14; q['neck'] = -4
    return q


TUCK = dict(hip_l=118, hip_r=118, knee_l=135, knee_r=135, ankle_l=20, ankle_r=20, sh_l=62, sh_r=62, sh_l_out=12, sh_r_out=12,
            elbow_l=96, elbow_r=96, spine=30, neck=14)
SWIM = dict(hip_l=30, hip_r=12, knee_l=40, knee_r=30, sh_l=40, sh_r=40, sh_l_out=45, sh_r_out=45, elbow_l=40, elbow_r=40, spine=10, neck=-12)


def kid_state(t):
    if t < KID_T['out'] or REST or KID_T['splash'] <= t < KID_T['splash'] + 0.32:
        return 'stand', I4, False
    x, y, z = kid_pos(t)
    if t < KID_T['edge']:
        d = 0.0
        for (ta, pa), (tb, pb) in zip(KID_PATH, KID_PATH[1:]):
            if t < tb:
                d += math.hypot(pb[0] - pa[0], pb[1] - pa[1]) * c01((t - ta) / (tb - ta))
                break
            d += math.hypot(pb[0] - pa[0], pb[1] - pa[1])
        q = run_pose(d / 1.9)
        yaw = 180.0
        floor = DECK[4] if y > DECK[2] - 0.02 else 0.0
        return q, KD.root(q, (x, y, yaw), floor=floor), True
    if t < KID_T['splash']:
        u = c01((t - KID_T['edge']) / 0.28)
        q = fg.lerp_pose(run_pose(0.25), TUCK, smooth(u))
    elif t < KID_T['rise']:
        q = TUCK
    elif t >= KID_T['surf'] - 0.15:                 # floating at the surface in the ring: arms out, paddling
        u = smooth(c01((t - (KID_T['surf'] - 0.15)) / 0.4))
        pd = math.sin(2 * math.pi * 1.2 * t); kk_ = math.sin(2 * math.pi * 1.8 * t)
        fl = dict(hip_l=24 + 14 * kk_, hip_r=24 - 14 * kk_, knee_l=34, knee_r=34, sh_l=28 + 10 * pd, sh_r=28 - 10 * pd,
                  sh_l_out=62, sh_r_out=62, elbow_l=26, elbow_r=26, spine=6, neck=-6, neck_turn=18)
        q = fg.lerp_pose(SWIM, fl, u)
    else:
        u = smooth(c01((t - KID_T['rise']) / 0.6))
        q = dict(fg.lerp_pose(TUCK, SWIM, u))
        st = math.sin(2 * math.pi * 1.5 * t); kk_ = math.sin(2 * math.pi * 2.3 * t)
        q['sh_l'] += 45 * st * u; q['sh_r'] -= 45 * st * u; q['elbow_l'] += 20 * u; q['elbow_r'] += 20 * u
        q['hip_l'] += 16 * kk_ * u; q['hip_r'] -= 16 * kk_ * u; q['knee_l'] += 10 * u; q['knee_r'] += 10 * u
    M0 = KD.root(q, (0, 0, 175.0))
    lo = M0[2, 3]
    M = T(x, y, z - 0.62) @ T(0, 0, 0.62 - 0.0) @ M0 @ T(0, 0, 0)
    M = M0.copy(); M[0, 3] = x; M[1, 3] = y; M[2, 3] = z
    return q, M, True


def people(tl):
    cache_b, cache_k = {}, {}

    def mk(cache, fn):
        def g(t):
            if t not in cache:
                if len(cache) > 64:
                    cache.clear()
                cache[t] = fn(t)
            return cache[t]
        return g
    sb, sk = mk(cache_b, bd_state), mk(cache_k, kid_state)
    BD.animate(tl, pose=lambda t: sb(t)[0], M=lambda t: sb(t)[1], visible=lambda t: sb(t)[2])
    KD.animate(tl, pose=lambda t: sk(t)[0], M=lambda t: sk(t)[1], visible=lambda t: sk(t)[2])
    for k in range(6):
        tl.ev(KID_T['out'] + 0.05 + 0.30 * k, f'kid_step{k}', 0.18, 'pip')


def music_cfg():
    M = dict(drop_at=0, chords=[[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62]],
             roots=[45, 41, 43, 40], pluck_bars=[0, 1], riser=False)
    M.update(pluck_bars='all', mute=[[KID_T['splash'] - 0.25, KID_T['splash']]])
    return dict(bpm=BPM, MUSIC=M)


# ------------------------------------------------------------------------------------------- Blender shading (world_hook)
def _nodes(m):
    nt = m.node_tree
    return nt, nt.nodes, nt.links


def _key_series(sock, fn, nfr, fps, eps=1e-4):
    last = None
    for f in range(nfr):
        v = round(float(fn(f / fps)), 4)
        if last is None or abs(v - last) > eps or f == nfr - 1:
            sock.default_value = v
            sock.keyframe_insert('default_value', frame=f + 1)
        last = v


def _water_shader(m, nfr, fps):
    nt, N, L = _nodes(m)
    N.clear()
    o = N.new('ShaderNodeOutputMaterial')
    pr = N.new('ShaderNodeBsdfPrincipled')
    pr.inputs['Base Color'].default_value = (0.0, 0.30, 0.38, 1.0)
    pr.inputs['Roughness'].default_value = 0.03
    for nm_, v in (('IOR', 1.33), ('Specular IOR Level', 0.6)):
        if nm_ in pr.inputs:
            pr.inputs[nm_].default_value = v
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping')
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.6; nz.inputs['Detail'].default_value = 3.0
    nz2 = N.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = 5.0; nz2.inputs['Detail'].default_value = 2.0
    L.new(tc.outputs['Object'], mp.inputs['Vector']); L.new(mp.outputs['Vector'], nz.inputs['Vector'])
    L.new(mp.outputs['Vector'], nz2.inputs['Vector'])
    ad = N.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = 0.4
    L.new(nz2.outputs['Fac'], ad.inputs[0]); L.new(nz.outputs['Fac'], ad.inputs[2])
    bu = N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = 0.32; bu.inputs['Distance'].default_value = 0.05
    L.new(ad.outputs['Value'], bu.inputs['Height']); L.new(bu.outputs['Normal'], pr.inputs['Normal'])
    for f in (0, nfr - 1):                            # the ripples drift gently
        t = f / fps
        mp.inputs['Location'].default_value = (0.12 * t, 0.07 * t, 0.05 * t)
        mp.inputs['Location'].keyframe_insert('default_value', frame=f + 1)
    tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (0.24, 0.72, 0.80, 1.0)
    mx = N.new('ShaderNodeMixShader'); mx.inputs['Fac'].default_value = 0.52
    L.new(tr.outputs['BSDF'], mx.inputs[1]); L.new(pr.outputs['BSDF'], mx.inputs[2])
    lp = N.new('ShaderNodeLightPath')
    mxm = N.new('ShaderNodeMath'); mxm.operation = 'MAXIMUM'
    L.new(lp.outputs['Is Shadow Ray'], mxm.inputs[0]); L.new(lp.outputs['Is Diffuse Ray'], mxm.inputs[1])
    tr2 = N.new('ShaderNodeBsdfTransparent')
    mx2 = N.new('ShaderNodeMixShader')
    L.new(mxm.outputs['Value'], mx2.inputs['Fac']); L.new(mx.outputs['Shader'], mx2.inputs[1]); L.new(tr2.outputs['BSDF'], mx2.inputs[2])
    L.new(mx2.outputs['Shader'], o.inputs['Surface'])


def _level_mask(N, L, lv_sock_fn):
    """A 0/1 value: world z below the keyframed level."""
    geo = N.new('ShaderNodeNewGeometry'); sep = N.new('ShaderNodeSeparateXYZ')
    L.new(geo.outputs['Position'], sep.inputs['Vector'])
    val = N.new('ShaderNodeValue')
    lt = N.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'
    L.new(sep.outputs['Z'], lt.inputs[0]); L.new(val.outputs['Value'], lt.inputs[1])
    lv_sock_fn(val.outputs['Value'])
    return lt.outputs['Value'], sep


def _wsec_shader(m, nfr, fps):
    nt, N, L = _nodes(m)
    N.clear()
    o = N.new('ShaderNodeOutputMaterial')
    tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (0.22, 0.66, 0.78, 1.0)
    em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (0.02, 0.44, 0.62, 1.0); em.inputs['Strength'].default_value = 0.42
    ad = N.new('ShaderNodeAddShader')
    L.new(tr.outputs['BSDF'], ad.inputs[0]); L.new(em.outputs['Emission'], ad.inputs[1])
    gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.04
    fr = N.new('ShaderNodeFresnel'); fr.inputs['IOR'].default_value = 1.33
    mg = N.new('ShaderNodeMixShader')
    L.new(fr.outputs['Fac'], mg.inputs['Fac']); L.new(ad.outputs['Shader'], mg.inputs[1]); L.new(gl.outputs['BSDF'], mg.inputs[2])
    lp = N.new('ShaderNodeLightPath')
    tr2 = N.new('ShaderNodeBsdfTransparent')
    mx2 = N.new('ShaderNodeMixShader')
    L.new(lp.outputs['Is Camera Ray'], mx2.inputs['Fac']); L.new(tr2.outputs['BSDF'], mx2.inputs[1]); L.new(mg.outputs['Shader'], mx2.inputs[2])
    keys = []
    mask, _ = _level_mask(N, L, keys.append)
    mx3 = N.new('ShaderNodeMixShader')
    tr3 = N.new('ShaderNodeBsdfTransparent')
    L.new(mask, mx3.inputs['Fac']); L.new(tr3.outputs['BSDF'], mx3.inputs[1]); L.new(mx2.outputs['Shader'], mx3.inputs[2])
    L.new(mx3.outputs['Shader'], o.inputs['Surface'])
    sock = keys[0].node.outputs[0]
    _key_series(keys[0].node.outputs[0], lambda t: level(t), nfr, fps)


def _caustics(m, nfr, fps):
    """Plaster under the water: a moving caustic net (emission), masked to below the water level."""
    nt, N, L = _nodes(m)
    pr = next((n for n in N if n.type == 'BSDF_PRINCIPLED'), None)
    if pr is None:
        return
    geo = N.new('ShaderNodeNewGeometry')
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.6, 1.6, 1.6)
    L.new(geo.outputs['Position'], mp.inputs['Vector'])
    vo = N.new('ShaderNodeTexVoronoi'); vo.voronoi_dimensions = '4D'; vo.feature = 'DISTANCE_TO_EDGE'
    vo.inputs['Scale'].default_value = 2.2
    L.new(mp.outputs['Vector'], vo.inputs['Vector'])
    for f in (0, nfr - 1):
        vo.inputs['W'].default_value = 0.35 * f / fps
        vo.inputs['W'].keyframe_insert('default_value', frame=f + 1)
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 0.07
    mr.inputs['To Min'].default_value = 1.0; mr.inputs['To Max'].default_value = 0.0
    L.new(vo.outputs['Distance'], mr.inputs['Value'])
    keys = []
    mask, sep = _level_mask(N, L, keys.append)
    _key_series(keys[0].node.outputs[0], lambda t: level(t) - 0.03, nfr, fps)
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    L.new(mr.outputs['Result'], mul.inputs[0]); L.new(mask, mul.inputs[1])
    mul2 = N.new('ShaderNodeMath'); mul2.operation = 'MULTIPLY'; mul2.inputs[1].default_value = 0.55
    L.new(mul.outputs['Value'], mul2.inputs[0])
    pr.inputs['Emission Color'].default_value = (0.62, 0.95, 1.0, 1.0)
    L.new(mul2.outputs['Value'], pr.inputs['Emission Strength'])
    # and a soft aqua tint under the water
    tint = N.new('ShaderNodeMix'); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    lk = pr.inputs['Base Color'].links
    src = lk[0].from_socket if lk else None
    if src is not None:
        f2 = N.new('ShaderNodeMath'); f2.operation = 'MULTIPLY'; f2.inputs[1].default_value = 0.85
        L.new(mask, f2.inputs[0])
        L.new(f2.outputs['Value'], tint.inputs['Factor'])
        L.new(src, tint.inputs[6]); tint.inputs[7].default_value = (0.42, 0.84, 0.92, 1.0)
        L.new(tint.outputs[2], pr.inputs['Base Color'])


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


def _glass_shader(m):
    nt, N, L = _nodes(m)
    N.clear()
    o = N.new('ShaderNodeOutputMaterial')
    tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (0.88, 0.93, 0.95, 1.0)
    gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.03
    fr = N.new('ShaderNodeFresnel'); fr.inputs['IOR'].default_value = 1.5
    mx = N.new('ShaderNodeMixShader')
    L.new(fr.outputs['Fac'], mx.inputs['Fac']); L.new(tr.outputs['BSDF'], mx.inputs[1]); L.new(gl.outputs['BSDF'], mx.inputs[2])
    L.new(mx.outputs['Shader'], o.inputs['Surface'])


def world_hook(bpy, sc, world):
    """Blender only: HDRI sky, water, the water section, caustics, glass, soft cards, per-shot exposure."""
    fps = sc.render.fps
    nfr = sc.frame_end
    if sc.camera is not None:
        sc.camera.data.clip_end = 2000.0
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
        wt = float(os.environ.get('BP_WARM', '0.7'))           # warm only the light that falls on surfaces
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
        bg.inputs['Strength'].default_value = float(os.environ.get('BP_HDRI', '1.5'))
        print(f'world_hook: {HDRI}, rotation {math.degrees(rot):.1f} deg', flush=True)
    m = bpy.data.materials.get('water')
    if m is not None:
        _water_shader(m, nfr, fps)
    m = bpy.data.materials.get('wsec')
    if m is not None:
        _wsec_shader(m, nfr, fps)
    m = bpy.data.materials.get('plaster')
    if m is not None:
        _caustics(m, nfr, fps)
    m = bpy.data.materials.get('glass')
    if m is not None:
        _glass_shader(m)
    m = bpy.data.materials.get('foam')
    if m is not None:                                 # the splash crown: bright see-through water
        nt, N, L = _nodes(m); N.clear()
        o = N.new('ShaderNodeOutputMaterial'); tr = N.new('ShaderNodeBsdfTransparent')
        tr.inputs['Color'].default_value = (0.85, 0.97, 1.0, 1.0)
        df = N.new('ShaderNodeBsdfPrincipled'); df.inputs['Base Color'].default_value = (0.92, 0.97, 1.0, 1.0)
        df.inputs['Roughness'].default_value = 0.2
        df.inputs['Emission Color'].default_value = (0.9, 0.97, 1.0, 1.0); df.inputs['Emission Strength'].default_value = 0.35
        mx = N.new('ShaderNodeMixShader'); mx.inputs['Fac'].default_value = 0.55
        L.new(tr.outputs['BSDF'], mx.inputs[1]); L.new(df.outputs['BSDF'], mx.inputs[2])
        L.new(mx.outputs['Shader'], o.inputs['Surface'])
    m = bpy.data.materials.get('jet')
    if m is not None:                                 # the shotcrete jet: a soft, partly see-through grey stream
        nt, N, L = _nodes(m); N.clear()
        o = N.new('ShaderNodeOutputMaterial'); tr = N.new('ShaderNodeBsdfTransparent')
        df = N.new('ShaderNodeBsdfPrincipled'); df.inputs['Base Color'].default_value = (0.66, 0.67, 0.68, 1.0)
        df.inputs['Roughness'].default_value = 1.0
        lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.45
        inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 0.92
        L.new(lw.outputs['Facing'], inv.inputs[1])
        mx = N.new('ShaderNodeMixShader')
        L.new(inv.outputs['Value'], mx.inputs['Fac']); L.new(tr.outputs['BSDF'], mx.inputs[1]); L.new(df.outputs['BSDF'], mx.inputs[2])
        L.new(mx.outputs['Shader'], o.inputs['Surface'])
    for nm, col, em, ka in (('splash', (0.95, 0.98, 1.0), 0.45, 0.85), ('dust', (0.74, 0.62, 0.46), 0.25, 0.75),
                            ('spray', (0.70, 0.71, 0.72), 0.25, 1.1)):
        m = bpy.data.materials.get(nm)
        if m is not None:
            _card_shader(m, col, em, ka)
    base = BLENDER['exposure']
    for f in range(nfr):
        t = f / fps
        sc.view_settings.exposure = base + exposure_extra(t)
        sc.keyframe_insert(data_path='view_settings.exposure', frame=f + 1)


EXPO = [(0.0, 0.0), (10.3, 0.0), (10.8, 0.22), (13.6, 0.22), (14.2, 0.0), (31.5, 0.0), (31.85, 0.28), (33.2, 0.28), (33.5, 0.0)]                               # (t, extra exposure) keys, tuned on look tests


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
