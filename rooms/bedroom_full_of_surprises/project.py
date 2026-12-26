"""The 3 x 3 m Bedroom Full of Surprises (N6): a small adult bedroom builds, then shows seven hidden tricks. 40 s, kit.

Frame 1: a woman stands in the bare, sunlit 3.0 x 3.2 m room, looking at the window; by 0.25 s the bed base slams down
beside the lens. The room builds fast: bed and bedding, headboard, the four-door wardrobe wall (its hanging half fills),
the window seat with slatted blinds, the bedside, a runner rug, the pendant. Then the surprises, one every 3-3.5 s:
1 the bed lifts on gas struts (bedding, suitcases), 2 the headboard panels slide apart (a lit book niche), 3 a wardrobe
door opens and a desk folds down; a stool slides out from under the window seat and she sits and works, 4 the mirror
door swings open on a jewellery and make-up cabinet, 5 the window-seat lid lifts (shoes and bags), 6 a plinth drawer
pulls out and a step stool flips up, the top flaps lift (boxes and baskets), 7 the bedside pulls out on a laundry
basket. Then everything closes in a cascade into a plain, tidy room; she sits on the bed with a book. Drifting wide.

    ROOM_REST=1 python3 ../../pipeline/run.py project.py <workdir> probe 0.5,1.5,...   # finished room, station start poses
    ROOM_REST=1 ROOM_END=1 ...                                                         # station end poses
Units: metres. x = east, y = north, z = up. Room x 0..W, y 0..D, z 0..H. Door: south wall (front-left). Window: north.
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
KIT = os.environ.get('NOKIT') != '1'

W, D, H = 3.0, 3.2, 2.7
FPS = 25
DUR = 30.0 if REST else 40.0
BPM = 122.0
CAPTIONS = []                                    # no on-screen text

DX0, DX1 = 0.70, 1.50                            # room door (south wall)
WX0, WX1, WZ0, WZ1 = 0.14, 0.92, 0.95, 2.30      # window (north wall)
WFX = 0.58                                       # wardrobe front plane (x); carcass x 0..WFX
WY0, MW = 0.30, 0.61                             # wardrobe south end; module width (4 modules to y 2.74)
WY1 = WY0 + 4 * MW
PLZ = 0.22                                       # plinth top (doors start here)
DTZ = 2.10                                       # tall doors top; top flaps 2.12..2.68
FLAP_Z = (2.12, 2.68)
SEAT = (0.0, 1.00, 2.76, D, 0.44)                # window seat x0, x1, y0, y1, carcass top (lid on top, 0.04)
LIDX = (0.02, 0.61)                              # the lifting lid (x); the cubby x 0.62..1.00 holds the desk stool
BS = (1.02, 1.38, 2.78, D, 0.52)                 # bedside x0, x1, y0, y1, carcass top (marble 0.52..0.56)
BX0, BX1, BY0, BY1 = 1.40, 3.0, 1.00, 2.95       # bed base
BZ = 0.36                                        # base top; platform 0.36..0.40, mattress 0.40..0.60
MZ = 0.60
HINGE = (2.93, 0.40)                             # bed platform hinge (y, z) at the head
HB = (1.40, 3.0, 2.97, D, 1.52)                  # headboard cabinet x0, x1, y0, y1, top
NICHE = (1.80, 2.60, 1.02, 1.47)                 # sliding-panel niche x0, x1, z0, z1
SUN_DIR = np.array([0.22, -0.72, -0.66]) / np.linalg.norm([0.22, -0.72, -0.66])
NSL = 40                                         # blind slats
BL_TOP, BL_BOT = WZ1 - 0.075, WZ0 + 0.05
PEND = (1.85, 1.55)
BOOK_REST = (2.12, 2.16, MZ + 0.05)

I4 = np.eye(4)


# ------------------------------------------------------------------------------------------- materials
def materials():
    mat('subfloor', tex=3, col=srgb(112, 110, 108), p=(0.06,))
    mat('floor', tex=1, col=srgb(224, 202, 170), col2=srgb(206, 182, 148), rough=0.4, f0=0.04, glossy=True, p=(0.19, 1.5))
    mat('wall', tex=3, col=srgb(245, 245, 244), p=(0.012,))
    mat('ceiling', col=srgb(249, 249, 248))
    mat('ground', col=srgb(236, 236, 234), emis=(0.80, 0.80, 0.80))
    mat('white_cab', col=srgb(244, 244, 242), rough=0.42)
    mat('white_in', col=srgb(238, 238, 236))
    mat('plinth', col=srgb(226, 226, 224))
    wood_mats('oak', srgb(218, 190, 154), seed=3.0)
    mat('marble', tex=11, col=srgb(242, 242, 240), col2=srgb(190, 194, 200), rough=0.25, f0=0.04, glossy=True, p=(0.45,))
    mat('slat', col=srgb(238, 238, 236), rough=0.35, f0=0.04, glossy=True)
    mat('alu', col=srgb(206, 208, 212), rough=0.3, metal=1)
    mat('brass', col=srgb(214, 186, 132), rough=0.3, metal=1)
    mat('mirror', col=srgb(232, 234, 236), rough=0.03, metal=1)
    mat('mattress', tex=5, col=srgb(238, 238, 240), p=(0, 0.02))
    mat('duvet', tex=7, col=srgb(247, 247, 246), col2=srgb(186, 204, 188), p=(0, 0.07))       # white + sage stripes
    mat('throw', tex=5, col=srgb(154, 178, 156), p=(2, 0.015))
    mat('pil_white', tex=3, col=srgb(247, 247, 246), rough=0.9, p=(0.04,))
    mat('pil_sage', tex=6, col=srgb(156, 180, 158))
    mat('pil_sand', tex=6, col=srgb(230, 214, 190))
    mat('sage_fab', tex=6, col=srgb(160, 184, 162))
    mat('seat_fab', tex=6, col=srgb(160, 184, 162))
    mat('rug', tex=7, col=srgb(244, 241, 234), col2=srgb(156, 180, 158), p=(1, 0.12))
    mat('backdrop', tex=9, emis=(1.75, 1.75, 1.75), p=(0.0, 0.0))
    mat('bulb', col=(0, 0, 0), emis=(9.0, 8.2, 6.6))
    mat('led', col=(0, 0, 0), emis=(7.0, 6.3, 5.2))
    mat('led_off', col=srgb(236, 236, 234))
    mat('shade', col=srgb(246, 244, 240), rough=0.8)
    mat('ceramic', col=srgb(244, 243, 240), rough=0.22, f0=0.04, glossy=True)
    mat('blackm', col=srgb(52, 52, 56), rough=0.4, f0=0.04, glossy=True)
    mat('screen', tex=3, col=srgb(40, 40, 44), emis=(0.70, 0.86, 0.98), p=(0.05,))
    mat('keys', tex=10, col=srgb(236, 236, 236), col2=srgb(206, 206, 210), p=(0.019,))
    mat('leaf', col=srgb(70, 118, 64)); mat('leaf2', col=srgb(100, 146, 78))
    mat('glass_b', col=srgb(226, 232, 236), rough=0.08, f0=0.06, glossy=True)
    for nm, c in (('c_red', (214, 92, 80)), ('c_blue', (90, 138, 200)), ('c_yel', (240, 196, 80)), ('c_grn', (110, 170, 120)),
                  ('c_pink', (232, 150, 170)), ('c_wht', (246, 244, 240)), ('c_tan', (196, 150, 108)), ('c_navy', (60, 74, 110)),
                  ('c_teal', (70, 160, 160)), ('c_grey', (150, 152, 158)), ('c_lilac', (176, 160, 210)), ('c_coral', (236, 128, 110))):
        mat(nm, col=srgb(*c), rough=0.55)
    for nm, c in (('g_rose', (236, 170, 170)), ('g_gold', (226, 196, 120)), ('g_mint', (170, 214, 196)), ('g_plum', (150, 96, 130)),
                  ('g_amber', (230, 160, 90)), ('g_sky', (150, 196, 230))):
        mat(nm, col=srgb(*c), rough=0.12, f0=0.06, glossy=True)
    mat('sole', col=srgb(246, 246, 244), rough=0.5)
    mat('leather', col=srgb(176, 124, 84), rough=0.45, f0=0.04, glossy=True)
    mat('case_a', col=srgb(110, 150, 200), rough=0.3, f0=0.04, glossy=True)
    mat('case_b', col=srgb(236, 150, 128), rough=0.3, f0=0.04, glossy=True)
    mat('vac', col=srgb(226, 232, 236), rough=0.15, f0=0.05, glossy=True)
    mat('cork', tex=3, col=srgb(214, 186, 150), p=(0.03,))
    mat('pin_a', col=srgb(236, 170, 160)); mat('pin_b', col=srgb(160, 196, 220)); mat('pin_c', col=srgb(240, 214, 140))
    mat('pin_d', col=srgb(170, 206, 170))
    mat('sage_paint', col=srgb(146, 176, 150), rough=0.45)
    mat('book_cov', col=srgb(156, 180, 158), rough=0.6)


def kit_looks():
    if ph is None or not KIT:
        return
    ph.texture('floor', 'laminate_floor_02', rot=90, tint=srgb(224, 202, 170), tint_amount=0.75, rough=0.9)
    oak = srgb(218, 190, 154)
    for i, ax in enumerate('xyz'):
        ph.texture(f'oak_{ax}', 'oak_veneer_01', tile=0.45, tint=oak, tint_amount=0.92, grain=i, rough=0.85, normal=0.4)
    ph.texture('wall', 'white_plaster_02', tile=1.6, tint=rk.MATS[rk.MATIDX['wall']][1:4], detail=0.18, normal=0.3)
    ph.texture('marble', 'marble_01', tile=0.8, tint=srgb(242, 242, 240), tint_amount=0.6, rough=0.6, detail=0.6)
    for m, tex, tile in (('mattress', 'cotton_jersey', 0.15), ('pil_white', 'rough_linen', 0.2), ('pil_sage', 'rough_linen', 0.2),
                         ('pil_sand', 'rough_linen', 0.2), ('sage_fab', 'rough_linen', 0.22), ('seat_fab', 'rough_linen', 0.2),
                         ('throw', 'knitted_fleece', 0.15)):
        ph.texture(m, tex, tile=tile, tint=rk.MATS[rk.MATIDX[m]][1:4], detail=0.5, normal=0.8)
        ph.shade(m, sheen=0.35)
    for m in ('duvet', 'rug'):
        ph.shade(m, sheen=0.3)
    ph.texture('leather', 'brown_leather', tile=0.3, tint=rk.MATS[rk.MATIDX['leather']][1:4], detail=0.6)
    for nm in ('c_red', 'c_blue', 'c_yel', 'c_grn', 'c_pink', 'c_wht', 'c_tan', 'c_navy', 'c_teal', 'c_grey', 'c_lilac', 'c_coral'):
        ph.texture(nm, 'denim_fabric' if nm in ('c_navy', 'c_blue') else 'cotton_jersey', tile=0.12,
                   tint=rk.MATS[rk.MATIDX[nm]][1:4], detail=0.5, normal=0.6)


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


def duvet(inst, x0, x1, y0, y1, z_top, z_hem, m, seed, skirts, r=0.045, puff=0.014):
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
        along = 'x' if side in 'sn' else 'y'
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


def placed(fn, inst, M):
    """Run fn('_tmp') (it builds a prop at the origin into piece '_tmp'), then move those triangles into `inst` by M."""
    fn('_tmp')
    parts = rk.INST.pop('_tmp'); rk.ORDER.remove('_tmp')
    if inst not in rk.INST:
        rk.INST[inst] = []; rk.ORDER.append(inst)
    Rm = M[:3, :3].astype(np.float32); tv = M[:3, 3].astype(np.float32)
    for P, N, mi in parts:
        rk.INST[inst].append(((P @ Rm.T + tv).astype(np.float32), (N @ Rm.T).astype(np.float32), mi))


def shoe(inst, x, y, z, m, yaw=0.0, L=0.25, Wd=0.09, hgt=0.085, heel=0.0):
    """A shoe: a sole plus a rounded upper, toe toward +y before yaw; heel > 0 lifts the back (a low heel)."""
    M = T(x, y, z) @ R('z', math.radians(yaw))
    add(inst, xform(rbox((0, 0, 0.012), (Wd, L, 0.024), 0.01, 3), M), 'sole' if not heel else m)
    if heel:
        add(inst, xform(rbox((0, -L * 0.40, 0.012 + heel / 2), (Wd * 0.4, 0.04, heel), 0.006, 3), M), m)
    add(inst, xform(ellipsoid((0, -0.02, 0.024 + hgt * 0.45), (Wd * 0.46, L * 0.42, hgt * 0.55), 12), M), m)
    add(inst, xform(ellipsoid((0, L * 0.30, 0.03), (Wd * 0.42, L * 0.2, 0.03), 10), M), m)


def shoe_pair(inst, x, y, z, m, yaw=0.0, L=0.25, **kw):
    for dx in (-0.055, 0.055):
        a = math.radians(yaw)
        shoe(inst, x + dx * math.cos(a), y - dx * math.sin(a), z, m, yaw, L, **kw)


def bag(inst, c, size, m, handle='alu', yaw=0.0):
    """A soft handbag: a rounded body plus a strap loop."""
    x, y, z = c
    w, d, h = size
    M = T(x, y, z) @ R('z', math.radians(yaw))
    add(inst, xform(rbox((0, 0, h / 2), (w, d, h), min(w, d) * 0.3, 4), M), m)
    pts = [(-w * 0.32, 0, h * 0.96)] + [(-w * 0.32 * math.cos(a), 0, h + h * 0.55 * math.sin(a)) for a in np.linspace(0.2, math.pi - 0.2, 7)] + [(w * 0.32, 0, h * 0.96)]
    add(inst, xform(tube(pts, 0.008, 6), M), handle)


def plant(inst, cx, cy, z0, r, h, rng, n=9, pot='ceramic'):
    add(inst, lathe([(0, z0), (r * 0.8, z0), (r, z0 + h), (r * 1.06, z0 + h + 0.006), (0, z0 + h + 0.006)], 20, (cx, cy)), pot)
    for k in range(n):
        a = 2 * math.pi * k / n + rng.uniform(-0.25, 0.25)
        lean = rng.uniform(0.3, 0.8)
        L = rng.uniform(0.07, 0.13) * (r / 0.05)
        c = np.array([cx + math.cos(a) * L * 0.4 * lean, cy + math.sin(a) * L * 0.4 * lean, z0 + h + L * 0.55])
        add(inst, xform(ellipsoid(c, (0.016, 0.016, L * 0.55), 7), about(c, R('z', a) @ R('x', lean * 0.6))), 'leaf' if k % 2 else 'leaf2')


def bottle(inst, x, y, z, r, h, m, cap='brass'):
    add(inst, lathe([(0, z), (r, z), (r, z + h * 0.8), (r * 0.45, z + h * 0.86), (0, z + h * 0.86)], 14, (x, y)), m)
    add(inst, lathe([(0, z + h * 0.86), (r * 0.42, z + h * 0.86), (r * 0.42, z + h), (0, z + h)], 10, (x, y)), cap)


def tee_into(inst, M, x, y, z_rail, col, **kw):
    placed(lambda nm: kp.tee(nm, 0.0, 0.0, z_rail, col, axis='y', **kw), inst, T(x, y, 0.0) @ M)


# ------------------------------------------------------------------------------------------- shell
def build_shell():
    r = 'room'
    add(r, box(-0.3, -0.3, -0.25, W + 0.3, D + 0.3, -0.012), 'subfloor')
    add('floor', box(0, 0, -0.012, W, D, 0.0), 'floor')
    add('ceil', box(-0.3, -0.3, H, W + 0.3, D + 0.3, H + 0.12), 'ceiling')
    add('ground', box(-25, -25, -0.32, 25, 25, -0.27), 'ground')
    add(r, box(-0.3, -0.3, -0.25, 0, D + 0.3, H + 0.12), 'wall')                                   # west
    add(r, box(W, -0.3, -0.25, W + 0.3, D + 0.3, H + 0.12), 'wall')                                # east
    # south wall with the door (closed leaf)
    add(r, box(0, -0.3, -0.25, DX0, 0, H + 0.12), 'wall')
    add(r, box(DX1, -0.3, -0.25, W, 0, H + 0.12), 'wall')
    add(r, box(DX0, -0.3, 2.05, DX1, 0, H + 0.12), 'wall')
    add(r, box(DX0, -0.3, -0.25, DX1, -0.06, 2.05), 'white_cab')
    add(r, box(DX0 + 0.02, -0.06, 0.0, DX1 - 0.02, -0.04, 2.03), 'white_cab')
    add(r, tube([(DX1 - 0.08, -0.04, 0.99), (DX1 - 0.18, -0.02, 0.99)], 0.009, 8), 'alu')
    for b in (box(DX0 - 0.02, -0.06, 0.0, DX0, 0.012, 2.07), box(DX1, -0.06, 0.0, DX1 + 0.02, 0.012, 2.07),
              box(DX0, -0.06, 2.05, DX1, 0.012, 2.07)):
        add(r, b, 'white_in')
    # north wall with the window
    add(r, box(0, D, -0.25, WX0, D + 0.25, H + 0.12), 'wall')
    add(r, box(WX1, D, -0.25, W, D + 0.25, H + 0.12), 'wall')
    add(r, box(WX0, D, -0.25, WX1, D + 0.25, WZ0 - 0.03), 'wall')
    add(r, box(WX0, D, WZ1, WX1, D + 0.25, H + 0.12), 'wall')
    add(r, box(WX0 - 0.03, D - 0.004, WZ0 - 0.03, WX1 + 0.03, D + 0.25, WZ0), 'marble')            # stone sill
    fy0, fy1 = D + 0.15, D + 0.20
    xm = (WX0 + WX1) / 2
    for b in (box(WX0, fy0, WZ0, WX0 + 0.045, fy1, WZ1), box(WX1 - 0.045, fy0, WZ0, WX1, fy1, WZ1),
              box(WX0 + 0.045, fy0, WZ1 - 0.045, WX1 - 0.045, fy1, WZ1), box(WX0 + 0.045, fy0, WZ0, WX1 - 0.045, fy1, WZ0 + 0.045),
              box(xm - 0.02, fy0, WZ0 + 0.045, xm + 0.02, fy1, WZ1 - 0.045)):
        add(r, b, 'white_cab')
    for b in (box(WX0, D, WZ0, WX0 + 0.008, fy0, WZ1), box(WX1 - 0.008, D, WZ0, WX1, fy0, WZ1),
              box(WX0 + 0.008, D, WZ1 - 0.008, WX1 - 0.008, fy0, WZ1)):
        add(r, b, 'white_in')
    add('backdrop', box(-10, D + 4.0, -5, 12, D + 4.05, 9), 'backdrop')
    for b in (box(WFX + 0.02, 0.0, 0.0, DX0 - 0.02, 0.012, 0.07), box(DX1 + 0.02, 0.0, 0.0, W, 0.012, 0.07),
              box(W - 0.012, 0.012, 0.0, W, BY0 - 0.02, 0.07)):
        add(r, b, 'white_cab')


def build_blinds():
    xa, xb = WX0 + 0.012, WX1 - 0.012
    yb = D + 0.06
    add('bl_head', rbox(((xa + xb) / 2, yb, WZ1 - 0.03), (xb - xa, 0.05, 0.045), 0.006, 3), 'slat')
    for i in range(NSL):
        z = BL_TOP - i * (BL_TOP - BL_BOT) / (NSL - 1)
        add(f'bl_s{i}', xform(box(xa + 0.004, -0.016, -0.0015, xb - 0.004, 0.016, 0.0015), T(0, yb, z) @ R('x', math.radians(18))), 'slat')
    add('bl_bot', rbox(((xa + xb) / 2, yb, BL_BOT - 0.025), (xb - xa - 0.006, 0.038, 0.014), 0.005, 3), 'slat')


# ------------------------------------------------------------------------------------------- bed and headboard
def build_bed(rng):
    b = 'bbase'
    t = 0.025
    for bb in (box(BX0, BY0, 0.02, BX0 + t, BY1, BZ), box(BX1 - t, BY0, 0.02, BX1, BY1, BZ),
               box(BX0 + t, BY0, 0.02, BX1 - t, BY0 + t, BZ), box(BX0 + t, BY1 - t, 0.02, BX1 - t, BY1, BZ)):
        add(b, bb, 'sage_fab')                                                              # sage linen-upholstered base
    for bb in (box(BX0 + t, BY0 + t, 0.06, BX0 + t + 0.004, BY1 - t, BZ - 0.005), box(BX0 + t, BY0 + t, 0.06, BX1 - t, BY0 + t + 0.004, BZ - 0.005)):
        add(b, bb, 'white_in')                                                              # white lining inside
    wood(b, BX0 - 0.004, BY0 - 0.004, BZ - 0.03, BX1, BY0 + 0.001, BZ, 'oak')       # oak band round the foot
    add(b, box(BX0 + t, BY0 + t, 0.02, BX1 - t, BY1 - t, 0.06), 'white_in')
    add(b, box(BX0 + 0.3, BY0 + 0.3, 0.0, BX1 - 0.3, BY1 - 0.3, 0.02), 'plinth')
    # contents (packed): two suitcases, vacuum-packed duvets, folded blankets, boxes
    c = 'bcont'
    add(c, rbox((1.72, 1.50, 0.06 + 0.12), (0.50, 0.75, 0.24), 0.04, 4), 'case_a')
    add(c, tube([(1.60, 1.12, 0.31), (1.60, 1.10, 0.33), (1.84, 1.10, 0.33), (1.84, 1.12, 0.31)], 0.012, 6), 'blackm')
    add(c, rbox((2.30, 1.40, 0.06 + 0.115), (0.58, 0.62, 0.23), 0.04, 4), 'case_b')
    for k in range(3):
        add(c, rbox((2.78, 1.30 + 0.30 * k, 0.06 + 0.07 + 0.005 * k), (0.32, 0.27, 0.14), 0.05, 4), 'vac')
        add(c, rbox((2.78, 1.30 + 0.30 * k, 0.06 + 0.07), (0.28, 0.23, 0.12), 0.05, 4), ('pil_white', 'pil_sage', 'pil_sand')[k])
    knits = [(156, 180, 158), (238, 236, 230), (230, 214, 190), (150, 172, 196), (226, 178, 172)]
    for j in range(3):
        kp.folded(c, 1.62 + 0.30 * j, 2.30, 0.06, (0.27, 0.36, 0.06), [knits[(j + i) % 5] for i in range(5)], 4, rng,
                  axis='x', tex='knitted_fleece')
    kp.boxed(c, (2.55, 2.30, 0.06), (0.36, 0.40, 0.22), print_='stripes', palette='pastel', seed=31)
    kp.boxed(c, (2.62, 2.72, 0.06), (0.36, 0.30, 0.18), print_='dots', palette='fresh', seed=32)
    kp.boxed(c, (1.80, 2.72, 0.06), (0.60, 0.30, 0.16), print_='check', palette='pastel', seed=33)
    # platform + mattress + bedding (ride the hinge)
    p = 'bplat'
    wood(p, BX0, BY0, BZ, BX1, BY1, BZ + 0.035, 'oak')
    add('bmat', rbox(((BX0 + BX1) / 2, (BY0 + BY1) / 2 + 0.005, BZ + 0.035 + 0.10), (BX1 - BX0 - 0.03, BY1 - BY0 - 0.03, 0.20), 0.05, 5), 'mattress')
    duvet('duv', BX0 - 0.02, BX1 - 0.01, BY0 - 0.02, 2.55, MZ + 0.03, BZ + 0.04, 'duvet', 5, 'sw')
    pillow('pil0', (1.82, 2.80, MZ + 0.18), (0.62, 0.17, 0.38), -0.30, 'pil_white')
    pillow('pil1', (2.58, 2.80, MZ + 0.18), (0.62, 0.17, 0.38), -0.30, 'pil_white')
    pillow('pil2', (1.92, 2.66, MZ + 0.17), (0.46, 0.14, 0.34), -0.22, 'pil_sage', yaw=0.10)
    pillow('pil3', (2.48, 2.66, MZ + 0.17), (0.46, 0.14, 0.34), -0.22, 'pil_sand', yaw=-0.10)
    duvet('throw', BX0 + 0.02, BX1 - 0.02, 1.08, 1.50, MZ + 0.075, MZ - 0.10, 'throw', 9, 'w', r=0.03, puff=0.0)
    add('book', rbox((BOOK_REST[0], BOOK_REST[1], BOOK_REST[2]), (0.16, 0.22, 0.024), 0.004, 2), 'book_cov')
    add('book', box(BOOK_REST[0] - 0.075, BOOK_REST[1] - 0.105, BOOK_REST[2] - 0.009, BOOK_REST[0] + 0.075, BOOK_REST[1] + 0.105, BOOK_REST[2] + 0.009), 'pil_white')
    # gas struts (two, one each side): body on the base, rod on the platform
    for sd, x in (('l', BX0 + 0.045), ('r', BX1 - 0.045)):
        add(f'stb_{sd}', tube([(0, 0, 0), (0, 0, 0.55)], 0.014, 10), 'blackm')
        add(f'str_{sd}', tube([(0, 0, 0), (0, 0, -0.45)], 0.006, 8), 'alu')


def strut_ends(a, x):
    """Base pivot and platform anchor (world) for a platform lift angle a (radians)."""
    pb = np.array([x, 2.55, 0.10])
    loc = np.array([x, 1.95, BZ - 0.005])                     # on the platform underside
    M = about((0, HINGE[0], HINGE[1]), R('x', -a))
    pa = (M @ np.array([*loc, 1.0]))[:3]
    return pb, pa


def aim(p, q):
    """Rotation taking +z to the direction p -> q, placed at p."""
    d = np.array(q) - np.array(p)
    d /= np.linalg.norm(d) + 1e-12
    z = np.array([0, 0, 1.0])
    v = np.cross(z, d); s = np.linalg.norm(v); c = float(np.dot(z, d))
    if s < 1e-9:
        Rm = np.eye(3)
    else:
        vx = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
        Rm = np.eye(3) + vx + vx @ vx * ((1 - c) / s ** 2)
    M = np.eye(4); M[:3, :3] = Rm; M[:3, 3] = p
    return M


def build_headboard(rng):
    x0, x1, y0, y1, zt = HB
    h = 'hboard'
    nx0, nx1, nz0, nz1 = NICHE
    for b in (box(x0, y0 + 0.02, 0.0, x1, y1, nz0 - 0.03), box(x0, y0 + 0.02, nz1 + 0.02, x1, y1, zt - 0.03),
              box(x0, y0 + 0.02, nz0 - 0.03, nx0, y1, nz1 + 0.02), box(nx1, y0 + 0.02, nz0 - 0.03, x1, y1, nz1 + 0.02)):
        add(h, b, 'white_cab')                                                             # carcass round the niche
    wood(h, x0, y0 - 0.01, zt - 0.03, x1, y1, zt, 'oak')                                   # oak top ledge
    add('hb_side', box(x0 + 0.005, y0 + 0.005, 0.62, nx0, y0 + 0.02, zt - 0.035), 'sage_fab')     # fixed side panels
    add('hb_side', box(nx1, y0 + 0.005, 0.62, x1 - 0.005, y0 + 0.02, zt - 0.035), 'sage_fab')
    add('hb_side', box(nx0, y0 + 0.005, 0.62, nx1, y0 + 0.02, nz0 - 0.03), 'sage_fab')
    # the niche (recessed into the carcass): white inside, an oak shelf, a warm strip light
    n = 'hb_in'
    add(n, box(nx0 + 0.01, y1 - 0.03, nz0 - 0.03, nx1 - 0.01, y1 - 0.02, nz1 + 0.02), 'white_in')
    wood(n, nx0 + 0.01, y0 + 0.05, (nz0 + nz1) / 2 - 0.012, nx1 - 0.01, y1 - 0.03, (nz0 + nz1) / 2 + 0.006, 'oak')
    add('hb_led', box(nx0 + 0.04, y0 + 0.06, nz1 + 0.012, nx1 - 0.04, y0 + 0.075, nz1 + 0.016), 'led_off')
    add('hb_led_on', box(nx0 + 0.04, y0 + 0.06, nz1 + 0.0115, nx1 - 0.04, y0 + 0.075, nz1 + 0.0125), 'led')
    # contents: books both shelves, a small lamp, a plant, a jar, a little framed print
    zm = (nz0 + nz1) / 2 + 0.006
    kp.books('hb_books', nx0 + 0.03, y0 + 0.06, nz0 - 0.03 + 0.001, 14, rng, along='x', depth=0.15, h=(0.16, 0.21))
    kp.books('hb_books', nx0 + 0.42, y0 + 0.06, zm, 12, rng, along='x', depth=0.15, h=(0.15, 0.19))
    kp.jar('hb_books', (2.47, y0 + 0.13, nz0 - 0.03), 0.04, 0.13, 'candy')
    add('hb_lamp', lathe([(0, zm), (0.035, zm), (0.035, zm + 0.01), (0.008, zm + 0.012), (0.006, zm + 0.12), (0, zm + 0.12)], 16, (1.92, y0 + 0.12)), 'brass')
    add('hb_lamp', lathe([(0.0, zm + 0.17), (0.035, zm + 0.17), (0.065, zm + 0.10), (0.0, zm + 0.10)], 20, (1.92, y0 + 0.12)), 'shade')
    plant('hb_plant', 2.10, y0 + 0.12, zm, 0.035, 0.07, rng, n=8)
    add('hb_art', box(2.22, y1 - 0.035, zm, 2.36, y1 - 0.03, zm + 0.17), 'oak_y')
    add('hb_art', box(2.235, y1 - 0.0375, zm + 0.015, 2.345, y1 - 0.035, zm + 0.155), 'pin_d')
    # the two sliding panels (in front of the side panels, 5 mm proud)
    xm = (nx0 + nx1) / 2
    add('hb_pl', box(nx0 - 0.01, y0 - 0.022, nz0 - 0.04, xm - 0.002, y0 - 0.002, nz1 + 0.03), 'sage_fab')
    add('hb_pr', box(xm + 0.002, y0 - 0.022, nz0 - 0.04, nx1 + 0.01, y0 - 0.002, nz1 + 0.03), 'sage_fab')
    for nm, xx in (('hb_pl', xm - 0.04), ('hb_pr', xm + 0.04)):
        add(nm, box(xx - 0.004, y0 - 0.028, nz0 + 0.10, xx + 0.004, y0 - 0.022, nz1 - 0.10), 'brass')
    # the bedside (pull-out drawer with a laundry basket; marble top stays)
    bx0, bx1, by0, by1, bz = BS
    s = 'bside'
    add(s, box(bx0, by0 + 0.002, 0.0, bx0 + 0.018, by1, bz), 'white_cab')
    add(s, box(bx1 - 0.018, by0 + 0.002, 0.0, bx1, by1, bz), 'white_cab')
    add(s, box(bx0 + 0.018, by1 - 0.02, 0.0, bx1 - 0.018, by1, bz), 'white_in')
    add(s, box(bx0 + 0.018, by0 + 0.002, bz - 0.018, bx1 - 0.018, by1 - 0.02, bz), 'white_in')
    add('bs_top', box(bx0 - 0.01, by0 - 0.01, bz, bx1 + 0.01, by1, bz + 0.04), 'marble')
    p = 'bs_po'
    add(p, box(bx0 + 0.02, by0 - 0.004, 0.02, bx1 - 0.02, by0 + 0.014, bz - 0.022), 'oak_x')
    add(p, box((bx0 + bx1) / 2 - 0.06, by0 - 0.012, bz - 0.08, (bx0 + bx1) / 2 + 0.06, by0 - 0.004, bz - 0.07), 'brass')
    add(p, box(bx0 + 0.03, by0 + 0.014, 0.02, bx1 - 0.03, by1 - 0.04, 0.035), 'white_in')
    for bb in (box(bx0 + 0.03, by0 + 0.014, 0.035, bx0 + 0.04, by1 - 0.04, 0.12), box(bx1 - 0.04, by0 + 0.014, 0.035, bx1 - 0.03, by1 - 0.04, 0.12),
               box(bx0 + 0.04, by1 - 0.05, 0.035, bx1 - 0.04, by1 - 0.04, 0.12)):
        add(p, bb, 'white_in')


# ------------------------------------------------------------------------------------------- wardrobe wall
def mod_y(k):
    return WY0 + MW * k, WY0 + MW * (k + 1)


def build_wardrobe(rng):
    # carcasses: one piece per module (they slide in one by one)
    for k in range(4):
        ya, yb = mod_y(k)
        m = f'wm{k}'
        add(m, box(0.0, ya, 0.0, WFX - 0.002, ya + 0.018, H - 0.004), 'white_cab')         # south side
        if k == 3:
            add(m, box(0.0, yb - 0.018, 0.0, WFX - 0.002, yb, H - 0.004), 'white_cab')
        add(m, box(0.0, ya + 0.018, 0.0, 0.02, yb, H - 0.004), 'white_in')                  # back
        add(m, box(0.02, ya + 0.018, H - 0.024, WFX - 0.002, yb - (0.018 if k == 3 else 0.0), H - 0.004), 'white_in')  # top
        add(m, box(0.02, ya + 0.018, PLZ - 0.02, WFX - 0.002, yb - (0.018 if k == 3 else 0.0), PLZ), 'white_in')        # floor
        add(m, box(0.02, ya + 0.018, FLAP_Z[0] - 0.018, WFX - 0.002, yb - (0.018 if k == 3 else 0.0), FLAP_Z[0]), 'white_in')  # flap shelf
        if k < 2:
            add(m, box(0.04, ya + 0.02, 0.0, WFX - 0.03, yb - 0.002, PLZ - 0.02), 'plinth')    # closed plinth
    # tall doors
    for k in range(4):
        ya, yb = mod_y(k)
        nm = f'wd{k}'
        add(nm, box(WFX, ya + 0.003, PLZ + 0.004, WFX + 0.02, yb - 0.003, DTZ - 0.004), 'white_cab')
        hy = yb - 0.05 if k in (0, 2) else ya + 0.05                                      # handle on the opening edge
        if k == 0:
            hy = yb - 0.05
        add(nm, box(WFX + 0.02, hy - 0.006, 0.95, WFX + 0.028, hy + 0.006, 1.45), 'oak_z')
    # the mirror on door 0, framed in oak
    ya, yb = mod_y(0)
    add('wd0', box(WFX + 0.02, ya + 0.04, PLZ + 0.12, WFX + 0.026, yb - 0.10, DTZ - 0.10), 'oak_x')
    add('wd0', box(WFX + 0.026, ya + 0.052, PLZ + 0.132, WFX + 0.029, yb - 0.112, DTZ - 0.112), 'mirror')
    # top flaps
    for k in range(4):
        ya, yb = mod_y(k)
        add(f'wf{k}', box(WFX, ya + 0.003, FLAP_Z[0] + 0.004, WFX + 0.02, yb - 0.003, FLAP_Z[1] - 0.004), 'white_cab')
        add(f'wf{k}', box(WFX + 0.02, (ya + yb) / 2 - 0.08, FLAP_Z[0] + 0.03, WFX + 0.028, (ya + yb) / 2 + 0.08, FLAP_Z[0] + 0.042), 'oak_y')
    # top flap contents (boxes, baskets, a hat box)
    for k in range(4):
        ya, yb = mod_y(k)
        z = FLAP_Z[0]
        kp.boxed(f'wfc{k}', (0.28, ya + 0.17, z), (0.40, 0.26, 0.30) if k < 2 else (0.36, 0.24, 0.30), print_=('stripes', 'check', 'stripes', 'check')[k], palette=('pastel', 'fresh', 'pastel', 'fresh')[k], seed=40 + k)
        if k >= 2:                                   # the two flaps that open: mixed, packed contents
            kp.folded(f'wfc{k}', 0.30, ya + 0.47, z, (0.34, 0.20, 0.05), [(156, 180, 158), (246, 244, 240), (150, 172, 196), (236, 170, 170)], 5, rng, axis='x')
            add(f'wfc{k}', lathe([(0, z + 0.30), (0.10, z + 0.30), (0.10, z + 0.44), (0, z + 0.44)], 24, (0.28, ya + 0.17)), ('pin_c', 'pin_b')[k - 2])
            add(f'wfc{k}', lathe([(0, z + 0.44), (0.105, z + 0.44), (0.105, z + 0.46), (0, z + 0.46)], 24, (0.28, ya + 0.17)), 'pin_a')
        if k == 2:
            kp.boxed(f'wfc{k}', (0.30, ya + 0.47, z + 0.26), (0.30, 0.18, 0.14), print_='stripes', palette='fresh', seed=57)
        if k < 2:
            kp.boxed(f'wfc{k}', (0.30, ya + 0.44, z), (0.36, 0.24, 0.22 + 0.04 * (k % 2)), print_=('check', 'stripes', 'check', 'stripes')[k], palette=('fresh', 'pastel', 'fresh', 'pastel')[k], seed=50 + k)
    # module 0: the jewellery and make-up cabinet behind the mirror
    ya, yb = mod_y(0)
    j = 'jw'
    for z in (0.62, 1.02, 1.40, 1.76):
        add(j, box(0.02, ya + 0.018, z - 0.015, WFX - 0.04, yb, z), 'white_in')
    add(j, box(0.021, ya + 0.04, 1.03, 0.026, yb - 0.04, 1.38), 'mirror')                     # inner mirror
    # necklaces on hooks under the 1.76 shelf (to the back), hats and boxes above it
    for i in range(6):
        y = ya + 0.08 + 0.085 * i
        add(j, tube([(0.04, y, 1.744), (0.07, y, 1.744)], 0.004, 6), 'brass')
        pts = [(0.075, y - 0.03 + 0.06 * u, 1.735 - (0.12 + 0.05 * (i % 3)) * math.sin(math.pi * u)) for u in np.linspace(0, 1, 11)]
        add(j, tube(pts, 0.003, 5, caps=False), 'brass' if i % 2 == 0 else 'alu')
        add(j, ellipsoid(pts[5], (0.014, 0.008, 0.017), 8), ('g_rose', 'g_mint', 'g_sky', 'g_gold', 'g_plum', 'g_amber')[i])
    kp.boxed(j, (0.27, ya + 0.17, 1.76), (0.36, 0.22, 0.17), print_='dots', palette='pastel', seed=81)
    add(j, lathe([(0, 1.76), (0.11, 1.76), (0.11, 1.92), (0, 1.92)], 28, (0.28, ya + 0.44)), 'pin_a')
    add(j, lathe([(0, 1.92), (0.115, 1.92), (0.115, 1.94), (0, 1.94)], 28, (0.28, ya + 0.44)), 'pin_c')
    # perfume: two rows of bottles on the 1.40 shelf
    gl = ('g_rose', 'g_amber', 'g_mint', 'g_sky', 'g_plum', 'g_gold')
    for i in range(7):
        bottle(j, 0.40, ya + 0.08 + 0.075 * i, 1.40, 0.026, 0.13 - 0.02 * (i % 2), gl[i % 6])
        bottle(j, 0.26, ya + 0.11 + 0.075 * i, 1.40, 0.022, 0.16 - 0.03 * (i % 3), gl[(i + 3) % 6], cap='alu')
    # make-up on the 1.02 shelf: brushes in a cup, palettes, a row of polish bottles
    add(j, lathe([(0, 1.02), (0.045, 1.02), (0.048, 1.13), (0, 1.13)], 16, (0.30, ya + 0.10)), 'ceramic')
    for i in range(7):
        a = i * 0.9
        add(j, tube([(0.30 + 0.018 * math.cos(a), ya + 0.10 + 0.018 * math.sin(a), 1.05),
                     (0.30 + 0.04 * math.cos(a), ya + 0.10 + 0.04 * math.sin(a), 1.26)], 0.005, 6), 'oak_z')
        add(j, ellipsoid((0.30 + 0.041 * math.cos(a), ya + 0.10 + 0.041 * math.sin(a), 1.275), (0.011, 0.011, 0.024), 6), ('c_tan', 'c_pink')[i % 2])
    for k, yy in enumerate((ya + 0.22, ya + 0.37)):
        add(j, rbox((0.30, yy, 1.03), (0.18, 0.13, 0.02), 0.006, 3), 'blackm')
        for i, m in enumerate(('c_coral', 'c_pink', 'g_plum', 'c_red', 'g_rose', 'c_tan')):
            add(j, rbox((0.255 + 0.045 * (i % 3), yy - 0.03 + 0.06 * (i // 3), 1.0405), (0.036, 0.05, 0.003), 0.001, 2), m if k == 0 else gl[i % 6])
    for i in range(6):
        bottle(j, 0.44, ya + 0.46 + 0.07 * (i % 3), 1.02, 0.016, 0.07, ('c_red', 'c_coral', 'c_pink', 'g_plum', 'c_lilac', 'g_rose')[i], cap='blackm') if i < 3 else \
            bottle(j, 0.36, ya + 0.48 + 0.07 * (i % 3), 1.02, 0.016, 0.07, ('c_red', 'c_coral', 'c_pink', 'g_plum', 'c_lilac', 'g_rose')[i], cap='blackm')
    # scarves and knits on the 0.62 shelf: three colourful folded stacks
    scarf = [(236, 170, 170), (156, 180, 158), (240, 214, 140), (176, 160, 210), (150, 196, 230), (236, 128, 110)]
    for k in range(3):
        kp.folded(j, 0.29, ya + 0.12 + 0.185 * k, 0.62, (0.34, 0.16, 0.04), [scarf[(k * 2 + i) % 6] for i in range(5)], 6, rng, axis='x',
                  prints=[None, 'stripes', None] if k == 1 else None)
    # bags and a shoe box on the floor of module 0
    bag(j, (0.25, ya + 0.15, PLZ), (0.26, 0.12, 0.22), 'leather', 'brass', yaw=0)
    bag(j, (0.25, ya + 0.33, PLZ), (0.22, 0.11, 0.18), 'c_coral', 'alu', yaw=0)
    kp.boxed(j, (0.27, ya + 0.49, PLZ), (0.34, 0.16, 0.14), print_='stripes', palette='pastel', seed=83)
    # door-back racks (ride door 0): two shallow shelves of small bottles
    for z in (1.15, 1.50):
        add('wd0b', box(WFX - 0.002 - 0.06, ya + 0.06, z, WFX - 0.002, yb - 0.06, z + 0.012), 'oak_x')
        add('wd0b', box(WFX - 0.062, ya + 0.06, z + 0.012, WFX - 0.056, yb - 0.06, z + 0.05), 'oak_x')
        for i in range(6):
            bottle('wd0b', WFX - 0.032, ya + 0.10 + 0.075 * i, z + 0.012, 0.014, 0.07, ('g_rose', 'g_mint', 'g_gold', 'g_sky', 'g_plum', 'g_amber')[(i + int(z * 10)) % 6])
    # module 1: the fold-down desk
    ya, yb = mod_y(1)
    d = 'dk'
    add(d, box(0.021, ya + 0.04, 0.80, 0.03, yb - 0.04, 1.22), 'cork')                       # pinboard on the back
    for i, (m, y, z, w_, h_) in enumerate((('pin_a', ya + 0.08, 1.02, 0.12, 0.15), ('pin_b', ya + 0.24, 1.06, 0.15, 0.11), ('pin_c', ya + 0.42, 0.98, 0.10, 0.14),
                                           ('pin_d', ya + 0.15, 0.86, 0.14, 0.10), ('pin_b', ya + 0.36, 0.85, 0.12, 0.09))):
        add(d, box(0.030, y, z, 0.033, y + w_, z + h_), m)
    for z in (1.30, 1.64):
        add(d, box(0.02, ya + 0.018, z - 0.018, WFX - 0.04, yb, z), 'white_in')
    add('dk_led', box(0.10, ya + 0.04, 1.2805, 0.40, ya + 0.05, 1.283), 'led_off')
    add('dk_led_on', box(0.10, ya + 0.04, 1.280, 0.40, ya + 0.05, 1.2815), 'led')
    kp.books(d, 0.06, ya + 0.03, 1.30, 12, rng, along='y', depth=0.20, h=(0.17, 0.25))
    kp.boxed(d, (0.20, yb - 0.12, 1.30), (0.26, 0.18, 0.16), print_='geo', palette='pastel', seed=61, yaw=90)
    kp.books(d, 0.06, ya + 0.03, 1.64, 8, rng, along='y', depth=0.20, h=(0.17, 0.24))
    kp.jar(d, (0.22, ya + 0.36, 1.64), 0.04, 0.14, 'coffee')
    plant('dk_plant', 0.24, yb - 0.12, 1.64, 0.05, 0.10, rng, n=9)
    kp.boxed(d, (0.16, ya + 0.17, PLZ), (0.24, 0.26, 0.30), print_='stripes', palette='pastel', seed=63, yaw=90)
    kp.boxed(d, (0.16, ya + 0.44, PLZ), (0.24, 0.24, 0.26), print_='check', palette='fresh', seed=64, yaw=90)
    # the flap (built standing up: hinge line at x WFX - 0.03, z 0.74)
    f = 'dflap'
    wood(f, WFX - 0.05, ya + 0.025, 0.74, WFX - 0.03, yb - 0.025, 0.74 + 0.50, 'oak')
    add(f, box(WFX - 0.03, ya + 0.04, 0.74 + 0.44, WFX - 0.024, yb - 0.04, 0.74 + 0.46), 'white_cab')   # front lip (outside)
    # laptop and mug that land on the flap once it is down (world rest poses on the lowered flap)
    zt = 0.76
    add('laptop', rbox((0.86, (ya + yb) / 2, zt + 0.007), (0.24, 0.32, 0.014), 0.006, 3), 'alu')
    add('laptop', box(0.78, (ya + yb) / 2 - 0.13, zt + 0.0145, 0.90, (ya + yb) / 2 + 0.13, zt + 0.016), 'keys')
    add('laptop', xform(rbox((0, 0, 0.11), (0.012, 0.32, 0.22), 0.006, 3), T(0.735, (ya + yb) / 2, zt + 0.01) @ R('y', math.radians(-14))), 'alu')
    add('laptop', xform(box(0.0065, -0.15, 0.012, 0.0075, 0.15, 0.21), T(0.735, (ya + yb) / 2, zt + 0.01) @ R('y', math.radians(-14))), 'screen')
    add('mug', lathe([(0, zt), (0.04, zt), (0.042, zt + 0.09), (0.036, zt + 0.09), (0.034, zt + 0.012), (0, zt + 0.012)], 18, (0.98, ya + 0.12)), 'ceramic')
    # desk stool (lives in the window-seat cubby; rest pose at the desk)
    s = 'stool'
    sx, sy = STOOL_AT
    add(s, lathe(rprof(0.17, 0.42, 0.46, 0.01, 3), 28, (sx, sy)), 'oak_z')
    add(s, lathe(rprof(0.16, 0.455, 0.49, 0.012, 3), 28, (sx, sy)), 'seat_fab')
    for a in range(4):
        aa = a * math.pi / 2 + math.pi / 4
        add(s, tube([(sx + 0.12 * math.cos(aa), sy + 0.12 * math.sin(aa), 0.0), (sx + 0.09 * math.cos(aa), sy + 0.09 * math.sin(aa), 0.42)], 0.013, 8), 'oak_z')
    add(s, lathe([(0.10, 0.18), (0.11, 0.18), (0.11, 0.19), (0.10, 0.19)], 24, (sx, sy)), 'oak_z')
    # modules 2+3: hanging, double doors
    ya, yb = mod_y(2)[0], mod_y(3)[1]
    add('hang', tube([(0.30, ya + 0.03, 1.98), (0.30, yb - 0.03, 1.98)], 0.012, 10), 'alu')
    add('hang', box(0.02, ya + 0.02, 2.04, WFX - 0.002, yb - 0.02, 2.058), 'white_in')
    add('hang', box(0.02, ya + MW - 0.009, 0.62, WFX - 0.002, ya + MW + 0.009, 2.04), 'white_in')        # centre divider
    tops = [(236, 128, 110), (246, 244, 240), (150, 172, 196), (240, 196, 80), (156, 180, 158), (232, 150, 170), (60, 74, 110),
            (196, 182, 160), (90, 138, 200), (226, 178, 172), (110, 170, 120), (246, 244, 240)]
    prints = [None, 'stripes', None, None, 'dots', None, None, 'stripes', None, None, None, 'dots']
    Mr = R('z', math.radians(32))
    ys = list(np.linspace(ya + 0.08, ya + MW - 0.07, 6)) + list(np.linspace(ya + MW + 0.07, yb - 0.08, 6))
    for i, yy in enumerate(ys):
        tee_into(f'hg{i // 3}', Mr, 0.30, yy, 1.98, tops[i], print_=prints[i], seed=70 + i, length=(0.78, 0.92, 0.66, 0.98, 0.70, 0.86)[i % 6], width=0.36)
    add('hang', box(0.02, ya + 0.02, 0.62 - 0.018, WFX - 0.002, yb - 0.02, 0.62), 'white_in')
    pal = [[(236, 128, 110), (246, 244, 240), (240, 196, 80)], [(150, 172, 196), (60, 74, 110), (246, 244, 240)],
           [(110, 170, 120), (232, 150, 170), (196, 182, 160)], [(90, 138, 200), (240, 196, 80), (214, 92, 80)]]
    for k in range(4):
        def fold(nm, k=k):
            kp.folded(nm, 0.0, 0.0, 0.0, (0.26, 0.30, 0.045), [pal[k][(i + k) % 3] for i in range(5)], 4, rng, axis='x',
                      prints=([None, 'stripes', None] if k % 2 else [None, None, 'dots']))
        placed(fold, f'hf{k}', T(0.30, ya + 0.16 + 0.30 * k, 0.62) @ R('z', math.pi / 2))
    for k, m in enumerate(('c_wht', 'leather', 'c_navy', 'c_pink')):
        shoe_pair('hshoe', 0.30, ya + 0.16 + 0.30 * k, PLZ, m, yaw=90, L=0.24)
    # plinth drawer under modules 2+3 with the folding step stool
    dr = 'pdr'
    y0p, y1p = ya + 0.02, yb - 0.02
    add(dr, box(WFX - 0.02, y0p, 0.015, WFX, y1p, PLZ - 0.024), 'oak_y')
    add(dr, box(0.06, y0p + 0.02, 0.015, WFX - 0.02, y1p - 0.02, 0.028), 'white_in')
    for bb in (box(0.06, y0p + 0.02, 0.028, WFX - 0.02, y0p + 0.032, PLZ - 0.04), box(0.06, y1p - 0.032, 0.028, WFX - 0.02, y1p - 0.02, PLZ - 0.04),
               box(0.06, y0p + 0.032, 0.028, 0.072, y1p - 0.032, PLZ - 0.04)):
        add(dr, bb, 'white_in')
    add(dr, box(WFX, (y0p + y1p) / 2 - 0.10, PLZ - 0.07, WFX + 0.006, (y0p + y1p) / 2 + 0.10, PLZ - 0.058), 'brass')
    # slippers beside the stool in the drawer
    tw = ('pil_white', 'pil_sage', 'pil_sand', 'c_blue', 'pil_white', 'c_pink', 'pil_sage', 'pil_sand')
    for k, yy in enumerate(list(np.arange(y1p - 0.07, y1p - 0.53, -0.092)) + list(np.arange(y0p + 0.07, y0p + 0.20, 0.092))):
        add('pdr_c', tube([(0.12, yy, 0.028 + 0.045), (0.50, yy, 0.028 + 0.045)], 0.045, 16), tw[k % len(tw)])
    # the step stool (rest pose: standing on the floor in front of the drawer); it lives in the drawer
    st = 'step'
    cx, cy = STEP_AT
    wood(st, cx - 0.15, cy - 0.18, 0.13, cx + 0.15, cy + 0.18, 0.15, 'oak')
    for b in (box(cx - 0.15, cy - 0.18, 0.0, cx + 0.15, cy - 0.16, 0.13), box(cx - 0.15, cy + 0.16, 0.0, cx + 0.15, cy + 0.18, 0.13),
              box(cx - 0.15, cy - 0.16, 0.0, cx - 0.13, cy + 0.16, 0.13), box(cx + 0.13, cy - 0.16, 0.0, cx + 0.15, cy + 0.16, 0.13)):
        add(st, b, 'sage_paint')
    add(st, box(cx + 0.15, cy - 0.06, 0.07, cx + 0.152, cy + 0.06, 0.10), 'oak_y')


STOOL_AT = (1.20, 1.21)                          # desk stool at the desk
STOOL_HOME = (0.81, 2.98)                        # in the window-seat cubby
STEP_AT = (1.18, 2.00)                           # step stool standing in front of the plinth drawer
STEP_IN = (0.32, 0.028)                          # its x and z inside the closed drawer


# ------------------------------------------------------------------------------------------- window seat, rug, pendant
def build_seat(rng):
    x0, x1, y0, y1, zt = SEAT
    s = 'seat'
    add(s, box(x0 + 0.002, y0, 0.0, x0 + 0.02, y1, zt), 'white_cab')
    add(s, box(x1 - 0.02, y0, 0.0, x1, y1, zt), 'white_cab')
    add(s, box(LIDX[1], y0, 0.0, LIDX[1] + 0.018, y1, zt), 'white_cab')               # divider (lid box | cubby)
    add(s, box(x0 + 0.02, y1 - 0.02, 0.0, x1 - 0.02, y1, zt), 'white_in')
    add(s, box(x0 + 0.02, y0, 0.0, LIDX[1], y0 + 0.02, zt - 0.002), 'oak_x')                # oak front of the box
    add(s, box(x0 + 0.02, y0 + 0.02, 0.0, LIDX[1], y1 - 0.02, 0.04), 'white_in')
    add(s, box(x0 + 0.02, y0 + 0.02, 0.10, LIDX[1], y0 + 0.022 + 0.0, 0.102), 'white_in')
    add(s, box(LIDX[1] + 0.018, y0 + 0.02, 0.0, x1 - 0.02, y1 - 0.02, 0.012), 'white_in')   # cubby floor
    wood('seat_top2', LIDX[1] - 0.002, y0 - 0.01, zt, x1, y1, zt + 0.035, 'oak')            # fixed top over the cubby
    # the lid (hinged along its back edge) with its cushion
    wood('slid', LIDX[0] - 0.02, y0 - 0.01, zt, LIDX[1] - 0.004, y1 - 0.004, zt + 0.035, 'oak')
    add('slid', rbox(((LIDX[0] + LIDX[1]) / 2 - 0.01, (y0 + y1) / 2 + 0.01, zt + 0.035 + 0.045), (LIDX[1] - LIDX[0] - 0.01, y1 - y0 - 0.05, 0.09), 0.035, 5), 'seat_fab')
    # inside the box: four pairs of shoes (toes to the wall) and two bags standing at the back
    for (x, y, m, hl) in ((0.15, y0 + 0.12, 'c_blue', 0.0), (0.41, y0 + 0.12, 'c_coral', 0.05), (0.15, y0 + 0.31, 'c_pink', 0.0)):
        shoe_pair('sbox', x, y, 0.04, m, yaw=90, L=0.24, heel=hl)
    bag('sbag', (0.37, y1 - 0.10, 0.04), (0.20, 0.08, 0.20), 'pil_sage', 'brass', yaw=0)
    bag('sbag', (0.53, y1 - 0.12, 0.04), (0.10, 0.08, 0.16), 'c_teal', 'alu', yaw=90)
    shoe_pair('sbox', 0.41, y0 + 0.24, 0.04, 'c_yel', yaw=90, L=0.22, hgt=0.05)


def build_rug_pendant():
    add('rug', rbox((1.00, 1.60, 0.006), (0.70, 2.10, 0.012), 0.005, 3), 'rug')
    px, py = PEND
    add('pend', tube([(px, py, H), (px, py, 2.18)], 0.004, 6), 'blackm')
    add('pend', lathe([(0.0, 2.21), (0.012, 2.21), (0.20, 2.04), (0.215, 2.03), (0.21, 2.02), (0.0, 2.05)], 32, (px, py)), 'shade')
    add('pend_on', ellipsoid((px, py, 2.06), (0.06, 0.06, 0.05), 10), 'bulb')


def laundry(bx0, bx1, by0, top):
    """Rumpled clothes heaped in the laundry basket: three soft draped layers and a hanging sleeve."""
    xc, yc = (bx0 + bx1) / 2, by0 + 0.21
    for k, (m, dx, dy, w, d, z) in enumerate((('c_blue', -0.01, -0.02, 0.24, 0.26, 0.015), ('c_coral', 0.02, 0.03, 0.20, 0.20, 0.045),
                                              ('c_wht', -0.03, 0.06, 0.14, 0.16, 0.07))):
        duvet('bs_ldry', xc + dx - w / 2, xc + dx + w / 2, yc + dy - d / 2, yc + dy + d / 2, top + z, top - 0.05, m, 20 + k, 'snwe',
              r=0.02, puff=0.03)
    add('bs_ldry', tube([(xc + 0.06, yc - 0.12, top + 0.04), (xc + 0.08, yc - 0.16, top), (xc + 0.085, yc - 0.17, top - 0.14)], 0.028, 10), 'pil_sage')


# ------------------------------------------------------------------------------------------- build
WOMAN = None
LOOK = dict(skin=(234, 196, 172), top=(214, 130, 116), bottom=(150, 172, 204), shoes=(246, 246, 244), sole=(250, 250, 250),
            hair=(60, 42, 32), hair_style='pony', sleeves='long', print=None, fabric=True)


def build():
    global WOMAN
    materials()
    rng = np.random.default_rng(11)
    build_shell()
    build_blinds()
    build_bed(rng)
    build_headboard(rng)
    build_wardrobe(rng)
    build_seat(rng)
    build_rug_pendant()
    add('_t', (np.array([[[0, 0, -5.0], [0.001, 0, -5.0], [0, 0.001, -5.0]]]), np.array([[[0, 0, 1.0]] * 3])), 'wall')
    WOMAN = fg.Person('w', 'woman', look=LOOK).build('stand', at=W0)
    ya = mod_y(2)[0]
    bx0, bx1, by0, by1, bz = BS
    if ph is not None and KIT:
        kit_looks()
        ph.model('fplant', 'potted_plant_04', at=(2.82, 3.09, HB[4]), height=0.40, yaw=200, proxy_mat='leaf2')              # alpha plant 2
        ph.model('apple', 'food_apple_01', at=(1.02, 1.38, 0.76), height=0.075, proxy_mat='c_red')
        ph.model('vase', 'ceramic_vase_01', at=(1.20, 3.04, bz + 0.04), height=0.20, yaw=10, proxy_mat='ceramic')
        lo, hi = ph.model('bs_bask', 'wicker_basket_01', at=((bx0 + bx1) / 2, by0 + 0.21, 0.035), size=0.31, yaw=90, proxy_mat='c_tan')
        laundry(bx0, bx1, by0, hi[2])
        ph.model('wfc3', 'wicker_basket_02', at=(0.30, mod_y(3)[0] + 0.47, FLAP_Z[0] + 0.26), size=0.22, yaw=90, mode='ride', proxy_mat='c_tan')
        ph.credits(HERE)
    else:
        plant('fplant', 2.82, 3.09, HB[4], 0.06, 0.10, rng, n=10)
        add('apple', ellipsoid((1.02, 1.38, 0.76 + 0.038), (0.038, 0.038, 0.038), 12), 'c_red')
        add('vase', lathe([(0, bz + 0.04), (0.05, bz + 0.04), (0.06, bz + 0.12), (0.03, bz + 0.24), (0, bz + 0.24)], 18, (1.20, 3.04)), 'ceramic')
        add('bs_bask', rbox(((bx0 + bx1) / 2, by0 + 0.21, 0.035 + 0.11), (0.28, 0.31, 0.22), 0.03, 3), 'c_tan')
        laundry(bx0, bx1, by0, 0.035 + 0.22)


# ------------------------------------------------------------------------------------------- camera
def P(x, y, z, yaw, pitch, vf=84.0):
    return dict(pos=(x, y, z), yaw=yaw, pitch=pitch, vf=vf)


def look(x, y, z, tx, ty, tz, vf=84.0):
    dx, dy, dz = tx - x, ty - y, tz - z
    return P(x, y, z, math.degrees(math.atan2(dx, dy)), math.degrees(math.atan2(dz, math.hypot(dx, dy))), vf)


# (t0, t1, (start, end), cut_in): cut_in = True means a hard cut into this station
ST = [
    (0.00, 1.70, (look(1.72, 0.42, 1.32, 1.15, 2.60, 0.80, 86), look(1.70, 0.70, 1.40, 1.15, 2.70, 0.85, 80)), False),    # 0 hook: bed base slams
    (1.90, 3.30, (look(2.30, 0.42, 1.62, 2.10, 3.00, 0.70, 80), look(2.22, 0.75, 1.55, 2.05, 3.10, 0.75, 76)), False),    # 1 bedding, headboard
    (3.50, 4.45, (look(2.72, 0.80, 1.60, 0.30, 1.95, 1.25, 86), look(2.62, 1.00, 1.55, 0.30, 2.05, 1.20, 82)), False),    # 2a wardrobe modules
    (4.65, 5.60, (look(1.75, 1.45, 1.35, 0.25, 2.15, 1.20, 78), look(1.62, 1.65, 1.40, 0.25, 2.15, 1.25, 74)), False),    # 2b hanging bay fills
    (5.80, 6.60, (look(1.22, 1.75, 1.25, 0.55, 3.10, 0.45, 78), look(1.15, 1.95, 1.22, 0.55, 3.10, 0.50, 74)), False),    # 3a window seat, bedside land
    (6.80, 7.50, (look(1.35, 1.95, 1.05, 0.55, 3.20, 0.95, 80), look(1.25, 2.12, 1.10, 0.55, 3.20, 1.00, 76)), False),    # 3b blinds come down
    (7.70, 9.20, (look(0.65, 0.20, 2.25, 2.00, 2.60, 0.50, 84), look(0.78, 0.42, 2.15, 2.00, 2.70, 0.55, 80)), False),    # 4 rug, pendant (high, SW)
    (9.40, 11.00, (look(0.68, 1.95, 1.00, 2.35, 1.95, 0.45, 80), look(0.84, 1.95, 1.05, 2.35, 1.95, 0.50, 76)), False),   # 5a bed lifts: level side view
    (11.20, 12.60, (look(0.95, 1.30, 1.50, 2.25, 2.00, 0.32, 76), look(1.05, 1.55, 1.48, 2.25, 2.05, 0.32, 72)), False),  # 5b looking into the base
    (12.80, 14.30, (look(1.15, 1.20, 1.55, 2.25, 3.10, 1.10, 80), look(1.22, 1.75, 1.45, 2.25, 3.10, 1.12, 74)), False),  # 6a headboard slides apart
    (14.50, 15.90, (look(2.85, 1.45, 1.70, 2.00, 3.10, 1.05, 76), look(2.75, 2.05, 1.50, 1.95, 3.10, 1.12, 66)), False),  # 6b the niche, close
    (16.10, 17.70, (look(1.30, 0.35, 1.05, 0.60, 1.25, 0.95, 80), look(1.28, 0.50, 1.02, 0.60, 1.25, 0.92, 74)), False),  # 7a desk folds down (side-on)
    (17.90, 19.00, (look(2.15, 1.80, 1.45, 0.55, 1.15, 0.95, 80), look(2.02, 1.55, 1.42, 0.55, 1.15, 0.95, 76)), False),  # 7b she sits
    (19.20, 20.10, (look(1.40, 2.35, 1.42, 0.85, 1.20, 0.95, 72), look(1.35, 2.15, 1.40, 0.85, 1.20, 0.95, 66)), False),  # 7c 3/4 front of her at the desk
    (20.30, 22.00, (look(1.38, 2.45, 1.62, 0.40, 0.55, 1.15, 82), look(1.32, 2.05, 1.52, 0.40, 0.55, 1.15, 78)), False),  # 8a mirror swings open
    (22.20, 23.15, (look(1.62, 1.80, 1.72, 0.62, 0.52, 1.22, 76), look(1.50, 1.58, 1.62, 0.62, 0.50, 1.22, 70)), False),  # 8b jewellery: her 3/4 at mid-distance
    (23.35, 25.40, (look(1.30, 2.40, 1.25, 0.35, 3.00, 0.55, 78), look(1.20, 2.50, 1.30, 0.35, 3.00, 0.50, 74)), True),  # 9a window-seat lid lifts
    (25.60, 26.90, (look(0.42, 2.82, 1.80, 0.32, 3.00, 0.20, 74), look(0.40, 2.84, 1.58, 0.32, 3.00, 0.20, 70)), False),  # 9b straight down into the seat box
    (27.10, 28.60, (look(1.32, 2.72, 1.35, 0.70, 2.00, 0.08, 78), look(1.30, 2.62, 1.15, 0.80, 1.95, 0.06, 72)), True),  # 10a drawer + step stool (aisle)
    (28.80, 30.20, (look(1.15, 2.15, 2.05, 0.25, 2.12, 2.40, 68), look(1.05, 2.12, 2.08, 0.25, 2.12, 2.40, 62)), True),  # 10b straight at the top flaps
    (30.40, 31.60, (look(1.20, 1.90, 1.65, 1.20, 2.62, 0.20, 74), look(1.20, 2.02, 1.55, 1.20, 2.62, 0.20, 68)), True),  # 11a bedside pulls out (looking in)
    (31.80, 32.80, (look(0.85, 2.05, 1.30, 1.20, 3.00, 0.25, 72), look(0.95, 2.15, 1.25, 1.20, 3.00, 0.25, 68)), False),  # 11b the basket
    (33.00, 34.05, (look(2.45, 2.65, 1.75, 0.40, 0.90, 1.00, 84), look(2.32, 2.40, 1.66, 0.40, 0.85, 1.00, 80)), False),  # 12a it all closes (wardrobe)
    (34.25, 36.80, (look(2.58, 0.30, 1.60, 1.40, 2.40, 0.85, 82), look(2.32, 0.76, 1.46, 1.45, 2.50, 0.88, 70)), False),  # 12b headboard closes; she reads
    (37.00, DUR, (look(2.86, 0.14, 2.20, 0.95, 2.60, 0.70, 92), look(2.55, 0.55, 1.85, 0.95, 2.60, 0.80, 84)), False),    # 13 final wide
]


HOOK_T = 0.22
HOOK_P = look(1.18, 1.30, 1.45, 0.95, 2.40, 1.25, 68)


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
    if t < HOOK_T:                                   # frame 1 closer on her; whips back as the bed base slams in
        A = HOOK_P
        st0 = ST[0]
        u0 = c01(t / (st0[1] - st0[0]))
        Bc = _pose(*st0[2], 0.55 * eoc(c01(u0 / 0.25)) + 0.45 * u0)
        e = smooth(c01((t - 0.02) / (HOOK_T - 0.02)))
        c = lerp_cam(A, Bc, e, lift=0.0)
        c['vfov'] = A['vf'] + (Bc['vfov'] - A['vf']) * e
        return c
    for i, (t0, t1, (a, b), _) in enumerate(ST):
        if t < t1 or i == len(ST) - 1:
            u = c01((t - t0) / (t1 - t0))
            if i == len(ST) - 1:
                s = math.sin(math.pi * u / 2)
            elif i == 0:
                s = 0.55 * eoc(c01(u / 0.25)) + 0.45 * u
            else:
                s = 0.55 * u + 0.45 * (1 - (1 - u) ** 3)
            return _pose(a, b, s)
        n0, _, (na, nb), cut = ST[i + 1]
        if t < n0:
            if cut:
                return _pose(a, b, 1.0 + (t - t1) / (t1 - t0))
            u = smooth((t - t1) / (n0 - t1))
            A, Bc = _pose(a, b, 1.0), _pose(na, nb, 0.0)
            c = lerp_cam(A, Bc, u, lift=2.0)
            c['vfov'] = A['vfov'] + (Bc['vfov'] - A['vfov']) * u
            return c
    return _pose(*ST[-1][2], 1.0)


# ------------------------------------------------------------------------------------------- beat sheet (seconds)
BASE_T = 0.24                                    # hook: the bed base lands
PLAT_T, MAT_T, HB_T = 0.62, 0.92, 1.22
DUV_T = 2.05
WM_T = (3.56, 3.74, 3.92, 4.10)                  # wardrobe modules slide in (north one first)
WCD_T = (4.55, 5.42)                             # wardrobe doors 2+3 open / shut (build fill)
SEAT_T = 5.92
BL_T = (6.35, 6.45, 6.95)                        # blinds: head lands, slats run down, bottom lands
BSIDE_T = 6.20
RUG_T, PEND_T = 7.80, 8.20
LIFT_T = (9.65, 10.95, 11.95, 12.40)             # bed: lift starts, fully up, close starts, shut
HBO_T = (13.05, 13.50)                           # headboard panels slide apart
HBC_T = (34.95, 35.35)                           # headboard panels slide shut (cascade)
HBLED_T = 13.75
DESKD_T = (16.30, 16.85)                         # wardrobe door 1 swings right round, flat on door 2
FLAP_T = (16.95, 17.45)                          # flap folds down
DLED_T = 17.10
STOOL_T = (17.15, 17.75)                         # stool rolls from the cubby to the desk
SIT_T = (18.50, 18.90)
UP_T = (20.25, 20.60)
STOOL_TUCK = (20.55, 20.85)
MIR_T = (21.45, 22.20)                           # mirror door swings open
SLID_T = (24.15, 24.65, 26.35, 26.70)            # seat lid: up starts, up, down starts, shut
PDR_T = (27.30, 27.62, 29.95, 30.20)             # plinth drawer: out, out, in, in
STEP_T = (27.70, 28.25, 29.45, 29.90)            # step stool lifts out and stands; folds back
FLAPS_T = (28.55, 28.95, 29.95, 30.25)           # top flaps lift / close
BSPO_T = (30.65, 31.05, 32.55, 32.85)            # bedside pull-out: out, out, in, in
CASC = dict(mir=(33.10, 33.50), flap=(33.45, 33.85), door1=(33.85, 34.19))
SIT2_T = (34.75, 35.20)                          # she sits on the bed with the book
FINAL_T = 37.0


# ------------------------------------------------------------------------------------------- lights (fixed slots)
LSKY = (12.5, 13.2, 14.4)
LSUN = (240000.0, 200000.0, 140000.0)
LFILL = (1.9, 1.88, 1.84)
LBOX = (7.5, 7.3, 7.0)
LLAMP = (70.0, 60.0, 44.0)


def kk(L, f):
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


def lights(mats4, vis):
    t = mats4['_t'][0, 3] if '_t' in mats4 else (0.0 if not REST else -1.0)
    R_ = 1.0 if REST else 0.0
    Ls = []
    Ls.append(rect_light((WX0, D + 0.24, WZ0), (WX1 - WX0, 0, 0), (0, 0, WZ1 - WZ0), LSKY, always=1))                  # 0 sky (faces -y)
    sc = np.array([(WX0 + WX1) / 2, D + 0.12, (WZ0 + WZ1) / 2 + 0.1]) - SUN_DIR * 3.0
    Ls.append(spot_rect(tuple(sc), tuple(SUN_DIR), 0.07, LSUN, 0.0))                                                  # 1 sun
    Ls.append(rect_light((0.15, 0.02, 0.35), (0, 0, 2.2), (2.7, 0, 0), LFILL))                                         # 2 fill +y (south wall)
    Ls.append(rect_light((W - 0.008, 0.2, 0.75), (0, 0, 1.7), (0, 2.6, 0), kk(LFILL, 0.85)))                           # 3 fill -x (east wall)
    Ls.append(rect_light((0.1, 0.2, H - 0.01), (0, 2.8, 0), (2.8, 0, 0), kk(LFILL, 0.75)))                             # 4 ceiling fill (down)
    Ls.append(rect_light((1.30, 0.45, 0.35), (0, 0, 1.9), (0, 2.1, 0), kk(LFILL, 0.9)))                                # 5 aisle fill toward the wardrobe (-x)
    wo = max(R_, ramp(t, WCD_T[0], WCD_T[1] + 0.2, 0.2), ramp(t, PDR_T[0], PDR_T[3], 0.3))
    Ls.append(rect_light((1.10, 1.55, 0.15), (0, 0, 2.45), (0, 1.15, 0), kk(LFILL, 2.8 * wo)))                          # 6 into the hanging bay (-x)
    lf = max(R_, ramp(t, LIFT_T[0] + 0.25, LIFT_T[2] + 0.15, 0.3))
    Ls.append(rect_light((1.50, 1.15, 0.58), (0, 1.15, 0), (1.4, 0, 0), kk(LBOX, 0.55 * lf)))                         # 7 into the bed base (down)
    hb = 1.0 if REST else ramp(t, HBLED_T, HBC_T[0] + 0.1, 0.06)
    Ls.append(rect_light((NICHE[0] + 0.04, HB[2] + 0.06, NICHE[3] + 0.010), (0, 0.015, 0), (NICHE[1] - NICHE[0] - 0.08, 0, 0), kk(LBOX, 1.6 * hb)))   # 8 niche strip (down)
    dl = 1.0 if REST else ramp(t, DLED_T, CASC['flap'][0], 0.06)
    ya, yb = mod_y(1)
    Ls.append(rect_light((0.10, ya + 0.04, 1.279), (0, yb - ya - 0.08, 0), (0.30, 0, 0), kk(LBOX, 1.3 * dl)))           # 9 desk strip (down)
    mo = max(R_, ramp(t, MIR_T[0], CASC['mir'][1], 0.25))
    ya, yb = mod_y(0)
    Ls.append(rect_light((1.20, ya + 0.02, 0.35), (0, 0, 1.8), (0, yb - ya + 0.2, 0), kk(LFILL, 2.0 * mo)))             # 10 into the mirror cabinet (-x)
    so = max(R_, ramp(t, SLID_T[0], SLID_T[3], 0.25))
    Ls.append(facing((0.45, 2.30, 0.95), (0, 0.6, -0.8), 0.8, 0.4, kk(LFILL, 3.0 * so)))                          # 11 into the seat box
    bo = max(R_, ramp(t, BSPO_T[0], BSPO_T[3], 0.25))
    Ls.append(rect_light((0.95, 2.10, 0.10), (0, 0, 0.9), (0.5, 0, 0), kk(LFILL, 2.6 * bo)))                            # 12 toward the bedside (+y)
    Ls.append(sphere_light((PEND[0], PEND[1], 2.07), 0.02, kk(LLAMP, 0.0 if not REST else 0.0)))                         # 13 pendant bulb (kept dark)
    return Ls


BLENDER = dict(
    exposure=-1.10,
    persistent=False,
    look='AgX - Medium High Contrast',
    separate=['backdrop'],
    fill_lights=[2, 3, 4, 5, 6, 7, 10, 11, 12],
    wood_scale=(55.0, 1.6),
    bake_rect={'backdrop': (-3.0, 7.0, -2.0, 6.0)},
    bake_px={'backdrop': 0.006, 'floor': 0.0015},
    shutter=0.35,
    geo_bevel=0.004,
    geo_bevel_skip=('w_', 'room', 'floor', 'ground', 'backdrop', 'ceil', 'hg', 'hf', 'duv', 'pil', 'spil', 'throw', 'bmat', 'wm',
                    'bcont', 'jw', 'wd0b', 'dk', 'sbox', 'sbag', 'hshoe', 'pdr_c', 'wfc', 'hb_books', 'hb_plant', 'bs_ldry', 'slid', 'book'),
    transparent_bounces=2,
)


# ------------------------------------------------------------------------------------------- timeline
def door_angle(t, o, c, deg, out=0.40, shut=0.24, ease=0.8):
    """Door swing angle (radians, >= 0): opens over `out` from o (eased with a small overshoot), shuts over `shut` from c."""
    a = 0.0
    if t >= o:
        a = math.radians(deg) * eob(c01((t - o) / out), ease)
    if t >= c:
        u = c01((t - c) / shut)
        a = math.radians(deg) * (1 - u * u)
        tau = t - c - shut
        if tau > 0:
            a = -math.radians(1.2) * math.exp(-tau / 0.05) * abs(math.sin(math.pi * tau / 0.09))
    return a


def travel(t, o0, o1, c0, c1, dist):
    """Pull-out travel 0..dist: eased out (o0..o1), hold with a tiny settle, eased back (c0..c1) with a settle."""
    if t < o0:
        return 0.0
    if t < o1:
        u = (t - o0) / (o1 - o0)
        return dist * eob(u, 0.6)
    if t < c0:
        tau = t - o1
        return dist + 0.005 * math.exp(-tau / 0.07) * math.sin(2 * math.pi * tau / 0.14)
    if t < c1:
        u = (t - c0) / (c1 - c0)
        return dist * (1 - u * u)
    tau = t - c1
    return -0.004 * math.exp(-tau / 0.05) * abs(math.sin(math.pi * tau / 0.10))


def lift_angle(t):
    a0, a1, c0, c1 = LIFT_T
    full = math.radians(40)
    if t < a0:
        return 0.0
    if t < a1:
        u = (t - a0) / (a1 - a0)
        return full * (0.5 - 0.5 * math.cos(math.pi * u)) * (1 + 0.03 * math.sin(math.pi * u))
    if t < c0:
        tau = t - a1
        return full + math.radians(0.8) * math.exp(-tau / 0.08) * math.sin(2 * math.pi * tau / 0.18)
    if t < c1:
        u = (t - c0) / (c1 - c0)
        return full * (1 - u ** 1.6)
    return 0.0


def flap_angle(t):
    """Desk flap: 0 = standing up inside the door, 90 = down (horizontal)."""
    o0, o1 = FLAP_T
    c0, c1 = CASC['flap']
    a = 0.0
    if t >= o0:
        u = c01((t - o0) / (o1 - o0))
        a = 90.0 * (u * u * (3 - 2 * u))
        if t > o1:
            tau = t - o1
            a = 90.0 - 1.5 * math.exp(-tau / 0.06) * abs(math.sin(math.pi * tau / 0.11))
    if t >= c0:
        u = c01((t - c0) / (c1 - c0))
        a = 90.0 * (1 - smooth(u))
    return math.radians(a)


def blind_z(i, t):
    """Slat i (from the top) height offset: slats stacked on the bottom rail until the rail passes their final height."""
    zf = BL_TOP - i * (BL_TOP - BL_BOT) / (NSL - 1)
    h0, l0, l1 = BL_T
    stack0 = BL_TOP + 0.015
    if REST:
        return 0.0
    if t < l0:
        zr = BL_BOT - 1.0
        zr = stack0 - NSL * 0.004
    elif t < l1:
        u = (t - l0) / (l1 - l0)
        zr = (stack0 - NSL * 0.004) + (BL_BOT - (stack0 - NSL * 0.004)) * (u ** 1.1)
    else:
        zr = BL_BOT
    z = max(zf, zr + (NSL - 1 - i) * 0.004)
    return z - zf


def timeline():
    tl = Timeline(rk, FPS)
    tl.custom('_t', lambda t: (T(t, 0, 0), False))
    cen, ev = tl.cen, tl.ev
    drop, fly, slide, from_camera = tl.drop, tl.fly, tl.slide, tl.from_camera

    if REST:
        WOMAN.animate(tl, visible=os.environ.get('ROOM_W') == '1')
        for nm in ('hb_led', 'dk_led'):
            tl.custom(nm, lambda t: (I4, False))
        for nm in ('stb_l', 'stb_r', 'str_l', 'str_r'):
            x = BX0 + 0.045 if nm.endswith('l') else BX1 - 0.045
            pb, pa = strut_ends(0.0, x)
            M = aim(pb, pa) if nm.startswith('stb') else aim(pa, pb) @ R('x', math.pi)
            tl.custom(nm, lambda t, M=M: (M, True))
        for nm in ('laptop', 'mug'):
            tl.custom(nm, lambda t: (I4, False))
        tl.custom('stool', lambda t: (T(STOOL_HOME[0] - STOOL_AT[0], STOOL_HOME[1] - STOOL_AT[1], 0.0), True))
        tl.custom('step', lambda t: (T(STEP_IN[0] - STEP_AT[0], 0, STEP_IN[1]), True))
        tl.custom('dflap', lambda t: (I4, True))
        return tl

    def appear(name, t_on, t_off=None):
        tl.custom(name, lambda t: (I4, t >= t_on and (t_off is None or t < t_off)))

    def ride(name, base, rider):
        tl.custom(name, lambda t: (rider(t) @ base(t)[0], base(t)[1]))

    cam_pos = lambda t: np.array(camera(t)['pos'])

    # ================= 0-1.7 hook: the bed base slams down by the lens; platform, mattress, headboard
    base = drop('bbase', BASE_T - 0.20, BASE_T, 0.85, 0.035, 1.0, 'deep')
    ride('bcont', base, lambda t: I4)
    plat0 = drop('bplat', PLAT_T - 0.16, PLAT_T, 0.45, 0.03, 0.75, 'thud')
    mat0 = drop('bmat', MAT_T - 0.18, MAT_T, 0.50, 0.06, 0.70, 'bwomp')
    hb = drop('hboard', HB_T - 0.20, HB_T, 0.70, 0.03, 0.85, 'thud')
    for nm in ('hb_side', 'hb_niche', 'hb_in', 'hb_led', 'hb_led_on', 'hb_books', 'hb_lamp', 'hb_plant', 'hb_art', 'bside', 'bs_po', 'bs_ldry', 'bs_bask'):
        pass

    def lift_M(t):
        return about((0, HINGE[0], HINGE[1]), R('x', -lift_angle(t)))

    def on_plat(base_fn):
        return lambda t: (lift_M(t) @ base_fn(t)[0], base_fn(t)[1])
    tl.custom('bplat', on_plat(plat0))
    tl.custom('bmat', on_plat(mat0))
    duv0 = drop('duv', DUV_T - 0.16, DUV_T, 0.40, 0.03, 0.55, 'swish', tilt=0.18)
    tl.custom('duv', on_plat(duv0))
    for k in range(4):
        t1 = DUV_T + 0.32 + 0.13 * k
        f_ = drop(f'pil{k}', t1 - 0.15, t1, 0.35, 0.12 if k >= 2 else 0.08, 0.40, 'boing' if k == 3 else 'tick')
        tl.custom(f'pil{k}', on_plat(f_))
    f_ = drop('throw', DUV_T + 0.95, DUV_T + 1.10, 0.30, 0.04, 0.4, 'swish', tilt=0.25)
    tl.custom('throw', on_plat(f_))
    f_ = drop('book', DUV_T + 1.18, DUV_T + 1.30, 0.22, 0.05, 0.35, 'tick')
    drop('fplant', DUV_T + 1.00, DUV_T + 1.16, 0.30, 0.05, 0.4, 'pip')
    BOOK_BASE = on_plat(f_)
    for sd, x in (('l', BX0 + 0.045), ('r', BX1 - 0.045)):
        def stb(t, x=x):
            pb, pa = strut_ends(lift_angle(t), x)
            return aim(pb, pa), t >= BASE_T - 0.20 and base(t)[1]
        def strd(t, x=x):
            pb, pa = strut_ends(lift_angle(t), x)
            return aim(pa, pb) @ R('x', math.pi), t >= PLAT_T
        tl.custom(f'stb_{sd}', lambda t, f=stb: (base(t)[0] @ f(t)[0] if t < BASE_T + 0.3 else f(t)[0], f(t)[1]))
        tl.custom(f'str_{sd}', lambda t, f=strd: (plat0(t)[0] @ f(t)[0] if t < PLAT_T + 0.3 else f(t)[0], f(t)[1]))
    for nm in ('hb_side', 'hb_niche', 'hb_in', 'hb_led', 'hb_books', 'hb_lamp', 'hb_plant', 'hb_art'):
        ride(nm, hb, lambda t: I4)
    tl.custom('hb_led', lambda t: (hb(t)[0], hb(t)[1] and not (HBLED_T <= t < HBC_T[0] + 0.1)))
    tl.custom('hb_led_on', lambda t: (I4, HBLED_T <= t < HBC_T[0] + 0.1))
    nx0, nx1 = NICHE[0], NICHE[1]
    sh = (nx1 - nx0) / 2 - 0.01

    def panel(sign):
        def f(t):
            M0, v = hb(t)
            if t < HBO_T[0]:
                return M0, v
            u = c01((t - HBO_T[0]) / (HBO_T[1] - HBO_T[0]))
            d = sh * eob(u, 0.5)
            if t >= HBC_T[0]:
                u2 = c01((t - HBC_T[0]) / (HBC_T[1] - HBC_T[0]))
                d = sh * (1 - u2 * u2)
                tau = t - HBC_T[1]
                if tau > 0:
                    d = -0.004 * math.exp(-tau / 0.05) * abs(math.sin(math.pi * tau / 0.10))
            return T(sign * d, 0, 0), True
        return f
    tl.custom('hb_pl', panel(-1)); tl.custom('hb_pr', panel(1))
    ev(HBO_T[0] + 0.02, 'hb_click', 0.55, 'click')
    ev(HBO_T[1], 'hb_slide', 0.6, 'zip'); tl.events[-1]['len'] = HBO_T[1] - HBO_T[0]
    ev(HBO_T[1] + 0.05, 'hb_stop', 0.5, 'clack')
    ev(HBLED_T, 'hb_led', 0.55, 'chime')
    ev(HBC_T[1], 'hb_shut', 0.6, 'zip'); tl.events[-1]['len'] = HBC_T[1] - HBC_T[0]
    ev(HBC_T[1] + 0.03, 'hb_shut2', 0.6, 'clack')

    # bedside: lands in the build (at 6.2), pulls out at surprise 7
    bsd = drop('bside', BSIDE_T - 0.18, BSIDE_T, 0.55, 0.03, 0.75, 'thud')
    drop('bs_top', BSIDE_T + 0.16, BSIDE_T + 0.30, 0.25, 0.02, 0.55, 'clack')
    drop('vase', BSIDE_T + 0.40, BSIDE_T + 0.54, 0.25, 0.05, 0.35, 'clink')

    def bspo(t):
        M0, v = bsd(t)
        d = travel(t, *BSPO_T, 0.40)
        return T(0, -d, 0) @ M0, v
    tl.custom('bs_po', bspo)
    for nm in ('bs_bask', 'bs_ldry'):
        ride(nm, bspo, lambda t: I4)
    ev(BSPO_T[0] + 0.02, 'bs_click', 0.5, 'click')
    ev(BSPO_T[1], 'bs_roll', 0.6, 'roll')
    ev(BSPO_T[1] + 0.10, 'bs_boing', 0.45, 'boing')
    ev(BSPO_T[3], 'bs_shut', 0.7, 'thud')

    # ================= 1.9-3.3 bedding (above); 3.5-5.6 the wardrobe wall
    wm = {}
    for k in range(4):
        wm[k] = slide(f'wm{k}', WM_T[k] - 0.30, WM_T[k], (0, -(WY0 + MW * (k + 1)) - 0.25, 0), 0.6, 0.85, 'thud' if k % 2 == 0 else 'clunk')
    mods = {0: ['jw', 'wfc0'], 1: ['dk', 'dk_led', 'dk_led_on', 'dk_plant', 'wfc1'], 2: ['hang', 'hg0', 'hg1', 'hf0', 'hf1', 'hshoe', 'wfc2'],
            3: ['hg2', 'hg3', 'hf2', 'hf3', 'wfc3']}
    for k, names in mods.items():
        for nm in names:
            if nm in rk.INST:
                ride(nm, wm[k], lambda t: I4)
    tl.custom('dk_led', lambda t: (wm[1](t)[0], wm[1](t)[1] and not (DLED_T <= t < CASC['flap'][0])))
    tl.custom('dk_led_on', lambda t: (I4, DLED_T <= t < CASC['flap'][0]))

    def hinge_z(k, sign, angle_fn, hx=WFX + 0.01):
        ya, yb = mod_y(k)
        hy = ya if sign < 0 else yb

        def f(t):
            M0, v = wm[k](t)
            return M0 @ about((hx, hy, 0.0), R('z', sign * angle_fn(t))), v
        return f
    wd0 = hinge_z(0, -1, lambda t: door_angle(t, MIR_T[0], CASC['mir'][0], 96, out=MIR_T[1] - MIR_T[0], ease=0.4))
    tl.custom('wd0', wd0)
    ride('wd0b', wd0, lambda t: I4)
    wd1 = hinge_z(1, 1, lambda t: door_angle(t, DESKD_T[0], CASC['door1'][0], 178, out=DESKD_T[1] - DESKD_T[0], shut=0.34, ease=0.25), hx=WFX + 0.025)
    tl.custom('wd1', wd1)
    tl.custom('wd2', hinge_z(2, -1, lambda t: door_angle(t, WCD_T[0], WCD_T[1], 100, out=0.30)))
    tl.custom('wd3', hinge_z(3, 1, lambda t: door_angle(t, WCD_T[0] + 0.06, WCD_T[1] + 0.05, 100, out=0.30)))
    ev(WCD_T[0] + 0.05, 'wcd_open', 0.55, 'swish')
    ev(WCD_T[1] + 0.26, 'wcd_shut', 0.85, 'thud')
    # the hanging bay fills while its doors are open
    for i in range(4):
        t1 = WCD_T[0] + 0.30 + 0.09 * i
        f_ = slide(f'hg{i}', t1 - 0.16, t1, (0, 0, 0.30), 1.0, 0.4, 'zip' if i == 0 else 'tick')
        ride(f'hg{i}', f_, lambda t, k=(2 if i < 2 else 3): wm[k](t)[0])
    for i in range(4):
        t1 = WCD_T[0] + 0.66 + 0.06 * i
        f_ = drop(f'hf{i}', t1 - 0.12, t1, 0.22, 0.04, 0.3, 'pip' if i % 2 else 'tick')
        ride(f'hf{i}', f_, lambda t, k=(2 if i < 2 else 3): wm[k](t)[0])
    f_ = drop('hshoe', WCD_T[0] + 0.92, WCD_T[0] + 1.04, 0.18, 0.04, 0.3, 'tick')
    ride('hshoe', f_, lambda t: wm[2](t)[0])
    for k in range(4):
        def flap(t, k=k):
            M0, v = wm[k](t)
            a = door_angle(t, FLAPS_T[0] + 0.05 * k, FLAPS_T[2] + 0.04 * k, 78, out=0.32, shut=0.22) if k >= 2 else 0.0
            return M0 @ about((WFX + 0.01, 0.0, FLAP_Z[1]), R('y', -a)), v
        tl.custom(f'wf{k}', flap)
    ev(FLAPS_T[0] + 0.06, 'flaps_up', 0.55, 'swish')
    ev(FLAPS_T[1], 'flaps_wow', 0.45, 'chime2')
    ev(FLAPS_T[2] + 0.26, 'flaps_shut', 0.7, 'clack')
    ev(FLAPS_T[2] + 0.30, 'flaps_shut2', 0.6, 'clack')

    # plinth drawer (modules 2+3) with slippers and the step stool
    pdr = lambda t: (T(travel(t, *PDR_T, 0.42), 0, 0) @ wm[2](t)[0], wm[2](t)[1])
    tl.custom('pdr', pdr)
    ride('pdr_c', pdr, lambda t: I4)
    ev(PDR_T[0] + 0.02, 'pdr_click', 0.5, 'click')
    ev(PDR_T[1], 'pdr_out', 0.6, 'zip'); tl.events[-1]['len'] = PDR_T[1] - PDR_T[0]
    ev(PDR_T[3], 'pdr_shut', 0.75, 'thud')

    p_in = np.array([STEP_IN[0] - STEP_AT[0], 0.0, STEP_IN[1]])

    def step(t):
        M0, v = pdr(t)
        a0, a1, c0, c1 = STEP_T
        if t < a0 or t >= c1:
            return M0 @ T(*p_in), v
        if a1 <= t < c0:
            tau = t - a1
            return T(0, 0, 0.004 * math.exp(-tau / 0.05) * abs(math.sin(math.pi * tau / 0.10))), True
        u = (t - a0) / (a1 - a0) if t < a1 else 1 - (t - c0) / (c1 - c0)
        e = smooth(u)
        pin = M0[:3, 3] + p_in
        p = pin * (1 - e)
        p[2] += 0.30 * math.sin(math.pi * u)
        tilt = math.radians(14) * math.sin(math.pi * u)
        return T(*p) @ about((STEP_AT[0], STEP_AT[1], 0.0), R('y', tilt)), True
    tl.custom('step', step)
    ev(STEP_T[0] + 0.05, 'step_lift', 0.45, 'swish')
    ev(STEP_T[1], 'step_land', 0.75, 'clack')
    ev(STEP_T[1] + 0.12, 'step_boing', 0.45, 'boing')
    ev(STEP_T[3], 'step_back', 0.55, 'clack')

    # ================= 5.8-7.5 window seat, blinds, bedside
    seat = drop('seat', SEAT_T - 0.20, SEAT_T, 0.55, 0.03, 0.9, 'thud')
    drop('seat_top2', SEAT_T + 0.18, SEAT_T + 0.32, 0.28, 0.02, 0.6, 'clack')
    lid0 = drop('slid', SEAT_T + 0.70, SEAT_T + 0.86, 0.35, 0.04, 0.55, 'bwomp')
    a0, a1, c0, c1 = SLID_T

    def lid(t):
        M0, v = lid0(t)
        a = 0.0
        if t >= a0:
            a = math.radians(82) * eob(c01((t - a0) / (a1 - a0)), 0.5)
        if t >= c0:
            u = c01((t - c0) / (c1 - c0))
            a = math.radians(82) * (1 - u * u)
        return about((0, SEAT[3] - 0.01, SEAT[4] + 0.035), R('x', -a)) @ M0, v
    tl.custom('slid', lid)
    for nm in ('sbox', 'sbag'):
        ride(nm, seat, lambda t: I4)
    ev(a0 + 0.04, 'lid_open', 0.5, 'swish')
    ev(a1, 'lid_up', 0.45, 'boing')
    ev(c1, 'lid_shut', 0.7, 'thud')
    h0, l0, l1 = BL_T
    from_camera('bl_head', h0 - 0.16, h0, cam_pos(h0), 0.25, 0.5, 'clunk')
    blh = tl.anims['bl_head']
    for i in range(NSL):
        tl.custom(f'bl_s{i}', lambda t, i=i: ((blh(t)[0] if t < h0 else I4) @ T(0, 0, blind_z(i, t)), blh(t)[1]))

    def bot(t):
        if t < l0:
            return (blh(t)[0] if t < h0 else I4) @ T(0, 0, (BL_TOP + 0.015 - NSL * 0.004) - BL_BOT), blh(t)[1]
        u = c01((t - l0) / (l1 - l0))
        z0 = (BL_TOP + 0.015 - NSL * 0.004)
        z = z0 + (BL_BOT - z0) * (u ** 1.1)
        tau = t - l1
        if tau > 0:
            z = BL_BOT + 0.006 * math.exp(-tau / 0.06) * abs(math.sin(math.pi * tau / 0.10))
        return T(0, 0, z - BL_BOT), True
    tl.custom('bl_bot', bot)
    ev(l0 + 0.02, 'bl_ratchet', 0.5, 'ratchet')
    ev(l0 + 0.08, 'bl_run', 0.4, 'creak'); tl.events[-1]['dur'] = l1 - l0 - 0.05
    ev(l1, 'bl_land', 0.55, 'click')
    ev(l1 + 0.15, 'bl_sun', 0.45, 'chime2')

    # ================= 7.7-9.2 rug, pendant, plant
    def rug(t):
        if t < RUG_T - 0.30:
            return I4, False
        u = eoc(c01((t - (RUG_T - 0.30)) / 0.30))
        s = 0.02 + 0.98 * u
        return about((1.0, 2.65, 0.0), S(1.0, s, 1.0)), True
    tl.custom('rug', rug)
    ev(RUG_T, 'rug', 0.55, 'swish')
    f_ = slide('pend', PEND_T - 0.28, PEND_T, (0, 0, 0.75), 0.9, 0.55, 'tink')

    # ================= 9.4-12.6 surprise 1: the bed lifts on its struts
    ev(LIFT_T[0] + 0.03, 'lift_click', 0.5, 'click')
    ev(LIFT_T[0] + 0.10, 'lift_hiss', 0.7, 'bs_hiss'); tl.events[-1]['dur'] = LIFT_T[1] - LIFT_T[0]
    ev(LIFT_T[1], 'lift_up', 0.55, 'clunk')
    ev(LIFT_T[1] + 0.25, 'lift_wow', 0.45, 'chime2')
    ev(LIFT_T[2] + 0.05, 'lift_down', 0.5, 'bs_hiss'); tl.events[-1]['dur'] = LIFT_T[3] - LIFT_T[2]
    ev(LIFT_T[3], 'lift_shut', 0.95, 'deep')

    # ================= 16.1-20.1 surprise 3: the desk
    ev(DESKD_T[0] + 0.02, 'd_click', 0.5, 'click')
    ev(DESKD_T[0] + 0.10, 'd_creak', 0.4, 'creak'); tl.events[-1]['dur'] = 0.4

    def dflap(t):
        M0, v = wm[1](t)
        return M0 @ about((WFX - 0.03, 0.0, 0.74), R('y', flap_angle(t))), v
    tl.custom('dflap', dflap)
    ev(FLAP_T[0] + 0.05, 'flap_hiss', 0.5, 'bs_hiss'); tl.events[-1]['dur'] = FLAP_T[1] - FLAP_T[0]
    ev(FLAP_T[1], 'flap_down', 0.75, 'clack')
    ev(DLED_T, 'dled', 0.5, 'chime')
    drop('laptop', FLAP_T[1] + 0.25, FLAP_T[1] + 0.38, 0.22, 0.03, 0.4, 'tick')
    drop('mug', FLAP_T[1] + 0.42, FLAP_T[1] + 0.54, 0.20, 0.06, 0.35, 'clink')
    drop('apple', FLAP_T[1] + 0.55, FLAP_T[1] + 0.67, 0.20, 0.12, 0.35, 'boing')
    for k_, nm in enumerate(('laptop', 'mug', 'apple')):
        f0 = tl.anims[nm]
        tc = CASC['flap'][0] - 0.30 + 0.05 * k_

        def g(t, f0=f0, tc=tc):
            M, v = f0(t)
            if t < tc:
                return M, v
            u = smooth(c01((t - tc) / 0.22))
            return T(-0.58 * u, 0, 0.03 * math.sin(math.pi * u)) @ M, v
        tl.custom(nm, g)
    ev(CASC['flap'][0] - 0.10, 'desk_clear', 0.35, 'swish')

    def stool(t):
        hx, hy = STOOL_HOME[0] - STOOL_AT[0], STOOL_HOME[1] - STOOL_AT[1]
        if t < STOOL_T[0]:
            return T(hx, hy, 0), True
        if t < STOOL_T[1]:
            u = (t - STOOL_T[0]) / (STOOL_T[1] - STOOL_T[0])
            # out of the cubby (south), then down the aisle
            e = eoc(u)
            if e < 0.25:
                p = np.array([hx, hy - 0.42 * e / 0.25])
            else:
                q = (e - 0.25) / 0.75
                p = np.array([hx + (0 - hx) * q, (hy - 0.42) + (0 - (hy - 0.42)) * q])
            return T(p[0], p[1], 0), True
        if t < STOOL_TUCK[0]:
            return I4, True
        u = smooth(c01((t - STOOL_TUCK[0]) / (STOOL_TUCK[1] - STOOL_TUCK[0])))
        if t < CASC['flap'][0] - 0.4:
            return T(-0.32 * u, 0, 0), True
        u2 = smooth(c01((t - (CASC['flap'][0] - 0.4)) / 0.45))
        p = np.array([-0.32, 0.0]) + (np.array([hx, hy]) - np.array([-0.32, 0.0])) * u2
        return T(p[0], p[1], 0), True
    tl.custom('stool', stool)
    ev(STOOL_T[1], 'stool_roll', 0.55, 'roll')
    ev(STOOL_T[1] + 0.02, 'stool_stop', 0.35, 'tick')
    ev(STOOL_TUCK[1], 'stool_tuck', 0.3, 'roll')
    ev(CASC['flap'][0] + 0.05, 'stool_home', 0.3, 'roll')

    # ================= 20.3-23.7 surprise 4: the mirror cabinet
    ev(MIR_T[0] + 0.02, 'mir_click', 0.5, 'click')
    ev(MIR_T[0] + 0.10, 'mir_creak', 0.45, 'creak'); tl.events[-1]['dur'] = MIR_T[1] - MIR_T[0]
    ev(MIR_T[1] + 0.10, 'mir_wow', 0.45, 'chime2')

    # ================= 33.0-36.8 cascade: everything closes
    ev(CASC['mir'][0] + 0.24 + 0.02, 'c_mir', 0.75, 'thud')
    ev(CASC['flap'][1], 'c_flap', 0.7, 'clack')
    ev(CASC['door1'][0] + 0.34, 'c_door1', 0.8, 'thud')

    people(tl, BOOK_BASE)
    ev(FINAL_T + 0.1, 'final', 0.45, 'chime2')
    return tl


# ------------------------------------------------------------------------------------------- the woman
W0 = (0.98, 2.10, -18.0)                          # frame 1: facing the window, 3/4 rear to the hook camera
BED_SIT = (1.52, 2.50, -90.0)                     # on the bed edge (head end), facing the wardrobe
BED_STAND = (1.18, 2.50, -90.0)
FOOT_AT = (2.00, 0.50, 5.0)                       # by the foot of the bed, watching
DESK_STAND = (1.40, 1.22, -90.0)
DESK_SIT = (1.22, 1.21, -90.0)
MIR_AT = (1.10, 0.56, -72.0)
FOOT_SIT = (1.52, 1.18, -90.0)                    # on the bed foot (corner), watching the window seat and drawer
_W = {}


def _walk(name, keys):
    if name not in _W:
        _W[name] = fg.walk(keys, WOMAN)
    return _W[name]


WALK1 = [(1.35, W0), (1.70, (1.12, 2.35, None)), (1.95, BED_STAND)]
WALK2 = [(8.35, BED_STAND), (8.85, (1.18, 1.75, None)), (9.30, (1.22, 0.95, None)), (9.75, (1.40, 0.58, None)), (10.15, (1.85, 0.50, None)),
         (10.40, FOOT_AT)]
WALK3 = [(17.05, FOOT_AT), (17.55, (1.70, 0.82, None)), (18.00, (1.48, 1.02, None)), (18.35, DESK_STAND)]
WALK4 = [(20.65, DESK_STAND), (20.95, (1.32, 0.90, None)), (21.30, MIR_AT)]
WALK5 = [(23.25, MIR_AT), (23.55, (1.28, 0.85, None)), (23.85, (1.20, 1.18, -90.0))]
SITB_T = (1.95, 2.35)
UPB_T = (7.95, 8.35)
SITF_T = (23.85, 24.25)
UPF_T = (32.95, 33.30)
WALK6 = [(33.30, (1.20, 1.18, -90.0)), (33.75, (1.18, 1.85, None)), (34.10, (1.18, 2.50, -90.0))]
READ_T = (34.10, 34.50)
READ_SIT = (1.52, 2.50, -90.0)
LEGS_T = (34.55, 35.15)                           # she swings her legs up and leans back on the pillows
BED_READ = (1.90, 2.40, 245.0)
BOOK_T = 35.55                                    # she picks up the book from the duvet beside her


def idle_pose(t, base=None):
    q = dict(base or fg.POSES['stand'])
    q['hip_l'] = q.get('hip_l', 0) + 3 + 2 * math.sin(2 * math.pi * 0.35 * t)
    q['knee_l'] = q.get('knee_l', 0) + 7 + 3 * math.sin(2 * math.pi * 0.35 * t)
    q['spine_side'] = q.get('spine_side', 0) + 2.5 * math.sin(2 * math.pi * 0.35 * t)
    q['elbow_l'] = 26; q['elbow_r'] = 22; q['sh_l'] = 8; q['sh_r'] = 6; q['sh_l_out'] = 7; q['sh_r_out'] = 6
    q['neck_turn'] = 12 * math.sin(2 * math.pi * 0.12 * t)
    return q


def sit_watch(t, seat, look_fn=None):
    q = dict(WOMAN.sit_pose(seat))
    q['sh_l'] = 24; q['sh_r'] = 28; q['elbow_l'] = 38; q['elbow_r'] = 42; q['sh_l_out'] = 10; q['sh_r_out'] = 10
    q['spine'] = q.get('spine', 0) + 4 + 2 * math.sin(2 * math.pi * 0.3 * t)
    q['neck_turn'] = (look_fn(t) if look_fn else 0.0) + 6 * math.sin(2 * math.pi * 0.15 * t)
    q['neck'] = q.get('neck', 0) - 4
    return q


def build_look(t):
    """Head turn while she watches the build from the bed (facing west): wardrobe ahead, window right, bed left."""
    keys = [(2.3, 0.0), (3.4, 8.0), (5.6, -10.0), (6.0, -55.0), (7.3, -50.0), (7.8, 10.0), (8.4, 20.0)]
    for (ta, a), (tb, b) in zip(keys, keys[1:]):
        if t < tb:
            return a + (b - a) * smooth(c01((t - ta) / (tb - ta)))
    return keys[-1][1]


def foot_look(t):
    """Head turn while she watches from the bed foot (facing west): window seat to her right, drawer ahead-right."""
    keys = [(24.2, -30.0), (26.8, -35.0), (27.3, -20.0), (30.2, -18.0), (30.6, -45.0), (33.0, -42.0)]
    for (ta, a), (tb, b) in zip(keys, keys[1:]):
        if t < tb:
            return a + (b - a) * smooth(c01((t - ta) / (tb - ta)))
    return keys[-1][1]


def desk_pose(t):
    q = dict(fg.POSES['sit_desk'])
    w = math.sin(2 * math.pi * t * 2.6)
    q['elbow_r'] = 62 + 7 * w
    q['elbow_l'] = 60 - 6 * w
    q['neck'] = 16 + 3 * math.sin(2 * math.pi * t * 0.5)
    tr = smooth(c01((t - 19.30) / 0.35)) * (1 - smooth(c01((t - 19.95) / 0.30)))
    q['neck_turn'] = 42 * tr                         # a glance to her right (north), a sliver of face
    q['spine_twist'] = 10 * tr
    return q


REACH = dict(fg.POSES['stand'], sh_r=58, sh_r_out=10, elbow_r=24, spine=6, neck=4, sh_l=8, elbow_l=20, knee_l=8, hip_l=4)
BROWSE = dict(fg.POSES['stand'], sh_r=40, sh_r_out=8, elbow_r=70, sh_l=12, elbow_l=30, spine=8, neck=10, knee_l=8, hip_l=4)
BROWSE_UP = dict(fg.POSES['stand'], sh_r=82, sh_r_out=14, elbow_r=86, sh_l=14, elbow_l=34, spine=-2, neck=-20, neck_turn=18, knee_l=10, hip_l=5)
WATCH = dict(fg.POSES['stand'], elbow_l=26, elbow_r=30, sh_r=10, neck=2, knee_l=8, hip_l=4, sh_l_out=7, sh_r_out=6)


def woman_state(t):
    w = WOMAN
    if t < WALK1[0][0]:
        q = idle_pose(t)
        g = smooth(c01((t - 0.30) / 0.30)) * (1 - smooth(c01((t - 1.05) / 0.30)))
        q['neck_turn'] = 48 * g                       # she glances back over her right shoulder as the bed slams in
        q['spine_twist'] = 14 * g
        return q, w.root(q, W0)
    if t < WALK1[-1][0]:
        pf, af = _walk('w1', WALK1)
        return pf(t), w.root(pf(t), af(t))
    seat = MZ + 0.03
    sitq = sit_watch(t, seat, build_look)
    if t < SITB_T[1]:
        e = smooth(c01((t - SITB_T[0]) / (SITB_T[1] - SITB_T[0])))
        q = fg.lerp_pose('stand', sitq, e)
        Ms, Mt = w.root('stand', BED_STAND), w.root(sitq, BED_SIT, seat=seat)
        M = Mt.copy(); M[:3, 3] = Ms[:3, 3] + (Mt[:3, 3] - Ms[:3, 3]) * e
        return q, M
    if t < UPB_T[0]:
        return sitq, w.root(sitq, BED_SIT, seat=seat)
    if t < UPB_T[1]:
        e = smooth(c01((t - UPB_T[0]) / (UPB_T[1] - UPB_T[0])))
        q = fg.lerp_pose(sitq, 'stand', e)
        Ms, Mt = w.root(sitq, BED_SIT, seat=seat), w.root('stand', BED_STAND)
        M = Mt.copy(); M[:3, 3] = Ms[:3, 3] + (Mt[:3, 3] - Ms[:3, 3]) * e
        return q, M
    if t < WALK2[0][0]:
        q = idle_pose(t)
        return q, w.root(q, BED_STAND)
    if t < WALK2[-1][0]:
        pf, af = _walk('w2', WALK2)
        return pf(t), w.root(pf(t), af(t))
    if t < WALK3[0][0]:                              # by the bed foot, watching the bed lift and the headboard
        q = idle_pose(t, WATCH)
        q['neck_turn'] = (-10 if t < 12.7 else 15) + 6 * math.sin(2 * math.pi * 0.15 * t)
        q['neck'] = 6 if t < 12.7 else -2
        return q, w.root(q, FOOT_AT)
    if t < WALK3[-1][0]:
        pf, af = _walk('w3', WALK3)
        return pf(t), w.root(pf(t), af(t))
    sq = fg.POSES['sit_desk']
    if t < SIT_T[0]:
        q = idle_pose(t)
        return q, w.root(q, DESK_STAND)
    if t < SIT_T[1]:
        e = smooth((t - SIT_T[0]) / (SIT_T[1] - SIT_T[0]))
        q = fg.lerp_pose('stand', sq, e)
        Ms, Mt = w.root('stand', DESK_STAND), w.root(sq, DESK_SIT, seat=0.49)
        M = Mt.copy(); M[:3, 3] = Ms[:3, 3] + (Mt[:3, 3] - Ms[:3, 3]) * e
        return q, M
    if t < UP_T[0]:
        q = desk_pose(t)
        return q, w.root(q, DESK_SIT, seat=0.49)
    if t < UP_T[1]:
        e = smooth((t - UP_T[0]) / (UP_T[1] - UP_T[0]))
        q = fg.lerp_pose(sq, 'stand', e)
        Ms, Mt = w.root(sq, DESK_SIT, seat=0.49), w.root('stand', DESK_STAND)
        M = Mt.copy(); M[:3, 3] = Ms[:3, 3] + (Mt[:3, 3] - Ms[:3, 3]) * e
        return q, M
    if t < WALK4[0][0]:
        q = idle_pose(t)
        return q, w.root(q, DESK_STAND)
    if t < WALK4[-1][0]:
        pf, af = _walk('w4', WALK4)
        return pf(t), w.root(pf(t), af(t))
    if t < WALK5[0][0]:                              # at the mirror cabinet
        q = fg.track([(21.30, idle_pose(21.30)), (21.42, REACH), (21.62, REACH), (21.95, idle_pose(21.95)), (22.35, BROWSE), (22.70, BROWSE_UP), (23.00, BROWSE_UP), (23.15, BROWSE),
                      (23.25, idle_pose(23.25))])(t)
        return q, w.root(q, MIR_AT)
    if t < WALK5[-1][0]:
        pf, af = _walk('w5', WALK5)
        return pf(t), w.root(pf(t), af(t))
    seat = MZ + 0.03
    fq = sit_watch(t, seat, foot_look)
    if t < SITF_T[1]:
        e = smooth(c01((t - SITF_T[0]) / (SITF_T[1] - SITF_T[0])))
        q = fg.lerp_pose('stand', fq, e)
        Ms, Mt = w.root('stand', (1.20, 1.18, -90.0)), w.root(fq, FOOT_SIT, seat=seat)
        M = Mt.copy(); M[:3, 3] = Ms[:3, 3] + (Mt[:3, 3] - Ms[:3, 3]) * e
        return q, M
    if t < UPF_T[0]:
        return fq, w.root(fq, FOOT_SIT, seat=seat)
    if t < UPF_T[1]:
        e = smooth(c01((t - UPF_T[0]) / (UPF_T[1] - UPF_T[0])))
        q = fg.lerp_pose(fq, 'stand', e)
        Ms, Mt = w.root(fq, FOOT_SIT, seat=seat), w.root('stand', WALK6[0][1])
        M = Mt.copy(); M[:3, 3] = Ms[:3, 3] + (Mt[:3, 3] - Ms[:3, 3]) * e
        return q, M
    if t < WALK6[-1][0]:
        pf, af = _walk('w6', WALK6)
        return pf(t), w.root(pf(t), af(t))
    eq = sit_watch(t, seat)
    if t < READ_T[1]:
        e = smooth(c01((t - READ_T[0]) / (READ_T[1] - READ_T[0])))
        q = fg.lerp_pose('stand', eq, e)
        Ms, Mt = w.root('stand', WALK6[-1][1]), w.root(eq, READ_SIT, seat=seat)
        M = Mt.copy(); M[:3, 3] = Ms[:3, 3] + (Mt[:3, 3] - Ms[:3, 3]) * e
        return q, M
    if t < LEGS_T[0]:
        return eq, w.root(eq, READ_SIT, seat=seat)
    rq = read_pose(t, seat)
    e = smooth(c01((t - LEGS_T[0]) / (LEGS_T[1] - LEGS_T[0])))
    if e < 1:
        q = fg.lerp_pose(eq, rq, e)
        at = tuple(a + (b - a) * e for a, b in zip(READ_SIT, BED_READ))
        return q, w.root(q, at, seat=seat)
    return rq, w.root(rq, BED_READ, seat=seat)


def read_pose(t, seat):
    """Sitting up on the bed, legs out, leaning back on the pillows; she picks up the book beside her and reads."""
    q = dict(fg.POSES['sit_floor'])
    q['spine'] = -14
    q['knee_l'] = 18; q['hip_l'] = 84; q['ankle_l'] = -20                         # one knee a little bent
    pick = smooth(c01((t - (BOOK_T - 0.35)) / 0.25)) * (1 - smooth(c01((t - BOOK_T) / 0.30)))
    hold = smooth(c01((t - BOOK_T) / 0.35))
    q['sh_l'] = 18 + 16 * hold + 10 * pick; q['sh_r'] = 18 + 16 * hold
    q['elbow_l'] = 30 + 52 * hold; q['elbow_r'] = 30 + 52 * hold
    q['sh_l_out'] = 12 + 26 * pick - 4 * hold; q['sh_r_out'] = 12 - 4 * hold
    q['spine_twist'] = 22 * pick
    q['neck'] = 8 + 34 * hold + 3 * math.sin(2 * math.pi * 0.2 * t)
    q['neck_turn'] = 20 * pick
    return q


def hands_mid(t):
    q, M = woman_state(t)
    Ms = WOMAN.fk(q, M)
    out = []
    for s in ('l', 'r'):
        F = Ms[f'farm_{s}']
        out.append(F[:3, :3] @ np.array([0.0, 0.0, -WOMAN.p['fore'] - 0.04]) + F[:3, 3])
    return (out[0] + out[1]) / 2, Ms['farm_r']


def people(tl, book_base):
    cache = {}

    def st(t):
        if t not in cache:
            if len(cache) > 64:
                cache.clear()
            cache[t] = woman_state(t)
        return cache[t]
    WOMAN.animate(tl, pose=lambda t: st(t)[0], M=lambda t: st(t)[1], visible=True)
    # the book: lies on the duvet until she picks it up, then rides between her hands (opened flat, facing her)
    rest = np.array(BOOK_REST)

    def book(t):
        if t < BOOK_T:
            return book_base(t)
        e = smooth(c01((t - BOOK_T) / 0.30))
        hm, F = hands_mid(min(t, 39.99))
        tgt = hm + np.array([0.0, 0.0, 0.02])
        p = rest + (tgt - rest) * e
        M = T(*p) @ R('x', math.radians(-60) * e) @ T(*(-rest))
        return M, True
    tl.custom('book', book)
    for k in range(4):
        tl.ev(1.45 + 0.17 * k, f'w_step{k}', 0.2, 'pip')
    tl.ev(SITB_T[1], 'w_sit', 0.4, 'boing')
    tl.ev(SIT_T[1], 'w_sit2', 0.35, 'tick')
    tl.ev(21.42, 'w_reach', 0.35, 'tick')
    tl.ev(SITF_T[1], 'w_sit3', 0.35, 'tick')
    tl.ev(READ_T[1], 'w_sit4', 0.4, 'swish')
    tl.ev(BOOK_T + 0.1, 'w_book', 0.35, 'riffle')


def music_cfg():
    return dict(bpm=BPM, MUSIC=dict(drop_at=0, chords=[[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62]],
                                    roots=[45, 41, 43, 40], pluck_bars=[0, 1], riser=False, hush=[[33.0, 36.9]]))


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(out, exist_ok=True)
    build()
    rk.write_scene(os.path.join(out, 'scene.bin'))
    timeline().export(DUR, camera, lights, out, subframes=int(os.environ.get('ROOM_SUB', '3')))
    json.dump(music_cfg(), open(os.path.join(out, 'music.json'), 'w'))
