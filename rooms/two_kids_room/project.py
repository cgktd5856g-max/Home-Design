"""The Two-Kids Room (R6): a replica of the reference channel's "Genius Two-Kids Room" Short, built from scratch.

A 3.2 x 4.0 m kids' room. A raised platform bed slams down under the north window and makes itself; a trundle bed
builds in the aisle and rolls away under the platform; real venetian blinds drop and tilt open, so slatted sun falls
across the bed; the platform's deep drawers slide out one by one, packed with snack packets, toys and clothes; the
east storage wall slides in (a tall cabinet beside the window, a tall cabinet of pink packaged goods, a wardrobe) and
fills; WOW: the boy's bed rolls back out from under the girl's platform and he jumps on; two desks build on the west
wall and the kids sit at them; a drifting wide ends it. White shell, light oak, blush and sky-blue accents. 45 s, no
on-screen text.

    ROOM_REST=1 python3 ../../pipeline/run.py project.py <workdir> probe 0.5,1.5,...   # finished room, station start poses
    ROOM_REST=1 ROOM_END=1 ...                                                         # station end poses
    python3 ../../pipeline/run.py project.py <workdir> preview                         # code-renderer preview with music
    /root/bpyenv/bin/python ../../pipeline/blender_render.py project.py <outdir> --size 720x1280 ...

Units: metres. x = east, y = north, z = up. Room x 0..W, y 0..D.
North: platform x 0..2.6, y 2.2..4.0, top 0.58 (girl's bed on it, window x 1.25..2.35 above). Its south face: two
stacked drawers (x 0.04..0.76), a deep snack drawer (x 0.80..1.52) and the trundle (x 1.56..2.56).
East wall (front plane x 2.6): S3 tall cabinet beside the window (y 2.2..4.0), S2 pink cabinet (y 1.25..2.2),
S1 wardrobe (y 0..1.25). West wall: desk A (y 0.08..1.0), desk B (y 1.08..2.0).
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
KIT = os.environ.get('NOKIT') != '1'             # realism kit (Poly Haven textures and models in Blender)

W, D, H = 3.2, 4.0, 2.7
FPS = 25
DUR = 12.0 if REST else 45.0
BPM = 112.0
BEAT = 60.0 / BPM

PW, PY0, PZ = 2.6, 2.2, 0.58                     # platform x 0..PW, y PY0..D, top PZ
FY = PY0 - 0.022                                 # drawer / trundle fronts: y FY..FY+0.02 (2 mm proud of the stiles' faces)
WX0, WX1, WZ0, WZ1 = 1.25, 2.35, 1.0, 2.35       # north window opening
EX = 2.6                                         # east storage front plane
S1Y, S2Y, S3Y = (0.0, 1.25), (1.25, 2.198), (2.202, 4.0)
TRX0, TRX1 = 1.60, 2.52                          # trundle frame (x)
TR_IN = 1.70                                     # roll distance: built out (y 0.50..2.20), parked in (+1.70)
DESK_A, DESK_B = (0.08, 1.0), (1.08, 2.0)        # desk y ranges (x 0..0.55)
DESK_Z = 0.64
CHAIRS = ((0.80, 0.54), (0.80, 1.54))
SUN_DIR = np.array([0.20, -0.74, -0.64]) / np.linalg.norm([0.20, -0.74, -0.64])
NSL = 40                                         # blind slats
SL_TOP, SL_BOT = 2.27, 1.075                     # first and last slat heights (deployed)
SL_P = (SL_TOP - SL_BOT) / (NSL - 1)
CAPTIONS = []                                    # no on-screen text


def B(n):
    return n * BEAT


# ------------------------------------------------------------------------------------------- materials
def materials():
    mat('subfloor', tex=3, col=srgb(150, 148, 146), p=(0.06,))
    mat('floor', tex=1, col=srgb(222, 198, 164), col2=srgb(204, 178, 142), rough=0.4, f0=0.04, glossy=True, p=(0.19, 1.5))
    mat('wall', tex=3, col=srgb(244, 244, 243), p=(0.012,))
    mat('ceiling', col=srgb(249, 249, 248))
    mat('ground', col=srgb(236, 236, 234), emis=(0.80, 0.80, 0.80))
    mat('white_cab', col=srgb(244, 244, 242), rough=0.42)
    mat('white_in', col=srgb(238, 238, 236))
    mat('plinth', col=srgb(222, 222, 220))
    wood_mats('oak', srgb(216, 188, 152), seed=3.0)
    mat('marble', tex=11, col=srgb(240, 240, 238), col2=srgb(196, 198, 202), rough=0.25, f0=0.04, glossy=True, p=(0.5,))
    mat('slat', col=srgb(196, 202, 210), rough=0.35, f0=0.04, glossy=True)
    mat('alu', col=srgb(206, 208, 212), rough=0.3, metal=1)
    mat('castor', col=srgb(70, 72, 76), rough=0.4)
    mat('uph', tex=6, col=srgb(206, 198, 190))
    mat('mattress', tex=5, col=srgb(236, 236, 238), p=(0, 0.02))
    mat('duv_g', tex=3, col=srgb(236, 176, 186), rough=0.9, p=(0.03,))
    mat('duv_b', tex=7, col=srgb(246, 246, 246), col2=srgb(160, 192, 224), p=(0, 0.12))
    mat('pil_white', tex=3, col=srgb(247, 247, 246), rough=0.9, p=(0.04,))
    mat('pil_blush', tex=6, col=srgb(236, 178, 184))
    mat('pil_sky', tex=6, col=srgb(150, 190, 228))
    mat('plush', tex=6, col=srgb(236, 214, 190))
    mat('plush2', tex=6, col=srgb(244, 236, 230))
    mat('rug', tex=7, col=srgb(240, 236, 228), col2=srgb(170, 194, 218), p=(0, 0.12))
    mat('backdrop', tex=9, emis=(1.35, 1.35, 1.35), p=(0.0, 0.0))
    mat('bulb', col=(0, 0, 0), emis=(9.0, 8.2, 6.6))
    mat('shade', col=srgb(246, 242, 236), rough=0.8)
    mat('ceramic', col=srgb(244, 243, 240), rough=0.22, f0=0.04, glossy=True)
    mat('blackm', col=srgb(46, 46, 50), rough=0.4, f0=0.04, glossy=True)
    mat('leaf', col=srgb(70, 118, 64)); mat('leaf2', col=srgb(100, 146, 78))
    for nm, c in (('toy_red', (226, 92, 80)), ('toy_blue', (80, 150, 220)), ('toy_yel', (250, 204, 70)), ('toy_grn', (110, 190, 120)),
                  ('toy_pink', (240, 150, 180)), ('toy_wht', (246, 244, 240))):
        mat(nm, col=srgb(*c), rough=0.35, f0=0.04, glossy=True)
    for nm, c in (('bin_blue', (126, 166, 210)), ('bin_sand', (224, 200, 160)), ('bin_rose', (230, 170, 176)),
                  ('bin_sage', (160, 190, 150)), ('bin_grey', (200, 202, 206))):
        mat(nm, tex=5, col=srgb(*c), p=(2, 0.012))
    mat('seat_fab', tex=6, col=srgb(150, 190, 226))
    mat('seat_fab2', tex=6, col=srgb(236, 178, 186))
    mat('art_a', tex=7, col=srgb(242, 236, 228), col2=srgb(236, 170, 176), p=(2, 0.22))
    mat('art_b', tex=7, col=srgb(236, 240, 244), col2=srgb(130, 172, 216), p=(2, 0.18))


def kit_looks():
    """Blender look (realism kit): Poly Haven floor, oak, plaster, marble and fabrics. The preview keeps roomkit colours."""
    if ph is None or not KIT:
        return
    ph.texture('floor', 'laminate_floor_02', rot=90, tint=srgb(222, 200, 168), tint_amount=0.75, rough=0.9)
    oak = srgb(216, 188, 152)
    for i, ax in enumerate('xyz'):
        ph.texture(f'oak_{ax}', 'oak_veneer_01', tile=0.9, tint=oak, tint_amount=0.85, grain=i, rough=0.85, normal=0.6)
    ph.texture('wall', 'white_plaster_02', tile=1.6, tint=rk.MATS[rk.MATIDX['wall']][1:4], detail=0.18, normal=0.3)
    ph.texture('marble', 'marble_01', tile=0.8, tint=srgb(240, 240, 238), tint_amount=0.6, rough=0.6, detail=0.6)
    for m, tex, tile in (('mattress', 'cotton_jersey', 0.15), ('pil_white', 'rough_linen', 0.2), ('pil_blush', 'rough_linen', 0.2),
                         ('pil_sky', 'rough_linen', 0.2), ('uph', 'rough_linen', 0.25), ('seat_fab', 'rough_linen', 0.2),
                         ('seat_fab2', 'rough_linen', 0.2), ('plush', 'knitted_fleece', 0.12), ('plush2', 'knitted_fleece', 0.12)):
        ph.texture(m, tex, tile=tile, tint=rk.MATS[rk.MATIDX[m]][1:4], detail=0.5, normal=0.8)
        ph.shade(m, sheen=0.35)
    for nm in [n for n in rk.MATIDX if n.startswith('bin_')]:
        ph.texture(nm, 'rough_linen', tile=0.2, tint=rk.MATS[rk.MATIDX[nm]][1:4], detail=0.7, normal=1.0)
    for m in ('duv_g', 'duv_b', 'rug'):
        ph.shade(m, sheen=0.3)


# ------------------------------------------------------------------------------------------- helpers
def disc(inst, c, r, z0, z1, m, n=28):
    add(inst, lathe(rprof(r, z0, z1, min(0.004, (z1 - z0) * 0.45), 3), n, c), m)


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


def duvet(inst, x0, x1, y0, y1, z_top, z_hem, m, seed, skirts, r=0.045, puff=0.012):
    """A draped duvet: a wrinkled top over x0..x1, y0..y1 plus skirts on the sides listed in `skirts` ('s', 'n', 'w', 'e')."""
    ph_ = np.random.default_rng(seed).uniform(0, 6.283, 6)
    xc, yc, hx, hy = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2

    def wob(x, y):
        return (0.009 * math.sin(x * 9 + ph_[0]) * math.sin(y * 7 + ph_[1]) + 0.005 * math.sin(x * 17 + y * 11 + ph_[2])
                + puff * max(0.0, 1 - ((x - xc) / hx) ** 2) * max(0.0, 1 - ((y - yc) / hy) ** 2))
    nx, ny = max(8, int((x1 - x0) / 0.06)), max(8, int((y1 - y0) / 0.06))
    V = np.zeros((nx, ny, 3))
    for i, x in enumerate(np.linspace(x0, x1, nx)):
        for j, y in enumerate(np.linspace(y0, y1, ny)):
            V[i, j] = (x, y, z_top + wob(x, y))
    add(inst, grid_tris(V), m)
    for side in skirts:
        along = 'x' if side in 's n' else 'y'
        lo, hi = (x0, x1) if along == 'x' else (y0, y1)
        fixed = {'s': y0, 'n': y1, 'w': x0, 'e': x1}[side]
        sign = -1 if side in 'sw' else 1
        nu, nv = max(6, int(abs(hi - lo) / 0.03)), 10
        V = np.zeros((nu, nv, 3))
        for i, u in enumerate(np.linspace(lo, hi, nu)):
            fold = 0.011 * math.sin(u * 14 + ph_[3]) + 0.005 * math.sin(u * 31 + ph_[4])
            for j in range(nv):
                tt = j / (nv - 1)
                if tt < 0.4:
                    th = (tt / 0.4) * math.pi / 2
                    o, dz = r * math.sin(th), -r * (1 - math.cos(th))
                else:
                    q = (tt - 0.4) / 0.6
                    o, dz = r + fold * q, -r - (z_top - r - z_hem) * q
                w_ = wob(u, fixed) if along == 'x' else wob(fixed, u)
                if along == 'x':
                    V[i, j] = (u, fixed + sign * o, z_top + w_ * (1 - tt) + dz)
                else:
                    V[i, j] = (fixed + sign * o, u, z_top + w_ * (1 - tt) + dz)
        if sign < 0:
            V = V[::-1]
        add(inst, grid_tris(V), m)


def plush_bunny(inst, c, m, s=1.0, yaw=0.0):
    """A soft toy (body, head, two ears, a little nose) with no face print."""
    x, y, z = c
    P = [ellipsoid((0, 0, 0.07 * s), (0.065 * s, 0.055 * s, 0.075 * s), 14), ellipsoid((0, 0.005, 0.17 * s), (0.055 * s, 0.05 * s, 0.05 * s), 14)]
    for sg in (-1, 1):
        cc = np.array([sg * 0.025 * s, 0.0, 0.245 * s])
        P.append(xform(ellipsoid(cc, (0.014 * s, 0.01 * s, 0.045 * s), 8), about(cc, R('y', sg * 0.25))))
        P.append(ellipsoid((sg * 0.05 * s, 0.03 * s, 0.03 * s), (0.026 * s, 0.03 * s, 0.024 * s), 8))
    for PN in P:
        add(inst, xform(PN, T(x, y, z) @ R('z', math.radians(yaw))), m)
    add(inst, xform(ellipsoid((0, 0.052 * s, 0.17 * s), (0.008 * s, 0.006 * s, 0.006 * s), 6), T(x, y, z) @ R('z', math.radians(yaw))), 'toy_pink')


def placed(fn, inst, M, *a, **kw):
    """Build a kitprops prop at the origin, then move its triangles into piece `inst` with the 4x4 transform M."""
    fn('_tmp', (0.0, 0.0, 0.0), *a, **kw)
    parts = rk.INST.pop('_tmp'); rk.ORDER.remove('_tmp')
    if inst not in rk.INST:
        rk.INST[inst] = []; rk.ORDER.append(inst)
    Rm = M[:3, :3].astype(np.float32); tv = M[:3, 3].astype(np.float32)
    for P, N, mi in parts:
        rk.INST[inst].append(((P @ Rm.T + tv).astype(np.float32), (N @ Rm.T).astype(np.float32), mi))


def ball(inst, c, r, m):
    add(inst, ellipsoid(c, (r, r, r), 16), m)


def blocks(inst, x0, y0, z0, rng, n=6):
    """Wooden toy blocks in bright colours."""
    ms = ('toy_red', 'toy_blue', 'toy_yel', 'toy_grn', 'toy_pink', 'toy_wht')
    for k in range(n):
        s = 0.055
        cx, cy = x0 + (k % 3) * 0.065 + rng.uniform(-0.004, 0.004), y0 + (k // 3) * 0.065
        add(inst, xform(rbox((0, 0, s / 2), (s, s, s), 0.006, 3), T(cx, cy, z0) @ R('z', rng.uniform(-0.2, 0.2))), ms[k % len(ms)])


# ------------------------------------------------------------------------------------------- shell
def build_shell():
    r = 'room'
    add(r, box(-0.3, -0.3, -0.25, W + 0.3, D + 0.3, -0.012), 'subfloor')
    add('ceil', box(-0.3, -0.3, H, W + 0.3, D + 0.3, H + 0.12), 'ceiling')
    add('ground', box(-25, -25, -0.32, 25, 25, -0.27), 'ground')
    add(r, box(-0.3, -0.3, -0.25, 0, D + 0.3, H + 0.12), 'wall')                                   # west
    add(r, box(W, -0.3, -0.25, W + 0.3, D + 0.3, H + 0.12), 'wall')                                # east
    add(r, box(0, -0.3, -0.25, W, 0, H + 0.12), 'wall')                                            # south
    # north wall with the window (opening WX0..WX1, WZ0..WZ1), thickness 0.3
    add(r, box(0, D, -0.25, WX0, D + 0.3, H + 0.12), 'wall')
    add(r, box(WX1, D, -0.25, W, D + 0.3, H + 0.12), 'wall')
    add(r, box(WX0, D, -0.25, WX1, D + 0.3, WZ0 - 0.03), 'wall')
    add(r, box(WX0, D, WZ1, WX1, D + 0.3, H + 0.12), 'wall')
    add(r, box(WX0 - 0.03, D - 0.035, WZ0 - 0.03, WX1 + 0.03, D + 0.3, WZ0), 'marble')            # stone sill
    fy0, fy1 = D + 0.16, D + 0.21
    xm = (WX0 + WX1) / 2
    for b in (box(WX0, fy0, WZ0, WX0 + 0.05, fy1, WZ1), box(WX1 - 0.05, fy0, WZ0, WX1, fy1, WZ1),
              box(WX0 + 0.05, fy0, WZ1 - 0.05, WX1 - 0.05, fy1, WZ1), box(WX0 + 0.05, fy0, WZ0, WX1 - 0.05, fy1, WZ0 + 0.05),
              box(xm - 0.022, fy0, WZ0 + 0.05, xm + 0.022, fy1, WZ1 - 0.05)):
        add(r, b, 'white_cab')
    for b in (box(WX0, D, WZ0, WX0 + 0.008, fy0, WZ1), box(WX1 - 0.008, D, WZ0, WX1, fy0, WZ1),
              box(WX0 + 0.008, D, WZ1 - 0.008, WX1 - 0.008, fy0, WZ1)):
        add(r, b, 'white_in')                                                                       # reveals
    # skirting (south and west walls; the rest is behind joinery)
    for b in (box(0, 0, 0, 0.012, PY0, 0.06), box(0.012, 0, 0, EX, 0.012, 0.06)):
        add(r, b, 'white_cab')
    add('backdrop', box(-10, D + 4.0, -5, 14, D + 4.05, 9), 'backdrop')
    # floor: six strips that slap down (aisle), plus the floor inside the trundle bay (static)
    n = 6
    for k in range(n):
        y0, y1 = PY0 * k / n, PY0 * (k + 1) / n
        add(f'fl{k}', box(0, y0, -0.012, W, y1, 0.0), 'floor')
    add(r, box(1.56, PY0, -0.012, 2.56, D - 0.04, 0.0), 'floor')
    # ceiling light (flush round)
    add('ceil', lathe(rprof(0.22, H - 0.035, H, 0.012, 4), 36, (1.6, 1.7)), 'ceramic')


# ------------------------------------------------------------------------------------------- platform (girl's bed)
def build_platform(rng):
    p = 'plat'
    t = 0.04
    zt0 = PZ - 0.04
    wood(p, 0.0, PY0, zt0, PW - 0.002, D, PZ, 'oak')                                          # oak top
    add(p, box(0.0, PY0, 0.0, t, D, zt0), 'white_cab')                                        # west side
    add(p, box(0.76, PY0, 0.0, 0.80, 2.98, zt0), 'white_cab')                                # stile + divider D1 | D2
    add(p, box(1.52, PY0, 0.0, 1.56, D, zt0), 'white_cab')                                   # stile + divider D2 | trundle
    add(p, box(PW - 0.042, PY0, 0.0, PW - 0.002, D, zt0), 'white_cab')                       # east side
    add(p, box(t, 2.98, 0.0, 1.52, D, zt0), 'white_in')                                      # solid block behind the drawers
    add(p, box(1.56, D - 0.04, 0.0, PW - 0.042, D, zt0), 'white_in')                         # trundle bay back
    for a0, a1 in ((t, 0.76), (0.80, 1.52)):
        add(p, box(a0, PY0, 0.0, a1, 2.98, 0.03), 'plinth')                                  # drawer bay floors
    add(p, box(t, PY0, 0.278, 0.76, 2.98, 0.29), 'white_in')                                 # runner shelf between D1a and D1b
    add(p, box(1.56, PY0, zt0 - 0.012, PW - 0.042, D - 0.04, zt0), 'white_in')               # trundle bay ceiling lining
    # upholstered back cushions on the north wall (three panels) and the bedside niche at the west end
    for k in range(3):
        x0 = 0.62 + k * 0.64
        add(f'back{k}', rbox((x0 + 0.31, D - 0.035, PZ + 0.21), (0.61, 0.065, 0.36), 0.025, 4), 'uph')
    nc = 'niche'
    wood(nc, 0.0, 3.30, PZ, 0.56, D, PZ + 0.025, 'oak')
    add(nc, box(0.0, 3.30, PZ + 0.025, 0.02, D, 1.175), 'white_cab')                        # west cheek (against the wall)
    wood(nc, 0.0, 3.32, 1.175, 0.56, D, 1.20, 'oak')
    wood(nc, 0.0, 3.32, 0.88, 0.56, D, 0.90, 'oak')
    add(nc, box(0.54, 3.32, PZ + 0.025, 0.56, D, 1.175), 'white_cab')                       # east cheek
    # the girl's mattress, duvet, pillows and a bunny
    mx0, mx1, my0, my1 = 0.60, 2.54, 3.06, 3.96
    add('g_mat', rbox(((mx0 + mx1) / 2, (my0 + my1) / 2, PZ + 0.10), (mx1 - mx0, my1 - my0, 0.20), 0.05, 5), 'mattress')
    duvet('g_duv', 1.05, mx1 + 0.01, my0 - 0.01, my1 - 0.01, PZ + 0.24, PZ + 0.06, 'duv_g', 4, ('s', 'e'))
    pillow('g_pil1', (0.78, 3.72, PZ + 0.30), (0.62, 0.15, 0.42), 1.25, 'pil_white', yaw=math.pi / 2)
    pillow('g_pil2', (0.86, 3.30, PZ + 0.29), (0.40, 0.13, 0.34), 1.05, 'pil_blush', yaw=math.pi / 2)
    plush_bunny('g_bunny', (2.30, 3.50, PZ + 0.25), 'plush2', 1.1, yaw=200)
    # niche dressing: books, a bedside lamp, a small plant (Poly Haven model in Blender)
    g = kp.books('niche_bk', 0.05, 3.50, 0.90, 6, rng, along='y', depth=0.16, h=(0.15, 0.21))
    add('niche_lamp', lathe(rprof(0.05, PZ + 0.025, PZ + 0.04, 0.004, 3), 24, (0.28, 3.62)), 'ceramic')
    add('niche_lamp', tube([(0.28, 3.62, PZ + 0.035), (0.28, 3.62, PZ + 0.20)], 0.006, 8), 'alu')
    add('niche_lamp', lathe([(0.03, PZ + 0.27), (0.07, PZ + 0.27), (0.085, PZ + 0.17), (0.08, PZ + 0.165)], 24, (0.28, 3.62)), 'shade')


# ------------------------------------------------------------------------------------------- drawers under the platform
D1A = (0.042, 0.758, 0.292, PZ - 0.045)          # x0, x1, z0, z1 (top drawer of the left stack)
D1B = (0.042, 0.758, 0.032, 0.276)
D2 = (0.802, 1.518, 0.032, PZ - 0.045)          # the deep snack drawer
DR_DEPTH = 0.70


def drawer_box(nm, x0, x1, z0, z1, depth=DR_DEPTH):
    """A drawer: oak front at y FY..FY+0.02, white box behind it (inside the platform), a slim aluminium pull."""
    add(nm, box(x0 + 0.002, FY, z0 + 0.002, x1 - 0.002, FY + 0.02, z1 - 0.002), 'oak_x')
    xc = (x0 + x1) / 2
    add(nm, box(xc - 0.12, FY - 0.012, z1 - 0.05, xc + 0.12, FY, z1 - 0.038), 'alu')
    b0, b1 = x0 + 0.02, x1 - 0.02
    yb0, yb1 = FY + 0.02, FY + 0.02 + depth
    add(nm, box(b0, yb0, z0 + 0.012, b1, yb1, z0 + 0.026), 'white_in')
    for bb in (box(b0, yb0, z0 + 0.026, b0 + 0.012, yb1, z1 - 0.03), box(b1 - 0.012, yb0, z0 + 0.026, b1, yb1, z1 - 0.03),
               box(b0 + 0.012, yb1 - 0.012, z0 + 0.026, b1 - 0.012, yb1, z1 - 0.03)):
        add(nm, bb, 'white_in')
    return (b0 + 0.012, b1 - 0.012, yb0, yb1 - 0.012, z0 + 0.026)


SNACKS = []                                      # (piece) packets in the deep drawer, in drop order


def build_drawers(rng):
    i2 = drawer_box('d2', *D2)
    i1a = drawer_box('d1a', *D1A)
    i1b = drawer_box('d1b', *D1B)
    # D2: snack packets standing in four rows of three, packed edge to edge (wide faces toward the room)
    x0, x1, y0, y1, z0 = i2
    pal = ['snack', 'berry', 'fresh', 'kids', [(252, 206, 60), (236, 92, 72), (250, 246, 236)], [(120, 196, 110), (250, 230, 120), (250, 250, 246)]]
    prints = ['confetti', 'waves', 'geo', 'dots', 'stripes', 'motif']
    pw = (x1 - x0) / 3
    k = 0
    for row in range(4):
        yy = y0 + 0.07 + row * 0.155
        for col in range(3):
            nm = f'sn{k}'
            xx = x0 + pw * (col + 0.5)
            hh = 0.40 + 0.05 * ((k * 7) % 3) / 2
            M = T(xx + rng.uniform(-0.012, 0.012), yy, z0) @ R('z', math.radians(rng.uniform(-9, 9))) @ R('x', math.radians(rng.uniform(-16, 4)))
            placed(kp.packet, nm, M, (pw + 0.01, 0.085, hh), print_=prints[(k * 5) % 6], palette=pal[(k * 7 + row) % 6], seed=k)
            SNACKS.append(nm)
            k += 1
    for j in range(3):                               # a few more lying across the top, spilling over the rim
        nm = f'sn{k}'
        M = (T(x0 + 0.14 + j * 0.21, y0 + 0.18 + 0.17 * (j % 2), z0 + 0.43 + 0.02 * j) @ R('z', math.radians(rng.uniform(-25, 25)))
             @ R('x', math.radians(-80)))
        placed(kp.packet, nm, M, (0.20, 0.07, 0.28), print_=prints[(k * 5) % 6], palette=pal[(k * 3) % 6], seed=k)
        SNACKS.append(nm)
        k += 1
    # D1a (top): toys. D1b (bottom): folded clothes
    x0, x1, y0, y1, z0 = i1a
    blocks('d1a_blk', x0 + 0.03, y0 + 0.05, z0, rng, 6)
    blocks('d1a_blk', x0 + 0.03, y0 + 0.24, z0, rng, 6)
    ball('d1a_ball', (x0 + 0.55, y0 + 0.28, z0 + 0.06), 0.06, 'toy_blue')
    plush_bunny('d1a_box', (x0 + 0.40, y0 + 0.55, z0), 'plush', 0.9, yaw=170)
    ball('d1a_ball', (x0 + 0.42, y0 + 0.12, z0 + 0.075), 0.075, 'toy_red')
    add('d1a_car', rbox((x0 + 0.20, y0 + 0.40, z0 + 0.045), (0.26, 0.12, 0.07), 0.02, 3), 'toy_blue')
    for dx in (-0.08, 0.08):
        for dy in (-0.055, 0.055):
            add('d1a_car', lathe(rprof(0.025, -0.012, 0.012, 0.004, 3), 16, (0, 0)) if False else
                xform(tube([(0, -0.012, 0), (0, 0.012, 0)], 0.026, 14), T(x0 + 0.20 + dx, y0 + 0.40 + dy, z0 + 0.026) @ R('z', math.pi / 2)), 'blackm')
    add('d1a_car', rbox((x0 + 0.22, y0 + 0.40, z0 + 0.10), (0.13, 0.11, 0.05), 0.02, 3), 'toy_yel')
    add('d1a_box', rbox((x0 + 0.52, y0 + 0.43, z0 + 0.06), (0.16, 0.22, 0.12), 0.01, 3), 'bin_rose')
    x0, x1, y0, y1, z0 = i1b
    for j, (cols, prs) in enumerate((([(240, 120, 110), (250, 206, 80)], ['dots', None]), ([(60, 170, 180), (120, 170, 230)], ['stripes', None]),
                                     ([(250, 200, 60), (120, 200, 150)], [None, 'motif']), ([(236, 120, 160), (90, 140, 210)], [None, 'geo']))):
        kp.folded(f'd1b_f{j}', x0 + 0.17 + (j % 2) * 0.33, y0 + 0.18 + (j // 2) * 0.34, z0, (0.30, 0.28, 0.04), cols, 4, rng,
                  prints=prs)


# ------------------------------------------------------------------------------------------- trundle (the boy's bed)
def build_trundle():
    t = 'tr_frame'
    y0, y1 = 0.50, 2.20                          # built rolled out
    add(t, box(1.578, y0 - 0.022, 0.012, 2.542, y0 - 0.002, PZ - 0.047), 'oak_x')            # foot panel (= bay front when in)
    add(t, box(2.0 - 0.12, y0 - 0.034, PZ - 0.10, 2.0 + 0.12, y0 - 0.022, PZ - 0.088), 'alu')
    add(t, box(TRX0, y0, 0.05, TRX0 + 0.022, y1, 0.24), 'white_cab')
    add(t, box(TRX1 - 0.022, y0, 0.05, TRX1, y1, 0.24), 'white_cab')
    add(t, box(TRX0 + 0.022, y1 - 0.022, 0.05, TRX1 - 0.022, y1, 0.30), 'white_cab')         # head board
    add(t, box(TRX0 + 0.022, y0, 0.06, TRX1 - 0.022, y1 - 0.022, 0.08), 'oak_y')             # base board
    for (x, y) in ((TRX0 + 0.06, y0 + 0.08), (TRX1 - 0.06, y0 + 0.08), (TRX0 + 0.06, y1 - 0.08), (TRX1 - 0.06, y1 - 0.08)):
        add(t, xform(tube([(0, -0.012, 0), (0, 0.012, 0)], 0.026, 14), T(x, y, 0.026)), 'castor')
    add('tr_mat', rbox(((TRX0 + TRX1) / 2, (y0 + y1 - 0.02) / 2, 0.155), (TRX1 - TRX0 - 0.05, y1 - y0 - 0.06, 0.15), 0.045, 5), 'mattress')
    duvet('tr_duv', TRX0 + 0.015, TRX1 - 0.015, y0 + 0.02, 1.78, 0.25, 0.12, 'duv_b', 9, ('s', 'w', 'e'), r=0.035)
    pillow('tr_pil', ((TRX0 + TRX1) / 2, 1.98, 0.29), (0.56, 0.12, 0.36), 1.35, 'pil_sky')
    plush_bunny('tr_bear', (TRX1 - 0.18, 1.80, 0.245), 'plush', 1.0, yaw=150)


# ------------------------------------------------------------------------------------------- east storage wall
S3_DOORS = [(2.22, 3.10), (3.10, 3.98)]           # S3 upper doors (y ranges), z 1.50..2.68
S2_DOORS = [(1.27, 1.725), (1.725, 2.178)]        # S2 upper doors, z 1.34..2.68
S1_DOORS = [(0.02, 0.625), (0.625, 1.23)]          # wardrobe doors, z 0.03..2.68
S2_CELLS = []                                     # (name, y0, y1, z0, z1)


def carcass(nm, y0, y1, shelves=(), back='white_in'):
    """Cabinet body against the east wall: x 2.62..3.2 (front edges at 2.62), sides, top, bottom, back, shelves."""
    xa, xb = 2.62, W
    add(nm, box(xa, y0, 0.0, xb, y0 + 0.02, H - 0.005), 'white_cab')
    add(nm, box(xa, y1 - 0.02, 0.0, xb, y1, H - 0.005), 'white_cab')
    add(nm, box(xa, y0 + 0.02, H - 0.025, xb, y1 - 0.02, H - 0.005), 'white_cab')
    add(nm, box(xa, y0 + 0.02, 0.0, xb, y1 - 0.02, 0.03), 'plinth')
    add(nm, box(xb - 0.02, y0 + 0.02, 0.03, xb, y1 - 0.02, H - 0.025), back)
    for z in shelves:
        add(nm, box(xa + 0.01, y0 + 0.02, z - 0.02, xb - 0.02, y1 - 0.02, z), 'white_in')


def door_leaf(nm, y0, y1, z0, z1, m='white_cab'):
    add(nm, box(2.598, y0 + 0.002, z0, 2.618, y1 - 0.002, z1), m)
    yc = y1 - 0.05 if nm.endswith('0') else y0 + 0.05
    add(nm, box(2.586, yc - 0.006, z0 + 0.05, 2.598, yc + 0.006, z0 + 0.32) if z1 - z0 < 1.5 else
        box(2.586, yc - 0.006, 1.0, 2.598, yc + 0.006, 1.30), 'alu')


def build_storage(rng):
    # S3: tall cabinet beside the window (on the platform's east end): open cubbies 0.60..1.48, doors above
    y0, y1 = S3Y
    carcass('s3', y0, y1, shelves=(PZ + 0.02, 1.04, 1.50, 2.10))
    add('s3', box(2.62, y0 + 0.02, 0.03, 2.64, y1 - 0.02, PZ + 0.0), 'white_cab')                    # low front (behind the platform)
    add('s3', box(2.62, 3.09, PZ + 0.02, 3.18, 3.11, 1.48), 'white_in')                               # cubby divider
    for k, (a, b) in enumerate(S3_DOORS):
        door_leaf(f's3d{k}', a, b, 1.50, H - 0.02, 'oak_z')
    # S3 contents: open cubbies (basket, books, a plant, toys) and the upper shelves (boxes and packaged goods)
    kp.books('s3_bk', 2.70, 2.26, 1.04, 14, rng, along='y', depth=0.24, h=(0.20, 0.28))
    add('s3_box', rbox((2.90, 3.55, PZ + 0.02 + 0.12), (0.40, 0.36, 0.24), 0.02, 3), 'bin_sand')
    add('s3_box', rbox((2.90, 3.55, PZ + 0.26 + 0.09), (0.36, 0.30, 0.16), 0.02, 3), 'bin_rose')
    ball('s3_toy', (2.80, 2.50, PZ + 0.02 + 0.09), 0.09, 'toy_yel')
    blocks('s3_toy', 2.76, 2.68, PZ + 0.02, rng, 6)
    for k, zz in enumerate((1.50, 2.10)):
        nm = f's3_up{k}'
        for j, yy in enumerate(np.arange(2.30, 3.92, 0.27)):
            if (j + k) % 3 == 0:
                kp.boxed(nm, (2.90, yy + 0.11, zz), (0.22, 0.38, 0.24 if k == 0 else 0.20), print_=('geo', 'check', 'dots')[j % 3],
                         palette=('pastel', 'kids', 'fresh')[(j + k) % 3], seed=10 + j + 7 * k, yaw=90)
            else:
                add(nm, rbox((2.90, yy + 0.11, zz + 0.12), (0.40, 0.24, 0.24 if k == 0 else 0.20), 0.02, 3),
                    ('bin_blue', 'bin_sage', 'bin_grey', 'bin_rose')[(j + 2 * k) % 4])
    # S2: the tall cabinet of pink packaged goods: open cubbies (2 x 3) below, doors above
    y0, y1 = S2Y
    carcass('s2', y0, y1, shelves=(0.06, 0.48, 0.90, 1.32))
    ym = (y0 + y1) / 2
    add('s2', box(2.62, ym - 0.01, 0.06, 3.18, ym + 0.01, 1.30), 'white_in')
    for row, (za, zb) in enumerate(((0.06, 0.46), (0.48, 0.88), (0.90, 1.30))):
        for col, (ya, yb) in enumerate(((y0 + 0.02, ym - 0.01), (ym + 0.01, y1 - 0.02))):
            S2_CELLS.append((f's2c{row}{col}', ya, yb, za, zb))
    pinks = [[(242, 168, 196), (252, 228, 236), (214, 96, 150), (255, 255, 255)],
             [(236, 150, 186), (250, 214, 226), (180, 110, 190), (255, 250, 250)],
             [(248, 186, 206), (255, 238, 242), (226, 120, 160), (140, 196, 230)],
             [(176, 222, 204), (240, 250, 246), (90, 170, 150), (255, 255, 255)],
             [(250, 248, 246), (240, 180, 200), (200, 120, 170), (255, 225, 120)]]
    for k, (nm, ya, yb, za, zb) in enumerate(S2_CELLS):
        w = (yb - ya - 0.02) / 2
        for i in range(2):
            for j in range(2):
                kp.boxed(nm, (2.92, ya + 0.01 + w * (i + 0.5), za + j * 0.185), (w - 0.006, 0.40, 0.18), print_='motif',
                         palette=pinks[(k * 3 + i * 2 + j) % 5], seed=20 + k * 4 + i * 2 + j, yaw=90)
    for k, (a, b) in enumerate(S2_DOORS):
        door_leaf(f's2d{k}', a, b, 1.34, H - 0.02)
    for k, zz in enumerate((1.34, 1.80, 2.24)):
        nm = f's2_up{k}'
        if k == 0:
            for j in range(5):
                kp.can(nm, (2.75, y0 + 0.12 + j * 0.17, zz), 0.045, 0.14, print_=('waves', 'dots', 'stripes')[j % 3], palette='berry', seed=40 + j)
            kp.jar(nm, (2.95, y0 + 0.20, zz), 0.055, 0.20, 'candy')
            kp.jar(nm, (2.95, y0 + 0.40, zz), 0.055, 0.20, 'pasta')
        else:
            for j in range(3):
                kp.boxed(nm, (2.90, y0 + 0.17 + j * 0.30, zz), (0.28, 0.36, 0.30 if k == 1 else 0.26), print_=('motif', 'confetti', 'geo')[j],
                         palette=pinks[(j + k) % 3] if j != 1 else 'berry', seed=60 + j + 3 * k, yaw=90)
    add('s2', box(2.62, y0 + 0.02, 1.78, 3.18, y1 - 0.02, 1.80), 'white_in')
    add('s2', box(2.62, y0 + 0.02, 2.22, 3.18, y1 - 0.02, 2.24), 'white_in')
    # S1: wardrobe: hanging rail, folded stacks above, two drawers below
    y0, y1 = S1Y
    carcass('s1', y0, y1, shelves=(0.80, 2.18))
    add('s1', box(2.62, 0.62, 0.03, 3.18, 0.64, 0.80), 'white_in')
    add('s1', tube([(2.91, y0 + 0.03, 2.10), (2.91, y1 - 0.03, 2.10)], 0.012, 12), 'alu')
    for k, (a, b) in enumerate(S1_DOORS):
        door_leaf(f's1d{k}', a, b, 0.03, H - 0.02)
    cols = [(240, 160, 180), (120, 170, 222), (250, 210, 110), (246, 246, 244), (160, 196, 150), (226, 104, 90), (200, 190, 230),
            (90, 120, 170), (244, 200, 200), (140, 200, 210), (236, 236, 236), (250, 176, 120), (180, 210, 240), (220, 130, 160)]
    for j, yy in enumerate(np.linspace(y0 + 0.08, y1 - 0.08, 14)):
        kp.tee('_tmp', 2.91, float(yy), 2.10, cols[j], axis='x', print_=('stripes', None, 'dots', None, 'motif', None, 'geo')[j % 7],
               seed=j, length=0.54 + 0.05 * ((j * 5) % 4), width=0.42)
        parts = rk.INST.pop('_tmp'); rk.ORDER.remove('_tmp')
        Mt = about((2.91, float(yy), 1.8), S(1.0, 2.3, 1.0))
        Rm, tv = Mt[:3, :3].astype(np.float32), Mt[:3, 3].astype(np.float32)
        rk.INST.setdefault('s1_hang', [])
        if 's1_hang' not in rk.ORDER:
            rk.ORDER.append('s1_hang')
        for P_, N_, mi in parts:
            P2 = P_ @ Rm.T + tv
            dz = 2.10 - 0.05 - P2[..., 2]                                  # a little shoulder curve: the sides fall away
            P2[..., 2] -= 0.03 * np.clip(np.abs(P2[..., 0] - 2.91) / 0.21, 0, 1) ** 2 * (dz < 0.12)
            rk.INST['s1_hang'].append((P2.astype(np.float32), N_, mi))
    for j in range(3):
        kp.folded('s1_fold', 2.92, 0.22 + j * 0.40, 2.18, (0.34, 0.36, 0.045), [cols[(j * 3 + i) % len(cols)] for i in range(5)], 5, rng,
                  axis='y')
    for k, (za, zb) in enumerate(((0.42, 0.79), (0.04, 0.41))):
        nm = f's1_dr{k}'
        add(nm, box(2.62, 0.645, za + 0.004, 2.64, y1 - 0.024, zb - 0.004), 'oak_z')
        add(nm, box(2.608, 0.88, zb - 0.06, 2.62, 1.00, zb - 0.048), 'alu')
        add(nm, box(2.64, 0.665, za + 0.01, 3.14, y1 - 0.044, za + 0.024), 'white_in')
        add(nm, box(2.64, 0.665, za + 0.024, 2.652, y1 - 0.044, zb - 0.04), 'white_in')
        add(nm, box(3.128, 0.665, za + 0.024, 3.14, y1 - 0.044, zb - 0.04), 'white_in')
    kp.folded('s1_drc0', 2.85, 0.82, 0.42 + 0.024, (0.30, 0.26, 0.04), [(240, 150, 170), (250, 250, 248), (120, 170, 222)], 4, rng, axis='y',
              prints=['dots', None, 'stripes'])
    kp.folded('s1_drc0', 2.85, 1.07, 0.42 + 0.024, (0.30, 0.22, 0.04), [(250, 206, 96), (160, 196, 150), (246, 246, 244)], 4, rng, axis='y',
              prints=[None, 'geo', None])
    add('s1', box(2.64, 0.02, 0.38, 3.18, 0.62, 0.40), 'white_in')
    kp.folded('s1_shoes', 2.88, 0.18, 0.40, (0.32, 0.26, 0.04), [(240, 120, 110), (250, 206, 80), (246, 246, 244)], 6, rng, axis='y')
    kp.folded('s1_shoes', 2.88, 0.46, 0.40, (0.32, 0.26, 0.04), [(60, 170, 180), (236, 120, 160), (120, 170, 230)], 6, rng, axis='y')
    for j in range(2):                                                               # shoe boxes, two stacks of three
        for i in range(3):
            kp.boxed('s1_shoes', (2.77, 0.15 + 0.29 * j, 0.03 + 0.112 * i), (0.27, 0.25, 0.105), print_=('dots', 'geo', 'stripes')[(i + j) % 3],
                     palette=('pastel', 'fresh', 'berry')[(i + 2 * j) % 3], seed=90 + 3 * j + i, yaw=90)
    if ph is not None and KIT:
        ph.model('s1_bask', 'wicker_basket_02', at=(3.04, 0.32, 0.03), size=0.27, yaw=90)
    else:
        add('s1_bask', rbox((3.04, 0.32, 0.15), (0.26, 0.26, 0.24), 0.02, 3), 'bin_sand')


# ------------------------------------------------------------------------------------------- blinds
def build_blinds():
    xa, xb = WX0 + 0.012, WX1 - 0.012
    yb = D + 0.045
    add('bl_head', rbox(((xa + xb) / 2, yb, WZ1 - 0.03), (xb - xa, 0.05, 0.045), 0.006, 3), 'slat')
    for i in range(NSL):
        z = SL_TOP - i * SL_P
        add(f'bl_s{i}', box(xa + 0.004, yb - 0.017, z - 0.0015, xb - 0.004, yb + 0.017, z + 0.0015), 'slat')
    add('bl_bot', rbox(((xa + xb) / 2, yb, SL_BOT - 0.03), (xb - xa - 0.006, 0.040, 0.014), 0.005, 3), 'slat')


# ------------------------------------------------------------------------------------------- desks (west wall)
def build_desks(rng):
    for k, (ya, yb) in enumerate((DESK_A, DESK_B)):
        dn = f'desk{k}'
        wood(dn, 0.0, ya, DESK_Z - 0.03, 0.56, yb, DESK_Z, 'oak')
        add(dn, box(0.0, ya, 0.0, 0.54, ya + 0.022, DESK_Z - 0.03), 'white_cab')
        add(dn, box(0.0, yb - 0.022, 0.0, 0.54, yb, DESK_Z - 0.03), 'white_cab')
        add(dn, box(0.0, ya + 0.022, DESK_Z - 0.16, 0.02, yb - 0.022, DESK_Z - 0.03), 'white_in')
        # drawer under the top
        dr = f'ddr{k}'
        add(dr, box(0.54, ya + 0.026, DESK_Z - 0.145, 0.558, yb - 0.026, DESK_Z - 0.034), 'white_cab')
        add(dr, box(0.558, (ya + yb) / 2 - 0.08, DESK_Z - 0.075, 0.568, (ya + yb) / 2 + 0.08, DESK_Z - 0.065), 'alu')
        add(dr, box(0.06, ya + 0.04, DESK_Z - 0.14, 0.54, yb - 0.04, DESK_Z - 0.128), 'white_in')
        for j, col in enumerate(('toy_red', 'toy_blue', 'toy_yel', 'toy_grn', 'toy_pink', 'toy_red', 'toy_blue', 'toy_yel', 'toy_grn')):
            yy = ya + 0.12 + j * 0.04
            add(f'ddr{k}_c', xform(tube([(0.0, 0.0, 0.0), (0.17, 0.0, 0.0)], 0.0055, 6), T(0.30, yy, DESK_Z - 0.122) @ R('z', 0.05 * (j - 4))), col)
        kp.boxed(f'ddr{k}_c', (0.22, yb - 0.20, DESK_Z - 0.128), (0.12, 0.18, 0.05), print_='geo', palette='kids', seed=80 + k, yaw=0)
        # two wall shelves above, with books and a box
        for j, z in enumerate((1.08, 1.40)):
            sn = f'wsh{k}{j}'
            wood(sn, 0.0, ya + 0.04, z, 0.24, yb - 0.04, z + 0.022, 'oak')
            kp.books(f'wbk{k}{j}', 0.02, ya + 0.08, z + 0.022, 9 if j == 0 else 7, rng, along='y', depth=0.19, h=(0.17, 0.25))
        add(f'wbk{k}1', rbox((0.12, yb - 0.17, 1.422 + 0.09), (0.20, 0.20, 0.18), 0.015, 3), ('bin_rose', 'bin_blue')[k])
        # desk things: a lamp, a pencil cup, a notebook
        ln = f'dlamp{k}'
        lx, ly = 0.16, yb - 0.14
        add(ln, lathe(rprof(0.06, DESK_Z, DESK_Z + 0.016, 0.005, 3), 28, (lx, ly)), 'ceramic')
        add(ln, tube([(lx, ly, DESK_Z + 0.01), (lx + 0.03, ly, DESK_Z + 0.34), (lx + 0.16, ly, DESK_Z + 0.40)], 0.008, 10), 'alu')
        add(ln, xform(lathe([(0.0, 0.0), (0.03, 0.0), (0.05, -0.08), (0.048, -0.085)], 24, (0, 0)), T(lx + 0.18, ly, DESK_Z + 0.43)), 'shade')
        add(f'dlamp{k}_on', ellipsoid((lx + 0.18, ly, DESK_Z + 0.36), (0.018, 0.018, 0.018), 8), 'bulb')
        cn = f'dcup{k}'
        add(cn, lathe([(0, DESK_Z), (0.034, DESK_Z), (0.036, DESK_Z + 0.10), (0.032, DESK_Z + 0.10), (0.030, DESK_Z + 0.01), (0, DESK_Z + 0.01)],
                      22, (0.40, ya + 0.12)), ('pil_blush', 'pil_sky')[k])
        for j, col in enumerate(('toy_red', 'toy_yel', 'toy_blue', 'toy_grn')):
            a = j * 1.57
            add(cn, tube([(0.40 + 0.012 * math.cos(a), ya + 0.12 + 0.012 * math.sin(a), DESK_Z + 0.02),
                          (0.40 + 0.022 * math.cos(a), ya + 0.12 + 0.022 * math.sin(a), DESK_Z + 0.17)], 0.004, 6), col)
        add(f'dnote{k}', xform(box(-0.11, -0.15, 0, 0.11, 0.15, 0.012), T(0.36, (ya + yb) / 2 + 0.02, DESK_Z) @ R('z', 0.12 - 0.2 * k)),
            ('art_b', 'art_a')[k])
        # chair (faces the desk: back to the east)
        cx, cy = CHAIRS[k]
        ch = f'chair{k}'
        add(ch, rbox((cx, cy, 0.385), (0.36, 0.38, 0.05), 0.02, 3), ('seat_fab', 'seat_fab2')[k])
        for (dx, dy) in ((-0.15, -0.16), (0.15, -0.16), (-0.15, 0.16), (0.15, 0.16)):
            add(ch, tube([(cx + dx * 1.08, cy + dy * 1.08, 0.0), (cx + dx, cy + dy, 0.36)], 0.014, 8), 'oak_z')
        for dy in (-0.16, 0.16):
            add(ch, tube([(cx + 0.16, cy + dy, 0.36), (cx + 0.20, cy + dy, 0.74)], 0.013, 8), 'oak_z')
        add(ch, rbox((cx + 0.195, cy, 0.66), (0.03, 0.36, 0.14), 0.012, 3), 'oak_y')
    # rug between the desks and the trundle lane, and wall art over desk A
    add('rug', rbox((1.08, 1.10, 0.006), (0.92, 1.70, 0.012), 0.005, 3), 'rug')
    add('art', box(0.0, 0.25, 1.78, 0.022, 0.83, 2.22), 'oak_z')
    add('art', box(0.022, 0.27, 1.80, 0.025, 0.81, 2.20), 'art_a')
    add('art', box(0.0, 1.25, 1.78, 0.022, 1.83, 2.22), 'oak_z')
    add('art', box(0.022, 1.27, 1.80, 0.025, 1.81, 2.20), 'art_b')


# ------------------------------------------------------------------------------------------- build
GIRL = BOY = None
GIRL_LOOK = dict(top=(236, 140, 172), bottom=(246, 236, 236), shoes=(250, 250, 250), hair=(62, 40, 28), hair_style='long',
                 sleeves='short', print='dots')
BOY_LOOK = dict(top=(96, 160, 222), bottom=(70, 84, 120), shoes=(242, 244, 246), hair=(84, 58, 40), hair_style='short',
                sleeves='short', print='stripes')


def build():
    global GIRL, BOY
    materials()
    rng = np.random.default_rng(6)
    build_shell()
    build_platform(rng)
    build_drawers(rng)
    build_trundle()
    build_storage(rng)
    build_blinds()
    build_desks(rng)
    add('_t', (np.array([[[0, 0, -5.0], [0.001, 0, -5.0], [0, 0.001, -5.0]]]), np.array([[[0, 0, 1.0]] * 3])), 'wall')
    GIRL = fg.Person('girl', 'girl', look=GIRL_LOOK).build('stand', at=(1.98, 2.52, 200.0), seat=PZ)
    BOY = fg.Person('boy', 'boy', look=BOY_LOOK).build('stand', at=BOY_STAND)
    if ph is not None and KIT:
        kit_looks()
        ph.model('n_plant', 'potted_plant_04', at=(0.28, 3.42, PZ + 0.025), height=0.26, yaw=30)    # one alpha-leaf plant only (speed)
        add('s3_plant', lathe([(0, 1.04), (0.06, 1.04), (0.075, 1.12), (0.06, 1.24), (0.035, 1.30), (0.04, 1.33), (0, 1.33)], 24, (2.88, 3.50)), 'ceramic')
        ph.model('d1a_duck', 'rubber_duck_toy', at=(0.62, 2.62, D1A[2] + 0.04), height=0.08, yaw=200)
        ph.model('s3_bask', 'wicker_basket_01', at=(2.90, 2.92, PZ + 0.02), height=0.22, yaw=90)
        ph.model('apple0', 'food_apple_01', at=(0.42, 0.62, DESK_Z), height=0.075)
        ph.model('ball_rug', 'football', at=(1.30, 0.62, 0.012), height=0.18, yaw=30)
        ph.credits(HERE)
    else:
        plant('n_plant', 0.28, 3.42, PZ + 0.025, 0.045, 0.07, rng)
        plant('s3_plant', 2.88, 3.50, 1.04, 0.06, 0.10, rng)
        ball('d1a_duck', (0.62, 2.62, D1A[2] + 0.08), 0.04, 'toy_yel')
        add('s3_bask', rbox((2.90, 2.92, PZ + 0.13), (0.34, 0.30, 0.22), 0.02, 3), 'bin_sand')
        ball('apple0', (0.42, 0.62, DESK_Z + 0.038), 0.038, 'toy_red')
        ball('ball_rug', (1.30, 0.62, 0.10), 0.09, 'toy_wht')


def plant(inst, cx, cy, z0, r, h, rng, n=9, pot='ceramic'):
    add(inst, lathe([(0, z0), (r * 0.8, z0), (r, z0 + h), (r * 1.06, z0 + h + 0.006), (0, z0 + h + 0.006)], 20, (cx, cy)), pot)
    for k in range(n):
        a = 2 * math.pi * k / n + rng.uniform(-0.25, 0.25)
        lean = rng.uniform(0.3, 0.8)
        L = rng.uniform(0.07, 0.13) * (r / 0.05)
        c = np.array([cx + math.cos(a) * L * 0.4 * lean, cy + math.sin(a) * L * 0.4 * lean, z0 + h + L * 0.55])
        add(inst, xform(ellipsoid(c, (0.016, 0.016, L * 0.55), 7), about(c, R('z', a) @ R('x', lean * 0.6))), 'leaf' if k % 2 else 'leaf2')


# ------------------------------------------------------------------------------------------- camera
def P(x, y, z, yaw, pitch, vf=84.0):
    return dict(pos=(x, y, z), yaw=yaw, pitch=pitch, vf=vf)


def look(x, y, z, tx, ty, tz, vf=84.0):
    dx, dy, dz = tx - x, ty - y, tz - z
    return P(x, y, z, math.degrees(math.atan2(dx, dy)), math.degrees(math.atan2(dz, math.hypot(dx, dy))), vf)


ST = [
    (0.00, 1.85, (look(1.50, 1.10, 1.38, 1.55, 3.00, 0.55, 88), look(1.10, 1.15, 1.55, 1.90, 3.60, 0.85, 84))),     # S1a hook: the platform slams close to the lens
    (2.10, 3.75, (look(2.45, 1.55, 1.70, 1.30, 3.45, 0.65, 82), look(1.95, 2.05, 1.55, 0.70, 3.60, 0.65, 80))),     # S1b the girl's bed makes itself
    (3.95, 5.70, (look(0.55, 0.30, 1.45, 2.05, 1.55, 0.20, 84), look(0.95, 0.45, 1.35, 2.20, 1.75, 0.20, 80))),     # S2a the trundle builds
    (5.90, 7.60, (look(2.45, 0.30, 1.40, 2.05, 1.20, 0.20, 84), look(2.40, 0.95, 1.30, 1.70, 2.90, 0.20, 82))),     # S2b it rolls away under the platform
    (7.85, 9.85, (look(0.85, 2.30, 1.62, 1.80, 4.00, 1.75, 80), look(2.10, 2.55, 1.35, 1.55, 4.00, 0.85, 82))),     # S3 the blinds (pan)
    (10.10, 13.45, (look(0.40, 1.20, 1.75, 1.18, 2.45, 0.30, 74), look(1.70, 1.15, 1.70, 1.15, 2.50, 0.30, 74))),   # S4a the deep snack drawer (orbit)
    (13.70, 15.55, (look(0.70, 0.90, 1.85, 0.42, 2.35, 0.18, 76), look(1.25, 1.00, 1.70, 0.45, 2.30, 0.15, 76))),   # S4b toy + clothes drawers (high)
    (15.80, 17.55, (look(1.75, 1.30, 1.45, 0.65, 2.25, 0.20, 82), look(1.95, 0.95, 1.35, 0.80, 2.30, 0.20, 82))),   # S4c all three open, close cascade
    (17.80, 20.45, (look(1.00, 1.15, 1.60, 3.00, 2.70, 1.30, 84), look(1.55, 1.55, 1.50, 3.00, 3.00, 1.05, 80))),   # S5a storage wall arrives, S3 fills
    (20.70, 22.80, (look(1.30, 0.80, 1.20, 2.62, 1.72, 0.70, 80), look(1.50, 1.00, 1.45, 2.62, 1.72, 1.60, 80))),   # S5b pink cubbies, crane up
    (23.05, 25.85, (look(1.40, 0.45, 1.25, 2.75, 0.62, 1.20, 84), look(1.62, 0.75, 1.15, 2.75, 0.62, 1.05, 84))),   # S5c wardrobe, square on at chest height
    (26.10, 29.85, (look(0.30, 1.35, 1.30, 2.05, 1.55, 0.35, 92), look(0.42, 1.45, 1.30, 2.05, 1.55, 0.35, 90))),   # S6a WOW profile from the west
    (30.10, 31.85, (look(1.25, 0.25, 2.30, 2.00, 2.00, 0.30, 84), look(1.95, 0.40, 2.20, 1.90, 2.10, 0.35, 80))),   # S6c high: bed under bed (push in)
    (32.05, 35.40, (look(2.10, 0.45, 1.35, 0.30, 0.80, 0.45, 84), look(1.60, 1.85, 1.30, 0.20, 0.80, 0.70, 82))),   # S7a desks build (slide + pan)
    (35.65, 38.10, (look(1.95, 0.20, 1.45, 0.40, 1.35, 0.70, 82), look(1.70, 0.45, 1.30, 0.35, 1.70, 0.65, 78))),   # S7b kids at the desks
    (38.35, 40.70, (look(2.30, 0.25, 1.85, 0.55, 1.60, 0.60, 86), look(2.25, 0.70, 1.75, 0.50, 1.30, 0.60, 84))),   # S7c high 3/4: wave, ball
    (40.95, DUR, (look(0.95, 0.15, 1.75, 2.20, 3.00, 0.95, 90), look(1.60, 0.50, 1.55, 1.55, 3.10, 0.95, 86))),     # S8 final drifting 3/4 wide (slide + pan)
]
HOOK_T = 0.40
HOOK_P = look(1.50, 1.05, 1.38, 1.65, 4.00, 1.25, 88)    # frame 1: level at the empty room and the window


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
    if t < HOOK_T:                       # frame 1 looks level at the empty room, then tilts down with the falling platform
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
LSUN = (240000.0, 200000.0, 140000.0)
LFILL = (1.9, 1.88, 1.84)
LCEIL = (0.9, 0.9, 0.9)
LBOX = (7.5, 7.3, 7.0)
LLAMP = (90.0, 76.0, 54.0)
SPANS = dict(dr=(0, 0), s3=(0, 0), s2=(0, 0), s1=(0, 0), tr=(0, 0), lamp=1e9)


def k(L, f):
    return tuple(v * f for v in L)


def ramp(t, on, off=1e9, r=0.08):
    return c01((t - on) / r) * (1 - c01((t - off) / r))


def lights(mats4, vis):
    t = mats4['_t'][0, 3] if '_t' in mats4 else (0.0 if not REST else -1.0)
    Ls = []
    Ls.append(rect_light((WX0, D + 0.24, WZ0), (WX1 - WX0, 0, 0), (0, 0, WZ1 - WZ0), LSKY, always=1))               # 0 sky
    sc = np.array([(WX0 + WX1) / 2, D + 0.15, (WZ0 + WZ1) / 2 + 0.1]) - SUN_DIR * 3.0
    Ls.append(spot_rect(tuple(sc), tuple(SUN_DIR), 0.07, LSUN, 0.0))                                               # 1 sun
    Ls.append(rect_light((0.3, 0.01, 0.4), (0, 0, 1.9), (2.4, 0, 0), LFILL))                                        # 2 fill +y (south wall)
    Ls.append(rect_light((0.006, 0.3, 0.5), (0, 3.4, 0), (0, 0, 1.8), k(LFILL, 1.0 + 1.6 * ramp(t, SPANS['s1'][0] - 0.2, SPANS['s1'][1], 0.3))))   # 3 fill +x (west wall)
    Ls.append(rect_light((2.58, 0.2, 0.5), (0, 0, 1.8), (0, 1.9, 0), k(LFILL, 1.0 + 0.8 * ramp(t, 31.95, 1e9, 0.3))))                                # 4 fill -x (front of the storage)
    Ls.append(rect_light((0.3, 0.3, H - 0.01), (0, 3.4, 0), (2.6, 0, 0), LCEIL))                                    # 5 ceiling fill
    a0, a1 = SPANS['dr']
    Ls.append(rect_light((0.05, 1.35, 1.25), (0, 0.75, 0), (1.45, 0, 0), k(LBOX, ramp(t, a0, a1, 0.15) * 0.55)))     # 6 over the open drawers
    a0, a1 = SPANS['s3']
    Ls.append(rect_light((2.64, 2.25, H - 0.06), (0, 1.70, 0), (0.5, 0, 0), k(LBOX, ramp(t, a0, a1, 0.12) * 3.0)))   # 7 inside S3 (top)
    a0, a1 = SPANS['s2']
    Ls.append(rect_light((2.64, 1.28, H - 0.06), (0, 0.88, 0), (0.5, 0, 0), k(LBOX, ramp(t, a0, a1, 0.12) * 3.0)))   # 8 inside S2 (top)
    a0, a1 = SPANS['s1']
    Ls.append(rect_light((2.64, 0.04, 2.15), (0, 1.17, 0), (0.5, 0, 0), k(LBOX, ramp(t, a0, a1, 0.12) * 2.0)))       # 9 inside S1 (under the shelf)
    Ls.append(sphere_light((0.34, DESK_A[1] - 0.14, DESK_Z + 0.36), 0.02, k(LLAMP, ramp(t, SPANS['lamp'], 1e9, 0.06))))   # 10 desk lamp A
    Ls.append(sphere_light((0.34, DESK_B[1] - 0.14, DESK_Z + 0.36), 0.02, k(LLAMP, ramp(t, SPANS['lamp'] + 0.15, 1e9, 0.06))))  # 11 lamp B
    a0, a1 = SPANS['tr']
    Ls.append(rect_light((1.60, 0.45, 1.90), (0, 1.80, 0), (0.92, 0, 0), k(LBOX, ramp(t, a0, a1, 0.15) * 0.35)))     # 12 over the trundle
    Ls.append(rect_light((0.6, 0.1, 2.3), (0, 2.0, 0), (0.9, 0, 0), k(LFILL, 0.6 + 1.2 * ramp(t, 31.95, 1e9, 0.3))))                                 # 13 fill down over the desks
    Ls.append(rect_light((1.58, 2.25, PZ - 0.06), (0, 1.65, 0), (0.96, 0, 0), k(LBOX, ramp(t, a0, a1, 0.15) * 0.45)))  # 14 inside the trundle bay
    return Ls


BLENDER = dict(
    exposure=-1.15,
    persistent=False,
    look='AgX - Medium High Contrast',
    separate=['backdrop'],
    fill_lights=[2, 3, 4, 5, 6, 7, 8, 9, 12, 13, 14],
    wood_scale=(55.0, 1.6),
    bake_rect={'backdrop': (-3.0, 7.0, -2.0, 6.0)},
    bake_px={'backdrop': 0.006, 'floor': 0.0015},
    shutter=0.5,
    geo_bevel_skip=('girl_', 'boy_', 'room', 'ground', 'backdrop', 'bl_', 'ceil'),
    transparent_bounces=2,
)
if os.environ.get('TK_TB'):
    BLENDER['transparent_bounces'] = int(os.environ['TK_TB'])
if os.environ.get('TK_NOBEVEL') == '1':
    BLENDER.pop('geo_bevel', None)


# ------------------------------------------------------------------------------------------- timeline
I4 = np.eye(4)

# beat sheet (seconds)
TR_ROLLIN = (6.05, 6.95)                          # the trundle rolls away under the platform
BL_T = (7.95, 8.20, 8.75, 8.90, 9.15)             # headrail in, lowering starts, bottom rail lands, tilt starts, tilt ends
D2_T = (10.35, 13.40)                             # deep drawer open / close (re-opens with the others: D2_T2)
D2_T2 = (16.00, 17.10)
D1A_T = (13.80, 16.70)
D1B_T = (14.75, 16.90)
S3_ARR, S2_ARR, S1_ARR = 17.95, 18.40, 18.70
S3_OPEN = (19.00, 20.30)
S2_FILL0 = 20.85
S2_OPEN = (22.05, 24.05)
S1_OPEN = (23.00, 25.55)
S1_DR = (24.35, 25.20)
TR_OUT = (26.35, 27.55)                           # WOW: the trundle rolls out
HOP_T = (28.15, 28.80)                            # the boy jumps onto it
HOP_OFF = (33.00, 33.40)
TR_BACK = (32.35, 33.25)
DESK_T = 32.05
KIDS_T = 35.75
LAMP_T = 36.50
DDR_T = (37.10, 38.30)


def tr_off(t):
    """Trundle y offset: 0 = rolled out (built pose), TR_IN = parked inside the platform."""
    def roll(t0, t1, a, b):
        u = c01((t - t0) / (t1 - t0))
        e = u * u * (3 - 2 * u)
        return a + (b - a) * e
    if t < TR_ROLLIN[0]:
        return 0.0
    if t < TR_ROLLIN[1]:
        return roll(*TR_ROLLIN, 0.0, TR_IN)
    if t < TR_OUT[0]:
        return TR_IN
    if t < TR_OUT[1]:
        return roll(*TR_OUT, TR_IN, 0.0)
    tau = t - TR_OUT[1]
    return -0.012 * math.exp(-tau / 0.10) * math.sin(2 * math.pi * tau / 0.22)


def blind_state(i, t):
    """Slat i: (z offset from its deployed height, tilt in radians)."""
    zf = SL_TOP - i * SL_P
    if REST:
        return 0.0, math.radians(26)
    h0, l0, l1, k0, k1 = BL_T
    stack = WZ1 - 0.065 - i * 0.0042
    zbf = SL_BOT
    zb0 = WZ1 - 0.065 - NSL * 0.0042 - 0.02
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
        tilt = math.radians(78)
        if t >= k0:
            v = smooth(c01((t - k0) / (k1 - k0)))
            tilt = math.radians(78 + (26 - 78) * v)
    if t >= l1 and t < l1 + 0.3:
        tau = t - l1
        z += 0.004 * math.exp(-tau / 0.06) * math.sin(2 * math.pi * tau / 0.12)
    return z - zf, tilt


def timeline():
    tl = Timeline(rk, FPS)
    tl.custom('_t', lambda t: (T(t, 0, 0), False))
    cen, ev = tl.cen, tl.ev
    drop, fly, slide, from_camera = tl.drop, tl.fly, tl.slide, tl.from_camera
    yb = D + 0.045

    def bl_fn(i):
        zf = SL_TOP - i * SL_P

        def f(t):
            dz, a = blind_state(i, t)
            vis = REST or t >= BL_T[0]
            return T(0, 0, dz) @ about((0, yb, zf), R('x', a)), vis
        return f
    for i in range(NSL):
        tl.custom(f'bl_s{i}', bl_fn(i))
    if REST:
        for i in range(NSL):
            tl.custom(f'bl_s{i}', bl_fn(i))
        tl.custom('girl_pelvis', lambda t: (I4, True))
        GIRL.animate(tl, visible=False)
        BOY.animate(tl, visible=False)
        for nm in ('dlamp0_on', 'dlamp1_on'):
            tl.custom(nm, lambda t: (I4, True))
        for nm in ('tr_frame', 'tr_mat', 'tr_duv', 'tr_pil', 'tr_bear'):
            tl.custom(nm, lambda t: (T(0, TR_IN if os.environ.get('ROOM_TRIN') else 0, 0), True))
        return tl

    def appear(name, t_on, t_off=None):
        tl.custom(name, lambda t: (I4, t >= t_on and (t_off is None or t < t_off)))

    def ride(name, base, rider):
        tl.custom(name, lambda t: (rider(t) @ base(t)[0], base(t)[1]))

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

    def door_fn(hinge_y, sign, t_open, t_close, base=None, ang=math.radians(100)):
        hp = np.array([2.608, hinge_y, 0.0])

        def f(t):
            M0, v = base(t) if base else (I4, True)
            a = 0.0
            if t >= t_open:
                a = ang * eob(c01((t - t_open) / 0.30), 1.0)
            if t >= t_close:
                u = c01((t - t_close) / 0.22)
                a = ang * (1 - u * u)
                if u >= 1:
                    tau = t - t_close - 0.22
                    a = -ang * 0.02 * math.exp(-tau / 0.05) * abs(math.sin(math.pi * tau / 0.09))
            return M0 @ about(hp, R('z', sign * a)), v
        return f

    cam_pos = lambda t: np.array(camera(t)['pos'])

    # ================= S1 (0-3.7): the platform slams down under the window and makes itself
    tp = 0.06
    drop('plat', tp, 0.30, 1.05, 0.025, 1.0, 'deep')
    for nm in ('d1a', 'd1b', 'd2'):
        pass
    for kk in range(6):                                               # floor strips slap down, far to near
        t1 = 0.42 + 0.10 * kk
        drop(f'fl{5 - kk}', t1 - 0.14, t1, 0.30, 0.03, 0.40, 'clack' if kk % 2 == 0 else 'tick')
    # fronts: the drawers land on the platform face (they then ride their drawer functions)
    fr_t = {'d1b': 0.98, 'd1a': 1.08, 'd2': 1.18}
    base_fr = {nm: from_camera(nm, t1 - 0.20, t1, cam_pos(t1), 0.30, 0.55, 'clack') for nm, t1 in fr_t.items()}
    for kk in range(3):
        slide(f'back{kk}', 1.20 + 0.10 * kk, 1.36 + 0.10 * kk, (0, -0.45, 0.0), 0.9, 0.45, ('boing', 'tick', 'pip')[kk])
    drop('g_mat', 1.42, 1.62, 0.75, 0.06, 0.85, 'thud')
    drop('g_duv', 1.74, 1.92, 0.40, 0.05, 0.45, 'swish', tilt=0.2)
    slide('niche', 2.15, 2.35, (0.0, -0.45, 0.0), 0.9, 0.55, 'clack')
    drop('g_pil1', 2.50, 2.66, 0.45, 0.10, 0.40, 'tick')
    drop('g_pil2', 2.70, 2.86, 0.45, 0.10, 0.40, 'boing')
    drop('g_bunny', 3.10, 3.26, 0.40, 0.12, 0.35, 'pip')
    drop('niche_bk', 3.36, 3.50, 0.25, 0.04, 0.3, 'riffle')
    drop('niche_lamp', 3.46, 3.60, 0.30, 0.05, 0.3, 'tink')
    drop('n_plant', 3.54, 3.68, 0.30, 0.05, 0.3, 'pip')

    # ================= S2 (3.95-7.6): the trundle builds in the aisle, then rolls away under the platform
    t2 = 4.05
    fr = drop('tr_frame', t2, t2 + 0.22, 0.85, 0.04, 0.85, 'thud')
    fm = drop('tr_mat', t2 + 0.55, t2 + 0.75, 0.70, 0.06, 0.75, 'thud')
    fd = drop('tr_duv', t2 + 1.00, t2 + 1.20, 0.40, 0.05, 0.45, 'swish', tilt=0.25)
    fp = drop('tr_pil', t2 + 1.35, t2 + 1.52, 0.40, 0.12, 0.40, 'boing')
    fb = drop('tr_bear', t2 + 1.62, t2 + 1.78, 0.35, 0.14, 0.35, 'pip')
    TRM = lambda t: T(0, tr_off(t), 0)
    for nm, base in (('tr_frame', fr), ('tr_mat', fm), ('tr_duv', fd), ('tr_pil', fp), ('tr_bear', fb)):
        ride(nm, base, TRM)
    ev(TR_ROLLIN[0] + 0.25, 'tr_rollin', 0.55, 'rumble'); tl.events[-1]['len'] = 0.6
    ev(TR_ROLLIN[1], 'tr_parked', 0.85, 'clunk')
    ev(TR_ROLLIN[1] + 0.20, 'tr_wink', 0.4, 'bip')

    # ================= S3 (7.85-10.45): the blinds drop and tilt open: slatted sun across the bed
    h0, l0, l1, k0, k1 = BL_T
    from_camera('bl_head', h0 - 0.18, h0, cam_pos(h0), 0.25, 0.55, 'clunk')
    bb = drop('bl_bot', l0 - 0.01, l0, 0.0, 0.0, 0.0, 'none')

    def bot(t):
        if t < l0:
            return T(0, 0, (WZ1 - 0.065 - NSL * 0.0042 - 0.02) - SL_BOT), t >= h0
        u = c01((t - l0) / (l1 - l0))
        zb0 = WZ1 - 0.065 - NSL * 0.0042 - 0.02
        z = zb0 + (SL_BOT - zb0) * (u ** 1.15)
        tau = t - l1
        if tau > 0:
            z = SL_BOT + 0.006 * math.exp(-tau / 0.06) * abs(math.sin(math.pi * tau / 0.10))
        return T(0, 0, z - SL_BOT), True
    tl.custom('bl_bot', bot)
    ev(l0 + 0.02, 'bl_ratchet', 0.55, 'ratchet')
    ev(l0 + 0.10, 'bl_run', 0.45, 'creak'); tl.events[-1]['dur'] = l1 - l0 - 0.1
    ev(l1, 'bl_land', 0.6, 'click')
    ev(k0 + 0.05, 'bl_tilt', 0.45, 'tick')
    ev(k1, 'bl_sun', 0.5, 'chime')

    # ================= S4 (10.7-17.55): the deep drawers slide out one by one, packed
    o2, c2 = D2_T
    d2a = drawer_fn(o2, c2, (0, -0.62, 0), out=0.34)
    d2b = drawer_fn(D2_T2[0], D2_T2[1], (0, -0.62, 0), out=0.30)
    d2 = lambda t: d2b(t) if t >= D2_T2[0] else d2a(t)
    ride('d2', base_fr['d2'], lambda t: d2(t))
    ev(o2 + 0.12, 'd2_open', 0.65, 'swish')
    ev(c2 + 0.22, 'd2_shut', 0.9, 'thud')
    ev(D2_T2[0] + 0.10, 'd2_open2', 0.5, 'swish')
    ev(D2_T2[1] + 0.22, 'd2_shut2', 0.9, 'thud')
    ts = o2 + 0.42
    for kk, nm in enumerate(SNACKS):
        t1 = ts + 0.105 * kk
        f_ = drop(nm, t1 - 0.16, t1, 0.42, 0.10, 0.40, ('tick', 'pip', 'tick')[kk % 3])
        ride(nm, f_, d2)
    ev(ts + 0.105 * len(SNACKS) + 0.10, 'snack_pop', 0.45, 'boing')
    o1a, c1a = D1A_T
    d1a = drawer_fn(o1a, c1a, (0, -0.40, 0), out=0.30)
    ride('d1a', base_fr['d1a'], lambda t: d1a(t))
    ev(o1a + 0.10, 'd1a_open', 0.55, 'swish')
    ev(c1a + 0.22, 'd1a_shut', 0.8, 'thud')
    for kk, (nm, kind) in enumerate((('d1a_blk', 'clack'), ('d1a_car', 'tick'), ('d1a_box', 'tick'), ('d1a_ball', 'boing'), ('d1a_duck', 'pip'))):
        t1 = o1a + 0.42 + 0.17 * kk
        f_ = drop(nm, t1 - 0.17, t1, 0.40, 0.16 if kind == 'boing' else 0.06, 0.40, kind)
        ride(nm, f_, d1a)
    o1b, c1b = D1B_T
    d1b = drawer_fn(o1b, c1b, (0, -0.64, 0), out=0.32)
    ride('d1b', base_fr['d1b'], lambda t: d1b(t))
    ev(o1b + 0.10, 'd1b_open', 0.55, 'swish')
    ev(c1b + 0.22, 'd1b_shut', 0.8, 'thud')
    for kk in range(4):
        t1 = o1b + 0.40 + 0.13 * kk
        f_ = drop(f'd1b_f{kk}', t1 - 0.15, t1, 0.35, 0.04, 0.35, 'tick')
        ride(f'd1b_f{kk}', f_, d1b)
    SPANS['dr'] = (o2, D2_T2[1] + 0.25)

    # ================= S5 (17.8-25.85): the storage wall arrives and fills
    slide('s3', S3_ARR - 0.36, S3_ARR, (0, -1.25, 0), 0.7, 1.0, 'deep')
    s2b = slide('s2', S2_ARR - 0.30, S2_ARR, (-0.95, 0, 0), 0.8, 0.85, 'thud')
    s1b = slide('s1', S1_ARR - 0.30, S1_ARR, (-0.95, 0, 0), 0.8, 0.85, 'thud')
    s3b = tl.anims['s3']
    so, sc_ = S3_OPEN
    def flap(t, kk, base=s3b):
        M0, v = base(t)
        o_, c_ = so + 0.05 * kk, sc_ + 0.06 * kk
        ang = 0.0
        if t >= o_:
            ang = math.radians(82) * eob(c01((t - o_) / 0.34), 1.0)
        if t >= c_:
            u = c01((t - c_) / 0.24)
            ang = math.radians(82) * (1 - u * u)
        return M0 @ about((2.608, 0.0, H - 0.02), R('y', ang)), v
    for kk in range(2):
        tl.custom(f's3d{kk}', lambda t, kk=kk: flap(t, kk))
    ev(so + 0.10, 's3_open', 0.55, 'swish')
    ev(sc_ + 0.26, 's3_shut', 0.85, 'thud')
    SPANS['s3'] = (so, sc_ + 0.3)
    for kk, (nm, kind) in enumerate((('s3_up0', 'clack'), ('s3_up1', 'clack'), ('s3_bk', 'riffle'), ('s3_box', 'thud'), ('s3_bask', 'tick'),
                                     ('s3_toy', 'boing'), ('s3_plant', 'pip'))):
        t1 = so + 0.38 + 0.13 * kk
        from_camera(nm, t1 - 0.18, t1, cam_pos(t1), 0.30, 0.45, kind)
    # S2 cubbies: pink packaged goods cascade in, cell by cell on a rising pluck
    order = [2, 3, 4, 5, 0, 1]
    for kk, ci in enumerate(order):
        nm = S2_CELLS[ci][0]
        t1 = S2_FILL0 + 0.19 * kk
        f_ = fly(nm, t1 - 0.20, t1, (-0.55, 0, 0.05), 0.04, 0.0, 'none')
        ride(nm, f_, lambda t: s2b(t)[0])
        ev(t1, f'{nm}_note', 0.5, 'pluck_step'); tl.events[-1]['note'] = kk
    ev(S2_FILL0 + 0.19 * 6 + 0.05, 's2_done', 0.45, 'chime2')
    o, c = S2_OPEN
    for kk, (a, b) in enumerate(S2_DOORS):
        hy, sg = (a, 1) if kk == 0 else (b, -1)
        tl.custom(f's2d{kk}', door_fn(hy, sg, o + 0.04 * kk, c + 0.06 * kk, base=s2b))
    ev(o + 0.10, 's2_open', 0.55, 'swish')
    ev(c + 0.26, 's2_shut', 0.8, 'thud')
    SPANS['s2'] = (o, c + 0.3)
    for kk in range(3):
        t1 = o + 0.22 + 0.10 * kk
        from_camera(f's2_up{kk}', t1 - 0.18, t1, cam_pos(t1), 0.30, 0.4, ('clink', 'tick', 'tick')[kk])
    o, c = S1_OPEN
    for kk, (a, b) in enumerate(S1_DOORS):
        hy, sg = (a, 1) if kk == 0 else (b, -1)
        tl.custom(f's1d{kk}', door_fn(hy, sg, o + 0.05 * kk, c + 0.07 * kk, base=s1b))
    ev(o + 0.10, 's1_open', 0.55, 'swish')
    ev(c + 0.26, 's1_shut', 0.9, 'thud'); ev(c + 0.33, 's1_shut2', 0.6, 'thud')
    SPANS['s1'] = (o, c + 0.35)
    slide('s1_hang', o + 0.22, o + 0.55, (0, 0.0, 0.0) + np.array([0, -0.9, 0.0]), 1.0, 0.5, 'zip')
    from_camera('s1_fold', o + 0.80, o + 0.98, cam_pos(o + 0.9), 0.3, 0.4, 'tick')
    drop('s1_shoes', o + 0.95, o + 1.10, 0.30, 0.06, 0.35, 'tick')
    drop('s1_bask', o + 1.05, o + 1.20, 0.30, 0.06, 0.3, 'pip')
    od, cd = S1_DR
    dd = drawer_fn(od, cd, (-0.40, 0, 0), out=0.28)
    for kk in range(2):
        nm = f's1_dr{kk}'
        f0 = (lambda t, kk=kk: dd(t)) if kk == 0 else (lambda t: I4)
        tl.custom(nm, lambda t, f0=f0: (s1b(t)[0] @ f0(t), s1b(t)[1]))
    fdc = drop('s1_drc0', od + 0.30, od + 0.46, 0.30, 0.05, 0.35, 'tick')
    ride('s1_drc0', fdc, lambda t: dd(t))
    ev(od + 0.08, 's1dr_open', 0.5, 'swish'); ev(cd + 0.22, 's1dr_shut', 0.7, 'thud')

    # ================= S6 (26.1-33.8): WOW: the boy's bed rolls out from under the girl's platform
    ev(TR_OUT[0] + 0.05, 'wow_click', 0.6, 'click')
    ev(TR_OUT[1], 'wow_rumble', 0.75, 'rumble'); tl.events[-1]['len'] = TR_OUT[1] - TR_OUT[0] - 0.1
    ev(TR_OUT[1] + 0.02, 'wow_clunk', 0.9, 'clunk')
    SPANS['tr'] = (TR_OUT[0] + 0.3, 1e9)

    # ================= S7 (34.05-41.8): desks build, the kids sit at them
    td = DESK_T
    drop('rug', 0.50, 0.66, 0.40, 0.02, 0.55, 'swish', tilt=0.3)
    for kk in range(2):
        t1 = td + 0.30 + 0.28 * kk
        sl = slide(f'desk{kk}', t1 - 0.26, t1, (0.85, 0, 0), 0.8, 0.85, 'thud')
        dr = drawer_fn(DDR_T[0] + 0.12 * kk, DDR_T[1] - 0.10 * kk, (0.30, 0, 0), out=0.28) if kk == 1 else (lambda t: I4)
        tl.custom(f'ddr{kk}', lambda t, sl=sl, dr=dr: (sl(t)[0] @ dr(t), sl(t)[1]))
        tl.custom(f'ddr{kk}_c', lambda t, sl=sl, dr=dr: (sl(t)[0] @ dr(t), sl(t)[1]))
        for j in range(2):
            t2_ = td + 0.95 + 0.12 * (2 * kk + j)
            slide(f'wsh{kk}{j}', t2_ - 0.16, t2_, (0.45, 0, 0), 1.0, 0.4, 'clack')
            from_camera(f'wbk{kk}{j}', t2_ + 0.30, t2_ + 0.48, cam_pos(t2_ + 0.4), 0.3, 0.35, ('riffle', 'tick')[j])
        drop(f'dlamp{kk}', td + 1.95 + 0.15 * kk, td + 2.10 + 0.15 * kk, 0.30, 0.05, 0.4, 'tink')
        drop(f'dcup{kk}', td + 2.20 + 0.12 * kk, td + 2.32 + 0.12 * kk, 0.25, 0.08, 0.3, 'clink')
        drop(f'dnote{kk}', td + 2.40 + 0.10 * kk, td + 2.52 + 0.10 * kk, 0.20, 0.04, 0.3, 'tick')
    drop('apple0', td + 2.62, td + 2.76, 0.25, 0.14, 0.3, 'boing')
    from_camera('art', td + 2.80, td + 3.00, cam_pos(td + 2.9), 0.3, 0.4, 'tick')
    for kk in range(2):
        ch_c = cen[f'chair{kk}']
        t0, t1 = td + 2.55 + 0.30 * kk, td + 2.95 + 0.30 * kk

        def chair(t, t0=t0, t1=t1, ch_c=ch_c, kk=kk):
            if t < t0:
                return I4, False
            u = (t - t0) / (t1 - t0)
            if u < 1:
                off = (1 - eoc(u)) * np.array([1.0, -0.35 if kk == 0 else 0.35, 0.0])
                ang = math.radians(100 if kk == 0 else -100) * (1 - eob(u, 1.2))
            else:
                off = np.zeros(3)
                ang = math.radians(4) * math.exp(-(t - t1) / 0.12) * math.sin(2 * math.pi * (t - t1) / 0.3)
            return T(*off) @ about(ch_c, R('z', ang)), True
        tl.custom(f'chair{kk}', chair)
        ev(t1, f'chair{kk}', 0.6, 'roll')
    SPANS['lamp'] = LAMP_T
    appear('dlamp0_on', LAMP_T)
    appear('dlamp1_on', LAMP_T + 0.15)
    ev(LAMP_T, 'lamp_on', 0.5, 'chime')
    ev(DDR_T[0] + 0.10, 'ddr_open', 0.5, 'swish'); ev(DDR_T[1] - 0.10 + 0.22, 'ddr_shut', 0.7, 'thud')
    drop('ball_rug', 40.05, 40.30, 0.60, 0.30, 0.5, 'boing')
    ev(40.30 + 0.20, 'ball_b2', 0.35, 'boing')

    # ================= the kids
    people(tl)

    # ================= S8 (42.05-45): drifting wide
    ev(41.10, 'final', 0.5, 'chime2')
    return tl


def lie_M():
    """The boy lying on his back on the rolled-out trundle, head to the north (on the pillow)."""
    return T((TRX0 + TRX1) / 2 - 0.02, 1.33, 0.36) @ R('z', math.pi) @ R('x', math.pi / 2)


LIE_POSE = dict(fg.POSES['stand'], sh_l=165, sh_r=165, sh_l_out=50, sh_r_out=50, elbow_l=140, elbow_r=140, knee_l=60, hip_l=40, knee_r=8, hip_r=4, neck=-18)
JUMP_POSE = dict(fg.POSES['stand'], sh_l=165, sh_r=165, sh_l_out=25, sh_r_out=25, elbow_l=20, elbow_r=20, hip_l=70, hip_r=50, knee_l=95, knee_r=80, spine=-10, neck=-20)
BOY_STAND = (1.44, 2.08, 110.0)


WALK_T = (27.60, 28.35)                           # he walks in from the south along the trundle
SIT_T = (28.35, 28.80)                            # turns and sits on its edge
LIEB_T = (28.85, 29.70)                           # swings his legs up and lies back, hands behind his head
SIT_AT = (1.74, 0.98, -90.0)
WALK_KEYS = [(WALK_T[0], (1.45, 0.22, 0.0)), (WALK_T[1], (1.45, 0.98, 0.0))]
_WALK = None


def _walk():
    global _WALK
    if _WALK is None:
        _WALK = fg.walk(WALK_KEYS, BOY)
    return _WALK


def boy_sit_pose():
    return dict(BOY.sit_pose(0.37), sh_l=20, sh_r=20, elbow_l=30, elbow_r=30)


def boy_M(t):
    """Walks in, sits on the trundle's edge, lies back (head on the pillow, to the north)."""
    pose_fn, at_fn = _walk()
    if t < SIT_T[0]:
        return BOY.root(pose_fn(t), at_fn(t))
    Ms = BOY.root(fg.POSES['stand'], WALK_KEYS[-1][1])
    Mt = BOY.root(boy_sit_pose(), SIT_AT, seat=0.37)
    Ml = lie_M()
    if t < SIT_T[1]:
        e = smooth((t - SIT_T[0]) / (SIT_T[1] - SIT_T[0]))
        p = Ms[:3, 3] + (Mt[:3, 3] - Ms[:3, 3]) * e
        return T(*p) @ R('z', math.radians(90) * e)
    if t < LIEB_T[0]:
        return Mt
    e = smooth(c01((t - LIEB_T[0]) / (LIEB_T[1] - LIEB_T[0])))
    p = Mt[:3, 3] + (Ml[:3, 3] - Mt[:3, 3]) * e
    return T(*p) @ R('z', math.pi / 2 + math.pi / 2 * e) @ R('x', math.pi / 2 * e)


