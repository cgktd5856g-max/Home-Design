"""The 8 m² Kids' Room (R5): a replica of the reference channel's #4 Short, built from scratch with the realism kit.

A 2.6 x 3.1 m kids' room with white walls, warm oak and a sage scalloped cornice. A galvanised steel frame slams down
and becomes a platform bed with three big drawers and a step; headboard cubbies fill with toys and books; a desk,
a bookshelf tower and a window with slatted blinds build; a girl in a purple top walks in and sits; the wardrobe
slides in, she draws a sun, a flower and a house on its chalkboard door, and it swings open on a filled section; the
platform drawers open full of toys, clothes and snacks; the wardrobe fills; the flower rug unrolls and the lights come
on; a drifting wide ends it. 50 s, no on-screen text.

    ROOM_REST=1 python3 pipeline/run.py rooms/kids_room_8m2/project.py <workdir> probe 0.5,1.5,...   # station start poses
    ROOM_REST=1 ROOM_END=1 ...                                                                       # station end poses
    python3 pipeline/run.py rooms/kids_room_8m2/project.py <workdir> preview
    /root/bpyenv/bin/python pipeline/blender_render.py rooms/kids_room_8m2/project.py <outdir> --size 720x1280 ...

Units: metres. x = east, y = north, z = up. Room x 0..W, y 0..D. Layout and shot list: PLAN.md.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'pipeline'))
import roomkit as rk
from roomkit import (srgb, mat, add, box, grid_tris, lathe, rprof, tube, ellipsoid, rbox, T, S, R, about, xform,
                     wood_mats, rect_light, sphere_light, spot_rect)
from animkit import Timeline, c01, eoc, eob, smooth
from camkit import lerp_cam
import figure as fg
import kitprops as kp
import polyhaven as ph
import textures

REST = os.environ.get('ROOM_REST') == '1'
REST_END = os.environ.get('ROOM_END') == '1'
REST_CAM = os.environ.get('ROOM_CAM')
NOKIT = os.environ.get('KR_NOKIT') == '1'        # skip Poly Haven (offline tests)

W, D, H = 2.6, 3.1, 2.7
FPS = 25
DUR = 19.0 if REST else 46.0
OLD_DUR = 50.0
BPM = 112.0
BEAT = 60.0 / BPM
CAPTIONS = []                                    # no on-screen text

PX0, PY1, PZ = 1.50, 2.25, 0.42                  # platform: x PX0..W, y 0..PY1, deck top PZ
DRW = [(0.50, 1.06), (1.10, 1.66), (1.70, 2.21)]  # platform drawers A, B, C (y ranges)
DR_OUT = 0.55
STEP = (1.20, 0.03, PX0, 0.46, 0.22)             # x0, y0, x1, y1, top
MAT_Y = (0.32, 2.22)
MAT_Z = 0.58
CUB = (PX0, 2.25, W, 2.55, 1.40)                 # headboard cubby unit x0, y0, x1, y1, top
DESK = (0.0, 2.55, 1.50, D, 0.74)
TOWER = (1.52, 2.556, W, D, 2.25)
WX0, WX1, WZ0, WZ1 = 0.20, 1.30, 1.00, 2.20      # north window
WT = 0.25                                        # wall thickness
WR = (0.0, 0.0, 0.60, 1.22, 2.30)                # wardrobe x0, y0, x1, y1, top
XB = 0.622                                       # chalkboard face (door 2 front)
D1 = (0.02, 0.60)                                # door 1 y range (hinge at the south edge)
D2 = (0.62, 1.20)                                # door 2 (chalkboard), hinge at its south edge
DOOR_Y = (1.35, 2.10)                            # west doorway
DOOR_Z = 2.05
RUG_C, RUG_R = (0.90, 1.62), 0.45
CHAIR = (0.75, 2.12)
SCOOT = 0.12
SEAT_Z = 0.46
COR_Z = 2.60                                     # cornice bottom
SUN_DIR = np.array([0.12, -0.80, -0.58]) / np.linalg.norm([0.12, -0.80, -0.58])


def B(n):
    return n * BEAT


# ------------------------------------------------------------------------------------------- materials
OAK = (206, 160, 116)
SAGE = (168, 188, 150)


def materials():
    mat('subfloor', tex=3, col=srgb(96, 92, 88), p=(0.10,))
    mat('floor', tex=1, col=srgb(214, 182, 142), col2=srgb(196, 160, 120), rough=0.45, f0=0.04, glossy=True, p=(0.19, 1.4))
    mat('wall', tex=3, col=srgb(243, 243, 241), p=(0.012,))
    mat('ceiling', col=srgb(232, 238, 224))
    mat('sage', col=srgb(*SAGE), rough=0.55)
    mat('ground', col=srgb(236, 236, 234), emis=(0.80, 0.80, 0.80))
    mat('white_cab', col=srgb(244, 244, 242), rough=0.45)
    mat('white_in', col=srgb(238, 238, 236))
    mat('hall', col=srgb(242, 242, 240))
    wood_mats('oak', srgb(*OAK), seed=4.0)
    mat('steel', col=srgb(84, 88, 94), rough=0.38, f0=0.06, glossy=True)
    mat('alu', col=srgb(206, 208, 212), rough=0.3, metal=1)
    mat('chrome', col=srgb(220, 222, 226), rough=0.15, metal=1)
    mat('marble', tex=11, col=srgb(240, 240, 238), col2=srgb(170, 172, 176), rough=0.2, f0=0.05, glossy=True, p=(1.0,))
    mat('chalk', tex=3, col=srgb(66, 102, 84), rough=0.95, p=(0.05,))
    mat('chalk_line', col=srgb(242, 242, 236), rough=1.0)
    mat('slat', col=srgb(246, 246, 244), rough=0.5)
    mat('backdrop', tex=9, emis=(1.75, 1.75, 1.75), p=(1.0, 0.0))
    mat('mattress', tex=5, col=srgb(236, 236, 238), p=(0, 0.02))
    mat('sheet', tex=3, col=srgb(246, 246, 244), rough=0.9, p=(0.03,))
    mat('duvet', tex=7, col=srgb(246, 246, 242), col2=srgb(178, 198, 162), p=(0, 0.11))
    mat('pil_white', tex=3, col=srgb(248, 248, 246), rough=0.9, p=(0.04,))
    mat('pil_yellow', tex=6, col=srgb(246, 206, 96))
    mat('pil_pink', tex=6, col=srgb(240, 182, 186))
    mat('throw', tex=5, col=srgb(244, 210, 120), p=(0, 0.012))
    mat('plush', tex=6, col=srgb(240, 234, 226))
    mat('plush_in', col=srgb(240, 180, 186))
    mat('rug_w', tex=6, col=srgb(248, 247, 242))
    mat('rug_y', tex=6, col=srgb(246, 196, 64))
    mat('rug_edge', tex=6, col=srgb(150, 172, 132))
    mat('rug_roll', tex=6, col=srgb(244, 242, 236))
    mat('cushion', tex=6, col=srgb(246, 204, 88))
    mat('pouf', tex=5, col=srgb(178, 198, 162), p=(2, 0.012))
    mat('ceramic', col=srgb(246, 244, 240), rough=0.22, f0=0.04, glossy=True)
    mat('bulb', col=(0, 0, 0), emis=(9.0, 8.4, 7.2))
    mat('lamp_shade', col=srgb(246, 214, 120), rough=0.5)
    mat('disc_off', col=srgb(246, 246, 244), rough=0.4)
    mat('disc_on', col=(0, 0, 0), emis=(6.0, 5.8, 5.4))
    mat('led', col=(0, 0, 0), emis=(5.0, 4.6, 3.8))
    for nm, c in (('toy_red', (232, 92, 76)), ('toy_blue', (82, 150, 214)), ('toy_yellow', (250, 204, 70)),
                  ('toy_green', (120, 186, 110)), ('toy_orange', (246, 150, 70)), ('toy_purple', (150, 112, 190)),
                  ('toy_pink', (240, 160, 180)), ('toy_white', (246, 246, 244))):
        mat(nm, col=srgb(*c), rough=0.35, f0=0.04, glossy=True)
    for nm, c in (('bin_sage', (160, 188, 150)), ('bin_sand', (246, 206, 96)), ('bin_pink', (238, 176, 176)),
                  ('bin_blue', (140, 176, 214)), ('bin_white', (240, 238, 232))):
        mat(nm, tex=5, col=srgb(*c), p=(2, 0.012))
    for nm, c in (('cl_white', (244, 244, 242)), ('cl_pink', (240, 170, 180)), ('cl_yellow', (250, 210, 100)),
                  ('cl_blue', (120, 160, 210)), ('cl_mint', (170, 214, 196)), ('cl_purple', (160, 120, 196)),
                  ('cl_red', (220, 96, 84)), ('cl_denim', (92, 120, 160)), ('cl_navy', (64, 78, 116)), ('cl_sand', (222, 200, 164))):
        mat(nm, tex=5, col=srgb(*c), p=(2, 0.008))
    mat('shoe_pink', col=srgb(244, 168, 176), rough=0.45)
    mat('shoe_white', col=srgb(246, 246, 244), rough=0.45)
    mat('shoe_sole', col=srgb(250, 250, 250), rough=0.6)
    mat('hat', tex=5, col=srgb(246, 206, 120), p=(2, 0.01))
    mat('knob', col=srgb(186, 140, 98), rough=0.5)
    mat('paper', col=srgb(248, 246, 240), rough=0.8)
    mat('crayon_box', col=srgb(250, 204, 70), rough=0.4)


# ------------------------------------------------------------------------------------------- small helpers
def disc(inst, c, r, z0, z1, m, n=28):
    add(inst, lathe(rprof(r, z0, z1, min(0.004, (z1 - z0) * 0.45), 3), n, c), m)


def ball(inst, c, r, m, n=16):
    add(inst, ellipsoid(c, (r, r, r), n), m)


def wbox(inst, x0, y0, z0, x1, y1, z1, name='oak'):
    """Oak board with the grain along its longest side."""
    ax = int(np.argmax((x1 - x0, y1 - y0, z1 - z0)))
    add(inst, box(x0, y0, z0, x1, y1, z1), f'{name}_{"xyz"[ax]}')


def pillow(inst, c, size, tilt, m, yaw=0.0):
    """Puffy pillow: size = (width x, thickness y, height z), tilted about x, then turned by yaw about z."""
    c = np.array(c, float)
    hw, t0, hh = size[0] / 2, size[1], size[2] / 2
    n = 18
    us = np.linspace(-1, 1, n)
    for sg in (1, -1):
        V = np.zeros((n, n, 3))
        for i, u in enumerate(us):
            for j, v in enumerate(us):
                th = t0 * 0.5 * max(0.0, (1 - abs(u) ** 3.5) * (1 - abs(v) ** 3.5)) ** 0.55
                corner = 1 - 0.06 * (abs(u) * abs(v)) ** 3
                V[i, j] = (u * hw * corner, sg * th, v * hh * corner)
        add(inst, xform(grid_tris(V), T(*c) @ R('z', yaw) @ R('x', tilt)), m)


def duvet(inst, x0, x1, y0, y1, z_top, z_hem, m, seed=3):
    """A draped duvet over the mattress: a wrinkled top, a soft skirt down the west (aisle) side and a rolled foot."""
    ph_ = np.random.default_rng(seed).uniform(0, 6.283, 5)

    def wob(x, y):
        return (0.008 * math.sin(x * 9 + ph_[0]) * math.sin(y * 5 + ph_[1]) + 0.004 * math.sin(x * 17 + y * 11 + ph_[2])
                + 0.014 * max(0.0, 1 - ((x - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 2))
    nx, ny = 22, 30
    V = np.zeros((nx, ny, 3))
    for i, x in enumerate(np.linspace(x0, x1, nx)):
        for j, y in enumerate(np.linspace(y0, y1, ny)):
            V[i, j] = (x, y, z_top + wob(x, y))
    add(inst, grid_tris(V), m)
    r = 0.035
    nu, nv = 30, 10
    V = np.zeros((nu, nv, 3))
    for i, u in enumerate(np.linspace(y0, y1, nu)):
        fold = 0.010 * math.sin(u * 14 + ph_[3]) + 0.005 * math.sin(u * 31 + ph_[4])
        for j in range(nv):
            tt = j / (nv - 1)
            if tt < 0.4:
                th = (tt / 0.4) * math.pi / 2
                o, dz = r * math.sin(th), -r * (1 - math.cos(th))
            else:
                q = (tt - 0.4) / 0.6
                o, dz = r + fold * q, -r - (z_top - r - z_hem) * q
            V[i, j] = (x0 - o, u, z_top + wob(x0, u) * (1 - tt) + dz)
    add(inst, grid_tris(V), m)
    add(inst, tube([(x0 - 0.01, y0 + 0.004, z_top - 0.01), (x1 - 0.01, y0 + 0.004, z_top - 0.006)], 0.022, 12), m)  # foot roll
    add(inst, tube([(x0 + 0.02, y1 - 0.01, z_top + 0.01), (x1 - 0.02, y1 - 0.01, z_top + 0.012)], 0.03, 12), m)     # turned-back top


def half_disc_yz(c, r, t, nx):
    """A half disc (lower half) in a vertical plane facing +-x (nx) or +-y, for the cornice scallops."""
    n = 14
    P, N = [], []
    cx, cy, cz = c
    for k in range(n):
        a0, a1 = math.pi + math.pi * k / n, math.pi + math.pi * (k + 1) / n
        p0 = (0.0, math.cos(a0) * r, math.sin(a0) * r)
        p1 = (0.0, math.cos(a1) * r, math.sin(a1) * r)
        P.append([(0, 0, 0), p1, p0]); N.append([(1, 0, 0)] * 3)                     # front face (+x)
        q0, q1 = (p0[0], p0[1], p0[2]), (p1[0], p1[1], p1[2])
        P.append([q0, q1, (t * -1, p1[1], p1[2])]); P.append([q0, (t * -1, p1[1], p1[2]), (t * -1, p0[1], p0[2])])
        nm = (0, math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2))
        N.append([nm] * 3); N.append([nm] * 3)
    return np.array(P, float), np.array(N, float)


# ------------------------------------------------------------------------------------------- shell
def build_shell():
    r = 'room'
    add(r, box(-0.3, -0.3, -0.25, W + 0.3, D + 0.3, -0.012), 'subfloor')
    add('ground', box(-25, -25, -0.32, 25, 25, -0.27), 'ground')
    add('floor', box(0, 0, -0.012, W, D, 0.0), 'floor')
    # walls: south, east full; west with the doorway; north with the window
    add(r, box(-WT, -WT, -0.25, W + WT, 0, H + 0.12), 'wall')
    add(r, box(W, 0, -0.25, W + WT, D, H + 0.12), 'wall')
    y0, y1 = DOOR_Y
    add(r, box(-WT, 0, -0.25, 0, y0 - 0.03, H + 0.12), 'wall')
    add(r, box(-WT, y1 + 0.03, -0.25, 0, D, H + 0.12), 'wall')
    add(r, box(-WT, y0 - 0.03, DOOR_Z + 0.03, 0, y1 + 0.03, H + 0.12), 'wall')
    for b in (box(-WT, y0 - 0.03, 0, 0.012, y0, DOOR_Z + 0.03), box(-WT, y1, 0, 0.012, y1 + 0.03, DOOR_Z + 0.03),
              box(-WT, y0, DOOR_Z, 0.012, y1, DOOR_Z + 0.03)):
        add(r, b, 'white_cab')                                                       # lining + casing
    add(r, box(-WT, y0, -0.012, 0.0, y1, 0.0), 'floor')
    # hall behind the doorway
    add(r, box(-1.6, y0 - 0.9, -0.25, -WT, y0 - 0.03, H + 0.12), 'hall')
    add(r, box(-1.6, y1 + 0.03, -0.25, -WT, y1 + 0.9, H + 0.12), 'hall')
    add(r, box(-1.75, y0 - 0.9, -0.25, -1.6, y1 + 0.9, H + 0.12), 'hall')
    add(r, box(-1.6, y0 - 0.9, H, -WT, y1 + 0.9, H + 0.12), 'hall')
    add(r, box(-1.6, y0 - 0.9, -0.012, -WT, y1 + 0.9, 0.0), 'floor')
    # north wall with the window opening
    add(r, box(-WT, D, -0.25, WX0, D + WT, H + 0.12), 'wall')
    add(r, box(WX1, D, -0.25, W + WT, D + WT, H + 0.12), 'wall')
    add(r, box(WX0, D, -0.25, WX1, D + WT, WZ0), 'wall')
    add(r, box(WX0, D, WZ1, WX1, D + WT, H + 0.12), 'wall')
    for b in (box(WX0, D, WZ0, WX0 + 0.008, D + 0.17, WZ1), box(WX1 - 0.008, D, WZ0, WX1, D + 0.17, WZ1),
              box(WX0 + 0.008, D, WZ1 - 0.008, WX1 - 0.008, D + 0.17, WZ1)):
        add(r, b, 'white_cab')                                                       # reveals
    fy0, fy1 = D + 0.17, D + 0.21
    xm = (WX0 + WX1) / 2
    for b in (box(WX0, fy0, WZ0, WX0 + 0.05, fy1, WZ1), box(WX1 - 0.05, fy0, WZ0, WX1, fy1, WZ1),
              box(WX0 + 0.05, fy0, WZ1 - 0.05, WX1 - 0.05, fy1, WZ1), box(WX0 + 0.05, fy0, WZ0, WX1 - 0.05, fy1, WZ0 + 0.05),
              box(xm - 0.02, fy0, WZ0 + 0.05, xm + 0.02, fy1, WZ1 - 0.05)):
        add(r, b, 'white_cab')
    add('backdrop', box(-10, D + 4.0, -5, 14, D + 4.05, 9), 'backdrop')
    # ceiling (pale sage) and the sage scalloped cornice round all four walls
    add('ceil', box(-WT, -WT, H, W + WT, D + WT, H + 0.12), 'ceiling')
    cd = 0.05
    for b in (box(0, 0, COR_Z, W, cd, H), box(0, D - cd, COR_Z, W, D, H), box(0, cd, COR_Z, cd, D - cd, H),
              box(W - cd, cd, COR_Z, W, D - cd, H)):
        add('cornice', b, 'sage')
    add('cornice', box(cd, cd, H - 0.025, W - cd, cd + 0.015, H), 'sage')            # a small step up into the ceiling
    add('cornice', box(cd, D - cd - 0.015, H - 0.025, W - cd, D - cd, H), 'sage')
    add('cornice', box(cd, cd + 0.015, H - 0.025, cd + 0.015, D - cd - 0.015, H), 'sage')
    add('cornice', box(W - cd - 0.015, cd + 0.015, H - 0.025, W - cd, D - cd - 0.015, H), 'sage')
    rs, sp = 0.040, 0.092
    for wall, (a0, a1) in (('s', (0.06, W - 0.06)), ('n', (0.06, W - 0.06)), ('w', (0.06, D - 0.06)), ('e', (0.06, D - 0.06))):
        n_ = int((a1 - a0) / sp)
        for k in range(n_ + 1):
            u = a0 + (a1 - a0) * k / n_
            PN = half_disc_yz((0, 0, 0), rs, 0.012, 1)
            if wall == 's':
                M = T(u, cd + 0.012, COR_Z) @ R('z', math.pi / 2)
            elif wall == 'n':
                M = T(u, D - cd - 0.012, COR_Z) @ R('z', -math.pi / 2)
            elif wall == 'w':
                M = T(cd + 0.012, u, COR_Z)
            else:
                M = T(W - cd - 0.012, u, COR_Z) @ R('z', math.pi)
            add('cornice', xform(PN, M), 'sage')
    # round flush ceiling light (off; 'disc_lit' switches on in the finale)
    disc('cdisc', (1.30, 1.55), 0.13, H - 0.02, H - 0.004, 'disc_off')
    disc('cdisc_lit', (1.30, 1.55), 0.118, H - 0.022, H - 0.019, 'disc_on')
    # skirting
    for b in (box(0, 0.012, 0, 0.012, DOOR_Y[0] - 0.03, 0.06), box(0, DOOR_Y[1] + 0.03, 0, 0.012, D - 0.012, 0.06),
              box(W - 0.012, 0.012, 0, W, D - 0.012, 0.06), box(0, 0, 0, W, 0.012, 0.06), box(0, D - 0.012, 0, W, D, 0.06)):
        add(r, b, 'white_cab')


# ------------------------------------------------------------------------------------------- platform bed
def build_platform(rng):
    s = 'pframe'                                                                    # galvanised steel frame (40 mm tube)
    t = 0.04
    xs = (PX0 + 0.06, W - 0.04)
    ys = (0.02, DRW[0][0] - 0.03, DRW[1][0] - 0.03, DRW[2][0] - 0.03, PY1 - 0.06)
    for x in xs:
        for y in ys:
            add(s, box(x, y, 0.0, x + t, y + t, PZ - 0.02 - t), 'steel')                # legs
    for x in xs:
        add(s, box(x, 0.02, PZ - 0.02 - t, x + t, PY1 - 0.02, PZ - 0.02), 'steel')     # long rails
    for y in ys:
        add(s, box(xs[0] + t, y, PZ - 0.02 - t, xs[1], y + t, PZ - 0.02), 'steel')     # cross rails
    add(s, box(xs[0] + t, 0.02, 0.02, xs[1], 0.02 + t, 0.02 + t), 'steel')            # low tie at the wall
    # three deck boards (land one by one)
    for k in range(3):
        y0, y1 = 0.75 * k + 0.002, 0.75 * (k + 1) - 0.002
        wbox(f'pboard{k}', PX0 + 0.002, y0, PZ - 0.02, W - 0.002, y1, PZ)
    # oak fascia on the aisle face: top rail, stiles between the drawers, plinth, the panel above the step
    f = 'pfascia'
    xf0, xf1 = PX0 - 0.02, PX0
    wbox(f, xf0, 0.0, PZ - 0.06, xf1, PY1, PZ - 0.022)
    wbox(f, xf0, 0.0, 0.0, xf1, PY1, 0.06)
    wbox(f, xf0, 0.0, 0.06, xf1, DRW[0][0] - 0.004, PZ - 0.06)
    for a, b in ((DRW[0][1] + 0.004, DRW[1][0] - 0.004), (DRW[1][1] + 0.004, DRW[2][0] - 0.004), (DRW[2][1] + 0.004, PY1)):
        wbox(f, xf0, a, 0.06, xf1, b, PZ - 0.06)
    wbox(f, PX0, PY1 - 0.02, 0.0, W, PY1, PZ - 0.022)                                 # north end panel
    # the drawers: front, box, a round oak knob; contents built separately (they ride the drawer)
    for k, (y0, y1) in enumerate(DRW):
        d = f'pdr{k}'
        wbox(d, xf0 - 0.002, y0, 0.064, xf1 - 0.002, y1, PZ - 0.064)
        add(d, box(xf1, y0 + 0.02, 0.07, xf1 + 0.012, y1 - 0.02, 0.30), 'white_in')     # back of front / inner front
        add(d, box(xf1 + 0.012, y0 + 0.02, 0.07, xs[0] + 0.86, y0 + 0.032, 0.30), 'white_in')
        add(d, box(xf1 + 0.012, y1 - 0.032, 0.07, xs[0] + 0.86, y1 - 0.02, 0.30), 'white_in')
        add(d, box(xf1 + 0.012, y0 + 0.032, 0.07, xs[0] + 0.86, y1 - 0.032, 0.082), 'white_in')
        add(d, box(xs[0] + 0.848, y0 + 0.032, 0.082, xs[0] + 0.86, y1 - 0.032, 0.30), 'white_in')
        yc = (y0 + y1) / 2
        add(d, xform(lathe([(0, 0), (0.022, 0), (0.026, 0.012), (0.022, 0.03), (0, 0.032)], 20, (0, 0)),
                     T(xf0 - 0.002, yc, 0.30) @ R('y', -math.pi / 2)), 'knob')
    # step block with its own drawer
    sx0, sy0, sx1, sy1, sz = STEP
    wbox('step', sx0 + 0.02, sy0, sz - 0.02, sx1, sy1, sz)
    wbox('step', sx0 + 0.02, sy0, 0.0, sx1, sy0 + 0.02, sz - 0.02)
    wbox('step', sx0 + 0.02, sy1 - 0.02, 0.0, sx1, sy1, sz - 0.02)
    add('step', box(sx0 + 0.04, sy0 + 0.02, 0.0, sx1, sy1 - 0.02, 0.012), 'white_in')
    add('steppad', rbox(((sx0 + sx1) / 2 + 0.01, (sy0 + sy1) / 2, sz + 0.016), (0.26, 0.40, 0.032), 0.014, 3), 'cushion')
    sd = 'stepdr'
    wbox(sd, sx0, sy0 + 0.024, 0.016, sx0 + 0.02, sy1 - 0.024, sz - 0.024)
    add(sd, box(sx0 + 0.02, sy0 + 0.03, 0.02, sx1 - 0.01, sy0 + 0.04, 0.17), 'white_in')
    add(sd, box(sx0 + 0.02, sy1 - 0.04, 0.02, sx1 - 0.01, sy1 - 0.03, 0.17), 'white_in')
    add(sd, box(sx0 + 0.02, sy0 + 0.04, 0.02, sx1 - 0.01, sy1 - 0.04, 0.03), 'white_in')
    add(sd, xform(lathe([(0, 0), (0.018, 0), (0.021, 0.01), (0.018, 0.024), (0, 0.026)], 18, (0, 0)),
                  T(sx0, (sy0 + sy1) / 2, 0.15) @ R('y', -math.pi / 2)), 'knob')
    # slippers that drop into the step drawer
    for k, (yy, m) in enumerate(((0.16, 'shoe_pink'), (0.30, 'shoe_pink'))):
        add(f'slip{k}', rbox((sx0 + 0.13, yy, 0.040), (0.20, 0.075, 0.018), 0.008, 3), 'shoe_sole')
        add(f'slip{k}', xform(ellipsoid((0, 0, 0), (0.065, 0.042, 0.034), 14), T(sx0 + 0.08, yy, 0.05) @ S(1, 1, 1)), m)
        add(f'slip{k}', ellipsoid((sx0 + 0.035, yy, 0.068), (0.016, 0.016, 0.014), 10), 'toy_white')


def build_drawer_fill(rng):
    """Contents of drawers A (toys), B (folded clothes), C (snacks), built at rest inside the closed drawers."""
    x0 = PX0 + 0.04                       # inside the box, front part (visible when the drawer is out 0.55)
    zf = 0.082
    y0, y1 = DRW[0]
    tcols = ['toy_red', 'toy_yellow', 'toy_blue', 'toy_green', 'toy_orange', 'toy_purple', 'toy_pink']
    k = 0
    for ix in range(7):                                   # a full layer of blocks across the drawer
        for iy in range(7):
            add('dA_blocks', rbox((x0 + 0.04 + 0.072 * ix, y0 + 0.07 + 0.068 * iy, zf + 0.032), (0.064, 0.062, 0.062), 0.008, 3),
                tcols[(ix * 3 + iy * 2) % 7])
    ball('dA_ball', (x0 + 0.34, y0 + 0.13, zf + 0.135), 0.075, 'toy_red')
    add('dA_ball', ellipsoid((x0 + 0.34, y0 + 0.13, zf + 0.135), (0.0755, 0.012, 0.0755), 16), 'toy_white')
    ball('dA_ball', (x0 + 0.12, y0 + 0.30, zf + 0.12), 0.055, 'toy_blue')
    # a plush (simple rounded body and head, no face)
    pc = np.array([x0 + 0.16, y0 + 0.40, zf + 0.12])
    add('dA_plush', ellipsoid(pc, (0.07, 0.06, 0.06), 14), 'plush')
    add('dA_plush', ellipsoid(pc + (0.08, 0, 0.03), (0.05, 0.05, 0.05), 14), 'plush')
    for sy in (-1, 1):
        add('dA_plush', ellipsoid(pc + (0.10, sy * 0.025, 0.09), (0.014, 0.01, 0.04), 10), 'plush_in')
    # a toy truck: a body, a cab and four wheels
    tc = np.array([x0 + 0.40, y0 + 0.36, zf + 0.062])
    add('dA_truck', rbox(tc + (0, 0, 0.05), (0.18, 0.09, 0.05), 0.01, 3), 'toy_yellow')
    add('dA_truck', rbox(tc + (0.05, 0, 0.095), (0.07, 0.085, 0.05), 0.01, 3), 'toy_blue')
    for wx in (-0.06, 0.06):
        for wy in (-0.05, 0.05):
            add('dA_truck', xform(lathe(rprof(0.022, -0.012, 0.012, 0.004, 3), 16, (0, 0)), T(*(tc + (wx, wy, 0.024))) @ R('x', math.pi / 2)), 'toy_red')
    # B: three folded stacks
    y0, y1 = DRW[1]
    cols = [[(240, 170, 180), (244, 244, 242), (120, 160, 210)], [(250, 210, 100), (170, 214, 196), (160, 120, 196)],
            [(92, 120, 160), (222, 200, 164), (220, 96, 84)]]
    for k in range(3):
        for j in range(2):
            kp.folded(f'dB_st{k}', x0 + 0.15 + 0.29 * j, y0 + 0.11 + 0.16 * k, zf, (0.27, 0.15, 0.035), cols[(k + j) % 3], 5, rng,
                      axis='y', prints=['dots', None, 'stripes'])
    # C: snack packets and cartons
    y0, y1 = DRW[2]
    pal = ['snack', 'fresh', 'berry', 'kids']
    for k in range(4):                                    # four rows (each drops as one), three packets per row
        for j in range(3):
            kp.packet(f'dC_pk{k}', (x0 + 0.06 + 0.085 * k, y0 + 0.10 + 0.145 * j, zf), (0.13, 0.06, 0.17), ['confetti', 'waves', 'dots', 'geo'][(k + j) % 4],
                      pal[(k + j) % 4], seed=k * 3 + j + 1, yaw=90 + 6 * (j - 1))
    kp.boxed('dC_bx0', (x0 + 0.43, y0 + 0.13, zf), (0.12, 0.07, 0.16), 'stripes', 'fresh', seed=2, yaw=90)
    kp.boxed('dC_bx0', (x0 + 0.43, y0 + 0.30, zf), (0.12, 0.07, 0.16), 'waves', 'berry', seed=5, yaw=90)
    kp.boxed('dC_bx1', (x0 + 0.52, y0 + 0.22, zf), (0.10, 0.07, 0.13), 'check', 'kids', seed=4, yaw=80)


# ------------------------------------------------------------------------------------------- bed and bedding
def build_bed(rng):
    x0, x1 = PX0 + 0.08, W - 0.06
    y0, y1 = MAT_Y
    add('mattress', rbox(((x0 + x1) / 2, (y0 + y1) / 2, PZ + 0.08), (x1 - x0, y1 - y0, 0.16), 0.03, 4), 'mattress')
    duvet('duvet', x0 - 0.01, x1 + 0.005, y0 + 0.04, y1 - 0.42, MAT_Z + 0.03, PZ + 0.06, 'duvet')
    add('duvet', rbox(((x0 + x1) / 2, y1 - 0.24, MAT_Z + 0.006), (x1 - x0 - 0.02, 0.42, 0.012), 0.005, 3), 'sheet')
    pillow('pil0', ((x0 + x1) / 2 - 0.2, y1 - 0.12, MAT_Z + 0.16), (0.50, 0.15, 0.32), -0.30, 'pil_white')
    pillow('pil1', ((x0 + x1) / 2 + 0.2, y1 - 0.10, MAT_Z + 0.17), (0.48, 0.15, 0.32), -0.25, 'pil_white', yaw=4)
    pillow('pil2', ((x0 + x1) / 2 + 0.02, y1 - 0.24, MAT_Z + 0.13), (0.34, 0.12, 0.26), -0.38, 'pil_yellow', yaw=-6)
    pillow('pil3', ((x0 + x1) / 2 - 0.26, y1 - 0.26, MAT_Z + 0.12), (0.28, 0.11, 0.22), -0.40, 'pil_pink', yaw=8)
    # plush bunny sitting on the duvet near the pillows (no face)
    pc = np.array([x1 - 0.18, y1 - 0.55, MAT_Z + 0.10])
    add('plush', ellipsoid(pc, (0.09, 0.08, 0.10), 16), 'plush')
    add('plush', ellipsoid(pc + (0, -0.01, 0.15), (0.075, 0.07, 0.07), 16), 'plush')
    for sx in (-1, 1):
        add('plush', ellipsoid(pc + (sx * 0.035, 0.0, 0.26), (0.018, 0.012, 0.06), 10), 'plush_in')
        add('plush', ellipsoid(pc + (sx * 0.07, -0.05, -0.06), (0.03, 0.05, 0.03), 10), 'plush')
    # a knit throw folded across the foot
    add('throw', rbox(((x0 + x1) / 2 - 0.02, y0 + 0.30, MAT_Z + 0.045), (x1 - x0 + 0.04, 0.34, 0.03), 0.014, 3), 'throw')
    add('throw', tube([(x0 - 0.02, y0 + 0.14, MAT_Z + 0.04), (x1 + 0.0, y0 + 0.14, MAT_Z + 0.04)], 0.02, 12), 'throw')


# ------------------------------------------------------------------------------------------- headboard cubbies
CUBS = []                                          # (x0, x1, z0, z1) cells facing south


def build_cubbies(rng):
    x0, y0, x1, y1, zt = CUB
    c = 'cub'
    t = 0.02
    wbox(c, x0, y0, 0.0, x0 + t, y1, zt)                                          # west side
    wbox(c, x1 - t, y0, 0.0, x1, y1, zt)                                          # east side
    wbox(c, x0 + t, y1 - 0.012, 0.0, x1 - t, y1, zt - t)                           # back
    wbox(c, x0 + t, y0, zt - t, x1 - t, y1 - 0.012, zt)                            # top
    wbox(c, x0 + t, y0, 0.0, x1 - t, y0 + 0.02, 0.76)                              # solid headboard panel below the cubbies
    wbox(c, x0 + t, y0 + 0.02, 0.74, x1 - t, y1 - 0.012, 0.76)                     # cubby floor
    wbox(c, x0 + t, y0 + 0.02, 1.06, x1 - t, y1 - 0.012, 1.08)                     # middle shelf
    ws = (x1 - x0 - 2 * t - 2 * t) / 3
    for k in (1, 2):
        xa = x0 + t + k * ws + (k - 1) * t
        wbox(c, xa, y0 + 0.02, 0.76, xa + t, y1 - 0.012, zt - t)                   # dividers
    for row, (za, zb) in enumerate(((0.76, 1.06), (1.08, zt - t))):
        for k in range(3):
            xa = x0 + t + k * (ws + t)
            CUBS.append((xa, xa + ws, za, zb))
    yb = y0 + 0.03                                                                 # front of the cubby contents
    # bottom row: bins (sage, sand, pink), each with something peeking out
    for k, m in enumerate(('bin_blue', 'bin_sand', 'bin_pink')):
        xa, xb, za, zb = CUBS[k]
        add(f'cb_bin{k}', rbox(((xa + xb) / 2, (y0 + y1) / 2 + 0.01, za + 0.11), (xb - xa - 0.04, 0.24, 0.22), 0.02, 3), m)
        add(f'cb_bin{k}', rbox(((xa + xb) / 2 - 0.03, (y0 + y1) / 2 + 0.02, za + 0.245), (0.12, 0.10, 0.06), 0.025, 3),
            ('toy_yellow', 'toy_blue', 'toy_green')[k])
    # top row: books (left), duck + elephant (middle), blocks + stacking rings (right)
    xa, xb, za, zb = CUBS[3]
    kp.books('cb_books0', xa + 0.01, y0 + 0.02, za, 7, rng, along='x', depth=0.2, h=(0.16, 0.24))
    xa, xb, za, zb = CUBS[4]
    if not NOKIT:
        ph.model('cb_duck', 'rubber_duck_toy', at=(xa + 0.09, yb + 0.12, za), height=0.12, yaw=200)
        ph.model('cb_ele', 'carved_wooden_elephant', at=(xa + 0.24, yb + 0.12, za), height=0.12, yaw=160)
    else:
        add('cb_duck', ellipsoid((xa + 0.09, yb + 0.12, za + 0.06), (0.06, 0.07, 0.06), 12), 'toy_yellow')
        add('cb_ele', rbox((xa + 0.24, yb + 0.12, za + 0.06), (0.10, 0.06, 0.12), 0.02, 3), 'oak_x')
    xa, xb, za, zb = CUBS[5]
    for k, (dx, dz, m) in enumerate(((0.05, 0, 'toy_red'), (0.12, 0, 'toy_blue'), (0.085, 0.07, 'toy_yellow'))):
        add('cb_blocks', rbox((xa + dx, yb + 0.10, za + dz + 0.035), (0.068, 0.068, 0.068), 0.008, 3), m)
    rc = (xa + 0.24, yb + 0.12)
    add('cb_rings', tube([(rc[0], rc[1], za), (rc[0], rc[1], za + 0.20)], 0.008, 10), 'oak_z')
    for k, (r_, m) in enumerate(((0.06, 'toy_red'), (0.052, 'toy_orange'), (0.045, 'toy_yellow'), (0.038, 'toy_green'), (0.031, 'toy_blue'))):
        z_ = za + 0.004 + 0.034 * k
        add('cb_rings', xform(lathe([(r_ * 0.35, 0), (r_ * 0.8, 0), (r_, 0.015), (r_ * 0.8, 0.03), (r_ * 0.35, 0.03)], 20, (0, 0)),
                              T(rc[0], rc[1], z_)), m)
    ball('cb_ball', (x0 + 0.30, y0 + 0.14, zt + 0.07), 0.07, 'toy_blue')
    add('cb_ball', ellipsoid((x0 + 0.30, y0 + 0.14, zt + 0.07), (0.0705, 0.0705, 0.012), 16), 'toy_yellow')
    kp.jar('cb_jar', (x1 - 0.30, y0 + 0.13, zt), 0.045, 0.15, 'candy')
    if not NOKIT:
        ph.model('cb_plant', 'potted_plant_01', at=(x1 - 0.13, y0 + 0.15, zt), height=0.30, yaw=-20)
    else:
        add('cb_plant', box(x1 - 0.2, y0 + 0.08, zt, x1 - 0.06, y0 + 0.22, zt + 0.3), 'toy_green')


# ------------------------------------------------------------------------------------------- desk, tower, window
def build_desk(rng):
    x0, y0, x1, y1, zt = DESK
    d = 'desk'
    wbox(d, x0 + 0.002, y0, zt - 0.04, x1, y1 - 0.002, zt)
    add(d, box(x0 + 0.05, y0 + 0.04, zt - 0.046, x1 - 0.05, y0 + 0.06, zt - 0.040), 'led')          # LED strip (glows)
    dd = 'deskdr'                                                                   # slim drawer under the top, right end
    wbox(dd, 0.95, y0 + 0.02, zt - 0.15, 1.48, y1 - 0.01, zt - 0.04)
    add(dd, box(1.18, y0 + 0.012, zt - 0.10, 1.25, y0 + 0.02, zt - 0.088), 'knob')
    # tower: carcass + shelves (books, a basket, a vase)
    tx0, ty0, tx1, ty1, tz = TOWER
    tw = 'tower'
    wbox(tw, tx0, ty0, 0.0, tx0 + 0.02, ty1 - 0.002, tz)
    wbox(tw, tx1 - 0.02, ty0, 0.0, tx1 - 0.002, ty1 - 0.002, tz)
    wbox(tw, tx0 + 0.02, ty0, tz - 0.02, tx1 - 0.02, ty1 - 0.002, tz)
    wbox(tw, tx0 + 0.02, ty1 - 0.014, 0.0, tx1 - 0.02, ty1 - 0.002, tz - 0.02)
    wbox(tw, tx0 + 0.02, ty0, 0.0, tx1 - 0.02, ty1 - 0.014, 1.42)                  # closed lower part (behind the cubbies)
    for k, z in enumerate((1.80,)):
        wbox(tw, tx0 + 0.02, ty0, z - 0.02, tx1 - 0.02, ty1 - 0.014, z)
    kp.books('tw_books0', tx0 + 0.03, ty0 + 0.20, 1.42, 17, rng, along='x', depth=0.22, h=(0.20, 0.30))
    kp.books('tw_books1', tx0 + 0.03, ty0 + 0.20, 1.80, 18, rng, along='x', depth=0.22, h=(0.18, 0.28))
    kp.boxed('tw_books1', (tx0 + 0.30, ty0 + 0.28, tz), (0.44, 0.30, 0.20), 'dots', 'pastel', seed=12, yaw=0)
    kp.boxed('tw_books1', (tx0 + 0.78, ty0 + 0.28, tz), (0.40, 0.30, 0.18), 'check', 'earth', seed=13, yaw=0)
    if not NOKIT:
        ph.model('tw_basket', 'wicker_basket_01', at=(tx1 - 0.25, ty0 + 0.30, 1.42), size=0.36, yaw=0)
        ph.model('tw_vase', 'ceramic_vase_03', at=(tx1 - 0.28, ty0 + 0.30, 1.80), height=0.30, yaw=0)
    else:
        add('tw_basket', box(tx1 - 0.42, ty0 + 0.2, 1.42, tx1 - 0.08, ty0 + 0.42, 1.54), 'bin_sand')
        add('tw_vase', box(tx1 - 0.33, ty0 + 0.25, 1.80, tx1 - 0.23, ty0 + 0.35, 2.1), 'ceramic')
    # desk things: lamp, plant, pencil cup, apple, notebook, crayons
    lc = (0.18, 2.90)
    add('lamp', lathe([(0, zt), (0.07, zt), (0.07, zt + 0.012), (0.012, zt + 0.02), (0.012, zt + 0.26), (0, zt + 0.26)], 20, lc), 'oak_z')
    add('lamp', lathe([(0.0, zt + 0.25), (0.11, zt + 0.25), (0.10, zt + 0.29), (0.06, zt + 0.33), (0.0, zt + 0.34)], 24, lc), 'lamp_shade')
    if not NOKIT:
        ph.model('dplant', 'potted_plant_04', at=(1.33, 2.92, zt), height=0.30, yaw=30)
        ph.model('apple', 'food_apple_01', at=(0.42, 2.70, zt), height=0.075)
    else:
        add('dplant', box(1.25, 2.84, zt, 1.41, 3.0, zt + 0.3), 'toy_green')
        ball('apple', (0.42, 2.70, zt + 0.037), 0.037, 'toy_red')
    add('cup', lathe([(0, zt), (0.035, zt), (0.038, zt + 0.10), (0.034, zt + 0.10), (0.031, zt + 0.006), (0, zt + 0.006)], 20, (1.10, 2.95)), 'ceramic')
    for k, m in enumerate(('toy_red', 'toy_blue', 'toy_yellow', 'toy_green')):
        a = 2 * math.pi * k / 4
        p0 = (1.10 + 0.012 * math.cos(a), 2.95 + 0.012 * math.sin(a), zt + 0.02)
        add('cup', tube([p0, (p0[0] + 0.02 * math.cos(a), p0[1] + 0.02 * math.sin(a), zt + 0.17)], 0.005, 6), m)
    add('notebook', box(0.62, 2.62, zt, 0.88, 2.80, zt + 0.012), 'toy_purple')
    kp.boxed('crayons', (0.98, 2.70, zt), (0.12, 0.08, 0.05), 'confetti', 'kids', seed=9, yaw=15)
    for i_, (m_, hh) in enumerate((('toy_blue', 0.03), ('toy_yellow', 0.025), ('toy_red', 0.028))):
        z_ = zt + sum(h_ for _, h_ in (('', 0.03), ('', 0.025), ('', 0.028))[:i_])
        add('deskbooks', box(0.30 - 0.01 * i_, 2.86, z_, 0.52 + 0.01 * i_, 3.05, z_ + hh), m_)
    add('notebook', box(0.625, 2.625, zt + 0.012, 0.875, 2.795, zt + 0.016), 'paper')
    # chair: oak seat and back, a yellow cushion, pale steel legs (rest = pulled out, before the scoot)
    cx, cy = CHAIR
    ch = 'chair'
    wbox(ch, cx - 0.18, cy - 0.18, 0.40, cx + 0.18, cy + 0.18, 0.42)
    add(ch, rbox((cx, cy, 0.44), (0.33, 0.33, 0.04), 0.018, 3), 'cushion')
    wbox(ch, cx - 0.17, cy - 0.21, 0.58, cx + 0.17, cy - 0.185, 0.78)
    for sx in (-1, 1):
        add(ch, tube([(cx + sx * 0.16, cy - 0.16, 0.0), (cx + sx * 0.16, cy - 0.16, 0.40)], 0.011, 8), 'alu')
        add(ch, tube([(cx + sx * 0.16, cy + 0.16, 0.0), (cx + sx * 0.16, cy + 0.16, 0.40)], 0.011, 8), 'alu')
        add(ch, tube([(cx + sx * 0.16, cy - 0.185, 0.42), (cx + sx * 0.16, cy - 0.20, 0.70)], 0.010, 8), 'alu')


BLIND_N = 44
BLIND_G = 6


def build_window():
    # marble sill (lands as its own piece)
    add('sill', box(WX0 - 0.03, D - 0.05, WZ0 - 0.03, WX1 + 0.03, D + 0.17, WZ0), 'marble')
    # venetian blind inside the reveal: a headrail, slats in groups (they appear top to bottom as it lowers)
    yb = D + 0.07
    add('room', box(WX0 + 0.01, yb - 0.025, WZ1 - 0.05, WX1 - 0.01, yb + 0.025, WZ1 - 0.008), 'slat')
    z_top, z_bot = WZ1 - 0.06, WZ0 + 0.02
    for k in range(BLIND_N):
        z = z_top - (z_top - z_bot) * k / (BLIND_N - 1)
        g = min(BLIND_G - 1, k * BLIND_G // BLIND_N)
        c = np.array([(WX0 + WX1) / 2, yb, z])
        P = xform(box(WX0 + 0.015, -0.0125, -0.0012, WX1 - 0.015, 0.0125, 0.0012), T(*c) @ R('x', math.radians(-38)))
        add(f'blind{g}', P, 'slat')
    add('blind_bar', box(WX0 + 0.012, yb - 0.014, z_bot - 0.012, WX1 - 0.012, yb + 0.014, z_bot), 'slat')
    for xx in (WX0 + 0.25, WX1 - 0.25):
        add('blind_cord', box(xx - 0.002, yb - 0.002, z_bot, xx + 0.002, yb + 0.002, z_top + 0.02), 'slat')


# ------------------------------------------------------------------------------------------- wardrobe and the chalkboard
STROKES = []                                       # list of (piece name, t0, t1, points) filled by build_chalk


def build_wardrobe(rng):
    x0, y0, x1, y1, zt = WR
    w = 'wr'
    t = 0.02
    wbox(w, x0 + 0.002, y0 + 0.002, 0.0, x1 - 0.03, y0 + 0.002 + t, zt)            # south side (white carcass, oak edge)
    add(w, box(x0 + 0.002, y1 - t, 0.0, x1 - 0.03, y1, zt), 'white_cab')           # north side
    add(w, box(x0 + 0.002, y0 + t + 0.002, zt - t, x1 - 0.03, y1 - t, zt), 'white_cab')
    add(w, box(x0 + 0.002, y0 + t + 0.002, 0.0, x1 - 0.03, y1 - t, 0.06), 'white_cab')
    add(w, box(x0 + 0.002, y0 + t + 0.002, 0.06, x0 + 0.014, y1 - t, zt - t), 'white_in')        # back
    add(w, box(x0 + 0.014, 0.600, 0.06, x1 - 0.04, 0.620, zt - t), 'white_in')                   # divider
    # door 1 section: three shelves (folded stacks land on them later)
    for z in (0.50, 0.92, 1.34, 1.76):
        add(w, box(x0 + 0.014, y0 + t + 0.002, z - 0.018, x1 - 0.045, 0.600, z), 'white_in')
    # door 2 section: a top shelf and a low rail (kid height)
    add(w, box(x0 + 0.014, 0.620, 1.86, x1 - 0.045, y1 - t, 1.88), 'white_in')
    add(w, tube([(0.30, 0.625, 1.70), (0.30, y1 - t - 0.005, 1.70)], 0.012, 10), 'chrome')
    add(w, box(x1 - 0.03, y0 + 0.002, 0.0, x1 - 0.004, y1, 0.06), 'white_cab')                   # plinth face
    # doors (white door 1, chalkboard door 2 with an oak frame)
    add('wd1', box(x1 - 0.026, D1[0], 0.064, x1 - 0.004, D1[1], zt - 0.004), 'white_cab')
    add('wd1', box(x1 - 0.004, D1[1] - 0.05, 1.05, x1 + 0.006, D1[1] - 0.035, 1.25), 'oak_z')
    ya, yb = D2
    zb0, zb1 = 0.064, zt - 0.004
    fw = 0.035
    xb0, xb1 = x1 - 0.026, XB
    wbox('wd2', xb0, ya, zb0, xb1 + 0.002, ya + fw, zb1)
    wbox('wd2', xb0, yb - fw, zb0, xb1 + 0.002, yb, zb1)
    wbox('wd2', xb0, ya + fw, zb0, xb1 + 0.002, yb - fw, zb0 + fw)
    wbox('wd2', xb0, ya + fw, zb1 - fw, xb1 + 0.002, yb - fw, zb1)
    add('wd2', box(xb0, ya + fw, zb0 + fw, xb1, yb - fw, zb1 - fw), 'chalk')
    add('wd2', box(xb1 + 0.002, ya + fw + 0.02, zb0 + fw, xb1 + 0.016, ya + fw + 0.06, zb0 + fw + 0.012), 'oak_y')   # chalk ledge
    add('wd2', box(xb1 + 0.003, ya + fw + 0.03, zb0 + fw + 0.012, xb1 + 0.012, ya + fw + 0.05, zb0 + fw + 0.022), 'chalk_line')
    # interior, door 2 section (revealed by the wow): hanging clothes, a top-shelf box, two bins
    gx = 0.30
    gcols = ['cl_pink', 'cl_yellow', 'cl_mint', 'cl_blue', 'cl_purple', 'cl_red', 'cl_white']
    ys = np.linspace(0.660, 1.165, 13)
    for k, yy in enumerate(ys):
        nm = 'wr_cl2' if k < 10 else f'wr_cl3_{k - 10}'
        garment(nm, gx + 0.01 * ((k % 3) - 1), yy, 1.70, (0.44, 0.52, 0.40, 0.48)[k % 4], 0.40, gcols[k % 7])
    add('wr', box(x0 + 0.014, 0.620, 0.60, x1 - 0.045, y1 - t, 0.618), 'white_in')               # low shelf under the rail
    kp.folded('wr_bins2', 0.30, 0.76, 0.618, (0.32, 0.22, 0.035), [(250, 210, 100), (120, 160, 210), (240, 170, 180)], 6, rng, axis='y', prints=[None, 'dots'])
    kp.folded('wr_bins2', 0.30, 1.04, 0.618, (0.32, 0.24, 0.035), [(170, 214, 196), (244, 244, 242), (160, 120, 196)], 6, rng, axis='y', prints=['stripes', None])
    kp.boxed('wr_box2', (0.30, 0.90, 1.88), (0.30, 0.46, 0.16), 'dots', 'pastel', seed=6, yaw=0)
    add('wr_bins2', rbox((0.30, 0.76, 0.06 + 0.13), (0.42, 0.24, 0.26), 0.02, 3), 'bin_blue')
    add('wr_bins2', rbox((0.30, 1.04, 0.06 + 0.13), (0.42, 0.26, 0.26), 0.02, 3), 'bin_sand')
    add('wr_bins2', rbox((0.27, 0.76, 0.06 + 0.28), (0.20, 0.16, 0.07), 0.03, 3), 'toy_red')
    add('wr_bins2', rbox((0.30, 1.03, 0.06 + 0.28), (0.24, 0.18, 0.07), 0.03, 3), 'cl_purple')
    kp.boxed('wr_bins2', (0.30, 0.90, 0.39), (0.36, 0.26, 0.18), 'geo', 'pastel', seed=11, yaw=0)
    add('wr_hat', lathe([(0, 1.88), (0.13, 1.88), (0.13, 1.888), (0.075, 1.90), (0.07, 1.98), (0, 1.99)], 24, (0.34, 0.70)), 'hat')
    # interior, door 1 section: folded stacks on the shelves, shoes on the floor
    cols = [[(244, 244, 242), (240, 170, 180)], [(120, 160, 210), (250, 210, 100)], [(170, 214, 196), (160, 120, 196)],
            [(222, 200, 164), (92, 120, 160)]]
    for k, z in enumerate((0.50, 0.92, 1.34)):
        kp.folded(f'wr_st{k}', 0.32, 0.17, z, (0.32, 0.24, 0.035), cols[k], 8, rng, axis='y', prints=[None, 'dots'])
        kp.folded(f'wr_st{k}b', 0.32, 0.44, z, (0.32, 0.24, 0.035), cols[k + 1], 7, rng, axis='y', prints=['stripes', None])
    for k, (yy, m) in enumerate(((0.15, 'shoe_white'), (0.36, 'shoe_pink'))):
        for dy in (-0.04, 0.04):
            add('wr_shoes', ellipsoid((0.38, yy + dy, 0.10), (0.09, 0.035, 0.035), 12), m)
            add('wr_shoes', ellipsoid((0.38, yy + dy, 0.068), (0.095, 0.038, 0.008), 12), 'shoe_sole')
    kp.boxed('wr_box1', (0.30, 0.30, 1.76), (0.34, 0.48, 0.22), 'geo', 'kids', seed=3, yaw=0)
    build_chalk()


GARMENT_COL = {'cl_pink': (240, 170, 180), 'cl_yellow': (250, 210, 100), 'cl_mint': (170, 214, 196), 'cl_blue': (120, 160, 210),
               'cl_purple': (160, 120, 196), 'cl_red': (220, 96, 84), 'cl_white': (244, 244, 242)}
GARMENT_PRINT = {'cl_pink': 'dots', 'cl_yellow': 'stripes', 'cl_mint': 'leaves', 'cl_blue': None, 'cl_purple': 'dots',
                 'cl_red': None, 'cl_white': 'stripes'}


def garment(inst, x, y, z_top, length, width, m):
    """A kid's T-shirt or dress on a hanger, on a rail along y (shoulders along x, facing along y)."""
    kp.tee(inst, x, y, z_top, GARMENT_COL[m], axis='x', print_=GARMENT_PRINT[m], seed=int(y * 100) % 7,
           length=length, width=width * 0.95)


