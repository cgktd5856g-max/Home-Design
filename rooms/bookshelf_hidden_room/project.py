"""How a Bookshelf Becomes a Hidden Room (V6): a narrated explainer, realism kit, indoors. About 39 s.

A bright living room (x 0..3.6, y 0..4.2, 2.7 m high) whose east wall is a floor-to-ceiling oak bookshelf. Behind it,
through a 12 cm stud wall (x 3.60..3.72), is a closet nobody used (x 3.72..5.40, y 0.40..3.70). The middle of the
bookshelf (y 1.85..2.95) is a pivot door: a floor-and-head pivot 15 cm in from its north edge, so its long side swings
into the den and its short side into the living room. One book is a lever: a cable inside the free stile pulls a
spring bolt down out of the header.

Story (voice.json): hook = the swing-open, then the build explains how: x-ray (the wall fades to its studs) shows the
empty closet; the old door comes out, a steel frame goes in; a floor pivot seats; the bare frame test-swings; the
shelf door is built and filled with books; a one-finger push; the lever book trips the latch in an x-ray slow-mo;
the den fills; lights on; it closes and the x-ray fades out; a final wide.

    ROOM_REST=1 python3 ../../pipeline/run.py project.py <workdir> probe 0.5,1.5,...   # station start poses
    ROOM_REST=1 ROOM_END=1 ...                                                         # station end poses
    ROOM_BEFORE=1 (the closet before) / ROOM_XRAY=1 (the wall cut) / ROOM_OPEN=<deg> (door angle) for rest probes
Units: metres. x = east, y = north, z = up.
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
REST_BEFORE = os.environ.get('ROOM_BEFORE') == '1'
REST_XRAY = os.environ.get('ROOM_XRAY') == '1'
REST_OPEN = float(os.environ.get('ROOM_OPEN', '0'))
KIT = os.environ.get('NOKIT') != '1'
BL_RUN = 'bpy' in sys.modules

FPS = 25
DUR = 39.4 if not REST else 30.0
BPM = 120.0
CAPTIONS = []                                    # no on-screen text
I4 = np.eye(4)

# ------------------------------------------------------------------------------------------- layout
LW, LD, H = 3.60, 4.20, 2.70                     # living room (x 0..LW is up to the wall face), y 0..LD
WX0, WX1 = 3.60, 3.72                            # the stud wall between the living room and the closet
DX0, DX1, DY0, DY1 = 3.72, 5.40, 0.40, 3.70      # the closet / den interior
BX0 = 3.30                                       # bookshelf front face (x 3.30..3.60)
SR = (0.40, 1.838)                               # fixed south run (y)
NR = (2.962, 3.95)                               # fixed north run (y)
DOOR_Y = (1.850, 2.950)                          # the shelf door body (y)
DOOR_X = (3.305, 3.595)
DOOR_Z = (0.020, 2.250)
PIV = (3.555, 2.800)                             # the pivot axis (x, y): 15 cm in from the north edge
OPEN_A = 80.0                                    # degrees, fully open
OPN = (1.79, 3.01)                               # rough opening in the stud wall (y)
SH_Z = (0.48, 0.86, 1.24, 1.62, 2.00, 2.38)      # shelf boards (bottom faces); 0.025 thick
BOT = 0.125                                      # top of the plinth + bottom board
HOLE = (0.45, 1.79, 0.10, 2.55)                  # x-ray hole in the stud wall: y0, y1, z0, z1
STUDS_Y = (0.62, 1.02, 1.42, 1.74)
WIN = (1.30, 2.90, 0.85, 2.35)                   # west window y0, y1, z0, z1
SUN_DIR = np.array([0.86, 0.16, -0.50]) / np.linalg.norm([0.86, 0.16, -0.50])
NSL = 40                                         # blind slats
LEVER = dict(y0=1.896, y1=1.934, z=1.645, h=0.262, depth=0.215)   # the lever book in the door's 5th bay
BOLT = (3.45, 1.872)                             # spring bolt (x, y) in the free stile's top
NOOK = (4.80, 5.40, 1.20, 2.85)                  # x0, x1, y0, y1
DESK = (4.55, 5.40, 3.20, 3.70, 0.76)            # x0, x1, y0, y1, top
TALL = (3.72, 4.50, 3.30, 3.70)                  # cubby unit x0, x1, y0, y1
COFFEE = (2.15, 2.30, 0.42)                      # round marble coffee table centre + radius
SOFA = (0.30, 1.20, 1.25, 3.35)


# ------------------------------------------------------------------------------------------- geometry helpers
def disc(inst, c, r, z0, z1, m, n=28):
    add(inst, lathe(rprof(r, z0, z1, min(0.004, (z1 - z0) * 0.45), 3), n, c), m)


def pillow(inst, c, size, tilt, m, yaw=0.0):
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


def cushion(inst, x0, y0, z0, x1, y1, z1, m, r=0.03):
    add(inst, rbox(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), r, 4), m)


def placed(fn, inst, M, *a, **kw):
    fn('_tmp', (0.0, 0.0, 0.0), *a, **kw)
    parts = rk.INST.pop('_tmp'); rk.ORDER.remove('_tmp')
    if inst not in rk.INST:
        rk.INST[inst] = []; rk.ORDER.append(inst)
    Rm = M[:3, :3].astype(np.float32); tv = M[:3, 3].astype(np.float32)
    for P, N, mi in parts:
        rk.INST[inst].append(((P @ Rm.T + tv).astype(np.float32), (N @ Rm.T).astype(np.float32), mi))


def shelf_books(inst, y0, y1, z, rng, depth=0.215, h=(0.19, 0.29), gaps=(), x0=BX0 + 0.012, pal=None):
    """Books spines-out (facing -x) along y from y0 to y1 on a board whose top is z, skipping gaps [(ya, yb), ...]."""
    ms = kp.book_mats(pal or BOOKS_PAL)
    page = kp.plain_mat('kit_pages', (240, 234, 218), rough=0.8)
    segs, a = [], y0
    for ga, gb in sorted(gaps):
        segs.append((a, ga)); a = gb
    segs.append((a, y1))
    for a, b in segs:
        yy = a
        while True:
            th = float(rng.uniform(0.020, 0.040))
            if yy + th > b - 0.003:
                break
            hh = float(rng.uniform(*h)) if h[1] > h[0] else h[1]
            dd = depth * float(rng.uniform(0.86, 1.0))
            m = ms[int(rng.integers(len(ms)))]
            rk.add(inst, rk.box(x0, yy, z, x0 + dd, yy + th, z + hh), m)
            rk.add(inst, rk.box(x0 + 0.004, yy + 0.002, z + hh + 0.0004, x0 + dd - 0.002, yy + th - 0.002, z + hh + 0.0012), page)
            yy += th + 0.0015
    return yy


# ------------------------------------------------------------------------------------------- materials
BOOKS_PAL = [(196, 92, 80), (78, 120, 176), (232, 196, 96), (112, 160, 128), (226, 150, 160), (246, 244, 238),
             (60, 74, 110), (150, 120, 190), (90, 168, 170), (236, 150, 96), (170, 176, 184), (208, 182, 140),
             (130, 150, 196), (176, 196, 150)]


def materials():
    mat('subfloor', tex=3, col=srgb(118, 116, 114), p=(0.06,))
    mat('floor', tex=1, col=srgb(224, 202, 170), col2=srgb(206, 182, 148), rough=0.4, f0=0.04, glossy=True, p=(0.19, 1.5))
    mat('wall', tex=3, col=srgb(245, 245, 244), p=(0.012,))
    mat('wall_d', tex=3, col=srgb(240, 240, 239), p=(0.012,))      # the closet's walls (a little greyer before)
    mat('ceiling', col=srgb(249, 249, 248))
    mat('ground', col=srgb(236, 236, 234), emis=(0.80, 0.80, 0.80))
    mat('white_cab', col=srgb(245, 245, 243), rough=0.42)
    mat('white_in', col=srgb(240, 240, 238))
    mat('back_w', col=srgb(242, 242, 240), rough=0.6)
    wood_mats('oak', srgb(220, 194, 158), seed=3.0)
    mat('stud', tex=3, col=srgb(232, 210, 172), p=(0.02,))
    mat('cutface', col=srgb(252, 251, 248), emis=(0.10, 0.10, 0.10), rough=0.8)
    mat('marble', tex=11, col=srgb(242, 242, 240), col2=srgb(192, 196, 202), rough=0.25, f0=0.04, glossy=True, p=(0.45,))
    mat('steel', col=srgb(150, 160, 176), rough=0.40, f0=0.05, glossy=True)
    mat('steel_m', col=srgb(210, 212, 216), rough=0.28, metal=1)
    mat('brass', col=srgb(214, 186, 132), rough=0.3, metal=1)
    mat('alu', col=srgb(206, 208, 212), rough=0.3, metal=1)
    mat('blackm', col=srgb(48, 50, 54), rough=0.4, f0=0.04, glossy=True)
    mat('screen_off', col=srgb(36, 38, 42), rough=0.15, f0=0.04, glossy=True)
    mat('slat', col=srgb(244, 244, 242), rough=0.35, f0=0.04, glossy=True)
    mat('backdrop', tex=9, emis=(1.35, 1.35, 1.35), p=(0.0, 1.0))
    mat('sofa_fab', tex=6, col=srgb(150, 176, 152))                # dusty sage: the one muted accent
    mat('sofa_leg', col=srgb(204, 176, 138), rough=0.5)
    mat('rug', tex=7, col=srgb(244, 242, 236), col2=srgb(160, 182, 160), p=(0, 0.16))
    mat('rug_den', tex=7, col=srgb(246, 244, 238), col2=srgb(196, 204, 214), p=(1, 0.10))
    mat('cush_a', tex=6, col=srgb(236, 234, 228))
    mat('cush_b', tex=6, col=srgb(150, 172, 200))
    mat('cush_c', tex=6, col=srgb(214, 160, 140))
    mat('cush_d', tex=6, col=srgb(160, 186, 162))
    mat('throw', tex=5, col=srgb(232, 228, 220), p=(2, 0.015))
    mat('ceramic', col=srgb(246, 245, 242), rough=0.22, f0=0.04, glossy=True)
    mat('ceramic_s', col=srgb(180, 200, 182), rough=0.25, f0=0.04, glossy=True)
    mat('shade', col=srgb(248, 246, 242), rough=0.8)
    mat('bulb', col=(0, 0, 0), emis=(9.0, 8.6, 7.8))
    mat('downl', col=(0, 0, 0), emis=(6.0, 5.9, 5.7))
    mat('led_on', col=(0, 0, 0), emis=(14.0, 13.2, 11.8))
    mat('led_off', col=srgb(236, 236, 232), rough=0.5)
    mat('cardboard', tex=3, col=srgb(200, 170, 130), p=(0.05,))
    mat('dust', col=srgb(196, 194, 190), rough=0.95)
    mat('web', col=srgb(236, 236, 236), rough=0.9)
    mat('waste', col=srgb(232, 234, 238), emis=(0.20, 0.21, 0.23))   # the "wasted space" floor glow (coral)
    mat('flow', col=srgb(170, 206, 240), emis=(0.45, 0.80, 1.30))    # the swing path (cool blue)
    mat('cable_on', col=srgb(120, 180, 240), emis=(1.2, 2.8, 5.2))   # the lever cable glowing when pulled
    mat('cable', col=srgb(170, 176, 186), rough=0.35, metal=1)
    mat('spring', col=srgb(222, 224, 228), rough=0.25, metal=1)
    mat('latch_m', col=srgb(176, 206, 178), rough=0.3, emis=(0.30, 0.42, 0.31))
    mat('pegboard', tex=3, col=srgb(226, 204, 170), p=(0.02,))
    mat('peg_hole', col=srgb(120, 100, 80), rough=0.8)
    mat('lamp_w', col=srgb(244, 244, 242), rough=0.35, f0=0.04, glossy=True)
    mat('leaf', col=srgb(84, 128, 66)); mat('leaf2', col=srgb(104, 150, 80))
    mat('page', col=srgb(244, 240, 228), rough=0.8)
    for nm, c in (('c_red', (214, 92, 80)), ('c_blue', (90, 138, 200)), ('c_yel', (240, 196, 80)), ('c_grn', (110, 170, 120)),
                  ('c_pink', (232, 150, 170)), ('c_wht', (246, 244, 240)), ('c_navy', (60, 74, 110)), ('c_teal', (70, 160, 160)),
                  ('c_lilac', (176, 160, 210)), ('c_coral', (236, 128, 110)), ('c_sage', (150, 178, 152)), ('c_sand', (214, 196, 166))):
        mat(nm, col=srgb(*c), rough=0.55)
    # the monitor's abstract landscape (emission only: no logos, no UI, no text)
    mat('scr_sky', col=(0, 0, 0), emis=(1.30, 1.75, 2.30))
    mat('scr_sun', col=(0, 0, 0), emis=(2.60, 2.30, 1.40))
    mat('scr_hill', col=(0, 0, 0), emis=(0.55, 1.45, 0.80))
    mat('scr_hill2', col=(0, 0, 0), emis=(0.30, 1.00, 0.85))
    mat('scr_lake', col=(0, 0, 0), emis=(0.45, 1.10, 1.80))
    mat('art_a', col=srgb(206, 214, 210)); mat('art_b', col=srgb(214, 206, 196))


def kit_looks():
    if ph is None or not KIT:
        return
    import textures
    ph.texture('floor', 'laminate_floor_02', rot=90, tint=srgb(226, 204, 172), tint_amount=0.75, rough=0.9)
    oak = srgb(220, 194, 158)
    for i, ax in enumerate('xyz'):
        ph.texture(f'oak_{ax}', 'oak_veneer_01', tile=0.9, tint=oak, tint_amount=0.85, grain=i, rough=0.85, normal=0.6)
    for m in ('wall', 'wall_d'):
        ph.texture(m, 'white_plaster_02', tile=1.6, tint=rk.MATS[rk.MATIDX[m]][1:4], detail=0.18, normal=0.3)
    ph.texture('marble', 'marble_01', tile=0.8, tint=srgb(242, 242, 240), tint_amount=0.6, rough=0.6, detail=0.6)
    for m, tex, tile in (('sofa_fab', 'rough_linen', 0.2), ('cush_a', 'rough_linen', 0.2), ('cush_b', 'rough_linen', 0.2),
                         ('cush_c', 'rough_linen', 0.2), ('cush_d', 'knitted_fleece', 0.14), ('throw', 'knitted_fleece', 0.14)):
        ph.texture(m, tex, tile=tile, tint=rk.MATS[rk.MATIDX[m]][1:4], detail=0.5, normal=0.8)
        ph.shade(m, sheen=0.3)
    for m in ('rug', 'rug_den'):
        ph.shade(m, sheen=0.3)
    ph.texture('stud', 'oak_veneer_01', tile=0.5, tint=srgb(232, 210, 172), tint_amount=0.9, grain=2, rough=0.9, normal=0.4)
    ph.texture('pegboard', 'oak_veneer_01', tile=0.6, tint=srgb(226, 204, 170), tint_amount=0.9, grain=0, rough=0.85, normal=0.3)
    for m, kind, pal, seed, tile in (('art_a', 'waves', [(150, 178, 152), (246, 246, 242), (130, 170, 210), (230, 210, 190)], 3, (0.9, 1.1)),
                                     ('art_b', 'geo', 'pastel', 5, (0.6, 0.8))):
        ph.image(m, textures.make_print(kind, seed, pal), tile=tile, rough=0.6)


# ------------------------------------------------------------------------------------------- the shell
def build_shell():
    r = 'room'
    add(r, box(-0.3, -0.3, -0.25, 5.8, 4.6, -0.012), 'subfloor')
    add(r, box(0, 0, -0.012, LW, LD, 0.0), 'floor')
    add(r, box(DX0, DY0, -0.012, DX1, DY1, 0.0), 'floor')
    add(r, box(WX0, OPN[0], -0.012, WX1, OPN[1], 0.0), 'floor')
    add('ground', box(-25, -25, -0.32, 25, 25, -0.27), 'ground')
    add('ceil_l', box(-0.12, -0.12, H, WX1, LD + 0.12, H + 0.12), 'ceiling')
    add('ceil_d', box(WX1, DY0 - 0.12, H, DX1 + 0.12, DY1 + 0.12, H + 0.12), 'ceiling')
    # west wall with the window
    y0, y1, z0, z1 = WIN
    for b in (box(-0.12, -0.12, -0.012, 0, y0, H), box(-0.12, y1, -0.012, 0, LD + 0.12, H),
              box(-0.12, y0, -0.012, 0, y1, z0), box(-0.12, y0, z1, 0, y1, H)):
        add(r, b, 'wall')
    for b in (box(-0.10, y0, z0, -0.02, y0 + 0.05, z1), box(-0.10, y1 - 0.05, z0, -0.02, y1, z1),
              box(-0.10, y0 + 0.05, z1 - 0.05, -0.02, y1 - 0.05, z1), box(-0.10, y0 + 0.05, z0, -0.02, y1 - 0.05, z0 + 0.04),
              box(-0.10, (y0 + y1) / 2 - 0.02, z0 + 0.04, -0.02, (y0 + y1) / 2 + 0.02, z1 - 0.05)):
        add(r, b, 'white_cab')
    add('sill', box(-0.02, y0 - 0.05, z0 - 0.04, 0.16, y1 + 0.05, z0), 'marble')           # stone sill
    add('backdrop', box(-3.2, -6, -3, -3.15, 10, 7), 'backdrop')
    # south and north walls
    add(r, box(-0.12, -0.12, -0.012, WX1, 0, H), 'wall')
    add(r, box(-0.12, LD, -0.012, WX1, LD + 0.12, H), 'wall')
    # the stud wall, split round the x-ray hole and the opening
    hy0, hy1, hz0, hz1 = HOLE
    add(r, box(WX0, -0.12, -0.012, WX1, hy0, H), 'wall')
    add('wall_lo', box(WX0, hy0, -0.012, WX1, hy1, hz0 - 0.004), 'wall')
    add('wall_hi', box(WX0, hy0, hz1 + 0.004, WX1, hy1, H), 'wall')
    add('xr_wall', box(WX0, hy0, hz0, WX1, hy1, hz1), 'wall')
    add('xr_cap', box(WX0, hy0, hz0 - 0.004, WX1, hy1, hz0), 'cutface')
    add('xr_cap', box(WX0, hy0, hz1, WX1, hy1, hz1 + 0.004), 'cutface')
    add(r, box(WX0, OPN[1], -0.012, WX1, LD + 0.12, H), 'wall')
    add(r, box(WX0, OPN[0], 2.31, WX1, OPN[1], H), 'wall')
    for yy in STUDS_Y:                                                                     # studs inside the wall
        add('studs', box(WX0 + 0.012, yy - 0.019, hz0, WX1 - 0.012, yy + 0.019, hz1), 'stud')
    add('studs', box(WX0 + 0.012, hy0, hz0, WX1 - 0.012, hy1, hz0 + 0.03), 'stud')           # cut plates
    add('studs', box(WX0 + 0.012, hy0, hz1 - 0.03, WX1 - 0.012, hy1, hz1), 'stud')
    # the closet's own walls
    add(r, box(WX1, DY0 - 0.12, -0.012, DX1 + 0.12, DY0, H), 'wall_d')
    add(r, box(WX1, DY1, -0.012, DX1 + 0.12, DY1 + 0.12, H), 'wall_d')
    add(r, box(DX1, DY0, -0.012, DX1 + 0.12, DY1, H), 'wall_d')
    # skirting in the living room
    for b in (box(0.0, 0.0, 0, LW, 0.012, 0.07), box(0.0, LD - 0.012, 0, LW, LD, 0.07),
              box(0.0, 0.012, 0, 0.012, y0 - 0.0, 0.07), box(0.0, y1, 0, 0.012, LD - 0.012, 0.07)):
        add(r, b, 'white_cab')
    for i, (xc, yc) in enumerate(((1.0, 1.0), (1.0, 3.2), (2.6, 1.0), (2.6, 3.2))):           # living room downlights
        add('downl', lathe([(0, H - 0.004), (0.045, H - 0.004), (0.045, H - 0.001), (0, H - 0.001)], 20, (xc, yc)), 'downl')
    # wall art on the south wall
    add('art', box(0.55, 0.0, 1.05, 1.45, 0.025, 2.05), 'oak_x')
    add('art', box(0.58, 0.025, 1.08, 1.42, 0.028, 2.02), 'art_a')


def build_blinds():
    y0, y1 = WIN[0] + 0.03, WIN[1] - 0.03
    xb = 0.05
    add('blinds', rbox((xb, (y0 + y1) / 2, WIN[3] - 0.03), (0.05, y1 - y0, 0.045), 0.006, 3), 'slat')
    top, bot = WIN[3] - 0.07, WIN[2] + 0.05
    for i in range(NSL):
        z = top - i * (top - bot) / (NSL - 1)
        a = math.radians(32)
        add('blinds', xform(box(-0.022, y0 + 0.004, -0.0015, 0.022, y1 - 0.004, 0.0015), T(xb, 0, z) @ R('y', a)), 'slat')
    add('blinds', rbox((xb, (y0 + y1) / 2, bot - 0.03), (0.05, y1 - y0 - 0.006, 0.014), 0.005, 3), 'slat')


# ------------------------------------------------------------------------------------------- the bookshelf wall
def carcass(inst, y0, y1, divs=(), boards=SH_Z, xr=None, end1=None):
    """A fixed bookshelf run from y0 to y1: end panels, plinth, bottom, shelves, top, back.
    xr: piece name for the parts that fade in the x-ray (shelves, back, dividers)."""
    inner = xr or inst
    wood(inst, BX0, y0, 0.0, 3.58, y0 + 0.022, H, 'oak')
    wood(end1 or inst, BX0, y1 - 0.022, 0.0, 3.58, y1, H, 'oak')
    add(inst, box(BX0 + 0.02, y0 + 0.022, 0.0, 3.58, y1 - 0.022, 0.10), 'oak_y')
    wood(inst, BX0, y0 + 0.022, 0.10, 3.58, y1 - 0.022, BOT, 'oak')
    wood(inst, BX0, y0 + 0.022, H - 0.025, 3.58, y1 - 0.022, H - 0.001, 'oak')
    add(inner, box(3.58, y0 + 0.022, BOT, WX0, y1 - 0.022, H - 0.025), 'back_w')
    for d in divs:
        wood(inner, BX0, d - 0.011, BOT, 3.58, d + 0.011, H - 0.025, 'oak')
    cuts = [y0 + 0.022] + [v for d in divs for v in (d - 0.011, d + 0.011)] + [y1 - 0.022]
    for z in boards:
        for a, b in zip(cuts[::2], cuts[1::2]):
            wood(inner, BX0, a, z, 3.58, b, z + 0.025, 'oak')
    return cuts


def fill_run(prefix, cuts, rng, decor):
    """Books on every shelf of a run; decor = {(bay, shelf): (kind, ...)} leaves a gap with an object."""
    tops = [BOT] + [z + 0.025 for z in SH_Z]
    for bi, (a, b) in enumerate(zip(cuts[::2], cuts[1::2])):
        for si, zt in enumerate(tops):
            inst = f'{prefix}{bi}_{si}'
            gaps = []
            d = decor.get((bi, si))
            if d:
                ga = a + (b - a) * d[1]
                gaps = [(ga, ga + d[2])]
            shelf_books(inst, a + 0.006, b - 0.006, zt, rng, gaps=gaps, h=(0.19, 0.30) if si < 6 else (0.18, 0.27), pal=BOOKS_PAL)
            if d:
                kind = d[0]
                yc = ga + d[2] / 2
                if kind == 'box':
                    kp.boxed(inst, (BX0 + 0.13, yc, zt), (0.22, d[2] - 0.02, 0.15), print_='geo', palette='pastel', seed=int(rng.integers(99)), yaw=90)
                elif kind == 'vase':
                    add(inst, lathe([(0, zt), (0.05, zt), (0.065, zt + 0.08), (0.04, zt + 0.18), (0.045, zt + 0.21), (0, zt + 0.21)], 20, (BX0 + 0.12, yc)), 'ceramic_s')
                elif kind == 'stack':
                    for k in range(4):
                        c = BOOKS_PAL[int(rng.integers(len(BOOKS_PAL)))]
                        mm = kp.print_mat(f'bkf_{c[0]}_{c[1]}_{c[2]}', 'spine', [c, (250, 246, 236)], k, tile=(0.3, 0.27), rough=0.7)
                        add(inst, box(BX0 + 0.03, yc - 0.10, zt + 0.032 * k, BX0 + 0.24, yc + 0.08, zt + 0.032 * (k + 1) - 0.002), mm)
                elif kind == 'basket':
                    add(inst, rbox((BX0 + 0.13, yc, zt + 0.08), (0.22, d[2] - 0.02, 0.16), 0.02, 3), 'c_sand')
                elif kind == 'bowl':
                    add(inst, lathe([(0, zt), (0.03, zt), (0.08, zt + 0.06), (0.075, zt + 0.065), (0.0, zt + 0.02)], 20, (BX0 + 0.13, yc)), 'ceramic')


def build_bookshelf(rng):
    # south run (its insides fade in the x-ray), north run
    cs = carcass('xr_srf', *SR, divs=((SR[0] + SR[1]) / 2,), xr='xr_sr', end1='xl_srend')
    fill_run('xr_bk', cs, rng, {(0, 2): ('vase', 0.30, 0.16), (1, 4): ('box', 0.55, 0.22), (0, 5): ('stack', 0.45, 0.24),
                                (1, 1): ('basket', 0.10, 0.30), (0, 6): ('bowl', 0.6, 0.18)})
    cn = carcass('nr', *NR)
    fill_run('nr_bk', cn, rng, {(0, 1): ('box', 0.62, 0.24), (0, 3): ('vase', 0.18, 0.15), (0, 5): ('basket', 0.40, 0.30),
                                (0, 6): ('stack', 0.2, 0.24)})
    # header over the door: bottom board, top, back, the front panel (fades for the latch x-ray), strike box
    y0, y1 = SR[1], NR[0]
    wood('hdr', BX0, y0, 2.262, 3.58, y1, 2.287, 'oak')
    add('hdr', box(3.58, y0, 2.287, WX0, y1, H - 0.025), 'back_w')
    wood('hdr', BX0, y0, H - 0.025, 3.58, y1, H - 0.001, 'oak')
    wood('xl_hdr', BX0, y0, 2.287, BX0 + 0.022, y1, 2.38, 'oak')                      # the lip hiding the bolt
    wood('hdr', BX0, y0, 2.38, 3.58, y1, 2.405, 'oak')                                # a shelf line that matches the runs
    shelf_books('hdr_bk', y0 + 0.006, y1 - 0.006, 2.405, rng, h=(0.19, 0.25), gaps=[(2.20, 2.42)])
    kp.boxed('hdr_bk', (BX0 + 0.13, 2.31, 2.405), (0.22, 0.20, 0.16), print_='waves', palette='fresh', seed=44, yaw=90)
    add('hdr', box(BOLT[0] - 0.035, BOLT[1] - 0.022, 2.287, BOLT[0] + 0.035, BOLT[1] + 0.035, 2.345), 'steel')   # strike box
    add('hdr', box(PIV[0] - 0.03, PIV[1] - 0.03, 2.255, PIV[0] + 0.03, PIV[1] + 0.03, 2.262), 'steel')          # top pivot plate


def build_old(rng):
    """Before: a plain closet door in the stud wall, its lining, and closet junk."""
    add('old_door', box(3.640, OPN[0] + 0.062, 0.008, 3.680, OPN[1] - 0.062, 2.243), 'white_cab')
    add('old_door', ellipsoid((3.625, 2.86, 1.02), (0.016, 0.026, 0.026), 10), 'alu')
    add('old_door', tube([(3.640, 2.86, 1.02), (3.628, 2.86, 1.02)], 0.008, 8), 'alu')
    for b in (box(WX0, OPN[0], 0.0, WX1, OPN[0] + 0.06, 2.31), box(WX0, OPN[1] - 0.06, 0.0, WX1, OPN[1], 2.31),
              box(WX0, OPN[0] + 0.06, 2.245, WX1, OPN[1] - 0.06, 2.31)):
        add('old_lining', b, 'white_cab')
    add('old_lining', box(3.56, OPN[0] + 0.02, 0.0, WX0, OPN[0] + 0.07, 2.32), 'white_cab')      # architrave
    add('old_lining', box(3.56, OPN[1] - 0.07, 0.0, WX0, OPN[1] - 0.02, 2.32), 'white_cab')
    # junk in the empty closet
    for i, (x, y, w, d, h, yaw) in enumerate(((4.25, 1.05, 0.46, 0.38, 0.34, 8), (4.30, 1.06, 0.36, 0.30, 0.26, -6),
                                               (5.05, 3.30, 0.50, 0.40, 0.42, 12), (4.95, 0.75, 0.40, 0.32, 0.30, 25))):
        z = 0.34 if i == 1 else 0.0
        add(f'junk{i}', xform(rbox((0, 0, z + h / 2), (w, d, h), 0.008, 2), T(x, y, 0) @ R('z', math.radians(yaw))), 'cardboard')
        add(f'junk{i}', xform(box(-w / 2 - 0.001, -0.025, z + h - 0.002, w / 2 + 0.001, 0.025, z + h + 0.001), T(x, y, 0) @ R('z', math.radians(yaw))), 'c_sand')
    add('junk4', tube([(5.30, 2.40, 0.02), (5.33, 2.46, 1.30)], 0.012, 8), 'oak_z')                # a broom
    add('junk4', xform(rbox((0, 0, 0.06), (0.06, 0.26, 0.12), 0.01, 2), T(5.30, 2.40, 0)), 'dust')
    add('junk5', grid_tris(np.array([[[DX1 - 0.002, DY1 - 0.30 + 0.30 * v, H - 0.30 + 0.30 * u * (1 - v) ** 0.5] for v in np.linspace(0, 1, 6)]
                                     for u in np.linspace(0, 1, 6)])), 'web')
    # the "wasted space" floor glow
    add('waste', box(3.80, 0.48, 0.001, 5.32, 3.62, 0.004), 'waste')


def build_frame():
    """The steel frame: two posts in the stud opening, a head, a floor plate, bolts; the floor pivot."""
    add('sf_post_s', box(WX0, OPN[0], 0.0, WX1, 1.92, 2.31), 'steel')
    add('sf_post_n', box(WX0, 2.88, 0.0, WX1, OPN[1], 2.31), 'steel')
    add('sf_head', box(WX0, OPN[0] + 0.06, 2.25, WX1, OPN[1] - 0.06, 2.31), 'steel')
    add('sf_head', box(BX0, SR[1], 2.250, WX0, NR[0], 2.262), 'steel')
    add('sf_plate', box(BX0, SR[1], 0.0, WX1, NR[0], 0.006), 'steel')
    k = 0
    for yy, sg in ((1.92, 1), (2.88, -1)):
        for z in (0.30, 0.90, 1.50, 2.05):
            c = (3.66, yy + sg * 0.004, z)
            add(f'sf_bolt{k}', xform(lathe([(0, 0), (0.014, 0), (0.014, 0.008), (0, 0.008)], 6, (0, 0)),
                                     T(*c) @ R('x', -sg * math.pi / 2)), 'steel_m')
            k += 1
    # the floor pivot: base plate, bearing cup, pin
    px, py = PIV
    add('piv', box(px - 0.07, py - 0.07, 0.006, px + 0.07, py + 0.07, 0.014), 'steel_m')
    disc('piv', (px, py), 0.034, 0.014, 0.034, 'steel_m')
    add('piv', tube([(px, py, 0.034), (px, py, 0.050)], 0.010, 12), 'steel_m')
    for dx, dy in ((-0.05, -0.05), (0.05, -0.05), (-0.05, 0.05), (0.05, 0.05)):
        add('piv_scr', lathe([(0, 0.014), (0.008, 0.014), (0.008, 0.018), (0, 0.019)], 8, (px + dx, py + dy)), 'steel_m')
    # the blue swing path on the floor (line 4)
    ang = np.radians(np.linspace(0, OPEN_A, 24))
    pts = []
    for a in ang:
        d = np.array([math.sin(a), -math.cos(a)])            # long side direction rotated by a (counterclockwise from -y)
        pts.append((px + 0.93 * d[0], py + 0.93 * d[1], 0.008))
    add('flow', tube(pts, 0.010, 8), 'flow')
    for a in (ang[-1],):
        d = np.array([math.sin(a), -math.cos(a)]); tng = np.array([math.cos(a), math.sin(a)])
        tip = np.array([px, py]) + 0.93 * d
        add('flow', tube([(*(tip - 0.07 * tng + 0.04 * d), 0.008), (*tip, 0.008), (*(tip - 0.07 * tng - 0.04 * d), 0.008)], 0.010, 8), 'flow')


DOOR_PARTS = []          # every piece that rides the door
BAYS = []                # (z0, z1) of the door's bays


def build_door(rng):
    x0, x1 = DOOR_X
    y0, y1 = DOOR_Y
    z0, z1 = DOOR_Z
    sk = 'dr_frame'
    wood(sk, x0, y1 - 0.022, z0, x1, y1, z1, 'oak')                          # pivot-side stile
    wood('dr_stile', x0, y0, z0, x1, y0 + 0.040, z1, 'oak')                 # free stile (hollow look: the cable runs in it)
    wood(sk, x0, y0 + 0.040, z1 - 0.022, x1, y1 - 0.022, z1, 'oak')          # top rail
    add(sk, box(x0 + 0.02, y0 + 0.040, z0, x1, y1 - 0.022, 0.10), 'oak_y')  # plinth
    wood(sk, x0, y0 + 0.040, 0.10, x1, y1 - 0.022, BOT, 'oak')
    add('dr_back', box(3.573, y0 + 0.040, BOT, x1, y1 - 0.022, z1 - 0.022), 'back_w')
    tops = [BOT]
    for k, z in enumerate(SH_Z[:5]):
        wood(f'dr_sh{k}', x0, y0 + 0.040, z, 3.573, y1 - 0.022, z + 0.025, 'oak')
        tops.append(z + 0.025)
    BAYS.extend([(tops[i], (SH_Z + (z1 - 0.022,))[i] if i < 5 else z1 - 0.022) for i in range(6)])
    # books per bay (bay 4 holds the lever book at its free end)
    for bi, (za, zb) in enumerate(BAYS):
        inst = f'dr_bk{bi}'
        ya = y0 + 0.046 if bi != 4 else LEVER['y1'] + 0.004
        hh = (0.19, min(0.30, zb - za - 0.03))
        gaps = [(2.38, 2.60)] if bi == 2 else ([(2.55, 2.76)] if bi == 0 else [])
        shelf_books(inst, ya, y1 - 0.028, za, rng, gaps=gaps, h=hh, pal=BOOKS_PAL)
        if bi == 2:
            add(inst, lathe([(0, za), (0.05, za), (0.065, za + 0.08), (0.04, za + 0.18), (0.045, za + 0.21), (0, za + 0.21)], 20, (BX0 + 0.12, 2.49)), 'ceramic')
        if bi == 0:
            kp.boxed(inst, (BX0 + 0.13, 2.655, za), (0.22, 0.19, 0.17), print_='check', palette='fresh', seed=41, yaw=90)
    # the lever book: tilts about its bottom front edge
    lv = LEVER
    mm = kp.print_mat('bk_lever', 'spine', [(150, 178, 152), (250, 246, 236)], 2, tile=(0.3, 0.27), rough=0.7)
    add('dr_lever', box(BX0 + 0.012, lv['y0'], lv['z'], BX0 + 0.012 + lv['depth'], lv['y1'], lv['z'] + lv['h']), mm)
    add('dr_lever', box(BX0 + 0.016, lv['y0'] + 0.002, lv['z'] + lv['h'] + 0.0004, BX0 + 0.012 + lv['depth'] - 0.002, lv['y1'] - 0.002,
                        lv['z'] + lv['h'] + 0.0012), 'page')
    # the latch: cable (lever -> pulley in the stile -> up the stile -> the bolt), spring, bolt
    cx = BX0 + 0.012 + lv['depth'] + 0.006
    zc = lv['z'] + lv['h'] - 0.03
    path = [(cx, lv['y0'] + 0.012, zc), (cx, 1.872, zc), (cx, 1.872, z1 - 0.06), (BOLT[0] + 0.03, 1.872, z1 - 0.05),
            (BOLT[0], BOLT[1], z1 - 0.05)]
    add('dr_cable', tube(path, 0.0065, 8, caps=True), 'cable')
    add('dr_cable_on', tube(path, 0.0110, 8, caps=True), 'cable_on')
    disc('dr_pulley', (0, 0), 0.016, -0.004, 0.004, 'steel_m')
    rk.INST['dr_pulley'] = [(xform((P, N), T(cx, 1.872, zc) @ R('y', math.pi / 2))[0].astype(np.float32),
                             xform((P, N), T(cx, 1.872, zc) @ R('y', math.pi / 2))[1].astype(np.float32), mi)
                            for P, N, mi in rk.INST['dr_pulley']]
    coil = [(BOLT[0] + 0.016 * math.cos(a), BOLT[1] + 0.016 * math.sin(a), z1 - 0.045 + 0.05 * a / (2 * math.pi * 6))
            for a in np.linspace(0, 2 * math.pi * 6, 90)]
    add('dr_spring', tube(coil, 0.0026, 5, caps=False), 'latch_m')
    add('dr_bolt', tube([(BOLT[0], BOLT[1], z1 - 0.05), (BOLT[0], BOLT[1], z1 + 0.075)], 0.011, 14), 'latch_m')
    DOOR_PARTS.extend(['dr_frame', 'dr_stile', 'dr_back'] + [f'dr_sh{k}' for k in range(5)] + [f'dr_bk{k}' for k in range(6)]
                      + ['dr_lever', 'dr_cable', 'dr_cable_on', 'dr_pulley', 'dr_spring', 'dr_bolt'])


# ------------------------------------------------------------------------------------------- the den
TALL_FILL = []           # cubby pieces in fill order
DEN_SHELVES = []         # shelf-fill pieces in order


def build_den(rng):
    # rug, pouf, basket of blankets, floor lamp (south end)
    add('d_rug', rbox((4.56, 1.95, 0.006), (1.30, 2.60, 0.012), 0.005, 3), 'rug_den')
    prof = [(0.0, 0.01), (0.24, 0.015), (0.27, 0.10), (0.27, 0.30), (0.24, 0.40), (0.0, 0.41)]
    add('d_pouf', lathe(prof, 32, (4.35, 0.95)), 'cush_c')
    add('d_bask', lathe([(0, 0), (0.17, 0), (0.20, 0.30), (0.19, 0.31), (0.16, 0.02), (0, 0.02)], 24, (5.08, 0.78)), 'c_sand')
    for k, c in enumerate(((150, 172, 200), (236, 234, 228), (214, 160, 140))):
        add('d_bask', xform(rbox((0, 0, 0.0), (0.26, 0.10, 0.20), 0.04, 4), T(5.08 - 0.07 + 0.07 * k, 0.78, 0.26) @ R('x', 0.2 * (k - 1))), ('cush_b', 'cush_a', 'cush_c')[k])
    add('d_lamp', lathe([(0, 0), (0.14, 0), (0.14, 0.02), (0, 0.025)], 24, (5.20, 1.25)), 'lamp_w')
    add('d_lamp', tube([(5.20, 1.25, 0.02), (5.20, 1.25, 1.42)], 0.012, 10), 'lamp_w')
    add('d_lamp', lathe([(0.0, 1.38), (0.17, 1.38), (0.13, 1.62), (0.0, 1.62)], 28, (5.20, 1.25)), 'shade')
    add('d_lamp_on', ellipsoid((5.20, 1.25, 1.47), (0.05, 0.05, 0.05), 10), 'bulb')
    # the reading nook: bench with two drawers (facing west), seat cushion, back cushions, shelves above
    x0, x1, y0, y1 = NOOK
    nk = 'd_nook'
    for b in (box(x0, y0, 0.0, x1, y0 + 0.02, 0.42), box(x0, y1 - 0.02, 0.0, x1, y1, 0.42), box(x0, (y0 + y1) / 2 - 0.01, 0.0, x1, (y0 + y1) / 2 + 0.01, 0.42),
              box(x0 + 0.02, y0, 0.0, x1, y1, 0.05), box(x1 - 0.02, y0, 0.05, x1, y1, 0.40)):
        add(nk, b, 'white_cab')
    wood(nk, x0, y0, 0.40, x1, y1, 0.42, 'oak')
    cushion('d_seat', x0 + 0.01, y0 + 0.01, 0.42, x1 - 0.01, y1 - 0.01, 0.52, 'cush_a', 0.035)
    pillow('d_bc0', (x1 - 0.10, y0 + 0.42, 0.75), (0.62, 0.16, 0.42), 0.0, 'cush_b', yaw=math.pi / 2)
    pillow('d_bc1', (x1 - 0.10, y1 - 0.42, 0.75), (0.62, 0.16, 0.42), 0.0, 'cush_d', yaw=math.pi / 2)
    pillow('d_bc2', (x1 - 0.22, (y0 + y1) / 2, 0.66), (0.40, 0.13, 0.34), -0.25, 'cush_c', yaw=math.pi / 2 + 0.2)
    add('d_throw', rbox((x0 + 0.22, y1 - 0.26, 0.545), (0.40, 0.34, 0.05), 0.02, 3), 'throw')
    ym = (y0 + y1) / 2
    for di, (ya, yb) in enumerate(((y0 + 0.02, ym - 0.01), (ym + 0.01, y1 - 0.02))):
        nm = f'd_drw{di}'
        add(nm, box(x0 - 0.002, ya + 0.004, 0.055, x0 + 0.018, yb - 0.004, 0.395), 'white_cab')
        add(nm, box(x0 - 0.012, (ya + yb) / 2 - 0.10, 0.31, x0 - 0.002, (ya + yb) / 2 + 0.10, 0.32), 'oak_y')
        add(nm, box(x0 + 0.018, ya + 0.02, 0.06, x1 - 0.06, yb - 0.02, 0.072), 'white_in')
        for b in (box(x0 + 0.018, ya + 0.02, 0.072, x1 - 0.06, ya + 0.032, 0.33), box(x0 + 0.018, yb - 0.032, 0.072, x1 - 0.06, yb - 0.02, 0.33),
                  box(x1 - 0.072, ya + 0.032, 0.072, x1 - 0.06, yb - 0.032, 0.33)):
            add(nm, b, 'white_in')
        # contents: folded blankets (drawer 0), board games and boxes (drawer 1)
        if di == 0:
            kp.folded(f'd_drw{di}_c', x0 + 0.17, (ya + yb) / 2 - 0.17, 0.072, (0.26, 0.30, 0.055), [(150, 172, 200), (214, 160, 140), (236, 234, 228), (160, 186, 162), (232, 196, 96)], 5, rng, axis='y')
            kp.folded(f'd_drw{di}_c', x0 + 0.17, (ya + yb) / 2 + 0.17, 0.072, (0.26, 0.30, 0.055), [(232, 196, 96), (176, 160, 210), (246, 244, 240), (90, 138, 200), (214, 92, 80)], 5, rng, axis='y')
        else:
            for k in range(3):
                kp.boxed(f'd_drw{di}_c', (x0 + 0.20, ya + 0.08 + 0.23 * k, 0.072), (0.30, 0.20, 0.11 + 0.03 * (k % 2)), print_=('geo', 'dots', 'check')[k],
                         palette=('kids', 'berry', 'fresh')[k], seed=50 + k, yaw=90)
                kp.boxed(f'd_drw{di}_c', (x0 + 0.20, ya + 0.08 + 0.23 * k, 0.072 + 0.15), (0.28, 0.18, 0.08), print_=('waves', 'stripes', 'confetti')[k],
                         palette=('pastel', 'snack', 'kids')[k], seed=60 + k, yaw=90)
    # shelves above the nook on the east wall
    for k, z in enumerate((1.50, 1.88, 2.26)):
        nm = f'd_nsh{k}'
        wood(nm, 5.10, y0, z, x1, y1, z + 0.025, 'oak')
        DEN_SHELVES.append(nm)
        nb = f'd_nbk{k}'
        yy = y0 + 0.02
        while yy < y1 - 0.06:
            if k == 1 and abs(yy - 1.70) < 0.03:
                add(nb, rbox((5.25, 1.84, z + 0.025 + 0.09), (0.26, 0.30, 0.18), 0.02, 3), 'c_sand'); yy = 2.0; continue
            if k == 2 and abs(yy - 2.30) < 0.03:
                kp.boxed(nb, (5.25, 2.45, z + 0.025), (0.24, 0.26, 0.20), print_='dots', palette='pastel', seed=71, yaw=90); yy = 2.60; continue
            th = float(rng.uniform(0.02, 0.04))
            c = BOOKS_PAL[int(rng.integers(len(BOOKS_PAL)))]
            mm = kp.print_mat(f'bkd_{c[0]}_{c[1]}_{c[2]}', 'spine', [c, (250, 246, 236) if sum(c) < 450 else (60, 62, 70)], int(rng.integers(3)), tile=(0.3, 0.27), rough=0.7)
            hh = float(rng.uniform(0.19, 0.30))
            add(nb, box(5.14, yy, z + 0.025, 5.38, yy + th, z + 0.025 + hh), mm)
            yy += th + 0.002
        DEN_SHELVES.append(nb)
    # the desk on the north wall, a drawer, the monitor, a stool
    x0, x1, y0, y1, zt = DESK
    dk = 'd_desk'
    wood(dk, x0, y0, zt - 0.03, x1, y1, zt, 'oak')
    add(dk, box(x0, y0 + 0.03, 0.0, x0 + 0.022, y1, zt - 0.03), 'white_cab')
    add(dk, box(x1 - 0.45, y0 + 0.03, 0.0, x1, y1, zt - 0.03), 'white_cab')                      # a drawer pedestal
    for k, (za, zb) in enumerate(((0.04, 0.30), (0.32, 0.52), (0.54, zt - 0.04))):
        add(f'd_dd{k}', box(x1 - 0.44, y0 + 0.012, za, x1 - 0.01, y0 + 0.032, zb), 'white_cab')
        add(f'd_dd{k}', box(x1 - 0.30, y0 + 0.004, zb - 0.05, x1 - 0.15, y0 + 0.012, zb - 0.04), 'oak_x')
    mc, mw = (x0 + x1) / 2 - 0.12, 0.58
    mn = 'd_mon'
    add(mn, box(mc - mw / 2, y1 - 0.20, zt + 0.10, mc + mw / 2, y1 - 0.175, zt + 0.44), 'blackm')
    add(mn, box(mc - 0.03, y1 - 0.17, zt, mc + 0.03, y1 - 0.12, zt + 0.20), 'blackm')
    add(mn, rbox((mc, y1 - 0.16, zt + 0.006), (0.22, 0.16, 0.012), 0.004, 3), 'blackm')
    sc, ys = 'd_scr', y1 - 0.2015
    xa, xb, za, zb = mc - mw / 2 + 0.014, mc + mw / 2 - 0.014, zt + 0.114, zt + 0.426
    add(sc, box(xa, ys - 0.0012, za, xb, ys, zb), 'scr_sky')
    add(sc, box(xa, ys - 0.0024, za, xb, ys - 0.0012, za + 0.07), 'scr_lake')
    for i, (a, b, hgt, m) in enumerate(((0.0, 0.45, 0.16, 'scr_hill'), (0.30, 1.0, 0.20, 'scr_hill2'))):
        pts = [(xa + (xb - xa) * a + (xb - xa) * (b - a) * u, za + 0.06 + hgt * math.sin(math.pi * u) ** 1.3) for u in np.linspace(0, 1, 12)]
        for (p0, q0), (p1, q1) in zip(pts[:-1], pts[1:]):
            V = np.array([[[p0, ys - 0.0026 - 0.0003 * i, za + 0.05], [p0, ys - 0.0026 - 0.0003 * i, q0]], [[p1, ys - 0.0026 - 0.0003 * i, za + 0.05], [p1, ys - 0.0026 - 0.0003 * i, q1]]])
            add(sc, grid_tris(V), m)
    add(sc, xform(lathe([(0, 0), (0.035, 0), (0.035, 0.001), (0, 0.001)], 18, (0, 0)), T(xb - 0.10, ys - 0.0032, zb - 0.08) @ R('x', math.pi / 2)), 'scr_sun')
    # keyboard and a mug
    add('d_kb', rbox((mc, y0 + 0.16, zt + 0.008), (0.36, 0.12, 0.014), 0.004, 3), 'c_wht')
    add('d_mug', lathe([(0, zt), (0.04, zt), (0.042, zt + 0.10), (0.038, zt + 0.10), (0.036, zt + 0.012), (0, zt + 0.012)], 18, (x0 + 0.12, y0 + 0.16)), 'ceramic_s')
    # stool in front of the desk
    sx, sy = 4.95, 2.98
    wood('d_stool', sx - 0.18, sy - 0.18, 0.44, sx + 0.18, sy + 0.18, 0.47, 'oak')
    for dx in (-0.14, 0.14):
        for dy in (-0.14, 0.14):
            add('d_stool', tube([(sx + dx, sy + dy, 0.0), (sx + dx * 0.9, sy + dy * 0.9, 0.44)], 0.015, 8), 'oak_z')
    cushion('d_stool', sx - 0.16, sy - 0.16, 0.47, sx + 0.16, sy + 0.16, 0.51, 'cush_b', 0.02)
    # pegboard above the desk, with things on it
    pb = 'd_peg'
    add(pb, box(x0 + 0.02, y1 - 0.018, 1.02, x1 - 0.02, y1 - 0.002, 1.82), 'pegboard')
    for i in range(14):
        for j in range(13):
            add(pb, box(x0 + 0.07 + 0.054 * i - 0.004, y1 - 0.0184, 1.07 + 0.056 * j - 0.004, x0 + 0.07 + 0.054 * i + 0.004, y1 - 0.0180, 1.07 + 0.056 * j + 0.004), 'peg_hole')
    items = []
    for k, (cx, cz, kind) in enumerate(((4.72, 1.62, 'phones'), (4.95, 1.25, 'shelf'), (5.18, 1.58, 'bag'), (5.25, 1.20, 'mugs'), (4.70, 1.18, 'hooks'))):
        nm = f'd_pg{k}'
        items.append(nm)
        yb = y1 - 0.02
        if kind == 'phones':
            arc = [(cx + 0.09 * math.cos(a), yb - 0.05, cz + 0.10 * math.sin(a)) for a in np.linspace(0.15, math.pi - 0.15, 12)]
            add(nm, tube(arc, 0.012, 10), 'c_wht')
            for sg in (-1, 1):
                add(nm, xform(lathe(rprof(0.045, -0.018, 0.018, 0.012, 3), 20, (0, 0)), T(cx + sg * 0.09, yb - 0.05, cz - 0.03) @ R('y', math.pi / 2)), 'c_sage')
            add(nm, tube([(cx, yb, cz + 0.10), (cx, yb - 0.06, cz + 0.11)], 0.004, 6), 'steel_m')
        elif kind == 'shelf':
            wood(nm, cx - 0.16, yb - 0.12, cz, cx + 0.16, yb, cz + 0.018, 'oak')
            for q, fill in enumerate(('candy', 'lentils', 'pasta')):
                kp.jar(nm, (cx - 0.10 + 0.10 * q, yb - 0.06, cz + 0.018), 0.032, 0.11, fill)
        elif kind == 'bag':
            add(nm, rbox((cx, yb - 0.04, cz - 0.10), (0.20, 0.07, 0.22), 0.03, 4), 'cush_c')
            add(nm, tube([(cx - 0.06, yb - 0.04, cz + 0.01), (cx, yb - 0.01, cz + 0.08), (cx + 0.06, yb - 0.04, cz + 0.01)], 0.006, 8), 'cush_c')
        elif kind == 'mugs':
            for q, m in enumerate(('c_coral', 'c_blue', 'c_yel')):
                add(nm, lathe([(0, cz), (0.022, cz), (0.024, cz + 0.10), (0.0, cz + 0.10)], 14, (cx - 0.06 + 0.06 * q, yb - 0.04)), m)
            wood(nm, cx - 0.10, yb - 0.08, cz - 0.015, cx + 0.10, yb, cz, 'oak')
        else:
            for q, m in enumerate(('c_teal', 'c_pink', 'c_yel')):
                add(nm, tube([(cx - 0.05 + 0.05 * q, yb, cz + 0.10), (cx - 0.05 + 0.05 * q, yb - 0.04, cz + 0.08)], 0.004, 6), 'steel_m')
                add(nm, rbox((cx - 0.05 + 0.05 * q, yb - 0.035, cz), (0.03, 0.025, 0.14), 0.01, 3), m)
    DEN_SHELVES.extend([])
    # shelves above the pegboard
    for k, z in enumerate((1.95, 2.32)):
        nm = f'd_dsh{k}'
        wood(nm, x0, y1 - 0.30, z, x1, y1, z + 0.025, 'oak')
        DEN_SHELVES.append(nm)
        nb = f'd_dbk{k}'
        xx = x0 + 0.02
        while xx < x1 - 0.05:
            if k == 0 and abs(xx - 4.95) < 0.03:
                kp.boxed(nb, (5.06, y1 - 0.15, z + 0.025), (0.22, 0.24, 0.18), print_='geo', palette='berry', seed=81, yaw=0); xx = 5.18; continue
            if k == 1 and abs(xx - 4.75) < 0.03:
                add(nb, rbox((4.86, y1 - 0.15, z + 0.025 + 0.08), (0.24, 0.22, 0.16), 0.02, 3), 'c_sand'); xx = 4.99; continue
            th = float(rng.uniform(0.02, 0.04))
            c = BOOKS_PAL[int(rng.integers(len(BOOKS_PAL)))]
            mm = kp.print_mat(f'bkd_{c[0]}_{c[1]}_{c[2]}', 'spine', [c, (250, 246, 236) if sum(c) < 450 else (60, 62, 70)], int(rng.integers(3)), tile=(0.3, 0.27), rough=0.7)
            hh = float(rng.uniform(0.19, 0.30))
            add(nb, box(xx, y1 - 0.27, z + 0.025, xx + th, y1 - 0.03, z + 0.025 + hh), mm)
            xx += th + 0.002
        DEN_SHELVES.append(nb)
    # the tall cubby unit in the north-west corner (faces south)
    x0, x1, y0, y1 = TALL
    tu = 'd_tall'
    cols_x = (x0, x0 + 0.26, x0 + 0.52, x1 - 0.02)
    for xv in cols_x:
        add(tu, box(xv, y0, 0.0, xv + 0.02, y1, H - 0.03), 'white_cab')
    rows = (0.0, 0.40, 0.80, 1.20, 1.60, 2.00, 2.38, H - 0.05)
    for z in rows:
        add(tu, box(x0 + 0.02, y0, z, x1 - 0.02, y1, z + 0.02), 'white_cab')
    add(tu, box(x0 + 0.02, y1 - 0.01, 0.02, x1 - 0.02, y1, H - 0.05), 'white_in')
    fills = []
    for ri in range(len(rows) - 1):
        for ci in range(3):
            xa, xb = cols_x[ci] + 0.02, cols_x[ci + 1]
            za = rows[ri] + 0.02
            nm = f'd_cb{ri}_{ci}'
            kind = (ri * 3 + ci * 2) % 5
            xc = (xa + xb) / 2
            if kind == 0:
                kp.boxed(nm, (xc, y0 + 0.18, za), (xb - xa - 0.03, 0.32, 0.30), print_=('geo', 'dots', 'check', 'waves')[(ri + ci) % 4],
                         palette=('kids', 'pastel', 'berry', 'fresh')[(ri + 2 * ci) % 4], seed=100 + ri * 3 + ci)
            elif kind == 1:
                kp.folded(nm, xc, y0 + 0.19, za, (xb - xa - 0.04, 0.30, 0.055), [(150, 172, 200), (214, 160, 140), (236, 234, 228), (176, 160, 210), (160, 186, 162)], 5, rng, axis='x')
            elif kind == 2:
                for q in range(3):
                    kp.boxed(nm, (xc, y0 + 0.18, za + q * 0.075), (xb - xa - 0.03, 0.30, 0.07), print_=('stripes', 'confetti', 'geo')[q],
                             palette=('snack', 'kids', 'fresh')[(q + ri) % 3], seed=120 + 3 * ri + q)
            elif kind == 3:
                xx = xa + 0.01
                while xx < xb - 0.04:
                    th = float(rng.uniform(0.02, 0.035))
                    c = BOOKS_PAL[int(rng.integers(len(BOOKS_PAL)))]
                    mm = kp.print_mat(f'bkd_{c[0]}_{c[1]}_{c[2]}', 'spine', [c, (250, 246, 236) if sum(c) < 450 else (60, 62, 70)], int(rng.integers(3)), tile=(0.3, 0.27), rough=0.7)
                    add(nm, box(xx, y0 + 0.04, za, xx + th, y0 + 0.30, za + float(rng.uniform(0.22, 0.34))), mm)
                    xx += th + 0.002
            else:
                add(nm, rbox((xc, y0 + 0.19, za + 0.13), (xb - xa - 0.04, 0.32, 0.26), 0.02, 3), ('c_sand', 'cush_b', 'c_sage')[(ri + ci) % 3])
            fills.append(nm)
    TALL_FILL.extend(fills)
    # LED cove strips (east and north walls, under the ceiling)
    add('d_led_off', box(DX1 - 0.03, DY0 + 0.1, H - 0.07, DX1 - 0.01, DY1 - 0.05, H - 0.05), 'led_off')
    add('d_led_off', box(DX0 + 0.82, DY1 - 0.03, H - 0.07, DX1 - 0.05, DY1 - 0.01, H - 0.05), 'led_off')
    add('d_led_on', box(DX1 - 0.032, DY0 + 0.1, H - 0.072, DX1 - 0.028, DY1 - 0.05, H - 0.048), 'led_on')
    add('d_led_on', box(DX0 + 0.82, DY1 - 0.032, H - 0.072, DX1 - 0.05, DY1 - 0.028, H - 0.048), 'led_on')
    add('d_led_on', box(5.11, NOOK[2] + 0.02, 1.488, 5.39, NOOK[2] + 0.024, 1.50), 'led_on')      # under the low nook shelf
    add('d_led_on', box(5.11, NOOK[2] + 0.02, 1.488, 5.114, NOOK[3] - 0.02, 1.497), 'led_on')
    add('d_ceil_l', lathe([(0, H - 0.004), (0.12, H - 0.004), (0.12, H - 0.001), (0, H - 0.001)], 24, (4.56, 2.05)), 'downl')


def build_living(rng):
    # the sofa (sage), facing east toward the bookshelf
    x0, x1, y0, y1 = SOFA
    s = 'sofa'
    add(s, rbox(((x0 + x1) / 2, (y0 + y1) / 2, 0.27), (x1 - x0, y1 - y0, 0.26), 0.05, 4), 'sofa_fab')
    add(s, rbox((x0 + 0.10, (y0 + y1) / 2, 0.58), (0.20, y1 - y0, 0.56), 0.07, 4), 'sofa_fab')
    for yy in (y0 + 0.08, y1 - 0.08):
        add(s, rbox(((x0 + x1) / 2, yy, 0.52), (x1 - x0, 0.17, 0.30), 0.07, 4), 'sofa_fab')
    for xx in (x0 + 0.08, x1 - 0.08):
        for yy in (y0 + 0.10, y1 - 0.10):
            add(s, tube([(xx, yy, 0.0), (xx, yy, 0.15)], 0.02, 8), 'sofa_leg')
    for k, yy in enumerate((y0 + 0.50, (y0 + y1) / 2, y1 - 0.50)):
        add(s, rbox((x0 + 0.52, yy, 0.47), (0.56, 0.62, 0.17), 0.07, 4), 'sofa_fab')
    pillow('cush1', (x0 + 0.30, y0 + 0.42, 0.68), (0.46, 0.14, 0.42), 0.18, 'cush_a', yaw=math.pi / 2 + 0.25)
    pillow('cush2', (x0 + 0.30, y1 - 0.42, 0.68), (0.46, 0.14, 0.42), 0.18, 'cush_b', yaw=math.pi / 2 - 0.2)
    pillow('cush3', (x0 + 0.28, (y0 + y1) / 2 + 0.05, 0.66), (0.38, 0.12, 0.36), 0.22, 'cush_c', yaw=math.pi / 2)
    add('throw', rbox((x0 + 0.55, y1 - 0.30, 0.58), (0.50, 0.40, 0.04), 0.02, 3), 'throw')
    # rug and the round marble coffee table
    add('rug', rbox((2.05, 2.30, 0.006), (2.05, 2.50, 0.012), 0.005, 3), 'rug')
    cx, cy, rr = COFFEE
    add('coffee', lathe([(0, 0.40), (rr, 0.40), (rr, 0.37), (0, 0.37)], 48, (cx, cy)), 'marble')
    add('coffee', lathe([(0, 0.0), (0.16, 0.0), (0.16, 0.02), (0.06, 0.05), (0.06, 0.37), (0, 0.37)], 28, (cx, cy)), 'oak_z')
    add('coffee', lathe([(0, 0.40), (0.12, 0.40), (0.12, 0.42), (0, 0.42)], 24, (cx - 0.12, cy - 0.10)), 'oak_z')
    for k in range(3):
        c = BOOKS_PAL[(k * 5) % len(BOOKS_PAL)]
        mm = kp.print_mat(f'bkf_{c[0]}_{c[1]}_{c[2]}', 'spine', [c, (250, 246, 236)], k, tile=(0.3, 0.27), rough=0.7)
        add('coffee', xform(box(-0.12, -0.09, 0.0, 0.12, 0.09, 0.026), T(cx + 0.16, cy + 0.12, 0.40 + 0.028 * k) @ R('z', 0.2 * k)), mm)
    # side table + lamp (south of the sofa), floor lamp (north)
    add('side', lathe([(0, 0.0), (0.14, 0.0), (0.14, 0.02), (0.03, 0.03), (0.03, 0.50), (0.22, 0.50), (0.22, 0.53), (0, 0.53)], 28, (0.62, 0.80)), 'oak_z')
    add('flamp', lathe([(0, 0), (0.15, 0), (0.15, 0.02), (0, 0.025)], 24, (0.45, 3.80)), 'lamp_w')
    add('flamp', tube([(0.45, 3.80, 0.02), (0.45, 3.80, 1.50)], 0.012, 10), 'lamp_w')
    add('flamp', lathe([(0.0, 1.45), (0.20, 1.45), (0.15, 1.72), (0.0, 1.72)], 28, (0.45, 3.80)), 'shade')
    add('flamp_on', ellipsoid((0.45, 3.80, 1.56), (0.05, 0.05, 0.05), 10), 'bulb')
    # a low oak bench under the art with a basket and a stack of magazines (south wall)
    wood('bench', 0.40, 0.05, 0.40, 1.60, 0.42, 0.44, 'oak')
    for xx in (0.42, 1.56):
        add('bench', box(xx, 0.07, 0.0, xx + 0.02, 0.40, 0.40), 'oak_z')
    # north wall art
    add('art2', box(1.10, LD - 0.025, 1.15, 1.90, LD, 1.95), 'oak_x')
    add('art2', box(1.13, LD - 0.028, 1.18, 1.87, LD - 0.025, 1.92), 'art_b')


# ------------------------------------------------------------------------------------------- build
WOMAN = None
LOOK = dict(top=(122, 150, 192), bottom=(236, 236, 232), shoes=(246, 246, 244), hair=(70, 48, 34), hair_style='long', sleeves='long')
W_START = (2.88, 2.06, 90.0)


def build():
    global WOMAN
    materials()
    rng = np.random.default_rng(23)
    build_shell()
    build_blinds()
    build_bookshelf(rng)
    build_old(rng)
    build_frame()
    build_door(rng)
    build_den(rng)
    build_living(rng)
    add('_t', (np.array([[[0, 0, -5.0], [0.001, 0, -5.0], [0, 0.001, -5.0]]]), np.array([[[0, 0, 1.0]] * 3])), 'wall')
    WOMAN = fg.Person('w', 'woman', look=LOOK).build('stand', at=W_START)
    # an open book in her hands (built on the right forearm at the rest pose)
    Mf = WOMAN.bind['farm_r']
    fore = WOMAN.p['fore']
    mm = kp.print_mat('bk_hand', 'spine', [(214, 160, 140), (250, 246, 236)], 1, tile=(0.3, 0.27), rough=0.7)
    for sg in (-1, 1):                                    # an open book, built at the origin; it follows both hands
        Mp = R('y', sg * math.radians(12))
        add('w_book', xform(box(0.0 if sg > 0 else -0.15, -0.105, 0.0, 0.15 if sg > 0 else 0.0, 0.105, 0.004), Mp), mm)
        add('w_book', xform(box(0.004 if sg > 0 else -0.146, -0.100, 0.004, 0.146 if sg > 0 else -0.004, 0.100, 0.016), Mp), 'page')
    if ph is not None and KIT:
        kit_looks()
        ph.model('plant', 'potted_plant_04', at=(2.25, 0.30, 0.0), height=0.95, yaw=30)
        ph.model('d_plant', 'potted_plant_01', at=(5.18, 3.45, zt_desk()), height=0.38, yaw=200)
        ph.model('vase', 'ceramic_vase_02', at=(0.62, 0.80, 0.53), height=0.30, yaw=10)
        ph.model('apples', 'food_apple_01', at=(2.02, 2.20, 0.42), height=0.075, yaw=30)
        ph.model('d_lampd', 'desk_lamp_arm_01', at=(4.66, 3.52, zt_desk()), height=0.50, yaw=150)
        ph.model('b_bask', 'wicker_basket_02', at=(1.20, 0.24, 0.44), height=0.22, yaw=0)
        ph.model('candle', 'wooden_candlestick', at=(2.30, 2.45, 0.40), height=0.20, yaw=0)
        ph.credits(HERE)
    else:
        add('plant', lathe([(0, 0), (0.16, 0), (0.18, 0.32), (0, 0.32)], 20, (2.25, 0.30)), 'ceramic')
        add('plant', ellipsoid((2.25, 0.30, 0.70), (0.30, 0.30, 0.40), 14), 'leaf')
        add('d_plant', ellipsoid((5.18, 3.45, zt_desk() + 0.18), (0.12, 0.12, 0.18), 10), 'leaf2')
        add('vase', lathe([(0, 0.53), (0.06, 0.53), (0.07, 0.65), (0.03, 0.83), (0, 0.83)], 18, (0.62, 0.80)), 'ceramic')
        add('apples', ellipsoid((2.02, 2.20, 0.46), (0.04, 0.04, 0.04), 8), 'c_red')
        add('d_lampd', tube([(4.66, 3.52, zt_desk()), (4.70, 3.45, zt_desk() + 0.45)], 0.015, 8), 'lamp_w')
        add('b_bask', rbox((1.20, 0.24, 0.55), (0.37, 0.27, 0.22), 0.02, 3), 'c_sand')
        add('candle', tube([(2.30, 2.45, 0.40), (2.30, 2.45, 0.60)], 0.02, 8), 'oak_z')


def zt_desk():
    return DESK[4]


# ------------------------------------------------------------------------------------------- camera
def P(x, y, z, yaw, pitch, vf=72.0):
    return dict(pos=(x, y, z), yaw=yaw, pitch=pitch, vf=vf)


def look(x, y, z, tx, ty, tz, vf=72.0):
    dx, dy, dz = tx - x, ty - y, tz - z
    return P(x, y, z, math.degrees(math.atan2(dx, dy)), math.degrees(math.atan2(dz, math.hypot(dx, dy))), vf)


# (t0, t1, (start, end)); a station starting where the previous one ends is a hard cut, otherwise a fast swing
ST = [
    (0.00, 1.76, (look(2.33, 1.05, 1.50, 3.35, 2.10, 1.25, 62), look(2.00, 0.75, 1.62, 3.40, 2.20, 1.12, 68))),      # 0 hook: mid-swing, light in the seam
    (1.76, 3.90, (look(1.15, 1.55, 1.45, 4.60, 2.45, 1.05, 72), look(1.55, 1.70, 1.42, 4.60, 2.40, 1.02, 68))),      # 1 wide: the swing settles, she walks in
    (3.90, 4.92, (look(1.10, 0.55, 1.55, 3.50, 2.05, 1.30, 74), look(1.42, 0.78, 1.52, 3.50, 2.05, 1.25, 72))),      # 2 before: the wall
    (5.20, 6.94, (look(2.15, 0.12, 1.70, 4.70, 1.70, 1.00, 70), look(2.45, 0.20, 1.64, 4.75, 1.75, 0.92, 68))),      # 3 x-ray: the empty closet
    (6.94, 8.30, (look(4.05, 0.62, 2.40, 4.70, 2.30, 0.00, 72), look(4.15, 0.82, 2.35, 4.75, 2.35, 0.00, 70))),      # 3b wasted space, from above
    (8.30, 9.78, (look(2.85, 2.00, 1.35, 3.65, 2.45, 1.15, 62), look(2.95, 2.08, 1.32, 3.65, 2.45, 1.12, 58))),      # 4 the old door pops out
    (9.78, 11.62, (look(1.95, 2.40, 1.44, 3.62, 2.40, 1.20, 78), look(2.30, 2.40, 1.40, 3.62, 2.40, 1.18, 78))),     # 5 the steel frame
    (11.62, 14.08, (look(2.92, 2.22, 0.34, 3.56, 2.78, 0.03, 46), look(3.06, 2.38, 0.28, 3.56, 2.80, 0.03, 42))),    # 6 the floor pivot (slow)
    (14.08, 16.20, (look(2.62, 1.30, 2.56, 3.85, 2.40, 0.15, 72), look(2.74, 1.52, 2.58, 3.85, 2.45, 0.15, 70))),    # 7 test swing, overhead
    (16.20, 18.08, (look(2.25, 1.55, 1.15, 3.40, 2.40, 1.15, 66), look(2.40, 1.70, 1.12, 3.40, 2.40, 1.15, 62))),    # 8 the door is built
    (18.08, 20.96, (look(1.72, 3.62, 1.58, 3.40, 2.15, 1.15, 72), look(1.95, 3.38, 1.52, 3.40, 2.15, 1.12, 70))),    # 9 books; one-finger push
    (20.96, 21.85, (look(2.12, 1.28, 1.76, 3.30, 1.96, 1.85, 60), look(2.55, 1.52, 1.86, 3.30, 1.96, 1.92, 52))),    # 10 "the trick?"
    (21.85, 23.70, (look(2.70, 1.62, 1.98, 3.40, 1.92, 2.02, 54), look(2.80, 1.68, 2.02, 3.40, 1.92, 2.02, 50))),    # 11 the lever, x-ray
    (23.70, 25.53, (look(2.86, 1.60, 1.86, 3.42, 1.92, 2.08, 52), look(2.94, 1.66, 1.90, 3.42, 1.92, 2.10, 48))),    # 12 slow-mo: latch lets go
    (25.53, 26.30, (look(2.25, 0.12, 1.75, 4.75, 2.10, 1.00, 72), look(2.40, 0.18, 1.71, 4.80, 2.10, 0.97, 71))),    # 13 x-ray: the door opens, the den starts
    (26.30, 27.34, (look(5.08, 1.80, 1.65, 4.38, 3.55, 1.20, 64), look(5.02, 2.00, 1.60, 4.38, 3.55, 1.15, 62))),    # 13b the cubbies fill
    (27.34, 28.55, (look(3.95, 1.35, 0.95, 4.75, 2.05, 0.25, 62), look(4.05, 1.45, 0.90, 4.75, 2.05, 0.25, 60))),    # 14 the nook drawers, low
    (28.55, 30.56, (look(2.60, 0.15, 1.80, 4.90, 2.90, 1.25, 70), look(2.85, 0.30, 1.74, 4.90, 2.90, 1.20, 68))),    # 15 desk, shelves, she sits
    (30.56, 32.05, (look(4.05, 0.90, 1.55, 5.05, 2.60, 1.10, 76), look(4.35, 1.05, 1.65, 5.05, 2.65, 1.12, 72))),    # 16 lights on (inside, orbit)
    (32.05, 34.06, (look(1.62, 0.66, 1.56, 3.50, 2.25, 1.20, 72), look(1.42, 0.50, 1.60, 3.50, 2.30, 1.20, 74))),    # 17 it closes, x-ray out
    (34.06, 38.55, (look(0.45, 0.85, 1.75, 3.30, 2.20, 1.25, 78), look(1.75, 1.00, 1.60, 3.32, 2.10, 1.28, 66))),    # 18 the finished room, wide
    (38.55, DUR, (look(1.75, 1.00, 1.60, 3.32, 2.10, 1.28, 66), look(2.33, 1.05, 1.50, 3.35, 2.10, 1.25, 62))),      # 19 push to the hook framing
]
CUTS = [s[0] for i, s in enumerate(ST) if i > 0 and abs(s[0] - ST[i - 1][1]) < 1e-6]


def _pose(a, b, s):
    c = lerp_cam(a, b, s, lift=0.0)
    c['vfov'] = a['vf'] + (b['vf'] - a['vf']) * s
    return c


def camera(t):
    if REST and REST_CAM:
        q = [float(v) for v in REST_CAM.split(';')[min(int(t), REST_CAM.count(';'))].split(',')]
        c = look(*q[:6], q[6] if len(q) > 6 else 72); c['vfov'] = c.pop('vf')
        return c
    if REST:
        st = ST[min(len(ST) - 1, int(t))][2]
        c = dict(st[1] if REST_END else st[0])
        c['vfov'] = c.pop('vf')
        return c
    for i, (t0, t1, (a, b)) in enumerate(ST):
        if t < t1 or i == len(ST) - 1:
            u = c01((t - t0) / (t1 - t0))
            if i == 0:                                   # the hook: a fast pull back that keeps drifting
                s = 1 - (1 - u) ** 2.2
            elif i == len(ST) - 1:
                s = math.sin(math.pi * u / 2)
            else:
                s = u
            return _pose(a, b, s)
        n0 = ST[i + 1][0]
        if t < n0:
            u = smooth((t - t1) / (n0 - t1))
            A, Bc = _pose(a, b, 1.0), _pose(*ST[i + 1][2], 0.0)
            c = lerp_cam(A, Bc, u, lift=2.0)
            c['vfov'] = A['vfov'] + (Bc['vfov'] - A['vfov']) * u
            return c
    return _pose(*ST[-1][2], 1.0)


# ------------------------------------------------------------------------------------------- beat sheet (seconds)
HOOK_END = 3.90                                  # hard cut from the finished room back to "before"
BOOK_T = (-0.30, -0.10)                            # the hook: the book tips
SWING_T = (0.0, 1.95)
WALK_IN = (0.95, 3.40)
XR1 = (4.66, 5.22, 8.30)                         # x-ray fade in, full, hard cut out
WASTE_T = (6.94, 7.20, 7.95, 8.25)               # coral glow: in, full, fade start, gone
OLD_T = dict(jiggle=(8.42, 8.56), door=(8.58, 8.92), lining=(8.95, 9.30))
SF_T = dict(post_s=10.00, post_n=10.12, head=10.32, plate=10.50, bolts=10.70)
PIV_T = (12.15, 12.95, 13.15)                    # starts down (slow), seats, screws
SKEL_T = 14.14
TEST_T = (14.45, 15.20, 15.32, 15.95)            # open, opened, close, closed
FLOW_T = (14.35, 14.55, 15.90, 16.15)
BUILD_T = dict(back=16.22, shelves=(16.30, 16.42, 16.54, 16.66, 16.78), stile=16.26)
BOOKS_T = [16.98, 17.16, 17.34, 17.52, 17.70, 17.88]
LEVER_POP = 18.12
W_WALK5 = (18.52, 19.42)
PUSH_T = (19.52, 19.66, 20.30, 20.36, 20.92)     # hand on, door starts, opened, lets go, shut
XL_T = (22.28, 22.78, 25.30, 25.53)              # latch x-ray fade in, full, fade start, gone
TILT_T = (23.82, 24.48)                          # slow-motion pull
CABLE_T = (24.10, 24.62)
BOLT_T = (24.46, 24.76)
CRACK_T = (24.86, 25.10)
XR2 = (25.58, 25.98, 32.95, 33.50)               # x-ray on (den fills) .. fade out after it closes
OPEN2_T = (25.64, 26.55)
JUNK_T = 25.62
RUG_T = 25.96
TALL_T = 26.40
CUBBY_T = (26.52, 0.036)                          # first landing, step
NOOK_T = 27.40
DRW_T = (27.72, 28.42)
DESK_T = 28.70
MON_T = 28.95
PEG_T = 28.98
SHELF_T = (29.20, 0.15)
W_WALK7 = (28.30, 29.55)
SIT_T = (29.55, 30.00)
LED_T = 30.56
CLOSE_T = (32.10, 32.90)
OUT_BOOK = 33.00


def ramp(t, on, off=1e9, r=0.08):
    return c01((t - on) / r) * (1 - c01((t - off) / r))


def xr(t):
    """Opacity of the x-ray cut-away (1 = the wall is gone)."""
    if REST:
        return 1.0 if REST_XRAY else 0.0
    a0, a1, cut = XR1
    if a0 <= t < cut:
        return smooth(c01((t - a0) / (a1 - a0)))
    b0, b1, c0, c1 = XR2
    if b0 <= t < c1:
        return smooth(c01((t - b0) / (b1 - b0))) * (1 - smooth(c01((t - c0) / (c1 - c0))))
    return 0.0


def xl(t):
    a0, a1, b0, b1 = XL_T
    if REST or t < a0 or t >= b1:
        return 0.0
    return smooth(c01((t - a0) / (a1 - a0))) * (1 - smooth(c01((t - b0) / (b1 - b0))))


def before(t):
    if REST:
        return REST_BEFORE
    return HOOK_END <= t < 9.0


def door_angle(t):
    """Degrees the shelf door is open (positive = the long side into the den)."""
    if REST:
        return REST_OPEN
    if t < HOOK_END:
        u = c01(t / SWING_T[1])
        a = 28.0 + (OPEN_A - 28.0) * (1 - (1 - u) ** 2.2)          # frame 0 is already mid-swing
        if t > SWING_T[1]:
            tau = t - SWING_T[1]
            a = OPEN_A - 1.2 * math.exp(-tau / 0.12) * math.sin(2 * math.pi * tau / 0.30)
        return a
    if t < TEST_T[3] + 0.2 and t >= SKEL_T:
        o0, o1, c0, c1 = TEST_T
        if t < o0:
            return 0.0
        if t < c0:
            return 70.0 * smooth(c01((t - o0) / (o1 - o0)))
        return 70.0 * (1 - smooth(c01((t - c0) / (c1 - c0))))
    if PUSH_T[1] <= t < PUSH_T[4] + 0.3:
        if t < PUSH_T[3]:
            return 30.0 * eoc(c01((t - PUSH_T[1]) / (PUSH_T[2] - PUSH_T[1])))
        u = c01((t - PUSH_T[3]) / (PUSH_T[4] - PUSH_T[3]))
        return 30.0 * (1 - u * u)
    if CRACK_T[0] <= t < OPEN2_T[0]:
        return 4.0 * eob(c01((t - CRACK_T[0]) / (CRACK_T[1] - CRACK_T[0])), 1.0)
    if OPEN2_T[0] <= t < CLOSE_T[0]:
        u = c01((t - OPEN2_T[0]) / (OPEN2_T[1] - OPEN2_T[0]))
        return 4.0 + (OPEN_A - 4.0) * smooth(u)
    if CLOSE_T[0] <= t < CLOSE_T[1] + 0.4:
        u = c01((t - CLOSE_T[0]) / (CLOSE_T[1] - CLOSE_T[0]))
        a = OPEN_A * (1 - u ** 1.7) if u < 1 else 0.0
        if u >= 1:
            tau = t - CLOSE_T[1]
            a = -0.6 * math.exp(-tau / 0.05) * abs(math.sin(math.pi * tau / 0.09))
        return a
    return 0.0


def door_M(t):
    return about((PIV[0], PIV[1], 0.0), R('z', math.radians(door_angle(t))))


def lever_angle(t):
    """Degrees the lever book's top tips toward the room."""
    if REST:
        return 0.0
    if t < HOOK_END:
        a = 24.0 * smooth(c01((t - BOOK_T[0]) / (BOOK_T[1] - BOOK_T[0])))
        return a * (1 - smooth(c01((t - 0.55) / 0.25)))
    if TILT_T[0] <= t < 25.53:
        return 24.0 * smooth(c01((t - TILT_T[0]) / (TILT_T[1] - TILT_T[0])))
    if t >= OUT_BOOK:
        return 5.0
    return 0.0