def boy_pose(t):
    pose_fn, _ = _walk()
    if t < SIT_T[0]:
        return pose_fn(t)
    if t < SIT_T[1]:
        return fg.lerp_pose(fg.POSES['stand'], boy_sit_pose(), smooth((t - SIT_T[0]) / (SIT_T[1] - SIT_T[0])))
    if t < LIEB_T[0]:
        return boy_sit_pose()
    q = fg.lerp_pose(boy_sit_pose(), LIE_POSE, smooth(c01((t - LIEB_T[0]) / (LIEB_T[1] - LIEB_T[0]))))
    if t > LIEB_T[1] + 0.6:                       # a lazy foot tap
        q['ankle_r'] = 12 * math.sin(2 * math.pi * 1.2 * (t - LIEB_T[1]))
    return q


GIRL_SIT = dict(fg.POSES['sit_knees'], sh_l=70, sh_r=70, elbow_l=40, elbow_r=40)
GIRL_AT = (1.95, 2.34, 200.0)


def girl_pose(t):
    """Hugging her knees on the platform's edge, right above the trundle bay; she waves down at the boy."""
    q = dict(GIRL_SIT)
    w = smooth(c01((t - 28.95) / 0.25)) * (1 - smooth(c01((t - 30.40) / 0.25)))
    if w > 0:
        q = fg.lerp_pose(q, dict(q, sh_r=20, sh_r_out=78, sh_r_rot=85, elbow_r=105 + 20 * math.sin(2 * math.pi * 3 * t), neck=24,
                                 neck_turn=-25), w)
    q['neck'] = q.get('neck', 6) + 6 * math.sin(2 * math.pi * 0.7 * t)
    return q