def _circle(c, r, a0, a1, n):
    return [(c[0] + r * math.cos(a), c[1] + r * math.sin(a)) for a in np.linspace(a0, a1, n)]


def chalk_paths():
    """The drawing on the board face (y, z): a sun, a flower and a house outline, in drawing order. No letters."""
    P = []
    sun = (1.04, 1.34)
    P.append(_circle(sun, 0.062, 0.3, 0.3 + 2 * math.pi, 16))
    for k in range(8):
        a = 2 * math.pi * k / 8 + 0.2
        P.append([(sun[0] + 0.085 * math.cos(a), sun[1] + 0.085 * math.sin(a)), (sun[0] + 0.125 * math.cos(a), sun[1] + 0.125 * math.sin(a))])
    fc = (0.86, 1.03)
    P.append(_circle(fc, 0.022, 0, 2 * math.pi, 9))
    for k in range(5):                             # five petal loops round the centre
        a = math.pi / 2 + 2 * math.pi * k / 5
        ca, sa = math.cos(a), math.sin(a)
        pts = []
        for s_ in np.linspace(math.pi, 3 * math.pi, 11):
            u, v = 0.056 + 0.032 * math.cos(s_), 0.019 * math.sin(s_)
            pts.append((fc[0] + u * ca - v * sa, fc[1] + u * sa + v * ca))
        P.append(pts)
    P.append([(fc[0], fc[1] - 0.09), (fc[0] + 0.006, fc[1] - 0.17), (fc[0] + 0.004, fc[1] - 0.26)])
    P.append([(fc[0] + 0.005, fc[1] - 0.19), (fc[0] + 0.05, fc[1] - 0.15), (fc[0] + 0.075, fc[1] - 0.16), (fc[0] + 0.006, fc[1] - 0.205)])
    hx0, hx1, hz0, hz1 = 0.96, 1.13, 0.62, 0.77
    P.append([(hx0, hz1), (hx0, hz0), (hx1, hz0), (hx1, hz1)])
    P.append([(hx0 - 0.02, hz1), ((hx0 + hx1) / 2, hz1 + 0.10), (hx1 + 0.02, hz1)])
    P.append([(hx0 - 0.02, hz1), (hx1 + 0.02, hz1)])
    P.append([(1.025, hz0), (1.025, hz0 + 0.075), (1.065, hz0 + 0.075), (1.065, hz0)])
    return P


