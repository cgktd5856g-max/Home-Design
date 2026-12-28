"""Only 1.6 m Wide, But Look at This Kitchen (N8): a galley kitchen builds around a woman, then seven smart-storage reveals.

Frame 1: shot from the doorway down the 4 m length of an empty corridor kitchen, 1.6 m wide; she stands mid-room with
her arms out sideways (elbows bent), hands near both walls. By 0.24 s the sink base slams in near the lens. The kitchen
builds fast (base run, north run, worktop, sink, hob, sage tiles, oak shelves, blind, wall cabinets, tall units). Then
the reveals: 1 pull-out pantry tower, 2 corner carousel, 3 toe-kick drawers, 4 pull-out pegboard, 5 appliance garage,
6 spice pull-out beside the hob (she cooks), 7 fold-down table with two folding stools from a hook (she sits with a
cup). Lights on, everything closes, drifting wide back to the hook pose (loops).

    ROOM_REST=1 python3 ../../pipeline/run.py project.py <workdir> probe 0.5,1.5,...   # finished room, station start poses
    ROOM_REST=1 ROOM_END=1 ...                                                         # station end poses
Units: metres. x = east, y = north, z = up. Room x 0..W, y 0..D, z 0..H. Doorway: south wall. Window: north wall.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'pipeline'))
import roomkit as rk
from roomkit import (srgb, mat, add, box, lathe, rprof, tube, ellipsoid, rbox, T, S, R, about, xform, wood, wood_mats,
                     rect_light, sphere_light, spot_rect)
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

W, D, H = 1.60, 4.00, 2.70
FPS = 25
DUR = 30.0 if REST else 40.0
BPM = 124.0
CAPTIONS = []                                    # no on-screen text

DX0, DX1 = 0.62, 1.25                            # doorway (south wall)
LF = 0.60                                        # left run carcass front (doors 0.60..0.62)
RF = 1.25                                        # right run carcass front (doors 1.23..1.25)
NF = 3.40                                        # north run carcass front (doors 3.38..3.40)
PLZ = 0.12                                       # plinth top
CT = 0.92                                        # worktop top (oak 0.88..0.92)
WCZ = (1.48, 2.30)                               # wall cabinets
WCX = 0.34                                       # wall cabinet carcass front (doors 0.34..0.36)
TOPZ = (2.32, 2.66)                              # top cupboards
WX0, WX1, WZ0, WZ1 = 0.30, 1.10, 1.05, 2.30      # window (north wall)
FR = (0.04, 0.64)                                # fridge column (y)
PT = (0.67, 0.95)                                # pantry tower (y); slides +x by PT_OUT
PT_OUT = 0.52
SB = (0.98, 1.78)                                # sink base
DB = (1.80, 2.30)                                # drawer base
HBY = (2.32, 2.90)                               # hob base
SP = (2.92, 3.08)                                # spice pull-out; slides +x by SP_OUT
SP_OUT = 0.46
FB = (3.10, 3.40)                                # filler base
TK = ((1.00, 1.76), (1.82, 2.28))                # toe-kick drawers (y); slide +x by TK_OUT
TK_OUT = 0.42
TKX = 0.55                                       # plinth face (x)
CC = (0.62, 1.06)                                # carousel door (x)
TRAY_HOME = (0.84, 3.70)
TRAY_OUT = (0.85, 3.12)
TRAY_Z = (0.20, 0.52)
GAR = (1.16, 1.58, 3.60, 3.98, CT, 1.40)         # appliance garage x0, x1, y0, y1, z0, z1
TU = (0.04, 0.56)                                # right tall unit (y)
PB = (0.58, 0.78)                                # pegboard housing (y); board slides -x by PB_OUT
PB_OUT = 0.33
SHY = (0.80, 2.58)                               # right-wall oak shelves (y)
SHZ = (1.55, 1.92)
TAB = (1.35, 2.15)                               # fold-down table (y)
HINGE_T = (1.57, 0.775)                          # table hinge (x, z), table top surface down: x 1.03..1.57
TAB_X0 = 1.03
BRK_Y = 1.75                                     # table bracket
RB = (2.60, 3.40)                                # right base unit (y)
STOOL_HOOK = (1.565, 2.40, 1.00)                 # where the folded stools hang
STOOL_AT = ((1.30, 1.10), (1.30, 2.40))          # stool A (south end of the table), stool B (north end)
SEAT_Z = 0.47
PEND = (1.12, 1.75, 2.08)
SUN_DIR = np.array([0.10, -0.66, -0.74]) / np.linalg.norm([0.10, -0.66, -0.74])
NSL = 36                                         # blind slats
BL_TOP, BL_BOT = WZ1 - 0.07, WZ0 + 0.05

I4 = np.eye(4)


# ------------------------------------------------------------------------------------------- materials
SPICE = [(196, 70, 48), (232, 170, 40), (110, 140, 70), (150, 92, 56), (244, 242, 238), (204, 52, 44), (222, 160, 64),
         (232, 212, 170), (150, 58, 70), (130, 160, 96), (236, 120, 60), (176, 120, 80)]


def materials():
    mat('subfloor', tex=3, col=srgb(108, 106, 104), p=(0.06,))
    mat('floor', tex=1, col=srgb(226, 206, 176), col2=srgb(208, 186, 152), rough=0.4, f0=0.04, glossy=True, p=(0.19, 1.5))
    mat('wall', tex=3, col=srgb(245, 245, 244), p=(0.012,))
    mat('ceiling', col=srgb(249, 249, 248))
    mat('ground', col=srgb(236, 236, 234), emis=(0.80, 0.80, 0.80))
    mat('white_cab', col=srgb(244, 244, 242), rough=0.40)
    mat('sage_cab', col=srgb(150, 178, 156), rough=0.42)
    mat('white_in', col=srgb(238, 238, 236))
    mat('plinth', col=srgb(214, 214, 212))
    wood_mats('oak', srgb(220, 192, 156), seed=3.0)
    mat('marble', tex=11, col=srgb(242, 242, 240), col2=srgb(190, 194, 200), rough=0.25, f0=0.04, glossy=True, p=(0.45,))
    mat('tile', tex=12, col=srgb(244, 244, 242), col2=srgb(206, 208, 208), rough=0.16, f0=0.04, glossy=True,
        p=(0.075, 0.075, 0.0035, 0, 0.0))
    mat('tile_n', tex=12, col=srgb(244, 244, 242), col2=srgb(206, 208, 208), rough=0.16, f0=0.04, glossy=True,
        p=(0.075, 0.075, 0.0035, 1, 0.0))
    mat('slat', col=srgb(240, 240, 238), rough=0.35, f0=0.04, glossy=True)
    mat('alu', col=srgb(206, 208, 212), rough=0.3, metal=1)
    mat('steel', col=srgb(200, 202, 206), rough=0.28, f0=0.07, glossy=True)
    mat('basin', col=srgb(190, 192, 196), rough=0.28, f0=0.07, glossy=True)
    mat('brass', col=srgb(214, 186, 132), rough=0.3, metal=1)
    mat('hob', col=srgb(58, 60, 64), rough=0.06, f0=0.05, glossy=True)
    mat('hob_ring', col=srgb(120, 122, 126), rough=0.3)
    mat('blackm', col=srgb(60, 60, 64), rough=0.4, f0=0.04, glossy=True)
    mat('bulb', col=(0, 0, 0), emis=(9.0, 8.2, 6.6))
    mat('led', col=(0, 0, 0), emis=(7.0, 6.3, 5.2))
    mat('led_off', col=srgb(236, 236, 234))
    mat('shade', col=srgb(246, 244, 240), rough=0.8)
    mat('ceramic', col=srgb(244, 243, 240), rough=0.22, f0=0.04, glossy=True)
    mat('plate', col=srgb(246, 245, 242), rough=0.2, f0=0.04, glossy=True)
    mat('plate_sage', col=srgb(170, 192, 172), rough=0.2, f0=0.04, glossy=True)
    mat('backdrop', tex=9, emis=(1.75, 1.75, 1.75), p=(0.0, 0.0))
    mat('leaf', col=srgb(70, 118, 64)); mat('leaf2', col=srgb(100, 146, 78))
    mat('peg', col=srgb(222, 196, 160), rough=0.5)
    mat('silicone_a', col=srgb(236, 128, 110), rough=0.5)
    mat('silicone_b', col=srgb(90, 150, 200), rough=0.5)
    mat('silicone_c', col=srgb(70, 160, 160), rough=0.5)
    mat('enamel', col=srgb(240, 238, 234), rough=0.2, f0=0.05, glossy=True)
    mat('enamel_b', col=srgb(110, 150, 200), rough=0.2, f0=0.05, glossy=True)
    mat('enamel_r', col=srgb(214, 92, 80), rough=0.2, f0=0.05, glossy=True)
    mat('copper', col=srgb(214, 150, 110), rough=0.25, metal=1)
    mat('tray', col=srgb(196, 198, 202), rough=0.35, f0=0.06, glossy=True)
    for nm, c in (('c_red', (214, 92, 80)), ('c_blue', (90, 138, 200)), ('c_yel', (240, 196, 80)), ('c_grn', (110, 170, 120)),
                  ('c_pink', (232, 150, 170)), ('c_wht', (246, 244, 240)), ('c_tan', (196, 150, 108)), ('c_navy', (60, 74, 110)),
                  ('c_teal', (70, 160, 160)), ('c_grey', (150, 152, 158)), ('c_lilac', (176, 160, 210)), ('c_coral', (236, 128, 110))):
        mat(nm, col=srgb(*c), rough=0.55)
    for nm, c in (('g_rose', (236, 170, 170)), ('g_gold', (226, 196, 120)), ('g_mint', (170, 214, 196)), ('g_sky', (150, 196, 230)),
                  ('g_clear', (226, 234, 236)), ('g_amber', (230, 160, 90))):
        mat(nm, col=srgb(*c), rough=0.12, f0=0.06, glossy=True)
    for i, c in enumerate(SPICE):
        mat(f'sp{i}', col=srgb(*c), rough=0.8)
    mat('mug_a', col=srgb(236, 128, 110), rough=0.25, f0=0.04, glossy=True)
    mat('mug_b', col=srgb(90, 138, 200), rough=0.25, f0=0.04, glossy=True)
    mat('mug_c', col=srgb(240, 236, 228), rough=0.25, f0=0.04, glossy=True)
    mat('mug_d', col=srgb(170, 192, 172), rough=0.25, f0=0.04, glossy=True)
    mat('toaster', col=srgb(232, 232, 230), rough=0.25, f0=0.05, glossy=True)
    mat('cork', tex=3, col=srgb(214, 186, 150), p=(0.03,))
    mat('towel', tex=7, col=srgb(246, 244, 240), col2=srgb(90, 138, 200), p=(0, 0.05))
    mat('mitt', tex=7, col=srgb(236, 128, 110), col2=srgb(246, 240, 232), p=(1, 0.03))


def kit_looks():
    if ph is None or not KIT:
        return
    ph.texture('floor', 'laminate_floor_02', rot=90, tint=srgb(226, 206, 176), tint_amount=0.75, rough=0.9)
    oak = srgb(220, 192, 156)
    for i, ax in enumerate('xyz'):
        ph.texture(f'oak_{ax}', 'oak_veneer_01', tile=0.45, tint=oak, tint_amount=0.92, grain=i, rough=0.85, normal=0.4)
    ph.texture('wall', 'white_plaster_02', tile=1.6, tint=rk.MATS[rk.MATIDX['wall']][1:4], detail=0.18, normal=0.3)
    ph.texture('marble', 'marble_01', tile=0.8, tint=srgb(242, 242, 240), tint_amount=0.6, rough=0.6, detail=0.6)
    for nm in ('c_red', 'c_blue', 'c_yel', 'c_grn', 'c_pink', 'c_wht', 'c_tan', 'c_navy', 'c_teal', 'c_grey', 'c_lilac', 'c_coral'):
        ph.texture(nm, 'cotton_jersey', tile=0.12, tint=rk.MATS[rk.MATIDX[nm]][1:4], detail=0.5, normal=0.6)
    for m in ('towel', 'mitt'):
        ph.shade(m, sheen=0.3)
    import textures
    peg = os.path.join(HERE, '..', '..', '.render', 'assets', 'gen', 'nk_pegboard.png')
    if not os.path.exists(peg):
        import cv2
        os.makedirs(os.path.dirname(peg), exist_ok=True)
        img = np.full((256, 256, 3), (160, 196, 222), np.uint8)
        for i in range(4):
            for j in range(4):
                cv2.circle(img, (32 + 64 * i, 32 + 64 * j), 7, (92, 110, 128), -1, cv2.LINE_AA)
        cv2.imwrite(peg, img)
    ph.image('peg', peg, tile=(0.10, 0.10), rough=0.5)
    for i in range(len(SPICE)):
        ph.image(f'sp{i}', textures.make_print('melange', i, [SPICE[i], tuple(max(0, int(c * 0.85)) for c in SPICE[i])]), tile=(0.03, 0.03), rough=0.85)


# ------------------------------------------------------------------------------------------- small helpers
def placed(fn, inst, M):
    """Run fn('_tmp') (it builds a prop at the origin into piece '_tmp'), then move those triangles into `inst` by M."""
    fn('_tmp')
    parts = rk.INST.pop('_tmp'); rk.ORDER.remove('_tmp')
    if inst not in rk.INST:
        rk.INST[inst] = []; rk.ORDER.append(inst)
    Rm = M[:3, :3].astype(np.float32); tv = M[:3, 3].astype(np.float32)
    for P, N, mi in parts:
        rk.INST[inst].append(((P @ Rm.T + tv).astype(np.float32), (N @ Rm.T).astype(np.float32), mi))


def disc(inst, c, r, z0, z1, m, n=28):
    add(inst, lathe(rprof(r, z0, z1, min(0.004, (z1 - z0) * 0.45), 3), n, c), m)


def mug(inst, x, y, z, m, r=0.040, h=0.090, ang=0.0):
    prof = [(0, z), (r - 0.006, z), (r, z + 0.006), (r, z + h), (r - 0.005, z + h), (r - 0.005, z + 0.012), (0, z + 0.012)]
    add(inst, lathe(prof, 24, (x, y)), m)
    ca, sa = math.cos(ang), math.sin(ang)
    arc = [(x + ca * (r - 0.002 + 0.026 * math.sin(a)), y + sa * (r - 0.002 + 0.026 * math.sin(a)), z + h / 2 + 0.026 * math.cos(a))
           for a in np.linspace(0.2, math.pi - 0.2, 9)]
    add(inst, tube(arc, 0.0055, 8), m)


def bowl(inst, x, y, z, r, h, m):
    prof = [(0, z), (r * 0.55, z), (r * 0.88, z + h * 0.35), (r, z + h), (r - 0.006, z + h), (r * 0.84, z + h * 0.38),
            (r * 0.5, z + 0.008), (0, z + 0.008)]
    add(inst, lathe(prof, 28, (x, y)), m)


def plates(inst, x, y, z, r, n, m='plate'):
    for k in range(n):
        zz = z + k * 0.014
        add(inst, lathe([(0, zz), (r * 0.6, zz), (r, zz + 0.012), (r - 0.004, zz + 0.014), (r * 0.6, zz + 0.004), (0, zz + 0.004)], 32, (x, y)), m)


def pot(inst, x, y, z, r, h, m, lid=True):
    add(inst, lathe([(0, z), (r - 0.01, z), (r, z + 0.012), (r, z + h), (r + 0.006, z + h + 0.004), (r - 0.004, z + h + 0.004),
                     (r - 0.006, z + 0.01), (0, z + 0.01)], 28, (x, y)), m)
    if lid:
        add(inst, lathe([(0, z + h + 0.004), (r + 0.004, z + h + 0.004), (r * 0.5, z + h + 0.03), (0.012, z + h + 0.034),
                         (0.012, z + h + 0.05), (0, z + h + 0.05)], 28, (x, y)), m)
    for sg in (-1, 1):
        add(inst, rbox((x + sg * (r + 0.02), y, z + h * 0.8), (0.04, 0.03, 0.015), 0.006, 3), m)


def glass(inst, x, y, z, r, h, m):
    add(inst, lathe([(0, z), (r * 0.9, z), (r, z + h), (r - 0.004, z + h), (r * 0.86, z + 0.012), (0, z + 0.012)], 20, (x, y)), m)


def bottle(inst, x, y, z, r, h, m, cap='cork'):
    add(inst, lathe([(0, z), (r, z), (r, z + h * 0.7), (r * 0.4, z + h * 0.84), (r * 0.36, z + h * 0.95), (0, z + h * 0.95)], 18, (x, y)), m)
    add(inst, lathe([(0, z + h * 0.93), (r * 0.38, z + h * 0.93), (r * 0.38, z + h), (0, z + h)], 10, (x, y)), cap)


def spice_jar(inst, x, y, z, k, r=0.022, h=0.075):
    add(inst, lathe([(0, z), (r, z), (r, z + h * 0.82), (0, z + h * 0.82)], 16, (x, y)), f'sp{k % len(SPICE)}')
    add(inst, lathe(rprof(r * 1.02, z + h * 0.82, z + h, 0.004, 2), 16, (x, y)), 'oak_z' if k % 3 else 'white_cab')


def plant(inst, cx, cy, z0, r, h, rng, n=9, pot_m='ceramic'):
    add(inst, lathe([(0, z0), (r * 0.8, z0), (r, z0 + h), (r * 1.06, z0 + h + 0.006), (0, z0 + h + 0.006)], 20, (cx, cy)), pot_m)
    for k in range(n):
        a = 2 * math.pi * k / n + rng.uniform(-0.25, 0.25)
        lean = rng.uniform(0.3, 0.8)
        L = rng.uniform(0.07, 0.13) * (r / 0.05)
        c = np.array([cx + math.cos(a) * L * 0.4 * lean, cy + math.sin(a) * L * 0.4 * lean, z0 + h + L * 0.55])
        add(inst, xform(ellipsoid(c, (0.016, 0.016, L * 0.55), 7), about(c, R('z', a) @ R('x', lean * 0.6))), 'leaf' if k % 2 else 'leaf2')


def carcass_x(inst, x0, x1, y0, y1, z0, z1, front='+x', t=0.018, m='white_in'):
    """An open-front box: front on the +x or -x face (a left or right run cabinet)."""
    e = 0.0005
    add(inst, box(x0, y0, z0, x1, y0 + t, z1), m); add(inst, box(x0, y1 - t, z0, x1, y1, z1), m)
    if front == '+x':
        add(inst, box(x0, y0 + t + e, z0 + t + e, x0 + t, y1 - t - e, z1 - t - e), m)
        add(inst, box(x0 + t + e, y0 + t + e, z0, x1, y1 - t - e, z0 + t), m)
        add(inst, box(x0 + t + e, y0 + t + e, z1 - t, x1, y1 - t - e, z1), m)
    else:
        add(inst, box(x1 - t, y0 + t + e, z0 + t + e, x1, y1 - t - e, z1 - t - e), m)
        add(inst, box(x0, y0 + t + e, z0, x1 - t - e, y1 - t - e, z0 + t), m)
        add(inst, box(x0, y0 + t + e, z1 - t, x1 - t - e, y1 - t - e, z1), m)


def front_x(inst, x, y0, y1, z0, z1, sign=1, m='white_cab', groove=True):
    """A slab door/drawer front on a left (+x facing, sign 1) or right (-x facing, sign -1) run, 3 mm reveals."""
    xa, xb = (x, x + 0.02) if sign > 0 else (x - 0.02, x)
    add(inst, box(xa, y0 + 0.0015, z0 + 0.0015, xb, y1 - 0.0015, z1 - 0.0015), m)
    if groove:                                    # a slim recessed pull along the top edge (handleless)
        xg = xb if sign > 0 else xa
        add(inst, box(xg - 0.002 if sign > 0 else xg - 0.0005, y0 + 0.02, z1 - 0.026, xg + 0.0005 if sign > 0 else xg + 0.002,
                      y1 - 0.02, z1 - 0.012), 'alu')


def front_y(inst, y, x0, x1, z0, z1, m='white_cab', groove=True):
    """A slab front on the north run (facing -y)."""
    add(inst, box(x0 + 0.0015, y - 0.02, z0 + 0.0015, x1 - 0.0015, y, z1 - 0.0015), m)
    if groove:
        add(inst, box(x0 + 0.02, y - 0.022, z1 - 0.026, x1 - 0.02, y - 0.0195, z1 - 0.012), 'alu')


# ------------------------------------------------------------------------------------------- shell
def build_shell():
    r = 'room'
    add(r, box(-0.3, -0.3, -0.25, W + 0.3, D + 0.3, -0.012), 'subfloor')
    add('floor', box(0, 0, -0.012, W, D, 0.0), 'floor')
    add('ceil', box(-0.3, -0.3, H, W + 0.3, D + 0.3, H + 0.12), 'ceiling')
    for x in (0.45, 0.93):
        for y in (0.9, 2.0, 3.1):
            if x < 0.5 and 0.9 < y:
                continue
            add('ceil', lathe(rprof(0.045, H - 0.004, H, 0.002, 2), 20, (x, y)), 'shade')
    add('ground', box(-25, -25, -0.32, 25, 25, -0.27), 'ground')
    add(r, box(-0.3, -0.3, -0.25, 0, D + 0.3, H + 0.12), 'wall')                                    # west
    add(r, box(W, -0.3, -0.25, W + 0.3, D + 0.3, H + 0.12), 'wall')                                 # east
    add(r, box(0, -0.3, -0.25, DX0, 0, H + 0.12), 'wall')                                           # south, doorway
    add(r, box(DX1, -0.3, -0.25, W, 0, H + 0.12), 'wall')
    add(r, box(DX0, -0.3, 2.10, DX1, 0, H + 0.12), 'wall')
    for b in (box(DX0 - 0.02, -0.04, 0.0, DX0, 0.012, 2.12), box(DX1, -0.04, 0.0, DX1 + 0.02, 0.012, 2.12),
              box(DX0, -0.04, 2.10, DX1, 0.012, 2.12)):
        add(r, b, 'white_in')
    add(r, box(-1.5, -3.0, -0.25, 3.0, -2.95, 3.0), 'wall')                                         # hall behind the camera
    add(r, box(-1.5, -3.0, -0.25, -1.45, 0.0, 3.0), 'wall'); add(r, box(3.0, -3.0, -0.25, 3.05, 0.0, 3.0), 'wall')
    add(r, box(-1.5, -3.0, -0.012, 3.0, 0.0, 0.0), 'floor')
    # north wall with the window
    add(r, box(0, D, -0.25, WX0, D + 0.25, H + 0.12), 'wall')
    add(r, box(WX1, D, -0.25, W, D + 0.25, H + 0.12), 'wall')
    add(r, box(WX0, D, -0.25, WX1, D + 0.25, WZ0 - 0.03), 'wall')
    add(r, box(WX0, D, WZ1, WX1, D + 0.25, H + 0.12), 'wall')
    add(r, box(WX0 - 0.03, D - 0.004, WZ0 - 0.03, WX1 + 0.03, D + 0.25, WZ0), 'marble')             # stone sill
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


def build_blinds():
    xa, xb = WX0 + 0.012, WX1 - 0.012
    yb = D + 0.06
    add('bl_head', rbox(((xa + xb) / 2, yb, WZ1 - 0.03), (xb - xa, 0.05, 0.045), 0.006, 3), 'slat')
    for i in range(NSL):
        z = BL_TOP - i * (BL_TOP - BL_BOT) / (NSL - 1)
        add(f'bl_s{i}', xform(box(xa + 0.004, -0.016, -0.0015, xb - 0.004, 0.016, 0.0015), T(0, yb, z) @ R('x', math.radians(18))), 'slat')
    add('bl_bot', rbox(((xa + xb) / 2, yb, BL_BOT - 0.025), (xb - xa - 0.006, 0.038, 0.014), 0.005, 3), 'slat')


# ------------------------------------------------------------------------------------------- left run
def base_box(inst, y0, y1, fronts, x0=0.0):
    """A left-run base cabinet y0..y1: carcass, plinth, and fronts [(z0, z1), ...] (drawers or doors)."""
    carcass_x(inst, x0, LF, y0, y1, PLZ, CT - 0.04)
    add(inst, box(0.06, y0 + 0.01, 0.0, TKX - 0.02, y1 - 0.01, PLZ - 0.001), 'plinth')
    for z0, z1 in fronts:
        front_x(inst, LF, y0, y1, z0, z1, m='sage_cab')


def build_left(rng):
    # sink base (false front + deep drawer), drawer base (3), hob base (2 deep pan drawers), filler base
    base_box('b_sink', SB[0], SB[1], [(0.70, CT - 0.042), (PLZ + 0.003, 0.695)])
    base_box('b_draw', DB[0], DB[1], [(0.70, CT - 0.042), (0.44, 0.695), (PLZ + 0.003, 0.435)])
    base_box('b_hob', HBY[0], HBY[1], [(0.62, CT - 0.042), (PLZ + 0.003, 0.615)])
    base_box('b_fill', FB[0], FB[1], [(PLZ + 0.003, CT - 0.042)])
    # plinth faces between the toe-kick drawers
    for y0, y1 in ((SB[0], TK[0][0] - 0.003), (TK[0][1] + 0.003, TK[1][0] - 0.003), (TK[1][1] + 0.003, DB[1])):
        add('b_sink' if y1 < 1.80 else 'b_draw', box(TKX - 0.02, y0, 0.0, TKX, y1, PLZ - 0.002), 'plinth')
    add('b_hob', box(TKX - 0.02, HBY[0], 0.0, TKX, HBY[1], PLZ - 0.002), 'plinth')
    add('b_fill', box(TKX - 0.02, FB[0], 0.0, TKX, FB[1], PLZ - 0.002), 'plinth')
    # the spice pull-out housing (fixed): sides only
    add('b_fill', box(0.0, SP[0] - 0.01, 0.0, LF, SP[0], CT - 0.04), 'white_in')
    add('b_fill', box(0.0, SP[1], 0.0, LF, SP[1] + 0.01, CT - 0.04), 'white_in')
    # worktop (oak), with the sink cut-out (four pieces round the basin) and the north-run return
    sx0, sx1, sy0, sy1 = 0.10, 0.50, 1.10, 1.62
    for b in ((0.0, SB[0] - 0.02, LF + 0.02, sy0), (0.0, sy1, LF + 0.02, NF - 0.02), (0.0, sy0, sx0, sy1), (sx1, sy0, LF + 0.02, sy1)):
        wood('wtop', b[0], b[1], CT - 0.04, b[2], b[3], CT, 'oak')
    wood('wtop_n', 0.0, NF - 0.02, CT - 0.04, W, D, CT, 'oak')
    # sink basin (undermount), tap
    zb = CT - 0.20
    for b in (box(sx0, sy0, zb, sx1, sy0 + 0.012, CT - 0.04), box(sx0, sy1 - 0.012, zb, sx1, sy1, CT - 0.04),
              box(sx0, sy0 + 0.012, zb, sx0 + 0.012, sy1 - 0.012, CT - 0.04), box(sx1 - 0.012, sy0 + 0.012, zb, sx1, sy1 - 0.012, CT - 0.04),
              box(sx0, sy0, zb - 0.012, sx1, sy1, zb)):
        add('sink', b, 'basin')
    add('sink', lathe(rprof(0.034, zb, zb + 0.003, 0.002, 2), 24, ((sx0 + sx1) / 2, (sy0 + sy1) / 2)), 'blackm')
    fx, fy = 0.06, (sy0 + sy1) / 2
    add('tap', lathe(rprof(0.024, CT, CT + 0.035, 0.006, 3), 24, (fx, fy)), 'steel')
    neck = [(fx, fy, CT + 0.03), (fx, fy, CT + 0.28)] + [(fx + 0.11 * (1 - math.cos(a)), fy, CT + 0.28 + 0.11 * math.sin(a)) for a in np.linspace(0.3, math.pi, 8)]
    add('tap', tube(neck, 0.011, 12), 'steel')
    add('tap', tube([(fx + 0.02, fy, CT + 0.14), (fx + 0.06, fy, CT + 0.16)], 0.006, 8), 'steel')
    # hob (white glass induction) with rings
    hx0, hx1, hy0, hy1 = 0.06, 0.56, HBY[0] + 0.03, HBY[1] - 0.03
    add('hob', box(hx0, hy0, CT, hx1, hy1, CT + 0.006), 'hob')
    for cx, cy, rr in ((0.20, hy0 + 0.15, 0.09), (0.20, hy1 - 0.15, 0.08), (0.42, (hy0 + hy1) / 2, 0.11)):
        add('hob', lathe([(rr - 0.004, CT + 0.0062), (rr, CT + 0.0062), (rr, CT + 0.0068), (rr - 0.004, CT + 0.0068)], 40, (cx, cy)), 'hob_ring')
    # sage tile splashback: four bands that ripple in (west wall), plus the north wall beside the window
    zt = np.linspace(CT, WCZ[0], 5)
    for i in range(4):
        add(f'tile{i}', box(0.0, SB[0] - 0.02, zt[i] + 0.0005, 0.008, NF - 0.02, zt[i + 1] - 0.0005), 'tile')
        add(f'tile{i}', box(0.008, NF - 0.02, zt[i] + 0.0005, WX0 - 0.03, D - 0.004, zt[i + 1] - 0.0005), 'tile_n')
    add('tile3', box(WX0 - 0.03, D - 0.008, CT + 0.0005, WX1 + 0.03, D - 0.004, WZ0 - 0.0305), 'tile_n')
    # a marble ledge behind the hob (the stone surface), with oil and salt
    add('ledge', box(0.008, HBY[0] - 0.10, CT + 0.25, 0.11, HBY[1] + 0.10, CT + 0.27), 'marble')
    bottle('ledge', 0.05, HBY[0] - 0.02, CT + 0.27, 0.025, 0.20, 'g_gold')
    bottle('ledge', 0.05, HBY[0] + 0.05, CT + 0.27, 0.022, 0.17, 'g_mint')
    add('ledge', lathe(rprof(0.035, CT + 0.27, CT + 0.33, 0.01, 3), 20, (0.055, HBY[1] + 0.03)), 'oak_z')


def build_spice():
    """Spice pull-out: a slim front with three tiers of spice jars, slides +x by SP_OUT."""
    s = 'spice'
    y0, y1 = SP
    front_x(s, LF, y0 + 0.002, y1 - 0.002, PLZ + 0.003, CT - 0.042, m='sage_cab')
    add(s, box(0.06, y0 + 0.012, PLZ + 0.02, LF, y0 + 0.02, CT - 0.06), 'white_in')               # back plate (south)
    k = 0
    for j, z in enumerate((PLZ + 0.04, 0.42, 0.64)):
        add(s, box(0.06, y0 + 0.02, z - 0.012, LF - 0.005, y1 - 0.012, z), 'white_in')
        add(s, tube([(0.07, y1 - 0.016, z + 0.05), (LF - 0.01, y1 - 0.016, z + 0.05)], 0.004, 6), 'alu')
        for i in range(10):
            x = 0.09 + i * 0.05
            spice_jar(s, x, (y0 + y1) / 2 + 0.002, z, k + j * 3, h=0.085 if j < 2 else 0.075)
            k += 1


def build_toekicks():
    for n, (y0, y1) in enumerate(TK):
        nm = f'tk{n}'
        add(nm, box(TKX - 0.02, y0, 0.006, TKX, y1, PLZ - 0.006), 'plinth')
        add(nm, box(0.10, y0 + 0.01, 0.006, TKX - 0.02, y1 - 0.01, 0.014), 'white_in')
        add(nm, box(0.10, y0 + 0.01, 0.014, 0.112, y1 - 0.01, 0.09), 'white_in')
        add(nm, box(0.112, y0 + 0.01, 0.014, TKX - 0.02, y0 + 0.022, 0.09), 'white_in')
        add(nm, box(0.112, y1 - 0.022, 0.014, TKX - 0.02, y1 - 0.01, 0.09), 'white_in')
        c = f'tkc{n}'
        if n == 0:                                   # baking sheets, a muffin tin, a round pizza tray standing
            for k in range(4):
                add(c, box(0.13, y0 + 0.04, 0.016 + 0.012 * k, 0.50, y0 + 0.40, 0.022 + 0.012 * k), ('copper', 'mug_b', 'tray', 'silicone_a')[k])
            add(c, box(0.13, y0 + 0.44, 0.016, 0.50, y1 - 0.03, 0.05), 'tray')
            for i in range(3):
                add(c, lathe([(0, 0.032), (0.03, 0.032), (0.032, 0.05), (0, 0.05)], 16, (0.20 + i * 0.10, y0 + 0.52)), 'silicone_a')
            for k, (m, r) in enumerate((('enamel_r', 0.12), ('blackm', 0.105))):
                disc(c, (0.30, y0 + 0.62), r, 0.05 + 0.025 * k, 0.07 + 0.025 * k, m)
                add(c, tube([(0.30 - r, y0 + 0.62, 0.06 + 0.025 * k), (0.13, y0 + 0.62, 0.065 + 0.025 * k)], 0.011, 8), 'oak_x')
        else:                                        # cutting boards and a cooling rack, a rolling pin
            for k in range(3):
                wood(c, 0.14, y0 + 0.03 + k * 0.13, 0.016, 0.50, y0 + 0.14 + k * 0.13, 0.040, 'oak')
            for i in range(9):
                add(c, tube([(0.16, y0 + 0.03 + i * 0.045, 0.06), (0.48, y0 + 0.03 + i * 0.045, 0.06)], 0.003, 5), 'alu')
            add(c, tube([(0.18, y1 - 0.06, 0.07), (0.46, y1 - 0.06, 0.07)], 0.025, 12), 'oak_x')
            for i, m in enumerate(('mug_a', 'c_yel', 'silicone_c')):
                add(c, tube([(0.16, y0 + 0.08 + i * 0.13, 0.062), (0.48, y0 + 0.08 + i * 0.13, 0.062)], 0.022, 12), m)


def build_tall_left(rng):
    # fridge column (integrated, two doors), top cupboard
    f = 'fridge'
    carcass_x(f, 0.0, LF, FR[0], FR[1], 0.0, TOPZ[1])
    front_x(f, LF, FR[0], FR[1], 1.22, TOPZ[0] - 0.003, groove=False)
    front_x(f, LF, FR[0], FR[1], PLZ + 0.003, 1.215, groove=False)
    front_x(f, LF, FR[0], FR[1], TOPZ[0], TOPZ[1])
    add(f, box(LF + 0.02, FR[1] - 0.05, 0.95, LF + 0.035, FR[1] - 0.03, 1.55), 'alu')                 # a slim bar pull
    add(f, box(0.0, FR[0], 0.0, LF - 0.02, FR[1], PLZ - 0.002), 'plinth')
    # pantry housing (fixed): top cupboard + side panel faces, the gap below
    h = 'pt_house'
    add(h, box(0.0, PT[0] - 0.02, TOPZ[0] - 0.01, LF, PT[1] + 0.02, TOPZ[0]), 'white_in')
    front_x(h, LF, PT[0] - 0.02, PT[1] + 0.02, TOPZ[0], TOPZ[1])
    add(h, box(0.0, PT[0] - 0.02, TOPZ[0], 0.02, PT[1] + 0.02, TOPZ[1]), 'white_in')
    add(h, box(0.0, PT[0] - 0.02, 0.0, LF, PT[0] - 0.012, TOPZ[0] - 0.01), 'white_in')
    add(h, box(0.0, PT[1] + 0.012, 0.0, LF, PT[1] + 0.02, TOPZ[0] - 0.01), 'white_in')
    add(h, box(0.0, PT[0] - 0.012, 0.0, 0.02, PT[1] + 0.012, TOPZ[0] - 0.01), 'white_in')
    # the tower (moves): front, back post, six shelves with rails, packed
    p = 'ptower'
    y0, y1 = PT
    front_x(p, LF, y0, y1, PLZ + 0.003, TOPZ[0] - 0.015)
    add(p, box(0.04, y0 + 0.01, 0.02, 0.06, y1 - 0.01, TOPZ[0] - 0.03), 'white_in')
    add(p, box(0.06, y0 + 0.01, 0.02, LF, y1 - 0.01, 0.05), 'white_in')
    zs = [0.17, 0.52, 0.86, 1.20, 1.54, 1.88]
    for z in zs:
        add(p, box(0.06, y0 + 0.01, z - 0.015, LF - 0.002, y1 - 0.01, z), 'white_in')
        for yy in (y0 + 0.012, y1 - 0.012):
            add(p, tube([(0.07, yy, z + 0.07), (LF - 0.01, yy, z + 0.07)], 0.004, 6), 'alu')
    c = 'pt_c'
    fills = ['pasta', 'rice', 'lentils', 'beans', 'coffee', 'candy']
    yc = (y0 + y1) / 2
    for j, z in enumerate(zs):
        kind = j % 3
        if kind == 0:                                # glass jars, two rows
            for i in range(4):
                for yy in (yc - 0.065, yc + 0.065):
                    kp.jar(c, (0.12 + i * 0.13, yy, z), 0.050, 0.20 if j < 4 else 0.16, fills[(i + j + (yy > yc)) % 6])
        elif kind == 1:                              # packets and boxes facing out both ways
            for i in range(4):
                for sg in (-1, 1):
                    if (i + j) % 2:
                        kp.packet(c, (0.12 + i * 0.13, yc + sg * 0.065, z), (0.12, 0.05, 0.24), print_=('confetti', 'waves', 'geo')[i % 3],
                                  palette=('snack', 'fresh', 'berry')[(i + j) % 3], seed=10 * j + i + (sg > 0))
                    else:
                        kp.boxed(c, (0.12 + i * 0.13, yc + sg * 0.065, z), (0.11, 0.06, 0.25), print_=('stripes', 'dots', 'check')[i % 3],
                                 palette=('fresh', 'pastel', 'earth')[(i + j) % 3], seed=20 * j + i + (sg > 0))
        else:                                        # tins and bottles
            for i in range(6):
                for yy in (yc - 0.07, yc + 0.07):
                    if i % 3 == 2:
                        bottle(c, 0.10 + i * 0.085, yy, z, 0.03, 0.26, ('g_gold', 'g_amber', 'g_mint')[(i + j) % 3])
                    else:
                        kp.can(c, (0.10 + i * 0.085, yy, z), 0.036, 0.13, print_=('waves', 'stripes', 'dots')[i % 3],
                               palette=('berry', 'fresh', 'snack')[(i + j) % 3], seed=30 * j + i + (yy > yc))


def build_wall_left(rng):
    # wall cabinet run x 0..WCX: carcass, fronts; the two modules over the sink are lift-up flaps (moving pieces)
    for k, (y0, y1) in enumerate(((SB[0], SB[1]), (DB[0], DB[1]), (HBY[0], HBY[1]), (SP[0], NF))):
        nm = f'wc{k}'
        carcass_x(nm, 0.0, WCX, y0, y1, WCZ[0], WCZ[1], m='white_in')
        if k >= 2:
            front_x(nm, WCX, y0, y1, WCZ[0], WCZ[1], groove=False)
        add(nm, box(0.02, y0 + 0.02, (WCZ[0] + WCZ[1]) / 2 - 0.008, WCX - 0.01, y1 - 0.02, (WCZ[0] + WCZ[1]) / 2 + 0.004), 'white_in')
        add(nm, box(0.0, y0 + 0.001, TOPZ[0], WCX - 0.001, y1 - 0.001, TOPZ[1]), 'white_in')
        front_x(nm, WCX, y0, y1, TOPZ[0] + 0.003, TOPZ[1], groove=False)
    add('wc2', box(0.02, HBY[0] + 0.03, WCZ[0] - 0.03, WCX + 0.03, HBY[1] - 0.03, WCZ[0]), 'steel')    # slim hood visor
    add('uled', box(WCX - 0.05, SB[0] + 0.02, WCZ[0] - 0.006, WCX - 0.03, NF - 0.02, WCZ[0] - 0.001), 'led_off')
    add('uled_on', box(WCX - 0.05, SB[0] + 0.02, WCZ[0] - 0.0065, WCX - 0.03, NF - 0.02, WCZ[0] - 0.0055), 'led')
    # contents of the two flap modules
    zm = (WCZ[0] + WCZ[1]) / 2 + 0.004
    c = 'wc_c'
    for i in range(3):
        plates(c, 0.17, SB[0] + 0.14 + i * 0.25, WCZ[0] + 0.018, 0.11, 7, ('plate', 'plate_sage', 'plate')[i])
    for i in range(5):
        for j in range(2):
            glass(c, 0.10 + j * 0.13, SB[0] + 0.08 + i * 0.15, zm, 0.036, 0.13, ('g_clear', 'g_sky', 'g_clear', 'g_rose', 'g_clear')[i])
    c = 'wc_c1'
    for i in range(3):
        bowl(c, 0.17, DB[0] + 0.12 + i * 0.13, WCZ[0] + 0.018, 0.07, 0.07, ('ceramic', 'plate_sage', 'ceramic')[i])
    for i in range(3):
        for j in range(2):
            mug(c, 0.10 + j * 0.13, DB[0] + 0.10 + i * 0.15, zm, ('mug_a', 'mug_b', 'mug_c', 'mug_d', 'mug_a', 'mug_c')[i * 2 + j], ang=math.pi)
    for k, (y0, y1) in enumerate(((SB[0], SB[1]), (DB[0], DB[1]))):
        add(f'flap{k}', box(WCX, y0 + 0.0015, WCZ[0] + 0.0015, WCX + 0.02, y1 - 0.0015, WCZ[1] - 0.0015), 'white_cab')


# ------------------------------------------------------------------------------------------- north run
def build_north(rng):
    n = 'n_run'
    # carcass along the north wall, x 0.0..W, y NF..D (one long box), plinth, fronts: carousel door, two drawers
    add(n, box(0.0, D - 0.018, PLZ, W, D, CT - 0.04), 'white_in')
    add(n, box(0.02, NF, PLZ, W, D - 0.018, PLZ + 0.018), 'white_in')
    add(n, box(0.02, NF, CT - 0.058, W, D - 0.018, CT - 0.04), 'white_in')
    add(n, box(W - 0.018, NF, PLZ + 0.018, W, D - 0.018, CT - 0.058), 'white_in')
    add(n, box(CC[1] + 0.01, NF, PLZ + 0.018, CC[1] + 0.028, D - 0.018, CT - 0.058), 'white_in')
    add(n, box(LF, NF + 0.05, 0.0, W, NF + 0.07, PLZ - 0.002), 'plinth')
    front_y(n, NF, CC[1] + 0.01, W - 0.012, 0.54, CT - 0.042, m='sage_cab')
    front_y(n, NF, CC[1] + 0.01, W - 0.012, PLZ + 0.003, 0.535, m='sage_cab')
    add('cc_door', box(CC[0] + 0.006, NF - 0.02, PLZ + 0.0045, CC[1] + 0.006, NF, CT - 0.0435), 'sage_cab')
    add('cc_door', box(CC[0] + 0.03, NF - 0.022, CT - 0.068, CC[1] - 0.02, NF - 0.0195, CT - 0.054), 'alu')
    # carousel trays (two), each with a rim, packed: pots, colander, jars, bottles
    for k, z in enumerate(TRAY_Z):
        nm = f'tray{k}'
        cx, cy = TRAY_HOME
        add(nm, lathe(rprof(0.20, z, z + 0.012, 0.004, 2), 36, (cx, cy)), 'white_in')
        add(nm, lathe([(0.19, z + 0.012), (0.20, z + 0.012), (0.20, z + 0.05), (0.19, z + 0.05)], 36, (cx, cy)), 'alu')
        add(nm, tube([(cx, cy, z - 0.02), (cx, cy, z)], 0.012, 8), 'alu')
        c = f'tray{k}_c'
        if k == 0:
            pot(c, cx - 0.08, cy - 0.06, z + 0.012, 0.085, 0.12, 'enamel_b')
            pot(c, cx + 0.09, cy - 0.04, z + 0.012, 0.065, 0.10, 'enamel_r')
            bowl(c, cx, cy + 0.10, z + 0.012, 0.10, 0.08, 'mug_a')
            bowl(c, cx, cy + 0.10, z + 0.022, 0.085, 0.07, 'mug_b')
            bowl(c, cx, cy + 0.10, z + 0.032, 0.07, 0.06, 'c_yel')
            for i, m in enumerate(('mug_c', 'mug_d', 'mug_a')):
                mug(c, cx + 0.13 - i * 0.03, cy + 0.11 - i * 0.07, z + 0.012, m, r=0.032, h=0.07)
        else:
            for i, (dx, dy) in enumerate(((-0.10, -0.08), (-0.02, -0.12), (0.07, -0.10), (0.12, -0.02), (0.10, 0.08), (-0.12, 0.04))):
                if i % 2:
                    kp.packet(c, (cx + dx, cy + dy, z + 0.012), (0.10, 0.045, 0.20), print_='confetti', palette=('snack', 'berry', 'fresh')[i // 2], seed=60 + i)
                else:
                    kp.jar(c, (cx + dx, cy + dy, z + 0.012), 0.040, 0.17, ('lentils', 'beans', 'candy')[i // 2])
            bottle(c, cx - 0.02, cy + 0.10, z + 0.012, 0.03, 0.22, 'g_gold')
            bottle(c, cx + 0.02, cy + 0.01, z + 0.012, 0.026, 0.20, 'g_mint')
            for i, (dx, dy) in enumerate(((-0.05, -0.02), (0.05, 0.05), (-0.06, 0.11), (0.03, -0.05))):
                kp.can(c, (cx + dx, cy + dy, z + 0.012), 0.028, 0.09, print_='stripes', palette=('berry', 'fresh', 'snack', 'pastel')[i], seed=70 + i)
    # appliance garage on the worktop: housing (fixed), lift-up door, kettle and toaster inside
    x0, x1, y0, y1, z0, z1 = GAR
    g = 'garage'
    add(g, box(x0, y0, z0, x0 + 0.018, y1, z1), 'white_in')
    add(g, box(x1 - 0.018, y0, z0, x1, y1, z1), 'white_in')
    add(g, box(x0, y0, z1 - 0.018, x1, y1, z1), 'white_in')
    add(g, box(x0 + 0.018, y1 - 0.012, z0, x1 - 0.018, y1, z1 - 0.018), 'white_in')
    wood(g, x0 - 0.01, y0 - 0.005, z1, x1 + 0.01, D, z1 + 0.03, 'oak')                                  # oak top shelf
    add('gar_door', box(x0 + 0.002, y0 - 0.02, z0 + 0.004, x1 - 0.002, y0, z1 - 0.002), 'white_cab')
    add('gar_door', box(x0 + 0.03, y0 - 0.022, z0 + 0.012, x1 - 0.03, y0 - 0.0195, z0 + 0.026), 'alu')
    t = 'gar_c'
    add(t, rbox((x0 + 0.29, y0 + 0.19, z0 + 0.09), (0.11, 0.26, 0.18), 0.03, 4), 'toaster')
    for dx in (-0.025, 0.025):
        add(t, box(x0 + 0.29 + dx - 0.008, y0 + 0.09, z0 + 0.179, x0 + 0.29 + dx + 0.008, y0 + 0.29, z0 + 0.1815), 'blackm')
    add(t, box(x0 + 0.29 - 0.004, y0 + 0.055, z0 + 0.12, x0 + 0.29 + 0.004, y0 + 0.062, z0 + 0.14), 'blackm')
    mug(t, x0 + 0.36, y0 + 0.30, z0, 'mug_d')
    mug(t, x0 + 0.035, y0 + 0.06, z0, 'mug_a', r=0.03, h=0.08)
    kp.jar(t, (x1 - 0.045, y0 + 0.10, z0), 0.03, 0.15, 'coffee')
    kp.jar(t, (x0 + 0.20, y1 - 0.05, z0), 0.03, 0.12, 'candy')
    for dx in (-0.025, 0.025):
        add('toast', rbox((x0 + 0.29 + dx, y0 + 0.19, z0 + 0.15), (0.012, 0.09, 0.085), 0.012, 3), 'c_tan')
    # north worktop: fruit bowl, a utensil crock, a herb plant on the sill
    add('crock', lathe([(0, CT), (0.055, CT), (0.06, CT + 0.15), (0, CT + 0.15)], 22, (1.00, 3.78)), 'ceramic')
    for i, (dx, dy, m) in enumerate(((-0.02, 0.0, 'oak_z'), (0.02, 0.01, 'silicone_c'), (0.0, -0.02, 'oak_z'), (0.015, 0.02, 'steel'))):
        add('crock', tube([(1.00 + dx, 3.78 + dy, CT + 0.05), (1.00 + dx * 2.5, 3.78 + dy * 2.5, CT + 0.34)], 0.007, 6), m)
    plant('herb', 0.52, D + 0.06, WZ0, 0.055, 0.09, rng, n=11)
    plant('herb', 0.86, D + 0.06, WZ0, 0.045, 0.08, rng, n=9, pot_m='oak_z')


# ------------------------------------------------------------------------------------------- right run
def utensil(inst, M, kind, m):
    """A hanging utensil at the hook point (origin), hanging down -z, flat in the x-z plane, placed by M."""
    def build(nm):
        add(nm, tube([(0, 0, 0.0), (0, 0, -0.03)], 0.005, 6), 'alu')                         # the hook loop
        if kind == 'spatula':
            add(nm, tube([(0, 0, -0.02), (0, 0, -0.20)], 0.008, 8), m)
            add(nm, rbox((0, 0, -0.25), (0.075, 0.006, 0.09), 0.01, 3), m)
        elif kind == 'ladle':
            add(nm, tube([(0, 0, -0.02), (0, 0, -0.24)], 0.006, 8), 'steel')
            add(nm, ellipsoid((0, 0.0, -0.27), (0.045, 0.045, 0.035), 12), m)
        elif kind == 'whisk':
            add(nm, tube([(0, 0, -0.02), (0, 0, -0.11)], 0.010, 8), m)
            for a in (0.0, 0.8, 1.6, 2.4):
                pts = [(0.035 * math.sin(u) * math.cos(a), 0.035 * math.sin(u) * math.sin(a), -0.11 - 0.17 * (1 - math.cos(u)) / 2) for u in np.linspace(0, math.pi, 9)]
                add(nm, tube(pts, 0.0018, 4, caps=False), 'steel')
        elif kind == 'spoon':
            add(nm, tube([(0, 0, -0.02), (0, 0, -0.24)], 0.008, 8), 'oak_z')
            add(nm, ellipsoid((0, 0.0, -0.28), (0.032, 0.012, 0.045), 10), 'oak_z')
        elif kind == 'pan':
            add(nm, tube([(0, 0, -0.02), (0, 0, -0.17)], 0.010, 8), 'blackm' if m != 'copper' else 'brass')
            add(nm, xform(lathe(rprof(0.11, -0.02, 0.02, 0.008, 3), 30), T(0, 0.0, -0.28) @ R('x', math.pi / 2)), m)
        elif kind == 'mitt':
            add(nm, rbox((0, 0, -0.15), (0.13, 0.03, 0.24), 0.04, 4), m)
            add(nm, rbox((0.075, 0, -0.12), (0.04, 0.025, 0.09), 0.015, 3), m)
        elif kind == 'board':
            add(nm, rbox((0, 0, -0.17), (0.20, 0.016, 0.30), 0.03, 3), 'oak_x')
        elif kind == 'towel':
            add(nm, box(-0.09, -0.006, -0.36, 0.09, 0.006, -0.03), m)
    placed(build, inst, M)


def build_right(rng):
    # slim tall unit (two doors), pegboard housing
    u = 'tall_r'
    carcass_x(u, RF, W, TU[0], TU[1], 0.0, TOPZ[1], front='-x')
    front_x(u, RF, TU[0], TU[1], 1.22, TOPZ[1], sign=-1, groove=False)
    front_x(u, RF, TU[0], TU[1], PLZ + 0.003, 1.215, sign=-1)
    add(u, box(RF + 0.02, TU[0], 0.0, W, TU[1], PLZ - 0.002), 'plinth')
    h = 'pb_house'
    add(h, box(RF, PB[0], 0.0, W, PB[0] + 0.012, TOPZ[1]), 'white_in')
    add(h, box(RF, PB[1] - 0.012, 0.0, W, PB[1], TOPZ[1]), 'white_in')
    add(h, box(RF, PB[0] + 0.012, 2.24, W, PB[1] - 0.012, 2.26), 'white_in')
    front_x(h, RF, PB[0], PB[1], 2.262, TOPZ[1], sign=-1, groove=False)
    add(h, box(RF + 0.02, PB[0] + 0.012, 0.0, W, PB[1] - 0.012, 0.14), 'plinth')
    # the pull-out pegboard (moves -x): front plate, board, utensils both faces
    p = 'pboard'
    front_x(p, RF, PB[0] + 0.013, PB[1] - 0.013, 0.145, 2.235, sign=-1)
    yb = (PB[0] + PB[1]) / 2
    add(p, box(RF + 0.005, yb - 0.008, 0.50, W - 0.03, yb + 0.008, 2.02), 'peg')
    add(p, box(RF + 0.005, yb - 0.004, 0.16, W - 0.03, yb + 0.004, 0.50), 'white_in')
    add(p, box(RF + 0.005, PB[0] + 0.014, 0.16, W - 0.03, PB[1] - 0.014, 0.18), 'white_in')
    kinds_n = [('pan', 'copper'), ('spatula', 'silicone_a'), ('whisk', 'silicone_b'), ('ladle', 'steel'), ('mitt', 'mitt'),
               ('spoon', 'oak_z'), ('pan', 'enamel'), ('board', None), ('spatula', 'silicone_c'), ('towel', 'towel'), ('whisk', 'silicone_a'),
               ('ladle', 'silicone_b')]
    for side, sg in (('n', 1), ('s', -1)):
        k = 0
        for row, z in enumerate((1.98, 1.70, 1.42, 1.14, 0.86)):
            for col, x in enumerate((RF + 0.07, RF + 0.17, RF + 0.27)):
                kind, m = kinds_n[(k + (5 if side == 's' else 0)) % len(kinds_n)]
                M = T(x, yb + sg * 0.018, z) @ R('z', math.pi / 2)
                if kind in ('pan', 'board'):
                    M = T(x + 0.03, yb + sg * 0.030, z)
                elif kind in ('mitt', 'towel'):
                    M = T(x, yb + sg * 0.022, z)
                utensil(p, M, kind, m or 'oak_x')
                k += 1
    # the right wall: oak shelves with dishes, jars, books, plant
    for z in SHZ:
        wood('shelves', W - 0.24, SHY[0], z - 0.03, W, SHY[1], z, 'oak')
        for y in (SHY[0] + 0.15, SHY[1] - 0.15):
            add('shelves', box(W - 0.012, y - 0.01, z - 0.09, W, y + 0.01, z - 0.03), 'brass')
    c = 'sh_c'
    z0 = SHZ[0]
    plates('sh_c0', W - 0.12, 0.98, z0, 0.11, 6, 'plate')
    plates('sh_c0', W - 0.12, 1.22, z0, 0.10, 5, 'plate_sage')
    for i in range(4):
        bowl('sh_c1', W - 0.12, 1.45, z0 + i * 0.03, 0.08 - i * 0.004, 0.06, ('ceramic', 'plate_sage', 'ceramic', 'mug_b')[i])
    for i in range(3):
        kp.jar('sh_c1', (W - 0.12, 1.66 + i * 0.11, z0), 0.045, 0.18, ('pasta', 'rice', 'lentils')[i])
    kp.books('sh_c2', W - 0.20, 2.02, z0, 9, rng, along='y', depth=0.17, h=(0.20, 0.25))
    z1 = SHZ[1]
    for i in range(6):
        glass('sh_c3', W - 0.08 - (i % 2) * 0.09, 0.92 + (i // 2) * 0.10, z1, 0.035, 0.12, ('g_clear', 'g_sky')[i % 2])
    for i in range(4):
        mug('sh_c4', W - 0.12, 1.30 + i * 0.11, z1, ('mug_a', 'mug_c', 'mug_b', 'mug_d')[i], ang=math.pi)
    for i in range(3):
        kp.jar('sh_c5', (W - 0.12, 1.84 + i * 0.11, z1), 0.045, 0.15, ('beans', 'coffee', 'candy')[i])
    # the base unit at the north end of the right wall (oak top), an open shelf above
    b = 'b_right'
    carcass_x(b, RF, W, RB[0], RB[1], PLZ, CT - 0.04, front='-x')
    front_x(b, RF, RB[0], RB[1], 0.52, CT - 0.042, sign=-1)
    front_x(b, RF, RB[0], RB[1], PLZ + 0.003, 0.515, sign=-1)
    add(b, box(RF + 0.04, RB[0], 0.0, W, RB[1], PLZ - 0.002), 'plinth')
    wood(b, RF - 0.02, RB[0], CT - 0.04, W, NF - 0.02, CT, 'oak')
    wood(b, W - 0.22, RB[0] + 0.02, 1.47, W, NF - 0.04, 1.50, 'oak')
    for i in range(5):
        kp.jar(b, (W - 0.11, RB[0] + 0.10 + i * 0.13, 1.50), 0.045, 0.16 + 0.02 * (i % 2), ('lentils', 'pasta', 'beans', 'rice', 'candy')[i])
    # the fold-down table: wall batten (fixed), top (moves), bracket (moves)
    hx, hz = HINGE_T
    wood('tab_batt', hx, TAB[0], hz - 0.06, W, TAB[1], hz, 'oak')
    wood('table', TAB_X0, TAB[0], hz - 0.03, hx - 0.004, TAB[1], hz, 'oak')
    add('bracket', box(1.12, BRK_Y - 0.012, hz - 0.06, hx - 0.006, BRK_Y + 0.012, hz - 0.032), 'white_cab')
    add('bracket', tube([(hx - 0.02, BRK_Y, 0.36), (1.16, BRK_Y, hz - 0.05)], 0.012, 8), 'white_cab')
    add('bracket', box(hx - 0.03, BRK_Y - 0.012, 0.34, hx - 0.006, BRK_Y + 0.012, hz - 0.032), 'white_cab')
    # two folding stools, built unfolded at their places (rest); timeline folds and hangs them
    for k, (sx, sy) in enumerate(STOOL_AT):
        build_stool(k, sx, sy)


def build_stool(k, sx, sy):
    """A folding stool: an oak seat (0.30 x 0.26) and two crossed leg frames pivoting at mid-height (x-z plane)."""
    wood(f'st{k}_seat', sx - 0.13, sy - 0.15, SEAT_Z - 0.03, sx + 0.13, sy + 0.15, SEAT_Z, 'oak')
    zp = SEAT_Z / 2
    for leg, sg in (('a', 1), ('b', -1)):
        nm = f'st{k}_l{leg}'
        top = (sx - sg * 0.10, SEAT_Z - 0.03)
        bot = (sx + sg * 0.11, 0.0)
        for dy in ((-0.12, 0.12) if leg == 'a' else (-0.095, 0.095)):
            add(nm, tube([(top[0], sy + dy, top[1]), (bot[0], sy + dy, bot[1] + 0.01)], 0.013, 8), 'oak_z')
        yy = 0.12 if leg == 'a' else 0.095
        zc = 0.12
        xc = bot[0] + (top[0] - bot[0]) * (zc / top[1])
        add(nm, tube([(xc, sy - yy, zc), (xc, sy + yy, zc)], 0.009, 6), 'oak_z')


# ------------------------------------------------------------------------------------------- table props, pendant
def build_table_props():
    mug('cup', 1.30, 1.45, HINGE_T[1], 'mug_a')
    plates('tab_c', 1.32, 1.66, HINGE_T[1], 0.10, 1, 'plate_sage')
    bowl('tab_c', 1.38, 1.95, HINGE_T[1], 0.08, 0.06, 'ceramic')
    for i, (dx, dy, m) in enumerate(((-0.02, 0.0, 'c_red'), (0.025, 0.01, 'c_yel'), (0.0, -0.025, 'c_grn'))):
        add('tab_c', ellipsoid((1.38 + dx, 1.95 + dy, HINGE_T[1] + 0.05), (0.03, 0.03, 0.03), 10), m)
    px, py, pz = PEND
    add('pend', tube([(px, py, H), (px, py, pz + 0.16)], 0.004, 6), 'blackm')
    add('pend', lathe([(0.0, pz + 0.19), (0.012, pz + 0.19), (0.15, pz + 0.04), (0.16, pz + 0.03), (0.155, pz + 0.02), (0.0, pz + 0.05)], 32, (px, py)), 'shade')
    add('pend_on', ellipsoid((px, py, pz + 0.06), (0.05, 0.05, 0.04), 10), 'bulb')


# ------------------------------------------------------------------------------------------- build
WOMAN = None
LOOK = dict(skin=(234, 196, 172), top=(236, 128, 110), bottom=(120, 150, 196), shoes=(246, 246, 244), sole=(250, 250, 250),
            hair=(70, 48, 34), hair_style='bun', sleeves='long', print=None, fabric=True)


def build():
    global WOMAN
    materials()
    rng = np.random.default_rng(8)
    build_shell()
    build_blinds()
    build_left(rng)
    build_spice()
    build_toekicks()
    build_tall_left(rng)
    build_wall_left(rng)
    build_north(rng)
    build_right(rng)
    build_table_props()
    add('_t', (np.array([[[0, 0, -5.0], [0.001, 0, -5.0], [0, 0.001, -5.0]]]), np.array([[[0, 0, 1.0]] * 3])), 'wall')
    WOMAN = fg.Person('w', 'woman', look=LOOK).build('stand', at=W0)
    x0, x1, y0, y1, z0, z1 = GAR
    kx, ky = x0 + 0.10, y0 + 0.20
    add('kettle', lathe([(0, z0), (0.075, z0), (0.08, z0 + 0.02), (0.08, z0 + 0.15), (0.06, z0 + 0.21), (0.035, z0 + 0.225), (0, z0 + 0.225)], 28, (kx, ky)), 'toaster')
    add('kettle', lathe(rprof(0.085, z0, z0 + 0.018, 0.005, 2), 28, (kx, ky)), 'plate_sage')
    add('kettle', tube([(kx, ky + 0.06, z0 + 0.19), (kx, ky + 0.12, z0 + 0.17), (kx, ky + 0.12, z0 + 0.07), (kx, ky + 0.075, z0 + 0.06)], 0.012, 8), 'plate_sage')
    add('kettle', tube([(kx, ky - 0.07, z0 + 0.10), (kx, ky - 0.12, z0 + 0.17)], 0.012, 8), 'toaster')
    if ph is not None and KIT:
        kit_looks()
        ph.model('fbowl', 'wooden_bowl_01', at=(1.38, 3.72, CT), size=0.26, proxy_mat='oak_z')
        for i, (dx, dy) in enumerate(((-0.05, 0.0), (0.05, 0.02), (0.0, -0.05))):
            ph.model('fbowl', 'food_apple_01', at=(1.38 + dx, 3.72 + dy, CT + 0.035), height=0.075, yaw=40 * i, mode='ride')
        ph.model('board', 'wooden_cutting_board', at=(0.30, 2.06, CT), size=0.40, yaw=90, proxy_mat='oak_z')
        ph.model('pan_h', 'pot_enamel_01', at=(0.40, HBY[0] + 0.26, CT + 0.006), height=0.15, yaw=30, proxy_mat='enamel')
        ph.model('shplant', 'potted_plant_04', at=(W - 0.12, 2.42, SHZ[1]), height=0.34, yaw=60, proxy_mat='leaf2')  # alpha plant
        ph.model('croiss', 'croissant', at=(1.32, 1.66, HINGE_T[1] + 0.018), size=0.13, yaw=30, proxy_mat='c_tan')
        ph.credits(HERE)
    else:
        bowl('fbowl', 1.38, 3.72, CT, 0.13, 0.07, 'oak_z')
        for i, (dx, dy) in enumerate(((-0.05, 0.0), (0.05, 0.02), (0.0, -0.05))):
            add('fbowl', ellipsoid((1.38 + dx, 3.72 + dy, CT + 0.07), (0.037, 0.037, 0.037), 12), 'c_red')
        wood('board', 0.12, 1.88, CT, 0.48, 2.24, CT + 0.02, 'oak')
        pot('pan_h', 0.40, HBY[0] + 0.26, CT + 0.006, 0.09, 0.11, 'enamel')
        plant('shplant', W - 0.12, 2.42, SHZ[1], 0.06, 0.09, rng, n=10)
        add('croiss', ellipsoid((1.32, 1.62, HINGE_T[1] + 0.03), (0.06, 0.035, 0.025), 10), 'c_tan')


# ------------------------------------------------------------------------------------------- camera
def P(x, y, z, yaw, pitch, vf=84.0):
    return dict(pos=(x, y, z), yaw=yaw, pitch=pitch, vf=vf)


def look(x, y, z, tx, ty, tz, vf=84.0):
    dx, dy, dz = tx - x, ty - y, tz - z
    return P(x, y, z, math.degrees(math.atan2(dx, dy)), math.degrees(math.atan2(dz, math.hypot(dx, dy))), vf)


HOOK_A = look(0.88, 0.04, 1.58, 1.08, 4.0, 1.00, 86)
HOOK_T = 0.22
HOOK_P = look(0.98, 0.22, 1.48, 0.90, 4.0, 0.98, 82)                     # pushed in and down toward the slam
HOOK_B = look(1.05, 0.52, 1.45, 0.85, 4.0, 1.05, 78)
# (t0, t1, (start, end), cut_in): cut_in = True means a hard cut into this station
ST = [
    (HOOK_T, 2.30, (HOOK_P, HOOK_B), False),                                                                                   # 0 hook
    (2.50, 4.40, (look(1.15, 0.62, 1.80, 0.30, 2.20, 0.95, 78), look(1.05, 1.35, 1.55, 0.30, 2.45, 0.98, 70)), False),       # 1 left run
    (4.60, 6.60, (look(0.70, 0.70, 1.15, 1.50, 1.85, 1.45, 80), look(0.75, 1.35, 1.40, 1.52, 2.20, 1.45, 70)), False),       # 2 right wall
    (6.80, 8.80, (look(0.72, 1.15, 1.70, 0.92, 4.00, 1.28, 66), look(0.72, 1.85, 1.48, 0.92, 4.00, 1.25, 58)), False),       # 3 window end
    (9.00, 10.20, (look(1.10, 0.30, 2.05, 0.30, 2.50, 1.70, 82), look(1.10, 0.62, 2.00, 0.30, 2.60, 1.70, 78)), False),      # 4 wall cabs, tall units
    (10.40, 11.80, (look(1.18, 0.10, 1.55, 0.70, 0.85, 1.05, 80), look(1.15, 0.30, 1.45, 0.72, 0.85, 1.00, 74)), False),     # 5a pantry from the door
    (12.00, 13.20, (look(1.05, 2.05, 1.85, 0.75, 0.80, 1.15, 72), look(1.02, 1.80, 1.80, 0.75, 0.80, 1.10, 66)), False),     # 5b pantry from the north
    (13.40, 16.20, (look(1.20, 2.45, 1.30, 0.78, 3.35, 0.40, 72), look(1.12, 2.70, 1.12, 0.78, 3.30, 0.38, 64)), True),      # 6 carousel, high
    (16.40, 18.80, (look(1.25, 1.05, 0.32, 0.62, 1.85, 0.03, 70), look(1.16, 1.28, 0.26, 0.60, 1.85, 0.03, 60)), True),      # 7 toe-kicks, floor level
    (19.00, 21.20, (look(0.82, 2.05, 1.45, 1.10, 0.68, 1.20, 72), look(0.85, 1.80, 1.42, 1.10, 0.68, 1.18, 66)), True),      # 8 pegboard from the north
    (21.40, 23.60, (look(1.18, 2.98, 1.32, 1.37, 3.85, 1.10, 62), look(1.22, 3.22, 1.22, 1.37, 3.85, 1.10, 52)), True),     # 9 garage
    (23.80, 25.40, (look(1.20, 1.05, 1.95, 0.60, 2.90, 0.90, 62), look(1.18, 1.35, 1.92, 0.60, 2.92, 0.88, 58)), False),     # 10a hob, behind her
    (25.60, 26.60, (look(1.24, 3.34, 2.10, 0.92, 3.04, 0.50, 46), look(1.22, 3.30, 2.00, 0.92, 3.04, 0.50, 40)), False),     # 10b spice from above
    (26.80, 28.80, (look(0.90, 3.15, 1.55, 1.25, 1.75, 0.95, 76), look(0.88, 2.95, 1.50, 1.25, 1.75, 0.92, 70)), True),      # 11a table folds (end-on)
    (29.00, 30.80, (look(0.80, 2.90, 1.95, 1.30, 1.50, 0.60, 76), look(0.82, 2.70, 1.85, 1.30, 1.45, 0.62, 70)), False),     # 11b stools, she sits
    (31.00, 33.60, (look(0.72, 2.95, 1.78, 1.30, 1.20, 0.85, 62), look(0.78, 2.62, 1.62, 1.30, 1.20, 0.85, 56)), True),      # 12 the cup, lights on
    (33.80, 37.20, (look(1.10, 1.85, 2.05, 0.45, 3.10, 0.55, 70), look(0.85, 2.30, 1.95, 1.40, 3.75, 1.05, 66)), False),     # 13 cascade close
    (37.40, DUR, (look(0.80, 3.32, 1.90, 1.00, 0.0, 0.80, 80), look(0.84, 3.10, 1.80, 1.00, 0.0, 0.85, 76)), True),                                                                                    # 14 final wide (loops)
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
    if t < HOOK_T:
        c = lerp_cam(HOOK_A, HOOK_P, eoc(c01(t / HOOK_T)), lift=0.0)
        c['vfov'] = HOOK_A['vf'] + (HOOK_P['vf'] - HOOK_A['vf']) * eoc(c01(t / HOOK_T))
        return c
    for i, (t0, t1, (a, b), _) in enumerate(ST):
        if t < t1 or i == len(ST) - 1:
            u = c01((t - t0) / (t1 - t0))
            if i == len(ST) - 1:
                s = math.sin(math.pi * u / 2)
            elif i == 0:
                s = 0.30 * eoc(c01(u / 0.3)) + 0.70 * u
            else:
                s = 0.55 * u + 0.45 * (1 - (1 - u) ** 3)
            return _pose(a, b, s)
        n0, _, (na, nb), cut = ST[i + 1]
        if t < n0:
            if cut:
                return _pose(a, b, 1.0 + (t - t1) / (t1 - t0))
            u = smooth((t - t1) / (n0 - t1))
            A, Bc = _pose(a, b, 1.0), _pose(na, nb, 0.0)
            c = lerp_cam(A, Bc, u, lift=1.0)
            c['vfov'] = A['vfov'] + (Bc['vfov'] - A['vfov']) * u
            return c
    return _pose(*ST[-1][2], 1.0)


# ------------------------------------------------------------------------------------------- beat sheet (seconds)
SB_T = 0.24                                      # hook: sink base slams
LEFT_T = (0.44, 0.62, 0.78)                      # drawer base, hob base, filler
NRUN_T = 1.00
RBASE_T = 1.22
WTOP_T = (1.48, 1.72)                            # left worktop, north worktop
SINK_T, TAP_T, HOB_T = 1.95, 2.18, 2.70
TILE_T = (3.32, 3.54, 3.76, 3.98)
LEDGE_T = 4.20
SHELF_T = (4.78, 4.98)
TABLE_T = 5.18
DISH_T = 5.38
STOOLH_T = 6.20
BL_T = (7.05, 7.15, 7.75)                        # blind head, slats run, bottom lands
GAR_T = 8.05
FBOWL_T = 8.35
CROCK_T = 8.55
WC_T = (9.10, 9.25, 9.40, 9.55)                  # wall cabinet modules slide in
TALL_T = (9.70, 9.85, 10.00, 10.12)              # fridge, pantry housing, tall unit, pegboard housing (slide from the doorway)
FLAP_T = (9.50, 9.80, 10.10, 10.32)              # bonus: the two flaps lift (packed) and drop... (kept short)
PT_T = (10.75, 11.25, 12.55, 13.00)              # pantry tower: out starts, out, in starts, in
CCD_T = (13.70, 14.10)                           # carousel door swings open
TRAY_T = ((14.10, 14.85), (14.25, 15.00))        # trays out
TK_T = ((16.55, 16.90), (16.75, 17.10))          # toe-kick drawers out
TK_IN = ((18.30, 18.60), (18.40, 18.70))
PB_T = (19.40, 19.85, 20.85, 21.25)              # pegboard out / in
GARD_T = (21.55, 22.05)                          # garage door lifts
SP_T = (24.55, 25.00)                            # spice pull-out
PAN_T = 23.95
TABD_T = (27.70, 28.40)                          # table folds down
BRK_T = (27.75, 28.15)                           # bracket swings out
STOOL_T = ((28.95, 29.55), (29.20, 29.80))       # stools hop off the hook and land
CUP_T = 31.25
LIGHT_T = 32.55
CASC = dict(spice=(34.10, 34.45), trays=(34.55, 35.10), ccd=(35.10, 35.40), gar=(35.70, 36.05))
TOAST_T = (22.35, 22.65, 23.05)                  # toast pops up, peaks, settles
FINAL_T = 37.4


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
    Ls.append(facing((0.80, 0.03, 1.35), (0, 1, 0), 1.5, 2.4, LFILL))                                                 # 2 fill +y (south wall)
    Ls.append(facing((0.93, 2.0, H - 0.01), (0, 0, -1), 0.55, 3.6, kk(LFILL, 0.85)))                                  # 3 ceiling fill (down)
    Ls.append(facing((1.22, 2.0, 1.05), (-1, 0, 0), 3.4, 1.6, kk(LFILL, 0.85)))                                       # 4 toward the left run (-x)
    Ls.append(facing((0.64, 1.9, 1.10), (1, 0, 0), 3.2, 1.6, kk(LFILL, 0.70)))                                        # 5 toward the right wall (+x)
    po = max(R_, ramp(t, PT_T[0], PT_T[3], 0.3))
    Ls.append(facing((1.20, 0.80, 1.10), (-1, 0, 0), 0.6, 1.9, kk(LFILL, 2.4 * po)))                                  # 6 pantry tower
    co = max(R_, ramp(t, CCD_T[0], CASC['ccd'][1], 0.3))
    Ls.append(facing((0.85, 2.90, 0.60), (0, 0.6, -0.8), 0.5, 0.4, kk(LFILL, 3.6 * co)))                              # 7 carousel trays
    to = max(R_, ramp(t, TK_T[0][0], TK_IN[1][1], 0.3))
    Ls.append(facing((0.95, 1.65, 0.30), (-0.6, 0, -0.8), 0.4, 1.4, kk(LFILL, 2.2 * to)))                             # 8 toe-kicks (low)
    go = 1.0 if REST else ramp(t, GARD_T[0] + 0.1, CASC['gar'][0] + 0.1, 0.1)
    Ls.append(facing(((GAR[0] + GAR[1]) / 2, GAR[2] + 0.18, GAR[5] - 0.022), (0, 0, -1), 0.34, 0.25, kk(LBOX, 2.4 * go)))   # 9 garage LED
    uo = 1.0 if REST else ramp(t, LIGHT_T, 1e9, 0.06)
    Ls.append(rect_light((WCX - 0.05, SB[0] + 0.02, WCZ[0] - 0.007), (0.02, 0, 0), (0, NF - SB[0] - 0.04, 0), kk(LBOX, 1.6 * uo)))  # 10 under-cab strip
    Ls.append(sphere_light((PEND[0], PEND[1], PEND[2] + 0.06), 0.02, kk(LLAMP, 1.0 * uo)))                            # 11 pendant bulb
    fo = max(R_, ramp(t, FLAP_T[0], FLAP_T[3], 0.15))
    Ls.append(facing((0.75, 1.40, 1.60), (-1, 0, 0.3), 1.0, 0.6, kk(LFILL, 2.0 * fo)))                                # 12 wall-cab flaps
    so = max(R_, ramp(t, SP_T[0], CASC['spice'][1], 0.25))
    Ls.append(facing((1.10, 2.80, 1.20), (-0.5, 0.4, -0.6), 0.4, 0.5, kk(LFILL, 2.0 * so)))                           # 13 spice rack
    bo = max(R_, ramp(t, PB_T[0], PB_T[3], 0.25))
    Ls.append(facing((0.70, 1.20, 1.20), (0.4, -1, 0), 0.6, 1.8, kk(LFILL, 1.8 * bo)))                                # 14 pegboard (from the north)
    Ls.append(facing((1.30, 3.05, 1.35), (0.15, 1, -0.35), 0.5, 0.5, kk(LFILL, 2.6 * go)))                          # 15 into the garage
    Ls.append(facing((0.93, -1.2, 1.3), (0, 1, 0), 1.6, 2.2, kk(LFILL, 0.9)))                                       # 16 hall (through the doorway)
    return Ls


BLENDER = dict(
    exposure=-1.20,
    persistent=False,
    look='AgX - Medium High Contrast',
    separate=['backdrop'],
    fill_lights=[2, 3, 4, 5, 6, 7, 8, 12, 13, 14, 15, 16],
    wood_scale=(55.0, 1.6),
    bake_rect={'backdrop': (-3.0, 7.0, -2.0, 6.0)},
    bake_px={'backdrop': 0.006, 'floor': 0.0015},
    shutter=0.35,
    geo_bevel=0.004,
    geo_bevel_skip=('w_', 'room', 'floor', 'ground', 'backdrop', 'ceil', 'pt_c', 'wc_c', 'sh_c', 'wc_c1', 'tray0_c', 'tray1_c', 'gar_c', 'tkc',
                    'spice', 'pboard', 'herb', 'crock', 'tile', 'ledge', 'tap', 'sink', 'cup', 'pend', 'b_right', 'kettle', 'fbowl',
                    'board', 'pan_h', 'shplant', 'croiss', 'bl_', 'tab_c', 'toast'),
    transparent_bounces=2,
)


# ------------------------------------------------------------------------------------------- motion helpers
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


def swing(t, o0, o1, c0, c1, deg, ease=0.5):
    """Door/flap swing angle (radians, >= 0): open o0..o1 (eased, small overshoot), shut c0..c1 with a settle."""
    a = 0.0
    if t >= o0:
        a = math.radians(deg) * eob(c01((t - o0) / (o1 - o0)), ease)
    if t >= c0:
        u = c01((t - c0) / (c1 - c0))
        a = math.radians(deg) * (1 - u * u)
        tau = t - c1
        if tau > 0:
            a = -math.radians(1.0) * math.exp(-tau / 0.05) * abs(math.sin(math.pi * tau / 0.09))
    return a


def blind_z(i, t):
    zf = BL_TOP - i * (BL_TOP - BL_BOT) / (NSL - 1)
    h0, l0, l1 = BL_T
    stack0 = BL_TOP + 0.015
    if REST:
        return 0.0
    if t < l0:
        zr = stack0 - NSL * 0.004
    elif t < l1:
        u = (t - l0) / (l1 - l0)
        zr = (stack0 - NSL * 0.004) + (BL_BOT - (stack0 - NSL * 0.004)) * (u ** 1.1)
    else:
        zr = BL_BOT
    z = max(zf, zr + (NSL - 1 - i) * 0.004)
    return z - zf


def tab_angle(t):
    """Table angle (radians) about its wall hinge: 90 deg = folded up against the wall, 0 = down (in use)."""
    if REST:
        return 0.0
    a0, a1 = TABD_T
    if t < a0:
        return math.pi / 2
    if t < a1:
        u = (t - a0) / (a1 - a0)
        return math.pi / 2 * (1 - u ** 1.7)
    tau = t - a1
    return math.radians(1.2) * math.exp(-tau / 0.05) * abs(math.sin(math.pi * tau / 0.09))


def brk_angle(t):
    """Bracket swing about the vertical axis at the wall: 90 deg = folded flat along the wall, 0 = out under the table."""
    if REST:
        return 0.0
    a0, a1 = BRK_T
    return math.pi / 2 * (1 - eob(c01((t - a0) / (a1 - a0)), 0.4))


def tray_M(k, t):
    """Carousel tray k: slides out of the corner through the door opening and swings 25 deg as it arrives."""
    if REST:
        u = 1.0
    else:
        o0, o1 = TRAY_T[k]
        c0, c1 = CASC['trays']
        c0 += 0.08 * (1 - k)
        if t < o0:
            u = 0.0
        elif t < c0:
            u = eob(c01((t - o0) / (o1 - o0)), 0.35)
        else:
            u = 1 - smooth(c01((t - c0) / (c1 - c0 - 0.08)))
    hx, hy = TRAY_HOME
    ox, oy = TRAY_OUT
    p = np.array([hx + (ox - hx) * u, hy + (oy - hy) * u, 0.0])
    a = math.radians(-25) * c01((u - 0.55) / 0.45)
    return T(*(p - np.array([hx, hy, 0.0]))) @ about((hx, hy, 0.0), R('z', a))


# ------------------------------------------------------------------------------------------- timeline
def timeline():
    tl = Timeline(rk, FPS)
    tl.custom('_t', lambda t: (T(t, 0, 0), False))
    ev = tl.ev
    drop, fly, slide = tl.drop, tl.fly, tl.slide

    if REST:
        WOMAN.animate(tl, visible=os.environ.get('ROOM_W') == '1')
        for nm in ('uled_on', 'pend_on'):
            tl.custom(nm, lambda t: (I4, True))
        tl.custom('uled', lambda t: (I4, False))
        for k in range(2):
            tl.custom(f'tray{k}', lambda t, k=k: (tray_M(k, t), True))
            tl.custom(f'tray{k}_c', lambda t, k=k: (tray_M(k, t), True))
        return tl

    def appear(name, t_on, t_off=None):
        tl.custom(name, lambda t: (I4, t >= t_on and (t_off is None or t < t_off)))

    def ride(name, base, rider=None):
        if rider is None:
            tl.custom(name, lambda t: base(t))
        else:
            tl.custom(name, lambda t: (rider(t) @ base(t)[0], base(t)[1]))

    # ================= 0-2.3 hook: the base run slams in by the lens, the north run, worktops
    sb = drop('b_sink', SB_T - 0.20, SB_T, 0.60, 0.035, 1.0, 'deep')
    ride('tk0', sb)
    dbase = drop('b_draw', LEFT_T[0] - 0.17, LEFT_T[0], 0.50, 0.03, 0.85, 'thud')
    ride('tk1', dbase)
    hb = drop('b_hob', LEFT_T[1] - 0.17, LEFT_T[1], 0.50, 0.03, 0.80, 'clunk')
    fb = drop('b_fill', LEFT_T[2] - 0.15, LEFT_T[2], 0.45, 0.03, 0.70, 'thud')
    nr = drop('n_run', NRUN_T - 0.17, NRUN_T, 0.50, 0.03, 0.85, 'thud')
    rb = drop('b_right', RBASE_T - 0.17, RBASE_T, 0.50, 0.03, 0.75, 'clunk')
    wt = drop('wtop', WTOP_T[0] - 0.16, WTOP_T[0], 0.35, 0.02, 0.85, 'clack')
    drop('wtop_n', WTOP_T[1] - 0.16, WTOP_T[1], 0.35, 0.02, 0.75, 'clack')
    # ================= 2.5-4.4 sink, tap, hob, tiles ripple up, marble ledge
    drop('sink', SINK_T - 0.15, SINK_T, 0.30, 0.02, 0.6, 'clink')
    drop('tap', TAP_T - 0.14, TAP_T, 0.25, 0.04, 0.45, 'tink')
    drop('hob', HOB_T - 0.14, HOB_T, 0.25, 0.02, 0.55, 'clack')
    drop('pan_h', HOB_T + 0.40, HOB_T + 0.52, 0.20, 0.05, 0.4, 'clank')
    drop('board', HOB_T + 0.20, HOB_T + 0.32, 0.18, 0.04, 0.35, 'clack')
    for i, t1 in enumerate(TILE_T):
        fly(f'tile{i}', t1 - 0.14, t1, (0.10, 0.0, 0.0), 0.0, 0.40, 'tick' if i % 2 else 'clack')
    drop('ledge', LEDGE_T - 0.14, LEDGE_T, 0.22, 0.04, 0.45, 'tink')
    # ================= 4.6-6.6 right wall: shelves, table panel, dishes, stools on the hook
    shl = slide('shelves', SHELF_T[0] - 0.22, SHELF_T[0], (0, 0, 0.35), 0.8, 0.55, 'clack')
    ev(SHELF_T[1], 'shelf2', 0.5, 'clack')
    for k in range(6):
        t1 = DISH_T + 0.16 * k
        drop(f'sh_c{k}', t1 - 0.14, t1, 0.30, 0.05, 0.45, ('clink', 'clink', 'riffle', 'tink', 'clink', 'tick')[k])
    drop('shplant', DISH_T + 0.80, DISH_T + 0.94, 0.22, 0.05, 0.35, 'pip')
    batt = drop('tab_batt', TABLE_T - 0.14, TABLE_T, 0.25, 0.02, 0.5, 'clack')
    # ================= 6.8-8.8 window end: blind, garage, fruit, crock, herbs
    h0, l0, l1 = BL_T
    blh = drop('bl_head', h0 - 0.14, h0, 0.20, 0.03, 0.5, 'clunk')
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
    drop('herb', h0 - 0.40, h0 - 0.26, 0.20, 0.06, 0.35, 'pip')
    gar = drop('garage', GAR_T - 0.16, GAR_T, 0.35, 0.03, 0.65, 'thud')
    for nm in ('gar_c', 'kettle'):
        ride(nm, gar)
    drop('fbowl', FBOWL_T - 0.14, FBOWL_T, 0.22, 0.06, 0.4, 'boing')
    drop('crock', CROCK_T - 0.14, CROCK_T, 0.22, 0.04, 0.35, 'clink')
    # ================= 9.0-10.2 wall cabinets slide down onto their rails; tall units slide in from the doorway
    wcs = {}
    for k, t1 in enumerate(WC_T):
        wcs[k] = slide(f'wc{k}', t1 - 0.20, t1, (0, 0, 0.40), 0.7, 0.6, 'thud' if k % 2 == 0 else 'clunk')
    ride('uled', wcs[3])
    tl.custom('uled', lambda t: (wcs[3](t)[0], wcs[3](t)[1] and t < LIGHT_T))
    appear('uled_on', LIGHT_T)
    ride('wc_c', wcs[0])
    ride('wc_c1', wcs[1])

    def flap(k):
        def f(t):
            M0, v = wcs[k](t)
            a = swing(t, FLAP_T[0] + 0.07 * k, FLAP_T[1] + 0.07 * k, FLAP_T[2] + 0.06 * k, FLAP_T[3] + 0.06 * k, 80, 0.4)
            return M0 @ about((WCX + 0.01, 0.0, WCZ[1]), R('y', -a)), v
        return f
    for k in range(2):
        tl.custom(f'flap{k}', flap(k))
    ev(FLAP_T[0] + 0.03, 'flap_up', 0.5, 'bs_hiss'); tl.events[-1]['dur'] = FLAP_T[1] - FLAP_T[0]
    ev(FLAP_T[1] + 0.02, 'flap_wow', 0.4, 'chime2')
    ev(FLAP_T[3] + 0.08, 'flap_shut', 0.65, 'clack')
    talls = {}
    for k, (nm, t1) in enumerate(zip(('fridge', 'pt_house', 'tall_r', 'pb_house'), TALL_T)):
        talls[nm] = slide(nm, t1 - 0.22, t1, (0, -1.10, 0), 1.0, 0.75 if k != 1 else 0.6, 'thud' if k % 2 == 0 else 'clunk')
    # the pantry tower rides its housing in, then pulls out at reveal 1
    pth = talls['pt_house']

    def ptower(t):
        M0, v = pth(t)
        return T(travel(t, *PT_T, PT_OUT), 0, 0) @ M0, v
    tl.custom('ptower', ptower)
    ride('pt_c', ptower)
    ev(PT_T[0] + 0.02, 'pt_click', 0.5, 'click')
    ev(PT_T[1], 'pt_roll', 0.7, 'rumble'); tl.events[-1]['len'] = PT_T[1] - PT_T[0]
    ev(PT_T[1] + 0.04, 'pt_stop', 0.55, 'clunk')
    ev(PT_T[1] + 0.25, 'pt_wow', 0.45, 'chime2')
    ev(PT_T[3], 'pt_back', 0.6, 'rumble'); tl.events[-1]['len'] = PT_T[3] - PT_T[2]
    ev(PT_T[3] + 0.02, 'pt_shut', 0.7, 'thud')
    # the pegboard rides its housing, pulls out at reveal 4
    pbh = talls['pb_house']

    def pboard(t):
        M0, v = pbh(t)
        return T(-travel(t, *PB_T, PB_OUT), 0, 0) @ M0, v
    tl.custom('pboard', pboard)
    ev(PB_T[0] + 0.02, 'pb_click', 0.45, 'click')
    ev(PB_T[1], 'pb_out', 0.6, 'zip'); tl.events[-1]['len'] = PB_T[1] - PB_T[0]
    for k in range(3):
        ev(PB_T[1] + 0.06 + 0.07 * k, f'pb_jingle{k}', 0.3, 'tink')
    ev(PB_T[3], 'pb_in', 0.6, 'thud')

    # ================= 13.4-16.2 carousel: door swings, trays slide and swing out
    def ccdoor(t):
        M0, v = nr(t)
        a = swing(t, CCD_T[0], CCD_T[1], CASC['ccd'][0], CASC['ccd'][1], 90, 0.3)
        return M0 @ about((CC[0] + 0.006, NF - 0.02, 0.0), R('z', -a)), v
    tl.custom('cc_door', ccdoor)
    for k in range(2):
        def tr(t, k=k):
            M0, v = nr(t)
            return M0 @ tray_M(k, t), v
        tl.custom(f'tray{k}', tr)
        tl.custom(f'tray{k}_c', tr)
    ev(CCD_T[0] + 0.02, 'cc_click', 0.5, 'click')
    ev(CCD_T[0] + 0.08, 'cc_creak', 0.45, 'creak'); tl.events[-1]['dur'] = CCD_T[1] - CCD_T[0]
    ev(TRAY_T[0][1], 'tray0', 0.6, 'roll')
    ev(TRAY_T[1][1], 'tray1', 0.6, 'roll')
    ev(TRAY_T[1][1] + 0.12, 'tray_wow', 0.45, 'chime2')
    ev(CASC['trays'][1], 'c_trays', 0.5, 'roll')
    ev(CASC['ccd'][1] + 0.02, 'c_ccd', 0.75, 'thud')

    # ================= 16.4-18.8 toe-kick drawers
    for n in range(2):
        base = sb if n == 0 else dbase

        def tkf(t, n=n, base=base):
            M0, v = base(t)
            o0, o1 = TK_T[n]
            c0, c1 = TK_IN[n]
            return T(travel(t, o0, o1, c0, c1, TK_OUT), 0, 0) @ M0, v
        tl.custom(f'tk{n}', tkf)
        ride(f'tkc{n}', tkf)
        ev(TK_T[n][0] + 0.01, f'tk_click{n}', 0.5, 'click')
        ev(TK_T[n][1], f'tk_out{n}', 0.55, 'zip'); tl.events[-1]['len'] = TK_T[n][1] - TK_T[n][0]
        ev(TK_IN[n][1], f'tk_in{n}', 0.55, 'clack')
    ev(TK_T[1][1] + 0.15, 'tk_wow', 0.4, 'boing')

    # ================= 21.4-23.6 the appliance garage door lifts
    def gdoor(t):
        M0, v = gar(t)
        a = swing(t, GARD_T[0], GARD_T[1], CASC['gar'][0], CASC['gar'][1], 84, 0.4)
        return M0 @ about((0.0, GAR[2] - 0.01, GAR[5]), R('x', a)), v
    tl.custom('gar_door', gdoor)
    ev(GARD_T[0] + 0.02, 'gar_click', 0.5, 'click')
    ev(GARD_T[0] + 0.06, 'gar_hiss', 0.6, 'bs_hiss'); tl.events[-1]['dur'] = GARD_T[1] - GARD_T[0]
    ev(GARD_T[1] + 0.05, 'gar_up', 0.5, 'boing')
    ev(GARD_T[1] + 0.25, 'gar_wow', 0.4, 'chime2')
    ev(CASC['gar'][1], 'c_gar', 0.6, 'clack')

    def toast(t):
        M0, v = gar(t)
        a, b, c = TOAST_T
        z = 0.0
        if a <= t < b:
            z = 0.075 * eoc((t - a) / (b - a))
        elif b <= t < c:
            u = (t - b) / (c - b)
            z = 0.075 - 0.04 * u * u
        elif t >= c:
            z = 0.035 + 0.006 * math.exp(-(t - c) / 0.05) * abs(math.sin(math.pi * (t - c) / 0.09))
        if t >= CASC['gar'][0] - 0.3:
            z = 0.035 * (1 - smooth(c01((t - (CASC['gar'][0] - 0.3)) / 0.25)))
        return T(0, 0, z) @ M0, v
    tl.custom('toast', toast)
    ev(TOAST_T[0] + 0.02, 'toast_pop', 0.6, 'boing')
    ev(TOAST_T[2], 'toast_land', 0.3, 'pip')

    # ================= 23.8-26.6 spice pull-out beside the hob
    def spice(t):
        M0, v = fb(t)
        c0, c1 = CASC['spice']
        return T(travel(t, SP_T[0], SP_T[1], c0, c1, SP_OUT), 0, 0) @ M0, v
    tl.custom('spice', spice)
    ev(SP_T[0] + 0.02, 'sp_click', 0.45, 'click')
    ev(SP_T[1], 'sp_out', 0.6, 'zip'); tl.events[-1]['len'] = SP_T[1] - SP_T[0]
    for k in range(3):
        ev(SP_T[1] + 0.06 + 0.06 * k, f'sp_rattle{k}', 0.3, 'pip')
    ev(CASC['spice'][1], 'c_spice', 0.6, 'thud')
    ev(PAN_T, 'pan_sizzle', 0.3, 'swish')

    # ================= 26.8-30.8 the fold-down table, bracket, stools
    hx, hz = HINGE_T

    def table(t):
        M0, v = batt(t)
        return M0 @ about((hx, 0.0, hz), R('y', tab_angle(t))), v
    tl.custom('table', table)

    def bracket(t):
        M0, v = batt(t)
        return M0 @ about((hx - 0.006, BRK_Y, 0.0), R('z', brk_angle(t))), v
    tl.custom('bracket', bracket)
    ev(TABD_T[0] + 0.03, 'tab_creak', 0.45, 'creak'); tl.events[-1]['dur'] = TABD_T[1] - TABD_T[0]
    ev(BRK_T[1], 'brk', 0.4, 'click')
    ev(TABD_T[1], 'tab_down', 0.75, 'clack')
    ev(TABD_T[1] + 0.12, 'tab_boing', 0.4, 'boing')
    drop('croiss', TABD_T[1] + 0.30, TABD_T[1] + 0.42, 0.20, 0.08, 0.35, 'boing')
    drop('tab_c', TABD_T[1] + 0.18, TABD_T[1] + 0.30, 0.20, 0.05, 0.35, 'clink')
    for k in range(2):
        stool_anim(tl, k)
        ev(STOOL_T[k][0] + 0.02, f'st_hop{k}', 0.4, 'swish')
        ev(STOOL_T[k][1], f'st_land{k}', 0.65, 'clack')
        ev(STOOL_T[k][1] + 0.10, f'st_boing{k}', 0.4, 'boing' if k == 0 else 'pip')
    ev(STOOLH_T, 'stools_hang', 0.45, 'clack')
    ev(STOOLH_T + 0.12, 'stools_hang2', 0.35, 'tick')
    drop('pend', 6.0 - 0.18, 6.0, 0.45, 0.04, 0.45, 'tink')
    appear('pend_on', LIGHT_T)
    ev(LIGHT_T, 'lights', 0.55, 'chime')

    # ================= 31-33.6 the cup
    people(tl)
    ev(FINAL_T + 0.1, 'final', 0.45, 'chime2')
    return tl


def stool_M(k, t):
    """Stool k: folded flat and hung on the wall hook until its hop, then flies out, unfolds and lands at STOOL_AT[k].
    Returns (seat M, leg-a M, leg-b M, visible)."""
    sx, sy = STOOL_AT[k]
    o0, o1 = STOOL_T[k]
    if REST:
        return I4, I4, I4, True
    vis = t >= STOOLH_T - 0.15
    if t < o0:
        u = 0.0
    elif t < o1:
        u = (t - o0) / (o1 - o0)
    else:
        u = 1.0
    fold = 1.0 - smooth(c01((u - 0.25) / 0.6))
    zp = SEAT_Z / 2
    ang = math.radians(27.6) * fold
    La = about((sx, sy, zp), R('y', ang))                       # leg frames turn upright about the pivot
    Lb = about((sx, sy, zp), R('y', -ang))
    Sd = about((sx, sy, SEAT_Z), R('x', math.radians(88) * fold))   # the seat folds down flat against the legs
    hz = 0.0
    if t < STOOLH_T:
        hz = 0.30 * (1 - smooth(c01((t - (STOOLH_T - 0.15)) / 0.15)))
    hang = T(STOOL_HOOK[0] - sx - 0.025 * (1 - k) + 0.0, STOOL_HOOK[1] - sy + (0.02 if k else -0.02), STOOL_HOOK[2] - zp + hz) @ \
        about((sx, sy, zp), R('z', math.pi / 2) @ R('y', math.radians(8)))
    if u <= 0:
        G = hang
    elif u >= 1:
        tau = t - o1
        G = T(0, 0, 0.012 * math.exp(-tau / 0.05) * abs(math.sin(math.pi * tau / 0.09)))
    else:
        e = smooth(u)
        p0 = hang[:3, 3] + hang[:3, :3] @ np.array([sx, sy, zp]) - np.array([sx, sy, zp])
        p = p0 * (1 - e)
        p[2] += 0.45 * math.sin(math.pi * u)
        yaw = (math.pi / 2) * (1 - e)
        G = T(*p) @ about((sx, sy, zp), R('z', yaw) @ R('y', math.radians(8) * (1 - e)))
    return G @ Sd, G @ La, G @ Lb, vis


def stool_anim(tl, k):
    cache = {}

    def st(t):
        if t not in cache:
            if len(cache) > 32:
                cache.clear()
            cache[t] = stool_M(k, t)
        return cache[t]
    tl.custom(f'st{k}_seat', lambda t: (st(t)[0], st(t)[3]))
    tl.custom(f'st{k}_la', lambda t: (st(t)[1], st(t)[3]))
    tl.custom(f'st{k}_lb', lambda t: (st(t)[2], st(t)[3]))


# ------------------------------------------------------------------------------------------- the woman
W0 = (0.80, 1.75, 0.0)                            # frame 1: mid-room, facing the window (rear view), arms out
NE = (1.08, 3.28, -25.0)
R2_AT = (1.36, 1.95, -35.0)                      # aside on the right while the carousel swings out                          # the window end, watching the build
HOB = (0.90, 2.56, -90.0)                         # at the hob, facing west
TABLE_AT = (0.90, 1.75, 90.0)                     # in front of the folded table, facing east
SIT_AT = (1.30, 1.08, 0.0)                        # on stool A, facing north (the table end)
_W = {}


def _walk(name, keys):
    if name not in _W:
        _W[name] = fg.walk(keys, WOMAN)
    return _W[name]


ARMS_T = (1.05, 1.45)                             # she lowers her arms
WALK1 = [(1.55, W0), (2.05, (0.92, 2.35, None)), (2.70, NE)]
WALK2 = [(12.55, NE), (12.95, (1.20, 2.45, None)), (13.30, R2_AT)]
WALK2B = [(16.15, R2_AT), (16.50, (1.05, 2.30, None)), (16.90, HOB)]
WALK3 = [(26.30, HOB), (26.75, (0.88, 2.25, None)), (27.30, TABLE_AT)]
WALK4 = [(29.55, TABLE_AT), (29.95, (1.02, 1.32, None)), (30.30, (1.30, 0.96, 0.0))]
SIT_T = (30.35, 30.80)
SIP_T = (32.20, 32.70, 33.40)                     # lifts the cup to sip, holds, lowers

ARMS_OUT = dict(fg.POSES['stand'], sh_l_out=60, sh_r_out=60, sh_l=12, sh_r=12, elbow_l=68, elbow_r=68, sh_l_rot=72, sh_r_rot=72,
                spine=-2, neck=-4, knee_l=4, hip_l=2)


def idle_pose(t, base=None):
    q = dict(base or fg.POSES['stand'])
    q['hip_l'] = q.get('hip_l', 0) + 3 + 2 * math.sin(2 * math.pi * 0.35 * t)
    q['knee_l'] = q.get('knee_l', 0) + 7 + 3 * math.sin(2 * math.pi * 0.35 * t)
    q['spine_side'] = q.get('spine_side', 0) + 2.5 * math.sin(2 * math.pi * 0.35 * t)
    q.setdefault('elbow_l', 26); q.setdefault('elbow_r', 22)
    if base is None:
        q['elbow_l'] = 26; q['elbow_r'] = 22; q['sh_l'] = 8; q['sh_r'] = 6; q['sh_l_out'] = 7; q['sh_r_out'] = 6
    q['neck_turn'] = q.get('neck_turn', 0) + 8 * math.sin(2 * math.pi * 0.12 * t)
    return q


def keyed(t, keys):
    for (ta, a), (tb, b) in zip(keys, keys[1:]):
        if t < tb:
            return a + (b - a) * smooth(c01((t - ta) / (tb - ta)))
    return keys[-1][1]


def ne_look(t):
    """Head turn while she watches the build from the window end (facing NW-ish): left run, right wall, blind, back."""
    return keyed(t, [(2.6, 0.0), (3.0, 35.0), (4.4, 30.0), (4.8, -70.0), (6.6, -60.0), (6.9, 20.0), (8.8, 10.0), (9.2, 60.0),
                     (10.4, 70.0), (12.4, 60.0)])


def hob_look(t):
    """At the hob (facing west): carousel to her right, toe-kicks to her left, pegboard behind-left, garage right."""
    return keyed(t, [(16.9, 0.0), (17.1, 30.0), (18.8, 30.0), (19.2, 10.0), (21.5, 0.0),
                     (21.8, -60.0), (23.6, -55.0), (23.9, 0.0)])


def cook_pose(t):
    q = idle_pose(t, dict(fg.POSES['stand'], sh_l=58, elbow_l=34, sh_r=30, elbow_r=55, sh_l_out=4, sh_r_out=8, spine=16, neck=20))
    w = math.sin(2 * math.pi * t * 1.8)
    q['sh_r'] = 34 + 6 * w; q['elbow_r'] = 58 + 8 * w
    # she reaches right (north) to the spice pull-out, then back to the pan
    r = smooth(c01((t - (SP_T[0] - 0.25)) / 0.25)) * (1 - smooth(c01((t - (SP_T[1] + 0.55)) / 0.35)))
    q['sh_r'] = q['sh_r'] * (1 - r) + 46 * r
    q['sh_r_out'] = 8 * (1 - r) + 42 * r
    q['elbow_r'] = q['elbow_r'] * (1 - r) + 22 * r
    q['spine_twist'] = -16 * r
    q['neck_turn'] = -38 * r + 6 * math.sin(2 * math.pi * 0.2 * t)
    return q


def arm_ik(q, at, target_fn):
    """Set sh/elbow (both arms) so each hand reaches target_fn(side) = world point, in the figure's sagittal plane."""
    w = WOMAN
    q = dict(q)
    for sd in ('l', 'r'):
        q[f'sh_{sd}'] = 0.0; q[f'elbow_{sd}'] = 0.0; q[f'sh_{sd}_out'] = 6.0
    Ms = w.fk(q, w.root(q, at))
    yaw = math.radians(at[2])
    fwd = np.array([math.sin(yaw), math.cos(yaw), 0.0])
    L1, L2 = w.p['upper'], w.p['fore'] + 0.07
    for sd in ('l', 'r'):
        S0 = Ms[f'uarm_{sd}'][:3, 3]
        d = np.array(target_fn(sd)) - S0
        f, dz = float(d @ fwd), float(d[2])
        dist = min(math.hypot(f, dz), L1 + L2 - 1e-4)
        e = math.pi - math.acos(max(-1.0, min(1.0, (L1 * L1 + L2 * L2 - dist * dist) / (2 * L1 * L2))))
        th = math.atan2(f, -dz)
        sh = th - math.atan2(L2 * math.sin(e), L1 + L2 * math.cos(e))
        q[f'sh_{sd}'] = math.degrees(sh); q[f'elbow_{sd}'] = math.degrees(e)
    return q