def desk_pose(t, ph_=0.0, wave_t=None):
    q = dict(fg.POSES['sit_desk'])
    w_ = 0.0
    if wave_t is not None:
        w_ = smooth(c01((t - wave_t) / 0.25)) * (1 - smooth(c01((t - wave_t - 1.0) / 0.25)))
    if w_ > 0:
        q = fg.lerp_pose(q, dict(q, sh_l=20, sh_l_out=70, sh_l_rot=85, elbow_l=105, neck_turn=35, spine_twist=15), w_)
        q['neck'] = 10
        return q
    w = math.sin(2 * math.pi * (t * 2.6 + ph_))
    q['elbow_r'] = 64 + 7 * w
    q['neck'] = 18 + 3 * math.sin(2 * math.pi * (t * 0.5 + ph_))
    return q


def people(tl):
    # the girl on the platform edge (26.3-33.9), then at desk B (37.95-)
    gsit = GIRL_AT
    seat_b = 0.41
    t_in = 26.15
    t_desk = KIDS_T + 0.25

    def g_vis(t):
        return (t_in <= t < 31.95) or t >= t_desk

    def g_pose(t):
        return girl_pose(t) if t < 32 else desk_pose(t, 0.3)

    def g_M(t):
        if t < 32:
            return GIRL.root(girl_pose(t), gsit, seat=PZ)
        q = desk_pose(t, 0.3)
        return GIRL.root(q, (CHAIRS[1][0] - 0.02, CHAIRS[1][1], -90.0), seat=seat_b)
    GIRL.animate(tl, pose=g_pose, M=g_M, visible=g_vis)
    tl.ev(t_in + 0.2, 'girl_in', 0.4, 'tick'); tl.ev(t_desk + 0.2, 'girl_desk', 0.4, 'tick')
    tl.ev(29.10, 'girl_wave', 0.45, 'bip')
    # the boy: beside the trundle (26.5), jumps on (28.45), hops off (31.75), at desk A (37.7-)
    b_in = WALK_T[0]
    b_desk = KIDS_T

    def b_vis(t):
        return (b_in <= t < 31.95) or t >= b_desk

    def b_pose(t):
        return boy_pose(t) if t < 32 else desk_pose(t, 0.0, wave_t=39.20)

    def b_M(t):
        if t < 32:
            return boy_M(t)
        return BOY.root(b_pose(t), (CHAIRS[0][0] - 0.02, CHAIRS[0][1], -90.0), seat=seat_b)
    BOY.animate(tl, pose=b_pose, M=b_M, visible=b_vis)
    tl.ev(b_in + 0.2, 'boy_in', 0.4, 'tick'); tl.ev(b_desk + 0.2, 'boy_desk', 0.4, 'tick')
    for kk in range(4):
        tl.ev(WALK_T[0] + 0.1 + 0.19 * kk, f'boy_step{kk}', 0.22, 'pip')
    tl.ev(SIT_T[1], 'boy_sit', 0.45, 'tick')
    tl.ev(LIEB_T[1] - 0.1, 'boy_lie', 0.5, 'swish')
    tl.ev(LIEB_T[1] + 0.05, 'boy_comfy', 0.45, 'boing')
    tl.ev(39.30, 'boy_wave', 0.4, 'bip')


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