CHALK_T = (28.50, 30.90)


def build_chalk():
    """Each stroke is split into short segments; each segment is its own piece that appears when drawn."""
    paths = chalk_paths()
    lens = [sum(math.dist(p[i], p[i + 1]) for i in range(len(p) - 1)) for p in paths]
    gap = 0.07                                     # seconds between strokes (hand moves to the next start)
    t_draw = (CHALK_T[1] - CHALK_T[0]) - gap * (len(paths) - 1)
    rate = sum(lens) / t_draw
    t = CHALK_T[0]
    STROKES.clear()
    k = 0
    for p, L in zip(paths, lens):
        tt = t
        for i in range(len(p) - 1):
            a, b = np.array(p[i]), np.array(p[i + 1])
            d = math.dist(a, b)
            nm = f'ch_{k:03d}'
            dirv = (b - a) / (d + 1e-9)
            nrm = np.array([-dirv[1], dirv[0]]) * 0.0055
            e0, e1 = a - dirv * 0.002, b + dirv * 0.002
            xo = XB + 0.0010 + 0.0005 * (k % 3)
            V = np.array([[[xo, *(e0 - nrm)], [xo, *(e0 + nrm)]],
                          [[xo, *(e1 - nrm)], [xo, *(e1 + nrm)]]], float)
            Nn = np.zeros_like(V); Nn[..., 0] = 1.0
            add(nm, grid_tris(V, Nn), 'chalk_line')
            STROKES.append((nm, tt, tt + d / rate, (tuple(a), tuple(b))))
            tt += d / rate
            k += 1
        t = tt + gap