def edge_pt(t, sd):
    a = tab_angle(t)
    hx, hz = HINGE_T
    L = hx - TAB_X0
    return (hx - L * math.cos(a) - 0.01, TABLE_AT[1] + (0.17 if sd == 'l' else -0.17), hz + L * math.sin(a) + 0.01)


def fold_pose(t):
    """Guiding the table down: both hands on its free edge (arm IK), following it down to waist height."""
    base = dict(fg.POSES['stand'], spine=8, neck=6, knee_l=8, hip_l=4)
    g = smooth(c01((t - (TABD_T[0] - 0.45)) / 0.40))
    tgt = arm_ik(base, TABLE_AT, lambda sd: edge_pt(max(t, TABD_T[0]), sd))
    return fg.lerp_pose(idle_pose(t), tgt, g)


def _old_fold_pose(t):
    """Guiding the table down: arms up to its top edge, following it down to waist height."""
    a = tab_angle(t) / (math.pi / 2)                               # 1 up .. 0 down
    g = smooth(c01((t - (TABD_T[0] - 0.40)) / 0.35))
    sh = 20 + g * (40 + 55 * a)
    q = dict(fg.POSES['stand'], sh_l=sh, sh_r=sh, elbow_l=40 + 20 * (1 - a), elbow_r=42 + 20 * (1 - a), sh_l_out=10, sh_r_out=10,
             spine=6 + 14 * (1 - a) * g, neck=4 - 18 * a * g, knee_l=8, hip_l=4)
    return q


