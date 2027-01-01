"""Why Does This Cabin Have a Door Three Metres Up the Wall? (V11): a narrated explainer, 41 s, realism kit, a whole
A-frame cabin on a cut block.

A bright A-frame (light-oak boards inside, white gable walls, a big glass north gable, a pale metal roof, dusty-blue
doors) stands on a square cut block of ground with low-poly pines, in a mountain valley. The south gable has the front
door and two windows at the ground, and a matching high door 3 m up, opening from the loft, with no steps outside.

1 Hook (payoff teased): the high door bursts open at the lens in a puff of powder; he steps out onto deep snow, level
  with the door; a fast pull back shows the buried cabin in section.
2 Rewind to summer: green lawn, blue sky; he opens the high door onto thin air; a ghost stair and a ghost balcony
  flicker in and fail.
3 Crane up and out: the mountain valley; the season flips to winter, flakes fall.
4 The storm time-lapse in section: five clean white layers (faint blue-grey lines between storms) land one by one,
  up past the windows to the high door's sill (the last one in slow motion).
5 X-ray: the snow in front of the south gable fades; the front door is buried; he pushes it from inside: a shake, a
  dull clunk, it won't move.
6 He climbs the ladder to the loft past the packed winter storage, which pops in (boots, hats, skis, sled, logs,
  jackets, loft drawers, baskets, blankets).
7 He opens the high door from inside: bright snow light floods in; the snow is level with the sill.
8 Payoff: he steps out and walks away on the snow, footprints crunching; a slow pull back.
9 Final: the cut block in 3/4 with the buried front door in x-ray and the high door open at snow level.

Units: metres. x = east, y = north, z = up; the block's ground top is z = 0.
    ROOM_REST=1 ...   the finished winter scene; the camera steps through the stations (ROOM_END=1: end poses)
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
    import kitprops as kp
    import textures
except Exception:
    ph = kp = textures = None

REST = os.environ.get('ROOM_REST') == '1'
REST_END = os.environ.get('ROOM_END') == '1'
KIT = os.environ.get('NOKIT') != '1'
BLENDER_RUN = 'bpy' in sys.modules

FPS = 25
DUR = 41.0 if not REST else 30.0
BPM = 120.0
CAPTIONS = []                                    # no on-screen text
I4 = np.eye(4)

# ------------------------------------------------------------------------------------------- the site
HW0, ZR = 3.6, 7.2                               # A-frame half width at the ground, ridge height (outer roof line)
RT = 0.246                                       # roof slab thickness, measured horizontally
CY0, CY1 = -4.0, 4.0                             # south and north gable (outer faces)
GW = 0.20                                        # gable wall thickness
FLOOR = 0.15                                     # ground-floor top
LZ = 2.95                                        # loft floor top
LY1 = -1.60                                      # the loft's north edge
BX0, BX1, BY0, BY1, BZ = -7.0, 7.0, -6.5, 6.5, -1.4   # the cut block (ground top at 0)
SOIL = -0.35                                     # topsoil bottom
LAY = [0.0, 0.10, 0.68, 1.26, 1.84, 2.42, 3.00]  # snow layer boundaries (layer 0 is the first dusting)
SNOW_TOP = LAY[-1]
XC = 2.55                                        # the x-ray chunk in front of the south gable: |x| < XC, y < CY0
FD = (-0.48, 0.48, FLOOR + 0.02, 2.20)           # front door opening x0, x1, z0, z1
HD = (-0.48, 0.48, 3.00, 5.00)                   # high door opening
WINS = [(-2.15, -1.35, 1.15, 2.00), (1.35, 2.15, 1.15, 2.00)]   # the two ground-floor windows
HWIN = (-0.30, 0.30, 5.40, 5.95)                 # the small high window with a blind
LAD_X = -0.95                                    # the ladder (west of centre: the loft drawers open on the east)
LAD_Y0, LAD_Y1 = -0.62, LY1 + 0.03               # ladder foot and the point where it meets the loft edge
RUNGS = [FLOOR + 0.31 * k for k in range(1, 9)]
SUN_AZ, SUN_EL = 155.0, 45.0                     # the sun from the south-south-east
_sd = np.array([math.sin(math.radians(SUN_AZ)) * math.cos(math.radians(SUN_EL)),
                math.cos(math.radians(SUN_AZ)) * math.cos(math.radians(SUN_EL)), math.sin(math.radians(SUN_EL))])
SUN_DIR = -_sd                                   # the direction the sunlight travels
HDRI = 'kloofendal_48d_partly_cloudy_puresky'
DUSTY = (110, 138, 166)
SAGE = (134, 170, 138)
BUTTER = (238, 208, 122)
CORAL = (232, 132, 108)
WHITE = (242, 242, 238)
PINE = (64, 114, 50)


def hw(z):
    """Outer roof line: half width at height z."""
    return HW0 * (1 - z / ZR)


def hwi(z):
    """Inner (ceiling) line of the roof slabs."""
    return hw(z) - RT


def z_at_inner(x):
    """Height of the inner roof surface over |x|."""
    return ZR * (1 - (abs(x) + RT) / HW0)


# ------------------------------------------------------------------------------------------- mesh helpers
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


def quads(Q, n):
    Q = np.asarray(Q, float)
    if len(Q) == 0:
        return np.zeros((0, 3, 3)), np.zeros((0, 3, 3))
    P = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])
    return oriented((P, None), n)


def rect_z(name, x0, x1, y0, y1, z, m, up=True):
    add(name, quad((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), (0, 0, 1 if up else -1)), m)


def prism_y(name, poly, y0, y1, mats, cap=None, caps=True):
    """Extrude a convex polygon in the xz plane along y. mats: one material, or one per edge; cap: the end faces."""
    P = [np.array(p, float) for p in poly]
    c = np.mean(P, 0)
    ms = mats if isinstance(mats, (list, tuple)) else [mats] * len(P)
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        if np.linalg.norm(b - a) < 1e-6 or ms[i] is None:
            continue
        e = b - a
        n2 = np.array([e[1], -e[0]])
        if n2 @ ((a + b) / 2 - c) < 0:
            n2 = -n2
        add(name, quad((a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1]), (n2[0], 0, n2[1])), ms[i])
    if caps:
        cm = cap or ms[0]
        for y, ny in ((y0, -1), (y1, 1)):
            tris = [((P[0][0], y, P[0][1]), (P[i][0], y, P[i][1]), (P[i + 1][0], y, P[i + 1][1])) for i in range(1, len(P) - 1)]
            add(name, oriented((np.array(tris), None), (0, ny, 0)), cm)


def card(inst, m, s=1.0):
    add(inst, (np.array([[[-0.5 * s, 0, -0.5 * s], [0.5 * s, 0, -0.5 * s], [0.5 * s, 0, 0.5 * s]],
                         [[-0.5 * s, 0, -0.5 * s], [0.5 * s, 0, 0.5 * s], [-0.5 * s, 0, 0.5 * s]]]),
               np.array([[[0, -1.0, 0]] * 3] * 2)), m)


def disc_z(name, cx, cy, z, rx, ry, m, n=16):
    a = np.linspace(0, 2 * math.pi, n + 1)
    tris = [((cx, cy, z), (cx + rx * math.cos(p), cy + ry * math.sin(p), z), (cx + rx * math.cos(q), cy + ry * math.sin(q), z))
            for p, q in zip(a, a[1:])]
    add(name, oriented((np.array(tris), None), (0, 0, 1)), m)


# ------------------------------------------------------------------------------------------- materials
def materials():
    mat('grass', tex=3, col=srgb(112, 172, 84), p=(0.10,))
    mat('soil', tex=3, col=srgb(190, 166, 136), p=(0.06,))
    mat('earth', tex=3, col=srgb(214, 206, 192), p=(0.12,))
    mat('base', tex=3, col=srgb(168, 196, 130), p=(0.08,))
    mat('snow', col=srgb(246, 249, 252), rough=0.65)
    mat('snow_sec', col=srgb(222, 232, 246), rough=0.75)
    mat('snow_line', col=srgb(112, 146, 190), rough=0.8)
    mat('snowx_sec', col=srgb(222, 232, 246), rough=0.75)   # the x-ray chunk (fades in Blender)
    mat('snowx_top', col=srgb(246, 249, 252), rough=0.65)
    mat('snowx_line', col=srgb(112, 146, 190), rough=0.8)
    mat('xedge', col=srgb(70, 104, 156), rough=0.5, emis=(0.10, 0.16, 0.28))
    mat('snow_in', col=srgb(232, 240, 250), rough=0.8, emis=(0.55, 0.60, 0.68))   # snow packed against glass, seen from inside
    mat('wall_ext', col=srgb(246, 246, 244), rough=0.7)
    mat('wall_in', col=srgb(247, 247, 245), rough=0.8)
    mat('trim', col=srgb(238, 238, 236), rough=0.5)
    mat('roof', col=srgb(206, 212, 218), rough=0.45, f0=0.05, glossy=True)
    mat('oak_in', tex=1, col=srgb(226, 204, 172), col2=srgb(212, 188, 154), p=(0.14, 2.2), rough=0.6)
    mat('floor', tex=1, col=srgb(224, 200, 166), col2=srgb(208, 182, 146), p=(0.16, 1.9), rough=0.6)
    mat('oak', col=srgb(218, 192, 156), rough=0.55)
    mat('oak_d', col=srgb(198, 170, 134), rough=0.6)
    mat('door', col=srgb(*DUSTY), rough=0.5)
    mat('door_d', col=srgb(96, 122, 150), rough=0.55)
    mat('metal', col=srgb(70, 74, 80), rough=0.35, f0=0.3, glossy=True)
    mat('glass', col=srgb(206, 222, 228), rough=0.05, f0=0.06, glossy=True)
    mat('stone', tex=11, col=srgb(226, 226, 224), col2=srgb(176, 178, 180), rough=0.3, f0=0.04, glossy=True)
    mat('stove', col=srgb(206, 208, 210), rough=0.5)
    mat('stove_glow', col=srgb(250, 214, 170), rough=0.6, emis=(1.1, 0.75, 0.45))
    mat('blind', col=srgb(248, 248, 246), rough=0.6)
    mat('pine', col=srgb(*PINE), rough=0.75)
    mat('pine_far', col=srgb(78, 124, 66), rough=0.8)
    mat('bark', col=srgb(112, 88, 70), rough=0.9)
    mat('rock', col=srgb(164, 172, 184), rough=0.85)
    mat('cap', col=srgb(244, 247, 251), rough=0.7)
    mat('sky', col=(0, 0, 0), emis=(0.70, 0.82, 0.98))
    mat('ghost', col=srgb(196, 222, 246), rough=0.4, emis=(0.25, 0.3, 0.35))
    mat('ghost_fail', col=srgb(246, 170, 150), rough=0.4, emis=(0.6, 0.3, 0.25))
    mat('puff', col=srgb(250, 252, 255), rough=0.9, emis=(0.25, 0.27, 0.3))
    mat('flake', col=srgb(250, 252, 255), rough=0.9, emis=(0.3, 0.32, 0.35))
    mat('fprint', col=srgb(140, 164, 198), rough=0.8)
    mat('sofa', col=srgb(232, 230, 226), rough=0.9)
    mat('throw', col=srgb(*DUSTY), rough=0.95)
    mat('cush_s', col=srgb(*SAGE), rough=0.9)
    mat('cush_b', col=srgb(*BUTTER), rough=0.9)
    mat('rug', tex=7, col=srgb(238, 234, 226), col2=srgb(126, 150, 170), p=(0.34, 0.06, 0.0), rough=0.95)
    mat('birch', col=srgb(236, 232, 224), rough=0.8)
    mat('birch_end', col=srgb(222, 194, 150), rough=0.8)
    mat('lamp', col=srgb(248, 246, 240), rough=0.6, emis=(0.9, 0.85, 0.75))
    for nm, c in (('c_sage', SAGE), ('c_blue', DUSTY), ('c_butter', BUTTER), ('c_coral', CORAL), ('c_white', WHITE),
                  ('c_teal', (88, 150, 150)), ('c_grey', (176, 180, 186)), ('c_navy', (70, 86, 118)), ('c_oat', (222, 208, 184))):
        mat(nm, col=srgb(*c), rough=0.8)
    mat('basket', col=srgb(206, 174, 126), rough=0.95)
    mat('ski_base', col=srgb(118, 122, 130), rough=0.45)
    mat('sled', col=srgb(206, 176, 136), rough=0.6)


def kit_looks():
    if ph is None or not KIT:
        return
    ph.texture('grass', 'grass_ground', tile=2.2, tint=srgb(120, 182, 88), tint_amount=0.62, detail=0.75, rough=0.95)
    ph.texture('base', 'grass_ground', tile=9.0, tint=srgb(150, 192, 110), tint_amount=0.7, detail=0.5, rough=0.95)
    ph.texture('soil', 'brown_mud_dry', tile=1.4, tint=srgb(190, 168, 140), tint_amount=0.85, detail=0.55, rough=0.95)
    ph.texture('earth', 'excavated_soil_wall', tile=2.4, tint=srgb(216, 208, 194), tint_amount=0.85, detail=0.55, rough=0.95)
    for m, c, d in (('snow', (248, 250, 253), 0.14), ('snowx_top', (248, 250, 253), 0.14), ('snow_sec', (222, 232, 246), 0.25),
                    ('snowx_sec', (222, 232, 246), 0.25)):
        ph.texture(m, 'snow_02', tile=2.0, tint=srgb(*c), tint_amount=0.9, detail=d, rough=0.7)
    for m, c in (('wall_ext', (246, 246, 244)), ('wall_in', (247, 247, 245))):
        ph.texture(m, 'white_plaster_02', tile=2.0, tint=srgb(*c), tint_amount=0.95, detail=0.18)
    ph.texture('oak_in', 'laminate_floor_02', tile=2.0, rot=90, tint=srgb(238, 218, 186), tint_amount=0.86, rough=0.85)
    ph.texture('floor', 'laminate_floor_02', rot=90, tint=srgb(234, 212, 178), tint_amount=0.82, rough=0.9)
    ph.texture('oak', 'oak_veneer_01', tile=0.9, tint=srgb(232, 206, 168), tint_amount=0.88, rough=0.85, normal=0.6)
    ph.texture('oak_d', 'oak_veneer_01', tile=0.9, rot=90, tint=srgb(202, 176, 140), tint_amount=0.85, rough=0.85, normal=0.6)
    ph.texture('sled', 'oak_veneer_01', tile=0.9, tint=srgb(210, 180, 140), tint_amount=0.85, rough=0.8, normal=0.6)
    ph.texture('roof', 'corrugated_iron_02', tile=1.4, tint=srgb(206, 212, 218), tint_amount=0.9, detail=0.5, rough=0.5)
    ph.texture('stone', 'marble_01', tile=1.2, tint=srgb(230, 230, 228), tint_amount=0.9, detail=0.6)
    ph.texture('bark', 'bark_brown_02', tile=0.8, tint=srgb(120, 96, 76), tint_amount=0.8, detail=0.8)
    ph.texture('rock', 'aerial_rocks_02', tile=60.0, tint=srgb(176, 184, 196), tint_amount=0.97, detail=0.15)
    ph.texture('sofa', 'rough_linen', tile=0.3, tint=srgb(232, 230, 226), tint_amount=0.9, detail=0.5)
    ph.shade('sofa', sheen=0.35)
    ph.texture('throw', 'knitted_fleece', tile=0.2, tint=srgb(*DUSTY), tint_amount=0.9, detail=0.6)
    ph.texture('cush_s', 'rough_linen', tile=0.3, tint=srgb(*SAGE), tint_amount=0.9, detail=0.5)
    ph.texture('cush_b', 'rough_linen', tile=0.3, tint=srgb(*BUTTER), tint_amount=0.9, detail=0.5)
    ph.image('rug', textures.make_print('stripes', 4, [(240, 236, 228), (120, 148, 174), (222, 210, 190)]), tile=(0.9, 0.9), rough=0.95)
    ph.texture('basket', 'hessian_230', tile=0.12, tint=srgb(206, 174, 126), tint_amount=0.9, detail=0.9, normal=1.3)
    for nm in ('c_sage', 'c_blue', 'c_butter', 'c_coral', 'c_white', 'c_teal', 'c_grey', 'c_navy', 'c_oat'):
        ph.texture(nm, 'knitted_fleece', tile=0.15, tint=rk.MATS[rk.MATIDX[nm]][1:4], tint_amount=0.9, detail=0.5)


# ------------------------------------------------------------------------------------------- the block, snow, pines, valley
def build_block():
    # the lawn top (a hole under the cabin footprint)
    hx = HW0 - 0.05
    for (x0, x1, y0, y1) in ((BX0, BX1, BY0, CY0 + 0.02), (BX0, BX1, CY1 - 0.02, BY1), (BX0, -hx, CY0 + 0.02, CY1 - 0.02),
                             (hx, BX1, CY0 + 0.02, CY1 - 0.02)):
        rect_z('lawn', x0, x1, y0, y1, 0.0, 'grass')
    # the section faces of the ground (topsoil over earth) on all four sides
    for z0, z1, m in ((BZ, SOIL, 'earth'), (SOIL, 0.0, 'soil')):
        add('ground', quad((BX0, BY0, z0), (BX1, BY0, z0), (BX1, BY0, z1), (BX0, BY0, z1), (0, -1, 0)), m)
        add('ground', quad((BX0, BY1, z0), (BX1, BY1, z0), (BX1, BY1, z1), (BX0, BY1, z1), (0, 1, 0)), m)
        add('ground', quad((BX0, BY0, z0), (BX0, BY1, z0), (BX0, BY1, z1), (BX0, BY0, z1), (-1, 0, 0)), m)
        add('ground', quad((BX1, BY0, z0), (BX1, BY1, z0), (BX1, BY1, z1), (BX1, BY0, z1), (1, 0, 0)), m)
    # the pale valley floor round the block
    add('base', quad((-400, -400, BZ - 0.02), (400, -400, BZ - 0.02), (400, 400, BZ - 0.02), (-400, 400, BZ - 0.02), (0, 0, 1)), 'base')


def build_snow():
    """Six snow layers. Each layer k has:
       sn{k}    the top (minus the cabin and the x-ray chunk), the section faces outside the chunk, the chunk's side walls
       snxs{k}  the chunk's section face (y = BY0) with its layer line (fades in the x-ray)
       snxt{k}  the chunk's top face (only the top layer's shows during the x-ray)
       snw{k}   snow packed against the south windows (seen from inside)
       snn{k}   snow packed against the north glass (seen from inside)"""
    for k in range(len(LAY) - 1):
        za, zb = LAY[k], LAY[k + 1]
        nm = f'sn{k}'
        hx = max(0.0, hw(zb) - 0.08)
        ys, yn = CY0 + 0.06, CY1 - 0.06
        for (x0, x1, y0, y1) in ((BX0, -XC, BY0, ys), (XC, BX1, BY0, ys), (BX0, -hx, ys, yn), (hx, BX1, ys, yn), (BX0, BX1, yn, BY1)):
            if x1 - x0 > 1e-4 and y1 - y0 > 1e-4:
                rect_z(nm, x0, x1, y0, y1, zb, 'snow')
        lz = za + 0.085 if k > 0 else za
        for (z0, z1, m) in ((za, lz, 'snow_line'), (lz, zb, 'snow_sec')):
            if z1 - z0 < 1e-4:
                continue
            add(nm, quad((BX0, BY1, z0), (BX1, BY1, z0), (BX1, BY1, z1), (BX0, BY1, z1), (0, 1, 0)), m)
            add(nm, quad((BX0, BY0, z0), (BX0, BY1, z0), (BX0, BY1, z1), (BX0, BY0, z1), (-1, 0, 0)), m)
            add(nm, quad((BX1, BY0, z0), (BX1, BY1, z0), (BX1, BY1, z1), (BX1, BY0, z1), (1, 0, 0)), m)
            for xa, xb in ((BX0, -XC), (XC, BX1)):
                add(nm, quad((xa, BY0, z0), (xb, BY0, z0), (xb, BY0, z1), (xa, BY0, z1), (0, -1, 0)), m)
            # the chunk's side walls (seen only through the faded chunk)
            for x, n in ((-XC, 1), (XC, -1)):
                add(nm, quad((x, BY0, z0), (x, CY0, z0), (x, CY0, z1), (x, BY0, z1), (n, 0, 0)), m)
            add(f'snxs{k}', quad((-XC, BY0, z0), (XC, BY0, z0), (XC, BY0, z1), (-XC, BY0, z1), (0, -1, 0)),
                'snowx_line' if m == 'snow_line' else 'snowx_sec')
        rect_z(f'snxt{k}', -XC, XC, BY0, CY0 + 0.06, zb, 'snowx_top')
        if k >= 1:
            for (x0, x1, y0, y1) in ((BX0, -XC, BY0, ys), (XC, BX1, BY0, ys), (BX0, -hx, ys, yn), (hx, BX1, ys, yn), (BX0, BX1, yn, BY1)):
                if x1 - x0 > 1e-4 and y1 - y0 > 1e-4:
                    rect_z(nm, x0, x1, y0, y1, za + 0.005, 'snow_sec', up=False)
        # packed against the south windows and the north glass, seen from inside
        for (x0, x1, w0, w1) in WINS:
            lo, hi = max(za, w0), min(zb, w1)
            if hi - lo > 1e-3:
                add(f'snw{k}', quad((x0, CY0 + 0.03, lo), (x1, CY0 + 0.03, lo), (x1, CY0 + 0.03, hi), (x0, CY0 + 0.03, hi), (0, 1, 0)), 'snow_in')
        lo, hi = max(za, FLOOR), zb
        if hi - lo > 1e-3:
            x0 = hwi(lo) - 0.02
            x1 = hwi(hi) - 0.02
            add(f'snn{k}', quads([[(-x0, CY1 - 0.04, lo), (x0, CY1 - 0.04, lo), (x1, CY1 - 0.04, hi), (-x1, CY1 - 0.04, hi)]], (0, -1, 0)), 'snow_in')
    # the x-ray cut's outline (dark blue edges of the chunk, shown with the x-ray)
    for P in ([(-2.35, BY0 - 0.02, 0.0), (-2.35, BY0 - 0.02, 2.45)], [(2.35, BY0 - 0.02, 0.0), (2.35, BY0 - 0.02, 2.45)],
              [(-2.35, BY0 - 0.02, 2.45), (2.35, BY0 - 0.02, 2.45)]):
        add('xedge', tube(P, 0.03, n=8), 'xedge')
    for x, n in ((-2.35, 1), (2.35, -1)):              # the cut window's side walls and its ceiling, inside the chunk
        add('xcut', quad((x, BY0, 0.0), (x, CY0, 0.0), (x, CY0, 2.45), (x, BY0, 2.45), (n, 0, 0)), 'snow_sec')
    add('xcut', quad((-2.35, BY0, 2.45), (2.35, BY0, 2.45), (2.35, CY0, 2.45), (-2.35, CY0, 2.45), (0, 0, -1)), 'snow_sec')
    # snow on the roof (winter), above the snow line
    t = 0.16
    for sg in (1, -1):
        poly = [(sg * hw(SNOW_TOP), SNOW_TOP), (sg * (hw(SNOW_TOP) + t), SNOW_TOP), (0.0, ZR * (1 + t / HW0)), (0.0, ZR)]
        prism_y('rsnow', poly, CY0 - 0.48, CY1 + 0.48, 'snow', cap='snow_sec')


PINES = [(-5.4, 4.6, 6.6), (-6.2, 1.6, 4.6), (5.5, 4.3, 7.0), (6.1, 0.9, 4.4), (4.6, 5.7, 4.2), (-4.4, 5.8, 4.0),
         (-6.1, -4.9, 3.9), (6.0, -3.4, 3.4)]
FAR_PINES = []


def pine_mesh(inst, inst_sn, x, y, h, m='pine', rng=None):
    """A low-poly pine: a trunk and four stacked cones; a snow cap on each cone (a separate piece)."""
    add(inst, tube([(x, y, -0.05), (x, y, 0.35 * h)], 0.045 * h ** 0.7, n=7), 'bark')
    r0 = 0.30 * h
    for i in range(4):
        zb = (0.14 + 0.20 * i) * h
        zt = zb + (0.42 - 0.03 * i) * h
        r = r0 * (1 - 0.2 * i)
        a0 = 0.7 * i + (rng.uniform(0, 1) if rng is not None else 0)
        add(inst, lathe([(0.0, zb - 0.04 * h), (r, zb), (r * 0.15, zt - 0.08 * h), (0.0, zt)], n=9, c=(x, y), a0=a0, a1=a0 + 2 * math.pi), m)
        # the cap: the upper 45 % of the cone, lifted a touch
        u = 0.55
        zc = zb + (zt - zb) * u
        rc = r * (1 - u) * 1.08
        add(inst_sn, lathe([(0.0, zc), (rc, zc + 0.01 * h), (rc * 0.2, zt - 0.06 * h), (0.0, zt + 0.02 * h)], n=9, c=(x, y), a0=a0,
                           a1=a0 + 2 * math.pi), 'cap')


def mountain(inst, inst_cap, cx, cy, h, r, seed):
    rng = np.random.default_rng(seed)
    na, nz = 26, 10
    angs = np.linspace(0, 2 * math.pi, na + 1)
    jag = rng.uniform(0.75, 1.2, na + 1); jag[-1] = jag[0]
    V = np.zeros((na + 1, nz + 1, 3))
    for i, a in enumerate(angs):
        for j in range(nz + 1):
            u = j / nz
            rr = r * (1 - u) ** 1.25 * jag[i] * (1 + 0.15 * math.sin(3 * a + seed))
            V[i, j] = (cx + rr * math.cos(a), cy + rr * math.sin(a), BZ - 0.5 + (h + 0.5) * u ** 0.95)
    # split the faces at the snow line
    cap_u = 0.55
    for j in range(nz):
        u = (j + 0.5) / nz
        tris = []
        for i in range(na):
            a, b, c, d = V[i, j], V[i + 1, j], V[i + 1, j + 1], V[i, j + 1]
            tris += [(a, b, c), (a, c, d)]
        P = np.array(tris)
        fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
        cen = P.mean(1) - np.array([cx, cy, 0])
        cen[:, 2] = 0
        flip = np.einsum('ij,ij->i', fn, cen) < 0
        P[flip] = P[flip][:, [0, 2, 1]]
        fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12
        N = np.repeat(fn[:, None, :], 3, 1)
        add(inst_cap if u > cap_u else inst, (P, N), 'cap' if u > cap_u else 'rock')


def build_valley():
    rng = np.random.default_rng(3)
    for k, (x, y, h) in enumerate(PINES):
        pine_mesh(f'pine{k}', f'pinesn{k}', x, y, h, rng=rng)
    # far pines round the block on the valley floor, in four groups
    for g in range(4):
        for j in range(14):
            a = rng.uniform(0, 2 * math.pi)
            d = rng.uniform(13.0, 48.0)
            x, y = d * math.cos(a), d * math.sin(a)
            if y < -8 and abs(x) < 14:                # keep the camera side open
                continue
            h = rng.uniform(4.0, 8.5)
            FAR_PINES.append((x, y, h))
            pine_mesh(f'fpine{g}', f'fpinesn{g}', x, y, h - 1.4, m='pine_far', rng=rng)
    for k, (a, d, h, r) in enumerate([(70, 150, 62, 60), (95, 125, 48, 52), (120, 160, 70, 70), (50, 170, 55, 60),
                                      (140, 135, 44, 50), (30, 140, 40, 46), (160, 165, 52, 58), (10, 180, 46, 60),
                                      (185, 150, 38, 50), (-5, 150, 34, 44)]):
        ax = math.radians(a)
        mountain('mtn', 'mtncap', d * math.cos(ax), d * math.sin(ax), h, r, k)


# ------------------------------------------------------------------------------------------- the cabin
def gable(name, y0, y1, openings, m_out, m_in, m_rev='trim'):
    """A triangular gable wall between y0 (outer, facing -y for the south) and y1, with rectangular openings."""
    edge = lambda z: max(0.0, hw(z) - 0.10)
    ztop = ZR * (1 - 0.10 / HW0)
    zs = sorted(set([-0.05, ztop] + [o[2] for o in openings] + [o[3] for o in openings]))
    south = y0 < 0
    for za, zb in zip(zs, zs[1:]):
        ea, eb = edge(za), edge(zb)
        cuts = sorted([(o[0], o[1]) for o in openings if o[2] <= za + 1e-6 and o[3] >= zb - 1e-6])
        segs, cb, ct = [], -ea, -eb
        for c0, c1 in cuts:
            segs.append([(cb, za), (c0, za), (c0, zb), (ct, zb)])
            cb = ct = c1
        segs.append([(cb, za), (ea, za), (eb, zb), (ct, zb)])
        for pg in segs:
            if pg[1][0] - pg[0][0] < 1e-4 and pg[2][0] - pg[3][0] < 1e-4:
                continue
            Q = [[(p[0], y0, p[1]) for p in pg]]
            Qi = [[(p[0], y1, p[1]) for p in pg]]
            add(name, quads(Q, (0, -1 if south else 1, 0)), m_out)
            add(name, quads(Qi, (0, 1 if south else -1, 0)), m_in)
    for (x0, x1, z0, z1) in openings:                 # reveals, sills and lintels
        add(name, quad((x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1), (1, 0, 0)), m_rev)
        add(name, quad((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1), (-1, 0, 0)), m_rev)
        add(name, quad((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), (0, 0, -1)), m_rev)
        if z0 > 0:
            add(name, quad((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (0, 0, 1)), m_rev)


def door_leaf(name, x0, x1, z0, z1, y, glass_top=False):
    """A dusty-blue door leaf (outer face at y, 0.05 thick into +y) with four raised panels on the outside and a handle
    on its west edge; the hinge is on the east edge."""
    add(name, box(x0 - 0.004, y, z0 - 0.004, x1 + 0.004, y + 0.05, z1 + 0.004), 'door')
    w, h = x1 - x0, z1 - z0
    for i in range(2):
        for j in range(2):
            px0 = x0 + 0.10 + i * (w - 0.20) / 2 + 0.03
            px1 = x0 + 0.10 + (i + 1) * (w - 0.20) / 2 - 0.03
            pz0 = z0 + 0.12 + j * (h * 0.52)
            pz1 = pz0 + h * 0.52 - 0.18 if j == 0 else z1 - 0.14
            add(name, box(px0, y - 0.012, pz0, px1, y, pz1), 'door_d')
    for yy, sg in ((y - 0.06, -1), (y + 0.11, 1)):
        add(name, tube([(x0 + 0.09, y + 0.025 + sg * 0.005, z0 + 1.02), (x0 + 0.09, yy, z0 + 1.02), (x0 + 0.23, yy, z0 + 1.02)], 0.012, n=8), 'metal')


def build_cabin():
    # floor plinth and floor
    add('cabin', box(-HW0 + 0.05, CY0 + 0.03, -0.30, HW0 - 0.05, CY1 - 0.03, FLOOR - 0.02), 'trim')
    fx = hwi(FLOOR) - 0.01
    add('cabin', quads([[(-fx, CY0 + GW, FLOOR), (fx, CY0 + GW, FLOOR), (fx, CY1 - 0.12, FLOOR), (-fx, CY1 - 0.12, FLOOR)]], (0, 0, 1)), 'floor')
    add('cabin', box(-fx, CY0 + GW, FLOOR - 0.02, fx, CY1 - 0.12, FLOOR - 0.001), 'oak_d')
    # roof slabs: outer metal, inner oak boards, white fascia ends
    zb = -0.05
    for sg in (1, -1):
        poly = [(sg * hw(zb), zb), (0.0, ZR), (0.0, ZR * (1 - RT / HW0)), (sg * hwi(zb), zb)]
        prism_y('roof', poly, CY0 - 0.40, CY1 + 0.40, ['roof', None, 'oak_in', 'trim'], cap='trim')
    add('roof', box(-0.09, CY0 - 0.42, ZR - 0.10, 0.09, CY1 + 0.42, ZR + 0.06), 'trim')           # ridge cap
    # the south gable: front door, two windows, the high door, the small high window
    gable('gable_s', CY0, CY0 + GW, [FD, HD, HWIN] + WINS, 'wall_ext', 'wall_in')
    # the north gable: glass from the floor to the ridge, with slim oak mullions and transoms
    yg = CY1 - 0.10
    for z0, z1 in ((FLOOR, 2.4), (2.4, 4.8), (4.8, ZR * (1 - 0.10 / HW0))):
        e0, e1 = hwi(z0) - 0.02, hwi(z1) - 0.02
        add('nglass', quads([[(-e0, yg, z0), (e0, yg, z0), (max(e1, 0), yg, z1), (-max(e1, 0), yg, z1)]], (0, -1, 0)), 'glass')
    for z in (FLOOR, 2.4, 4.8):
        e = hwi(z) - 0.02
        add('cabin', box(-e, yg - 0.06, z - 0.03, e, yg + 0.03, z + 0.03), 'oak')
    for x in (-1.2, 0.0, 1.2):
        ztop = z_at_inner(abs(x) + 0.02)
        add('cabin', box(x - 0.03, yg - 0.06, FLOOR, x + 0.03, yg + 0.03, ztop), 'oak')
    # frames and glass in the south openings
    for (x0, x1, z0, z1) in WINS + [HWIN]:
        add('glass_s', quad((x0, CY0 + 0.10, z0), (x1, CY0 + 0.10, z0), (x1, CY0 + 0.10, z1), (x0, CY0 + 0.10, z1), (0, -1, 0)), 'glass')
        e = 0.004
        for (a, b, c, d) in ((x0 + e, x0 + 0.05, z0 + e, z1 - e), (x1 - 0.05, x1 - e, z0 + e, z1 - e), (x0 + 0.05, x1 - 0.05, z0 + e, z0 + 0.05),
                             (x0 + 0.05, x1 - 0.05, z1 - 0.05, z1 - e)):
            add('cabin', box(a, CY0 + 0.07, c, b, CY0 + 0.12, d), 'trim')
        if (x0, x1, z0, z1) != HWIN:                   # a pale stone sill inside
            add('cabin', box(x0 - 0.06, CY0 + 0.12, z0 - 0.04, x1 + 0.06, CY0 + GW + 0.06, z0), 'stone')
    for (x0, x1, z0, z1) in (FD, HD):                 # door frames (white), proud of both faces of the wall
        for ya, yb in ((CY0 - 0.018, CY0 - 0.001), (CY0 + GW + 0.001, CY0 + GW + 0.018)):
            add('cabin', box(x0 - 0.07, ya, z0, x0 - 0.002, yb, z1 + 0.07), 'trim')
            add('cabin', box(x1 + 0.002, ya, z0, x1 + 0.07, yb, z1 + 0.07), 'trim')
            add('cabin', box(x0 - 0.002, ya, z1 + 0.002, x1 + 0.002, yb, z1 + 0.07), 'trim')
    door_leaf('fdoor', FD[0], FD[1], FD[2], FD[3], CY0 + 0.03)
    door_leaf('hdoor', HD[0], HD[1], HD[2], HD[3], CY0 + 0.03)
    # the blind in the small high window (slatted sun onto the loft)
    x0, x1, z0, z1 = HWIN
    for z in np.arange(z0 + 0.05, z1 - 0.02, 0.06):
        P, N = box(x0 + 0.02, -0.0025, -0.025, x1 - 0.02, 0.0025, 0.025)
        add('blind', xform((P, N), T(0, CY0 + GW + 0.04, z) @ R('x', math.radians(35))), 'blind')
    add('blind', box(x0 - 0.02, CY0 + GW + 0.01, z1 - 0.02, x1 + 0.02, CY0 + GW + 0.08, z1 + 0.03), 'trim')
    # the loft: a floor slab (trapezoid section), an oak rail with a gap for the ladder
    prism_y('loft', [(-(hwi(LZ - 0.2) - 0.012), LZ - 0.2), (hwi(LZ - 0.2) - 0.012, LZ - 0.2), (hwi(LZ) - 0.012, LZ), (-(hwi(LZ) - 0.012), LZ)],
            CY0 + GW, LY1, ['oak_d', 'oak_d', 'floor', 'oak_d'], cap='oak_d')
    ex = hwi(LZ) - 0.05
    for xa, xb in ((-ex, LAD_X - 0.36), (LAD_X + 0.36, ex)):
        if xb - xa < 0.05:
            continue
        add('loft', box(xa, LY1 - 0.05, LZ + 0.86, xb, LY1 + 0.02, LZ + 0.92), 'oak')
        add('loft', box(xa, LY1 - 0.04, LZ + 0.40, xb, LY1 + 0.01, LZ + 0.44), 'oak')
        for x in np.linspace(xa + 0.03, xb - 0.03, max(2, int((xb - xa) / 0.5) + 1)):
            add('loft', box(x - 0.025, LY1 - 0.05, LZ, x + 0.025, LY1 + 0.0, LZ + 0.86), 'oak')
    # the ladder (oak rails and round rungs, leaning on the loft edge)
    def ly(z):
        return LAD_Y0 + (LAD_Y1 - LAD_Y0) * (z - FLOOR) / (LZ - FLOOR)
    ztop = LZ + 0.95
    for sg in (-1, 1):
        xr = LAD_X + sg * 0.23
        add('ladder', tube([(xr, ly(FLOOR), FLOOR), (xr, ly(ztop), ztop)], 0.028, n=8), 'oak')
    for z in RUNGS:
        add('ladder', tube([(LAD_X - 0.23, ly(z), z), (LAD_X + 0.23, ly(z), z)], 0.018, n=8), 'oak_d')


def build_interior():
    rng = np.random.default_rng(7)
    yw = CY0 + GW                                   # the south wall's inner face
    # --- west of the door: the boot bench (4 x 2 cubbies) under the west window
    bx0, bx1, by1, bz1 = -2.72, -0.66, yw + 0.38, 1.02
    add('bench_w', box(bx0, yw, FLOOR, bx1, by1, FLOOR + 0.04), 'oak_d')
    add('bench_w', box(bx0, yw, bz1 - 0.04, bx1 + 0.03, by1 + 0.03, bz1), 'oak')
    xs = np.linspace(bx0, bx1, 5)
    zm = FLOOR + 0.42
    for x in xs:
        add('bench_w', box(x - 0.012, yw + 0.014, FLOOR + 0.04, x + 0.012, by1, zm - 0.014), 'oak')
        add('bench_w', box(x - 0.012, yw + 0.014, zm + 0.014, x + 0.012, by1, bz1 - 0.04), 'oak')
    add('bench_w', box(bx0 + 0.013, yw + 0.014, zm - 0.012, bx1 - 0.013, by1, zm + 0.012), 'oak')
    add('bench_w', box(bx0, yw, FLOOR, bx1, yw + 0.012, bz1), 'oak')
    # --- east of the door: the hat and glove bench under the east window
    ex0, ex1 = 0.66, 2.72
    add('bench_e', box(ex0, yw, FLOOR, ex1, by1, FLOOR + 0.04), 'oak_d')
    add('bench_e', box(ex0 - 0.03, yw, bz1 - 0.04, ex1, by1 + 0.03, bz1), 'oak')
    exs = np.linspace(ex0, ex1, 5)
    for x in exs:
        add('bench_e', box(x - 0.012, yw + 0.014, FLOOR + 0.04, x + 0.012, by1, zm - 0.014), 'oak')
        add('bench_e', box(x - 0.012, yw + 0.014, zm + 0.014, x + 0.012, by1, bz1 - 0.04), 'oak')
    add('bench_e', box(ex0 + 0.013, yw + 0.014, zm - 0.012, ex1 - 0.013, by1, zm + 0.012), 'oak')
    add('bench_e', box(ex0, yw, FLOOR, ex1, yw + 0.012, bz1), 'oak')
    # hooks between the windows and the door
    for x in (-0.95, 0.95):
        add('hooks', box(x - 0.16, yw, 1.86, x + 0.16, yw + 0.025, 1.93), 'oak')
        add('hooks', tube([(x, yw + 0.02, 1.89), (x, yw + 0.09, 1.89), (x, yw + 0.11, 1.93)], 0.011, n=6), 'metal')
    # --- the ski rack on the east slope, the sled on the west slope (mounted along the slope)
    th = math.atan2(ZR, HW0)
    for sg, nm in ((1, 'skirack'), (-1, 'sledrack')):
        for y in ((-2.95, -1.05) if sg > 0 else (-2.65, -1.35)):
            for zz in (0.75, 1.85):
                x = sg * (hwi(zz) - 0.015)
                add(nm, box(x - 0.015, y - 0.02, zz - 0.02, x + 0.015, y + 0.02, zz + 0.02), 'oak')
        rail_y = (-2.95, -1.05) if sg > 0 else (-2.65, -1.35)
        for zz in (0.75, 1.85):
            x = sg * (hwi(zz) - 0.04)
            add(nm, tube([(x, rail_y[0], zz), (x, rail_y[1], zz)], 0.016, n=8), 'oak_d')
    # --- the log store built into the east knee wall, by the stove
    lx0, ly0, ly1, lz1 = 1.95, 1.05, 2.45, 1.10
    add('logstore', box(lx0, ly0, FLOOR, hwi(FLOOR) - 0.02, ly0 + 0.04, lz1), 'oak')
    add('logstore', box(lx0, ly1 - 0.04, FLOOR, hwi(FLOOR) - 0.02, ly1, lz1), 'oak')
    add('logstore', box(lx0, ly0, FLOOR, hwi(FLOOR) - 0.02, ly1, FLOOR + 0.04), 'oak_d')
    add('logstore', box(lx0, ly0, lz1 - 0.04, hwi(lz1) - 0.02, ly1, lz1), 'oak')
    # --- the stove on a stone hearth, its flue up through the roof
    sx, sy = 1.55, 2.95
    add('stove', box(sx - 0.55, sy - 0.55, FLOOR, sx + 0.55, sy + 0.55, FLOOR + 0.06), 'stone')
    add('stove', rbox((sx, sy, FLOOR + 0.40), (0.52, 0.46, 0.68), 0.05), 'stove')
    add('stove', box(sx - 0.17, sy - 0.235, FLOOR + 0.24, sx + 0.17, sy - 0.225, FLOOR + 0.52), 'stove_glow')
    add('stove', tube([(sx, sy, FLOOR + 0.74), (sx, sy, 4.3)], 0.075, n=14), 'stove')
    # --- the sofa on the west side facing east, with a dusty-blue throw; the rug and a low table
    sx0, sx1, sy0, sy1 = -2.55, -1.70, 0.55, 2.65
    add('sofa', rbox((0.5 * (sx0 + sx1), 0.5 * (sy0 + sy1), FLOOR + 0.24), (sx1 - sx0, sy1 - sy0, 0.30), 0.05), 'sofa')
    for k in range(2):
        ya = sy0 + 0.17 + k * 0.90
        add('sofa', rbox((sx0 + 0.47, ya + 0.45, FLOOR + 0.45), (0.66, 0.88, 0.15), 0.06), 'sofa')
        add('sofa', rbox((sx0 + 0.12, ya + 0.45, FLOOR + 0.66), (0.20, 0.86, 0.40), 0.08), 'sofa')
    for sy in (sy0 + 0.08, sy1 - 0.08):
        add('sofa', rbox((0.5 * (sx0 + sx1), sy, FLOOR + 0.40), (sx1 - sx0, 0.16, 0.34), 0.06), 'sofa')
    add('sofa', rbox((sx0 + 0.22, sy1 - 0.42, FLOOR + 0.74), (0.14, 0.40, 0.36), 0.08), 'cush_s')
    add('sofa', rbox((sx0 + 0.22, sy0 + 0.45, FLOOR + 0.72), (0.14, 0.38, 0.34), 0.08), 'cush_b')
    add('sofa', rbox((sx0 + 0.40, sy0 + 1.05, FLOOR + 0.535), (0.70, 0.62, 0.035), 0.015), 'throw')
    add('sofa', rbox((sx1 - 0.02, sy0 + 1.05, FLOOR + 0.36), (0.03, 0.62, 0.34), 0.012), 'throw')
    add('rug', box(-1.45, 0.45, FLOOR, 0.95, 2.85, FLOOR + 0.012), 'rug')
    add('table', box(-1.15, 1.15, FLOOR + 0.36, -0.15, 2.05, FLOOR + 0.40), 'stone')
    for x, y in ((-1.08, 1.22), (-0.22, 1.22), (-1.08, 1.98), (-0.22, 1.98)):
        add('table', box(x - 0.025, y - 0.025, FLOOR + 0.012, x + 0.025, y + 0.025, FLOOR + 0.36), 'oak')
    # --- the west knee bench: baskets with folded blankets
    add('kneebench', box(-hwi(FLOOR) + 0.02, -3.35, FLOOR, -2.40, -1.0, FLOOR + 0.04), 'oak_d')
    add('kneebench', box(-hwi(0.60) + 0.02, -3.35, 0.56, -2.40, -1.0, 0.60), 'oak')
    for y in (-3.35, -2.17, -1.0):
        add('kneebench', box(-hwi(FLOOR) + 0.02, y - 0.015, FLOOR, -2.40, y + 0.015, 0.56), 'oak')
    # --- loft: east under-eave drawers (fronts face west), west open cubbies
    dz0, dz1 = LZ, LZ + 0.52
    add('loftdr', box(1.02, CY0 + GW + 0.02, dz0, 1.56, LY1 - 0.08, dz0 + 0.03), 'oak_d')
    add('loftdr', box(1.02, CY0 + GW + 0.02, dz1 - 0.03, 1.56, LY1 - 0.08, dz1), 'oak')
    add('loftdr', box(1.50, CY0 + GW + 0.02, dz0, 1.56, LY1 - 0.08, dz1), 'oak')
    add('loftcub', box(-1.56, CY0 + GW + 0.02, dz0, -1.02, LY1 - 0.08, dz0 + 0.03), 'oak_d')
    add('loftcub', box(-1.56, CY0 + GW + 0.02, dz1 - 0.03, -1.02, LY1 - 0.08, dz1), 'oak')
    add('loftcub', box(-1.56, CY0 + GW + 0.02, dz0, -1.50, LY1 - 0.08, dz1), 'oak')
    for y in np.linspace(CY0 + GW + 0.02, LY1 - 0.08, 4):
        add('loftdr', box(1.02, y - 0.012, dz0 + 0.031, 1.499, y + 0.012, dz1 - 0.031), 'oak')
        add('loftcub', box(-1.499, y - 0.012, dz0 + 0.031, -1.02, y + 0.012, dz1 - 0.031), 'oak')
    # a pendant lamp over the rug and a lantern glow by the sofa (soft, near-white)
    add('lamp', tube([(-0.35, 1.6, z_at_inner(0.35) - 0.02), (-0.35, 1.6, 2.35)], 0.006, n=6), 'metal')
    add('lamp', lathe([(0.02, 2.35), (0.20, 2.18), (0.21, 2.17)], n=20, c=(-0.35, 1.6)), 'oak')


# ------------------------------------------------------------------------------------------- storage contents (pop in)
STORE = []                                        # (piece, t_pop, kind, pitch)


def build_storage():
    rng = np.random.default_rng(11)
    yw = CY0 + GW
    # boots: 4 pairs in the west bench's lower row
    xs = np.linspace(-2.72, -0.66, 5)
    boot_cols = [('c_navy', 'c_oat'), ('c_sage', 'c_white'), ('c_coral', 'c_oat'), ('c_grey', 'c_white')]
    for i in range(4):
        nm = f'boots{i}'
        cx = 0.5 * (xs[i] + xs[i + 1])
        cm, cuff = boot_cols[i]
        for dx in (-0.075, 0.075):
            x = cx + dx
            add(nm, rbox((x, yw + 0.20, FLOOR + 0.045 + 0.02), (0.10, 0.27, 0.05), 0.02), 'ski_base')          # sole
            add(nm, rbox((x, yw + 0.22, FLOOR + 0.11), (0.095, 0.22, 0.10), 0.04), cm)                        # foot
            add(nm, rbox((x, yw + 0.13, FLOOR + 0.22), (0.095, 0.11, 0.24), 0.04), cm)                        # shaft
            add(nm, rbox((x, yw + 0.13, FLOOR + 0.345), (0.105, 0.12, 0.05), 0.02), cuff)                     # cuff
        STORE.append((nm, None, 'boots', i))
    # hats and gloves: knit hats and rolled gloves in the west bench's upper row, baskets of them in the east bench
    hat_cols = ['c_butter', 'c_blue', 'c_sage', 'c_white']
    zu = FLOOR + 0.42 + 0.012
    for i in range(4):
        nm = f'hats{i}'
        cx = 0.5 * (xs[i] + xs[i + 1])
        m = hat_cols[i]
        add(nm, lathe([(0.0, zu), (0.11, zu), (0.115, zu + 0.05), (0.10, zu + 0.13), (0.06, zu + 0.19), (0.0, zu + 0.205)], n=16, c=(cx - 0.08, yw + 0.19)), m)
        add(nm, ellipsoid((cx - 0.08, yw + 0.19, zu + 0.24), (0.045, 0.045, 0.045), 8), 'c_white' if m != 'c_white' else 'c_coral')
        add(nm, rbox((cx + 0.11, yw + 0.17, zu + 0.045), (0.11, 0.17, 0.08), 0.035), ['c_coral', 'c_white', 'c_butter', 'c_blue'][i])
        add(nm, rbox((cx + 0.11, yw + 0.19, zu + 0.115), (0.10, 0.16, 0.07), 0.03), ['c_oat', 'c_sage', 'c_grey', 'c_sage'][i])
        STORE.append((nm, None, 'hats', i))
    exs = np.linspace(0.66, 2.72, 5)
    for i in range(4):
        for row, z0 in ((0, FLOOR + 0.045), (1, zu)):
            nm = f'bask{i}_{row}'
            cx = 0.5 * (exs[i] + exs[i + 1])
            add(nm, rbox((cx, yw + 0.19, z0 + 0.15), (0.42, 0.32, 0.30), 0.03), ['c_sage', 'c_blue', 'c_butter', 'c_white', 'c_blue', 'c_sage', 'c_white', 'c_butter'][i + 4 * row])
            cols = [['c_white', 'c_butter', 'c_blue'], ['c_butter', 'c_white', 'c_sage'], ['c_blue', 'c_coral', 'c_white'], ['c_sage', 'c_white', 'c_blue']][(i + row) % 4]
            for j, m in enumerate(cols):                   # rolled scarves and gloves peeking over the rim
                add(nm, tube([(cx - 0.15 + 0.15 * j, yw + 0.10, z0 + 0.31), (cx - 0.15 + 0.15 * j, yw + 0.28, z0 + 0.31)], 0.055, n=10), m)
            STORE.append((nm, None, 'bask', i + 4 * row))
    # jackets on the hooks
    if kp is not None:
        kp.tee('jacket0', -0.95, yw + 0.08, 1.93, (110, 138, 166), axis='x', length=0.78, width=0.50, print_='check', seed=2)
        kp.tee('jacket1', 0.95, yw + 0.08, 1.93, (238, 208, 122), axis='x', length=0.74, width=0.48)
    else:
        for i, x in enumerate((-0.95, 0.95)):
            add(f'jacket{i}', rbox((x, yw + 0.10, 1.50), (0.46, 0.06, 0.74), 0.04), ['c_blue', 'c_butter'][i])
    STORE.append(('jacket0', None, 'jacket', 0)); STORE.append(('jacket1', None, 'jacket', 1))
    # skis on the east slope (three pairs), along the slope
    th = math.atan2(ZR, HW0)
    ski_cols = [('c_sage', 'c_white'), ('c_white', 'c_blue'), ('c_butter', 'c_white'), ('c_blue', 'c_white'), ('c_coral', 'c_white')]
    for i, y in enumerate((-2.78, -2.38, -1.98, -1.58, -1.18)):
        nm = f'ski{i}'
        a, b = ski_cols[i]
        for dy, m in ((-0.05, a), (0.05, a)):
            z0, z1 = 0.42, 2.18
            x0, x1 = hwi(z0) - 0.075, hwi(z1) - 0.075
            L = math.hypot(x1 - x0, z1 - z0)
            c = np.array([(x0 + x1) / 2, y + dy, (z0 + z1) / 2])
            M = T(*c) @ R('y', -(math.pi / 2 - th))
            add(nm, xform(rbox((0, 0, 0), (0.03, 0.085, L), 0.012), M), m)
            add(nm, xform(rbox((0.0, 0, L * 0.5 - 0.06), (0.05, 0.085, 0.12), 0.02), M @ R('y', 0.35)), m)        # tip
            add(nm, xform(rbox((-0.02, 0, -0.05), (0.02, 0.09, 0.22), 0.01), M), b)                                # binding
        STORE.append((nm, None, 'ski', i))
    # the sled on the west slope
    nm = 'sled'
    z0, z1 = 0.95, 1.95
    x0, x1 = -(hwi(z0) - 0.09), -(hwi(z1) - 0.09)
    L = math.hypot(x1 - x0, z1 - z0)
    c = np.array([(x0 + x1) / 2, -2.0, (z0 + z1) / 2])
    M = T(*c) @ R('y', (math.pi / 2 - th))
    for dy in (-0.26, 0.26):
        add(nm, xform(tube([(0, dy, -L / 2), (0, dy, L / 2 - 0.1), (0.08, dy, L / 2 + 0.02)], 0.016, n=8), M), 'metal')
    for k in range(5):
        add(nm, xform(box(-0.05, -0.30, -L / 2 + 0.08 + k * (L - 0.2) / 4 - 0.05, -0.03, 0.30, -L / 2 + 0.08 + k * (L - 0.2) / 4 + 0.05), M), 'sled')
    add(nm, xform(rbox((-0.07, 0, 0.0), (0.03, 0.50, 0.40), 0.01), M), 'c_coral')
    STORE.append((nm, None, 'sled', 0))
    # birch logs in the log store (four rows, popping in a cascade)
    k = 0
    for row in range(4):
        z = FLOOR + 0.05 + 0.115 + row * 0.215
        xr = hwi(z + 0.1) - 0.04
        nlog = int((xr - 2.00) / 0.225)
        for j in range(nlog):
            x = 2.00 + 0.115 + j * 0.225 + (0.05 if row % 2 else 0.0)
            if x > xr - 0.10:
                continue
            nm = f'log{k}'
            r = 0.095 + 0.012 * rng.uniform(-1, 1)
            add(nm, tube([(x, 1.10, z), (x, 2.40, z)], r, n=12, caps=False), 'birch')
            for yy, n in ((1.10, -1), (2.40, 1)):
                a = np.linspace(0, 2 * math.pi, 13)
                tris = [((x, yy, z), (x + r * math.cos(p), yy, z + r * math.sin(p)), (x + r * math.cos(q), yy, z + r * math.sin(q))) for p, q in zip(a, a[1:])]
                add(nm, oriented((np.array(tris), None), (0, n, 0)), 'birch_end')
            STORE.append((nm, None, 'log', k)); k += 1
    # folded blankets in the west knee baskets
    for i, (y0, y1) in enumerate(((-3.35, -2.17), (-2.17, -1.0))):
        nm = f'knee{i}'
        cy = 0.5 * (y0 + y1)
        add(nm, rbox((-2.62, cy, FLOOR + 0.20), (0.34, 1.0, 0.36), 0.04), 'c_blue' if i == 0 else 'c_sage')
        if kp is not None:
            kp.folded(nm, -2.62, cy, FLOOR + 0.30, (0.30, 0.90, 0.07), [SAGE, WHITE, DUSTY] if i == 0 else [BUTTER, (222, 208, 184), SAGE], 3, rng, axis='y')
        STORE.append((nm, None, 'knee', i))
    # loft drawers (three, on the east) and their contents ride them
    ys = np.linspace(CY0 + GW + 0.02, LY1 - 0.08, 4)
    dz0, dz1 = LZ + 0.03, LZ + 0.49
    for i in range(3):
        nm = f'dr{i}'
        ya, yb = ys[i] + 0.016, ys[i + 1] - 0.016
        add(nm, box(1.03, ya, dz0 + 0.01, 1.055, yb, dz1 - 0.01), 'oak')                              # front
        add(nm, box(1.055, ya + 0.01, dz0 + 0.01, 1.49, ya + 0.025, dz1 - 0.12), 'wall_in')
        add(nm, box(1.055, yb - 0.025, dz0 + 0.01, 1.49, yb - 0.01, dz1 - 0.12), 'wall_in')
        add(nm, box(1.055, ya + 0.01, dz0 + 0.01, 1.49, yb - 0.01, dz0 + 0.025), 'wall_in')
        add(nm, box(1.03 - 0.025, 0.5 * (ya + yb) - 0.10, dz1 - 0.13, 1.03, 0.5 * (ya + yb) + 0.10, dz1 - 0.10), 'oak_d')   # pull
        cols = [[(108, 156, 118), WHITE, (86, 126, 176), (232, 196, 92)], [(232, 196, 92), (86, 126, 176), WHITE, (108, 156, 118)],
                [(86, 126, 176), (232, 196, 92), (108, 156, 118), (226, 124, 100)]][i]
        if kp is not None:
            for j in range(2):
                kp.folded(nm, 1.15 + 0.20 * j, 0.5 * (ya + yb), dz0 + 0.025, (0.18, yb - ya - 0.08, 0.06), cols[j::2] + cols[::-1], 6, rng, axis='y',
                          prints=['stripes', None, 'dots', None, 'check', None][j::1] if (i + j) % 2 == 0 else [None, 'stripes', None, 'dots', None, 'check'])
        else:
            add(nm, box(1.08, ya + 0.04, dz0 + 0.03, 1.46, yb - 0.04, dz0 + 0.24), 'c_sage')
        STORE.append((nm, None, 'drawer', i))
    # loft cubbies on the west: board games, folded blankets, a basket of socks
    for i in range(3):
        nm = f'cub{i}'
        ya, yb = ys[i] + 0.02, ys[i + 1] - 0.02
        cy = 0.5 * (ya + yb)
        if i == 0 and kp is not None:
            for j, (pr, pal) in enumerate((('geo', 'pastel'), ('dots', 'fresh'), ('stripes', 'berry'), ('check', 'pastel'))):
                kp.boxed(nm, (-1.28, cy, LZ + 0.03 + 0.065 * j), (0.40, yb - ya - 0.10, 0.06), pr, pal, j)
        elif i == 1 and kp is not None:
            kp.folded(nm, -1.28, cy, LZ + 0.03, (0.40, yb - ya - 0.12, 0.08), [DUSTY, WHITE, SAGE, BUTTER], 5, rng, axis='x')
        elif kp is not None:
            fills = ['pasta', 'beans', 'candy', 'lentils', 'rice', 'coffee']
            for j in range(6):
                kp.jar(nm, (-1.44 + 0.16 * (j % 3), ya + 0.12 + 0.25 * (j // 3), LZ + 0.03), 0.055, 0.20, fills[j])
        else:
            add(nm, rbox((-1.28, cy, LZ + 0.18), (0.40, yb - ya - 0.10, 0.30), 0.03), 'c_sage')
        STORE.append((nm, None, 'cub', i))


# ------------------------------------------------------------------------------------------- fx pieces
N_FLAKE = 170
N_PUFF = 26
N_FP = 26                                         # footprints per walk
N_CRUMB = 10


def build_fx():
    for k in range(N_FLAKE):
        if BLENDER_RUN:
            card(f'flk{k}', 'flake', 1.0)
        else:
            add(f'flk{k}', ellipsoid((0, 0, 0), (0.03, 0.03, 0.03), 5), 'flake')
    for k in range(N_PUFF):
        if BLENDER_RUN:
            card(f'puf{k}', 'puff', 1.0)
        else:
            add(f'puf{k}', ellipsoid((0, 0, 0), (0.5, 0.05, 0.5), 8), 'puff')
    for w in ('a', 'b'):
        for k in range(N_FP):
            disc_z(f'fp{w}{k}', 0.0, 0.0, 0.0, 0.085, 0.17, 'fprint', 14)
    for k in range(N_CRUMB):
        add(f'crm{k}', ellipsoid((0, 0, 0), (0.05, 0.05, 0.04), 7), 'snow')
    # the ghost stair (summer, the wrong way) and the ghost balcony
    nst = 10
    for i in range(nst):
        z1 = (i + 1) * SNOW_TOP / nst
        y1 = CY0 - 0.25 - (nst - 1 - i) * 0.30
        add('gstair', box(-0.50, y1 - 0.30, z1 - 0.06, 0.50, y1, z1), 'ghost')
    for sg in (-1, 1):
        add('gstair', tube([(sg * 0.52, CY0 - 0.25 - nst * 0.30, 1.0), (sg * 0.52, CY0 - 0.25, SNOW_TOP + 0.95)], 0.025, n=6), 'ghost')
    add('gbalc', box(-1.10, CY0 - 1.25, SNOW_TOP - 0.10, 1.10, CY0 - 0.02, SNOW_TOP), 'ghost')
    add('gbalc', box(-1.10, CY0 - 1.25, SNOW_TOP + 0.88, 1.10, CY0 - 1.19, SNOW_TOP + 0.94), 'ghost')
    for x in np.linspace(-1.05, 1.05, 8):
        add('gbalc', box(x - 0.02, CY0 - 1.24, SNOW_TOP, x + 0.02, CY0 - 1.20, SNOW_TOP + 0.88), 'ghost')
    for sg in (-1, 1):
        add('gbalc', box(sg * 1.10 - 0.03, CY0 - 1.25, SNOW_TOP, sg * 1.10 + 0.03, CY0 - 0.02, SNOW_TOP + 0.94), 'ghost')


LOOK = dict(skin=(226, 186, 160), top=(84, 124, 112), bottom=(72, 80, 96), shoes=(112, 84, 64), sole=(60, 56, 52),
            hair=(92, 64, 44), hair_style='short', sleeves='long')
LOOK['sole'] = (126, 116, 104)
MAN = None


def build():
    global MAN
    materials()
    build_block()
    build_snow()
    build_valley()
    build_cabin()
    build_interior()
    build_storage()
    build_fx()
    if not BLENDER_RUN:
        for bb in (box(-600, 800, -40, 600, 802, 400), box(-600, -802, -40, 600, -800, 400), box(-802, -800, -40, -800, 800, 400),
                   box(800, -800, -40, 802, 800, 400), box(-800, -800, 398, 800, 800, 400)):
            add('skybox', bb, 'sky')
    add('_t', (np.array([[[0, 0, -60.0], [0.001, 0, -60.0], [0, 0.001, -60.0]]]), np.array([[[0, 0, 1.0]] * 3])), 'base')
    MAN = fg.Person('man', 'man', look=LOOK).build('stand', at=(0.0, CY0 + 0.6, 180.0), floor=LZ)
    if ph is not None and KIT:
        kit_looks()
        ph.model('plant0', 'potted_plant_04', at=(-1.05, 3.45, FLOOR), height=1.05, yaw=20, proxy_mat='pine')
        ph.model('lantern', 'Lantern_01', at=(-1.30, -1.95, LZ + 0.52), height=0.30, yaw=15, proxy_mat='metal')
        ph.model('bowl', 'wooden_bowl_01', at=(-0.62, 1.60, FLOOR + 0.40), height=0.08, yaw=0, proxy_mat='oak')
        for k, (x, y) in enumerate(((-0.66, 1.58), (-0.58, 1.64), (-0.62, 1.53))):
            ph.model(f'apple{k}', 'food_apple_01', at=(x, y, FLOOR + 0.43), height=0.07, yaw=40 * k, proxy_mat='c_coral')
        ph.model('vase', 'ceramic_vase_01', at=(-0.95, 1.85, FLOOR + 0.40), height=0.22, yaw=0, proxy_mat='c_white')
        ph.model('stool', 'folding_wooden_stool', at=(0.45, 2.55, FLOOR), height=0.44, yaw=30, proxy_mat='oak')
        ph.model('wbask', 'wicker_basket_01', at=(2.35, 3.35, FLOOR), height=0.34, yaw=10, proxy_mat='basket')
        ph.credits(HERE)


# ------------------------------------------------------------------------------------------- beat sheet (seconds)
VO = [(0.08, 3.43), (3.65, 8.68), (8.90, 13.26), (13.48, 17.68), (17.90, 21.44), (21.66, 26.23), (26.45, 30.37),
      (30.84, 34.30), (34.52, 38.95)]
REWIND = 3.52                                     # the cut to summer
HDOOR_SUMMER = (4.00, 4.55)                       # he opens the high door onto thin air
GSTAIR = (5.40, 6.00)                             # the ghost stair pops in, flickers, fails
GBALC = (6.15, 6.95)                              # the ghost balcony pops in, fails
WINTER = (11.35, 12.20)                           # the season flips: first snow
FLAKES = (10.95, 17.90)
LAYER_T = [None, 13.72, 14.32, 14.92, 15.70, 16.95]   # each storm layer lands (layer 0 rises with the flip)
XRAY = (17.95, 18.55)                             # the chunk in front of the south gable fades
XRAY_OFF = (21.35, 21.55)
XRAY2 = (30.62, 31.00)                            # ... and on again from the payoff to the end (door below, door above)
PUSH_T = (19.82, 20.92)                           # he pushes the buried door (two shoves)
CLIMB = (22.35, 24.95)
HDOOR_OPEN = (27.25, 27.95)                       # he opens the high door from inside
PAYOFF = 30.84
WALK_OUT = (30.95, 34.40)


def store_time(kind, i):
    """When each storage piece pops in (in the order the narration names them)."""
    base = dict(boots=23.40, hats=23.55, bask=22.88, ski=24.00, sled=24.30, jacket=22.95, log=0.0, knee=23.05,
                drawer=24.85, cub=26.45)
    step = dict(boots=0.07, hats=0.07, bask=0.035, ski=0.09, sled=0.0, jacket=0.10, log=0.045, knee=0.10, drawer=0.24, cub=0.14)
    if kind in ('boots', 'hats'):                  # from the door outward: the nearest cubbies pop first
        i = 3 - i
    return base[kind] + step[kind] * i


# ------------------------------------------------------------------------------------------- camera
def P_(x, y, z, yaw, pitch, vf=60.0):
    return dict(pos=(x, y, z), yaw=yaw, pitch=pitch, vf=vf)


def look(x, y, z, tx, ty, tz, vf=60.0):
    dx, dy, dz = tx - x, ty - y, tz - z
    return P_(x, y, z, math.degrees(math.atan2(dx, dy)), math.degrees(math.atan2(dz, math.hypot(dx, dy))), vf)


# (t0, t1, (start, end), hard cut into this station)
ST = [
    (0.00, 1.10, (look(-1.25, -7.15, 2.45, 0.05, CY0, 3.05, 70), look(-2.05, -8.95, 2.65, 0.05, CY0, 2.80, 60)), False),    # 0 hook: outside, low on the snow, door bursts at the lens
    (1.10, 2.05, (look(-2.05, -4.65, 4.80, 0.40, -5.45, 3.55, 58), look(-2.45, -4.85, 5.00, 0.60, -5.85, 3.5, 58)), True),  # 1 behind him on the snow
    (2.05, 3.52, (look(5.2, -11.0, 5.4, 0.0, -2.6, 2.5, 52), look(7.4, -14.6, 7.2, 0.0, -2.2, 2.2, 52)), True),             # 2 pull back: buried, in section
    (3.52, 4.45, (look(-2.4, -8.6, 0.75, 0.0, CY0, 3.6, 58), look(-2.0, -7.9, 0.72, 0.0, CY0, 3.7, 56)), True),             # 3 summer: the door opens onto air
    (4.45, 5.25, (look(2.6, -9.6, 1.6, 0.0, CY0, 3.2, 54), look(2.2, -9.0, 1.5, 0.0, CY0, 3.4, 52)), True),                 # 3b he looks out, 3 m up
    (5.25, 6.05, (look(4.6, -9.8, 2.2, 0.0, -5.2, 1.7, 54), look(4.0, -9.4, 2.0, 0.0, -5.2, 1.6, 54)), True),               # 4 the ghost stair fails
    (6.05, 7.05, (look(-4.4, -9.2, 2.6, 0.0, -4.6, 2.6, 52), look(-3.8, -9.6, 2.4, 0.0, -4.6, 2.6, 52)), True),             # 5 the ghost balcony fails
    (7.05, 8.80, (look(1.3, -5.6, 0.65, 0.0, CY0, 4.2, 62), look(0.6, -5.3, 0.9, 0.0, CY0, 4.3, 56)), True),                # 6 thin air: up at the open door
    (8.80, 11.15, (look(3.0, -11.5, 3.0, 0.0, -1.0, 3.0, 50), look(16.0, -36.0, 17.0, 0.0, 20.0, 8.0, 50)), True),          # 7 crane up and out: the valley
    (11.15, 12.30, (look(-17.0, -24.0, 9.5, 0.0, 0.0, 1.5, 44), look(-15.0, -25.0, 8.6, 0.3, 0.0, 1.6, 44)), True),         # 8 winter comes
    (12.30, 13.40, (look(6.5, -9.5, 2.2, 0.0, -2.0, 3.6, 56), look(5.6, -9.9, 2.6, 0.0, -2.0, 3.8, 56)), True),             # 8b snow on the roof and pines, low
    (13.40, 15.30, (look(15.5, -17.5, 7.6, 0.0, -1.0, 1.4, 46), look(13.5, -15.8, 6.6, 0.0, -1.0, 1.5, 46)), True),          # 9 storm: the whole block, SE 3/4
    (15.30, 17.80, (look(-11.5, -17.5, 5.2, 0.0, -1.5, 1.7, 46), look(-6.6, -12.0, 3.6, 0.0, -3.0, 2.0, 46)), True),        # 10 storm: SW 3/4, to the sill
    (17.80, 19.55, (look(-2.6, -13.6, 3.0, 0.0, CY0, 2.2, 46), look(-1.8, -12.0, 2.6, 0.0, CY0, 2.0, 46)), True),            # 11 x-ray: the buried front door
    (19.55, 20.15, (look(-1.35, -1.55, 1.55, 0.05, CY0, 1.15, 60), look(-1.20, -1.80, 1.50, 0.05, CY0, 1.15, 60)), True),   # 12 inside: push
    (20.15, 21.55, (look(3.2, -12.4, 2.4, 0.0, CY0, 2.0, 46), look(2.6, -11.2, 2.2, 0.0, CY0, 1.9, 46)), True),               # 13 it won't move (x-ray)
    (21.55, 22.85, (look(0.35, -1.30, 3.85, -0.2, 3.4, 0.7, 82), look(0.05, -1.40, 3.70, -0.4, 3.4, 0.6, 80)), True),       # 14 the whole room: glass gable, stove, sofa
    (22.85, 23.35, (look(0.45, 2.45, 1.75, -0.9, -1.8, 1.5, 62), look(0.35, 2.15, 1.95, -0.9, -1.4, 2.1, 62)), True),       # 14b climbing; the packed south wall pops
    (23.35, 23.95, (look(-0.4, -1.45, 1.30, -1.8, -3.8, 0.55, 58), look(-0.55, -1.75, 1.20, -1.8, -3.8, 0.55, 58)), True),  # 15 the boots and hats pop
    (23.95, 24.55, (look(-0.3, -1.6, 1.45, 2.6, -2.2, 1.3, 58), look(-0.1, -1.7, 1.40, 2.6, -2.0, 1.3, 58)), True),         # 15b the skis (and the sled opposite)
    (24.55, 26.35, (look(-0.85, -3.30, 4.75, 1.00, -2.50, 2.95, 64), look(-0.80, -3.10, 4.85, 1.00, -2.30, 2.90, 64)), True),  # 16 the loft drawers
    (26.35, 28.70, (look(0.75, -1.15, 4.65, -1.3, -2.7, 3.25, 62), look(0.40, -1.75, 4.45, -0.1, CY0, 3.8, 62)), True),       # 17 he opens the high door
    (28.70, 30.59, (look(1.05, -1.25, 4.35, -0.25, -5.6, 3.00, 56), look(0.85, -1.70, 4.22, -0.25, -5.6, 3.00, 56)), True),  # 18 outside: his boots at the sill, level with the snow
    (30.59, 32.00, (look(-2.8, -11.0, 3.0, 0.0, -4.0, 2.5, 50), look(-2.4, -10.0, 3.2, 0.0, -4.0, 2.6, 50)), True),         # 19 payoff in x-ray: buried door below, he steps out above
    (32.00, 34.45, (look(-3.6, -10.6, 5.2, 1.4, -5.0, 3.3, 52), look(-5.8, -14.6, 8.0, 1.6, -4.0, 2.6, 52)), True),         # 20 walks away, pull back
    (34.45, 36.20, (look(7.0, -9.4, 3.6, 3.6, -4.6, 3.4, 52), look(6.6, -10.2, 3.9, 3.8, -4.4, 3.3, 52)), True),           # 21 east side: he walks on, footprints
    (36.20, DUR, (look(-8.5, -15.0, 6.8, 0.0, -1.5, 2.0, 50), look(3.8, -17.2, 7.4, 0.0, -1.5, 2.0, 50)), True),            # 22 final orbit
]
PAN = 8.0
SHAKES = []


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
    if i in (0, 8, 24):
        return 0.0
    return PAN * (1 if i % 2 else -1)


def shot_of(t):
    for i, (t0, t1, _, _) in enumerate(ST):
        if t < t1:
            return i
    return len(ST) - 1


def camera(t):
    if REST:
        st = ST[min(len(ST) - 1, int(t))][2]
        c = dict(st[1] if REST_END else st[0])
        c['vfov'] = c.pop('vf')
        return c
    for i, (t0, t1, (a, b), _) in enumerate(ST):
        if t < t1 or i == len(ST) - 1:
            u = c01((t - t0) / (t1 - t0))
            if i == 0:
                s = 1 - (1 - u) ** 3.0
            elif i == len(ST) - 1:
                s = 0.6 * u + 0.4 * math.sin(math.pi * u / 2)
            elif i == 8:
                s = smooth(u) * 0.6 + 0.4 * (1 - (1 - u) ** 3)
            else:
                s = 0.55 * u + 0.45 * (1 - (1 - u) ** 3)
            c = _pose(a, b, s)
            c['yaw'] += pan_of(i) * (s - 0.5)
            return shake(c, t)
    return _pose(*ST[-1][2], 1.0)


INSIDE_SHOTS = (14, 16, 17, 18, 19, 20, 21, 22)


def inside(t):
    return shot_of(t) in INSIDE_SHOTS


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


def tl_t(mats4):
    return float(mats4['_t'][0, 3])


def lights(mats4, vis):
    t = tl_t(mats4)
    pv = 0.0 if BLENDER_RUN else 1.0
    ins = 1.0 if (REST or inside(t) or t < REWIND) else 0.65
    Ls = []
    Ls.append(rect_light((-800.0, -800.0, 390.0), (0.0, 1600.0, 0.0), (1600.0, 0.0, 0.0), kk(LSKY, pv), always=1))     # 0 sky
    sc = np.array([0.0, 0.0, 0.0]) - SUN_DIR * 80.0
    Ls.append(spot_rect(tuple(sc), tuple(SUN_DIR), 1.6, kk(LSUN, pv), 0.0))                                    # 1 sun
    Ls.append(facing((0.0, 1.6, 4.6), (0, -0.2, -1), 2.2, 3.0, kk(LFILL, 2.4 * ins)))                          # 2 ground floor, from high up
    Ls.append(facing((0.0, -2.2, 2.62), (0, 0, -1), 2.8, 1.8, kk(LFILL, 2.2 * ins)))                           # 3 under the loft (the door bench)
    Ls.append(facing((0.0, -2.4, 5.3), (0, 0.2, -1), 1.4, 1.8, kk(LFILL, 2.0 * ins)))                          # 4 the loft
    Ls.append(facing((0.0, -16.0, 3.0), (0, 1, -0.1), 14.0, 5.0, kk(LFILL, 0.45 * (0.0 if inside(t) else 1.0))))  # 5 the south section face
    dl = c01(hdoor_angle(t) / 60.0) * (1.0 if (REST or inside(t)) else 0.0)
    Ls.append(facing((0.0, CY0 - 0.35, 4.0), (0, 1, -0.25), 0.9, 1.9, kk((6.0, 6.2, 6.6), dl)))                # 6 snow light through the open high door
    Ls.append(facing((-0.3, -2.6, 4.4), (1, 0, -0.9), 0.8, 1.6, kk(LFILL, 1.6 if (REST or inside(t)) else 0.0)))  # 7 onto the loft drawers
    xr = 0.0 if (REST or inside(t)) else c01(xray(t) * 3)
    Ls.append(facing((0.0, CY0 - 1.6, 1.3), (0, 1, 0.1), 3.6, 1.6, kk((3.2, 3.6, 4.4), xr)))                  # 8 lights the buried gable in the x-ray
    return Ls


BLENDER = dict(
    exposure=-0.40,
    persistent=False,
    look='AgX - Medium High Contrast',
    separate=[],
    glass=[],
    translucent={'blind': 0.3},
    fill_lights=[2, 3, 4, 5, 6, 7, 8],
    bake_px={},
    shutter=0.25,
    geo_bevel=0.004,
    geo_bevel_skip=('lawn', 'ground', 'base', 'sn', 'rsnow', 'pine', 'fpine', 'mtn', 'roof', 'gable', 'nglass', 'glass', 'cabin',
                    'loft', 'flk', 'puf', 'fp', 'crm', 'gstair', 'gbalc', 'man', 'skybox', '_t', 'plant', 'lantern', 'bowl',
                    'apple', 'vase', 'stool', 'wbask', 'ladder', 'jacket', 'log', 'hats', 'boots', 'bask', 'knee', 'cub', 'dr',
                    'ski', 'sled', 'lamp', 'stove', 'sofa', 'hooks', 'blind', 'fdoor', 'hdoor'),
    transparent_bounces=4,
    sun=dict(strength=4.0, color=(1.0, 0.975, 0.94), dir=tuple(SUN_DIR), angle=1.2),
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


def billboard(t, c, g, squash=1.0):
    cp = np.array(camera(t)['pos'])
    d = cp - c; d /= np.linalg.norm(d) + 1e-9
    yaw = math.atan2(d[0], -d[1])
    pitch = math.atan2(d[2], math.hypot(d[0], d[1]))
    return T(*c) @ R('z', yaw) @ R('x', pitch) @ S(g, g, g * squash)


def ramp(t, a, b):
    return smooth(c01((t - a) / (b - a)))


def winter(t):
    """Winter state: the hook (the payoff teased) and everything after the flip."""
    return REST or t < REWIND or t >= WINTER[0]


def snow_level(t):
    """How many layers are down (k means layers 0..k-1 have landed), as a float for the landing layer."""
    if REST or t < REWIND:
        return len(LAY) - 1
    if t < WINTER[0]:
        return 0
    n = 1
    for k in range(1, len(LAY) - 1):
        if t >= LAYER_T[k]:
            n = k + 1
    return n


def xray(t):
    """0..1: how far the chunk in front of the south gable has faded (1 = 25 % left)."""
    if REST:
        return 0.0
    if t < REWIND:                                  # the hook: the buried door below, the high door bursting open above
        return 1.0
    if XRAY[0] <= t < XRAY_OFF[1]:
        return ramp(t, *XRAY) * (1 - ramp(t, *XRAY_OFF))
    if t >= XRAY2[0]:
        return ramp(t, *XRAY2)
    return 0.0


def hdoor_angle(t):
    """The high door's swing (degrees, outward)."""
    if REST:
        return 0.0 if not REST_END else 100.0
    if t < REWIND:                                  # hook: bursting open from 28 degrees
        return 52.0 + 50.0 * eob(c01(t / 0.30), 1.25)
    if t < HDOOR_SUMMER[0]:
        return 0.0
    if t < WINTER[0] - 0.3:
        return 96.0 * eob(c01((t - HDOOR_SUMMER[0]) / (HDOOR_SUMMER[1] - HDOOR_SUMMER[0])), 1.15)
    if t < HDOOR_OPEN[0]:
        return 0.0
    return 98.0 * eob(c01((t - HDOOR_OPEN[0]) / (HDOOR_OPEN[1] - HDOOR_OPEN[0])), 1.15)