# ------------------------------------------------------------------------------------------- the flower rug
RUG_BANDS = 8


def rug_r(a):
    return RUG_R * (0.80 + 0.20 * abs(math.cos(2.5 * a)) ** 0.7)


def build_rug():
    """Flower rug as RUG_BANDS strips along x (they appear behind the unrolling roll). A polar mesh, white petals with a
    raised yellow centre."""
    cx, cy = RUG_C
    na, nr = 120, 18
    x_lo = cx - RUG_R
    bw = 2 * RUG_R / RUG_BANDS
    for ring in range(nr):
        for k in range(na):
            a0, a1 = 2 * math.pi * k / na, 2 * math.pi * (k + 1) / na
            f0, f1 = ring / nr, (ring + 1) / nr
            pts = []
            for a, f in ((a0, f0), (a1, f0), (a1, f1), (a0, f1)):
                rr = rug_r(a) * f
                pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
            centre = f1 <= 0.34
            z = 0.014 if centre else 0.009
            m = 'rug_y' if centre else ('rug_edge' if ring >= nr - 1 else 'rug_w')
            xm = sum(p[0] for p in pts) / 4
            band = min(RUG_BANDS - 1, max(0, int((xm - x_lo) / bw)))
            P = [[(*pts[0], z), (*pts[1], z), (*pts[2], z)], [(*pts[0], z), (*pts[2], z), (*pts[3], z)]]
            add(f'rug{band}', (np.array(P), np.array([[[0, 0, 1.0]] * 3] * 2)), m)
    # edges: the outer rim and the centre's raised rim
    for k in range(na):
        a0, a1 = 2 * math.pi * k / na, 2 * math.pi * (k + 1) / na
        for f, z0, z1, m in ((1.0, 0.0, 0.009, 'rug_edge'), (0.34, 0.009, 0.014, 'rug_y')):
            p0 = (cx + rug_r(a0) * f * math.cos(a0), cy + rug_r(a0) * f * math.sin(a0))
            p1 = (cx + rug_r(a1) * f * math.cos(a1), cy + rug_r(a1) * f * math.sin(a1))
            xm = (p0[0] + p1[0]) / 2
            band = min(RUG_BANDS - 1, max(0, int((xm - x_lo) / bw)))
            nx, ny = math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2)
            P = [[(*p0, z0), (*p1, z0), (*p1, z1)], [(*p0, z0), (*p1, z1), (*p0, z1)]]
            add(f'rug{band}', (np.array(P), np.array([[[nx, ny, 0]] * 3] * 2)), m)
    # the roll (a soft cylinder along y) that travels east as the rug unrolls
    add('rug_roll', xform(lathe(rprof(0.05, -0.47, 0.47, 0.02, 4), 22, (0, 0)), T(0, cy, 0.05) @ R('x', math.pi / 2)), 'rug_roll')