def bolt_dz(t):
    if t < HOOK_END:
        return -0.065 * (1 - smooth(c01((t - 1.9) / 0.2)))
    if BOLT_T[0] <= t < OPEN2_T[0] + 0.3:
        return -0.065 * smooth(c01((t - BOLT_T[0]) / (BOLT_T[1] - BOLT_T[0])))
    return 0.0


# ------------------------------------------------------------------------------------------- lights (fixed slots)
LSKY = (5.2, 5.5, 6.0)
LSUN = (150000.0, 132000.0, 104000.0)
LFILL = (1.9, 1.88, 1.85)
LWARM = (6.2, 5.7, 4.9)
LBULB = (55.0, 50.0, 42.0)


def k(L, f):
    return tuple(v * f for v in L)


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


def led_level(t):
    if REST:
        return 0.0 if REST_BEFORE else 1.0
    if t < HOOK_END:
        return 1.0
    if t < LED_T:
        return 0.0
    for a, b in ((LED_T + 0.06, LED_T + 0.12),):
        if a <= t < b:
            return 0.2
    return 1.0


def den_level(t):
    """0 = the dusty closet, 1 = the finished den (base light)."""
    if REST:
        return 0.0 if REST_BEFORE else 1.0
    if t < HOOK_END:
        return 1.0
    if t < JUNK_T:
        return 0.0
    return smooth(c01((t - JUNK_T) / 0.8))


