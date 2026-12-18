"""Bedroom With the Blue Door (R3): a replica of the reference channel's #3 bedroom Short, built from scratch.

A 3.4 x 4.3 m bedroom. A slatted lift-up bed slams down in the bed nook and makes itself; an arched storage partition
rises between the nook and the dressing aisle, the blue entrance door swings shut beside it, and its cubbies fill with
bins; the made bed lifts on gas struts over a full storage box and a drawer slides out of its foot end; the wardrobe
fills; a window desk, chair and window seat build and two people use them; the window-seat drawers and the wardrobe's
pull-down rail show off; a drifting wide ends it. White shell, light wood, one blue door. 40 s, no on-screen text.

    ROOM_REST=1 python3 ../../pipeline/run.py project.py <workdir> probe 0.5,1.5,...   # finished room, station start poses
    ROOM_REST=1 ROOM_END=1 ...                                                         # station end poses
    python3 ../../pipeline/run.py project.py <workdir> preview                         # code-renderer preview with music
    /root/bpyenv/bin/python ../../pipeline/blender_render.py project.py <outdir> --size 720x1280 ...

Units: metres. x = east, y = north, z = up. Room x 0..W, y 0..D.
West strip (x 0..1.62, y 0..2.4): the bed nook, head at the south wall. Partition x 1.62..1.92, y 0..2.4, arched
opening y 0.45..2.0, cubbies on its east face. South wall: blue door x 1.95..2.75. East wall: wardrobe y 0.9..3.0.
North wall: window x 0.35..2.35, window seat x 0..1.25, desk x 1.3..3.4.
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

REST = os.environ.get('ROOM_REST') == '1'
REST_END = os.environ.get('ROOM_END') == '1'
REST_CAM = os.environ.get("ROOM_CAM")

W, D, H = 3.4, 4.3, 2.7
FPS = 25
DUR = 12.0 if REST else 40.0
BPM = 104.0
BEAT = 60.0 / BPM

PX0, PX1, PY1 = 1.62, 1.92, 2.4                  # partition x range and north end
AY0, AY1 = 0.45, 2.0                             # arched opening
ARC_R = (AY1 - AY0) / 2
ARC_C = (AY0 + AY1) / 2
ARC_S = 2.2 - ARC_R                              # springline (opening top 2.2)
DX0, DX1, DZ = 1.95, 2.75, 2.1                   # blue door opening
WX0, WX1, WZ0, WZ1 = 0.35, 2.35, 0.9, 2.3        # north window
BX0, BX1, BY0, BY1 = 0.05, 1.57, 0.05, 2.12      # bed frame
DECK_Z = 0.36                                    # top of the slatted deck
MAT_Z = 0.58                                     # mattress top
HINGE = (0.0, BY0 + 0.05, MAT_Z)                 # lift hinge at the head, mattress-top level: the foot rises
LIFT_A = math.radians(40)
WRX = 2.8                                        # wardrobe front plane (x 2.8..3.4)
WRY = (0.9, 3.0)
SEC = [(0.9 + 0.7 * k, 1.6 + 0.7 * k) for k in range(3)]
BENCH = (0.0, 1.25, 3.8, D, 0.46)                # x0, x1, y0, y1, carcass top
DESK = (1.3, W, 3.75, D, 0.75)
SUN_DIR = np.array([0.25, -0.85, -0.47]) / np.linalg.norm([0.25, -0.85, -0.47])
CAPTIONS = []                                    # no on-screen text


def B(n):
    """Time of beat n at BPM."""
    return n * BEAT


# ------------------------------------------------------------------------------------------- materials
def materials():
    mat('subfloor', tex=3, col=srgb(120, 116, 110), p=(0.10,))
    mat('floor', tex=1, col=srgb(214, 188, 152), col2=srgb(198, 168, 130), rough=0.4, f0=0.04, glossy=True, p=(0.19, 1.5))
    mat('wall', tex=3, col=srgb(242, 242, 240), p=(0.015,))
    mat('ceiling', col=srgb(248, 248, 247))
    mat('ground', col=srgb(236, 236, 234), emis=(0.80, 0.80, 0.80))
    mat('white_cab', col=srgb(243, 243, 241), rough=0.45)
    mat('white_in', col=srgb(236, 236, 234))
    mat('plinth', col=srgb(218, 218, 216))
    mat('store_floor', tex=3, col=srgb(150, 156, 166), p=(0.05,))
    wood_mats('oak', srgb(210, 182, 146), seed=3.0)
    wood_mats('birch', srgb(226, 206, 176), seed=8.0)
    mat('blue', tex=3, col=srgb(86, 124, 170), rough=0.5, p=(0.02,))
    mat('alu', col=srgb(206, 208, 212), rough=0.3, metal=1)
    mat('chrome', col=srgb(220, 222, 226), rough=0.15, metal=1)
    mat('strut', col=srgb(70, 72, 76), rough=0.35, f0=0.04, glossy=True)
    mat('blackm', col=srgb(40, 40, 42), rough=0.4, f0=0.04, glossy=True)
    mat('sill', col=srgb(244, 244, 242), rough=0.25, f0=0.04, glossy=True)
    mat('mattress', tex=5, col=srgb(214, 216, 222), p=(0, 0.02))
    mat('linen', tex=3, col=srgb(244, 244, 242), rough=0.9, p=(0.04,))
    mat('duvet', tex=7, col=srgb(244, 244, 242), col2=srgb(128, 160, 204), p=(1, 0.14))
    mat('sheet_fold', tex=3, col=srgb(236, 238, 240), rough=0.9, p=(0.04,))
    mat('pil_white', tex=3, col=srgb(246, 246, 244), rough=0.9, p=(0.04,))
    mat('pil_lgrey', tex=3, col=srgb(206, 208, 214), rough=0.9, p=(0.04,))
    mat('pil_grey', tex=6, col=srgb(190, 192, 196))
    mat('pil_blue', tex=6, col=srgb(122, 152, 196))
    mat('throw', tex=5, col=srgb(132, 160, 198), p=(0, 0.012))
    mat('rug', tex=7, col=srgb(236, 232, 222), col2=srgb(118, 152, 200), p=(0, 0.16))
    mat('ceramic', col=srgb(244, 243, 240), rough=0.22, f0=0.04, glossy=True)
    mat('leaf', col=srgb(70, 118, 64)); mat('leaf2', col=srgb(100, 146, 78))
    mat('backdrop', tex=9, emis=(1.35, 1.35, 1.35), p=(1.0, 0.0))
    mat('hall', col=srgb(240, 240, 238))
    mat('art', tex=7, col=srgb(236, 232, 224), col2=srgb(150, 172, 198), p=(2, 0.24))
    mat('art2', tex=7, col=srgb(232, 226, 214), col2=srgb(206, 176, 140), p=(1, 0.18))
    mat('bulb', col=(0, 0, 0), emis=(9.0, 8.2, 6.6))
    mat('shade', col=srgb(244, 240, 232), rough=0.8)
    mat('lscreen', col=(0, 0, 0), emis=(0.45, 0.55, 0.75))
    mat('kb', tex=10, col=srgb(210, 212, 216), p=(0.018,))
    mat('seat_fab', tex=6, col=srgb(226, 226, 228))
    mat('cushion', tex=6, col=srgb(150, 172, 198))
    mat('cush_grey', tex=6, col=srgb(206, 206, 210))
    mat('vac_bag', tex=3, col=srgb(236, 238, 242), rough=0.35, f0=0.05, glossy=True, p=(0.08,))
    mat('suitcase', col=srgb(160, 184, 206), rough=0.3, f0=0.05, glossy=True)
    for nm, c in (('bin_blue', (104, 142, 190)), ('bin_sage', (146, 176, 132)), ('bin_sand', (222, 192, 140)),
                  ('bin_terra', (210, 132, 98)), ('bin_grey', (168, 172, 182)), ('bin_white', (236, 234, 228)),
                  ('bin_rose', (220, 158, 150)), ('bin_navy', (70, 94, 140))):
        mat(nm, tex=5, col=srgb(*c), p=(2, 0.012))
    mat('bin_slot', col=srgb(60, 60, 64))
    for nm, c in (('cl_white', (242, 242, 240)), ('cl_grey', (160, 162, 168)), ('cl_navy', (60, 74, 108)), ('cl_blue', (124, 152, 190)),
                  ('cl_sage', (152, 170, 142)), ('cl_sand', (214, 194, 160)), ('cl_rust', (186, 108, 80)), ('cl_rose', (222, 178, 170)),
                  ('cl_black', (44, 44, 48)), ('cl_denim', (92, 118, 156)), ('cl_camel', (196, 156, 112)), ('cl_mint', (176, 206, 192))):
        mat(nm, tex=5, col=srgb(*c), p=(2, 0.008))
    for nm, c in (('bk_blue', (110, 140, 180)), ('bk_white', (240, 238, 232)), ('bk_terra', (196, 120, 90)), ('bk_navy', (56, 70, 104)),
                  ('bk_sage', (150, 170, 140)), ('bk_sand', (220, 200, 160)), ('bk_rose', (214, 166, 160)), ('bk_grey', (150, 152, 158))):
        mat(nm, col=srgb(*c), rough=0.6)
    mat('shoe_white', col=srgb(244, 244, 240), rough=0.5); mat('shoe_tan', col=srgb(190, 146, 104), rough=0.4)
    mat('box_sand', tex=3, col=srgb(222, 206, 176), p=(0.05,))
    mat('box_blue', tex=5, col=srgb(132, 160, 192), p=(2, 0.012))
    mat('game_a', col=srgb(206, 120, 96)); mat('game_b', col=srgb(124, 160, 196)); mat('game_c', col=srgb(232, 200, 120))
    mat('bd_fig_blue', col=srgb(146, 178, 222), rough=0.48)
    mat('bd_fig_pink', col=srgb(234, 172, 182), rough=0.48)


# ------------------------------------------------------------------------------------------- helpers
def disc(inst, c, r, z0, z1, m, n=28):
    add(inst, lathe(rprof(r, z0, z1, min(0.004, (z1 - z0) * 0.45), 3), n, c), m)


def garment(inst, x, y, z_top, length, width, m):
    """Hanging garment on a rail running along y (east-wall wardrobe): its plane is x-z, seen edge-on from the room."""
    add(inst, tube([(x - width * 0.45, y, z_top - 0.05), (x, y, z_top), (x + width * 0.45, y, z_top - 0.05)], 0.004, 6), 'alu')
    pillow(inst, (x, y, z_top - 0.05 - length / 2), (width, 0.06, length), 0.0, m)          # soft, puffed cloth shape


def stack(inst, cx, cy, z0, size, mats_, n, rng):
    z = z0
    for i in range(n):
        sx, sy, sz = size
        jx, jy = rng.uniform(-0.008, 0.008, 2)
        add(inst, rbox((cx + jx, cy + jy, z + sz / 2), (sx * rng.uniform(0.95, 1.0), sy * rng.uniform(0.95, 1.0), sz), sz * 0.22, 3),
            mats_[i % len(mats_)])
        z += sz * 0.96
    return z


def plant(inst, cx, cy, z0, r, h, rng, n=9, pot='ceramic'):
    add(inst, lathe([(0, z0), (r * 0.8, z0), (r, z0 + h), (r * 1.06, z0 + h + 0.006), (0, z0 + h + 0.006)], 20, (cx, cy)), pot)
    for k in range(n):
        a = 2 * math.pi * k / n + rng.uniform(-0.25, 0.25)
        lean = rng.uniform(0.3, 0.8)
        L = rng.uniform(0.07, 0.13) * (r / 0.05)
        c = np.array([cx + math.cos(a) * L * 0.4 * lean, cy + math.sin(a) * L * 0.4 * lean, z0 + h + L * 0.55])
        add(inst, xform(ellipsoid(c, (0.016, 0.016, L * 0.55), 7), about(c, R('z', a) @ R('x', lean * 0.6))), 'leaf' if k % 2 else 'leaf2')


def books_row(inst, p, x0, x1, z0, rng, ms, along='y', depth=0.17):
    """Upright books with blank spines along y at x0..x1 depth (or along x)."""
    k = 0
    while True:
        th, h = rng.uniform(0.022, 0.038), rng.uniform(0.18, 0.24)
        if along == 'y':
            add(inst, box(x0, p, z0, x1, p + th, z0 + h), ms[k % len(ms)])
        else:
            add(inst, box(p, x0, z0, p + th, x1, z0 + h), ms[k % len(ms)])
        p += th + 0.003; k += 1
        yield p


def DUV_WOB(seed):
    ph = np.random.default_rng(seed).uniform(0, 6.283, 5)

    def wob(x, y, xc, hw, puff):
        return (0.009 * math.sin(x * 9 + ph[0]) * math.sin(y * 5 + ph[1]) + 0.005 * math.sin(x * 17 + y * 11 + ph[2])
                + puff * max(0.0, 1 - ((x - xc) / hw) ** 2))
    return wob, ph


def cloth_band(inst, x0, x1, y0, y1, z_top, z_hem, r, m, seed, sides, puff=0.012, ny=10, wx=(None, None)):
    """A band (y0..y1) of a draped cloth whose wrinkles are continuous across bands (same seed): top plus skirts on
    the sides in `sides` ('w', 'e', 'n')."""
    wob0, ph = DUV_WOB(seed)
    xc, hw = (x0 + x1) / 2, (x1 - x0) / 2

    def wob(x, y):
        return wob0(x, y, xc, hw, puff)
    nx = 30
    V = np.zeros((nx, ny, 3))
    for i, x in enumerate(np.linspace(x0, x1, nx)):
        for j, y in enumerate(np.linspace(y0, y1, ny)):
            V[i, j] = (x, y, z_top + wob(x, y))
    add(inst, grid_tris(V), m)

    def skirt(along, fixed, sign, lo, hi):
        nu, nv = max(6, int(abs(hi - lo) / 0.03)), 10
        V = np.zeros((nu, nv, 3))
        for i, u in enumerate(np.linspace(lo, hi, nu)):
            fold = 0.011 * math.sin(u * 14 + ph[3]) + 0.005 * math.sin(u * 31 + ph[4])
            for j in range(nv):
                tt = j / (nv - 1)
                if tt < 0.4:
                    th = (tt / 0.4) * math.pi / 2
                    o, dz = r * math.sin(th), -r * (1 - math.cos(th))
                else:
                    q = (tt - 0.4) / 0.6
                    o, dz = r + fold * q, -r - (z_top - r - z_hem) * q
                w = wob(fixed, u) if along == 'y' else wob(u, fixed)
                if along == 'y':
                    V[i, j] = (fixed + sign * o, u, z_top + w * (1 - tt) + dz)
                else:
                    V[i, j] = (u, fixed + sign * o, z_top + w * (1 - tt) + dz)
        add(inst, grid_tris(V), m)
    ext = r * 0.85 if 'n' in sides else 0.0
    if 'w' in sides:
        skirt('y', x0, -1, y0, y1 + ext)
    if 'e' in sides:
        skirt('y', x1, +1, y0, y1 + ext)
    if 'n' in sides:
        skirt('x', y1, +1, x0 - r * 0.85, x1 + r * 0.85)


def pillow(inst, c, size, tilt, m, yaw=0.0):
    """Puffy pillow: size = (width x, thickness y, height z), tilted about x, then turned by yaw about z."""
    c = np.array(c, float)
    hw, t0, hh = size[0] / 2, size[1], size[2] / 2
    n = 20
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


def arch_z(y):
    return ARC_S + math.sqrt(max(0.0, ARC_R ** 2 - (y - ARC_C) ** 2))


# ------------------------------------------------------------------------------------------- shell
def build_shell():
    r = 'room'
    add(r, box(-0.3, -1.6, -0.25, W + 0.3, D + 0.3, -0.012), 'subfloor')
    add(r, box(DX0 - 0.9, -1.6, H, DX1 + 0.9, -0.14, H + 0.10), 'ceiling')                      # hall ceiling (stays; below the wall tops)
    add('ceil', box(-0.3, 0.0, H, W + 0.3, D + 0.3, H + 0.12), 'ceiling')                          # room ceiling (lifts off for the final)
    add('ground', box(-25, -25, -0.32, 25, 25, -0.27), 'ground')
    add(r, box(-0.3, -0.3, -0.25, 0, D + 0.3, H + 0.12), 'wall')                                   # west
    add(r, box(W, -0.3, -0.25, W + 0.3, D + 0.3, H + 0.12), 'wall')                                # east
    # south wall with the door opening
    add(r, box(0, -0.14, -0.25, DX0 - 0.03, 0, H + 0.12), 'wall')
    add(r, box(DX1 + 0.03, -0.14, -0.25, W, 0, H + 0.12), 'wall')
    add(r, box(DX0 - 0.03, -0.14, DZ + 0.03, DX1 + 0.03, 0, H + 0.12), 'wall')
    for b in (box(DX0 - 0.03, -0.14, 0, DX0, 0.012, DZ + 0.03), box(DX1, -0.14, 0, DX1 + 0.03, 0.012, DZ + 0.03),
              box(DX0, -0.14, DZ, DX1, 0.012, DZ + 0.03)):
        add(r, b, 'white_cab')                                                                      # door lining + casing
    # hallway behind the door (seen only while it is open)
    add(r, box(DX0 - 0.9, -1.6, -0.25, DX0 - 0.03, -0.14, H + 0.12), 'hall')
    add(r, box(DX1 + 0.03, -1.6, -0.25, DX1 + 0.9, -0.14, H + 0.12), 'hall')
    add(r, box(DX0 - 0.9, -1.75, -0.25, DX1 + 0.9, -1.6, H + 0.12), 'hall')
    add(r, box(DX0 - 0.03, -1.6, -0.012, DX1 + 0.03, -0.14, 0.0), 'floor')
    # north wall with the window
    CUT = 1.0                                                                                       # section cut for the final
    add(r, box(-0.3, D, -0.25, WX0, D + 0.3, CUT), 'wall')
    add(r, box(WX1, D, -0.25, W + 0.3, D + 0.3, CUT), 'wall')
    add(r, box(WX0, D, -0.25, WX1, D + 0.3, WZ0 - 0.03), 'wall')
    add(r, box(-0.3, D + 0.302, -0.25, W + 0.3, D + 0.31, CUT), 'ground')                         # pale skin on the outer face (seen in the cut-away)
    nw = 'nwall'
    add(nw, box(-0.3, D, CUT, WX0, D + 0.3, H + 0.12), 'wall')
    add(nw, box(WX1, D, CUT, W + 0.3, D + 0.3, H + 0.12), 'wall')
    add(nw, box(WX0, D, WZ1, WX1, D + 0.3, H + 0.12), 'wall')
    add(r, box(WX0 - 0.02, D - 0.03, WZ0 - 0.025, WX1 + 0.02, D + 0.31, WZ0), 'sill')
    fy0, fy1 = D + 0.12, D + 0.16
    xm = (WX0 + WX1) / 2
    for b in (box(WX0, fy0, WZ0, WX0 + 0.05, fy1, WZ1), box(WX1 - 0.05, fy0, WZ0, WX1, fy1, WZ1),
              box(WX0 + 0.05, fy0, WZ1 - 0.05, WX1 - 0.05, fy1, WZ1), box(WX0 + 0.05, fy0, WZ0, WX1 - 0.05, fy1, WZ0 + 0.05),
              box(xm - 0.022, fy0, WZ0 + 0.05, xm + 0.022, fy1, WZ1 - 0.05)):
        add(nw, b, 'white_cab')
    for b in (box(WX0, D, WZ0, WX0 + 0.008, fy0, WZ1), box(WX1 - 0.008, D, WZ0, WX1, fy0, WZ1),
              box(WX0 + 0.008, D, WZ1 - 0.008, WX1 - 0.008, fy0, WZ1)):
        add(nw, b, 'sill')                                                                          # reveals
    # skirting
    for b in (box(0, 0, 0, 0.012, D, 0.06), box(W - 0.012, 0, 0, W, D, 0.06), box(0, D - 0.012, 0, W, D, 0.06),
              box(0, 0, 0, DX0 - 0.03, 0.012, 0.06), box(DX1 + 0.03, 0, 0, W, 0.012, 0.06)):
        add(r, b, 'white_cab')
    add('backdrop', box(-10, D + 4.0, -5, 14, D + 4.05, 9), 'backdrop')
    add('floor', box(0, 0, -0.012, W, D, 0.0), 'floor')


# ------------------------------------------------------------------------------------------- partition (arch + cubbies)
CUBBIES = []                                     # (name, x0, y0, z0, x1, y1, z1) cell interiors, room-facing (+x)


def build_partition():
    p = 'part'
    t, st = 0.025, 0.03
    xc0 = PX0 + 0.04                             # cubby back plane
    cols = (('s', 0.0, AY0), ('n', AY1, PY1))
    zb = [0.08, 0.60, 1.12, 1.64, 2.16, H - 0.03]
    for tag, a, b in cols:
        add(p, box(PX0, a, 0, xc0, b, H), 'wall')                                    # core (west face is the nook wall)
        add(p, box(xc0, a, 0, PX1, a + st, H), 'white_cab')                          # stiles (also the arch jambs)
        add(p, box(xc0, b - st, 0, PX1, b, H), 'white_cab')
        add(p, box(xc0, a + st, 0, xc0 + 0.008, b - st, H - 0.03), 'oak_z')          # back lining
        add(p, box(xc0 + 0.008, a + st, 0, PX1, b - st, zb[0]), 'white_cab')         # plinth
        add(p, box(xc0 + 0.008, a + st, H - 0.03, PX1, b - st, H), 'white_cab')     # top
        for k in range(1, 5):
            add(p, box(xc0 + 0.008, a + st, zb[k] - t, PX1 - 0.004, b - st, zb[k]), 'oak_y')
        for k in range(5):
            CUBBIES.append((f'{tag}{k}', xc0 + 0.008, a + st, zb[k], PX1, b - st, zb[k + 1] - (t if k < 4 else 0.0)))
    # above the arch: a row of three cubbies (z 2.25..H) over a white spandrel
    zt = 2.25
    add(p, box(PX0, AY0, zt, xc0, AY1, H), 'wall')
    add(p, box(xc0, AY0, zt, xc0 + 0.008, AY1, H - 0.03), 'oak_z')
    add(p, box(xc0 + 0.008, AY0, H - 0.03, PX1, AY1, H), 'white_cab')
    add(p, box(xc0 + 0.008, AY0, zt, PX1, AY1, zt + 0.02), 'oak_y')
    ws = (AY1 - AY0 - 2 * 0.02) / 3
    for k in range(3):
        y0 = AY0 + k * (ws + 0.02)
        if k > 0:
            add(p, box(xc0 + 0.008, y0 - 0.02, zt + 0.02, PX1 - 0.004, y0, H - 0.03), 'oak_z')
        CUBBIES.append((f't{k}', xc0 + 0.008, y0, zt + 0.02, PX1, y0 + ws, H - 0.03))
    # spandrel: full thickness from the arch curve up to zt; faces west, east and the curved soffit
    n = 48
    ys = np.linspace(AY0, AY1, n)
    for x, nx in ((PX0, -1.0), (PX1, 1.0)):
        V = np.zeros((n, 2, 3)); Nn = np.zeros_like(V)
        for i, y in enumerate(ys):
            V[i, 0] = (x, y, arch_z(y)); V[i, 1] = (x, y, zt)
            Nn[i, :] = (nx, 0, 0)
        add(p, grid_tris(V, Nn), 'wall' if nx < 0 else 'white_cab')
    V = np.zeros((n, 2, 3)); Nn = np.zeros_like(V)
    for i, th in enumerate(np.linspace(math.pi, 0, n)):
        y, z = ARC_C + ARC_R * math.cos(th), ARC_S + ARC_R * math.sin(th)
        V[i, 0] = (PX0, y, z); V[i, 1] = (PX1, y, z)
        Nn[i, :] = (0, -math.cos(th), -math.sin(th))
    add(p, grid_tris(V, Nn), 'white_cab')
    # top cap between the spandrel faces at zt is hidden by the cubby bottom board; close the two short ends at the jambs
    add(p, box(PX0, AY0 - 0.0005, ARC_S, PX1, AY0, zt), 'white_cab')
    add(p, box(PX0, AY1, ARC_S, PX1, AY1 + 0.0005, zt), 'white_cab')


def cell(name):
    for c in CUBBIES:
        if c[0] == name:
            return c
    raise KeyError(name)


BIN_SPEC = [('n3', 'bin_blue'), ('n2', 'bin_sand'), ('n1', 'bin_sage'), ('n0', 'bin_terra'),
            ('t2', 'bin_grey'), ('t1', 'bin_rose'), ('t0', 'bin_blue'),
            ('s3', 'bin_sage'), ('s2', 'bin_navy'), ('s1', 'bin_sand'), ('s0', 'bin_white')]
CUB_EXTRA = ('n4', 's4')                        # books (n4), a plant and a box (s4)


def build_cubby_fill(rng):
    for k, (cn, m) in enumerate(BIN_SPEC):
        _, x0, y0, z0, x1, y1, z1 = cell(cn)
        w, hgt = (y1 - y0) - 0.05, min(0.30, (z1 - z0) - 0.07)
        dpt = (x1 - x0) - 0.03
        cx, cy, cz = x0 + 0.01 + dpt / 2, (y0 + y1) / 2, z0 + hgt / 2 + 0.002
        add(f'bin{k}', rbox((cx, cy, cz), (dpt, w, hgt), 0.025, 3), m)
        add(f'bin{k}', rbox((cx + dpt / 2 + 0.0015, cy, cz + hgt * 0.22), (0.006, min(0.12, w * 0.4), 0.035), 0.0029, 3), 'bin_slot')
        if k % 3 == 0:                                                         # something peeking out of the top
            add(f'bin{k}', rbox((cx - 0.02, cy - w * 0.15, cz + hgt / 2 + 0.03), (dpt * 0.6, w * 0.4, 0.07), 0.03, 3),
                ('cl_white', 'cl_mint', 'cl_rose', 'cl_sand')[k % 4])
    _, x0, y0, z0, x1, y1, z1 = cell('n4')
    g = books_row('cb_books', y0 + 0.02, x0 + 0.03, x0 + 0.21, z0 + 0.002, rng, ['bk_blue', 'bk_white', 'bk_terra', 'bk_sage', 'bk_sand', 'bk_navy', 'bk_rose'])
    while next(g) < y1 - 0.06:
        pass
    _, x0, y0, z0, x1, y1, z1 = cell('s4')
    plant('cb_plant', (x0 + x1) / 2 + 0.01, (y0 + y1) / 2 - 0.07, z0, 0.055, 0.10, rng, 9)
    add('cb_plant', rbox(((x0 + x1) / 2 + 0.02, y1 - 0.08, z0 + 0.05), (0.18, 0.10, 0.10), 0.01, 3), 'box_sand')


# ------------------------------------------------------------------------------------------- bed
def build_bed(rng):
    t = 0.04
    bb = 'bed_base'
    add(bb, box(BX0, BY0, 0.0, BX0 + t, BY1, DECK_Z - 0.01), 'white_cab')               # west side (white lacquer frame)
    add(bb, box(BX1 - t, BY0, 0.0, BX1, BY1, DECK_Z - 0.01), 'white_cab')               # east side
    add(bb, box(BX0 + t, BY0, 0.0, BX1 - t, BY0 + t, DECK_Z - 0.01), 'white_cab')       # head
    add(bb, box(BX0 + t, BY1 - t, 0.30, BX1 - t, BY1, DECK_Z - 0.01), 'white_cab')      # foot rail over the drawer
    add(bb, box(BX0 + t, BY1 - t, 0.0, 0.17, BY1, 0.30), 'white_cab')
    add(bb, box(1.45, BY1 - t, 0.0, BX1 - t, BY1, 0.30), 'white_cab')
    add(bb, box(BX0 + t, BY0 + t, 0.03, BX1 - t, 1.58, 0.05), 'store_floor')            # storage floor
    add(bb, box(BX0 + t, 1.58, 0.03, BX1 - t, 1.60, 0.30), 'white_in')                 # divider before the drawer
    add(bb, box(BX0 + t, BY0 + t, 0.05, BX0 + t + 0.006, 1.58, 0.30), 'white_in')      # inner linings
    add(bb, box(BX1 - t - 0.006, BY0 + t, 0.05, BX1 - t, 1.58, 0.30), 'white_in')
    add(bb, box(BX0 + t + 0.006, BY0 + t, 0.05, BX1 - t - 0.006, BY0 + t + 0.006, 0.30), 'white_in')
    # slatted lift-up deck (lands with the base, then lifts on the hinge)
    dk = 'bed_deck'
    i0, i1, j0, j1 = BX0 + t + 0.004, BX1 - t - 0.004, BY0 + t + 0.004, BY1 - t - 0.004
    zd0 = DECK_Z - 0.035
    for b in (box(i0, j0, zd0, i1, j0 + 0.05, DECK_Z - 0.012), box(i0, j1 - 0.05, zd0, i1, j1, DECK_Z - 0.012),
              box(i0, j0 + 0.05, zd0, i0 + 0.05, j1 - 0.05, DECK_Z - 0.012), box(i1 - 0.05, j0 + 0.05, zd0, i1, j1 - 0.05, DECK_Z - 0.012),
              box(0.79, j0 + 0.05, zd0, 0.83, j1 - 0.05, DECK_Z - 0.012)):
        add(dk, b, 'oak_y')
    nsl = 16
    for k in range(nsl):
        y = j0 + 0.07 + k * (j1 - j0 - 0.14 - 0.065) / (nsl - 1)
        add(dk, box(i0 + 0.03, y, DECK_Z - 0.012, i1 - 0.03, y + 0.065, DECK_Z), 'birch_x')
    # gas struts (body on the frame, rod on the deck): built at rest, posed by the timeline
    for k, x in enumerate((BX0 + t + 0.03, BX1 - t - 0.03)):
        A, Bp = STRUT_A(x), STRUT_B(x)
        d = (Bp - A) / np.linalg.norm(Bp - A)
        add(f'strut_body{k}', tube([A, A + d * 0.42], 0.013, 10), 'strut')
        add(f'strut_rod{k}', tube([Bp, Bp - d * 0.48], 0.0065, 8), 'chrome')
        add(f'strut_rod{k}', tube([Bp - d * 0.02, Bp], 0.012, 8), 'strut')
    # storage contents: pre-filled part + three pieces that drop in after the lift
    add('st_duv', rbox((0.42, 0.42, 0.11), (0.56, 0.48, 0.12), 0.05, 5), 'bin_blue')
    add('st_duv', rbox((0.42, 0.42, 0.22), (0.54, 0.46, 0.10), 0.045, 5), 'cl_white')
    add('st_duv', rbox((0.42, 0.42, 0.30), (0.52, 0.44, 0.07), 0.03, 5), 'bin_rose')
    add('st_bag', rbox((0.42, 1.12, 0.13), (0.58, 0.72, 0.16), 0.07, 5), 'bin_sage')
    add('st_bag', rbox((0.42, 1.12, 0.235), (0.52, 0.66, 0.05), 0.02, 5), 'bin_terra')
    add('st_box', rbox((1.16, 0.40, 0.165), (0.56, 0.42, 0.23), 0.02, 3), 'bin_sand')
    add('st_suit', rbox((1.16, 1.12, 0.155), (0.56, 0.74, 0.21), 0.04, 3), 'suitcase')
    add('st_suit', tube([(1.09, 0.76, 0.22), (1.09, 0.74, 0.23), (1.23, 0.74, 0.23), (1.23, 0.76, 0.22)], 0.009, 6), 'blackm')
    add('st_roll', tube([(0.16, 1.50, 0.30), (1.46, 1.50, 0.30)], 0.055, 16), 'throw')
    # foot drawer (slides out north) and its contents
    fd = 'bed_dr'
    add(fd, box(0.172, BY1 + 0.002, 0.035, 1.448, BY1 + 0.038, 0.292), 'oak_x')
    add(fd, box(0.70, BY1 + 0.038, 0.24, 0.92, BY1 + 0.05, 0.255), 'alu')
    add(fd, box(0.19, 1.62, 0.04, 1.43, BY1 + 0.002, 0.055), 'white_in')
    for b in (box(0.19, 1.62, 0.055, 0.205, BY1 + 0.002, 0.25), box(1.415, 1.62, 0.055, 1.43, BY1 + 0.002, 0.25),
              box(0.205, 1.62, 0.055, 1.415, 1.635, 0.25)):
        add(fd, b, 'white_in')
    for k, (x, ms) in enumerate(((0.36, ('bin_blue', 'cl_white', 'bin_blue')), (0.68, ('bin_sage', 'bin_sand', 'cl_mint')),
                                 (1.00, ('bin_rose', 'cl_white', 'bin_terra')), (1.28, ('bin_navy', 'bin_sand', 'cl_white')))):
        stack(f'fd_c{k}', x, 1.87, 0.055, (0.27, 0.36, 0.055), ms, 3, rng)
    # headboard
    wood('headboard', BX0, 0.0, DECK_Z - 0.01, BX1, 0.045, 1.05, 'oak')
    # mattress, bedding (all ride on the deck)
    add('mattress', rbox(((BX0 + BX1) / 2, (BY0 + BY1) / 2 + 0.01, (DECK_Z + MAT_Z) / 2), (BX1 - BX0 - 0.09, BY1 - BY0 - 0.10, MAT_Z - DECK_Z), 0.05, 5), 'mattress')
    nb = len(DUV_Y) - 1
    for k in range(nb):
        sides = ('w', 'e', 'n') if k == nb - 1 else ('w', 'e')
        cloth_band(f'duv{k}', BX0 + 0.03, BX1 - 0.03, DUV_Y[k], DUV_Y[k + 1], MAT_Z + 0.04, DECK_Z + 0.04, 0.045, 'duvet', 3, sides,
                   ny=6 if k < nb - 1 else 8)
    add('duv0', rbox(((BX0 + BX1) / 2, DUV_Y[0] + 0.05, MAT_Z + 0.055), (BX1 - BX0 - 0.02, 0.14, 0.03), 0.013, 3), 'sheet_fold')
    add('duv_roll', tube([(BX0 + 0.03, DUV_Y[0], MAT_Z + 0.04 + 0.10), (BX1 - 0.03, DUV_Y[0], MAT_Z + 0.04 + 0.10)], 0.10, 20), 'linen')
    pillow('pil1', (0.44, 0.46, 0.69), (0.64, 0.15, 0.44), 1.15, 'pil_white')
    pillow('pil2', (1.18, 0.46, 0.69), (0.64, 0.15, 0.44), 1.15, 'pil_lgrey')
    pillow('pil3', (0.56, 0.72, 0.70), (0.42, 0.13, 0.38), 0.85, 'pil_grey')
    pillow('pil4', (1.06, 0.72, 0.70), (0.42, 0.13, 0.38), 0.85, 'pil_blue')
    cloth_band('throw', BX0 + 0.01, BX1 - 0.01, 1.62, 1.98, MAT_Z + 0.065, DECK_Z + 0.10, 0.035, 'throw', 7, ('w', 'e'), puff=0.004, ny=8)
    # wall decor over the bed: a sconce and an abstract print (no letters)
    add('sconce', box(0.0, 0.30, 1.30, 0.012, 0.42, 1.42), 'ceramic')
    add('sconce', tube([(0.012, 0.36, 1.36), (0.11, 0.36, 1.40)], 0.008, 8), 'alu')
    add('sconce', lathe([(0.012, 1.47), (0.05, 1.45), (0.075, 1.36), (0.078, 1.34)], 24, (0.15, 0.36)), 'shade')
    add('art', box(0.0, 0.78, 1.22, 0.025, 1.48, 1.78), 'oak_z')
    add('art', box(0.025, 0.80, 1.24, 0.028, 1.46, 1.76), 'art')


DUV_Y = list(np.linspace(0.60, BY1 - 0.04, 9))


def STRUT_A(x):
    return np.array([x, 0.36, 0.12])


def STRUT_B(x):
    return np.array([x, 1.02, DECK_Z - 0.04])


# ------------------------------------------------------------------------------------------- wardrobe (east wall)
def build_wardrobe(rng):
    y0, y1 = WRY
    t = 0.019
    wb = 'wr_body'
    add(wb, box(W - 0.02, y0, 0.0, W, y1, H), 'white_in')                              # back
    add(wb, box(WRX, y0, 0.0, W - 0.02, y0 + t, H), 'oak_z')                         # end panels
    add(wb, box(WRX, y1 - t, 0.0, W - 0.02, y1, H), 'oak_z')
    add(wb, box(WRX, y0 + t, 0.0, W - 0.02, y1 - t, 0.08), 'white_cab')              # plinth
    add(wb, box(WRX, y0 + t, H - 0.04, W - 0.02, y1 - t, H), 'white_cab')           # top
    add(wb, box(WRX + 0.02, y0 + t, 0.08, W - 0.02, y1 - t, 0.098), 'white_in')      # floor
    for yd in (SEC[1][0], SEC[2][0]):
        add('wr_div', box(WRX + 0.02, yd - 0.009, 0.098, W - 0.02, yd + 0.009, H - 0.04), 'white_in')
    # section A (long hanging + shoes), B (shelves + drawers), C (double hanging + pull-down + shelves)
    a0, a1 = SEC[0]; b0, b1 = SEC[1]; c0, c1 = SEC[2]
    sh = 'wr_shelves'
    add(sh, box(WRX + 0.02, a0 + t, 2.20, W - 0.02, a1 - 0.009, 2.218), 'white_in')
    add(sh, box(WRX + 0.02, a0 + t, 0.32, W - 0.02, a1 - 0.009, 0.338), 'white_in')
    for z in (1.12, 1.48, 1.84, 2.20):
        add(sh, box(WRX + 0.02, b0 + 0.009, z, W - 0.02, b1 - 0.009, z + 0.018), 'white_in')
    add(sh, box(WRX + 0.02, b0 + 0.009, 0.98, W - 0.02, b1 - 0.009, 0.998), 'white_in')        # drawer cabinet top
    for z in (0.98, 1.38):
        add(sh, box(WRX + 0.02, c0 + 0.009, z, W - 0.02, c1 - t, z + 0.018), 'white_in')
    add('wr_rails', tube([(3.10, a0 + 0.03, 2.10), (3.10, a1 - 0.03, 2.10)], 0.012, 10), 'alu')
    for k, m in enumerate(('cl_camel', 'cl_white', 'cl_navy', 'cl_sage', 'cl_rose', 'cl_grey', 'cl_blue')):
        garment('wr_clA', 3.10, a0 + 0.07 + k * 0.088, 2.10, rng.uniform(1.05, 1.30), 0.44, m)
    for k, (y, m) in enumerate(((a0 + 0.14, 'shoe_white'), (a0 + 0.33, 'shoe_tan'), (a0 + 0.52, 'shoe_white'))):
        for dy in (-0.055, 0.055):
            add('wr_shoes', ellipsoid((3.08, y + dy, 0.375), (0.13, 0.045, 0.035), 10), m)
        add('wr_shoes2', ellipsoid((3.08, y, 0.14), (0.13, 0.05, 0.04), 10), ('shoe_tan', 'shoe_white', 'shoe_tan')[k])
    for k, z in enumerate((1.138, 1.498, 1.858)):
        mss = [('cl_white', 'cl_blue', 'cl_sand'), ('cl_grey', 'cl_rose', 'cl_white'), ('cl_sage', 'cl_navy', 'cl_white')][k]
        stack(f'wr_fold{k}', 3.08, b0 + 0.19, z, (0.32, 0.30, 0.055), mss, 4, rng)
        stack(f'wr_fold{k}', 3.08, b1 - 0.19, z, (0.32, 0.30, 0.055), mss[::-1], 3, rng)
    for k, y in enumerate((a0 + 0.18, a0 + 0.52, b0 + 0.18, b0 + 0.52)):
        add('wr_boxes', rbox((3.10, y, 2.218 + 0.14), (0.40, 0.30, 0.26), 0.02, 3), ('box_sand', 'box_blue')[k % 2])
    for k, z in enumerate((0.998, 1.398)):
        mss = [('cl_mint', 'cl_white', 'cl_grey'), ('cl_rose', 'cl_sand', 'cl_blue')][k]
        stack(f'wr_foldC{k}', 3.08, c0 + 0.18, z, (0.32, 0.28, 0.055), mss, 3, rng)
        stack(f'wr_foldC{k}', 3.08, c0 + 0.50, z, (0.32, 0.28, 0.055), mss[::-1], 3, rng)
    # pull-down rail at the top of C (rail + arms + clothes ride together; the clothes slide on in the fill shot)
    add('wr_pull', tube([(3.06, c0 + 0.04, 2.45), (3.06, c1 - 0.04, 2.45)], 0.011, 10), 'alu')
    for y in (c0 + 0.03, c1 - 0.045):
        add('wr_pull', tube([(3.06, y, 2.45), (3.30, y, 2.60)], 0.008, 8), 'alu')
    for k, m in enumerate(('cl_denim', 'cl_white', 'cl_rose', 'cl_blue', 'cl_sand', 'cl_mint')):
        garment('wr_clC', 3.06, c0 + 0.09 + k * 0.10, 2.45, 0.42, 0.40, m)
    # drawers: four in B, two in C (the upper C drawer opens in the details shot)
    for (q0, q1, n, hgt) in ((b0, b1, 4, 0.218), (c0, c1, 2, 0.436)):
        for k in range(n):
            z0 = 0.10 + k * hgt
            nm = 'wr_drX' if (n == 2 and k == 1) else 'wr_drawers'
            add(nm, box(WRX + 0.025, q0 + 0.012, z0 + 0.003, WRX + 0.045, q1 - 0.012, z0 + hgt - 0.006), 'oak_y')
            add(nm, box(WRX + 0.015, (q0 + q1) / 2 - 0.08, z0 + hgt - 0.06, WRX + 0.025, (q0 + q1) / 2 + 0.08, z0 + hgt - 0.048), 'alu')
            if nm == 'wr_drX':
                add(nm, box(WRX + 0.045, q0 + 0.03, z0 + 0.02, W - 0.06, q1 - 0.03, z0 + 0.03), 'white_in')
                for bb in (box(WRX + 0.045, q0 + 0.03, z0 + 0.03, W - 0.06, q0 + 0.042, z0 + 0.24),
                           box(WRX + 0.045, q1 - 0.042, z0 + 0.03, W - 0.06, q1 - 0.03, z0 + 0.24),
                           box(W - 0.072, q0 + 0.042, z0 + 0.03, W - 0.06, q1 - 0.042, z0 + 0.24)):
                    add(nm, bb, 'white_in')
                for kk, (y, ms) in enumerate(((q0 + 0.15, ('cl_white', 'cl_navy', 'cl_grey')), (q0 + 0.35, ('cl_rose', 'cl_white', 'cl_mint')),
                                              (q0 + 0.55, ('cl_blue', 'cl_sand', 'cl_white')))):
                    stack('wr_drX_c', 3.10, y, z0 + 0.03, (0.36, 0.17, 0.04), ms, 4, rng)
    # doors: two leaves per section, hinged at the section edges
    for s, (q0, q1) in enumerate(SEC):
        for side in range(2):
            nm = f'wr_d{2 * s + side}'
            ya, yb = (q0 + 0.003, (q0 + q1) / 2 - 0.0015) if side == 0 else ((q0 + q1) / 2 + 0.0015, q1 - 0.003)
            add(nm, box(WRX - 0.002, ya, 0.085, WRX + 0.018, yb, H - 0.006), 'oak_z')
            hy = yb - 0.04 if side == 0 else ya + 0.04
            add(nm, box(WRX - 0.014, hy - 0.007, 0.95, WRX - 0.002, hy + 0.007, 1.45), 'alu')


def door_hinge(i):
    s, side = divmod(i, 2)
    q0, q1 = SEC[s]
    return (WRX - 0.002, q0 + 0.003 if side == 0 else q1 - 0.003, 0.0), (1.0 if side == 0 else -1.0)


# ------------------------------------------------------------------------------------------- window seat + desk
def build_window(rng):
    x0, x1, y0, y1, zt = BENCH
    b = 'bench'
    add(b, box(x0, y0 + 0.02, 0.0, x1, y1, 0.06), 'white_cab')                        # plinth
    wood(b, x0, y0, zt - 0.03, x1, y1, zt, 'oak')                                     # top
    add(b, box(x1 - 0.025, y0, 0.0, x1, y1, zt - 0.03), 'oak_z')                       # end panel
    add(b, box(x0, y1 - 0.02, 0.06, x1 - 0.025, y1, zt - 0.03), 'white_in')            # back
    add(b, box(0.6085, y0 + 0.02, 0.06, 0.6265, y1 - 0.02, zt - 0.03), 'white_in')     # divider
    for k, (a0, a1) in enumerate(((x0 + 0.006, 0.605), (0.63, x1 - 0.029))):
        nm = f'bdr{k}'
        add(nm, box(a0 + 0.003, y0 - 0.02, 0.065, a1 - 0.003, y0, zt - 0.035), 'oak_x')
        add(nm, box((a0 + a1) / 2 - 0.09, y0 - 0.032, 0.33, (a0 + a1) / 2 + 0.09, y0 - 0.02, 0.344), 'alu')
        add(nm, box(a0 + 0.02, y0, 0.07, a1 - 0.02, y1 - 0.06, 0.08), 'white_in')
        for bb in (box(a0 + 0.02, y0, 0.08, a0 + 0.032, y1 - 0.06, 0.30), box(a1 - 0.032, y0, 0.08, a1 - 0.02, y1 - 0.06, 0.30),
                   box(a0 + 0.032, y1 - 0.072, 0.08, a1 - 0.032, y1 - 0.06, 0.30)):
            add(nm, bb, 'white_in')
    # drawer contents: blankets + cushions (left), games + a basket (right)
    stack('bdr0_c', 0.17, 4.04, 0.08, (0.24, 0.36, 0.06), ['cl_blue', 'cl_white', 'cl_sand'], 3, rng)
    stack('bdr0_c', 0.44, 4.04, 0.08, (0.26, 0.36, 0.06), ['cl_rose', 'cl_grey', 'cl_white'], 3, rng)
    for k, (x, m, h) in enumerate(((0.75, 'game_a', 0.06), (0.75, 'game_b', 0.05), (1.02, 'game_c', 0.07))):
        add('bdr1_c', rbox((x, 4.03 if k < 2 else 4.05, 0.08 + h / 2 + (0.062 if k == 1 else 0.0)), (0.24, 0.34, h), 0.008, 3), m)
    # cushion + two back cushions
    add('bench_cush', rbox(((x0 + x1) / 2 - 0.01, (y0 + y1) / 2, zt + 0.045), (x1 - x0 - 0.04, y1 - y0 - 0.03, 0.09), 0.035, 5), 'cushion')
    pillow('bench_p1', (0.40, D - 0.10, zt + 0.30), (0.42, 0.13, 0.36), -0.28, 'cush_grey')
    pillow('bench_p2', (0.86, D - 0.10, zt + 0.30), (0.42, 0.13, 0.36), -0.28, 'pil_white')
    # desk: top on a side panel (west) and a drawer pedestal (east)
    dx0, dx1, dy0, dy1, dz = DESK
    wood('desk', dx0, dy0, dz - 0.03, dx1, dy1, dz, 'oak')
    add('desk', box(dx0, dy0 + 0.04, 0.0, dx0 + 0.025, dy1, dz - 0.03), 'oak_z')
    pe0 = W - 0.45
    add('desk_ped', box(pe0, dy0 + 0.03, 0.0, dx1, dy1, 0.06), 'white_cab')
    add('desk_ped', box(pe0, dy0 + 0.03, 0.06, pe0 + 0.018, dy1, dz - 0.03), 'white_in')
    add('desk_ped', box(pe0 + 0.018, dy1 - 0.02, 0.06, dx1, dy1, dz - 0.03), 'white_in')
    for k in range(3):
        z0 = 0.065 + k * 0.212
        add('desk_ped', box(pe0 + 0.002, dy0 + 0.006, z0, dx1 - 0.002, dy0 + 0.026, z0 + 0.205), 'white_cab')
        add('desk_ped', box(pe0 + 0.15, dy0 - 0.004, z0 + 0.16, pe0 + 0.30, dy0 + 0.006, z0 + 0.172), 'alu')
    # shelves right of the window with books and a plant
    for k, z in enumerate((1.25, 1.60, 1.95)):
        wood(f'wshelf{k}', 2.50, D - 0.24, z, W - 0.02, D, z + 0.025, 'oak')
    g = books_row('wbooks0', 2.56, D - 0.21, D - 0.03, 1.275, rng, ['bk_white', 'bk_blue', 'bk_sand', 'bk_sage', 'bk_terra', 'bk_navy'], along='x')
    while next(g) < 3.05:
        pass
    plant('wbooks0', 3.22, D - 0.12, 1.275, 0.055, 0.08, rng, 8)
    g = books_row('wbooks1', 2.95, D - 0.21, D - 0.03, 1.625, rng, ['bk_rose', 'bk_white', 'bk_grey', 'bk_blue'], along='x')
    while next(g) < 3.30:
        pass
    add('wbooks1', box(2.58, D - 0.20, 1.625, 2.82, D - 0.04, 1.665), 'bk_sand')
    add('wbooks2', lathe([(0, 1.975), (0.05, 1.975), (0.06, 2.06), (0.045, 2.12), (0.02, 2.16), (0.026, 2.18), (0, 2.18)], 22, (2.70, D - 0.12)), 'ceramic')
    add('wbooks2', rbox((3.10, D - 0.12, 2.045), (0.32, 0.20, 0.14), 0.012, 3), 'box_blue')
    # laptop, lamp, mug, notebook
    lx0, ly0 = 1.62, 3.95
    add('laptop', box(lx0, ly0, dz, lx0 + 0.32, ly0 + 0.22, dz + 0.012), 'alu')
    add('laptop', box(lx0 + 0.02, ly0 + 0.08, dz + 0.012, lx0 + 0.30, ly0 + 0.20, dz + 0.0125), 'kb')
    add('lid', box(lx0, ly0 + 0.215, dz + 0.012, lx0 + 0.32, ly0 + 0.225, dz + 0.012 + 0.21), 'alu')
    add('lid', box(lx0 + 0.01, ly0 + 0.2145, dz + 0.022, lx0 + 0.31, ly0 + 0.215, dz + 0.012 + 0.20), 'lscreen')
    add('lamp', lathe(rprof(0.065, dz, dz + 0.016, 0.005, 3), 28, (2.40, 4.12)), 'ceramic')
    add('lamp', tube([(2.40, 4.12, dz + 0.01), (2.40, 4.12, 1.12)], 0.008, 10), 'alu')
    add('lamp', lathe([(0.035, 1.20), (0.085, 1.20), (0.11, 1.08), (0.10, 1.075)], 28, (2.40, 4.12)), 'shade')
    add('lamp_on', ellipsoid((2.40, 4.12, 1.11), (0.022, 0.022, 0.022), 8), 'bulb')
    add('mug', lathe([(0, dz), (0.036, dz), (0.04, dz + 0.09), (0.035, dz + 0.09), (0.032, dz + 0.012), (0, dz + 0.012)], 22, (2.15, 3.92)), 'ceramic')
    add('notebook', box(2.62, 3.85, dz, 2.84, 4.07, dz + 0.016), 'bk_blue')
    # chair (faces the desk)
    cx, cy = CHAIR
    add('chair', rbox((cx, cy, 0.455), (0.46, 0.44, 0.06), 0.025, 3), 'seat_fab')
    for (dx, dy) in ((-0.19, -0.18), (0.19, -0.18), (-0.19, 0.17), (0.19, 0.17)):
        add('chair', tube([(cx + dx * 1.08, cy + dy * 1.08, 0.0), (cx + dx, cy + dy, 0.43)], 0.016, 8), 'oak_z')
    for dx in (-0.19, 0.19):
        add('chair', tube([(cx + dx, cy - 0.19, 0.43), (cx + dx, cy - 0.23, 0.86)], 0.014, 8), 'oak_z')
    add('chair', rbox((cx, cy - 0.225, 0.76), (0.44, 0.03, 0.17), 0.012, 3), 'oak_x')
    # rug in front of the window
    add('rug', rbox((1.25, 3.15, 0.006), (2.0, 1.0, 0.012), 0.005, 3), 'rug')


CHAIR = (1.80, 3.40)


def build():
    global ADULT, TEEN
    materials()
    rng = np.random.default_rng(5)
    build_shell()
    build_partition()
    build_cubby_fill(rng)
    build_bed(rng)
    build_wardrobe(rng)
    build_window(rng)
    # door leaf: blue, hinged on the east jamb (x DX1), opens into the room
    add('door', box(DX0 + 0.003, 0.0, 0.006, DX1 - 0.003, 0.042, DZ - 0.004), 'blue')
    for (a, b_) in ((0.10, 0.95), (1.08, 1.98)):
        add('door', box(DX0 + 0.10, 0.042, a, DX1 - 0.10, 0.046, a + 0.012), 'blue')
        add('door', box(DX0 + 0.10, 0.042, b_ - 0.012, DX1 - 0.10, 0.046, b_), 'blue')
    add('door', box(DX0 + 0.06, 0.042, 0.98, DX0 + 0.075, 0.06, 1.10), 'alu')
    # coat hooks beside the door (south wall, east of the door) with a tote and a hat
    add('hooks', box(2.95, 0.0, 1.62, 3.32, 0.022, 1.70), 'oak_x')
    for x in (3.02, 3.13, 3.24):
        add('hooks', tube([(x, 0.022, 1.66), (x, 0.07, 1.66), (x, 0.08, 1.70)], 0.007, 8), 'alu')
    add('hook_bag', rbox((3.02, 0.05, 1.38), (0.30, 0.05, 0.34), 0.02, 3), 'bin_sand')
    add('hook_bag', tube([(2.92, 0.05, 1.54), (3.02, 0.07, 1.66), (3.12, 0.05, 1.54)], 0.006, 6), 'bin_sand')
    add('hook_hat', lathe([(0, 1.64), (0.15, 1.64), (0.15, 1.65), (0.08, 1.66), (0.075, 1.74), (0, 1.75)], 24, (3.24, 0.10)), 'bin_blue')
    add('_t', (np.array([[[0, 0, -5.0], [0.001, 0, -5.0], [0, 0.001, -5.0]]]), np.array([[[0, 0, 1.0]] * 3])), 'wall')
    add('door', tube([(DX0 + 0.068, 0.06, 1.04), (DX0 + 0.068, 0.085, 1.04), (DX0 + 0.19, 0.085, 1.04)], 0.009, 10), 'alu')
    ADULT = fg.figure('adult', 'adult', pose='sit_desk', at=(CHAIR[0], CHAIR[1] + 0.06, 0.0), seat=0.485, mat='bd_fig_blue')
    TEEN = fg.figure('teen', 'teen', pose=TEEN_SIT, at=(0.30, 4.03, 90.0), seat=BENCH[4] + 0.085, mat='bd_fig_pink')
    add('tbook', box(0.0, -0.11, -0.005, 0.17, 0.11, 0.022), 'bk_terra')


ADULT = TEEN = None
TEEN_SIT = dict(fg.POSES['sit_floor'], spine=4, neck=26, sh_l=52, sh_r=52, sh_l_out=10, sh_r_out=10, elbow_l=78, elbow_r=78,
                knee_l=14, knee_r=6, hip_l=86, hip_r=90)


# ------------------------------------------------------------------------------------------- camera
def P(x, y, z, yaw, pitch, vf=84.0):
    return dict(pos=(x, y, z), yaw=yaw, pitch=pitch, vf=vf)


def look(x, y, z, tx, ty, tz, vf=84.0):
    dx, dy, dz = tx - x, ty - y, tz - z
    return P(x, y, z, math.degrees(math.atan2(dx, dy)), math.degrees(math.atan2(dz, math.hypot(dx, dy))), vf)


ST = [
    (0.00, B(4) - 0.17, (look(0.95, 2.95, 1.75, 0.80, 1.05, 0.30, 84), look(1.80, 2.80, 1.55, 0.70, 1.00, 0.35, 82))),   # S1a hook: base, mattress, duvet
    (B(4), 4.40, (look(2.30, 2.20, 1.60, 0.45, 0.40, 0.62, 84), look(1.85, 1.05, 1.25, 0.40, 0.95, 0.75, 82))),        # S1b pillows, throw, decor
    (B(8), B(14) - 0.25, (look(3.30, 3.05, 2.00, 1.60, 1.40, 1.00, 84), look(3.15, 1.30, 1.55, 2.10, 0.00, 1.00, 82))),  # S2 partition + door
    (B(14), B(21) - 0.25, (look(3.28, 2.80, 1.55, 1.92, 2.15, 1.50, 84), look(3.25, 1.05, 1.65, 1.92, 0.30, 1.30, 84))),  # S3 bins
    (B(22), B(26) - 0.20, (look(3.30, 0.80, 1.35, 0.75, 1.20, 0.85, 86), look(3.25, 1.55, 2.05, 0.75, 1.05, 0.95, 86))),  # S4a wow: the lift
    (B(26), B(29) + 0.10, (look(1.25, 3.25, 2.05, 0.80, 0.85, 0.15, 82), look(1.60, 2.75, 1.55, 0.70, 0.80, 0.20, 80))),  # S4b into the storage
    (B(30), B(34) - 0.08, (look(2.35, 3.70, 1.65, 0.45, 2.25, 0.20, 80), look(1.30, 3.05, 0.95, 1.05, 2.45, 0.15, 78))),  # S5 foot drawer
    (B(34), B(38) - 0.20, (look(0.34, 0.95, 1.60, 3.00, 1.25, 1.25, 88), look(0.40, 1.65, 1.40, 3.00, 2.05, 1.20, 86))),  # S6a wardrobe through the arch
    (B(38), B(43) + 0.10, (look(1.76, 0.95, 1.50, 3.20, 1.30, 1.00, 86), look(0.55, 1.50, 1.55, 3.10, 1.95, 1.15, 90))),  # S6b close from the arch
    (B(44), B(50) + 0.25, (look(2.62, 1.70, 1.90, 1.25, 4.00, 0.65, 84), look(2.25, 2.55, 1.50, 1.00, 4.05, 0.60, 82))),  # S7a desk + bench
    (B(51), B(57) + 0.15, (look(3.22, 4.00, 2.00, 1.05, 3.60, 0.75, 84), look(2.90, 3.00, 1.50, 0.70, 4.00, 0.75, 82))),  # S7b two people
    (B(58), B(61) + 0.20, (look(0.45, 2.45, 1.40, 0.62, 3.85, 0.25, 82), look(1.00, 2.90, 1.00, 0.55, 3.85, 0.25, 80))),  # S8a bench drawers
    (B(62), B(65) + 0.20, (look(1.95, 2.50, 1.65, 3.40, 2.70, 1.50, 90), look(2.25, 2.72, 1.45, 3.40, 2.60, 1.20, 88))),  # S8b wardrobe details
    (B(66), DUR, (look(2.05, 6.15, 5.00, 1.75, 1.85, 0.20, 64), look(1.55, 5.55, 4.55, 1.60, 1.70, 0.20, 64))),     # S9 final wide
]


HOOK_T = 0.45
HOOK_P = look(0.80, 3.25, 2.05, 0.95, 0.20, 1.35, 84)


def _pose(a, b, s):
    c = lerp_cam(a, b, s, lift=0.0)
    c['vfov'] = a['vf'] + (b['vf'] - a['vf']) * s
    return c


def camera(t):
    if REST and REST_CAM:                # ROOM_CAM="x,y,z,tx,ty,tz;..." probe candidate poses at t = 0.5, 1.5, ...
        q = [float(v) for v in REST_CAM.split(';')[min(int(t), REST_CAM.count(';'))].split(',')]
        c = look(*q, 84); c['vfov'] = c.pop('vf')
        return c
    if REST:
        st = ST[min(len(ST) - 1, int(t))][2]
        c = dict(st[1] if REST_END else st[0])
        c['vfov'] = c.pop('vf')
        return c
    if t < HOOK_T:                       # frame 1 looks level at the empty room, then tilts down with the falling base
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


# ------------------------------------------------------------------------------------------- lights (fixed slots)
LSKY = (10.0, 10.6, 11.6)
LSUN = (80000.0, 68000.0, 50000.0)
LFILL = (1.9, 1.88, 1.84)
LCEIL = (0.9, 0.9, 0.9)
LBOX = (7.5, 7.2, 6.8)
LLAMP = (120.0, 100.0, 70.0)
LHALL = (3.0, 3.0, 2.9)
LTOP = (1.6, 1.6, 1.58)
T_CUT = B(66) - 0.22  # hide the ceiling before the rising camera passes through it (was -0.12: 2 dark frames)
LSCR = (0.45, 0.55, 0.75)


def k(L, f):
    return tuple(v * f for v in L)


def ramp(t, on, off=1e9, r=0.08):
    return c01((t - on) / r) * (1 - c01((t - off) / r))


SPANS = dict(lift=(0, 0), fdr=(0, 0), wr=(0, 0), wr2=(0, 0), bdr=(0, 0), door=(0, 0), lamp=1e9)


def lights(mats4, vis):
    t = mats4['_t'][0, 3] if '_t' in mats4 else (0.0 if not REST else -1.0)
    Ls = []
    Ls.append(rect_light((WX0, D + 0.17, WZ0), (WX1 - WX0, 0, 0), (0, 0, WZ1 - WZ0), LSKY, always=1))              # 0 sky
    sc = np.array([(WX0 + WX1) / 2, D + 0.1, (WZ0 + WZ1) / 2]) - SUN_DIR * 3.0
    Ls.append(spot_rect(tuple(sc), tuple(SUN_DIR), 0.06, LSUN, 0.0))                                              # 1 sun
    Ls.append(rect_light((0.3, 0.01, 0.4), (0, 0, 1.9), (1.2, 0, 0), LFILL))                                       # 2 fill +y (nook head)
    Ls.append(rect_light((0.006, 0.4, 0.5), (0, 3.4, 0), (0, 0, 1.8), LFILL))                                      # 3 fill +x (west)
    Ls.append(rect_light((W - 0.006, 0.3, 0.5), (0, 0, 1.8), (0, 3.6, 0), LFILL))                                  # 4 fill -x (east)
    Ls.append(rect_light((0.3, 0.3, H - 0.01), (0, 3.6, 0), (2.8, 0, 0), LCEIL))                                   # 5 ceiling fill
    a0, a1 = SPANS['lift']
    Ls.append(rect_light((0.15, 0.15, 0.32), (0, 1.35, 0), (1.25, 0, 0), k(LBOX, ramp(t, a0, a1, 0.15) * 0.7)))   # 6 bed storage
    a0, a1 = SPANS['fdr']
    Ls.append(rect_light((0.25, 2.25, 0.62), (0, 0.45, 0), (1.1, 0, 0), k(LBOX, ramp(t, a0, a1, 0.1) * 0.8)))     # 7 foot drawer
    f = ramp(t, *SPANS['wr'], 0.12) + ramp(t, *SPANS['wr2'], 0.12)
    Ls.append(rect_light((WRX + 0.05, SEC[2][0] + 0.03, H - 0.06), (0, 0.64, 0), (0.45, 0, 0), k(LBOX, f * 2.0)))  # 8 wardrobe C (top)
    a0, a1 = SPANS['bdr']
    Ls.append(rect_light((0.1, 3.35, 0.75), (0, 0.4, 0), (1.05, 0, 0), k(LBOX, ramp(t, a0, a1, 0.1) * 0.7)))      # 9 bench drawers
    Ls.append(sphere_light((2.40, 4.12, 1.11), 0.02, k(LLAMP, ramp(t, SPANS['lamp'], 1e9, 0.06))))               # 10 desk lamp
    a0, a1 = SPANS['door']
    Ls.append(rect_light((DX0, -1.0, H - 0.02), (0, 0.8, 0), (0.8, 0, 0), k(LHALL, ramp(t, a0, a1, 0.05))))       # 11 hall
    for q0, q1 in SEC[:2]:                                                                                          # 12-13 A, B under the top shelf
        Ls.append(rect_light((WRX + 0.06, q0 + 0.04, 2.195), (0, q1 - q0 - 0.08, 0), (0.42, 0, 0), k(LBOX, f * 1.6)))
    Ls.append(rect_light((2.35, 0.95, 0.35), (0, 2.0, 0), (0, 0, 1.9), k(LFILL, f * 3.0)))                         # 14 fill into the open wardrobe
    Ls.append(rect_light((-0.2, -1.6, H + 0.9), (0, D + 1.8, 0), (W + 0.4, 0, 0), k(LTOP, ramp(t, T_CUT, 1e9, 0.05))))  # 15 top fill (cut-away)
    return Ls


BLENDER = dict(
    exposure=-1.25,
    persistent=False,
    look='AgX - Medium High Contrast',
    separate=['backdrop'],
    fill_lights=[2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 13, 14, 15],
    wood_scale=(55.0, 1.6),
    bake_rect={'backdrop': (-3.0, 7.0, -2.0, 6.0)},
    bake_px={'backdrop': 0.006, 'floor': 0.0015},
    shutter=0.5,
)


# ------------------------------------------------------------------------------------------- timeline
I4 = np.eye(4)
LIFT_T = (B(22) + 0.25, B(26) - 0.25, B(28) + 0.00, B(28) + 0.55)   # open start, open end, close start, close end
FDR_T = (B(30) + 0.25, B(33) - 0.35)
BDR_T = (B(58) + 0.25, B(61) - 0.45)
WR_OPEN = (B(34) + 0.95, B(42) + 0.05)                     # wardrobe doors open / shut (fill shot)
WR2 = (B(62) + 0.20, B(66) + 0.25)                          # sections B + C doors in the details shot
DOOR_T = (B(10) + 0.20, B(11) + 0.15)                       # blue door pops in open, swings shut


def lift_angle(t):
    o0, o1, c0, c1 = LIFT_T
    if t < o0:
        return 0.0
    if t < o1:
        u = (t - o0) / (o1 - o0)
        return LIFT_A * (u * u * (3 - 2 * u)) * (1 + 0.04 * math.sin(math.pi * u)) if u < 1 else LIFT_A
    if t < c0:
        tau = t - o1
        return LIFT_A * (1 + 0.012 * math.exp(-tau / 0.15) * math.sin(2 * math.pi * tau / 0.3))
    if t < c1:
        u = (t - c0) / (c1 - c0)
        return LIFT_A * (1 - u * u)
    tau = t - c1
    return -math.radians(0.8) * math.exp(-tau / 0.05) * abs(math.sin(math.pi * tau / 0.09))


def lift_M(t):
    a = lift_angle(t)
    return about(HINGE, R('x', a)) if a else I4


def timeline():
    tl = Timeline(rk, FPS)
    tl.custom('_t', lambda t: (T(t, 0, 0), False))
    if REST:
        for nm in ('lamp_on', 'duv_roll', 'tbook'):
            tl.custom(nm, lambda t: (I4, False))
        tl.custom('tbook', lambda t: (book_M(), True))
        return tl
    cen, ev = tl.cen, tl.ev
    drop, fly, slide, from_camera = tl.drop, tl.fly, tl.slide, tl.from_camera

    def appear(name, t_on, t_off=None):
        tl.custom(name, lambda t: (I4, t >= t_on and (t_off is None or t < t_off)))

    def ride(name, base, rider):
        """name's own landing (base) followed by a rider transform (lift, drawer)."""
        tl.custom(name, lambda t: (rider(t) @ base(t)[0], base(t)[1]))

    def drawer_fn(t_open, t_close, off, out=0.30, shut=0.22):
        off = np.array(off, float)

        def f(t):
            if t < t_open:
                return I4
            if t < t_close:
                return T(*(off * eob(c01((t - t_open) / out), 1.3)))
            k_ = 1 - smooth(c01((t - t_close) / shut))
            tau = t - t_close - shut
            wob = 0.005 * math.exp(-tau / 0.05) * math.sin(2 * math.pi * tau / 0.12) if tau > 0 else 0.0
            return T(*(off * k_ + off / (np.linalg.norm(off) + 1e-9) * wob))
        return f

    # ================= S1 (0-4.4): the slatted base slams down, the bed makes itself
    fb = drop('bed_base', 0.04, 0.28, 1.25, 0.03, 1.0, 'deep')
    fdk = drop('bed_deck', 0.04, 0.28, 1.25, 0.03, 0.0, 'none')
    ride('bed_deck', fdk, lift_M)
    for kk in range(2):
        drop(f'strut_body{kk}', 0.04, 0.28, 1.25, 0.03, 0.0, 'none')
        drop(f'strut_rod{kk}', 0.04, 0.28, 1.25, 0.03, 0.0, 'none')
    slide('headboard', 0.62, 0.84, (0, -0.0, 0.9), 0.8, 0.7, 'thud')
    ev(0.84, 'hb_clack', 0.4, 'clack')
    fm = drop('mattress', 1.02, 1.24, 0.9, 0.06, 0.9, 'thud')
    ride('mattress', fm, lift_M)
    TD = 1.62
    nb = len(DUV_Y) - 1
    for kk in range(nb):
        t1 = TD + 0.10 + 0.075 * kk
        f_ = drop(f'duv{kk}', t1 - 0.12, t1, 0.10, 0.08, 0.0, 'none')
        ride(f'duv{kk}', f_, lift_M)
    ev(TD + 0.10, 'duvet', 0.5, 'swish')
    ev(TD + 0.10 + 0.075 * (nb - 1), 'duvet_end', 0.45, 'tick')
    yr0 = DUV_Y[0]

    def roll(t):
        if t < TD:
            return I4, False
        u = (t - TD - 0.10) / (0.075 * nb)
        if u > 1.0:
            return I4, False
        if u < 0:
            q = (t - TD) / 0.10
            return T(0, 0, 0.45 * (1 - q * q)), True
        y = yr0 + (DUV_Y[-1] - yr0) * u
        s = 1.0 - 0.75 * u
        c = (0.0, yr0, MAT_Z + 0.04)
        return T(0, y - yr0, 0) @ about(c, S(1, s, s)), True
    tl.custom('duv_roll', roll)
    for i, (nm, t1, kind) in enumerate((('pil1', 2.78, 'tick'), ('pil2', 2.90, 'boing'), ('pil3', 3.05, 'tick'), ('pil4', 3.18, 'pip'))):
        f_ = drop(nm, t1 - 0.20, t1, 0.55, 0.10, 0.45, kind)
        ride(nm, f_, lift_M)
    f_ = drop('throw', 2.30, 2.50, 0.40, 0.05, 0.4, 'swish', tilt=0.25)
    ride('throw', f_, lift_M)
    slide('sconce', 3.70, 3.88, (0.0, 0.0, 0.35), 0.9, 0.35, 'tick')
    from_camera('art', 3.95, 4.18, np.array(ST[0][2][1]['pos']), 0.35, 0.45, 'tick')

    # ================= S2 (4.6-8.0): the arched partition rises, the blue door swings shut, cubby shelves
    tp = B(8) + 0.20

    def part(t):
        if t < tp:
            return I4, False
        u = (t - tp) / 0.55
        if u < 1:
            return T(0, 0, -H * (1 - eob(u, 0.6))), True
        return T(0, 0, 0.012 * math.exp(-(t - tp - 0.55) / 0.08) * math.sin(2 * math.pi * (t - tp - 0.55) / 0.16)), True
    tl.custom('part', part)
    ev(tp + 0.55, 'partition', 1.0, 'deep')
    d0, d1 = DOOR_T
    hinge = np.array([DX1 - 0.003, 0.021, 0.0])
    a_open = math.radians(-92)

    def door(t):
        if t < d0:
            return I4, False
        if t < d0 + 0.18:
            u = (t - d0) / 0.18
            s_ = 1.12 - 0.12 * eoc(u)
            return T(0, 0, 0.15 * (1 - eoc(u))) @ about(hinge, R('z', a_open) @ S(s_, s_, s_)), True
        if t < d1:
            return about(hinge, R('z', a_open)), True
        u = (t - d1) / 0.30
        if u < 1:
            return about(hinge, R('z', a_open * (1 - u ** 2.2))), True
        tau = t - d1 - 0.30
        return about(hinge, R('z', math.radians(-2.0) * math.exp(-tau / 0.06) * abs(math.sin(math.pi * tau / 0.09)))), True
    tl.custom('door', door)
    SPANS['door'] = (d0, d1 + 0.25)
    ev(d0 + 0.18, 'door_in', 0.4, 'pip')
    ev(d1 + 0.30, 'door_shut', 0.9, 'thud')
    ev(d1 + 0.34, 'door_latch', 0.6, 'click')
    slide('hooks', d1 + 0.55, d1 + 0.72, (0, 0.30, 0), 1.0, 0.4, 'clack')
    drop('hook_bag', d1 + 0.85, d1 + 1.02, 0.35, 0.08, 0.4, 'tick')
    drop('hook_hat', d1 + 1.05, d1 + 1.20, 0.30, 0.10, 0.4, 'boing')

    # ================= S3 (8.3-12.2): the cubbies fill, bin by bin, on a rising pluck
    cam_pos = lambda t: np.array(camera(t)['pos'])
    tb0 = B(14) + 0.30
    for kk, (cn, m) in enumerate(BIN_SPEC):
        t1 = tb0 + 0.30 * kk
        f_ = from_camera(f'bin{kk}', t1 - 0.22, t1, cam_pos(t1), 0.45, 0.0, 'none')
        ev(t1, f'bin{kk}_note', 0.5, 'pluck_step')
        tl.events[-1]['note'] = kk
    from_camera('cb_books', tb0 + 0.30 * 3 + 0.15, tb0 + 0.30 * 3 + 0.33, cam_pos(tb0 + 1.1), 0.4, 0.4, 'riffle')
    from_camera('cb_plant', tb0 + 0.30 * 10 + 0.15, tb0 + 0.30 * 10 + 0.35, cam_pos(tb0 + 3.2), 0.4, 0.5, 'boing')

    # ================= S4 (12.7-17.1): WOW, the made bed lifts on its struts over full storage
    o0, o1, c0, c1 = LIFT_T
    SPANS['lift'] = (o0 + 0.05, c1 - 0.05)
    ev(o0 + 0.30, 'lift_hiss', 0.7, 'swish')
    ev(o1, 'lift_top', 0.6, 'clunk')
    appear('st_duv', LIFT_T[0]); appear('st_bag', LIFT_T[0])
    drop('st_box', B(26) + 0.12, B(26) + 0.32, 0.80, 0.04, 0.6, 'thud')
    drop('st_suit', B(26) + 0.40, B(26) + 0.62, 0.85, 0.04, 0.7, 'thud')
    drop('st_roll', B(26) + 0.70, B(26) + 0.88, 0.80, 0.06, 0.45, 'boing')
    ev(c1, 'lift_shut', 1.0, 'thud')
    for kk in range(2):
        xs = (BX0 + 0.04 + 0.03, BX1 - 0.04 - 0.03)[kk]
        A0, B0 = STRUT_A(xs), STRUT_B(xs)
        ang0 = math.atan2(B0[2] - A0[2], B0[1] - A0[1])
        base_b, base_r = tl.anims[f'strut_body{kk}'], tl.anims[f'strut_rod{kk}']

        def sb(t, A0=A0, B0=B0, ang0=ang0, base_b=base_b):
            M0, v = base_b(t)
            if t < o0:
                return M0, v
            Bt = (lift_M(t) @ np.array([*B0, 1.0]))[:3]
            da = math.atan2(Bt[2] - A0[2], Bt[1] - A0[1]) - ang0
            return about(A0, R('x', da)), True

        def sr(t, A0=A0, B0=B0, ang0=ang0, base_r=base_r):
            M0, v = base_r(t)
            if t < o0:
                return M0, v
            Bt = (lift_M(t) @ np.array([*B0, 1.0]))[:3]
            da = math.atan2(Bt[2] - A0[2], Bt[1] - A0[1]) - ang0
            return T(*(Bt - B0)) @ about(B0, R('x', da)), True
        tl.custom(f'strut_body{kk}', sb)
        tl.custom(f'strut_rod{kk}', sr)

    # ================= S5 (17.3-19.2): the drawer under the foot end slides out, full
    fo, fc = FDR_T
    fdr = drawer_fn(fo, fc, (0, 0.46, 0))
    tl.custom('bed_dr', lambda t: (fb(t)[0] @ fdr(t), fb(t)[1]))
    SPANS['fdr'] = (fo, fc + 0.2)
    ev(fo + 0.10, 'fdr_open', 0.6, 'swish')
    ev(fc + 0.22, 'fdr_shut', 0.8, 'thud')
    for kk in range(4):
        f_ = drop(f'fd_c{kk}', fo + 0.32 + 0.12 * kk, fo + 0.48 + 0.12 * kk, 0.35, 0.05, 0.35, 'tick')
        ride(f'fd_c{kk}', f_, fdr)

    # ================= S6 (19.6-25.0): the wardrobe slides in and fills
    tw = B(34) + 0.25
    slide('wr_body', tw, tw + 0.40, (0, 1.9, 0), 0.7, 1.0, 'deep')
    for nm in ('wr_div',):
        slide(nm, tw, tw + 0.40, (0, 1.9, 0), 0.7, 0.0, 'none')
    wo, wc = WR_OPEN
    door_fns = []
    for i in range(6):
        hp_, sg = door_hinge(i)
        a_ = math.radians(92) * sg
        sl = tl.slide(f'wr_d{i}', tw, tw + 0.40, (0, 1.9, 0), 0.7, 0.0, 'none')

        def dfn(t, hp_=hp_, a_=a_, sl=sl, i=i):
            M0, v = sl(t)
            if t < tw + 0.40:
                return M0, v
            ang = 0.0
            o_ = wo + 0.05 * (i % 2) + 0.03 * (i // 2)
            c_ = wc + 0.10 * (i // 2)
            if t >= o_:
                ang = a_ * eob(c01((t - o_) / 0.32), 1.0)
            if t >= c_:
                u = c01((t - c_) / 0.22)
                ang = a_ * (1 - u * u)
                if u >= 1:
                    tau = t - c_ - 0.22
                    ang = -a_ * 0.02 * math.exp(-tau / 0.05) * abs(math.sin(math.pi * tau / 0.09))
            o2, c2 = WR2
            if i >= 4 and t >= o2:
                ang = a_ * eob(c01((t - o2) / 0.30), 1.0)
                if t >= c2:
                    u = c01((t - c2) / 0.22)
                    ang = a_ * (1 - u * u)
            return about(hp_, R('z', ang)), True
        tl.custom(f'wr_d{i}', dfn)
    SPANS['wr'] = (wo, wc + 0.35)
    SPANS['wr2'] = (WR2[0], WR2[1] + 0.25)
    ev(wo + 0.10, 'wr_open', 0.6, 'swish')
    from_camera('wr_shelves', wo + 0.40, wo + 0.58, cam_pos(wo + 0.5), 0.3, 0.45, 'clack')
    drop('wr_rails', wo + 0.62, wo + 0.76, 0.25, 0.03, 0.4, 'tink')
    slide('wr_clA', wo + 0.82, wo + 1.22, (-0.75, 0, 0.04), 1.0, 0.45, 'zip')
    for kk in range(3):
        drop(f'wr_fold{kk}', wo + 1.55 + 0.12 * kk, wo + 1.72 + 0.12 * kk, 0.30, 0.05, 0.35, 'tick')
    for kk in range(2):
        drop(f'wr_foldC{kk}', wo + 1.90 + 0.12 * kk, wo + 2.07 + 0.12 * kk, 0.30, 0.05, 0.35, 'tick')
    slide('wr_drawers', wo + 2.28, wo + 2.48, (-0.5, 0, 0), 1.0, 0.5, 'clack')
    slide('wr_drX', wo + 2.28, wo + 2.48, (-0.5, 0, 0), 1.0, 0.0, 'none')
    drop('wr_shoes', wo + 2.62, wo + 2.80, 0.30, 0.06, 0.35, 'tick')
    drop('wr_shoes2', wo + 2.74, wo + 2.92, 0.30, 0.06, 0.35, 'tick')
    drop('wr_boxes', wo + 2.95, wo + 3.15, 0.30, 0.04, 0.4, 'thud')
    ev(wo + 3.30, 'wr_led', 0.45, 'chime2')
    pull_base = drop('wr_pull', wo + 0.95, wo + 1.10, 0.25, 0.04, 0.4, 'tink')
    clc_base = slide('wr_clC', wo + 1.12, wo + 1.50, (-0.75, 0, 0.04), 1.0, 0.45, 'zip')
    ev(wc + 0.22, 'wr_shut', 0.9, 'thud'); ev(wc + 0.42, 'wr_shut2', 0.7, 'thud')
    xdr = drawer_fn(WR2[0] + 0.28, B(65) - 0.55, (-0.36, 0, 0))
    base_x = tl.anims['wr_drX']
    tl.custom('wr_drX', lambda t: (base_x(t)[0] @ xdr(t), base_x(t)[1]))
    tl.custom('wr_drX_c', lambda t: (base_x(t)[0] @ xdr(t), base_x(t)[1]))

    # ================= S7a (25.4-29.0): rug, desk, shelves, window seat, chair
    t7 = B(44)
    drop('rug', t7 + 0.15, t7 + 0.35, 0.5, 0.02, 0.6, 'swish', tilt=0.3)
    slide('desk', t7 + 0.45, t7 + 0.70, (0.9, 0, 0), 0.8, 0.9, 'thud')
    slide('desk_ped', t7 + 0.70, t7 + 0.90, (0.6, 0, 0), 1.0, 0.6, 'clack')
    for kk in range(3):
        slide(f'wshelf{kk}', t7 + 0.95 + 0.09 * kk, t7 + 1.10 + 0.09 * kk, (0, -0.5, 0), 1.0, 0.35, 'clack')
    for kk in range(3):
        from_camera(f'wbooks{kk}', t7 + 1.30 + 0.12 * kk, t7 + 1.48 + 0.12 * kk, cam_pos(t7 + 1.4), 0.3, 0.35,
                    ('riffle', 'tick', 'pip')[kk])
    f_bench = drop('bench', t7 + 1.75, t7 + 1.95, 0.9, 0.02, 0.9, 'thud')
    drop('bench_cush', t7 + 2.10, t7 + 2.28, 0.45, 0.10, 0.5, 'boing')
    drop('bench_p1', t7 + 2.34, t7 + 2.50, 0.40, 0.08, 0.35, 'tick')
    drop('bench_p2', t7 + 2.44, t7 + 2.60, 0.40, 0.08, 0.35, 'pip')
    ch_c = cen['chair']
    ch_start = np.array([ch_c[0] + 1.0, ch_c[1] - 0.6, ch_c[2]])

    def chair(t, t0=t7 + 2.50, t1=t7 + 2.85):
        if t < t0:
            return I4, False
        u = (t - t0) / (t1 - t0)
        if u < 1:
            off = (1 - eoc(u)) * (ch_start - ch_c)
            ang = math.radians(120) * (1 - eob(u, 1.2))
        else:
            off = np.zeros(3)
            ang = math.radians(4) * math.exp(-(t - t1) / 0.12) * math.sin(2 * math.pi * (t - t1) / 0.3)
        return T(*off) @ about(ch_c, R('z', ang)) @ T(0, -SCOOT * (1 - scoot(t)), 0), True
    tl.custom('chair', chair)
    ev(t7 + 2.85, 'chair', 0.7, 'roll')
    drop('laptop', t7 + 2.95, t7 + 3.10, 0.30, 0.03, 0.4, 'tick')
    lid_hinge = np.array([0.0, 3.95 + 0.22, DESK[4] + 0.012])
    f_l = drop('lid', t7 + 2.95, t7 + 3.10, 0.30, 0.03, 0.0, 'none')
    t_lid = B(53) + 0.30

    def lid(t):
        M, v = f_l(t)
        if t < t_lid - 0.6:
            return M @ about(lid_hinge, R('x', math.radians(86))), v
        u = c01((t - (t_lid - 0.6)) / 0.35)
        return about(lid_hinge, R('x', math.radians(86) * (1 - eob(u, 0.8)))), v
    tl.custom('lid', lid)
    drop('lamp', t7 + 3.05, t7 + 3.20, 0.35, 0.05, 0.4, 'tink')
    drop('mug', t7 + 3.15, t7 + 3.27, 0.25, 0.06, 0.3, 'clink')
    drop('notebook', t7 + 3.25, t7 + 3.37, 0.25, 0.04, 0.3, 'tick')

    # ================= S7b (29.4-33.1): two people use the desk and the window seat
    tp7 = B(51)
    tA = tp7 + 0.20
    sit_q = fg.POSES['sit_desk']
    stand = fg.POSES['stand']
    ax, ay = CHAIR[0], CHAIR[1] + 0.06
    seatA = 0.485
    ADULT.animate(tl, pose=lambda t: type_pose(t) if t > SCOOT_T[1] + 0.3 else sit_q,
                  at=lambda t: (ax, ay - SCOOT * (1 - scoot(t)), 0.0),
                  seat=seatA, visible=lambda t: t >= tA, pop=tA, sound=0.45)
    ev(SCOOT_T[1], 'scoot', 0.6, 'roll')
    tB = tp7 + 1.10
    TEEN.animate(tl, pose=lambda t: teen_pose(t, tB), visible=lambda t: t >= tB, pop=tB, sound=0.5)
    ev(tB + 0.2, 'teen_boing', 0.5, 'boing')
    SPANS['lamp'] = t_lid + 0.25
    appear('lamp_on', t_lid + 0.25)
    ev(t_lid + 0.25, 'lamp_on', 0.5, 'chime')
    ev(t_lid - 0.20, 'lid_open', 0.4, 'swish')
    tl.custom('tbook', lambda t: (book_M(TEEN, teen_pose(t, tB), t), t >= tB + 0.9))
    ev(tB + 0.9, 'book', 0.35, 'riffle')
    ev(tB + 1.75, 'page', 0.3, 'riffle')
    ev(WAVE_T + 0.25, 'wave', 0.4, 'bip')

    # ================= S8a (33.5-35.4): the window-seat drawers pull out, full
    bo, bc = BDR_T
    for kk in range(2):
        df = drawer_fn(bo + 0.28 * kk, bc + 0.10 * kk, (0, -0.42, 0))
        tl.custom(f'bdr{kk}', lambda t, df=df: (f_bench(t)[0] @ df(t), f_bench(t)[1]))
        tl.custom(f'bdr{kk}_c', lambda t, df=df: (f_bench(t)[0] @ df(t), f_bench(t)[1]))
        ev(bo + 0.28 * kk + 0.10, f'bdr{kk}_open', 0.55, 'swish')
        ev(bc + 0.10 * kk + 0.22, f'bdr{kk}_shut', 0.75, 'thud')
    SPANS['bdr'] = (bo, bc + 0.35)
    ev(bo + 0.75, 'bdr_pop', 0.45, 'bip')

    # ================= S8b (35.8-37.8): wardrobe details: section C opens, the rail pulls down, a drawer of tees
    o2, c2 = WR2
    ev(o2 + 0.10, 'wr2_open', 0.55, 'swish')
    pd0, pd1 = o2 + 0.45, B(65) - 0.45

    def pull_k(t):
        if t < pd0:
            return 0.0
        if t < pd1:
            return smooth(c01((t - pd0) / 0.42))
        return 1 - smooth(c01((t - pd1) / 0.32))

    def pull(t):
        M0, v = pull_base(t)
        k_ = pull_k(t)
        return (T(-0.16 * k_, 0, -0.38 * k_) if k_ else M0), v
    tl.custom('wr_pull', pull)
    tl.custom('wr_clC', lambda t: ((T(-0.16 * pull_k(t), 0, -0.38 * pull_k(t)) if pull_k(t) else clc_base(t)[0]), clc_base(t)[1]))
    ev(pd0 + 0.10, 'pull_down', 0.55, 'creak')
    tl.events[-1]['dur'] = 0.45
    ev(pd1 + 0.32, 'pull_up', 0.6, 'clunk')
    ev(WR2[0] + 0.36, 'wr_drX_open', 0.5, 'swish')
    ev(B(65) - 0.55 + 0.22, 'wr_drX_shut', 0.7, 'thud')
    ev(c2 + 0.22, 'wr2_shut', 0.85, 'thud')

    # ================= S9 (38.1-40): drifting wide, one last soft accent
    ev(B(66) + 0.05, 'final', 0.5, 'chime2')
    for nm in ('ceil', 'nwall', 'wshelf0', 'wshelf1', 'wshelf2', 'wbooks0', 'wbooks1', 'wbooks2'):
        base_ = tl.anims.get(nm)
        tl.custom(nm, lambda t, b=base_: ((b(t) if b else (I4, True))[0], (b(t)[1] if b else True) and t < T_CUT))
    return tl


SCOOT = 0.26
SCOOT_T = (B(51) + 0.55, B(51) + 0.95)
WAVE_T = B(55) + 0.10


def scoot(t):
    return smooth(c01((t - SCOOT_T[0]) / (SCOOT_T[1] - SCOOT_T[0])))


def type_pose(t):
    q = dict(fg.POSES['sit_desk'])
    w_ = smooth(c01((t - WAVE_T) / 0.25)) * (1 - smooth(c01((t - WAVE_T - 0.9) / 0.25)))
    if w_ > 0:
        q = fg.lerp_pose(q, dict(q, sh_l=20, sh_l_out=70, sh_l_rot=85, elbow_l=105, neck_turn=40, spine_twist=15), w_)
        q['neck'] = 10
        return q
    w = math.sin(2 * math.pi * t * 3.1)
    q['elbow_l'] = 58 + 6 * w
    q['elbow_r'] = 58 - 6 * w
    q['neck'] = 14 + 3 * math.sin(2 * math.pi * t * 0.4)
    return q


def teen_pose(t, tB):
    q = dict(TEEN_SIT)
    u = smooth(c01((t - tB - 0.5) / 0.4))
    q['sh_l'] = 30 + (TEEN_SIT['sh_l'] - 30) * u
    q['sh_r'] = 30 + (TEEN_SIT['sh_r'] - 30) * u
    q['elbow_l'] = 40 + (TEEN_SIT['elbow_l'] - 40) * u
    q['elbow_r'] = 40 + (TEEN_SIT['elbow_r'] - 40) * u
    q['neck'] = 10 + (TEEN_SIT['neck'] - 10) * u
    tb = B(55) + 0.55                                 # lifts the book up, then draws one knee up to rest it there
    bump = smooth(c01((t - tb) / 0.3)) * (1 - smooth(c01((t - tb - 0.55) / 0.3)))
    q['sh_l'] += 28 * bump; q['sh_r'] += 28 * bump; q['spine'] = q.get('spine', 0) - 8 * bump; q['neck'] -= 14 * bump
    kn = smooth(c01((t - tb - 0.4) / 0.45))
    q['knee_l'] = TEEN_SIT['knee_l'] + 70 * kn; q['hip_l'] = TEEN_SIT['hip_l'] + 38 * kn
    return q


def book_M(fig=None, pose=None, t=None):
    """The teen's open book, held between the hands (rest: build pose)."""
    fig = fig or TEEN
    pose = pose or TEEN_SIT
    Mr = fig.root(pose, (0.30, 4.03, 90.0), 0.0, BENCH[4] + 0.085)
    Ms = fig.fk(pose, Mr)
    hl = (Ms['farm_l'] @ np.array([0, 0, -fig.p['fore'], 1.0]))[:3]
    hr = (Ms['farm_r'] @ np.array([0, 0, -fig.p['fore'], 1.0]))[:3]
    c = (hl + hr) / 2
    return T(c[0] + 0.02, c[1], c[2] + 0.04) @ R('y', math.radians(-35))


def music_cfg():
    return dict(bpm=BPM, MUSIC=dict(drop_at=0, chords=[[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62]],
                                    roots=[45, 41, 43, 40], pluck_bars=[0, 1], riser=False))


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(out, exist_ok=True)
    build()
    rk.write_scene(os.path.join(out, 'scene.bin'))
    timeline().export(DUR, camera, lights, out)
    json.dump(music_cfg(), open(os.path.join(out, 'music.json'), 'w'))