# ------------------------------------------------------------------------------------------- build
GIRL = None
GIRL_LOOK = dict(top=(132, 86, 176), bottom=(62, 72, 104), shoes=(246, 246, 244), hair=(60, 40, 28), hair_style='pony',
                 sleeves='short', print=None)


def kr_hair(g):
    """A fringe over the forehead and a full ponytail with a pink tie, added to the girl's head piece (head-local
    coordinates: z up from the neck base, +y = the way she faces)."""
    p = g.p
    hx, hy, hz = p['head']
    gg = p['girth']
    zc = p['neck'] + 0.6 * hz
    yf = 0.010 * gg
    M = g.bind['head']
    parts = [
        (ellipsoid((0, yf + hy * 0.62, zc + 0.42 * hz), (hx * 0.92, hy * 0.42, hz * 0.30), 16), 'girl_hair'),        # fringe
        (ellipsoid((0, yf + hy * 0.30, zc + 0.62 * hz), (hx * 1.03, hy * 0.80, hz * 0.42), 16), 'girl_hair'),        # crown volume
        (tube([(0, -1.02 * hy, zc + 0.42 * hz), (0, -1.28 * hy, zc - 0.25 * hz), (0, -1.30 * hy, zc - 0.95 * hz),
               (0, -1.18 * hy, zc - 1.55 * hz)], [hx * 0.40, hx * 0.44, hx * 0.36, hx * 0.12], 16), 'girl_hair'),     # ponytail
        (ellipsoid((0, -1.04 * hy, zc + 0.40 * hz), (hx * 0.30, hy * 0.22, hz * 0.16), 12), 'toy_pink'),            # hair tie
    ]
    for PN, m in parts:
        add('girl_head', xform(PN, M), m)


def looks():
    """Realism kit: Poly Haven textures on the room's materials (Blender only; the preview keeps roomkit colours)."""
    if NOKIT:
        return
    oak = srgb(*OAK)
    ph.texture('floor', 'laminate_floor_02', rot=90, tint=srgb(214, 182, 142), tint_amount=0.75, rough=0.9)
    for i, ax in enumerate('xyz'):
        ph.texture(f'oak_{ax}', 'oak_veneer_01', tile=0.55, tint=oak, tint_amount=0.85, grain=i, rough=0.85, normal=0.6)
    for wm in ('wall', 'hall'):
        ph.texture(wm, 'white_plaster_02', tile=1.6, tint=rk.MATS[rk.MATIDX[wm]][1:4], detail=0.18, normal=0.35)
    ph.texture('ceiling', 'white_plaster_02', tile=1.6, tint=rk.MATS[rk.MATIDX['ceiling']][1:4], detail=0.12, normal=0.25)
    ph.texture('marble', 'marble_01', tile=0.8, tint=srgb(238, 238, 236), tint_amount=0.5, rough=0.6)
    ph.texture('chalk', 'brushed_concrete_04', tile=0.9, tint=rk.MATS[rk.MATIDX['chalk']][1:4], detail=0.35, normal=0.2, rough=1.2)
    ph.shade('duvet', sheen=0.35)
    for m_, tex, tile in (('mattress', 'cotton_jersey', 0.15), ('sheet', 'rough_linen', 0.22), ('throw', 'knitted_fleece', 0.2),
                          ('pil_white', 'rough_linen', 0.2), ('pil_yellow', 'rough_linen', 0.2), ('pil_pink', 'rough_linen', 0.2),
                          ('rug_w', 'knitted_fleece', 0.25), ('rug_y', 'knitted_fleece', 0.25), ('rug_edge', 'knitted_fleece', 0.25), ('rug_roll', 'knitted_fleece', 0.25),
                          ('cushion', 'rough_linen', 0.2), ('pouf', 'knitted_fleece', 0.2), ('plush', 'knitted_fleece', 0.12),
                          ('hat', 'hessian_230', 0.12)):
        ph.texture(m_, tex, tile=tile, tint=rk.MATS[rk.MATIDX[m_]][1:4], detail=0.5, normal=0.8)
        ph.shade(m_, sheen=0.35)
    for nm in [n for n in rk.MATIDX if n.startswith('cl_')]:
        tex = 'denim_fabric' if nm in ('cl_denim', 'cl_navy') else 'cotton_jersey'
        ph.texture(nm, tex, tile=0.07, tint=rk.MATS[rk.MATIDX[nm]][1:4], detail=0.8, normal=1.4, rough=1.1)
        ph.shade(nm, sheen=0.4)
    for nm in [n for n in rk.MATIDX if n.startswith('bin_')]:
        ph.texture(nm, 'hessian_230', tile=0.12, tint=rk.MATS[rk.MATIDX[nm]][1:4], detail=0.9, normal=1.3)
    for nm in ('cl_pink', 'cl_yellow', 'cl_mint'):                                   # printed kids' clothes
        lin = np.array(rk.MATS[rk.MATIDX[nm]][1:4], float)
        sr = tuple(int(v) for v in 255 * np.where(lin <= 0.0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - 0.055))
        ph.image(nm, textures.make_print({'cl_pink': 'dots', 'cl_yellow': 'stripes', 'cl_mint': 'leaves'}[nm], 5,
                                         [sr, (250, 250, 248), (60, 120, 190), (250, 205, 90)]),
                 tile=(0.14, 0.14), rough=0.9, sheen=0.4, normal_from='cotton_jersey')
    ph.credits(HERE)


def build():
    global GIRL
    materials()
    rng = np.random.default_rng(8)
    build_shell()
    build_platform(rng)
    build_drawer_fill(rng)
    build_bed(rng)
    build_cubbies(rng)
    build_desk(rng)
    build_window()
    build_wardrobe(rng)
    build_rug()
    add('pouf', lathe(rprof(0.16, 0.0, 0.20, 0.05, 5), 24, (1.22, 2.28)), 'pouf')
    add('_t', (np.array([[[0, 0, -5.0], [0.001, 0, -5.0], [0, 0.001, -5.0]]]), np.array([[[0, 0, 1.0]] * 3])), 'wall')
    GIRL = fg.Person('girl', 'girl', look=GIRL_LOOK)
    GIRL.build(GIRL.sit_pose(SEAT_Z, base='sit_desk'), at=(CHAIR[0], CHAIR[1] + SCOOT, 0.0), seat=SEAT_Z)
    kr_hair(GIRL)
    looks()


# ------------------------------------------------------------------------------------------- camera
def P(x, y, z, yaw, pitch, vf=84.0):
    return dict(pos=(x, y, z), yaw=yaw, pitch=pitch, vf=vf)


def look(x, y, z, tx, ty, tz, vf=84.0):
    dx, dy, dz = tx - x, ty - y, tz - z
    return P(x, y, z, math.degrees(math.atan2(dx, dy)), math.degrees(math.atan2(dz, math.hypot(dx, dy))), vf)


def orb(tx, ty, tz, r, a, z, vf=84.0):
    """Camera r metres from the target (horizontal), looking along yaw a (degrees) at it, at height z."""
    ar = math.radians(a)
    return look(tx - r * math.sin(ar), ty - r * math.cos(ar), z, tx, ty, tz, vf)