def fdoor_shake(t):
    """The buried front door: a small outward give and bounce back on each shove (degrees)."""
    a = 0.0
    for t0 in (PUSH_T[0] + 0.05, PUSH_T[1] - 0.02):
        tau = t - t0
        if 0 <= tau < 0.5:
            a += 1.6 * math.exp(-tau / 0.08) * math.sin(math.pi * min(1.0, tau / 0.05)) + 0.5 * math.exp(-tau / 0.05) * math.sin(2 * math.pi * tau / 0.07)
    return a


# ------------------------------------------------------------------------------------------- the person
def ladder_y(z):
    return LAD_Y0 + (LAD_Y1 - LAD_Y0) * (z - FLOOR) / (LZ - FLOOR)


def idle(t, turn=0.0):
    w = math.sin(2 * math.pi * 0.35 * t)
    q = dict(fg.POSES['stand'])
    q.update(sh_l=6, sh_r=8, sh_l_out=7, sh_r_out=7, elbow_l=16, elbow_r=18, spine=3 + 1.0 * w, neck=4, neck_turn=turn + 4 * w)
    q['hip_l'] = 3; q['knee_l'] = 5
    return q


def push_pose(t):
    """Both hands flat on the door (arms nearly straight, they touch it), the body leaning in; a shove on each push."""
    g = 0.0
    for t0 in (PUSH_T[0], PUSH_T[1] - 0.07):
        g = max(g, math.exp(-max(0.0, t - t0 - 0.06) / 0.18) * smooth(c01((t - t0) / 0.06)) if t >= t0 else 0.0)
    q = dict(fg.POSES['stand'])
    q.update(sh_l=78 + 4 * g, sh_r=80 + 4 * g, sh_l_out=10, sh_r_out=10, elbow_l=14 - 8 * g, elbow_r=16 - 8 * g, spine=16 + 8 * g, neck=-6,
             hip_l=14 + 8 * g, knee_l=16, hip_r=-10, knee_r=4, ankle_r=-8, neck_turn=-8)
    return q, 0.06 * g


