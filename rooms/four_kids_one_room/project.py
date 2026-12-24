"""Four Kids, One Bedroom (N1): four kids stand in one bare bedroom; two L-shaped high-low bed pairs with storage
stairs, a desk for four and four colour-coded lockers build around them, and each kid claims their own spot.
White shell, light oak, four soft kid colours (sky blue, sage, butter, blush). 40 s, no on-screen text.

    ROOM_REST=1 python3 ../../pipeline/run.py project.py <workdir> probe 0.5,1.5,...   # finished room, station start poses
    ROOM_REST=1 ROOM_END=1 ...                                                         # station end poses
    python3 ../../pipeline/run.py project.py <workdir> preview                         # code-renderer preview with music
    /root/bpyenv/bin/python ../../pipeline/blender_render.py project.py <outdir> --size 720x1280 ...

Units: metres. x = east, y = north, z = up. Room x 0..W, y 0..D (see PLAN.md, "As built").
West wall, south to north: lockers (y 0..1.90), the blue storage stair (y 1.94..2.90), the blue high bed (deck x 0..0.95,
y 2.90..4.60, top 1.30) with the sage low bed under its north end (x 0..1.75, y 3.70..4.60). East wall, mirrored: the
desk run (y 0..1.90), the butter stair and high bed, the blush low bed (x 2.25..4.0). Window on the north wall.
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
try:
    import textures as tx
except Exception:
    tx = None

REST = os.environ.get('ROOM_REST') == '1'
REST_END = os.environ.get('ROOM_END') == '1'
REST_CAM = os.environ.get('ROOM_CAM')
REST_KIDS = os.environ.get('ROOM_KIDS') == '1'
KIT = os.environ.get('NOKIT') != '1'

W, D, H = 4.0, 4.6, 2.8
FPS = 25
DUR = 24.0 if REST else 40.0
BPM = 120.0
CAPTIONS = []                                    # no on-screen text

JD = 0.55                                        # side-wall joinery depth (lockers, desk)
SD = 0.95                                        # storage stair depth (flush with the high bed's aisle beam)
LOCK = [(0.02 + 0.47 * k, 0.02 + 0.47 * (k + 1)) for k in range(4)]   # locker y ranges (south to north), y 0.02..1.90
ST_Y0, ST_TD = 1.94, 0.24                        # storage stair: first riser y, tread depth (4 treads -> y 2.90)
ST_Z = (0.26, 0.52, 0.78, 1.04)                  # tread heights
HB_Y0, DECK_Z, DECK_X = 2.90, 1.30, 0.95         # high bed deck: y HB_Y0..D, top DECK_Z, x 0..DECK_X (west)
LB_Y0, LB_X1, LB_Z = 3.70, 1.75, 0.28            # low bed: y LB_Y0..D, x 0..LB_X1 (west), base top LB_Z
MAT_HB, MAT_LB = DECK_Z + 0.16, LB_Z + 0.16      # mattress tops
WX0, WX1, WZ0, WZ1 = 1.45, 2.55, 0.95, 2.45      # north window opening
DESK_X, DESK_Z = W - JD, 0.62
SEATS = [0.02 + 0.47 * (k + 0.5) for k in range(4)]   # desk seat centres (y)
CHAIR_X = 3.13
SUN_DIR = np.array([0.18, -0.72, -0.67]) / np.linalg.norm([0.18, -0.72, -0.67])
NSL = 40
SL_TOP, SL_BOT = 2.37, 1.07
SL_P = (SL_TOP - SL_BOT) / (NSL - 1)

KC = dict(blue=(150, 190, 228), sage=(160, 194, 156), butter=(246, 220, 140), blush=(238, 180, 188))       # fabrics
KP = dict(blue=(166, 198, 228), sage=(176, 204, 170), butter=(244, 226, 158), blush=(238, 190, 196))       # painted fronts
KD = dict(blue=(96, 150, 206), sage=(118, 160, 112), butter=(232, 186, 70), blush=(222, 132, 150))         # deeper shades (clothes, toys)
SIDE = dict(w=dict(hi='blue', lo='sage'), e=dict(hi='butter', lo='blush'))


def mx(x, side):
    return x if side == 'w' else W - x


# ------------------------------------------------------------------------------------------- materials
def materials():
    mat('subfloor', tex=3, col=srgb(150, 148, 146), p=(0.06,))
    mat('floor', tex=1, col=srgb(224, 202, 170), col2=srgb(206, 182, 148), rough=0.4, f0=0.04, glossy=True, p=(0.19, 1.5))
    mat('wall', tex=3, col=srgb(245, 245, 244), p=(0.012,))
    mat('ceiling', col=srgb(250, 250, 249))
    mat('ground', col=srgb(236, 236, 234), emis=(0.80, 0.80, 0.80))
    mat('studio', col=srgb(240, 240, 238), emis=(0.55, 0.55, 0.55))
    mat('white_cab', col=srgb(245, 245, 243), rough=0.42)
    mat('white_in', col=srgb(238, 238, 236))
    mat('plinth', col=srgb(224, 224, 222))
    wood_mats('oak', srgb(218, 190, 154), seed=3.0)
    mat('marble', tex=11, col=srgb(242, 242, 240), col2=srgb(196, 198, 202), rough=0.25, f0=0.04, glossy=True, p=(0.5,))
    mat('slat', col=srgb(232, 234, 236), rough=0.35, f0=0.04, glossy=True)
    mat('alu', col=srgb(208, 210, 214), rough=0.3, metal=1)
    mat('mattress', tex=5, col=srgb(238, 238, 240), p=(0, 0.02))
    mat('pil_white', tex=3, col=srgb(248, 248, 247), rough=0.9, p=(0.04,))
    for k in KC:
        mat(f'fab_{k}', tex=6, col=srgb(*KC[k]))
        mat(f'paint_{k}', col=srgb(*KP[k]), rough=0.45)
        mat(f'duv_{k}', tex=7, col=srgb(247, 247, 246), col2=srgb(*KC[k]), p=(0, 0.11))
        mat(f'pil_{k}', tex=6, col=srgb(*KC[k]))
        mat(f'toy_{k}', col=srgb(*KD[k]), rough=0.35, f0=0.04, glossy=True)
        mat(f'bin_{k}', tex=5, col=srgb(*KC[k]), p=(2, 0.012))
    mat('plush', tex=6, col=srgb(236, 214, 190))
    mat('plush2', tex=6, col=srgb(246, 240, 234))
    mat('plush3', tex=6, col=srgb(200, 206, 214))
    mat('rug', tex=7, col=srgb(242, 240, 234), col2=srgb(184, 206, 226), p=(1, 0.16))
    mat('backdrop', tex=9, emis=(1.35, 1.35, 1.35), p=(0.0, 0.0))
    mat('bulb', col=(0, 0, 0), emis=(9.0, 8.2, 6.6))
    mat('shade', col=srgb(246, 244, 240), rough=0.8)
    mat('ceramic', col=srgb(245, 244, 241), rough=0.22, f0=0.04, glossy=True)
    mat('blackm', col=srgb(60, 60, 64), rough=0.4, f0=0.04, glossy=True)
    mat('sole', col=srgb(246, 246, 244), rough=0.6)
    mat('leaf', col=srgb(70, 118, 64)); mat('leaf2', col=srgb(100, 146, 78))
    for nm, c in (('toy_red', (226, 96, 84)), ('toy_yel', (250, 204, 70)), ('toy_grn', (110, 190, 120)), ('toy_wht', (246, 244, 240)),
                  ('toy_navy', (70, 96, 150))):
        mat(nm, col=srgb(*c), rough=0.35, f0=0.04, glossy=True)
    mat('art_a', tex=7, col=srgb(244, 240, 234), col2=srgb(238, 180, 188), p=(2, 0.2))
    mat('art_b', tex=7, col=srgb(238, 242, 246), col2=srgb(150, 190, 228), p=(2, 0.16))


def kit_looks():
    """Blender look (realism kit): Poly Haven floor, oak, plaster, marble and fabrics; printed duvets and the rug."""
    if ph is None or not KIT:
        return
    ph.texture('floor', 'laminate_floor_02', rot=90, tint=srgb(224, 202, 172), tint_amount=0.75, rough=0.9)
    oak = srgb(218, 190, 154)
    for i, ax in enumerate('xyz'):
        ph.texture(f'oak_{ax}', 'oak_veneer_01', tile=0.9, tint=oak, tint_amount=0.85, grain=i, rough=0.85, normal=0.6)
    ph.texture('wall', 'white_plaster_02', tile=1.6, tint=rk.MATS[rk.MATIDX['wall']][1:4], detail=0.18, normal=0.3)
    ph.texture('marble', 'marble_01', tile=0.8, tint=srgb(242, 242, 240), tint_amount=0.6, rough=0.6, detail=0.6)
    soft = [('mattress', 'cotton_jersey', 0.15), ('pil_white', 'rough_linen', 0.2), ('plush', 'knitted_fleece', 0.12),
            ('plush2', 'knitted_fleece', 0.12), ('plush3', 'knitted_fleece', 0.12)]
    for k in KC:
        soft += [(f'fab_{k}', 'rough_linen', 0.22), (f'pil_{k}', 'rough_linen', 0.2)]
    for m, tex, tile in soft:
        ph.texture(m, tex, tile=tile, tint=rk.MATS[rk.MATIDX[m]][1:4], detail=0.5, normal=0.8)
        ph.shade(m, sheen=0.35)
    for k in KC:
        ph.texture(f'bin_{k}', 'rough_linen', tile=0.2, tint=rk.MATS[rk.MATIDX[f'bin_{k}']][1:4], detail=0.7, normal=1.0)
    if tx is not None:
        prints = dict(blue='stripes', sage='check', butter='dots', blush='geo')
        for k, pr in prints.items():
            pal = [(248, 248, 247), KC[k], tuple(int(0.5 * a + 0.5 * b) for a, b in zip(KC[k], (248, 248, 247))), KD[k]]
            ph.image(f'duv_{k}', tx.make_print(pr, 3, pal), tile=(0.34, 0.34), rough=0.9, sheen=0.35, normal_from='rough_linen')
        ph.image('rug', tx.make_print('stripes', 7, [(244, 242, 236), KC['blue'], KC['sage'], KC['butter'], KC['blush']]),
                 tile=(0.9, 0.9), rough=0.95, sheen=0.3, normal_from='rough_linen')


# ------------------------------------------------------------------------------------------- helpers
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
        add(inst, xform(grid_tris(V), T(*c) @ R('z', yaw) @ R('x', tilt)), m)


def duvet(inst, x0, x1, y0, y1, z_top, z_hem, m, seed, skirts, r=0.045, puff=0.012):
    """A draped duvet over x0..x1, y0..y1 with skirts on the sides listed in `skirts` ('s', 'n', 'w', 'e')."""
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


def plush_bunny(inst, c, m, s=1.0, yaw=0.0, nose='toy_red'):
    """A soft toy (body, head, two ears, a little nose) with no face print."""
    x, y, z = c
    P = [ellipsoid((0, 0, 0.07 * s), (0.065 * s, 0.055 * s, 0.075 * s), 14), ellipsoid((0, 0.005, 0.17 * s), (0.055 * s, 0.05 * s, 0.05 * s), 14)]
    for sg in (-1, 1):
        cc = np.array([sg * 0.025 * s, 0.0, 0.245 * s])
        P.append(xform(ellipsoid(cc, (0.014 * s, 0.01 * s, 0.045 * s), 8), about(cc, R('y', sg * 0.25))))
        P.append(ellipsoid((sg * 0.05 * s, 0.03 * s, 0.03 * s), (0.026 * s, 0.03 * s, 0.024 * s), 8))
    for PN in P:
        add(inst, xform(PN, T(x, y, z) @ R('z', math.radians(yaw))), m)
    add(inst, xform(ellipsoid((0, 0.052 * s, 0.17 * s), (0.008 * s, 0.006 * s, 0.006 * s), 6), T(x, y, z) @ R('z', math.radians(yaw))), nose)


def plush_bear(inst, c, m, s=1.0, yaw=0.0):
    """A sitting teddy: round body, head, two round ears, stubby arms and legs, a muzzle."""
    x, y, z = c
    Mz = T(x, y, z) @ R('z', math.radians(yaw))
    parts = [ellipsoid((0, 0, 0.075 * s), (0.07 * s, 0.06 * s, 0.08 * s), 14), ellipsoid((0, 0.005, 0.19 * s), (0.058 * s, 0.054 * s, 0.054 * s), 14),
             ellipsoid((0, 0.05 * s, 0.18 * s), (0.026 * s, 0.018 * s, 0.02 * s), 8)]
    for sg in (-1, 1):
        parts += [ellipsoid((sg * 0.042 * s, 0.0, 0.24 * s), (0.02 * s, 0.012 * s, 0.02 * s), 8),
                  ellipsoid((sg * 0.07 * s, 0.025 * s, 0.10 * s), (0.022 * s, 0.03 * s, 0.04 * s), 8),
                  ellipsoid((sg * 0.04 * s, 0.06 * s, 0.025 * s), (0.026 * s, 0.045 * s, 0.024 * s), 8)]
    for PN in parts:
        add(inst, xform(PN, Mz), m)


def placed(fn, inst, M, *a, **kw):
    """Build a kitprops prop at the origin, then move its triangles into piece `inst` with the 4x4 transform M."""
    fn('_tmp', (0.0, 0.0, 0.0), *a, **kw)
    move_tmp(inst, M)


def move_tmp(inst, M):
    parts = rk.INST.pop('_tmp'); rk.ORDER.remove('_tmp')
    if inst not in rk.INST:
        rk.INST[inst] = []; rk.ORDER.append(inst)
    Rm = M[:3, :3].astype(np.float32); tv = M[:3, 3].astype(np.float32)
    for P, N, mi in parts:
        rk.INST[inst].append(((P @ Rm.T + tv).astype(np.float32), (N @ Rm.T).astype(np.float32), mi))


def ball(inst, c, r, m):
    add(inst, ellipsoid(c, (r, r, r), 16), m)


def blocks(inst, x0, y0, z0, rng, n=6, ms=('toy_red', 'toy_blue', 'toy_yel', 'toy_grn', 'toy_blush', 'toy_wht'), s=0.05):
    for k in range(n):
        cx, cy = x0 + (k % 3) * (s + 0.01) + rng.uniform(-0.004, 0.004), y0 + (k // 3) * (s + 0.01)
        add(inst, xform(rbox((0, 0, s / 2), (s, s, s), 0.006, 3), T(cx, cy, z0) @ R('z', rng.uniform(-0.2, 0.2))), ms[k % len(ms)])


def shoe(inst, x, y, z, col_m, yaw=0.0, L=0.17):
    """A kid's sneaker: a white sole and a soft coloured upper; toe toward +y before yaw."""
    Mz = T(x, y, z) @ R('z', math.radians(yaw))
    add(inst, xform(rbox((0, 0, 0.012), (0.065, L, 0.024), 0.01, 3), Mz), 'sole')
    add(inst, xform(ellipsoid((0, -0.01, 0.045), (0.032, L * 0.46, 0.035), 12), Mz), col_m)
    add(inst, xform(ellipsoid((0, -L * 0.30, 0.07), (0.03, 0.03, 0.03), 10), Mz), col_m)