ST = [
    (0.00, 2.25, (orb(2.05, 1.15, 0.22, 1.35, 42, 1.40, 84), orb(2.05, 1.25, 0.28, 1.50, 72, 1.45, 80))),        # S1 hook: frame, boards
    (2.45, 4.40, (look(0.50, 2.00, 0.80, 1.50, 1.30, 0.22, 80), look(0.55, 1.45, 0.88, 1.50, 1.65, 0.30, 78))),       # S2 drawers, mattress
    (4.60, 6.55, (orb(2.05, 1.25, 0.55, 1.25, 12, 1.85, 82), orb(2.05, 1.35, 0.55, 1.15, 46, 1.65, 80))),        # S3a duvet, pillows
    (6.75, 8.25, (orb(2.05, 1.85, 0.70, 1.00, 72, 1.50, 76), orb(2.05, 1.90, 0.70, 0.95, 102, 1.45, 74))),       # S3b plush, throw
    (8.45, 11.55, (orb(1.30, 0.25, 0.10, 0.80, 126, 1.05, 74), orb(1.15, 0.25, 0.06, 0.62, 160, 1.00, 70))),     # S4 step
    (11.75, 14.55, (orb(2.05, 2.35, 1.05, 1.40, 14, 1.70, 82), orb(2.05, 2.35, 1.05, 1.30, 42, 1.65, 80))),      # S5a cubbies
    (14.75, 17.45, (orb(2.05, 2.35, 1.20, 0.80, 42, 1.30, 72), orb(2.10, 2.35, 1.30, 0.75, -12, 1.45, 70))),      # S5b closer
    (17.65, 19.85, (orb(1.05, 2.90, 1.00, 1.80, -12, 1.50, 78), orb(1.05, 2.90, 1.00, 1.70, 16, 1.45, 76))),     # S6a desk wall
    (20.05, 22.00, (orb(0.75, 2.80, 0.75, 1.00, 22, 1.60, 80), orb(0.75, 2.80, 0.78, 0.90, -10, 1.50, 76))),      # S6b desk top
    (22.20, 25.85, (orb(0.45, 2.05, 0.80, 1.60, -50, 1.60, 84), orb(0.55, 2.10, 0.80, 1.45, -76, 1.55, 80))),    # S7 girl in
    (26.05, 28.15, (orb(0.45, 0.70, 0.95, 1.60, -150, 1.65, 84), orb(0.45, 0.70, 0.95, 1.55, -128, 1.55, 82))),  # S8 wardrobe
    (28.35, 31.62, (look(1.85, 1.05, 1.50, 0.60, 0.92, 1.05, 84), look(1.60, 0.86, 1.38, 0.60, 0.90, 1.02, 80))),    # S9a WOW drawing
    (31.72, 34.30, (look(1.80, 1.85, 1.58, 0.50, 0.72, 1.10, 84), look(1.72, 1.42, 1.50, 0.35, 0.85, 1.05, 80))),    # S9b the door opens  # S9 WOW
    (34.55, 37.85, (orb(1.20, 0.80, 0.12, 0.82, 150, 1.20, 70), orb(1.25, 1.35, 0.12, 0.80, 120, 1.15, 70))),    # S10a drawers A, B
    (38.05, 40.55, (look(1.15, 1.50, 1.45, 1.30, 1.95, 0.15, 70), look(1.10, 1.80, 1.40, 1.30, 1.95, 0.15, 68))),      # S10b drawer C
    (40.75, 44.20, (orb(0.30, 0.32, 1.00, 1.40, -100, 1.40, 78), orb(0.30, 0.35, 1.00, 1.25, -122, 1.35, 76))),  # S11 wardrobe fill
    (44.40, 47.70, (look(1.30, 0.45, 1.70, 0.90, 1.75, 0.05, 80), look(1.10, 0.12, 1.80, 1.00, 2.70, 0.80, 84))),  # S12 rug, lights
    (47.75, OLD_DUR, (look(1.05, 0.14, 1.48, 0.95, 3.00, 0.92, 84), look(1.00, 0.50, 1.44, 0.95, 3.00, 0.90, 82))),    # S13 final wide
]
HOOK_T = 0.45
HOOK_P = look(1.05, 0.12, 1.55, 2.30, 1.60, 2.15, 84)


def _pose(a, b, s):
    c = lerp_cam(a, b, s, lift=0.0)
    c['vfov'] = a['vf'] + (b['vf'] - a['vf']) * s
    return c


def camera_old(t):
    if REST and REST_CAM:                # ROOM_CAM="x,y,z,tx,ty,tz;..." probe candidate poses at t = 0.5, 1.5, ...
        q = [float(v) for v in REST_CAM.split(';')[min(int(t), REST_CAM.count(';'))].split(',')]
        c = look(*q[:6], q[6] if len(q) > 6 else 84); c['vfov'] = c.pop('vf')
        return c
    if REST:
        st = ST[min(len(ST) - 1, int(t))][2]
        c = dict(st[1] if REST_END else st[0])
        c['vfov'] = c.pop('vf')
        return c
    if t < HOOK_T:                       # frame 1 looks level at the empty room, then tilts down with the falling frame
        A = HOOK_P
        Bc = _pose(*ST[0][2], c01(t / (ST[0][1] - ST[0][0])))
        c = lerp_cam(A, Bc, eoc(t / HOOK_T), lift=0.0)
        c['vfov'] = A['vf'] + (Bc['vfov'] - A['vf']) * eoc(t / HOOK_T)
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



# time warp: the timeline is authored on a 50 s clock (old); the video plays some sections faster (new clock, 46 s)
WARP_SPEED = [(0.0, 1.0), (4.6, 1.30), (8.45, 1.50), (11.55, 1.15), (17.45, 1.10), (22.2, 1.0), (34.3, 1.10), (44.2, 1.0)]


def _knots():
    ko, kn = [0.0], [0.0]
    for i, (t0, sp) in enumerate(WARP_SPEED):
        t1 = WARP_SPEED[i + 1][0] if i + 1 < len(WARP_SPEED) else OLD_DUR
        ko.append(t1); kn.append(kn[-1] + (t1 - t0) / sp)
    return np.array(ko), np.array(kn)


KO, KN = _knots()


def warp(t_new):
    """new-clock time -> old-clock time"""
    return float(np.interp(t_new, KN, KO, right=KO[-1] + (t_new - KN[-1])))


def unwarp(t_old):
    return float(np.interp(t_old, KO, KN, right=KN[-1] + (t_old - KO[-1])))


def camera(t):
    return camera_old(t if REST else warp(t))


# ------------------------------------------------------------------------------------------- lights (fixed slots)
LSKY = (10.0, 10.6, 11.6)
LSUN = (80000.0, 70000.0, 54000.0)
LFILL = (1.9, 1.88, 1.84)
LCEIL = (1.1, 1.1, 1.1)
LBOX = (7.5, 7.2, 6.8)
LLAMP = (90.0, 78.0, 56.0)
LHALL = (3.0, 3.0, 2.9)
LDISC = (6.0, 5.8, 5.4)

SPANS = dict(drA=(0, 0), drB=(0, 0), drC=(0, 0), step=(0, 0), wr2=(1e9, 1e9), wr1=(1e9, 1e9), cub=(0, 0), lamp=1e9,
             disc=1e9, desk=1e9)


def k(L, f):
    return tuple(v * f for v in L)


def ramp(t, on, off=1e9, r=0.08):
    return c01((t - on) / r) * (1 - c01((t - off) / r))


def lights(mats4, vis):
    t = mats4['_t'][0, 3] if '_t' in mats4 else (0.0 if not REST else 30.0)
    if REST:
        t = 47.0
    Ls = []
    Ls.append(rect_light((WX0, D + 0.22, WZ0), (WX1 - WX0, 0, 0), (0, 0, WZ1 - WZ0), LSKY, always=1))              # 0 sky
    sc = np.array([(WX0 + WX1) / 2, D + 0.15, (WZ0 + WZ1) / 2]) - SUN_DIR * 3.0
    Ls.append(spot_rect(tuple(sc), tuple(SUN_DIR), 0.06, LSUN, 0.0))                                              # 1 sun
    Ls.append(rect_light((0.3, 0.3, H - 0.03), (0, D - 0.6, 0), (W - 0.6, 0, 0), LCEIL))                          # 2 ceiling fill
    Ls.append(rect_light((0.006, 0.3, 0.5), (0, D - 0.6, 0), (0, 0, 1.8), LFILL))                                 # 3 west fill (+x)
    Ls.append(rect_light((W - 0.006, 0.3, 0.7), (0, 0, 1.7), (0, D - 0.6, 0), LFILL))                             # 4 east fill (-x)
    Ls.append(rect_light((0.3, 0.006, 0.5), (0, 0, 1.9), (W - 0.6, 0, 0), LFILL))                                 # 5 south fill (+y)
    f = max(ramp(t, *SPANS['drA'], 0.1), ramp(t, *SPANS['drB'], 0.1), ramp(t, *SPANS['drC'], 0.1), ramp(t, *SPANS['step'], 0.1))
    Ls.append(rect_light((0.62, 0.4, 0.75), (0, 1.9, 0), (0.55, 0, 0), k(LBOX, 0.35 + 0.65 * f)))                  # 6 over the open drawers (down)
    a = ramp(t, *SPANS['wr2'], 0.12)
    Ls.append(rect_light((0.05, D2[0] + 0.02, 2.24), (0, D2[1] - D2[0] - 0.06, 0), (0.48, 0, 0), k(LBOX, a * 2.6)))   # 7 wardrobe 2 LED
    a = ramp(t, *SPANS['wr1'], 0.12)
    Ls.append(rect_light((0.05, D1[0] + 0.04, 2.24), (0, D1[1] - D1[0] - 0.06, 0), (0.48, 0, 0), k(LBOX, a * 2.6)))   # 8 wardrobe 1 LED
    Ls.append(rect_light((0.05, DESK[1] + 0.05, DESK[4] - 0.05), (0, 0.3, 0), (1.4, 0, 0), k(LBOX, 0.4 * ramp(t, SPANS['desk'], 1e9, 0.1))))  # 9 desk glow
    Ls.append(sphere_light((0.18, 2.90, DESK[4] + 0.27), 0.02, k(LLAMP, ramp(t, SPANS['lamp'], 1e9, 0.06))))      # 10 lamp
    Ls.append(rect_light((1.20, 1.45, H - 0.025), (0, 0.2, 0), (0.2, 0, 0), k(LDISC, 2.0 * ramp(t, SPANS['disc'], 1e9, 0.08))))  # 11 ceiling disc
    Ls.append(rect_light((-1.5, DOOR_Y[0] - 0.6, H - 0.02), (0, DOOR_Y[1] - DOOR_Y[0] + 1.2, 0), (1.2, 0, 0), LHALL))  # 12 hall
    a = ramp(t, *SPANS['cub'], 0.15)
    Ls.append(rect_light((PX0 + 0.1, 1.70, 1.75), (0.9, 0, 0), (0, 0.5, -0.45), k(LFILL, 3.6 * a)))               # 13 cubby fill (toward +y, down)
    a = ramp(t, 26.0, 44.5, 0.3)
    Ls.append(rect_light((1.45, 0.10, 0.3), (0, 0, 1.8), (0, 1.3, 0), k(LFILL, 2.2 * a)))               # 14 fill into the open wardrobe (-x)
    return Ls


BLENDER = dict(
    exposure=-1.18,
    persistent=False,
    look='AgX - Medium High Contrast',
    separate=['backdrop'],
    fill_lights=[2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 13, 14],
    wood_scale=(55.0, 1.6),
    bake_rect={'backdrop': (-3.0, 7.0, -2.0, 6.0)},
    bake_px={'backdrop': 0.006, 'floor': 0.0015},
    shutter=0.5,
    geo_bevel=0.004,
    geo_bevel_skip=('girl_', 'room', 'floor', 'rug', 'duvet', 'pil', 'plush', 'throw', 'ch_', 'blind', 'cornice', 'ceil',
                    'mattress', 'dB_', 'wr_st', 'wr_cl', 'pouf', 'cb_rings', 'dA_'),
    transparent_bounces=4,
)


# ------------------------------------------------------------------------------------------- motion helpers
I4 = np.eye(4)


def kr_drawer(t_open, t_close, off, out=0.30, shut=0.22):
    """Offset matrix of a drawer: out (ease-out back) at t_open, back in at t_close with a small settle."""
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


def kr_swing(spans, ang, t_pop=None, dur_open=0.32, dur_shut=0.22, ease=None):
    """Door angle (radians) over time: spans = [(t_open, t_close), ...]; t_pop: pops in already open and slams at
    spans[0][1]. Opening eases out with a small overshoot; shutting accelerates and bounces off the frame."""
    def a(t):
        v = 0.0
        for (o, c_) in spans:
            if t >= o:
                v = (ang * (ease(c01((t - o) / dur_open)) if ease else eob(c01((t - o) / dur_open), 0.9))) if o != t_pop else ang
            if t >= c_:
                u = c01((t - c_) / dur_shut)
                v = ang * (1 - u * u)
                if u >= 1:
                    tau = t - c_ - dur_shut
                    v = -ang * 0.02 * math.exp(-tau / 0.05) * abs(math.sin(math.pi * tau / 0.09))
        return v
    return a


# girl: the drawing stance, IK keyframes for the right hand (precomputed once)
G_DRAW = (0.86, 1.22, -134.0)
G_BACK = (0.90, 1.62, -150.0)
G_SIDE = (0.40, 2.08, 90.0)
_IK = None


def _hand(q, at):
    Mr = GIRL.root(q, at, 0.0, None)
    Ms = GIRL.fk(q, Mr)
    tip = -(GIRL.p['fore'] + GIRL.p['hand'][2] * 1.75)
    return (Ms['farm_r'] @ np.array([0, 0, tip, 1.0]))[:3]


