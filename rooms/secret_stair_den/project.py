"""The Secret Room Under the Stairs (N2): a bright double-height hall whose staircase hides a gaming den.

A 3.4 x 5.2 m entrance hall, 5.0 m high. The stair runs up the west wall (x 0..1.30) from y 1.05 to a gallery landing
at z 2.88 (y 4.425..5.2). Under it, behind a white side panel (x 1.26..1.30) with a hidden door, is the den.
Hook: a boy in the empty hall; the stringer slams in diagonally; the panels, then the steps land, rising. Riser
drawers and a low pull-out fill with shoes and boots; the bench, coats, pendant and blinds (slatted sun) follow. Mum
comes home, hangs her coat and goes through. The boy sneaks in, checks over his shoulder, pushes the panel and ducks
into the dark. WOW: the side panel sinks into the floor (cut-away), LED strips flick on and the den builds around him:
rug, beanbag, desk, monitor, posters, headphones, snack drawer, a tall unit of games, a mini fridge of drinks, fairy
lights. He drops into the beanbag. Funny beat (a section through the stair): Mum walks back, looks around, shrugs and
leaves; he turns and waves. A drifting wide of the cut-away ends it. White shell, light oak, sage accent. 40 s.

    ROOM_REST=1 python3 ../../pipeline/run.py project.py <workdir> probe 0.5,1.5,...   # finished room, station start poses
    ROOM_REST=1 ROOM_END=1 ...                                                         # station end poses
    ROOM_CUT=1 (closure sunk) / ROOM_CUT=2 (section through the stair) for the rest probes
Units: metres. x = east, y = north, z = up.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'pipeline'))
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
REST_CUT = int(os.environ.get('ROOM_CUT', '0'))
KIT = os.environ.get('NOKIT') != '1'

W, D, H = 3.4, 5.2, 5.0
FPS = 25
DUR = 24.0 if REST else 40.0
BPM = 120.0

# stair
SX = 1.30                      # stair width (treads x 0..SX)
CX0, CX1 = 1.26, 1.30          # side closure (the den's wall to the hall)
SR0, SR1 = 1.30, 1.335         # stringer band (outboard of the closure)
Y0, GO, RISE, NT = 1.05, 0.225, 0.18, 15
LY = Y0 + NT * GO              # 4.425: landing front
LZ = 2.88                      # landing top
LZB = 2.66                     # landing underside
YCUT = Y0 + 10 * GO            # 3.30: the section cut (start of tread 10)
DOOR = (2.60, 3.25, 1.00)      # hidden door: y0, y1, top
PO = (2.062, 2.548, 0.545)     # low pull-out: y0, y1, top
WIN = (2.62, 3.42, 0.55, 3.55)  # east window: y0, y1, z0, z1
FD = (2.10, 3.10, 2.35)        # front door (south wall): x0, x1, top
ND = (2.10, 3.00, 2.30)        # north doorway: x0, x1, top
SUN_DIR = np.array([-0.80, 0.14, -0.58]) / np.linalg.norm([-0.80, 0.14, -0.58])
NSL = 58                       # blind slats
SL_TOP, SL_BOT = WIN[3] - 0.06, WIN[2] + 0.05
SL_P = (SL_TOP - SL_BOT) / (NSL - 1)
CAPTIONS = []


def nose(y):
    return 0.8 * (y - Y0) + 0.18


def soff(y):
    return max(0.0, 0.8 * (y - Y0) - 0.22)


def cl(y):                     # top of the closure (under the stringer)
    return nose(y) - 0.27


# ------------------------------------------------------------------------------------------- geometry helpers
def prism_x(x0, x1, poly):
    """Extrude a convex polygon [(y, z), ...] along x from x0 to x1 (flat normals)."""
    pts = np.array(poly, float)
    a = 0.5 * sum(pts[i, 0] * pts[(i + 1) % len(pts), 1] - pts[(i + 1) % len(pts), 0] * pts[i, 1] for i in range(len(pts)))
    if a < 0:
        pts = pts[::-1]
    n = len(pts)
    P, N = [], []
    for x, nx in ((x1, 1.0), (x0, -1.0)):
        for i in range(1, n - 1):
            tri = [[x, *pts[0]], [x, *pts[i]], [x, *pts[i + 1]]]
            if nx < 0:
                tri = [tri[0], tri[2], tri[1]]
            P.append(tri); N.append([[nx, 0, 0]] * 3)
    for i in range(n):
        (ya, za), (yb, zb) = pts[i], pts[(i + 1) % n]
        nrm = np.array([0.0, zb - za, -(yb - ya)])
        L = np.linalg.norm(nrm)
        if L < 1e-9:
            continue
        nrm /= L
        q = [[x0, ya, za], [x0, yb, zb], [x1, yb, zb], [x1, ya, za]]
        P += [[q[0], q[2], q[1]], [q[0], q[3], q[2]]]
        N += [[nrm] * 3, [nrm] * 3]
    return np.array(P, float), np.array(N, float)


def disc(inst, c, r, z0, z1, m, n=28):
    add(inst, lathe(rprof(r, z0, z1, min(0.004, (z1 - z0) * 0.45), 3), n, c), m)


def pillow(inst, c, size, tilt, m, yaw=0.0):
    c = np.array(c, float)
    hw, t0, hh = size[0] / 2, size[1], size[2] / 2
    n = 18
    us = np.linspace(-1, 1, n)
    for sg in (1, -1):
        V = np.zeros((n, n, 3))
        for i, u in enumerate(us):
            for j, v in enumerate(us):
                th = t0 * 0.5 * max(0.0, (1 - abs(u) ** 3.5) * (1 - abs(v) ** 3.5)) ** 0.55 + 0.004
                corner = 1 - 0.06 * (abs(u) * abs(v)) ** 3
                V[i, j] = (u * hw * corner, sg * th, v * hh * corner)
        add(inst, xform(grid_tris(V), T(*c) @ R('z', yaw) @ R('x', tilt)), m)


def placed(fn, inst, M, *a, **kw):
    fn('_tmp', (0.0, 0.0, 0.0), *a, **kw)
    parts = rk.INST.pop('_tmp'); rk.ORDER.remove('_tmp')
    if inst not in rk.INST:
        rk.INST[inst] = []; rk.ORDER.append(inst)
    Rm = M[:3, :3].astype(np.float32); tv = M[:3, 3].astype(np.float32)
    for P, N, mi in parts:
        rk.INST[inst].append(((P @ Rm.T + tv).astype(np.float32), (N @ Rm.T).astype(np.float32), mi))


def shoe(inst, x, y, z, m, yaw=0.0, s=1.0, boot=0.0, sole='sole'):
    """A sneaker (boot > 0: a taller shaft), length along +y before yaw, standing on z."""
    M = T(x, y, z) @ R('z', math.radians(yaw)) @ S(s, s, s)
    add(inst, xform(rbox((0, 0, 0.012), (0.085, 0.22, 0.024), 0.010, 3), M), sole)
    add(inst, xform(ellipsoid((0, -0.035, 0.045), (0.040, 0.075, 0.036 + 0.01 * boot), 12), M), m)
    add(inst, xform(ellipsoid((0, 0.055, 0.032), (0.038, 0.055, 0.022), 10), M), m)
    if boot:
        add(inst, xform(tube([(0, -0.05, 0.05), (0, -0.055, 0.05 + 0.16 * boot)], 0.038, 12), M), m)


def pair(inst, x, y, z, m, yaw=0.0, s=1.0, boot=0.0, sole='sole'):
    a = math.radians(yaw)
    dx, dy = 0.052 * s * math.cos(a), 0.052 * s * math.sin(a)
    shoe(inst, x - dx, y - dy, z, m, yaw, s, boot, sole)
    shoe(inst, x + dx, y + dy, z, m, yaw + 4, s, boot, sole)


def coat(inst, x, y, z_peg, col, seed, length=0.86, width=0.50, print_=None):
    """A coat hanging from a wall peg on the east wall, facing the room (-x): an A-line body with a soft drape, two
    sleeves hanging at its sides, a collar and a hanging loop."""
    m = kp.fabric_mat(f'ff_wool_{col[0]}_{col[1]}_{col[2]}', tuple(col), 'rough_linen')
    rng_ = np.random.default_rng(seed)
    z0 = z_peg - 0.07
    nu, nz = 14, 18
    for sg in (1, -1):                                   # front and back skins of the body
        V = np.zeros((nu, nz, 3))
        for i, u in enumerate(np.linspace(-1, 1, nu)):
            for j, v in enumerate(np.linspace(0, 1, nz)):
                hw = width * (0.30 + 0.16 * v ** 0.8)     # narrow shoulders, wider hem
                zz = z0 - 0.03 - v * length + 0.02 * (1 - abs(u)) * (v < 0.08)
                th = (0.030 + 0.018 * v) * (1 - abs(u) ** 3) ** 0.5 + 0.003
                fold = 0.008 * math.sin(u * 7 + seed) * v
                V[i, j] = (x - sg * th - fold - 0.012 * v, y + u * hw, zz - 0.05 * (abs(u) ** 2) * (v < 0.1))
        add(inst, grid_tris(V), m)
    for sg in (-1, 1):                                   # sleeves, hanging straight down at the sides
        top = (x - 0.01, y + sg * width * 0.31, z0 - 0.07)
        bot = (x - 0.022, y + sg * width * 0.37, z0 - 0.07 - length * 0.62)
        add(inst, tube([top, ((top[0] + bot[0]) / 2 - 0.006, (top[1] + bot[1]) / 2, (top[2] + bot[2]) / 2), bot], 0.042, 12), m)
    add(inst, tube([(x - 0.02, y - width * 0.16, z0 - 0.02), (x - 0.045, y, z0 - 0.07), (x - 0.02, y + width * 0.16, z0 - 0.02)], 0.022, 10), m)
    add(inst, ellipsoid((x - 0.005, y, z0 - 0.045), (0.04, width * 0.30, 0.05), 14), m)        # shoulders
    add(inst, tube([(x, y, z0 - 0.02), (x + 0.02, y, z_peg + 0.01), (x + 0.045, y, z_peg - 0.005)], 0.004, 6), m)


# ------------------------------------------------------------------------------------------- materials
def materials():
    mat('subfloor', tex=3, col=srgb(132, 130, 128), p=(0.06,))
    mat('floor', tex=1, col=srgb(222, 198, 164), col2=srgb(204, 178, 142), rough=0.4, f0=0.04, glossy=True, p=(0.19, 1.5))
    mat('wall', tex=3, col=srgb(244, 244, 243), p=(0.012,))
    mat('ceiling', col=srgb(249, 249, 248))
    mat('ground', col=srgb(236, 236, 234), emis=(0.80, 0.80, 0.80))
    mat('white_cab', col=srgb(244, 244, 242), rough=0.42)
    mat('white_in', col=srgb(238, 238, 236))
    mat('riser', col=srgb(246, 246, 244), rough=0.45)
    wood_mats('oak', srgb(216, 188, 152), seed=3.0)
    mat('marble', tex=11, col=srgb(240, 240, 238), col2=srgb(196, 198, 202), rough=0.25, f0=0.04, glossy=True, p=(0.5,))
    mat('slat', col=srgb(232, 232, 230), rough=0.35, f0=0.04, glossy=True)
    mat('alu', col=srgb(206, 208, 212), rough=0.3, metal=1)
    mat('mirror', col=srgb(230, 232, 234), rough=0.03, metal=1)
    mat('blackm', col=srgb(40, 42, 46), rough=0.4, f0=0.04, glossy=True)
    mat('screen_off', col=srgb(30, 32, 36), rough=0.15, f0=0.04, glossy=True)
    mat('sole', col=srgb(246, 246, 244), rough=0.6)
    mat('backdrop', tex=9, emis=(1.35, 1.35, 1.35), p=(0.0, 1.0))
    mat('backdrop_s', tex=9, emis=(1.35, 1.35, 1.35), p=(0.0, 0.0))
    mat('bulb', col=(0, 0, 0), emis=(9.0, 8.2, 6.6))
    mat('led_on', col=(0, 0, 0), emis=(14.0, 12.6, 10.4))
    mat('led_off', col=srgb(236, 236, 232), rough=0.5)
    mat('fl_on', col=(0, 0, 0), emis=(12.0, 9.6, 6.2))
    mat('fl_off', col=srgb(240, 236, 226), rough=0.3)
    mat('wire', col=srgb(70, 74, 70), rough=0.5)
    mat('shade', col=srgb(248, 246, 242), rough=0.8)
    mat('ceramic', col=srgb(244, 243, 240), rough=0.22, f0=0.04, glossy=True)
    mat('sage', col=srgb(150, 178, 152), rough=0.5)
    mat('sage_fab', tex=6, col=srgb(160, 186, 160))
    mat('fridge', col=srgb(156, 190, 166), rough=0.3, f0=0.04, glossy=True)
    mat('fridge_in', col=srgb(246, 248, 248), rough=0.3)
    mat('bb', tex=6, col=srgb(150, 180, 152))
    mat('cush_a', tex=6, col=srgb(236, 170, 176))
    mat('cush_b', tex=6, col=srgb(250, 212, 120))
    mat('cush_c', tex=6, col=srgb(150, 196, 150))
    mat('rug', tex=7, col=srgb(242, 240, 234), col2=srgb(150, 178, 152), p=(0, 0.14))
    mat('rug_den', tex=7, col=srgb(248, 246, 240), col2=srgb(196, 200, 196), p=(1, 0.10))
    mat('leaf', col=srgb(70, 118, 64)); mat('leaf2', col=srgb(100, 146, 78))
    for nm, c in (('sh_red', (226, 92, 80)), ('sh_blue', (80, 140, 214)), ('sh_yel', (246, 200, 76)), ('sh_grn', (110, 186, 130)),
                  ('sh_pink', (240, 150, 180)), ('sh_wht', (246, 246, 244)), ('sh_navy', (52, 66, 104)), ('sh_grey', (176, 180, 186)),
                  ('sh_tan', (206, 176, 140)), ('sh_lilac', (180, 160, 214))):
        mat(nm, col=srgb(*c), rough=0.55)
    for nm, c in (('toy_red', (226, 92, 80)), ('toy_blue', (80, 150, 220)), ('toy_yel', (250, 204, 70)), ('toy_grn', (110, 190, 120)),
                  ('toy_wht', (246, 244, 240))):
        mat(nm, col=srgb(*c), rough=0.35, f0=0.04, glossy=True)
    # the monitor's abstract landscape (emission only: no logos, no UI, no text)
    mat('scr_sky', col=(0, 0, 0), emis=(1.30, 1.75, 2.30))
    mat('scr_sun', col=(0, 0, 0), emis=(2.60, 2.30, 1.40))
    mat('scr_hill', col=(0, 0, 0), emis=(0.55, 1.45, 0.80))
    mat('scr_hill2', col=(0, 0, 0), emis=(0.30, 1.00, 0.85))
    mat('scr_lake', col=(0, 0, 0), emis=(0.45, 1.10, 1.80))
    mat('scr_pink', col=(0, 0, 0), emis=(2.30, 1.10, 1.60))


def kit_looks():
    if ph is None or not KIT:
        return
    ph.texture('floor', 'laminate_floor_02', rot=90, tint=srgb(222, 200, 168), tint_amount=0.75, rough=0.9)
    oak = srgb(216, 188, 152)
    for i, ax in enumerate('xyz'):
        ph.texture(f'oak_{ax}', 'oak_veneer_01', tile=0.9, tint=oak, tint_amount=0.85, grain=i, rough=0.85, normal=0.6)
    ph.texture('wall', 'white_plaster_02', tile=1.6, tint=rk.MATS[rk.MATIDX['wall']][1:4], detail=0.18, normal=0.3)
    ph.texture('marble', 'marble_01', tile=0.8, tint=srgb(240, 240, 238), tint_amount=0.6, rough=0.6, detail=0.6)
    for m, tex, tile in (('sage_fab', 'rough_linen', 0.2), ('bb', 'knitted_fleece', 0.14), ('cush_a', 'rough_linen', 0.2),
                         ('cush_b', 'rough_linen', 0.2), ('cush_c', 'rough_linen', 0.2)):
        ph.texture(m, tex, tile=tile, tint=rk.MATS[rk.MATIDX[m]][1:4], detail=0.5, normal=0.8)
        ph.shade(m, sheen=0.35)
    for m in ('rug', 'rug_den'):
        ph.shade(m, sheen=0.3)
    for nm in [n for n in rk.MATIDX if n.startswith('sh_')]:
        ph.texture(nm, 'denim_fabric' if nm in ('sh_navy', 'sh_blue') else 'cotton_jersey', tile=0.12,
                   tint=rk.MATS[rk.MATIDX[nm]][1:4], detail=0.5, normal=0.6)


# ------------------------------------------------------------------------------------------- shell
def build_shell():
    r = 'room'
    add(r, box(-0.3, -0.3, -0.25, W + 0.3, D + 0.3, -0.012), 'subfloor')
    add('ceil', box(-0.3, -0.3, H, W + 0.3, D + 0.3, H + 0.12), 'ceiling')
    add('ground', box(-25, -25, -0.32, 25, 25, -0.27), 'ground')
    add(r, box(-0.3, -0.3, -0.25, 0, D + 0.3, H + 0.12), 'wall')                                    # west
    # east wall with the tall window
    wy0, wy1, wz0, wz1 = WIN
    add(r, box(W, -0.3, -0.25, W + 0.3, wy0, H + 0.12), 'wall')
    add(r, box(W, wy1, -0.25, W + 0.3, D + 0.3, H + 0.12), 'wall')
    add(r, box(W, wy0, -0.25, W + 0.3, wy1, wz0 - 0.03), 'wall')
    add(r, box(W, wy0, wz1, W + 0.3, wy1, H + 0.12), 'wall')
    fx0, fx1 = W + 0.16, W + 0.21
    ym = (wy0 + wy1) / 2
    for b in (box(fx0, wy0, wz0, fx1, wy0 + 0.05, wz1), box(fx0, wy1 - 0.05, wz0, fx1, wy1, wz1),
              box(fx0, wy0 + 0.05, wz1 - 0.05, fx1, wy1 - 0.05, wz1), box(fx0, wy0 + 0.05, wz0, fx1, wy1 - 0.05, wz0 + 0.05),
              box(fx0, wy0 + 0.05, 2.03, fx1, wy1 - 0.05, 2.07)):
        add(r, b, 'white_cab')
    for b in (box(W, wy0, wz0, fx0, wy0 + 0.008, wz1), box(W, wy1 - 0.008, wz0, fx0, wy1, wz1),
              box(W, wy0 + 0.008, wz1 - 0.008, fx0, wy1 - 0.008, wz1)):
        add(r, b, 'white_in')
    # deep stone window seat
    add('sill', box(W, wy0 - 0.04, wz0 - 0.06, W + 0.16, wy1 + 0.04, wz0 - 0.002), 'marble')
    add('sill_lid', box(W - 0.30, wy0 - 0.04, wz0 - 0.06, W - 0.002, wy1 + 0.04, wz0 - 0.002), 'marble')
    for b in (box(W - 0.28, wy0 - 0.02, 0.0, W, wy0, wz0 - 0.062), box(W - 0.28, wy1, 0.0, W, wy1 + 0.02, wz0 - 0.062),
              box(W - 0.28, wy0, 0.0, W - 0.26, wy1, wz0 - 0.062), box(W - 0.26, wy0, 0.0, W, wy1, 0.03)):
        add('sill', b, 'white_cab')
    add('sill', box(W - 0.26, wy0, 0.03, W - 0.01, wy1, 0.04), 'white_in')
    # south wall with the front door opening
    x0, x1, zt = FD
    add(r, box(-0.3, -0.3, -0.25, x0, 0, H + 0.12), 'wall')
    add(r, box(x1, -0.3, -0.25, W + 0.3, 0, H + 0.12), 'wall')
    add(r, box(x0, -0.3, zt, x1, 0, H + 0.12), 'wall')
    for b in (box(x0 - 0.06, -0.01, 0, x0, 0.012, zt + 0.06), box(x1, -0.01, 0, x1 + 0.06, 0.012, zt + 0.06),
              box(x0, -0.01, zt, x1, 0.012, zt + 0.06)):
        add(r, b, 'white_cab')                                                                      # architrave
    add(r, box(x0, -0.3, -0.012, x1, 0, 0.0), 'oak_x')                                              # threshold
    add('backdrop_s', box(-10, -4.0, -5, 14, -3.95, 9), 'backdrop_s')
    add('outside', box(-6, -3.9, -0.30, 9, -0.3, -0.25), 'ground')
    # north wall with the doorway, and a short lit corridor behind it
    x0, x1, zt = ND
    add(r, box(-0.3, D, -0.25, x0, D + 0.3, H + 0.12), 'wall')
    add(r, box(x1, D, -0.25, W + 0.3, D + 0.3, H + 0.12), 'wall')
    add(r, box(x0, D, zt, x1, D + 0.3, H + 0.12), 'wall')
    for b in (box(x0 - 0.06, D - 0.012, 0, x0, D + 0.01, zt + 0.06), box(x1, D - 0.012, 0, x1 + 0.06, D + 0.01, zt + 0.06),
              box(x0, D - 0.012, zt, x1, D + 0.01, zt + 0.06)):
        add(r, b, 'white_cab')
    c = 'corr'
    add(c, box(0.8, D + 0.3, -0.012, 4.2, D + 1.6, 0.0), 'floor')
    add(c, box(0.8, D + 1.6, -0.25, 4.2, D + 1.9, 2.9), 'wall')
    add(c, box(0.5, D + 0.3, -0.25, 0.8, D + 1.6, 2.9), 'wall')
    add(c, box(4.2, D + 0.3, -0.25, 4.5, D + 1.6, 2.9), 'wall')
    add(c, box(0.5, D + 0.3, 2.62, 4.5, D + 1.9, 2.9), 'ceiling')
    add(c, box(0.8, D + 1.58, 0.9, 1.6, D + 1.6, 1.9), 'oak_y')                                     # a picture far down the corridor
    add(c, box(0.85, D + 1.575, 0.95, 1.55, D + 1.58, 1.85), 'art_c')
    # skirting on the open walls
    for b in (box(SR1, 0.0, 0, W - 0.30, 0.012, 0.07), box(W - 0.012, 2.2, 0, W, WIN[0] - 0.04, 0.07),
              box(W - 0.012, WIN[1] + 0.04, 0, W, D, 0.07)):
        add(r, b, 'white_cab')
    add('backdrop', box(W + 4.0, -10, -5, W + 4.05, 14, 9), 'backdrop')
    add(r, box(0, 0, -0.012, W, D, 0.0), 'floor')


# ------------------------------------------------------------------------------------------- the stair
def build_stair(rng):
    # stringer (split at the section cut)
    ya = Y0 - 0.03
    yf = Y0 + 0.09 / 0.8
    add('str0', prism_x(SR0, SR1, [(ya, 0.0), (ya, nose(ya) + 0.05), (YCUT, nose(YCUT) + 0.05), (YCUT, nose(YCUT) - 0.27), (yf, 0.0)]), 'oak_y')
    add('str1', prism_x(SR0, SR1, [(YCUT, nose(YCUT) - 0.27), (LY, LZ - 0.27), (LY, LZ + 0.05), (YCUT, nose(YCUT) + 0.05)]), 'oak_y')
    # steps
    for k in range(NT):
        y0, y1 = Y0 + k * GO, Y0 + (k + 1) * GO
        zt = (k + 1) * RISE
        nm = f'st{k}'
        wood(nm, 0.0, y0 - 0.025, zt - 0.04, SX, y1, zt, 'oak')
        if k == 0:                                         # frame round riser drawer 0
            for b in (box(0, y0, 0, 0.06, y1, zt - 0.04), box(1.21, y0, 0, CX0, y1, zt - 0.04),
                      box(0.06, y0, 0.128, 1.21, y1, zt - 0.04)):
                add(nm, b, 'riser')
        elif k == 1:                                       # frame round riser drawer 1 (and the roof of drawer 0's bay)
            for b in (box(0, y0, 0, 0.06, y1, zt - 0.04), box(1.21, y0, 0, CX0, y1, zt - 0.04),
                      box(0.06, y0, 0.128, 1.21, y1, 0.15), box(0.06, y0, 0.31, 1.21, y1, zt - 0.04)):
                add(nm, b, 'riser')
            add(nm, box(0.06, y1 - 0.03, 0.0, 1.21, y1 - 0.01, 0.128), 'white_in')         # back of drawer 0's bay
        else:
            add(nm, prism_x(0.0, CX0, [(y0, soff(y0)), (y1, soff(y1)), (y1, zt - 0.04), (y0, zt - 0.04)]), 'riser')
    # landing / gallery slab
    wood('landing', 0.0, LY - 0.025, LZ - 0.04, W, D, LZ, 'oak')
    add('landing', box(0.0, LY, LZB, W, D, LZ - 0.04), 'riser')
    add('landing', box(SR1 + 0.06, LY, LZ, W, LY + 0.07, LZ + 0.95), 'white_cab')                   # solid balustrade
    wood('landing', SR1 + 0.05, LY - 0.005, LZ + 0.95, W, LY + 0.08, LZ + 0.99, 'oak')
    # handrail on slim posts (split at the cut)
    for part, ks in (('rail0', range(0, 10)), ('rail1', range(10, NT))):
        for k in ks:
            yc = Y0 + (k + 0.5) * GO
            zt = (k + 1) * RISE
            add(part, box(1.268, yc - 0.006, zt, 1.292, yc + 0.006, nose(yc) + 0.86), 'white_cab')
        ya_, yb_ = (Y0 - 0.02, YCUT) if part == 'rail0' else (YCUT, LY + 0.05)
        add(part, tube([(1.28, ya_, nose(ya_) + 0.88), (1.28, yb_, nose(min(yb_, LY)) + 0.88 + (0.0 if yb_ <= LY else 0.0))], 0.024, 12), 'oak_y')
    # the side closure: the den's wall to the hall, in sections
    add('pc0', prism_x(CX0, CX1, [(yf, 0.0), (PO[0] - 0.002, 0.0), (PO[0] - 0.002, cl(PO[0] - 0.002))]), 'white_cab')
    add('pc1', prism_x(CX0, CX1, [(PO[0] - 0.002, PO[2] + 0.005), (PO[1] + 0.002, PO[2] + 0.005), (PO[1] + 0.002, cl(PO[1] + 0.002)),
                                  (PO[0] - 0.002, cl(PO[0] - 0.002))]), 'white_cab')
    add('pc1', box(CX0, PO[0] - 0.002, 0.0, CX1, PO[1] + 0.002, 0.012), 'white_cab')
    d0, d1, dz = DOOR
    add('pc2', prism_x(CX0, CX1, [(PO[1] + 0.002, dz), (YCUT, dz), (YCUT, cl(YCUT)), (PO[1] + 0.002, cl(PO[1] + 0.002))]), 'white_cab')
    add('pc2', box(CX0, PO[1] + 0.002, 0.0, CX1, d0, dz), 'white_cab')
    add('pc2', box(CX0, d1, 0.0, CX1, YCUT, dz), 'white_cab')
    add('sdoor', box(CX0 + 0.003, d0 + 0.003, 0.004, CX1 - 0.002, d1 - 0.003, dz - 0.004), 'white_cab')
    add('sdoor', box(CX1 - 0.002, d0 + 0.05, dz - 0.30, CX1 + 0.006, d0 + 0.062, dz - 0.16), 'oak_z')     # a slim touch latch strip
    add('pc3', prism_x(CX0, CX1, [(YCUT, 0.0), (LY, 0.0), (LY, LZ - 0.27), (YCUT, cl(YCUT))]), 'white_cab')
    add('pc4', box(CX0, LY, 0.0, CX1, D, LZB), 'white_cab')
    add('pc4', box(SR0, LY, LZB - 0.25, SR1, D, LZB), 'white_cab')                                   # lintel band under the landing


def build_stair_storage(rng):
    # riser drawer 0 (step 0) and 1 (step 1), pulled toward the hall (-y)
    for nm, (z0, z1, ya, depth) in (('rd0', (0.014, 0.126, Y0, 0.40)), ('rd1', (0.152, 0.308, Y0 + GO, 0.22))):
        add(nm, box(0.064, ya - 0.004, z0, 1.206, ya + 0.014, z1), 'riser')
        add(nm, box(0.50, ya - 0.010, z1 - 0.030, 0.77, ya - 0.004, z1 - 0.022), 'alu')
        add(nm, box(0.08, ya + 0.014, z0, 1.19, ya + depth, z0 + 0.010), 'white_in')
        for b in (box(0.08, ya + 0.014, z0 + 0.01, 0.092, ya + depth, z1 - 0.02), box(1.178, ya + 0.014, z0 + 0.01, 1.19, ya + depth, z1 - 0.02),
                  box(0.092, ya + depth - 0.012, z0 + 0.01, 1.178, ya + depth, z1 - 0.02)):
            add(nm, b, 'white_in')
    cols = ['sh_red', 'sh_wht', 'sh_blue', 'sh_yel', 'sh_grn', 'sh_pink', 'sh_navy', 'sh_lilac', 'sh_grey']
    for i in range(4):                                     # four pairs lying in drawer 0 (adult trainers)
        x = 0.20 + i * 0.27
        pair(f'rd0_s{i}', x, Y0 + 0.20, 0.025, cols[i], yaw=0, s=0.92)
    for i in range(5):                                     # five pairs of kids' shoes in drawer 1
        x = 0.18 + i * 0.215
        pair(f'rd1_s{i}', x, Y0 + GO + 0.115, 0.163, cols[(i + 4) % len(cols)], yaw=0, s=0.62)
    # the low pull-out on the hall side (pulls +x): boots, an umbrella
    y0, y1, zt = PO
    add('po', box(CX0 + 0.004, y0, 0.015, CX1 - 0.002, y1, zt), 'white_cab')                         # front, flush with the closure
    add('po', box(CX1 - 0.002, (y0 + y1) / 2 - 0.10, zt - 0.06, CX1 + 0.006, (y0 + y1) / 2 + 0.10, zt - 0.048), 'oak_y')
    add('po', box(0.10, y0 + 0.02, 0.015, CX0 + 0.004, y1 - 0.02, 0.03), 'white_in')
    for b in (box(0.10, y0 + 0.02, 0.03, CX0 + 0.004, y0 + 0.034, zt - 0.06), box(0.10, y1 - 0.034, 0.03, CX0 + 0.004, y1 - 0.02, zt - 0.06),
              box(0.10, y0 + 0.034, 0.03, 0.114, y1 - 0.034, zt - 0.03)):
        add('po', b, 'white_in')
    for i, (m, sc) in enumerate((('sh_navy', 0.95), ('sh_red', 0.78), ('sh_yel', 0.78), ('sh_tan', 0.95), ('sh_pink', 0.72))):
        pair(f'po_b{i}', 0.24 + 0.20 * i, (y0 + y1) / 2 + 0.04, 0.03, m, yaw=0, s=sc, boot=1.0)
    add('po_u', tube([(1.20, y0 + 0.06, 0.05), (1.20, y0 + 0.06, 0.46)], 0.008, 8), 'blackm')
    add('po_u', xform(lathe([(0.0, 0.0), (0.045, 0.06), (0.03, 0.34), (0.0, 0.36)], 16, (0, 0)), T(1.20, y0 + 0.06, 0.10)), 'sh_grn')
    add('po_u', tube([(1.20, y0 + 0.06, 0.46), (1.20, y0 + 0.10, 0.50), (1.20, y0 + 0.14, 0.47)], 0.009, 8), 'oak_x')


# ------------------------------------------------------------------------------------------- hall furniture
BENCH = (2.98, 0.95, 2.15)      # x0, y0, y1 (against the east wall)
PEGS = [1.15, 1.42, 1.69, 1.96]


def build_hall(rng):
    x0, y0, y1 = BENCH
    b = 'bench'
    wood(b, x0, y0, 0.42, W, y1, 0.46, 'oak')
    for yy in (y0, y0 + 0.39, y0 + 0.81, y1 - 0.02):
        add(b, box(x0 + 0.01, yy, 0.0, W, yy + 0.02, 0.42), 'white_cab')
    add(b, box(x0 + 0.01, y0, 0.0, W, y1, 0.02), 'white_cab')
    add(b, box(W - 0.02, y0, 0.02, W, y1, 0.42), 'white_in')
    add(b, box(x0 + 0.01, y0 + 0.02, 0.20, W - 0.02, y1 - 0.02, 0.215), 'white_in')
    add('bench_c', rbox((x0 + 0.21, (y0 + y1) / 2, 0.49), (0.38, y1 - y0 - 0.06, 0.06), 0.025, 4), 'sage_fab')
    cols = ['sh_wht', 'sh_red', 'sh_navy', 'sh_pink', 'sh_tan', 'sh_blue']
    k = 0
    for c in range(3):
        for zz in (0.02, 0.215):
            yc = y0 + 0.02 + 0.40 * c + 0.19
            pair(f'bc_s{k}', x0 + 0.20, yc, zz, cols[k], yaw=90, s=0.85 if zz < 0.1 else 0.7)
            k += 1
    # coat rail with pegs, three coats already hanging
    wood('pegs', W - 0.02, PEGS[0] - 0.12, 1.66, W, PEGS[-1] + 0.12, 1.75, 'oak')
    for yy in PEGS:
        add('pegs', tube([(W - 0.02, yy, 1.705), (W - 0.09, yy, 1.715)], 0.012, 10), 'oak_x')
    for i, (col, pr) in enumerate((((150, 178, 152), None), ((64, 78, 112), None), ((232, 150, 150), 'check'))):
        coat(f'coat{i}', W - 0.07, PEGS[i], 1.74, col, 30 + i, length=0.82 if i != 2 else 0.62, width=0.48 if i != 2 else 0.40, print_=pr)
    coat('mcoat_hook', W - 0.07, PEGS[3], 1.74, (186, 196, 214), 40, length=0.86, width=0.48)
    # round mirror on the north wall beside the doorway
    mx, mz, mr = 1.74, 1.55, 0.29
    add('mirror', xform(lathe(rprof(mr, 0, 0.03, 0.008, 3), 40, (0, 0)), T(mx, D, mz) @ R('x', math.pi / 2)), 'oak_y')
    add('mirror', xform(lathe(rprof(mr - 0.03, 0, 0.034, 0.003, 2), 40, (0, 0)), T(mx, D - 0.002, mz) @ R('x', math.pi / 2)), 'mirror')
    # runner rug
    add('runner', rbox((2.25, 2.35, 0.006), (0.82, 3.70, 0.012), 0.005, 3), 'rug')
    # pendant globe
    add('pendant', tube([(2.35, 2.40, H), (2.35, 2.40, 3.02)], 0.004, 6), 'wire')
    add('pendant', ellipsoid((2.35, 2.40, 2.80), (0.24, 0.24, 0.22), 24), 'shade')
    add('pendant_on', ellipsoid((2.35, 2.40, 2.78), (0.10, 0.10, 0.10), 10), 'bulb')
    # big abstract canvas above the stair
    add('art', box(0.0, 2.40, 3.35, 0.03, 3.80, 4.35), 'oak_z')
    add('art', box(0.03, 2.43, 3.38, 0.034, 3.77, 4.32), 'art_a')
    # front door leaf (hinged at its east edge, swings into the hall)
    x0, x1, zt = FD
    add('fdoor', box(x0 + 0.004, -0.05, 0.004, x1 - 0.004, -0.01, zt - 0.004), 'oak_z')
    add('fdoor', box(x0 + 0.06, -0.012, 1.0, x0 + 0.075, 0.0, 1.30), 'alu')


def build_blinds():
    ya, yb = WIN[0] + 0.012, WIN[1] - 0.012
    xb = W + 0.045
    add('bl_head', rbox((xb, (ya + yb) / 2, WIN[3] - 0.03), (0.05, yb - ya, 0.045), 0.006, 3), 'slat')
    for i in range(NSL):
        z = SL_TOP - i * SL_P
        add(f'bl_s{i}', box(xb - 0.022, ya + 0.004, z - 0.0015, xb + 0.022, yb - 0.004, z + 0.0015), 'slat')
    add('bl_bot', rbox((xb, (ya + yb) / 2, SL_BOT - 0.03), (0.050, yb - ya - 0.006, 0.014), 0.005, 3), 'slat')


# ------------------------------------------------------------------------------------------- the den
DESK = (0.0, 0.42, 3.38, 4.18, 0.48)   # x0, x1, y0, y1, top
BEAN = (0.88, 3.86)
TALL = (4.45, 5.18)                     # tall unit y range on the west wall (x 0..0.34)
FRIDGE = (0.03, 0.50, 4.47, 4.93, 0.60)
GAMES = []                              # shelf pieces, in fill order


def build_den(rng):
    # LED strips along the underside of the stair and the landing (split at the cut), off and on versions
    for half, (ya, yb) in (('s', (1.70, YCUT)), ('n', (YCUT, 4.43))):
        for xa in (0.10, 1.12):
            poly = [(ya, soff(ya) - 0.007), (yb, soff(yb) - 0.007), (yb, soff(yb) - 0.001), (ya, soff(ya) - 0.001)]
            add(f'led_off_{half}', prism_x(xa, xa + 0.016, poly), 'led_off')
            add(f'led_on_{half}', prism_x(xa + 0.001, xa + 0.015, [(p[0], p[1] - 0.0005) for p in poly]), 'led_on')
        # the cove strip along the top of the den's back (west) wall: the line that visibly lights up
        cpoly = [(ya, soff(ya) - 0.075), (yb, soff(yb) - 0.075), (yb, soff(yb) - 0.04), (ya, soff(ya) - 0.04)]
        add(f'led_off_{half}', prism_x(0.0, 0.010, cpoly), 'led_off')
        add(f'led_on_{half}', prism_x(0.0104, 0.0130, cpoly), 'led_on')
        for xa in (1.12,):
            if half == 'n':
                add('led_off_n', box(xa, LY, LZB - 0.007, xa + 0.016, D - 0.06, LZB - 0.001), 'led_off')
                add('led_on_n', box(xa + 0.001, LY, LZB - 0.0075, xa + 0.015, D - 0.06, LZB - 0.0015), 'led_on')
    # rug and beanbag
    add('rug_den', rbox((0.78, 3.60, 0.006), (0.90, 1.90, 0.012), 0.005, 3), 'rug_den')
    bx, by = BEAN
    prof = [(0.0, 0.012), (0.26, 0.02), (0.33, 0.10), (0.34, 0.22), (0.30, 0.36), (0.19, 0.46), (0.09, 0.48), (0.0, 0.44)]
    pr = np.array(prof)
    V = np.zeros((40, 24, 3))
    for i, th in enumerate(np.linspace(0, 2 * math.pi, 40)):
        for j, z in enumerate(np.linspace(0.012, 0.47, 24)):
            r = float(np.interp(z, pr[:, 1][:6], pr[:, 0][:6])) if z < 0.46 else 0.10
            r *= 1 + 0.035 * math.sin(7 * th + z * 9) * math.sin(math.pi * min(1, z / 0.46)) + 0.02 * math.sin(3 * th + 1)
            V[i, j] = (bx + r * math.cos(th), by + r * math.sin(th), z - 0.02 * math.sin(2 * th) * (z > 0.3))
    add('bean', grid_tris(V, closed_u=True), 'bb')
    add('bean', ellipsoid((bx, by, 0.44), (0.14, 0.14, 0.04), 12), 'bb')
    add('bean', ellipsoid((bx - 0.10, by, 0.40), (0.17, 0.26, 0.10), 16), 'bb')              # the slump
    # low zone: floor cushions
    pillow('cushA', (0.70, 2.30, 0.10), (0.46, 0.14, 0.42), math.pi / 2, 'cush_a', yaw=0.3)
    pillow('cushB', (0.40, 2.75, 0.09), (0.40, 0.12, 0.38), math.pi / 2 - 0.15, 'cush_b', yaw=-0.4)
    pillow('cushC', (0.55, 1.95, 0.08), (0.36, 0.11, 0.34), math.pi / 2, 'cush_a', yaw=0.9)
    # desk with a drawer, the monitor and its landscape
    x0, x1, y0, y1, zt = DESK
    dk = 'desk'
    wood(dk, x0, y0, zt - 0.03, x1, y1, zt, 'oak')
    add(dk, box(x0, y0, 0.0, x1 - 0.02, y0 + 0.022, zt - 0.03), 'white_cab')
    add(dk, box(x0, y1 - 0.022, 0.0, x1 - 0.02, y1, zt - 0.03), 'white_cab')
    dr = 'ddr'
    add(dr, box(x1 - 0.022, y0 + 0.03, zt - 0.15, x1, y1 - 0.03, zt - 0.034), 'oak_y')
    add(dr, box(x1, (y0 + y1) / 2 - 0.09, zt - 0.10, x1 + 0.008, (y0 + y1) / 2 + 0.09, zt - 0.088), 'alu')
    add(dr, box(0.03, y0 + 0.04, zt - 0.148, x1 - 0.022, y1 - 0.04, zt - 0.136), 'white_in')
    for b in (box(0.03, y0 + 0.04, zt - 0.136, 0.042, y1 - 0.04, zt - 0.06), box(0.042, y0 + 0.04, zt - 0.136, x1 - 0.022, y0 + 0.052, zt - 0.06),
              box(0.042, y1 - 0.052, zt - 0.136, x1 - 0.022, y1 - 0.04, zt - 0.06)):
        add(dr, b, 'white_in')
    pal = ['snack', 'berry', 'fresh', 'kids']
    for i in range(6):
        nm = f'ddr_p{i}'
        M = T(0.13 + 0.13 * (i % 2), y0 + 0.14 + 0.105 * i, zt - 0.136) @ R('z', math.radians(90 + rng.uniform(-8, 8))) @ R('x', math.radians(-72))
        placed(kp.packet, nm, M, (0.16, 0.05, 0.20), print_=('confetti', 'waves', 'dots')[i % 3], palette=pal[i % 4], seed=60 + i)
    # monitor: screen faces +x (the room)
    mc, mw, mz0, mz1 = 3.78, 0.62, zt + 0.10, zt + 0.46
    mn = 'mon'
    add(mn, box(0.10, mc - mw / 2, mz0, 0.135, mc + mw / 2, mz1), 'blackm')
    add(mn, box(0.135, mc - mw / 2 + 0.012, mz0 + 0.012, 0.137, mc + mw / 2 - 0.012, mz1 - 0.012), 'screen_off')
    add(mn, box(0.06, mc - 0.03, zt, 0.10, mc + 0.03, mz0 + 0.12), 'blackm')
    add(mn, rbox((0.10, mc, zt + 0.006), (0.16, 0.22, 0.012), 0.004, 3), 'blackm')
    sc = 'mon_scr'
    ya_, yb_, za_, zb_ = mc - mw / 2 + 0.014, mc + mw / 2 - 0.014, mz0 + 0.014, mz1 - 0.014
    xs = 0.1375
    add(sc, box(xs, ya_, za_, xs + 0.0015, yb_, zb_), 'scr_sky')
    add(sc, box(xs + 0.0015, ya_, za_, xs + 0.003, yb_, za_ + 0.07), 'scr_lake')
    hill = [(ya_, za_ + 0.06), (ya_ + 0.12, za_ + 0.17), (ya_ + 0.26, za_ + 0.10), (ya_ + 0.40, za_ + 0.21), (yb_, za_ + 0.08), (yb_, za_ + 0.05), (ya_, za_ + 0.05)]
    for i in range(len(hill) - 3):
        add(sc, prism_x(xs + 0.0015, xs + 0.0028, [hill[i], hill[i + 1], (hill[i + 1][0], za_ + 0.05), (hill[i][0], za_ + 0.05)]),
            'scr_hill' if i % 2 == 0 else 'scr_hill2')
    add(sc, prism_x(xs + 0.0015, xs + 0.0028, [hill[3], hill[4], (yb_, za_ + 0.05), (hill[3][0], za_ + 0.05)]), 'scr_hill2')
    sx_, sz_ = ya_ + 0.44, za_ + 0.25
    add(sc, prism_x(xs + 0.0016, xs + 0.0026, [(sx_ + 0.045 * math.cos(a), sz_ + 0.045 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 18, endpoint=False)]), 'scr_sun')
    add(sc, prism_x(xs + 0.0016, xs + 0.0026, [(ya_ + 0.10, za_ + 0.27), (ya_ + 0.22, za_ + 0.27), (ya_ + 0.22, za_ + 0.29), (ya_ + 0.10, za_ + 0.29)]), 'scr_pink')
    # posters on the west wall
    for nm, (pa, pb, pz0, pz1, m) in (('post_a', (3.42, 3.84, 0.98, 1.52, 'post_a')), ('post_b', (3.92, 4.26, 1.12, 1.66, 'post_b'))):
        add(nm, box(0.0, pa, pz0, 0.012, pb, pz1), 'white_cab')
        add(nm, box(0.012, pa + 0.015, pz0 + 0.015, 0.014, pb - 0.015, pz1 - 0.015), m)
    add('post_c', box(0.42, D - 0.012, 1.30, 1.06, D, 2.12), 'white_cab')
    add('post_c', box(0.435, D - 0.014, 1.315, 1.045, D - 0.012, 2.105), 'post_c')
    # headphones on a hook
    hy, hz = 3.20, 1.05
    hp = 'phones'
    add(hp, tube([(0.012, hy, hz + 0.04), (0.06, hy, hz + 0.04)], 0.006, 8), 'oak_x')
    arc = [(0.07, hy + 0.09 * math.cos(a), hz + 0.02 + 0.10 * math.sin(a)) for a in np.linspace(0.15, math.pi - 0.15, 12)]
    add(hp, tube(arc, 0.012, 10), 'toy_wht')
    for sg in (-1, 1):
        add(hp, xform(lathe(rprof(0.045, -0.018, 0.018, 0.012, 3), 20, (0, 0)), T(0.07, hy + sg * 0.09, hz - 0.03) @ R('x', math.pi / 2)), 'sage')
    # tall unit of games on the west wall, a mini fridge and a cubby under it
    t0, t1 = TALL
    tu = 'tall'
    add(tu, box(0.0, t0, 0.62, 0.34, t0 + 0.02, LZB - 0.03), 'white_cab')
    add(tu, box(0.0, t1 - 0.02, 0.0, 0.34, t1, LZB - 0.03), 'white_cab')
    add(tu, box(0.0, t0 + 0.02, LZB - 0.05, 0.34, t1 - 0.02, LZB - 0.03), 'white_cab')
    add(tu, box(0.0, 4.95, 0.0, 0.34, 4.97, 0.62), 'white_cab')
    shelves = (0.62, 1.02, 1.42, 1.82, 2.22)
    for z in shelves:
        add(tu, box(0.0, t0 + 0.02, z, 0.33, t1 - 0.02, z + 0.02), 'white_cab')
    gpal = [(226, 92, 80), (80, 150, 220), (250, 204, 70), (110, 190, 120), (240, 150, 180), (246, 244, 240), (60, 72, 110),
            (150, 120, 200), (90, 190, 200), (250, 160, 90)]
    for j, z in enumerate(shelves):
        nm = f'games{j}'
        GAMES.append(nm)
        pos = t0 + 0.03
        if j % 2 == 0:                                   # a row of slim game cases, spines out
            for i in range(41):
                c = gpal[int(rng.integers(len(gpal)))]
                mm = kp.print_mat(f'gc_{c[0]}_{c[1]}_{c[2]}', 'spine', [c, (250, 250, 248)], i % 3, tile=(0.2, 0.19), rough=0.35)
                th = 0.016
                add(nm, box(0.17, pos, z + 0.02, 0.31, pos + th, z + 0.02 + 0.178), mm)
                pos += th + 0.0015
        else:                                            # board-game boxes stacked flat, and a jar of sweets
            for i, (w_, h_) in enumerate(((0.30, 0.07), (0.27, 0.06), (0.30, 0.08))):
                kp.boxed(nm, (0.17, t0 + 0.20, z + 0.02 + sum(hh for _, hh in ((0.30, 0.07), (0.27, 0.06), (0.30, 0.08))[:i])),
                         (0.28, w_, h_), print_=('geo', 'dots', 'check')[i], palette=('kids', 'berry', 'fresh')[(i + j) % 3], seed=70 + 3 * j + i, yaw=90)
            pos = t0 + 0.38
            for i in range(18):
                c = gpal[int(rng.integers(len(gpal)))]
                mm = kp.print_mat(f'gc_{c[0]}_{c[1]}_{c[2]}', 'spine', [c, (250, 250, 248)], i % 3, tile=(0.2, 0.19), rough=0.35)
                add(nm, box(0.17, pos, z + 0.02, 0.31, pos + 0.016, z + 0.198), mm)
                pos += 0.0175
            if j == 1:
                kp.jar(nm, (0.20, t1 - 0.06, z + 0.02), 0.045, 0.16, 'candy')
    # fridge (door hinged at its north edge, opening into the room)
    f0, f1, g0, g1, fz = FRIDGE
    fr = 'fridge'
    for b in (box(f0, g0, 0.0, f1 - 0.006, g1, 0.04), box(f0, g0, fz - 0.04, f1 - 0.006, g1, fz), box(f0, g0, 0.04, f1 - 0.006, g0 + 0.03, fz - 0.04),
              box(f0, g1 - 0.03, 0.04, f1 - 0.006, g1, fz - 0.04), box(f0, g0 + 0.03, 0.04, f0 + 0.03, g1 - 0.03, fz - 0.04)):
        add(fr, b, 'fridge')
    add('fridge_in', box(f0 + 0.03, g0 + 0.03, 0.04, f0 + 0.032, g1 - 0.03, fz - 0.04), 'fridge_in')
    add('fridge_in', box(f0 + 0.04, g0 + 0.03, 0.04, f1 - 0.03, g1 - 0.03, 0.05), 'fridge_in')
    add('fridge_in', box(f0 + 0.04, g0 + 0.03, 0.30, f1 - 0.03, g1 - 0.03, 0.31), 'fridge_in')
    for row, zz in enumerate((0.05, 0.31)):
        for i in range(4):
            for j in range(4):
                kp.can(f'cans{row}', (f1 - 0.075 - 0.085 * j, g0 + 0.07 + 0.105 * i, zz), 0.032, 0.115,
                       print_=('waves', 'dots', 'stripes', 'geo')[(i + j + row) % 4], palette=('berry', 'fresh', 'snack', 'kids')[(i + 2 * j + row) % 4],
                       seed=80 + 8 * row + 2 * i + j)
    fd = 'fdr'
    add(fd, box(f1 - 0.005, g0 + 0.005, 0.01, f1 + 0.025, g1 - 0.005, fz - 0.01), 'fridge')
    add(fd, box(f1 + 0.025, g0 + 0.03, fz - 0.22, f1 + 0.035, g0 + 0.05, fz - 0.06), 'alu')
    # fairy lights along the west wall, under the soffit
    ys = np.arange(1.95, 5.10, 0.11)
    pts = []
    for y in ys:
        zt_ = (soff(min(y, LY)) if y < LY else LZB) - 0.09 - 0.035 * abs(math.sin((y - 1.95) / 0.66 * math.pi))
        pts.append((0.03, y, zt_))
    ks = [i for i, y in enumerate(ys) if y < YCUT]
    add('fl_wire_s', tube(pts[:ks[-1] + 2], 0.0025, 5, caps=False), 'wire')
    add('fl_wire_n', tube(pts[ks[-1] + 1:], 0.0025, 5, caps=False), 'wire')
    for y, (x_, _, z_) in zip(ys, pts):
        nm = 'fl_s' if y < YCUT else 'fl_n'
        add(f'{nm}_off', ellipsoid((x_ + 0.008, y, z_ - 0.012), (0.011, 0.011, 0.014), 6), 'fl_off')
        add(f'{nm}_on', ellipsoid((x_ + 0.008, y, z_ - 0.012), (0.012, 0.012, 0.015), 6), 'fl_on')


def build_extras(rng):
    sx, sy = 1.08, 3.28
    wood('stool', sx - 0.17, sy - 0.17, 0.30, sx + 0.17, sy + 0.17, 0.33, 'oak')
    for dx in (-0.13, 0.13):
        for dy in (-0.13, 0.13):
            add('stool', tube([(sx + dx, sy + dy, 0.0), (sx + dx * 0.9, sy + dy * 0.9, 0.30)], 0.014, 8), 'oak_z')
    add('bowl', lathe([(0, 0.33), (0.05, 0.33), (0.085, 0.37), (0.09, 0.40), (0.086, 0.40), (0.08, 0.372), (0.0, 0.345)], 24, (sx - 0.04, sy + 0.04)), 'ceramic')
    for i in range(7):
        a = i * 0.9
        add('bowl', ellipsoid((sx - 0.04 + 0.04 * math.cos(a), sy + 0.04 + 0.04 * math.sin(a), 0.385 + 0.008 * (i % 2)), (0.022, 0.022, 0.018), 6),
            ('toy_red', 'toy_yel', 'toy_grn')[i % 3])
    placed(kp.packet, 'snk', T(sx + 0.08, sy - 0.07, 0.33) @ R('z', 0.6) @ R('x', math.radians(-82)), (0.14, 0.04, 0.18), print_='confetti', palette='snack', seed=91)
    pillow('cush3', (1.05, 4.62, 0.10), (0.44, 0.13, 0.40), math.pi / 2 - 0.1, 'cush_c', yaw=0.5)


def build_seat(rng):
    wy0, wy1 = WIN[0], WIN[1]
    add('sill', box(W - 0.26, wy0, 0.20, W - 0.01, wy1, 0.215), 'white_in')
    kp.folded('seat_c', W - 0.13, (wy0 + wy1) / 2 - 0.18, 0.215, (0.22, 0.34, 0.05), [(110, 170, 120), (236, 110, 100), (80, 140, 214), (250, 200, 80)], 5, rng, axis='y')
    kp.boxed('seat_c', (W - 0.13, wy1 - 0.17, 0.215), (0.22, 0.26, 0.20), print_='check', palette='pastel', seed=95, yaw=90)
    kp.boxed('seat_c', (W - 0.13, wy0 + 0.13, 0.215), (0.22, 0.20, 0.16), print_='dots', palette='kids', seed=96, yaw=90)


def build_bench_things(rng):
    x0, y0, y1 = BENCH
    add('tote', rbox((x0 + 0.20, y0 + 0.22, 0.52 + 0.14), (0.13, 0.34, 0.28), 0.03, 4), 'sh_tan')
    add('tote', tube([(x0 + 0.20, y0 + 0.10, 0.80), (x0 + 0.20, y0 + 0.22, 0.92), (x0 + 0.20, y0 + 0.34, 0.80)], 0.008, 8), 'sh_tan')
    add('keys', lathe([(0, 0.52), (0.06, 0.52), (0.07, 0.54), (0.065, 0.545), (0.0, 0.53)], 20, (x0 + 0.24, y0 + 0.55)), 'ceramic')
    add('keys', tube([(x0 + 0.22, y0 + 0.54, 0.538), (x0 + 0.27, y0 + 0.57, 0.538)], 0.005, 6), 'alu')
    add('bpack', rbox((x0 + 0.20, y1 - 0.30, 0.52 + 0.16), (0.20, 0.30, 0.34), 0.06, 4), 'cush_a')
    add('bpack', rbox((x0 + 0.09, y1 - 0.30, 0.52 + 0.11), (0.04, 0.22, 0.16), 0.02, 3), 'cush_a')
    add('cap', ellipsoid((x0 + 0.22, y1 - 0.62, 0.54), (0.09, 0.10, 0.05), 12), 'sh_navy')
    add('cap', rbox((x0 + 0.10, y1 - 0.62, 0.525), (0.10, 0.12, 0.008), 0.004, 3), 'sh_navy')


def poster_mats():
    mat('art_a', col=srgb(210, 214, 220)); mat('art_c', col=srgb(214, 222, 214))
    mat('post_a', col=srgb(200, 170, 190)); mat('post_b', col=srgb(170, 200, 220)); mat('post_c', col=srgb(220, 200, 150))
    if ph is not None and KIT:
        import textures
        for m, kind, pal, seed, tile in (('art_a', 'waves', [(150, 178, 152), (246, 246, 242), (130, 170, 210), (230, 200, 190)], 3, (1.4, 1.0)),
                                         ('art_c', 'geo', 'pastel', 5, (0.7, 0.9)),
                                         ('post_a', 'geo', 'pastel', 11, (0.42, 0.54)),
                                         ('post_b', 'confetti', 'pastel', 12, (0.34, 0.54)),
                                         ('post_c', 'waves', 'fresh', 13, (0.62, 0.82))):
            ph.image(m, textures.make_print(kind, seed, pal), tile=tile, rough=0.6)


# ------------------------------------------------------------------------------------------- build
BOY = MUM = None
BOY_LOOK = dict(top=(70, 132, 214), bottom=(64, 72, 96), shoes=(246, 246, 244), hair=(76, 52, 36), hair_style='short',
                sleeves='long', print=None)
MUM_LOOK = dict(top=(206, 150, 170), bottom=(150, 172, 204), shoes=(240, 238, 234), hair=(58, 40, 30), hair_style='bun',
                sleeves='long')
BOY_START = (2.12, 1.78, -48.0)


def build():
    global BOY, MUM
    materials()
    poster_mats()
    rng = np.random.default_rng(11)
    build_shell()
    build_stair(rng)
    build_stair_storage(rng)
    build_hall(rng)
    build_blinds()
    build_den(rng)
    build_extras(rng)
    build_seat(rng)
    build_bench_things(rng)
    add('_t', (np.array([[[0, 0, -5.0], [0.001, 0, -5.0], [0, 0.001, -5.0]]]), np.array([[[0, 0, 1.0]] * 3])), 'wall')
    BOY = fg.Person('boy', 'boy', look=BOY_LOOK).build('stand', at=BOY_START)
    MUM = fg.Person('mum', 'woman', look=MUM_LOOK).build('stand', at=(2.7, 0.5, 0.0))
    Mh = BOY.bind['farm_r']
    hz = -BOY.p['fore'] - 0.03
    add('ctrl', xform(rbox((-0.045, 0.02, hz), (0.15, 0.05, 0.035), 0.016, 4), Mh), 'toy_wht')
    for dx, m in ((-0.085, 'toy_red'), (-0.005, 'toy_blue')):
        add('ctrl', xform(ellipsoid((dx, 0.046, hz), (0.008, 0.006, 0.008), 6), Mh), m)
    # mum's coat over her left forearm, built at the rest pose and carried by the forearm transform
    Mf = MUM.bind['farm_l']
    p = MUM.p
    c_loc = np.array([0.0, 0.03, -p['fore'] * 0.55])
    V = []
    for i, u in enumerate(np.linspace(-1, 1, 9)):
        row = []
        for j, v in enumerate(np.linspace(0, 1, 9)):
            # draped over the forearm: falls to both sides (local y) from the arm
            a = (u * 1.25)
            row.append(c_loc + np.array([0.08 * v * math.cos(j), 0.045 * math.sin(a) * (1 + 1.5 * v), -0.03 - 0.36 * v * math.cos(a * 0.6) + 0.01 * math.sin(u * 5)]))
        V.append(row)
    V = np.array(V)
    PN = grid_tris(V)
    add('mcoat_arm', xform(PN, Mf), 'mcoat')
    if ph is not None and KIT:
        kit_looks()
        ph.model('plant', 'potted_plant_01', at=(3.05, 4.82, 0.0), height=1.25, yaw=40)          # the one alpha-leaf plant
        ph.model('vase', 'ceramic_vase_01', at=(3.22, 3.30, WIN[2] - 0.002), height=0.22, yaw=10)
        ph.model('bc_bask', 'wicker_basket_01', at=(3.18, 2.05 - 0.17, 0.215), height=0.17, yaw=90)
        ph.model('duck', 'rubber_duck_toy', at=(0.16, 4.98, 1.84), height=0.12, yaw=110)
        ph.model('cub_bask', 'wicker_basket_02', at=(0.18, 5.07, 0.0), size=0.24, yaw=90)
        ph.credits(HERE)
    else:
        add('plant', lathe([(0, 0), (0.16, 0), (0.18, 0.32), (0, 0.32)], 20, (3.05, 4.82)), 'ceramic')
        add('plant', ellipsoid((3.05, 4.82, 0.80), (0.30, 0.30, 0.50), 14), 'leaf')
        add('vase', lathe([(0, 0), (0.06, 0), (0.07, 0.12), (0.03, 0.22), (0, 0.22)], 18, (3.22, 3.30)), 'ceramic')
        add('bc_bask', rbox((3.18, 1.88, 0.30), (0.30, 0.30, 0.17), 0.02, 3), 'sh_tan')
        add('duck', ellipsoid((0.16, 4.98, 1.90), (0.05, 0.06, 0.06), 10), 'toy_yel')
        add('cub_bask', rbox((0.18, 5.07, 0.12), (0.22, 0.22, 0.24), 0.02, 3), 'sh_tan')


def coat_mat():
    mat('mcoat', col=srgb(186, 196, 214), rough=0.8)
    if ph is not None and KIT:
        ph.texture('mcoat', 'cotton_jersey', tile=0.12, tint=srgb(186, 196, 214), detail=0.5, normal=0.6)


_mat0 = materials


def materials():                     # noqa: F811  (adds the coat material)
    _mat0()
    coat_mat()


# ------------------------------------------------------------------------------------------- camera
def P(x, y, z, yaw, pitch, vf=84.0):
    return dict(pos=(x, y, z), yaw=yaw, pitch=pitch, vf=vf)


def look(x, y, z, tx, ty, tz, vf=84.0):
    dx, dy, dz = tx - x, ty - y, tz - z
    return P(x, y, z, math.degrees(math.atan2(dx, dy)), math.degrees(math.atan2(dz, math.hypot(dx, dy))), vf)


# (t0, t1, (start, end)); a station that starts where the previous one ends is a hard cut, otherwise a fast swing
ST = [
    (0.00, 1.70, (look(2.95, 0.40, 1.42, 0.85, 2.80, 1.20, 84), look(2.75, 0.70, 1.52, 0.70, 2.70, 1.45, 82))),    # S1a hook: stringer, panels
    (1.90, 3.20, (look(2.20, 0.45, 0.95, 0.55, 2.10, 1.10, 80), look(2.05, 0.80, 1.25, 0.45, 2.50, 1.60, 80))),    # S1b low by the steps, rising
    (3.40, 4.90, (look(2.45, 1.20, 1.30, 0.60, 3.10, 1.95, 82), look(2.25, 1.80, 1.95, 0.50, 3.70, 2.55, 82))),    # S2a upper steps
    (5.10, 6.30, (look(2.70, 0.60, 2.10, 0.60, 3.20, 2.60, 84), look(2.40, 1.30, 2.55, 0.45, 4.10, 3.20, 84))),    # S2b landing, rail, canvas
    (6.50, 7.95, (look(2.35, 0.30, 1.05, 0.70, 1.45, 0.15, 80), look(1.75, 0.20, 0.90, 0.60, 1.40, 0.10, 78))),    # S3a riser drawers
    (8.15, 9.40, (look(2.75, 1.20, 1.60, 1.75, 2.30, 0.15, 76), look(2.65, 1.60, 1.55, 1.70, 2.30, 0.10, 74))),    # S3b the pull-out
    (9.60, 10.95, (look(1.50, 0.70, 1.45, 3.40, 1.55, 1.05, 80), look(1.70, 1.05, 1.20, 3.40, 1.60, 0.70, 78))),   # S4a bench, shoes
    (11.15, 12.40, (look(1.30, 1.80, 1.70, 3.40, 3.00, 2.10, 82), look(2.55, 2.70, 1.45, 3.25, 3.02, 0.30, 70))),  # S4b coats, pendant, blinds
    (12.60, 15.20, (look(1.75, 3.70, 1.50, 2.85, 0.90, 1.10, 82), look(1.55, 3.10, 1.40, 3.10, 1.30, 1.30, 82))),  # S5 mum and the boy come home
    (15.40, 16.95, (look(3.05, 0.65, 1.40, 1.40, 3.20, 0.95, 82), look(3.00, 1.10, 1.35, 1.40, 3.10, 0.90, 82))),  # S6a the boy goes to the panel
    (17.15, 19.20, (look(2.85, 2.20, 1.10, 1.30, 2.95, 0.85, 78), look(2.95, 1.85, 1.25, 1.25, 2.95, 0.70, 80))),  # S6b checks, pushes, ducks in
    (19.40, 21.60, (look(3.05, 2.50, 1.35, 0.60, 3.30, 0.95, 84), look(2.55, 2.75, 1.45, 0.40, 3.70, 0.90, 80))),  # W0 panel sinks, LEDs on
    (21.80, 23.10, (look(2.45, 3.30, 1.58, 0.15, 3.85, 0.60, 76), look(2.15, 3.60, 1.45, 0.15, 3.80, 0.65, 74))),  # W1a desk, monitor
    (23.30, 24.50, (look(1.80, 3.05, 1.10, 0.25, 3.85, 0.40, 74), look(1.85, 3.55, 1.20, 0.20, 3.80, 0.45, 74))),  # W1b the snack drawer
    (24.70, 26.05, (look(2.45, 3.60, 1.30, 0.15, 4.85, 1.10, 80), look(2.10, 3.95, 1.00, 0.20, 4.75, 0.45, 78))),  # W2a tall unit, fridge
    (26.25, 27.60, (look(2.20, 4.55, 1.95, 0.10, 4.80, 1.60, 78), look(1.95, 4.20, 1.70, 0.10, 4.75, 1.40, 80))),  # W2b games, fairy lights
    (27.80, 29.55, (look(3.10, 2.20, 1.85, 0.60, 3.80, 0.80, 84), look(2.75, 2.75, 1.60, 0.55, 3.85, 0.75, 82))),  # W3a wide: he walks round
    (29.75, 31.20, (look(2.30, 4.40, 1.50, 0.50, 3.60, 0.70, 80), look(2.40, 3.95, 1.35, 0.50, 3.70, 0.70, 80))),  # W3b in the beanbag
    (31.20, 32.55, (look(1.48, 0.45, 1.40, 1.20, 4.60, 0.95, 80), look(1.58, 0.95, 1.50, 1.10, 4.40, 0.90, 80))),  # F1a section: mum walks in
    (32.75, 34.05, (look(1.60, 0.95, 1.55, 1.50, 4.10, 0.95, 74), look(1.50, 1.30, 1.50, 1.45, 4.10, 0.90, 74))),  # F1b she looks round
    (34.25, 35.40, (look(1.25, 1.15, 1.65, 1.35, 4.00, 0.90, 76), look(1.40, 1.45, 1.55, 1.35, 4.00, 0.88, 76))),  # F1c shrug; he waves
    (35.60, 36.80, (look(1.40, 1.85, 1.35, 0.85, 3.90, 0.80, 72), look(1.35, 2.15, 1.30, 0.82, 3.90, 0.80, 70))),  # F1d she leaves
    (36.80, DUR, (look(3.15, 1.15, 2.10, 0.55, 3.70, 0.95, 86), look(2.40, 2.70, 1.50, 0.55, 3.95, 0.85, 72))),    # F2 final drifting wide
]
HOOK_T = 0.36
HOOK_P = look(2.88, 0.95, 1.30, 1.75, 2.25, 0.85, 72)     # frame 1: close on the boy's "shh", then whips back as the stringer lands
SINK = (19.55, 20.00)                  # the side panel sinks into the floor
CUT_ON = [(SINK[0], 31.20), (36.80, 1e9)]
SEC_ON = (31.20, 36.80)


def cutaway(t):
    if REST:
        return REST_CUT == 1
    return any(a <= t < b for a, b in CUT_ON)


def section(t):
    if REST:
        return REST_CUT == 2
    return SEC_ON[0] <= t < SEC_ON[1]


def _pose(a, b, s):
    c = lerp_cam(a, b, s, lift=0.0)
    c['vfov'] = a['vf'] + (b['vf'] - a['vf']) * s
    return c


def camera(t):
    if REST and REST_CAM:
        q = [float(v) for v in REST_CAM.split(';')[min(int(t), REST_CAM.count(';'))].split(',')]
        c = look(*q[:6], q[6] if len(q) > 6 else 84); c['vfov'] = c.pop('vf')
        return c
    if REST:
        st = ST[min(len(ST) - 1, int(t))][2]
        c = dict(st[1] if REST_END else st[0])
        c['vfov'] = c.pop('vf')
        return c
    if t < HOOK_T:
        A, Bc = HOOK_P, _pose(*ST[0][2], c01(t / (ST[0][1] - ST[0][0])))
        e = smooth(c01((t - 0.10) / (HOOK_T - 0.10)))
        c = lerp_cam(A, Bc, e, lift=0.0)
        c['vfov'] = A['vf'] + (Bc['vfov'] - A['vf']) * e
        return c
    for i, (t0, t1, (a, b)) in enumerate(ST):
        if t < t1 or i == len(ST) - 1:
            u = c01((t - t0) / (t1 - t0))
            s = math.sin(math.pi * u / 2) if i == len(ST) - 1 else u
            return _pose(a, b, s)
        n0 = ST[i + 1][0]
        if t < n0:
            u = smooth((t - t1) / (n0 - t1))
            A, Bc = _pose(a, b, 1.0), _pose(*ST[i + 1][2], 0.0)
            c = lerp_cam(A, Bc, u, lift=2.0)
            c['vfov'] = A['vfov'] + (Bc['vfov'] - A['vfov']) * u
            return c
    return _pose(*ST[-1][2], 1.0)


# ------------------------------------------------------------------------------------------- lights (fixed slots)
LSKY = (10.0, 10.6, 11.6)
LSUN = (240000.0, 205000.0, 150000.0)
LFILL = (1.9, 1.88, 1.84)
LBOX = (7.5, 7.3, 7.0)
LWARM = (8.0, 7.0, 5.6)
LBULB = (60.0, 52.0, 40.0)
SPANS = dict(led=1e9, fridge=(0, 0), pend=1e9, mon=1e9, rd=(0, 0))


def k(L, f):
    return tuple(v * f for v in L)


def ramp(t, on, off=1e9, r=0.08):
    return c01((t - on) / r) * (1 - c01((t - off) / r))


def facing(center, normal, w, h, L):
    """Rectangle light of size w x h centred at `center`, shining along `normal`."""
    n = np.array(normal, float); n /= np.linalg.norm(n)
    ref = np.array([0, 0, 1.0]) if abs(n[2]) < 0.9 else np.array([0, 1.0, 0])
    u = np.cross(ref, n); u /= np.linalg.norm(u); v = np.cross(n, u)
    eu, ev = u * w, v * h
    if np.dot(np.cross(eu, ev), n) < 0:
        eu, ev = ev, eu
    c = np.array(center, float) - eu / 2 - ev / 2
    return rect_light(tuple(c), tuple(eu), tuple(ev), L)


def led_level(t):
    if REST:
        return 1.0
    on = SPANS['led']
    if t < on:
        return 0.0
    for a, b in ((on + 0.08, on + 0.15), (on + 0.19, on + 0.25)):      # a quick flicker, then on
        if a <= t < b:
            return 0.15
    return 1.0


def lights(mats4, vis):
    t = mats4['_t'][0, 3] if '_t' in mats4 else (0.0 if not REST else -1.0)
    cut = cutaway(t) or section(t)
    led = led_level(t)
    den = 1.0 if REST else (0.05 if t < SINK[0] else (0.15 + 0.85 * led))
    if not REST and section(t):
        den *= 1.0 + 0.6 * ramp(t, 35.3, 1e9, 0.3)
    Ls = []
    wy0, wy1, wz0, wz1 = WIN
    Ls.append(rect_light((W + 0.24, wy1, wz0), (0, wy0 - wy1, 0), (0, 0, wz1 - wz0), LSKY, always=1))           # 0 sky (faces -x)
    sc = np.array([W + 0.15, (wy0 + wy1) / 2, (wz0 + wz1) / 2 + 0.2]) - SUN_DIR * 3.0
    Ls.append(spot_rect(tuple(sc), tuple(SUN_DIR), 0.07, LSUN, 0.0))                                           # 1 sun
    Ls.append(facing((1.7, 0.02, 1.6), (0, 1, 0), 2.8, 2.4, LFILL))                                            # 2 fill from the south wall
    Ls.append(facing((0.02, 2.6, 3.9), (1, 0, -0.25), 3.4, 1.6, k(LFILL, 0.9)))                                # 3 fill from the upper west wall
    Ls.append(facing((1.7, 2.6, H - 0.02), (0, 0, -1), 3.0, 4.6, k(LFILL, 0.55)))                              # 4 ceiling fill
    Ls.append(facing((2.35, D - 0.02, 1.3), (0, -1, 0), 1.9, 2.0, k(LFILL, 0.8)))                              # 5 north fill
    Ls.append(facing((0.02, 3.6, 0.55), (1, 0, 0.15), 2.8, 0.6, k(LWARM, 0.55 * den)))                         # 6 den: low fill on its west wall
    Ls.append(facing((0.65, (LY + D) / 2, LZB - 0.03), (0, 0, -1), 1.0, 0.65, k(LWARM, 0.9 * den)))            # 7 den: under the landing
    ys, ye = 1.9, LY
    ctr = (0.65, (ys + ye) / 2, (soff(ys) + soff(ye)) / 2 - 0.03)
    ctr = (0.06, (ys + ye) / 2, (soff(ys) + soff(ye)) / 2 - 0.12)
    Ls.append(facing(ctr, (1, 0, -0.9), 0.10, math.hypot(ye - ys, soff(ye) - soff(ys)), k(LWARM, 6.0 * led)))   # 8 LED cove light
    Ls.append(facing((2.2, 3.5, 2.5), (-1, 0, -0.55), 2.8, 1.0, k(LFILL, 2.2 * (1.0 if cut else 0.0) * (1.0 if REST else 0.35 + 0.65 * led))))          # 9 hall-side light into the den (cut-away)
    a0, a1 = SPANS['fridge']
    Ls.append(sphere_light((0.30, 4.70, 0.48), 0.02, k(LBULB, 0.25 * ramp(t, a0, a1, 0.1))))                   # 10 fridge light
    Ls.append(sphere_light((2.35, 2.40, 2.78), 0.06, k(LBULB, ramp(t, SPANS['pend'], 1e9, 0.1))))               # 11 pendant bulb
    Ls.append(facing((0.16, 3.78, 0.76), (1, 0, 0.1), 0.56, 0.32, k((2.4, 3.2, 4.2), ramp(t, SPANS['mon'], 1e9, 0.05))))  # 12 monitor glow
    Ls.append(facing((2.5, D + 0.9, 2.58), (0, 0, -1), 2.6, 1.0, k(LFILL, 1.4)))                               # 13 corridor
    a0, a1 = SPANS['rd']
    Ls.append(facing((0.8, 0.10, 0.9), (0, 1, -0.9), 1.6, 0.6, k(LBOX, 0.35 * ramp(t, a0, a1, 0.2))))          # 14 over the riser drawers
    Ls.append(facing((1.6, 2.2, 1.2), (1, 0, 0), 2.6, 1.6, k(LFILL, 0.7)))                                     # 15 fill toward the east wall
    return Ls


BLENDER = dict(
    exposure=-1.15,
    persistent=False,
    look='AgX - Medium High Contrast',
    separate=['backdrop', 'backdrop_s'],
    fill_lights=[2, 3, 4, 5, 6, 7, 8, 9, 13, 14, 15],
    wood_scale=(55.0, 1.6),
    bake_rect={'backdrop': (-3.0, 8.0, -2.0, 7.0), 'backdrop_s': (-2.0, 6.0, -2.0, 5.0)},
    bake_px={'backdrop': 0.006, 'backdrop_s': 0.006, 'floor': 0.0015},
    shutter=0.5,
    geo_bevel=0.004,
    geo_bevel_skip=('boy_', 'mum_', 'room', 'ground', 'backdrop', 'bl_', 'ceil', 'corr', 'outside', 'mcoat', 'coat', 'led_', 'fl_', 'mon_scr'),
    transparent_bounces=2,
)
if os.environ.get('SD_NOBEVEL') == '1':
    BLENDER.pop('geo_bevel', None)


# ------------------------------------------------------------------------------------------- timeline
I4 = np.eye(4)
SEC_HIDE = (['st%d' % k for k in range(10)] + ['rd0', 'rd1', 'po', 'po_u', 'pc0', 'pc1', 'pc2', 'sdoor', 'str0', 'rail0',
            'led_off_s', 'led_on_s', 'fl_s_off', 'fl_s_on', 'fl_wire_s', 'cushA', 'cushB', 'cushC']
            + ['rd0_s%d' % i for i in range(4)] + ['rd1_s%d' % i for i in range(5)] + ['po_b%d' % i for i in range(5)])
CLOSURE = ('pc0', 'pc1', 'pc2', 'sdoor', 'pc3', 'pc4', 'str0', 'str1')

# beat sheet (seconds)
STR_T = (0.06, 0.30)
PC_T = [0.44, 0.54, 0.64, 0.74, 0.84]
STEP_T = [1.00 + 0.15 * k for k in range(8)] + [3.50 + 0.13 * (k - 8) for k in range(8, NT)]
LAND_T, BAL_T, RAIL_T, ART_T, PEND_T = 4.82, 5.06, (5.22, 5.62), 4.30, 10.90
RD0_T, RD1_T = (6.62, 8.12), (7.10, 8.00)
PO_T = (8.28, 9.06)
BENCH_T = 9.78
COATS_T = 10.55
BL_T = (11.25, 11.45, 11.95, 12.05, 12.32)        # headrail in, lowering starts, bottom rail lands, tilt starts, tilt ends
RUNNER_T = (8.70, 9.05)
FDOOR_T = (12.70, 15.00)
MUM_IN = (12.80, 14.10)
HANG_T = (14.10, 14.70)
COAT_SWAP = 14.45
MUM_OUT = (14.75, 16.55)
BOY_IN = (13.15, 14.45)
BOY_TO_PANEL = (15.55, 16.90)
CHECK_T = (16.95, 17.60)
PUSH_T = (17.62, 17.90)
SDOOR_T = (17.72, 18.95)                          # door opens, shuts behind him
DUCK_T = (18.15, 18.92)
TURN_T = (18.95, 19.35)
LED_T = 20.15
DEN_T = 20.35                                     # rug, beanbag, cushions, lantern
DESK_T = 21.95
MON_T = 22.95
DDR_T = (23.30, 24.15)
TALL_T = 24.85
FRIDGE_T = (25.15, 25.45, 26.55)                  # slides in, opens, shuts
GAMES_T = 25.00
FAIRY_T = 27.10
BEAN_T = 28.00
WALKB_T = (28.20, 29.05)
SIT_T = (29.10, 29.55)
MUM2_IN = (31.35, 32.80)
LOOK_T = (32.85, 34.10)
SHRUG_T = (34.15, 34.80)
MUM2_OUT = (34.90, 36.60)
WAVE_T = (35.35, 36.55)
GRIN_T = (34.85, 36.80)


def blind_state(i, t):
    zf = SL_TOP - i * SL_P
    if REST:
        return 0.0, math.radians(30)
    h0, l0, l1, k0, k1 = BL_T
    stack = WIN[3] - 0.065 - i * 0.0042
    zbf = SL_BOT
    zb0 = WIN[3] - 0.065 - NSL * 0.0042 - 0.02
    if t < l0:
        return stack - zf, 0.0
    u = c01((t - l0) / (l1 - l0))
    zb = zb0 + (zbf - zb0) * (u ** 1.15)
    z = min(stack, max(zf, zb + (zf - zbf)))
    if t >= l1:
        z = zf
    deployed = z < stack - 1e-4
    tilt = 0.0
    if deployed:
        tilt = math.radians(80)
        if t >= k0:
            v = smooth(c01((t - k0) / (k1 - k0)))
            tilt = math.radians(80 + (30 - 80) * v)
    if l1 <= t < l1 + 0.3:
        tau = t - l1
        z += 0.004 * math.exp(-tau / 0.06) * math.sin(2 * math.pi * tau / 0.12)
    return z - zf, tilt


def sink_z(t):
    """Closure z offset: 0 in the hall, sinking into the floor for the cut-away."""
    if REST:
        return -3.5 if REST_CUT == 1 else 0.0
    if section(t):
        return 0.0
    if t < SINK[0]:
        return 0.0
    if t < SINK[1]:
        u = (t - SINK[0]) / (SINK[1] - SINK[0])
        return -3.2 * u * u * (1.6 - 0.6 * u)
    return -3.5 if cutaway(t) else 0.0


def timeline():
    tl = Timeline(rk, FPS)
    tl.custom('_t', lambda t: (T(t, 0, 0), False))
    cen, ev = tl.cen, tl.ev
    drop, fly, slide, from_camera = tl.drop, tl.fly, tl.slide, tl.from_camera
    xb = W + 0.045

    def hidden(nm, t):
        return section(t) and nm in SEC_HIDE

    def wrap(nm, f, sink=False):
        def g(t):
            M, v = f(t)
            if sink:
                M = T(0, 0, sink_z(t)) @ M
            return M, v and not hidden(nm, t) and not (sink and sink_z(t) < -3.3)
        tl.custom(nm, g)
        return g

    def appear(name, t_on, t_off=None):
        return wrap(name, lambda t: (I4, t >= t_on and (t_off is None or t < t_off)))

    def ride(name, base, rider):
        return wrap(name, lambda t: (rider(t) @ base(t)[0], base(t)[1]))

    def drawer_fn(t_open, t_close, off, out=0.30, shut=0.22):
        off = np.array(off, float)

        def f(t):
            if t < t_open:
                return I4
            if t < t_close:
                return T(*(off * eob(c01((t - t_open) / out), 1.2)))
            k_ = 1 - smooth(c01((t - t_close) / shut))
            tau = t - t_close - shut
            wob = 0.004 * math.exp(-tau / 0.05) * math.sin(2 * math.pi * tau / 0.12) if tau > 0 else 0.0
            return T(*(off * k_ + off / (np.linalg.norm(off) + 1e-9) * wob))
        return f

    # blinds
    def bl_fn(i):
        zf = SL_TOP - i * SL_P

        def f(t):
            dz, a = blind_state(i, t)
            return T(0, 0, dz) @ about((xb, 0, zf), R('y', a)), REST or t >= BL_T[0]
        return f
    for i in range(NSL):
        tl.custom(f'bl_s{i}', bl_fn(i))

    if REST:
        for nm in CLOSURE:
            tl.custom(nm, lambda t, nm=nm: (T(0, 0, sink_z(t)), sink_z(t) > -3.3 and not hidden(nm, t)))
        for nm in SEC_HIDE:
            if nm not in CLOSURE and nm in rk.INST:
                tl.custom(nm, lambda t, nm=nm: (I4, not hidden(nm, t)))
        for nm in ('mcoat_arm',):
            tl.custom(nm, lambda t: (I4, False))
        BOY.animate(tl, visible=False)
        MUM.animate(tl, visible=False)
        return tl

    cam_pos = lambda t: np.array(camera(t)['pos'])

    # ================= S1 (0-3.2): the stringer slams in, the closure panels, then the steps rise
    s0 = slide('str0', STR_T[0], STR_T[1], (0, 0.95, 0.76), 0.6, 1.0, 'deep')
    s1 = slide('str1', STR_T[0], STR_T[1], (0, 0.95, 0.76), 0.6, 0.0, 'none')
    wrap('str0', s0, sink=True); wrap('str1', s1, sink=True)
    pcs = {}
    for kk, nm in enumerate(('pc0', 'pc1', 'pc2', 'pc3', 'pc4')):
        pcs[nm] = slide(nm, PC_T[kk] - 0.16, PC_T[kk], (0.75, 0, 0), 0.8, 0.6, ('thud', 'clack', 'thud', 'clack', 'thud')[kk])
        wrap(nm, pcs[nm], sink=True)
    po_b = slide('po', PC_T[1] - 0.16, PC_T[1], (0.75, 0, 0), 0.8, 0.0, 'none')
    sd_b = slide('sdoor', PC_T[2] - 0.16, PC_T[2], (0.75, 0, 0), 0.8, 0.0, 'none')
    for kk in range(NT):
        t1 = STEP_T[kk]
        f_ = drop(f'st{kk}', t1 - 0.15, t1, 0.30, 0.04, 0.45, 'tick')
        wrap(f'st{kk}', f_)
        ev(t1 + 0.005, f'st{kk}_note', 0.45, 'pluck_step'); tl.events[-1]['note'] = kk
    # riser drawers ride their steps
    rd0f = drawer_fn(*RD0_T, (0, -0.42, 0), out=0.30)
    rd1f = drawer_fn(*RD1_T, (0, -0.24, 0), out=0.26)
    b0, b1 = tl.anims['st0'], tl.anims['st1']
    ride('rd0', b0, rd0f); ride('rd1', b1, rd1f)

    # ================= S2 (3.4-6.3): the upper steps, the landing, the handrail, the canvas
    f_ = drop('landing', LAND_T - 0.18, LAND_T, 0.45, 0.03, 0.9, 'deep'); wrap('landing', f_)
    ev(LAND_T + 0.02, 'land_note', 0.5, 'pluck_step'); tl.events[-1]['note'] = 15
    for nm in ('rail0', 'rail1'):
        f_ = slide(nm, RAIL_T[0], RAIL_T[1], (0, -2.4, -1.92), 0.4, 0.6 if nm == 'rail0' else 0.0, 'zip' if nm == 'rail0' else 'none')
        wrap(nm, f_)
    tl.events[-2]['len'] = RAIL_T[1] - RAIL_T[0]
    from_camera('art', ART_T - 0.22, ART_T, cam_pos(ART_T), 0.35, 0.6, 'clack')

    # ================= S3 (6.5-9.4): riser drawers fill with shoes, the low pull-out fills with boots
    SPANS['rd'] = (RD0_T[0] - 0.2, PO_T[1] + 0.4)
    ev(RD0_T[0] + 0.10, 'rd0_open', 0.55, 'swish'); ev(RD0_T[1] + 0.22, 'rd0_shut', 0.8, 'thud')
    ev(RD1_T[0] + 0.10, 'rd1_open', 0.55, 'swish'); ev(RD1_T[1] + 0.22, 'rd1_shut', 0.8, 'thud')
    for i in range(4):
        t1 = RD0_T[0] + 0.30 + 0.09 * i
        f_ = drop(f'rd0_s{i}', t1 - 0.14, t1, 0.30, 0.10, 0.35, ('tick', 'pip')[i % 2])
        ride(f'rd0_s{i}', f_, lambda t: rd0f(t) @ b0(t)[0])
    for i in range(5):
        t1 = RD1_T[0] + 0.28 + 0.08 * i
        f_ = drop(f'rd1_s{i}', t1 - 0.14, t1, 0.30, 0.12, 0.30, ('pip', 'tick')[i % 2])
        ride(f'rd1_s{i}', f_, lambda t: rd1f(t) @ b1(t)[0])
    pof = drawer_fn(*PO_T, (0.92, 0, 0), out=0.34)
    ride('po', po_b, pof)
    ev(PO_T[0] + 0.12, 'po_open', 0.6, 'zip'); tl.events[-1]['len'] = 0.34
    ev(PO_T[1] + 0.22, 'po_shut', 0.85, 'thud')
    for i in range(5):
        t1 = PO_T[0] + 0.38 + 0.07 * i
        f_ = drop(f'po_b{i}', t1 - 0.15, t1, 0.35, 0.06, 0.45, 'thud' if i == 0 else 'tick')
        ride(f'po_b{i}', f_, lambda t: pof(t) @ po_b(t)[0])
    f_ = drop('po_u', PO_T[0] + 0.72, PO_T[0] + 0.86, 0.35, 0.05, 0.35, 'tink')
    ride('po_u', f_, lambda t: pof(t) @ po_b(t)[0])

    # ================= S4 (9.6-12.4): bench, shoes in the cubbies, coats, pendant, blinds
    f_ = slide('bench', BENCH_T - 0.22, BENCH_T, (0, -0.95, 0), 0.8, 0.85, 'thud')
    for kk in range(6):
        t1 = BENCH_T + 0.16 + 0.07 * kk
        drop(f'bc_s{kk}', t1 - 0.13, t1, 0.25, 0.08, 0.3, 'tick'); ev(t1 + 0.005, f'bc_note{kk}', 0.35, 'pluck_step'); tl.events[-1]['note'] = kk + 2
    drop('bc_bask', BENCH_T + 0.75, BENCH_T + 0.88, 0.25, 0.06, 0.35, 'pip')
    drop('bench_c', BENCH_T + 0.92, BENCH_T + 1.08, 0.40, 0.06, 0.45, 'swish')
    from_camera('pegs', COATS_T - 0.18, COATS_T, cam_pos(COATS_T), 0.3, 0.5, 'clack')
    for i in range(3):
        t1 = COATS_T + 0.20 + 0.10 * i
        slide(f'coat{i}', t1 - 0.18, t1, (0, 0, 0.30), 1.0, 0.4, 'zip' if i == 0 else 'tick')
    f_ = slide('pendant', PEND_T - 0.30, PEND_T, (0, 0, 1.6), 0.9, 0.55, 'tink')
    tl.custom('pendant_on', lambda t: (f_(t)[0], t >= PEND_T + 0.15))
    SPANS['pend'] = PEND_T + 0.15
    ev(PEND_T + 0.15, 'pend_on', 0.4, 'chime')
    h0, l0, l1, k0, k1 = BL_T
    from_camera('bl_head', h0 - 0.18, h0, cam_pos(h0), 0.25, 0.55, 'clunk')

    def bot(t):
        zb0 = WIN[3] - 0.065 - NSL * 0.0042 - 0.02
        if t < l0:
            return T(0, 0, zb0 - SL_BOT), t >= h0
        u = c01((t - l0) / (l1 - l0))
        z = zb0 + (SL_BOT - zb0) * (u ** 1.15)
        tau = t - l1
        if tau > 0:
            z = SL_BOT + 0.006 * math.exp(-tau / 0.06) * abs(math.sin(math.pi * tau / 0.10))
        return T(0, 0, z - SL_BOT), True
    tl.custom('bl_bot', bot)
    ev(l0 + 0.02, 'bl_ratchet', 0.55, 'ratchet')
    ev(l0 + 0.10, 'bl_run', 0.45, 'creak'); tl.events[-1]['dur'] = l1 - l0 - 0.1
    ev(l1, 'bl_land', 0.6, 'click')
    ev(k1, 'bl_sun', 0.5, 'chime2')
    so, sc_ = 11.50, 12.28

    def lid(t):
        a = 0.0
        if t >= so:
            a = math.radians(78) * eob(c01((t - so) / 0.30), 0.9)
        if t >= sc_:
            u = c01((t - sc_) / 0.20)
            a = math.radians(78) * (1 - u * u)
        return about((W, 0.0, WIN[2] - 0.002), R('y', a)), True
    tl.custom('sill_lid', lid)
    ev(so + 0.05, 'lid_open', 0.5, 'swish'); ev(sc_ + 0.20, 'lid_shut', 0.7, 'clack')
    drop('seat_c', so + 0.32, so + 0.46, 0.30, 0.05, 0.4, 'boing')

    # ================= S5 (12.6-15.2): the runner, the front door, mum and the boy come home
    def runner(t):
        if t < RUNNER_T[0]:
            return I4, False
        u = eoc(c01((t - RUNNER_T[0]) / (RUNNER_T[1] - RUNNER_T[0])))
        s = 0.02 + 0.98 * u
        return about((2.25, 0.50, 0.0), S(1.0, s, 1.0)), True
    tl.custom('runner', runner)
    ev(RUNNER_T[1], 'runner', 0.5, 'swish')
    o, c = FDOOR_T

    def fdoor(t):
        a = 0.0
        if t >= o:
            a = math.radians(92) * smooth(c01((t - o) / 0.40))
        if t >= c:
            u = c01((t - c) / 0.30)
            a = math.radians(92) * (1 - u * u)
        return about((FD[1] - 0.004, -0.03, 0.0), R('z', -a)), True
    tl.custom('fdoor', fdoor)
    ev(o + 0.05, 'fdoor_open', 0.4, 'click'); ev(c + 0.30, 'fdoor_shut', 0.85, 'thud')
    appear('mcoat_hook', COAT_SWAP)
    for kk, (nm, kind) in enumerate((('tote', 'thud'), ('keys', 'tink'), ('bpack', 'thud'), ('cap', 'tick'))):
        t1 = (13.70, 14.05, 14.55, 14.85)[kk]
        drop(nm, t1 - 0.16, t1, 0.35, 0.06, 0.5, kind)
    ev(COAT_SWAP, 'coat_hang', 0.4, 'zip')

    # ================= S6 (15.4-19.2): the hidden door
    d0 = DOOR[0]

    def sdoor(t):
        M0, v = sd_b(t)
        a = 0.0
        o_, c_ = SDOOR_T
        if t >= o_:
            a = math.radians(84) * eob(c01((t - o_) / 0.45), 0.6)
        if t >= c_:
            u = c01((t - c_) / 0.22)
            a = math.radians(84) * (1 - u * u)
            if u >= 1:
                tau = t - c_ - 0.22
                a = -math.radians(1.5) * math.exp(-tau / 0.05) * abs(math.sin(math.pi * tau / 0.09))
        return M0 @ about((CX0, d0, 0.0), R('z', a)), v
    wrap('sdoor', sdoor, sink=True)
    ev(SDOOR_T[0] + 0.02, 'sdoor_click', 0.5, 'click')
    ev(SDOOR_T[0] + 0.10, 'sdoor_creak', 0.45, 'creak'); tl.events[-1]['dur'] = 0.5
    ev(SDOOR_T[1] + 0.22, 'sdoor_shut', 0.6, 'click')

    # ================= W0 (19.4-21.6): the panel sinks, LEDs flick on, the den starts
    ev(SINK[0] + 0.05, 'sink', 0.6, 'rumble'); tl.events[-1]['len'] = SINK[1] - SINK[0]
    ev(SINK[1], 'sink_land', 0.9, 'clunk')
    SPANS['led'] = LED_T
    for half in ('s', 'n'):
        appear(f'led_off_{half}', 0.9)
    for half in ('s', 'n'):
        wrap(f'led_on_{half}', lambda t: (I4, led_level(t) > 0.5))
    ev(LED_T, 'led_click', 0.6, 'click'); ev(LED_T + 0.25, 'led_on', 0.6, 'chime')
    drop('rug_den', DEN_T - 0.16, DEN_T, 0.30, 0.02, 0.5, 'swish', tilt=0.3)
    drop('bean', BEAN_T - 0.20, BEAN_T, 0.55, 0.12, 0.8, 'bwomp')
    for kk, nm in enumerate(('cushA', 'cushB')):
        t1 = DEN_T + 0.50 + 0.14 * kk
        f_ = drop(nm, t1 - 0.15, t1, 0.40, 0.10, 0.45, 'boing' if kk else 'tick'); wrap(nm, f_)
    f_ = drop('cushC', DEN_T + 0.85, DEN_T + 1.00, 0.30, 0.10, 0.35, 'boing'); wrap('cushC', f_)

    # ================= W1 (21.8-24.5): desk, monitor, posters, headphones, snack drawer
    dk = slide('desk', DESK_T - 0.24, DESK_T, (1.0, 0, 0), 0.8, 0.8, 'thud')
    ddf = drawer_fn(*DDR_T, (0.36, 0, 0), out=0.26)
    ride('ddr', dk, ddf)
    for i in range(6):
        t1 = DDR_T[0] + 0.30 + 0.08 * i
        f_ = drop(f'ddr_p{i}', t1 - 0.13, t1, 0.25, 0.08, 0.3, ('tick', 'pip')[i % 2])
        ride(f'ddr_p{i}', f_, lambda t: ddf(t) @ dk(t)[0])
    ev(DDR_T[0] + 0.08, 'ddr_open', 0.5, 'swish'); ev(DDR_T[1] + 0.22, 'ddr_shut', 0.75, 'thud')
    drop('mon', DESK_T + 0.30, DESK_T + 0.46, 0.35, 0.04, 0.6, 'clack')
    SPANS['mon'] = MON_T

    def scr(t):
        on = t >= MON_T and not (MON_T + 0.06 <= t < MON_T + 0.12)
        return I4, on
    tl.custom('mon_scr', scr)
    ev(MON_T, 'mon_on', 0.5, 'bip'); ev(MON_T + 0.14, 'mon_on2', 0.4, 'chime2')
    for kk, nm in enumerate(('post_a', 'post_b')):
        t1 = DESK_T + 0.62 + 0.15 * kk
        from_camera(nm, t1 - 0.18, t1, cam_pos(t1), 0.30, 0.45, 'tick')
    from_camera('phones', DESK_T + 1.25, DESK_T + 1.42, cam_pos(DESK_T + 1.3), 0.30, 0.4, 'boing')

    # ================= W2 (24.7-27.6): tall unit, fridge of drinks, shelves of games, fairy lights
    tu = slide('tall', TALL_T - 0.22, TALL_T, (0.9, 0, 0), 0.8, 0.85, 'thud')
    fs, fo, fc = FRIDGE_T
    fr = slide('fridge', fs - 0.22, fs, (0.95, 0, 0), 0.8, 0.8, 'thud')
    for nm in ('fridge_in', 'cans0', 'cans1'):
        ride(nm, fr, lambda t: I4)
    f0, f1, g0, g1, fz = FRIDGE

    def fdr(t):
        M0, v = fr(t)
        a = 0.0
        if t >= fo:
            a = math.radians(100) * eob(c01((t - fo) / 0.30), 0.8)
        if t >= fc:
            u = c01((t - fc) / 0.22)
            a = math.radians(100) * (1 - u * u)
        return M0 @ about((f1 + 0.01, g1 - 0.005, 0.0), R('z', a)), v
    tl.custom('fdr', fdr)
    SPANS['fridge'] = (fo, fc + 0.2)
    ev(fo + 0.06, 'fr_open', 0.5, 'click'); ev(fc + 0.22, 'fr_shut', 0.75, 'thud')
    for row in range(2):
        t1 = fo + 0.34 + 0.16 * row
        ev(t1, f'cans{row}_clink', 0.5, 'clink')
    for j, nm in enumerate(GAMES):
        t1 = GAMES_T + 0.18 * j
        f_ = fly(nm, t1 - 0.18, t1, (0.55, 0, 0.03), 0.03, 0.0, 'none')
        ride(nm, f_, lambda t: tu(t)[0])
        ev(t1, f'{nm}_note', 0.5, 'pluck_step'); tl.events[-1]['note'] = j + 3
        ev(t1 + 0.02, f'{nm}_rf', 0.35, 'riffle')
    for kk, (nm, kind) in enumerate((('cub_bask', 'tick'), ('duck', 'boing'), ('post_c', 'tick'))):
        t1 = GAMES_T + 1.00 + 0.14 * kk
        if nm == 'post_c':
            from_camera(nm, t1 - 0.18, t1, cam_pos(t1), 0.3, 0.4, kind)
        else:
            drop(nm, t1 - 0.15, t1, 0.35, 0.18 if kind == 'boing' else 0.05, 0.4, kind)
    for half in ('s', 'n'):
        wrap(f'fl_{half}_on', lambda t, half=half: (I4, t >= FAIRY_T + (0.0 if half == 'n' else 0.12)))
        wrap(f'fl_{half}_off', lambda t: (I4, t >= FAIRY_T - 0.45))
        wrap(f'fl_wire_{half}', lambda t: (I4, t >= FAIRY_T - 0.45))
    ev(FAIRY_T - 0.45, 'fl_hang', 0.35, 'swish')
    ev(FAIRY_T, 'fl_on', 0.55, 'chime2')

    # ================= W3 / F1 / F2: people, the beanbag squash
    def bean(t):
        if t < BEAN_T - 0.20:
            return I4, False
        base = tl.anims.get('_bean_drop')
        M = base(t)[0] if base else I4
        if t >= SIT_T[1]:
            tau = t - SIT_T[1]
            s = 1 - 0.10 * (1 - math.exp(-tau / 0.08)) + 0.03 * math.exp(-tau / 0.10) * math.sin(2 * math.pi * tau / 0.25)
            s = max(0.86, min(1.02, s if tau < 0.6 else 0.90))
            M = about((BEAN[0], BEAN[1], 0.0), S(1.0 + (1 - s) * 0.35, 1.0 + (1 - s) * 0.35, s)) @ M
        return M, True
    tl.anims['_bean_drop'] = tl.anims['bean']
    tl.custom('bean', bean)
    ev(SIT_T[1], 'sit_bwomp', 0.6, 'bwomp')
    drop('plant', BENCH_T + 1.20, BENCH_T + 1.38, 0.40, 0.04, 0.5, 'thud')
    drop('vase', BL_T[4] - 0.05, BL_T[4] + 0.10, 0.30, 0.06, 0.4, 'clink')
    from_camera('mirror', 15.75, 15.95, cam_pos(15.85), 0.30, 0.5, 'clack')
    for kk, (nm, kind) in enumerate((('stool', 'thud'), ('bowl', 'clink'), ('snk', 'tick'), ('cush3', 'boing'))):
        t1 = 28.35 + 0.30 * kk if kk < 3 else 29.95
        f_ = drop(nm, t1 - 0.16, t1, 0.40, 0.12 if kind == 'boing' else 0.05, 0.5, kind)
    ev(SIT_T[1] + 0.25, 'ctrl_pop', 0.4, 'pip')

    people(tl)
    ev(36.85, 'final', 0.45, 'chime2')
    return tl


# ------------------------------------------------------------------------------------------- people
def _walk(keys, fig):
    return fg.walk(keys, fig, settle=RELAX)


def duck_pose(q, amt):
    """Ducking through the low door: back bent, knees and hips bent, head up."""
    q = dict(q)
    q['spine'] = q.get('spine', 0) + 46 * amt
    q['neck'] = q.get('neck', 0) - 36 * amt
    for s in 'lr':
        q[f'hip_{s}'] = q.get(f'hip_{s}', 0) + 34 * amt
        q[f'knee_{s}'] = q.get(f'knee_{s}', 0) + 42 * amt
        q[f'ankle_{s}'] = q.get(f'ankle_{s}', 0) + 8 * amt
        q[f'sh_{s}'] = q.get(f'sh_{s}', 0) + 30 * amt
        q[f'elbow_{s}'] = q.get(f'elbow_{s}', 0) + 20 * amt
    return q


SHH = dict(fg.POSES['stand'], sh_r=42, sh_r_out=-38, sh_r_rot=-60, elbow_r=124, sh_l=55, sh_l_out=38, elbow_l=10, neck=6, hip_l=4, knee_l=9)
RELAX = dict(fg.POSES['stand'], elbow_l=20, elbow_r=16, sh_l=6, sh_r=4, sh_l_out=7, sh_r_out=6, hip_l=5, knee_l=10, spine_side=2)
PLAY = dict(fg.POSES['stand'], sh_l=48, sh_r=48, sh_l_out=12, sh_r_out=12, elbow_l=78, elbow_r=78, neck=8)
SHRUG = dict(fg.POSES['stand'], sh_l=26, sh_r=26, sh_l_out=46, sh_r_out=46, elbow_l=104, elbow_r=104, sh_l_rot=-30, sh_r_rot=-30,
             neck=-4, spine_side=4)
PUSH = dict(fg.POSES['stand'], sh_l=80, sh_r=80, sh_l_out=10, sh_r_out=10, elbow_l=22, elbow_r=22, spine=12, hip_l=6, knee_l=8)


def boy_track():
    """(pose_fn, M_fn, vis_fn) for the boy."""
    B = BOY
    # S1: in the empty hall, watching, then walks off to the right
    w1p, w1a = _walk([(2.05, (BOY_START[0], BOY_START[1], BOY_START[2] + 360.0)), (3.15, (3.00, 2.62, 405.0))], B)
    # S5/S6: in behind mum, waits, then to the panel
    w2p, w2a = _walk([(BOY_IN[0], (2.45, -0.45, 0.0)), (BOY_IN[1], (2.30, 1.50, 20.0))], B)
    w3p, w3a = _walk([(BOY_TO_PANEL[0], (2.30, 1.50, 20.0)), (BOY_TO_PANEL[1], (1.80, 2.93, -90.0))], B)
    dkp, dka = _walk([(DUCK_T[0], (1.78, 2.93, -90.0)), (DUCK_T[1], (0.86, 2.93, -90.0))], B)
    wbp, wba = _walk([(WALKB_T[0], (0.86, 2.93, 90.0)), (WALKB_T[0] + 0.45, (0.62, 3.42, -20.0)), (WALKB_T[1], (0.50, 3.86, -90.0))], B)
    seat = 0.27
    sit_q = dict(B.sit_pose(seat), sh_l=48, sh_r=48, sh_l_out=12, sh_r_out=12, elbow_l=78, elbow_r=78, neck=10, spine=12)
    M_sit = B.root(sit_q, (0.78, 3.86, -90.0), seat=seat)

    def pose(t):
        if t < 2.05:
            q = dict(RELAX)
            g = 1 - smooth(c01((t - 0.55) / 0.35))            # frame 1: a glance back over his shoulder, then he watches the stair
            q['neck_turn'] = -40 * g + 12 * smooth(c01((t - 1.2) / 0.6))
            q['spine_twist'] = -14 * g
            u = smooth(c01((t - 0.6) / 0.5))
            q['neck'] = -4 * (1 - u) + (-14 - 8 * u + 4 * math.sin(t * 2.4)) * u
            return q
        if t < 3.4:
            return w1p(t)
        if t < BOY_IN[1]:
            return w2p(t)
        if t < BOY_TO_PANEL[0]:                          # watches mum go
            q = dict(RELAX)
            q['neck_turn'] = -35 * smooth(c01((t - BOY_IN[1]) / 0.4))
            return q
        if t < BOY_TO_PANEL[1]:
            return w3p(t)
        if t < PUSH_T[0]:                                # checks over his shoulder: right (to the doorway), then left
            u = (t - CHECK_T[0]) / (CHECK_T[1] - CHECK_T[0])
            q = dict(RELAX)
            turn = -70 * smooth(c01(u / 0.35)) * (1 - smooth(c01((u - 0.4) / 0.25))) + 62 * smooth(c01((u - 0.55) / 0.3)) * (1 - smooth(c01((u - 0.9) / 0.1)))
            q['neck_turn'] = turn
            q['spine_twist'] = turn * 0.35
            q['neck'] = -4
            return q
        if t < DUCK_T[0]:
            return fg.lerp_pose('stand', PUSH, smooth(c01((t - PUSH_T[0]) / 0.18)) * (1 - smooth(c01((t - PUSH_T[1]) / 0.2))))
        if t < DUCK_T[1]:
            amt = smooth(c01((t - DUCK_T[0]) / 0.2)) * (1 - smooth(c01((t - DUCK_T[1] + 0.18) / 0.18)))
            return duck_pose(dkp(t), amt)
        if t < LED_T + 0.45:                             # inside, crouched in the dark; rises as the LEDs flick on
            u = smooth(c01((t - LED_T + 0.05) / 0.45))
            q = fg.lerp_pose(dict(fg.POSES['crouch'], neck=-12), dict(RELAX, neck=-26), u)
            return q
        if t < WALKB_T[0]:                               # inside: looks up at the LEDs, arms up (wow), watches the den build
            q = dict(RELAX)
            wow = smooth(c01((t - LED_T - 0.45) / 0.25)) * (1 - smooth(c01((t - LED_T - 1.25) / 0.3)))
            if wow > 0:
                return fg.lerp_pose(dict(q, neck=-26), dict(RELAX, neck=-30, neck_turn=-25, spine=-3), wow)
            up = smooth(c01((t - LED_T - 0.1) / 0.3)) * (1 - smooth(c01((t - LED_T - 1.2) / 0.4)))
            q['neck'] = -30 * up + 4
            q['neck_turn'] = 28 * math.sin((t - 20.0) * 0.9) * (1 - up) * c01((t - 20.0) / 0.5)
            q['spine_twist'] = q['neck_turn'] * 0.3
            q['sh_l'] = 8; q['elbow_l'] = 14
            if t > 24.0:
                q['neck_turn'] = 22 + 8 * math.sin(t * 1.3)
            return q
        if t < SIT_T[0]:
            return wbp(t)
        if t < SIT_T[1]:
            return fg.lerp_pose('stand', sit_q, smooth((t - SIT_T[0]) / (SIT_T[1] - SIT_T[0])))
        q = dict(sit_q)
        q['elbow_r'] = 78 + 6 * math.sin(t * 7.0); q['elbow_l'] = 78 + 5 * math.sin(t * 6.1 + 1)
        g = smooth(c01((t - GRIN_T[0]) / 0.35)) * (1 - smooth(c01((t - GRIN_T[1]) / 0.35)))
        if g > 0:                                        # turns to the camera (south = his left), grins, waves
            q['neck_turn'] = 45 * g
            q['spine_twist'] = 12 * g
            w = smooth(c01((t - WAVE_T[0]) / 0.25)) * (1 - smooth(c01((t - WAVE_T[1]) / 0.25)))
            if w > 0:
                wv = dict(sh_l=40, sh_l_out=40, sh_l_rot=70, elbow_l=110)      # a small hand raise
                for kk in ('sh_l', 'sh_l_out', 'sh_l_rot', 'elbow_l'):
                    q[kk] = q.get(kk, 0) + (wv[kk] - q.get(kk, 0)) * w
                q['elbow_l'] += 8 * math.sin(2 * math.pi * 2.5 * t) * w
        return q

    def M(t):
        q = pose(t)
        if t < 2.05:
            return B.root(q, (BOY_START[0], BOY_START[1], BOY_START[2] + 360.0))
        if t < 3.4:
            return B.root(q, w1a(t))
        if t < BOY_IN[1]:
            return B.root(q, w2a(t))
        if t < BOY_TO_PANEL[0]:
            return B.root(q, w2a(BOY_IN[1]))
        if t < BOY_TO_PANEL[1]:
            return B.root(q, w3a(t))
        if t < DUCK_T[0]:
            push = smooth(c01((t - PUSH_T[0]) / 0.18)) * (1 - smooth(c01((t - PUSH_T[1]) / 0.2)))
            x, y, yw = w3a(BOY_TO_PANEL[1])
            return B.root(q, (x - 0.06 * push, y, yw))
        if t < DUCK_T[1]:
            return B.root(q, dka(t))
        if t < WALKB_T[0]:
            u = smooth(c01((t - TURN_T[0]) / (TURN_T[1] - TURN_T[0])))
            return B.root(q, (0.86, 2.93, -90.0 + 180.0 * u))
        if t < SIT_T[0]:
            return B.root(q, wba(t))
        Ms = B.root(fg.POSES['stand'], (0.50, 3.86, -90.0))
        if t < SIT_T[1]:
            e = smooth((t - SIT_T[0]) / (SIT_T[1] - SIT_T[0]))
            p = Ms[:3, 3] + (M_sit[:3, 3] - Ms[:3, 3]) * e
            Mm = M_sit.copy(); Mm[:3, 3] = p
            return Mm
        tau = t - SIT_T[1]
        Mm = M_sit.copy()
        Mm[2, 3] -= 0.035 * (1 - math.exp(-tau / 0.08)) - 0.012 * math.exp(-tau / 0.1) * math.sin(2 * math.pi * tau / 0.25)
        return Mm

    def vis(t):
        if t < 3.40:
            return True
        return t >= BOY_IN[0]
    return pose, M, vis


def mum_track():
    Mu = MUM
    hy = PEGS[3]
    w1p, w1a = _walk([(MUM_IN[0], (2.60, -0.55, 0.0)), (MUM_IN[1], (2.92, hy - 0.02, 90.0))], Mu)
    w2p, w2a = _walk([(MUM_OUT[0], (2.92, hy - 0.02, 90.0)), (MUM_OUT[0] + 0.35, (2.78, hy + 0.25, -10.0)),
                      (MUM_OUT[1] - 0.30, (2.50, 5.45, -5.0)), (MUM_OUT[1], (2.20, 5.90, -60.0))], Mu)
    w3p, w3a = _walk([(MUM2_IN[0], (1.70, 5.95, 140.0)), (MUM2_IN[0] + 0.35, (2.30, 5.45, 175.0)), (MUM2_IN[1], (1.90, 3.70, 140.0))], Mu)
    w4p, w4a = _walk([(MUM2_OUT[0], (1.90, 3.70, 140.0)), (MUM2_OUT[0] + 0.40, (2.00, 3.95, 10.0)), (MUM2_OUT[1], (2.45, 5.75, -20.0))], Mu)
    HANG = dict(fg.POSES['reach_up'])
    HANG = fg.mirror(HANG)                                  # the left arm (carrying the coat) reaches the peg

    def pose(t):
        if t < MUM_IN[1]:
            q = w1p(t)
        elif t < HANG_T[1]:
            u = (t - HANG_T[0]) / (HANG_T[1] - HANG_T[0])
            q = fg.lerp_pose('stand', HANG, smooth(c01(u / 0.45)) * (1 - smooth(c01((u - 0.7) / 0.3))))
        elif t < MUM_OUT[0]:
            q = dict(RELAX)
        elif t < 20:
            q = w2p(t)
        elif t < MUM2_IN[1]:
            q = w3p(t)
        elif t < SHRUG_T[0]:                                # looks round: toward the den (her right), the bench, up the stair
            u = (t - LOOK_T[0]) / (LOOK_T[1] - LOOK_T[0])
            q = dict(RELAX)
            q = dict(RELAX)
            turn = 45 * smooth(c01(u / 0.3)) - 95 * smooth(c01((u - 0.4) / 0.3)) + 50 * smooth(c01((u - 0.8) / 0.2))
            q['neck_turn'] = turn
            q['spine_twist'] = turn * 0.25
            h = smooth(c01((u - 0.15) / 0.25))                # one hand goes to her hip
            q['sh_r'] = -8 * h; q['sh_r_out'] = 6 + 30 * h; q['elbow_r'] = 16 + 88 * h; q['sh_r_rot'] = 40 * h
        elif t < MUM2_OUT[0]:
            u = (t - SHRUG_T[0]) / (SHRUG_T[1] - SHRUG_T[0])
            a = smooth(c01(u / 0.35)) * (1 - smooth(c01((u - 0.7) / 0.3)))
            q = dict(RELAX, sh_r=-8, sh_r_out=36, elbow_r=104, sh_r_rot=40)
            q['sh_l'] = 18 * a; q['sh_l_out'] = 7 + 18 * a; q['elbow_l'] = 20 + 60 * a; q['sh_l_rot'] = -25 * a
            q['neck_turn'] = 6 * a; q['spine_side'] = 4 * a
        else:
            q = w4p(t)
        if t < COAT_SWAP:                                   # the left forearm carries the coat
            q['sh_l'] = max(q.get('sh_l', 0), 18) if t < HANG_T[0] else q.get('sh_l', 0)
            q['elbow_l'] = max(q.get('elbow_l', 0), 78) if t < HANG_T[0] else q.get('elbow_l', 0)
        return q

    def at(t):
        if t < MUM_IN[1]:
            return w1a(t)
        if t < MUM_OUT[0]:
            return w1a(MUM_IN[1])
        if t < 20:
            return w2a(t)
        if t < MUM2_IN[1]:
            return w3a(t)
        if t < MUM2_OUT[0]:
            return w3a(MUM2_IN[1])
        return w4a(t)

    def vis(t):
        return (MUM_IN[0] <= t < MUM_OUT[1]) or (MUM2_IN[0] <= t < MUM2_OUT[1])
    return pose, at, vis


def people(tl):
    bp, bM, bv = boy_track()
    BOY.animate(tl, pose=bp, M=bM, visible=bv)
    mp, ma, mv = mum_track()
    MUM.animate(tl, pose=mp, at=ma, visible=mv)

    def coat_arm(t):
        if not (MUM_IN[0] <= t < COAT_SWAP):
            return I4, False
        rel = MUM.transforms(mp(t), MUM.root(mp(t), ma(t)))
        return rel['mum_farm_l'], True
    tl.custom('mcoat_arm', coat_arm)

    def ctrl(t):
        if t < SIT_T[1] + 0.25:
            return I4, False
        rel = BOY.transforms(bp(t), bM(t))
        return rel['boy_farm_r'], True
    tl.custom('ctrl', ctrl)
    ev, kk = tl.ev, 0
    for k_ in range(int((3.15 - 2.05) / 0.32)):
        ev(2.15 + 0.32 * k_, f'boy_s{k_}', 0.18, 'pip')
    ev(CHECK_T[0] + 0.15, 'peek', 0.4, 'bip')
    ev(PUSH_T[0] + 0.15, 'push', 0.5, 'tick')
    ev(TURN_T[1], 'boy_turn', 0.3, 'pip')
    ev(SIT_T[1] - 0.05, 'boy_sit', 0.5, 'swish')
    ev(LOOK_T[0] + 0.3, 'mum_look', 0.35, 'tick')
    ev(SHRUG_T[0] + 0.25, 'mum_shrug', 0.55, 'bwomp')
    ev(WAVE_T[0] + 0.2, 'boy_wave', 0.45, 'bip')
    ev(MUM2_IN[0] + 0.1, 'mum_back', 0.3, 'tick')


def music_cfg():
    return dict(bpm=BPM, MUSIC=dict(drop_at=0, chords=[[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62]],
                                    roots=[45, 41, 43, 40], pluck_bars=[0, 1], riser=False,
                                    hush=[[31.2, 34.9]]))


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(out, exist_ok=True)
    build()
    rk.write_scene(os.path.join(out, 'scene.bin'))
    timeline().export(DUR, camera, lights, out)
    json.dump(music_cfg(), open(os.path.join(out, 'music.json'), 'w'))
