"""How a Painting Becomes a Secret Door (V15): a narrated explainer, realism kit, a landing + a whole attic. 40.0 s.

A bright upstairs landing (x 0..3.2, y 0..2.4, 2.6 m high). Its north wall (y 2.40..2.52) holds one big abstract
landscape painting in a thick pale-oak frame: really a door leaf in the wall opening (x 1.10..2.10, z 0.30..2.20),
hinged at the frame's front west corner so it swings out into the landing. The frame overlaps the opening by 7 cm on
every side, so the gap never shows. A push latch (magnet) sits in the east jamb near the lower corner.
Behind it, a narrow stair (13 treads, x 1.12..2.08) climbs north from y 2.70 to y 5.56 up into the attic (floor at
z 2.80). The attic (x -0.20..3.40, y 0..6.6) has a 45-degree roof, ridge along y at x 1.60 (z 5.55), knee walls
0.95 m high, pale timber rafters, white plaster slopes, a roof window in the east slope over a window seat, deep
drawers and cubbies in the knee walls, a desk, a dusty-blue rug and warm strip lights along the ridge.

Probes:  ROOM_REST=1 python3 ../../pipeline/run.py project.py <workdir> probe 0.5,1.5,...   # station start poses
         ROOM_REST=1 ROOM_END=1 ...  (end poses);  ROOM_CAM="x,y,z,tx,ty,tz,vf;..." (free cameras)
         ROOM_OPEN=<deg> door angle, ROOM_SEC=1 section cut, ROOM_XR=1 x-ray pockets (rest probes)
Units: metres. x = east, y = north, z = up.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'pipeline'))
sys.path.insert(0, HERE)
import roomkit as rk
from roomkit import (srgb, mat, add, box, grid_tris, lathe, rprof, tube, ellipsoid, rbox, T, S, R, about, xform, wood,
                     wood_mats, rect_light, sphere_light, spot_rect)
from animkit import Timeline, c01, eoc, eob, smooth
from camkit import lerp_cam
import figure as fg
import kitprops as kp
try:
    import polyhaven as ph
except Exception:
    ph = None

REST = os.environ.get('ROOM_REST') == '1'
REST_END = os.environ.get('ROOM_END') == '1'
REST_CAM = os.environ.get('ROOM_CAM')
REST_OPEN = float(os.environ.get('ROOM_OPEN', '0'))
REST_SEC = os.environ.get('ROOM_SEC') == '1'
REST_XR = os.environ.get('ROOM_XR') == '1'
KIT = os.environ.get('NOKIT') != '1'
BL_RUN = 'bpy' in sys.modules

FPS = 25
DUR = 40.0 if not REST else 30.0
BPM = 120.0
CAPTIONS = []                                    # no on-screen text
I4 = np.eye(4)

# ------------------------------------------------------------------------------------------- layout
LW, LD, HL = 3.20, 2.40, 2.60                    # landing: x 0..LW, y 0..LD (north wall face), ceiling
WT = 0.12                                        # wall thickness
NW1 = LD + WT                                    # north wall back face (2.52)
OP = (1.10, 2.10, 0.30, 2.20)                    # the door opening x0, x1, z0, z1
LEAF = (1.112, 2.088, 2.42, 2.50, 0.312, 2.188)  # leaf x0, x1, y0, y1, z0, z1
FRM = (1.03, 2.17, 0.23, 2.27)                   # frame outer x0, x1, z0, z1 (front of the wall)
FRM_Y = (2.335, 2.398)                           # frame depth (the wall face is 2.40)
FRW = 0.10                                       # frame border width
PIV = (1.03, 2.335)                              # the hinge axis: the frame's front west corner
ZC = 1.25                                        # section height (line 5, top-down cut)
OPEN_A = 92.0                                    # degrees fully open
WIN = (0.55, 1.85, 0.85, 2.20)                   # west window y0, y1, z0, z1
SUN_DIR = np.array([0.80, 0.30, -0.52]) / np.linalg.norm([0.80, 0.30, -0.52])
NSL = 34
# stair
SX = (1.12, 2.08)
SY0, GO, RISE, NTR = 2.70, 0.22, 0.20, 13        # first riser at y 2.70, 13 treads of 0.22, rise 0.20
SHW = (0.98, 1.10)                               # shaft west wall x
SHE = (2.10, 2.22)                               # shaft east wall x
STOP = SY0 + NTR * GO                            # 5.56: the top riser
# attic
FA = 2.80                                        # attic floor top
AX0, AX1, XRG = -0.20, 3.40, 1.60                # knee walls, ridge x
KH = 0.95                                        # knee wall height
AY0, AY1 = 0.0, 6.60
ZR = FA + KH + (XRG - AX0)                       # ridge height inside (5.55)
WELL = (1.10, 2.10, 3.30, STOP)                  # the stairwell opening in the attic floor
RAF_Y = [0.30 + 0.60 * i for i in range(11)]     # rafters (0.06 wide)
RWIN = (1.50, 2.70, 0.95, 1.85)                  # roof window: y0, y1, u0, u1 (u = metres up the east slope)
GWIN = (1.05, 2.15, 1.05, 1.95)                  # south gable window x0, x1, dz0, dz1 (above FA)
SEAT = (2.85, 3.40, 1.35, 2.75, FA + 0.44)       # window seat x0, x1, y0, y1, top
KF = 0.55                                        # knee storage depth
DESK = (AX0, AX0 + 0.72, 3.70, 5.05, FA + 0.74)  # west desk x0, x1, y0, y1, top


def zslope(x):
    """Inside roof height (plaster plane) over x."""
    return FA + KH + (x - AX0 if x < XRG else AX1 - x)


# ------------------------------------------------------------------------------------------- geometry helpers
def prism(poly, a0, a1, axis='y'):
    """Convex polygon (p, q) extruded along axis between a0 and a1. axis 'y': (p, q) = (x, z); 'x': (p, q) = (y, z)."""
    pts = np.array(poly, float)

    def W(p, q, a):
        return np.array((a, p, q) if axis == 'x' else (p, a, q))
    ax = np.array((1.0, 0, 0) if axis == 'x' else (0, 1.0, 0))
    P, N = [], []

    def tri(a, b, c, n):
        n = np.array(n, float)
        if np.dot(np.cross(b - a, c - a), n) < 0:
            b, c = c, b
        P.append([a, b, c]); N.append([n, n, n])
    for i in range(1, len(pts) - 1):
        tri(W(*pts[0], a0), W(*pts[i], a0), W(*pts[i + 1], a0), -ax)
        tri(W(*pts[0], a1), W(*pts[i], a1), W(*pts[i + 1], a1), ax)
    cen = pts.mean(0)
    for i in range(len(pts)):
        p0, p1 = pts[i], pts[(i + 1) % len(pts)]
        e = p1 - p0
        n2 = np.array([e[1], -e[0]]); n2 /= (np.linalg.norm(n2) + 1e-12)
        if np.dot(n2, (p0 + p1) / 2 - cen) < 0:
            n2 = -n2
        nw = W(n2[0], n2[1], 0.0)
        A, B, C, D = W(*p0, a0), W(*p1, a0), W(*p1, a1), W(*p0, a1)
        tri(A, B, C, nw); tri(A, C, D, nw)
    return np.array(P), np.array(N)


def slope_M(side):
    """Local frame of a roof slope: local x = u (metres up the slope from the knee top), local y = v, local z = w
    (inward, into the attic). East: v = y. West: v = -y. Returns (M, ysign)."""
    s = 1 / math.sqrt(2)
    if side == 'e':
        d, n, o, ys = (-s, 0, s), (-s, 0, -s), (AX1, 0, FA + KH), 1.0
    else:
        d, n, o, ys = (s, 0, s), (s, 0, -s), (AX0, 0, FA + KH), -1.0
    M = np.eye(4)
    M[:3, 0] = d; M[:3, 1] = (0, ys, 0); M[:3, 2] = n; M[:3, 3] = o
    return M, ys


def sbox(inst, side, u0, u1, y0, y1, w0, w1, m):
    """A box on a roof slope (u along the slope, y along the ridge, w inward from the plaster plane)."""
    M, ys = slope_M(side)
    v0, v1 = (y0, y1) if ys > 0 else (-y1, -y0)
    add(inst, xform(box(u0, v0, w0, u1, v1, w1), M), m)


def disc(inst, c, r, z0, z1, m, n=28):
    add(inst, lathe(rprof(r, z0, z1, min(0.004, (z1 - z0) * 0.45), 3), n, c), m)


def pillow(inst, c, size, tilt, m, yaw=0.0):
    c = np.array(c, float)
    hw, t0, hh = size[0] / 2, size[1], size[2] / 2
    n = 16
    us = np.linspace(-1, 1, n)
    for sg in (1, -1):
        V = np.zeros((n, n, 3))
        for i, u in enumerate(us):
            for j, v in enumerate(us):
                th = t0 * 0.5 * max(0.0, (1 - abs(u) ** 3.5) * (1 - abs(v) ** 3.5)) ** 0.55 + 0.004
                corner = 1 - 0.06 * (abs(u) * abs(v)) ** 3
                V[i, j] = (u * hw * corner, sg * th, v * hh * corner)
        add(inst, xform(grid_tris(V), T(*c) @ R('z', yaw) @ R('x', tilt)), m)


BOOKS_PAL = [(150, 178, 152), (140, 166, 196), (236, 212, 140), (244, 242, 236), (120, 150, 124), (110, 136, 176),
             (226, 196, 120), (214, 220, 226), (226, 146, 124), (176, 196, 160), (96, 120, 150), (232, 226, 208),
             (170, 190, 214), (200, 184, 150)]       # sage, dusty blue, butter, white; coral 1 in 14
BLANKETS = [(150, 178, 152), (236, 214, 150), (142, 168, 198), (246, 244, 238), (176, 198, 170), (224, 204, 150),
            (226, 150, 128), (196, 210, 226)]


def book_row(inst, xf, y0, y1, z, rng, face=1, depth=0.20, h=(0.18, 0.28), gap=None):
    """Books along y standing on z, spines facing +x (face=1, spine at x = xf, depth toward -x) or -x (face=-1)."""
    ms = kp.book_mats(BOOKS_PAL)
    page = kp.plain_mat('kit_pages', (240, 234, 218), rough=0.8)
    yy = y0
    while True:
        th = float(rng.uniform(0.020, 0.042))
        if yy + th > y1 - 0.004:
            break
        if gap and gap[0] <= yy <= gap[1]:
            yy = gap[1]; continue
        hh = float(rng.uniform(*h)); dd = depth * float(rng.uniform(0.86, 1.0))
        m = ms[int(rng.integers(len(ms)))]
        xa, xb = (xf - dd, xf) if face > 0 else (xf, xf + dd)
        add(inst, box(xa, yy, z, xb, yy + th, z + hh), m)
        add(inst, box(xa + 0.003, yy + 0.002, z + hh + 0.0004, xb - 0.003, yy + th - 0.002, z + hh + 0.0012), page)
        yy += th + 0.0016
    return yy


def basket(inst, c, size, col=(206, 184, 146)):
    """A woven basket (hessian-textured rounded box) with a rolled rim."""
    nm = f'bask_{col[0]}_{col[1]}_{col[2]}'
    if nm not in rk.MATIDX:
        mat(nm, tex=3, col=srgb(*col), p=(0.05,))
    x, y, z = c; sx, sy, sz = size
    add(inst, rbox((x, y, z + sz / 2), (sx, sy, sz), 0.025, 3), nm)
    add(inst, rbox((x, y, z + sz - 0.006), (sx + 0.012, sy + 0.012, 0.022), 0.010, 3), nm)


# ------------------------------------------------------------------------------------------- materials
def materials():
    mat('subfloor', tex=3, col=srgb(150, 146, 140), p=(0.06,))
    mat('floor', tex=1, col=srgb(226, 206, 176), col2=srgb(210, 188, 156), rough=0.4, f0=0.04, glossy=True, p=(0.19, 1.5))
    mat('afloor', tex=1, col=srgb(228, 210, 180), col2=srgb(212, 192, 160), rough=0.4, f0=0.04, glossy=True, p=(0.16, 1.6))
    mat('wall', tex=3, col=srgb(246, 246, 245), p=(0.012,))
    mat('plaster', tex=3, col=srgb(247, 247, 246), p=(0.010,))
    mat('ceiling', col=srgb(249, 249, 248))
    mat('ground', col=srgb(236, 237, 238), emis=(0.80, 0.80, 0.81))
    mat('cutface', col=srgb(252, 252, 251), emis=(0.10, 0.10, 0.10), rough=0.8)
    mat('cavity', tex=3, col=srgb(214, 222, 232), p=(0.03,))
    mat('white_cab', col=srgb(245, 245, 243), rough=0.42)
    mat('white_in', col=srgb(240, 240, 238))
    wood_mats('oak', srgb(224, 200, 166), seed=3.0)
    wood_mats('frame', srgb(218, 194, 158), seed=7.0)
    mat('rafter', tex=3, col=srgb(236, 222, 196), p=(0.02,))
    mat('joist', tex=3, col=srgb(214, 190, 152), p=(0.03,))
    mat('boards', tex=3, col=srgb(232, 232, 228), p=(0.03,))                 # roof sarking seen from inside (before)
    mat('insul', tex=6, col=srgb(238, 240, 238))                             # warm pale insulation batts
    mat('slate', tex=3, col=srgb(176, 184, 196), p=(0.03,))
    mat('canvas', col=srgb(170, 190, 180), rough=0.7)                        # the painting (Blender: paint_art.png)
    mat('backdrop', tex=9, emis=(1.35, 1.35, 1.35), p=(0.0, 1.0))
    mat('sky_up', tex=9, emis=(1.45, 1.45, 1.45), p=(0.0, 0.0))
    mat('slat', col=srgb(244, 244, 242), rough=0.35, f0=0.04, glossy=True)
    mat('marble', tex=11, col=srgb(242, 242, 240), col2=srgb(192, 196, 202), rough=0.25, f0=0.04, glossy=True, p=(0.45,))
    mat('brass', col=srgb(214, 188, 136), rough=0.3, metal=1)
    mat('steel_m', col=srgb(210, 212, 216), rough=0.28, metal=1)
    mat('alu', col=srgb(206, 208, 212), rough=0.3, metal=1)
    mat('glass', col=srgb(230, 236, 240), rough=0.05, f0=0.08, glossy=True)
    mat('rug', tex=7, col=srgb(246, 244, 238), col2=srgb(140, 166, 198), p=(0, 0.12))     # dusty blue + white runner
    mat('rug_a', tex=7, col=srgb(244, 242, 236), col2=srgb(150, 172, 200), p=(1, 0.18))   # attic rug
    mat('cush_blue', tex=6, col=srgb(140, 166, 198))                          # window seat cushion (the accent)
    mat('cush_w', tex=6, col=srgb(240, 238, 232))
    mat('cush_s', tex=6, col=srgb(160, 184, 160))
    mat('cush_b', tex=6, col=srgb(236, 214, 150))
    mat('throw', tex=5, col=srgb(236, 232, 224), p=(2, 0.015))
    mat('ceramic', col=srgb(246, 245, 242), rough=0.22, f0=0.04, glossy=True)
    mat('ceramic_s', col=srgb(180, 200, 182), rough=0.25, f0=0.04, glossy=True)
    mat('shade', col=srgb(248, 246, 242), rough=0.8)
    mat('bulb', col=(0, 0, 0), emis=(9.0, 8.6, 7.8))
    mat('downl', col=(0, 0, 0), emis=(6.0, 5.9, 5.7))
    mat('strip_on', col=(0, 0, 0), emis=(12.0, 11.0, 9.4))
    mat('strip_off', col=srgb(236, 236, 232), rough=0.5)
    mat('xr_glow', col=srgb(150, 186, 226), emis=(0.60, 1.00, 1.70))       # x-ray outline (cool blue)
    mat('hinge_m', col=srgb(110, 146, 200), rough=0.22, f0=0.3, glossy=True, emis=(0.22, 0.38, 0.70))   # dusty-blue hinges
    mat('magnet', col=srgb(120, 128, 140), rough=0.3, metal=1)
    mat('pulse', col=srgb(190, 220, 250), emis=(1.6, 2.4, 3.6))
    mat('leaf2', col=srgb(84, 128, 66))
    mat('page', col=srgb(244, 240, 228), rough=0.8)
    mat('lamp_w', col=srgb(244, 244, 242), rough=0.35, f0=0.04, glossy=True)
    for nm, c in (('c_sage', (150, 178, 152)), ('c_blue', (140, 166, 198)), ('c_butter', (236, 214, 150)),
                  ('c_white', (246, 244, 240)), ('c_coral', (226, 146, 124)), ('c_sand', (214, 196, 166)),
                  ('c_grey', (196, 200, 206))):
        mat(nm, col=srgb(*c), rough=0.55)


def kit_looks():
    if ph is None or not KIT:
        return
    import paint_art
    png = os.path.join(HERE, '..', '..', '.render', 'painting_door', 'painting.png')
    if not os.path.exists(png):
        paint_art.make(png)
    ph.texture('floor', 'laminate_floor_02', rot=90, tint=srgb(228, 208, 178), tint_amount=0.75, rough=0.9)
    ph.texture('afloor', 'laminate_floor_02', rot=0, tint=srgb(230, 212, 182), tint_amount=0.75, rough=0.9)
    for nm, col in (('oak', srgb(224, 200, 166)), ('frame', srgb(218, 194, 158))):
        for i, ax in enumerate('xyz'):
            ph.texture(f'{nm}_{ax}', 'oak_veneer_01', tile=0.9, tint=col, tint_amount=0.85, grain=i, rough=0.85, normal=0.6)
    for m in ('wall', 'plaster'):
        ph.texture(m, 'white_plaster_02', tile=1.6, tint=rk.MATS[rk.MATIDX[m]][1:4], detail=0.18, normal=0.3)
    ph.texture('rafter', 'oak_veneer_01', tile=0.6, tint=srgb(238, 226, 202), tint_amount=0.9, grain=0, rough=0.9, normal=0.4)
    ph.texture('joist', 'oak_veneer_01', tile=0.6, tint=srgb(214, 190, 152), tint_amount=0.9, grain=1, rough=0.9, normal=0.4)
    ph.texture('boards', 'oak_veneer_01', tile=0.8, tint=srgb(232, 232, 228), tint_amount=0.9, grain=1, rough=0.9, normal=0.3)
    ph.texture('marble', 'marble_01', tile=0.8, tint=srgb(242, 242, 240), tint_amount=0.6, rough=0.6, detail=0.6)
    for m, tex, tile in (('cush_blue', 'rough_linen', 0.2), ('cush_w', 'rough_linen', 0.2), ('cush_s', 'rough_linen', 0.2),
                         ('cush_b', 'knitted_fleece', 0.14), ('throw', 'knitted_fleece', 0.14), ('insul', 'knitted_fleece', 0.3)):
        ph.texture(m, tex, tile=tile, tint=rk.MATS[rk.MATIDX[m]][1:4], detail=0.5, normal=0.8)
        ph.shade(m, sheen=0.3)
    for m in ('rug', 'rug_a'):
        ph.shade(m, sheen=0.3)
    for m in [n for n in rk.MATIDX if n.startswith('bask_')]:
        ph.texture(m, 'hessian_230', tile=0.12, tint=rk.MATS[rk.MATIDX[m]][1:4], detail=0.6, normal=0.9)
    ph.image('canvas', png, tile=(FRM[1] - FRM[0] - 2 * FRW, FRM[3] - FRM[2] - 2 * FRW),
             centre=((FRM[0] + FRM[1]) / 2, (FRM[2] + FRM[3]) / 2), rough=0.75)


# ------------------------------------------------------------------------------------------- the landing
def build_landing():
    r = 'room'
    add('lfloor', box(-0.12, 0.0, -0.30, LW + 0.12, LD, -0.012), 'subfloor')
    add('lfloor', box(0.0, 0.0, -0.012, LW, LD, 0.0), 'floor')
    add('lcut', box(-0.12, -0.004, -0.30, LW + 0.12, 0.0, -0.012), 'cutface')
    add('ground', box(-30, -30, -3.05, 30, 30, -3.0), 'ground')
    for b in (box(-16, -16, -3.0, 16, -15.9, 16), box(-16, 15.9, -3.0, 16, 16, 16), box(-16, -16, -3.0, -15.9, 16, 16),
              box(15.9, -16, -3.0, 16, 16, 16), box(-16, -16, 15.9, 16, 16, 16)):
        add('studio', b, 'ground')                           # a pale studio box: the cutaways float in it
    # west wall with the window (blinds, stone sill)
    y0, y1, z0, z1 = WIN
    for b in (box(-0.12, 0.0, -0.012, 0, y0, HL), box(-0.12, y1, -0.012, 0, LD, HL),
              box(-0.12, y0, -0.012, 0, y1, z0), box(-0.12, y0, z1, 0, y1, HL)):
        add(r, b, 'wall')
    for b in (box(-0.10, y0, z0, -0.02, y0 + 0.05, z1), box(-0.10, y1 - 0.05, z0, -0.02, y1, z1),
              box(-0.10, y0 + 0.05, z1 - 0.05, -0.02, y1 - 0.05, z1), box(-0.10, y0 + 0.05, z0, -0.02, y1 - 0.05, z0 + 0.04)):
        add(r, b, 'white_cab')
    add('sill', box(-0.02, y0 - 0.05, z0 - 0.04, 0.16, y1 + 0.05, z0), 'marble')
    add('backdrop', box(-3.2, -5, -2, -3.15, 8, 6), 'backdrop')
    yb0, yb1 = y0 + 0.03, y1 - 0.03
    add('blinds', rbox((0.05, (yb0 + yb1) / 2, z1 - 0.03), (0.05, yb1 - yb0, 0.045), 0.006, 3), 'slat')
    top, bot = z1 - 0.07, z0 + 0.05
    for i in range(NSL):
        z = top - i * (top - bot) / (NSL - 1)
        add('blinds', xform(box(-0.022, yb0 + 0.004, -0.0015, 0.022, yb1 - 0.004, 0.0015), T(0.05, 0, z) @ R('y', math.radians(32))), 'slat')
    # east wall (hidden in the section shots)
    add('lwall_e', box(LW, 0.0, -0.012, LW + 0.12, LD, HL), 'wall')
    add('lwall_e', box(LW - 0.012, 0.012, 0, LW, LD - 0.012, 0.07), 'white_cab')
    # north wall: a grid of pieces around the opening (x-ray pockets, the section cut at ZC)
    x0, x1, oz0, oz1 = OP
    add('nw_a', box(-0.12, LD, -0.012, 0.55, NW1, HL), 'wall')
    add('nw_b', box(2.40, LD, -0.012, LW + 0.12, NW1, HL), 'wall')
    add('nw_cb', box(0.55, LD, -0.012, x0, NW1, oz0), 'wall')              # west jamb column, under the pocket
    PK = LD + 0.075                                                          # pockets: the front skin fades, a back stays
    add('xh_lo', box(0.55, LD, oz0, x0, PK, ZC), 'wall')                  # hinge pocket (fades), lower half
    add('xh_hi', box(0.55, LD, ZC, x0, PK, oz1), 'wall')                  # hinge pocket, upper half
    add('pk_back', box(0.55, PK + 0.028, oz0, x0, NW1, oz1), 'cavity')
    add('pk_back', box(0.55, PK, oz0, 0.60, PK + 0.028, oz1), 'joist')         # a stud and the jamb timber in the cavity
    add('pk_back', box(1.06, PK, oz0, x0, PK + 0.028, oz1), 'joist')
    add('pk_back_e', box(x1, PK + 0.028, oz0, 2.40, NW1, 0.80), 'cavity')
    add('pk_back_e', box(2.35, PK, oz0, 2.40, PK + 0.028, 0.80), 'joist')
    add('nw_ct', box(0.55, LD, oz1, x0, NW1, HL), 'wall')
    add('nw_sill', box(x0, LD, -0.012, x1, NW1, oz0), 'wall')
    add('nw_head', box(x0, LD, oz1, x1, NW1, HL), 'wall')
    add('nw_eb', box(x1, LD, -0.012, 2.40, NW1, oz0), 'wall')
    add('xl_pk', box(x1, LD, oz0, 2.40, PK, 0.80), 'wall')                # latch pocket (fades)
    add('nw_em', box(x1, LD, 0.80, 2.40, NW1, ZC), 'wall')
    add('nw_eh', box(x1, LD, ZC, 2.40, NW1, oz1), 'wall')
    add('nw_et', box(x1, LD, oz1, 2.40, NW1, HL), 'wall')
    # cut caps at the section height (visible only in the top-down section)
    for nm, a, b in (('cap_w', -0.12, x0), ('cap_e', x1, LW + 0.12)):
        add('cap_sec', box(a, LD, ZC - 0.002, b, NW1, ZC), 'cutface')
    # skirting
    for b in (box(0.0, LD - 0.012, 0, 1.02, LD, 0.07), box(2.18, LD - 0.012, 0, LW, LD, 0.07),
              box(0.0, 0.012, 0, 0.012, y0, 0.07), box(0.0, y1, 0, 0.012, LD - 0.012, 0.07)):
        add(r, b, 'white_cab')
    for xc, yc in ((0.9, 1.2), (2.5, 1.2)):
        add('downl', lathe([(0, HL - 0.004), (0.045, HL - 0.004), (0.045, HL - 0.001), (0, HL - 0.001)], 20, (xc, yc)), 'downl')
    # the balustrade on the open south edge (the stair down): white posts, an oak rail
    for i in range(11):
        xx = 0.10 + i * 0.30
        add('balus', box(xx - 0.016, 0.03, 0.0, xx + 0.016, 0.062, 0.90), 'white_cab')
    add('balus', box(0.0, 0.02, 0.90, LW, 0.075, 0.94), 'oak_x')
    # picture light above the painting (brass)
    cx = (FRM[0] + FRM[1]) / 2
    add('plight', box(cx - 0.03, LD - 0.012, 2.40, cx + 0.03, LD, 2.47), 'brass')
    add('plight', tube([(cx, LD - 0.01, 2.44), (cx, LD - 0.13, 2.47)], 0.008, 8), 'brass')
    add('plight', lathe([(0, -0.025), (0.028, -0.025), (0.028, 0.025), (0, 0.025)], 18), 'brass')
    rk.INST['plight'][-1] = (xform((rk.INST['plight'][-1][0], rk.INST['plight'][-1][1]), T(cx, LD - 0.15, 2.47) @ R('y', math.pi / 2))[0].astype(np.float32),
                             xform((rk.INST['plight'][-1][0], rk.INST['plight'][-1][1]), T(cx, LD - 0.15, 2.47) @ R('y', math.pi / 2))[1].astype(np.float32),
                             rk.INST['plight'][-1][2])
    add('plight', box(cx - 0.32, LD - 0.18, 2.445, cx + 0.32, LD - 0.12, 2.49), 'brass')
    # runner rug, console with a lamp and a bowl, a stool
    add('rug', rbox((1.60, 1.25, 0.006), (2.50, 0.78, 0.012), 0.005, 3), 'rug')
    wood('console', 2.84, 0.55, 0.80, 3.18, 1.75, 0.83, 'oak')
    for yy in (0.58, 1.70):
        add('console', box(2.86, yy, 0.0, 2.90, yy + 0.04, 0.80), 'oak_z')
        add('console', box(3.12, yy, 0.0, 3.16, yy + 0.04, 0.80), 'oak_z')
    wood('console', 2.86, 0.58, 0.18, 3.16, 1.74, 0.20, 'oak')
    rng = np.random.default_rng(5)
    book_row('console', 3.00, 0.70, 1.05, 0.20, rng, face=-1, depth=0.14, h=(0.16, 0.22))
    basket('console', (3.01, 1.40, 0.20), (0.26, 0.40, 0.18), (206, 184, 146))
    add('lamp', lathe([(0, 0.83), (0.07, 0.83), (0.08, 0.86), (0.05, 1.05), (0.02, 1.08), (0, 1.08)], 24, (3.02, 1.52)), 'ceramic_s')
    add('lamp', lathe([(0.0, 1.06), (0.16, 1.06), (0.12, 1.28), (0.0, 1.28)], 28, (3.02, 1.52)), 'shade')
    add('lamp_on', ellipsoid((3.02, 1.52, 1.14), (0.035, 0.035, 0.035), 10), 'bulb')
    # art on the east wall (a small abstract print) and the south-east balustrade end post
    add('eart', box(LW - 0.025, 0.85, 1.30, LW, 1.45, 1.90), 'frame_x')
    add('eart', box(LW - 0.028, 0.88, 1.33, LW - 0.025, 1.42, 1.87), 'c_sage')


def build_door():
    """The secret door: leaf + thick frame + canvas, all riding door_M(t). Split at ZC for the section shot."""
    lx0, lx1, ly0, ly1, lz0, lz1 = LEAF
    fx0, fx1, fz0, fz1 = FRM
    fy0, fy1 = FRM_Y
    for half, (za, zb) in (('lo', (None, ZC)), ('hi', (ZC, None))):
        def cl(a, b):
            a2 = a if za is None else max(a, za)
            b2 = b if zb is None else min(b, zb)
            return (a2, b2) if b2 > a2 + 1e-6 else None
        lp = f'dr_{half}'
        z = cl(lz0, lz1)
        if z:
            add(lp, box(lx0, ly0, z[0], lx1, ly1, z[1]), 'white_in')              # the leaf (a white-painted panel)
            add(lp, box(lx0, fy1, z[0], lx1, ly0, z[1]), 'white_in')               # back of the frame to the leaf
        # frame: stiles and rails (pale oak), with an inner lip
        for (a, b, c, d) in ((fx0, fx0 + FRW, fz0, fz1), (fx1 - FRW, fx1, fz0, fz1),
                             (fx0 + FRW, fx1 - FRW, fz0, fz0 + FRW), (fx0 + FRW, fx1 - FRW, fz1 - FRW, fz1)):
            z = cl(c, d)
            if z:
                wood(f'dr_fr_{half}', a, fy0, z[0], b, fy1, z[1], 'frame')
        for (a, b, c, d) in ((fx0 + FRW, fx0 + FRW + 0.015, fz0 + FRW, fz1 - FRW), (fx1 - FRW - 0.015, fx1 - FRW, fz0 + FRW, fz1 - FRW),
                             (fx0 + FRW + 0.015, fx1 - FRW - 0.015, fz0 + FRW, fz0 + FRW + 0.015),
                             (fx0 + FRW + 0.015, fx1 - FRW - 0.015, fz1 - FRW - 0.015, fz1 - FRW)):
            z = cl(c, d)
            if z:
                add(f'dr_fr_{half}', box(a, fy0 + 0.035, z[0], b, fy1, z[1]), 'frame_z' if d - c > b - a else 'frame_x')
        z = cl(fz0 + FRW + 0.015, fz1 - FRW - 0.015)
        if z:
            add(f'dr_cv_{half}', box(fx0 + FRW + 0.015, fy0 + 0.050, z[0], fx1 - FRW - 0.015, fy1, z[1]), 'canvas')
    # section caps on the door's cut (ride the door)
    add('dr_cap', box(lx0, fy0, ZC - 0.002, lx1, ly1, ZC), 'cutface')
    # the latch strike plate on the leaf's east edge (steel) and the hinge arms on the west edge
    add('dr_plate', box(lx1 - 0.004, ly0 + 0.01, 0.42, lx1, ly1 - 0.01, 0.56), 'steel_m')
    for zh in (0.72, 1.78):
        add('dr_harm', box(lx0, ly0 + 0.015, zh - 0.06, lx0 + 0.02, ly1 - 0.015, zh + 0.06), 'hinge_m')
    # x-ray outline of the door leaf (glows in line 3; rides the door)
    e = 0.006
    pts = [(lx0, ly0 - 0.002, lz0), (lx1, ly0 - 0.002, lz0), (lx1, ly0 - 0.002, lz1), (lx0, ly0 - 0.002, lz1), (lx0, ly0 - 0.002, lz0)]
    add('dr_outline', tube([(p[0], FRM_Y[0] - 0.004, p[2]) for p in pts], e, 6, caps=True), 'xr_glow')


DOOR_PIECES = ['dr_lo', 'dr_hi', 'dr_fr_lo', 'dr_fr_hi', 'dr_cv_lo', 'dr_cv_hi', 'dr_cap', 'dr_plate', 'dr_harm', 'dr_outline']


def build_hardware():
    """Concealed hinges in the west jamb, the magnetic latch in the east jamb, the gap outline (line 5)."""
    for i, zh in enumerate((0.72, 1.78)):
        add(f'hinge{i}', box(0.90, LD + 0.030, zh - 0.09, 1.06, LD + 0.050, zh + 0.09), 'hinge_m')      # jamb leaf
        for dz in (-0.09, -0.03, 0.03):
            add(f'hinge{i}', tube([(1.075, LD + 0.040, zh + dz), (1.075, LD + 0.040, zh + dz + 0.058)], 0.022, 16), 'hinge_m')   # knuckles
        add(f'hinge{i}', box(1.075, LD + 0.034, zh - 0.08, 1.11, LD + 0.046, zh + 0.08), 'hinge_m')     # door leaf
        for dz in (-0.05, 0.05):
            add(f'hinge{i}', tube([(0.95, LD + 0.030, zh + dz), (0.95, LD + 0.026, zh + dz)], 0.009, 10), 'steel_m')   # screws
        # glowing outline around the pocketed hinge
        o = [(0.86, LD - 0.003, zh - 0.12), (1.12, LD - 0.003, zh - 0.12), (1.12, LD - 0.003, zh + 0.12),
             (0.86, LD - 0.003, zh + 0.12), (0.86, LD - 0.003, zh - 0.12)]
        add(f'hglow{i}', tube(o, 0.009, 6, caps=True), 'xr_glow')
    add('latch', box(OP[1], LD + 0.015, 0.43, OP[1] + 0.10, NW1 - 0.015, 0.55), 'magnet')
    add('latch', box(OP[1], LD + 0.02, 0.445, OP[1] + 0.006, NW1 - 0.02, 0.535), 'steel_m')
    o = [(OP[1] - 0.01, LD - 0.003, 0.415), (OP[1] + 0.115, LD - 0.003, 0.415), (OP[1] + 0.115, LD - 0.003, 0.565),
         (OP[1] - 0.01, LD - 0.003, 0.565), (OP[1] - 0.01, LD - 0.003, 0.415)]
    add('lglow', tube(o, 0.005, 6, caps=True), 'xr_glow')
    add('pulse', ellipsoid((OP[1] + 0.02, (LD + NW1) / 2, 0.49), (0.05, 0.05, 0.05), 12), 'pulse')
    # the gap outline in plan (the section): along the jamb gaps and behind the frame overlap
    z = ZC + 0.004
    for xa, xf in ((OP[0] + 0.006, FRM[0]), (OP[1] - 0.006, FRM[1])):
        add('gapline', tube([(xf, LD - 0.001, z), (xa, LD - 0.001, z), (xa, NW1, z)], 0.010, 8, caps=True), 'xr_glow')


# ------------------------------------------------------------------------------------------- the stair and shaft
def build_shaft():
    r = 'shaft'
    add(r, box(SHW[0], NW1, -0.012, SHW[1], STOP, HL), 'wall')                   # west wall (up to the old ceiling)
    add(r, box(SHW[0], WELL[2], HL, SHW[1], STOP, FA - 0.025), 'wall')           # ... and up the stairwell to the boards
    add('sh_e', box(SHE[0], NW1, -0.012, SHE[1], STOP, HL), 'wall')              # east wall (cut in the section shots)
    add('sh_e', box(SHE[0], WELL[2], HL, SHE[1], STOP, FA - 0.025), 'wall')
    add('sec_cap', box(SHE[1], NW1, HL - 0.01, SHE[1] + 0.006, WELL[2], FA), 'cutface')   # the floor sandwich's cut side
    add('sh_n', box(SHW[0], STOP, -0.012, SHE[1], STOP + 0.12, FA - 0.2), 'wall')   # end wall under the top
    add(r, box(SHW[1], NW1, -0.012, SHE[0], SY0, 0.0), 'floor')
    add(r, box(SHW[1], SY0, -0.012, SHE[0], STOP, 0.0), 'white_in')
    # the handrail on the west wall (oak) with brackets
    a = (SHW[1] + 0.05, SY0 - 0.25, 0.90)
    b = (SHW[1] + 0.05, STOP - 0.10, 0.90 + (STOP - 0.10 - SY0) / GO * RISE)
    add('s_rail', tube([a, b], 0.022, 12), 'oak_y')
    for k in range(4):
        f = (k + 0.5) / 4
        p = (SHW[1] + 0.002, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f - 0.02)
        add('s_rail', tube([p, (p[0] + 0.048, p[1], p[2] + 0.015)], 0.007, 8), 'brass')
    # stringers (oak) against both walls
    for xa, xb, nm in ((SX[0] - 0.02, SX[0] + 0.01, 's_str_w'), (SX[1] - 0.01, SX[1] + 0.02, 's_str_e')):
        poly = [(SY0 - 0.02, -0.0), (SY0 - 0.02, 0.28), (STOP, FA + 0.02), (STOP, FA - 0.30)]
        add(nm, prism(poly, xa, xb, axis='x'), 'oak_x')
    for k in range(1, NTR + 1):
        y0 = SY0 + GO * (k - 1); zt = RISE * k
        nm = f'tr{k}'
        wood(nm, SX[0] + 0.01, y0 - 0.025, zt - 0.035, SX[1] - 0.01, y0 + GO, zt, 'oak')       # tread with nosing
        add(nm, box(SX[0] + 0.01, y0, zt - RISE, SX[1] - 0.01, y0 + 0.018, zt - 0.035), 'white_cab')   # riser


# ------------------------------------------------------------------------------------------- the attic shell
SLOPE_LAYERS = dict(plaster=(-0.012, 0.0), insul=(-0.140, -0.016), boards=(-0.185, -0.160), slate=(-0.225, -0.188))


def slope_panels(inst, side, w, m, yr=(AY0, AY1), skip_win=False, u_max=None):
    """Panels of one layer on a slope between the gables, split around the roof window on the east slope."""
    L = (XRG - AX0) * math.sqrt(2) if u_max is None else u_max
    y0, y1 = yr
    if side == 'e' and skip_win:
        wy0, wy1, u0, u1 = RWIN
        sbox(inst, side, 0.0, L, y0, wy0, *w, m)
        sbox(inst, side, 0.0, L, wy1, y1, *w, m)
        sbox(inst, side, 0.0, u0, wy0, wy1, *w, m)
        sbox(inst, side, u1, L, wy0, wy1, *w, m)
    else:
        sbox(inst, side, 0.0, L, y0, y1, *w, m)


def build_attic():
    L = (XRG - AX0) * math.sqrt(2)
    # joists over the landing + shaft (always there), the old ceiling below them is the landing ceiling
    for i in range(12):
        yy = 0.15 + i * 0.55
        for xa, xb in ((AX0, SHW[0]), (SHE[1], AX1)) if WELL[2] - 0.05 < yy < WELL[3] else ((AX0, AX1),):
            add('joists', box(xa, yy - 0.03, HL + 0.02, xb, yy + 0.03, FA - 0.02), 'joist')
    add('joists', box(WELL[0], WELL[2] - 0.06, HL + 0.02, WELL[1], WELL[2], FA - 0.02), 'joist')
    for b in (box(AX0, AY0, HL, AX1, WELL[2], HL + 0.02), box(AX0, WELL[3], HL, AX1, AY1, HL + 0.02),
              box(AX0, WELL[2], HL, SHW[0], WELL[3], HL + 0.02), box(SHE[1], WELL[2], HL, AX1, WELL[3], HL + 0.02)):
        add('a_base', b, 'ceiling')                                            # the ceiling boards seen between joists
    # floorboards (5 groups sliding in), around the stairwell
    bands = [(AY0, 1.30), (1.30, 2.60), (2.60, WELL[2]), (WELL[2], WELL[3]), (WELL[3], AY1)]
    for i, (ya, yb) in enumerate(bands):
        nm = f'fb{i}'
        if i == 3:
            add(nm, box(AX0, ya, FA - 0.02, WELL[0] + 0.02, yb, FA), 'afloor')
            add(nm, box(WELL[1] - 0.02, ya, FA - 0.02, AX1, yb, FA), 'afloor')
        else:
            add(nm, box(AX0, ya, FA - 0.02, AX1, yb, FA), 'afloor')
    add('a_cut', box(AX0, AY0 - 0.004, HL, AX1, AY0, FA), 'cutface')
    # knee walls (plaster) and their cut
    for xa, xb in ((AX0 - 0.10, AX0), (AX1, AX1 + 0.10)):
        add('knee', box(xa, AY0, FA, xb, AY1, FA + KH), 'plaster')
    # rafters (pale timber, always) on both slopes; the roof-window trimmer bay has no middle rafter
    for side in ('e', 'w'):
        for yy in RAF_Y:
            if side == 'e' and RWIN[0] < yy < RWIN[1]:
                continue
            sbox('rafters', side, -0.05, L - 0.02, yy - 0.03, yy + 0.03, -0.15, 0.07, 'rafter')
        if side == 'e':
            for uu in (RWIN[2] - 0.04, RWIN[3]):
                sbox('rafters', 'e', uu, uu + 0.04, RWIN[0] + 0.03, RWIN[1] - 0.03, -0.15, 0.05, 'rafter')
    add('ridge', box(XRG - 0.07, AY0 - 0.05, ZR - 0.16, XRG + 0.07, AY1 + 0.05, ZR + 0.05), 'rafter')
    # roof layers: boards + slate (always), insulation and plaster (built in line 7)
    for side in ('e', 'w'):
        slope_panels('roof', side, SLOPE_LAYERS['boards'], 'boards', yr=(AY0 - 0.15, AY1 + 0.15), skip_win=True)
        slope_panels('roof', side, SLOPE_LAYERS['slate'], 'slate', yr=(AY0 - 0.15, AY1 + 0.15), skip_win=True, u_max=L + 0.12)
        slope_panels(f'plaster_{side}', side, SLOPE_LAYERS['plaster'], 'plaster', skip_win=True)
    # insulation batts between the rafters (pop in one bay at a time)
    k = 0
    for side in ('e', 'w'):
        for a, b in zip([AY0] + RAF_Y, RAF_Y + [AY1]):
            ya, yb = a + 0.035, b - 0.035
            if side == 'e' and RWIN[0] - 0.05 < (a + b) / 2 < RWIN[1] + 0.05:
                for ua, ub in ((0.02, RWIN[2] - 0.05), (RWIN[3] + 0.05, L - 0.08)):
                    sbox(f'ins{k}', side, ua, ub, ya, yb, *SLOPE_LAYERS['insul'], 'insul')
            else:
                sbox(f'ins{k}', side, 0.02, L - 0.08, ya, yb, *SLOPE_LAYERS['insul'], 'insul')
            k += 1
    # slope cut faces at the south section (white)
    for side in ('e', 'w'):
        sbox('a_scut', side, -0.05, L + 0.12, AY0 - 0.004, AY0, -0.225, 0.0, 'cutface')
    # gables: north (solid), south (the section face; has a window)
    poly = [(AX0 - 0.1, FA), (AX1 + 0.1, FA), (AX1 + 0.1, FA + KH - 0.1), (XRG, ZR + 0.1), (AX0 - 0.1, FA + KH - 0.1)]
    add('gable_n', prism(poly, AY1, AY1 + 0.12, 'y'), 'plaster')
    x0, x1, d0, d1 = GWIN
    gz0, gz1 = FA + d0, FA + d1
    pieces = [[(AX0, FA), (AX1, FA), (AX1, FA + KH), (AX1 - (gz0 - FA - KH), gz0), (AX0 + (gz0 - FA - KH), gz0), (AX0, FA + KH)],
              [(AX0 + (gz0 - FA - KH), gz0), (x0, gz0), (x0, zslope(x0))],
              [(x1, gz0), (AX1 - (gz0 - FA - KH), gz0), (x1, zslope(x1))],
              [(x0, gz1), (x1, gz1), (x1, zslope(x1)), (XRG, ZR), (x0, zslope(x0))]]
    for pl in pieces:
        add('gable_s', prism(pl, AY0 - 0.12, AY0, 'y'), 'plaster')
    for b in (box(x0, AY0 - 0.10, gz0, x0 + 0.05, AY0 - 0.02, gz1), box(x1 - 0.05, AY0 - 0.10, gz0, x1, AY0 - 0.02, gz1),
              box(x0 + 0.05, AY0 - 0.10, gz0, x1 - 0.05, AY0 - 0.02, gz0 + 0.05), box(x0 + 0.05, AY0 - 0.10, gz1 - 0.05, x1 - 0.05, AY0 - 0.02, gz1),
              box((x0 + x1) / 2 - 0.02, AY0 - 0.10, gz0 + 0.05, (x0 + x1) / 2 + 0.02, AY0 - 0.02, gz1 - 0.05)):
        add('gable_s', b, 'white_cab')
    L2 = L
    wy0, wy1, u0, u1 = RWIN
    sbox('rpatch', 'e', u0, u1, wy0, wy1, *SLOPE_LAYERS['boards'], 'boards')
    sbox('rpatch', 'e', u0, u1, wy0, wy1, *SLOPE_LAYERS['slate'], 'slate')
    add('gsky', box(x0 - 1.5, -3.2, gz0 - 1.0, x1 + 1.5, -3.15, gz1 + 1.2), 'backdrop')
    # the roof window (east slope): frame, glass, lining, sky plane outside
    wy0, wy1, u0, u1 = RWIN
    sbox('rwin', 'e', u0, u1, wy0, wy0 + 0.05, -0.23, 0.0, 'white_cab')
    sbox('rwin', 'e', u0, u1, wy1 - 0.05, wy1, -0.23, 0.0, 'white_cab')
    sbox('rwin', 'e', u0, u0 + 0.05, wy0 + 0.05, wy1 - 0.05, -0.23, 0.0, 'white_cab')
    sbox('rwin', 'e', u1 - 0.05, u1, wy0 + 0.05, wy1 - 0.05, -0.23, 0.0, 'white_cab')
    sbox('rwin', 'e', u0 + 0.05, u1 - 0.05, (wy0 + wy1) / 2 - 0.02, (wy0 + wy1) / 2 + 0.02, -0.20, -0.16, 'white_cab')
    sbox('rglass', 'e', u0 + 0.05, u1 - 0.05, wy0 + 0.05, wy1 - 0.05, -0.19, -0.185, 'glass')
    sbox('rsky', 'e', u0 - 1.6, u1 + 1.8, wy0 - 1.8, wy1 + 1.8, -2.6, -2.58, 'sky_up')
    # the stairwell balustrade (white posts, oak rail) around the opening
    x0w, x1w, y0w, y1w = WELL
    runs = [((x0w - 0.04, y0w - 0.02), (x0w - 0.04, y1w - 0.35)), ((x1w + 0.04, y0w - 0.02), (x1w + 0.04, y1w - 0.35)),
            ((x0w - 0.04, y0w - 0.04), (x1w + 0.04, y0w - 0.04))]
    for (ax, ay), (bx, by) in runs:
        n = max(2, int(math.hypot(bx - ax, by - ay) / 0.26) + 1)
        for i in range(n):
            f = i / (n - 1)
            px, py = ax + (bx - ax) * f, ay + (by - ay) * f
            add('a_bal', box(px - 0.016, py - 0.016, FA, px + 0.016, py + 0.016, FA + 0.90), 'white_cab')
        add('a_bal', tube([(ax, ay, FA + 0.92), (bx, by, FA + 0.92)], 0.024, 10), 'oak_y')
    # ridge strip lights (off / on)
    add('strip_off', box(XRG - 0.03, 0.2, ZR - 0.165, XRG + 0.03, AY1 - 0.2, ZR - 0.16), 'strip_off')
    add('strip_on', box(XRG - 0.03, 0.2, ZR - 0.166, XRG + 0.03, AY1 - 0.2, ZR - 0.16), 'strip_on')


# ------------------------------------------------------------------------------------------- attic storage
DRW = []          # (piece, y0, y1, z0, z1) drawers of the west knee wall
CUB = []          # cubby fill pieces in fill order
CUB_UNITS = []


def carcass_x(inst, xf, face, y0, y1, z0, z1, cols, rows, depth=KF):
    """An open cubby unit against a knee wall; xf = front face, face = +1 (opens east) / -1 (opens west).
    Returns the list of cubby cells (ya, yb, za, zb)."""
    xb = xf - face * depth
    xa_, xb_ = min(xf, xb), max(xf, xb)
    t = 0.022
    wood(inst, xa_, y0, z0, xb_, y0 + t, z1, 'oak')
    wood(inst, xa_, y1 - t, z0, xb_, y1, z1, 'oak')
    wood(inst, xa_, y0 + t, z1 - t, xb_, y1 - t, z1, 'oak')
    wood(inst, xa_, y0 + t, z0, xb_, y1 - t, z0 + 0.06, 'oak')
    bx = xb - face * 0.0
    add(inst, box(min(xb, xb + face * 0.012), y0 + t, z0 + 0.06, max(xb, xb + face * 0.012), y1 - t, z1 - t), 'white_in')
    cells = []
    cw = (y1 - y0 - 2 * t - (cols - 1) * t) / cols
    ch = (z1 - z0 - 0.06 - t - (rows - 1) * t) / rows
    for c in range(1, cols):
        ya = y0 + t + c * cw + (c - 1) * t
        wood(inst, xa_ + (0.012 if face < 0 else 0), ya, z0 + 0.06, xb_ - (0.012 if face > 0 else 0), ya + t, z1 - t, 'oak')
    for rr in range(1, rows):
        za = z0 + 0.06 + rr * ch + (rr - 1) * t
        for c in range(cols):
            ya = y0 + t + c * (cw + t)
            wood(inst, xa_ + (0.012 if face < 0 else 0), ya, za, xb_ - (0.012 if face > 0 else 0), ya + cw, za + t, 'oak')
    for rr in range(rows):
        for c in range(cols):
            ya = y0 + t + c * (cw + t)
            za = z0 + 0.06 + rr * (ch + t)
            cells.append((ya, ya + cw, za, za + ch))
    return cells


def fill_cell(inst, xf, face, cell, kind, rng, depth=KF):
    ya, yb, za, zb = cell
    h = zb - za
    if kind == 'books':
        book_row(inst, xf - face * 0.02, ya + 0.01, yb - 0.01, za, rng, face=face, depth=min(0.26, depth - 0.1), h=(0.72 * h, 0.94 * h))
    elif kind == 'basket':
        col = [(206, 184, 146), (222, 206, 176), (190, 170, 136)][int(rng.integers(3))]
        basket(inst, (xf - face * (depth / 2 - 0.02), (ya + yb) / 2, za), (depth - 0.10, yb - ya - 0.05, 0.78 * h), col)
        if True:
            c = BLANKETS[int(rng.integers(len(BLANKETS)))]
            m = kp.fabric_mat(f'ff_knitted_fleece_{c[0]}_{c[1]}_{c[2]}', c, 'knitted_fleece')
            add(inst, rbox((xf - face * (depth / 2 - 0.02), (ya + yb) / 2, za + 0.78 * h), (depth - 0.16, yb - ya - 0.10, 0.08), 0.035, 3), m)
    elif kind == 'folded':
        cols = [BLANKETS[int(rng.integers(len(BLANKETS)))] for _ in range(4)]
        kp.folded(inst, xf - face * (depth / 2), (ya + yb) / 2, za, (depth - 0.12, yb - ya - 0.06, 0.055), cols,
                  max(2, int(0.85 * h / 0.055)), rng, axis='y', tex='knitted_fleece')
    elif kind == 'lidded':
        w = (yb - ya - 0.05) / 2
        for k in range(2):
            c = BLANKETS[int(rng.integers(len(BLANKETS)))]
            kp.boxed(inst, (xf - face * (depth / 2 - 0.02), ya + 0.02 + w / 2 + k * (w + 0.01), za), (depth - 0.12, w, 0.70 * h),
                     print_='stripes' if k else 'dots', palette=[c, (250, 248, 242)], seed=int(rng.integers(99)), yaw=90)
            kp.boxed(inst, (xf - face * (depth / 2 - 0.02), ya + 0.02 + w / 2 + k * (w + 0.01), za + 0.70 * h), (depth - 0.10, w + 0.012, 0.05),
                     print_='melange', palette=[c, c], seed=3, yaw=90)
        c = BLANKETS[int(rng.integers(len(BLANKETS)))]
        m = kp.fabric_mat(f'ff_knitted_fleece_{c[0]}_{c[1]}_{c[2]}', c, 'knitted_fleece')
        add(inst, rbox((xf - face * (depth / 2), (ya + yb) / 2, za + 0.75 * h + 0.05), (depth - 0.16, yb - ya - 0.08, 0.07), 0.03, 3), m)
    elif kind == 'boxes':
        kp.boxed(inst, (xf - face * (depth / 2 - 0.02), (ya + yb) / 2, za), (depth - 0.12, yb - ya - 0.06, 0.80 * h),
                 print_='geo', palette='pastel', seed=int(rng.integers(99)), yaw=90)
    elif kind == 'jars':
        n = max(2, int((yb - ya) / 0.11))
        for i in range(n):
            kp.jar(inst, (xf - face * 0.12, ya + 0.06 + i * (yb - ya - 0.12) / max(1, n - 1), za), r=0.042, h=min(0.18, 0.8 * h),
                   fill=['pasta', 'beans', 'candy', 'lentils'][i % 4])
    elif kind == 'books_vase':
        book_row(inst, xf - face * 0.02, ya + 0.01, (ya + yb) / 2 + 0.05, za, rng, face=face, depth=0.22, h=(0.6 * h, 0.9 * h))
        add(inst, lathe([(0, za), (0.05, za), (0.065, za + 0.08), (0.04, za + 0.18), (0.045, za + 0.21), (0, za + 0.21)], 20,
                        (xf - face * 0.14, (ya + yb) / 2 + 0.17)), 'ceramic_s')


def drawer_fill(inst, xf, y0, y1, z0, z1, rng, face=1, depth=0.42):
    """Pack an open drawer (front at xf, box toward -x for face=1 / +x for face=-1): rolled blankets in a row, then a
    printed folded stack and a small printed box. Seen from above it reads as packed, varied and colourful."""
    d = -face
    h = z1 - z0
    r = min(0.055, h / 2)
    x_a, x_b = xf + d * 0.02, xf + d * (depth - 0.02)
    yy = y0
    while yy + 2 * r <= y0 + (y1 - y0) * 0.55:
        c = BLANKETS[int(rng.integers(len(BLANKETS)))]
        m = kp.fabric_mat(f'ff_knitted_fleece_{c[0]}_{c[1]}_{c[2]}', c, 'knitted_fleece')
        add(inst, tube([(x_a, yy + r, z0 + r), (x_b, yy + r, z0 + r)], r * 0.96, 14), m)
        yy += 2 * r + 0.004
    ys = yy + 0.01
    prints = ['stripes', 'check', 'dots', 'melange']
    cols = [BLANKETS[int(rng.integers(len(BLANKETS)))] for _ in range(3)]
    n = max(2, int(h / 0.05))
    kp.folded(inst, (x_a + x_b) / 2 + d * 0.06, (ys + y1) / 2, z0, (depth - 0.18, y1 - ys - 0.01, 0.045), cols, n, rng,
              axis='y', prints=[prints[int(rng.integers(4))], None][:1])
    kp.boxed(inst, (x_a + d * 0.07, (ys + y1) / 2, z0), (0.11, min(0.16, y1 - ys - 0.02), min(0.12, h)), print_='geo',
             palette='pastel', seed=int(rng.integers(99)), yaw=0)


def build_storage(rng):
    # ---- west knee wall: 8 deep drawers (4 x 2), fronts facing east at x = AX0 + KF
    xf = AX0 + KF
    y0, y1 = 0.30, 3.10
    z0, z1 = FA, FA + 0.80
    add('wdrw_c', box(AX0, y0, z0, xf - 0.02, y1, z0 + 0.05), 'oak_y')
    wood('wdrw_c', AX0, y0, z1 - 0.025, xf + 0.01, y1, z1, 'oak')                        # the top (a sill shelf)
    for yy in (y0, y1 - 0.022):
        wood('wdrw_c', AX0, yy, z0, xf, yy + 0.022, z1 - 0.025, 'oak')
    add('wdrw_c', box(AX0, y0, z0, AX0 + 0.012, y1, z1), 'white_in')
    cw = (y1 - y0 - 0.044) / 4
    for c in range(4):
        for rr in range(2):
            ya, yb = y0 + 0.022 + c * cw + 0.004, y0 + 0.022 + (c + 1) * cw - 0.004
            za, zb = z0 + 0.055 + rr * 0.36, z0 + 0.055 + rr * 0.36 + 0.355
            nm = f'drw{c}{rr}'
            wood(nm, xf - 0.022, ya, za, xf, yb, zb, 'oak')                                # front
            add(nm, box(xf - 0.03, (ya + yb) / 2 - 0.08, zb - 0.045, xf - 0.021, (ya + yb) / 2 + 0.08, zb - 0.030), 'c_grey')  # finger pull
            add(nm, box(xf - 0.47, ya + 0.012, za + 0.02, xf - 0.022, ya + 0.024, zb - 0.06), 'white_in')
            add(nm, box(xf - 0.47, yb - 0.024, za + 0.02, xf - 0.022, yb - 0.012, zb - 0.06), 'white_in')
            add(nm, box(xf - 0.47, ya + 0.012, za + 0.02, xf - 0.022, yb - 0.012, za + 0.035), 'white_in')
            add(nm, box(xf - 0.47, ya + 0.012, za + 0.02, xf - 0.458, yb - 0.012, zb - 0.06), 'white_in')
            drawer_fill(nm + '_in', xf - 0.024, ya + 0.025, yb - 0.025, za + 0.035, zb - 0.07, rng, face=1)
            DRW.append((nm, ya, yb, za, zb))
    # sill decor on the drawers' top (a plant model later, books, a jar)
    book_row('wtop', xf - 0.05, 0.50, 0.80, z1, rng, face=1, depth=0.18, h=(0.18, 0.24))
    kp.jar('wtop', (xf - 0.20, 2.30, z1), r=0.05, h=0.16, fill='candy')
    # ---- west, north of the desk: 2 x 2 cubbies
    cells = carcass_x('wcub_c', AX0 + KF, 1, 5.20, 6.45, FA, FA + 0.80, 2, 2)
    CUB_UNITS.append('wcub_c')
    for i, (cell, kind) in enumerate(zip(cells, ('basket', 'books', 'books_vase', 'folded'))):
        nm = f'cw{i}'; fill_cell(nm, AX0 + KF, 1, cell, kind, rng); CUB.append(nm)
    # ---- east, south: 2 x 2 cubbies (y 0.30..1.30)
    cells = carcass_x('ecub1_c', AX1 - KF, -1, 0.30, 1.30, FA, FA + 0.80, 2, 2)
    CUB_UNITS.append('ecub1_c')
    for i, (cell, kind) in enumerate(zip(cells, ('books', 'basket', 'boxes', 'books'))):
        nm = f'ce1_{i}'; fill_cell(nm, AX1 - KF, -1, cell, kind, rng); CUB.append(nm)
    # ---- east, north of the seat: a narrow column (y 2.80..3.25) and a long 3 x 2 unit (y 3.45..6.45)
    cells = carcass_x('ecub2_c', AX1 - KF, -1, 2.80, 3.25, FA, FA + 0.80, 1, 2)
    CUB_UNITS.append('ecub2_c')
    for i, (cell, kind) in enumerate(zip(cells, ('folded', 'books'))):
        nm = f'ce2_{i}'; fill_cell(nm, AX1 - KF, -1, cell, kind, rng); CUB.append(nm)
    cells = carcass_x('ecub3_c', AX1 - KF, -1, 3.45, 6.45, FA, FA + 0.80, 3, 2)
    CUB_UNITS.append('ecub3_c')
    for i, (cell, kind) in enumerate(zip(cells, ('basket', 'books', 'lidded', 'books', 'folded', 'lidded'))):
        nm = f'ce3_{i}'; fill_cell(nm, AX1 - KF, -1, cell, kind, rng); CUB.append(nm)
    book_row('etop', AX1 - KF + 0.06, 3.9, 4.25, FA + 0.80, rng, face=-1, depth=0.18, h=(0.18, 0.24))
    # ---- the window seat under the roof window (east, facing west): a base with 2 drawers, a cushion, backs
    x0, x1, y0, y1, zt = SEAT
    wood('seat', x0, y0, FA, x1, y0 + 0.022, zt - 0.03, 'oak')
    wood('seat', x0, y1 - 0.022, FA, x1, y1, zt - 0.03, 'oak')
    wood('seat', x0 - 0.01, y0, zt - 0.03, x1, y1, zt, 'oak')
    add('seat', box(x0 + 0.02, y0 + 0.022, FA, x1, y1 - 0.022, FA + 0.05), 'oak_y')
    for c in range(2):
        ya, yb = y0 + 0.03 + c * (y1 - y0 - 0.06) / 2 + 0.004, y0 + 0.03 + (c + 1) * (y1 - y0 - 0.06) / 2 - 0.004
        nm = f'sdrw{c}'
        wood(nm, x0, ya, FA + 0.06, x0 + 0.022, yb, zt - 0.04, 'oak')
        add(nm, box(x0 - 0.008, (ya + yb) / 2 - 0.08, zt - 0.10, x0 + 0.001, (ya + yb) / 2 + 0.08, zt - 0.085), 'c_grey')
        for b in (box(x0 + 0.022, ya + 0.01, FA + 0.08, x0 + 0.46, ya + 0.022, zt - 0.08), box(x0 + 0.022, yb - 0.022, FA + 0.08, x0 + 0.46, yb - 0.01, zt - 0.08),
                  box(x0 + 0.022, ya + 0.01, FA + 0.08, x0 + 0.46, yb - 0.01, FA + 0.095), box(x0 + 0.448, ya + 0.01, FA + 0.08, x0 + 0.46, yb - 0.01, zt - 0.08)):
            add(nm, b, 'white_in')
        drawer_fill(nm + '_in', x0 + 0.024, ya + 0.025, yb - 0.025, FA + 0.095, zt - 0.09, rng, face=-1)
    add('seat_cu', rbox(((x0 + x1) / 2 + 0.01, (y0 + y1) / 2, zt + 0.045), (x1 - x0 - 0.02, y1 - y0 - 0.04, 0.09), 0.035, 4), 'cush_blue')
    for k, (yy, m) in enumerate(((y0 + 0.32, 'cush_w'), (y0 + 0.72, 'cush_s'), (y1 - 0.30, 'cush_b'))):
        pillow(f'seat_p{k}', (x1 - 0.13, yy, zt + 0.27), (0.40, 0.13, 0.38), -0.25, m, yaw=math.pi / 2)
    add('seat_thr', rbox((x0 + 0.22, y1 - 0.28, zt + 0.10), (0.34, 0.40, 0.04), 0.018, 3), 'throw')
    # ---- the desk (west, y 3.70..5.05) with a stool and a caddy
    dx0, dx1, dy0, dy1, dz = DESK
    wood('desk', dx0, dy0, dz - 0.03, dx1, dy1, dz, 'oak')
    for yy in (dy0, dy1 - 0.022):
        wood('desk', dx0, yy, FA, dx1, yy + 0.022, dz - 0.03, 'oak')
    add('desk', box(dx0, dy0 + 0.022, FA + 0.40, dx0 + 0.02, dy1 - 0.022, dz - 0.03), 'white_in')
    book_row('desk_it', dx0 + 0.24, dy0 + 0.06, dy0 + 0.30, dz, rng, face=1, depth=0.18, h=(0.18, 0.26))
    add('desk_it', lathe([(0, dz), (0.045, dz), (0.045, dz + 0.11), (0.0, dz + 0.11)], 20, (dx0 + 0.45, dy0 + 0.55)), 'ceramic')
    for i, c in enumerate(('c_coral', 'c_blue', 'c_butter', 'c_sage')):
        a = 0.6 * i
        add('desk_it', tube([(dx0 + 0.45 + 0.02 * math.cos(a), dy0 + 0.55 + 0.02 * math.sin(a), dz + 0.05),
                             (dx0 + 0.45 + 0.03 * math.cos(a), dy0 + 0.55 + 0.03 * math.sin(a), dz + 0.19)], 0.004, 6), c)
    kp.boxed('desk_it', (dx0 + 0.36, dy1 - 0.35, dz), (0.24, 0.32, 0.06), print_='waves', palette='pastel', seed=3, yaw=90)
    for k in range(6):
        add('desk_it', box(dx0 + 0.30 + 0.004 * k, dy0 + 0.75 - 0.003 * k, dz + 0.004 * k, dx0 + 0.51 + 0.004 * k, dy0 + 1.05 - 0.003 * k, dz + 0.004 * k + 0.0035), 'page')
    add('desk_it', lathe([(0, dz), (0.040, dz), (0.043, dz + 0.095), (0.036, dz + 0.095), (0.034, dz + 0.01), (0, dz + 0.01)], 20, (dx0 + 0.58, dy0 + 0.30)), 'ceramic_s')
    add('desk_it', tube([(dx0 + 0.58, dy0 + 0.345, dz + 0.075), (dx0 + 0.58, dy0 + 0.37, dz + 0.055), (dx0 + 0.58, dy0 + 0.345, dz + 0.030)], 0.007, 8), 'ceramic_s')
    add('stool', lathe([(0, FA + 0.44), (0.19, FA + 0.44), (0.19, FA + 0.47), (0, FA + 0.47)], 24, (dx1 + 0.28, (dy0 + dy1) / 2)), 'oak_z')
    for a in range(3):
        ang = a * 2 * math.pi / 3
        add('stool', tube([(dx1 + 0.28 + 0.05 * math.cos(ang), (dy0 + dy1) / 2 + 0.05 * math.sin(ang), FA + 0.44),
                           (dx1 + 0.28 + 0.16 * math.cos(ang), (dy0 + dy1) / 2 + 0.16 * math.sin(ang), FA)], 0.013, 8), 'oak_z')
    # ---- the rug, a pouf, a reading lamp by the seat
    add('a_rug', rbox((1.30, 1.55, FA + 0.006), (1.70, 2.20, 0.012), 0.005, 3), 'rug_a')
    add('pouf', lathe([(0.0, FA + 0.01), (0.22, FA + 0.015), (0.25, FA + 0.10), (0.25, FA + 0.28), (0.22, FA + 0.38), (0.0, FA + 0.39)], 28, (0.95, 2.25)), 'cush_s')
    add('rlamp', lathe([(0, FA), (0.13, FA), (0.13, FA + 0.02), (0, FA + 0.025)], 24, (2.62, 2.92)), 'lamp_w')
    add('rlamp', tube([(2.62, 2.92, FA + 0.02), (2.62, 2.92, FA + 1.30)], 0.011, 10), 'lamp_w')
    add('rlamp', lathe([(0.0, FA + 1.26), (0.17, FA + 1.26), (0.13, FA + 1.48), (0.0, FA + 1.48)], 28, (2.62, 2.92)), 'shade')
    add('rlamp_on', ellipsoid((2.62, 2.92, FA + 1.36), (0.04, 0.04, 0.04), 10), 'bulb')


# ------------------------------------------------------------------------------------------- build
WOMAN = None
LOOK = dict(top=(150, 176, 154), bottom=(150, 170, 196), shoes=(246, 246, 244), hair=(62, 44, 34), hair_style='bun', sleeves='long')
W_SEAT = (SEAT[0] + 0.28, (SEAT[2] + SEAT[3]) / 2 - 0.05, -90.0)


def build():
    global WOMAN
    materials()
    rng = np.random.default_rng(31)
    build_landing()
    build_door()
    build_hardware()
    build_shaft()
    build_attic()
    build_storage(rng)
    add('_t', (np.array([[[0, 0, -5.0], [0.001, 0, -5.0], [0, 0.001, -5.0]]]), np.array([[[0, 0, 1.0]] * 3])), 'wall')
    WOMAN = fg.Person('w', 'woman', look=LOOK).build('stand', at=(2.6, 1.6, 0.0))
    mm = kp.print_mat('bk_hand', 'spine', [(226, 196, 120), (250, 246, 236)], 1, tile=(0.3, 0.27), rough=0.7)
    for sg in (-1, 1):                                    # an open book built at the origin; it follows her hands
        Mp = R('y', sg * math.radians(12))
        add('w_book', xform(box(0.0 if sg > 0 else -0.15, -0.105, 0.0, 0.15 if sg > 0 else 0.0, 0.105, 0.004), Mp), mm)
        add('w_book', xform(box(0.004 if sg > 0 else -0.146, -0.100, 0.004, 0.146 if sg > 0 else -0.004, 0.100, 0.016), Mp), 'page')
    if ph is not None and KIT:
        kit_looks()
        ph.model('plant', 'potted_plant_04', at=(0.34, 0.42, 0.0), height=1.05, yaw=30)
        ph.model('a_plant', 'potted_plant_01', at=(DESK[1] - 0.18, DESK[3] - 0.15, DESK[4]), height=0.36, yaw=200)
        ph.model('vase', 'ceramic_vase_02', at=(3.00, 0.80, 0.83), height=0.28, yaw=10)
        ph.model('apples', 'food_apple_01', at=(3.03, 1.18, 0.83), height=0.075, yaw=30)
        ph.model('a_lampd', 'desk_lamp_arm_01', at=(DESK[0] + 0.20, DESK[2] + 0.95, DESK[4]), height=0.48, yaw=-60)
        ph.model('a_bask', 'wicker_basket_02', at=(0.55, 0.55, FA), height=0.30, yaw=15)
        ph.credits(HERE)
    else:
        add('plant', lathe([(0, 0), (0.16, 0), (0.18, 0.32), (0, 0.32)], 20, (0.34, 0.42)), 'ceramic')
        add('plant', ellipsoid((0.34, 0.42, 0.72), (0.30, 0.30, 0.40), 14), 'leaf2')
        add('a_plant', ellipsoid((DESK[1] - 0.18, DESK[3] - 0.15, DESK[4] + 0.18), (0.12, 0.12, 0.18), 10), 'leaf2')
        add('vase', lathe([(0, 0.83), (0.06, 0.83), (0.07, 0.95), (0.03, 1.10), (0, 1.10)], 18, (3.00, 0.80)), 'ceramic')
        add('apples', ellipsoid((3.03, 1.18, 0.87), (0.04, 0.04, 0.04), 8), 'c_coral')
        add('a_lampd', tube([(DESK[0] + 0.20, DESK[2] + 0.95, DESK[4]), (DESK[0] + 0.30, DESK[2] + 0.90, DESK[4] + 0.45)], 0.015, 8), 'lamp_w')
        add('a_bask', rbox((0.55, 0.55, FA + 0.15), (0.36, 0.30, 0.30), 0.02, 3), 'c_sand')


# ------------------------------------------------------------------------------------------- camera
def P(x, y, z, yaw, pitch, vf=72.0):
    return dict(pos=(x, y, z), yaw=yaw, pitch=pitch, vf=vf)


def look(x, y, z, tx, ty, tz, vf=72.0):
    dx, dy, dz = tx - x, ty - y, tz - z
    return P(x, y, z, math.degrees(math.atan2(dx, dy)), math.degrees(math.atan2(dz, math.hypot(dx, dy))), vf)


A = FA
# (t0, t1, (start, end)) or (t0, t1, 'path_name'); every shot starts where the previous one ends: a hard cut
ST = [
    (0.00, 2.88, 'hook'),                                                                                              # 0 hook
    (2.88, 4.50, (look(0.60, 0.50, 0.32, 1.60, 2.40, 0.95, 76), look(2.10, 0.35, 1.05, 3.05, 1.35, 0.90, 66))),        # 1 low slide: rug, console, lamp
    (4.50, 6.62, (look(0.50, 0.25, 1.15, 1.60, 2.40, 1.25, 72), look(1.35, 0.85, 1.35, 1.60, 2.40, 1.25, 64))),        # 2 push in: an ordinary picture
    (6.62, 8.00, (look(2.75, 0.85, 1.45, 1.25, 2.40, 1.25, 68), look(2.05, 0.60, 1.50, 1.05, 2.40, 1.22, 66))),        # 3 x-ray: the pocket, the leaf
    (8.00, 10.83, (look(1.62, 1.32, 1.85, 0.86, 2.42, 1.55, 66), look(0.40, 1.42, 0.95, 0.95, 2.42, 1.05, 64))),       # 4 close orbit: both hinges, test swing
    (10.83, 12.40, (look(1.28, 0.72, 1.10, 2.28, 2.30, 0.52, 54), look(1.42, 0.86, 1.00, 2.26, 2.32, 0.50, 48))),      # 5 press the corner
    (12.40, 13.75, (look(2.95, 0.45, 2.25, 1.45, 2.00, 0.85, 74), look(2.70, 0.32, 2.30, 1.40, 2.00, 0.85, 74))),      # 6 it swings open
    (13.75, 14.68, (look(1.95, 0.95, 0.60, 1.60, 3.50, 1.30, 70), look(1.78, 1.50, 0.82, 1.60, 3.60, 1.40, 68))),      # 7 push at the empty shaft
    (14.68, 16.50, (P(1.22, 2.22, 2.15, 90.0, -86.0, 62), P(1.26, 2.24, 2.02, 100.0, -87.0, 60))),                     # 8 top-down section
    (16.50, 18.14, (look(2.52, 2.16, 0.50, 2.02, 2.40, 1.45, 60), look(2.40, 2.14, 1.75, 1.98, 2.40, 2.15, 60))),      # 9 orbit the closed painting: no edge
    (18.14, 20.40, (look(3.55, 2.45, 2.30, 1.60, 4.05, 1.30, 64), look(3.15, 2.80, 2.05, 1.60, 4.15, 1.35, 58))),      # 10 money shot: treads, through the door
    (20.40, 21.48, (look(1.60, 0.50, 1.45, 1.60, 4.00, 1.85, 64), look(1.60, 0.95, 1.55, 1.60, 4.20, 2.05, 62))),      # 11 she climbs
    (21.48, 22.95, (look(1.60, -3.70, 4.70, 1.60, 2.60, 3.45, 60), look(2.15, -3.10, 4.45, 1.60, 2.60, 3.40, 58))),    # 12 section: floorboards
    (22.95, 24.25, (look(0.25, 0.45, A + 0.75, 2.80, 2.40, A + 1.70, 76), look(0.45, 1.10, A + 1.05, 2.80, 3.10, A + 1.55, 72))),   # 13 insulation
    (24.25, 25.15, (look(1.10, 0.40, A + 1.25, 1.60, 3.60, A + 1.60, 76), look(1.40, 0.70, A + 1.30, 1.70, 3.60, A + 1.55, 74))),   # 14 plaster fades in
    (25.15, 26.20, (look(0.70, 1.05, A + 0.95, 2.45, 2.10, A + 1.95, 70), look(0.85, 1.25, A + 1.05, 2.45, 2.10, A + 1.80, 66))),   # 15 the roof window
    (26.20, 27.40, (look(1.80, 1.00, A + 1.45, 0.15, 1.75, A + 0.35, 66), look(1.60, 1.40, A + 1.35, 0.15, 1.85, A + 0.35, 62))),   # 16 west drawers, front-on
    (27.40, 28.60, (look(1.15, 2.15, A + 1.05, 3.05, 0.85, A + 0.45, 66), look(1.35, 1.95, A + 0.95, 3.05, 0.90, A + 0.42, 63))),   # 17 east cubbies
    (28.60, 30.02, (look(2.38, 2.85, A + 1.30, 3.10, 5.40, A + 0.40, 70), look(2.42, 3.25, A + 1.20, 3.10, 5.60, A + 0.40, 66))),   # 18 north storage
    (30.02, 31.20, (look(1.15, 1.15, A + 1.15, 3.05, 2.10, A + 0.45, 66), look(1.40, 1.45, A + 1.05, 3.05, 2.10, A + 0.45, 62))),   # 19 window seat
    (31.20, 32.30, (look(1.40, 2.95, A + 1.35, 0.10, 4.40, A + 0.70, 66), look(1.15, 3.15, A + 1.25, 0.10, 4.40, A + 0.70, 62))),   # 20 desk
    (32.30, 33.88, (look(2.05, 6.25, A + 1.80, 1.45, 0.50, A + 0.70, 74), look(1.70, 5.95, A + 1.65, 1.50, 0.50, A + 0.70, 70))),   # 21 lights on
    (33.88, 35.45, (look(2.00, 0.30, A + 1.60, 3.10, 2.02, A + 0.80, 60), look(2.55, 0.55, A + 1.40, 3.10, 2.05, A + 0.78, 54))),   # 22 she reads
    (35.45, 37.45, 'pull'),                                                                                            # 23 pull back, it shuts
    (37.45, DUR, (look(5.40, -4.40, 4.20, 1.50, 2.70, 2.50, 56), look(1.75, -5.30, 3.40, 1.60, 2.70, 2.35, 54))),      # 24 the cutaway: orbit to square-on
]
PAN = 9.0                                        # degrees of slow pan across every plain shot (alternating sides)
NO_PAN = (8, 24)
CUTS = [s[0] for s in ST[1:]]


def catmull(pts, u):
    pts = [np.array(p, float) for p in pts]
    n = len(pts) - 1
    x = c01(u) * n
    i = min(n - 1, int(x)); f = x - i
    p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(n, i + 2)]
    return 0.5 * ((2 * p1) + (-p0 + p2) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (-p0 + 3 * p1 - 3 * p2 + p3) * f ** 3)


# camera paths: keys (t, pos, yaw, pitch, vfov); Catmull-Rom on position, yaw and pitch interpolated smoothly
HOOK_KEYS = [(0.00, (1.95, 0.75, 1.40), -15.0, -1.0, 72), (0.55, (1.80, 1.45, 1.45), -6.0, 4.0, 72),
             (1.00, (1.62, 2.20, 1.55), 0.0, 12.0, 76), (1.40, (1.60, 3.00, 1.72), 0.0, 24.0, 80),
             (1.85, (1.60, 4.00, 2.62), 8.0, 22.0, 80), (2.32, (1.62, 4.80, A + 1.15), 100.0, 4.0, 76),
             (2.88, (1.66, 5.12, A + 1.55), 172.0, -14.0, 72)]
PULL_KEYS = [(35.45, (1.60, 2.62, 1.25), 0.0, 40.0, 78), (36.00, (1.60, 1.95, 1.35), 0.0, 18.0, 76),
             (36.50, (1.60, 1.25, 1.40), 0.0, 3.0, 72), (37.45, (1.62, 0.62, 1.42), 0.0, -3.0, 70)]


def catmull(pts, x):
    pts = [np.array(p, float) for p in pts]
    n = len(pts) - 1
    x = min(max(x, 0.0), n)
    i = min(n - 1, int(x)); f = x - i
    p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(n, i + 2)]
    return 0.5 * ((2 * p1) + (-p0 + p2) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (-p0 + 3 * p1 - 3 * p2 + p3) * f ** 3)


def keyed_cam(keys, t):
    ts = [k[0] for k in keys]
    x = float(np.interp(t, ts, range(len(ts))))
    pos = catmull([k[1] for k in keys], x)
    yaw, pitch, vf = catmull([(k[2], k[3], k[4]) for k in keys], x)
    return dict(pos=tuple(pos), yaw=float(yaw), pitch=float(pitch), vfov=float(vf))


def _pose(a, b, s):
    c = lerp_cam(a, b, s, lift=0.0)
    c['vfov'] = a['vf'] + (b['vf'] - a['vf']) * s
    return c


def camera(t):
    if REST and REST_CAM:
        q = [float(v) for v in REST_CAM.split(';')[min(int(t), REST_CAM.count(';'))].split(',')]
        c = look(*q[:6], q[6] if len(q) > 6 else 72); c['vfov'] = c.pop('vf')
        return c
    if REST:
        t0, t1, st = ST[min(len(ST) - 1, int(t))]
        if isinstance(st, str):
            K = HOOK_KEYS if st == 'hook' else PULL_KEYS
            return keyed_cam(K, K[-1][0] if REST_END else K[0][0])
        c = dict(st[1] if REST_END else st[0])
        c['vfov'] = c.pop('vf')
        return c
    for i, (t0, t1, st) in enumerate(ST):
        if t < t1 or i == len(ST) - 1:
            u = c01((t - t0) / (t1 - t0))
            if st == 'hook':
                return keyed_cam(HOOK_KEYS, t)
            if st == 'pull':
                return keyed_cam(PULL_KEYS, t)
            s = math.sin(math.pi * u / 2) if i == len(ST) - 1 else u
            c = _pose(st[0], st[1], s)
            if i not in NO_PAN:
                c['yaw'] += PAN * (1 if i % 2 else -1) * (s - 0.5)
            return c
    return _pose(*ST[-1][2], 1.0)


# ------------------------------------------------------------------------------------------- beat sheet (seconds)
HOOK_END = 2.88
DOOR_HOOK = (0.0, 0.70)                          # 35 deg at frame 0 -> fully open
POP_L = dict(rug=3.08, plant=3.40, console=4.10, lamp=4.34, vase=4.48, apples=4.58, eart=4.78, plight=5.34)
XR_T = (6.80, 7.30, 10.70, 10.83)                # hinge pocket fade in, full, fade out, gone
OUTL_T = (7.40, 7.95)                            # door-leaf outline glow
HG_T = (8.15, 8.45)                              # each hinge glows (tink)
TEST_T = (9.42, 9.92, 10.08, 10.58)              # test swing: open, opened, close, shut (22 deg)
PRESS_T = (11.10, 11.38, 11.62)                  # hand on, press (click), hand off
XL_T = (11.30, 11.55, 12.35, 12.40)              # latch pocket fade
PULSE_T = (11.70, 12.15)
SWING_T = (12.62, 13.75)                         # it swings open (line 4b)
CLOSE5 = (14.85, 15.95)                          # closes flush in the section (line 5)
GAP_T = (15.45, 16.35)
EDGE_T = 16.55
OPEN6 = (18.14, 18.40)                           # already open for the stair
STR_T = 18.22
TREAD_T = (18.40, 0.150)                         # first tread lands, step
RAIL_T = 20.42
CLIMB = (20.52, 0.30)                            # start, seconds per tread
FB_T = (21.70, 0.24)                             # floorboards: first, step
INS_T = (23.08, 0.040)                           # insulation batts
PLAS_T = (24.55, 24.98)                          # plaster fades in
RWIN_T = 25.35                                   # roof window lands
DRW_C = 26.26                                    # west drawer bank lands
DRW_OPEN = (26.40, 0.05, 27.75)                  # first open, step, first close
CUB1_T = 27.46
CUB1_F = (27.62, 0.075)
CUB3_T = 28.66
CUB3_F = (28.74, 0.050)
SEAT_T = 30.14
DESK_T = 31.30
LIGHT_T = 32.78
PAY_T = 33.88
SHUT_T = (36.55, 37.10)
SEC_FINAL = 37.45


def ramp(t, on, off=1e9, r=0.08):
    return c01((t - on) / r) * (1 - c01((t - off) / r))


def fade4(t, a0, a1, b0, b1):
    if t < a0 or t >= b1:
        return 0.0
    return smooth(c01((t - a0) / max(1e-6, a1 - a0))) * (1 - smooth(c01((t - b0) / max(1e-6, b1 - b0))))


def xh(t):
    return (1.0 if REST_XR else 0.0) if REST else fade4(t, *XR_T)


def xlk(t):
    return (1.0 if REST_XR else 0.0) if REST else fade4(t, *XL_T)


def shot(t):
    for i, (t0, t1, _) in enumerate(ST):
        if t < t1:
            return i
    return len(ST) - 1


def section(t):
    """Which cut is active: 'top' (line 5 top-down), 'stair' (line 6: the east side of the shaft is cut), 'attic'
    (line 7 section from the south), 'final' (the closing cutaway)."""
    if REST:
        return 'final' if REST_SEC else None
    i = shot(t)
    return {8: 'top', 10: 'stair', 12: 'attic', 24: 'final'}.get(i)


def door_angle(t):
    """Degrees open (the painting swings out into the landing)."""
    if REST:
        return REST_OPEN
    if t < HOOK_END:
        u = c01((t - DOOR_HOOK[0]) / (DOOR_HOOK[1] - DOOR_HOOK[0]))
        a = 40.0 + (OPEN_A - 40.0) * eoc(u)
        return a
    if TEST_T[0] <= t < TEST_T[3] + 0.2:
        o0, o1, c0, c1 = TEST_T
        if t < c0:
            return 22.0 * smooth(c01((t - o0) / (o1 - o0)))
        return 22.0 * (1 - smooth(c01((t - c0) / (c1 - c0))))
    if PRESS_T[1] <= t < SWING_T[0]:
        return 1.2 * smooth(c01((t - PRESS_T[1]) / 0.12))            # the push latch pops it 1 deg
    if SWING_T[0] <= t < CLOSE5[0]:
        return 1.2 + (70.0 - 1.2) * smooth(c01((t - SWING_T[0]) / (SWING_T[1] - SWING_T[0])))
    if CLOSE5[0] <= t < OPEN6[0]:
        u = c01((t - CLOSE5[0]) / (CLOSE5[1] - CLOSE5[0]))
        return 70.0 * (1 - smooth(u))
    if OPEN6[0] <= t < SHUT_T[0]:
        return OPEN_A
    if SHUT_T[0] <= t < SHUT_T[1] + 0.3:
        u = c01((t - SHUT_T[0]) / (SHUT_T[1] - SHUT_T[0]))
        return OPEN_A * (1 - u ** 1.6)
    if t >= SHUT_T[1] + 0.3:
        return 0.0
    return 0.0


def door_M(t):
    return about((PIV[0], PIV[1], 0.0), R('z', -math.radians(door_angle(t))))


# ------------------------------------------------------------------------------------------- lights (fixed slots)
LSKY = (5.2, 5.5, 6.0)
LSUN = (150000.0, 132000.0, 104000.0)
LFILL = (1.9, 1.88, 1.85)
LWARM = (6.2, 5.7, 4.9)
LBULB = (55.0, 50.0, 42.0)


def kk(L, f):
    return tuple(v * f for v in L)


def facing(center, normal, w, h, L):
    n = np.array(normal, float); n /= np.linalg.norm(n)
    ref = np.array([0, 0, 1.0]) if abs(n[2]) < 0.9 else np.array([0, 1.0, 0])
    u = np.cross(ref, n); u /= np.linalg.norm(u); v = np.cross(n, u)
    eu, ev = u * w, v * h
    if np.dot(np.cross(eu, ev), n) < 0:
        eu, ev = ev, eu
    c = np.array(center, float) - eu / 2 - ev / 2
    return rect_light(tuple(c), tuple(eu), tuple(ev), L)


def attic_state(t):
    """(lit: 0 bare..1 finished, window: roof window in, strips: ridge strips on)."""
    if REST:
        return 1.0, 1.0, 1.0
    if t < HOOK_END:
        return 1.0, 1.0, 1.0
    lit = smooth(c01((t - PLAS_T[0]) / 0.6))
    win = 1.0 if t >= RWIN_T else 0.0
    st = 1.0 if t >= LIGHT_T else 0.0
    if LIGHT_T + 0.06 <= t < LIGHT_T + 0.12:
        st = 0.25
    return lit, win, st


def lights(mats4, vis):
    t = mats4['_t'][0, 3] if '_t' in mats4 else (0.0 if not REST else -1.0)
    lit, win, st = attic_state(t)
    sec = section(t)
    Ls = []
    y0, y1, z0, z1 = WIN
    Ls.append(rect_light((-0.06, y0, z0), (0, y1 - y0, 0), (0, 0, z1 - z0), LSKY, always=1))                   # 0 landing window sky
    sc = np.array([-0.30, (y0 + y1) / 2, (z0 + z1) / 2 + 0.15]) - SUN_DIR * 2.6
    Ls.append(spot_rect(tuple(sc), tuple(SUN_DIR), 0.07, LSUN, 0.0)); Ls[-1][17] = 1                           # 1 sun through the blinds
    Ls.append(facing((1.6, 1.2, HL - 0.02), (0, 0, -1), 2.8, 2.0, kk(LFILL, 0.55)))                             # 2 landing ceiling fill
    Ls.append(facing((1.6, 0.05, 1.5), (0, 1, 0.05), 3.0, 2.0, kk(LFILL, 0.85)))                                # 3 landing south fill (the painting)
    Ls.append(facing((1.60, LD - 0.15, 2.44), (0, 0.35, -1), 0.6, 0.05, kk(LWARM, 2.2 if (t < HOOK_END or t >= POP_L['plight'] or REST) else 0.0)))  # 4 picture light
    Ls.append(facing((1.60, 3.00, HL - 0.05), (0, -0.2, -1), 0.9, 0.7, kk(LFILL, 3.2)))                         # 5 shaft fill (low)
    Ls.append(facing((1.60, 4.10, FA + 0.5), (0, 0.5, -1), 0.9, 1.6, kk(LFILL, 2.8)))                          # 6 shaft fill (top)
    Ls.append(facing((XRG, 3.3, ZR - 0.35), (0, 0, -1), 1.6, 6.0, kk((1.80, 1.90, 2.08), 1.20 + 0.80 * lit)))    # 7 attic fill under the ridge (cool white)
    wy0, wy1, u0, u1 = RWIN
    M, _ = slope_M('e')
    cw = (M @ np.array([(u0 + u1) / 2, (wy0 + wy1) / 2, -0.10, 1.0]))[:3]
    Ls.append(facing(tuple(cw), (-1, 0, -1), 0.8, 1.1, kk(LSKY, 0.9 * win)))                                   # 8 roof window sky
    sd = np.array([-0.55, 0.15, -0.82]); sd /= np.linalg.norm(sd)
    Ls.append(spot_rect(tuple(cw - sd * 2.5), tuple(sd), 0.07, kk(LSUN, 0.55 * win), 0.0)); Ls[-1][17] = 1     # 9 sun through the roof window
    Ls.append(facing(((GWIN[0] + GWIN[1]) / 2, AY0 - 0.06, FA + (GWIN[2] + GWIN[3]) / 2), (0, 1, 0), 1.0, 0.8, kk(LSKY, 0.6)))   # 10 gable window sky
    Ls.append(facing((1.6, -1.4, FA + 0.9), (0, 1, 0.1), 3.6, 2.2, kk(LFILL, 1.3 if sec in ('attic', 'final') else (0.9 if shot(t) == 13 else 0.0))))         # 11 section fill from the south
    Ls.append(facing((XRG, 3.3, ZR - 0.18), (0, 0, -1), 0.08, 6.0, kk(LWARM, 3.0 * st)))                        # 12 ridge strips (warm)
    Ls.append(sphere_light((2.62, 2.92, FA + 1.36), 0.04, kk(LBULB, 0.45 * st)))                               # 13 reading lamp
    Ls.append(sphere_light((3.02, 1.52, 1.14), 0.035, kk(LBULB, 0.35 if (t < HOOK_END or t >= POP_L['lamp'] or REST) else 0.0)))   # 14 console lamp
    if sec == 'stair':
        Ls.append(facing((2.9, 3.6, 1.6), (-1, 0, -0.1), 1.2, 2.6, kk(LFILL, 1.1)))                             # 15 the stair section
    elif sec == 'final':
        Ls.append(facing((4.5, -1.0, 2.6), (-0.7, 0.7, -0.1), 2.0, 3.0, kk(LFILL, 1.0)))
    else:
        Ls.append(facing((2.7, 1.2, 0.9), (-0.5, 1, -0.3), 0.8, 0.6, kk(LFILL, 0.9 * ramp(t, 10.83, 12.40, 0.02))))   # 15 corner close-up
    return Ls


BLENDER = dict(
    exposure=-1.05,
    persistent=False,
    look='AgX - Medium High Contrast',
    separate=['backdrop', 'sky_up'],
    fill_lights=[2, 3, 5, 6, 7, 11, 15],
    wood_scale=(55.0, 1.6),
    bake_rect={'backdrop': (-5.0, 8.0, -2.0, 6.0)},
    bake_px={'backdrop': 0.008, 'floor': 0.0015, 'afloor': 0.0015},
    shutter=0.25,
    geo_bevel=0.004,
    geo_bevel_skip=('w_', 'room', 'ground', 'backdrop', 'gsky', 'rsky', 'blinds', 'lceil', 'downl', 'cap_', 'dr_cap', 'dr_outline',
                    'hglow', 'lglow', 'pulse', 'gapline', 'strip', 'ins', 'plaster', 'roof', 'rafters', 'a_scut', 'a_cut', 'lcut',
                    'sh_cap', 'gable', 'knee', 'pk_back', 'joists', 'a_base', 'shaft', 'sh_', 'nw_', 'xh_', 'xl_', 'lwall', 'lfloor', 's_str'),
    transparent_bounces=4,
)


# ------------------------------------------------------------------------------------------- timeline
TOP_HIDE = ['plant', 'sh_e', 'nw_a', 'nw_b', 'xh_hi', 'nw_head', 'nw_eh', 'nw_et', 'nw_ct', 'plight', 'dr_hi', 'dr_fr_hi', 'dr_cv_hi', 'hinge1', 'hglow1', 'dr_outline']
STAIR_HIDE = ['pk_back_e', 'nw_b', 'nw_eb', 'xl_pk', 'nw_em', 'nw_eh', 'nw_et', 'sh_e', 'lwall_e', 'eart', 'latch', 'lglow']
ATTIC_HIDE = ['gable_s', 'gsky', 'rsky']
FINAL_HIDE = ['gable_s', 'gsky', 'rsky', 'lwall_e', 'nw_b', 'nw_eb', 'xl_pk', 'nw_em', 'nw_eh', 'nw_et', 'sh_e', 'eart', 'latch',
              'lglow', 'backdrop', 'pk_back_e']
FADE_PIECES = {}          # piece -> fn(t) (Blender xa fade; preview: hidden above 0.5)


def hidden_by_section(nm, t):
    s = section(t)
    if s is None:
        return False
    return nm in {'top': TOP_HIDE, 'stair': STAIR_HIDE, 'attic': ATTIC_HIDE, 'final': FINAL_HIDE}[s]


def timeline():
    tl = Timeline(rk, FPS)
    tl.custom('_t', lambda t: (T(t, 0, 0), False))
    ev = tl.ev
    thr = 0.999 if BL_RUN else 0.5
    FADE_PIECES.clear()
    FADE_PIECES.update({'xh_lo': xh, 'xh_hi': xh, 'xl_pk': xlk})
    if not REST:
        FADE_PIECES['plaster_e'] = lambda t: 0.0 if t < HOOK_END else 1.0 - smooth(c01((t - PLAS_T[0]) / (PLAS_T[1] - PLAS_T[0])))
        FADE_PIECES['plaster_w'] = FADE_PIECES['plaster_e']

    def vis_ok(nm, t):
        if hidden_by_section(nm, t):
            return False
        f = FADE_PIECES.get(nm)
        if f is not None and f(t) >= thr:
            return False
        return True

    def wrap(nm, f):
        def g(t):
            M, v = f(t)
            return M, bool(v) and vis_ok(nm, t)
        tl.custom(nm, g)
        return g

    static = [n for n in rk.ORDER if n != '_t' and not n.startswith('w_')]
    registered = set()

    def reg(nm, f):
        registered.add(nm)
        return wrap(nm, f)

    # ---------------- REST probes: the finished room
    if REST:
        for nm in DOOR_PIECES:
            reg(nm, lambda t: (door_M(t), True))
        for nm in ('hglow0', 'hglow1', 'lglow', 'dr_outline'):
            reg(nm, lambda t, nm=nm: (door_M(t) if nm.startswith('dr_') else I4, REST_XR))
        for nm in ('pulse', 'gapline', 'strip_off', 'rpatch', 'sec_cap'):
            reg(nm, lambda t: (I4, False))
        for nm in static:
            if nm not in registered:
                reg(nm, lambda t: (I4, True))
        wpose, wM = seated_state()
        WOMAN.animate(tl, pose=wpose, M=wM, visible=True)
        tl.custom('w_book', lambda t: book_M(wpose(t), wM(t)))
        return tl

    cam_pos = lambda t: np.array(camera(t)['pos'])

    def stage(nm, f_build, hook=True):
        def g(t):
            if t < HOOK_END:
                return I4, hook
            return f_build(t)
        return reg(nm, g)

    def appear(nm, t_on, t_off=1e9, hook=True):
        return stage(nm, lambda t: (I4, t_on <= t < t_off), hook)

    # ================= line 1 (hook): the painting swings open at the lens; fly up into the finished attic
    ev(0.04, 'hook_hit', 0.95, 'hit')
    ev(0.03, 'hook_swish', 0.65, 'swish')
    ev(0.02, 'hook_creak', 0.45, 'creak'); tl.events[-1]['dur'] = 0.9
    ev(DOOR_HOOK[1], 'hook_stop', 0.5, 'clunk')
    ev(2.62, 'hook_riser', 0.45, 'riser'); tl.events[-1]['len'] = 1.3
    ev(2.66, 'hook_chime', 0.5, 'chime2')
    for nm in DOOR_PIECES:
        if nm in ('dr_outline',):
            continue
        reg(nm, lambda t: (door_M(t), True))
    reg('dr_outline', lambda t: (door_M(t), OUTL_T[0] <= t < OUTL_T[1]))
    ev(OUTL_T[0], 'outline', 0.45, 'tink')

    # ================= line 2: the plain landing; its pieces pop in
    ev(HOOK_END, 'rewind', 0.55, 'bwomp')
    stage('rug', tl.drop('rug', POP_L['rug'] - 0.16, POP_L['rug'], 0.30, 0.02, 0.45, 'swish', tilt=0.25))
    stage('plant', tl.drop('plant', POP_L['plant'] - 0.15, POP_L['plant'], 0.35, 0.05, 0.45, 'pop'))
    c_ = tl.slide('console', POP_L['console'] - 0.20, POP_L['console'], (0.0, -1.2, 0.0), 0.4, 0.6, 'thud')
    stage('console', c_)
    stage('lamp', tl.drop('lamp', POP_L['lamp'] - 0.14, POP_L['lamp'], 0.30, 0.04, 0.4, 'pop'))
    stage('lamp_on', lambda t: (I4, t >= POP_L['lamp']))
    stage('vase', tl.drop('vase', POP_L['vase'] - 0.13, POP_L['vase'], 0.25, 0.04, 0.35, 'tink'))
    stage('apples', tl.drop('apples', POP_L['apples'] - 0.12, POP_L['apples'], 0.20, 0.08, 0.3, 'pop'))
    stage('eart', tl.fly('eart', POP_L['eart'] - 0.14, POP_L['eart'], (-0.4, 0, 0.05), 0.03, 0.35, 'clack'))
    stage('plight', tl.drop('plight', POP_L['plight'] - 0.14, POP_L['plight'], 0.18, 0.03, 0.35, 'tink'))
    ev(POP_L['plight'] + 0.06, 'plight_on', 0.35, 'click')

    # ================= line 3: x-ray pocket, the hinges, a test swing
    ev(XR_T[0] + 0.03, 'xr_in', 0.5, 'swish'); ev(XR_T[1], 'xr_full', 0.4, 'chime2')
    for i in range(2):
        reg(f'hinge{i}', lambda t: (I4, True))
        def hg(t, i=i):
            on = t < XR_T[3] and t >= HG_T[i] and xh(t) > 0.5
            zh = (0.72, 1.78)[i]
            k = 1.0 + 0.35 * math.exp(-((t - HG_T[i]) % 0.9) / 0.15)
            return about((0.99, LD, zh), S(k, 1.0, k)), on
        reg(f'hglow{i}', hg)
        ev(HG_T[i], f'hinge_tink{i}', 0.5, 'tink'); ev(HG_T[i] + 0.01, f'hinge_pop{i}', 0.35, 'pop'); tl.events[-1]['f0'] = 420 + 80 * i
    ev(TEST_T[0] + 0.02, 'test_sw', 0.4, 'swish'); ev(TEST_T[3], 'test_shut', 0.45, 'click')

    # ================= line 4: press the corner; the latch lets go; it swings open
    ev(PRESS_T[1], 'press_click', 0.75, 'click')
    reg('latch', lambda t: (I4, True))
    reg('lglow', lambda t: (I4, xlk(t) > 0.5))
    ev(XL_T[0] + 0.02, 'xl_in', 0.4, 'swish')

    def pulse(t):
        if not (PULSE_T[0] <= t < PULSE_T[1]):
            return I4, False
        u = (t - PULSE_T[0]) / (PULSE_T[1] - PULSE_T[0])
        s = 0.4 + 1.4 * u
        c = (OP[1] + 0.02, (LD + NW1) / 2, 0.49)
        return about(c, S(s, s, s)), True
    reg('pulse', pulse)
    ev(PULSE_T[0], 'latch_ding', 0.55, 'ding')
    ev(SWING_T[0] + 0.02, 'swing_sw', 0.6, 'swish'); ev(SWING_T[0] + 0.02, 'swing_creak', 0.35, 'creak'); tl.events[-1]['dur'] = 1.0

    # ================= line 5: the section; it closes flush; the gap outline
    reg('gapline', lambda t: (I4, GAP_T[0] <= t < GAP_T[1]))
    ev(GAP_T[0], 'gap_pop', 0.4, 'pop'); tl.events[-1]['f0'] = 520
    ev(CLOSE5[1], 'flush_click', 0.55, 'click'); ev(CLOSE5[1] + 0.05, 'flush_ding', 0.65, 'ding')
    reg('cap_sec', lambda t: (I4, section(t) == 'top'))
    reg('sec_cap', lambda t: (I4, section(t) in ('stair', 'final')))
    reg('dr_cap', lambda t: (door_M(t), section(t) == 'top'))

    # ================= line 6: the stair (money shot) and the climb
    ev(OPEN6[0] + 0.03, 'open6', 0.45, 'swish')
    f_ = tl.slide('s_str_w', STR_T - 0.20, STR_T, (0, 0, 1.0), 0.4, 0.6, 'thud')
    stage('s_str_w', f_)
    f_ = tl.slide('s_str_e', STR_T - 0.16, STR_T + 0.04, (0, 0, 1.0), 0.4, 0.6, 'thud')
    stage('s_str_e', f_)
    for k in range(1, NTR + 1):
        tt = TREAD_T[0] + TREAD_T[1] * (k - 1)
        stage(f'tr{k}', tl.drop(f'tr{k}', tt - 0.26, tt, 0.60, 0.05, 0.0, 'none'))
        ev(tt, f'tread{k}', 0.50, 'thud'); tl.events[-1]['f0'] = 70 + 9 * k
        if k % 3 == 0:
            ev(tt + 0.01, f'tread_pop{k}', 0.3, 'pop'); tl.events[-1]['f0'] = 300 + 25 * k
    stage('s_rail', tl.slide('s_rail', RAIL_T - 0.16, RAIL_T, (0.0, -0.5, 0.3), 0.4, 0.45, 'clack'))
    ev(TREAD_T[0] - 0.55, 'stair_riser', 0.35, 'riser'); tl.events[-1]['len'] = 0.6

    # ================= line 7: the attic gets a floor, insulation, plaster and a roof window
    for i in range(5):
        tt = FB_T[0] + FB_T[1] * i
        stage(f'fb{i}', tl.slide(f'fb{i}', tt - 0.20, tt, (0.0, -3.2, 0.0), 0.5, 0.0, 'none'))
        ev(tt, f'fb_clunk{i}', 0.6, 'clunk')
    nins = len([n for n in rk.ORDER if n.startswith('ins') and n[3:].isdigit()])
    for k in range(nins):
        tt = INS_T[0] + INS_T[1] * k
        stage(f'ins{k}', tl.fly(f'ins{k}', tt - 0.10, tt, (-0.25, 0, -0.25) if k < nins // 2 else (0.25, 0, -0.25), 0.02, 0.0, 'none'))
        if k % 2 == 0:
            ev(tt, f'ins_pop{k}', 0.35, 'pop'); tl.events[-1]['f0'] = 260 + 14 * k
    for side in ('e', 'w'):
        stage(f'plaster_{side}', lambda t: (I4, t >= PLAS_T[0] or BL_RUN))
    ev(PLAS_T[0] + 0.02, 'plaster_sw', 0.55, 'swish'); ev(PLAS_T[1], 'plaster_chime', 0.4, 'chime2')
    for nm in ('rwin', 'rglass'):
        stage(nm, tl.slide(nm, RWIN_T - 0.18, RWIN_T, (0.35, 0, 0.35), 0.4, 0.6 if nm == 'rwin' else 0.0, 'thud' if nm == 'rwin' else 'none'))
    stage('rsky', lambda t: (I4, True))
    ev(RWIN_T + 0.04, 'rwin_ding', 0.65, 'ding')

    # ================= line 8: drawers and cubbies
    dc = tl.slide('wdrw_c', DRW_C - 0.20, DRW_C, (1.4, 0.0, 0.0), 0.5, 0.7, 'thud')
    stage('wdrw_c', dc)

    def drawer(i, nm):
        col = int(nm[3]); row = int(nm[4])
        opens = row == 1 or col in (1, 3)
        to = DRW_OPEN[0] + DRW_OPEN[1] * i
        tc = DRW_OPEN[2] + DRW_OPEN[1] * i

        def f(t):
            M0, v = dc(t)
            if not opens or t < to:
                return M0, v
            if t < tc:
                return M0 @ T(0.40 * eob(c01((t - to) / 0.22), 1.1), 0, 0), v
            return M0 @ T(0.40 * (1 - smooth(c01((t - tc) / 0.18))), 0, 0), v
        if opens:
            ev(to + 0.04, f'{nm}_sw', 0.40, 'swish'); ev(to + 0.20, f'{nm}_pop', 0.35, 'pop'); tl.events[-1]['f0'] = 330 + 40 * i
        return f
    for i, (nm, *_r) in enumerate(DRW):
        f = drawer(i, nm)
        stage(nm, f); stage(nm + '_in', f)
    stage('wtop', tl.drop('wtop', DRW_C + 0.70, DRW_C + 0.84, 0.25, 0.04, 0.3, 'pop'))
    c1 = tl.slide('ecub1_c', CUB1_T - 0.20, CUB1_T, (-1.2, 0, 0), 0.5, 0.6, 'thud')
    stage('ecub1_c', c1)
    c2 = tl.slide('ecub2_c', CUB1_T - 0.16, CUB1_T + 0.04, (-1.2, 0, 0), 0.5, 0.5, 'thud')
    stage('ecub2_c', c2)
    c3 = tl.slide('ecub3_c', CUB3_T - 0.20, CUB3_T, (-1.2, 0, 0), 0.5, 0.6, 'thud')
    stage('ecub3_c', c3)
    cw_ = tl.slide('wcub_c', CUB3_T - 0.14, CUB3_T + 0.06, (1.2, 0, 0), 0.5, 0.5, 'thud')
    stage('wcub_c', cw_)
    fills1 = [n for n in CUB if n.startswith('ce1_') or n.startswith('ce2_')]
    fills3 = [n for n in CUB if n.startswith('ce3_') or n.startswith('cw')]
    for seq, (t0, dt) in ((fills1, CUB1_F), (fills3, CUB3_F)):
        for i, nm in enumerate(seq):
            tt = t0 + dt * i
            off = (0.45, 0, 0.03) if nm.startswith('cw') else (-0.45, 0, 0.03)
            stage(nm, tl.fly(nm, tt - 0.12, tt, off, 0.04, 0.0, 'none'))
            ev(tt, f'{nm}_pop', 0.38, 'pop'); tl.events[-1]['f0'] = 300 + 30 * (i % 8)
    stage('etop', tl.drop('etop', CUB3_F[0] + 0.70, CUB3_F[0] + 0.84, 0.25, 0.04, 0.3, 'riffle'))
    stage('a_bask', tl.drop('a_bask', CUB1_F[0] + 0.50, CUB1_F[0] + 0.64, 0.30, 0.05, 0.35, 'tick'))

    # ================= line 9: window seat, desk, lights
    st_ = tl.slide('seat', SEAT_T - 0.20, SEAT_T, (-1.0, 0, 0.0), 0.5, 0.75, 'thud')
    stage('seat', st_)
    for c in range(2):
        to = SEAT_T + 0.55 + 0.10 * c

        def sd(t, to=to):
            M0, v = st_(t)
            if t < to:
                return M0, v
            return M0 @ T(-0.38 * eob(c01((t - to) / 0.22), 1.1) * (1 - smooth(c01((t - 31.40) / 0.2))), 0, 0), v
        stage(f'sdrw{c}', sd); stage(f'sdrw{c}_in', sd)
        ev(to + 0.04, f'sdrw_sw{c}', 0.4, 'swish'); ev(to + 0.18, f'sdrw_pop{c}', 0.35, 'pop'); tl.events[-1]['f0'] = 420 + 60 * c
    stage('seat_cu', tl.drop('seat_cu', SEAT_T + 0.08, SEAT_T + 0.22, 0.35, 0.10, 0.5, 'bwomp'))
    for k in range(3):
        tt = SEAT_T + 0.32 + 0.10 * k
        stage(f'seat_p{k}', tl.drop(f'seat_p{k}', tt - 0.13, tt, 0.30, 0.12, 0.35, 'boing' if k == 1 else 'pip'))
    stage('seat_thr', tl.drop('seat_thr', SEAT_T + 0.70, SEAT_T + 0.84, 0.25, 0.05, 0.35, 'swish'))
    stage('a_rug', tl.drop('a_rug', SEAT_T + 0.50, SEAT_T + 0.66, 0.30, 0.02, 0.45, 'swish', tilt=0.2))
    stage('pouf', tl.drop('pouf', SEAT_T + 0.80, SEAT_T + 0.95, 0.35, 0.10, 0.4, 'boing'))
    dk = tl.slide('desk', DESK_T - 0.20, DESK_T, (1.2, 0.0, 0.0), 0.5, 0.7, 'thud')
    stage('desk', dk)
    stage('stool', tl.drop('stool', DESK_T + 0.15, DESK_T + 0.29, 0.35, 0.06, 0.4, 'tick'))
    stage('desk_it', tl.drop('desk_it', DESK_T + 0.30, DESK_T + 0.44, 0.25, 0.05, 0.35, 'clink'))
    stage('a_plant', tl.drop('a_plant', DESK_T + 0.45, DESK_T + 0.58, 0.25, 0.05, 0.3, 'pop'))
    stage('a_lampd', tl.drop('a_lampd', DESK_T + 0.55, DESK_T + 0.68, 0.25, 0.04, 0.3, 'tink'))
    stage('rlamp', tl.slide('rlamp', DESK_T + 0.70, DESK_T + 0.86, (0, 0, 1.0), 0.5, 0.4, 'tink'))
    stage('strip_on', lambda t: (I4, attic_state(t)[2] > 0.5))
    stage('strip_off', lambda t: (I4, attic_state(t)[2] <= 0.5))
    stage('rlamp_on', lambda t: (I4, t >= LIGHT_T + 0.10))
    ev(LIGHT_T - 0.03, 'light_click', 0.55, 'click'); ev(LIGHT_T + 0.02, 'light_ding', 0.6, 'ding')
    ev(LIGHT_T + 0.10, 'light_chime', 0.5, 'chime')

    # ================= line 10: payoff (after the mute), the pull back, it shuts, the cutaway
    ev(PAY_T, 'pay_hit', 0.9, 'hit'); ev(PAY_T + 0.02, 'pay_chime', 0.5, 'chime2')
    ev(SHUT_T[0] + 0.03, 'shut_sw', 0.5, 'swish'); ev(SHUT_T[1], 'shut_clunk', 0.8, 'clunk')
    ev(SEC_FINAL + 0.4, 'final_chime', 0.45, 'chime2')
    # the patch covering the roof-window hole before the window (boards + slate)
    reg('rpatch', lambda t: (I4, HOOK_END <= t < RWIN_T - 0.18))

    # everything else: static
    for nm in static:
        if nm not in registered:
            reg(nm, lambda t: (I4, True))

    # ================= cuts
    for tc in CUTS:
        ev(tc - 0.005, f'cut_{tc:.2f}', 0.45, 'cut')

    people(tl)
    return tl


# ------------------------------------------------------------------------------------------- the person
RELAX = dict(fg.POSES['stand'], elbow_l=26, elbow_r=22, sh_l=10, sh_r=8, sh_l_out=7, sh_r_out=6, hip_l=4, knee_l=8, spine_side=2)
PRESS = dict(hip_l=88, knee_l=92, ankle_l=6, hip_r=-4, knee_r=92, ankle_r=-40, spine=16, neck=4, sh_r=52, sh_r_out=-4, elbow_r=10,
             sh_l=24, sh_l_out=10, elbow_l=60)
WATCH = dict(RELAX, neck=-4, neck_turn=-14, sh_l=16, elbow_l=70, sh_r=16, elbow_r=72, sh_l_rot=-10)


def seated_pose_base():
    seat = SEAT[4] + 0.08
    q = dict(WOMAN.sit_pose(seat), sh_l=34, sh_r=36, sh_l_out=8, sh_r_out=8, elbow_l=96, elbow_r=98, neck=26, spine=10,
             sh_l_rot=10, sh_r_rot=-10)
    return q, seat


def seated_state():
    q0, seat = seated_pose_base()
    M0 = WOMAN.root(q0, W_SEAT, seat=seat)

    def pose(t):
        q = dict(q0)
        q['neck_turn'] = 20 + 4 * math.sin(t * 0.9)
        q['neck'] = 18
        return q
    return pose, (lambda t: M0)


def book_M(q, Mr):
    Ms = WOMAN.fk(q, Mr)
    fore = WOMAN.p['fore']
    hr = (Ms['farm_r'] @ np.array([0, 0, -fore, 1.0]))[:3]
    hl = (Ms['farm_l'] @ np.array([0, 0, -fore, 1.0]))[:3]
    c = (hr + hl) / 2 + np.array([0, 0, 0.03])
    fwd = Ms['pelvis'][:3, 1]
    yaw = math.atan2(fwd[1], fwd[0]) - math.pi / 2
    return T(*c) @ R('z', yaw) @ R('x', math.radians(-35)), True


def climb_pose(ph_):
    """Going up a stair facing +y: each leg cycles stance (straightening) and swing (lifting to the next tread)."""
    q = dict(spine=10, neck=-6, neck_turn=-10)
    for side, off in (('l', 0.0), ('r', 0.5)):
        c = (ph_ + off) % 1.0
        if c < 0.5:                                           # stance: bent on the higher tread -> straight
            w = smooth(c / 0.5)
            hip, knee, ank = 52 * (1 - w) - 6 * w, 74 * (1 - w) + 6 * w, 14 * (1 - w)
        else:                                                 # swing: lift the foot onto the next tread
            w = (c - 0.5) / 0.5
            hip = -6 + 58 * smooth(w)
            knee = 6 + 96 * math.sin(math.pi * min(1.0, w * 1.1)) * (1 - 0.3 * w) + 74 * smooth(w) * 0.3
            ank = 14 * smooth(w)
        q[f'hip_{side}'] = hip; q[f'knee_{side}'] = knee; q[f'ankle_{side}'] = ank
    # left hand on the west rail, right arm swinging a little
    q.update(sh_l=36, sh_l_out=22, elbow_l=34, sh_r=14 + 10 * math.sin(2 * math.pi * ph_), sh_r_out=8, elbow_r=30)
    return q


def woman_state(t):
    """(pose, M, visible)."""
    W_ = WOMAN
    if t < HOOK_END or t >= PAY_T:
        p, M = seated_state()
        return p(t), M(t), True
    if PRESS_T[0] - 0.27 <= t < 14.68:                              # line 4: crouch at the corner, press, rise, watch
        at = (2.62, 2.10, -55.0)
        if t < 12.40:
            u = smooth(c01((t - (PRESS_T[0] - 0.27)) / 0.25)) * (1 - 0.35 * smooth(c01((t - PRESS_T[2]) / 0.3)))
            q = fg.lerp_pose(dict(PRESS, sh_r=20, elbow_r=40), PRESS, u)
            push = 0.012 * smooth(c01((t - PRESS_T[0]) / 0.2)) * (1 - smooth(c01((t - PRESS_T[1]) / 0.2)))
            q['sh_r'] = q['sh_r'] + 60 * push
            return q, W_.root(q, at), True
        u = smooth(c01((t - 12.40) / 0.45))
        q = fg.lerp_pose(PRESS, RELAX, u)
        back = smooth(c01((t - 12.40) / 0.45))
        x = 2.62 + 0.20 * back; y = 2.10 - 0.36 * back
        yaw = -55 + 25 * back
        if t > 12.7:
            q = fg.lerp_pose(q, WATCH, smooth(c01((t - 12.7) / 0.4)))
        return q, W_.root(q, (x, y, yaw)), True
    if 20.40 <= t < 21.48:                                          # line 6: at the door, then climbs
        if t < CLIMB[0]:
            q = dict(RELAX, neck=-12)
            return q, W_.root(q, (1.60, SY0 - 0.12, 0.0)), True
        s = (t - CLIMB[0]) / CLIMB[1]                               # treads climbed (continuous)
        q = climb_pose((s / 2.0) % 1.0)
        k = int(s)
        y = SY0 - 0.12 + GO * s
        floor = RISE * max(0, k)
        return q, W_.root(q, (1.60, y, 0.0), floor=floor), True
    return 'stand', W_.root('stand', (2.6, 1.6, 0.0)), False


def people(tl):
    cache = {}

    def st(t):
        if t not in cache:
            if len(cache) > 32:
                cache.clear()
            cache[t] = woman_state(t)
        return cache[t]
    WOMAN.animate(tl, pose=lambda t: st(t)[0], M=lambda t: st(t)[1], visible=lambda t: st(t)[2])

    def book(t):
        q, M, v = st(t)
        if not v or not (t < HOOK_END or t >= PAY_T):
            return I4, False
        return book_M(q, M)
    tl.custom('w_book', book)
    ev = tl.ev
    for k in range(7):
        ev(CLIMB[0] + CLIMB[1] * k + 0.05, f'step{k}', 0.2, 'pluck_step'); tl.events[-1]['note'] = k % 5


# ------------------------------------------------------------------------------------------- Blender: fades, exposure
def expo(t):
    """Per-shot exposure offsets (Blender), from the look test: the attic interior shots read 85-115 against 180 on the landing."""
    if 2.0 <= t < HOOK_END:
        return 0.45 * smooth(c01((t - 2.0) / 0.5))
    i = shot(t)
    if i == 13:
        return 1.30
    if i in (14, 16, 22):
        return 1.25
    if 13 <= i <= 22:
        return 0.95
    if 1 <= i <= 11 or i == 23:
        return -0.18
    if i == 24:
        return -0.15
    return 0.0


def world_hook(bpy, sc, world):
    nfr = sc.frame_end
    fps = sc.render.fps
    if sc.camera is not None:
        sc.camera.data.clip_start = 0.01
        sc.camera.data.clip_end = 200.0
    for m in bpy.data.materials:
        if not m.use_nodes or m.node_tree is None:
            continue
        nt = m.node_tree
        out = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None)
        if out is None or not out.inputs['Surface'].links:
            continue
        src = out.inputs['Surface'].links[0].from_socket
        at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_type = 'OBJECT'; at.attribute_name = 'xa'
        tr = nt.nodes.new('ShaderNodeBsdfTransparent')
        mx = nt.nodes.new('ShaderNodeMixShader')
        nt.links.new(at.outputs['Fac'], mx.inputs['Fac'])
        nt.links.new(src, mx.inputs[1]); nt.links.new(tr.outputs['BSDF'], mx.inputs[2])
        nt.links.new(mx.outputs['Shader'], out.inputs['Surface'])
    # a pale studio world (the cutaways float in it)
    bg = next((n for n in world.node_tree.nodes if n.type == 'BACKGROUND'), None)
    if bg is not None:
        bg.inputs['Color'].default_value = (0.80, 0.82, 0.84, 1.0)
        bg.inputs['Strength'].default_value = 1.0
    if REST:
        for o in bpy.data.objects:
            if o.name in ('xh_lo', 'xh_hi', 'xl_pk'):
                o['xa'] = 1.0 if REST_XR else 0.0
        return
    for o in bpy.data.objects:
        fn = FADE_PIECES.get(o.name)
        if fn is None:
            continue
        o['xa'] = 0.0
        last = None
        for f in range(nfr):
            v = round(float(min(1.0, max(0.0, fn(f / fps)))), 4)
            if last is not None and v != last and f > 0:
                o['xa'] = last
                o.keyframe_insert('["xa"]', frame=f)         # hold the old value up to the change
            if v != last or f == nfr - 1:
                o['xa'] = v
                o.keyframe_insert('["xa"]', frame=f + 1)
            last = v
        print(f'world_hook: fade on {o.name}', flush=True)
    base = BLENDER['exposure']
    last = None
    for f in range(nfr):
        v = base + expo(f / fps)
        if v != last or f == nfr - 1:
            sc.view_settings.exposure = v
            sc.keyframe_insert(data_path='view_settings.exposure', frame=f + 1)
        last = v


def music_cfg():
    return dict(bpm=BPM, MUSIC=dict(drop_at=0, chords=[[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62]],
                                    roots=[45, 41, 43, 40], pluck_bars='all', riser=False,
                                    hush=[[18.14, 19.80]], mute=[[33.63, 33.88]]))


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(out, exist_ok=True)
    build()
    rk.write_scene(os.path.join(out, 'scene.bin'))
    timeline().export(DUR, camera, lights, out)
    json.dump(music_cfg(), open(os.path.join(out, 'music.json'), 'w'))