def chalk_target(t):
    """Fingertip target on (or just off) the board face at time t, plus contact weight."""
    segs = STROKES
    for i, (nm, t0, t1, (a, b)) in enumerate(segs):
        if t0 <= t <= t1:
            u = (t - t0) / max(1e-6, t1 - t0)
            yz = np.array(a) + (np.array(b) - np.array(a)) * u
            return np.array([XB + 0.012, *yz])
        if i + 1 < len(segs) and t1 < t < segs[i + 1][1]:
            a2 = np.array(segs[i + 1][3][0]); b1 = np.array(b)
            u = (t - t1) / max(1e-6, segs[i + 1][1] - t1)
            yz = b1 + (a2 - b1) * smooth(u)
            return np.array([XB + 0.012 + 0.05 * math.sin(math.pi * u), *yz])
    if t < segs[0][1]:
        return np.array([XB + 0.06, *segs[0][3][0]])
    return np.array([XB + 0.08, *segs[-1][3][1]])


def ik_table():
    global _IK
    if _IK is not None:
        return _IK
    from scipy.optimize import minimize
    base = dict(fg.POSES['stand'], sh_l_out=8, elbow_l=14)
    ts = np.arange(CHALK_T[0] - 0.05, CHALK_T[1] + 0.06, 0.03)
    keys = ('sh_r', 'sh_r_out', 'elbow_r', 'spine', 'spine_twist', 'neck')
    v = np.array([60.0, 10.0, 30.0, 6.0, 0.0, 10.0])
    out = []
    for t in ts:
        tg = chalk_target(t)

        def cost(x):
            q = dict(base, **dict(zip(keys, x)))
            q['neck'] = x[5]
            h = _hand(q, G_DRAW)
            reg = 1e-6 * np.sum((x - v) ** 2) + 1e-7 * (x[3] ** 2 + x[4] ** 2)
            pen = sum(max(0, -x[2]) ** 2 for _ in [0]) * 1e-3 + max(0, x[3] - 35) ** 2 * 1e-3
            return float(np.sum((h - tg) ** 2)) + reg + pen
        r = minimize(cost, v, method='Nelder-Mead', options=dict(xatol=0.05, fatol=1e-9, maxiter=900))
        v = r.x
        out.append((t, dict(zip(keys, v))))
    _IK = (base, out)
    return _IK


def ik_pose(t):
    base, tab = ik_table()
    ts = [a for a, _ in tab]
    i = int(np.clip(np.searchsorted(ts, t) - 1, 0, len(ts) - 2))
    u = c01((t - ts[i]) / (ts[i + 1] - ts[i]))
    q = dict(base)
    for kk in tab[i][1]:
        q[kk] = tab[i][1][kk] * (1 - u) + tab[i + 1][1][kk] * u
    return q


def sit_q():
    q = dict(GIRL.sit_pose(SEAT_Z, base='sit_desk'))
    return q


def write_pose(t):
    q = sit_q()
    w = math.sin(2 * math.pi * t * 2.6)
    q['sh_r'] = q.get('sh_r', 30) + 6
    q['elbow_r'] = q.get('elbow_r', 60) + 8 * w
    q['elbow_l'] = q.get('elbow_l', 60) - 3
    q['neck'] = 22 + 3 * math.sin(2 * math.pi * t * 0.5)
    q['spine'] = q.get('spine', 10) + 6
    return q


T_IN = (22.35, 23.85)          # walks in
T_SIT = (24.00, 24.55)         # sits (slides on from the west side)
T_SCOOT = (24.60, 24.90)
T_UP = (26.05, 26.50)          # gets up (slides off to the west side)
T_WALK2 = (26.50, 28.10)
T_TURN = (28.10, 28.40)
T_STEP = (31.00, 31.60)
T_HOP = (33.35, 33.75)
T_DESK = 34.42                  # back at the desk for the rest of the video


def girl_M(q, at, seat=None):
    return GIRL.root(q, at, 0.0, seat)


def girl_state(t):
    """(pose, pelvis 4x4, visible) for the girl at time t."""
    stand = fg.POSES['stand']
    seat_at = lambda s: (CHAIR[0], CHAIR[1] + SCOOT * s, 0.0)
    if t < T_IN[0]:
        return stand, girl_M(stand, (-0.8, 1.72, 90)), False
    if t < T_IN[1] + 0.15:
        return WALK1[0](t), girl_M(WALK1[0](t), WALK1[1](t)), True
    if t < T_SIT[0]:
        return stand, girl_M(stand, (G_SIDE[0], G_SIDE[1], 90 - 90 * smooth((t - T_IN[1] - 0.15) / (T_SIT[0] - T_IN[1] - 0.15)))), True
    sq = sit_q()
    if t < T_SIT[1]:
        u = smooth((t - T_SIT[0]) / (T_SIT[1] - T_SIT[0]))
        q = fg.lerp_pose(stand, sq, u)
        Ma = girl_M(stand, (G_SIDE[0], G_SIDE[1], 0.0))
        Mb = girl_M(sq, seat_at(0), SEAT_Z)
        M = Ma.copy(); M[:3, 3] = Ma[:3, 3] * (1 - u) + Mb[:3, 3] * u
        M[:3, :3] = Mb[:3, :3]
        return q, M, True
    if t < T_UP[0]:
        s = smooth((t - T_SCOOT[0]) / (T_SCOOT[1] - T_SCOOT[0]))
        q = write_pose(t) if t > T_SCOOT[1] + 0.15 else sq
        return q, girl_M(sq, seat_at(s), SEAT_Z), True
    if t < T_UP[1]:
        u = smooth((t - T_UP[0]) / (T_UP[1] - T_UP[0]))
        q = fg.lerp_pose(sq, stand, u)
        Ma = girl_M(sq, seat_at(1), SEAT_Z)
        Mb = girl_M(stand, (G_SIDE[0], G_SIDE[1] + 0.05, 0.0))
        M = Mb.copy(); M[:3, 3] = Ma[:3, 3] * (1 - u) + Mb[:3, 3] * u
        return q, M, True
    if t < T_TURN[0]:
        return WALK2[0](t), girl_M(WALK2[0](t), WALK2[1](t)), True
    if t < CHALK_T[0] - 0.05:
        u = smooth((t - T_TURN[0]) / (T_TURN[1] - T_TURN[0]))
        h0 = WALK2[1](T_TURN[0] - 1e-3)[2]
        dyaw = (G_DRAW[2] - h0 + 180) % 360 - 180
        q = fg.lerp_pose(stand, ik_pose(CHALK_T[0] - 0.05), c01((t - T_TURN[0]) / (CHALK_T[0] - 0.05 - T_TURN[0])))
        return q, girl_M(stand, (G_DRAW[0], G_DRAW[1], h0 + dyaw * u)), True
    if t < T_STEP[0]:
        q = ik_pose(t)
        return q, girl_M(q, G_DRAW), True
    if t < T_DESK:
        u = smooth((t - T_STEP[0]) / (T_STEP[1] - T_STEP[0]))
        q0 = ik_pose(T_STEP[0] - 1e-3)
        q = fg.lerp_pose(q0, dict(stand, sh_l_out=8, sh_r_out=8), u)
        if t < T_STEP[1]:                                      # two small backward steps
            ph_ = (t - T_STEP[0]) / (T_STEP[1] - T_STEP[0])
            q = fg.lerp_pose(q, fg.walk_pose(ph_ * 2.0 * math.pi * 1.0, 0.5), math.sin(math.pi * ph_))
        at = tuple(np.array(G_DRAW) + (np.array(G_BACK) - np.array(G_DRAW)) * u)
        M = girl_M(q, at)
        if T_HOP[0] <= t < T_HOP[1]:                           # a happy little hop with both arms up
            v = (t - T_HOP[0]) / (T_HOP[1] - T_HOP[0])
            M = T(0, 0, 0.09 * math.sin(math.pi * v)) @ M
            q = fg.lerp_pose(q, dict(q, sh_l=150, sh_r=150, sh_l_out=25, sh_r_out=25, elbow_l=20, elbow_r=20), math.sin(math.pi * v))
        return q, M, True
    q = write_pose(t)
    return q, girl_M(sq, seat_at(1), SEAT_Z), True


WALK1 = WALK2 = None


def setup_walks():
    global WALK1, WALK2
    WALK1 = fg.walk([(T_IN[0], (-0.75, 1.72, 90.0)), (T_IN[1], (G_SIDE[0], G_SIDE[1], 90.0))], GIRL)
    WALK2 = fg.walk([(T_WALK2[0], (G_SIDE[0], G_SIDE[1] + 0.05, 150.0)), (T_WALK2[1], (G_DRAW[0], G_DRAW[1], 152.0))], GIRL)


# ------------------------------------------------------------------------------------------- timeline
WD1_T = [(41.00, 43.65)]
WD2_T = [(31.80, 40.70)]
WR_IN = (26.05, 26.40)
DRA = (34.85, 36.35)
DRB = (36.55, 37.65)
DRC = (38.25, 40.05)
STEPDR = (9.55, 10.75)
UNROLL = (44.70, 45.70)


