"""The Narrowest Bedroom (N3): a 1.6 m-wide room becomes a whole bedroom. About 40 s, realism kit, no on-screen text.

Frame 1 looks down the long empty room from the door: a young woman stands in the middle with her arms spread, her
fingertips on both walls, slatted sun on the floor. Storage stairs slam in beside the lens and fill (shoes, jeans,
bags, caps); a loft deck slides in along the length and makes itself; a desk run with shelves, a monitor and a cubby
tower builds under it and she sits and works; WOW: she pulls a handle in a flat white wall and a tall wardrobe glides
out into the aisle on rails, double-hung with clothes; she takes a denim jacket; a second unit of folded stacks and
shoes glides out and both go back flush; a window seat with drawers lands under the window; she climbs the stairs
and lies back in the loft; the lights come on; a drifting wide ends it.

    ROOM_REST=1 python3 ../../pipeline/run.py project.py <workdir> probe 0.5,1.5,...   # finished room, station start poses
    ROOM_REST=1 ROOM_END=1 ...                                                         # station end poses
    python3 ../../pipeline/run.py project.py <workdir> preview                         # code-renderer preview with music
    /root/bpyenv/bin/python ../../pipeline/blender_render.py project.py <outdir> --size 720x1280 ...

Units: metres. x = east, y = north, z = up. Room x 0..W (1.6), y 0..D (4.4), z 0..H (2.9). The door is in the south
wall, the window in the north wall. See PLAN.md "Layout as built".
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

W, D, H = 1.6, 4.4, 2.9
FPS = 25
DUR = 14.0 if REST else 40.0
BPM = 120.0
CAPTIONS = []                                    # no on-screen text

SX = 0.58                                        # stair carcass east face (fronts x SX..SX+0.02)
TOPS = [0.25 * (k + 1) - 0.03 for k in range(6)]  # stair sub-block tops (treads 0.03 thick on top)
COLS = [(0.05, 0.45), (0.45, 0.85), (0.85, 1.25)]  # stair columns A, B, C (y)
DRAWERS = {                                      # name: (column, z0, z1)
    'sa0': (0, 0.022, 0.216), 'sb0': (1, 0.022, 0.366), 'sb1': (1, 0.370, 0.716),
    'sc0': (2, 0.022, 0.402), 'sc1': (2, 0.406, 0.810), 'sc2': (2, 0.814, 1.216)}
DR_OUT = 0.42                                    # stair drawer travel (east)
LX1, LY0, LY1, LZ = 1.02, 1.25, 3.70, 1.75       # loft deck x 0..LX1, y LY0..LY1, top LZ (0.09 thick)
MZ = LZ + 0.18                                   # mattress top
DY0, DY1, DZ = 1.45, 2.85, 0.74                  # desk run (west wall, x 0..0.58)
CHAIR = (0.86, 2.15)
WDX = 1.12                                       # wardrobe front plane (closed); units x WDX..W
U1Y, U2Y = (0.08, 0.60), (0.62, 1.14)            # U1 folded + shoes, U2 double-hung clothes
WD_OUT = 0.44                                    # wardrobe travel (west)
WX0, WX1, WZ0, WZ1 = 0.30, 1.30, 0.85, 2.50      # north window opening
SEAT_Y, SEAT_Z = 3.85, 0.42                      # window seat front, carcass top (marble on top to 0.46)
SUN_DIR = np.array([0.10, -0.70, -0.71]) / np.linalg.norm([0.10, -0.70, -0.71])
PEND = (0.86, 0.75)                              # flush ceiling light (near end)
NSL = 52                                         # blind slats


# ------------------------------------------------------------------------------------------- materials
def materials():
    mat('floor', tex=1, col=srgb(224, 202, 170), col2=srgb(206, 182, 148), rough=0.4, f0=0.04, glossy=True, p=(0.19, 1.5))
    mat('wall', tex=3, col=srgb(245, 245, 244), p=(0.012,))
    mat('ceiling', col=srgb(249, 249, 248))
    mat('ground', col=srgb(236, 236, 234), emis=(0.80, 0.80, 0.80))
    mat('white_cab', col=srgb(244, 244, 242), rough=0.42)
    mat('white_in', col=srgb(238, 238, 236))
    mat('plinth', col=srgb(224, 224, 222))
    wood_mats('oak', srgb(218, 190, 154), seed=3.0)
    mat('marble', tex=11, col=srgb(242, 242, 240), col2=srgb(190, 194, 200), rough=0.25, f0=0.04, glossy=True, p=(0.45,))
    mat('slat', col=srgb(238, 238, 236), rough=0.35, f0=0.04, glossy=True)
    mat('alu', col=srgb(206, 208, 212), rough=0.3, metal=1)
    mat('mattress', tex=5, col=srgb(238, 238, 240), p=(0, 0.02))
    mat('duvet', tex=7, col=srgb(246, 246, 246), col2=srgb(150, 172, 196), p=(0, 0.10))     # white + dusty blue stripes
    mat('throw', tex=5, col=srgb(150, 170, 192), p=(2, 0.015))
    mat('pil_white', tex=3, col=srgb(247, 247, 246), rough=0.9, p=(0.04,))
    mat('pil_blue', tex=6, col=srgb(150, 172, 196))
    mat('pil_sand', tex=6, col=srgb(228, 212, 188))
    mat('cushion', tex=6, col=srgb(146, 168, 194))
    mat('plush', tex=6, col=srgb(236, 214, 190))
    mat('seat_fab', tex=6, col=srgb(150, 172, 196))
    mat('runner', tex=7, col=srgb(150, 172, 196), col2=srgb(240, 238, 232), p=(1, 0.10))
    mat('rug', tex=7, col=srgb(242, 238, 230), col2=srgb(160, 180, 202), p=(1, 0.14))
    mat('backdrop', tex=9, emis=(1.75, 1.75, 1.75), p=(0.0, 0.0))
    mat('bulb', col=(0, 0, 0), emis=(9.0, 8.2, 6.6))
    mat('led', col=(0, 0, 0), emis=(6.0, 5.4, 4.4))
    mat('led_off', col=srgb(236, 236, 234))
    mat('shade', col=srgb(246, 244, 240), rough=0.8)
    mat('ceramic', col=srgb(244, 243, 240), rough=0.22, f0=0.04, glossy=True)
    mat('blackm', col=srgb(52, 52, 56), rough=0.4, f0=0.04, glossy=True)
    mat('screen', tex=3, col=srgb(40, 40, 44), emis=(0.62, 0.74, 0.92), p=(0.05,))
    mat('keys', tex=10, col=srgb(236, 236, 236), col2=srgb(206, 206, 210), p=(0.019,))
    mat('leaf', col=srgb(70, 118, 64)); mat('leaf2', col=srgb(100, 146, 78))
    mat('denim', tex=3, col=srgb(92, 120, 164), rough=0.85, p=(0.06,))
    for nm, c in (('bin_blue', (150, 172, 196)), ('bin_sand', (226, 206, 172)), ('bin_grey', (204, 206, 210)),
                  ('bin_sage', (170, 190, 160)), ('bin_rose', (226, 178, 172))):
        mat(nm, tex=5, col=srgb(*c), p=(2, 0.012))
    for nm, c in (('c_red', (214, 92, 80)), ('c_blue', (90, 138, 200)), ('c_yel', (240, 196, 80)), ('c_grn', (110, 170, 120)),
                  ('c_pink', (232, 150, 170)), ('c_wht', (246, 244, 240)), ('c_tan', (196, 150, 108)), ('c_navy', (60, 74, 110)),
                  ('c_teal', (70, 160, 160)), ('c_grey', (150, 152, 158))):
        mat(nm, col=srgb(*c), rough=0.55)
    mat('sole', col=srgb(246, 246, 244), rough=0.5)
    mat('leather', col=srgb(176, 124, 84), rough=0.45, f0=0.04, glossy=True)
    mat('art_a', tex=7, col=srgb(244, 240, 232), col2=srgb(150, 172, 196), p=(2, 0.2))


def kit_looks():
    """Blender look (realism kit): Poly Haven floor, oak, plaster, marble and fabrics. The preview keeps roomkit colours."""
    if ph is None or not KIT:
        return
    ph.texture('floor', 'laminate_floor_02', rot=90, tint=srgb(224, 202, 170), tint_amount=0.75, rough=0.9)
    oak = srgb(218, 190, 154)
    for i, ax in enumerate('xyz'):
        ph.texture(f'oak_{ax}', 'oak_veneer_01', tile=0.40, tint=oak, tint_amount=0.93, grain=i, rough=0.85, normal=0.4)
    ph.texture('wall', 'white_plaster_02', tile=1.6, tint=rk.MATS[rk.MATIDX['wall']][1:4], detail=0.18, normal=0.3)
    ph.texture('marble', 'marble_01', tile=0.8, tint=srgb(242, 242, 240), tint_amount=0.6, rough=0.6, detail=0.6)
    for m, tex, tile in (('mattress', 'cotton_jersey', 0.15), ('pil_white', 'rough_linen', 0.2), ('pil_blue', 'rough_linen', 0.2),
                         ('pil_sand', 'rough_linen', 0.2), ('cushion', 'rough_linen', 0.25), ('seat_fab', 'rough_linen', 0.2),
                         ('plush', 'knitted_fleece', 0.12), ('throw', 'knitted_fleece', 0.15), ('denim', 'denim_fabric', 0.2)):
        ph.texture(m, tex, tile=tile, tint=rk.MATS[rk.MATIDX[m]][1:4], detail=0.5, normal=0.8)
        ph.shade(m, sheen=0.35)
    for nm in [n for n in rk.MATIDX if n.startswith('bin_')]:
        ph.texture(nm, 'rough_linen', tile=0.2, tint=rk.MATS[rk.MATIDX[nm]][1:4], detail=0.7, normal=1.0)
    for m in ('duvet', 'rug'):
        ph.shade(m, sheen=0.3)
    ph.texture('leather', 'brown_leather', tile=0.3, tint=rk.MATS[rk.MATIDX['leather']][1:4], detail=0.6)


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


def plush_bear(inst, c, m, s=1.0, yaw=0.0):
    """A soft toy (body, head, round ears, arms) with no face print."""
    x, y, z = c
    M = T(x, y, z) @ R('z', math.radians(yaw))
    P = [ellipsoid((0, 0, 0.075 * s), (0.07 * s, 0.06 * s, 0.08 * s), 14), ellipsoid((0, 0.005, 0.18 * s), (0.06 * s, 0.055 * s, 0.055 * s), 14)]
    for sg in (-1, 1):
        P.append(ellipsoid((sg * 0.042 * s, 0.0, 0.228 * s), (0.022 * s, 0.012 * s, 0.022 * s), 8))
        P.append(ellipsoid((sg * 0.07 * s, 0.02 * s, 0.09 * s), (0.022 * s, 0.022 * s, 0.045 * s), 8))
        P.append(ellipsoid((sg * 0.035 * s, 0.05 * s, 0.02 * s), (0.026 * s, 0.034 * s, 0.022 * s), 8))
    for PN in P:
        add(inst, xform(PN, M), m)
    add(inst, xform(ellipsoid((0, 0.055 * s, 0.172 * s), (0.02 * s, 0.014 * s, 0.016 * s), 8), M), 'pil_sand')


def placed(fn, inst, M):
    """Run fn('_tmp') (it builds a prop at the origin into piece '_tmp'), then move those triangles into `inst` by M."""
    fn('_tmp')
    parts = rk.INST.pop('_tmp'); rk.ORDER.remove('_tmp')
    if inst not in rk.INST:
        rk.INST[inst] = []; rk.ORDER.append(inst)
    Rm = M[:3, :3].astype(np.float32); tv = M[:3, 3].astype(np.float32)
    for P, N, mi in parts:
        rk.INST[inst].append(((P @ Rm.T + tv).astype(np.float32), (N @ Rm.T).astype(np.float32), mi))


def shoe(inst, x, y, z, m, yaw=0.0, L=0.25, Wd=0.09, hgt=0.085):
    """A trainer: a sole plus a rounded upper, toe toward +y before yaw."""
    M = T(x, y, z) @ R('z', math.radians(yaw))
    add(inst, xform(rbox((0, 0, 0.012), (Wd, L, 0.024), 0.01, 3), M), 'sole')
    add(inst, xform(ellipsoid((0, -0.02, 0.024 + hgt * 0.45), (Wd * 0.46, L * 0.42, hgt * 0.55), 12), M), m)
    add(inst, xform(ellipsoid((0, L * 0.30, 0.03), (Wd * 0.42, L * 0.2, 0.03), 10), M), m)


def shoe_pair(inst, x, y, z, m, yaw=0.0, L=0.25):
    for dx in (-0.055, 0.055):
        a = math.radians(yaw)
        shoe(inst, x + dx * math.cos(a), y - dx * math.sin(a), z, m, yaw, L)


def bag(inst, c, size, m, handle='alu', yaw=0.0):
    """A soft handbag: a rounded body plus a strap loop."""
    x, y, z = c
    w, d, h = size
    M = T(x, y, z) @ R('z', math.radians(yaw))
    add(inst, xform(rbox((0, 0, h / 2), (w, d, h), min(w, d) * 0.3, 4), M), m)
    pts = [(-w * 0.32, 0, h * 0.96)] + [(-w * 0.32 * math.cos(a), 0, h + h * 0.55 * math.sin(a)) for a in np.linspace(0.2, math.pi - 0.2, 7)] + [(w * 0.32, 0, h * 0.96)]
    add(inst, xform(tube(pts, 0.008, 6), M), handle)


def cap(inst, c, m, yaw=0.0):
    """A baseball cap: a half-ellipsoid crown and a flat brim (no logo)."""
    x, y, z = c
    M = T(x, y, z) @ R('z', math.radians(yaw))
    add(inst, xform(lathe([(0.0, 0.0), (0.085, 0.0), (0.083, 0.03), (0.07, 0.06), (0.04, 0.08), (0.0, 0.085)], 20, (0, 0)), M), m)
    add(inst, xform(rbox((0, 0.10, 0.006), (0.15, 0.09, 0.008), 0.004, 3), M), m)


def scarf_roll(inst, c, r, L, m, axis='x'):
    x, y, z = c
    a = (L / 2, 0, 0) if axis == 'x' else (0, L / 2, 0)
    add(inst, tube([(x - a[0], y - a[1], z + r), (x + a[0], y + a[1], z + r)], r, 14), m)


def plant(inst, cx, cy, z0, r, h, rng, n=9, pot='ceramic'):
    add(inst, lathe([(0, z0), (r * 0.8, z0), (r, z0 + h), (r * 1.06, z0 + h + 0.006), (0, z0 + h + 0.006)], 20, (cx, cy)), pot)
    for k in range(n):
        a = 2 * math.pi * k / n + rng.uniform(-0.25, 0.25)
        lean = rng.uniform(0.3, 0.8)
        L = rng.uniform(0.07, 0.13) * (r / 0.05)
        c = np.array([cx + math.cos(a) * L * 0.4 * lean, cy + math.sin(a) * L * 0.4 * lean, z0 + h + L * 0.55])
        add(inst, xform(ellipsoid(c, (0.016, 0.016, L * 0.55), 7), about(c, R('z', a) @ R('x', lean * 0.6))), 'leaf' if k % 2 else 'leaf2')


# ------------------------------------------------------------------------------------------- shell
def build_shell():
    r = 'room'
    add(r, box(-0.3, -0.3, -0.25, W + 0.3, D + 0.3, -0.012), 'plinth')
    add(r, box(0, 0, -0.012, W, D, 0.0), 'floor')
    add('ceil', box(-0.3, -0.3, H, W + 0.3, D + 0.3, H + 0.12), 'ceiling')
    add('ground', box(-25, -25, -0.32, 25, 25, -0.27), 'ground')
    add(r, box(-0.3, -0.3, -0.25, 0, D + 0.3, H + 0.12), 'wall')                                   # west
    add(r, box(W, -0.3, -0.25, W + 0.3, D + 0.3, H + 0.12), 'wall')                                # east
    # south wall with the door opening x 0.60..1.10, z 0..2.05
    add(r, box(0, -0.3, -0.25, 0.60, 0, H + 0.12), 'wall')
    add(r, box(1.10, -0.3, -0.25, W, 0, H + 0.12), 'wall')
    add(r, box(0.60, -0.3, 2.05, 1.10, 0, H + 0.12), 'wall')
    add(r, box(0.60, -0.3, -0.25, 1.10, -0.06, 2.05), 'white_cab')                                   # the closed door leaf
    add(r, box(0.62, -0.06, 0.0, 1.08, -0.04, 2.03), 'white_cab')
    add(r, box(0.995, -0.04, 0.98, 1.005, 0.0, 1.0), 'alu')
    add(r, tube([(1.0, 0.0, 0.99), (0.90, 0.02, 0.99)], 0.009, 8), 'alu')                         # lever handle
    for b in (box(0.58, -0.06, 0.0, 0.60, 0.012, 2.07), box(1.10, -0.06, 0.0, 1.12, 0.012, 2.07), box(0.60, -0.06, 2.05, 1.10, 0.012, 2.07)):
        add(r, b, 'white_in')                                                                       # door trim
    # north wall with the window (opening WX0..WX1, WZ0..WZ1), thickness 0.25
    add(r, box(0, D, -0.25, WX0, D + 0.25, H + 0.12), 'wall')
    add(r, box(WX1, D, -0.25, W, D + 0.25, H + 0.12), 'wall')
    add(r, box(WX0, D, -0.25, WX1, D + 0.25, WZ0 - 0.03), 'wall')
    add(r, box(WX0, D, WZ1, WX1, D + 0.25, H + 0.12), 'wall')
    add(r, box(WX0 - 0.03, D - 0.03, WZ0 - 0.03, WX1 + 0.03, D + 0.25, WZ0), 'marble')            # stone sill
    fy0, fy1 = D + 0.15, D + 0.20
    xm = (WX0 + WX1) / 2
    for b in (box(WX0, fy0, WZ0, WX0 + 0.045, fy1, WZ1), box(WX1 - 0.045, fy0, WZ0, WX1, fy1, WZ1),
              box(WX0 + 0.045, fy0, WZ1 - 0.045, WX1 - 0.045, fy1, WZ1), box(WX0 + 0.045, fy0, WZ0, WX1 - 0.045, fy1, WZ0 + 0.045),
              box(xm - 0.02, fy0, WZ0 + 0.045, xm + 0.02, fy1, WZ1 - 0.045)):
        add(r, b, 'white_cab')
    for b in (box(WX0, D, WZ0, WX0 + 0.008, fy0, WZ1), box(WX1 - 0.008, D, WZ0, WX1, fy0, WZ1),
              box(WX0 + 0.008, D, WZ1 - 0.008, WX1 - 0.008, fy0, WZ1)):
        add(r, b, 'white_in')                                                                       # reveals
    add('backdrop', box(-10, D + 4.0, -5, 12, D + 4.05, 9), 'backdrop')
    # venetian blinds inside the opening, tilted open (they throw slatted sun)
    xa, xb = WX0 + 0.012, WX1 - 0.012
    yb = D + 0.06
    add(r, rbox(((xa + xb) / 2, yb, WZ1 - 0.03), (xb - xa, 0.05, 0.045), 0.006, 3), 'slat')
    top, bot = WZ1 - 0.075, WZ0 + 0.05
    for i in range(NSL):
        z = top - i * (top - bot) / (NSL - 1)
        add(r, xform(box(xa + 0.004, -0.016, -0.0015, xb - 0.004, 0.016, 0.0015), T(0, yb, z) @ R('x', math.radians(16))), 'slat')
    add(r, rbox(((xa + xb) / 2, yb, bot - 0.025), (xb - xa - 0.006, 0.038, 0.014), 0.005, 3), 'slat')
    # skirting on the open walls
    for b in (box(0.0, 3.705, 0.0, 0.012, SEAT_Y, 0.06), box(W - 0.012, 1.17, 0.0, W, SEAT_Y, 0.06)):
        add(r, b, 'white_cab')


# ------------------------------------------------------------------------------------------- storage stairs
DR_INNER = {}                                    # drawer name -> (x0, x1, y0, y1, z0) of its floor (closed)


def build_stairs(rng):
    t = 0.018
    for c, (ya, yb) in enumerate(COLS):
        nm = f'st{c}'
        ym = ya + 0.2
        zl, zu = TOPS[2 * c], TOPS[2 * c + 1]
        add(nm, box(t, ya, 0.0, SX, ya + t, zl - t), 'white_cab')                          # south partition (to the lower top)
        add(nm, box(t, ym, zl, SX, ym + t, zu - t), 'white_cab')                           # riser between the two steps
        add(nm, box(t, ya, zl - t, SX, ym, zl), 'white_cab')                               # lower top plate
        add(nm, box(t, ym, zu - t, SX, yb, zu), 'white_cab')                               # upper top plate
        add(nm, box(0.0, ya, 0.0, t, ym, zl), 'white_cab')                                 # back (against the west wall)
        add(nm, box(0.0, ym, 0.0, t, yb, zu), 'white_cab')
        add(nm, box(t, ya + t, 0.0, SX, yb, 0.02), 'plinth')
        if c == 2:
            add(nm, box(t, yb - t, 0.0, SX, yb, zu - t), 'white_cab')                     # north end panel
        # the fixed white strip on the upper step's face, and a strip on the lower step above the drawers
        add(nm, box(SX, ym + 0.002, zl + 0.002, SX + 0.018, yb - 0.002, zu - 0.002), 'white_cab')
        for i in range(2):                                                                 # oak treads (they clack on)
            k = 2 * c + i
            y0 = 0.05 + 0.2 * k
            wood(f'tr{k}', 0.0, y0, TOPS[k], SX + 0.025, y0 + 0.2, TOPS[k] + 0.03, 'oak')
    for nm, (c, z0, z1) in DRAWERS.items():
        ya, yb = COLS[c]
        add(nm, box(SX, ya + 0.003, z0, SX + 0.018, yb - 0.003, z1), 'oak_y')
        add(nm, box(SX + 0.018, ya + 0.10, z1 - 0.035, SX + 0.026, yb - 0.10, z1 - 0.025), 'alu')
        b0, b1 = ya + 0.02, yb - 0.02
        xa, xb = 0.05, SX
        add(nm, box(xa, b0, z0 + 0.008, xb, b1, z0 + 0.02), 'white_in')
        hh = min(z1 - 0.02, z0 + 0.20)
        for bb in (box(xa, b0, z0 + 0.02, xb, b0 + 0.01, hh), box(xa, b1 - 0.01, z0 + 0.02, xb, b1, hh),
                   box(xa, b0 + 0.01, z0 + 0.02, xa + 0.01, b1 - 0.01, hh)):
            add(nm, bb, 'white_in')
        DR_INNER[nm] = (xa + 0.01, xb, b0 + 0.01, b1 - 0.01, z0 + 0.02)
    # A0: four pairs of trainers
    x0, x1, y0, y1, z0 = DR_INNER['sa0']
    for k, m in enumerate(('c_red', 'c_blue', 'c_yel', 'c_teal')):
        shoe_pair(f'sa0_s{k}', x0 + 0.08 + (k % 2) * 0.26, y0 + 0.09 + (k // 2) * 0.18, z0, m, yaw=90, L=0.24)
    # B1: folded jeans, three stacks
    x0, x1, y0, y1, z0 = DR_INNER['sb1']
    blues = [(70, 96, 140), (100, 130, 172), (130, 160, 196), (56, 70, 100), (150, 176, 206)]
    for k in range(4):
        kp.folded(f'sb1_f{k}', x0 + 0.075 + k * 0.125, (y0 + y1) / 2, z0, (0.12, 0.32, 0.04), [blues[(k + j) % 5] for j in range(5)], 5, rng,
                  axis='y', tex='denim_fabric')
    # C1: bags (a tote, a backpack, a small handbag)
    x0, x1, y0, y1, z0 = DR_INNER['sc1']
    bag('sc1_b0', (x0 + 0.075, y0 + 0.16, z0), (0.27, 0.12, 0.26), 'leather', yaw=90)
    bag('sc1_b1', (x0 + 0.205, y0 + 0.16, z0), (0.28, 0.13, 0.30), 'bin_blue', handle='c_navy', yaw=90)
    bag('sc1_b2', (x0 + 0.335, y0 + 0.16, z0), (0.26, 0.12, 0.22), 'c_pink', yaw=90)
    bag('sc1_b3', (x0 + 0.455, y0 + 0.16, z0), (0.24, 0.11, 0.25), 'c_yel', handle='c_tan', yaw=90)
    # C2: caps and rolled scarves
    x0, x1, y0, y1, z0 = DR_INNER['sc2']
    for k, m in enumerate(('c_navy', 'c_wht', 'c_teal')):
        cap(f'sc2_c{k}', (x0 + 0.10 + k * 0.17, y0 + 0.12, z0), m, yaw=180)
    for k, m in enumerate(('c_red', 'c_yel', 'bin_sage', 'c_pink')):
        scarf_roll(f'sc2_r{k}', (x0 + 0.08 + k * 0.12, y0 + 0.27, z0), 0.035, 0.11, m, axis='y')
    # a slim oak handrail on the west wall over the stair
    add('rail', tube([(0.035, 0.12, 0.95), (0.035, 1.22, 2.05)], 0.018, 10), 'oak_y')
    for (yy, zz) in ((0.20, 1.03), (1.14, 1.97)):
        add('rail', box(0.0, yy - 0.02, zz - 0.02, 0.035, yy + 0.02, zz + 0.02), 'alu')


# ------------------------------------------------------------------------------------------- loft
def build_loft(rng):
    d = 'deck'
    wood(d, 0.0, LY0, LZ - 0.09, LX1, LY1, LZ, 'oak')
    add('post1', tube([(LX1 - 0.03, LY1 - 0.04, LZ), (LX1 - 0.03, LY1 - 0.04, H)], 0.009, 10), 'white_cab')     # the north corner hangs too
    add('post1', lathe(rprof(0.03, H - 0.012, H, 0.003, 3), 16, (LX1 - 0.03, LY1 - 0.04)), 'white_cab')
    add('post0', tube([(LX1 - 0.03, LY0 + 0.04, LZ), (LX1 - 0.03, LY0 + 0.04, H)], 0.009, 10), 'white_cab')     # steel hanger rod (the south corner hangs)
    add('post0', lathe(rprof(0.03, H - 0.012, H, 0.003, 3), 16, (LX1 - 0.03, LY0 + 0.04)), 'white_cab')
    # slatted guard rail: east edge (y 1.62..LY1) and north edge
    g = 'grail'
    wood(g, LX1 - 0.03, 1.62, LZ + 0.40, LX1, LY1, LZ + 0.44, 'oak')
    for yy in np.arange(1.64, LY1 - 0.02, 0.10):
        wood(g, LX1 - 0.025, yy, LZ, LX1 - 0.005, yy + 0.035, LZ + 0.40, 'oak')
    add(g, box(LX1 - 0.03, 1.62, LZ, LX1, 1.66, LZ + 0.40), 'oak_z')
    g2 = 'grail_n'
    wood(g2, 0.0, LY1 - 0.03, LZ + 0.40, LX1 - 0.03, LY1, LZ + 0.44, 'oak')
    for xx in np.arange(0.04, LX1 - 0.06, 0.10):
        wood(g2, xx, LY1 - 0.025, LZ, xx + 0.035, LY1 - 0.005, LZ + 0.40, 'oak')
    # mattress, duvet, pillows, throw, plush
    mx0, mx1, my0, my1 = 0.06, 0.94, 1.66, 3.63
    add('mat', rbox(((mx0 + mx1) / 2, (my0 + my1) / 2, LZ + 0.09), (mx1 - mx0, my1 - my0, 0.18), 0.05, 5), 'mattress')
    duvet('duv', mx0 - 0.01, mx1 + 0.01, my0 + 0.02, 3.12, MZ + 0.035, LZ + 0.05, 'duvet', 4, ('s', 'e'))
    pillow('pil0', (0.30, 3.45, MZ + 0.09), (0.46, 0.14, 0.32), 1.25, 'pil_white')
    pillow('pil1', (0.70, 3.45, MZ + 0.09), (0.46, 0.14, 0.32), 1.25, 'pil_white')
    pillow('pil2', (0.52, 3.30, MZ + 0.10), (0.36, 0.12, 0.28), 1.05, 'pil_blue')
    add('throw', rbox((0.50, 1.86, MZ + 0.06), (0.86, 0.30, 0.04), 0.018, 4), 'throw')
    plush_bear('bear', (0.74, 3.00, MZ + 0.04), 'plush', 1.45, yaw=200)
    # clip-on reading light on the guard rail at the head end
    rl = 'rlamp'
    add(rl, box(LX1 - 0.045, 3.38, LZ + 0.36, LX1 + 0.015, 3.44, LZ + 0.46), 'c_wht')
    add(rl, tube([(LX1 - 0.02, 3.41, LZ + 0.46), (LX1 - 0.05, 3.41, LZ + 0.62), (LX1 - 0.16, 3.41, LZ + 0.64)], 0.006, 8), 'alu')
    add(rl, xform(lathe([(0.0, 0.0), (0.028, 0.0), (0.042, -0.06), (0.040, -0.064)], 20, (0, 0)), T(LX1 - 0.18, 3.41, LZ + 0.65)), 'shade')
    add('rlamp_on', ellipsoid((LX1 - 0.18, 3.41, LZ + 0.60), (0.014, 0.014, 0.014), 8), 'bulb')
    # wall ledge over the bed (books and a small plant)
    wood('ledge', 0.0, 2.30, 2.22, 0.13, 3.30, 2.245, 'oak')
    kp.books('ledge_bk', 0.005, 2.34, 2.245, 12, rng, along='y', depth=0.12, h=(0.15, 0.22))
    # LED strip under the deck edge (off / on)
    add('led_off', box(0.92, LY0 + 0.10, LZ - 0.100, 0.98, LY1 - 0.10, LZ - 0.092), 'led_off')
    add('led_on', box(0.92, LY0 + 0.10, LZ - 0.101, 0.98, LY1 - 0.10, LZ - 0.093), 'led')


# ------------------------------------------------------------------------------------------- desk run under the loft
def build_desk(rng):
    dn = 'desk'
    wood(dn, 0.0, DY0, DZ - 0.03, 0.58, DY1, DZ, 'oak')
    add(dn, box(0.0, DY0, 0.0, 0.56, DY0 + 0.02, DZ - 0.03), 'white_cab')                  # south side panel
    add(dn, box(0.0, DY1 - 0.02, 0.0, 0.56, DY1, DZ - 0.03), 'white_cab')                  # north side panel
    add(dn, box(0.0, DY0 + 0.02, DZ - 0.17, 0.02, DY1 - 0.02, DZ - 0.03), 'white_in')
    dr = 'ddr'                                                                            # drawer under the top (south end)
    add(dr, box(0.56, DY0 + 0.03, DZ - 0.15, 0.578, 2.10, DZ - 0.035), 'white_cab')
    add(dr, box(0.578, 1.70, DZ - 0.08, 0.586, 1.86, DZ - 0.07), 'alu')
    add(dr, box(0.06, DY0 + 0.05, DZ - 0.145, 0.56, 2.08, DZ - 0.133), 'white_in')
    for j, col in enumerate(('c_red', 'c_blue', 'c_yel', 'c_grn', 'c_pink', 'c_teal', 'c_navy')):
        yy = DY0 + 0.10 + j * 0.035
        add('ddr_c', tube([(0.32, yy, DZ - 0.127), (0.49, yy, DZ - 0.127)], 0.0055, 6), col)
    kp.boxed('ddr_c', (0.22, 1.86, DZ - 0.133), (0.20, 0.14, 0.05), print_='geo', palette='fresh', seed=81, yaw=0)
    add('ddr_c', box(0.14, 1.66, DZ - 0.133, 0.30, 1.78, DZ - 0.12), 'art_a')
    # two shelves on the west wall above the desk
    for j, z in enumerate((1.04, 1.36)):
        wood(f'wsh{j}', 0.0, DY0 + 0.02, z, 0.26, DY1 - 0.02, z + 0.022, 'oak')
        e = kp.books(f'wbk{j}', 0.02, DY0 + 0.06, z + 0.022, 11 if j == 0 else 9, rng, along='y', depth=0.20, h=(0.17, 0.24))
        add(f'wbx{j}', rbox((0.13, e + 0.16, z + 0.022 + 0.08), (0.22, 0.24, 0.16), 0.012, 3), ('bin_sand', 'bin_blue')[j])
        kp.jar(f'wbx{j}', (0.12, DY1 - 0.12, z + 0.022), 0.05, 0.17, ('candy', 'coffee')[j])
        kp.boxed(f'wbx{j}', (0.12, DY1 - 0.26, z + 0.022), (0.16, 0.10, 0.20), print_=('dots', 'check')[j], palette=('pastel', 'fresh')[j],
                 seed=70 + j, yaw=90)
    # monitor (soft abstract screen, no text), keyboard, lamp, mug
    mn = 'mon'
    add(mn, lathe(rprof(0.08, DZ, DZ + 0.012, 0.004, 3), 24, (0.30, 2.15)), 'c_wht')
    add(mn, box(0.295, 2.135, DZ + 0.01, 0.31, 2.165, DZ + 0.16), 'c_wht')
    add(mn, box(0.31, 1.86, DZ + 0.12, 0.33, 2.44, DZ + 0.46), 'c_wht')
    add(mn, box(0.33, 1.875, DZ + 0.135, 0.333, 2.425, DZ + 0.445), 'screen')
    add('kbd', box(0.40, 1.98, DZ, 0.53, 2.32, DZ + 0.012), 'keys')
    add('kbd', rbox((0.46, 2.42, DZ + 0.01), (0.06, 0.035, 0.02), 0.008, 3), 'c_wht')
    ln = 'dlamp'
    lx, ly = 0.12, 2.70
    add(ln, lathe(rprof(0.06, DZ, DZ + 0.016, 0.005, 3), 28, (lx, ly)), 'ceramic')
    add(ln, tube([(lx, ly, DZ + 0.01), (lx + 0.02, ly, DZ + 0.36), (lx + 0.16, ly, DZ + 0.42)], 0.008, 10), 'alu')
    add(ln, xform(lathe([(0.0, 0.0), (0.03, 0.0), (0.05, -0.08), (0.048, -0.085)], 24, (0, 0)), T(lx + 0.18, ly, DZ + 0.45)), 'shade')
    add('dlamp_on', ellipsoid((lx + 0.18, ly, DZ + 0.38), (0.018, 0.018, 0.018), 8), 'bulb')
    add('mug', lathe([(0, DZ), (0.036, DZ), (0.038, DZ + 0.10), (0.034, DZ + 0.10), (0.032, DZ + 0.01), (0, DZ + 0.01)], 22, (0.46, 1.70)), 'pil_blue')
    # chair (faces west, back to the east)
    cx, cy = CHAIR
    ch = 'chair'
    add(ch, rbox((cx, cy, 0.44), (0.40, 0.40, 0.05), 0.02, 3), 'seat_fab')
    for (dx, dy) in ((-0.16, -0.17), (0.16, -0.17), (-0.16, 0.17), (0.16, 0.17)):
        add(ch, tube([(cx + dx * 1.08, cy + dy * 1.08, 0.0), (cx + dx, cy + dy, 0.415)], 0.014, 8), 'oak_z')
    for dy in (-0.17, 0.17):
        add(ch, tube([(cx + 0.17, cy + dy, 0.415), (cx + 0.21, cy + dy, 0.84)], 0.013, 8), 'oak_z')
    add(ch, rbox((cx + 0.205, cy, 0.75), (0.03, 0.38, 0.15), 0.012, 3), 'oak_y')
    # cubby tower (x 0..0.45, y 2.90..3.66, under the deck): 3 rows x 2 columns of fabric bins
    ct = 'cub'
    y0, y1, zt = 2.90, 3.66, 1.60
    add(ct, box(0.0, y0, 0.0, 0.45, y0 + 0.02, zt), 'white_cab')
    add(ct, box(0.0, y1 - 0.02, 0.0, 0.45, y1, zt), 'white_cab')
    add(ct, box(0.0, y0 + 0.02, 0.0, 0.02, y1 - 0.02, zt), 'white_in')
    ym = (y0 + y1) / 2
    add(ct, box(0.02, ym - 0.01, 0.03, 0.45, ym + 0.01, zt - 0.02), 'white_cab')
    for z in (0.0, 0.53, 1.06, zt - 0.02):
        add(ct, box(0.02, y0 + 0.02, z, 0.45, y1 - 0.02, z + 0.02 + (0.01 if z == 0.0 else 0.0)), 'white_cab')
    bins = ('bin_blue', 'bin_sand', 'bin_grey', 'bin_sage', 'bin_rose', 'bin_blue')
    k = 0
    for row, z in enumerate((0.03, 0.55, 1.08)):
        for col, (ya, yb) in enumerate(((y0 + 0.02, ym - 0.01), (ym + 0.01, y1 - 0.02))):
            nm = f'bin{k}'
            if row == 2 and col == 1:
                kp.books(nm, 0.06, ya + 0.02, z, 9, rng, along='y', depth=0.30, h=(0.20, 0.30))
            else:
                add(nm, rbox((0.24, (ya + yb) / 2, z + 0.15), (0.36, yb - ya - 0.03, 0.30), 0.006, 3), bins[k])
                for i2, cm in enumerate((('c_teal', 'c_yel'), ('c_pink', 'c_wht'), ('c_navy', 'c_red'), ('c_grn', 'c_tan'), ('c_blue', 'c_pink'))[k % 5]):
                    add(nm, tube([(0.10 + 0.13 * i2, ya + 0.04, z + 0.31), (0.10 + 0.13 * i2, yb - 0.04, z + 0.31)], 0.035, 12), cm)
                add(nm, box(0.42, (ya + yb) / 2 - 0.05, z + 0.24, 0.425, (ya + yb) / 2 + 0.05, z + 0.26), 'leather')
            k += 1
    # floating oak shelves on the east wall (y 3.05..3.75): books, baskets, a vase
    for j, z in enumerate((1.45, 1.80)):
        sn = f'esh{j}'
        wood(sn, W - 0.20, 3.05, z, W, 3.75, z + 0.022, 'oak')
        if j == 0:
            kp.books(sn + '_c', W - 0.18, 3.08, z + 0.022, 10, rng, along='y', depth=0.16, h=(0.16, 0.23))
            add(sn + '_c', rbox((W - 0.10, 3.55, z + 0.022 + 0.07), (0.17, 0.22, 0.14), 0.015, 3), 'bin_sage')
        else:
            add(sn + '_c', lathe([(0, z + 0.022), (0.05, z + 0.022), (0.065, z + 0.12), (0.035, z + 0.22), (0.04, z + 0.24), (0, z + 0.24)],
                                 24, (W - 0.10, 3.15)), 'ceramic')
            kp.boxed(sn + '_c', (W - 0.10, 3.40, z + 0.022), (0.14, 0.18, 0.16), print_='geo', palette='pastel', seed=91, yaw=90)
            add(sn + '_c', rbox((W - 0.10, 3.62, z + 0.022 + 0.06), (0.16, 0.18, 0.12), 0.015, 3), 'bin_blue')
    add('art', box(W - 0.02, 2.05, 1.30, W, 2.65, 1.90), 'oak_x')
    add('art', box(W - 0.023, 2.07, 1.32, W - 0.02, 2.63, 1.88), 'art_a')
    add('rug', rbox((1.08, 2.70, 0.006), (0.72, 1.60, 0.012), 0.005, 3), 'rug')
    add('runner', rbox((0.84, 1.15, 0.006), (0.40, 1.50, 0.012), 0.005, 3), 'runner')


# ------------------------------------------------------------------------------------------- pull-out wardrobes
WD_JACKET = None


def tee_into(inst, M, x, y, z_rail, col, **kw):
    placed(lambda nm: kp.tee(nm, 0.0, 0.0, z_rail, col, axis='y', **kw), inst, T(x, y, 0.0) @ M)


def build_wardrobes(rng):
    global WD_JACKET
    s = 'wd_shell'
    add(s, box(WDX, 0.04, 2.47, W, 1.16, H - 0.002), 'white_cab')                         # bulkhead above the units
    add(s, box(WDX, 1.14, 0.0, W, 1.16, 2.47), 'white_cab')                               # north end panel
    add(s, box(WDX, 0.04, 0.0, W, 0.06, 2.47), 'white_cab')                               # south end panel
    add(s, box(WDX + 0.02, 0.06, 0.0, W, 1.14, 0.012), 'plinth')
    add(s, box(W - 0.012, 1.80, 1.80, W, 1.84, 1.86), 'oak_z')
    add(s, tube([(W - 0.012, 1.82, 1.83), (W - 0.05, 1.82, 1.83), (W - 0.06, 1.82, 1.85)], 0.006, 8), 'alu')
    for k, (ya, yb) in enumerate((U1Y, U2Y)):
        u = f'u{k + 1}'
        add(u, box(WDX, ya + 0.002, 0.02, WDX + 0.02, yb - 0.002, 2.45), 'white_cab')     # flush front
        add(u, box(WDX - 0.012, yb - 0.05, 0.95, WDX, yb - 0.035, 1.45), 'alu')           # slim pull at the north edge
        add(u, box(W - 0.02, ya + 0.004, 0.02, W - 0.002, yb - 0.004, 2.45), 'white_in')  # back
        add(u, box(WDX + 0.02, ya + 0.004, 0.02, W - 0.02, yb - 0.004, 0.05), 'oak_x')    # floor
        add(u, box(WDX + 0.02, ya + 0.004, 2.42, W - 0.02, yb - 0.004, 2.45), 'white_in') # top
        add(u, box(WDX + 0.02, ya + 0.004, 0.0, WDX + 0.06, yb - 0.004, 0.02), 'alu')     # runner
    # U2: two hanging rails along x, garments shingled (turned 25 degrees so their faces read), shoes on the floor
    ya, yb = U2Y
    yc = (ya + yb) / 2
    for z in (2.30, 1.24):
        add('u2', tube([(WDX + 0.02, yc, z), (W - 0.02, yc, z)], 0.011, 10), 'alu')
    top_cols = [(226, 128, 118), (246, 244, 240), (150, 172, 196), (240, 196, 80), (110, 170, 120), (232, 150, 170)]
    prints = [None, None, 'stripes', None, None, None]
    xs = np.linspace(WDX + 0.10, W - 0.16, 6)
    Mr = R('z', math.radians(25))
    for j, xx in enumerate(xs):
        tee_into('u2_top', Mr, xx, yc, 2.30, top_cols[j], print_=prints[j], seed=j, length=(0.70, 0.86, 0.62, 0.92, 0.66, 0.80)[j],
                 width=0.36)
    WD_JACKET = (W - 0.07, yc)
    tee_into('jacket', Mr, WD_JACKET[0], yc, 2.30, (92, 120, 164), print_=None, length=0.68, width=0.40)
    low_cols = [(60, 74, 110), (196, 182, 160), (90, 138, 200), (176, 124, 84), (150, 152, 158), (246, 244, 240), (214, 92, 80)]
    for j, xx in enumerate(np.linspace(WDX + 0.09, W - 0.09, 7)):
        tee_into('u2_low', Mr, xx, yc, 1.24, low_cols[j], print_=(None, None, None, 'stripes', None, None, None)[j], seed=10 + j,
                 length=0.52 + 0.06 * (j % 3), width=0.34)
    for j, m in enumerate(('c_wht', 'leather', 'c_navy')):
        shoe_pair('u2_shoe', (WDX + W) / 2, yc - 0.17 + 0.17 * j, 0.05, m, yaw=90, L=0.24)
    # U1: five shelves of folded stacks (fold rolls to the north), shoes and a shoe box below
    ya, yb = U1Y
    yc = (ya + yb) / 2
    zs = (0.42, 0.84, 1.26, 1.68, 2.06)
    for z in zs:
        add('u1', box(WDX + 0.02, ya + 0.004, z - 0.02, W - 0.02, yb - 0.004, z), 'white_in')
    pal = [[(226, 128, 118), (246, 244, 240), (240, 196, 80)], [(150, 172, 196), (60, 74, 110), (246, 244, 240)],
           [(110, 170, 120), (232, 150, 170), (196, 182, 160)], [(90, 138, 200), (240, 196, 80), (214, 92, 80)],
           [(246, 244, 240), (150, 152, 158), (70, 160, 160)]]
    for k, z in enumerate(zs):
        n = 5 if k < 4 else 4
        def fold(nm, k=k, n=n):
            kp.folded(nm, 0.0, 0.0, 0.0, (0.34, 0.30, 0.045), [pal[k][(j + k) % 3] for j in range(5)], n, rng, axis='x',
                      prints=([None, 'stripes', None] if k % 2 else [None, None, 'dots']))
        placed(fold, f'u1_f{k}', T((WDX + W) / 2, yc, z) @ R('z', math.pi))
    for j, m in enumerate(('c_pink', 'c_wht')):
        shoe_pair('u1_shoe', (WDX + W) / 2, yc + 0.06 + 0.13 * j, 0.05, m, yaw=90, L=0.24)
    kp.boxed('u1_shoe', ((WDX + W) / 2, yc - 0.12, 0.05), (0.36, 0.20, 0.13), print_='stripes', palette='pastel', seed=95, yaw=0)


# ------------------------------------------------------------------------------------------- window seat
def build_seat(rng):
    s = 'seat'
    y0, y1 = SEAT_Y, D
    add(s, box(0.0, y0, 0.0, 0.02, y1, SEAT_Z), 'white_cab')
    add(s, box(W - 0.02, y0, 0.0, W, y1, SEAT_Z), 'white_cab')
    add(s, box(0.02, y0, 0.0, W - 0.02, y1, 0.03), 'plinth')
    add(s, box(0.02, y1 - 0.02, 0.03, W - 0.02, y1, SEAT_Z), 'white_in')
    add(s, box(0.79, y0, 0.03, 0.81, y1 - 0.02, SEAT_Z), 'white_cab')
    add(s, box(0.02, y0, SEAT_Z - 0.02, W - 0.02, y1 - 0.02, SEAT_Z), 'white_cab')
    add('seat_top', box(-0.0, y0 - 0.03, SEAT_Z, W, y1, SEAT_Z + 0.04), 'marble')
    for k, (xa, xb) in enumerate(((0.025, 0.785), (0.815, 1.575))):
        nm = f'sd{k}'
        add(nm, box(xa + 0.002, y0 - 0.02, 0.035, xb - 0.002, y0, SEAT_Z - 0.025), 'oak_x')
        add(nm, box((xa + xb) / 2 - 0.12, y0 - 0.028, SEAT_Z - 0.07, (xa + xb) / 2 + 0.12, y0 - 0.02, SEAT_Z - 0.06), 'alu')
        add(nm, box(xa + 0.02, y0, 0.045, xb - 0.02, y1 - 0.06, 0.058), 'white_in')
        for bb in (box(xa + 0.02, y0, 0.058, xa + 0.03, y1 - 0.06, 0.30), box(xb - 0.03, y0, 0.058, xb - 0.02, y1 - 0.06, 0.30),
                   box(xa + 0.03, y1 - 0.07, 0.058, xb - 0.03, y1 - 0.06, 0.30)):
            add(nm, bb, 'white_in')
    # sd0: folded knit blankets; sd1: books standing in two rows
    x0, x1 = 0.055, 0.755
    knits = [(150, 172, 196), (238, 236, 230), (228, 212, 188), (170, 190, 160), (226, 178, 172)]
    for j in range(3):
        kp.folded(f'sd0_f{j}', x0 + 0.12 + j * 0.23, y0 + 0.24, 0.058, (0.21, 0.40, 0.06), [knits[(j + i) % 5] for i in range(5)], 3, rng,
                  axis='x', tex='knitted_fleece')
    kp.books('sd1_b', 0.85, y0 + 0.05, 0.058, 22, rng, along='x', depth=0.22, h=(0.18, 0.23))
    kp.books('sd1_b', 0.85, y0 + 0.29, 0.058, 20, rng, along='x', depth=0.20, h=(0.16, 0.22))
    # cushion, pillows, a throw
    add('cush', rbox((W / 2, (y0 + y1) / 2 + 0.01, SEAT_Z + 0.04 + 0.05), (W - 0.08, y1 - y0 - 0.05, 0.10), 0.04, 5), 'cushion')
    pillow('spil0', (0.30, 4.28, SEAT_Z + 0.35), (0.42, 0.14, 0.36), 0.30, 'pil_white')
    pillow('spil1', (1.28, 4.28, SEAT_Z + 0.35), (0.42, 0.14, 0.36), -0.30, 'pil_sand')
    pillow('spil2', (0.78, 4.26, SEAT_Z + 0.31), (0.34, 0.12, 0.28), 0.05, 'pil_blue')


# ------------------------------------------------------------------------------------------- pendant
def build_pendant():
    px, py = PEND
    add('pend', lathe(rprof(0.20, H - 0.045, H, 0.012, 4), 36, (px, py)), 'ceramic')
    add('pend_on', lathe([(0.0, H - 0.047), (0.17, H - 0.047), (0.17, H - 0.044), (0.0, H - 0.044)], 36, (px, py)), 'bulb')
    add('pend_off', lathe([(0.0, H - 0.0475), (0.17, H - 0.0475), (0.17, H - 0.0445), (0.0, H - 0.0445)], 36, (px, py)), 'led_off')


# ------------------------------------------------------------------------------------------- build
WOMAN = None
LOOK = dict(skin=(234, 196, 172), top=(226, 128, 118), bottom=(126, 152, 186), shoes=(246, 246, 244), sole=(250, 250, 250),
            hair=(58, 40, 30), hair_style='long', sleeves='short', print=None, fabric=True)


def build():
    global WOMAN
    materials()
    rng = np.random.default_rng(11)
    build_shell()
    build_stairs(rng)
    build_loft(rng)
    build_desk(rng)
    build_wardrobes(rng)
    build_seat(rng)
    build_pendant()
    add('_t', (np.array([[[0, 0, -5.0], [0.001, 0, -5.0], [0, 0.001, -5.0]]]), np.array([[[0, 0, 1.0]] * 3])), 'wall')
    WOMAN = fg.Person('w', 'woman', look=LOOK).build('stand', at=(0.80, 2.05, 180.0))
    if ph is not None and KIT:
        kit_looks()
        ph.model('splant', 'potted_plant_04', at=(1.44, 4.22, SEAT_Z + 0.04), height=0.50, yaw=30)   # the one alpha-leaf plant
        add('lplant', lathe([(0, 2.245), (0.045, 2.245), (0.055, 2.32), (0.045, 2.40), (0, 2.40)], 20, (0.065, 3.24)), 'ceramic')
        ph.model('apple', 'food_apple_01', at=(0.50, 2.62, DZ), height=0.075)
        ph.model('ebask', 'wicker_basket_01', at=(W - 0.11, 2.95, 0.0), height=0.30, yaw=90)
        ph.credits(HERE)
    else:
        plant('splant', 1.44, 4.22, SEAT_Z + 0.04, 0.07, 0.12, rng)
        plant('lplant', 0.065, 3.24, 2.245, 0.045, 0.07, rng)
        add('apple', ellipsoid((0.50, 2.62, DZ + 0.038), (0.038, 0.038, 0.038), 12), 'c_red')
        add('ebask', rbox((W - 0.11, 2.95, 0.15), (0.20, 0.30, 0.30), 0.02, 3), 'bin_sand')


# ------------------------------------------------------------------------------------------- camera
def P(x, y, z, yaw, pitch, vf=84.0):
    return dict(pos=(x, y, z), yaw=yaw, pitch=pitch, vf=vf)


def look(x, y, z, tx, ty, tz, vf=84.0):
    dx, dy, dz = tx - x, ty - y, tz - z
    return P(x, y, z, math.degrees(math.atan2(dx, dy)), math.degrees(math.atan2(dz, math.hypot(dx, dy))), vf)


# (t0, t1, (start, end), cut_in): cut_in = True means a hard cut into this station (no swing through the room)
ST = [
    (0.00, 1.90, (look(0.80, -0.03, 1.42, 0.80, 4.40, 1.15, 90), look(0.84, 0.55, 1.36, 0.82, 4.40, 1.02, 78)), False),   # 0 hook (push-in + lens punch)
    (2.10, 4.70, (look(1.15, 1.20, 0.85, 0.75, 0.25, 0.10, 82), look(1.30, 1.10, 1.00, 0.60, 0.55, 0.35, 80)), False),   # 1 stairs, low
    (4.90, 7.70, (look(1.36, 0.30, 1.75, 0.40, 1.05, 0.85, 74), look(1.42, 0.75, 1.90, 0.40, 1.00, 0.80, 76)), False),   # 2 stairs, high on C
    (7.90, 11.20, (look(1.30, 0.40, 2.35, 0.55, 3.00, 1.55, 84), look(1.25, 0.80, 2.45, 0.55, 3.20, 1.70, 82)), False),  # 3 loft A (deck slides in)
    (11.40, 13.40, (look(0.55, 1.05, 2.20, 0.55, 3.30, 1.90, 80), look(0.70, 1.35, 2.60, 0.50, 3.40, 1.85, 76)), False), # 4 loft B (rising over the stair top)
    (13.60, 14.80, (look(1.28, 3.05, 0.80, 0.20, 3.30, 0.65, 78), look(1.20, 3.30, 0.90, 0.20, 3.25, 0.70, 76)), True),  # 4b cubby bins (bin height)
    (15.00, 18.40, (look(1.25, 3.05, 1.30, 0.20, 2.05, 0.90, 80), look(1.30, 2.70, 1.25, 0.15, 2.15, 0.95, 78)), True),  # 5 desk A
    (18.60, 21.00, (look(1.20, 3.75, 1.30, 0.55, 2.10, 0.95, 80), look(1.18, 3.05, 1.05, 0.70, 1.85, 0.62, 74)), False), # 6 desk B (window end, push to the drawer)
    (21.20, 23.00, (look(1.20, 3.40, 1.55, 1.10, 0.40, 1.15, 80), look(1.15, 2.95, 1.50, 1.15, 0.40, 1.15, 80)), False), # 7 aisle south
    (23.20, 24.95, (look(1.30, 3.05, 1.45, 1.00, 0.90, 1.15, 72), look(0.95, 2.60, 1.32, 0.90, 0.88, 1.20, 64)), False), # 8 WOW A (wide on the flat wall, push in as it glides)
    (25.10, 27.00, (look(0.74, 2.80, 1.35, 1.05, 0.95, 1.45, 72), look(0.76, 2.55, 1.35, 1.02, 0.90, 1.40, 70)), False), # 8b push in: she takes the jacket
    (27.20, 30.00, (look(0.72, 2.50, 1.25, 0.90, 0.40, 0.95, 66), look(0.74, 2.25, 1.25, 0.90, 0.40, 1.00, 64)), False), # 9 WOW B (closer)
    (30.20, 33.40, (look(1.48, 2.85, 1.20, 1.00, 4.40, 0.50, 80), look(1.42, 3.15, 1.10, 0.95, 4.40, 0.50, 78)), True),  # 10 window seat
    (33.60, 35.30, (look(1.06, 1.20, 1.60, 0.30, 0.30, 1.10, 98), look(1.04, 1.21, 2.10, 0.35, 1.20, 2.00, 96)), False), # 11 climb (crane up)
    (35.50, 36.80, (look(1.45, 3.30, 2.60, 0.50, 2.55, 2.00, 80), look(1.42, 3.10, 2.62, 0.50, 2.50, 2.00, 78)), False), # 11b on the loft, 3/4 rear; lights on
    (37.00, DUR, (look(0.74, 0.08, 2.05, 0.76, 4.40, 1.35, 86), look(0.80, 0.62, 1.88, 0.78, 4.40, 1.28, 82)), True),    # 12 final wide
]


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
    if 33.60 <= t < 35.30 and WOMAN is not None:     # the climb: the camera glides but keeps its eye on her
        a, b_ = [st for st in ST if st[0] == 33.60][0][2]
        u = c01((t - 33.60) / 1.70)
        c = _pose(a, b_, u)
        q, M = woman_state(t)
        tgt = M[:3, 3] + np.array([0.0, 0.0, 0.20])
        d = tgt - np.array(c['pos'])
        c['yaw'] = math.degrees(math.atan2(d[0], d[1])); c['pitch'] = math.degrees(math.atan2(d[2], math.hypot(d[0], d[1])))
        return c
    for i, (t0, t1, (a, b), _) in enumerate(ST):
        if t < t1 or i == len(ST) - 1:
            u = c01((t - t0) / (t1 - t0))
            s = math.sin(math.pi * u / 2) if i == len(ST) - 1 else (0.55 * eoc(u / 0.25) + 0.45 * u if i == 0 else u)
            return _pose(a, b, s)
        n0, _, (na, nb), cut = ST[i + 1]
        if t < n0:
            if cut:                                  # hold-through: keep gliding, then cut
                return _pose(a, b, 1.0 + (t - t1) / (t1 - t0))
            u = smooth((t - t1) / (n0 - t1))
            A, Bc = _pose(a, b, 1.0), _pose(na, nb, 0.0)
            c = lerp_cam(A, Bc, u, lift=2.0)
            c['vfov'] = A['vfov'] + (Bc['vfov'] - A['vfov']) * u
            return c
    return _pose(*ST[-1][2], 1.0)


# ------------------------------------------------------------------------------------------- lights (fixed slots)
LSKY = (12.5, 13.2, 14.4)
LSUN = (240000.0, 200000.0, 140000.0)
LFILL = (1.9, 1.88, 1.84)
LBOX = (7.5, 7.3, 7.0)
LLAMP = (90.0, 76.0, 54.0)
SPANS = dict(st=[], wd=(0, 0), seat=(0, 0), lamp=1e9, lights=1e9)


def kk(L, f):
    return tuple(v * f for v in L)


def ramp(t, on, off=1e9, r=0.08):
    return c01((t - on) / r) * (1 - c01((t - off) / r))


def lights(mats4, vis):
    t = mats4['_t'][0, 3] if '_t' in mats4 else (0.0 if not REST else -1.0)
    on = 1.0 if REST else ramp(t, SPANS['lights'], 1e9, 0.10)
    st = max([ramp(t, a, b, 0.15) for a, b in SPANS['st']] or [0.0])
    Ls = []
    Ls.append(rect_light((WX0, D + 0.24, WZ0), (WX1 - WX0, 0, 0), (0, 0, WZ1 - WZ0), LSKY, always=1))                 # 0 sky
    sc = np.array([(WX0 + WX1) / 2, D + 0.12, (WZ0 + WZ1) / 2 + 0.1]) - SUN_DIR * 3.0
    Ls.append(spot_rect(tuple(sc), tuple(SUN_DIR), 0.07, LSUN, 0.0))                                                 # 1 sun
    Ls.append(rect_light((0.15, 0.02, 0.35), (0, 0, 2.2), (1.3, 0, 0), LFILL))                                        # 2 fill +y (south wall)
    Ls.append(rect_light((W - 0.008, 0.3, 0.35), (0, 0, 2.0), (0, 3.4, 0), kk(LFILL, 0.9)))                           # 3 fill -x (east wall)
    Ls.append(rect_light((0.1, 0.2, H - 0.01), (0, 4.0, 0), (1.4, 0, 0), kk(LFILL, 0.80)))                            # 4 ceiling fill (down)
    Ls.append(rect_light((0.06, LY0 + 0.06, LZ - 0.095), (0, LY1 - LY0 - 0.12, 0), (0.86, 0, 0), kk(LBOX, 0.62)))      # 5 under the deck (down)
    Ls.append(rect_light((0.64, 0.06, 1.62), (0, 1.18, 0), (0.42, 0, 0), kk(LBOX, 0.30 * st)))                        # 6 over the stair drawers
    a0, a1 = SPANS['wd']
    Ls.append(rect_light((0.62, 1.78, 0.25), (0.62, 0, 0), (0, 0, 2.1), kk(LFILL, 3.0 * ramp(t, a0, a1, 0.3))))       # 7 toward the wardrobes (-y)
    a0, a1 = SPANS['seat']
    Ls.append(rect_light((0.45, 3.20, 0.10), (0, 0, 1.0), (1.05, 0, 0), kk(LFILL, 1.8 * ramp(t, a0, a1, 0.3))))       # 8 toward the window seat (+y)
    Ls.append(rect_light((PEND[0] - 0.17, PEND[1] - 0.17, H - 0.05), (0, 0.34, 0), (0.34, 0, 0), kk(LBOX, 3.0 * on)))   # 9 ceiling light (down)
    Ls.append(rect_light((0.93, LY0 + 0.10, LZ - 0.102), (0, LY1 - LY0 - 0.20, 0), (0.05, 0, 0), kk(LBOX, 1.4 * on)))  # 10 LED strip (down)
    Ls.append(sphere_light((0.30, 2.70, DZ + 0.38), 0.02, kk(LLAMP, 1.0 if REST else ramp(t, SPANS['lamp'], 1e9, 0.06))))   # 11 desk lamp
    Ls.append(sphere_light((LX1 - 0.18, 3.41, LZ + 0.60), 0.015, kk(LLAMP, 0.6 * on)))                                 # 12 reading light
    Ls.append(rect_light((1.10, 0.10, 0.30), (0, 0, 2.2), (0, 1.0, 0), kk(LFILL, 2.4 * ramp(t, 33.5, 35.6, 0.3))))       # 13 climb fill (-x)
    return Ls


BLENDER = dict(
    exposure=-1.15,
    persistent=False,
    look='AgX - Medium High Contrast',
    separate=['backdrop'],
    fill_lights=[2, 3, 4, 5, 6, 7, 8, 13],
    wood_scale=(55.0, 1.6),
    bake_rect={'backdrop': (-3.0, 7.0, -2.0, 6.0)},
    bake_px={'backdrop': 0.006, 'floor': 0.0015},
    shutter=0.35,
    geo_bevel=0.004,
    geo_bevel_skip=('w_', 'room', 'ground', 'backdrop', 'ceil', 'u2_', 'u1_f', 'jacket', 'mat', 'duv', 'pil', 'spil', 'cush'),
    transparent_bounces=2,
)
if os.environ.get('NB_NOBEVEL') == '1':
    BLENDER.pop('geo_bevel', None)


# ------------------------------------------------------------------------------------------- timeline
I4 = np.eye(4)

# beat sheet (seconds)
HOOK_COLS = (0.30, 0.62, 0.80)                    # stair columns C, B, A land
TREADS_T = 1.05
DR_T = {'sa0': (2.30, 4.05), 'sb1': (2.95, 4.40), 'sc1': (5.05, 7.05), 'sc2': (5.75, 7.30)}
DECK_T = (8.05, 8.65)
DESK_T = 15.15
LAMP_T = 18.55
DDR_T = (19.85, 20.85)
WD_ARR = 21.55
U2_OUT = (23.55, 24.90)
U2_BACK = (27.40, 28.25)
U1_OUT = (28.10, 29.25)
U1_BACK = (29.45, 30.05)
SEAT_T = 30.40
SEAT_DR = {'sd0': (31.00, 32.45), 'sd1': (31.40, 32.70)}
LIGHTS_T = 36.00


def slide_fn(t0, t1, off, ease_back=0.0):
    """Offset (vector) as a function of t: 0 before t0, eases to `off` at t1 (then holds)."""
    off = np.array(off, float)

    def f(t):
        u = c01((t - t0) / (t1 - t0))
        e = eob(u, ease_back) if ease_back else smooth(u)
        return off * e
    return f


def glide(t, t_out, t_back, dist):
    """Pull-out travel 0..dist: a soft eased glide out, a hold, a glide back with a small settle."""
    if t < t_out[0]:
        return 0.0
    if t < t_out[1]:
        u = (t - t_out[0]) / (t_out[1] - t_out[0])
        e = 1 - (1 - u) ** 3 if u > 0.15 else (u / 0.15) ** 2 * 0.15 * (1 - (1 - 0.15) ** 3) / 0.15
        return dist * min(1.0, smooth(u) * 0.35 + eoc(u) * 0.65)
    tau = t - t_out[1]
    if t < t_back[0]:
        return dist + 0.006 * math.exp(-tau / 0.08) * math.sin(2 * math.pi * tau / 0.16)
    if t < t_back[1]:
        u = (t - t_back[0]) / (t_back[1] - t_back[0])
        return dist * (1 - smooth(u))
    tau = t - t_back[1]
    return -0.004 * math.exp(-tau / 0.06) * math.sin(2 * math.pi * tau / 0.12)


def timeline():
    tl = Timeline(rk, FPS)
    tl.custom('_t', lambda t: (T(t, 0, 0), False))
    cen, ev = tl.cen, tl.ev
    drop, fly, slide, from_camera = tl.drop, tl.fly, tl.slide, tl.from_camera
    if REST:
        WOMAN.animate(tl, visible=os.environ.get('ROOM_W') == '1')
        for nm in ('led_off', 'pend_off', 'pend_on', 'rlamp_on', 'dlamp_on'):
            tl.custom(nm, lambda t, nm=nm: (I4, not nm.endswith('_off')))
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

    # ================= 0-1.9 hook: stair columns slam down beside the lens; treads clack on
    col_fn = {}
    for c, t1 in zip((2, 1, 0), HOOK_COLS):
        h = (1.15, 0.85, 0.75)[2 - c]
        col_fn[c] = drop(f'st{c}', t1 - 0.22, t1, h, 0.03, 1.0 if c == 2 else 0.85, 'deep' if c == 2 else 'thud')
    for nm, (c, z0, z1) in DRAWERS.items():
        tl.custom(nm, lambda t, c=c: col_fn[c](t))
    drop('runner', 0.08, 0.26, 0.45, 0.02, 0.6, 'swish', tilt=0.35)
    for k in range(6):
        t1 = TREADS_T + 0.09 * k
        drop(f'tr{k}', t1 - 0.14, t1, 0.30, 0.04, 0.45, 'clack')

    # ================= 2.1-7.7 the stair drawers open packed and shut
    for nm, (o, c_) in DR_T.items():
        col = DRAWERS[nm][0]
        fn = drawer_fn(o, c_, (DR_OUT, 0, 0), out=0.30)
        tl.custom(nm, lambda t, fn=fn, col=col: (fn(t) @ col_fn[col](t)[0], col_fn[col](t)[1]))
        ev(o + 0.10, f'{nm}_open', 0.6, 'swish')
        ev(c_ + 0.22, f'{nm}_shut', 0.85, 'thud')
        SPANS['st'].append((o, c_ + 0.3))
        kids = sorted(n for n in rk.ORDER if n.startswith(nm + '_'))
        for j, kn in enumerate(kids):
            t1 = o + 0.40 + 0.12 * j
            f_ = drop(kn, t1 - 0.16, t1, 0.35, 0.10 if 'b1' in kn or '_c' in kn else 0.05, 0.4,
                      ('tick', 'pip', 'boing' if j == len(kids) - 1 else 'tick')[j % 3])
            ride(kn, f_, fn)
    slide('rail', 6.35, 6.55, (0.35, 0, 0), 0.8, 0.5, 'tink')
    SPANS['st'].append((33.5, 35.6))                # the stair fill again for the climb

    # ================= 7.9-14.8 the loft
    slide('deck', DECK_T[0], DECK_T[1], (0, 1.10, 0), 0.6, 1.0, 'deep')
    ev(DECK_T[0] + 0.10, 'deck_run', 0.5, 'scrape'); tl.events[-1]['len'] = 0.5
    slide('post0', 8.85, 9.02, (0.0, 0, 0.35), 0.8, 0.6, 'tink')
    slide('post1', 9.00, 9.17, (0.0, 0, 0.35), 0.8, 0.6, 'tink')
    from_camera('grail', 9.35, 9.55, cam_pos(9.45), 0.25, 0.6, 'clack')
    from_camera('grail_n', 9.60, 9.78, cam_pos(9.7), 0.25, 0.5, 'clack')
    drop('mat', 9.95, 10.15, 0.55, 0.06, 0.85, 'thud')
    drop('duv', 10.40, 10.58, 0.35, 0.05, 0.45, 'swish', tilt=0.2)
    drop('led_off', 10.70, 10.80, 0.0, 0.0, 0.0, 'none')
    drop('pil0', 11.65, 11.80, 0.35, 0.10, 0.40, 'tick')
    drop('pil1', 11.85, 12.00, 0.35, 0.10, 0.40, 'tick')
    drop('pil2', 12.10, 12.26, 0.35, 0.12, 0.45, 'boing')
    drop('throw', 12.30, 12.46, 0.30, 0.04, 0.40, 'swish', tilt=0.25)
    from_camera('rlamp', 12.55, 12.72, cam_pos(12.6), 0.30, 0.5, 'click')
    drop('bear', 12.80, 12.97, 0.35, 0.16, 0.45, 'boing')
    slide('ledge', 11.30, 11.47, (0.30, 0, 0), 0.8, 0.45, 'clack')
    drop('ledge_bk', 13.05, 13.20, 0.22, 0.04, 0.35, 'riffle')
    drop('lplant', 13.22, 13.36, 0.22, 0.05, 0.3, 'pip')

    # ================= 15.0-21.0 the desk run under the loft
    td = DESK_T
    sl = slide('desk', td, td + 0.26, (0.70, 0, 0), 0.8, 0.85, 'thud')
    dd = drawer_fn(DDR_T[0], DDR_T[1], (0.32, 0, 0), out=0.28)
    for nm in ('ddr', 'ddr_c'):
        tl.custom(nm, lambda t, sl=sl: (sl(t)[0] @ dd(t), sl(t)[1]))
    ev(DDR_T[0] + 0.08, 'ddr_open', 0.5, 'swish'); ev(DDR_T[1] + 0.22, 'ddr_shut', 0.7, 'thud')
    slide('cub', 13.62, 13.86, (0.60, 0, 0), 0.8, 0.85, 'thud')
    for j in range(2):
        t2 = td + 0.55 + 0.14 * j
        slide(f'wsh{j}', t2 - 0.16, t2, (0.40, 0, 0), 1.0, 0.4, 'clack')
        from_camera(f'wbk{j}', t2 + 0.32, t2 + 0.50, cam_pos(t2 + 0.4), 0.3, 0.35, 'riffle')
        from_camera(f'wbx{j}', t2 + 0.62, t2 + 0.78, cam_pos(t2 + 0.7), 0.3, 0.35, 'tick')
    for j in range(6):
        t1 = 14.02 + 0.12 * j
        fly(f'bin{j}', t1 - 0.18, t1, (0.45, 0, 0.04), 0.03, 0.4, 'none')
        ev(t1, f'bin{j}_note', 0.5, 'pluck_step'); tl.events[-1]['note'] = j
    drop('mon', td + 2.30, td + 2.46, 0.30, 0.05, 0.5, 'tink')
    drop('kbd', td + 2.52, td + 2.64, 0.20, 0.04, 0.35, 'tick')
    drop('dlamp', td + 2.70, td + 2.86, 0.30, 0.05, 0.4, 'tink')
    drop('mug', td + 2.86, td + 2.98, 0.22, 0.08, 0.3, 'clink')
    drop('apple', td + 2.98, td + 3.10, 0.22, 0.14, 0.3, 'boing')
    for j in range(2):
        slide(f'esh{j}', td + 0.90 + 0.12 * j, td + 1.06 + 0.12 * j, (-0.35, 0, 0), 1.0, 0.4, 'clack')
        drop(f'esh{j}_c', td + 1.20 + 0.12 * j, td + 1.34 + 0.12 * j, 0.25, 0.04, 0.35, 'tick')
    drop('ebask', td + 1.40, td + 1.56, 0.30, 0.06, 0.35, 'tick')
    from_camera('art', td + 1.30, td + 1.48, cam_pos(td + 1.4), 0.3, 0.4, 'tick')
    drop('rug', td - 0.10, td + 0.05, 0.25, 0.02, 0.45, 'swish', tilt=0.3)
    ch_c = cen['chair']
    t0c, t1c = td + 2.40, td + 2.85

    def chair(t):
        if t < t0c:
            return I4, False
        u = (t - t0c) / (t1c - t0c)
        if u < 1:
            off = (1 - eoc(u)) * np.array([0.55, 0.45, 0.0])
            ang = math.radians(80) * (1 - eob(u, 1.2))
        else:
            off = np.zeros(3)
            ang = math.radians(4) * math.exp(-(t - t1c) / 0.12) * math.sin(2 * math.pi * (t - t1c) / 0.3)
            off = off + np.array([-0.16 * smooth(c01((t - 21.55) / 0.35)), 0.0, 0.0])      # she tucks it in as she leaves
        return T(*off) @ about(ch_c, R('z', ang)), True
    tl.custom('chair', chair)
    ev(21.90, 'chair_in', 0.35, 'roll')
    ev(t1c, 'chair', 0.6, 'roll')
    SPANS['lamp'] = LAMP_T
    appear('dlamp_on', LAMP_T)
    ev(LAMP_T, 'lamp_on', 0.5, 'chime')

    # ================= 21.2-30.0 WOW: the pull-out wardrobes
    for nm in ('wd_shell', 'u1', 'u2'):
        pass
    shell = slide('wd_shell', WD_ARR - 0.30, WD_ARR, (0.0, -0.0, 0.0) + np.array([0.55, 0, 0]), 0.6, 0.9, 'deep')
    u2b = lambda t: T(-glide(t, U2_OUT, U2_BACK, WD_OUT), 0, 0)
    u1b = lambda t: T(-glide(t, U1_OUT, U1_BACK, WD_OUT), 0, 0)
    for nm in [n for n in rk.ORDER if n == 'u2' or n.startswith('u2_')]:
        tl.custom(nm, lambda t: (u2b(t) @ shell(t)[0], shell(t)[1]))
    for nm in [n for n in rk.ORDER if n == 'u1' or n.startswith('u1_')]:
        tl.custom(nm, lambda t: (u1b(t) @ shell(t)[0], shell(t)[1]))
    ev(WD_ARR + 0.12, 'wd_land2', 0.7, 'thud')
    ev(U2_OUT[0] - 0.05, 'u2_click', 0.6, 'click')
    ev(U2_OUT[1] - 0.05, 'u2_glide', 0.8, 'rumble'); tl.events[-1]['len'] = U2_OUT[1] - U2_OUT[0] - 0.1
    ev(U2_OUT[1] + 0.02, 'u2_stop', 0.85, 'clunk')
    ev(U2_OUT[1] + 0.25, 'u2_wow', 0.5, 'chime2')
    ev(U2_BACK[1], 'u2_shut', 0.8, 'thud')
    ev(U1_OUT[1] - 0.05, 'u1_glide', 0.7, 'rumble'); tl.events[-1]['len'] = U1_OUT[1] - U1_OUT[0] - 0.1
    ev(U1_OUT[1] + 0.02, 'u1_stop', 0.8, 'clunk')
    ev(U1_BACK[1], 'u1_shut', 0.85, 'thud')
    SPANS['wd'] = (U2_OUT[0] - 0.3, U1_BACK[1] + 0.2)

    # ================= 30.2-33.4 the window seat
    ts = SEAT_T
    sb = drop('seat', ts - 0.20, ts, 0.45, 0.03, 0.9, 'thud')
    drop('seat_top', ts + 0.25, ts + 0.40, 0.25, 0.02, 0.7, 'clack')
    for nm, (o, c_) in SEAT_DR.items():
        fn = drawer_fn(o, c_, (0, -0.40, 0), out=0.30)
        tl.custom(nm, lambda t, fn=fn: (fn(t) @ sb(t)[0], sb(t)[1]))
        ev(o + 0.10, f'{nm}_open', 0.55, 'swish'); ev(c_ + 0.22, f'{nm}_shut', 0.8, 'thud')
        kids = sorted(n for n in rk.ORDER if n.startswith(nm + '_'))
        for j, kn in enumerate(kids):
            t1 = o + 0.40 + 0.14 * j
            f_ = drop(kn, t1 - 0.16, t1, 0.30, 0.05, 0.4, ('swish', 'tick', 'riffle')[j % 3] if nm == 'sd0' else 'riffle')
            ride(kn, f_, fn)
    SPANS['seat'] = (ts - 0.2, 33.3)
    drop('cush', ts + 2.10, ts + 2.28, 0.35, 0.05, 0.6, 'swish')
    drop('spil0', ts + 2.40, ts + 2.55, 0.30, 0.10, 0.4, 'tick')
    drop('spil1', ts + 2.55, ts + 2.70, 0.30, 0.10, 0.4, 'tick')
    drop('spil2', ts + 2.72, ts + 2.88, 0.30, 0.12, 0.45, 'boing')
    drop('splant', ts + 2.95, ts + 3.10, 0.28, 0.05, 0.35, 'pip')

    # ================= 33.6-36.8: she climbs to the loft; the lights come on
    drop('pend', 33.75, 33.95, 0.0, 0.0, 0.0, 'none')
    SPANS['lights'] = LIGHTS_T
    for nm in ('pend_on', 'rlamp_on', 'led_on'):
        appear(nm, LIGHTS_T)
    tl.custom('led_off', lambda t: (I4, 10.8 <= t < LIGHTS_T))
    tl.custom('pend_off', lambda t: (I4, t < LIGHTS_T))
    ev(LIGHTS_T, 'lights_on', 0.6, 'chime')
    ev(LIGHTS_T + 0.12, 'lights_on2', 0.4, 'bip')

    # ================= the woman
    people(tl, u2b, shell)

    ev(37.10, 'final', 0.5, 'chime2')
    return tl


# ------------------------------------------------------------------------------------------- the woman
ARMS = dict(fg.POSES['stand'], sh_l=0, sh_r=0, sh_l_out=88.6, sh_r_out=88.6, elbow_l=26, elbow_r=26, sh_l_rot=85, sh_r_rot=85, neck=-3,
            neck_turn=-20, spine_side=2, knee_l=9, hip_l=5)
A0 = (0.80, 2.05, 180.0)
IDLE_AT = (1.30, 2.48, 215.0)
SIT_AT = (0.86, 2.15, 270.0)
SIT_STAND = (1.08, 2.15, 270.0)
HANDLE_AT = (1.40, 1.45, 218.0)
BACK_AT = (1.46, 1.92, 200.0)
JACK_AT = (1.20, 1.42, 205.0)
WATCH_AT = (1.38, 1.62, 200.0)
STAIR_FOOT = (0.78, 0.22, 270.0)
SEAT_H = 0.465
_W = {}


def _walk(name, keys):
    if name not in _W:
        _W[name] = fg.walk(keys, WOMAN)
    return _W[name]


WALK1 = [(0.82, A0), (1.62, (IDLE_AT[0], IDLE_AT[1], None)), (1.95, IDLE_AT)]
WALK2 = [(17.40, IDLE_AT), (18.20, (SIT_STAND[0], SIT_STAND[1], None)), (18.40, SIT_STAND)]
WALK3 = [(21.50, SIT_STAND), (22.60, (HANDLE_AT[0], HANDLE_AT[1], None)), (22.90, HANDLE_AT)]
WALK4 = [(23.70, HANDLE_AT), (24.20, BACK_AT), (24.70, BACK_AT), (25.20, JACK_AT)]
WALK4B = [(26.30, JACK_AT), (26.75, WATCH_AT)]
WALK5 = [(30.50, WATCH_AT), (30.85, (0.74, 1.35, None)), (31.30, (0.72, 0.40, None)), (31.45, (STAIR_FOOT[0], STAIR_FOOT[1], None)), (31.55, STAIR_FOOT)]
SIT_T = (18.40, 18.80)
UP_T = (21.10, 21.50)
CLIMB_T0 = 33.70
STEP_DT = 0.21
STEP0_DT = 0.42                                  # the first step (onto the bottom tread from the side) is slower
CLIMB_END = 33.70 + STEP0_DT + 6 * STEP_DT
LIE_T = (37.05, 37.75)
KNEEL_T = 35.55
SIT_BED_T = (35.62, 36.15)
SIT_BED = (0.50, 2.70, 180.0)
JACKET_T = (25.50, 30.10)
HOOK_T = (26.50, 26.80)                          # she hangs the jacket on a wall hook beside the wardrobe
JACKET_HOOK = (W - 0.05, 1.82, 1.80)
LIE_POSE = dict(fg.POSES['stand'], sh_l=160, sh_r=160, sh_l_out=50, sh_r_out=50, elbow_l=140, elbow_r=140, knee_l=55, hip_l=38,
                knee_r=8, hip_r=4, neck=-16, neck_turn=-20)


def idle_pose(t, base=None):
    q = dict(base or fg.POSES['stand'])
    q['hip_l'] = q.get('hip_l', 0) + 3 + 2 * math.sin(2 * math.pi * 0.35 * t)
    q['knee_l'] = q.get('knee_l', 0) + 7 + 3 * math.sin(2 * math.pi * 0.35 * t)
    q['spine_side'] = q.get('spine_side', 0) + 2.5 * math.sin(2 * math.pi * 0.35 * t)
    q['elbow_l'] = 28; q['elbow_r'] = 22; q['sh_l'] = 10; q['sh_r'] = 6
    q['neck_turn'] = 14 * math.sin(2 * math.pi * 0.12 * t)
    if 8.0 < t < 11.4:                              # she looks up as the loft deck slides in over her shoulder
        w = smooth(c01((t - 8.0) / 0.4)) * (1 - smooth(c01((t - 11.0) / 0.4)))
        q['neck'] = -22 * w
    return q


def desk_pose(t):
    q = dict(fg.POSES['sit_desk'])
    w = math.sin(2 * math.pi * t * 2.6)
    q['elbow_r'] = 64 + 7 * w
    q['elbow_l'] = 62 - 6 * w
    q['neck'] = 16 + 3 * math.sin(2 * math.pi * t * 0.5)
    tr = smooth(c01((t - 19.65) / 0.35)) * (1 - smooth(c01((t - 20.55) / 0.35)))
    q['neck_turn'] = -55 * tr                       # a look back over her right shoulder (a sliver of face)
    q['spine_twist'] = -12 * tr
    return q


REACH = dict(fg.POSES['stand'], sh_r=62, sh_r_out=14, elbow_r=22, spine=10, neck=8, sh_l=8, elbow_l=20, knee_l=8, hip_l=4)
PULL = dict(REACH, sh_r=50, elbow_r=55, spine=-3, knee_r=10, hip_r=6)
WATCH = dict(fg.POSES['stand'], elbow_l=26, elbow_r=30, sh_r=10, neck_turn=-48, neck=4, spine_twist=-10, knee_l=8, hip_l=4)
REACH_UP = dict(fg.POSES['stand'], sh_r=138, sh_r_out=12, elbow_r=28, spine=-4, neck=-14, sh_l=10, elbow_l=24, ankle_l=-8, ankle_r=-8)
HOLD = dict(fg.POSES['stand'], sh_r=34, sh_r_out=8, elbow_r=78, sh_l=6, elbow_l=20, neck_turn=-30, knee_l=8, hip_l=4)
TAP = dict(HOLD, sh_l=60, sh_l_out=10, elbow_l=16, spine=10, spine_twist=-8)


def climb_state(t):
    """Climbing the stair: step k lands on tread k (tread 0 from the side), then onto the deck. Returns (pose, M)."""
    k_f = (t - CLIMB_T0) / STEP0_DT if t < CLIMB_T0 + STEP0_DT else 1 + (t - CLIMB_T0 - STEP0_DT) / STEP_DT
    k = int(min(6, max(0, math.floor(k_f))))
    u = c01(k_f - k)
    def spot(i):
        if i < 0:
            return np.array([STAIR_FOOT[0], STAIR_FOOT[1]]), 0.0, STAIR_FOOT[2]
        if i < 6:
            return np.array([0.30, 0.15 + 0.2 * i]), TOPS[i] + 0.03, 0.0
        return np.array([0.36, 1.42]), LZ, 0.0
    p0, z0, y0 = spot(k - 1)
    p1, z1, y1 = spot(k)
    e = smooth(u)
    p = p0 + (p1 - p0) * e
    z = z0 + (z1 - z0) * min(1.0, smooth(u * 1.3)) + 0.05 * math.sin(math.pi * u)
    dy = (y1 - y0 + 180) % 360 - 180
    yaw = y0 + dy * e
    lean = (0, 0, 8, 22, 40, 58, 72)[k] + ((0, 0, 8, 22, 40, 58, 72)[min(6, k + 1)] - (0, 0, 8, 22, 40, 58, 72)[k]) * e
    st = fg.POSES['step_up'] if k % 2 == 0 else fg.mirror('step_up')
    q = fg.lerp_pose('stand', st, math.sin(math.pi * u))
    q['spine'] = q.get('spine', 0) + lean
    q['neck'] = -min(40, lean * 0.6)
    if k >= 4:                                       # hands reach for the deck edge
        q['sh_l'] = q['sh_r'] = 70 + lean * 0.5
        q['elbow_l'] = q['elbow_r'] = 30
    if k == 6:                                       # onto the deck on her knees (1.15 m of headroom up there)
        q = fg.lerp_pose(q, KNEEL, e)
    M = WOMAN.root(q, (float(p[0]), float(p[1]), yaw), floor=z)
    return q, M


def lie_M():
    return T(0.50, 2.80, MZ + 0.12) @ R('z', math.pi) @ R('x', math.pi / 2)


KNEEL = dict(fg.POSES['crouch'], spine=55, neck=-30, sh_l=90, sh_r=90, elbow_l=10, elbow_r=10, hip_l=95, hip_r=95, knee_l=110, knee_r=110)


def woman_state(t):
    w = WOMAN
    if t < 0.30:                                     # a tiny push against the walls (knees dip, hands stay put)
        q = dict(ARMS); b = math.sin(math.pi * t / 0.30)
        q['knee_l'] += 6 * b; q['knee_r'] = q.get('knee_r', 0) + 6 * b; q['hip_l'] += 3 * b; q['hip_r'] = q.get('hip_r', 0) + 3 * b
        q['sh_l_out'] -= 1.2 * b; q['sh_r_out'] -= 1.2 * b
        return q, w.root(q, A0)
    if t < 0.82:
        q = fg.lerp_pose(ARMS, idle_pose(t), smooth((t - 0.30) / 0.45))
        return q, w.root(q, A0)
    if t < 1.95:
        pf, af = _walk('w1', WALK1)
        return pf(t), w.root(pf(t), af(t))
    if t < WALK2[0][0]:
        q = idle_pose(t)
        return q, w.root(q, IDLE_AT)
    if t < SIT_T[0]:
        pf, af = _walk('w2', WALK2)
        return pf(t), w.root(pf(t), af(t))
    sitq = dict(fg.POSES['sit_desk'])
    if t < SIT_T[1]:
        e = smooth((t - SIT_T[0]) / (SIT_T[1] - SIT_T[0]))
        q = fg.lerp_pose('stand', sitq, e)
        Ms, Mt = w.root('stand', SIT_STAND), w.root(sitq, SIT_AT, seat=SEAT_H)
        M = Mt.copy(); M[:3, 3] = Ms[:3, 3] + (Mt[:3, 3] - Ms[:3, 3]) * e
        return q, M
    if t < UP_T[0]:
        q = desk_pose(t)
        return q, w.root(q, SIT_AT, seat=SEAT_H)
    if t < UP_T[1]:
        e = smooth((t - UP_T[0]) / (UP_T[1] - UP_T[0]))
        q = fg.lerp_pose(sitq, 'stand', e)
        Ms, Mt = w.root(sitq, SIT_AT, seat=SEAT_H), w.root('stand', SIT_STAND)
        M = Mt.copy(); M[:3, 3] = Ms[:3, 3] + (Mt[:3, 3] - Ms[:3, 3]) * e
        return q, M
    if t < WALK3[-1][0]:
        pf, af = _walk('w3', WALK3)
        return pf(t), w.root(pf(t), af(t))
    if t < WALK4[0][0]:
        q = fg.track([(22.90, 'stand'), (23.25, REACH), (23.45, REACH), (23.58, PULL), (23.65, PULL), (23.70, 'stand')])(t)
        return q, w.root(q, HANDLE_AT)
    if t < WALK4[-1][0]:
        pf, af = _walk('w4', WALK4)
        q = fg.lerp_pose(pf(t), WATCH, 0.5)
        return q, w.root(q, af(t))
    if t < WALK4B[0][0]:
        q = fg.track([(25.20, 'stand'), (25.45, REACH_UP), (25.60, REACH_UP), (25.95, HOLD)])(t)
        return q, w.root(q, JACK_AT)
    if t < WALK4B[-1][0]:
        pf, af = _walk('w4b', WALK4B)
        q = fg.lerp_pose(pf(t), HOLD, 0.6)
        return q, w.root(q, af(t))
    if t < WALK5[0][0]:
        q = fg.track([(26.75, HOLD), (27.15, idle_pose(27.15))])(t)
        if t > 27.15:
            q = idle_pose(t)
        return q, w.root(q, WATCH_AT)
    if t < WALK5[-1][0]:
        pf, af = _walk('w5', WALK5)
        return pf(t), w.root(pf(t), af(t))
    if t < CLIMB_T0:
        q = idle_pose(t)
        return q, w.root(q, STAIR_FOOT)
    if t < SIT_BED_T[0]:
        if t < CLIMB_END:
            return climb_state(t)
        qc, Mc = climb_state(CLIMB_END - 1e-3)
        e = smooth(c01((t - CLIMB_END) / (KNEEL_T - CLIMB_END)))
        q = fg.lerp_pose(qc, KNEEL, e)
        q['neck'] = q.get('neck', 0) + 6 * math.sin(2 * math.pi * 0.8 * t) * e
        Mk = w.root(KNEEL, (0.45, 1.95, 0.0), floor=MZ)
        M = Mk.copy(); M[:3, 3] = Mc[:3, 3] + (Mk[:3, 3] - Mc[:3, 3]) * e
        return q, M
    # she turns round and sits on the mattress facing the room, then lies back (head on the pillows)
    Mk = w.root(KNEEL, (0.45, 1.95, 0.0), floor=MZ)
    sitq = dict(fg.POSES['sit_knees'], neck=4, neck_turn=8)
    Msit = w.root(sitq, SIT_BED, seat=MZ + 0.04)
    if t < SIT_BED_T[1]:
        e = smooth(c01((t - SIT_BED_T[0]) / (SIT_BED_T[1] - SIT_BED_T[0])))
        q = fg.lerp_pose(KNEEL, sitq, e)
        p = Mk[:3, 3] + (Msit[:3, 3] - Mk[:3, 3]) * e
        return q, T(*p) @ R('z', math.pi * e)
    Ml = lie_M()
    e = smooth(c01((t - LIE_T[0]) / (LIE_T[1] - LIE_T[0])))
    q = fg.lerp_pose(sitq, LIE_POSE, e)
    if e <= 0:
        q['neck'] = 6 + 5 * math.sin(2 * math.pi * 0.6 * t)
        q['sh_r'] = 24 + 10 * math.sin(2 * math.pi * 0.5 * t)
    p = Msit[:3, 3] + (Ml[:3, 3] - Msit[:3, 3]) * e
    M = T(*p) @ R('z', math.pi) @ R('x', math.pi / 2 * e)
    if t > LIE_T[1] + 0.5:
        q['ankle_r'] = 12 * math.sin(2 * math.pi * 1.1 * (t - LIE_T[1]))
    return q, M


def hand_pos(t):
    q, M = woman_state(t)
    Ms = WOMAN.fk(q, M)
    F = Ms['farm_r']
    return F[:3, :3] @ np.array([0.0, 0.0, -WOMAN.p['fore'] - 0.05]) + F[:3, 3]


def people(tl, u2b, shell):
    cache = {}

    def st(t):
        if t not in cache:
            if len(cache) > 64:
                cache.clear()
            cache[t] = woman_state(t)
        return cache[t]
    WOMAN.animate(tl, pose=lambda t: st(t)[0], M=lambda t: st(t)[1], visible=True)
    # the denim jacket rides U2 until she lifts it off the rail, then hangs from her right hand (kept upright)
    tg = JACKET_T[0]
    h0 = None

    def jacket(t):
        nonlocal h0
        base = u2b(t) @ shell(t)[0]
        if t < tg:
            return base, shell(t)[1]
        if h0 is None:
            h0 = hand_pos(tg)
        P0 = np.array([WD_JACKET[0], WD_JACKET[1], 2.30])
        e = smooth(c01((t - HOOK_T[0]) / (HOOK_T[1] - HOOK_T[0])))
        q0 = P0 + np.array([-WD_OUT, 0, 0]) + (hand_pos(min(t, HOOK_T[1])) - h0)
        Q = q0 + (np.array(JACKET_HOOK) - q0) * e
        return T(*Q) @ R('z', math.radians(-25) * e) @ T(*(-P0)), True
    tl.custom('jacket', jacket)
    for k in range(4):
        tl.ev(0.95 + 0.18 * k, f'w_step{k}', 0.2, 'pip')
    tl.ev(SIT_T[1], 'w_sit', 0.4, 'tick')
    tl.ev(23.30, 'w_grab', 0.4, 'tick')
    tl.ev(JACKET_T[0] + 0.05, 'w_jacket', 0.45, 'swish')
    tl.ev(27.35, 'w_tap', 0.4, 'tick')
    for k in range(7):
        tl.ev(CLIMB_T0 + STEP_DT * (k + 0.8), f'w_climb{k}', 0.3, 'clack' if k < 6 else 'tick')
    tl.ev(LIE_T[1] - 0.05, 'w_lie', 0.5, 'swish')
    tl.ev(LIE_T[1] + 0.10, 'w_comfy', 0.45, 'boing')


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