def lights(mats4, vis):
    t = mats4['_t'][0, 3] if '_t' in mats4 else (0.0 if not REST else -1.0)
    led, den = led_level(t), den_level(t)
    hk = 1.7 if (not REST and t < HOOK_END) else 1.0               # the hook: the den glows brighter than the room
    Ls = []
    y0, y1, z0, z1 = WIN
    Ls.append(rect_light((-0.06, y0, z0), (0, y1 - y0, 0), (0, 0, z1 - z0), LSKY, always=1))                # 0 window sky (faces +x)
    sc = np.array([-0.30, (y0 + y1) / 2, (z0 + z1) / 2 + 0.15]) - SUN_DIR * 2.6
    Ls.append(spot_rect(tuple(sc), tuple(SUN_DIR), 0.07, LSUN, 0.0))                                          # 1 sun
    Ls.append(facing((1.8, 2.1, H - 0.02), (0, 0, -1), 3.0, 3.6, k(LFILL, 0.55)))                             # 2 living ceiling fill
    Ls.append(facing((1.8, 0.02, 1.5), (0, 1, 0), 3.0, 2.2, k(LFILL, 0.75)))                                  # 3 south fill
    Ls.append(facing((0.03, 2.1, 1.7), (1, 0, -0.1), 3.8, 1.6, k(LFILL, 0.70)))                               # 4 west fill: the shelf face
    Ls.append(facing((4.56, 2.05, H - 0.02), (0, 0, -1), 1.4, 3.0, k(LFILL, (0.75 + 0.80 * den) * hk)))              # 5 den ceiling fill
    Ls.append(facing((DX1 - 0.06, 2.05, H - 0.10), (-1, 0, -0.9), 0.10, 3.1, k(LWARM, 5.0 * led * hk)))            # 6 den LED cove (east)
    Ls.append(facing((4.6, DY0 + 0.03, 1.3), (0, 1, 0.05), 1.5, 1.6, k(LFILL, 0.55 + 0.50 * den)))            # 7 den fill from the south
    Ls.append(facing((DX0 + 0.04, 3.2, 1.4), (1, -0.1, 0), 0.9, 1.8, k(LFILL, 0.45 + 0.30 * den)))            # 8 den fill toward the desk/nook
    Ls.append(facing((2.85, 1.55, 2.30), (1, 0.6, -0.1), 0.7, 0.7, k(LFILL, 3.0 * ramp(t, 21.0, 25.53, 0.05))))  # 9 latch close-up: rim on the bolt
    Ls.append(sphere_light((0.45, 3.80, 1.56), 0.05, k(LBULB, 0.35)))                                         # 10 floor lamp
    mon = (not REST_BEFORE) if REST else (t < HOOK_END or t >= MON_T + 0.30)
    Ls.append(facing((4.86, 3.40, zt_desk() + 0.27), (0, -1, 0.1), 0.5, 0.30, k((2.4, 3.2, 4.2), 1.0 if mon else 0.0)))   # 11 monitor
    Ls.append(sphere_light((5.20, 1.25, 1.47), 0.05, k(LBULB, 0.5 * (1.0 if (t < HOOK_END or t >= LED_T or (REST and not REST_BEFORE)) else 0.0))))  # 12 den floor lamp
    Ls.append(facing((2.95, 0.95, 1.2), (1, 0.35, 0), 1.0, 1.6, k(LFILL, 0.45 * (1.0 if xr(t) > 0.02 else 0.0))))  # 13 x-ray fill into the den
    if 27.3 <= t < 28.6:
        Ls.append(facing((4.25, 1.55, 0.85), (1, 0.35, -0.7), 0.6, 0.5, k(LFILL, 1.3)))                         # 14 nook drawers fill
    else:
        Ls.append(facing((3.05, 2.45, 0.55), (1, 0.6, -0.8), 0.6, 0.4, k(LFILL, 0.8 * ramp(t, 11.5, 14.08, 0.05))))  # 14 pivot close-up fill
    Ls.append(facing((4.6, 1.4, 1.6), (0.4, 1, 0), 1.0, 1.0, k(LWARM, 0.5 * led)))                            # 15 den LED bounce toward desk
    return Ls