def climb_pose(u, k):
    """One rung (u 0..1): the lifting foot goes up a rung; the hand on that side moves up the rail."""
    lead = 'r' if k % 2 == 0 else 'l'
    trail = 'l' if lead == 'r' else 'r'
    s = math.sin(math.pi * c01(u * 1.1))
    q = dict(fg.POSES['stand'])
    q[f'hip_{lead}'] = 40 + 30 * s; q[f'knee_{lead}'] = 62 + 30 * s; q[f'ankle_{lead}'] = 10
    q[f'hip_{trail}'] = 12; q[f'knee_{trail}'] = 14 + 10 * (1 - s); q[f'ankle_{trail}'] = -6
    q['spine'] = 14; q['neck'] = -10
    q[f'sh_{lead}'] = 128 + 18 * s; q[f'elbow_{lead}'] = 44 - 14 * s
    q[f'sh_{trail}'] = 118; q[f'elbow_{trail}'] = 50
    q['sh_l_out'] = 14; q['sh_r_out'] = 14
    return q


def open_pose(t, t0):
    """Reach for the handle and push the door out (right hand on it)."""
    u = c01((t - t0) / 0.5)
    e = smooth(u)
    q = dict(fg.POSES['stand'])
    q.update(sh_r=62 + 14 * e, sh_r_out=6, elbow_r=40 - 26 * e, sh_l=10, sh_l_out=8, elbow_l=18, spine=8 + 6 * e, neck=-2,
             hip_l=6 + 10 * e, knee_l=8, neck_turn=6)
    return q