def sit_cup(t):
    q = dict(WOMAN.sit_pose(SEAT_Z))
    lift = smooth(c01((t - SIP_T[0]) / (SIP_T[1] - SIP_T[0]))) * (1 - smooth(c01((t - SIP_T[2]) / 0.4)))
    hold = smooth(c01((t - (CUP_T + 0.15)) / 0.35))
    q['sh_l'] = 40; q['elbow_l'] = 44; q['sh_l_out'] = 10                   # left forearm rests on the table
    q['sh_r'] = 26 + 24 * hold + 18 * lift; q['elbow_r'] = 40 + 46 * hold + 38 * lift
    q['sh_r_out'] = 12 - 2 * hold
    q['spine'] = q.get('spine', 0) + 6 + 2 * math.sin(2 * math.pi * 0.3 * t) - 4 * lift
    q['neck'] = q.get('neck', 0) + 4 - 14 * lift
    q['neck_turn'] = keyed(t, [(31.0, 0.0), (33.6, 0.0), (34.0, -25.0), (37.0, -25.0), (37.5, 10.0)])
    return q


def woman_state(t):
    w = WOMAN
    if t < WALK1[0][0]:
        e = smooth(c01((t - ARMS_T[0]) / (ARMS_T[1] - ARMS_T[0])))
        q = fg.lerp_pose(ARMS_OUT, idle_pose(t), e)
        q['neck_turn'] = 34 * smooth(c01((t - 0.35) / 0.3)) * (1 - e)      # a glance as the base slams in (a sliver of face)
        return q, w.root(q, W0)
    if t < WALK1[-1][0]:
        pf, af = _walk('w1', WALK1)
        return pf(t), w.root(pf(t), af(t))
    if t < WALK2[0][0]:
        q = idle_pose(t)
        q['neck_turn'] = ne_look(t)
        q['neck'] = -6 if 6.9 < t < 8.8 else 2
        return q, w.root(q, NE)
    if t < WALK2[-1][0]:
        pf, af = _walk('w2', WALK2)
        return pf(t), w.root(pf(t), af(t))
    if t < WALK2B[0][0]:
        q = idle_pose(t)
        q['neck_turn'] = -20 + 6 * math.sin(2 * math.pi * 0.2 * t)
        return q, w.root(q, R2_AT)
    if t < WALK2B[-1][0]:
        pf, af = _walk('w2b', WALK2B)
        return pf(t), w.root(pf(t), af(t))
    if t < 23.85:
        q = idle_pose(t)
        q['neck_turn'] = hob_look(t)
        return q, w.root(q, HOB)
    if t < WALK3[0][0]:
        q = cook_pose(t)
        return q, w.root(q, HOB)
    if t < WALK3[-1][0]:
        pf, af = _walk('w3', WALK3)
        return pf(t), w.root(pf(t), af(t))
    if t < WALK4[0][0]:
        q = fold_pose(t)
        if t > TABD_T[1] + 0.3:
            e = smooth(c01((t - (TABD_T[1] + 0.3)) / 0.4))
            q = fg.lerp_pose(q, idle_pose(t), e)
            q['neck_turn'] = 30 * smooth(c01((t - STOOL_T[0][0]) / 0.3))
        return q, w.root(q, TABLE_AT)
    if t < WALK4[-1][0]:
        pf, af = _walk('w4', WALK4)
        return pf(t), w.root(pf(t), af(t))
    sq = sit_cup(t)
    st_at = WALK4[-1][1]
    if t < SIT_T[1]:
        e = smooth(c01((t - SIT_T[0]) / (SIT_T[1] - SIT_T[0])))
        q = fg.lerp_pose('stand', sq, e)
        Ms, Mt = w.root('stand', st_at), w.root(sq, SIT_AT, seat=SEAT_Z)
        M = Mt.copy(); M[:3, 3] = Ms[:3, 3] + (Mt[:3, 3] - Ms[:3, 3]) * e
        return q, M
    return sq, w.root(sq, SIT_AT, seat=SEAT_Z)