BLENDER = dict(
    exposure=-1.05,
    persistent=False,
    look='AgX - Medium High Contrast',
    separate=['backdrop'],
    fill_lights=[2, 3, 4, 5, 7, 8, 9, 13, 14, 15],
    wood_scale=(55.0, 1.6),
    bake_rect={'backdrop': (-6.0, 10.0, -3.0, 7.0)},
    bake_px={'backdrop': 0.008, 'floor': 0.0015},
    shutter=0.5,
    geo_bevel=0.004,
    geo_bevel_skip=('w_', 'room', 'ground', 'backdrop', 'blinds', 'ceil', 'd_led', 'd_scr', 'xr_cap', 'flow', 'waste',
                    'dr_cable', 'dr_spring', 'junk5', 'studs', 'downl', 'd_ceil_l'),
    transparent_bounces=32,
)


# ------------------------------------------------------------------------------------------- timeline
XR_PIECES = []           # fade with xr(t): the stud wall in the hole, the south run's insides and books
XL_PIECES = ['xl_hdr', 'dr_stile', 'xl_srend']


def timeline():
    tl = Timeline(rk, FPS)
    tl.custom('_t', lambda t: (T(t, 0, 0), False))
    ev = tl.ev
    XR_PIECES[:] = ['xr_wall'] + [n for n in rk.ORDER if n.startswith('xr_sr') or n.startswith('xr_bk')]
    thr = 0.999 if BL_RUN else 0.5

    def vis_xr(nm, t):
        if nm in XR_PIECES:
            return xr(t) < thr
        if nm == 'xr_cap':
            return xr(t) > (0.001 if BL_RUN else 0.5)
        if nm == 'xl_srend':
            return max(xl(t), xr(t)) < thr
        if nm in XL_PIECES:
            return xl(t) < thr
        return True

    def wrap(nm, f):
        def g(t):
            M, v = f(t)
            return M, v and vis_xr(nm, t)
        tl.custom(nm, g)
        return g

    for nm in XR_PIECES + ['xr_cap', 'xl_hdr', 'xl_srend']:
        wrap(nm, lambda t: (I4, True))

    # ---------------- REST probes
    if REST:
        for nm in ('old_door', 'old_lining', 'junk0', 'junk1', 'junk2', 'junk3', 'junk4', 'junk5'):
            tl.custom(nm, lambda t: (I4, REST_BEFORE))
        tl.custom('waste', lambda t: (I4, False)); tl.custom('flow', lambda t: (I4, False))
        tl.custom('dr_cable_on', lambda t: (I4, False))
        after_only = (DOOR_PARTS + ['sf_post_s', 'sf_post_n', 'sf_head', 'sf_plate', 'piv', 'piv_scr'] + [f'sf_bolt{i}' for i in range(8)]
                      + [n for n in rk.ORDER if n.startswith('d_') and n not in ('d_led_on',)])
        for nm in after_only:
            if nm in DOOR_PARTS:
                tl.custom(nm, lambda t, nm=nm: (door_M(t), (not REST_BEFORE) and vis_xr(nm, t)))
            else:
                tl.custom(nm, lambda t: (I4, not REST_BEFORE))
        tl.custom('d_led_on', lambda t: (I4, not REST_BEFORE))
        tl.custom('d_lamp_on', lambda t: (I4, not REST_BEFORE))
        WOMAN.animate(tl, visible=False)
        tl.custom('w_book', lambda t: (I4, False))
        return tl

    cam_pos = lambda t: np.array(camera(t)['pos'])

    def stage(nm, f_build, hook=True):
        """A finished-room piece: at rest in the hook (t < HOOK_END), then hidden until its build animation."""
        def g(t):
            if t < HOOK_END:
                return I4, hook
            return f_build(t)
        return wrap(nm, g)

    def appear(nm, t_on, t_off=1e9, hook=True):
        return stage(nm, lambda t: (I4, t_on <= t < t_off), hook)

    # ================= hook (0-3.9): the finished room; the book tips, the shelf swings open, she walks in
    ev(0.04, 'hook_hit', 0.9, 'hit')
    ev(0.02, 'book_click', 0.7, 'click')
    ev(0.03, 'swing', 0.5, 'creak'); tl.events[-1]['dur'] = 1.6
    ev(0.10, 'swing_sw', 0.6, 'swish')
    ev(SWING_T[1], 'swing_stop', 0.6, 'clunk')
    ev(0.85, 'spill', 0.45, 'chime2')

    # ================= line 2 (3.9-8.3): before; x-ray; wasted space
    ev(HOOK_END, 'rewind', 0.5, 'bwomp')
    ev(XR1[0] + 0.05, 'xr_in', 0.55, 'swish'); ev(XR1[1] - 0.02, 'xr_full', 0.45, 'chime2')
    for i in range(6):
        wrap(f'junk{i}', lambda t, i=i: (I4, HOOK_END <= t < JUNK_T))

    def waste_vis(t):
        a, b, c, d = WASTE_T
        return a <= t < d
    wrap('waste', lambda t: (I4, waste_vis(t)))
    ev(WASTE_T[0] + 0.05, 'waste', 0.55, 'bwomp')

    # ================= line 3 (8.3-11.6): the old door comes out, the steel frame goes in
    j0, j1 = OLD_T['jiggle']
    d0, d1 = OLD_T['door']

    def old_door(t):
        if not (HOOK_END <= t < d1):
            return I4, False
        if t < j0:
            return I4, True
        if t < d0:
            a = math.radians(1.2) * math.sin(2 * math.pi * (t - j0) / 0.07)
            return about((3.66, OPN[0] + 0.08, 0.0), R('z', a)), True
        u = (t - d0) / (d1 - d0)
        e = u * u
        M = T(-0.9 * e, 0.75 * e, 0.6 * math.sin(math.pi * min(1, u * 1.1)) + 0.3 * e) @ about((3.66, 2.40, 1.1), R('z', -0.5 * e) @ R('y', -0.35 * e))
        return M, True
    wrap('old_door', old_door)
    ev(j0 + 0.02, 'knob', 0.4, 'tick'); ev(d0 + 0.02, 'door_pop', 0.7, 'pop'); ev(d0 + 0.10, 'door_out', 0.4, 'swish')
    l0, l1 = OLD_T['lining']

    def lining(t):
        if not (HOOK_END <= t < l1):
            return I4, False
        if t < l0:
            return I4, True
        u = (t - l0) / (l1 - l0)
        return T(-1.0 * u * u, 0, 0.30 * math.sin(math.pi * u)) @ about((3.66, 2.4, 1.1), S(1, 1, 1)), True
    wrap('old_lining', lining)
    ev(l0 + 0.02, 'lining_pop', 0.55, 'pop'); tl.events[-1]['f0'] = 420
    # steel frame (hidden in the before shots, present in the hook and from its landing)
    for nm, tt, off, kind in (('sf_post_s', SF_T['post_s'], (0, 0, 2.2), 'clank'), ('sf_post_n', SF_T['post_n'], (0, 0, 2.2), 'clank'),
                              ('sf_head', SF_T['head'], (0, 0, 0.9), 'clank'), ('sf_plate', SF_T['plate'], (-1.2, 0, 0), 'thud')):
        f_ = tl.slide(nm, tt - 0.22, tt, off, 0.4, 0.6, kind)
        stage(nm, f_)
    for i in range(8):
        tt = SF_T['bolts'] + 0.085 * i
        f_ = tl.from_camera(f'sf_bolt{i}', tt - 0.14, tt, cam_pos(tt), 0.25, 0.4, 'click')
        stage(f'sf_bolt{i}', f_)
        ev(tt + 0.01, f'bolt_pop{i}', 0.25, 'pop'); tl.events[-1]['f0'] = 360 + 30 * i

    # ================= line 4 (11.6-16.2): the floor pivot seats (slow), the bare frame test-swings
    p0, p1, p2 = PIV_T

    def piv(t):
        if t < HOOK_END:
            return I4, True
        if t < p0:
            return I4, False
        u = c01((t - p0) / (p1 - p0))
        z = 0.42 * (1 - u) ** 2
        if t > p1:
            tau = t - p1
            z = 0.004 * math.exp(-tau / 0.05) * abs(math.sin(math.pi * tau / 0.08))
        return T(0, 0, z) @ about((PIV[0], PIV[1], 0.02), R('z', 1.6 * (1 - u))), True
    wrap('piv', piv)
    ev(p0 + 0.05, 'piv_riser', 0.35, 'riser'); tl.events[-1]['len'] = 0.72
    ev(p1, 'piv_seat', 0.95, 'clunk'); ev(p1 + 0.01, 'piv_hit', 0.5, 'hit')
    f_ = tl.drop('piv_scr', p2 - 0.12, p2 + 0.02, 0.12, 0.02, 0.0, 'none')
    stage('piv_scr', f_)
    for i in range(4):
        ev(p2 + 0.12 * i, f'scr{i}', 0.35, 'tink')

    def flow(t):
        a, b, c, d = FLOW_T
        return a <= t < d
    wrap('flow', lambda t: (I4, flow(t)))
    ev(FLOW_T[0] + 0.05, 'flow_in', 0.4, 'pop'); tl.events[-1]['f0'] = 520

    # ================= the door: parts appear in order and ride the door transform
    def door_part(nm, t_on, drop_h=0.0, sx=0.0, kind=None, strength=0.5):
        def g(t):
            Md = door_M(t)
            if t < HOOK_END:
                return Md, True
            if t < t_on - 0.16:
                return Md, False
            if t < t_on and (drop_h or sx):
                u = c01((t - (t_on - 0.16)) / 0.16)
                k_ = 1 - eob(u, 0.6)
                return Md @ T(-sx * k_, 0, drop_h * k_), True
            return Md, True
        if kind:
            ev(t_on, nm, strength, kind)
        return wrap(nm, g)
    ev(SKEL_T, 'skel', 0.6, 'thud'); ev(SKEL_T + 0.01, 'skel_pop', 0.5, 'pop')
    door_part('dr_frame', SKEL_T, drop_h=0.35)
    door_part('dr_stile', SKEL_T, drop_h=0.35)
    ev(TEST_T[0] + 0.03, 'test_open', 0.55, 'swish'); ev(TEST_T[2] + 0.03, 'test_close', 0.5, 'swish'); ev(TEST_T[3], 'test_shut', 0.5, 'click')
    door_part('dr_back', BUILD_T['back'], sx=0.0, drop_h=0.30, kind='thud', strength=0.6)
    for kk, tt in enumerate(BUILD_T['shelves']):
        door_part(f'dr_sh{kk}', tt, sx=0.55, kind='clack', strength=0.55)
    for bi, tt in enumerate(BOOKS_T):
        door_part(f'dr_bk{bi}', tt, sx=0.40, drop_h=0.04)
        ev(tt, f'bk_rf{bi}', 0.45, 'riffle'); ev(tt + 0.02, f'bk_pop{bi}', 0.35, 'pop'); tl.events[-1]['f0'] = 300 + 40 * bi
    for nm in ('dr_cable', 'dr_pulley', 'dr_spring', 'dr_bolt'):
        def mech(t, nm=nm):
            Md = door_M(t)
            ok = t < HOOK_END or t >= BUILD_T['back']
            if nm == 'dr_bolt':
                Md = Md @ T(0, 0, bolt_dz(t))
            return Md, ok
        wrap(nm, mech)

    def cable_on(t):
        on = (0.05 < t < 0.45) or (CABLE_T[0] <= t < 25.53)
        return door_M(t), on and (t < HOOK_END or xl(t) > 0.3 or t < 0.5)
    wrap('dr_cable_on', cable_on)

    def lever(t):
        Md = door_M(t)
        a = math.radians(lever_angle(t))
        Ml = about((BX0 + 0.012, 0.0, LEVER['z']), R('y', -a))
        if t < HOOK_END:
            return Md @ Ml, True
        if t < LEVER_POP - 0.16:
            return Md, False
        if t < LEVER_POP:
            u = c01((t - (LEVER_POP - 0.16)) / 0.16)
            return Md @ T(-0.4 * (1 - eob(u, 0.6)), 0, 0), True
        return Md @ Ml, True
    wrap('dr_lever', lever)
    ev(LEVER_POP, 'lever_pop', 0.5, 'pop'); tl.events[-1]['f0'] = 560

    # ================= line 5: the one-finger push (sounds)
    ev(PUSH_T[0] + 0.04, 'push_tick', 0.4, 'tick'); ev(PUSH_T[1] + 0.02, 'push_glide', 0.55, 'swish')
    ev(PUSH_T[4], 'push_shut', 0.5, 'click')

    # ================= line 6: the trick (latch x-ray, slow motion)
    ev(21.10, 'trick_riser', 0.45, 'riser'); tl.events[-1]['len'] = 1.0
    ev(22.12, 'lever_note', 0.5, 'pop'); tl.events[-1]['f0'] = 620
    ev(XL_T[0] + 0.04, 'xl_in', 0.5, 'swish')
    ev(TILT_T[0] + 0.02, 'tilt_creak', 0.45, 'creak'); tl.events[-1]['dur'] = TILT_T[1] - TILT_T[0]
    ev(CABLE_T[0] + 0.02, 'cable_zip', 0.45, 'zip'); tl.events[-1]['len'] = CABLE_T[1] - CABLE_T[0]
    ev(BOLT_T[1], 'bolt_click', 0.8, 'click')
    ev(BOLT_T[1] + 0.06, 'aha', 0.6, 'ding')
    ev(CRACK_T[1], 'crack', 0.5, 'clunk')
    ev(24.58, 'money_riser', 0.4, 'riser'); tl.events[-1]['len'] = 1.3

    # ================= line 7 (25.5-30.1): the door swings open; the den fills
    ev(XR2[0] + 0.03, 'xr2_in', 0.5, 'swish')
    ev(OPEN2_T[0] + 0.05, 'open2', 0.45, 'creak'); tl.events[-1]['dur'] = 0.8
    for i in range(4):
        ev(JUNK_T + 0.06 * i, f'junk_pop{i}', 0.35, 'pop'); tl.events[-1]['f0'] = 600 - 50 * i

    def den_piece(nm, f_build):
        return stage(nm, f_build)
    den_piece('d_rug', tl.drop('d_rug', RUG_T - 0.16, RUG_T, 0.30, 0.02, 0.45, 'swish', tilt=0.25))
    den_piece('d_tall', tl.slide('d_tall', TALL_T - 0.22, TALL_T, (0, 0.0, 2.4), 0.5, 0.75, 'thud'))
    for i, nm in enumerate(TALL_FILL):
        tt = CUBBY_T[0] + CUBBY_T[1] * i
        den_piece(nm, tl.fly(nm, tt - 0.14, tt, (0, -0.45, 0.02), 0.03, 0.0, 'none'))
        if i % 2 == 0:
            ev(tt, f'cb_pop{i}', 0.35, 'pop'); tl.events[-1]['f0'] = 300 + 18 * i
    ev(CUBBY_T[0] + 0.3, 'cb_pluck', 0.4, 'pluck_step'); tl.events[-1]['note'] = 2
    den_piece('d_pouf', tl.drop('d_pouf', RUG_T + 0.28, RUG_T + 0.44, 0.40, 0.10, 0.4, 'boing'))
    den_piece('d_bask', tl.drop('d_bask', RUG_T + 0.50, RUG_T + 0.64, 0.35, 0.05, 0.35, 'tick'))
    den_piece('d_lamp', tl.slide('d_lamp', RUG_T + 0.70, RUG_T + 0.88, (0, 0, 1.2), 0.5, 0.4, 'tink'))
    appear('d_lamp_on', LED_T)
    # the nook
    nk = tl.drop('d_nook', NOOK_T - 0.20, NOOK_T, 0.60, 0.03, 0.9, 'deep')
    den_piece('d_nook', nk)
    den_piece('d_seat', tl.drop('d_seat', NOOK_T + 0.08, NOOK_T + 0.22, 0.35, 0.10, 0.45, 'bwomp'))
    for kk, nm in enumerate(('d_bc0', 'd_bc1', 'd_bc2', 'd_throw')):
        tt = NOOK_T + 0.30 + 0.09 * kk
        den_piece(nm, tl.drop(nm, tt - 0.13, tt, 0.30, 0.12, 0.35, 'boing' if kk % 2 == 0 else 'pip'))

    def drawer_fn(t_open, t_close, off, out=0.26, shut=0.20):
        off = np.array(off, float)

        def f(t):
            if t < t_open:
                return I4
            if t < t_close:
                return T(*(off * eob(c01((t - t_open) / out), 1.2)))
            k_ = 1 - smooth(c01((t - t_close) / shut))
            return T(*(off * k_))
        return f
    o0, o1 = DRW_T
    for di in range(2):
        dfn = drawer_fn(o0 + 0.06 * di, o1 + 0.06 * di, (-0.42, 0, 0))
        den_piece(f'd_drw{di}', lambda t, dfn=dfn: (dfn(t) @ nk(t)[0], nk(t)[1]))
        den_piece(f'd_drw{di}_c', lambda t, dfn=dfn: (dfn(t) @ nk(t)[0], nk(t)[1]))
        ev(o0 + 0.06 * di + 0.05, f'drw_open{di}', 0.45, 'swish'); ev(o1 + 0.06 * di + 0.20, f'drw_shut{di}', 0.5, 'thud')
    ev(o0 + 0.30, 'drw_pop', 0.35, 'pop'); ev(o0 + 0.38, 'drw_pop2', 0.3, 'pop')
    # the desk, monitor, pegboard
    dk = tl.slide('d_desk', DESK_T - 0.20, DESK_T, (0, 0.0, 1.5), 0.5, 0.7, 'thud')
    den_piece('d_desk', dk)
    for kk in range(3):
        den_piece(f'd_dd{kk}', dk)
    den_piece('d_stool', tl.drop('d_stool', DESK_T + 0.12, DESK_T + 0.26, 0.40, 0.06, 0.4, 'tick'))
    den_piece('d_mon', tl.drop('d_mon', MON_T - 0.14, MON_T, 0.30, 0.04, 0.45, 'clack'))
    den_piece('d_kb', tl.drop('d_kb', MON_T + 0.04, MON_T + 0.16, 0.20, 0.04, 0.3, 'tick'))
    den_piece('d_mug', tl.drop('d_mug', MON_T + 0.10, MON_T + 0.22, 0.25, 0.08, 0.3, 'clink'))
    appear('d_scr', MON_T + 0.30)
    ev(MON_T + 0.30, 'mon_on', 0.4, 'bip')
    den_piece('d_peg', tl.from_camera('d_peg', PEG_T - 0.16, PEG_T, cam_pos(PEG_T), 0.25, 0.5, 'clack'))
    for kk in range(5):
        tt = PEG_T + 0.08 + 0.07 * kk
        den_piece(f'd_pg{kk}', tl.fly(f'd_pg{kk}', tt - 0.12, tt, (0, -0.35, 0.05), 0.02, 0.0, 'none'))
        ev(tt, f'pg_pop{kk}', 0.3, 'pop'); tl.events[-1]['f0'] = 480 + 40 * kk
    # shelves fill (boards slide in, books cascade)
    for kk, nm in enumerate(DEN_SHELVES):
        tt = SHELF_T[0] + SHELF_T[1] * (kk // 2)
        if nm.startswith('d_nsh') or nm.startswith('d_dsh'):
            off = (0.0, 0.0, 0.8)
            den_piece(nm, tl.slide(nm, tt - 0.16, tt, off, 0.5, 0.0, 'none'))
            ev(tt, f'{nm}_clk', 0.4, 'clack')
        else:
            t2 = tt + 0.08
            o = (-0.45, 0, 0.02) if nm.startswith('d_nbk') else (0, -0.45, 0.02)
            den_piece(nm, tl.fly(nm, t2 - 0.13, t2, o, 0.03, 0.0, 'none'))
            ev(t2, f'{nm}_rf', 0.4, 'riffle'); ev(t2 + 0.01, f'{nm}_n', 0.35, 'pluck_step'); tl.events[-1]['note'] = 3 + kk // 2
    den_piece('d_plant', tl.drop('d_plant', SHELF_T[0] + 0.95, SHELF_T[0] + 1.10, 0.25, 0.05, 0.3, 'tick'))
    den_piece('d_lampd', tl.drop('d_lampd', MON_T + 0.18, MON_T + 0.32, 0.25, 0.04, 0.3, 'tink'))
    # LEDs
    stage('d_led_off', lambda t: (I4, t >= RUG_T))
    stage('d_led_on', lambda t: (I4, led_level(t) > 0.5))
    stage('d_ceil_l', lambda t: (I4, t >= JUNK_T))

    # ================= line 8: lights on; it closes; the x-ray fades out
    ev(LED_T - 0.04, 'led_click', 0.5, 'click'); ev(LED_T, 'lights_hit', 0.85, 'hit'); ev(LED_T + 0.08, 'led_chime', 0.6, 'chime')
    ev(CLOSE_T[0] + 0.05, 'close_creak', 0.45, 'creak'); tl.events[-1]['dur'] = 0.7
    ev(CLOSE_T[1], 'close_thud', 0.75, 'thud'); ev(CLOSE_T[1] + 0.04, 'close_click', 0.5, 'click')
    ev(XR2[2] + 0.05, 'xr_out', 0.45, 'swish'); ev(XR2[3], 'xr_gone', 0.4, 'chime2')
    ev(OUT_BOOK, 'book_out', 0.3, 'tick')
    ev(36.25, 'final', 0.45, 'chime2')

    # ================= cuts
    for tc in CUTS:
        ev(tc - 0.005, f'cut_{tc:.2f}', 0.45, 'cut')

    people(tl)
    return tl


# ------------------------------------------------------------------------------------------- the person
RELAX = dict(fg.POSES['stand'], elbow_l=28, elbow_r=24, sh_l=12, sh_r=9, sh_l_out=7, sh_r_out=6, hip_l=4, knee_l=8, spine_side=2)
REACH = dict(fg.POSES['stand'], sh_r=122, sh_r_out=-4, elbow_r=10, sh_l=8, sh_l_out=8, elbow_l=20, neck=-10, spine=-2, hip_l=4, knee_l=8)
PULL = dict(REACH, sh_r=116, elbow_r=34, spine=-4)
PUSH = dict(fg.POSES['stand'], sh_r=78, sh_r_out=6, elbow_r=12, sh_l=10, sh_l_out=8, elbow_l=22, spine=8, hip_l=6, knee_l=10, neck=2)


def _walk(keys):
    return fg.walk(keys, WOMAN, settle=RELAX)


def woman_track():
    W_ = WOMAN
    # hook: reaches for the book, the door swings, she steps through into the den
    hk_p, hk_a = _walk([(WALK_IN[0], W_START), (1.75, (3.40, 2.16, 92.0)), (2.70, (4.10, 2.06, 110.0)), (WALK_IN[1], (4.35, 2.08, 90.0))])
    # line 5: walks from the bench end to the door and pushes it with one hand
    w5p, w5a = _walk([(W_WALK5[0], (1.95, 0.95, 40.0)), (W_WALK5[1], (2.74, 2.14, 90.0))])
    # line 7: walks into the den and sits in the nook
    w7p, w7a = _walk([(W_WALK7[0], (2.74, 2.14, 90.0)), (W_WALK7[0] + 0.55, (3.55, 2.18, 95.0)), (W_WALK7[1] - 0.3, (4.42, 2.05, 100.0)),
                      (W_WALK7[1], (4.60, 2.10, -80.0))])
    seat = 0.52
    sit_q = dict(W_.sit_pose(seat), sh_l=34, sh_r=36, sh_l_out=8, sh_r_out=8, elbow_l=96, elbow_r=98, neck=24, spine=10, sh_l_rot=10, sh_r_rot=-10)
    M_sit = W_.root(sit_q, (4.98, 2.20, -72.0), seat=seat)

    def pose(t):
        if t < 0.70:
            u = smooth(c01((t - 0.0) / 0.15))
            q = fg.lerp_pose(REACH, PULL, smooth(c01((t - 0.02) / 0.20)))
            q = fg.lerp_pose(q, RELAX, smooth(c01((t - 0.40) / 0.30)))
            q['neck_turn'] = -6
            return q
        if t < WALK_IN[0]:
            q = dict(RELAX); q['neck'] = -6; q['neck_turn'] = 8 * smooth(c01((t - 0.7) / 0.2))
            return q
        if t < HOOK_END:
            return hk_p(t)
        if t < W_WALK5[1]:
            return w5p(t)
        if t < PUSH_T[0]:
            return RELAX
        if t < PUSH_T[3] + 0.3:
            u = smooth(c01((t - PUSH_T[0]) / 0.14)) * (1 - smooth(c01((t - PUSH_T[3]) / 0.25)))
            q = fg.lerp_pose(RELAX, PUSH, u)
            q['sh_r'] = q['sh_r'] - 10 * smooth(c01((t - PUSH_T[1]) / 0.6)) * u
            return q
        if t < W_WALK7[0]:
            q = dict(RELAX); q['neck_turn'] = -20 * smooth(c01((t - 20.7) / 0.4))
            return q
        if t < SIT_T[0]:
            return w7p(t)
        if t < SIT_T[1]:
            return fg.lerp_pose('stand', sit_q, smooth((t - SIT_T[0]) / (SIT_T[1] - SIT_T[0])))
        q = dict(sit_q)
        q['neck_turn'] = -28 + 4 * math.sin(t * 0.9); q['neck'] = 30
        if LED_T <= t < LED_T + 0.9:                    # glances up as the lights come on
            g = smooth(c01((t - LED_T) / 0.25)) * (1 - smooth(c01((t - LED_T - 0.55) / 0.3)))
            q['neck'] = 30 - 44 * g; q['neck_turn'] = -28 + 10 * g
        return q

    def M(t):
        q = pose(t)
        if t < WALK_IN[0]:
            x, y, yw = W_START
            lean = 0.03 * smooth(c01(t / 0.2)) * (1 - smooth(c01((t - 0.4) / 0.3)))
            return W_.root(q, (x + lean, y, yw))
        if t < HOOK_END:
            return W_.root(q, hk_a(t))
        if t < W_WALK5[1]:
            return W_.root(q, w5a(t))
        if t < W_WALK7[0]:
            x, y, yw = w5a(W_WALK5[1])
            push = smooth(c01((t - PUSH_T[0]) / 0.14)) * (1 - smooth(c01((t - PUSH_T[3]) / 0.25)))
            return W_.root(q, (x + 0.04 * push, y, yw))
        if t < SIT_T[0]:
            return W_.root(q, w7a(t))
        Ms = W_.root(fg.POSES['stand'], w7a(SIT_T[0]))
        if t < SIT_T[1]:
            e = smooth((t - SIT_T[0]) / (SIT_T[1] - SIT_T[0]))
            Mm = M_sit.copy(); Mm[:3, 3] = Ms[:3, 3] + (M_sit[:3, 3] - Ms[:3, 3]) * e
            return Mm
        tau = t - SIT_T[1]
        Mm = M_sit.copy()
        Mm[2, 3] -= 0.025 * (1 - math.exp(-tau / 0.08))
        return Mm

    def vis(t):
        if t < HOOK_END:
            return True
        if W_WALK5[0] <= t < 20.96:
            return True
        return t >= W_WALK7[0]
    return pose, M, vis


def people(tl):
    wp, wM, wv = woman_track()
    WOMAN.animate(tl, pose=wp, M=wM, visible=wv)

    def book(t):
        if not (t >= SIT_T[0] + 0.2 and wv(t)):
            return I4, False
        Ms = WOMAN.fk(wp(t), wM(t))
        fore = WOMAN.p['fore']
        hr = (Ms['farm_r'] @ np.array([0, 0, -fore, 1.0]))[:3]
        hl = (Ms['farm_l'] @ np.array([0, 0, -fore, 1.0]))[:3]
        c = (hr + hl) / 2 + np.array([0, 0, 0.03])
        fwd = Ms['pelvis'][:3, 1]
        yaw = math.atan2(fwd[1], fwd[0]) - math.pi / 2
        return T(*c) @ R('z', yaw) @ R('x', math.radians(-35)), True
    tl.custom('w_book', book)
    ev = tl.ev
    for k_ in range(6):
        ev(1.05 + 0.40 * k_, f'step_h{k_}', 0.16, 'pip')
    for k_ in range(3):
        ev(W_WALK5[0] + 0.12 + 0.32 * k_, f'step5_{k_}', 0.16, 'pip')
    ev(SIT_T[1] - 0.05, 'sit', 0.45, 'swish')


# ------------------------------------------------------------------------------------------- Blender: fades, glows, exposure
def expo(t):
    """Per-shot exposure offsets (Blender), tuned from the look tests."""
    for a, b, v in ((0.0, 1.76, 0.25), (11.62, 14.08, 0.12), (20.96, 23.70, 0.75), (23.70, 25.53, 1.05), (26.30, 27.34, 0.50)):
        if a <= t < b:
            return v
    return 0.0


def world_hook(bpy, sc, world):
    """Blender only: object-attribute x-ray fades (wall to studs, the latch), per-shot exposure."""
    nfr = sc.frame_end
    fps = sc.render.fps
    if sc.camera is not None:
        sc.camera.data.clip_start = 0.01
    # every material: mix to transparent by the object attribute "xa" (0 when the object does not have it)
    for m in bpy.data.materials:
        if not m.use_nodes or m.node_tree is None:
            continue
        nt = m.node_tree
        out = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None)
        if out is None or not out.inputs['Surface'].links:
            continue
        src = out.inputs['Surface'].links[0].from_socket
        at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_type = 'OBJECT'; at.attribute_name = 'xa'
        tr = nt.nodes.new('ShaderNodeBsdfTransparent')
        mx = nt.nodes.new('ShaderNodeMixShader')
        nt.links.new(at.outputs['Fac'], mx.inputs['Fac'])
        nt.links.new(src, mx.inputs[1]); nt.links.new(tr.outputs['BSDF'], mx.inputs[2])
        nt.links.new(mx.outputs['Shader'], out.inputs['Surface'])
    if REST:
        fa = {n: (1.0 if REST_XRAY else 0.0) for n in XR_PIECES}
        for o in bpy.data.objects:
            if o.name in fa:
                o['xa'] = fa[o.name]
        return
    fades = {n: xr for n in XR_PIECES}
    fades['xr_cap'] = lambda t: 1.0 - xr(t)
    for n in XL_PIECES:
        fades[n] = xl
    fades['xl_srend'] = lambda t: max(xl(t), xr(t))
    for n in ('dr_bk4', 'dr_bk5', 'hdr_bk', 'nr_bk0_4', 'nr_bk0_5'):   # ghosted books (about 30%) in the latch x-ray
        fades[n] = lambda t: 0.70 * xl(t)
    for o in bpy.data.objects:
        fn = fades.get(o.name)
        if fn is None:
            continue
        o['xa'] = 0.0
        last = None
        for f in range(nfr):
            v = round(float(min(1.0, max(0.0, fn(f / fps)))), 4)
            if v != last or f == nfr - 1:
                o['xa'] = v
                o.keyframe_insert('["xa"]', frame=f + 1)
            last = v
        print(f'world_hook: fade on {o.name}', flush=True)
    base = BLENDER['exposure']
    last = None
    for f in range(nfr):
        v = base + expo(f / fps)
        if v != last or f == nfr - 1:
            sc.view_settings.exposure = v
            sc.keyframe_insert(data_path='view_settings.exposure', frame=f + 1)
        last = v


def music_cfg():
    return dict(bpm=BPM, MUSIC=dict(drop_at=0, chords=[[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62]],
                                    roots=[45, 41, 43, 40], pluck_bars='all', riser=False,
                                    hush=[[23.70, 24.80]], mute=[[30.31, 30.56]]))


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(out, exist_ok=True)
    build()
    rk.write_scene(os.path.join(out, 'scene.bin'))
    timeline().export(DUR, camera, lights, out)
    json.dump(music_cfg(), open(os.path.join(out, 'music.json'), 'w'))