def look_down(t):
    q = idle(t, turn=-6)
    q.update(spine=12, neck=30, sh_r=28, sh_r_out=12, elbow_r=30, sh_l=22, sh_l_out=10, elbow_l=26)
    return q


def shrug(t, t0):
    g = math.sin(math.pi * c01((t - t0) / 0.8))
    q = look_down(t)
    q.update(neck=20 - 10 * g, sh_l=30 + 12 * g, sh_r=32 + 12 * g, sh_l_out=14 + 28 * g, sh_r_out=14 + 28 * g, elbow_l=40 + 50 * g,
             elbow_r=40 + 50 * g, sh_l_rot=40 * g, sh_r_rot=40 * g)
    return q


HOOK_WALK = [(0.55, (0.0, CY0 + 0.15, 180.0)), (1.55, (0.15, CY0 - 1.15, 180.0)), (2.75, (0.75, CY0 - 2.05, 165.0))]
LOFT_WALK = [(25.55, (LAD_X, ladder_y(LZ) - 0.42, 180.0)), (26.05, (LAD_X + 0.15, -2.35, 165.0)), (27.10, (-0.12, CY0 + 0.60, 180.0))]
OUT_WALK = [(31.0, (-0.10, CY0 + 0.50, 180.0)), (32.0, (0.12, CY0 - 0.85, 175.0)), (33.2, (1.45, CY0 - 1.65, 125.0)),
            (34.40, (2.95, CY0 - 1.85, 105.0)), (37.9, (5.2, CY0 - 1.35, 80.0))]
