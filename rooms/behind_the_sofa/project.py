"""Ten Minutes Behind the Sofa: a bright white living room whose sage sofa's whole backrest folds forward on three steel
hinges onto a warm-lit reading nook behind it. Two kids wreck the room; the parent climbs into the nook with her tea.
No on-screen text. Short only (18.4 s, 460 frames at 25 fps). See PLAN.md for the coordinates and the shot list.

    ROOM_REST=1 python3 ../../pipeline/run.py project.py <workdir> probe 0.5,1.5,...   # finished room, stations
    ROOM_ST=S1,S7 ROOM_REST=1 [ROOM_END=1] ...                                          # chosen stations (start / end poses)
    python3 ../../pipeline/run.py project.py <workdir> preview --size 216x384            # code-renderer preview
    /root/bpyenv/bin/python ../../pipeline/blender_render.py project.py <outdir> --size 720x1280 ...

Units: metres. x = east, y = north, z = up. Room x 0..5.00, y -0.90..4.30, ceiling 2.70.
North storage wall y 3.85-4.30 (10 columns of 0.50). Nook x 1.00-3.50, y 2.95-3.85. Sofa x 1.00-3.50, y 1.95-2.95.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'pipeline'))
import roomkit as rk
from roomkit import (srgb, mat, add, box, lathe, rprof, tube, ellipsoid, rbox, grid_tris, T, S, R, about, xform,
                     wood_mats, rect_light, sphere_light)
from animkit import Timeline, c01, eoc, eob, smooth
from camkit import hold_camera
import figure as fg

REST = os.environ.get('ROOM_REST') == '1'
W, Y0, D, H = 5.00, -0.90, 4.30, 2.70
FPS = 25
DUR = 19.0
CAPTIONS = []
I4 = np.eye(4)

SW_Y = 3.85                         # storage wall front plane
NOOK = (1.00, 3.50, 2.95, 3.85)
BACK_PIV = (2.71, 0.52)             # backrest hinge axis (y, z), along x
BACK_TOP = 1.12
BENCH_Z = 0.12
COLS = [0.5 * k for k in range(11)]
ROWS = [1.00, 1.40, 1.80, 2.20]     # cubby rows (bottom of each), top doors 2.20-2.68


# ------------------------------------------------------------------------------------------- materials
def materials():
    mat('subfloor', tex=3, col=srgb(196, 198, 200), p=(0.08,))
    mat('floor', tex=1, col=srgb(230, 214, 190), col2=srgb(218, 200, 174), rough=0.4, f0=0.04, glossy=True, p=(0.18, 1.6))
    mat('wall', tex=3, col=srgb(242, 242, 240), p=(0.010,))
    mat('ceiling', col=srgb(247, 247, 246))
    mat('studio', col=srgb(236, 236, 236), emis=(0.55, 0.55, 0.56))
    mat('white_cab', col=srgb(241, 241, 239), rough=0.42)
    mat('white_in', col=srgb(236, 236, 234))
    mat('plinth', col=srgb(214, 214, 212))
    wood_mats('oak', srgb(220, 192, 156), seed=3.0)
    wood_mats('oakl', srgb(230, 210, 178), seed=6.0)
    mat('steel', tex=14, col=srgb(206, 208, 212), rough=0.28, metal=1, p=(1,))
    mat('steel_pale', col=srgb(204, 206, 210), rough=0.3, f0=0.06, glossy=True)
    mat('sage', tex=6, col=srgb(150, 170, 148))
    mat('sage_d', tex=6, col=srgb(138, 158, 137))
    mat('knit_grey', tex=5, col=srgb(222, 222, 218), p=(0, 0.014))
    mat('bench', tex=6, col=srgb(160, 182, 206))
    mat('winframe', col=srgb(240, 240, 238), rough=0.4)
    mat('sill', col=srgb(244, 244, 242), rough=0.25, f0=0.04, glossy=True)
    mat('backdrop', tex=9, emis=(1.40, 1.42, 1.48), p=(1.0, 1.0))
    mat('backdrop_w', tex=9, emis=(1.30, 1.32, 1.38), p=(1.0, 1.0))
    mat('sheer', col=srgb(246, 246, 246), rough=0.9)
    mat('hall_floor', col=srgb(232, 230, 226))
    mat('led', col=(0, 0, 0), emis=(7.0, 6.6, 6.0))
    mat('led_off', col=srgb(232, 231, 228))
    mat('shade', col=srgb(246, 244, 240), rough=0.8)
    mat('shade_on', col=srgb(250, 246, 236), emis=(7.0, 6.45, 5.6))
    mat('led_nook', col=(0, 0, 0), emis=(16.0, 14.7, 12.8))
    mat('bulb', col=(0, 0, 0), emis=(12.0, 10.6, 8.6))
    mat('mug', col=srgb(236, 238, 240), rough=0.2, f0=0.05, glossy=True)
    mat('tea', col=srgb(150, 104, 70), rough=0.1, f0=0.04, glossy=True)
    mat('pot', col=srgb(232, 234, 232), rough=0.3, f0=0.05, glossy=True)
    mat('leaf', tex=3, col=srgb(110, 150, 96), p=(0.2,))
    mat('leaf2', tex=3, col=srgb(132, 170, 110), p=(0.2,))
    mat('terra', col=srgb(214, 204, 192), rough=0.7)
    mat('paper', col=srgb(246, 244, 238), rough=0.9)
    # storage colours: muted, varied, no cranberry, no blush pink
    PAL = dict(blue=(150, 176, 206), mint=(164, 204, 184), lilac=(182, 176, 206), coral=(232, 160, 132),
               sky=(170, 206, 230), mustard=(226, 196, 120), sand=(222, 210, 188), teal=(120, 168, 170),
               greyb=(190, 196, 204), white=(240, 240, 238), peach=(238, 190, 150), olive=(176, 184, 128))
    for nm, c in PAL.items():
        mat(f'fb_{nm}', tex=6, col=srgb(*c))                            # fabric boxes (boucle)
        mat(f'pl_{nm}', col=srgb(*c), rough=0.3, f0=0.045, glossy=True)  # plastic toys, book spines
    mat('basket', tex=5, col=srgb(214, 196, 162), p=(2, 0.01))
    for i, c in enumerate(((122, 160, 208), (228, 198, 140), (146, 182, 156), (244, 242, 238), (236, 150, 126))):
        mat(f'rug{i}', tex=6, col=srgb(*c))
    mat('fig_par', col=srgb(176, 170, 164), rough=0.55, f0=0.04)
    mat('fig_ka', col=srgb(150, 178, 214), rough=0.55, f0=0.04)
    mat('fig_kb', col=srgb(236, 206, 128), rough=0.55, f0=0.04)
    mat('hidden', col=srgb(128, 128, 128))


PALN = ['blue', 'mint', 'lilac', 'coral', 'sky', 'mustard', 'sand', 'teal', 'greyb', 'peach', 'olive']


# ------------------------------------------------------------------------------------------- helpers
def disc(inst, c, r, z0, z1, m, n=28):
    add(inst, lathe(rprof(r, z0, z1, min(0.004, (z1 - z0) * 0.45), 3), n, c), m)


def plant(inst, cx, cy, z0, r, h, rng, n=9, pot='terra', leaf=1.0):
    add(inst, lathe([(0, z0), (r * 0.8, z0), (r, z0 + h), (r * 1.06, z0 + h + 0.006), (0, z0 + h + 0.006)], 20, (cx, cy)), pot)
    for k in range(n):
        a = 2 * math.pi * k / n + rng.uniform(-0.25, 0.25)
        lean = rng.uniform(0.3, 0.8)
        L = rng.uniform(0.07, 0.13) * (r / 0.05) * leaf
        c = np.array([cx + math.cos(a) * L * 0.4 * lean, cy + math.sin(a) * L * 0.4 * lean, z0 + h + L * 0.55])
        add(inst, xform(ellipsoid(c, (0.016 * leaf * r / 0.05, 0.016 * leaf * r / 0.05, L * 0.55), 7),
                        about(c, R('z', a) @ R('x', lean * 0.6))), 'leaf' if k % 2 else 'leaf2')


def pillow(inst, c, size, tilt, m, yaw=0.0):
    """Puffy pillow: thick in the middle, pinched along the seam. size = (width, thickness, height); tilt about x, then yaw."""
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
        if sg < 0:
            P = P[:, ::-1]; N = N[:, ::-1]
        M = T(*c) @ R('z', yaw) @ R('x', tilt)
        add(inst, xform((P, N), M), m)


def books(inst, x0, x1, y0, y1, z0, hmax, rng, lean_end=True, depth=None):
    """A row of upright books along x (spines face -y) between x0 and x1."""
    x = x0 + 0.004
    d = depth or (y1 - y0)
    while x < x1 - 0.03:
        w = rng.uniform(0.018, 0.038)
        h = hmax * rng.uniform(0.72, 0.98)
        m = 'pl_' + PALN[int(rng.integers(len(PALN)))] if rng.random() < 0.8 else 'paper'
        add(inst, box(x, y0 + 0.004, z0, min(x + w, x1 - 0.004), y0 + d * rng.uniform(0.75, 0.95), z0 + h), m)
        x += w + 0.002


def books_y(inst, x0, x1, y0, y1, z0, hmax, rng, face='-x'):
    """A row of upright books along y (spines face -x or +x)."""
    y = y0 + 0.004
    while y < y1 - 0.03:
        w = rng.uniform(0.018, 0.038)
        h = hmax * rng.uniform(0.72, 0.98)
        m = 'pl_' + PALN[int(rng.integers(len(PALN)))] if rng.random() < 0.82 else 'paper'
        dep = (x1 - x0) * rng.uniform(0.75, 0.95)
        if face == '-x':
            add(inst, box(x0 + 0.004, y, z0, x0 + dep, min(y + w, y1 - 0.004), z0 + h), m)
        else:
            add(inst, box(x1 - dep, y, z0, x1 - 0.004, min(y + w, y1 - 0.004), z0 + h), m)
        y += w + 0.002


def fabric_box(inst, x0, x1, y0, z0, h, m, dep=0.34):
    """A soft fabric storage box with a darker handle slot on its front."""
    add(inst, rbox(((x0 + x1) / 2, y0 + dep / 2, z0 + h / 2), (x1 - x0, dep, h), 0.02, 3), m)
    add(inst, rbox(((x0 + x1) / 2, y0 - 0.002, z0 + h * 0.72), (0.10, 0.006, 0.03), 0.003, 3), 'plinth')


def toys(inst, cx, cy, z0, rng, n=4, spread=0.16):
    """A small heap of toy blocks and balls."""
    for k in range(n):
        x = cx + rng.uniform(-spread, spread); y = cy + rng.uniform(-0.06, 0.06)
        m = 'pl_' + PALN[int(rng.integers(len(PALN)))]
        if k % 2:
            r = rng.uniform(0.035, 0.05)
            add(inst, ellipsoid((x, y, z0 + r), (r, r, r), 10), m)
        else:
            s = rng.uniform(0.05, 0.07)
            add(inst, rbox((x, y, z0 + s / 2), (s, s, s), 0.008, 3), m)


def mug_mesh(inst, x, y, z, m='mug', r=0.040, h=0.090):
    prof = [(0, z), (r - 0.004, z), (r, z + 0.006), (r, z + h), (r - 0.005, z + h), (r - 0.005, z + 0.012), (0, z + 0.012)]
    add(inst, lathe(prof, 20, (x, y)), m)
    disc(inst, (x, y), r - 0.006, z + h - 0.02, z + h - 0.012, 'tea', n=16)
    pts = [(x + r - 0.002, y, z + h * 0.78), (x + r + 0.026, y, z + h * 0.70), (x + r + 0.026, y, z + h * 0.32),
           (x + r - 0.002, y, z + h * 0.25)]
    add(inst, tube(pts, 0.007, 8), m)


# ------------------------------------------------------------------------------------------- shell
def build_shell():
    r = 'room'
    add(r, box(-0.12, Y0 - 0.12, -0.25, W + 0.12, D + 0.12, -0.012), 'subfloor')
    # floor planks: 10 strips along y, land as part of the room (frame 1 has the floor)
    for k in range(10):
        add('floor', box(0.5 * k + 0.0005, Y0, -0.012, 0.5 * k + 0.4995, SW_Y, 0.0), 'floor')
    # west wall with the doorway (y 0.35-1.25, z 0-2.10) and the window (y 1.65-3.35, z 1.00-2.35)
    for b in (box(-0.12, Y0 - 0.12, -0.012, 0, 0.35, H), box(-0.12, 0.35, 2.10, 0, 1.25, H), box(-0.12, 1.25, -0.012, 0, 1.65, H),
              box(-0.12, 1.65, -0.012, 0, 3.35, 1.00), box(-0.12, 1.65, 2.35, 0, 3.35, H), box(-0.12, 3.35, -0.012, 0, D + 0.12, H)):
        add(r, b, 'wall')
    for b in (box(-0.12, 1.65, 0.985, -0.004, 3.35, 1.00), box(-0.12, 1.65, 2.35, -0.004, 3.35, 2.365),
              box(-0.12, 1.65, 1.00, -0.004, 1.665, 2.35), box(-0.12, 3.335, 1.00, -0.004, 3.35, 2.35)):
        add(r, b, 'sill')
    fx0, fx1 = -0.10, -0.07
    for b in (box(fx0, 1.665, 1.00, fx1, 1.71, 2.35), box(fx0, 3.29, 1.00, fx1, 3.335, 2.35), box(fx0, 1.71, 2.305, fx1, 3.29, 2.35),
              box(fx0, 1.71, 1.00, fx1, 3.29, 1.045), box(fx0, 2.48, 1.045, fx1, 2.52, 2.305)):
        add(r, b, 'winframe')
    add('bd_w', box(-2.45, -3.0, -1.0, -2.40, 7.0, 5.0), 'backdrop_w')
    # door lining and the hall
    for b in (box(0.0005, 0.33, 0, 0.014, 0.35, 2.12), box(0.0005, 1.25, 0, 0.014, 1.27, 2.12), box(0.0005, 0.33, 2.10, 0.014, 1.27, 2.12)):
        add(r, b, 'white_cab')
    add(r, box(-1.60, 0.35, -0.012, -0.12, 1.25, 0.0), 'hall_floor')
    add(r, box(-1.72, 0.23, -0.012, -0.12, 0.35, H), 'wall'); add(r, box(-1.72, 1.25, -0.012, -0.12, 1.37, H), 'wall')
    add(r, box(-1.72, 0.35, -0.012, -1.60, 1.25, H), 'wall'); add(r, box(-1.60, 0.35, H, -0.12, 1.25, H + 0.1), 'ceiling')
    # east wall with the big window (y 0.90-3.30, z 0.45-2.40)
    for b in (box(W, Y0 - 0.12, -0.012, W + 0.12, 0.90, H), box(W, 3.30, -0.012, W + 0.12, D + 0.12, H),
              box(W, 0.90, -0.012, W + 0.12, 3.30, 0.45), box(W, 0.90, 2.40, W + 0.12, 3.30, H)):
        add(r, b, 'wall')
    for b in (box(W + 0.004, 0.90, 0.435, W + 0.12, 3.30, 0.45), box(W + 0.004, 0.90, 2.40, W + 0.12, 3.30, 2.415),
              box(W + 0.004, 0.90, 0.45, W + 0.12, 0.915, 2.40), box(W + 0.004, 3.285, 0.45, W + 0.12, 3.30, 2.40)):
        add(r, b, 'sill')
    fx0, fx1 = W + 0.07, W + 0.10
    for b in (box(fx0, 0.915, 0.45, fx1, 0.96, 2.40), box(fx0, 3.24, 0.45, fx1, 3.285, 2.40), box(fx0, 0.96, 2.355, fx1, 3.24, 2.40),
              box(fx0, 0.96, 0.45, fx1, 3.24, 0.495), box(fx0, 2.08, 0.495, fx1, 2.12, 2.355)):
        add(r, b, 'winframe')
    add('bd_e', box(7.40, -3.0, -1.0, 7.45, 7.0, 5.0), 'backdrop')
    # south wall and north wall (behind the storage wall)
    add(r, box(-0.12, Y0 - 0.12, -0.012, W + 0.12, Y0, H), 'wall')
    add(r, box(-0.12, D, -0.012, W + 0.12, D + 0.12, H), 'wall')
    add('ceil', box(-0.12, Y0 - 0.12, H, W + 0.12, D + 0.12, H + 0.10), 'ceiling')
    # white studio box (swings never see a void)
    S0 = 'studio'
    add(S0, box(-3.0, -3.5, -0.30, 8.0, 7.0, -0.26), 'studio')
    for b in (box(-3.1, -3.5, -0.30, -3.0, 7.0, 6.0), box(8.0, -3.5, -0.30, 8.1, 7.0, 6.0),
              box(-3.1, -3.6, -0.30, 8.1, -3.5, 6.0), box(-3.1, 7.0, -0.30, 8.1, 7.1, 6.0)):
        add(S0, b, 'studio')
    # the clock piece: its transform carries the time to lights()
    add('clock', box(-2.0, -3.3, 5.0, -1.99, -3.29, 5.01), 'hidden')


# ------------------------------------------------------------------------------------------- storage wall
CUBBY = {}      # (col, row) -> piece name of its contents


def build_storage(rng):
    # three carcass thirds (land separately): cols 0-3, 4-6, 7-9
    thirds = [(0, 4), (4, 7), (7, 10)]
    for ti, (c0, c1) in enumerate(thirds):
        inst = f'sw{ti}'
        xa, xb = COLS[c0], COLS[c1]
        add(inst, box(xa + 0.0005, 4.27, 0.08, xb - 0.0005, 4.295, 2.68), 'white_in')           # back
        add(inst, box(xa + 0.0005, 3.88, 0.0, xb - 0.0005, 4.27, 0.08), 'plinth')               # plinth (recessed)
        add(inst, box(xa + 0.0005, 3.85, 2.682, xb - 0.0005, 4.27, 2.698), 'white_cab')          # top
        for c in range(c0, c1 + 1):
            x = COLS[c]
            lo = x - 0.009 if c > c0 else x + 0.001
            hi = x + 0.009 if c < c1 else x - 0.001
            if c == c1 and c1 < 10:
                continue                                                                          # the next third owns it
            lo, hi = max(lo, 0.0005), min(hi, W - 0.0005)
            add(inst, box(lo, 3.85, 0.08, hi, 4.27, 2.682), 'white_cab')                          # divider
        for c in range(c0, c1):
            xa_, xb_ = COLS[c] + 0.0095, COLS[c + 1] - 0.0095
            if c == 0:
                xa_ = 0.0185
            levels = [0.08] + ROWS[1:] + [2.20]
            if 2 <= c <= 6:
                levels = [0.08, 0.42, 0.72, 1.00, 1.40, 1.80, 2.20]
            else:
                levels = [0.08, 0.53, 1.00, 1.40, 1.80, 2.20]
            for z in levels:
                add(inst, box(xa_, 3.85, z - 0.009 if z > 0.08 else 0.08, xb_, 4.27, z + 0.009), 'white_cab')
    # top doors (z 2.21-2.67), oak, one piece per column; col 3 is the flip door
    for c in range(10):
        xa_, xb_ = COLS[c] + 0.012, COLS[c + 1] - 0.012
        add(f'td{c}', box(xa_, 3.828, 2.212, xb_, 3.848, 2.672), 'oak_x')
        add(f'td{c}', box((xa_ + xb_) / 2 - 0.06, 3.818, 2.222, (xa_ + xb_) / 2 + 0.06, 3.828, 2.232), 'steel_pale')
    # lower doors on cols 0, 8, 9 (cols 1 and 7 are behind the end cases: closed panels)
    for c in (0, 8, 9):
        xa_, xb_ = COLS[c] + 0.012, COLS[c + 1] - 0.012
        add(f'ld{c}', box(xa_, 3.828, 0.092, xb_, 3.848, 0.988), 'oak_z')
        px = xb_ - 0.04 if c in (0, 8) else xa_ + 0.03
        add(f'ld{c}', box(px, 3.818, 0.80, px + 0.012, 3.828, 0.95), 'steel_pale')
    for c in (1, 7):
        add(f'sw{0 if c == 1 else 2}', box(COLS[c] + 0.0095, 3.846, 0.085, COLS[c + 1] - 0.0095, 3.85, 0.995), 'white_cab')
    # interiors behind the opening doors: cols 8 and 9 below (games, blankets, toys), col 6 top (stacked bins)
    for c, inst in ((8, 'in8'), (9, 'in9')):
        xa_, xb_ = COLS[c] + 0.03, COLS[c + 1] - 0.03
        for j in range(3):
            m = ['pl_sky', 'pl_coral', 'pl_mint', 'pl_lilac', 'pl_mustard', 'pl_teal'][(c + j) % 6]
            add(inst, box(xa_, 3.92, 0.09 + j * 0.075, xb_, 4.24, 0.09 + j * 0.075 + 0.07), m)
        add(inst, rbox(((xa_ + xb_) / 2, 4.08, 0.33), (xb_ - xa_, 0.30, 0.10), 0.03, 3), 'fb_teal' if c == 8 else 'fb_sand')
        if c == 8:
            add(inst, rbox(((xa_ + xb_) / 2, 4.06, 0.66), (xb_ - xa_, 0.30, 0.22), 0.02, 3), 'basket')
            toys(inst, (xa_ + xb_) / 2, 4.02, 0.74, rng, n=5, spread=0.14)
        else:
            fabric_box(inst, xa_, xb_, 3.90, 0.545, 0.30, 'fb_coral')
    inst = 'in6'
    for j, m in enumerate(('fb_blue', 'fb_mint')):
        fabric_box(inst, 3.03 + j * 0.23, 3.23 + j * 0.23, 3.90, 2.21, 0.20, m, dep=0.32)
    for j, m in enumerate(('fb_lilac', 'fb_peach')):
        fabric_box(inst, 3.03 + j * 0.23, 3.23 + j * 0.23, 3.90, 2.43, 0.20, m, dep=0.32)
    # cubby contents: rows 1.00-1.40, 1.40-1.80, 1.80-2.20 (one piece each)
    kinds = ['box', 'books', 'toys', 'basket', 'books', 'box', 'box2', 'books', 'plant', 'box']
    for ri, z0 in enumerate(ROWS[:3]):
        for c in range(10):
            inst = f'cb{c}_{ri}'
            CUBBY[(c, ri)] = inst
            xa_, xb_ = COLS[c] + 0.03, COLS[c + 1] - 0.03
            zb = z0 + 0.009
            k = kinds[(c + 3 * ri) % len(kinds)]
            col = PALN[(c * 3 + ri * 5) % len(PALN)]
            if k == 'box':
                fabric_box(inst, xa_, xb_, 3.90, zb, 0.30, f'fb_{col}')
            elif k == 'box2':
                fabric_box(inst, xa_, (xa_ + xb_) / 2 - 0.008, 3.90, zb, 0.26, f'fb_{col}')
                fabric_box(inst, (xa_ + xb_) / 2 + 0.008, xb_, 3.90, zb, 0.26, f'fb_{PALN[(c * 3 + ri * 5 + 4) % len(PALN)]}')
            elif k == 'books':
                books(inst, xa_ - 0.015, xb_ + 0.015, 3.90, 4.20, zb, 0.30, rng)
            elif k == 'toys':
                add(inst, rbox(((xa_ + xb_) / 2, 4.06, zb + 0.06), (xb_ - xa_, 0.30, 0.12), 0.02, 3), 'basket')
                toys(inst, (xa_ + xb_) / 2, 4.02, zb + 0.10, rng, n=5, spread=0.13)
            elif k == 'basket':
                add(inst, rbox(((xa_ + xb_) / 2, 4.06, zb + 0.12), (xb_ - xa_, 0.30, 0.24), 0.02, 3), 'basket')
                add(inst, ellipsoid(((xa_ + xb_) / 2 - 0.08, 4.00, zb + 0.26), (0.06, 0.05, 0.05), 10), 'fb_white')
                add(inst, ellipsoid(((xa_ + xb_) / 2 + 0.07, 4.02, zb + 0.27), (0.07, 0.05, 0.05), 10), f'fb_{col}')
            elif k == 'plant':
                plant(inst, (xa_ + xb_) / 2, 4.05, zb, 0.07, 0.12, rng, n=9)
    # the cubby LED line under the 1.00 shelves (glows from 2.35)
    add('cub_led', box(0.03, 3.86, 0.988, W - 0.03, 3.875, 0.990), 'led')


# ------------------------------------------------------------------------------------------- nook
def build_nook(rng):
    # end cases: W x 0.50-1.00 (faces -x), E x 3.50-4.00 (faces +x); y 2.95-3.85; z 0-1.05
    for nm, xa, xb, face in (('endW', 0.50, 1.00, -1), ('endE', 3.50, 4.00, +1)):
        add(nm, box(xa + 0.0005, 2.95, 1.102, xb - 0.0005, 3.845, 1.12), 'oak_y')                 # top
        add(nm, box(xa + 0.0005, 2.95, 0.0, xb - 0.0005, 2.968, 1.102), 'white_cab')              # south side
        add(nm, box(xa + 0.0005, 3.827, 0.0, xb - 0.0005, 3.845, 1.102), 'white_cab')             # north side
        bx = (xb - 0.018, xb - 0.0005) if face < 0 else (xa + 0.0005, xa + 0.018)
        add(nm, box(bx[0], 2.968, 0.0, bx[1], 3.827, 1.102), 'white_cab')                         # back (nook side)
        for z in (0.0, 0.35, 0.69):
            add(nm, box(xa + 0.0005 if face < 0 else xa + 0.0185, 2.968, z, xb - 0.0185 if face < 0 else xb - 0.0005, 3.827,
                        z + 0.018 if z > 0 else 0.03), 'white_cab')
    # books in the end cases (their own pieces: they riffle in)
    for nm, xa, xb, face in (('bkW', 0.52, 0.96, '-x'), ('bkE', 3.54, 3.98, '+x')):
        for z in (0.03, 0.368, 0.708):
            books_y(nm, xa, xb, 2.975, 3.82, z, 0.29, rng, face=face)
    # the nook: bench, back cushions, shelves (part of the storage wall), lamp, tea, plant, books, LED, rug
    add('nk_bench', box(1.06, 2.97, 0.0, 3.44, 3.84, 0.03), 'oak_x')
    add('nk_bench', rbox((2.25, 3.405, 0.075), (2.36, 0.85, 0.09), 0.03, 3), 'bench')
    for k, x in enumerate((1.20, 2.95)):
        pillow('nk_bench', (x, 3.06, 0.36), (0.55, 0.13, 0.40), 0.18, ('fb_sand', 'fb_greyb')[k])
    pillow('nk_bench', (1.75, 3.04, 0.36), (0.50, 0.11, 0.40), 0.20, 'fb_sky')
    # nook-facing shelves (z 0.42 and 0.72) in cols 2-6 are storage-wall boards; contents:
    inst = 'nk_books'
    for c in range(2, 7):
        xa_, xb_ = COLS[c] + 0.02, COLS[c + 1] - 0.02
        books(inst, xa_, xb_, 3.90, 4.22, 0.729, 0.25, rng)
        if c in (2, 4, 6):
            books(inst, xa_, xa_ + 0.22, 3.90, 4.22, 0.429, 0.24, rng)
    # lamp on the 0.42 shelf at x 2.95 (shade glows when lit), tea tray, plant
    add('nk_lamp', lathe(rprof(0.06, 0.429, 0.445, 0.004, 3), 20, (2.95, 4.02)), 'pot')
    add('nk_lamp', tube([(2.95, 4.02, 0.44), (2.95, 4.02, 0.62)], 0.008, 8), 'steel_pale')
    add('nk_shade', lathe([(0.10, 0.60), (0.12, 0.60), (0.085, 0.72), (0.07, 0.72)], 24, (2.95, 4.02)), 'shade_on')
    add('nk_lamp_off', lathe([(0.10, 0.6005), (0.1205, 0.6005), (0.0855, 0.7205), (0.0705, 0.7205)], 24, (2.95, 4.02)), 'shade')
    add('nk_tea', box(2.63, 3.47, 0.122, 3.03, 3.73, 0.137), 'oakl_x')
    add('nk_tea', lathe([(0, 0.135), (0.06, 0.135), (0.075, 0.19), (0.055, 0.23), (0.02, 0.24), (0, 0.24)], 20, (2.75, 3.60)), 'pot')
    mug_mesh('nk_tea', 2.92, 3.58, 0.137, m='pl_sky')
    plant('nk_plant', 1.20, 3.65, 0.122, 0.07, 0.14, rng, n=11)
    books('nk_stack', 3.18, 3.40, 3.44, 3.70, 0.12, 0.05, rng)
    for z in (0.700, 0.400):                                     # warm 4000 K strips under both nook shelves
        add('nk_led', box(COLS[2] + 0.02, 3.862, z - 0.004, COLS[7] - 0.02, 3.885, z), 'led_nook')
    add('nk_led', box(1.08, 3.80, 0.136, 3.42, 3.83, 0.146), 'led_nook')        # a glow line along the back of the daybed


# ------------------------------------------------------------------------------------------- sofa
def build_sofa():
    # base (lands first: the hook): legs, frame, arms, back frame
    b = 'sofa'
    for x in (1.06, 3.44):
        for y in (2.01, 2.89):
            add(b, lathe(rprof(0.022, 0.0, 0.082, 0.004, 3), 14, (x, y)), 'oak_z')
    add(b, rbox((2.25, 2.45, 0.25), (2.48, 0.98, 0.34), 0.04, 3), 'sage')                          # base box z 0.08-0.42
    for xa in (1.00, 3.30):
        add(b, rbox((xa + 0.10, 2.45, 0.38), (0.20, 1.00, 0.60), 0.05, 3), 'sage')                 # arms z 0.08-0.68
    add(b, rbox((2.25, 2.83, 0.47), (2.098, 0.238, 0.098), 0.02, 3), 'sage_d')                   # back frame z 0.42-0.52
    # storage bin inside the base under the west cushion (blankets + plush)
    add('sofa_bin', box(1.24, 2.02, 0.30, 2.21, 2.66, 0.42), 'white_in')
    add('sofa_bin', rbox((1.48, 2.32, 0.38), (0.42, 0.52, 0.08), 0.03, 3), 'fb_blue')
    add('sofa_bin', rbox((1.95, 2.32, 0.38), (0.42, 0.52, 0.08), 0.03, 3), 'fb_mint')
    add('sofa_bin', ellipsoid((1.70, 2.25, 0.44), (0.08, 0.07, 0.06), 10), 'fb_peach')
    # seat cushions (W is a lid hinged at its back edge)
    add('seat_w', rbox((1.725, 2.34, 0.47), (1.04, 0.74, 0.10), 0.035, 3), 'sage')
    add('seat_e', rbox((2.775, 2.34, 0.47), (1.04, 0.74, 0.10), 0.035, 3), 'sage')
    # the backrest: x 1.20-3.30, y 2.71-2.95, z 0.52-1.05, with three steel hinge knuckles at the pivot
    add('back', rbox((2.25, 2.83, 0.82), (2.096, 0.236, 0.598), 0.05, 3), 'sage')
    for x in (1.24, 2.25, 3.26):
        add('back_hinge', tube([(x - 0.035, 2.71, 0.52), (x + 0.035, 2.71, 0.52)], 0.016, 12), 'steel')
        add('back_leaf', box(x - 0.03, 2.712, 0.535, x + 0.03, 2.718, 0.62), 'steel')               # leaf on the backrest
        add('back_hinge', box(x - 0.03, 2.62, 0.522, x + 0.03, 2.70, 0.526), 'steel')               # leaf on the frame
    # throw pillows leaning on the backrest
    pillow('pil1', (1.62, 2.62, 0.76), (0.46, 0.14, 0.44), 0.28, 'fb_blue')
    pillow('pil2', (2.92, 2.62, 0.76), (0.46, 0.14, 0.44), 0.28, 'fb_mustard', yaw=0.05)
    add('throw', rbox((3.12, 2.32, 0.535), (0.34, 0.62, 0.03), 0.012, 3), 'knit_grey')


# ------------------------------------------------------------------------------------------- tables, toy unit, decor
def build_room_pieces(rng):
    # rug in five stripes across x
    xs = np.linspace(0.90, 3.70, 8)
    for k in range(7):
        add('rug', box(xs[k] + 0.0005, 0.45, 0.0, xs[k + 1] - 0.0005, 2.25, 0.010), f'rug{[3, 0, 3, 1, 3, 2, 4][k]}')
    # coffee table x 1.60-2.90, y 0.85-1.35, z 0-0.38: carcass + lift top hinged at y 1.35
    c = 'ctable'
    add(c, box(1.62, 0.87, 0.06, 2.88, 1.33, 0.08), 'oak_x')
    for xa in (1.60, 2.862):
        add(c, box(xa, 0.85, 0.0, xa + 0.038, 1.35, 0.355), 'oak_y')
    add(c, box(1.638, 0.85, 0.0, 2.862, 0.868, 0.355), 'oak_x'); add(c, box(1.638, 1.332, 0.0, 2.862, 1.35, 0.355), 'oak_x')
    add('ct_in', box(1.70, 0.92, 0.08, 2.10, 1.28, 0.16), 'pl_sky'); add('ct_in', box(1.72, 0.94, 0.16, 2.08, 1.26, 0.20), 'pl_coral')
    add('ct_in', rbox((2.45, 1.10, 0.14), (0.62, 0.38, 0.12), 0.03, 3), 'fb_lilac')
    add('ct_lid', box(1.60, 0.85, 0.357, 2.90, 1.35, 0.38), 'oakl_x')
    add('ct_deco', lathe([(0, 0.38), (0.05, 0.38), (0.065, 0.45), (0.03, 0.52), (0.035, 0.55), (0, 0.55)], 20, (2.55, 1.12)), 'pot')
    books('ct_deco', 1.80, 2.10, 1.00, 1.22, 0.38, 0.04, rng)
    # west toy unit x 0.00-0.42, y 1.30-2.80, z 0-0.80: 4 cubbies with fabric bins; a seat cushion on top
    t = 'toyu'
    add(t, box(0.0005, 1.30, 0.0, 0.42, 2.80, 0.04), 'plinth')
    add(t, box(0.0005, 1.30, 0.765, 0.42, 2.80, 0.80), 'white_cab')
    for y in np.linspace(1.30, 2.80, 5):
        add(t, box(0.0005, y - (0.0 if y == 1.30 else 0.009) + (0.0 if y > 1.30 else 0.0), 0.04,
                   0.42, y + (0.018 if y == 1.30 else (0.0 if y == 2.80 else 0.009)) - (0.018 if y == 2.80 else 0.0), 0.765), 'white_cab')
    add(t, box(0.42, 1.30, 0.40, 0.4205, 1.3005, 0.40), 'white_cab')
    add(t, box(0.0005, 1.32, 0.395, 0.42, 2.78, 0.413), 'white_cab')
    ys = np.linspace(1.30, 2.80, 5)
    bin_cols = ['fb_blue', 'fb_mint', 'fb_lilac', 'fb_coral']
    for k in range(4):
        ya, yb = ys[k] + 0.03, ys[k + 1] - 0.03
        for lvl, zb in enumerate((0.045, 0.418)):
            inst = f'bin{k}_{lvl}'
            m = bin_cols[(k + lvl * 2) % 4]
            add(inst, rbox((0.21, (ya + yb) / 2, zb + 0.15), (0.34, yb - ya, 0.30), 0.02, 3), m)
            add(inst, rbox((0.385, (ya + yb) / 2, zb + 0.24), (0.006, 0.10, 0.03), 0.003, 3), 'plinth')
            toys(inst, 0.20, (ya + yb) / 2, zb + 0.30, rng, n=3, spread=0.10)
    add('toyu_cush', rbox((0.21, 2.05, 0.835), (0.40, 1.46, 0.07), 0.03, 3), 'knit_grey')
    plant('toyu_plant', 0.20, 2.62, 0.87, 0.07, 0.12, rng, n=9)
    pillow('toyu_pil', (0.12, 1.62, 1.00), (0.38, 0.12, 0.32), 0.0, 'fb_teal', yaw=math.pi / 2)
    # the coral bin (bin3_0 at y ~2.81) is the one kid A tips; its spilled toys are separate pieces
    for k in range(5):
        add(f'spill{k}', ellipsoid((0.0, 0.0, 0.04), (0.04, 0.04, 0.04), 10) if k % 2 else rbox((0, 0, 0.03), (0.06, 0.06, 0.06), 0.008, 3),
            'pl_' + ['coral', 'sky', 'mustard', 'mint', 'lilac'][k])
    # sheer curtains on the west window, floor lamp, plants
    for k, y0 in enumerate((1.60, 3.05)):
        V = np.zeros((10, 12, 3))
        for i in range(10):
            for j in range(12):
                u, v = i / 9, j / 11
                V[i, j] = (0.08 + 0.012 * math.sin(u * 12 * math.pi), y0 + u * 0.36, 2.45 - 1.38 * v)
        P, N = grid_tris(V)
        add(f'curt{k}', (np.concatenate([P, P[:, ::-1]]), np.concatenate([N, -N[:, ::-1]])), 'sheer')
    add('curt_rail', tube([(0.07, 1.55, 2.46), (0.07, 3.45, 2.46)], 0.010, 8), 'steel_pale')
    fl = 'flamp'
    add(fl, lathe(rprof(0.16, 0.0, 0.025, 0.008, 3), 24, (0.40, -0.50)), 'steel_pale')
    add(fl, tube([(0.40, -0.50, 0.02), (0.40, -0.50, 1.40)], 0.012, 8), 'steel_pale')
    add(fl, lathe([(0.0, 1.38), (0.20, 1.38), (0.16, 1.62), (0.0, 1.62)], 24, (0.40, -0.50)), 'shade')
    add('flamp_bulb', ellipsoid((0.40, -0.50, 1.43), (0.05, 0.05, 0.05), 10), 'bulb')
    plant('plant_tall', 4.62, -0.50, 0.0, 0.16, 0.34, rng, n=18, leaf=1.6)
    plant('plant_sw', 0.25, 3.50, 0.0, 0.12, 0.26, rng, n=14, leaf=1.4)
    plant('plant_top', 4.25, 4.05, 2.20 + 0.009, 0.07, 0.10, rng, n=8)
    # side table + lamp next to the sofa's west end (fills the west of the frame)
    add('stable', lathe(rprof(0.20, 0.50, 0.53, 0.008, 3), 28, (0.70, 2.20)), 'oakl_z')
    add('stable', tube([(0.70, 2.20, 0.0), (0.70, 2.20, 0.50)], 0.02, 10), 'oak_z')
    add('stable', lathe(rprof(0.14, 0.0, 0.02, 0.006, 3), 20, (0.70, 2.20)), 'oak_z')
    mug_mesh('stable', 0.62, 2.14, 0.53, m='pl_mint')
    books('stable', 0.70, 0.86, 2.12, 2.30, 0.53, 0.06, rng)


# ------------------------------------------------------------------------------------------- figures
PAR = KA = KB = None
TOY_A = TOY_B = None


def build():
    rk.reset()
    materials()
    rng = np.random.default_rng(23)
    build_shell()
    build_storage(rng)
    build_nook(rng)
    build_sofa()
    build_room_pieces(rng)
    global PAR, KA, KB
    PAR = fg.figure('par', 'adult', pose='stand', at=(1.2, -0.4, 0.0), mat='fig_par')
    KA = fg.figure('ka', 'child', pose='stand', at=(1.5, -0.4, 0.0), mat='fig_ka')
    KB = fg.figure('kb', 'child', pose='stand', at=(1.8, -0.4, 0.0), mat='fig_kb')
    # hand-held props, built at the origin (they ride a hand)
    mug_mesh('par_mug', 0.0, 0.0, -0.045, m='mug')
    add('par_book', box(-0.11, -0.075, -0.006, 0.11, 0.075, 0.006), 'paper')
    add('par_book', box(-0.112, -0.077, -0.012, 0.112, 0.077, -0.006), 'pl_teal')
    add('ka_toy', rbox((0, 0, 0), (0.06, 0.20, 0.05), 0.02, 3), 'pl_coral')
    add('ka_toy', rbox((0, 0.02, 0), (0.24, 0.05, 0.012), 0.005, 3), 'pl_coral')
    add('kb_toy', ellipsoid((0, 0, 0), (0.07, 0.06, 0.08), 10), 'fb_mint')
    add('kb_toy', ellipsoid((0, 0, 0.09), (0.05, 0.05, 0.05), 10), 'fb_mint')


# ------------------------------------------------------------------------------------------- camera
def P(x, y, z, yaw, pitch):
    return dict(pos=(x, y, z), yaw=yaw, pitch=pitch)


F1 = P(2.25, 0.10, 1.45, 0.0, -13.0)
ST = dict(
    S1=(F1, P(2.25, 0.62, 1.40, 0.0, -16.0)),
    S2=(P(2.00, 0.95, 1.85, 10.0, -4.0), P(3.10, 1.15, 1.78, 14.0, -5.0)),
    S3=(P(1.75, 1.15, 1.30, -62.0, -16.0), P(1.60, 1.95, 1.22, -78.0, -14.0)),
    S4=(P(3.30, 0.95, 1.40, -64.0, -14.0), P(3.15, 1.25, 1.36, -70.0, -12.0)),
    S5=(P(2.95, 0.45, 1.42, -56.0, -6.0), P(2.35, 0.95, 1.45, -58.0, -5.0)),
    S6=(P(2.70, 1.45, 1.95, -6.0, -38.0), P(2.55, 2.05, 2.35, -10.0, -58.0)),
    S6b=(P(3.95, 2.30, 1.30, -80.0, 2.0), P(3.70, 2.55, 1.25, -82.0, -2.0)),
    S7=(P(4.60, 2.95, 1.40, -86.0, -11.0), P(4.30, 2.98, 1.36, -86.0, -10.0)),
    S8=(P(4.20, 0.30, 1.50, -55.0, -20.0), P(4.05, 0.55, 1.45, -50.0, -18.0)),
    S9=(P(2.25, -0.24, 1.48, 0.0, -11.0), F1),
)


def _amp(st, k):
    a, b = st
    return (a, dict(pos=tuple(np.array(a['pos']) + k * (np.array(b['pos']) - np.array(a['pos']))),
                    yaw=a['yaw'] + k * (b['yaw'] - a['yaw']), pitch=a['pitch'] + k * (b['pitch'] - a['pitch'])))


for _n in ('S3', 'S4', 'S8'):
    ST[_n] = _amp(ST[_n], 1.6)
ST_VFOV = dict(S2=78.0, S3=72.0, S5=66.0, S6=78.0, S6b=60.0, S7=66.0, S8=80.0)
HOLDS_T = [(0.00, 2.10, 'S1'), (2.35, 4.25, 'S2'), (4.55, 6.20, 'S3'), (6.50, 8.40, 'S4'), (8.65, 10.60, 'S5'),
           (10.85, 12.55, 'S6'), (12.75, 14.30, 'S6b'), (14.60, 16.10, 'S7'), (16.40, 17.40, 'S8'), (17.65, DUR, 'S9')]


def _vf(t):
    """vfov eased across the swings (a lens change inside a swing never pops)."""
    for i, (t0, t1, n) in enumerate(HOLDS_T):
        if t0 <= t < t1 or i == len(HOLDS_T) - 1:
            if t < t0 and i > 0:
                break
            if t0 <= t < t1 or i == len(HOLDS_T) - 1 and t >= t0:
                return ST_VFOV.get(n, 85.0)
        if i + 1 < len(HOLDS_T) and t1 <= t < HOLDS_T[i + 1][0]:
            a, b = ST_VFOV.get(n, 85.0), ST_VFOV.get(HOLDS_T[i + 1][2], 85.0)
            return a + (b - a) * smooth((t - t1) / (HOLDS_T[i + 1][0] - t1))
    return 85.0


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
        return lambda t: dict(cam(t), vfov=ST_VFOV.get(HOLDS_T[min(len(HOLDS_T) - 1, int(t))][2], 85.0))
    holds = [(t0, t1, ST[n]) for t0, t1, n in HOLDS_T]
    cam = hold_camera(holds, 85.0, lift=2.0, final_lift=0.0)
    return lambda t: dict(cam(t), vfov=_vf(t))


camera = make_camera()


# ------------------------------------------------------------------------------------------- lights
LSKY_E = (7.5, 7.8, 8.4)
LSKY_W = (5.0, 5.2, 5.6)
LSOUTH = (2.2, 2.2, 2.2)
LTOP = (0.5, 0.5, 0.5)
LNOOK = (8.5, 7.7, 6.6)         # 4000 K nook fill (about 2x the room's level at the nook)
LLED = (26.0, 24.0, 21.5)
LCUT = (3.8, 3.7, 3.5)
LNLED = (40.0, 36.8, 32.0)        # nook shelf strips, about 4000 K
T_NOOK = (11.85, 12.00, 12.15)   # fill, shelf LED, lamp
CUT = (14.30, 16.40)             # the east end case is cut away (S7); off-frame at both swaps
T_FLAMP = 17.80


def ramp(t, t0, dt=0.15):
    return c01((t - t0) / dt)


def lstate(t):
    if REST:
        on = 1.0 if os.environ.get('ROOM_LIT', '1') == '1' else 0.0
        return dict(nook=on, nled=on, lamp=on, cub=1.0, cut=1.0 if os.environ.get('ROOM_CUT') == '1' else 0.0, flamp=on)
    return dict(nook=ramp(t, T_NOOK[0]), nled=ramp(t, T_NOOK[1], 0.1), lamp=ramp(t, T_NOOK[2], 0.1), cub=ramp(t, 2.35, 0.2),
                cut=1.0 if CUT[0] <= t < CUT[1] else 0.0, flamp=ramp(t, T_FLAMP, 0.1))


def lights(mats4, vis):
    t = float(mats4['clock'][0, 3]) if 'clock' in mats4 else 0.0
    s = lstate(t)

    def k(L, f):
        return tuple(v * f for v in L)
    Ls = []
    Ls.append(rect_light((W + 0.11, 0.90, 0.45), (0, 0, 1.95), (0, 2.40, 0), LSKY_E, always=1))          # 0 east sky (-x)
    Ls.append(rect_light((-0.11, 1.65, 1.00), (0, 1.70, 0), (0, 0, 1.35), LSKY_W, always=1))             # 1 west sky (+x)
    Ls.append(rect_light((0.2, Y0 + 0.05, 0.3), (0, 0, 2.2), (4.6, 0, 0), LSOUTH))                        # 2 south fill (+y)
    Ls.append(rect_light((0.4, -0.5, H - 0.02), (0, 4.2, 0), (4.2, 0, 0), LTOP))                           # 3 ceiling bounce (-z)
    Ls.append(rect_light((1.10, 3.05, 2.45), (0, 0.70, 0), (2.30, 0, 0), k(LNOOK, s['nook'])))             # 4 nook fill (-z)
    Ls.append(rect_light((COLS[2] + 0.02, 3.87, 0.69), (0, 0.30, 0), (2.46, 0, 0), k(LNLED, s['nled'])))  # 5 nook shelf LED
    Ls.append(sphere_light((2.95, 4.02, 0.66), 0.035, k((40.0, 36.0, 30.0), s['lamp'])))                   # 6 nook lamp
    Ls.append(rect_light((0.03, 3.86, 0.985), (0, 0.30, 0), (W - 0.06, 0, 0), k(LLED, 0.6 * s['cub'])))   # 7 cubby LED line
    Ls.append(rect_light((4.30, 2.90, 0.15), (0, 1.0, 0), (0, 0, 1.3), k(LCUT, s['cut'])))                # 8 cut-away fill (-x)
    Ls.append(sphere_light((0.40, -0.50, 1.43), 0.04, k((22.0, 20.5, 18.0), s['flamp'])))                   # 9 floor lamp
    Ls.append(rect_light((COLS[2] + 0.02, 3.87, 0.39), (0, 0.30, 0), (2.46, 0, 0), k(LNLED, s['nled'])))  # 10 lower nook LED
    return Ls


BLENDER = dict(
    exposure=-0.95,
    persistent=False,
    look='AgX - Medium High Contrast',
    separate=['backdrop', 'backdrop_w', 'studio'],
    translucent={'sheer': 0.6},
    fill_lights=[2, 3, 4, 8],
    wood_scale=(55.0, 1.6),
    bake_rect={'backdrop': (-3.0, 7.0, -1.0, 5.0), 'backdrop_w': (-3.0, 7.0, -1.0, 5.0)},
    bake_px={'backdrop': 0.008, 'backdrop_w': 0.008, 'floor': 0.0015},
    sun=dict(dir=(-0.80, 0.18, -0.57), strength=4.0, color=(1.0, 0.96, 0.90), angle=1.5),
    world=0.05,
)


# ------------------------------------------------------------------------------------------- actors
SF_POSES = dict(
    sf_run=None,
    sf_hold_mug=dict(fg.POSES['stand'], sh_r=30, sh_r_out=6, elbow_r=92, sh_r_rot=-10),
    sf_cheers=dict(fg.POSES['stand'], sh_r=62, sh_r_out=12, elbow_r=128, sh_r_rot=-10, neck=8, spine_side=8, spine=-3),
    sf_push=dict(fg.POSES['stand'], sh_r=30, sh_r_out=6, elbow_r=92, sh_l=82, sh_l_out=4, elbow_l=12, spine=24, hip_l=6, hip_r=6),
    sf_hand_back=dict(fg.POSES['stand'], sh_r=30, sh_r_out=6, elbow_r=92, sh_l=62, sh_l_out=6, elbow_l=20, spine=10),
    sf_arms_up=dict(fg.POSES['stand'], sh_l=150, sh_r=150, sh_l_out=20, sh_r_out=20, elbow_l=20, elbow_r=20, neck=-10),
    sf_throw=dict(fg.POSES['stand'], sh_r=165, sh_l=165, sh_l_out=12, sh_r_out=12, elbow_l=40, elbow_r=40, spine=-8, neck=-12),
    sf_throw2=dict(fg.POSES['stand'], sh_r=60, sh_l=60, sh_l_out=12, sh_r_out=12, elbow_l=10, elbow_r=10, spine=12),
    sf_pull=dict(fg.POSES['stand'], sh_r=70, sh_l=70, elbow_l=30, elbow_r=30, spine=18, hip_l=12, hip_r=12, knee_l=16, knee_r=16),
    sf_lift=dict(fg.POSES['stand'], sh_r=105, sh_l=105, elbow_l=20, elbow_r=20, spine=14, neck=10, sh_l_out=10, sh_r_out=10),
    sf_lift_low=dict(fg.POSES['stand'], sh_r=60, sh_l=60, elbow_l=20, elbow_r=20, spine=42, neck=18, hip_l=26, hip_r=26,
                     knee_l=30, knee_r=30, sh_l_out=10, sh_r_out=10),
    sf_shrug=dict(fg.POSES['stand'], sh_l=28, sh_r=28, sh_l_out=34, sh_r_out=34, sh_l_rot=40, sh_r_rot=40, elbow_l=82,
                  elbow_r=82, neck=10, spine=-2),
    sf_peek=dict(fg.POSES['crouch'], spine=40, neck=-18, sh_l=70, sh_r=70, elbow_l=20, elbow_r=20),
)
SF_POSES['sf_climb1'] = dict(fg.POSES['step_up'], sh_r=30, sh_r_out=6, elbow_r=92, sh_l=40, elbow_l=20, spine=18)
SF_POSES['sf_climb2'] = dict(fg.mirror(fg.POSES['step_up']), sh_r=30, sh_r_out=6, elbow_r=92, sh_l=30, elbow_l=20, spine=14)
SF_POSES['sf_down'] = dict(fg.POSES['stand'], hip_l=40, knee_l=60, hip_r=-10, knee_r=10, sh_r=30, sh_r_out=6, elbow_r=92,
                           sh_l=30, elbow_l=20, spine=10)


def sf_run(phase, amount=1.0):
    """A fast, bouncy kid walk with the arms up (there is no run cycle)."""
    p = fg.walk_pose(phase, 1.15 * amount)
    q = dict(sh_l=140 + 12 * math.sin(2 * math.pi * phase), sh_r=140 - 12 * math.sin(2 * math.pi * phase), sh_l_out=24,
             sh_r_out=24, elbow_l=26, elbow_r=26, spine=-2, neck=-8)
    return fg.lerp_pose(p, dict(p, **q), c01(amount))


def walk_with(upper):
    def g(phase, amount=1.0):
        p = fg.walk_pose(phase, amount)
        p.update(upper)
        return p
    return g


def walk_path(points, t0, t1, fig, end_yaw=None, turn=0.25, gait=fg.walk_pose, stride=None, ramp_=0.25):
    """Walk through points without stopping (polyline with rounded speed ramps). Returns (pose_fn, at_fn)."""
    pts = np.array(points, float)
    if stride is None:
        stride = 0.7 * (fig.p['ankle'] + fig.p['shin'] + fig.p['thigh'])
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    cum = np.concatenate([[0.0], np.cumsum(seg)])
    L = float(cum[-1]); Tt = t1 - t0
    r = min(ramp_, Tt / 2); vmax = L / max(Tt - r, 1e-6)

    def s_of(t):
        tau = c01((t - t0) / Tt) * Tt
        if tau < r:
            return 0.5 * vmax * tau * tau / r
        if tau < Tt - r:
            return 0.5 * vmax * r + vmax * (tau - r)
        return L - 0.5 * vmax * (Tt - tau) ** 2 / r

    def pos(s):
        s = min(max(s, 0.0), L)
        return np.array([np.interp(s, cum, pts[:, 0]), np.interp(s, cum, pts[:, 1])])

    def yaw_at(s):
        a, b = pos(s - 0.12), pos(s + 0.12)
        d = b - a
        if np.linalg.norm(d) < 1e-6:
            d = pts[-1] - pts[0]
        return math.degrees(math.atan2(d[0], d[1]))

    def at_fn(t):
        s = s_of(t)
        p = pos(s)
        yaw = yaw_at(s)
        if end_yaw is not None and t > t1 - turn:
            u = smooth((t - (t1 - turn)) / turn)
            yaw = yaw + ((end_yaw - yaw + 180) % 360 - 180) * u
        return (float(p[0]), float(p[1]), yaw)

    def pose_fn(t):
        s = s_of(t)
        amt = smooth(min(s, L - s) / (0.5 * stride))
        return gait(s / (2 * stride), amt)
    return pose_fn, at_fn


class Actor:
    """A figure's story as ordered segments (poses, walks, turns), plus floor and seat functions."""

    def __init__(self, fig, at, pose='stand'):
        self.fig = fig
        self.at0, self.pose0 = tuple(at), fg.pose_of(pose)
        self.psegs, self.asegs, self.vis = [], [], []
        self.floor_keys = [(0.0, 0.0)]
        self.seat_from = None                     # (t, z): seated from t
        self.bob = None

    def to(self, t0, t1, pose):
        if isinstance(pose, str) and pose in SF_POSES:
            pose = SF_POSES[pose]
        self.psegs.append(('to', t0, t1, pose if callable(pose) else fg.pose_of(pose)))
        return self

    def fn(self, t0, t1, pose_fn, blend=0.12):
        self.psegs.append(('fn', t0, t1, pose_fn, blend))
        return self

    def walk(self, points, t0, t1, **kw):
        pf, af = walk_path(points, t0, t1, self.fig, **kw)
        self.psegs.append(('fn', t0, t1, pf, 0.10))
        self.asegs.append(('fn', t0, t1, af))
        return self

    def move(self, t0, t1, a, b, ease=smooth):
        """Glide the root from a to b (x, y, yaw) without a gait (climbing, hopping)."""
        a, b = np.array(a, float), np.array(b, float)

        def f(t):
            u = ease(c01((t - t0) / (t1 - t0)))
            dy = (b[2] - a[2] + 180) % 360 - 180
            return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + dy * u)
        self.asegs.append(('fn', t0, t1, f))
        return self

    def turn(self, t0, t1, yaw):
        self.asegs.append(('turn', t0, t1, yaw))
        return self

    def put(self, t, at):
        self.asegs.append(('put', t, t, tuple(at)))
        return self

    def show(self, t0, t1):
        self.vis.append((t0, t1))
        return self

    def floor(self, keys):
        """keys = [(t, z), ...]: the support height, eased between keys."""
        self.floor_keys = sorted(keys)
        return self

    def pose(self, t):
        cur = self.pose0
        for sg in sorted(self.psegs, key=lambda s: s[1]):
            kind, t0, t1 = sg[:3]
            if t < t0:
                return cur
            if kind == 'to':
                tgt = sg[3](t) if callable(sg[3]) else sg[3]
                if t < t1:
                    return fg.lerp_pose(cur, tgt, smooth((t - t0) / max(t1 - t0, 1e-6)))
                cur = sg[3](t1) if callable(sg[3]) else tgt
            else:
                f, blend = sg[3], sg[4]
                if t < t1:
                    g = f(t)
                    if t - t0 < blend:
                        return fg.lerp_pose(cur, g, smooth((t - t0) / blend))
                    return g
                cur = f(t1)
        return cur

    def at(self, t):
        x, y, yaw = self.at0
        for sg in sorted(self.asegs, key=lambda s: s[1]):
            kind, t0, t1 = sg[:3]
            if t < t0:
                break
            if kind == 'put':
                x, y, yaw = sg[3]
            elif kind == 'turn':
                dy = (sg[3] - yaw + 180) % 360 - 180
                if t < t1:
                    return (x, y, yaw + dy * smooth((t - t0) / (t1 - t0)))
                yaw = yaw + dy
            else:
                if t < t1:
                    return sg[3](t)
                x, y, yaw = sg[3](t1)
        return (x, y, yaw)

    def floor_z(self, t):
        ks = self.floor_keys
        if t <= ks[0][0]:
            z = ks[0][1]
        else:
            z = ks[-1][1]
            for (t0, z0), (t1, z1) in zip(ks, ks[1:]):
                if t0 <= t < t1:
                    z = z0 + (z1 - z0) * smooth((t - t0) / max(t1 - t0, 1e-6))
                    break
        if self.bob:
            for t0, t1, amp, hz in self.bob:
                if t0 <= t < t1:
                    z += amp * abs(math.sin(math.pi * hz * (t - t0)))
        return z

    def seat(self, t):
        if self.seat_from and t >= self.seat_from[0]:
            return self.seat_from[1]
        return None

    def visible(self, t):
        return any(a <= t < b for a, b in self.vis)

    def root(self, t):
        return self.fig.root(self.pose(t), self.at(t), self.floor_z(t), self.seat(t))

    def animate(self, tl):
        self.fig.animate(tl, pose=self.pose, at=self.at, floor=self.floor_z, seat=self.seat, visible=self.visible)

    def hand(self, t, side='r', ahead=0.06):
        q = self.pose(t)
        Ms = self.fig.fk(q, self.root(t))
        return Ms[f'farm_{side}'], (Ms[f'farm_{side}'] @ np.array([0, 0.0, -self.fig.p['fore'] - ahead, 1.0]))[:3]


