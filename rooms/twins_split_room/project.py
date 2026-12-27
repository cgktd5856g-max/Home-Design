"""The Twins Got Two Rooms Out of One (N4): twin brother and sister stand back to back in one bare bedroom; a storage
wall lands down the middle and the room becomes two mirrored rooms, one each, with a little hatch to pass things through.
White shell, light oak, one muted accent per twin (boy sage, girl dusty pink). 40 s, no on-screen text.

    ROOM_REST=1 python3 ../../pipeline/run.py project.py <workdir> probe 0.5,1.5,...   # finished room, station start poses
    ROOM_REST=1 ROOM_END=1 ...                                                         # station end poses
    python3 ../../pipeline/run.py project.py <workdir> preview                         # code-renderer preview with music
    /root/bpyenv/bin/python ../../pipeline/blender_render.py project.py <outdir> --size 720x1280 ...

Units: metres. x = east, y = north, z = up. Room x 0..W (4.0), y 0..D (3.6), H 2.8. The door is in the south wall.
The divider (storage wall) runs x DX0..DX1 (1.70..2.30), y DY0..D (0.90..3.60), in three modules (south to north).
Its west face is the boy's: open shelves with the hatch (M0) and two oak-door wardrobes (M1, M2). Its east face is the
girl's: open shelves with the hatch (M0), bookshelves (M1) and ten cubbies with pink bins (M2).
Each half has a bed with two drawers under its window, a desk on the outer wall, shelves and a round rug. The girl's
half is built from the boy's code in west coordinates and mirrored (x -> W - x) with her own colours and objects.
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

W, D, H = 4.0, 3.6, 2.8
FPS = 25
DUR = 24.0 if REST else 38.0
BPM = 120.0
CAPTIONS = []                                    # no on-screen text

# divider
DX0, DX1, DXB = 1.70, 2.30, 2.04                 # west face, east face, back panel x (2.04..2.06)
DY0 = 0.90
MODS = [(0.900, 1.780), (1.782, 2.690), (2.692, 3.598)]
MTOP = 2.76
HY0, HY1, HZ0, HZ1 = 1.16, 1.52, 0.84, 1.20      # the hatch through M0
RAIL = (1.95, 2.05)
# one half, in west coordinates (the girl's half is mirrored)
BX0, BX1, BY0, BY1 = 0.02, 0.94, 1.62, 3.58      # bed
BZ, MATZ = 0.34, 0.50                            # bed deck top, mattress top
BDY = ((1.645, 2.585), (2.615, 3.555))           # drawer fronts (y)
WX0, WX1, WZ0, WZ1 = 0.35, 1.35, 0.95, 2.35      # window opening
DKX, DKY0, DKY1, DKZ = 0.52, 0.20, 1.20, 0.62    # desk
CHX, CHY = 0.80, 0.72                            # chair centre
RUG_C, RUG_R = (1.10, 1.06), 0.52
SUN_DIR = np.array([0.16, -0.72, -0.67]) / np.linalg.norm([0.16, -0.72, -0.67])
NSL = 32
SL_TOP, SL_BOT = 2.28, 1.02
SL_P = (SL_TOP - SL_BOT) / (NSL - 1)

ACC = dict(sage=dict(fab=(160, 190, 154), paint=(180, 204, 174), deep=(108, 146, 104), soft=(212, 226, 206)),
           pink=dict(fab=(230, 178, 178), paint=(236, 196, 194), deep=(196, 124, 132), soft=(244, 222, 220)))
SIDE = dict(b='sage', g='pink')


def mx(x, side):
    return x if side == 'b' else W - x


# ------------------------------------------------------------------------------------------- materials
def materials():
    mat('subfloor', tex=3, col=srgb(132, 130, 128), p=(0.06,))
    mat('floor', tex=1, col=srgb(224, 202, 170), col2=srgb(206, 182, 148), rough=0.4, f0=0.04, glossy=True, p=(0.19, 1.5))
    mat('wall', tex=3, col=srgb(245, 245, 244), p=(0.012,))
    mat('ceiling', col=srgb(250, 250, 249))
    mat('ground', col=srgb(236, 236, 234), emis=(0.80, 0.80, 0.80))
    mat('studio', col=srgb(240, 240, 238), emis=(0.55, 0.55, 0.55))
    mat('white_cab', col=srgb(245, 245, 243), rough=0.42)
    mat('white_in', col=srgb(238, 238, 236))
    mat('plinth', col=srgb(222, 222, 220))
    wood_mats('oak', srgb(218, 190, 154), seed=3.0)
    mat('marble', tex=11, col=srgb(242, 242, 240), col2=srgb(196, 198, 202), rough=0.25, f0=0.04, glossy=True, p=(0.5,))
    mat('slat', col=srgb(234, 236, 238), rough=0.35, f0=0.04, glossy=True)
    mat('alu', col=srgb(208, 210, 214), rough=0.3, metal=1)
    mat('rail', col=srgb(150, 152, 156), rough=0.35, f0=0.04, glossy=True)
    mat('mattress', tex=5, col=srgb(238, 238, 240), p=(0, 0.02))
    mat('pil_white', tex=3, col=srgb(248, 248, 247), rough=0.9, p=(0.04,))
    for k, c in ACC.items():
        mat(f'fab_{k}', tex=6, col=srgb(*c['fab']))
        mat(f'paint_{k}', col=srgb(*c['paint']), rough=0.45)
        mat(f'duv_{k}', tex=7, col=srgb(247, 247, 246), col2=srgb(*c['fab']), p=(0, 0.11))
        mat(f'pil_{k}', tex=6, col=srgb(*c['fab']))
        mat(f'toy_{k}', col=srgb(*c['deep']), rough=0.35, f0=0.04, glossy=True)
        mat(f'bin_{k}', tex=5, col=srgb(*c['fab']), p=(2, 0.012))
        mat(f'rug_{k}', tex=7, col=srgb(244, 242, 238), col2=srgb(*c['fab']), p=(1, 0.10))
    mat('bin_lav', tex=5, col=srgb(196, 182, 214), p=(2, 0.012))
    mat('bin_butter', tex=5, col=srgb(198, 210, 220), p=(2, 0.012))
    mat('plush', tex=6, col=srgb(236, 214, 190))
    mat('plush2', tex=6, col=srgb(246, 240, 234))
    mat('backdrop', tex=9, emis=(1.35, 1.35, 1.35), p=(0.0, 0.0))
    mat('bulb', col=(0, 0, 0), emis=(9.0, 8.2, 6.6))
    mat('led', col=(0, 0, 0), emis=(5.0, 4.7, 4.0))
    mat('shade', col=srgb(246, 244, 240), rough=0.8)
    mat('ceramic', col=srgb(245, 244, 241), rough=0.22, f0=0.04, glossy=True)
    mat('blackm', col=srgb(60, 60, 64), rough=0.4, f0=0.04, glossy=True)
    mat('sole', col=srgb(246, 246, 244), rough=0.6)
    mat('paper', col=srgb(250, 250, 248), rough=0.7)
    mat('globe', col=srgb(118, 168, 206), rough=0.3, f0=0.04, glossy=True)
    mat('leaf', col=srgb(70, 118, 64)); mat('leaf2', col=srgb(100, 146, 78))
    for nm, c in (('toy_red', (226, 96, 84)), ('toy_yel', (250, 204, 70)), ('toy_grn', (110, 190, 120)), ('toy_wht', (246, 244, 240)),
                  ('toy_navy', (70, 96, 150)), ('toy_blue', (120, 170, 220))):
        mat(nm, col=srgb(*c), rough=0.35, f0=0.04, glossy=True)
    mat('snack', tex=7, col=srgb(250, 214, 96), col2=srgb(240, 240, 236), p=(1, 0.05))


def kit_looks():
    """Blender look (realism kit): Poly Haven floor, oak, plaster, marble and fabrics; printed duvets and rugs."""
    if ph is None or not KIT:
        return
    ph.texture('floor', 'laminate_floor_02', rot=90, tint=srgb(224, 202, 172), tint_amount=0.75, rough=0.9)
    oak = srgb(218, 190, 154)
    for i, ax in enumerate('xyz'):
        ph.texture(f'oak_{ax}', 'oak_veneer_01', tile=0.9, tint=oak, tint_amount=0.85, grain=i, rough=0.85, normal=0.6)
    ph.texture('wall', 'white_plaster_02', tile=1.6, tint=rk.MATS[rk.MATIDX['wall']][1:4], detail=0.18, normal=0.3)
    ph.texture('marble', 'marble_01', tile=0.8, tint=srgb(242, 242, 240), tint_amount=0.6, rough=0.6, detail=0.6)
    soft = [('mattress', 'cotton_jersey', 0.15), ('pil_white', 'rough_linen', 0.2), ('plush', 'knitted_fleece', 0.12),
            ('plush2', 'knitted_fleece', 0.12)]
    for k in ACC:
        soft += [(f'fab_{k}', 'rough_linen', 0.22), (f'pil_{k}', 'rough_linen', 0.2)]
    for m, tex, tile in soft:
        ph.texture(m, tex, tile=tile, tint=rk.MATS[rk.MATIDX[m]][1:4], detail=0.5, normal=0.8)
        ph.shade(m, sheen=0.35)
    for m_ in ('bin_lav', 'bin_butter'):
        ph.texture(m_, 'rough_linen', tile=0.2, tint=rk.MATS[rk.MATIDX[m_]][1:4], detail=0.7, normal=1.0)
    for k in ACC:
        ph.texture(f'bin_{k}', 'rough_linen', tile=0.2, tint=rk.MATS[rk.MATIDX[f'bin_{k}']][1:4], detail=0.7, normal=1.0)
    if tx is not None:
        w = (248, 248, 247)
        for k, pr in (('sage', 'check'), ('pink', 'dots')):
            c = ACC[k]
            pal = [w, c['fab'], tuple(int(0.5 * a + 0.5 * b) for a, b in zip(c['fab'], w)), c['deep']]
            ph.image(f'duv_{k}', tx.make_print(pr, 3, pal), tile=(0.34, 0.34), rough=0.9, sheen=0.35, normal_from='rough_linen')
        ph.image('rug_sage', tx.make_print('stripes', 7, [(244, 242, 236), ACC['sage']['fab'], ACC['sage']['soft'], (200, 204, 210)]),
                 tile=(0.9, 0.9), rough=0.95, sheen=0.3, normal_from='rough_linen')
        ph.image('rug_pink', tx.make_print('geo', 5, [(246, 242, 240), ACC['pink']['fab'], ACC['pink']['soft'], (236, 220, 196)]),
                 tile=(0.9, 0.9), rough=0.95, sheen=0.3, normal_from='rough_linen')


# ------------------------------------------------------------------------------------------- helpers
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
        if (sign < 0) == (along == 'x'):
            V = V[::-1]
        add(inst, grid_tris(V), m)


def plush_bunny(inst, c, m, s=1.0, yaw=0.0, nose='toy_red'):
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


def move_tmp(inst, M):
    parts = rk.INST.pop('_tmp'); rk.ORDER.remove('_tmp')
    if inst not in rk.INST:
        rk.INST[inst] = []; rk.ORDER.append(inst)
    Rm = M[:3, :3].astype(np.float32); tv = M[:3, 3].astype(np.float32)
    for P, N, mi in parts:
        rk.INST[inst].append(((P @ Rm.T + tv).astype(np.float32), (N @ Rm.T).astype(np.float32), mi))


def ball(inst, c, r, m):
    add(inst, ellipsoid(c, (r, r, r), 16), m)


def blocks(inst, x0, y0, z0, rng, n=6, ms=('toy_red', 'toy_blue', 'toy_yel', 'toy_grn', 'toy_wht'), s=0.05):
    for k in range(n):
        cx, cy = x0 + (k % 3) * (s + 0.01) + rng.uniform(-0.004, 0.004), y0 + (k // 3) * (s + 0.01)
        add(inst, xform(rbox((0, 0, s / 2), (s, s, s), 0.006, 3), T(cx, cy, z0) @ R('z', rng.uniform(-0.2, 0.2))), ms[k % len(ms)])


def shoe(inst, x, y, z, col_m, yaw=0.0, L=0.17):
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


def scallops(inst, a0, a1, fixed, z0, z1, m, th=0.05, seg=0.22):
    """An upholstered scalloped headboard on the north wall (fixed = wall-side y; the panel grows toward -y)."""
    n = max(1, int(round((a1 - a0) / seg)))
    w = (a1 - a0) / n
    for i in range(n):
        ac = a0 + w * (i + 0.5)
        h = z1 - z0 - 0.06
        yc = fixed - th / 2
        add(inst, rbox((ac, yc, z0 + h / 2), (w - 0.006, th, h), 0.02, 3), m)
        add(inst, ellipsoid((ac, yc, z0 + h - 0.01), (w / 2 - 0.004, th / 2, 0.07), 14), m)


def mirror_pieces(names):
    """Mirror pieces x -> W - x in place (re-wound, normals flipped)."""
    for nm in names:
        out = []
        for P, N, mi in rk.INST[nm]:
            P2 = P.copy(); N2 = N.copy()
            P2[..., 0] = W - P2[..., 0]; N2[..., 0] *= -1
            out.append((P2[:, [0, 2, 1]].astype(np.float32), N2[:, [0, 2, 1]].astype(np.float32), mi))
        rk.INST[nm] = out


def plant(inst, cx, cy, z0, r, h, rng, n=9, pot='ceramic'):
    add(inst, lathe([(0, z0), (r * 0.8, z0), (r, z0 + h), (r * 1.06, z0 + h + 0.006), (0, z0 + h + 0.006)], 20, (cx, cy)), pot)
    for k in range(n):
        a = 2 * math.pi * k / n + rng.uniform(-0.25, 0.25)
        lean = rng.uniform(0.3, 0.8)
        L = rng.uniform(0.07, 0.13) * (r / 0.05)
        c = np.array([cx + math.cos(a) * L * 0.4 * lean, cy + math.sin(a) * L * 0.4 * lean, z0 + h + L * 0.55])
        add(inst, xform(ellipsoid(c, (0.016, 0.016, L * 0.55), 7), about(c, R('z', a) @ R('x', lean * 0.6))), 'leaf' if k % 2 else 'leaf2')


# ------------------------------------------------------------------------------------------- shell
def window_west(r, x0, x1):
    """A window opening in the north wall between x0 and x1 (west coords given directly), with a marble sill."""
    add(r, box(x0, D, -0.25, x1, D + 0.3, WZ0 - 0.03), 'wall')
    add(r, box(x0, D, WZ1, x1, D + 0.3, H + 0.12), 'wall')
    add(r, box(x0 - 0.03, D - 0.05, WZ0 - 0.03, x1 + 0.03, D + 0.3, WZ0), 'marble')
    fy0, fy1 = D + 0.16, D + 0.21
    xm = (x0 + x1) / 2
    for b in (box(x0, fy0, WZ0, x0 + 0.05, fy1, WZ1), box(x1 - 0.05, fy0, WZ0, x1, fy1, WZ1),
              box(x0 + 0.05, fy0, WZ1 - 0.05, x1 - 0.05, fy1, WZ1), box(x0 + 0.05, fy0, WZ0, x1 - 0.05, fy1, WZ0 + 0.05),
              box(xm - 0.022, fy0, WZ0 + 0.05, xm + 0.022, fy1, WZ1 - 0.05)):
        add(r, b, 'white_cab')
    for b in (box(x0, D, WZ0, x0 + 0.008, fy0, WZ1), box(x1 - 0.008, D, WZ0, x1, fy0, WZ1),
              box(x0 + 0.008, D, WZ1 - 0.008, x1 - 0.008, fy0, WZ1)):
        add(r, b, 'white_in')
    # blinds (static, tilted open: slatted sun)
    xa, xb = x0 + 0.012, x1 - 0.012
    yb = D + 0.045
    add(r, rbox(((xa + xb) / 2, yb, WZ1 - 0.03), (xb - xa, 0.05, 0.045), 0.006, 3), 'slat')
    for i in range(NSL):
        z = SL_TOP - i * SL_P
        add(r, xform(box(xa + 0.004, yb - 0.017, z - 0.0015, xb - 0.004, yb + 0.017, z + 0.0015), about((0, yb, z), R('x', math.radians(28)))), 'slat')
    add(r, rbox(((xa + xb) / 2, yb, SL_BOT - 0.03), (xb - xa - 0.006, 0.040, 0.014), 0.005, 3), 'slat')


def build_shell():
    r = 'room'
    add(r, box(-0.3, -0.3, -0.25, W + 0.3, D + 0.3, -0.012), 'subfloor')
    add('ceil', box(-0.3, -0.3, H, W + 0.3, D + 0.3, H + 0.12), 'ceiling')
    add('ground', box(-25, -25, -0.32, 25, 25, -0.27), 'ground')
    add(r, box(-0.3, -0.3, -0.25, 0, D + 0.3, H + 0.12), 'wall')                                   # west
    add(r, box(W, -0.3, -0.25, W + 0.3, D + 0.3, H + 0.12), 'wall')                                # east
    # south wall with the door (x 1.55..2.45), hidden whenever the camera is outside the room
    add('swall', box(0, -0.3, -0.25, 1.55, 0, H + 0.12), 'wall')
    add('swall', box(2.45, -0.3, -0.25, W, 0, H + 0.12), 'wall')
    add('swall', box(1.55, -0.3, 2.10, 2.45, 0, H + 0.12), 'wall')
    add('swall', box(1.55, -0.3, -0.25, 2.45, -0.06, 2.10), 'wall')          # the door leaf's backing (closed door)
    add('swall', box(1.60, -0.05, 0.0, 2.40, -0.012, 2.06), 'white_cab')       # door leaf, set 12 mm into the opening
    add('swall', box(2.28, -0.012, 1.00, 2.34, 0.0, 1.03), 'oak_x')             # handle
    add('studio', box(-3.5, -4.5, -0.27, W + 3.5, -4.45, H + 3.0), 'studio')
    add('studio', box(-6.0, -6.0, 6.5, W + 6.0, D + 6.0, 6.55), 'studio')             # pale sky over the open-ceiling shots
    add('studio', box(-0.3, D + 0.32, H + 0.12, W + 0.3, D + 0.37, 6.5), 'studio')     # pale panel above the back wall (no sky band)
    # north wall: two windows (west for the boy, east for the girl)
    gx = [(WX0, WX1), (W - WX1, W - WX0)]
    add(r, box(0, D, -0.25, gx[0][0], D + 0.3, H + 0.12), 'wall')
    add(r, box(gx[0][1], D, -0.25, gx[1][0], D + 0.3, H + 0.12), 'wall')
    add(r, box(gx[1][1], D, -0.25, W, D + 0.3, H + 0.12), 'wall')
    for a, b in gx:
        window_west(r, a, b)
    add('backdrop', box(-10, D + 4.0, -5, 14, D + 4.05, 9), 'backdrop')
    add(r, box(0, -0.3, -0.012, W, D, 0.0), 'floor')
    for xc in (0.85, W - 0.85):
        add('ceil', lathe(rprof(0.20, H - 0.035, H, 0.012, 4), 36, (xc, 2.0)), 'ceramic')
    for x0, x1 in ((0.0, 1.55), (2.45, W)):
        add('swall', box(x0 + 0.002, 0.0, 0.0, x1 - 0.002, 0.012, 0.07), 'white_cab')               # skirting


# ------------------------------------------------------------------------------------------- the divider
def build_rail():
    wood('rail', RAIL[0], DY0 + 0.004, 0.0, RAIL[1], D - 0.006, 0.02, 'oak')


def _end_panel(n, y0, y1):
    """An end panel of a module, notched over the floor rail."""
    add(n, box(DX0, y0, 0.0, RAIL[0], y1, MTOP), 'white_cab')
    add(n, box(RAIL[1], y0, 0.0, DX1, y1, MTOP), 'white_cab')
    add(n, box(RAIL[0], y0, 0.02, RAIL[1], y1, MTOP), 'white_cab')


def build_module(k):
    y0, y1 = MODS[k]
    n = f'mod{k}'
    ya, yb = y0 + 0.02, y1 - 0.02
    _end_panel(n, y0, ya)
    _end_panel(n, yb, y1)
    wood(n, DX0, ya, MTOP - 0.02, DX1, yb, MTOP, 'oak')                                   # top (oak, so the wall reads from above)
    add(n, box(DX0 + 0.03, ya, 0.0, RAIL[0], yb, 0.08), 'plinth')                          # plinth, notched over the rail
    add(n, box(RAIL[1], ya, 0.0, DX1 - 0.03, yb, 0.08), 'plinth')
    add(n, box(RAIL[0], ya, 0.02, RAIL[1], yb, 0.08), 'plinth')
    add(n, box(DX0, ya, 0.08, DX1, yb, 0.10), 'white_in')                                  # bottom deck
    if k == 0:                                                                             # back panel around the hatch
        add(n, box(DXB, ya, 0.10, DXB + 0.02, yb, HZ0 - 0.02), 'white_in')
        add(n, box(DXB, ya, HZ1 + 0.02, DXB + 0.02, yb, MTOP - 0.02), 'white_in')
        add(n, box(DXB, ya, HZ0 - 0.02, DXB + 0.02, HY0 - 0.02, HZ1 + 0.02), 'white_in')
        add(n, box(DXB, HY1 + 0.02, HZ0 - 0.02, DXB + 0.02, yb, HZ1 + 0.02), 'white_in')
        # the hatch: an oak-lined tunnel through the wall
        wood(n, DX0, HY0, HZ0 - 0.02, DX1, HY1, HZ0, 'oak')
        add(n, box(DX0, HY0, HZ1, DX1, HY1, HZ1 + 0.02), 'white_cab')
        add(n, box(DX0, HY0 - 0.02, HZ0 - 0.02, DX1, HY0, HZ1 + 0.02), 'white_cab')
        add(n, box(DX0, HY1, HZ0 - 0.02, DX1, HY1 + 0.02, HZ1 + 0.02), 'white_cab')
        for xa, xb in ((DX0, DXB), (DXB + 0.02, DX1)):
            add(n, box(xa, ya, 0.48, xb, yb, 0.50), 'white_in')                            # low shelf
            add(n, box(xa, ya, HZ0 - 0.02, xb, HY0 - 0.02, HZ0), 'white_in')               # hatch row (side cubbies)
            add(n, box(xa, HY1 + 0.02, HZ0 - 0.02, xb, yb, HZ0), 'white_in')
            add(n, box(xa, ya, HZ1, xb, HY0 - 0.02, HZ1 + 0.02), 'white_in')
            add(n, box(xa, HY1 + 0.02, HZ1, xb, yb, HZ1 + 0.02), 'white_in')
            add(n, box(xa, ya, 1.70, xb, yb, 1.72), 'white_in')
            add(n, box(xa, ya, 2.22, xb, yb, 2.24), 'white_in')
        return
    add(n, box(DXB, ya, 0.10, DXB + 0.02, yb, MTOP - 0.02), 'white_in')                    # back panel
    if k == 1:                                                                             # west: wardrobe; east: bookshelves
        add(n, box(DX0, ya, 0.92, DXB, yb, 0.94), 'white_in')
        add(n, box(DX0, ya, 1.64, DXB, yb, 1.66), 'white_in')
        add(n, box(DX0, ya, 2.18, DXB, yb, 2.20), 'white_in')
        add(n, tube([(1.87, ya + 0.01, 1.52), (1.87, yb - 0.01, 1.52)], 0.011, 12), 'alu')
        for z in BOOK_Z[1:]:
            add(n, box(DXB + 0.02, ya, z - 0.02, DX1, yb, z), 'white_in')
    else:                                                                                  # west: shelves; east: cubbies
        for z in (0.52, 0.94, 1.36, 1.78, 2.20):
            add(n, box(DX0, ya, z, DXB, yb, z + 0.02), 'white_in')
        ym = (y0 + y1) / 2
        zs = [0.10] + CUB_Z + [MTOP - 0.02]
        for j, z in enumerate(CUB_Z):
            add(n, box(DXB + 0.02, ya, z - 0.02, DX1, yb, z), 'white_in')
        for j in range(len(zs) - 1):
            za = zs[j] if j == 0 else zs[j]
            zb = zs[j + 1] - 0.02 if j + 1 < len(zs) - 1 else zs[j + 1]
            add(n, box(DXB + 0.02, ym - 0.01, za, DX1 - 0.004, ym + 0.01, zb), 'white_in')


BOOK_Z = [0.10, 0.48, 0.86, 1.24, 1.62, 2.00, 2.38]           # M1 east shelves (tops), the first is the deck
CUB_Z = [0.63, 1.16, 1.69, 2.22]                               # M2 east cubby shelves (tops)


CAP_Y0 = 0.72


def build_cap(rng):
    """An open oak end-cap on the divider's south end, facing the door: three shelves with books, two baskets
    (one sage, one pink) and a plant."""
    n = 'cap'
    y0, y1 = CAP_Y0, DY0 - 0.002
    add(n, box(DX0, y0, 0.0, DX0 + 0.02, y1, MTOP - 0.30), 'white_cab')
    add(n, box(DX1 - 0.02, y0, 0.0, DX1, y1, MTOP - 0.30), 'white_cab')
    add(n, box(DX0 + 0.02, y0, 0.0, DX1 - 0.02, y1, 0.06), 'plinth')
    for z in (0.62, 1.18, 1.74, MTOP - 0.32):
        wood(n, DX0 + 0.02, y0, z - 0.024, DX1 - 0.02, y1, z, 'oak')
    c = 'capc'
    add(c, rbox((1.86, (y0 + y1) / 2, 0.06 + 0.15), (0.26, 0.16, 0.30), 0.02, 3), 'bin_sage')
    add(c, rbox((2.14, (y0 + y1) / 2, 0.06 + 0.15), (0.26, 0.16, 0.30), 0.02, 3), 'bin_pink')
    kp.books('_tmp', DX0 + 0.03, y0 + 0.005, 0.62, 16, rng, along='x', depth=0.16, h=(0.18, 0.27))
    move_tmp(c, np.eye(4))
    plant(c, 1.84, (y0 + y1) / 2, 1.18, 0.055, 0.10, rng)
    ball(c, (2.16, (y0 + y1) / 2, 1.18 + 0.07), 0.07, 'globe')
    kp.boxed(c, (2.10, (y0 + y1) / 2, 1.74), (0.30, 0.16, 0.22), print_='stripes', palette=[(250, 250, 248), ACC['sage']['fab'], ACC['pink']['fab']],
             seed=71, yaw=0)
    kp.books('_tmp', DX0 + 0.03, y0 + 0.005, 1.74, 7, rng, along='x', depth=0.15, h=(0.18, 0.26))
    move_tmp(c, np.eye(4))
    plush_bear(c, (1.86, (y0 + y1) / 2, 2.02), 'plush', 1.0, yaw=0)
    add(c, rbox((1.86, (y0 + y1) / 2, MTOP - 0.30 + 0.12), (0.26, 0.16, 0.24), 0.02, 3), 'bin_sage')
    add(c, rbox((2.14, (y0 + y1) / 2, MTOP - 0.30 + 0.12), (0.26, 0.16, 0.24), 0.02, 3), 'bin_pink')


def build_wardrobe_doors():
    for k in (1, 2):
        y0, y1 = MODS[k]
        ym = (y0 + y1) / 2
        for s, (a, b) in (('a', (y0 + 0.004, ym - 0.002)), ('b', (ym + 0.002, y1 - 0.004))):
            n = f'wd{k}{s}'
            wood(n, 1.676, a, 0.104, 1.696, b, MTOP - 0.004, 'oak')
            hy = b - 0.05 if s == 'a' else a + 0.05
            add(n, box(1.664, hy - 0.008, 1.05, 1.676, hy + 0.008, 1.35), 'white_cab')       # slim pull


def build_hatch_doors():
    for side, x0, x1, m in (('w', 1.678, 1.698, 'paint_sage'), ('e', 2.302, 2.322, 'paint_pink')):
        n = f'hd{side}'
        add(n, box(x0, HY0 + 0.004, HZ0 - 0.016, x1, HY1 - 0.004, HZ1 + 0.016), m)
        xo = x0 - 0.010 if side == 'w' else x1
        add(n, ellipsoid((xo + 0.005, (HY0 + HY1) / 2, HZ0 + 0.03), (0.010, 0.022, 0.012), 10), 'oak_x')


def build_divider_storage(rng):
    """Contents of both faces. West (boy): M0 sage bins and books, M1 hanging tees and folded stacks, M2 folded
    stacks and boxes. East (girl): M0 pink bins and books, M1 books on six shelves, M2 ten pink bins with toys."""
    sg, pk = ACC['sage'], ACC['pink']
    fam_b = [sg['deep'], (248, 248, 246), sg['fab'], (92, 108, 140), (200, 204, 210), sg['soft'], (226, 210, 180)]
    fam_g = [pk['deep'], (248, 248, 246), pk['fab'], (176, 160, 196), (244, 230, 200), pk['soft'], (150, 184, 210)]
    # ---- west M0: two sage bins low, toys in the hatch row cubbies, books and a box above
    y0, y1 = MODS[0]
    for j, yc in enumerate((y0 + 0.23, y1 - 0.23)):
        add('w0b', rbox((1.87, yc, 0.10 + 0.17), (0.30, 0.38, 0.32), 0.02, 3), 'bin_sage')
        add('w0b', rbox((1.87, yc, 0.50 + 0.15), (0.30, 0.38, 0.28), 0.02, 3), 'bin_sage' if j else 'bin_butter')
    car('w0t', 1.86, y0 + 0.13, HZ0, 'toy_red', yaw=0)
    kp.books('_tmp', 1.71, y0 + 0.04, HZ1 + 0.02, 24, rng, along='y', depth=0.28, h=(0.20, 0.30))
    move_tmp('w0t', np.eye(4))
    ball('w0t', (1.86, y1 - 0.12, HZ0 + 0.075), 0.075, 'toy_yel')
    kp.books('_tmp', 1.71, y0 + 0.04, 1.72, 20, rng, along='y', depth=0.28, h=(0.18, 0.26))
    move_tmp('w0s', np.eye(4))
    kp.boxed('w0s', (1.87, y1 - 0.20, 1.72), (0.30, 0.30, 0.20), print_='check', palette=[(250, 250, 248), sg['fab'], sg['deep']], seed=4, yaw=90)
    kp.boxed('w0s', (1.87, y0 + 0.22, 2.24), (0.30, 0.34, 0.26), print_='geo', palette=[sg['fab'], (250, 250, 248), sg['deep']], seed=5, yaw=90)
    plush_bear('w0s', (1.86, y1 - 0.24, 2.24), 'plush', 1.1, yaw=-90)
    # ---- west M1: seven tees shoulder to shoulder on the rail, folded stacks above, shoes and a basket below
    y0, y1 = MODS[1]
    for i in range(7):
        yy = y0 + 0.08 + i * (y1 - y0 - 0.16) / 6
        kp.tee('_tmp', 0.0, 0.0, 1.52, fam_b[i % 7], axis='x', print_=(None, 'stripes', None, 'dots', None, 'stripes', None)[i],
               seed=i + 3, length=(0.44, 0.50, 0.46, 0.52, 0.42, 0.48, 0.46)[i], width=0.30)
        move_tmp('wh1', T(1.87, yy, 0.0) @ R('z', math.radians((90 + 12, 90 - 10, 90 + 14, 90 - 12, 90 + 9, 90 - 13, 90 + 10)[i])))
    for j, yc in enumerate((y0 + 0.22, y1 - 0.22)):
        kp.folded('wf1', 1.87, yc, 1.66, (0.28, 0.34, 0.040), [fam_b[(j * 3 + q) % 7] for q in range(7)], 7, rng, axis='y',
                  prints=[None, 'stripes', None, 'dots'] if j else None)
        kp.boxed('wf1', (1.87, yc, 2.20), (0.28, 0.38, 0.24), print_=('dots', 'check')[j], palette=[(250, 250, 248), sg['fab'], sg['deep']],
                 seed=10 + j, yaw=90)
    for j in range(3):
        yy = y0 + 0.14 + 0.13 * j
        shoe('ws1', 1.80, yy, 0.10, ('toy_sage', 'toy_navy', 'toy_wht')[j], yaw=-90)
        shoe('ws1', 1.95, yy + 0.02, 0.10, ('toy_sage', 'toy_navy', 'toy_wht')[j], yaw=-90)
    add('ws1', rbox((1.87, y1 - 0.22, 0.10 + 0.15), (0.30, 0.36, 0.30), 0.02, 3), 'bin_sage')
    kp.boxed('ws1', (1.87, y1 - 0.22, 0.56), (0.28, 0.34, 0.30), print_='stripes', palette=[sg['soft'], (250, 250, 248), sg['deep']], seed=13, yaw=90)
    # ---- west M2: folded stacks on four shelves, boxes on top
    y0, y1 = MODS[2]
    for s, z in enumerate((0.10, 0.54, 0.96, 1.38, 1.80)):
        for j, yc in enumerate((y0 + 0.23, y1 - 0.23)):
            n = 6 if s < 4 else 5
            kp.folded(f'wf2_{s}', 1.87, yc, z, (0.28, 0.36, 0.044), [fam_b[(s * 2 + j * 3 + q) % 7] for q in range(7)], n, rng, axis='y',
                      prints=[None, 'stripes', None] if (s + j) % 2 else None)
    for j, yc in enumerate((y0 + 0.23, y1 - 0.23)):
        kp.boxed('wb2', (1.87, yc, 2.22), (0.30, 0.38, 0.28), print_=('geo', 'dots')[j], palette=[sg['fab'], (250, 250, 248), sg['deep']],
                 seed=20 + j, yaw=90)
    # ---- east M0: pink bins, a plush bunny in the hatch row, books, a box
    flip = lambda xc: about((xc, 0, 0), R('z', math.pi))
    y0, y1 = MODS[0]
    for j, yc in enumerate((y0 + 0.23, y1 - 0.23)):
        add('e0b', rbox((2.18, yc, 0.10 + 0.17), (0.20, 0.38, 0.32), 0.02, 3), 'bin_pink')
        add('e0b', rbox((2.18, yc, 0.50 + 0.15), (0.20, 0.38, 0.28), 0.02, 3), 'bin_lav' if j else 'bin_pink')
    plush_bunny('e0t', (2.18, y0 + 0.12, HZ0), 'plush2', 0.9, yaw=90)
    kp.books('_tmp', 2.07, y0 + 0.04, HZ1 + 0.02, 24, rng, along='y', depth=0.20, h=(0.20, 0.30), pal=BOOK_PAL_G)
    move_tmp('e0t', about((2.18, (y0 + y1) / 2, 0), R('z', math.pi)))
    add('e0t', rbox((2.18, y1 - 0.12, HZ0 + 0.08), (0.16, 0.16, 0.16), 0.02, 3), 'toy_pink')
    kp.books('_tmp', 2.07, y0 + 0.04, 1.72, 22, rng, along='y', depth=0.20, h=(0.17, 0.25))
    move_tmp('e0s', about((2.18, (y0 + y1) / 2, 0), R('z', math.pi)))
    kp.boxed('e0s', (2.18, y0 + 0.22, 2.24), (0.20, 0.34, 0.24), print_='dots', palette=[(250, 250, 248), pk['fab'], pk['deep']], seed=31, yaw=90)
    plant('e0s', 2.18, y1 - 0.20, 2.24, 0.06, 0.09, rng)
    # ---- east M1: books on every shelf (each shelf its own piece, they arrive one by one), a reading lamp
    y0, y1 = MODS[1]
    for s, z in enumerate(BOOK_Z[:-1]):
        n = 21 + int(rng.integers(0, 4))
        kp.books('_tmp', 2.07, y0 + 0.04 + 0.02 * (s % 2), z, n, rng, along='y', depth=0.20, h=(0.17, 0.30), pal=BOOK_PAL_G)
        move_tmp(f'e1bk{s}', about((2.18, (y0 + y1) / 2, 0), R('z', math.pi)))
    plush_bear('e1bk6', (2.17, y0 + 0.20, BOOK_Z[-1]), 'plush2', 1.0, yaw=90)
    kp.boxed('e1bk6', (2.18, y1 - 0.25, BOOK_Z[-1]), (0.20, 0.34, 0.26), print_='geo', palette=[pk['fab'], (250, 250, 248), pk['deep']], seed=33, yaw=90)
    # ---- east M2: ten cubbies, a pink bin each, every second one a toy on top
    y0, y1 = MODS[2]
    ym = (y0 + y1) / 2
    zs = [0.10] + CUB_Z
    k = 0
    for j, z in enumerate(zs):
        for c, yc in enumerate(((y0 + 0.02 + ym - 0.01) / 2, (ym + 0.01 + y1 - 0.02) / 2)):
            m = ('bin_pink', 'bin_lav', 'bin_pink', 'bin_butter', 'bin_pink')[(j + c) % 5]
            add(f'e2b{k}', rbox((2.18, yc, z + 0.16), (0.20, 0.38, 0.32), 0.02, 3), m)
            if (j + c) % 2 == 0 and j < 4:
                if c == 0:
                    plush_bunny(f'e2b{k}', (2.17, yc, z + 0.32), 'plush', 0.8, yaw=90)
                else:
                    ball(f'e2b{k}', (2.18, yc, z + 0.32 + 0.06), 0.06, ('toy_yel', 'toy_blue', 'toy_red')[j % 3])
            k += 1
    # reading lamp on the girl's face of the divider (a wall sconce above her bed foot)
    ly = MODS[1][1] + 0.001
    add('elamp', box(DX1, ly - 0.03, 1.86, DX1 + 0.012, ly + 0.03, 2.00), 'ceramic')
    add('elamp', tube([(DX1 + 0.01, ly, 1.95), (DX1 + 0.12, ly, 2.02), (DX1 + 0.20, ly, 1.98)], 0.007, 10), 'alu')
    add('elamp', xform(lathe([(0.0, 0.0), (0.03, 0.0), (0.062, -0.09), (0.06, -0.095)], 24, (0, 0)), T(DX1 + 0.21, ly, 2.00)), 'paint_pink')
    add('elamp_on', ellipsoid((DX1 + 0.21, ly, 1.935), (0.018, 0.018, 0.018), 8), 'bulb')


BOOK_PAL_G = [(206, 150, 150), (234, 224, 204), (244, 240, 236), (176, 160, 196), (150, 184, 210), (236, 196, 160),
              (226, 178, 178), (120, 92, 140), (220, 176, 84), (156, 176, 148), (182, 74, 64), (90, 140, 140)]


# ------------------------------------------------------------------------------------------- one half (west coords)
def build_half(p, rng):
    """Bed with drawers, headboard, bedding, desk with chair and lamp, shelves with books, rug: built in west coords,
    mirrored for the girl. p = 'b' (sage) or 'g' (pink)."""
    acc = SIDE[p]
    A = ACC[acc]
    before = set(rk.ORDER)
    # --- bed base: wall-side panel, head and foot ends, a middle divider, an oak deck; two drawers face the aisle (+x)
    n = f'{p}bed'
    add(n, box(BX0, BY0, 0.0, BX0 + 0.02, BY1, BZ - 0.02), 'white_in')
    add(n, box(BX0 + 0.02, BY0, 0.0, BX1, BY0 + 0.02, BZ - 0.02), 'white_cab')
    add(n, box(BX0 + 0.02, BY1 - 0.02, 0.0, BX1, BY1, BZ - 0.02), 'white_cab')
    add(n, box(BX0 + 0.02, 2.59, 0.0, BX1, 2.61, BZ - 0.02), 'white_cab')
    add(n, box(BX0 + 0.02, BY0 + 0.02, 0.0, BX1 - 0.02, BY1 - 0.02, 0.012), 'plinth')
    wood(n, BX0, BY0, BZ - 0.02, BX1 + 0.01, BY1, BZ, 'oak')
    for k, (ya, yb) in enumerate(BDY):
        dn = f'{p}bd{k}'
        add(dn, box(BX1 + 0.002, ya, 0.04, BX1 + 0.022, yb, BZ - 0.028), f'paint_{acc}')
        add(dn, xform(tube([(0, -0.08, 0), (0, 0.08, 0)], 0.009, 10), T(BX1 + 0.034, (ya + yb) / 2, BZ - 0.10)), 'oak_y')
        for yy in ((ya + yb) / 2 - 0.08, (ya + yb) / 2 + 0.08):
            add(dn, tube([(BX1 + 0.022, yy, BZ - 0.10), (BX1 + 0.034, yy, BZ - 0.10)], 0.007, 8), 'oak_y')
        add(dn, box(0.08, ya + 0.01, 0.04, BX1 + 0.002, yb - 0.01, 0.052), 'white_in')        # tray floor
        for bb in (box(0.08, ya + 0.01, 0.052, BX1 + 0.002, ya + 0.022, BZ - 0.06), box(0.08, yb - 0.022, 0.052, BX1 + 0.002, yb - 0.01, BZ - 0.06),
                   box(0.08, ya + 0.022, 0.052, 0.092, yb - 0.022, BZ - 0.06)):
            add(dn, bb, 'white_in')
    # drawer contents
    cn = f'{p}bc0'
    ya, yb = BDY[0]
    if p == 'b':                                                                     # toys: cars, blocks, a ball, a dino-less pile
        for i, yy in enumerate(np.arange(ya + 0.10, yb - 0.08, 0.14)):
            car(cn, 0.78, yy, 0.052, ('toy_sage', 'toy_red', 'toy_yel', 'toy_navy', 'toy_blue', 'toy_grn')[i % 6], yaw=rng.uniform(-12, 12))
        for i, yy in enumerate(np.arange(ya + 0.04, yb - 0.14, 0.22)):
            blocks(cn, 0.40, yy, 0.052, rng, 6)
        ball(cn, (0.22, ya + 0.20, 0.052 + 0.08), 0.08, 'toy_red')
        ball(cn, (0.22, yb - 0.22, 0.052 + 0.07), 0.07, 'toy_sage')
        add(cn, rbox((0.24, (ya + yb) / 2, 0.052 + 0.07), (0.20, 0.20, 0.14), 0.02, 3), 'toy_yel')
    else:                                                                            # plush toys and dolls' things
        plush_bunny(cn, (0.74, ya + 0.16, 0.052), 'plush2', 1.0, yaw=95)
        plush_bear(cn, (0.74, ya + 0.46, 0.052), 'plush', 1.0, yaw=90)
        plush_bunny(cn, (0.74, ya + 0.76, 0.052), 'plush', 0.9, yaw=80, nose='toy_navy')
        for i, yy in enumerate(np.arange(ya + 0.10, yb - 0.08, 0.20)):
            ball(cn, (0.46, yy, 0.052 + 0.06), 0.06, ('toy_pink', 'toy_yel', 'toy_blue', 'toy_wht', 'toy_grn')[i % 5])
        blocks(cn, 0.16, ya + 0.08, 0.052, rng, 6, ms=('toy_pink', 'toy_wht', 'toy_yel', 'toy_blue'))
        blocks(cn, 0.16, yb - 0.24, 0.052, rng, 6, ms=('toy_pink', 'toy_wht', 'toy_yel', 'toy_blue'))
    cn = f'{p}bc1'
    ya, yb = BDY[1]
    cols = [A['deep'], (248, 248, 246), A['fab'], (200, 204, 210), A['soft'], (90, 104, 140) if p == 'b' else (176, 160, 196)]
    for i in range(3):
        for j, xc in enumerate((0.30, 0.68)):
            kp.folded('_tmp', xc, ya + 0.16 + i * 0.31, 0.052, (0.30, 0.26, 0.034), cols[i + j:] + cols[:i + j], 5, rng, axis='y',
                      prints=[None, 'stripes', None, 'dots', None] if (i + j) % 2 else None)
            move_tmp(cn, about((xc, ya + 0.16 + i * 0.31, 0), R('z', math.pi)))
    # extra toys that drop into the open drawers (on top of the packed contents)
    for k, (ya, yb) in enumerate(BDY):
        yc = (ya + yb) / 2
        if p == 'b':
            if k == 0:
                plush_bear(f'{p}bx{k}', (0.50, yc, 0.13), 'plush', 1.0, yaw=90)
            else:
                kp.boxed(f'{p}bx{k}', (0.50, yc, 0.21), (0.26, 0.20, 0.06), print_='check', palette=[(250, 250, 248), A['fab'], A['deep']], seed=81, yaw=0)
        else:
            if k == 0:
                plush_bunny(f'{p}bx{k}', (0.46, yc + 0.05, 0.12), 'plush', 1.0, yaw=90, nose='toy_pink')
            else:
                kp.boxed(f'{p}bx{k}', (0.50, yc, 0.21), (0.26, 0.20, 0.06), print_='dots', palette=[(250, 250, 248), A['fab'], A['deep']], seed=82, yaw=0)
    # --- mattress, headboard, bedding
    add(f'{p}mat', rbox(((BX0 + BX1) / 2 + 0.01, (BY0 + BY1) / 2 - 0.02, BZ + 0.08), (BX1 - BX0 - 0.04, BY1 - BY0 - 0.10, 0.16), 0.05, 5), 'mattress')
    if p == 'b':
        scallops(f'{p}hb', BX0 + 0.03, BX1 - 0.01, D - 0.002, BZ - 0.02, WZ0 - 0.06, f'fab_{acc}', th=0.05, seg=0.23)
    else:                                                                              # one soft arch
        xc, wd_, z0, z1 = (BX0 + BX1) / 2 + 0.01, BX1 - BX0 - 0.06, BZ - 0.02, WZ0 - 0.08
        add(f'{p}hb', rbox((xc, D - 0.028, (z0 + z1 - 0.12) / 2), (wd_, 0.05, z1 - z0 - 0.12), 0.022, 3), f'fab_{acc}')
        add(f'{p}hb', ellipsoid((xc, D - 0.028, z1 - 0.12), (wd_ / 2, 0.025, 0.12), 24), f'fab_{acc}')
    duvet(f'{p}duv', BX0 + 0.02, BX1 + 0.005, BY0 + 0.02, BY1 - 0.52, MATZ + 0.02, BZ + 0.03, f'duv_{acc}', 4 if p == 'b' else 9, ('s', 'e'))
    pillow(f'{p}pil', ((BX0 + BX1) / 2 + 0.02, BY1 - 0.24, MATZ + 0.11), (0.60, 0.14, 0.36), 1.22, 'pil_white')
    if p == 'b':
        pillow(f'{p}cu', (0.60, BY1 - 0.36, MATZ + 0.10), (0.34, 0.12, 0.30), 1.05, f'pil_{acc}')
        plush_bear(f'{p}pl', (0.30, BY1 - 0.50, MATZ + 0.03), 'plush', 1.1, yaw=160)
    else:
        pillow(f'{p}cu', (0.62, BY1 - 0.36, MATZ + 0.10), (0.36, 0.12, 0.30), 1.05, f'pil_{acc}')
        pillow(f'{p}cu', (0.36, BY1 - 0.38, MATZ + 0.10), (0.30, 0.10, 0.26), 1.0, 'pil_white')
        plush_bunny(f'{p}pl', (0.66, BY1 - 0.62, MATZ + 0.03), 'plush2', 1.2, yaw=200)
    # --- desk on the outer wall: an oak top, a pedestal with two drawers, a side leg panel; a chair facing the wall
    n = f'{p}desk'
    wood(n, 0.0, DKY0, DKZ - 0.03, DKX, DKY1, DKZ, 'oak')
    add(n, box(0.002, DKY0, 0.0, DKX - 0.02, DKY0 + 0.02, DKZ - 0.03), 'white_cab')
    add(n, box(0.002, DKY0 + 0.38, 0.0, DKX - 0.02, DKY0 + 0.40, DKZ - 0.03), 'white_cab')
    add(n, box(0.002, DKY0 + 0.02, 0.0, 0.022, DKY0 + 0.38, DKZ - 0.03), 'white_in')
    add(n, box(0.002, DKY1 - 0.02, 0.0, DKX - 0.02, DKY1, DKZ - 0.03), 'white_cab')
    for j, (za, zb) in enumerate(((0.02, 0.29), (0.31, DKZ - 0.04))):
        add(n, box(DKX - 0.022, DKY0 + 0.024, za, DKX - 0.002, DKY0 + 0.376, zb), f'paint_{acc}')
        add(n, box(DKX - 0.002, DKY0 + 0.15, zb - 0.05, DKX + 0.008, DKY0 + 0.25, zb - 0.036), 'oak_y')
    ch = f'{p}chair'
    cz = 0.012 if math.hypot(CHX - RUG_C[0], CHY - RUG_C[1]) < RUG_R else 0.0
    add(ch, rbox((CHX, CHY, 0.40 + cz), (0.34, 0.34, 0.05), 0.02, 3), f'fab_{acc}')
    for (dx, dy) in ((-0.14, -0.14), (0.14, -0.14), (-0.14, 0.14), (0.14, 0.14)):
        add(ch, tube([(CHX + dx * 1.08, CHY + dy * 1.08, cz), (CHX + dx, CHY + dy, 0.375 + cz)], 0.013, 8), 'oak_z')
    for dy in (-0.14, 0.14):
        add(ch, tube([(CHX + 0.15, CHY + dy, 0.375 + cz), (CHX + 0.19, CHY + dy, 0.74 + cz)], 0.012, 8), 'oak_z')
    add(ch, rbox((CHX + 0.185, CHY, 0.66 + cz), (0.03, 0.32, 0.13), 0.012, 3), 'oak_y')
    # wall shelves and books (spines face the room, +x)
    for j, z in enumerate((1.06, 1.40)):
        wood(f'{p}sh{j}', 0.0, DKY0 + 0.04, z, 0.24, DKY1 - 0.04, z + 0.024, 'oak')
    pal = None if p == 'b' else BOOK_PAL_G
    kp.books('_tmp', 0.0, DKY0 + 0.06, 1.084, 22 if p == 'b' else 16, rng, along='y', depth=0.20, h=(0.16, 0.25), pal=pal)
    move_tmp(f'{p}bk0', about((0.11, (DKY0 + DKY1) / 2, 0), R('z', math.pi)))
    kp.books('_tmp', 0.0, DKY0 + 0.06, 1.424, 8, rng, along='y', depth=0.20, h=(0.16, 0.24), pal=pal)
    move_tmp(f'{p}bk1', about((0.11, (DKY0 + DKY1) / 2, 0), R('z', math.pi)))
    if p == 'b':
        kp.boxed(f'{p}bk1', (0.12, DKY1 - 0.24, 1.424), (0.22, 0.30, 0.18), print_='check', palette=[(250, 250, 248), A['fab'], A['deep']], seed=61, yaw=90)
        car(f'{p}bk1', 0.12, DKY1 - 0.50, 1.424, 'toy_red', yaw=10)
    else:
        kp.boxed(f'{p}bk1', (0.12, DKY1 - 0.24, 1.424), (0.22, 0.30, 0.18), print_='dots', palette=[(250, 250, 248), A['fab'], A['deep']], seed=62, yaw=90)
        plush_bunny(f'{p}bk1', (0.12, DKY1 - 0.50, 1.424), 'plush', 0.8, yaw=-90)
    # desk lamp: base on the desk, arm up, shade toward the desk centre
    ln = f'{p}lamp'
    lx, ly = 0.10, DKY1 - 0.14
    add(ln, lathe(rprof(0.05, DKZ, DKZ + 0.014, 0.004, 3), 26, (lx, ly)), 'ceramic')
    add(ln, tube([(lx, ly, DKZ + 0.01), (lx + 0.02, ly, DKZ + 0.30), (lx + 0.14, ly - 0.02, DKZ + 0.36)], 0.007, 10), 'alu')
    add(ln, xform(lathe([(0.0, 0.0), (0.028, 0.0), (0.050, -0.08), (0.048, -0.085)], 24, (0, 0)), T(lx + 0.16, ly - 0.02, DKZ + 0.39)), f'paint_{acc}')
    add(f'{p}lamp_on', ellipsoid((lx + 0.16, ly - 0.02, DKZ + 0.325), (0.016, 0.016, 0.016), 8), 'bulb')
    if p == 'b':                                                                     # a globe and a pencil cup
        add(f'{p}obj', lathe(rprof(0.05, DKZ, DKZ + 0.016, 0.004, 3), 22, (0.30, DKY0 + 0.20)), 'oak_z')
        add(f'{p}obj', tube([(0.30, DKY0 + 0.20, DKZ + 0.016), (0.30, DKY0 + 0.20, DKZ + 0.06)], 0.008, 8), 'oak_z')
        ball(f'{p}obj', (0.30, DKY0 + 0.20, DKZ + 0.15), 0.09, 'globe')
        add(f'{p}obj', xform(box(-0.11, -0.08, 0, 0.11, 0.08, 0.012), T(0.30, DKY0 + 0.60, DKZ) @ R('z', 0.12)), 'paper')
    else:
        add(f'{p}obj', lathe([(0, DKZ), (0.034, DKZ), (0.036, DKZ + 0.10), (0.032, DKZ + 0.10), (0.030, DKZ + 0.01), (0, DKZ + 0.01)],
                             22, (0.22, DKY0 + 0.18)), f'paint_{acc}')
        for j, col in enumerate(('toy_red', 'toy_yel', 'toy_navy', 'toy_grn', 'toy_pink')):
            a = j * 1.25
            add(f'{p}obj', tube([(0.22 + 0.012 * math.cos(a), DKY0 + 0.18 + 0.012 * math.sin(a), DKZ + 0.02),
                                 (0.22 + 0.022 * math.cos(a), DKY0 + 0.18 + 0.022 * math.sin(a), DKZ + 0.16)], 0.004, 6), col)
        add(f'{p}obj', xform(box(-0.10, -0.075, 0, 0.10, 0.075, 0.012), T(0.30, DKY0 + 0.58, DKZ) @ R('z', -0.15)), 'paint_pink')
    # rug: a round rug in the front of the half
    add(f'{p}rug', xform(lathe(rprof(RUG_R, 0.0, 0.012, 0.004, 3), 56, (0, 0)), T(RUG_C[0], RUG_C[1], 0.0)), f'rug_{acc}')
    made = [nm for nm in rk.ORDER if nm not in before]
    if p == 'g':
        mirror_pieces(made)
    return made


# ------------------------------------------------------------------------------------------- the twins and their props
KIDS = {}
KID_LOOK = dict(
    boy=('boy', dict(top=(150, 184, 144), bottom=(84, 100, 132), shoes=(246, 246, 244), hair=(70, 48, 32), hair_style='short',
                     sleeves='short', print='stripes', skin=(234, 198, 172))),
    girl=('girl', dict(top=(232, 168, 172), bottom=(244, 240, 236), shoes=(250, 250, 250), hair=(112, 70, 42), hair_style='pony',
                       sleeves='short', print='dots', skin=(236, 200, 176))),
)
HOOK_AT = dict(boy=(1.86, 2.02, -104.0), girl=(2.14, 2.08, 106.0))


def build_props():
    """The snack packet and the paper plane, built at the origin (they ride the twins' hands or fly)."""
    kp.packet('snack', (0.0, 0.0, -0.13), size=(0.17, 0.06, 0.25), print_='stripes', palette=[(250, 214, 96), (246, 244, 236), (236, 150, 120)],
              seed=2)
    # paper plane: nose toward +x, two wings and a keel (thin triangles)
    V = 1.45 * np.array([[0.13, 0, 0.0], [-0.11, 0.075, 0.012], [-0.11, 0.0, -0.004],
                         [0.13, 0, 0.0], [-0.11, 0.0, -0.004], [-0.11, -0.075, 0.012],
                         [0.13, 0, -0.002], [-0.11, 0.0, -0.006], [-0.11, 0.0, -0.035]], float)
    for i in range(3):
        tri = V[3 * i:3 * i + 3]
        n = np.cross(tri[1] - tri[0], tri[2] - tri[0]); n /= np.linalg.norm(n)
        for sgn in (1, -1):
            t = tri if sgn > 0 else tri[::-1]
            P = (t + n * 0.0008 * sgn)[None].astype(np.float32)
            add('plane', (P, np.tile(n * sgn, (1, 3, 1)).astype(np.float32)), 'paper')


def build():
    materials()
    rng = np.random.default_rng(17)
    build_shell()
    build_rail()
    for k in range(3):
        build_module(k)
    build_wardrobe_doors()
    build_hatch_doors()
    build_cap(rng)
    build_divider_storage(rng)
    build_half('b', rng)
    build_half('g', rng)
    build_props()
    add('_t', (np.array([[[0, 0, -5.0], [0.001, 0, -5.0], [0, 0.001, -5.0]]]), np.array([[[0, 0, 1.0]] * 3])), 'wall')
    for k, (kind, lk) in KID_LOOK.items():
        KIDS[k] = fg.Person(k, kind, look=lk).build('stand', at=HOOK_AT[k])
    if ph is not None and KIT:
        kit_looks()
        ph.model('gplant', 'potted_plant_04', at=(W - 0.36, DKY0 + 0.16 + 0.0, DKZ), height=0.30, yaw=30)
        ph.model('bball', 'football', at=(1.30, 3.20, 0.0), height=0.20, yaw=20)
        ph.model('gapple', 'food_apple_01', at=(W - 0.40, DKY0 + 0.86, DKZ), height=0.075)
        ph.model('bduck', 'rubber_duck_toy', at=(0.33, DKY0 + 0.82, DKZ), height=0.08, yaw=-100)
        ph.credits(HERE)
    else:
        plant('gplant', W - 0.36, DKY0 + 0.16, DKZ, 0.045, 0.07, rng)
        ball('bball', (1.30, 3.20, 0.10), 0.10, 'toy_wht')
        ball('gapple', (W - 0.40, DKY0 + 0.86, DKZ + 0.038), 0.038, 'toy_red')
        ball('bduck', (0.33, DKY0 + 0.82, DKZ + 0.04), 0.04, 'toy_yel')


# ------------------------------------------------------------------------------------------- camera
def P(x, y, z, yaw, pitch, vf=84.0):
    return dict(pos=(x, y, z), yaw=yaw, pitch=pitch, vf=vf)


def look(x, y, z, tx_, ty, tz, vf=84.0):
    dx, dy, dz = tx_ - x, ty - y, tz - z
    return P(x, y, z, math.degrees(math.atan2(dx, dy)), math.degrees(math.atan2(dz, math.hypot(dx, dy))), vf)


def lookm(x, y, z, tx_, ty, tz, vf=84.0):
    """The same framing mirrored to the girl's (east) half."""
    return look(W - x, y, z, W - tx_, ty, tz, vf)


ST = [
    (0.00, 1.45, (look(2.00, 0.20, 0.95, 2.00, 2.40, 0.70, 80), look(2.00, 0.75, 1.25, 2.00, 2.40, 0.80, 80))),     # 0 S0 hook: M1 hangs over the twins
    (1.65, 4.90, (look(1.20, -0.30, 2.10, 2.00, 2.20, 0.80, 80), look(2.75, -0.90, 3.00, 2.00, 2.10, 0.50, 80))),    # 1 S1 the split, 3/4 slide
    (5.10, 7.40, (look(2.00, -0.80, 3.10, 2.00, 2.10, 0.20, 74), look(2.00, -0.10, 4.50, 2.00, 2.00, 0.0, 74))),      # 2 S2 crane up
    (7.60, 9.40, (look(1.55, 0.80, 1.68, 0.45, 2.70, 0.45, 78), look(1.30, 1.48, 1.35, 0.45, 2.90, 0.45, 78))),      # 3 B1 boy's bed
    (9.55, 11.35, (lookm(1.55, 0.80, 1.68, 0.45, 2.70, 0.45, 78), lookm(1.30, 1.48, 1.35, 0.45, 2.90, 0.45, 78))),   # 4 G1 girl's bed (match cut)
    (11.50, 13.20, (look(1.60, 1.30, 1.30, 0.70, 2.40, 0.15, 80), look(1.62, 2.05, 1.25, 0.70, 3.00, 0.15, 80))),    # 5 B2 bed drawers
    (13.35, 15.05, (lookm(1.60, 1.30, 1.30, 0.70, 2.40, 0.15, 80), lookm(1.62, 2.05, 1.25, 0.70, 3.00, 0.15, 80))),  # 6 G2 bed drawers (match cut)
    (15.20, 17.50, (look(0.45, 1.40, 1.50, 1.85, 1.40, 1.15, 82), look(0.45, 2.90, 1.50, 1.85, 2.95, 1.15, 82))),    # 7 B4 his face of the wall (slide)
    (17.65, 19.95, (lookm(0.45, 1.40, 1.50, 1.85, 1.40, 1.15, 82), lookm(0.45, 2.90, 1.50, 1.85, 2.95, 1.15, 82))),  # 8 G3 her face of the wall (match cut)
    (20.10, 22.60, (look(0.95, 0.22, 2.42, 0.24, 0.72, 0.66, 74), look(3.05, 0.22, 2.42, 3.76, 0.72, 0.66, 74))),  # 9 both desks: a high glide across the top of the wall
    (22.80, 25.20, (look(2.00, -2.60, 4.20, 2.00, 1.80, 0.50, 70), look(2.00, -0.30, 3.30, 2.00, 1.42, 0.75, 70))),  # 10 W1 dollhouse, pushing in on the hatch
    (25.40, 27.50, (look(1.80, -0.85, 1.40, 1.95, 1.40, 0.90, 76), look(1.90, -0.40, 1.26, 1.98, 1.40, 0.92, 76))),    # 11 H1a side-on from the front, the snack
    (27.65, 29.60, (look(2.22, -0.70, 1.20, 2.04, 1.40, 0.95, 76), look(2.10, -0.25, 1.32, 2.02, 1.40, 0.98, 76))),    # 12 H1b side-on, the plane
    (29.80, 32.20, (look(0.98, 0.60, 1.58, 0.62, 2.50, 0.55, 80), look(0.86, 0.80, 1.50, 0.58, 2.50, 0.55, 80))),    # 13 F2 the plane lands, he flops
    (32.40, 34.60, (lookm(1.50, 1.85, 1.40, 0.35, 0.65, 0.70, 78), lookm(1.42, 1.55, 1.32, 0.30, 0.60, 0.70, 78))),  # 14 F3 she sits with the snack
    (34.80, DUR, (look(1.75, 0.00, 2.30, 2.00, 2.30, 0.90, 84), look(2.15, -0.85, 3.00, 2.00, 2.30, 0.80, 84))),     # 15 FIN drifting wide, frame 1's view, glows on
]
CUTS = {4, 5, 6, 7, 8, 9, 11, 12, 13, 14, 15}    # shots entered by a hard cut (the camera would cross the divider)
CEIL_OFF = [(1.42, 7.52), (20.08, 25.38), (34.78, 99.0)]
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
        last = i == len(ST) - 1
        end = DUR if last else (ST[i + 1][0] if (i + 1) in CUTS else t1)
        if t < end or last:
            u = c01((t - t0) / (end - t0))
            s = u if last else 0.55 * u + 0.45 * (1 - (1 - u) ** 3)   # leave each swing fast, then drift
            return _pose(a, b, s)
        n0 = ST[i + 1][0]
        if t < n0:
            u = smooth((t - t1) / (n0 - t1))
            A, Bc = _pose(a, b, 1.0), _pose(*ST[i + 1][2], 0.0)
            c = lerp_cam(A, Bc, u, lift=2.0)
            c['vfov'] = A['vfov'] + (Bc['vfov'] - A['vfov']) * u
            return c
    return _pose(*ST[-1][2], 1.0)


def shot_of(t):
    for i in range(len(ST) - 1, -1, -1):
        if t >= ST[i][0] - 1e-6:
            return i
    return 0


# ------------------------------------------------------------------------------------------- lights (fixed slots)
LSKY = (10.0, 10.6, 11.6)
LSUN = (240000.0, 200000.0, 140000.0)
LFILL = (1.9, 1.88, 1.84)
LCEIL = (1.0, 1.0, 1.0)
LBOX = (7.5, 7.3, 7.0)
LLAMP = (80.0, 68.0, 50.0)
LLED = (6.0, 5.4, 4.4)
SPANS = dict(bwr=(1e9, 1e9), gcub=(1e9, 1e9), bdr=(1e9, 1e9), gdr=(1e9, 1e9), blamp=1e9, glamp=1e9, elamp=1e9, led=1e9)


def kf(L, f):
    return tuple(v * f for v in L)


def ramp(t, on, off=1e9, r=0.08):
    return c01((t - on) / r) * (1 - c01((t - off) / r))


def lights(mats4, vis):
    t = mats4['_t'][0, 3] if '_t' in mats4 else (0.0 if not REST else -1.0)
    rest = 1.0 if REST else 0.0
    Ls = []
    for x0, x1 in ((WX0, WX1), (W - WX1, W - WX0)):                                                              # 0, 1 sky
        Ls.append(rect_light((x0, D + 0.24, WZ0), (x1 - x0, 0, 0), (0, 0, WZ1 - WZ0), LSKY, always=1))
    for x0, x1 in ((WX0, WX1), (W - WX1, W - WX0)):                                                              # 2, 3 sun
        sc = np.array([(x0 + x1) / 2, D + 0.15, (WZ0 + WZ1) / 2 + 0.1]) - SUN_DIR * 3.0
        Ls.append(spot_rect(tuple(sc), tuple(SUN_DIR), 0.07, LSUN, 0.0))
    Ls.append(rect_light((0.30, 0.02, 0.35), (0, 0, 2.1), (3.40, 0, 0), LFILL))                                  # 4 front fill (+y)
    Ls.append(rect_light((0.2, 0.3, H - 0.01), (0, 3.0, 0), (3.6, 0, 0), LCEIL))                                 # 5 ceiling fill (-z)
    Ls.append(rect_light((0.30, 0.30, 0.30), (0, 3.0, 0), (0, 0, 2.0), kf(LFILL, 0.55)))                       # 6 boy half, faces +x (lights the wardrobe face)
    Ls.append(rect_light((W - 0.30, 0.30, 0.30), (0, 0, 2.0), (0, 3.0, 0), kf(LFILL, 0.55)))                   # 7 girl half, faces -x (the cubby face)
    Ls.append(rect_light((1.55, 0.30, 0.30), (0, 0, 2.0), (0, 3.0, 0), kf(LFILL, 0.45)))                       # 8 boy half, faces -x (bed side, desk)
    Ls.append(rect_light((W - 1.55, 0.30, 0.30), (0, 3.0, 0), (0, 0, 2.0), kf(LFILL, 0.45)))                   # 9 girl half, faces +x
    a0, a1 = SPANS['bwr']
    Ls.append(rect_light((1.25, 0.95, 0.20), (0, 2.6, 0), (0, 0, 2.4), kf(LBOX, 0.35 * max(rest, ramp(t, a0, a1, 0.15)))))   # 10 into the boy's wall
    a0, a1 = SPANS['gcub']
    Ls.append(rect_light((W - 1.25, 0.95, 0.20), (0, 0, 2.4), (0, 2.6, 0), kf(LBOX, 0.35 * max(rest, ramp(t, a0, a1, 0.15)))))  # 11 into the girl's wall
    a0, a1 = SPANS['bdr']
    Ls.append(rect_light((0.30, 1.65, 0.95), (0, 1.9, 0), (1.2, 0, 0), kf(LBOX, 0.30 * max(rest, ramp(t, a0, a1, 0.15)))))   # 12 over the boy's drawers
    a0, a1 = SPANS['gdr']
    Ls.append(rect_light((W - 1.50, 1.65, 0.95), (0, 1.9, 0), (1.2, 0, 0), kf(LBOX, 0.30 * max(rest, ramp(t, a0, a1, 0.15)))))  # 13 girl's drawers
    lx, ly = 0.10 + 0.16, DKY1 - 0.14 - 0.02
    Ls.append(sphere_light((lx, ly, DKZ + 0.32), 0.018, kf(LLAMP, max(rest, ramp(t, SPANS['blamp'], 1e9, 0.05)))))   # 14 boy desk lamp
    Ls.append(sphere_light((W - lx, ly, DKZ + 0.32), 0.018, kf(LLAMP, max(rest, ramp(t, SPANS['glamp'], 1e9, 0.05)))))  # 15 girl desk lamp
    Ls.append(sphere_light((DX1 + 0.21, MODS[1][1] + 0.001, 1.93), 0.02, kf(LLAMP, 1.2 * max(rest, ramp(t, SPANS['elamp'], 1e9, 0.05)))))  # 16 reading lamp
    Ls.append(rect_light((DX0 + 0.02, HY0 + 0.01, HZ1 - 0.004), (DX1 - DX0 - 0.04, 0, 0), (0, HY1 - HY0 - 0.02, 0), kf(LBOX, 0.9)))  # 17 inside the hatch (-z)
    led = max(rest, ramp(t, SPANS['led'], 1e9, 0.12))
    Ls.append(rect_light((BX1 + 0.03, BY0 + 0.05, 0.02), (0, BY1 - BY0 - 0.10, 0), (0, 0, 0.02), kf(LLED, 5.0 * led)))   # 18 boy bed glow
    led2 = max(rest, ramp(t, SPANS['led'] + 0.2, 1e9, 0.12))
    Ls.append(rect_light((W - BX1 - 0.03, BY0 + 0.05, 0.02), (0, 0, 0.02), (0, BY1 - BY0 - 0.10, 0), kf(LLED, 5.0 * led2)))  # 19 girl bed glow
    Ls.append(rect_light((1.30, 0.10, 0.35), (0, 0, 1.9), (0, 1.5, 0), kf(LFILL, 0.6)))                        # 20 boy desk fill (-x)
    Ls.append(rect_light((W - 1.30, 0.10, 0.35), (0, 1.5, 0), (0, 0, 1.9), kf(LFILL, 0.6)))                    # 21 girl desk fill (+x)
    h1 = max(rest, ramp(t, ST[11][0] - 0.1, ST[12][1] + 0.1, 0.1))
    Ls.append(rect_light((0.35, 0.60, 0.50), (0, 1.4, 0), (0, 0, 1.5), kf(LFILL, 1.6 * h1)))                   # 22 behind the hatch camera (+x)
    Ls.append(rect_light((W - 0.35, 0.80, 0.60), (0, 0, 1.3), (0, 1.2, 0), kf(LFILL, 1.2 * h1)))               # 23 the girl's side, seen through the hatch (-x)
    return Ls


BLENDER = dict(
    exposure=-1.65,
    persistent=False,
    look='AgX - Medium High Contrast',
    separate=['backdrop'],
    fill_lights=[4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 17, 18, 19, 20, 21, 22, 23],
    wood_scale=(55.0, 1.6),
    bake_rect={'backdrop': (-3.0, 7.0, -2.0, 6.0)},
    bake_px={'backdrop': 0.006, 'floor': 0.0015},
    shutter=0.35,
    geo_bevel=0.004,
    geo_bevel_skip=('boy_', 'girl_', 'mod', 'room', 'ground', 'backdrop', 'ceil', 'swall', 'studio', 'snack', 'plane', 'bed', 'gbed'),
    transparent_bounces=2,
)
if os.environ.get('TW_NOBEVEL') == '1':
    BLENDER.pop('geo_bevel', None)


# ------------------------------------------------------------------------------------------- timeline
I4 = np.eye(4)
MOD_T = (1.95, 2.40, 2.85)                       # modules land: M2, M1, M0 (the wall rises north to south)
RUG_T = (6.75, 7.00)
BED_T = (3.30, 3.60)
DESK_T = (4.30, 4.60)
S2_T = 5.20                                       # mattresses, headboards, chairs land in the high wide
HATCH_T = (23.15, 23.35)                          # hatch doors open (west, east)
SNACK = (25.80, 26.25, 26.65, 27.00)              # boy reaches in, lets go; the girl grabs, pulls back
PLANE = (28.10, 28.40, 30.30)                     # girl reaches in, releases; the plane lands on the boy's bed
LED_T = 35.30


def timeline():
    tl = Timeline(rk, FPS)
    tl.custom('_t', lambda t: (T(t, 0, 0), False))
    ev = tl.ev
    drop, fly, slide, from_camera = tl.drop, tl.fly, tl.slide, tl.from_camera

    def appear(name, t_on, t_off=None):
        tl.custom(name, lambda t: (I4, t >= t_on and (t_off is None or t < t_off)))

    def ride(name, base, rider=None):
        if rider is None:
            tl.custom(name, lambda t: base(t))
        else:
            tl.custom(name, lambda t: (base(t)[0] @ rider(t)[0], base(t)[1] and rider(t)[1]))

    if REST:
        tl.custom('ceil', lambda t: (I4, min(len(ST) - 1, int(t)) not in (1, 2, 9, 10, 15) and os.environ.get('ROOM_NOCEIL') != '1'))
    else:
        tl.custom('ceil', lambda t: (I4, not any(a <= t < b for a, b in CEIL_OFF)))
    tl.custom('swall', lambda t: (I4, camera(t)['pos'][1] > 0.04 and os.environ.get('ROOM_NOSOUTH') != '1'))
    if REST:
        kids_rest(tl)
        for nm in ('blamp_on', 'glamp_on', 'elamp_on'):
            tl.custom(nm, lambda t: (I4, True))
        for nm in ('snack', 'plane'):
            tl.custom(nm, lambda t: (I4, False))
        return tl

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

    def swing(hp, sign, o_, c_=None, ang=95.0, dur=0.30, axis='z'):
        """A door on a vertical hinge at hp: opens at o_ (with a little overshoot), closes at c_ with a bounce."""
        hp = np.array(hp, float)
        A = math.radians(ang)

        def f(t):
            a = 0.0
            if t >= o_:
                a = A * eob(c01((t - o_) / dur), 1.0)
            if c_ is not None and t >= c_:
                u = c01((t - c_) / 0.22)
                a = A * (1 - u * u)
                if u >= 1:
                    tau = t - c_ - 0.22
                    a = -A * 0.02 * math.exp(-tau / 0.05) * abs(math.sin(math.pi * tau / 0.09))
            return about(hp, R(axis, sign * a))
        return f

    cam_pos = lambda t: np.array(camera(t)['pos'])

    # ================= S0 hook (0-1.45): the floor rail slams in between the twins' feet
    from_camera('rail', 0.0, 0.28, cam_pos(0.0), 0.80, 1.0, 'deep')

    # ================= S1 (1.65-4.9): the three modules drop onto the rail, north first; the rugs
    mods = {}
    for k, t1 in zip((2, 1, 0), MOD_T):
        if False:                                        # (an earlier hook hung M1 over the twins in frame 1)
            def m1(t, t1=t1):
                if t < t1:
                    return T(0, 0, 1.45 * (1 - (t / t1) ** 2)), True
                tau = t - t1
                return T(0, 0, 0.014 * math.exp(-tau / 0.06) * abs(math.sin(math.pi * tau / 0.10))), True
            mods[k] = tl.custom('mod1', m1)
            ev(t1, 'mod1', 1.0, 'deep')
        else:
            mods[k] = drop(f'mod{k}', t1 - 0.24, t1, 1.25, 0.012, 1.0, 'deep')
        ev(t1 + 0.04, f'mod{k}_b', 0.4, 'clunk')
    ride('cap', mods[0])
    drop('capc', MOD_T[2] + 0.34, MOD_T[2] + 0.50, 0.35, 0.06, 0.5, 'tick')
    drop('brug', RUG_T[0] - 0.18, RUG_T[0], 0.60, 0.03, 0.6, 'swish', tilt=0.5)
    drop('grug', RUG_T[1] - 0.18, RUG_T[1], 0.60, 0.03, 0.6, 'swish', tilt=-0.5)

    # ================= S2 (5.1-7.4): the beds and desks land in both halves (seen from above)
    beds = {}
    for p, t1 in zip('bg', BED_T):
        beds[p] = drop(f'{p}bed', t1 - 0.22, t1, 0.70, 0.02, 0.9, 'thud')
    desks = {}
    for p, t1 in zip('bg', DESK_T):
        desks[p] = drop(f'{p}desk', t1 - 0.20, t1, 0.55, 0.03, 0.7, 'thud')
    ev(DESK_T[1] + 0.35, 'both_chime', 0.4, 'chime2')

    # ================= B1 / G1: mattress, duvet, pillow, headboard, cushion, plush
    def bed_dress(p, t0):
        sx = 1.0 if p == 'b' else -1.0
        drop(f'{p}duv', t0, t0 + 0.18, 0.45, 0.05, 0.6, 'swish', tilt=0.25 * sx)
        drop(f'{p}pil', t0 + 0.30, t0 + 0.44, 0.35, 0.10, 0.45, 'boing')
        drop(f'{p}cu', t0 + 0.56, t0 + 0.70, 0.35, 0.14, 0.40, 'boing')
        drop(f'{p}pl', t0 + 0.80, t0 + 0.94, 0.35, 0.14, 0.40, 'pip')
    for k, p in enumerate('bg'):                      # S2: mattresses, headboards
        drop(f'{p}mat', S2_T + 0.25 * k, S2_T + 0.25 * k + 0.18, 0.50, 0.05, 0.75, 'thud')
        slide(f'{p}hb', S2_T + 0.55 + 0.25 * k, S2_T + 0.71 + 0.25 * k, (0.45 * (1 if p == 'b' else -1), 0.0, 0.0), 0.9, 0.55, 'pip')
    bed_dress('b', 7.68)
    bed_dress('g', 9.63)

    # ================= B2 / G2: both bed drawers slide out packed, then shut
    def bed_drawers(p, o, c, key):
        sx = 1.0 if p == 'b' else -1.0
        base = beds[p]
        for k in range(2):
            df = drawer_fn(o + 0.20 * k, c + 0.15 * k, (0.46 * sx, 0, 0), out=0.30)
            tl.custom(f'{p}bd{k}', lambda t, df=df: (base(t)[0] @ df(t), base(t)[1]))
            tl.custom(f'{p}bc{k}', lambda t, df=df: (base(t)[0] @ df(t), base(t)[1]))
            ev(o + 0.20 * k + 0.10, f'{p}bd{k}_open', 0.55, 'swish')
            drop(f'{p}bx{k}', o + 0.20 * k + 0.36, o + 0.20 * k + 0.50, 0.30, 0.12, 0.40, ('boing', 'pip')[k],
                 parent=lambda t, df=df: (base(t)[0] @ df(t), True))
            ev(c + 0.15 * k + 0.22, f'{p}bd{k}_shut', 0.75, 'thud')
        SPANS[key] = (o - 0.1, c + 0.6)
    bed_drawers('b', 11.60, 12.45, 'bdr')
    bed_drawers('g', 13.45, 14.30, 'gdr')

    # ================= B3 / G4: chair, shelves, books, lamp (on), desk things
    def desk_zone(p, t0, lampkey):
        sx = 1.0 if p == 'b' else -1.0
        c = np.array([mx(CHX, p), CHY, 0.4])
        tc = S2_T + 1.20 + (0.30 if p == 'g' else 0.0)
        t0c, t1 = tc, tc + 0.34

        def chair(t, t0=t0c, t1=t1, c=c):
            if t < t0:
                return I4, False
            u = (t - t0) / (t1 - t0)
            if u < 1:
                off = (1 - eoc(u)) * np.array([0.6 * sx, 0.6, 0.0])
                ang = math.radians(100 * sx) * (1 - eob(u, 1.2))
            else:
                off = np.zeros(3)
                ang = math.radians(4) * math.exp(-(t - t1) / 0.12) * math.sin(2 * math.pi * (t - t1) / 0.3)
            return chair_off(p, t) @ T(*off) @ about(c, R('z', ang)), True
        tl.custom(f'{p}chair', chair)
        ev(t1, f'{p}chair', 0.6, 'roll')
        for j in range(2):
            slide(f'{p}sh{j}', t0 - 0.10 + 0.12 * j, t0 + 0.02 + 0.12 * j, (0.40 * sx, 0, 0), 1.0, 0.5, 'clack')
        from_camera(f'{p}bk0', t0 + 0.10, t0 + 0.26, cam_pos(t0 + 0.18), 0.30, 0.45, 'riffle')
        from_camera(f'{p}bk1', t0 + 0.26, t0 + 0.40, cam_pos(t0 + 0.33), 0.30, 0.45, 'riffle')
        drop(f'{p}lamp', t0 + 0.42, t0 + 0.54, 0.30, 0.05, 0.40, 'tink')
        SPANS[lampkey] = t0 + 0.66
        appear(f'{p}lamp_on', t0 + 0.66)
        ev(t0 + 0.66, f'{p}lamp_on', 0.45, 'bip')
        drop(f'{p}obj', t0 + 0.68, t0 + 0.80, 0.25, 0.10, 0.35, 'boing' if p == 'b' else 'clink')
    desk_zone('b', 20.25, 'blamp')
    drop('bduck', 21.08, 21.20, 0.22, 0.14, 0.3, 'pip')
    drop('bball', 8.90, 9.10, 0.55, 0.30, 0.5, 'boing')
    desk_zone('g', 21.40, 'glamp')
    drop('gplant', 22.22, 22.34, 0.22, 0.05, 0.3, 'pip')
    drop('gapple', 22.32, 22.44, 0.22, 0.14, 0.3, 'boing')

    # ================= B4 (15.20-17.55): the boy's face of the wall: M0 shelves fill, the wardrobes open, fill, shut
    drop('w0b', 15.18, 15.32, 0.30, 0.06, 0.45, 'tick')
    drop('w0t', 15.34, 15.48, 0.25, 0.14, 0.40, 'boing')
    from_camera('w0s', 15.46, 15.64, cam_pos(15.55), 0.30, 0.45, 'riffle')
    y1a, y1b = MODS[1]
    y2a, y2b = MODS[2]
    doors = dict(wd1a=((1.686, y1a + 0.004, 0), 1, 15.68, 16.80), wd1b=((1.686, y1b - 0.004, 0), -1, 15.74, 16.86),
                 wd2a=((1.686, y2a + 0.004, 0), 1, 16.26, 17.90), wd2b=((1.686, y2b - 0.004, 0), -1, 16.32, 17.96))
    for nm, (hp, sg_, o_, c_) in doors.items():
        k = int(nm[2])
        sw = swing(hp, sg_, o_, c_)
        tl.custom(nm, lambda t, sw=sw, k=k: (mods[k](t)[0] @ sw(t), mods[k](t)[1]))
        ev(o_ + 0.06, f'{nm}_open', 0.5, 'swish')
        if c_ < 17.60:                                    # wd2 closes off screen (during the girl's act), silently
            ev(c_ + 0.22, f'{nm}_shut', 0.75, 'thud')
    SPANS['bwr'] = (15.10, 17.50)
    slide('wh1', 15.86, 16.06, (-0.55, 0.0, 0.0), 1.0, 0.5, 'zip')
    ev(15.90, 'wh1_note', 0.5, 'pluck_step'); tl.events[-1]['note'] = 2
    from_camera('wf1', 16.08, 16.24, cam_pos(16.16), 0.30, 0.40, 'tick')
    drop('ws1', 16.20, 16.34, 0.25, 0.06, 0.35, 'pip')
    for s in range(5):
        t1 = 16.50 + 0.09 * s
        from_camera(f'wf2_{s}', t1 - 0.14, t1, cam_pos(t1 - 0.07), 0.28, 0.35, 'tick')
        ev(t1 + 0.01, f'wf2_{s}_note', 0.35, 'pluck_step'); tl.events[-1]['note'] = 3 + s
    drop('wb2', 16.88, 17.00, 0.25, 0.06, 0.40, 'pip')

    # ================= G3 (17.65-20.05): the girl's face of the wall: shelves, six shelves of books, ten cubbies, the lamp
    drop('e0b', 17.71, 17.85, 0.30, 0.06, 0.45, 'tick')
    drop('e0t', 17.85, 17.99, 0.25, 0.14, 0.40, 'boing')
    from_camera('e0s', 17.97, 18.15, cam_pos(18.05), 0.30, 0.45, 'riffle')
    for s in range(6):
        t1 = 18.29 + 0.10 * s
        from_camera(f'e1bk{s}', t1 - 0.16, t1, cam_pos(t1 - 0.08), 0.30, 0.40, 'riffle' if s % 2 == 0 else 'tick')
    drop('e1bk6', 18.85, 18.99, 0.25, 0.12, 0.40, 'boing')
    for k in range(10):
        t1 = 19.05 + 0.075 * k
        drop(f'e2b{k}', t1 - 0.13, t1, 0.25, 0.08, 0.40, 'pip' if k % 2 else 'tick')
        ev(t1 + 0.01, f'e2b{k}_note', 0.3, 'pluck_step'); tl.events[-1]['note'] = k % 7
    from_camera('elamp', 19.45, 19.59, cam_pos(19.52), 0.30, 0.40, 'tink')
    SPANS['elamp'] = 19.66
    appear('elamp_on', 19.66)
    ev(19.66, 'elamp_on', 0.5, 'chime')
    SPANS['gcub'] = (17.55, 20.15)

    # ================= W1 (24.5-27.7): the hatch doors pop open from both sides
    for nm, hp, sg_, o_ in (('hdw', (1.688, 0, HZ1 + 0.016), 1, HATCH_T[0]), ('hde', (2.312, 0, HZ1 + 0.016), -1, HATCH_T[1])):
        sw = swing(hp, sg_, o_, None, ang=118.0, dur=0.36, axis='y')
        tl.custom(nm, lambda t, sw=sw: (mods[0](t)[0] @ sw(t), mods[0](t)[1]))
        ev(o_ + 0.05, f'{nm}_click', 0.5, 'click')
        ev(o_ + 0.30, f'{nm}_pop', 0.5, 'chime2' if nm == 'hde' else 'pip')

    # ================= F4 (36.1-37.8): the bed glows come on
    SPANS['led'] = LED_T
    ev(LED_T + 0.05, 'led_b', 0.45, 'bip')
    ev(LED_T + 0.25, 'led_g', 0.45, 'chime')

    # ================= the twins, the snack and the plane
    people(tl)
    props(tl)
    ev(FINAL_T + 0.05, 'final', 0.5, 'chime2')
    for nm in os.environ.get('TW_HIDE', '').split(','):
        if nm:
            tl.custom(nm, lambda t: (I4, False))
    return tl


def chair_off(p, t):
    """The girl's chair slides out for her and back in with her (F3)."""
    if p != 'g':
        return I4
    t0 = G_SIT[0]
    out = smooth(c01((t - t0) / 0.25)) * (1 - smooth(c01((t - t0 - 0.85) / 0.30)))
    return T(-0.24 * out, 0, 0)


# ------------------------------------------------------------------------------------------- the twins
def relaxed(turn=0.0, arms=0, neck=4.0):
    """A natural standing pose: weight on one leg, soft arms, the head turned a little. arms 1: folded (annoyed)."""
    q = dict(fg.POSES['stand'])
    q.update(hip_l=4, knee_l=8, hip_r=-2, spine=2, spine_twist=turn * 0.3, neck=neck, neck_turn=turn, sh_l_out=9, sh_r_out=9,
             elbow_l=14, elbow_r=16)
    if arms == 1:
        q.update(sh_l=30, sh_r=34, sh_l_out=12, sh_r_out=12, sh_l_rot=-72, sh_r_rot=-72, elbow_l=98, elbow_r=112)
    return q


def rot_axis(k, th):
    k = np.array(k, float); k /= np.linalg.norm(k)
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    M = np.eye(4); M[:3, :3] = np.eye(3) + math.sin(th) * K + (1 - math.cos(th)) * K @ K
    return M


def _lerpM(Ma, Mb, u):
    ya = math.atan2(Ma[1, 0], Ma[0, 0]); yb = math.atan2(Mb[1, 0], Mb[0, 0])
    d = (yb - ya + math.pi) % (2 * math.pi) - math.pi
    p = Ma[:3, 3] + (Mb[:3, 3] - Ma[:3, 3]) * u
    return T(*p) @ R('z', ya + d * u)


def hand_M(k, t, side):
    """World transform of kid k's hand (side 'l' or 'r') at t: origin in the palm, -z along the fingers."""
    fig = KIDS[k]
    q, M = STATE[k](t)
    Ms = fig.fk(q, M)
    return Ms[f'farm_{side}'] @ T(0, 0.012, -(fig.p['fore'] + fig.p['hand'][2] * 0.85))


STATE = {}
CHAIR_Z = 0.437                                         # seat top (the chairs stand on the rugs)
B_CHAIR = (CHX + 0.02, CHY, -90.0)                       # the boy at his desk (faces west)
G_CHAIR = (W - CHX - 0.02, CHY, 90.0)                    # the girl at hers (faces east)
G_BED = (W - BX1 + 0.10, 2.36, -90.0)                    # the girl on her bed edge (W1)
B_BED = (BX1 - 0.10, 2.30, 90.0)                         # the boy's bed edge (F2)
B_HATCH, G_HATCH = (1.36, 1.46, 90.0), (2.64, 1.46, -90.0)
W1_UP = (23.45, 23.55)                                   # they stand up
W1_AT = (24.65, 24.75)                                   # they reach the hatch
B_FLOP = (30.85, 31.20, 31.25, 31.55)                    # sit start, sat, flop start, flat
G_SIT = (32.98, 33.08, 33.48, 33.80)                     # chair out, sit start, sat, chair back in


def sit_desk(t, k):
    q = dict(fg.POSES['sit_desk'])
    w = math.sin(2 * math.pi * (t * 2.2 + (0.3 if k == 'girl' else 0.0)))
    q['elbow_r'] = 64 + 6 * w
    q['neck'] = 16
    q['neck_turn'] = 26 if k == 'girl' else -26                     # a sliver of face toward the room
    return q


def lie(fig, at, t, u=1.0):
    """Sit on a bed edge (facing the room) and flop back onto the mattress, legs over the edge."""
    sitq = fig.sit_pose(MATZ)
    sitq.update(sh_l=18, sh_r=18, sh_l_out=10, sh_r_out=10, elbow_l=30, elbow_r=30, neck=4)
    lieq = dict(sitq, sh_l=38, sh_l_out=18, elbow_l=96, sh_r=150, sh_r_out=28, elbow_r=118, neck=-10, neck_turn=-18, spine=-4)
    lieq['hip_l'] = lieq['hip_r'] = sitq['hip_l'] - 66
    lieq['knee_l'], lieq['knee_r'] = sitq['knee_l'] + 22, sitq['knee_r'] + 14
    q = fg.lerp_pose(sitq, lieq, u)
    if u >= 1:
        q['knee_l'] += 8 * max(0.0, math.sin(2 * math.pi * 1.1 * t))
        q['knee_r'] += 8 * max(0.0, math.sin(2 * math.pi * 1.1 * t + 2.4))
    Ms = fig.root(sitq, at, seat=MATZ + 0.02)
    hip = Ms[:3, 3]
    yaw = math.radians(at[2])
    f = (math.sin(yaw), math.cos(yaw), 0.0)
    a = math.radians(78) * u
    return q, about(hip, rot_axis(np.cross(f, (0, 0, 1)), a)) @ Ms


def kids_rest(tl):
    for k, fig in KIDS.items():
        st = final_state(k)
        fig.animate(tl, pose=lambda t, st=st: st(39.0)[0], M=lambda t, st=st: st(39.0)[1], visible=REST_KIDS)


def final_state(k):
    fig = KIDS[k]
    if k == 'boy':
        return lambda t: lie(fig, B_BED, t, 1.0)
    return lambda t: (sit_desk(t, k), chair_off('g', t) @ fig.root(sit_desk(t, k), G_CHAIR, seat=CHAIR_Z))


def people(tl):
    boy, girl = KIDS['boy'], KIDS['girl']

    # ---------------- act 1: back to back, startled by the rail, they walk apart and watch the room split
    def act1(k, fig, side):
        x0, y0, yaw0 = HOOK_AT[k]
        sg = 1.0 if k == 'boy' else -1.0                                   # boy: neck_turn + looks south (toward the camera)
        xs, ys = (1.12, 1.92) if k == 'boy' else (2.90, 1.98)
        t_go = 0.62 if k == 'boy' else 0.70
        t_arr = t_go + 0.95
        yaw_w = 70.0 if k == 'boy' else -70.0                              # face the wall
        wp, wa = fg.walk([(t_go, (x0, y0, yaw0)), (t_arr, (xs, ys, yaw0 * 0.92))], fig)
        hips = dict(sh_l=12, sh_r=12, sh_l_out=6, sh_r_out=6, sh_l_rot=-62, sh_r_rot=-62, elbow_l=78, elbow_r=74)   # hands clasped in front
        if k == 'boy':
            sulk = relaxed(turn=20, arms=1, neck=10)
            startle = relaxed(turn=62, arms=1, neck=26)
        else:
            sulk = dict(relaxed(turn=-32, neck=6), **hips)                  # hands on hips, looking round at her brother
            startle = dict(relaxed(turn=-40, neck=24), **hips)
        startle.update(spine=-4)
        watch = relaxed(turn=-10 * sg, neck=-16)
        look_half = relaxed(turn=24 * sg, neck=2)
        look_bed = relaxed(turn=30 * sg, neck=16)

        def f(t):
            if t < t_go:
                u = smooth(c01((t - 0.26) / 0.22))
                q = fg.lerp_pose(sulk, startle, u)
                return q, fig.root(q, (x0, y0, yaw0))
            if t < t_arr:
                return wp(t), fig.root(wp(t), wa(t))
            # turn to the wall, watch the modules land, then look round the half, then at the bed landing
            u = smooth(c01((t - t_arr) / 0.40))
            yaw = yaw0 * 0.92 + ((yaw_w - yaw0 * 0.92 + 180) % 360 - 180) * u
            keys = [(t_arr, 'stand'), (t_arr + 0.4, watch), (3.55, watch), (4.0, look_half), (5.0, look_half), (5.4, look_bed), (7.6, look_bed)]
            q = fg.track(keys)(t)
            yaw2 = yaw
            if t > 3.6:                                                     # turn toward their own half
                v = smooth(c01((t - 3.6) / 0.6))
                yaw2 = yaw + (-120.0 * sg if k == 'boy' else 120.0) * v * (1 if k == 'boy' else 1)
            return q, fig.root(q, (xs, ys, yaw2))
        return f

    # ---------------- act 2: in their rooms; up and to the hatch; the hand-off; back to their rooms
    def boy_act2(t):
        fig = boy
        if t < W1_UP[0]:                                                    # at his desk
            q = sit_desk(t, 'boy')
            return q, fig.root(q, B_CHAIR, seat=CHAIR_Z)
        if t < W1_UP[0] + 0.40:                                             # stands up
            u = smooth(c01((t - W1_UP[0]) / 0.40))
            qs = sit_desk(t, 'boy')
            q = fg.lerp_pose(qs, relaxed(), u)
            return q, _lerpM(fig.root(qs, B_CHAIR, seat=CHAIR_Z), fig.root(relaxed(), (B_CHAIR[0] + 0.10, B_CHAIR[1] + 0.06, -60.0)), u)
        wp, wa = BWALK
        if t < W1_AT[0]:
            return wp(t), fig.root(wp(t), wa(t))
        # the hand-off (F1): reach into the hatch with the snack (right hand), let go, withdraw; watch the plane
        reach = dict(relaxed(turn=-8), sh_r=94, sh_r_out=-4, elbow_r=8, spine=14, neck=2)
        hold = dict(relaxed(turn=-6), sh_r=44, sh_r_out=4, elbow_r=72)
        follow = dict(relaxed(turn=62, neck=-18), sh_l=20, elbow_l=30)
        a0, a1 = SNACK[0], SNACK[1]
        keys = [(W1_AT[0], 'stand'), (W1_AT[0] + 0.5, hold), (a0, hold), (a1, reach), (a1 + 0.35, relaxed(turn=-10)),
                (PLANE[1] + 0.05, relaxed(turn=-10)), (PLANE[1] + 0.35, follow), (29.40, follow)]
        if t < 29.40:
            q = fg.track(keys)(t)
            return q, fig.root(q, B_HATCH)
        wp2, wa2 = BWALK2
        if t < B_FLOP[0]:
            return wp2(t), fig.root(wp2(t), wa2(t))
        if t < B_FLOP[1]:                                                   # sits on the bed edge
            u = smooth(c01((t - B_FLOP[0]) / (B_FLOP[1] - B_FLOP[0])))
            qs, Ms = lie(fig, B_BED, t, 0.0)
            M0 = fig.root(relaxed(), (B_BED[0] + 0.24, B_BED[1], 90.0))
            return fg.lerp_pose(relaxed(), qs, u), _lerpM(M0, Ms, u)
        u = c01((t - B_FLOP[2]) / (B_FLOP[3] - B_FLOP[2]))
        e = u * u if u < 1 else 1.0                                         # falls back (gravity), a little bounce
        q, M = lie(fig, B_BED, t, e)
        if u >= 1:
            tau = t - B_FLOP[3]
            M = T(0, 0, 0.025 * math.exp(-tau / 0.10) * abs(math.sin(math.pi * tau / 0.16))) @ M
        return q, M

    def girl_act2(t):
        fig = girl
        if t < W1_UP[1]:                                                    # on her bed edge, swinging a foot
            q, M = lie(fig, G_BED, t, 0.0)
            q['knee_l'] += 10 * math.sin(2 * math.pi * 0.9 * t)
            return q, M
        if t < W1_UP[1] + 0.40:                                             # slides off the bed and stands
            u = smooth(c01((t - W1_UP[1]) / 0.40))
            qs, Ms = lie(fig, G_BED, t, 0.0)
            return fg.lerp_pose(qs, relaxed(), u), _lerpM(Ms, fig.root(relaxed(), (G_BED[0] - 0.24, G_BED[1], -130.0)), u)
        wp, wa = GWALK
        if t < W1_AT[1]:
            return wp(t), fig.root(wp(t), wa(t))
        planeq = dict(relaxed(turn=6), sh_r=40, sh_r_out=-6, elbow_r=74)                    # the plane held at her chest
        take = dict(planeq, sh_l=94, sh_l_out=-4, elbow_l=8, spine=14, neck=2, neck_turn=-22)
        got = dict(planeq, sh_l=58, sh_l_out=6, elbow_l=78, neck=8, neck_turn=-24)          # the snack held up
        throw = dict(got, sh_r=96, sh_r_out=-22, elbow_r=6, spine=12)
        after = dict(got, sh_r=30, sh_r_out=10, elbow_r=30, neck_turn=-30)
        g0, g1 = SNACK[2] - 0.30, SNACK[2]
        keys = [(W1_AT[1], 'stand'), (W1_AT[1] + 0.5, planeq), (g0, planeq), (g1, take), (SNACK[3], got), (PLANE[0], got),
                (PLANE[1], throw), (PLANE[1] + 0.35, after), (29.40, after)]
        if t < 29.40:
            q = fg.track(keys)(t)
            return q, fig.root(q, G_HATCH)
        wp2, wa2 = GWALK2
        if t < G_SIT[1]:
            q = wp2(t)
            if t > 31.7:
                q = dict(q, sh_l=max(q.get('sh_l', 0), 50), elbow_l=70)                    # still holding the snack
            return q, fig.root(q, wa2(t))
        qs = sit_desk(t, 'girl')
        if t < G_SIT[2]:                                                    # sits back onto the pulled-out chair
            u = smooth(c01((t - G_SIT[1]) / (G_SIT[2] - G_SIT[1])))
            Ma = fig.root(relaxed(), GW2_END)
            Mb = chair_off('g', t) @ fig.root(qs, G_CHAIR, seat=CHAIR_Z)
            return fg.lerp_pose(relaxed(), qs, u), _lerpM(Ma, Mb, u)
        return final_state('girl')(t)

    # walks
    global BWALK, GWALK, BWALK2, GWALK2, GW2_END
    BWALK = fg.walk([(W1_UP[0] + 0.40, (B_CHAIR[0] + 0.10, B_CHAIR[1] + 0.06, -60.0)), (W1_UP[0] + 0.85, (0.92, 1.12, 20.0)),
                     (W1_AT[0], B_HATCH)], boy)
    GWALK = fg.walk([(W1_UP[1] + 0.40, (G_BED[0] - 0.24, G_BED[1], -130.0)), (W1_AT[1] - 0.45, (2.70, 1.80, -170.0)),
                     (W1_AT[1], G_HATCH)], girl)
    BWALK2 = fg.walk([(29.40, B_HATCH), (29.80, (1.30, 1.50, -20.0)), (30.65, (B_BED[0] + 0.24, B_BED[1] - 0.05, 0.0)),
                      (B_FLOP[0], (B_BED[0] + 0.24, B_BED[1], 90.0))], boy)
    GW2_END = (G_CHAIR[0] - 0.04, G_CHAIR[1] + 0.02, 90.0)
    GWALK2 = fg.walk([(29.40, G_HATCH), (29.80, (2.70, 1.40, 150.0)), (32.40, (2.82, 1.30, 150.0)), (32.90, (3.08, 0.98, 140.0)),
                      (G_SIT[1], GW2_END)], girl)

    a1b, a1g = act1('boy', boy, 'b'), act1('girl', girl, 'g')
    fns = dict(boy=lambda t: a1b(t) if t < 10 else boy_act2(t), girl=lambda t: a1g(t) if t < 10 else girl_act2(t))
    vis = lambda t: t < 7.52 or t >= 22.78
    for k, fig in KIDS.items():
        f = fns[k]
        cache = {}

        def st(t, f=f, cache=cache):
            if t not in cache:
                if len(cache) > 48:
                    cache.clear()
                cache[t] = f(t)
            return cache[t]
        STATE[k] = st
        fig.animate(tl, pose=lambda t, st=st: st(t)[0], M=lambda t, st=st: st(t)[1], visible=vis)
    ev = tl.ev
    ev(0.40, 'startle', 0.35, 'boing')
    ev(W1_UP[0] + 0.35, 'b_up', 0.3, 'tick')
    ev(B_FLOP[1], 'b_sit', 0.4, 'tick')
    ev(B_FLOP[3], 'b_flop', 0.6, 'bwomp')
    ev(G_SIT[0] + 0.2, 'g_chair', 0.4, 'roll')
    ev(G_SIT[2], 'g_sit', 0.4, 'tick')
    ev(G_SIT[3] + 0.3, 'g_scoot', 0.45, 'roll')


def props(tl):
    """The snack (boy's right hand -> through the hatch -> the girl's left hand -> her desk) and the paper plane (girl's
    right hand -> through the hatch -> over the boy's head -> onto his bed)."""
    grip_s = T(0, 0, 0.0) @ R('z', math.pi / 2)
    grip_p = R('y', math.pi / 2)
    cache = {}

    def snack(t):
        if t < W1_UP[0] + 0.3:
            return I4, False
        if t < SNACK[1]:
            return hand_M('boy', t, 'r') @ grip_s, True
        if t < SNACK[2]:
            A = hand_M('boy', SNACK[1], 'r') @ grip_s
            B = hand_M('girl', SNACK[2], 'l') @ grip_s
            u = smooth(c01((t - SNACK[1]) / (SNACK[2] - SNACK[1])))
            M = A.copy(); M[:3, 3] = A[:3, 3] + (B[:3, 3] - A[:3, 3]) * u
            return M, True
        if t < 33.95:
            return hand_M('girl', t, 'l') @ grip_s, True
        return T(W - 0.32, DKY0 + 0.86, DKZ + 0.03) @ R('x', math.pi / 2) @ R('z', 0.3), True

    pts = None

    def plane(t):
        nonlocal pts
        if t < W1_UP[1] + 0.3:
            return I4, False
        if t < PLANE[1]:
            return hand_M('girl', t, 'r') @ grip_p, True
        if pts is None:
            p0 = hand_M('girl', PLANE[1], 'r')[:3, 3]
            pts = [(PLANE[1], p0), (PLANE[1] + 0.22, np.array([1.66, 1.38, 1.06])), (PLANE[1] + 0.55, np.array([1.42, 1.66, 1.46])),
                   (PLANE[1] + 1.00, np.array([0.95, 2.05, 1.62])), (PLANE[1] + 1.40, np.array([0.70, 2.30, 1.40])),
                   (PLANE[2] - 0.30, np.array([0.62, 2.48, 0.95])),
                   (PLANE[2], np.array([0.52, 2.64, MATZ + 0.04]))]
        if t < PLANE[2]:
            for (ta, a), (tb, b) in zip(pts, pts[1:]):
                if t < tb:
                    u = (t - ta) / (tb - ta)
                    p = a + (b - a) * u
                    d = b - a
                    break
            yaw = math.atan2(d[1], d[0]); pitch = math.atan2(d[2], math.hypot(d[0], d[1]))
            return T(*p) @ R('z', yaw) @ R('y', -pitch), True
        a, b = pts[-2][1], pts[-1][1]
        yaw = math.atan2(b[1] - a[1], b[0] - a[0])
        tau = t - PLANE[2]
        slide_ = 0.05 * (1 - math.exp(-tau / 0.08))
        return T(b[0] + slide_ * math.cos(yaw), b[1] + slide_ * math.sin(yaw), b[2]) @ R('z', yaw), True

    tl.custom('snack', snack)
    tl.custom('plane', plane)
    ev = tl.ev
    ev(SNACK[1], 'snack_go', 0.45, 'swish')
    ev(SNACK[2], 'snack_got', 0.45, 'pip')
    ev(SNACK[3] + 0.05, 'snack_yay', 0.4, 'boing')
    ev(PLANE[1] + 0.02, 'plane_go', 0.55, 'swish')
    ev(PLANE[1] + 0.62, 'plane_whee', 0.5, 'whoosh_none') if False else ev(PLANE[1] + 0.62, 'plane_whee', 0.5, 'chime2')
    ev(PLANE[2], 'plane_land', 0.4, 'tick')
    ev(33.95, 'snack_desk', 0.35, 'tick')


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