DOOR_WALK = [(21.45, (-0.15, -2.45, 340.0)), (22.05, (-0.62, -0.92, 330.0)), (22.30, (LAD_X, LAD_Y0 + 0.50, 180.0))]


def _walk(key, keys):
    if key not in _WALKS:
        _WALKS[key] = fg.walk(keys, MAN)
    return _WALKS[key]


_WALKS = {}


def man_state(t):
    """(pose, M, visible) of the man."""
    w = MAN
    if REST:
        q = idle(t, 10)
        return q, w.root(q, (5.2, CY0 - 1.35, -30.0), floor=SNOW_TOP), True
    if t < REWIND:                                              # hook: out of the door and onto the snow
        if t < HOOK_WALK[0][0]:
            q = fg.walk_pose(0.15 + 0.6 * t)
            return q, w.root(q, (0.0, CY0 + 0.45 - 0.5 * t, 180.0), floor=LZ + 0.05), True
        pf, af = _walk('hook', HOOK_WALK)
        q = pf(t)
        if t > HOOK_WALK[-1][0]:
            q = fg.lerp_pose(q, idle(t, 30), smooth(c01((t - HOOK_WALK[-1][0]) / 0.3)))
        return q, w.root(q, af(t), floor=SNOW_TOP), True
    if t < WINTER[0] - 0.3:                                     # summer: at the high door, then looking down at the drop
        at = (0.02, CY0 + 0.52, 180.0)
        if t < HDOOR_SUMMER[0] - 0.35:
            q = idle(t)
        elif t < HDOOR_SUMMER[1] + 0.1:
            q = open_pose(t, HDOOR_SUMMER[0] - 0.35)
        elif t < 7.35:
            q = fg.lerp_pose(open_pose(t, HDOOR_SUMMER[0] - 0.35), look_down(t), smooth(c01((t - HDOOR_SUMMER[1] - 0.1) / 0.35)))
            at = (0.02, CY0 + 0.52 - 0.18 * smooth(c01((t - HDOOR_SUMMER[1] - 0.1) / 0.35)), 180.0)
        else:
            q = shrug(t, 7.40)
            at = (0.02, CY0 + 0.34, 180.0)
        return q, w.root(q, at, floor=LZ), True
    if t < 19.0:
        return 'stand', w.root('stand', (0.0, CY0 + 0.8, 180.0), floor=FLOOR), False
    if t < DOOR_WALK[0][0]:                                     # at the front door, pushing
        q, lean = push_pose(t)
        return q, w.root(q, (0.05, CY0 + GW + 0.58 + 0.0 * lean, 180.0), floor=FLOOR), True
    if t < DOOR_WALK[-1][0]:
        pf, af = _walk('door', DOOR_WALK)
        return pf(t), w.root(pf(t), af(t), floor=FLOOR), True
    if t < CLIMB[1]:                                            # up the ladder, a rung every step
        n = 8
        if t < CLIMB[0]:
            q = fg.lerp_pose('stand', climb_pose(0.0, 0), smooth(c01((t - DOOR_WALK[-1][0]) / (CLIMB[0] - DOOR_WALK[-1][0]))))
            z = FLOOR
        else:
            u_all = (t - CLIMB[0]) / (CLIMB[1] - CLIMB[0]) * n
            k = min(n - 1, int(u_all)); u = u_all - k
            q = climb_pose(u, k)
            z0 = FLOOR if k == 0 else RUNGS[k - 1]
            z1 = RUNGS[k] if k < len(RUNGS) else LZ
            z = z0 + (z1 - z0) * smooth(c01((u - 0.2) / 0.7))
        y = ladder_y(z + 0.25) + 0.42
        return q, w.root(q, (LAD_X, y, 180.0), floor=z), True
    if t < LOFT_WALK[0][0]:                                     # over the top onto the loft floor
        u = c01((t - CLIMB[1]) / (LOFT_WALK[0][0] - CLIMB[1]))
        q = fg.lerp_pose(climb_pose(1.0, 7), fg.walk_pose(0.2), smooth(u))
        y0 = ladder_y(LZ + 0.25) + 0.42
        at = (LAD_X, y0 + (LOFT_WALK[0][1][1] - y0) * smooth(u), 180.0)
        return q, w.root(q, at, floor=RUNGS[-1] + (LZ - RUNGS[-1]) * smooth(c01(u * 1.4)) + 0.06 * math.sin(math.pi * u)), True
    if t < LOFT_WALK[-1][0]:
        pf, af = _walk('loft', LOFT_WALK)
        return pf(t), w.root(pf(t), af(t), floor=LZ), True
    if t < OUT_WALK[0][0]:                                      # opens the high door, looks out at the snow
        at = LOFT_WALK[-1][1]
        if t < HDOOR_OPEN[1] + 0.1:
            q = open_pose(t, HDOOR_OPEN[0] - 0.35)
        else:
            q = fg.lerp_pose(open_pose(t, HDOOR_OPEN[0] - 0.35), look_down(t), smooth(c01((t - HDOOR_OPEN[1] - 0.1) / 0.4)))
            q['neck'] = 18
        return q, w.root(q, at, floor=LZ), True
    if t < OUT_WALK[-1][0]:
        pf, af = _walk('out', OUT_WALK)
        at = af(t)
        fl = LZ + (SNOW_TOP - LZ) * smooth(c01((CY0 + 0.1 - at[1]) / 0.3))
        return pf(t), w.root(pf(t), at, floor=fl), True
    q = fg.lerp_pose(fg.walk_pose(0.0), idle(t, 0), smooth(c01((t - OUT_WALK[-1][0]) / 0.4)))
    yaw = 80.0 + (-30.0 - 80.0) * smooth(c01((t - OUT_WALK[-1][0] - 0.2) / 1.4))
    return q, w.root(q, (OUT_WALK[-1][1][0], OUT_WALK[-1][1][1], yaw), floor=SNOW_TOP), True


