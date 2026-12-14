"""The Tree Is the Stair (short, 18.0 s): a stacked-oak Christmas tree builds board by board in a high white family
room; then its 11 boards slide and turn on the steel pole into a spiral stair up to a loft den. No on-screen text.

    ROOM_REST=1 python3 ../../pipeline/run.py project.py <workdir> probe 0.5,1.5,...   # finished room, stations
    ROOM_ST=S1,S7 ROOM_REST=1 [ROOM_END=1] [ROOM_P=1] ...                             # chosen stations, end poses, stair
    python3 ../../pipeline/run.py project.py <workdir> preview --size 216x384            # code-renderer preview
    /root/bpyenv/bin/python ../../pipeline/blender_render.py project.py <outdir> --size 720x1280 ...

Units: metres. x = east, y = north, z = up. Room x 0..3.80, y 0..4.20, ceiling 4.30. Storage wall along the north
wall (y 3.60..4.19, up to 2.30), loft deck on top (y 3.25..4.20, top 2.42), bench on the west wall, tall window in the
east wall, doorway in the west wall. The pole stands at (1.90, 2.58); see mech.py for the boards.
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
from roomkit import (srgb, mat, add, box, lathe, rprof, tube, ellipsoid, rbox, grid_tris, T, S, R, about, xform,
                     wood_mats, rect_light, spot_rect, sphere_light)
from animkit import Timeline, c01, eoc, eob, smooth
from camkit import hold_camera
import figure as fg
import mech as M

REST = os.environ.get('ROOM_REST') == '1'
W, D, H = 3.80, 4.20, 4.30
FPS = 25
DUR = 18.4
CAPTIONS = []
I4 = np.eye(4)
PX, PY = M.PX, M.PY
POLE_R, POLE_TOP = 0.036, 2.86
STAR_C = (PX, PY, 2.985)
SWY0, SWY1, SWZ = 3.60, 4.19, 2.30          # storage wall front, back, top
DKY, DKZ = M.DECK_Y, M.DECK_Z               # deck front edge, deck top
COLX = [0.01 + 0.756 * c for c in range(6)]  # storage column edges
ROWZ = [(0.54, 1.12), (1.14, 1.72), (1.74, 2.28)]
WIN = (0.70, 2.90, 0.55, 3.60)               # east window y0, y1, z0, z1
DOOR = (0.25, 1.05, 2.10)                     # west doorway y0, y1, top
RUG_C, RUG_R = (1.95, 2.05), 1.30
SUN_DIR = np.array([-0.80, 0.30, -0.52]) / np.linalg.norm([-0.80, 0.30, -0.52])


# ------------------------------------------------------------------------------------------- materials
def materials():
    mat('subfloor', tex=3, col=srgb(112, 113, 116), p=(0.06,))
    mat('floor', tex=1, col=srgb(230, 216, 194), col2=srgb(218, 202, 178), rough=0.4, f0=0.04, glossy=True, p=(0.271, 1.9))
    mat('wall', tex=3, col=srgb(242, 242, 240), p=(0.010,))
    mat('ceiling', col=srgb(246, 246, 245))
    mat('studio', col=srgb(236, 236, 236), emis=(0.55, 0.55, 0.56))
    mat('white_cab', col=srgb(241, 241, 239), rough=0.42)
    mat('white_in', col=srgb(236, 236, 234))
    mat('plinth', col=srgb(214, 214, 212))
    wood_mats('oak', srgb(226, 202, 168), seed=3.0)
    wood_mats('oakb', srgb(230, 208, 176), seed=7.0)
    mat('steel', col=srgb(200, 202, 205), rough=0.38, f0=0.05, glossy=True)
    mat('steel_m', col=srgb(150, 152, 156), rough=0.36, f0=0.05, glossy=True)
    mat('steel_d', col=srgb(176, 178, 182), rough=0.40, f0=0.05, glossy=True)
    mat('brass', col=srgb(214, 184, 120), rough=0.35, f0=0.06, glossy=True)
    mat('brass_on', col=srgb(250, 236, 200), emis=(30.0, 27.0, 20.0))
    mat('winframe', col=srgb(240, 240, 238), rough=0.4)
    mat('sill', col=srgb(244, 244, 242), rough=0.2, f0=0.04, glossy=True)
    mat('backdrop', tex=9, emis=(1.45, 1.47, 1.52), p=(1.0, 1.0))
    mat('roundsky', col=srgb(220, 232, 244), emis=(1.6, 1.68, 1.82))
    mat('hall_floor', col=srgb(232, 230, 226))
    mat('rug', tex=7, col=srgb(150, 170, 194), col2=srgb(232, 236, 240), rough=0.95, p=(2, 0.16))
    mat('bulb_off', col=srgb(238, 236, 230), rough=0.2, f0=0.05, glossy=True)
    mat('bulb_on', col=(0, 0, 0), emis=(34.0, 32.0, 28.0))
    mat('wire', col=srgb(210, 212, 214))
    mat('led_strip', col=(0, 0, 0), emis=(14.0, 12.4, 9.6))
    mat('shade', col=srgb(244, 243, 240), rough=0.6)
    mat('shade_on', col=srgb(250, 246, 238), emis=(13.0, 12.0, 9.8))
    mat('cran', tex=6, col=srgb(168, 76, 88), rough=0.9)
    mat('cran_gl', col=srgb(168, 76, 88), rough=0.22, f0=0.05, glossy=True)
    mat('white_gl', col=srgb(244, 244, 242), rough=0.22, f0=0.05, glossy=True)
    mat('silver_gl', col=srgb(184, 200, 216), rough=0.18, f0=0.06, glossy=True)
    mat('pad', tex=6, col=srgb(236, 236, 234), rough=0.95)
    mat('cush_w', tex=6, col=srgb(244, 243, 240), rough=0.95)
    mat('cush_g', tex=6, col=srgb(214, 216, 220), rough=0.95)
    mat('knit_w', tex=5, col=srgb(240, 239, 236), p=(0, 0.012))
    mat('knit_b', tex=5, col=srgb(150, 172, 196), p=(0, 0.012))
    mat('knit_c', tex=5, col=srgb(176, 92, 104), p=(0, 0.012))
    for nm, c in (('bx_denim', (118, 146, 178)), ('bx_mustard', (210, 178, 100)), ('bx_teal', (108, 158, 156)),
                  ('bx_terra', (204, 124, 96)), ('bx_lilac', (170, 150, 186)), ('bx_grey', (206, 208, 212)),
                  ('bx_cran', (168, 76, 88)), ('bx_sky', (160, 192, 222))):
        mat(nm, tex=6, col=srgb(*c), rough=0.9)
    for i, c in enumerate(((168, 76, 88), (204, 124, 96), (214, 172, 84), (226, 206, 120), (150, 178, 120),
                           (108, 158, 156), (118, 146, 178), (150, 140, 186), (236, 234, 230), (190, 192, 196))):
        mat(f'book{i}', col=srgb(*c), rough=0.55)
    mat('paper_w', col=srgb(244, 244, 242), rough=0.5)
    mat('paper_b', col=srgb(170, 190, 210), rough=0.5)
    mat('paper_c', col=srgb(168, 76, 88), rough=0.5)
    mat('ribbon_c', col=srgb(168, 76, 88), rough=0.35, f0=0.04, glossy=True)
    mat('ribbon_w', col=srgb(248, 248, 246), rough=0.35, f0=0.04, glossy=True)
    mat('toy_red', col=srgb(196, 90, 96), rough=0.4)
    mat('toy_yel', col=srgb(226, 190, 96), rough=0.4)
    mat('toy_blue', col=srgb(120, 160, 206), rough=0.4)
    mat('toy_teal', col=srgb(110, 170, 160), rough=0.4)
    mat('basket', tex=5, col=srgb(214, 206, 192), p=(2, 0.01))
    mat('fig_child_t', col=srgb(118, 138, 162), rough=0.6)
    mat('hidden', col=srgb(128, 128, 128))


# ------------------------------------------------------------------------------------------- helpers
def disc(inst, c, r, z0, z1, m, n=28):
    add(inst, lathe(rprof(r, z0, z1, min(0.004, (z1 - z0) * 0.45), 3), n, c), m)


def ring(inst, c, r0, r1, z0, z1, m, n=32):
    add(inst, lathe([(r0, z0), (r1, z0), (r1, z1), (r0, z1), (r0, z0)], n, c), m)


def star_prism(c, r_out, r_in, th, n=5):
    """Five-point star upright in the x-z plane (faces -y / +y), centred at c."""
    c = np.array(c, float)
    pts = []
    for k in range(2 * n):
        a = math.pi / 2 + math.pi * k / n
        r = r_out if k % 2 == 0 else r_in
        pts.append(np.array([math.cos(a) * r, 0.0, math.sin(a) * r]))
    P, N = [], []
    for sgn in (-1, 1):
        off = np.array([0, sgn * th / 2, 0])
        cc = c + off
        for k in range(2 * n):
            a, b = c + pts[k] + off, c + pts[(k + 1) % (2 * n)] + off
            tri = [cc, a, b] if sgn > 0 else [cc, b, a]
            P.append(tri); N.append([(0, sgn, 0)] * 3)
    for k in range(2 * n):
        a, b = pts[k], pts[(k + 1) % (2 * n)]
        a0, b0 = c + a + [0, -th / 2, 0], c + b + [0, -th / 2, 0]
        a1, b1 = c + a + [0, th / 2, 0], c + b + [0, th / 2, 0]
        e = b - a
        nn = np.array([e[2], 0, -e[0]]); nn /= np.linalg.norm(nn) + 1e-12
        if np.dot(nn, (a + b) / 2) < 0:
            nn = -nn
        P += [[a0, b0, b1], [a0, b1, a1]]; N += [[nn] * 3, [nn] * 3]
    return np.array(P), np.array(N)


def pillow(inst, c, size, tilt, m, yaw=0.0):
    """Puffy pillow: thick in the middle, pinched along the seam. size = (width, thickness, height); faces -y before yaw."""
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
        P, N = grid_tris(V)
        add(inst, xform((P, N), T(*c) @ R('z', yaw) @ R('x', tilt)), m)


def gift(inst, c, size, paper, ribbon, yaw=0.0):
    """A wrapped box with a ribbon cross and a small bow; c = centre of the base."""
    x, y, z = c
    sx, sy, sz = size
    Mw = T(x, y, z) @ R('z', yaw)
    add(inst, xform(rbox((0, 0, sz / 2), (sx, sy, sz), 0.006, 2), Mw), paper)
    w = min(sx, sy) * 0.14
    add(inst, xform(box(-w / 2, -sy / 2 - 0.002, -0.0005, w / 2, sy / 2 + 0.002, sz + 0.002), Mw), ribbon)
    add(inst, xform(box(-sx / 2 - 0.002, -w / 2, -0.0005, -w / 2 - 0.0005, w / 2, sz + 0.002), Mw), ribbon)
    add(inst, xform(box(w / 2 + 0.0005, -w / 2, -0.0005, sx / 2 + 0.002, w / 2, sz + 0.002), Mw), ribbon)
    for s in (-1, 1):
        add(inst, xform(ellipsoid((s * w * 0.9, 0, sz + w * 0.45), (w * 0.9, w * 0.45, w * 0.45), 8), Mw), ribbon)


def books_row(inst, x0, x1, y0, z0, rng, hmax=0.30, depth=0.20, palette=range(10)):
    """Upright books from x0 to x1 (spines facing -y at y0)."""
    x = x0
    pal = list(palette)
    i = int(rng.integers(0, len(pal)))
    while x < x1 - 0.02:
        w = float(rng.uniform(0.022, 0.040))
        if x + w > x1:
            break
        h = float(rng.uniform(0.72, 1.0)) * hmax
        add(inst, rbox((x + w / 2, y0 + depth / 2, z0 + h / 2), (w - 0.002, depth, h), 0.003, 2), f'book{pal[i % len(pal)]}')
        x += w + 0.001
        i += 1


def bin_box(inst, c, size, m):
    """A soft fabric storage bin with a handle slot (dark recess) on its -y face; c = centre of the base."""
    x, y, z = c
    sx, sy, sz = size
    add(inst, rbox((x, y, z + sz / 2), (sx, sy, sz), 0.02, 3), m)
    add(inst, rbox((x, y - sy / 2 - 0.004, z + sz * 0.78), (sx * 0.32, 0.012, sz * 0.09), 0.004, 2), 'white_in')


# ------------------------------------------------------------------------------------------- shell
def build_shell():
    r = 'room'
    add(r, box(-0.12, -0.12, -0.25, W + 0.12, D + 0.12, -0.012), 'subfloor')
    # west wall with the doorway (y 0.25-1.05, z 0-2.10)
    dy0, dy1, dz = DOOR
    for b in (box(-0.12, -0.12, -0.012, 0, dy0, H), box(-0.12, dy1, -0.012, 0, D + 0.12, H), box(-0.12, dy0, dz, 0, dy1, H)):
        add(r, b, 'wall')
    for b in (box(-0.12, dy0 - 0.02, 0, 0.0145, dy0 - 0.0005, dz + 0.02), box(-0.12, dy1 + 0.0005, 0, 0.0145, dy1 + 0.02, dz + 0.02),
              box(-0.12, dy0 - 0.0005, dz + 0.0005, 0.0145, dy1 + 0.0005, dz + 0.02)):
        add(r, b, 'white_cab')
    # hall beyond the doorway
    add(r, box(-1.60, -0.40, -0.012, -0.12, 1.70, 0.0), 'hall_floor')
    for b in (box(-1.72, -0.40, -0.012, -1.60, 1.70, H), box(-1.60, -0.52, -0.012, -0.12, -0.40, H),
              box(-1.60, 1.70, -0.012, -0.12, 1.82, H), box(-1.60, -0.40, 2.60, -0.12, 1.70, 2.72)):
        add(r, b, 'wall')
    # south and north walls
    add(r, box(-0.12, -0.12, -0.012, W + 0.12, 0, H), 'wall')
    add(r, box(-0.12, D, -0.012, W + 0.12, D + 0.12, H), 'wall')
    # east wall with the tall window
    wy0, wy1, wz0, wz1 = WIN
    for b in (box(W, -0.12, -0.012, W + 0.12, wy0, H), box(W, wy1, -0.012, W + 0.12, D + 0.12, H),
              box(W, wy0, -0.012, W + 0.12, wy1, wz0), box(W, wy0, wz1, W + 0.12, wy1, H)):
        add(r, b, 'wall')
    for b in (box(W + 0.004, wy0, wz0, W + 0.12, wy0 + 0.006, wz1), box(W + 0.004, wy1 - 0.006, wz0, W + 0.12, wy1, wz1),
              box(W + 0.004, wy0 + 0.006, wz1 - 0.006, W + 0.12, wy1 - 0.006, wz1)):
        add(r, b, 'sill')
    add(r, box(W - 0.04, wy0 - 0.03, wz0 - 0.03, W + 0.12, wy1 + 0.03, wz0), 'sill')
    fx0, fx1 = W + 0.08, W + 0.11
    ym = (wy0 + wy1) / 2
    for b in (box(fx0, wy0, wz0, fx1, wy0 + 0.05, wz1), box(fx0, wy1 - 0.05, wz0, fx1, wy1, wz1),
              box(fx0, wy0 + 0.05, wz1 - 0.05, fx1, wy1 - 0.05, wz1), box(fx0, wy0 + 0.05, wz0, fx1, wy1 - 0.05, wz0 + 0.05),
              box(fx0, ym - 0.022, wz0 + 0.05, fx1, ym + 0.022, wz1 - 0.05), box(fx0, wy0 + 0.05, 2.10, fx1, ym - 0.022, 2.14),
              box(fx0, ym + 0.022, 2.10, fx1, wy1 - 0.05, 2.14)):
        add(r, b, 'winframe')
    add('bd_day', box(W + 3.2, -6.0, -3.0, W + 3.25, 10.0, 8.0), 'backdrop')
    # ceiling
    add('ceil', box(-0.12, -0.12, H, W + 0.12, D + 0.12, H + 0.10), 'ceiling')
    # the round den window: a sky disc 3 mm proud of the north wall in a white ring frame
    cx, cz = 2.70, 3.05
    add(r, xform(lathe(rprof(0.30, 0.0, 0.003, 0.001, 1), 40), T(cx, D, cz) @ R('x', math.pi / 2)), 'roundsky')
    add(r, xform(lathe([(0.300, 0.0), (0.345, 0.0), (0.345, 0.045), (0.300, 0.045), (0.300, 0.0)], 40),
                 T(cx, D, cz) @ R('x', math.pi / 2)), 'winframe')
    # studio box (any odd angle sees pale grey, never a void)
    S0 = 'studio'
    add(S0, box(-3.0, -3.0, -0.40, 8.0, 8.0, -0.36), 'studio')
    for b in (box(-3.1, -3.0, -0.40, -3.0, 8.0, 7.0), box(8.0, -3.0, -0.40, 8.1, 8.0, 7.0),
              box(-3.1, -3.1, -0.40, 8.1, -3.0, 7.0), box(-3.1, 8.0, -0.40, 8.1, 8.1, 7.0), box(-3.1, -3.1, 7.0, 8.1, 8.1, 7.1)):
        add(S0, b, 'studio')
    # 14 floor strips along y
    for k in range(14):
        x0 = W * k / 14
        add(f'fl{k}', box(x0 + 0.0005, 0.0, -0.012, x0 + W / 14 - 0.0005, D, 0.0), 'floor')
    add('clock', box(-2.5, -2.9, 6.0, -2.49, -2.89, 6.01), 'hidden')


# ------------------------------------------------------------------------------------------- the tree
def build_tree():
    add('pole', lathe(rprof(POLE_R, 0.012, POLE_TOP, 0.006, 3), 20, (PX, PY)), 'steel_m')
    add('pole', lathe(rprof(0.10, 0.0005, 0.012, 0.004, 2), 28, (PX, PY)), 'steel_d')
    add('star', star_prism(STAR_C, 0.13, 0.055, 0.036), 'brass')
    add('star', lathe(rprof(0.018, POLE_TOP + 0.0005, STAR_C[2] - 0.10, 0.004, 2), 14, (PX, PY)), 'brass')
    add('star_on', star_prism(STAR_C, 0.13, 0.055, 0.036), 'brass_on')
    add('star_on', lathe(rprof(0.018, POLE_TOP + 0.0005, STAR_C[2] - 0.10, 0.004, 2), 14, (PX, PY)), 'brass')
    yc = PY - M.OFF
    for k in range(M.NB):
        L, zt = M.L[k], M.ZT[k]
        zb = zt - M.TH
        b = f'bd{k}'
        add(b, rbox((PX, yc, zt - M.TH / 2), (L, M.DEP, M.TH), 0.008, 2), 'oak_x')
        add(b, box(PX - L / 2 + 0.03, yc - 0.022, zb - 0.014, PX + L / 2 - 0.03, yc + 0.022, zb - 0.0006), 'steel')
        # string-light bulbs along the front edge (off look and on look)
        nbulb = max(3, int(round(L / 0.20)))
        for j in range(nbulb):
            x = PX - L / 2 + 0.06 + (L - 0.12) * j / (nbulb - 1)
            add(f'blo{k}', ellipsoid((x, yc - M.DEP / 2 - 0.016, zt - 0.024), (0.011, 0.011, 0.015), 8), 'bulb_off')
            add(f'bln{k}', ellipsoid((x, yc - M.DEP / 2 - 0.016, zt - 0.024), (0.011, 0.011, 0.015), 8), 'bulb_on')
        add(f'blo{k}', tube([(PX - L / 2 + 0.03, yc - M.DEP / 2 - 0.004, zt - 0.010), (PX + L / 2 - 0.03, yc - M.DEP / 2 - 0.004, zt - 0.010)],
                            0.0025, 6), 'wire')
        add(f'bln{k}', tube([(PX - L / 2 + 0.03, yc - M.DEP / 2 - 0.004, zt - 0.010), (PX + L / 2 - 0.03, yc - M.DEP / 2 - 0.004, zt - 0.010)],
                            0.0025, 6), 'wire')
        # the collar: a ring round the pole and a bracket arm under the rail
        c = f'col{k}'
        z1 = zb - 0.015
        ring(c, (PX, PY), POLE_R + 0.0015, 0.056, z1 - 0.050, z1, 'steel_d')
        add(c, box(PX - 0.032, yc - 0.035, z1 - 0.030, PX + 0.032, PY - 0.0565, z1), 'steel_d')
    # baubles: both ends of boards 0-7, hanging under the front edge
    pal = ['cran_gl', 'white_gl', 'silver_gl']
    n = 0
    for k in range(8):
        L, zt = M.L[k], M.ZT[k]
        for s in (-1, 1):
            x = PX + s * (L / 2 - 0.07)
            y = yc - M.DEP / 2 + 0.05
            zc = zt - M.TH - 0.085
            nm = f'bb{n}'
            add(nm, ellipsoid((x, y, zc), (0.036, 0.036, 0.036), 12), pal[n % 3])
            add(nm, lathe(rprof(0.008, zc + 0.032, zc + 0.044, 0.002, 1), 10, (x, y)), 'brass')
            add(nm, tube([(x, y, zc + 0.044), (x, y, zt - M.TH - 0.001)], 0.0012, 4), 'wire')
            n += 1


# ------------------------------------------------------------------------------------------- storage wall + loft
CUBBY = {   # (row, col): content kind
    (0, 0): 'bins', (0, 1): 'books', (0, 2): 'bins', (0, 3): 'toys', (0, 4): 'bins',
    (1, 0): 'books', (1, 1): 'bins', (1, 2): 'toys', (1, 3): 'bins', (1, 4): 'books',
    (2, 0): 'bins', (2, 1): 'toys', (2, 2): 'bins', (2, 3): 'books', (2, 4): 'bins',
}
BIN_MATS = ['bx_denim', 'bx_mustard', 'bx_teal', 'bx_terra', 'bx_lilac', 'bx_cran', 'bx_sky', 'bx_grey']


def build_storage(rng):
    s = 'sw'
    t, g = 0.018, 0.0005
    x0, x1 = COLX[0], COLX[-1]
    add(s, box(x0, SWY1 - t, 0.08, x1, SWY1, SWZ), 'white_in')                                    # back
    add(s, box(x0 + 0.02, SWY0 + 0.04, 0.0, x1 - 0.02, SWY1 - t - g, 0.08), 'plinth')             # plinth
    add(s, box(x0, SWY0, SWZ - t, x1, SWY1 - t - g, SWZ), 'white_cab')                             # top
    add(s, box(x0, SWY0, 0.08, x1, SWY1 - t - g, 0.08 + t), 'white_cab')                           # bottom
    for c in range(6):                                                                             # uprights
        xa = COLX[c] if c < 5 else COLX[c] - t
        xa = xa if c in (0, 5) else COLX[c] - t / 2
        add(s, box(xa, SWY0, 0.08 + t + g, xa + t, SWY1 - t - g, SWZ - t - g), 'white_cab')
    for c in range(5):                                                                             # shelves
        xa = COLX[c] + (t if c == 0 else t / 2) + g
        xb = COLX[c + 1] - (t if c == 4 else t / 2) - g
        for z in (0.52, 1.12, 1.72):
            add(s, box(xa, SWY0, z, xb, SWY1 - t - g, z + 0.02), 'white_cab')
    # gift drawers (row 1): front + tray; contents ride
    for c in range(5):
        xa = COLX[c] + (t if c == 0 else t / 2) + 0.003
        xb = COLX[c + 1] - (t if c == 4 else t / 2) - 0.003
        d = f'gd{c}'
        add(d, rbox(((xa + xb) / 2, SWY0 - 0.008, 0.305), (xb - xa, 0.018, 0.40), 0.004, 2), 'oak_x')
        add(d, box((xa + xb) / 2 - 0.12, SWY0 - 0.022, 0.468, (xa + xb) / 2 + 0.12, SWY0 - 0.0175, 0.478), 'steel')
        add(d, box(xa + 0.02, SWY0 + 0.0005, 0.12, xb - 0.02, SWY0 + 0.012, 0.44), 'white_in')
        add(d, box(xa + 0.02, SWY0 + 0.012, 0.12, xb - 0.02, SWY1 - 0.06, 0.135), 'white_in')
        add(d, box(xa + 0.02, SWY1 - 0.072, 0.135, xb - 0.02, SWY1 - 0.06, 0.40), 'white_in')
        add(d, box(xa + 0.02, SWY0 + 0.012, 0.135, xa + 0.032, SWY1 - 0.072, 0.40), 'white_in')
        add(d, box(xb - 0.032, SWY0 + 0.012, 0.135, xb - 0.02, SWY1 - 0.072, 0.40), 'white_in')
        papers = [('paper_c', 'ribbon_w'), ('paper_w', 'ribbon_c'), ('paper_b', 'ribbon_w')]
        for j in range(3):
            pp, rb = papers[(c + j) % 3]
            gx = xa + 0.10 + j * (xb - xa - 0.20) / 2
            gift(f'gdg{c}_{j}', (gx, 3.86 + 0.06 * (j % 2), 0.136), (0.17, 0.16, 0.10 + 0.04 * ((c + j) % 2)), pp, rb,
                 yaw=float(rng.uniform(-0.2, 0.2)))
    # cubby contents
    n_items = 0
    for (row, c), kind in sorted(CUBBY.items()):
        xa = COLX[c] + 0.03
        xb = COLX[c + 1] - 0.03
        z0, z1 = ROWZ[row][0], ROWZ[row][1]
        zb = z0 + 0.0005 if row else 0.54 + 0.0005
        zb = (0.54, 1.14, 1.74)[row] + 0.0005
        nm = f'cb{row}{c}'
        if kind == 'bins':
            m1 = BIN_MATS[(row * 5 + c) % len(BIN_MATS)]
            m2 = BIN_MATS[(row * 5 + c + 3) % len(BIN_MATS)]
            w = (xb - xa - 0.03) / 2
            bin_box(nm, (xa + w / 2 + 0.005, SWY0 + 0.25, zb), (w, 0.40, 0.36), m1)
            bin_box(nm, (xb - w / 2 - 0.005, SWY0 + 0.25, zb), (w, 0.40, 0.36), m2)
        elif kind == 'books':
            books_row(nm, xa + 0.01, xb - 0.10, SWY0 + 0.07, zb, rng, hmax=0.34)
            for i in range(4):
                add(nm, rbox((xb - 0.055, SWY0 + 0.17, zb + 0.02 + 0.04 * i), (0.09, 0.20, 0.036), 0.004, 2), f'book{(2 * i + c) % 10}')
        else:
            if (row, c) == (0, 3):        # stacking rings
                add(nm, lathe(rprof(0.11, zb, zb + 0.02, 0.006, 2), 24, (xa + 0.18, SWY0 + 0.25)), 'oakb_z')
                add(nm, lathe(rprof(0.012, zb + 0.02, zb + 0.30, 0.006, 2), 12, (xa + 0.18, SWY0 + 0.25)), 'oakb_z')
                for i, (rr, mm) in enumerate(((0.10, 'toy_red'), (0.085, 'toy_yel'), (0.07, 'toy_teal'), (0.055, 'toy_blue'))):
                    zc = zb + 0.045 + 0.052 * i
                    add(nm, lathe([(rr * 0.25, zc - 0.024), (rr, zc - 0.02), (rr * 1.04, zc), (rr, zc + 0.02), (rr * 0.25, zc + 0.024),
                                   (rr * 0.25, zc - 0.024)], 24, (xa + 0.18, SWY0 + 0.25)), mm)
                add(nm, ellipsoid((xa + 0.48, SWY0 + 0.25, zb + 0.11), (0.11, 0.11, 0.11), 16), 'toy_blue')
            elif (row, c) == (1, 2):      # a wooden house and blocks
                hx = xa + 0.20
                add(nm, rbox((hx, SWY0 + 0.26, zb + 0.11), (0.24, 0.20, 0.22), 0.01, 2), 'white_gl')
                P = np.array([[[-0.14, -0.11, 0.22], [0.14, -0.11, 0.22], [0.0, -0.11, 0.36]], [[0.14, 0.11, 0.22], [-0.14, 0.11, 0.22], [0.0, 0.11, 0.36]],
                              [[-0.14, -0.11, 0.22], [0.0, -0.11, 0.36], [0.0, 0.11, 0.36]], [[-0.14, -0.11, 0.22], [0.0, 0.11, 0.36], [-0.14, 0.11, 0.22]],
                              [[0.14, -0.11, 0.22], [0.14, 0.11, 0.22], [0.0, 0.11, 0.36]], [[0.14, -0.11, 0.22], [0.0, 0.11, 0.36], [0.0, -0.11, 0.36]]])
                Nn = []
                for tri in P:
                    nn = np.cross(tri[1] - tri[0], tri[2] - tri[0]); nn /= np.linalg.norm(nn)
                    Nn.append([nn] * 3)
                add(nm, xform((P, np.array(Nn)), T(hx, SWY0 + 0.26, zb)), 'toy_red')
                for i, (mm, dx, dz) in enumerate((('toy_yel', 0.40, 0), ('toy_teal', 0.52, 0), ('toy_blue', 0.46, 0.10))):
                    add(nm, rbox((xa + dx, SWY0 + 0.22, zb + dz + 0.05), (0.10, 0.10, 0.10), 0.008, 2), mm)
            else:                         # a knitted bear-ish plush and a drum
                bx = xa + 0.20
                add(nm, ellipsoid((bx, SWY0 + 0.26, zb + 0.13), (0.11, 0.09, 0.13), 14), 'knit_w')
                add(nm, ellipsoid((bx, SWY0 + 0.26, zb + 0.31), (0.085, 0.08, 0.08), 14), 'knit_w')
                for s_ in (-1, 1):
                    add(nm, ellipsoid((bx + s_ * 0.06, SWY0 + 0.26, zb + 0.385), (0.03, 0.02, 0.03), 8), 'knit_w')
                add(nm, ellipsoid((bx, SWY0 + 0.18, zb + 0.30), (0.03, 0.02, 0.022), 8), 'knit_c')
                add(nm, lathe(rprof(0.12, zb, zb + 0.16, 0.01, 2), 24, (xa + 0.50, SWY0 + 0.26)), 'toy_red')
                add(nm, lathe(rprof(0.123, zb + 0.155, zb + 0.17, 0.004, 1), 24, (xa + 0.50, SWY0 + 0.26)), 'white_gl')
        n_items += 1


def build_loft(rng):
    d = 'deck'
    add(d, box(0.0, DKY, DKZ - 0.08, W, D - 0.0005, DKZ), 'oak_x')
    add(d, box(0.0, DKY - 0.022, DKZ - 0.12, W, DKY - 0.0005, DKZ), 'oak_x')            # fascia
    add(d, box(0.0, SWY0 - 0.30, DKZ - 0.0805, W, SWY0 - 0.27, DKZ - 0.083), 'led_strip')   # under-deck LED line
    # rails (gap x 1.45-2.05 at the landing)
    for nm, xa, xb in (('rail_w', 0.06, 1.45), ('rail_e', 2.05, 3.74)):
        add(nm, box(xa, DKY + 0.012, DKZ + 0.52, xb, DKY + 0.052, DKZ + 0.56), 'white_cab')
        n = max(2, int(round((xb - xa) / 0.16)) + 1)
        for j in range(n):
            x = xa + 0.015 + (xb - xa - 0.03) * j / (n - 1)
            add(nm, box(x - 0.012, DKY + 0.020, DKZ + 0.0005, x + 0.012, DKY + 0.044, DKZ + 0.5195), 'white_cab')
        for j in range(n - 1):                                          # string lights on the rail top
            x = xa + 0.015 + (xb - xa - 0.03) * (j + 0.5) / (n - 1)
            add(f'{nm}_lo', ellipsoid((x, DKY + 0.032, DKZ + 0.575), (0.012, 0.012, 0.016), 8), 'bulb_off')
            add(f'{nm}_ln', ellipsoid((x, DKY + 0.032, DKZ + 0.575), (0.012, 0.012, 0.016), 8), 'bulb_on')
    # den
    add('pad', rbox((2.72, 3.80, DKZ + 0.05), (1.34, 0.70, 0.10), 0.04, 3), 'pad')
    pillow('cush0', (2.32, 4.06, DKZ + 0.27), (0.48, 0.16, 0.36), 0.25, 'cran', yaw=math.pi)
    pillow('cush1', (2.86, 4.06, DKZ + 0.27), (0.48, 0.16, 0.36), 0.25, 'cush_w', yaw=math.pi)
    pillow('cush2', (3.28, 3.98, DKZ + 0.25), (0.40, 0.14, 0.30), 0.30, 'cran', yaw=math.pi - 0.3)
    # reading lamp
    lx, ly = 3.58, 3.98
    add('lamp', lathe(rprof(0.11, DKZ + 0.0005, DKZ + 0.02, 0.006, 2), 24, (lx, ly)), 'steel')
    add('lamp', lathe(rprof(0.012, DKZ + 0.02, DKZ + 0.96, 0.004, 2), 10, (lx, ly)), 'steel')
    for nm, m in (('lamp_sh', 'shade'), ('lamp_on', 'shade_on')):
        add(nm, lathe([(0.0, DKZ + 0.96), (0.15, DKZ + 0.96), (0.11, DKZ + 1.16), (0.0, DKZ + 1.16)], 28, (lx, ly)), m)
    # book ledge on the north wall + books, basket
    add('ledge', box(0.30, D - 0.16, DKZ + 0.0005, 1.62, D - 0.0005, DKZ + 0.03), 'oak_x')
    books_row('dbooks', 0.34, 1.20, D - 0.15, DKZ + 0.03, rng, hmax=0.26, depth=0.13)
    add('dbooks', rbox((1.40, D - 0.09, DKZ + 0.03 + 0.06), (0.24, 0.17, 0.12), 0.004, 2), 'book6')
    add('basket', lathe([(0.0, DKZ + 0.0005), (0.14, DKZ + 0.0005), (0.16, DKZ + 0.22), (0.150, DKZ + 0.22), (0.13, DKZ + 0.015),
                         (0.0, DKZ + 0.015)], 24, (1.60, 3.80)), 'basket')
    add('basket', rbox((1.60, 3.80, DKZ + 0.25), (0.22, 0.18, 0.10), 0.02, 3), 'knit_b')


def build_room_pieces(rng):
    # rug
    add('rug', lathe(rprof(RUG_R, 0.0003, 0.010, 0.004, 2), 56, RUG_C), 'rug')
    # bench on the west wall: carcass, 3 drawers, pad, cushions
    b = 'bench'
    add(b, box(0.0005, 1.20, 0.06, 0.50, 3.10, 0.08), 'white_cab')
    add(b, box(0.02, 1.22, 0.0, 0.46, 3.08, 0.06), 'plinth')
    add(b, box(0.0005, 1.20, 0.40, 0.52, 3.10, 0.42), 'white_cab')
    add(b, box(0.0005, 1.20, 0.0805, 0.50, 1.218, 0.3995), 'white_cab')
    add(b, box(0.0005, 3.082, 0.0805, 0.50, 3.10, 0.3995), 'white_cab')
    for j in range(2):
        y = 1.20 + 1.90 * (j + 1) / 3
        add(b, box(0.0005, y - 0.009, 0.0805, 0.50, y + 0.009, 0.3995), 'white_cab')
    for j in range(3):
        ya, yb = 1.20 + 1.90 * j / 3 + 0.012, 1.20 + 1.90 * (j + 1) / 3 - 0.012
        nm = f'bdr{j}'
        add(nm, rbox((0.511, (ya + yb) / 2, 0.24), (0.018, yb - ya, 0.30), 0.004, 2), 'oak_y')
        add(nm, box(0.52, (ya + yb) / 2 - 0.10, 0.355, 0.525, (ya + yb) / 2 + 0.10, 0.365), 'steel')
        add(nm, box(0.06, ya + 0.02, 0.10, 0.50, yb - 0.02, 0.115), 'white_in')
        if j < 2:
            for i in range(3):
                mm = ('knit_w', 'knit_b', 'knit_c')[(i + j) % 3]
                add(f'bdc{j}', rbox((0.27, ya + 0.12 + 0.17 * i, 0.155), (0.30, 0.15, 0.08), 0.03, 3), mm)
                add(f'bdc{j}', rbox((0.27, ya + 0.12 + 0.17 * i, 0.235), (0.30, 0.15, 0.08), 0.03, 3), ('knit_c', 'knit_w', 'knit_b')[(i + j) % 3])
    add('bpad', rbox((0.27, 2.15, 0.465), (0.50, 1.86, 0.09), 0.035, 3), 'cush_g')
    pillow('bcush0', (0.10, 1.62, 0.70), (0.42, 0.14, 0.34), -0.25, 'cush_w', yaw=-math.pi / 2)
    pillow('bcush1', (0.10, 2.70, 0.70), (0.42, 0.14, 0.34), -0.25, 'knit_b', yaw=-math.pi / 2)
    # gifts under the tree (SE quadrant)
    gift('gift0', (2.91, 1.75, 0.0105), (0.34, 0.30, 0.24), 'paper_w', 'ribbon_c', yaw=0.3)
    gift('gift1', (3.23, 1.93, 0.0105), (0.24, 0.22, 0.17), 'paper_c', 'ribbon_w', yaw=-0.2)
    gift('gift2', (2.81, 2.03, 0.0105), (0.20, 0.20, 0.14), 'paper_b', 'ribbon_w', yaw=0.6)


KID = None


def build():
    rk.reset()
    materials()
    rng = np.random.default_rng(17)
    build_shell()
    build_tree()
    build_storage(rng)
    build_loft(rng)
    build_room_pieces(rng)
    global KID
    KID = fg.figure('kid', 'child', pose='stand', at=(1.20, 0.90, 0.0), mat='fig_child_t')


# ------------------------------------------------------------------------------------------- camera
def P(x, y, z, yaw, pitch):
    return dict(pos=(x, y, z), yaw=yaw, pitch=pitch)


def LA(pos, tgt):
    dx, dy, dz = (tgt[i] - pos[i] for i in range(3))
    return P(*pos, math.degrees(math.atan2(dx, dy)), math.degrees(math.atan2(dz, math.hypot(dx, dy))))


F1 = LA((2.45, 1.10, 1.15), (1.90, 2.52, 0.60))
ST = dict(
    S1=(F1, LA((2.30, 1.20, 1.75), (1.90, 2.52, 1.30))),
    S2=(LA((1.05, 0.75, 1.30), (1.90, 2.50, 1.10)), LA((1.15, 0.85, 2.45), (1.90, 2.55, 2.30))),
    S3=(LA((3.45, 0.25, 2.30), (1.50, 2.90, 1.00)), LA((3.55, 1.10, 2.10), (2.30, 3.60, 1.30))),
    S4=(LA((3.05, 2.30, 1.55), (3.05, 3.60, 1.45)), LA((2.95, 2.65, 1.50), (2.85, 3.60, 1.45))),
    S4b=(LA((3.20, 2.70, 1.15), (2.00, 3.75, 0.25)), LA((2.45, 2.72, 1.15), (1.00, 3.75, 0.25))),
    S5=(LA((3.20, 1.60, 3.10), (2.30, 3.70, 2.50)), LA((2.95, 2.70, 3.95), (2.45, 3.85, 2.50))),
    S5b=(LA((1.85, 1.55, 1.30), (0.00, 0.65, 0.95)), LA((1.95, 1.75, 1.40), (0.20, 0.75, 0.95))),
    S6=(LA((0.15, 0.25, 1.70), (2.20, 2.20, 1.30)), LA((0.22, 0.25, 1.85), (2.20, 2.25, 1.35))),
    S7=(LA((1.00, 0.20, 2.10), (2.15, 2.45, 1.20)), LA((0.60, 0.60, 2.20), (2.10, 2.50, 1.35))),
    S8=(LA((0.45, 1.75, 1.10), (1.60, 1.20, 0.90)), LA((0.50, 0.90, 1.75), (1.95, 2.75, 2.25))),
    S9=(LA((0.50, 0.90, 3.05), (2.45, 3.30, 2.10)), LA((0.70, 1.10, 2.95), (2.45, 3.30, 2.00))),
    S10=(LA((0.85, 0.30, 2.30), (1.90, 2.50, 1.30)), F1),
)
ST_VFOV = {}
HOLDS_T = [(0.00, 1.55, 'S1'), (1.75, 3.40, 'S2'), (3.60, 5.60, 'S3'), (5.75, 6.35, 'S4'), (6.45, 7.60, 'S4b'), (7.75, 9.05, 'S5'), (9.13, 9.55, 'S5b'),
           (9.65, 10.60, 'S6'), (10.68, 12.55, 'S7'), (12.70, 15.35, 'S8'), (15.45, 16.25, 'S9'), (16.35, 18.40, 'S10')]


def make_camera():
    if os.environ.get('ROOM_ST'):
        names = os.environ['ROOM_ST'].split(',')
        end = os.environ.get('ROOM_END') == '1'
        sts = [(ST[n][1], ST[n][0]) if end else ST[n] for n in names]
        holds = [(k, k + 1, s) for k, s in enumerate(sts)]
        cam = hold_camera(holds, 85.0, rest=True)
        return lambda t: dict(cam(t), vfov=ST_VFOV.get(names[min(len(names) - 1, int(t))], 85.0))
    if REST:
        holds = [(t0, t1, ST[n]) for t0, t1, n in HOLDS_T]
        cam = hold_camera(holds, 85.0, rest=True)
        return lambda t: dict(cam(t), vfov=85.0)
    holds = [(t0, t1, ST[n]) for t0, t1, n in HOLDS_T]
    cam = hold_camera(holds, 85.0, lift=2.0, final_lift=0.0)
    return lambda t: dict(cam(t), vfov=85.0)


camera = make_camera()


# ------------------------------------------------------------------------------------------- lights
LSKY = (4.6, 4.8, 5.2)
LSUN = (52000.0, 48000.0, 41000.0)
LFILL = (1.5, 1.5, 1.5)
LTOP = (0.45, 0.45, 0.46)
LHALL = (2.4, 2.4, 2.4)
LDECK = (9.0, 9.0, 8.8)
LDEN = (3.0, 3.0, 3.0)
LLAMP = (300.0, 275.0, 235.0)
LSTAR = (230.0, 210.0, 170.0)
LBULB = (15.0, 13.5, 10.5)
T_STAR, T_BULB0, T_LAMP, T_STR = 15.45, 15.50, 16.05, 16.10


def lstate(t):
    if REST:
        lit = 1.0 if os.environ.get('ROOM_LIT', '0') == '1' else 0.0
        return dict(star=lit, lamp=lit, bulbs=11 * lit)
    return dict(star=float(t >= T_STAR), lamp=float(t >= T_LAMP),
                bulbs=sum(1 for k in range(M.NB) if t >= T_BULB0 + 0.05 * k))


def lights(mats4, vis):
    t = float(mats4['clock'][0, 3]) if 'clock' in mats4 else 0.0
    s = lstate(t)

    def k(L, f):
        return tuple(v * f for v in L)
    wy0, wy1, wz0, wz1 = WIN
    Ls = []
    Ls.append(rect_light((W + 0.115, wy0, wz0), (0, 0, wz1 - wz0), (0, wy1 - wy0, 0), LSKY, always=1))      # 0 sky (-x)
    sc = np.array([W + 0.6, (wy0 + wy1) / 2 - 0.3, 2.6]) - SUN_DIR * 3.0
    Ls.append(spot_rect(tuple(sc), tuple(SUN_DIR), 0.06, LSUN, 0.0))                                       # 1 sun
    Ls.append(rect_light((0.3, 0.01, 0.4), (0, 0, 2.6), (3.2, 0, 0), LFILL, always=1))                      # 2 south fill (+y)
    Ls.append(rect_light((0.4, 0.4, H - 0.02), (0, 3.2, 0), (3.0, 0, 0), LTOP))                             # 3 ceiling bounce (down)
    Ls.append(rect_light((-1.5, -0.3, 2.55), (0, 1.9, 0), (1.3, 0, 0), LHALL))                              # 4 hall (down)
    Ls.append(rect_light((0.1, SWY0 - 0.30, DKZ - 0.085), (0, 0.10, 0), (3.6, 0, 0), LDECK))              # 5 under-deck strip (down)
    Ls.append(rect_light((0.2, 3.3, DKZ + 1.45), (0, 0.85, 0), (3.4, 0, 0), LDEN))                          # 6 den fill (down)
    Ls.append(sphere_light((3.58, 3.98, DKZ + 1.04), 0.03, k(LLAMP, s['lamp'])))                           # 7 den lamp
    Ls.append(sphere_light(STAR_C, 0.05, k(LSTAR, s['star'])))                                              # 8 star
    Ls.append(rect_light((PX - 0.5, PY - 0.5, 0.1), (0, 0, 2.2), (1.0, 0, 0), k(LBULB, s['bulbs'] / 11.0)))  # 9 board lights (+y)
    return Ls


BLENDER = dict(
    exposure=-0.60,
    persistent=False,                  # fresh scene data each frame: avoids black-patch frames in long runs
    look='AgX - Medium High Contrast',
    separate=['backdrop', 'studio', 'roundsky'],
    fill_lights=[2, 3, 4, 5, 6, 9],
    wood_scale=(55.0, 1.6),
    bake_rect={'backdrop': (-6.0, 10.0, -3.0, 8.0)},
    bake_px={'backdrop': 0.008, 'floor': 0.0015},
    world=0.05,
)


# ------------------------------------------------------------------------------------------- motion helpers
def rot_pole(ang_deg):
    return about((PX, PY, 0.0), R('z', math.radians(ang_deg)))


def board_M(k, t, rest_p=None):
    """Board transform (rotation about the pole + slide along its length) and the collar transform."""
    if rest_p is not None:
        p, extra = rest_p, 0.0
    else:
        p, extra = M.progress(k, t)
        extra += M.windup(k, t)
    ang, slide = M.pose(k, p, extra)
    Mr = rot_pole(ang)
    a = math.radians(ang)
    return Mr @ T(slide, 0, 0), Mr


def drop_off(t, t1, h, dt=0.14, bounce=0.04):
    """Vertical offset for a piece dropping from h and landing at t1 (None before it appears)."""
    t0 = t1 - dt
    if t < t0:
        return None
    u = (t - t0) / dt
    if u < 1:
        return h * (1 - u * u)
    tau = t - t1
    return bounce * h * math.exp(-tau / 0.07) * abs(math.sin(math.pi * tau / 0.11))


# kid keyframes -------------------------------------------------------------------------------------------
KID_ARRIVE = 9.90
CLIMB_T0, CLIMB_DT = 12.55, 0.20
T_WALK1, T_SIT = 15.80, 16.00
DECK_IN = (1.75, 3.47)
SIT_AT = (2.50, 3.78, 225.0)
PAD_TOP = DKZ + 0.10


def climb_points():
    pts = [(1.20, 0.90, 0.0, 13.0), (1.55, 0.95, 0.0, None), (1.92, 1.05, 0.0, None)]
    for k in range(M.NB):
        x, y = M.tread_point(k, M.WALK_S[k])
        pts.append((x, y, M.ZT[k], None))
    pts.append((DECK_IN[0], DECK_IN[1], DKZ, None))
    out = []
    for i, (x, y, z, yaw) in enumerate(pts):
        if yaw is None:
            px, py = pts[i - 1][0], pts[i - 1][1]
            yaw = math.degrees(math.atan2(x - px, y - py))
        out.append((x, y, z, yaw))
    return out


CLIMB = None


def kid_state(t):
    """(pose, (x, y, yaw), floor, seat, visible) for the child at time t."""
    global CLIMB
    if CLIMB is None:
        CLIMB = climb_points()
    stand = fg.POSES['stand']
    if t < 8.60:
        return stand, (-0.4, 0.7, 90.0), 0.0, None, False
    if t < KID_ARRIVE:
        u = (t - 8.60) / (KID_ARRIVE - 8.60)
        s = smooth(u) * 0.35 + u * 0.65
        x = -0.30 + (1.20 - (-0.30)) * s
        y = 0.70 + (0.90 - 0.70) * s
        dist = 1.51 * s
        amt = min(1.0, u / 0.1, (1 - u) / 0.12)
        return fg.walk_pose(dist / 0.84, amount=max(0.0, amt)), (x, y, 90.0), 0.0, None, True
    if t < 10.00:                                         # turn to face the den
        u = smooth((t - KID_ARRIVE) / 0.10)
        return stand, (1.20, 0.90, 90.0 - 77.0 * u), 0.0, None, True
    reach = dict(fg.POSES['reach_both'], ankle_l=-28, ankle_r=-28)
    slump = dict(stand, spine=10, neck=12, sh_l=6, sh_r=6)
    if t < CLIMB_T0:
        q = fg.track([(9.98, 'stand'), (10.12, reach), (10.48, reach), (10.60, slump), (11.30, slump), (11.70, 'stand')])(t)
        return q, (1.20, 0.90, 13.0), 0.0, None, True
    # climb: step i goes from CLIMB[i] to CLIMB[i+1]
    nsteps = len(CLIMB) - 1
    tc = t - CLIMB_T0
    if tc < nsteps * CLIMB_DT + 0.10:
        i = min(nsteps - 1, int(max(0.0, tc - 0.10) / CLIMB_DT))
        u = c01((tc - 0.10 - i * CLIMB_DT) / CLIMB_DT) if tc >= 0.10 else 0.0
        a, b = CLIMB[i], CLIMB[i + 1]
        e = smooth(u)
        x = a[0] + (b[0] - a[0]) * e
        y = a[1] + (b[1] - a[1]) * e
        z = a[2] + (b[2] - a[2]) * e
        dyaw = (b[3] - a[3] + 180) % 360 - 180
        yaw = a[3] + dyaw * min(1.0, e * 1.5)
        step = fg.POSES['step_up'] if i % 2 == 0 else fg.mirror(fg.POSES['step_up'])
        step = dict(step, sh_l=40 if i % 2 == 0 else 18, sh_r=18 if i % 2 == 0 else 40)
        q = fg.lerp_pose(stand, step, math.sin(math.pi * u) * (1.0 if tc >= 0.10 else 0.0))
        return q, (x, y, yaw), z, None, True
    if t < T_WALK1:                                       # walk across the deck to the den pad
        u = (t - (CLIMB_T0 + nsteps * CLIMB_DT + 0.10)) / (T_WALK1 - (CLIMB_T0 + nsteps * CLIMB_DT + 0.10))
        u = c01(u)
        a = CLIMB[-1]
        x = a[0] + (SIT_AT[0] - a[0]) * smooth(u)
        y = a[1] + (SIT_AT[1] - a[1]) * smooth(u)
        yaw = math.degrees(math.atan2(SIT_AT[0] - a[0], SIT_AT[1] - a[1]))
        return fg.walk_pose(u * 2.2, amount=1.0), (x, y, yaw), DKZ, None, True
    sitq = fg.POSES['sit_floor']
    if t < T_SIT:                                         # turn and drop to sit
        u = smooth((t - T_WALK1) / (T_SIT - T_WALK1))
        yaw0 = math.degrees(math.atan2(SIT_AT[0] - CLIMB[-1][0], SIT_AT[1] - CLIMB[-1][1]))
        dyaw = (SIT_AT[2] - yaw0 + 180) % 360 - 180
        q = fg.lerp_pose(fg.POSES['crouch'], sitq, u) if u > 0.5 else fg.lerp_pose(stand, fg.POSES['crouch'], u * 2)
        if u < 0.999:
            return q, (SIT_AT[0], SIT_AT[1], yaw0 + dyaw * u), DKZ, None, True
    return dict(sitq, neck=18, sh_l=30, sh_r=30, elbow_l=40, elbow_r=40), SIT_AT, None, PAD_TOP + 0.002, True


# ------------------------------------------------------------------------------------------- timelines
def ev(tl, t, name, s=0.5, kind='tick', **kw):
    tl.events.append(dict(t=round(t, 3), name=name, strength=s, kind=kind, **kw))


def rest_timeline():
    tl = Timeline(rk, FPS)
    tl.custom('clock', lambda t: (T(t, 0, 0), False))
    p = float(os.environ.get('ROOM_P', '0'))
    lit = os.environ.get('ROOM_LIT', '0') == '1'
    for k in range(M.NB):
        Mb, Mc = board_M(k, 0.0, rest_p=p)
        for nm in (f'bd{k}', f'blo{k}'):
            tl.custom(nm, lambda t, Mb=Mb: (Mb, True))
        tl.custom(f'bln{k}', lambda t, Mb=Mb: (Mb, lit))
        tl.custom(f'blo{k}', lambda t, Mb=Mb: (Mb, not lit))
        tl.custom(f'col{k}', lambda t, Mc=Mc: (Mc, True))
    for n in range(16):
        k = n // 2
        Mb, _ = board_M(k, 0.0, rest_p=p)
        tl.custom(f'bb{n}', lambda t, Mb=Mb: (Mb, True))
    for nm in ('star_on', 'lamp_on', 'rail_w_ln', 'rail_e_ln'):
        tl.custom(nm, lambda t: (I4, lit))
    for nm in ('star', 'lamp_sh', 'rail_w_lo', 'rail_e_lo'):
        tl.custom(nm, lambda t: (I4, not lit))
    if os.environ.get('ROOM_KID') != '1':
        for nm in KID.pieces:
            tl.custom(nm, lambda t: (I4, False))
    else:
        kt = float(os.environ.get('ROOM_KT', '10.2'))
        q, at, fl, seat, vis = kid_state(kt)
        KID.animate(tl, pose=q, at=at, floor=fl if fl is not None else 0.0, seat=seat)
    return tl


def story_timeline():
    tl = Timeline(rk, FPS)
    tl.custom('clock', lambda t: (T(t, 0, 0), False))

    def appear(name, t_on, t_off=None, base=None):
        def f(t):
            v = t >= t_on and (t_off is None or t < t_off)
            if base is not None:
                Mb, bv = base(t)
                return Mb, v and bv
            return I4, v
        tl.custom(name, f)
        return f

    def drop(name, t1, h=0.3, s=0.4, kind='tick', dt=0.14, base=None, bounce=0.04, **kw):
        def f(t):
            o = drop_off(t, t1, h, dt, bounce)
            if o is None:
                return I4, False
            Mo = T(0, 0, o)
            if base is not None:
                Mb, bv = base(t)
                return Mb @ Mo, bv
            return Mo, True
        tl.custom(name, f)
        ev(tl, t1, name, s, kind, **kw)
        return f

    def fly(name, t1, off, s=0.4, kind='tick', dt=0.18, arc=0.04, base=None):
        off = np.array(off, float)

        def f(t):
            t0 = t1 - dt
            if t < t0:
                return I4, False
            u = (t - t0) / dt
            if u < 1:
                o = (1 - eoc(u)) * off + np.array([0, 0, arc * math.sin(math.pi * u)])
            else:
                tau = t - t1
                o = np.array([0, 0, 0.006 * math.exp(-tau / 0.06) * abs(math.sin(math.pi * tau / 0.10))])
            Mo = T(*o)
            if base is not None:
                Mb, bv = base(t)
                return Mb @ Mo, bv
            return Mo, True
        tl.custom(name, f)
        ev(tl, t1, name, s, kind)
        return f

    def drawer(name, t_open, t_close, off, out=0.20, shut=0.15):
        off = np.array(off, float)

        def f(t):
            k = 0.0
            if t_open <= t < t_close:
                k = eob((t - t_open) / out, 1.2)
            elif t_close <= t < t_close + shut + 0.4:
                k = 1 - smooth((t - t_close) / shut)
                tau = t - t_close - shut
                if tau > 0:
                    k = -0.02 * math.exp(-tau / 0.05) * math.sin(2 * math.pi * tau / 0.12)
            return T(*(off * k)), True
        return f

    # ---------------- the pole (0.02-0.26) and the boards (0.50 + 0.25k)
    def pole_f(t):
        u = t / 0.16
        if u < 1:
            return T(0, 0, 1.30 * (1 - u * u)), True
        tau = t - 0.16
        return T(0, 0, 0.025 * math.exp(-tau / 0.06) * abs(math.sin(math.pi * tau / 0.09))), True
    tl.custom('pole', pole_f)
    ev(tl, 0.16, 'pole_deep', 0.9, 'deep'); ev(tl, 0.16, 'pole_clunk', 0.6, 'clunk')
    TB = [0.25 + 0.25 * k for k in range(M.NB)]

    def board_fn(k, which):
        def f(t):
            o = drop_off(t, TB[k], 0.50, 0.15, 0.05)
            if o is None:
                return I4, False
            Mb, Mc = board_M(k, t)
            return T(0, 0, o) @ (Mb if which == 'b' else Mc), True
        return f
    for k in range(M.NB):
        fb = board_fn(k, 'b')
        tl.custom(f'bd{k}', fb)
        tl.custom(f'col{k}', board_fn(k, 'c'))
        tl.custom(f'blo{k}', lambda t, fb=fb, k=k: (fb(t)[0], fb(t)[1] and t < T_BULB0 + 0.05 * k))
        tl.custom(f'bln{k}', lambda t, fb=fb, k=k: (fb(t)[0], fb(t)[1] and t >= T_BULB0 + 0.05 * k))
        ev(tl, TB[k], f'bd{k}', 0.55, 'clack', f0=170 + 22 * k)
        ev(tl, TB[k], f'bdn{k}', 0.25, 'pluck_step', note=k)
    # star clicks on (3.25), glows at T_STAR
    sf = drop('star', 3.00, 0.35, 0.6, 'tink', dt=0.16)
    tl.custom('star', lambda t: (sf(t)[0], sf(t)[1] and t < T_STAR))
    tl.custom('star_on', lambda t: (I4, t >= T_STAR))
    ev(tl, 3.00, 'star_chime', 0.5, 'chime2')
    # ---------------- floor strips ripple out from the tree (3.45-3.85)
    order = sorted(range(14), key=lambda i: abs((i + 0.5) * W / 14 - PX))
    for j, i in enumerate(order):
        tt = 3.25 + 0.03 * j
        drop(f'fl{i}', tt, 0.18, 0.25 if j % 2 else 0.35, 'tick' if j % 3 else 'clack', dt=0.12)
    # ---------------- storage wall, deck, rails, rug, bench
    drop('sw', 3.95, 1.0, 0.95, 'thud', dt=0.22, bounce=0.02)
    drop('deck', 4.20, 0.70, 0.85, 'thud', dt=0.20, bounce=0.02)
    drop('rail_w', 4.40, 0.35, 0.45, 'tink'); drop('rail_e', 4.46, 0.35, 0.45, 'tink')
    for nm in ('rail_w', 'rail_e'):
        fr = tl.anims[nm]
        tl.custom(f'{nm}_lo', lambda t, fr=fr: (fr(t)[0], fr(t)[1] and t < T_STR))
        tl.custom(f'{nm}_ln', lambda t, fr=fr: (fr(t)[0], fr(t)[1] and t >= T_STR))

    def rug_f(t):
        if t < 5.03:
            return I4, False
        u = c01((t - 5.03) / 0.22)
        s_ = 0.05 + 0.95 * eob(u, 1.0)
        return about((RUG_C[0], RUG_C[1], 0), S(s_, s_, 1.0)), True
    tl.custom('rug', rug_f)
    ev(tl, 5.25, 'rug', 0.5, 'swish')
    fly('bench', 4.08, (0.0, 0.0, 0.9), 0.8, 'thud', dt=0.20)
    # bench drawers: open, contents, close (5.05-5.60)
    bd_f = []
    for j in range(3):
        f = drawer(f'bdr{j}', 5.30 + 0.08 * j, 5.67 + 0.06 * j, (0.38, 0, 0))
        fbn = tl.anims['bench']
        g = (lambda t, f=f, fbn=fbn: (fbn(t)[0] @ f(t)[0], fbn(t)[1]))
        tl.custom(f'bdr{j}', g)
        bd_f.append(g)
        ev(tl, 5.30 + 0.08 * j, f'bdr_o{j}', 0.4, 'zip', len=0.15)
        ev(tl, 5.82 + 0.06 * j, f'bdr_c{j}', 0.45, 'thud')
    for j in range(2):
        drop(f'bdc{j}', 5.50 + 0.06 * j, 0.25, 0.35, 'tick', base=bd_f[j])
    drop('bpad', 5.05, 0.30, 0.45, 'thud')
    drop('bcush0', 5.15, 0.30, 0.3, 'tick'); drop('bcush1', 5.22, 0.30, 0.3, 'tick')
    # ---------------- cubbies (5.45-6.20) and books (6.05-6.30)
    cubs = sorted(CUBBY.keys(), key=lambda rc: (rc[1] if rc[0] != 1 else 4 - rc[1], rc[0]))
    j = 0
    for (row, c) in cubs:
        if CUBBY[(row, c)] == 'books':
            continue
        fly(f'cb{row}{c}', 4.45 + 0.065 * j, (0, -0.45, 0.12), 0.35, 'pip', dt=0.16)
        j += 1
    j = 0
    for (row, c) in sorted(CUBBY.keys()):
        if CUBBY[(row, c)] != 'books':
            continue
        fly(f'cb{row}{c}', 5.85 + 0.09 * j, (0, 0.40, 0), 0.5, 'riffle', dt=0.16, arc=0.0)
        j += 1
    # ---------------- gift drawers (6.30-7.24)
    for c in range(5):
        to, tcl = 6.40 + 0.06 * c, 7.15 + 0.06 * c
        f = drawer(f'gd{c}', to, tcl, (0, -0.42, 0), out=0.22)
        base = (lambda t, f=f, c=c: (f(t)[0] @ tl_anim_sw(t), t >= 3.73))
        tl.custom(f'gd{c}', base)
        ev(tl, to, f'gd_o{c}', 0.4, 'zip', len=0.18)
        ev(tl, tcl + 0.15, f'gd_c{c}', 0.5, 'thud')
        for jj in range(3):
            drop(f'gdg{c}_{jj}', 6.72 + 0.05 * c + 0.03 * jj, 0.30, 0.25, 'tick', base=base)
    # ---------------- baubles land with their boards (0.35-2.19), riding them
    for n in range(16):
        k = n // 2
        tt = 0.25 + 0.25 * k + 0.10 + 0.04 * (n % 2)
        fb = tl.anims[f'bd{k}']
        drop(f'bb{n}', tt, 0.18, 0.25, 'pip', dt=0.10, base=fb)
    # ---------------- den (7.75-8.70)
    drop('pad', 7.75, 0.45, 0.6, 'thud')
    drop('cush0', 7.90, 0.40, 0.35, 'tick'); drop('cush1', 8.00, 0.40, 0.35, 'tick'); drop('cush2', 8.10, 0.40, 0.35, 'tick')
    lf = drop('lamp', 8.22, 0.40, 0.4, 'tink')
    tl.custom('lamp_sh', lambda t: (lf(t)[0], lf(t)[1] and t < T_LAMP))
    tl.custom('lamp_on', lambda t: (lf(t)[0] if t < 8.6 else I4, t >= T_LAMP))
    drop('ledge', 8.30, 0.30, 0.3, 'clack')
    fly('dbooks', 8.40, (0.4, 0, 0), 0.5, 'riffle', dt=0.16, arc=0.0)
    drop('basket', 8.52, 0.35, 0.35, 'tick')
    # ---------------- gifts under the tree (9.05-9.35)
    drop('gift0', 9.68, 0.45, 0.45, 'thud'); drop('gift1', 9.80, 0.45, 0.4, 'tick'); drop('gift2', 9.92, 0.45, 0.4, 'tick')
    # ---------------- the child
    KID.animate(tl, pose=lambda t: kid_state(t)[0], at=lambda t: kid_state(t)[1],
                floor=lambda t: (kid_state(t)[2] or 0.0), seat=lambda t: kid_state(t)[3], visible=lambda t: kid_state(t)[4])
    for i in range(5):
        ev(tl, 8.75 + 0.23 * i, f'step{i}', 0.18, 'tick')
    ev(tl, 10.40, 'bwomp', 0.5, 'bwomp')
    # ---------------- the wow (10.70-12.35) and its sounds
    a0, st, du = M.TWIST
    ev(tl, 10.70, 'creak', 0.5, 'creak', dur=1.6)
    ev(tl, 10.70, 'hum', 0.4, 'hum', dur=1.6)
    for k in range(M.NB):
        ev(tl, a0 + st * k + du, f'tw{k}', 0.45, 'pluck_step', note=k)
        ev(tl, a0 + st * k + du, f'twc{k}', 0.3, 'clack', f0=200 + 20 * k)
    ev(tl, a0 + st * 10 + du, 'tw_clunk', 0.9, 'clunk'); ev(tl, a0 + st * 10 + du, 'tw_deep', 0.6, 'deep')
    for i in range(14):
        ev(tl, CLIMB_T0 + 0.10 + CLIMB_DT * (i + 1), f'cstep{i}', 0.22, 'tick')
    ev(tl, T_SIT, 'flop', 0.45, 'thud')
    # ---------------- lights on
    ev(tl, T_STAR, 'star_glow', 0.7, 'chime')
    for k in range(M.NB):
        ev(tl, T_BULB0 + 0.05 * k, f'bulb{k}', 0.35, 'pluck_step', note=k)
    ev(tl, T_LAMP, 'lamp_on', 0.5, 'chime2')
    # ---------------- untwist (15.85-17.40)
    b0, sb, db = M.UNTWIST
    for k in range(M.NB):
        ev(tl, b0 + sb * (M.NB - 1 - k) + db, f'ut{k}', 0.35, 'pluck_step', note=max(0, 10 - (M.NB - 1 - k)))
    ev(tl, b0 + sb * 10 + db, 'ut_clunk', 0.7, 'clunk')
    return tl


def tl_anim_sw(t):
    o = drop_off(t, 3.95, 1.0, 0.22, 0.02)
    return T(0, 0, o if o is not None else 0.0)


def timeline():
    if REST:
        return rest_timeline()
    return story_timeline()


def music_cfg():
    return {"bpm": 120, "MUSIC": {"drop_at": 0, "chords": [[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62]],
                                  "roots": [45, 41, 43, 40], "pluck_bars": [0, 1], "riser": False,
                                  "hush": [[10.30, 10.70]]}}


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(out, exist_ok=True)
    build()
    rk.write_scene(os.path.join(out, 'scene.bin'))
    json.dump(music_cfg(), open(os.path.join(out, 'music.json'), 'w'))
    dur = (len(os.environ['ROOM_ST'].split(',')) if os.environ.get('ROOM_ST') else len(HOLDS_T)) if REST else DUR
    timeline().export(dur, camera, lights, out)