def car(inst, x, y, z, body, yaw=0.0, s=1.0):
    Mz = T(x, y, z) @ R('z', math.radians(yaw))
    add(inst, xform(rbox((0, 0, 0.04 * s), (0.10 * s, 0.20 * s, 0.05 * s), 0.016 * s, 3), Mz), body)
    add(inst, xform(rbox((0, -0.01 * s, 0.08 * s), (0.085 * s, 0.10 * s, 0.04 * s), 0.016 * s, 3), Mz), 'toy_wht')
    for dx in (-0.05, 0.05):
        for dy in (-0.065, 0.065):
            add(inst, xform(tube([(-0.012 * s, 0, 0), (0.012 * s, 0, 0)], 0.022 * s, 12), Mz @ T(dx * s, dy * s, 0.022 * s)), 'blackm')


def scallops(inst, a0, a1, fixed, z0, z1, m, along='y', th=0.05, seg=0.24, face=1):
    """An upholstered scalloped bumper panel: rounded tiles with a soft arch on top. along='y': on a west/east wall
    (fixed = the wall-side x, the panel grows toward +x * face); along='x': on the north wall (fixed = wall-side y, -y)."""
    n = max(1, int(round((a1 - a0) / seg)))
    w = (a1 - a0) / n
    for i in range(n):
        ac = a0 + w * (i + 0.5)
        h = z1 - z0 - 0.06
        if along == 'y':
            xc = fixed + face * th / 2
            add(inst, rbox((xc, ac, z0 + h / 2), (th, w - 0.006, h), 0.02, 3), m)
            add(inst, ellipsoid((xc, ac, z0 + h - 0.01), (th / 2, w / 2 - 0.004, 0.07), 14), m)
        else:
            yc = fixed - th / 2
            add(inst, rbox((ac, yc, z0 + h / 2), (w - 0.006, th, h), 0.02, 3), m)
            add(inst, ellipsoid((ac, yc, z0 + h - 0.01), (w / 2 - 0.004, th / 2, 0.07), 14), m)


def mirror_pieces(names):
    """Mirror pieces x -> W - x in place (re-wound, normals flipped), for the east corner built from west code."""
    for nm in names:
        out = []
        for P, N, mi in rk.INST[nm]:
            P2 = P.copy(); N2 = N.copy()
            P2[..., 0] = W - P2[..., 0]; N2[..., 0] *= -1
            out.append((P2[:, [0, 2, 1]].astype(np.float32), N2[:, [0, 2, 1]].astype(np.float32), mi))
        rk.INST[nm] = out


# ------------------------------------------------------------------------------------------- shell
def build_shell():
    r = 'room'
    add(r, box(-0.3, -0.3, -0.25, W + 0.3, D + 0.3, -0.012), 'subfloor')
    add('ceil', box(-0.3, -0.3, H, W + 0.3, D + 0.3, H + 0.12), 'ceiling')
    add('ground', box(-25, -25, -0.32, 25, 25, -0.27), 'ground')
    add(r, box(-0.3, -0.3, -0.25, 0, D + 0.3, H + 0.12), 'wall')                                   # west
    add(r, box(W, -0.3, -0.25, W + 0.3, D + 0.3, H + 0.12), 'wall')                                # east
    add('swall', box(0, -0.3, -0.25, W, 0, H + 0.12), 'wall')                                      # south (hidden for the final)
    add('studio', box(-3.0, -4.5, -0.27, W + 3.0, -4.45, H + 2.0), 'studio')                        # pale studio wall behind the final camera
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
        add(r, b, 'white_in')
    add('backdrop', box(-10, D + 4.0, -5, 14, D + 4.05, 9), 'backdrop')
    add(r, box(0, -0.3, -0.012, W, D, 0.0), 'floor')
    add('ceil', lathe(rprof(0.24, H - 0.04, H, 0.014, 4), 40, (W / 2, 2.3)), 'ceramic')
    add('swall', box(JD + 0.002, 0.0, 0.0, DESK_X - 0.002, 0.012, 0.07), 'white_cab')             # skirting (front wall)