def people(tl):
    cache = {}

    def sw(t):
        if t not in cache:
            if len(cache) > 64:
                cache.clear()
            cache[t] = man_state(t)
        return cache[t]
    MAN.animate(tl, pose=lambda t: sw(t)[0], M=lambda t: sw(t)[1], visible=lambda t: sw(t)[2])


def footprints(keys, t_end, floor=SNOW_TOP, n=N_FP, y_start=CY0 - 0.25):
    """Prints along a walk: (x, y, yaw_deg, t_appear) alternating left and right of the path."""
    pts = []
    ts = np.linspace(keys[0][0], min(keys[-1][0], t_end), 240)
    pf, af = fg.walk(keys, MAN)
    P = np.array([af(t)[:2] for t in ts])
    seg = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    stride = 0.36
    d = 0.2
    side = 1
    while d < seg[-1] and len(pts) < n:
        i = int(np.searchsorted(seg, d))
        i = min(i, len(P) - 2)
        p = P[i]; dirv = P[i + 1] - P[i]; dirv = dirv / (np.linalg.norm(dirv) + 1e-9)
        nrm = np.array([-dirv[1], dirv[0]])
        q = p + nrm * 0.10 * side
        if q[1] < y_start:
            yaw = math.degrees(math.atan2(dirv[0], dirv[1]))
            pts.append((q[0], q[1], yaw, float(ts[i]) + 0.12))
        side = -side
        d += stride
    return pts