def hands_mid(t):
    q, M = woman_state(t)
    Ms = WOMAN.fk(q, M)
    out = []
    F = Ms['farm_r']
    return F[:3, :3] @ np.array([0.0, 0.0, -WOMAN.p['fore'] - 0.02]) + F[:3, 3]


def people(tl):
    cache = {}

    def st(t):
        if t not in cache:
            if len(cache) > 64:
                cache.clear()
            cache[t] = woman_state(t)
        return cache[t]
    WOMAN.animate(tl, pose=lambda t: st(t)[0], M=lambda t: st(t)[1], visible=True)
    rest = np.array([1.30, 1.45, HINGE_T[1]])
    f0 = tl.drop('cup', CUP_T - 0.14, CUP_T, 0.20, 0.06, 0.4, 'clink')

    def cup(t):
        if t < CUP_T + 0.30:
            return f0(t)
        e = smooth(c01((t - (CUP_T + 0.30)) / 0.30))
        hm = hands_mid(min(t, 39.99))
        tgt = hm + np.array([0.0, 0.0, -0.06])
        p = rest + (tgt - rest) * e
        return T(*(p - rest)), True
    tl.custom('cup', cup)
    for k in range(4):
        tl.ev(1.70 + 0.22 * k, f'w_step{k}', 0.2, 'pip')
    tl.ev(SIT_T[1], 'w_sit', 0.35, 'tick')
    tl.ev(SIP_T[1], 'w_sip', 0.25, 'pip')


def music_cfg():
    return dict(bpm=BPM, MUSIC=dict(drop_at=0, chords=[[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62]],
                                    roots=[45, 41, 43, 40], pluck_bars=[0, 1], riser=False, hush=[[33.8, 37.2]]))


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(out, exist_ok=True)
    build()
    rk.write_scene(os.path.join(out, 'scene.bin'))
    timeline().export(DUR, camera, lights, out, subframes=int(os.environ.get('ROOM_SUB', '3')))
    json.dump(music_cfg(), open(os.path.join(out, 'music.json'), 'w'))