# ------------------------------------------------------------------------------------------- timeline helpers
FOLD = (11.25, 12.50)   # the wow: the backrest folds forward
CLOSE = (13.90, 14.28)


def back_ang(t):
    """Backrest angle (deg forward). Opens over 1.3 s (slow start, heavy landing, 2 deg settle); closes 0.38 s."""
    if REST:
        return float(os.environ.get('ROOM_BACK', '0'))
    if t < FOLD[0]:
        return 0.0
    if t < FOLD[1]:
        u = (t - FOLD[0]) / (FOLD[1] - FOLD[0])
        return 90.0 * (0.5 * (1 - math.cos(math.pi * u))) ** 1.1
    if t < CLOSE[0]:
        tau = t - FOLD[1]
        return 90.0 - 2.5 * math.exp(-tau / 0.08) * abs(math.sin(math.pi * tau / 0.12))
    if t < CLOSE[1]:
        return 90.0 * (1 - smooth((t - CLOSE[0]) / (CLOSE[1] - CLOSE[0])))
    tau = t - CLOSE[1]
    return -0.8 * math.exp(-tau / 0.06) * abs(math.sin(math.pi * tau / 0.10)) if tau < 0.3 else 0.0


def back_M(t):
    return about((0.0, BACK_PIV[0], BACK_PIV[1]), R('x', math.radians(back_ang(t))))