def music_cfg():
    M = dict(drop_at=0, chords=[[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62]],
             roots=[45, 41, 43, 40], pluck_bars=[0, 1], riser=False)
    M.update(pluck_bars='all', mute=[[PAYOFF - 0.25, PAYOFF]])
    return dict(bpm=BPM, MUSIC=M)


# ------------------------------------------------------------------------------------------- timeline
PUFF_EVENTS = []                                  # (t0, centre, drift, size, count, life)


def top_layer(t):
    return snow_level(t) - 1


def timeline():
    tl = Timeline(rk, FPS)
    tl.custom('_t', lambda t: (T(t, 0, 0), False))
    ev = tl.ev

    def evd(t, name, strength, kind, **kw):
        ev(t, name, strength, kind)
        tl.events[-1].update(kw)

    # ================= snow layers
    for k in range(len(LAY) - 1):
        dur = 0.26 if k < len(LAY) - 2 else 0.46

        def lay(t, k=k, dur=dur):
            if REST or t < REWIND:
                return I4, True
            if k == 0:
                if t < WINTER[0]:
                    return I4, False
                return T(0, 0, -0.12 * (1 - ramp(t, WINTER[0], WINTER[1]))), True
            t1 = LAYER_T[k]
            if t < t1 - dur:
                return I4, False
            return T(0, 0, land_z(t, t1, dur, 1.6 if k < len(LAY) - 2 else 1.8, 0.025)), True
        tl.custom(f'sn{k}', lay)
        tl.custom(f'snxs{k}', lay)
        tl.custom(f'snxt{k}', lambda t, k=k, lay=lay: (lay(t)[0], lay(t)[1] and (xray(t) < 0.01 or k == top_layer(t))))
        tl.custom(f'snw{k}', lambda t, lay=lay: (lay(t)[0], lay(t)[1] and (REST or inside(t))))
        tl.custom(f'snn{k}', lambda t, lay=lay: (lay(t)[0], lay(t)[1] and (REST or inside(t))))
        if k >= 1:
            evd(LAYER_T[k], f'layer{k}', 0.75 if k < 5 else 1.0, 'thud')
            evd(LAYER_T[k] + 0.02, f'layer_pop{k}', 0.4, 'pop', f0=220 + 40 * k)
            PUFF_EVENTS.append((LAYER_T[k], (4.8, BY0 - 0.05, LAY[k + 1] + 0.05), (1.0, -0.6, 0.35), 0.9, 4, 0.8))
            PUFF_EVENTS.append((LAYER_T[k], (BX1 + 0.05, -3.2, LAY[k + 1] + 0.05), (0.6, -0.4, 0.35), 0.9, 2, 0.8))
    # roof snow: slides out of the roof slab with the first snow
    nrm = np.array([ZR, 0.0, HW0]) / math.hypot(ZR, HW0)
    poly_e = [(hw(SNOW_TOP), SNOW_TOP), (hw(SNOW_TOP) + 0.16, SNOW_TOP), (0.0, ZR * (1 + 0.16 / HW0)), (0.0, ZR)]

    def rs(t):
        if REST or t < REWIND:
            return I4, True
        if t < WINTER[0]:
            return I4, False
        return T(0, 0, -0.35 * (1 - ramp(t, WINTER[0], WINTER[1] + 0.3))), True
    tl.custom('rsnow', rs)
    for k in range(len(PINES)):
        t1 = WINTER[0] + 0.15 + 0.07 * k

        def ps(t, t1=t1):
            if REST or t < REWIND:
                return I4, True
            if t < t1 - 0.25:
                return I4, False
            return T(0, 0, land_z(t, t1, 0.25, 0.6, 0.03)), True
        tl.custom(f'pinesn{k}', ps)
    for g in range(4):
        tl.custom(f'fpinesn{g}', lambda t, g=g: (I4, REST or t < REWIND or t >= WINTER[0] + 0.2 + 0.12 * g))

    tl.custom('xedge', lambda t: (I4, xray(t) > 0.3))
    tl.custom('xcut', lambda t: (I4, xray(t) > 0.02 and not inside(t)))
    # ================= the doors
    tl.custom('hdoor', lambda t: (about((HD[1], CY0 + 0.03, 0.0), R('z', math.radians(hdoor_angle(t)))), True))
    tl.custom('fdoor', lambda t: (about((FD[1], CY0 + 0.03, 0.0), R('z', math.radians(fdoor_shake(t)))), True))
    ev(0.02, 'hook_burst', 0.6, 'creak'); tl.events[-1]['dur'] = 0.5
    evd(HDOOR_SUMMER[0] + 0.02, 'summer_creak', 0.55, 'creak', dur=1.0)
    evd(HDOOR_OPEN[0] - 0.08, 'latch', 0.6, 'click')
    evd(HDOOR_OPEN[0] + 0.05, 'open_creak', 0.55, 'creak', dur=0.9)
    evd(HDOOR_OPEN[0] + 0.55, 'light_ding', 0.65, 'ding', note=84)
    for i, t0 in enumerate((PUSH_T[0] + 0.05, PUSH_T[1] - 0.02)):
        evd(t0, f'push{i}', 0.8, 'clunk', f0=46)
    evd(PUSH_T[1] + 0.35, 'nope', 0.5, 'bwomp')

    # ================= the ghosts (summer, the wrong way)
    def ghost(t, win, drop):
        a, b = win
        if not (a <= t < b + 0.35):
            return I4, False
        on = True
        if a + 0.32 < t < a + 0.46:                    # flicker (after a solid, readable beat)
            on = math.sin(2 * math.pi * 14 * t) > -0.35
        if t >= b:                                      # fails: sags and falls away
            u = c01((t - b) / 0.35)
            return T(0, 0, -drop * u * u) @ about((0, CY0 - 0.6, SNOW_TOP), R('x', math.radians(-14 * u))), u < 0.95
        s = 0.7 + 0.3 * smooth(c01((t - a) / 0.12))
        return about((0, CY0 - 0.6, 0.0), S(1, 1, s)), on
    tl.custom('gstair', lambda t: ghost(t, GSTAIR, 1.6))
    tl.custom('gbalc', lambda t: ghost(t, GBALC, 1.8))
    for (a, b), nm in ((GSTAIR, 'stair'), (GBALC, 'balc')):
        evd(a, f'{nm}_pop', 0.6, 'pop', f0=520)
        evd(a + 0.20, f'{nm}_flick', 0.35, 'bip')
        evd(b, f'{nm}_fail', 0.6, 'bonk')
        evd(b + 0.04, f'{nm}_swish', 0.45, 'swish')
    evd(7.45, 'shrug', 0.5, 'boing')

    # ================= flakes (the storm), puffs, footprints, crumbs
    rngs = np.random.default_rng(12)
    f_c = np.stack([rngs.uniform(-10.0, 10.0, N_FLAKE), rngs.uniform(-13.0, 9.0, N_FLAKE)], 1)
    f_ph = rngs.uniform(0, 1, N_FLAKE)

    def flake_fn(k):
        def f(t):
            if not (FLAKES[0] <= t < FLAKES[1]):
                return I4, False
            heavy = 1.0 if t >= LAYER_T[1] - 0.6 else 0.45
            if k > N_FLAKE * heavy:
                return I4, False
            sp = 0.16 if t < LAYER_T[1] - 0.6 else 0.36
            u = ((t - FLAKES[0]) * sp + f_ph[k]) % 1.0
            z = 9.0 - 9.5 * u
            if z < 0.0:
                return I4, False
            wind = 1.4 * u if t >= LAYER_T[1] - 0.6 else 0.3 * u
            c = np.array([f_c[k, 0] + 0.25 * math.sin(4 * u + k) + wind, f_c[k, 1] + 0.2 * math.cos(3 * u + k), z])
            if BLENDER_RUN:
                dcam = float(np.linalg.norm(np.array(camera(t)['pos']) - c))
                return billboard(t, c, 0.10 * (1.0 + 0.08 * dcam)), True
            return T(*c), True
        return f
    for k in range(N_FLAKE):
        tl.custom(f'flk{k}', flake_fn(k))

    # puff events: the hook burst at the lens, footsteps out of the door, the payoff step
    PUFF_EVENTS.append((0.0, (-0.1, CY0 - 0.25, 3.35), (-0.6, -2.8, -0.2), 0.30, 6, 0.8))
    PUFF_EVENTS.append((0.62, (0.0, CY0 - 0.4, 3.05), (0.2, -0.6, 0.15), 0.22, 3, 0.6))
    PUFF_EVENTS.append((OUT_WALK[0][0] + 0.35, (0.05, CY0 - 0.4, 3.05), (0.3, -0.7, 0.15), 0.24, 4, 0.6))
    PUFF_EVENTS.append((HDOOR_OPEN[0] + 0.25, (0.0, CY0 - 0.5, 3.2), (0.0, -0.6, 0.35), 0.5, 3, 0.9))
    rngp = np.random.default_rng(5)
    slots = []
    for (t0, c, d, sz, n, life) in PUFF_EVENTS:
        for j in range(n):
            slots.append((t0 + 0.03 * j, np.array(c) + rngp.uniform(-0.3, 0.3, 3) * np.array([1, 0.4, 0.3]),
                          np.array(d) * rngp.uniform(0.7, 1.3) + rngp.uniform(-0.25, 0.25, 3), sz * rngp.uniform(0.7, 1.3), life))
    slots.sort(key=lambda s: s[0])
    per = [[] for _ in range(N_PUFF)]
    for i, s in enumerate(slots):
        per[i % N_PUFF].append(s)

    def puff_fn(k):
        def f(t):
            for (t0, c, d, sz, life) in per[k]:
                if t0 <= t < t0 + life:
                    u = (t - t0) / life
                    p = c + d * (1 - (1 - u) ** 2)
                    g = sz * (0.5 + 1.1 * u) * (1 - smooth(c01((u - 0.55) / 0.45)))
                    if g < 0.03:
                        return I4, False
                    if BLENDER_RUN:
                        return billboard(t, p, g), True
                    return T(*p) @ S(g, g, g), True
            return I4, False
        return f
    for k in range(N_PUFF):
        tl.custom(f'puf{k}', puff_fn(k))

    for w, keys, t_end, t_show in (('a', HOOK_WALK, REWIND, (0.0, REWIND)), ('b', OUT_WALK, DUR, (OUT_WALK[0][0], DUR))):
        pts = footprints(keys, t_end)
        for k in range(N_FP):
            if k < len(pts):
                x, y, yaw, ta = pts[k]

                def fp(t, x=x, y=y, yaw=yaw, ta=ta, t_show=t_show):
                    vis = REST or (t_show[0] <= t < t_show[1] and t >= ta)
                    return T(x, y, SNOW_TOP + 0.004) @ R('z', -math.radians(yaw)), vis
                tl.custom(f'fp{w}{k}', fp)
                if not REST and (w == 'b' or ta < REWIND - 0.2) and ta < t_end:
                    evd(ta - 0.1, f'crunch{w}{k}', 0.5, 'sd_crunch')
            else:
                tl.custom(f'fp{w}{k}', lambda t: (I4, False))

    rngc = np.random.default_rng(8)
    c_off = rngc.uniform(-1, 1, (N_CRUMB, 3))

    def crumb(k):
        def f(t):
            t0 = PUSH_T[1] - 0.02 + 0.02 * (k % 4)
            if not (t0 <= t < XRAY_OFF[0]):
                return I4, False
            u = t - t0
            x = FD[0] - 0.03 if k % 2 else FD[1] + 0.03
            p = np.array([x + 0.05 * c_off[k, 0], CY0 - 0.08, 1.2 + 0.7 * c_off[k, 1] - 2.4 * u * u])
            if p[2] < FLOOR + 0.02:
                p[2] = FLOOR + 0.02
            return T(*p), True
        return f
    for k in range(N_CRUMB):
        tl.custom(f'crm{k}', crumb(k))

    # ================= storage pops (boots, hats, baskets, skis, sled, jackets, logs, knee baskets, drawers, cubbies)
    for nm, _, kind, i in STORE:
        tp = store_time(kind, i)
        lo, hi = rk.bounds(nm)
        cb = (0.5 * (lo[0] + hi[0]), 0.5 * (lo[1] + hi[1]), lo[2])
        if kind == 'drawer':
            def drw(t, tp=tp):
                if REST:
                    return T(-0.30, 0, 0), True
                if t < tp:
                    return I4, True
                u = c01((t - tp) / 0.32)
                x = -0.40 * eob(u, 1.2)
                if t > 26.35:
                    x *= 1 - c01((t - 26.35) / 0.3)
                return T(x, 0, 0), True
            tl.custom(nm, drw)
            evd(tp, f'{nm}_slide', 0.45, 'scrape', len=0.3)
            evd(tp + 0.30, f'{nm}_pop', 0.5, 'pop', f0=420 + 40 * i)
            continue

        def pop(t, tp=tp, cb=cb):
            if REST or t < REWIND:
                return I4, True
            if t < tp:
                return I4, False
            tau = t - tp
            s = 0.5 + 0.5 * eob(c01(tau / 0.16), 1.6) if tau < 0.16 else settle_s(t, tp + 0.16, 0.025)
            return about(cb, S(s, s, s)), True
        tl.custom(nm, pop)
        f0 = dict(boots=300, hats=340, bask=320, ski=420, sled=380, jacket=360, log=260, knee=300, cub=460)[kind]
        step = dict(boots=30, hats=30, bask=12, ski=40, sled=0, jacket=40, log=14, knee=30, cub=40)[kind]
        if (kind in ('log', 'bask') and i % 2) or tp < 1.0:
            continue
        evd(tp, f'{nm}_pop', 0.45, 'pop', f0=f0 + step * i)
        if kind == 'ski':
            evd(tp + 0.04, f'{nm}_clack', 0.35, 'clack')
    for k in range(len(RUNGS)):
        evd(CLIMB[0] + (k + 0.55) * (CLIMB[1] - CLIMB[0]) / 8, f'rung{k}', 0.3, 'clack')

    # ================= sounds: hook, rewind, crane, winter, storm, payoff, cuts
    ev(0.05, 'hook_hit', 1.0, 'hit')
    evd(0.10, 'hook_swish', 0.55, 'swish')
    SHAKES.extend([(0.05, 0.6), (LAYER_T[5], 0.5), (PAYOFF, 0.35)])
    evd(REWIND - 0.05, 'rewind', 0.7, 'tr_rewind', dur=0.5)
    evd(8.85, 'crane', 0.5, 'swish')
    evd(WINTER[0] + 0.02, 'winter_swish', 0.55, 'swish')
    evd(WINTER[0] + 0.30, 'winter_chime', 0.5, 'chime2')
    evd(LAYER_T[1], 'storm_riser', 0.55, 'riser', len=1.3)
    evd(LAYER_T[5] + 0.03, 'storm_hit', 0.5, 'hit')
    evd(XRAY[0] + 0.05, 'xray_in', 0.5, 'swish')
    evd(XRAY2[0] + 0.05, 'xray2', 0.45, 'swish')
    ev(PAYOFF, 'payoff_hit', 1.0, 'hit')
    evd(PAYOFF + 0.06, 'payoff_swish', 0.5, 'swish')
    evd(36.30, 'final_chime', 0.45, 'chime2')
    for i, (t0, t1, st, cut) in enumerate(ST):
        if cut and i != 3 and i != 24:
            evd(t0, f'cut{i}', 0.5, 'cut', len=0.22)
    people(tl)
    return tl