def timeline():
    tl = Timeline(rk, FPS)
    tl.custom('_t', lambda t: (T(t, 0, 0), False))
    if REST:
        tl.custom('cdisc_lit', lambda t: (I4, False))
        tl.custom('rug_roll', lambda t: (I4, False))
        return tl
    cen, ev = tl.cen, tl.ev
    drop, fly, slide, from_camera = tl.drop, tl.fly, tl.slide, tl.from_camera
    cam_pos = lambda t: np.array(camera_old(t)['pos'])

    def appear(name, t_on, t_off=None):
        tl.custom(name, lambda t: (I4, t >= t_on and (t_off is None or t < t_off)))

    def ride(name, base, rider):
        tl.custom(name, lambda t: (rider(t) @ base(t)[0], base(t)[1]))

    # ================= S1 (0-2.25): the steel frame slams down, boards, fascia, drawer A
    drop('pframe', 0.04, 0.28, 1.25, 0.03, 1.0, 'deep')
    for kk in range(3):
        t1 = 0.62 + 0.20 * kk
        drop(f'pboard{kk}', t1 - 0.17, t1, 0.60, 0.05, 0.55, 'clack')
    slide('pfascia', 1.15, 1.38, (-0.5, 0, 0), 0.8, 0.6, 'clack')
    ev(1.40, 'fascia_tick', 0.35, 'tick')
    dr_in = [(1.75, 2.02), (2.70, 2.95), (3.05, 3.30)]
    dr_open = [DRA, DRB, DRC]
    drf = []
    for kk in range(3):
        a0, a1 = dr_in[kk]
        sl = tl.slide(f'pdr{kk}', a0, a1, (-0.6, 0, 0), 0.6, 0.75, 'thud')
        op = kr_drawer(dr_open[kk][0], dr_open[kk][1], (-DR_OUT, 0, 0))
        fn = (lambda t, sl=sl, op=op: (op(t) @ sl(t)[0], sl(t)[1]))
        tl.custom(f'pdr{kk}', fn)
        drf.append(op)
        ev(a1 + 0.12, f'pdr{kk}_knob', 0.3, 'pip')
    # ================= S2 (2.45-4.7): mattress
    drop('mattress', 3.72, 3.95, 0.9, 0.06, 0.9, 'thud')
    ev(4.05, 'mattress_boing', 0.35, 'boing')
    # ================= S3 (4.95-8.25): bedding
    drop('duvet', 4.85, 5.15, 0.45, 0.04, 0.6, 'swish', tilt=0.15)
    ev(5.25, 'duvet_puff', 0.3, 'pip')
    drop('pil0', 5.85, 6.05, 0.55, 0.10, 0.45, 'tick')
    drop('pil1', 6.10, 6.30, 0.55, 0.10, 0.45, 'boing')
    drop('pil2', 6.40, 6.58, 0.50, 0.10, 0.40, 'pip')
    drop('pil3', 6.65, 6.83, 0.50, 0.10, 0.40, 'pip')
    drop('plush', 7.05, 7.25, 0.55, 0.12, 0.5, 'boing')
    drop('throw', 7.55, 7.78, 0.40, 0.04, 0.45, 'swish', tilt=0.25)
    # ================= S4 (8.45-11.55): the step and its drawer
    fs = drop('step', 8.72, 8.95, 0.70, 0.04, 0.9, 'thud')
    drop('steppad', 9.12, 9.30, 0.35, 0.12, 0.45, 'boing')
    sdo = kr_drawer(STEPDR[0], STEPDR[1], (-0.28, 0, 0))
    tl.custom('stepdr', lambda t: (sdo(t) @ fs(t)[0], fs(t)[1]))
    SPANS['step'] = (STEPDR[0], STEPDR[1] + 0.2)
    ev(STEPDR[0] + 0.08, 'stepdr_open', 0.55, 'swish')
    for kk in range(2):
        f_ = drop(f'slip{kk}', 9.95 + 0.20 * kk, 10.12 + 0.20 * kk, 0.30, 0.10, 0.35, 'pip')
        ride(f'slip{kk}', f_, sdo)
    ev(STEPDR[1] + 0.22, 'stepdr_shut', 0.75, 'thud')
    ev(11.10, 'step_bip', 0.35, 'bip')
    # ================= S5 (11.75-17.45): headboard cubbies fill
    drop('cub', 11.95, 12.22, 0.80, 0.03, 1.0, 'deep')
    SPANS['cub'] = (11.9, 17.6)
    from_camera('cb_books0', 12.55, 12.75, cam_pos(12.7), 0.35, 0.45, 'riffle')
    for kk in range(3):
        t1 = 12.95 + 0.30 * kk
        from_camera(f'cb_bin{kk}', t1 - 0.20, t1, cam_pos(t1), 0.40, 0.0, 'none')
        ev(t1, f'cb_bin{kk}_note', 0.5, 'pluck_step')
        tl.events[-1]['note'] = kk + 1
    drop('cb_duck', 13.90, 14.08, 0.35, 0.12, 0.5, 'boing')
    drop('cb_ele', 14.15, 14.32, 0.30, 0.06, 0.4, 'clack')
    drop('cb_blocks', 15.00, 15.18, 0.35, 0.08, 0.45, 'clack')
    ev(15.08, 'blocks2', 0.3, 'clack')
    drop('cb_rings', 15.40, 15.58, 0.35, 0.06, 0.4, 'tick')
    for kk in range(3):
        ev(15.62 + 0.08 * kk, f'ring{kk}', 0.3, 'pluck_step'); tl.events[-1]['note'] = 5 + kk
    drop('cb_ball', 16.05, 16.25, 0.50, 0.20, 0.5, 'boing')
    drop('cb_jar', 16.45, 16.62, 0.35, 0.05, 0.4, 'tink')
    drop('cb_plant', 16.80, 16.98, 0.35, 0.05, 0.4, 'tick')
    # ================= S6 (17.65-22.0): tower, desk, sill, blind, desk things, chair
    slide('tower', 17.80, 18.12, (-0.7, 0, 0), 0.7, 1.0, 'deep')
    from_camera('desk', 18.25, 18.50, cam_pos(18.4), 0.35, 0.85, 'thud')
    SPANS['desk'] = 18.5
    ev(18.62, 'led_on', 0.35, 'bip')
    slide('deskdr', 18.70, 18.88, (0, -0.35, 0), 1.0, 0.45, 'clack')
    drop('sill', 18.92, 19.08, 0.30, 0.03, 0.45, 'tink')
    tb0 = 19.20
    for g in range(BLIND_G):
        appear(f'blind{g}', tb0 + 0.06 * g)

    def bar(t):
        if t < tb0:
            return I4, False
        u = c01((t - tb0) / (0.06 * BLIND_G))
        dz = (WZ1 - 0.06 - (WZ0 + 0.02)) * (1 - u)
        if u >= 1:
            tau = t - tb0 - 0.06 * BLIND_G
            dz = 0.01 * math.exp(-tau / 0.05) * abs(math.sin(math.pi * tau / 0.1))
        return T(0, 0, dz), True
    tl.custom('blind_bar', bar)
    appear('blind_cord', tb0)
    ev(tb0 + 0.02, 'blind_down', 0.5, 'zip'); tl.events[-1]['len'] = 0.36
    ev(tb0 + 0.06 * BLIND_G, 'blind_end', 0.45, 'click')
    drop('tw_basket', 18.12, 18.28, 0.30, 0.05, 0.35, 'tick')
    from_camera('tw_books0', 19.56, 19.72, cam_pos(19.65), 0.30, 0.4, 'riffle')
    from_camera('tw_books1', 19.70, 19.84, cam_pos(19.78), 0.30, 0.4, 'riffle')
    drop('tw_vase', 19.30, 19.46, 0.30, 0.05, 0.35, 'tink')
    ch = tl.slide('chair', 20.20, 20.52, (0, -0.7, 0), 0.6, 0.6, 'thud')
    ev(20.52, 'chair_scrape', 0.4, 'scrape'); tl.events[-1]['len'] = 0.32
    drop('lamp', 20.72, 20.90, 0.35, 0.05, 0.4, 'tink')
    drop('dplant', 20.95, 21.12, 0.30, 0.05, 0.35, 'tick')
    drop('cup', 21.15, 21.30, 0.25, 0.06, 0.3, 'clink')
    drop('apple', 21.32, 21.46, 0.30, 0.20, 0.3, 'pip')
    drop('notebook', 21.48, 21.60, 0.25, 0.03, 0.3, 'tick')
    drop('crayons', 21.62, 21.74, 0.25, 0.08, 0.3, 'pip')
    drop('deskbooks', 20.58, 20.70, 0.30, 0.03, 0.35, 'riffle')
    tl.custom('chair', lambda t: (T(0, SCOOT * smooth((t - T_SCOOT[0]) / (T_SCOOT[1] - T_SCOOT[0])) if T_SCOOT[0] <= t < T_UP[0] or t >= T_DESK else 0, 0) @ ch(t)[0], ch(t)[1]))
    # ================= S7 (22.2-25.85): the girl walks in, sits, writes; the lamp comes on
    setup_walks()
    cache = {}

    def gs(t):
        if t not in cache:
            if len(cache) > 32:
                cache.clear()
            q, M, v = girl_state(t)
            cache[t] = (GIRL.transforms(q, M), v)
        return cache[t]
    for nm in GIRL.pieces:
        tl.custom(nm, lambda t, nm=nm: (gs(t)[0][nm], gs(t)[1]))
    ev(T_IN[0] + 0.3, 'girl_in', 0.35, 'bip')
    ev(T_SIT[1], 'girl_sit', 0.45, 'boing')
    ev(T_SCOOT[1], 'scoot', 0.5, 'roll')
    SPANS['lamp'] = 25.10
    ev(25.10, 'lamp_on', 0.5, 'chime')
    ev(25.45, 'write1', 0.25, 'tick'); ev(25.70, 'write2', 0.25, 'tick')
    # ================= S8 (26.05-28.15): the wardrobe slides in, both doors slam shut
    ev(T_UP[1], 'girl_up', 0.3, 'pip')

    def wr_off(t):
        if t < WR_IN[0]:
            return None
        u = (t - WR_IN[0]) / (WR_IN[1] - WR_IN[0])
        return T(0.55 * (1 - eob(u, 0.6)), 0, 0) if u < 1 else T(0, 0, 0.0)
    ev(WR_IN[1], 'wardrobe', 1.0, 'deep')
    tl.custom('wr', lambda t: (wr_off(t), True) if wr_off(t) is not None else (I4, False))
    a1, a2 = kr_swing(WD1_T, -math.radians(92)), kr_swing(WD2_T, -math.radians(92),
                                                                         dur_open=1.25, ease=lambda u: smooth(u) * (1 + 0.03 * math.sin(math.pi * u)))
    h1, h2 = np.array([0.598, D1[0] - 0.002, 0.0]), np.array([XB + 0.002, D2[0] - 0.002, 0.0])

    def door(t, ang, hinge, t_pop):
        if wr_off(t) is None or t < t_pop:
            return I4, False
        M = about(hinge, R('z', ang(t)))
        return wr_off(t) @ M, True
    tl.custom('wd1', lambda t: door(t, a1, h1, WR_IN[0]))
    tl.custom('wd2', lambda t: door(t, a2, h2, WR_IN[0]))
    ev(WR_IN[1] + 0.10, 'wr_latch', 0.5, 'click')
    ev(26.95, 'wr_boing', 0.4, 'boing')
    # ================= S9 (28.35-34.3): WOW: chalk drawing, step back, the chalkboard door swings open
    for (nm, t0, t1, _) in STROKES:
        tm = (t0 + t1) / 2
        tl.custom(nm, lambda t, tm=tm: (door(t, a2, h2, WR_IN[0])[0], t >= tm and wr_off(t) is not None))
    gi = 0
    tprev = -1
    for (nm, t0, t1, _) in STROKES:                             # one scratch per stroke start
        if t0 - tprev > 0.06:
            ev(t0, f'chalk{gi}', 0.5, 'kr_chalk'); gi += 1
        tprev = t1
    for e in tl.events:
        if e['kind'] == 'kr_chalk':
            e['dur'] = 0.22
    ev(T_STEP[0] + 0.15, 'step_back', 0.3, 'pip')
    o2 = WD2_T[0][0]
    ev(o2 + 0.05, 'door_creak', 0.55, 'creak'); tl.events[-1]['dur'] = 1.0
    ev(o2 + 1.25, 'door_open', 0.6, 'chime2')
    SPANS['wr2'] = (o2 + 0.25, WD2_T[0][1] + 0.2)
    for nm in ('wr_cl2', 'wr_box2', 'wr_bins2', 'wr_cl3_0', 'wr_cl3_1', 'wr_cl3_2'):
        tl.custom(nm, lambda t: (wr_off(t) if wr_off(t) is not None else I4, t >= o2 - 0.2))
    drop('wr_hat', 33.12, 33.30, 0.40, 0.15, 0.5, 'boing')
    ev(T_HOP[0] + 0.2, 'hop', 0.45, 'boing')
    # ================= S10 (34.55-40.55): the platform drawers, one by one
    SPANS['drA'] = (DRA[0], DRA[1] + 0.2); SPANS['drB'] = (DRB[0], DRB[1] + 0.2); SPANS['drC'] = (DRC[0], DRC[1] + 0.2)
    for kk, (o, c_) in enumerate((DRA, DRB, DRC)):
        ev(o + 0.08, f'dr{kk}_open', 0.6, 'swish')
        ev(c_ + 0.22, f'dr{kk}_shut', 0.85, 'thud')
    items = [('dA_blocks', 0, 35.15, 'clack'), ('dA_ball', 0, 35.35, 'boing'), ('dA_plush', 0, 35.55, 'pip'), ('dA_truck', 0, 35.78, 'tick'),
             ('dB_st0', 1, 36.85, 'tick'), ('dB_st1', 1, 37.03, 'tick'), ('dB_st2', 1, 37.21, 'tick'),
             ('dC_pk0', 2, 38.55, 'pip'), ('dC_pk1', 2, 38.70, 'tick'), ('dC_pk2', 2, 38.85, 'pip'), ('dC_pk3', 2, 39.00, 'tick'),
             ('dC_bx0', 2, 39.20, 'clack'), ('dC_bx1', 2, 39.38, 'tick')]
    for nm, kk, t1, kind in items:
        f_ = drop(nm, t1 - 0.17, t1, 0.35, 0.08, 0.35, kind)
        ride(nm, f_, drf[kk])
    ev(40.30, 'drawers_done', 0.35, 'bip')
    # ================= S11 (40.75-44.2): the wardrobe fills
    SPANS['wr1'] = (WD1_T[0][0] + 0.1, WD1_T[0][1] + 0.2)
    ev(WD1_T[0][0] + 0.08, 'wd1_open', 0.55, 'swish')
    for kk in range(3):
        for sfx, t1 in (('', 41.30 + 0.32 * kk), ('b', 41.46 + 0.32 * kk)):
            drop(f'wr_st{kk}{sfx}', t1 - 0.16, t1, 0.28, 0.05, 0.35, 'tick')
    drop('wr_shoes', 42.28, 42.44, 0.25, 0.08, 0.35, 'pip')
    ev(42.36, 'shoes2', 0.3, 'pip')
    ev(42.60, 'shoes3', 0.3, 'bip')
    from_camera('wr_box1', 43.00, 43.18, cam_pos(43.1), 0.30, 0.5, 'thud')
    ev(WD1_T[0][1] + 0.22, 'wd1_shut2', 0.85, 'thud'); ev(WD2_T[0][1] + 0.22, 'wd2_shut2', 0.95, 'thud')
    ev(WD1_T[0][1] + 0.26, 'wd1_latch2', 0.5, 'click')
    # ================= S12 (44.4-47.6): the rug unrolls; a pouf; lights on
    x_lo, x_hi = RUG_C[0] - RUG_R, RUG_C[0] + RUG_R
    bw = (x_hi - x_lo) / RUG_BANDS
    u0, u1 = UNROLL

    def roll_x(t):
        return x_lo + (x_hi - x_lo) * smooth(c01((t - u0) / (u1 - u0)))
    for b_ in range(RUG_BANDS):
        xb = x_lo + bw * (b_ + 0.5)
        tl.custom(f'rug{b_}', lambda t, xb=xb: (I4, t >= u0 and roll_x(t) >= xb))

    def roll(t):
        if t < u0 - 0.20:
            return I4, False
        if t < u0:
            q = (t - u0 + 0.20) / 0.20
            return T(x_lo, 0, 0.35 * (1 - q * q)), True
        u = c01((t - u0) / (u1 - u0))
        if u >= 1:
            return I4, False
        s = 1.0 - 0.6 * u
        x = roll_x(t)
        c = (0.0, RUG_C[1], 0.0)
        return T(x, 0, 0) @ about(c, S(s, 1.0, s)) @ about((0, RUG_C[1], 0.05), R('y', -(x - x_lo) / 0.05)), True
    tl.custom('rug_roll', roll)
    ev(u0, 'roll_land', 0.5, 'thud')
    ev(u0 + 0.05, 'unroll', 0.55, 'swish')
    ev(u1, 'rug_flat', 0.4, 'tick')
    drop('pouf', 45.85, 46.05, 0.45, 0.12, 0.55, 'boing')
    SPANS['disc'] = 46.55
    appear('cdisc_lit', 46.55)
    ev(46.55, 'lights_on', 0.6, 'chime')
    # ================= S13 (47.8-50): the drifting wide
    ev(47.85, 'final', 0.5, 'chime2')
    for nm, f in list(tl.anims.items()):                   # play the old clock at the new speed
        tl.anims[nm] = (lambda t, f=f: f(warp(t)))
    for e in tl.events:
        e['t'] = round(unwarp(e['t']), 3)
    return tl


def music_cfg():
    return dict(bpm=BPM, MUSIC=dict(drop_at=0, chords=[[60, 64, 67, 71], [55, 59, 62, 67], [57, 60, 64, 69], [53, 57, 60, 65]],
                                    roots=[48, 43, 45, 41], pluck_bars=[0, 1, 12, 13], riser=False))


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(out, exist_ok=True)
    build()
    rk.write_scene(os.path.join(out, 'scene.bin'))
    timeline().export(DUR, camera, lights, out)
    json.dump(music_cfg(), open(os.path.join(out, 'music.json'), 'w'))