def open_close(t, to, tc, a, out=0.22, shut=0.16, k=1.1):
    if t < to:
        return 0.0
    if t < tc:
        return a * eob((t - to) / out, k)
    u = (t - tc) / shut
    if u < 1:
        return a * (1 - u * u)
    tau = t - tc - shut
    return -math.copysign(1.5, a) * math.exp(-tau / 0.05) * abs(math.sin(math.pi * tau / 0.08)) if tau < 0.3 else 0.0


def hop_path(a, b, u, arc):
    u = c01(u)
    return a + (b - a) * smooth(u) + np.array([0, 0, arc * 4 * u * (1 - u)])


def bounce(tau, amp=0.012):
    return amp * math.exp(-tau / 0.06) * abs(math.sin(math.pi * tau / 0.10)) if tau > 0 else 0.0


def fly_in(tl, name, t1, off, dt=0.22, s=0.4, kind='pip', arc=0.04, ev=True, **kw):
    """Arrives from an offset (toward the camera) with a small hop and a settle; hidden before."""
    off = np.array(off, float)
    t0 = t1 - dt

    def f(t):
        if t < t0:
            return I4, False
        u = (t - t0) / dt
        if u < 1:
            o = (1 - eoc(u)) * off + np.array([0, 0, arc * math.sin(math.pi * u)])
            return T(*o), True
        return T(0, 0, bounce(t - t1, 0.008)), True
    tl.custom(name, f)
    if ev:
        tl.events.append(dict(t=round(t1, 3), name=name, strength=s, kind=kind, **kw))
    return f