# ------------------------------------------------------------------------------------------- Blender shading (world_hook)
def _nodes(m):
    nt = m.node_tree
    return nt, nt.nodes, nt.links


def _key_series(sock, fn, nfr, fps, eps=1e-4):
    last, keyed = None, -1
    for f in range(nfr):
        v = round(float(fn(f / fps)), 4)
        if last is None or abs(v - last) > eps or f == nfr - 1:
            if last is not None and keyed < f - 1:
                sock.default_value = last
                sock.keyframe_insert('default_value', frame=f)
            sock.default_value = v
            sock.keyframe_insert('default_value', frame=f + 1)
            keyed = f
        last = v


def _surface(m):
    nt, N, L = _nodes(m)
    out = next(n for n in N if n.type == 'OUTPUT_MATERIAL')
    lk = out.inputs['Surface'].links
    return nt, N, L, out, (lk[0].from_socket if lk else None)


def _fade(m, alpha_fn, nfr, fps):
    """Keep the material's own surface, mixed toward transparent by 1 - alpha_fn(t)."""
    nt, N, L, out, src = _surface(m)
    if src is None:
        return
    val = N.new('ShaderNodeValue'); _key_series(val.outputs[0], alpha_fn, nfr, fps)
    tr = N.new('ShaderNodeBsdfTransparent')
    mx = N.new('ShaderNodeMixShader')
    L.new(val.outputs[0], mx.inputs['Fac']); L.new(tr.outputs['BSDF'], mx.inputs[1]); L.new(src, mx.inputs[2])
    L.new(mx.outputs['Shader'], out.inputs['Surface'])


def _xtint(m, nfr, fps):
    """In the x-ray the chunk's snow turns a cool blue-grey, so it reads as a solid mass in front of the door."""
    nt, N, L, out, src = _surface(m)
    if src is None:
        return
    val = N.new('ShaderNodeValue'); _key_series(val.outputs[0], lambda t: c01(xray(t) * 2), nfr, fps)
    bl = N.new('ShaderNodeBsdfPrincipled'); bl.inputs['Base Color'].default_value = (0.22, 0.40, 0.72, 1); bl.inputs['Roughness'].default_value = 0.6
    bl.inputs['Emission Color'].default_value = (0.22, 0.40, 0.72, 1); bl.inputs['Emission Strength'].default_value = 0.0
    mx = N.new('ShaderNodeMixShader')
    L.new(val.outputs[0], mx.inputs['Fac']); L.new(src, mx.inputs[1]); L.new(bl.outputs['BSDF'], mx.inputs[2])
    L.new(mx.outputs['Shader'], out.inputs['Surface'])


XW, ZW = 2.35, 2.45                               # the clear cut window in the x-ray (|x| < XW, z < ZW on the section face)


def _xwin(m, k, nfr, fps, window=True):
    """X-ray opacity: inside the cut window the snow goes fully clear; elsewhere it keeps 1 - k of its opacity."""
    nt, N, L, out, src = _surface(m)
    if src is None:
        return
    val = N.new('ShaderNodeValue'); _key_series(val.outputs[0], xray, nfr, fps)
    geo = N.new('ShaderNodeNewGeometry'); sep = N.new('ShaderNodeSeparateXYZ')
    L.new(geo.outputs['Position'], sep.inputs['Vector'])
    ax = N.new('ShaderNodeMath'); ax.operation = 'ABSOLUTE'; L.new(sep.outputs['X'], ax.inputs[0])
    lx = N.new('ShaderNodeMath'); lx.operation = 'LESS_THAN'; lx.inputs[1].default_value = XW if window else -1.0
    L.new(ax.outputs[0], lx.inputs[0])
    lz = N.new('ShaderNodeMath'); lz.operation = 'LESS_THAN'; lz.inputs[1].default_value = ZW
    L.new(sep.outputs['Z'], lz.inputs[0])
    mk = N.new('ShaderNodeMath'); mk.operation = 'MULTIPLY'; L.new(lx.outputs[0], mk.inputs[0]); L.new(lz.outputs[0], mk.inputs[1])
    # transparency = v * (k + (1 - k) * mask)
    a1 = N.new('ShaderNodeMath'); a1.operation = 'MULTIPLY_ADD'; a1.inputs[1].default_value = 1.0 - k; a1.inputs[2].default_value = k
    L.new(mk.outputs[0], a1.inputs[0])
    a2 = N.new('ShaderNodeMath'); a2.operation = 'MULTIPLY'; L.new(a1.outputs[0], a2.inputs[0]); L.new(val.outputs[0], a2.inputs[1])
    tr = N.new('ShaderNodeBsdfTransparent')
    mx = N.new('ShaderNodeMixShader')
    L.new(a2.outputs[0], mx.inputs['Fac']); L.new(src, mx.inputs[1]); L.new(tr.outputs['BSDF'], mx.inputs[2])
    L.new(mx.outputs['Shader'], out.inputs['Surface'])


def _ghost_shader(m, alpha_fn, fail_fn, nfr, fps):
    nt, N, L = _nodes(m); N.clear()
    o = N.new('ShaderNodeOutputMaterial'); tr = N.new('ShaderNodeBsdfTransparent')
    pr = N.new('ShaderNodeBsdfPrincipled'); pr.inputs['Roughness'].default_value = 0.35
    fv = N.new('ShaderNodeValue'); _key_series(fv.outputs[0], fail_fn, nfr, fps)
    mc = N.new('ShaderNodeMix'); mc.data_type = 'RGBA'
    mc.inputs[6].default_value = (0.62, 0.80, 1.0, 1.0); mc.inputs[7].default_value = (0.90, 0.95, 1.0, 1.0)
    L.new(fv.outputs[0], mc.inputs['Factor'])
    L.new(mc.outputs[2], pr.inputs['Base Color']); L.new(mc.outputs[2], pr.inputs['Emission Color'])
    pr.inputs['Emission Strength'].default_value = 0.55
    val = N.new('ShaderNodeValue'); _key_series(val.outputs[0], alpha_fn, nfr, fps)
    mx = N.new('ShaderNodeMixShader')
    L.new(val.outputs[0], mx.inputs['Fac']); L.new(tr.outputs['BSDF'], mx.inputs[1]); L.new(pr.outputs['BSDF'], mx.inputs[2])
    L.new(mx.outputs['Shader'], o.inputs['Surface'])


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
    mc = N.new('ShaderNodeMath'); mc.operation = 'MINIMUM'; mc.inputs[1].default_value = 0.95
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
    tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (0.93, 0.96, 0.97, 1.0)
    gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.03
    fr = N.new('ShaderNodeFresnel'); fr.inputs['IOR'].default_value = 1.5
    mx = N.new('ShaderNodeMixShader')
    L.new(fr.outputs['Fac'], mx.inputs['Fac']); L.new(tr.outputs['BSDF'], mx.inputs[1]); L.new(gl.outputs['BSDF'], mx.inputs[2])
    L.new(mx.outputs['Shader'], o.inputs['Surface'])


def _no_bounce(m):
    """The lawn looks green to the camera, but bounces neutral light, so the white walls stay white."""
    nt, N, L, out, src = _surface(m)
    if src is None:
        return
    lp = N.new('ShaderNodeLightPath')
    gr = N.new('ShaderNodeBsdfDiffuse'); gr.inputs['Color'].default_value = (0.42, 0.44, 0.44, 1)
    mx = N.new('ShaderNodeMixShader')
    L.new(lp.outputs['Is Camera Ray'], mx.inputs['Fac']); L.new(gr.outputs['BSDF'], mx.inputs[1]); L.new(src, mx.inputs[2])
    L.new(mx.outputs['Shader'], out.inputs['Surface'])


def _snow_grass(m, nfr, fps):
    """The lawn under the first snow: blends to white as the dusting layer rises (keeps the grass in summer)."""
    nt, N, L, out, src = _surface(m)
    if src is None:
        return
    val = N.new('ShaderNodeValue')
    _key_series(val.outputs[0], lambda t: 1.0 if (t < REWIND) else (ramp(t, *WINTER) if t >= WINTER[0] else 0.0), nfr, fps)
    wh = N.new('ShaderNodeBsdfPrincipled'); wh.inputs['Base Color'].default_value = (0.90, 0.93, 0.97, 1); wh.inputs['Roughness'].default_value = 0.7
    mx = N.new('ShaderNodeMixShader')
    L.new(val.outputs[0], mx.inputs['Fac']); L.new(src, mx.inputs[1]); L.new(wh.outputs['BSDF'], mx.inputs[2])
    L.new(mx.outputs['Shader'], out.inputs['Surface'])


def world_hook(bpy, sc, world):
    """Blender only: HDRI sky, glass, x-ray fades, ghosts, soft cards, per-frame exposure and transparent bounces."""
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
        nt = world.node_tree
        bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
        env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = img
        mp = nt.nodes.new('ShaderNodeMapping'); tc = nt.nodes.new('ShaderNodeTexCoord')
        mp.inputs['Rotation'].default_value = (0.0, 0.0, math.radians(float(os.environ.get('SD_HDRI_ROT', '0'))))
        nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
        nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
        lp = nt.nodes.new('ShaderNodeLightPath')
        sky = nt.nodes.new('ShaderNodeMix'); sky.data_type = 'RGBA'; sky.blend_type = 'MULTIPLY'
        sky.inputs['Factor'].default_value = 1.0; sky.inputs[7].default_value = (0.74, 0.82, 0.96, 1.0)
        nt.links.new(env.outputs['Color'], sky.inputs[6])
        cam = nt.nodes.new('ShaderNodeMix'); cam.data_type = 'RGBA'
        nt.links.new(lp.outputs['Is Camera Ray'], cam.inputs['Factor'])
        nt.links.new(env.outputs['Color'], cam.inputs[6]); nt.links.new(sky.outputs[2], cam.inputs[7])
        wm = nt.nodes.new('ShaderNodeMix'); wm.data_type = 'RGBA'; wm.blend_type = 'MULTIPLY'
        wm.inputs['Factor'].default_value = 1.0; wm.inputs[7].default_value = (1.03, 1.0, 0.97, 1.0)
        nt.links.new(cam.outputs[2], wm.inputs[6])
        dm = nt.nodes.new('ShaderNodeMix'); dm.data_type = 'RGBA'
        nt.links.new(lp.outputs['Is Diffuse Ray'], dm.inputs['Factor'])
        nt.links.new(cam.outputs[2], dm.inputs[6]); nt.links.new(wm.outputs[2], dm.inputs[7])
        nt.links.new(dm.outputs[2], bg.inputs['Color'])
        bg.inputs['Strength'].default_value = float(os.environ.get('SD_HDRI', '1.2'))
        print(f'world_hook: {HDRI}', flush=True)
    m = bpy.data.materials.get('glass')
    if m is not None:
        _glass_shader(m)
    for nm in ('grass', 'base'):
        m = bpy.data.materials.get(nm)
        if m is not None:
            _snow_grass(m, nfr, fps)
            _no_bounce(m)
    for nm, k in (('snowx_sec', 0.0), ('snowx_top', 0.0), ('snowx_line', 0.0)):
        m = bpy.data.materials.get(nm)
        if m is not None:
            _xwin(m, k, nfr, fps, window=(nm != 'snowx_top'))

    def g_alpha(t):
        for a, b in (GSTAIR, GBALC):
            if a <= t < b + 0.35:
                return 0.78 * smooth(c01((t - a) / 0.1)) * (1 - smooth(c01((t - b - 0.1) / 0.25)))
        return 0.0

    def g_fail(t):
        for a, b in (GSTAIR, GBALC):
            if b - 0.05 <= t < b + 0.35:
                return 1.0
        return 0.0
    m = bpy.data.materials.get('ghost')
    if m is not None:
        _ghost_shader(m, g_alpha, g_fail, nfr, fps)
    m = bpy.data.materials.get('flake')
    if m is not None:
        _card_shader(m, (0.97, 0.98, 1.0), 0.7, 1.2, noise=8.0)
    m = bpy.data.materials.get('puff')
    if m is not None:
        _card_shader(m, (0.97, 0.98, 1.0), 0.45, 0.85, noise=3.0)
    base = BLENDER['exposure']
    tb = sc.cycles
    for f in range(nfr):
        t = f / fps
        sc.view_settings.exposure = base + exposure_extra(t) + (INSIDE_EXPO if inside(t) else 0.0)
        sc.view_settings.keyframe_insert(data_path='exposure', frame=f + 1)
        try:
            tb.transparent_max_bounces = 32 if xray(t) > 0.01 else 8
            tb.keyframe_insert(data_path='transparent_max_bounces', frame=f + 1)
        except Exception:
            pass


EXPO = [(0.0, 0.0)]                               # (t, extra exposure) keys, tuned on look tests
OUT_EXPO = -0.30                                  # exteriors (snow) a touch darker
INSIDE_EXPO = 0.55                                # interior shots get this much more exposure (hard cuts, so keyed per frame)


def exposure_extra(t):
    ks = EXPO
    if not inside(t):
        return OUT_EXPO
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