# ------------------------------------------------------------------------------------------- one corner (west coords)
def build_corner(side, rng):
    """Storage stair, high bed and low bed for one side, built in west coordinates and mirrored for the east."""
    p = side
    hi, lo = SIDE[side]['hi'], SIDE[side]['lo']
    before = set(rk.ORDER)
    # --- storage stair: four stacked layers, each with one stepped drawer facing the aisle (+x)
    for j in range(4):
        nm = f'{p}st{j}'
        y0 = ST_Y0 + ST_TD * j
        z0, z1 = ST_Z[j] - 0.26, ST_Z[j]
        zb = z0 + (0.02 if j == 0 else 0.002)
        if j == 0:
            add(nm, box(0.0, y0, 0.0, SD, HB_Y0, 0.02), 'plinth')
        add(nm, box(0.0, y0, zb, SD, y0 + 0.02, z1 - 0.025), 'white_cab')                     # riser / south end
        add(nm, box(0.0, HB_Y0 - 0.02, zb, SD, HB_Y0, z1 - 0.025), 'white_cab')               # north end
        add(nm, box(0.0, y0 + 0.02, zb, 0.02, HB_Y0 - 0.02, z1 - 0.025), 'white_in')          # back (wall side)
        wood(nm, 0.0, y0, z1 - 0.025, SD + 0.015, HB_Y0, z1, 'oak')                            # tread
        dn = f'{p}sd{j}'                                                                        # drawer
        ya, yb = y0 + 0.024, HB_Y0 - 0.024
        za, zbb = zb + 0.006, z1 - 0.031
        add(dn, box(SD + 0.002, ya, za, SD + 0.022, yb, zbb), f'paint_{hi}')
        add(dn, box(SD + 0.022, (ya + yb) / 2 - min(0.09, (yb - ya) * 0.3), zbb - 0.05, SD + 0.032,
                    (ya + yb) / 2 + min(0.09, (yb - ya) * 0.3), zbb - 0.035), 'oak_y')
        add(dn, box(0.05, ya + 0.01, za + 0.004, SD, yb - 0.01, za + 0.016), 'white_in')
        if j < 3:
            add(dn, box(0.062, ya + 0.022, za + 0.088, SD - 0.002, yb - 0.022, za + 0.096), 'white_in')
        for bb in (box(0.05, ya + 0.01, za + 0.016, SD, ya + 0.022, zbb - 0.03), box(0.05, yb - 0.022, za + 0.016, SD, yb - 0.01, zbb - 0.03),
                   box(0.05, ya + 0.022, za + 0.016, 0.062, yb - 0.022, zbb - 0.03)):
            add(dn, bb, 'white_in')
    # stair drawer contents (inner floor z, y range), packed
    def inner(j):
        y0 = ST_Y0 + ST_TD * j
        zb = ST_Z[j] - 0.26 + (0.02 if j == 0 else 0.002)
        return y0 + 0.046, HB_Y0 - 0.046, zb + 0.022 + (0.08 if j < 3 else 0.0)
    ya, yb, z = inner(0)                                                                         # D0: shoes in pairs
    k = 0
    for yy in np.arange(ya + 0.05, yb - 0.04, 0.11):
        for xx in (0.24, 0.47, 0.72):
            cm = (f'toy_{hi}', f'toy_{lo}', 'toy_wht', 'toy_navy', f'fab_{hi}')[(k + int(xx * 10)) % 5]
            shoe(f'{p}sc0', xx - 0.035, yy, z, cm, yaw=90 + rng.uniform(-6, 6))
            shoe(f'{p}sc0', xx + 0.04, yy + 0.008, z, cm, yaw=90 + rng.uniform(-6, 6))
            k += 1
    ya, yb, z = inner(1)                                                                         # D1: cars and blocks
    for i, yy in enumerate(np.arange(ya + 0.07, yb - 0.08, 0.13)):
        car(f'{p}sc1', 0.76, yy, z, (f'toy_{hi}', 'toy_red', 'toy_yel', 'toy_grn', f'toy_{lo}')[i % 5], yaw=90 + rng.uniform(-10, 10))
        car(f'{p}sc1', 0.20, yy + 0.02, z, ('toy_grn', f'toy_{lo}', 'toy_red', f'toy_{hi}', 'toy_yel')[i % 5], yaw=90 + rng.uniform(-10, 10))
    for i, yy in enumerate(np.arange(ya + 0.03, yb - 0.10, 0.19)):
        blocks(f'{p}sc1', 0.38, yy, z, rng, 6)
    ya, yb, z = inner(2)                                                                         # D2: plush toys and a ball
    plush_bear(f'{p}sc2', (0.70, ya + 0.10, z), 'plush', 1.05, yaw=90)
    plush_bunny(f'{p}sc2', (0.78, ya + 0.29, z), 'plush2', 0.95, yaw=110)
    ball(f'{p}sc2', (0.45, ya + 0.12, z + 0.06), 0.06, f'toy_{hi}')
    blocks(f'{p}sc2', 0.16, ya + 0.02, z, rng, 6)
    ball(f'{p}sc2', (0.47, ya + 0.31, z + 0.05), 0.05, 'toy_red')
    ya, yb, z = inner(3)                                                                         # D3: rolled socks
    for i in range(6):
        add(f'{p}sc3', ellipsoid((0.30 + 0.20 * (i % 3), ya + 0.04 + 0.075 * (i // 3), z + 0.028), (0.06, 0.034, 0.028), 10),
            (f'fab_{hi}', 'pil_white', f'fab_{lo}')[i % 3])
        add(f'{p}sc3', ellipsoid((0.82, ya + 0.04 + 0.075 * (i // 3) + 0.01 * i, z + 0.028), (0.05, 0.034, 0.028), 10),
            ('pil_white', f'fab_{hi}', 'toy_navy')[i % 3])
    # --- high bed: oak deck on wall ledgers, an aisle beam with a corner post, a short south guard
    hb = f'{p}hb'
    wood(hb, 0.0, HB_Y0, DECK_Z - 0.10, DECK_X - 0.03, D, DECK_Z, 'oak')                        # deck
    wood(hb, DECK_X - 0.03, HB_Y0, DECK_Z - 0.20, DECK_X + 0.02, D, DECK_Z + 0.06, 'oak')       # aisle beam
    wood(hb, DECK_X - 0.03, HB_Y0, DECK_Z + 0.34, DECK_X + 0.02, D, DECK_Z + 0.42, 'oak')       # top rail
    for yy in np.linspace(HB_Y0 + 0.01, D - 0.05, 5):
        wood(hb, DECK_X - 0.025, yy, DECK_Z + 0.06, DECK_X + 0.015, yy + 0.04, DECK_Z + 0.34, 'oak')
    wood(hb, 0.72, HB_Y0, DECK_Z, DECK_X - 0.03, HB_Y0 + 0.035, DECK_Z + 0.36, 'oak')            # short south guard
    add(f'{p}hm', rbox((0.465, (HB_Y0 + 0.06 + D - 0.04) / 2, DECK_Z + 0.08), (0.86, D - 0.04 - HB_Y0 - 0.06, 0.16), 0.05, 5), 'mattress')
    duvet(f'{p}hd', 0.03, DECK_X - 0.05, HB_Y0 + 0.07, D - 0.42, MAT_HB + 0.02, DECK_Z + 0.04, f'duv_{hi}', 4 + (side == 'e'), ('s',))
    pillow(f'{p}hp', (0.46, D - 0.22, MAT_HB + 0.12), (0.58, 0.14, 0.38), 1.20, 'pil_white')
    scallops(f'{p}hbump', HB_Y0 + 0.30, D - 0.05, 0.0, MAT_HB - 0.02, MAT_HB + 0.40, f'fab_{hi}', along='y')
    scallops(f'{p}hbump', 0.06, DECK_X - 0.04, D, MAT_HB - 0.02, MAT_HB + 0.40, f'fab_{hi}', along='x')
    # --- low bed along the north wall, head under the deck; two drawers face the aisle (south)
    lb = f'{p}lb'
    for x0, x1 in ((0.0, 0.04), (0.86, 0.90), (LB_X1 - 0.04, LB_X1)):
        add(lb, box(x0, LB_Y0, 0.0, x1, D - 0.02, LB_Z - 0.02), 'white_cab')
    add(lb, box(0.04, D - 0.04, 0.0, LB_X1 - 0.04, D - 0.02, LB_Z - 0.02), 'white_in')
    wood(lb, 0.0, LB_Y0, LB_Z - 0.02, LB_X1, D - 0.02, LB_Z, 'oak')
    add(lb, box(0.04, LB_Y0 + 0.02, 0.0, LB_X1 - 0.04, D - 0.04, 0.012), 'plinth')
    for k, (x0, x1) in enumerate(((0.042, 0.858), (0.902, LB_X1 - 0.042))):
        dn = f'{p}ld{k}'
        add(dn, box(x0, LB_Y0 - 0.022, 0.02, x1, LB_Y0 - 0.002, LB_Z - 0.026), f'paint_{lo}')
        xc = (x0 + x1) / 2
        add(dn, box(xc - 0.10, LB_Y0 - 0.032, LB_Z - 0.07, xc + 0.10, LB_Y0 - 0.022, LB_Z - 0.056), 'oak_x')
        add(dn, box(x0 + 0.02, LB_Y0 - 0.002, 0.026, x1 - 0.02, LB_Y0 + 0.62, 0.038), 'white_in')
        for bb in (box(x0 + 0.02, LB_Y0 - 0.002, 0.038, x0 + 0.032, LB_Y0 + 0.62, LB_Z - 0.06),
                   box(x1 - 0.032, LB_Y0 - 0.002, 0.038, x1 - 0.02, LB_Y0 + 0.62, LB_Z - 0.06),
                   box(x0 + 0.032, LB_Y0 + 0.608, 0.038, x1 - 0.032, LB_Y0 + 0.62, LB_Z - 0.06)):
            add(dn, bb, 'white_in')
        # packed: folded clothes in two rows, a pair of pyjamas, a plush
        cols = [KD[lo], (248, 248, 246), KC[lo], (200, 204, 210), KC[hi], (246, 236, 220)]
        for i in range(3):
            kp.folded(f'{p}lc{k}', x0 + 0.15 + i * 0.25, LB_Y0 + 0.16, 0.038, (0.22, 0.22, 0.034), cols[i:] + cols[:i], 5, rng, axis='x',
                      prints=[None, 'stripes', None, 'dots', None] if (i + k) % 2 else None)
            kp.folded(f'{p}lc{k}', x0 + 0.15 + i * 0.25, LB_Y0 + 0.43, 0.038, (0.22, 0.24, 0.034), cols[i + 2:] + cols[:i + 2], 5, rng, axis='x')
    add(f'{p}lm', rbox((LB_X1 / 2, (LB_Y0 + 0.02 + D - 0.03) / 2, LB_Z + 0.08), (LB_X1 - 0.04, D - 0.03 - LB_Y0 - 0.02, 0.16), 0.05, 5), 'mattress')
    duvet(f'{p}ld', 0.42, LB_X1 + 0.005, LB_Y0 + 0.01, D - 0.04, MAT_LB + 0.02, LB_Z + 0.02, f'duv_{lo}', 7 + (side == 'e'), ('s', 'e'))
    pillow(f'{p}lp', (0.20, (LB_Y0 + D) / 2, MAT_LB + 0.11), (0.56, 0.14, 0.36), 1.25, 'pil_white', yaw=math.pi / 2)
    scallops(f'{p}lbump', 0.04, (WX0 - 0.02) if side == 'w' else (W - WX1 - 0.02), D, MAT_LB - 0.03, MAT_LB + 0.36, f'fab_{lo}', along='x')
    # cushions and plush toys that drop on each bed later
    pillow(f'{p}hcu', (0.62, D - 0.30, MAT_HB + 0.10), (0.34, 0.12, 0.30), 1.05, f'pil_{hi}')
    pillow(f'{p}lcu', (0.30, (LB_Y0 + D) / 2 - 0.22, MAT_LB + 0.10), (0.34, 0.12, 0.30), 1.05, f'pil_{lo}', yaw=math.pi / 2)
    plush_bunny(f'{p}lpl', (0.62, LB_Y0 + 0.30, MAT_LB + 0.035), 'plush2' if side == 'w' else 'plush3', 1.15, yaw=200)
    plush_bear(f'{p}hpl', (0.70, HB_Y0 + 0.55, MAT_HB + 0.04), 'plush', 1.05, yaw=250)
    made = [n for n in rk.ORDER if n not in before]
    if side == 'e':
        mirror_pieces(made)
    return made


def build_nook(rng):
    """The reading nook under the west deck: an oak wall shelf of books and a plush, a wall light."""
    wood('nsh', 0.0, HB_Y0 + 0.08, 0.80, 0.20, LB_Y0 - 0.08, 0.822, 'oak')
    wood('nsh', 0.0, HB_Y0 + 0.08, 0.40, 0.20, LB_Y0 - 0.08, 0.422, 'oak')
    kp.books('_tmp', 0.0, HB_Y0 + 0.10, 0.822, 17, rng, along='y', depth=0.17, h=(0.15, 0.22))
    move_tmp('nbk', about((0.09, (HB_Y0 + LB_Y0) / 2, 0.0), R('z', math.pi)))
    kp.books('_tmp', 0.0, HB_Y0 + 0.22, 0.422, 12, rng, along='y', depth=0.17, h=(0.15, 0.22))
    move_tmp('nbk2', about((0.09, (HB_Y0 + LB_Y0) / 2, 0.0), R('z', math.pi)))
    plush_bear('npl', (0.10, LB_Y0 - 0.22, 0.422), 'plush3', 0.9, yaw=90)
    add('nlamp', lathe([(0, 1.06), (0.05, 1.06), (0.055, 1.10), (0.0, 1.13)], 22, (0.02, (HB_Y0 + LB_Y0) / 2)), 'shade')
    add('nlamp_on', ellipsoid((0.05, (HB_Y0 + LB_Y0) / 2, 1.07), (0.03, 0.045, 0.022), 10), 'bulb')


# ------------------------------------------------------------------------------------------- lockers (west, front)
LOCK_HINGE = [b for (a, b) in LOCK]              # every door hinges on its north edge
LK_RAIL = 2.06
LOCK_KIDS = ('blue', 'sage', 'blush', 'butter')       # south to north (girl 2's butter locker is the northmost)
DESK_KIDS = ('butter', 'blush', 'blue', 'sage')       # boy 2 takes the north seat


def build_lockers(rng):
    kids = LOCK_KIDS
    c = 'lk'
    y0, y1 = LOCK[0][0] - 0.016, LOCK[-1][1]
    add(c, box(0.004, y0, 0.0, JD, y0 + 0.02, H - 0.012), 'white_cab')
    add(c, box(0.004, y1 - 0.02, 0.0, JD, y1, H - 0.012), 'white_cab')
    add(c, box(0.004, y0 + 0.02, H - 0.025, JD, y1 - 0.02, H - 0.012), 'white_cab')
    add(c, box(0.004, y0 + 0.02, 0.0, JD, y1 - 0.02, 0.04), 'plinth')
    add(c, box(0.004, y0 + 0.02, 0.04, 0.02, y1 - 0.02, H - 0.025), 'white_in')
    for k, (a, b) in enumerate(LOCK):
        if k < 3:
            add(c, box(0.02, b - 0.009, 0.04, JD, b + 0.009, H - 0.025), 'white_cab')               # dividers
        add(c, box(0.02, a + 0.009, 2.20, JD, b - 0.009, 2.222), 'white_in')                       # shelf under the top cubby
        add(c, box(0.02, a + 0.009, 1.06, JD - 0.02, b - 0.009, 1.08), 'white_in')                  # shelf
        add(c, box(0.02, a + 0.009, 0.55, JD - 0.02, b - 0.009, 0.57), 'white_in')                  # low shelf
        add(c, tube([(0.28, a + 0.02, LK_RAIL), (0.28, b - 0.02, LK_RAIL)], 0.011, 12), 'alu')
        kid = kids[k]
        dn = f'lkd{k}'                                                                              # door (pivot on its north edge)
        add(dn, box(JD + 0.002, a + 0.006, 0.045, JD + 0.022, b - 0.006, 2.195), f'paint_{kid}')
        add(dn, box(JD + 0.022, a + 0.04, 1.00, JD + 0.034, a + 0.055, 1.24), 'oak_z')
        # contents, in this kid's colours
        fam = [KD[kid], KC[kid], (248, 248, 246), tuple(int(0.6 * v + 0.4 * 248) for v in KC[kid]), (196, 200, 208), (90, 104, 140)]
        hn = f'lkh{k}'
        for i in range(6):                                                                           # six garments shoulder to shoulder
            yy = a + 0.05 + i * (b - a - 0.10) / 5
            kp.tee('_tmp', 0.0, 0.0, LK_RAIL, fam[(i * 5) % 6], axis='x', print_=(None, 'stripes', None, 'dots', None, None)[i],
                   seed=k * 7 + i, length=(0.48, 0.56, 0.52, 0.56, 0.50, 0.54)[i], width=0.40)
            move_tmp(hn, T(0.28, yy, 0.0) @ R('z', math.radians((14, -10, 12, -14, 9, -12)[i])))
        flip = about((0.30, (a + b) / 2, 0.0), R('z', math.pi))                               # folds face the room (+x)
        kp.folded('_tmp', 0.30, (a + b) / 2, 1.08, (0.36, 0.38, 0.042), [fam[j % 6] for j in (0, 2, 1, 4, 3, 5, 0, 2)], 8, rng, axis='y',
                  prints=[None, 'stripes', None, None, 'dots', None])
        move_tmp(f'lkf{k}', flip)
        kp.folded('_tmp', 0.30, (a + b) / 2, 0.57, (0.34, 0.36, 0.042), [fam[j % 6] for j in (2, 5, 0, 3, 1, 4, 2)], 7, rng, axis='y')
        move_tmp(f'lkf{k}', flip)
        for j in range(2):
            shoe(f'lks{k}', 0.26 + 0.02 * j, (a + b) / 2 - 0.05 + 0.10 * j, 0.38, f'toy_{kid}' if j == 0 else 'toy_wht', yaw=-90)
            shoe(f'lks{k}', 0.42 + 0.02 * j, (a + b) / 2 - 0.05 + 0.10 * j, 0.38, f'toy_{kid}' if j == 0 else 'toy_wht', yaw=-90)
        kp.boxed(f'lks{k}', (0.30, (a + b) / 2, 0.04), (0.34, 0.41, 0.18), print_=('geo', 'check', 'dots', 'stripes')[k],
                 palette=[(250, 250, 248), KC[kid], KD[kid]], seed=40 + k, yaw=90)
        kp.boxed(f'lks{k}', (0.30, (a + b) / 2, 0.22), (0.32, 0.40, 0.16), print_=('dots', 'geo', 'stripes', 'check')[k],
                 palette=[KC[kid], (250, 250, 248), KD[kid]], seed=30 + k, yaw=90)
        add(f'lkb{k}', rbox((0.30, (a + b) / 2, 2.222 + 0.13), (0.40, 0.40, 0.26), 0.02, 3), f'bin_{kid}')


# ------------------------------------------------------------------------------------------- desk run (east, front)
def build_desk(rng):
    kids = DESK_KIDS
    dk = 'desk'
    wood(dk, DESK_X - 0.02, 0.02, DESK_Z - 0.03, W, 1.90, DESK_Z, 'oak')
    for y0 in (0.02, 1.875):
        add(dk, box(DESK_X, y0, 0.0, W, y0 + 0.025, DESK_Z - 0.03), 'white_cab')
    add(dk, box(DESK_X, 0.9475, 0.0, W, 0.9725, DESK_Z - 0.03), 'white_cab')
    add(dk, box(W - 0.02, 0.045, DESK_Z - 0.20, W, 1.875, DESK_Z - 0.03), 'white_in')
    for k, yc in enumerate(SEATS):
        kid = kids[k]
        dr = f'ddr{k}'
        ya, yb = yc - 0.20, yc + 0.20
        add(dr, box(DESK_X - 0.018, ya, DESK_Z - 0.135, DESK_X + 0.002, yb, DESK_Z - 0.04), f'paint_{kid}')
        add(dr, box(DESK_X - 0.028, yc - 0.06, DESK_Z - 0.075, DESK_X - 0.018, yc + 0.06, DESK_Z - 0.063), 'oak_y')
        add(dr, box(DESK_X + 0.002, ya + 0.015, DESK_Z - 0.13, W - 0.06, yb - 0.015, DESK_Z - 0.118), 'white_in')
        for j, col in enumerate(('toy_red', f'toy_{kid}', 'toy_yel', 'toy_grn', 'toy_navy', f'toy_{kid}', 'toy_red')):
            add(f'ddc{k}', xform(tube([(0.0, 0.0, 0.0), (0.0, 0.16, 0.0)], 0.0055, 6), T(DESK_X + 0.08 + j * 0.035, ya + 0.04, DESK_Z - 0.112)), col)
        kp.boxed(f'ddc{k}', (DESK_X + 0.36, yc + 0.06, DESK_Z - 0.118), (0.12, 0.16, 0.05), print_='geo', palette=[KC[kid], (250, 250, 248), KD[kid]],
                 seed=50 + k)
        # desk things: a lamp (kid-colour shade), a pencil cup, a notebook
        ln = f'dlamp{k}'
        lx, ly = W - 0.12, yc + 0.13
        add(ln, lathe(rprof(0.05, DESK_Z, DESK_Z + 0.014, 0.004, 3), 26, (lx, ly)), 'ceramic')
        add(ln, tube([(lx, ly, DESK_Z + 0.01), (lx - 0.02, ly, DESK_Z + 0.30), (lx - 0.14, ly, DESK_Z + 0.36)], 0.007, 10), 'alu')
        add(ln, xform(lathe([(0.0, 0.0), (0.028, 0.0), (0.046, -0.075), (0.044, -0.08)], 24, (0, 0)), T(lx - 0.16, ly, DESK_Z + 0.39)), f'paint_{kid}')
        add(f'dlamp{k}_on', ellipsoid((lx - 0.16, ly, DESK_Z + 0.325), (0.016, 0.016, 0.016), 8), 'bulb')
        cn = f'dcup{k}'
        cx_, cy_ = W - 0.14, yc - 0.13
        add(cn, lathe([(0, DESK_Z), (0.032, DESK_Z), (0.034, DESK_Z + 0.095), (0.030, DESK_Z + 0.095), (0.028, DESK_Z + 0.01), (0, DESK_Z + 0.01)],
                      22, (cx_, cy_)), f'paint_{kid}')
        for j, col in enumerate(('toy_red', 'toy_yel', 'toy_navy', 'toy_grn')):
            a = j * 1.57
            add(cn, tube([(cx_ + 0.011 * math.cos(a), cy_ + 0.011 * math.sin(a), DESK_Z + 0.02),
                          (cx_ + 0.021 * math.cos(a), cy_ + 0.021 * math.sin(a), DESK_Z + 0.16)], 0.004, 6), col)
        add(f'dnote{k}', xform(box(-0.10, -0.075, 0, 0.10, 0.075, 0.010), T(DESK_X + 0.20, yc + 0.0, DESK_Z) @ R('z', 0.15 * (k % 2 * 2 - 1))),
            ('art_a', 'art_b')[k % 2])
        # chair: faces the desk (east), back on its west side
        cy = yc
        ch = f'chair{k}'
        add(ch, rbox((CHAIR_X, cy, 0.39), (0.34, 0.34, 0.05), 0.02, 3), f'fab_{kid}')
        for (dx, dy) in ((-0.14, -0.14), (0.14, -0.14), (-0.14, 0.14), (0.14, 0.14)):
            add(ch, tube([(CHAIR_X + dx * 1.08, cy + dy * 1.08, 0.0), (CHAIR_X + dx, cy + dy, 0.365)], 0.013, 8), 'oak_z')
        for dy in (-0.14, 0.14):
            add(ch, tube([(CHAIR_X - 0.15, cy + dy, 0.365), (CHAIR_X - 0.19, cy + dy, 0.72)], 0.012, 8), 'oak_z')
        add(ch, rbox((CHAIR_X - 0.185, cy, 0.64), (0.03, 0.32, 0.13), 0.012, 3), 'oak_y')
    # two wall shelves above, books and four colour boxes on the top one
    for j, z in enumerate((1.06, 1.42)):
        sn = f'wsh{j}'
        wood(sn, W - 0.26, 0.06, z, W, 1.86, z + 0.024, 'oak')
    kp.books('_tmp', W - 0.24, 0.10, 1.084, 34, rng, along='y', depth=0.20, h=(0.17, 0.26))
    move_tmp('wbk0', np.eye(4))
    kp.books('_tmp', W - 0.24, 0.10, 1.444, 6, rng, along='y', depth=0.20, h=(0.17, 0.24))
    move_tmp('wbk1', np.eye(4))
    kp.books('_tmp', W - 0.24, 1.50, 1.444, 7, rng, along='y', depth=0.20, h=(0.17, 0.24))
    move_tmp('wbk1', np.eye(4))
    for k, yc in enumerate(SEATS):
        add(f'wbx{k}', rbox((W - 0.13, 0.42 + 0.36 * k, 1.444 + 0.08), (0.22, 0.30, 0.16), 0.015, 3), f'bin_{kids[k]}')
        ball(f'wbx{k}', (W - 0.15, 0.36 + 0.36 * k, 1.444 + 0.18), 0.045, ('toy_red', 'toy_yel', 'toy_grn', f'toy_{kids[k]}')[k])
        blocks(f'wbx{k}', W - 0.20, 0.44 + 0.36 * k, 1.444 + 0.16, rng, 3)
        add(f'wbx{k}', xform(tube([(0, 0, 0), (0, 0, 0.12)], 0.006, 6), T(W - 0.08, 0.52 + 0.36 * k, 1.444 + 0.14)), 'toy_red')


# ------------------------------------------------------------------------------------------- window blinds, nightstand, rug
def build_blinds():
    xa, xb = WX0 + 0.012, WX1 - 0.012
    yb = D + 0.045
    add('bl_head', rbox(((xa + xb) / 2, yb, WZ1 - 0.03), (xb - xa, 0.05, 0.045), 0.006, 3), 'slat')
    for i in range(NSL):
        z = SL_TOP - i * SL_P
        add(f'bl_s{i}', box(xa + 0.004, yb - 0.017, z - 0.0015, xb - 0.004, yb + 0.017, z + 0.0015), 'slat')
    add('bl_bot', rbox(((xa + xb) / 2, yb, SL_BOT - 0.03), (xb - xa - 0.006, 0.040, 0.014), 0.005, 3), 'slat')


def build_extras(rng):
    n = 'nst'
    x0, x1, y0, y1 = LB_X1 + 0.04, W - LB_X1 - 0.04, 4.14, D - 0.02
    add(n, box(x0, y0, 0.0, x0 + 0.02, y1, 0.46), 'white_cab')
    add(n, box(x1 - 0.02, y0, 0.0, x1, y1, 0.46), 'white_cab')
    add(n, box(x0 + 0.02, y1 - 0.02, 0.0, x1 - 0.02, y1, 0.46), 'white_in')
    add(n, box(x0 + 0.02, y0, 0.0, x1 - 0.02, y1 - 0.02, 0.05), 'plinth')
    add(n, box(x0 + 0.02, y0, 0.23, x1 - 0.02, y1 - 0.02, 0.25), 'white_in')
    add(n, box(x0 - 0.01, y0 - 0.01, 0.46, x1 + 0.01, y1, 0.485), 'marble')
    add(n, box(x0 + 0.022, y0 - 0.02, 0.252, x1 - 0.022, y0, 0.455), 'oak_x')                 # drawer front
    kp.books('_tmp', x0 + 0.03, y0 + 0.05, 0.05, 9, rng, along='x', depth=0.26, h=(0.14, 0.17))
    move_tmp('nstbk', np.eye(4))
    add('nlamp2', lathe(rprof(0.045, 0.485, 0.50, 0.004, 3), 22, ((x0 + x1) / 2 + 0.07, y0 + 0.24)), 'ceramic')
    add('nlamp2', lathe([(0.0, 0.66), (0.075, 0.66), (0.075, 0.50 + 0.012), (0.0, 0.512)], 26, ((x0 + x1) / 2 + 0.07, y0 + 0.24)), 'shade')
    add('rug', rbox((W / 2, 1.55, 0.006), (1.70, 2.30, 0.012), 0.005, 3), 'rug')


# ------------------------------------------------------------------------------------------- build
KIDS = {}
KID_LOOK = dict(
    b1=('boy', dict(top=(108, 164, 222), bottom=(62, 78, 116), shoes=(244, 246, 248), hair=(58, 40, 28), hair_style='short',
                    sleeves='short', print=None, skin=(236, 200, 176))),
    b2=('boy', dict(top=(150, 186, 140), bottom=(198, 180, 148), shoes=(246, 246, 244), hair=(196, 152, 96), hair_style='short',
                    sleeves='long', print=None, skin=(226, 184, 154))),
    g1=('girl', dict(top=(238, 150, 172), bottom=(244, 240, 240), shoes=(250, 250, 250), hair=(48, 32, 24), hair_style='long',
                     sleeves='short', print='dots', skin=(238, 204, 182))),
    g2=('girl', dict(top=(248, 210, 100), bottom=(100, 130, 178), shoes=(240, 240, 242), hair=(140, 74, 42), hair_style='pony',
                     sleeves='short', print=None, skin=(204, 156, 124))),
)
HOOK_AT = dict(b1=(1.30, 2.58, 160.0), g1=(1.70, 2.74, 194.0), b2=(2.08, 2.52, 176.0), g2=(1.66, 2.30, 188.0))


def build():
    materials()
    rng = np.random.default_rng(11)
    build_shell()
    build_corner('w', rng)
    build_corner('e', rng)
    build_nook(rng)
    build_lockers(rng)
    build_desk(rng)
    build_blinds()
    build_extras(rng)
    add('_t', (np.array([[[0, 0, -5.0], [0.001, 0, -5.0], [0, 0.001, -5.0]]]), np.array([[[0, 0, 1.0]] * 3])), 'wall')
    for k, (kind, lk) in KID_LOOK.items():
        KIDS[k] = fg.Person(k, kind, look=lk).build('stand', at=HOOK_AT[k])
    if ph is not None and KIT:
        kit_looks()
        ph.model('nplant', 'potted_plant_04', at=((LB_X1 + W - LB_X1) / 2 - 0.09, 4.30, 0.485), height=0.30, yaw=30)   # one alpha plant
        ph.model('apple0', 'food_apple_01', at=(DESK_X + 0.34, SEATS[2] - 0.05, DESK_Z), height=0.075)
        ph.model('ball_rug', 'football', at=(2.55, 2.45, 0.012), height=0.18, yaw=30)
        ph.model('duck0', 'rubber_duck_toy', at=(0.12, HB_Y0 + 0.30, 0.822), height=0.08, yaw=80)
        ph.credits(HERE)
    else:
        plant('nplant', (LB_X1 + W - LB_X1) / 2 - 0.09, 4.30, 0.485, 0.045, 0.07, rng)
        ball('apple0', (DESK_X + 0.34, SEATS[2] - 0.05, DESK_Z + 0.038), 0.038, 'toy_red')
        ball('ball_rug', (2.55, 2.45, 0.10), 0.09, 'toy_wht')
        ball('duck0', (0.12, HB_Y0 + 0.30, 0.862), 0.04, 'toy_yel')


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


def look(x, y, z, tx_, ty, tz, vf=84.0):
    dx, dy, dz = tx_ - x, ty - y, tz - z
    return P(x, y, z, math.degrees(math.atan2(dx, dy)), math.degrees(math.atan2(dz, math.hypot(dx, dy))), vf)


def lookm(x, y, z, tx_, ty, tz, vf=84.0):
    """The same framing mirrored to the east side."""
    return look(W - x, y, z, W - tx_, ty, tz, vf)


ST = [
    (0.00, 1.30, (look(2.45, 0.85, 1.60, 1.35, 3.30, 1.00, 84), look(2.15, 1.20, 1.55, 0.70, 3.50, 1.10, 82))),     # S0 hook
    (1.55, 2.55, (look(2.20, 1.85, 1.95, 0.50, 3.70, 1.35, 72), look(1.85, 2.30, 1.90, 0.40, 3.90, 1.30, 72))),     # S1a west high bed
    (2.75, 3.95, (look(2.05, 2.75, 1.05, 0.60, 4.05, 0.35, 78), look(1.75, 3.05, 0.95, 0.30, 4.15, 0.35, 78))),     # S1b west low bed
    (4.20, 6.90, (look(2.30, 1.80, 1.10, 0.30, 2.45, 0.50, 78), look(2.15, 2.85, 1.25, 0.30, 2.35, 0.45, 78))),     # S2 blue stair
    (7.15, 8.95, (look(1.75, 3.15, 0.98, 0.05, 3.30, 0.68, 76), look(1.15, 3.30, 0.84, 0.05, 3.30, 0.66, 74))),     # S3 nook
    (9.20, 10.45, (lookm(2.20, 1.85, 1.95, 0.50, 3.70, 1.35, 72), lookm(1.85, 2.30, 1.90, 0.40, 3.90, 1.30, 72))),  # S4a east high bed
    (10.65, 11.60, (lookm(2.05, 2.75, 1.05, 0.60, 4.05, 0.35, 78), lookm(1.75, 3.05, 0.95, 0.30, 4.15, 0.35, 78))),  # S4b east low bed
    (11.80, 13.20, (lookm(1.85, 1.95, 2.15, 0.55, 2.45, 0.40, 70), lookm(1.70, 2.75, 2.10, 0.55, 2.35, 0.40, 70))),  # S5 butter stair (high, looking down)
    (13.40, 16.05, (look(1.55, 2.40, 1.25, 1.20, 4.60, 0.70, 80), look(2.45, 2.85, 1.85, 2.90, 4.60, 0.70, 80))),    # S6 window
    (16.30, 17.30, (look(2.30, 1.55, 1.95, 3.75, 0.95, 0.50, 76), look(2.50, 1.10, 1.85, 3.75, 0.85, 0.50, 76))),    # S7a desk slams in
    (17.50, 18.55, (look(2.35, 2.35, 1.05, 3.30, 0.90, 0.40, 80), look(2.55, 1.95, 1.00, 3.30, 0.60, 0.40, 80))),    # S7b chairs roll in
    (18.80, 20.90, (look(2.55, 1.55, 1.95, 3.90, 0.65, 1.30, 72), look(2.55, 0.85, 1.90, 3.90, 1.15, 1.30, 72))),    # S8 shelves
    (21.15, 23.05, (look(2.80, 0.35, 1.20, 3.80, 1.15, 0.72, 70), look(2.80, 0.95, 1.15, 3.80, 1.55, 0.72, 70))),    # S9 desk detail
    (23.30, 25.75, (look(2.70, 1.20, 1.45, 0.25, 0.90, 1.20, 84), look(2.45, 0.80, 1.40, 0.25, 1.05, 1.15, 84))),    # S10 lockers open
    (26.00, 28.45, (look(1.95, 0.45, 1.50, 0.25, 0.85, 1.30, 76), look(1.95, 1.35, 1.45, 0.25, 1.00, 1.30, 76))),    # S11 lockers fill
    (28.70, 31.00, (look(2.25, 2.80, 0.85, 1.00, 3.95, 0.12, 86), look(1.75, 2.85, 0.80, 3.00, 3.95, 0.12, 86))),    # S12 low-bed drawers (pan west to east)
    (31.20, 32.75, (look(2.45, 2.35, 1.45, 0.45, 2.45, 1.00, 80), look(2.30, 2.15, 1.42, 0.45, 2.60, 1.10, 80))),    # W1 boy 1 climbs
    (32.95, 34.20, (look(1.55, 3.10, 0.90, 2.75, 3.95, 0.50, 80), look(1.80, 3.25, 0.82, 2.80, 4.00, 0.45, 78))),    # W2 girl 1 flops
    (34.40, 36.00, (look(2.70, 2.55, 1.35, 3.10, 1.45, 0.80, 76), look(2.62, 2.40, 1.28, 3.15, 1.50, 0.78, 76))),    # W3 boy 2 sits
    (36.20, 37.80, (look(2.15, 2.00, 1.45, 0.55, 1.40, 1.10, 80), look(1.95, 1.80, 1.40, 0.55, 1.45, 1.10, 80))),    # W4 girl 2 opens
    (38.00, DUR, (look(2.00, -0.15, 1.85, 2.00, 2.90, 0.15, 100), look(2.00, -0.45, 2.00, 2.00, 2.90, 0.25, 100))),    # F final dollhouse wide (drifts out)
]
FINAL_T = ST[-1][0]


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
    for i, (t0, t1, (a, b)) in enumerate(ST):
        if t < t1 or i == len(ST) - 1:
            u = c01((t - t0) / (t1 - t0))
            s = u if i == len(ST) - 1 else 0.55 * u + 0.45 * (1 - (1 - u) ** 3)   # leave each whip fast, then drift
            return _pose(a, b, s)
        n0 = ST[i + 1][0]
        if t < n0:
            if i + 1 == len(ST) - 1:                  # hard cut into the dollhouse wide
                return _pose(a, b, 1.0)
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
LCEIL = (1.0, 1.0, 1.0)
LBOX = (7.5, 7.3, 7.0)
LLAMP = (80.0, 68.0, 50.0)
SPANS = dict(sw=(0, 0), se=(0, 0), lk=(0, 0), lbd=(0, 0), lamp=1e9, nook=1e9)


def kf(L, f):
    return tuple(v * f for v in L)


def ramp(t, on, off=1e9, r=0.08):
    return c01((t - on) / r) * (1 - c01((t - off) / r))


def lights(mats4, vis):
    t = mats4['_t'][0, 3] if '_t' in mats4 else (0.0 if not REST else -1.0)
    rest = 1.0 if REST else 0.0
    Ls = []
    Ls.append(rect_light((WX0, D + 0.24, WZ0), (WX1 - WX0, 0, 0), (0, 0, WZ1 - WZ0), LSKY, always=1))               # 0 sky
    sc = np.array([(WX0 + WX1) / 2, D + 0.15, (WZ0 + WZ1) / 2 + 0.1]) - SUN_DIR * 3.0
    Ls.append(spot_rect(tuple(sc), tuple(SUN_DIR), 0.07, LSUN, 0.0))                                               # 1 sun
    Ls.append(rect_light((0.62, 0.02, 0.4), (0, 0, 2.0), (2.76, 0, 0), LFILL))                                      # 2 fill +y (front wall)
    Ls.append(rect_light((2.7, 0.3, 0.3), (0, 0, 1.9), (0, 4.0, 0), kf(LFILL, 0.7)))                               # 3 mid-room fill -x (lights the west side)
    Ls.append(rect_light((1.3, 0.3, 0.3), (0, 4.0, 0), (0, 0, 1.9), kf(LFILL, 0.7)))                               # 4 mid-room fill +x (lights the east side)
    Ls.append(rect_light((0.6, 0.5, H - 0.01), (0, 3.6, 0), (2.8, 0, 0), LCEIL))                                    # 5 ceiling fill
    Ls.append(rect_light((0.06, HB_Y0 + 0.08, DECK_Z - 0.105), (0, D - HB_Y0 - 0.16, 0), (DECK_X - 0.14, 0, 0), kf(LBOX, 0.70)))   # 6 under the west deck
    Ls.append(rect_light((W - DECK_X + 0.08, HB_Y0 + 0.08, DECK_Z - 0.105), (0, D - HB_Y0 - 0.16, 0), (DECK_X - 0.14, 0, 0), kf(LBOX, 0.70)))  # 7 east deck
    a0, a1 = SPANS['sw']
    Ls.append(rect_light((1.05, ST_Y0, 1.45), (0, HB_Y0 - ST_Y0, 0), (0.6, 0, 0), kf(LBOX, 0.5 * max(rest, ramp(t, a0, a1, 0.15)))))   # 8 over the blue stair drawers
    a0, a1 = SPANS['se']
    Ls.append(rect_light((W - 1.65, ST_Y0, 1.45), (0, HB_Y0 - ST_Y0, 0), (0.6, 0, 0), kf(LBOX, 0.5 * max(rest, ramp(t, a0, a1, 0.15)))))  # 9 butter stair
    a0, a1 = SPANS['lk']
    Ls.append(rect_light((JD - 0.03, 0.04, 2.19), (-(JD - 0.08), 0, 0), (0, 1.84, 0), kf(LBOX, 6.0 * max(rest, ramp(t, a0, a1, 0.12), ramp(t, CLAIM[3] + 0.3, 1e9, 0.3)))))  # 10 inside the lockers
    a0, a1 = SPANS['lbd']
    Ls.append(rect_light((0.3, LB_Y0 - 0.75, 0.95), (0, 0.6, 0), (3.4, 0, 0), kf(LBOX, 0.30 * max(rest, ramp(t, a0, a1, 0.15)))))    # 11 over the low-bed drawers
    for k in range(4):                                                                                              # 12-15 desk lamps
        Ls.append(sphere_light((W - 0.28, SEATS[k] + 0.13, DESK_Z + 0.32), 0.018, kf(LLAMP, max(rest, ramp(t, SPANS['lamp'] + 0.2 * k, 1e9, 0.05)))))
    Ls.append(sphere_light((0.06, (HB_Y0 + LB_Y0) / 2, 1.06), 0.02, kf(LLAMP, 1.3 * max(rest, ramp(t, SPANS['nook'], 1e9, 0.05)))))  # 16 nook light
    Ls.append(rect_light((0.8, 0.2, 2.3), (0, 2.0, 0), (2.4, 0, 0), kf(LFILL, 0.7 + 0.8 * ramp(t, FINAL_T - 0.1, 1e9, 0.1))))       # 17 fill down over the front zone
    a0, a1 = SPANS['lk']
    Ls.append(rect_light((JD - 0.03, 0.06, 2.70), (-(JD - 0.08), 0, 0), (0, 1.84, 0), kf(LBOX, 2.0 * max(rest, ramp(t, LK_ARR, 1e9, 0.12)))))  # 20 top cubbies
    Ls.append(rect_light((JD - 0.03, 0.04, 1.04), (-(JD - 0.08), 0, 0), (0, 1.84, 0), kf(LBOX, 4.0 * max(rest, ramp(t, a0, a1, 0.12), ramp(t, CLAIM[3] + 0.3, 1e9, 0.3)))))  # 18 lockers, under the shelf
    Ls.append(rect_light((0.62, 0.10, 0.25), (0, 0, 1.9), (0, 1.75, 0), kf(LFILL, 2.0 * max(rest, ramp(t, a0, a1, 0.12)))))       # 19 lockers, from the room side (-x... faces the lockers)
    return Ls


BLENDER = dict(
    exposure=-1.65,
    persistent=False,
    look='AgX - Medium High Contrast',
    separate=['backdrop'],
    fill_lights=[2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 17, 18, 19, 20],
    wood_scale=(55.0, 1.6),
    bake_rect={'backdrop': (-3.0, 7.0, -2.0, 6.0)},
    bake_px={'backdrop': 0.006, 'floor': 0.0015},
    shutter=0.5,
    geo_bevel=0.004,
    geo_bevel_skip=('b1_', 'b2_', 'g1_', 'g2_', 'lk', 'room', 'ground', 'backdrop', 'bl_', 'ceil', 'swall', 'studio'),
    transparent_bounces=2,
)
if os.environ.get('FK_NOBEVEL') == '1':
    BLENDER.pop('geo_bevel', None)


# ------------------------------------------------------------------------------------------- timeline
I4 = np.eye(4)
WSTAIR_T = 4.30                                   # first stair layer lands
ESTAIR_T = 11.85
SW_DR = (5.05, 6.50)                              # blue stair drawers: first open, first close
SE_DR = (12.35, 12.95)
NOOK_T = 7.30
BL_T = (13.60, 13.85, 14.35, 14.50, 14.75)        # headrail in, lowering starts, bottom rail lands, tilt starts, tilt ends
DESK_T = 16.45
LAMP_T = 22.10
LK_ARR = 23.45
LK_OPEN = 24.25
LK_SHUT = 27.90
LB_DR = (28.90, 30.35)
CLAIM = (31.20, 32.95, 34.45, 36.25)


def timeline():
    tl = Timeline(rk, FPS)
    tl.custom('_t', lambda t: (T(t, 0, 0), False))
    ev = tl.ev
    drop, fly, slide, from_camera = tl.drop, tl.fly, tl.slide, tl.from_camera
    yb = D + 0.045

    def bl_fn(i):
        zf = SL_TOP - i * SL_P

        def f(t):
            dz, a = blind_state(i, t)
            return T(0, 0, dz) @ about((0, yb, zf), R('x', a)), REST or t >= BL_T[0]
        return f
    for i in range(NSL):
        tl.custom(f'bl_s{i}', bl_fn(i))
    if REST:
        tl.custom('swall', lambda t: (I4, os.environ.get('ROOM_NOSOUTH') != '1'))
        kids_rest(tl)
        for k in range(4):
            tl.custom(f'dlamp{k}_on', lambda t: (I4, True))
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

    cam_pos = lambda t: np.array(camera(t)['pos'])
    appear('swall', -1.0, FINAL_T - 0.02)

    # ================= S0 hook (0-1.3): the blue high-bed frame slams down beside the kids
    from_camera('whb', 0.0, 0.30, cam_pos(0.0), 0.62, 1.0, 'deep')

    # ================= S1 (1.55-3.95): the west beds make themselves
    drop('whm', 0.50, 0.66, 0.55, 0.05, 0.8, 'thud')
    drop('whd', 0.80, 0.96, 0.35, 0.05, 0.5, 'swish', tilt=0.2)
    drop('whp', 1.75, 1.90, 0.35, 0.10, 0.4, 'boing')
    slide('whbump', 2.08, 2.24, (0.45, 0.0, 0.0), 0.9, 0.5, 'pip')
    drop('whcu', 2.22, 2.36, 0.35, 0.14, 0.40, 'boing')
    drop('whpl', 2.34, 2.48, 0.35, 0.14, 0.40, 'pip')
    slide('wlb', 2.82, 3.08, (1.5, 0.0, 0.0), 0.8, 0.85, 'thud')
    drop('wlm', 3.18, 3.34, 0.45, 0.06, 0.7, 'thud')
    drop('wld', 3.44, 3.58, 0.30, 0.05, 0.45, 'swish', tilt=0.25)
    slide('wlbump', 3.62, 3.76, (0.0, -0.40, 0.0), 0.9, 0.45, 'tick')
    drop('wlp', 3.74, 3.88, 0.30, 0.10, 0.35, 'boing')

    def stair(p, t0, sd, offx, hi_kind, dl=0.20, do=0.24, dc=0.10):
        """Four layers stack from the floor up (each slides in from the aisle and drops), then the drawers slide out
        packed one by one (bottom first) and close in a cascade."""
        for j in range(4):
            t1 = t0 + dl * j
            fly(f'{p}st{j}', t1 - 0.18, t1, (offx * 0.65, 0.0, 0.25), 0.05, 0.75, ('thud', 'clack', 'clack', 'thud')[j])
            appear(f'{p}sd{j}', t1 - 0.18)
            base = tl.anims[f'{p}st{j}']
            o = sd[0] + do * j
            c = sd[1] + dc * (3 - j)
            df = drawer_fn(o, c, (offx * 0.50, 0, 0), out=0.30)
            tl.custom(f'{p}sd{j}', lambda t, base=base, df=df: (base(t)[0] @ df(t), base(t)[1]))
            tl.custom(f'{p}sc{j}', lambda t, base=base, df=df: (base(t)[0] @ df(t), base(t)[1]))
            ev(o + 0.10, f'{p}sd{j}_open', 0.55, 'swish' if j % 2 == 0 else 'zip')
            ev(o + 0.32, f'{p}sd{j}_show', 0.35, ('pip', 'tick', 'boing', 'pip')[j])
            ev(c + 0.22, f'{p}sd{j}_shut', 0.75, 'thud')
        return (sd[0] - 0.1, sd[1] + 0.6)

    # ================= S2 (4.2-6.9): the blue storage stair
    SPANS['sw'] = stair('w', WSTAIR_T, SW_DR, 1.0, 'thud')

    # ================= S3 (7.15-8.95): the reading nook under the high bed
    slide('nsh', NOOK_T, NOOK_T + 0.18, (0.35, 0, 0), 0.9, 0.55, 'clack')
    from_camera('nbk', NOOK_T + 0.30, NOOK_T + 0.48, cam_pos(NOOK_T + 0.4), 0.30, 0.45, 'riffle')
    from_camera('nbk2', NOOK_T + 0.50, NOOK_T + 0.68, cam_pos(NOOK_T + 0.6), 0.30, 0.45, 'riffle')
    drop('npl', NOOK_T + 0.78, NOOK_T + 0.94, 0.30, 0.12, 0.4, 'boing')
    drop('duck0', NOOK_T + 0.96, NOOK_T + 1.10, 0.25, 0.14, 0.35, 'pip')
    from_camera('nlamp', NOOK_T + 1.10, NOOK_T + 1.26, cam_pos(NOOK_T + 1.2), 0.3, 0.4, 'tink')
    SPANS['nook'] = NOOK_T + 1.40
    appear('nlamp_on', NOOK_T + 1.40)
    ev(NOOK_T + 1.40, 'nook_on', 0.5, 'chime')

    # ================= S4 (9.2-11.5): the east beds, faster
    t4 = 9.30
    drop('ehb', t4, t4 + 0.22, 1.00, 0.02, 1.0, 'deep')
    drop('ehm', t4 + 0.36, t4 + 0.52, 0.50, 0.05, 0.8, 'thud')
    drop('ehd', t4 + 0.62, t4 + 0.78, 0.35, 0.05, 0.5, 'swish', tilt=0.2)
    drop('ehp', t4 + 0.86, t4 + 1.00, 0.35, 0.10, 0.4, 'boing')
    slide('ehbump', t4 + 1.04, t4 + 1.20, (-0.45, 0.0, 0.0), 0.9, 0.5, 'pip')
    drop('ehcu', t4 + 0.98, t4 + 1.10, 0.35, 0.14, 0.40, 'boing')
    drop('ehpl', t4 + 1.06, t4 + 1.18, 0.35, 0.14, 0.40, 'pip')
    slide('elb', t4 + 1.40, t4 + 1.64, (-1.5, 0.0, 0.0), 0.8, 0.85, 'thud')
    drop('elm', t4 + 1.72, t4 + 1.86, 0.45, 0.06, 0.7, 'thud')
    drop('eld', t4 + 1.94, t4 + 2.06, 0.30, 0.05, 0.45, 'swish', tilt=0.25)
    slide('elbump', t4 + 2.08, t4 + 2.20, (0.0, -0.40, 0.0), 0.9, 0.45, 'tick')
    drop('elp', t4 + 2.14, t4 + 2.26, 0.30, 0.10, 0.35, 'boing')

    # ================= S5 (11.75-13.7): the butter stair
    SPANS['se'] = stair('e', ESTAIR_T, SE_DR, -1.0, 'thud', dl=0.13, do=0.15, dc=0.05)

    # ================= S6 (13.95-16.05): the window: blinds drop and tilt, nightstand, cushions and plush toys
    h0, l0, l1, k0, k1 = BL_T
    from_camera('bl_head', h0 - 0.18, h0, cam_pos(h0), 0.25, 0.55, 'clunk')

    def bot(t):
        zb0 = WZ1 - 0.065 - NSL * 0.0042 - 0.02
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
    ev(k0 + 0.05, 'bl_tilt', 0.45, 'tick')
    ev(k1, 'bl_sun', 0.5, 'chime')
    slide('nst', 14.05, 14.25, (0.0, -0.7, 0.0), 0.8, 0.7, 'thud')
    for nm, t1 in (('nstbk', 14.38), ('nlamp2', 14.50)):
        drop(nm, t1 - 0.14, t1, 0.25, 0.05, 0.35, 'tick')
    drop('nplant', 14.62, 14.76, 0.25, 0.05, 0.3, 'pip')
    for nm, t1, kind in (('wlcu', 15.00, 'boing'), ('elcu', 15.20, 'boing'), ('wlpl', 15.40, 'pip'), ('elpl', 15.60, 'pip'),
                         ):
        drop(nm, t1 - 0.16, t1, 0.35, 0.14, 0.40, kind)

    # ================= S7-S9 (16.3-23.05): the desk run, chairs, shelves, lamps
    drop('rug', 16.38, 16.52, 0.40, 0.02, 0.55, 'swish', tilt=0.3)
    sl = slide('desk', DESK_T + 0.10, DESK_T + 0.36, (-0.85, 0, 0), 0.8, 0.9, 'deep')
    for k in range(4):
        dr = drawer_fn(LAMP_T - 0.75 + 0.12 * k, LAMP_T + 0.55 + 0.10 * k, (-0.30, 0, 0), out=0.26) if k in (1, 2) else (lambda t: I4)
        tl.custom(f'ddr{k}', lambda t, dr=dr: (sl(t)[0] @ dr(t), sl(t)[1]))
        tl.custom(f'ddc{k}', lambda t, dr=dr: (sl(t)[0] @ dr(t), sl(t)[1]))
        if k in (1, 2):
            ev(LAMP_T - 0.75 + 0.12 * k + 0.10, f'ddr{k}_open', 0.45, 'swish'); ev(LAMP_T + 0.55 + 0.10 * k + 0.22, f'ddr{k}_shut', 0.6, 'thud')
    for k in range(4):                                                                     # chairs roll in one after another
        t0, t1 = DESK_T + 1.00 + 0.24 * k, DESK_T + 1.35 + 0.24 * k
        cc = np.array([CHAIR_X, SEATS[k], 0.4])

        def chair(t, t0=t0, t1=t1, cc=cc, k=k):
            if t < t0:
                return I4, False
            u = (t - t0) / (t1 - t0)
            if u < 1:
                off = (1 - eoc(u)) * np.array([-1.0, 0.25, 0.0])
                ang = math.radians(-110) * (1 - eob(u, 1.2))
            else:
                off = np.zeros(3)
                ang = math.radians(4) * math.exp(-(t - t1) / 0.12) * math.sin(2 * math.pi * (t - t1) / 0.3)
            return chair_off(k, t) @ T(*off) @ about(cc, R('z', ang)), True
        tl.custom(f'chair{k}', chair)
        ev(t1, f'chair{k}', 0.6, 'roll')
        ev(t1 + 0.02, f'chair{k}_b', 0.35, ('pip', 'tick', 'pip', 'tick')[k])
    for j in range(2):
        t2 = 18.90 + 0.18 * j
        slide(f'wsh{j}', t2 - 0.16, t2, (-0.45, 0, 0), 1.0, 0.5, 'clack')
    from_camera('wbk0', 19.30, 19.50, cam_pos(19.4), 0.35, 0.5, 'riffle')
    from_camera('wbk1', 19.60, 19.80, cam_pos(19.7), 0.35, 0.5, 'riffle')
    for k in range(4):
        t1 = 20.05 + 0.17 * k
        drop(f'wbx{k}', t1 - 0.16, t1, 0.30, 0.08, 0.45, ('tick', 'pip', 'tick', 'boing')[k])
    for k in range(4):
        t1 = 21.25 + 0.12 * k
        drop(f'dlamp{k}', t1 - 0.14, t1, 0.30, 0.05, 0.40, 'tink')
        appear(f'dlamp{k}_on', LAMP_T + 0.2 * k)
        drop(f'dcup{k}', t1 + 0.32, t1 + 0.44, 0.22, 0.08, 0.3, 'clink')
        drop(f'dnote{k}', t1 + 0.50, t1 + 0.60, 0.18, 0.04, 0.25, 'tick')
        ev(LAMP_T + 0.2 * k, f'lamp{k}_on', 0.45, 'bip' if k < 3 else 'chime')
    drop('apple0', 22.75, 22.88, 0.25, 0.14, 0.3, 'boing')
    SPANS['lamp'] = LAMP_T

    # ================= S10-S11 (23.3-28.45): the lockers arrive, open in sequence, fill, shut
    lk = slide('lk', LK_ARR - 0.30, LK_ARR, (0.75, 0, 0), 0.8, 0.95, 'deep')
    for k in range(4):
        hp = np.array([JD + 0.012, LOCK_HINGE[k], 0.0])
        o_, c_ = LK_OPEN + 0.28 * k, LK_SHUT + 0.12 * k
        reopen = CLAIM[3] + 0.40 if k == 3 else None

        def door(t, hp=hp, o_=o_, c_=c_, reopen=reopen):
            M0, v = lk(t)
            ang = math.radians(90)
            a = 0.0
            if t >= o_:
                a = ang * eob(c01((t - o_) / 0.32), 1.0)
            if t >= c_:
                u = c01((t - c_) / 0.22)
                a = ang * (1 - u * u)
                if u >= 1:
                    tau = t - c_ - 0.22
                    a = -ang * 0.02 * math.exp(-tau / 0.05) * abs(math.sin(math.pi * tau / 0.09))
            if reopen is not None and t >= reopen:
                a = ang * smooth(c01((t - reopen) / 0.45))
            return M0 @ about(hp, R('z', a)), v
        tl.custom(f'lkd{k}', door)
        ev(o_ + 0.08, f'lk{k}_open', 0.55, 'swish')
        ev(c_ + 0.24, f'lk{k}_shut', 0.8, 'thud')
        ride(f'lkb{k}', drop(f'lkb{k}', LK_ARR + 0.15 + 0.10 * k, LK_ARR + 0.29 + 0.10 * k, 0.25, 0.06, 0.4, 'tick'), lambda t: lk(t)[0])
        t1 = o_ + 0.24
        hs = slide(f'lkh{k}', t1 - 0.22, t1, (0.65, 0.0, 0.0), 1.0, 0.5, 'zip')
        ride(f'lkf{k}', from_camera(f'lkf{k}', t1 + 0.08, t1 + 0.24, cam_pos(t1 + 0.16), 0.30, 0.4, 'tick'), lambda t: lk(t)[0])
        ride(f'lks{k}', drop(f'lks{k}', t1 + 0.14, t1 + 0.28, 0.25, 0.06, 0.35, 'pip'), lambda t: lk(t)[0])
        ev(t1 + 0.05, f'lkh{k}_note', 0.5, 'pluck_step'); tl.events[-1]['note'] = k
    SPANS['lk'] = (LK_OPEN, LK_SHUT + 0.6)

    # ================= S12 (28.7-31.0): both low beds' drawers slide out packed and shut
    for side in 'we':
        base_lb = tl.anims[f'{side}lb']
        for k in range(2):
            o = LB_DR[0] + (0 if side == 'w' else 0.36) + 0.18 * k
            c = LB_DR[1] + (0 if side == 'w' else 0.12) + 0.10 * k
            df = drawer_fn(o, c, (0, -0.55, 0), out=0.30)
            tl.custom(f'{side}ld{k}', lambda t, df=df, b=base_lb: (b(t)[0] @ df(t), b(t)[1]))
            tl.custom(f'{side}lc{k}', lambda t, df=df, b=base_lb: (b(t)[0] @ df(t), b(t)[1]))
            ev(o + 0.10, f'{side}ld{k}_open', 0.55, 'swish')
            ev(o + 0.34, f'{side}ld{k}_pop', 0.35, 'pip')
            ev(c + 0.22, f'{side}ld{k}_shut', 0.75, 'thud')
    SPANS['lbd'] = (LB_DR[0], LB_DR[1] + 0.6)
    drop('ball_rug', 30.45, 30.70, 0.60, 0.30, 0.5, 'boing')
    ev(30.90, 'ball_b2', 0.35, 'boing')

    # ================= the kids
    people(tl)
    ev(FINAL_T + 0.05, 'final', 0.5, 'chime2')
    for nm in os.environ.get('FK_HIDE', '').split(','):
        if nm:
            tl.custom(nm, lambda t: (I4, False))
    return tl


def chair_off(k, t):
    """Boy 2's chair (seat 1) slides out for him and back in with him."""
    if k != 3:
        return I4
    t0 = CLAIM[2]
    out = smooth(c01((t - t0) / 0.25)) * (1 - smooth(c01((t - t0 - 0.85) / 0.30)))
    return T(-0.22 * out, 0, 0)


def blind_state(i, t):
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


# ------------------------------------------------------------------------------------------- the kids
def relaxed(ph_=0.0, turn=0.0, arms=0):
    """A natural standing pose: weight on one leg, soft arms, the head turned a little."""
    q = dict(fg.POSES['stand'])
    q.update(hip_l=4, knee_l=8, hip_r=-2, spine=2, spine_twist=turn * 0.3, neck=4, neck_turn=turn, sh_l_out=9, sh_r_out=9,
             elbow_l=14, elbow_r=16)
    if arms == 1:                                    # hands clasped in front
        q.update(sh_l=28, sh_r=28, sh_l_out=-8, sh_r_out=-8, elbow_l=60, elbow_r=60)
    elif arms == 2:                                  # one hand on the hip
        q.update(sh_r_out=40, elbow_r=95, sh_r=-10)
    return q


def startle(turn):
    """Stepping back and looking up at the frame that just landed."""
    q = relaxed(turn=turn)
    q.update(hip_r=-16, knee_r=12, hip_l=8, knee_l=6, spine=-6, neck=-22, neck_turn=turn, sh_l=24, sh_r=24, sh_l_out=20,
             sh_r_out=20, elbow_l=48, elbow_r=52)
    return q


HOOK_TURN = dict(b1=-40.0, g1=-46.0, b2=-50.0, g2=-56.0)
HOOK_REACT = dict(b1=0.32, g1=0.38, b2=0.36, g2=0.44)
HOOK_ARMS = dict(b1=0, g1=1, b2=2, g2=0)
HOOK_PRE = dict(b1=18.0, g1=-14.0, b2=12.0, g2=-20.0)     # frame 1: looking around (at each other, the room)

# final spots
B1_SIT = (0.42, HB_Y0 + 0.16, 180.0)
G1_SIT = (2.64, LB_Y0 + 0.15, 180.0)
B2_SIT = (CHAIR_X - 0.02, SEATS[3], 90.0)
G2_AT = (0.92, LOCK[3][0] - 0.16, -62.0)


def hook_pose(k):
    t0 = HOOK_REACT[k]
    a, b = relaxed(turn=HOOK_PRE[k], arms=HOOK_ARMS[k]), startle(HOOK_TURN[k])
    c = relaxed(turn=HOOK_TURN[k] * 0.8, arms=HOOK_ARMS[k])
    c['neck'] = -12
    return fg.track([(0.0, a), (t0, a), (t0 + 0.30, b), (t0 + 0.75, c), (3.0, c)])


def hook_at(k):
    x, y, yaw = HOOK_AT[k]
    t0 = HOOK_REACT[k]

    def f(t):
        u = smooth(c01((t - t0) / 0.35))
        return (x + 0.10 * u, y - 0.10 * u, yaw + 28.0 * u)
    return f


def kids_rest(tl):
    show = REST_KIDS
    for k, fig in KIDS.items():
        pose, M = final_state(k, 39.0)
        fig.animate(tl, pose=pose, M=M, visible=show)


def final_state(k, t):
    """(pose, pelvis M) of kid k once in their spot."""
    if k == 'b1':
        if t >= FINAL_T - 0.1:                                             # final wide: knees up on his bed, waving
            q = dict(fg.POSES['sit_knees'], sh_l=40, sh_l_out=12, elbow_l=70, sh_r=20, sh_r_out=78, sh_r_rot=85,
                     elbow_r=105 + 18 * math.sin(2 * math.pi * 2.2 * t), neck=4, neck_turn=40, spine=8)
            return q, KIDS['b1'].root(q, (0.46, 3.78, 90.0), seat=MAT_HB + 0.02)
        q = b1_sit_pose(t)
        return q, KIDS['b1'].root(q, B1_SIT, floor=ST_Z[3], seat=MAT_HB)
    if k == 'g1':
        return g1_lie(t)
    if k == 'b2':
        q = b2_desk_pose(t)
        return q, chair_off(3, t) @ KIDS['b2'].root(q, B2_SIT, seat=0.415)
    q = g2_look_pose(t)
    return q, KIDS['g2'].root(q, G2_AT)


def b1_sit_pose(t):
    q = KIDS['b1'].sit_pose(MAT_HB - ST_Z[3])
    q.update(sh_l=18, sh_r=18, sh_l_out=14, sh_r_out=14, elbow_l=26, elbow_r=26, spine=4, neck=6, neck_turn=-22)
    q['knee_l'] += 6 * math.sin(2 * math.pi * 0.9 * t)                      # a swinging foot
    q['knee_r'] += 6 * math.sin(2 * math.pi * 0.9 * t + 2.0)
    return q


LIE = dict(fg.POSES['stand'], sh_l=150, sh_r=150, sh_l_out=40, sh_r_out=40, elbow_l=40, elbow_r=40, neck=-8, neck_turn=-20)


def g1_lie(t, u=1.0):
    """Girl 1 sits on the blush bed's edge (facing the room) and flops back across it, legs over the edge."""
    fig = KIDS['g1']
    sitq = fig.sit_pose(MAT_LB)
    sitq.update(sh_l=18, sh_r=18, sh_l_out=10, sh_r_out=10, elbow_l=30, elbow_r=30, neck=4)
    lieq = dict(sitq, sh_l=38, sh_l_out=18, elbow_l=96, sh_r=150, sh_r_out=28, elbow_r=118, neck=-10, neck_turn=-18, spine=-4)   # one hand on her tummy, one by her head
    lieq['hip_l'] = lieq['hip_r'] = sitq['hip_l'] - 66
    lieq['knee_l'], lieq['knee_r'] = sitq['knee_l'] + 22, sitq['knee_r'] + 14
    q = fg.lerp_pose(sitq, lieq, u)
    if u >= 1:
        q['knee_l'] += 8 * max(0.0, math.sin(2 * math.pi * 1.1 * t))
        q['knee_r'] += 8 * max(0.0, math.sin(2 * math.pi * 1.1 * t + 2.4))
    Ms = fig.root(sitq, G1_SIT, seat=MAT_LB + 0.02)
    hip = Ms[:3, 3]
    # flop: tip back about the hip axis (the bed edge), so the torso falls onto the mattress (toward +y)
    a = math.radians(78) * u
    return q, about(hip, R('x', -a)) @ Ms


def b2_desk_pose(t):
    q = dict(fg.POSES['sit_desk'])
    w = math.sin(2 * math.pi * (t * 2.4))
    q['elbow_r'] = 64 + 6 * w
    q['neck'] = 16
    q['neck_turn'] = 30                                                      # a sliver of face toward the room (north)
    return q


def g2_look_pose(t):
    q = relaxed(turn=-18)
    q.update(sh_l=20, elbow_l=30, neck=6)
    return q


def people(tl):
    t_hook_end = ST[0][1] + 0.12
    # ---- boy 1: hook, then climbs the blue stair and sits on his bed's end
    c0 = CLAIM[0]
    steps = [(c0 + 0.30 + 0.24 * j, ST_Y0 + ST_TD * (j + 0.5), ST_Z[j]) for j in range(4)]
    sx = (0.80, 0.62, 0.50, 0.45)                                             # tread x: a diagonal climb from the aisle
    path_t = [c0 + 0.0, c0 + 0.30] + [s[0] + 0.24 for s in steps]
    su, sm = fg.pose_of('step_up'), fg.mirror('step_up')
    for q in (su, sm):
        q['sh_l'], q['sh_r'], q['elbow_l'], q['elbow_r'] = 30, 30, 34, 34
    sit_t0, sit_t1 = steps[-1][0] + 0.24, steps[-1][0] + 0.62

    def b1(t):
        fig = KIDS['b1']
        if t < 5.0:
            q = hook_pose('b1')(t)
            return q, fig.root(q, hook_at('b1')(t))
        if t < c0 + 0.30:                                                     # a step toward the stair foot
            u = c01((t - c0) / 0.30)
            q = fg.walk_pose(0.5 * u, amount=math.sin(math.pi * u))
            e = smooth(u)
            return q, fig.root(q, (1.22 - 0.12 * e, 1.62 + 0.20 * e, -40 + 10 * e))
        for j in range(4):
            ta, tb = steps[j][0], steps[j][0] + 0.24
            if t < tb or j == 3 and t < sit_t0:
                u = c01((t - ta) / 0.24)
                z0 = ST_Z[j - 1] if j > 0 else 0.0
                y0 = steps[j - 1][1] if j > 0 else 1.82
                y = y0 + (steps[j][1] - y0) * smooth(u)
                fl = z0 + (ST_Z[j] - z0) * smooth(c01((u - 0.15) / 0.6))
                q = fg.lerp_pose('stand', su if j % 2 == 0 else sm, math.sin(math.pi * u))
                xa_ = sx[j - 1] if j > 0 else 1.10
                x = xa_ + (sx[j] - xa_) * smooth(u)
                yaw = -30.0 + 22.0 * smooth(c01((t - steps[0][0]) / 0.70))
                return q, fig.root(q, (x, y, yaw), floor=fl)
        if t < sit_t1:                                                        # turn round and sit on the bed's end
            u = smooth(c01((t - sit_t0) / (sit_t1 - sit_t0)))
            qs = b1_sit_pose(t)
            q = fg.lerp_pose('stand', qs, u)
            Ma = fig.root(fg.pose_of('stand'), (sx[-1], steps[-1][1], -8.0), floor=ST_Z[3])
            Mb = fig.root(qs, B1_SIT, floor=ST_Z[3], seat=MAT_HB)
            p_ = Ma[:3, 3] + (Mb[:3, 3] - Ma[:3, 3]) * u
            return q, T(*p_) @ R('z', -math.radians(-8.0 + 188.0 * u))
        return final_state('b1', t)

    # ---- girl 1: hook, then sits on her blush bed and flops back
    c1 = CLAIM[1]

    def g1(t):
        fig = KIDS['g1']
        if t < 5.0:
            q = hook_pose('g1')(t)
            return q, fig.root(q, hook_at('g1')(t))
        if t < c1 + 0.20:
            q = relaxed(turn=-20)
            return q, fig.root(q, (G1_SIT[0] + 0.02, G1_SIT[1] - 0.30, 180.0))
        if t < c1 + 0.55:                                                     # sits down on the edge
            u = smooth(c01((t - c1 - 0.20) / 0.35))
            q0 = relaxed(turn=-20)
            qs, Ms = g1_lie(t, 0.0)
            M0 = fig.root(q0, (G1_SIT[0] + 0.02, G1_SIT[1] - 0.30, 180.0))
            p_ = M0[:3, 3] + (Ms[:3, 3] - M0[:3, 3]) * u
            return fg.lerp_pose(q0, qs, u), T(*p_) @ R('z', math.pi)
        u = c01((t - c1 - 0.62) / 0.32)
        e = u * u if u < 1 else 1.0                                           # falls back (gravity), with a little bounce
        q, M = g1_lie(t, e)
        if u >= 1:
            tau = t - c1 - 0.94
            M = T(0, 0, 0.025 * math.exp(-tau / 0.10) * abs(math.sin(math.pi * tau / 0.16))) @ M
        return q, M

    # ---- boy 2: hook, then walks to his chair and sits
    c2 = CLAIM[2]

    def b2(t):
        fig = KIDS['b2']
        if t < 5.0:
            q = hook_pose('b2')(t)
            return q, fig.root(q, hook_at('b2')(t))
        if t < c2 + 0.40:
            u = c01((t - c2) / 0.40)
            q = fg.walk_pose(1.0 * u, amount=math.sin(math.pi * u))
            e = smooth(u)
            return q, fig.root(q, (2.35 + 0.37 * e, SEATS[3] - 0.70 + 0.32 * e, 30 + 60 * e))
        if t < c2 + 0.80:
            u = smooth(c01((t - c2 - 0.40) / 0.40))
            qs = b2_desk_pose(t)
            q = fg.lerp_pose('stand', qs, u)
            Ma = fig.root(fg.pose_of('stand'), (2.72, SEATS[3] - 0.38, 90.0))
            Mb = chair_off(3, t) @ fig.root(qs, B2_SIT, seat=0.415)
            return q, _lerpM(Ma, Mb, u)
        return final_state('b2', t)

    # ---- girl 2: hook, then opens her butter locker and looks in
    c3 = CLAIM[3]

    def g2(t):
        fig = KIDS['g2']
        if t < 5.0:
            q = hook_pose('g2')(t)
            return q, fig.root(q, hook_at('g2')(t))
        reach = smooth(c01((t - c3 - 0.10) / 0.30)) * (1 - smooth(c01((t - c3 - 0.75) / 0.30)))
        q = g2_look_pose(t)
        q = fg.lerp_pose(q, dict(q, sh_r=78, sh_r_out=-6, elbow_r=22, spine=8, neck=8, neck_turn=-10), reach)
        back = smooth(c01((t - c3 - 0.55) / 0.35))
        x, y, yaw = G2_AT
        return q, fig.root(q, (x + 0.06 * back, y - 0.04 * back, yaw + 10 * back))

    fns = dict(b1=b1, g1=g1, b2=b2, g2=g2)
    vis = dict(b1=lambda t: t < t_hook_end or t >= CLAIM[0] - 0.25,
               g1=lambda t: t < t_hook_end or t >= CLAIM[1] - 0.25,
               b2=lambda t: t < t_hook_end or t >= CLAIM[2] - 0.25,
               g2=lambda t: t < t_hook_end or t >= CLAIM[3] - 0.25)
    for k, fig in KIDS.items():
        f = fns[k]
        cache = {}

        def st(t, f=f, cache=cache):
            if t not in cache:
                if len(cache) > 32:
                    cache.clear()
                cache[t] = f(t)
            return cache[t]
        fig.animate(tl, pose=lambda t, st=st: st(t)[0], M=lambda t, st=st: st(t)[1], visible=vis[k])
    # sounds
    for k in HOOK_AT:
        tl.ev(HOOK_REACT[k] + 0.12, f'{k}_step', 0.22, 'pip')
    for j, s in enumerate(steps):
        tl.ev(s[0] + 0.20, f'b1_step{j}', 0.35, 'clack')
    tl.ev(sit_t1, 'b1_sit', 0.45, 'boing')
    tl.ev(c1 + 0.55, 'g1_sit', 0.4, 'tick')
    tl.ev(c1 + 0.94, 'g1_flop', 0.6, 'bwomp')
    tl.ev(c2 + 0.80, 'b2_sit', 0.45, 'tick')
    tl.ev(c2 + 1.10, 'b2_scoot', 0.45, 'roll')
    tl.ev(c3 + 0.42, 'g2_open', 0.5, 'click')
    tl.ev(c3 + 0.55, 'g2_swish', 0.45, 'swish')
    tl.ev(c3 + 0.85, 'g2_wow', 0.45, 'chime2')


def _lerpM(Ma, Mb, u):
    """Blend two rigid transforms: position linearly, rotation about z by the yaw difference."""
    ya = math.atan2(Ma[1, 0], Ma[0, 0]); yb = math.atan2(Mb[1, 0], Mb[0, 0])
    d = (yb - ya + math.pi) % (2 * math.pi) - math.pi
    p = Ma[:3, 3] + (Mb[:3, 3] - Ma[:3, 3]) * u
    return T(*p) @ R('z', ya + d * u)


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