# ------------------------------------------------------------------------------------------- the story
ACT = {}


def story_timeline():
    tl = Timeline(rk, FPS)

    def ev(t, name, s=0.5, kind='tick', **kw):
        tl.events.append(dict(t=round(t, 3), name=name, strength=s, kind=kind, **kw))

    tl.custom('clock', lambda t: (T(t, 0, 0), False))
    # ================= S1: the hook and the big pieces
    sofa_pieces = ['sofa', 'back_hinge']

    def sofa_drop(t):
        t0, t1 = -0.26, 0.30
        if t < t0:
            return I4, False
        u = (t - t0) / (t1 - t0)
        if u < 1:
            return T(0, 0, 1.55 * (1 - u * u)), True
        tau = t - t1
        sq = 1 - 0.05 * math.exp(-tau / 0.06) * abs(math.sin(math.pi * tau / 0.12))
        return about((2.25, 2.45, 0.0), S(1.0 + (1 - sq) * 0.5, 1.0 + (1 - sq) * 0.5, sq)), True
    for nm in sofa_pieces:
        tl.custom(nm, sofa_drop)
    tl.custom('sofa_bin', lambda t: (I4, t >= 1.79))
    ev(0.30, 'sofa_deep', 1.0, 'deep'); ev(0.30, 'sofa_thud', 0.9, 'thud')
    cam1 = np.array(F1['pos'])
    for i, t1 in enumerate((0.55, 0.80, 1.05)):
        tl.from_camera(f'sw{i}', t1 - 0.24, t1, cam1, frac=0.35, strength=0.7)
    for c, t1 in zip(range(10), np.linspace(0.62, 1.12, 10)):
        th = [0, 0, 0, 0, 1, 1, 1, 2, 2, 2][c]
        tl.custom(f'td{c}', lambda t, t1=t1, c=c: (I4, t >= t1 - 0.02) if c != 6 else (td6_M(t), t >= t1 - 0.02))
    tl.custom('ld0', lambda t: (I4, t >= 0.53))
    for c in (8, 9):
        tl.custom(f'ld{c}', lambda t, c=c: (ld_M(c, t), t >= 1.03))
    tl.custom('cub_led', lambda t: (I4, t >= 2.35))
    # rug flies in low from the camera side
    tl.fly('rug', 1.08, 1.30, (0.0, -1.6, 0.25), arc=0.10, strength=0.6, kind='thud')
    ev(1.30, 'rug_sw', 0.3, 'swish')
    # backrest drops onto its hinges, hinge leaves ride it
    def back_fn(t):
        if t < 1.33:
            return I4, False
        if t < 1.55:
            u = (t - 1.33) / 0.22
            return T(0, 0, 0.9 * (1 - u * u)) @ back_M(t), True
        return back_M(t), True
    tl.custom('back', back_fn); tl.custom('back_leaf', back_fn)
    ev(1.55, 'back_clunk', 0.8, 'clunk')
    tl.drop('ctable', 1.62, 1.80, 0.9, strength=0.7, kind='thud')
    tl.custom('ct_in', lambda t: (I4, t >= 1.80))
    tl.custom('ct_lid', lambda t: (ct_lid_M(t), t >= 1.62) if t >= 1.80 else (T(0, 0, 0.9 * (1 - ((t - 1.62) / 0.18) ** 2)), t >= 1.62))
    tl.drop('ct_deco', 2.05, 2.20, 0.4, strength=0.3, kind='pip')
    for nm, t1 in (('seat_w', 1.95), ('seat_e', 2.02)):
        tl.drop(nm, t1 - 0.16, t1, 0.5, strength=0.45, kind='pip') if nm == 'seat_e' else None
    tl.custom('seat_w', lambda t: (seat_w_M(t), t >= 1.79) if t >= 1.95 else (T(0, 0, 0.5 * (1 - ((t - 1.79) / 0.16) ** 2)), t >= 1.79))
    ev(1.95, 'seat_w', 0.45, 'pip')
    tl.drop('throw', 2.12, 2.26, 0.4, strength=0.3, kind='pip')
    # ================= S2: the cubbies fill (row by row, west to east), the door moments
    for ri in range(3):
        base = (2.48, 2.98, 3.50)[ri]
        for c in range(10):
            t1 = base + 0.045 * c
            nm = CUBBY[(c, ri)]
            fly_in(tl, nm, t1, (0.0, -0.55, 0.10), dt=0.20, ev=(c % 3 == 0), s=0.45,
                   kind='pluck_step', note=ri * 2 + c // 3)
        ev(base + 0.02, f'riffle{ri}', 0.35, 'riffle')
    tl.custom('in8', lambda t: (I4, t >= 3.50)); tl.custom('in9', lambda t: (I4, t >= 3.62))
    ev(3.50, 'ld8_open', 0.5, 'swish'); ev(3.62, 'ld9_open', 0.4, 'swish'); ev(3.98, 'ld_slam', 0.7, 'thud')
    tl.custom('in6', lambda t: (I4, t >= 3.96))
    ev(3.96, 'td6_open', 0.4, 'swish'); ev(4.26, 'td6_shut', 0.6, 'clack')
    # ================= S3: the toy unit, bins, curtains, end-case books, plants
    tl.slide('toyu', 4.40, 4.58, (0.0, 0.0, 2.3), back=0.4, strength=0.7, kind='thud')
    for k in range(4):
        for lvl in range(2):
            t1 = 4.98 + 0.12 * k + 0.06 * lvl
            nm = f'bin{k}_{lvl}'
            if (k, lvl) == (3, 0):
                ACT['bin_land'] = t1
                continue
            fly_in(tl, nm, t1, (0.55, 0.0, 0.05), dt=0.20, ev=(lvl == 0), s=0.5, kind='pluck_step', note=k + 2)
    tl.custom('bin3_0', bin_tip_M)
    ev(ACT['bin_land'], 'bin3', 0.5, 'pluck_step', note=6)
    for k in range(5):
        tl.custom(f'spill{k}', lambda t, k=k: spill_M(k, t))
    for k in range(2):
        tl.custom(f'curt{k}', lambda t, k=k: (T(0, 0.25 * (1 - eob(c01((t - 4.62) / 0.2), 1.0)) * (1 if k else -1), 0), t >= 4.62))
    ev(4.82, 'curtains', 0.4, 'swish')
    tl.custom('curt_rail', lambda t: (I4, t >= 4.62))
    tl.drop('toyu_cush', 5.38, 5.55, 0.4, strength=0.4, kind='pip')
    tl.drop('toyu_pil', 5.50, 5.66, 0.35, strength=0.3, kind='pip')
    tl.drop('toyu_plant', 5.60, 5.76, 0.3, strength=0.35, kind='tick')
    for nm, t1 in (('endW', 4.70), ('endE', 4.70)):
        tl.slide(nm, t1 - 0.18, t1, (0.0, 0.0, 1.6), back=0.4, strength=0.5, kind='thud' if nm == 'endW' else 'none')
    fly_in(tl, 'bkW', 5.90, (-0.5, 0, 0.05), dt=0.2, s=0.5, kind='riffle')
    tl.custom('bkE', lambda t: (I4, t >= 5.90))
    tl.drop('stable', 5.95, 6.10, 0.5, strength=0.5, kind='thud')
    tl.drop('flamp', 6.00, 6.18, 1.0, strength=0.6, kind='thud')
    tl.custom('flamp_bulb', lambda t: (I4, t >= T_FLAMP))
    for nm, t1 in (('plant_tall', 6.25), ('plant_sw', 6.22), ('plant_top', 3.92)):
        tl.drop(nm, t1 - 0.16, t1, 0.4, strength=0.3, kind='tick')
    # the nook: invisible until just before the fold (no camera sees in), the shade glows with the lamp
    for nm in ('nk_bench', 'nk_books', 'nk_lamp', 'nk_lamp_off', 'nk_tea', 'nk_plant', 'nk_stack'):
        tl.custom(nm, lambda t: (I4, t >= 10.70))
    tl.custom('nk_lamp_off', lambda t: (I4, 10.70 <= t < T_NOOK[2]))
    tl.custom('nk_shade', lambda t: (I4, t >= T_NOOK[2]))
    tl.custom('nk_led', lambda t: (I4, t >= T_NOOK[1]))
    ev(T_NOOK[0], 'nook_on0', 0.5, 'pluck_step', note=7); ev(T_NOOK[1], 'nook_on1', 0.5, 'pluck_step', note=8)
    ev(T_NOOK[2], 'nook_lamp', 0.6, 'chime')
    # the cut-away: the east end case and its books vanish during S7 (the swing faces away)
    tl.custom('endE', lambda t: (slide_in(t, 4.52, 4.70, 1.6), t >= 4.52 and not (CUT[0] <= t < CUT[1])))
    tl.custom('bkE', lambda t: (I4, t >= 5.90 and not (CUT[0] <= t < CUT[1])))
    # ================= throw pillows (out in the chaos, back at the end), the coral bin
    tl.custom('pil1', lambda t: pillow_M(1, t)); tl.custom('pil2', lambda t: pillow_M(2, t))
    ev(2.20, 'pil1', 0.4, 'pip'); ev(2.30, 'pil2', 0.4, 'pip')
    ev(7.00, 'pil1_out', 0.6, 'boing'); ev(7.20, 'pil2_out', 0.6, 'boing')
    ev(PIL_LAND[1], 'pil1_land', 0.4, 'thud'); ev(PIL_LAND[2], 'pil2_land', 0.4, 'thud')
    ev(PIL_T[1][3], 'pil1_back', 0.45, 'pip'); ev(PIL_T[2][3], 'pil2_back', 0.45, 'pip')
    ev(7.12, 'bin_tip', 0.6, 'bwomp')
    for k in range(5):
        ev(7.22 + 0.05 * k, f'spill{k}', 0.3, 'tick')
        ev(UNSPILL + 0.10 + 0.06 * k, f'unspill{k}', 0.45, 'pluck_step', note=4 + k)
    ev(BIN_BACK + 0.23, 'bin_back', 0.5, 'thud')
    # ================= lids: coffee table (kid A) and the sofa seat (kid B)
    ev(LID_CT[0], 'ct_open', 0.5, 'swish'); ev(LID_CT[1] + 0.20, 'ct_shut', 0.6, 'thud')
    ev(LID_SEAT[0], 'seat_open', 0.5, 'swish'); ev(LID_SEAT[1] + 0.20, 'seat_shut', 0.6, 'thud')
    # ================= the wow
    ev(FOLD[0] + 0.02, 'fold_creak', 0.5, 'creak', dur=FOLD[1] - FOLD[0] - 0.05)
    ev(FOLD[1], 'fold_clunk', 0.9, 'clunk'); ev(FOLD[1], 'fold_deep', 0.6, 'deep')
    ev(CLOSE[1], 'close_clunk', 0.7, 'clunk')
    # ================= the people
    story_people(tl, ev)
    return tl


def slide_in(t, t0, t1, h):
    u = (t - t0) / (t1 - t0)
    return T(0, 0, h * (1 - eob(c01(u), 0.4))) if u < 1 else I4


# lid / door transforms
LID_CT = (16.35, 17.05)
LID_SEAT = (16.45, 17.10)


def td6_M(t):
    a = open_close(t, 3.96, 4.08, -85.0, out=0.14, shut=0.16) if t < 4.6 else 0.0
    return about((0, 3.848, 2.672), R('x', math.radians(a)))


def ld_M(c, t):
    if c == 8:
        a = open_close(t, 3.50, 3.82, 90.0, out=0.16, shut=0.16)
        return about((4.012, 3.848, 0), R('z', -math.radians(a)))
    a = open_close(t, 3.62, 3.82, 90.0, out=0.16, shut=0.16)
    return about((4.988, 3.848, 0), R('z', math.radians(a)))


def ct_lid_M(t):
    a = open_close(t, LID_CT[0], LID_CT[1], -70.0, out=0.24, shut=0.20, k=0.8)
    return about((0, 1.35, 0.38), R('x', math.radians(a)))


def seat_w_M(t):
    a = open_close(t, LID_SEAT[0], LID_SEAT[1], -65.0, out=0.24, shut=0.20, k=0.8)
    return about((0, 2.71, 0.52), R('x', math.radians(a)))


PIL_REST = {1: np.array([1.62, 2.62, 0.76]), 2: np.array([2.92, 2.62, 0.76])}
PIL_FLOOR = {1: np.array([1.05, 0.70, 0.07]), 2: np.array([3.10, 0.55, 0.07])}
PIL_T = {1: (7.00, 7.42, 17.80, 18.05), 2: (7.20, 7.66, 18.00, 18.25)}
UNSPILL = 18.25
BIN_BACK = 18.55
PIL_LAND = {1: 7.42, 2: 7.66}


def pillow_M(k, t):
    tin = {1: (2.04, 2.20), 2: (2.14, 2.30)}[k]
    if t < tin[0]:
        return I4, False
    if t < tin[1]:
        u = (t - tin[0]) / (tin[1] - tin[0])
        return T(0, 0, 0.35 * (1 - u * u)), True
    a, b, c, d = PIL_T[k]
    rest, flo = PIL_REST[k], PIL_FLOOR[k]
    if t < a:
        return T(0, 0, bounce(t - tin[1], 0.01)), True
    if t < b:
        u = (t - a) / (b - a)
        p = hop_path(rest, flo, u, 0.75)
        rot = R('y', 3.2 * u * (1 if k == 1 else -1)) @ R('x', 2.0 * u)
        return T(*(p - rest)) @ about(rest, rot @ R('x', 1.29 * smooth(u))), True
    flat = about(rest, R('x', 1.29))
    if t < c:
        return T(*(flo - rest)) @ T(0, 0, bounce(t - b, 0.03)) @ flat, True
    if t < d:
        u = (t - c) / (d - c)
        p = hop_path(flo, rest, u, 0.6)
        return T(*(p - rest)) @ about(rest, R('x', 1.29 * (1 - smooth(u)))), True
    return T(0, 0, bounce(t - d, 0.012)), True


BIN_C = np.array([0.21, 2.6125, 0.045])       # coral bin (bin3_0) bottom centre


def bin_tip_M(t):
    t1 = ACT.get('bin_land', 5.34)
    if t < t1 - 0.20:
        return I4, False
    if t < t1:
        u = (t - (t1 - 0.20)) / 0.20
        return T(0.55 * (1 - eoc(u)), 0, 0.05 * math.sin(math.pi * u)), True
    # 6.95-7.10: pulled out 0.30 m by kid A; 7.10-7.30 tips forward 95 deg onto its front; 17.25-17.48 rights itself
    pull = 0.30 * smooth((t - 6.95) / 0.15) if t < BIN_BACK else 0.30 * (1 - smooth((t - BIN_BACK) / 0.23))
    if t < 7.10:
        ang = 0.0
    elif t < BIN_BACK:
        ang = 95.0 * eob(c01((t - 7.10) / 0.20), 0.6)
    else:
        ang = 95.0 * (1 - smooth((t - BIN_BACK) / 0.20))
    piv = (0.38 + pull, BIN_C[1], BIN_C[2])
    return T(pull, 0, 0) @ about((0.38, BIN_C[1], BIN_C[2]), R('y', math.radians(ang))), True


SPILL_TO = [(0.85, 2.55), (1.00, 2.90), (0.80, 3.05), (1.15, 2.70), (0.95, 2.30)]


def spill_M(k, t):
    a = np.array([0.40 + 0.30, BIN_C[1] + (k - 2) * 0.05, 0.25])
    b = np.array([SPILL_TO[k][0], SPILL_TO[k][1] - 0.4, 0.0])
    t0, t1 = 7.10 + 0.04 * k, 7.22 + 0.05 * k + 0.12
    r0, r1 = UNSPILL + 0.06 * k, UNSPILL + 0.10 + 0.06 * k
    if t < t0 or t >= r1:
        return I4, False
    if t < t1:
        p = hop_path(a, b, (t - t0) / (t1 - t0), 0.25)
    elif t < r0:
        p = b + np.array([0, 0, bounce(t - t1, 0.04)])
    else:
        p = hop_path(b, a, (t - r0) / (r1 - r0), 0.30)
    return T(*p), True


def story_people(tl, ev):
    # ---------------- kid A (blue): toy unit, bin, south-west, peeks under the sofa (S7), the coffee table (S8), out
    A = Actor(KA, (-0.40, 0.80, 90.0)).show(6.40, 18.40)
    A.walk([(-0.40, 0.80), (0.55, 0.95), (0.80, 2.61)], 6.40, 6.92, gait=sf_run, end_yaw=-90)
    A.to(6.92, 7.05, 'sf_pull').to(7.10, 7.30, 'sf_arms_up')
    A.walk([(0.80, 2.61), (1.30, 1.62), (1.30, 0.55), (2.20, 0.45)], 7.35, 8.30, gait=sf_run)
    A.walk([(2.20, 0.45), (1.60, 0.60), (1.00, 0.70)], 8.40, 9.40, gait=sf_run, end_yaw=40)
    A.to(9.40, 9.60, 'sf_arms_up').to(9.60, 9.90, 'stand')
    A.walk([(1.00, 0.70), (0.55, 1.05)], 10.00, 10.40, gait=sf_run, end_yaw=60)
    A.walk([(0.55, 1.05), (1.30, 1.00), (1.30, 1.62), (2.05, 1.70)], 13.80, 14.60, gait=sf_run, end_yaw=0)
    A.to(14.60, 14.85, 'sf_peek')
    A.to(15.85, 16.00, 'stand')
    A.walk([(2.05, 1.70), (3.05, 1.65), (3.08, 1.10)], 15.95, 16.32, gait=sf_run, end_yaw=-90)
    A.to(16.32, 16.45, 'sf_lift_low').to(16.95, 17.10, 'sf_shrug')
    A.walk([(3.08, 1.10), (3.05, 1.65), (1.00, 1.66), (0.62, 1.12), (-0.40, 0.80)], 17.25, 18.40, gait=sf_run)
    A.animate(tl)
    ACT['A'] = A
    tl.custom('ka_toy', lambda t: plane_M(A, t))
    ev(PLANE[0], 'plane_throw', 0.3, 'swish'); ev(PLANE[1], 'plane_land', 0.5, 'bonk')
    # ---------------- kid B (yellow): pillows, bouncing on the sofa, jumps off, plops onto the sofa (S7), seat lid, out
    B = Actor(KB, (-0.40, 0.50, 90.0)).show(6.55, 18.30)
    B.walk([(-0.40, 0.50), (1.20, 0.60), (1.35, 1.62), (1.90, 1.70)], 6.55, 7.00, gait=sf_run, end_yaw=0)
    B.to(7.00, 7.10, 'sf_throw').to(7.10, 7.20, 'sf_throw2').to(7.20, 7.28, 'sf_throw').to(7.28, 7.40, 'sf_throw2')
    B.walk([(1.90, 1.70), (1.45, 1.75)], 7.50, 7.95, gait=sf_run, end_yaw=180)
    B.move(7.95, 8.15, (1.45, 1.75, 180), (1.45, 2.30, 180))
    B.to(8.00, 8.20, 'sf_arms_up')
    B.bob = [(8.20, 10.20, 0.10, 2.0)]
    B.move(10.20, 10.45, (1.45, 2.30, 180), (0.85, 1.55, 230))
    B.to(10.25, 10.45, 'stand')
    # 13.95-14.45 walks in along y 1.78 as the backrest closes, hops up and plops down seated, back to the backrest
    B.walk([(0.85, 1.55), (1.50, 1.80), (1.95, 1.80)], 13.70, 14.40, gait=sf_run, end_yaw=180)
    B.move(14.40, 14.60, (1.95, 1.80, 180), (1.95, 2.42, 180))
    sitq = dict(KB.sit_pose(0.52), spine=-12, neck=8)
    B.to(14.40, 14.60, sitq)
    B.seat_from = (14.60, 0.52)
    look = lambda t: dict(sitq, neck_turn=38 * math.sin(math.pi * (t - 14.75) / 0.5) ** 1 if False else
                          38 * (1 if int((t - 14.75) / 0.5) % 2 == 0 else -1) * smooth(min(1.0, ((t - 14.75) % 0.5) / 0.18)), neck=-4)
    B.fn(14.75, 16.00, look, blend=0.15)
    B.to(16.00, 16.12, 'stand')
    B.move(16.00, 16.30, (1.95, 2.42, 180), (1.75, 1.74, 0))
    B.to(16.30, 16.45, 'sf_lift').to(16.95, 17.10, 'sf_shrug')
    B.walk([(1.75, 1.74), (1.00, 1.62), (0.62, 1.12), (-0.40, 0.70)], 17.15, 18.30, gait=sf_run)
    B.floor([(0, 0.0), (7.95, 0.0), (8.15, 0.52), (10.20, 0.52), (10.45, 0.0), (14.40, 0.0), (14.58, 0.52), (16.00, 0.52),
             (16.30, 0.0)])

    def seat_b(t):
        return 0.52 if 14.60 <= t < 16.00 else None
    B.seat = seat_b
    B.animate(tl)
    ACT['B'] = B
    tl.custom('kb_toy', lambda t: plush_M(B, t))
    for k in range(4):
        ev(TOSS[0] + 0.5 * k + 0.25, f'toss{k}', 0.3, 'pip')
    ev(14.60, 'plop', 0.6, 'boing')
    for k, tt in enumerate((8.50, 9.00, 9.50, 10.00)):
        ev(tt, f'bounce{k}', 0.3, 'pip')
    for k in range(5):
        ev(6.50 + 0.18 * k, f'patter{k}', 0.25, 'pip')
    for k, tt in enumerate((15.25, 15.75)):
        ev(tt, f'look{k}', 0.25, 'tick')
    # ---------------- the parent (warm grey) with her tea
    Pa = Actor(PAR, (-0.40, 0.80, 90.0)).show(7.40, DUR + 1)
    Pa.walk([(-0.40, 0.80), (0.60, 1.00), (1.20, 1.60)], 7.40, 8.50, gait=walk_with(SF_POSES['sf_hold_mug']), end_yaw=120)
    Pa.to(7.40, 7.50, 'sf_hold_mug')
    Pa.turn(8.60, 8.85, 128.0)                                    # faces the S5 camera
    Pa.to(8.80, 9.05, 'sf_cheers').to(9.40, 9.60, 'sf_hold_mug')  # the toast: mug to the chin, head tilted, two beats
    Pa.walk([(1.20, 1.60), (1.45, 1.70), (1.75, 1.80)], 9.60, 10.45, gait=walk_with(SF_POSES['sf_hold_mug']), end_yaw=0)
    Pa.to(10.85, 11.15, 'sf_push').to(11.40, 11.70, 'sf_hold_mug')
    # climb over (after the fold settles): the folded backrest (z 0.76), the back frame (z 0.52), down into the nook
    c0 = FOLD[1] + 0.15
    Pa.move(c0, c0 + 0.30, (PX, 1.80, 0), (PX, 2.40, 0))
    Pa.move(c0 + 0.30, c0 + 0.55, (PX, 2.40, 0), (PX, 2.83, 0))
    Pa.move(c0 + 0.55, c0 + 0.80, (PX, 2.83, 0), (PX, 3.32, 0))
    Pa.move(c0 + 0.85, c0 + 1.10, (PX, 3.32, 0), (PX, PAR_SEAT_Y, 0))      # sits back against the backrest
    Pa.floor([(0, 0.0), (c0, 0.0), (c0 + 0.25, 0.76), (c0 + 0.38, 0.76), (c0 + 0.52, 0.52), (c0 + 0.60, 0.52), (c0 + 0.78, 0.0)])
    Pa.to(c0, c0 + 0.22, SF_POSES['sf_climb1']).to(c0 + 0.25, c0 + 0.40, SF_POSES['sf_climb2']).to(c0 + 0.45, c0 + 0.62, SF_POSES['sf_down'])
    Pa.to(c0 + 0.62, c0 + 0.85, 'sf_hold_mug')
    seat = par_seat_pose()
    Pa.to(c0 + 0.85, c0 + 1.10, seat)
    Pa.seat = lambda t: BENCH_Z + 0.03 if t >= c0 + 1.02 else None
    SIPS = (14.90, 15.80, 16.70)

    def sip(t):
        p = dict(seat)
        for t0 in SIPS:
            if t0 <= t < t0 + 0.8:
                u = (t - t0) / 0.8
                k = math.sin(math.pi * u)
                p['sh_r'] = 30 + 28 * k; p['elbow_r'] = 105 + 30 * k; p['neck'] = 6 - 14 * k
        return p
    Pa.fn(c0 + 1.12, DUR + 1, sip, blend=0.1)
    Pa.animate(tl)
    ACT['P'] = Pa
    tl.custom('par_mug', lambda t: mug_M(Pa, t))
    tl.custom('par_book', lambda t: book_M(Pa, t))
    for k, tt in enumerate((7.70, 8.10, 10.20, 10.60)):
        ev(tt, f'step{k}', 0.2, 'tick')
    ev(8.85, 'look', 0.45, 'chime2'); ev(9.35, 'look_b', 0.25, 'pluck', note=76)
    ev(11.05, 'push', 0.35, 'click')
    ev(c0 + 0.25, 'climb1', 0.35, 'tick'); ev(c0 + 0.52, 'climb2', 0.35, 'tick'); ev(c0 + 0.78, 'climb3', 0.5, 'thud')
    ev(c0 + 1.05, 'sit', 0.35, 'pip')
    for k, tt in enumerate(SIPS):
        ev(tt + 0.35, f'sip{k}', 0.2, 'pip')
    ev(15.35, 'book_flip', 0.3, 'riffle')


PAR_SEAT_Y = 3.17
PX = 1.75                # the parent climbs and sits at x 1.75 (west of the S6 camera line)
PLANE = (9.00, 9.45)
PLANE_REST = np.array([1.35, 1.48, 0.035])


def plane_M(A, t):
    if t < 6.40:
        return I4, False
    if t < PLANE[0]:
        return toy_M(A, t, 'r', 6.40, 99.0)
    p0 = toy_M(A, PLANE[0], 'r', 6.40, 99.0)[0][:3, 3]
    if t < PLANE[1]:
        u = (t - PLANE[0]) / (PLANE[1] - PLANE[0])
        p = hop_path(p0, PLANE_REST, u, 0.5)
        return T(*p) @ R('z', 4.0 * u) @ R('x', 0.4 * math.sin(6 * u)), True
    return T(*(PLANE_REST + np.array([0, 0, bounce(t - PLANE[1], 0.04)]))) @ R('z', 4.0), True


def par_seat_pose():
    q = PAR.sit_pose(BENCH_Z + 0.03)
    return dict(q, spine=-8, neck=10, sh_r=30, sh_r_out=8, elbow_r=105, sh_l=40, sh_l_out=6, elbow_l=75)


TOSS = (14.75, 16.75)      # kid B tosses the plush up on every beat while she sits (S7)


def plush_M(B, t):
    if 6.55 <= t < 7.6:
        return toy_M(B, t, 'l', 6.55, 7.0)
    if 14.62 <= t < 16.0:
        M, v = toy_M(B, t, 'l', 0.0, 99.0)
        if TOSS[0] <= t < 15.95:
            ph = ((t - TOSS[0]) % 0.5) / 0.5
            M = T(0, 0, 0.42 * 4 * ph * (1 - ph)) @ M
        return M, v
    return I4, False


def toy_M(A, t, side, t0, t1):
    if not A.visible(t) or t >= t1 + 0.6:
        return I4, False
    Mf, p = A.hand(t, side, 0.02)
    return T(*p) @ R('z', -math.radians(A.at(t)[2])), True


def mug_M(A, t):
    if not A.visible(t):
        return I4, False
    Mf, p = A.hand(t, 'r', 0.035)
    yaw = A.at(t)[2]
    return T(*p) @ R('z', -math.radians(yaw) + math.pi / 2), True


def book_M(A, t):
    if t < FOLD[1] + 1.25:
        return I4, False
    Mf, p = A.hand(t, 'l', 0.0)
    yaw = A.at(t)[2]
    return T(*p) @ R('z', -math.radians(yaw)) @ R('x', math.radians(55)), True


LED_PIECES = ['cub_led', 'nk_led', 'flamp_bulb']


def rest_timeline():
    tl = Timeline(rk, FPS)
    hide = lambda t: (I4, False)
    tl.custom('clock', lambda t: (T(t, 0, 0), False))
    tl.custom('back', lambda t: (back_M(t), True)); tl.custom('back_leaf', lambda t: (back_M(t), True))
    lit = os.environ.get('ROOM_LIT', '1') == '1'
    for nm in ('nk_led', 'flamp_bulb', 'nk_shade'):
        tl.custom(nm, (lambda t: (I4, True)) if lit else hide)
    tl.custom('nk_lamp_off', hide if lit else (lambda t: (I4, True)))
    cut = os.environ.get('ROOM_CUT') == '1'
    if cut:
        tl.custom('endE', hide); tl.custom('bkE', hide)
    for c in range(5):
        tl.custom(f'spill{c}', hide)
    hidep = [] if os.environ.get('ROOM_FIGS') == '1' else PAR.pieces + KA.pieces + KB.pieces + ['par_mug', 'par_book', 'ka_toy', 'kb_toy']
    for nm in hidep:
        tl.custom(nm, hide)
    if os.environ.get('ROOM_FIGS') == '1':
        PAR.animate(tl, pose=par_seat_pose(), at=(PX, PAR_SEAT_Y, 0.0), seat=BENCH_Z + 0.03)
        KB.animate(tl, pose=KB.sit_pose(0.52), at=(1.95, 2.42, 180.0), seat=0.52)
        KA.animate(tl, pose=SF_POSES['sf_peek'], at=(2.95, 1.66, 0.0))
        for nm in ('par_mug', 'par_book', 'ka_toy', 'kb_toy'):
            tl.custom(nm, hide)
    return tl


def timeline():
    if REST:
        return rest_timeline()
    return story_timeline()


def music_cfg():
    return {"bpm": 120, "MUSIC": {"drop_at": 0.0, "riser": False,
                                  "chords": [[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62]],
                                  "roots": [45, 41, 43, 40], "pluck_bars": [3, 4], "hush": [[14.6, 16.1]]}}


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(out, exist_ok=True)
    build()
    rk.write_scene(os.path.join(out, 'scene.bin'))
    json.dump(music_cfg(), open(os.path.join(out, 'music.json'), 'w'))
    dur = (len(os.environ['ROOM_ST'].split(',')) if os.environ.get('ROOM_ST') else len(HOLDS_T)) if REST else DUR
    timeline().export(dur, camera, lights, out)
