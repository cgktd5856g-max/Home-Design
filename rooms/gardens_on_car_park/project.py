"""Why Put 60 Gardens on Top of a Car Park? (V1): a narrated explainer, realism kit, outdoors. About 45 s.

A wedge-shaped "hill" of 60 homes (6 stepped tiers x 10) sits on a stepped car park. Each home's roof is the garden of
the home above. The voice (voice.json, Kokoro) carries the explanation; there is no on-screen text.

    ROOM_REST=1 python3 ../../pipeline/run.py project.py <workdir> probe 0.5,1.5,...   # finished, station start poses
    ROOM_REST=1 ROOM_END=1 ...                                                         # station end poses
Units: metres. x = east along the building, y = north (into the hill), z = up. The terraces face south (-y).
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'pipeline'))
import roomkit as rk
from roomkit import (srgb, mat, add, box, grid_tris, lathe, tube, ellipsoid, rbox, T, S, R, about, xform, wood,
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
BLENDER_RUN = 'bpy' in sys.modules

FPS = 25
DUR = 45.2 if not REST else 30.0
BPM = 112.0
CAPTIONS = []                                    # no on-screen text
I4 = np.eye(4)

# ------------------------------------------------------------------------------------------- the building
HW, NX = 5.4, 10                                 # home width (x), homes per tier
SB, HD, HT, NT = 5.0, 10.0, 3.3, 6               # setback per tier (y), home depth, storey height, tiers
XW = HW * NX                                     # 54 m
YB = 35.0                                        # back face of the building
CH = 2.90                                        # clear ceiling height


def FZ(k):
    """Floor top of tier k (tier 0 sits on the car park's first slab)."""
    return HT * (k + 1)


def hx(i):
    return i * HW, (i + 1) * HW


def hy(k):
    return SB * k, SB * k + HD


HERO = (2, 6)                                    # the home we go inside (tier, column)
SEC = (2, 0)                                     # the section beat: the west-end garden on tier 2
SUN_AZ, SUN_EL = 152.0, 46.0                     # sun azimuth (deg east of north) and elevation
_sd = np.array([math.sin(math.radians(SUN_AZ)) * math.cos(math.radians(SUN_EL)),
                math.cos(math.radians(SUN_AZ)) * math.cos(math.radians(SUN_EL)), math.sin(math.radians(SUN_EL))])
SUN_DIR = -_sd
HDRI = 'kloofendal_48d_partly_cloudy_puresky'
LIFT_X = 55.30                                   # the diagonal lift runs outside the east end
LIFT_A, LIFT_B = np.array([-7.5, 0.0]), np.array([27.5, 23.1])   # (y, z) bottom and top of the rail


def lift_at(s):
    return LIFT_A + (LIFT_B - LIFT_A) * s


def oriented(PN, want):
    P, N = PN
    if float((N.reshape(-1, 3) @ np.array(want, float)).mean()) < 0:
        N = -N
    return P, N


# ------------------------------------------------------------------------------------------- materials
CAR_COLS = {'car_w': (238, 238, 236), 'car_s': (186, 190, 196), 'car_b': (126, 150, 176), 'car_g': (150, 170, 150),
            'car_sand': (214, 200, 176), 'car_sl': (110, 118, 128)}
SOFA_COLS = ((150, 172, 196), (196, 210, 190), (226, 222, 214), (214, 170, 150), (172, 160, 196))


def materials():
    mat('render', col=srgb(244, 244, 243), rough=0.6)
    mat('render_x', col=srgb(244, 244, 243), rough=0.6)          # the section's fading end walls
    mat('white_in', col=srgb(246, 246, 245), rough=0.55)
    mat('ceiling', col=srgb(248, 248, 247))
    mat('glow', col=(0, 0, 0), emis=(2.6, 2.45, 2.2))              # soft ceiling panels (interiors glow through the glass)
    mat('slab', col=srgb(232, 232, 230), rough=0.7)
    mat('concrete', tex=3, col=srgb(186, 188, 190), p=(0.04,))
    mat('cp_slab', tex=3, col=srgb(192, 194, 196), p=(0.04,))
    mat('cp_floor', tex=3, col=srgb(208, 210, 210), p=(0.05,))
    mat('cp_line', col=srgb(244, 244, 240), rough=0.6)
    mat('asphalt', tex=3, col=srgb(150, 154, 160), p=(0.05,))
    mat('pave', tex=3, col=srgb(226, 224, 218), p=(0.04,))
    mat('kerb', col=srgb(232, 232, 228), rough=0.7)
    mat('plot', tex=3, col=srgb(216, 214, 208), p=(0.06,))
    mat('soil', tex=3, col=srgb(196, 184, 166), p=(0.05,))
    mat('soil_x', tex=3, col=srgb(204, 194, 178), p=(0.05,))      # the x-ray soil under the plot (fades)
    mat('soil_f', tex=3, col=srgb(186, 148, 108), p=(0.05,))      # the street chunk in front (fades)
    mat('asphalt_f', tex=3, col=srgb(150, 154, 160), p=(0.05,))
    mat('pave_f', tex=3, col=srgb(226, 224, 218), p=(0.04,))
    mat('topsoil', tex=3, col=srgb(150, 132, 116), p=(0.05,))
    mat('clay', tex=3, col=srgb(218, 212, 200), p=(0.05,))
    mat('dirt', tex=3, col=srgb(170, 130, 92), p=(0.06,))
    mat('studio', col=srgb(236, 238, 240), rough=0.9)
    mat('sky', col=(0, 0, 0), emis=(0.78, 0.86, 0.98))
    mat('grass', tex=3, col=srgb(122, 168, 84), p=(0.10,))
    mat('turf', tex=3, col=srgb(122, 168, 84), p=(0.10,))
    mat('hedge', tex=3, col=srgb(86, 132, 68), p=(0.16,))
    mat('hedge2', tex=3, col=srgb(104, 148, 76), p=(0.16,))
    mat('leaf', col=srgb(84, 128, 66)); mat('leaf2', col=srgb(104, 150, 80))
    mat('bark', col=srgb(120, 100, 82), rough=0.9)
    mat('flower_w', col=srgb(246, 244, 238), rough=0.6); mat('flower_p', col=srgb(214, 150, 170), rough=0.6)
    mat('flower_l', col=srgb(170, 160, 210), rough=0.6)
    wood_mats('deck', srgb(206, 178, 140), seed=7.0)
    wood_mats('oak', srgb(222, 196, 160), seed=3.0)
    mat('floor', tex=1, col=srgb(228, 206, 174), col2=srgb(210, 186, 152), rough=0.4, f0=0.04, glossy=True, p=(0.19, 1.5))
    mat('frame', col=srgb(226, 228, 230), rough=0.35, f0=0.04, glossy=True)
    mat('glass', col=srgb(236, 242, 240), rough=0.05)
    mat('accent', col=srgb(116, 142, 170), rough=0.35, f0=0.06, glossy=True)          # dusty blue: rails, the lift
    mat('steel_w', col=srgb(222, 224, 228), rough=0.35, f0=0.05, glossy=True)
    mat('ghost', col=srgb(214, 232, 248), rough=0.3)
    mat('ghost_line', col=srgb(170, 200, 232), rough=0.3)
    mat('ghost_b', col=srgb(214, 232, 248), rough=0.3)                                 # the ghost basement (turns coral)
    mat('ghost_car', col=srgb(190, 214, 240), rough=0.3)
    mat('roofglow', col=srgb(200, 228, 250), emis=(0.55, 0.80, 1.10))
    mat('dust', col=srgb(214, 196, 168), rough=0.95)
    for nm, c in CAR_COLS.items():
        mat(nm, col=srgb(*c), rough=0.22, f0=0.06, glossy=True)
    mat('car_glass', col=srgb(62, 72, 84), rough=0.06, f0=0.08, glossy=True)
    mat('tyre', col=srgb(92, 94, 98), rough=0.8)
    mat('hub', col=srgb(206, 208, 212), rough=0.3, metal=1)
    mat('lamp_f', col=srgb(250, 250, 246), emis=(0.6, 0.6, 0.55))
    mat('lamp_r', col=srgb(206, 110, 100), rough=0.3)
    mat('exc_body', col=srgb(236, 236, 232), rough=0.4, f0=0.04, glossy=True)
    mat('exc_track', col=srgb(84, 86, 90), rough=0.7)
    mat('nb_wall', col=srgb(238, 238, 235), rough=0.7)
    mat('nb_wall2', col=srgb(230, 232, 234), rough=0.7)
    mat('nb_win', col=srgb(170, 186, 202), rough=0.1, f0=0.05, glossy=True)
    mat('nb_roof', col=srgb(222, 222, 218), rough=0.8)
    # interiors
    for j, c in enumerate(SOFA_COLS):
        mat(f'sofa{j}', tex=6, col=srgb(*c))
    mat('sofa_fab', tex=6, col=srgb(222, 220, 216))
    mat('cush_b', tex=6, col=srgb(150, 172, 196))
    mat('cush_w', tex=3, col=srgb(246, 246, 244), rough=0.9, p=(0.04,))
    mat('throw', tex=5, col=srgb(196, 210, 190), p=(2, 0.015))
    mat('rug', tex=7, col=srgb(240, 238, 232), col2=srgb(184, 198, 212), p=(1, 0.11))
    mat('rug2', tex=7, col=srgb(238, 236, 230), col2=srgb(196, 160, 140), p=(0, 0.09))
    mat('white_cab', col=srgb(244, 244, 242), rough=0.42)
    mat('cab_in', col=srgb(238, 238, 236))
    mat('marble', tex=11, col=srgb(242, 242, 240), col2=srgb(188, 192, 198), rough=0.25, f0=0.04, glossy=True, p=(0.45,))
    mat('chrome', col=srgb(226, 228, 232), rough=0.12, metal=1)
    mat('brass', col=srgb(214, 186, 132), rough=0.3, metal=1)
    mat('ceramic', col=srgb(246, 245, 242), rough=0.22, f0=0.04, glossy=True)
    mat('ceramic_b', col=srgb(150, 172, 194), rough=0.25, f0=0.04, glossy=True)
    mat('ceramic_s', col=srgb(196, 214, 196), rough=0.25, f0=0.04, glossy=True)
    mat('shade', col=srgb(246, 244, 240), rough=0.8)
    mat('slat', col=srgb(242, 242, 240), rough=0.35, f0=0.04, glossy=True)
    mat('cushion_o', tex=3, col=srgb(236, 234, 228), rough=0.9, p=(0.04,))
    for nm, c in (('c_red', (214, 92, 80)), ('c_blue', (90, 138, 200)), ('c_yel', (240, 196, 80)), ('c_grn', (110, 170, 120)),
                  ('c_pink', (232, 150, 170)), ('c_wht', (246, 244, 240)), ('c_tan', (196, 150, 108)), ('c_navy', (60, 74, 110)),
                  ('c_teal', (70, 160, 160)), ('c_grey', (150, 152, 158)), ('c_lilac', (176, 160, 210)), ('c_coral', (236, 128, 110))):
        mat(nm, col=srgb(*c), rough=0.55)
    mat('lemon', col=srgb(246, 214, 86), rough=0.45)
    mat('orange', col=srgb(238, 152, 64), rough=0.5)
    mat('greens', col=srgb(96, 156, 76), rough=0.6)
    mat('wood_board', col=srgb(214, 182, 140), rough=0.6)
    mat('print_art', tex=7, col=srgb(244, 236, 224), col2=srgb(150, 172, 196), p=(1, 0.05))


def kit_looks():
    if ph is None or not KIT:
        return
    for m in ('grass', 'turf'):
        ph.texture(m, 'grass_ground', tile=2.0, tint=srgb(118, 160, 86), tint_amount=0.55, detail=0.8, rough=0.95)
    for m in ('soil', 'soil_x', 'soil_f', 'dirt', 'topsoil', 'clay'):
        ph.texture(m, 'brown_mud_dry', tile=1.8, tint=rk.MATS[rk.MATIDX[m]][1:4], tint_amount=0.85, detail=0.55, rough=0.95)
    ph.texture('plot', 'brown_mud_dry', tile=3.0, tint=rk.MATS[rk.MATIDX['plot']][1:4], tint_amount=0.9, detail=0.4, rough=0.95)
    for m in ('concrete', 'cp_floor', 'slab', 'cp_slab'):
        ph.texture(m, 'concrete_floor_02', tile=2.2, tint=rk.MATS[rk.MATIDX[m]][1:4], tint_amount=0.85, detail=0.45)
    for m in ('asphalt', 'asphalt_f'):
        ph.texture(m, 'clean_asphalt', tile=2.5, tint=rk.MATS[rk.MATIDX[m]][1:4], tint_amount=0.7, detail=0.6)
    for m in ('pave', 'pave_f'):
        ph.texture(m, 'concrete_floor_02', tile=1.4, tint=rk.MATS[rk.MATIDX[m]][1:4], tint_amount=0.85, detail=0.5)
    ph.texture('floor', 'laminate_floor_02', rot=90, tint=srgb(228, 206, 174), tint_amount=0.75, rough=0.9)
    for i, ax in enumerate('xyz'):
        ph.texture(f'oak_{ax}', 'oak_veneer_01', tile=0.45, tint=srgb(222, 196, 160), tint_amount=0.92, grain=i, rough=0.85, normal=0.4)
        ph.texture(f'deck_{ax}', 'oak_veneer_01', tile=0.9, tint=srgb(206, 178, 140), tint_amount=0.9, grain=i, rough=0.9, normal=0.6)
    for m in ('white_in', 'ceiling', 'render', 'render_x', 'nb_wall', 'nb_wall2'):
        ph.texture(m, 'white_plaster_02', tile=1.6, tint=rk.MATS[rk.MATIDX[m]][1:4], detail=0.18 if m in ('white_in', 'ceiling') else 0.25,
                   normal=0.25)
    ph.texture('marble', 'marble_01', tile=0.8, tint=srgb(242, 242, 240), tint_amount=0.6, rough=0.6, detail=0.6)
    for j in range(len(SOFA_COLS)):
        ph.texture(f'sofa{j}', 'rough_linen', tile=0.25, tint=rk.MATS[rk.MATIDX[f'sofa{j}']][1:4], detail=0.5, normal=0.8)
        ph.shade(f'sofa{j}', sheen=0.3)
    for m, tex, tile in (('sofa_fab', 'rough_linen', 0.25), ('cush_b', 'rough_linen', 0.22), ('cush_w', 'rough_linen', 0.2),
                         ('throw', 'knitted_fleece', 0.15), ('cushion_o', 'rough_linen', 0.2)):
        ph.texture(m, tex, tile=tile, tint=rk.MATS[rk.MATIDX[m]][1:4], detail=0.5, normal=0.8)
        ph.shade(m, sheen=0.3)
    for nm in ('c_red', 'c_blue', 'c_yel', 'c_grn', 'c_pink', 'c_wht', 'c_tan', 'c_navy', 'c_teal', 'c_grey', 'c_lilac', 'c_coral'):
        ph.texture(nm, 'denim_fabric' if nm in ('c_navy', 'c_blue') else 'cotton_jersey', tile=0.12,
                   tint=rk.MATS[rk.MATIDX[nm]][1:4], detail=0.5, normal=0.6)


# ------------------------------------------------------------------------------------------- small helpers
def pane(inst, axis, at, a0, a1, b0, b1, m='glass'):
    V = np.zeros((2, 2, 3))
    for i, a in enumerate((a0, a1)):
        for j, b in enumerate((b0, b1)):
            V[i, j] = (at, a, b) if axis == 'x' else (a, at, b)
    add(inst, grid_tris(V), m)


def card(inst, m):
    V = np.array([[[-0.5, 0.0, -0.5], [-0.5, 0.0, 0.5]], [[0.5, 0.0, -0.5], [0.5, 0.0, 0.5]]])
    add(inst, grid_tris(V), m)


def facing(center, normal, w, h, L, always=0):
    n = np.array(normal, float); n /= np.linalg.norm(n)
    ref = np.array([0, 0, 1.0]) if abs(n[2]) < 0.9 else np.array([0, 1.0, 0])
    u = np.cross(ref, n); u /= np.linalg.norm(u); v = np.cross(n, u)
    eu, ev = u * w, v * h
    if np.dot(np.cross(eu, ev), n) < 0:
        eu, ev = ev, eu
    c = np.array(center, float) - eu / 2 - ev / 2
    return rect_light(tuple(c), tuple(eu), tuple(ev), L, always=always)


def pillow(inst, c, size, tilt, m, yaw=0.0):
    c = np.array(c, float)
    hw, t0, hh = size[0] / 2, size[1], size[2] / 2
    n = 12
    us = np.linspace(-1, 1, n)
    for sg in (1, -1):
        V = np.zeros((n, n, 3))
        for i, u in enumerate(us):
            for j, v in enumerate(us):
                th = t0 * 0.5 * max(0.0, (1 - abs(u) ** 3.5) * (1 - abs(v) ** 3.5)) ** 0.55 + 0.004
                corner = 1 - 0.06 * (abs(u) * abs(v)) ** 3
                V[i, j] = (u * hw * corner, sg * th, v * hh * corner)
        add(inst, xform(grid_tris(V), T(*c) @ R('z', yaw) @ R('x', tilt)), m)


def plant(inst, cx, cy, z0, r, h, rng, n=9, pot='ceramic'):
    add(inst, lathe([(0, z0), (r * 0.8, z0), (r, z0 + h), (r * 1.06, z0 + h + 0.006), (0, z0 + h + 0.006)], 20, (cx, cy)), pot)
    for k in range(n):
        a = 2 * math.pi * k / n + rng.uniform(-0.25, 0.25)
        lean = rng.uniform(0.3, 0.8)
        L = rng.uniform(0.07, 0.13) * (r / 0.05)
        c = np.array([cx + math.cos(a) * L * 0.4 * lean, cy + math.sin(a) * L * 0.4 * lean, z0 + h + L * 0.55])
        add(inst, xform(ellipsoid(c, (0.016 * r / 0.05, 0.016 * r / 0.05, L * 0.55), 7), about(c, R('z', a) @ R('x', lean * 0.6))),
            'leaf' if k % 2 else 'leaf2')


def plates(inst, x, y, z, r, n, m, gap=0.016):
    for i in range(n):
        zz = z + i * gap
        add(inst, lathe([(0, zz), (r * 0.6, zz), (r * 0.72, zz + 0.004), (r, zz + 0.012), (r * 0.97, zz + 0.014), (r * 0.7, zz + 0.007),
                         (0, zz + 0.007)], 26, (x, y)), m)


def hedge_row(inst, x0, x1, y0, y1, z0, h, rng, m='hedge'):
    """A clipped leafy hedge: a row of overlapping soft mounds."""
    L = x1 - x0
    n = max(2, int(L / 0.55))
    for q in range(n):
        cx = x0 + (q + 0.5) * L / n + rng.uniform(-0.05, 0.05)
        r = L / n * 0.72
        add(inst, ellipsoid((cx, (y0 + y1) / 2, z0 + h * 0.55), (r, (y1 - y0) * 0.55, h * 0.55), 9), m if q % 3 else 'hedge2')


def hedge_y(inst, x0, x1, y0, y1, z0, h, rng):
    L = y1 - y0
    n = max(2, int(L / 0.55))
    for q in range(n):
        cy = y0 + (q + 0.5) * L / n + rng.uniform(-0.05, 0.05)
        r = L / n * 0.72
        add(inst, ellipsoid(((x0 + x1) / 2, cy, z0 + h * 0.55), ((x1 - x0) * 0.55, r, h * 0.55), 9), 'hedge' if q % 3 else 'hedge2')


def wheel(inst, c, r=0.32, w=0.22, yaw=0.0):
    PN = lathe([(0, -w / 2), (r * 0.98, -w / 2), (r, -w / 2 + 0.03), (r, w / 2 - 0.03), (r * 0.98, w / 2), (0, w / 2)], 16)
    M = T(*c) @ R('z', yaw) @ R('y', math.pi / 2)
    add(inst, xform(PN, M), 'tyre')
    add(inst, xform(lathe([(0, w / 2 + 0.002), (r * 0.62, w / 2 + 0.002), (r * 0.62, w / 2 + 0.006), (0, w / 2 + 0.006)], 14), M), 'hub')
    add(inst, xform(lathe([(0, -w / 2 - 0.006), (r * 0.62, -w / 2 - 0.006), (r * 0.62, -w / 2 - 0.002), (0, -w / 2 - 0.002)], 14), M), 'hub')


def car(inst, x, y, z, yaw, col, ghost=False):
    """A simple rounded hatchback (4.2 x 1.8 x 1.45), nose toward +y at yaw 0. No badges, no plates."""
    M = T(x, y, z) @ R('z', math.radians(-yaw))
    if ghost:
        add(inst, xform(rbox((0, 0, 0.55), (1.78, 4.15, 0.70), 0.22, 3), M), 'ghost_car')
        add(inst, xform(rbox((0, -0.25, 1.08), (1.56, 2.30, 0.62), 0.26, 3), M), 'ghost_car')
        return
    add(inst, xform(rbox((0, 0, 0.58), (1.80, 4.20, 0.66), 0.24, 4), M), col)
    add(inst, xform(rbox((0, -0.22, 1.08), (1.58, 2.30, 0.58), 0.24, 4), M), col)
    add(inst, xform(rbox((0, -0.22, 1.10), (1.62, 2.18, 0.40), 0.18, 3), M), 'car_glass')
    add(inst, xform(box(-0.92, -2.0, 0.40, 0.92, 2.0, 0.44), M), 'tyre')                  # a dark sill line
    for sx in (-1, 1):
        add(inst, xform(rbox((sx * 0.62, 2.07, 0.70), (0.34, 0.08, 0.12), 0.04, 2), M), 'lamp_f')
        add(inst, xform(rbox((sx * 0.64, -2.08, 0.74), (0.30, 0.06, 0.12), 0.03, 2), M), 'lamp_r')
        for sy in (-1.35, 1.35):
            p = M @ np.array([sx * 0.80, sy, 0.33, 1.0])
            wheel(inst, tuple(p[:3]), 0.33, 0.22, math.radians(-yaw))


# ------------------------------------------------------------------------------------------- ground and city
GX0, GX1, GY0, GY1 = -6.0, 60.0, -17.0, 40.0
PIT = (1.5, 52.5, -5.0, 33.0, -7.4)              # the pit x0, x1, y0, y1, bottom z     # the cut-out diorama block (street chunk + plot) for the x-ray
ZS = -8.0                                        # depth of the section


def build_ground(rng):
    g = 'room'
    # far ground ring (opaque blocks, soil cut faces)
    for bb in ((-200, -200, GX0, 260), (GX1, -200, 260, 260), (GX0, -200, GX1, GY0), (GX0, GY1, GX1, 260)):
        x0, y0, x1, y1 = bb
        add(g, box(x0, y0, ZS, x1, y1, -0.02), 'soil')
        add(g, box(x0, y0, -0.02, x1, y1, 0.0), 'pave')
    add(g, box(-400, -400, ZS - 0.4, 400, 400, ZS - 0.2), 'studio')
    # the street chunk in front of the plot (fades for the x-ray)
    add('chunk', box(GX0, GY0, ZS, GX1, -5.0, -0.06), 'soil_f')
    add('chunk', box(GX0, GY0 + 0.01, -0.06, GX1, -12.0, -0.02), 'pave_f')            # far sidewalk
    add('chunk', box(GX0, -12.0, -0.06, GX1, -8.2, -0.04), 'asphalt_f')              # street
    add('chunk', box(GX0, -8.2, -0.06, GX1, -5.02, 0.0), 'pave_f')                  # near sidewalk
    # the street beyond the chunk (static) continues east and west
    for (x0, x1) in ((-200, GX0), (GX1, 260)):
        add(g, box(x0, -12.0, -0.005, x1, -8.2, 0.016), 'asphalt')
        add(g, box(x0, -8.2, 0.0, x1, -5.0, 0.03), 'pave')
    # the soil under the plot (x-ray) and the plot surface on top
    px0, px1, py0, py1, pz = PIT
    for (z0, z1, m) in ((-1.2, -0.07, 'topsoil'), (-4.6, -1.2, 'soil'), (ZS, -4.6, 'clay')):    # layered soil around the pit
        add('soilx', box(GX0, -5.0, z0, px0, GY1, z1), m)
        add('soilx', box(px1, -5.0, z0, GX1, GY1, z1), m)
        add('soilx', box(px0, py1, z0, px1, GY1, z1), m)
        if z0 < pz:
            add('soilx', box(px0, -5.0, z0, px1, py1, min(z1, pz)), m)
    add('pit0', box(px0, -5.0, -3.7, px1, py1, -0.07), 'soil_x')         # the soil still in the pit (x-ray), dug in two scoops
    add('pit1', box(px0, -5.0, pz, px1, py1, -3.7), 'soil_x')
    add('plotsurf', box(GX0, -5.0, -0.07, px0, GY1, -0.01), 'plot')
    add('plotsurf', box(px1, -5.0, -0.07, GX1, GY1, -0.01), 'plot')
    add('plotsurf', box(px0, py1, -0.07, px1, GY1, -0.01), 'plot')
    add('pittop', box(px0, -5.0, -0.07, px1, py1, -0.01), 'plot')
    # neighbouring blocks (pale, simple, no signs)
    blocks = [(-40, -60, -10, -24, 9.5), (-6, -64, 22, -24, 12.0), (26, -66, 54, -36, 8.0), (92, -66, 124, -30, 14.5),
              (-72, -6, -40, 26, 10.5), (-48, 32, -12, 70, 15.0), (88, -4, 120, 22, 9.0), (66, 30, 104, 64, 12.5),
              (-4, 48, 30, 80, 13.5), (34, 48, 62, 84, 11.0)]
    for j, (x0, y0, x1, y1, h) in enumerate(blocks):
        m = 'nb_wall' if j % 2 else 'nb_wall2'
        add('city', box(x0, y0, 0.0, x1, y1, h), m)
        add('city', box(x0 + 0.3, y0 + 0.3, h, x1 - 0.3, y1 - 0.3, h + 0.25), 'nb_roof')
        nfl = int(h // 3.1)
        for f in range(nfl):
            z0 = 1.1 + 3.1 * f
            for (ya, xa, xb) in ((y0 - 0.02, x0 + 0.8, x1 - 0.8), (y1 + 0.02, x0 + 0.8, x1 - 0.8)):
                add('city', box(xa, ya - 0.03, z0, xb, ya + 0.03, z0 + 1.5), 'nb_win')
            for (xa, ya, yb) in ((x0 - 0.02, y0 + 0.8, y1 - 0.8), (x1 + 0.02, y0 + 0.8, y1 - 0.8)):
                add('city', box(xa - 0.03, ya, z0, xa + 0.03, yb, z0 + 1.5), 'nb_win')


STREET_TREES = [(x, -6.6) for x in (-14.0, -2.0, 10.0, 22.0, 34.0)] + [(x, -13.6) for x in (-8.0, 4.0, 16.0, 28.0)]


# ------------------------------------------------------------------------------------------- car park
def cp_slab_y0(m):
    return -5.0 if m == 1 else SB * m


def build_carpark(rng):
    """Six stepped slabs; level j sits under slab j+1. Piece 'cp0' = the ground slab; 'cp{m}' = slab m + the columns
    and walls of the level under it."""
    add('cp0', box(-0.3, -5.0, -0.01, XW + 0.3, YB + 0.3, 0.06), 'cp_floor')
    for q in range(NX):                                          # bay lines on the ground floor front row (white paint)
        for s_ in (0.05, 2.70):
            x = q * HW + s_ + 0.0
            add('cp0', box(x, -4.9, 0.06, x + 0.08, -0.4, 0.064), 'cp_line')
    for m in range(1, NT + 1):
        p = f'cp{m}'
        y0 = cp_slab_y0(m)
        zt = m * HT
        add(p, box(-0.3, y0, zt - 0.32, XW + 0.3, YB + 0.3, zt - 0.004), 'cp_slab')
        add(p, box(-0.3, y0 - 0.08, zt - 0.42, XW + 0.3, y0 - 0.002, zt - 0.004), 'render')         # white edge band
        j = m - 1                                                # the level under this slab
        ly0 = -5.0 if j == 0 else SB * j + SB
        z0, z1 = j * HT + (0.06 if j == 0 else 0.0), zt - 0.32
        ys = [ly0 + 0.35] + [v for v in np.arange(SB * math.ceil((ly0 + 2.0) / SB), YB - 1.0, SB)] + [YB - 0.35]
        for xi in range(NX + 1):
            xc = min(max(xi * HW, 0.30), XW - 0.30)
            for yc in ys:
                add(p, box(xc - 0.22, yc - 0.22, z0, xc + 0.22, yc + 0.22, z1), 'concrete')
        add(p, box(-0.3, YB, z0, XW + 0.3, YB + 0.3, z1), 'render')                       # back wall
        add(p, box(-0.3, ly0 + 0.6, z0, -0.05, YB, z1), 'render')                         # west wall
        add(p, box(XW + 0.04, ly0 + 0.10, z1 - 0.50, XW + 0.12, YB, z1 - 0.40), 'accent')   # east rail (dusty blue)
        add(p, box(XW + 0.04, ly0 + 0.10, z0 + 1.00, XW + 0.12, YB, z0 + 1.08), 'accent')
        if j >= 1:                                               # the back wall of the home in front closes each level
            pass


CARS = []                                        # (piece, x, y, z, yaw, col, kind) kind 'front' rolls in, 'end' pops


def build_cars(rng):
    cols = list(CAR_COLS)
    k = 0
    for q in range(NX):                                          # front row on the ground floor, noses out (south)
        for s_ in (1.35, 4.05):
            if (q, s_) in ((3, 4.05), (7, 1.35)):
                continue
            x = q * HW + s_
            nm = f'car{k}'
            car(nm, x, -2.55, 0.06, 180.0, cols[(k * 5 + 1) % len(cols)])
            CARS.append((nm, x, -2.55, 0.06, 180.0, 'front')); k += 1
    for j in range(NT):                                          # cars seen through the open east end of each level
        ly0 = -5.0 if j == 0 else SB * j + SB
        zf = j * HT + (0.06 if j == 0 else 0.0)
        for yc in np.arange(ly0 + 3.6, YB - 1.5, 2.7)[:4]:
            if j == 0 and yc < 3.0:
                continue
            nm = f'car{k}'
            car(nm, XW - 2.55, yc, zf, 90.0, cols[(k * 3 + j) % len(cols)])
            CARS.append((nm, XW - 2.55, yc, zf, 90.0, 'end')); k += 1


# ------------------------------------------------------------------------------------------- homes
def home_shell(p, k, i, rng, endwall=None, nowest=False):
    x0, x1 = hx(i)
    y0, y1 = hy(k)
    z0 = FZ(k)
    zc = z0 + CH
    zr = FZ(k + 1)
    xa, xb = x0 + 0.004, x1 - 0.004
    add(p, box(xa, y0, zc, xb, y1, zr - 0.004), 'slab')                                  # roof slab
    add(p, box(xa, y0 - 0.06, zc + 0.02, xb, y0 - 0.002, zr - 0.004), 'render')          # white fascia band (butts the slab)
    add(p, box(xa + 0.1, y0 + 0.1, zc - 0.012, xb - 0.1, y1 - 0.1, zc), 'ceiling')
    wm = 'render'
    if not nowest:
        add(p, box(xa, y0 + 0.08, z0, xa + 0.12, y1, zc), wm)                              # side walls
    add(p, box(xb - 0.12, y0 + 0.08, z0, xb, y1, zc), wm if endwall != 'e' else 'render')
    add(p, box(xa + 0.12, y1 - 0.14, z0, xb - 0.12, y1, zc), 'white_in')                    # back wall
    add(p, box(xa + 0.12, y0 + 0.2, z0 + 0.002, xb - 0.12, y1 - 0.14, z0 + 0.022), 'floor')
    # glass front: frame and three panes (the east pane is the sliding door)
    fy = y0 + 0.14
    add(p, box(xa + 0.12, fy - 0.03, z0 + 0.022, xb - 0.12, fy + 0.03, z0 + 0.07), 'frame')
    add(p, box(xa + 0.12, fy - 0.03, zc - 0.06, xb - 0.12, fy + 0.03, zc - 0.01), 'frame')
    w = (xb - xa - 0.24) / 3
    for q in range(1, 3):
        xm = xa + 0.12 + q * w
        add(p, box(xm - 0.03, fy - 0.03, z0 + 0.07, xm + 0.03, fy + 0.03, zc - 0.06), 'frame')
    return dict(x0=xa + 0.12, x1=xb - 0.12, fy=fy, z0=z0, zc=zc, w=w)


def home_glass(p, sh, skip_door=False):
    for q in range(3):
        if skip_door and q == 2:
            continue
        a = sh['x0'] + q * sh['w'] + (0.03 if q else 0.0)
        b = sh['x0'] + (q + 1) * sh['w'] - (0.03 if q < 2 else 0.0)
        pane(p, 'y', sh['fy'], a, b, sh['z0'] + 0.07, sh['zc'] - 0.06)


def home_interior(p, k, i, rng):
    """A simple furnished front room (seen through the glass): glowing ceiling panel, sofa, rug, shelf, lamp."""
    x0, x1 = hx(i)
    y0, y1 = hy(k)
    z0 = FZ(k)
    zc = z0 + CH
    v = (k * 7 + i * 3) % len(SOFA_COLS) if i != SEC[1] else (0 if k == 1 else 3)
    add(p, box(x0 + 0.9, y0 + 1.2, zc - 0.03, x1 - 0.9, y0 + 4.2, zc - 0.012), 'glow')
    sx = x0 + 0.7 if (i + k) % 2 else x1 - 3.1
    add(p, rbox((sx + 1.2, y0 + 4.3, z0 + 0.24), (2.4, 0.9, 0.42), 0.08, 3), f'sofa{v}')
    add(p, rbox((sx + 1.2, y0 + 4.68, z0 + 0.62), (2.4, 0.22, 0.48), 0.08, 3), f'sofa{v}')
    add(p, box(sx + 0.4, y0 + 2.4, z0 + 0.022, sx + 2.2, y0 + 3.9, z0 + 0.03), 'rug' if v % 2 else 'rug2')
    add(p, box(sx + 0.8, y0 + 2.8, z0 + 0.03, sx + 1.7, y0 + 3.4, z0 + 0.42), 'oak_x')
    bx = x1 - 0.55 if (i + k) % 2 else x0 + 0.17
    add(p, box(bx, y0 + 1.0, z0 + 0.02, bx + 0.38, y0 + 3.4, z0 + 2.0), 'white_cab')
    for lv in range(4):
        zz = z0 + 0.25 + 0.45 * lv
        for q in range(5):
            m = ('c_coral', 'c_blue', 'c_yel', 'c_grn', 'c_lilac', 'c_teal', 'c_pink', 'c_tan')[(q + lv + i + k) % 8]
            add(p, box(bx + 0.03, y0 + 1.05 + 0.46 * q, zz, bx + 0.35, y0 + 1.40 + 0.46 * q, zz + 0.30), m)
    add(p, box(x0 + 0.5, y1 - 0.2, z0 + 0.02, x1 - 0.5, y1 - 0.15, zc - 0.05), 'oak_x')     # back wall panelling
    px = x0 + 2.7
    add(p, tube([(px, y0 + 3.2, zc), (px, y0 + 3.2, zc - 0.7)], 0.006, 4), 'chrome')
    add(p, lathe([(0, zc - 0.95), (0.20, zc - 0.95), (0.12, zc - 0.70), (0, zc - 0.70)], 14, (px, y0 + 3.2)), 'shade')


def build_homes(rng):
    for k in range(NT):
        for i in range(NX):
            if (k, i) == HERO:
                continue
            p = f'h{k}_{i}'
            sh = home_shell(p, k, i, rng, endwall='e' if i == NX - 1 else ('w' if i == 0 else None), nowest=(i == SEC[1] and k in (1, 2)))
            home_glass(p, sh, skip_door=(k, i) == (SEC[0], SEC[1]))
            home_interior(p, k, i, rng)
            if (k, i) == SEC:                                       # its sliding door (the woman steps out)
                a = sh['x0'] + 2 * sh['w'] + 0.03; b = sh['x0'] + 3 * sh['w']
                pane('secdoor', 'y', sh['fy'] - 0.05, a, b, sh['z0'] + 0.07, sh['zc'] - 0.06)
                add('secdoor', box(a, sh['fy'] - 0.08, sh['z0'] + 0.07, a + 0.05, sh['fy'] - 0.02, sh['zc'] - 0.06), 'frame')
    # the section's x-ray: the east end walls of tiers 1 and 2 are separate pieces that fade
    for k in (1, 2):
        x0, x1 = hx(SEC[1]); y0, y1 = hy(k)
        add(f'ew{k}', box(x0 - 0.10, y0 + 0.08, FZ(k), x0 - 0.002, y1, FZ(k) + CH), 'render_x')


# ------------------------------------------------------------------------------------------- gardens
GARDENS = {}                                     # (k, i) -> dict(tree=(x, y, z, h, yaw))
TREE_H = (2.6, 3.1, 2.8, 3.4, 2.7)


def garden(p, k, i, rng, parts=('base', 'furn')):
    """Garden k on the roof of the home below: planter + hedge + rail at the front edge, lawn, oak deck by the glass."""
    x0, x1 = hx(i)
    yf, yg = SB * k - SB, SB * k
    z = FZ(k)
    xa, xb = x0 + 0.004, x1 - 0.004
    if 'base' in parts:
        add(p, box(xa, yf, z, xb, yf + 0.55, z + 0.55), 'render')                       # planter (the step's white edge)
        hedge_row(p, xa + 0.10, xb - 0.10, yf + 0.06, yf + 0.50, z + 0.50, 0.42, rng)
        if (k, i) != SEC:
            add(p, box(xa, yf + 0.55, z + 0.004, xb, yg - 1.6, z + 0.06), 'grass')
        wood(p, xa, yg - 1.6, z + 0.004, xb, yg + 0.10, z + 0.07, 'deck')
        for xx in np.arange(xa + 0.25, xb - 0.1, 1.30):                                  # rail posts and the dusty-blue top rail
            add(p, box(xx - 0.02, yf + 0.27, z + 0.55, xx + 0.02, yf + 0.31, z + 1.08), 'accent')
        add(p, box(xa + 0.02, yf + 0.25, z + 1.06, xb - 0.02, yf + 0.33, z + 1.11), 'accent')
        if i > 0:                                                                         # hedge divider on the west side
            hedge_y(p, xa, xa + 0.42, yf + 0.6, yg - 0.4, z + 0.06, 1.00, rng)
        elif (k, i) != SEC:
            add(p, box(xa - 0.004, yf + 0.55, z, xa + 0.16, yg, z + 1.1), 'render')
        if i == NX - 1:
            add(p, box(xb - 0.16, yf + 0.55, z, xb + 0.004, yg - 0.9, z + 1.1), 'render')
    if 'furn' in parts:                                                                   # two chairs and a small table
        cx = x0 + (3.6 if (i + k) % 2 == 0 else 1.9)
        cy = yg - 0.85
        add(p, box(cx - 0.32, cy - 0.32, z + 0.07, cx + 0.32, cy + 0.32, z + 0.10), 'slat')
        add(p, tube([(cx, cy, z + 0.07), (cx, cy, z + 0.70)], 0.03, 6), 'steel_w')
        add(p, lathe([(0, z + 0.70), (0.34, z + 0.70), (0.34, z + 0.73), (0, z + 0.73)], 20, (cx, cy)), 'oak_x')
        for sx_ in (-1, 1):
            ch_x = cx + sx_ * 0.72
            cm = ('cushion_o', 'cush_b', 'sofa1')[(i + k + (sx_ > 0)) % 3]
            add(p, box(ch_x - 0.26, cy - 0.26, z + 0.40, ch_x + 0.26, cy + 0.26, z + 0.46), 'oak_x')
            add(p, rbox((ch_x, cy, z + 0.50), (0.48, 0.48, 0.08), 0.03, 2), cm)
            bk = ch_x + sx_ * 0.24
            add(p, box(bk - 0.03, cy - 0.26, z + 0.46, bk + 0.03, cy + 0.26, z + 0.90), 'oak_y')
            for (lx, ly) in ((-0.22, -0.22), (0.22, -0.22), (-0.22, 0.22), (0.22, 0.22)):
                add(p, box(ch_x + lx - 0.02, cy + ly - 0.02, z + 0.07, ch_x + lx + 0.02, cy + ly + 0.02, z + 0.40), 'oak_z')
    tx = x0 + (1.15 if (i + k) % 2 == 0 else HW - 1.15)
    ty = yf + 1.95 + 0.25 * ((i * 3 + k) % 3)
    if (k, i) == SEC:
        tx, ty = x0 + 4.6, yf + 1.4
    GARDENS[(k, i)] = dict(tree=(tx, ty, z + 0.06, TREE_H[(i * 2 + k) % len(TREE_H)], (i * 67 + k * 131) % 360))


def build_gardens(rng):
    for k in range(NT):
        for i in range(NX):
            if (k, i) == SEC:
                garden('sec_base', k, i, rng, parts=('base',))
                garden('sec_furn', k, i, rng, parts=('furn',))
                continue
            garden(f'g{k}_{i}', k, i, rng)


def tree_proxy(p, x, y, z, h):
    add(p, tube([(x, y, z), (x, y, z + h * 0.45)], 0.07 * h / 3, 6), 'bark')
    add(p, ellipsoid((x, y, z + h * 0.68), (h * 0.36, h * 0.32, h * 0.30), 10), 'leaf')
    add(p, ellipsoid((x + h * 0.16, y - h * 0.08, z + h * 0.60), (h * 0.22, h * 0.20, h * 0.20), 8), 'leaf2')


TREES = {}                                       # piece -> (x, y, z, height, yaw)


def build_trees():
    for (k, i), gd in GARDENS.items():
        x, y, z, h, yaw = gd['tree']
        p = f'tr{k}_{i}'
        tree_proxy(p, x, y, z, h)
        TREES[p] = (x, y, z, h, yaw)
    for j, (x, y) in enumerate(STREET_TREES):
        p = f'st{j}'
        h = 5.2 + 0.4 * (j % 3)
        tree_proxy(p, x, y, 0.0, h)
        TREES[p] = (x, y, 0.0, h, (j * 83) % 360)


# ------------------------------------------------------------------------------------------- the section's turf, ghosts, digging
def build_section_bits(rng):
    k, i = SEC
    x0, x1 = hx(i)
    yf, yg = SB * k - SB, SB * k
    z = FZ(k)
    add('roofglow', box(x0 + 0.02, yf + 0.02, z + 0.004, x1 - 0.02, yg - 0.02, z + 0.012), 'roofglow')
    add('turf', box(x0 + 0.004, yf + 0.55, z + 0.004, x1 - 0.004, yg - 1.6, z + 0.06), 'turf')
    add('turfroll', tube([(x0 + 0.05, 0, 0), (x1 - 0.05, 0, 0)], 0.16, 14), 'turf')


GHOST_HOMES = []
GHOST_CARS = []


def build_ghosts():
    for r in range(NT):                                          # 60 ghost homes hovering over the plot
        p = f'gh{r}'
        for i in range(NX):
            x0, x1 = hx(i)
            y0 = 1.0 + 5.4 * r
            add(p, box(x0 + 0.45, y0, 9.0, x1 - 0.45, y0 + 4.2, 11.6), 'ghost')
            add(p, box(x0 + 0.55, y0 - 0.02, 9.25, x1 - 0.55, y0 + 0.01, 11.35), 'ghost_line')
        GHOST_HOMES.append(p)
    for r in range(NT):                                          # 60 ghost cars on the ground
        p = f'gc{r}'
        for i in range(NX):
            car(p, hx(i)[0] + HW / 2, 1.6 + 5.4 * r, 0.0, 0.0, None, ghost=True)
        GHOST_CARS.append(p)
    # the ghost basement under the plot (two levels)
    add('gbase', box(PIT[0] + 0.1, -4.95, PIT[4] + 0.1, PIT[1] - 0.1, PIT[3] - 0.1, -0.12), 'ghost_b')
    add('gbase', box(PIT[0] + 0.2, -4.9, -3.75, PIT[1] - 0.2, PIT[3] - 0.2, -3.45), 'ghost_line')


EXC = dict(x=56.2, y=-1.2, yaw=-90.0)            # the excavator stands at the front of the plot, facing west


def build_excavator():
    x, y = EXC['x'], EXC['y']
    for sy in (-1.0, 1.0):
        add('exc', rbox((x, y + sy, 0.42), (3.6, 0.62, 0.80), 0.30, 4), 'exc_track')
    add('exc', box(x - 1.3, y - 1.25, 0.82, x + 1.3, y + 1.25, 1.10), 'exc_track')
    add('exc_top', rbox((x + 0.25, y, 1.65), (2.6, 2.3, 1.10), 0.12, 3), 'exc_body')
    add('exc_top', rbox((x - 0.55, y + 0.55, 2.55), (1.15, 1.05, 1.10), 0.10, 3), 'exc_body')
    add('exc_top', box(x - 1.12, y + 0.10, 2.20, x - 1.10, y + 1.0, 2.95), 'car_glass')
    add('exc_top', rbox((x + 1.25, y, 1.75), (0.6, 2.25, 0.95), 0.10, 3), 'exc_track')
    # boom (pivot at the front of the house), stick, bucket: each its own piece, posed in the timeline
    add('exc_boom', rbox((x - 2.1, y - 0.55, 2.7), (3.0, 0.32, 0.42), 0.10, 3), 'accent')
    add('exc_stick', rbox((x - 3.55, y - 0.55, 1.65), (0.30, 0.28, 2.3), 0.08, 3), 'accent')
    add('exc_bucket', rbox((x - 3.70, y - 0.55, 0.45), (0.70, 0.80, 0.55), 0.10, 3), 'exc_track')
    add('exc_load', ellipsoid((x - 3.70, y - 0.55, 0.78), (0.32, 0.36, 0.20), 8), 'dirt')
    for q in range(3):                                           # the spoil heap grows by landing loads
        add(f'heap{q}', ellipsoid((x - 2.0 + 0.3 * q, y + 3.8 + 0.2 * q, 0.0), (1.2 - 0.25 * q, 1.0 - 0.2 * q, 0.55 + 0.3 * q), 10), 'dirt')


EXC_PIV = (EXC['x'] - 0.65, EXC['y'] - 0.55, 2.2)          # boom pivot
STICK_PIV = (EXC['x'] - 3.55, EXC['y'] - 0.55, 2.75)        # stick pivot (boom tip)
BUCKET_PIV = (EXC['x'] - 3.60, EXC['y'] - 0.55, 0.62)       # bucket pivot (stick tip)


# ------------------------------------------------------------------------------------------- the hero home (inside)
HK, HI = HERO
HX0, HX1 = hx(HI)[0] + 0.124, hx(HI)[1] - 0.124
HY0, HY1 = hy(HK)
HZ = FZ(HK)
HZC = HZ + CH
SWY = (HY0 + 5.60, HY0 + 6.05)                   # storage wall back / front plane (y): it faces the glass (-y)
SWX = [HX0 + 0.02 + 1.03 * q for q in range(6)]  # five modules
SWZ = [HZ + 0.10 + 0.40 * q for q in range(7)] + [HZC - 0.02]
SWD = ((0, 'L'), (0, 'R'), (4, 'L'), (4, 'R'))
SWDR = ((2, 0), (2, 1))
DR_OUT = 0.42
KX = (HX1 - 0.62, HX1)                           # kitchen run on the east wall
KY = (HY0 + 1.80, HY0 + 5.00)
KWT = HZ + 0.90
KUC = (HY0 + 3.30, HY0 + 4.40, HZ + 1.55, HZ + 2.25)   # lift-up upper cabinet y0, y1, z0, z1
KD = (HZ + 0.50, HZ + 0.82)
BLIND = (HX0, HX0 + 1.70)                        # a venetian blind on the west pane (slatted sun)


def build_hero(rng):
    p = 'hero'
    k, i = HERO
    sh = home_shell(p, k, i, rng)
    home_glass(p, sh, skip_door=True)
    a = sh['x0'] + 2 * sh['w'] + 0.03; b = sh['x0'] + 3 * sh['w']
    pane('herodoor', 'y', sh['fy'] - 0.05, a, b, sh['z0'] + 0.07, sh['zc'] - 0.06)
    add('herodoor', box(a, sh['fy'] - 0.08, sh['z0'] + 0.07, a + 0.05, sh['fy'] - 0.02, sh['zc'] - 0.06), 'frame')
    add(p, box(HX0 + 0.9, HY0 + 1.2, HZC - 0.03, HX1 - 0.9, HY0 + 2.0, HZC - 0.012), 'glow')
    # the room behind the storage wall: closed off
    add(p, box(HX0, SWY[1] + 0.004, HZ, HX1, SWY[1] + 0.12, HZC), 'white_in')
    # storage wall carcass
    s = 'sw'
    y0, y1 = SWY
    for x in SWX:
        add(s, box(x - 0.009, y0, HZ, x + 0.009, y1, HZC - 0.004), 'white_cab')
    add(s, box(SWX[0], y0, HZ, SWX[-1], y1 - 0.03, SWZ[0]), 'white_cab')
    add(s, box(SWX[0] + 0.009, y1 - 0.004, HZ + 0.004, SWX[-1] - 0.009, y1, HZC - 0.01), 'cab_in')
    cx = lambda q: (SWX[q] + SWX[q + 1]) / 2
    ym = (y0 + y1) / 2
    for q in range(5):
        for lv in range(1, 7):
            if q == 2 and lv == 1:
                continue
            add(s, box(SWX[q] + 0.009, y0, SWZ[lv] - 0.018, SWX[q + 1] - 0.009, y1 - 0.012, SWZ[lv]), 'cab_in' if q in (0, 4) else 'oak_x')
    linen = [[(246, 244, 240), (196, 210, 190), (150, 172, 196)], [(236, 170, 170), (246, 244, 240), (230, 214, 190)],
             [(150, 172, 196), (240, 214, 140), (246, 244, 240)], [(110, 170, 120), (236, 128, 110), (246, 244, 240)]]
    c = 'swc0'                                                                   # behind doors: linen, towels, baskets
    for lv in range(0, 6):
        for q2, xx in enumerate((cx(0) - 0.24, cx(0) + 0.24)):
            if lv == 3 and q2 == 1:
                add(c, rbox((xx, ym, SWZ[lv] + 0.13), (0.42, 0.34, 0.26), 0.03, 3), 'c_tan')
                continue
            kp.folded(c, xx, ym, SWZ[lv], (0.42, 0.32, 0.05), linen[(lv + q2) % 4], 5, rng, axis='x',
                      tex='knitted_fleece' if lv % 2 else 'cotton_jersey', prints=([None, 'stripes', None] if (lv + q2) % 3 == 0 else None))
    c = 'swc1'                                                                   # open: books and boxes
    for lv in range(0, 7):
        if lv in (2, 5):
            for q2 in range(3):
                kp.boxed(c, (cx(1) - 0.31 + 0.31 * q2, ym, SWZ[lv]), (0.29, 0.32, 0.27), print_=('geo', 'check', 'stripes')[q2],
                         palette=('fresh', 'pastel', 'earth')[q2], seed=215 + q2 + lv)
        else:
            kp.books(c, SWX[1] + 0.03, y0 + 0.02, SWZ[lv], 24 if lv % 2 else 14, rng, along='x', depth=0.26, h=(0.24, 0.33))
            if lv % 2 == 0:
                add(c, rbox((cx(1) + 0.28, ym, SWZ[lv] + 0.12), (0.36, 0.32, 0.24), 0.03, 3), 'c_tan')
    c = 'swc2'                                                                   # above the drawers: records, plants, boxes
    for lv in range(2, 7):
        if lv == 3:
            plant(c, cx(2), ym, SWZ[lv], 0.07, 0.12, rng, n=10)
            kp.books(c, SWX[2] + 0.04, y0 + 0.02, SWZ[lv], 7, rng, along='x', depth=0.24, h=(0.22, 0.3))
        elif lv == 5:
            for q2 in range(14):
                xx = SWX[2] + 0.06 + q2 * 0.064
                m = kp.print_mat(f'rec{q2 % 8}', ('geo', 'dots', 'waves', 'stripes', 'confetti', 'check', 'leaves', 'motif')[q2 % 8],
                                 ('fresh', 'fresh', 'pastel', 'earth', 'pastel', 'earth', 'navy', 'pastel')[q2 % 8], seed=300 + q2 % 8, tile=(0.31, 0.31))
                add(c, xform(box(-0.003, -0.155, 0, 0.003, 0.155, 0.31), T(xx, ym, SWZ[lv]) @ R('y', 0.08 * math.sin(q2 * 1.7))), m)
        else:
            for q2 in range(3):
                kp.boxed(c, (cx(2) - 0.31 + 0.31 * q2, ym, SWZ[lv]), (0.29, 0.32, 0.27), print_=('dots', 'geo', 'check')[q2],
                         palette=('fresh', 'fresh', 'pastel')[q2], seed=235 + q2 + lv)
    c = 'swc3'
    for lv in range(0, 7):
        if lv == 3:
            add(c, box(cx(3) - 0.2, y0 + 0.04, SWZ[lv], cx(3) + 0.2, y0 + 0.07, SWZ[lv] + 0.34), 'oak_y')
            add(c, box(cx(3) - 0.18, y0 + 0.07, SWZ[lv] + 0.02, cx(3) + 0.18, y0 + 0.075, SWZ[lv] + 0.32), 'print_art')
        elif lv == 1:
            for q2 in range(2):
                add(c, rbox((cx(3) - 0.22 + 0.44 * q2, ym, SWZ[lv] + 0.13), (0.40, 0.32, 0.26), 0.03, 3), 'c_tan')
        else:
            kp.books(c, SWX[3] + 0.03, y0 + 0.02, SWZ[lv], 22 if lv % 2 == 0 else 12, rng, along='x', depth=0.24, h=(0.22, 0.33))
    c = 'swc4'                                                                   # behind doors: games and boxes, jars
    for lv in range(0, 6):
        if lv % 2:
            for q2 in range(4):
                for st_ in range(3):
                    kp.boxed(c, (SWX[4] + 0.14 + 0.24 * q2, ym, SWZ[lv] + 0.08 * st_), (0.22, 0.30, 0.075),
                             print_=('geo', 'confetti', 'dots', 'stripes')[(q2 + lv + st_) % 4],
                             palette=('pastel', 'earth', 'fresh', 'fresh')[(q2 + st_) % 4], seed=240 + 4 * lv + q2 + 20 * st_)
        else:
            for q2 in range(6):
                kp.jar(c, (SWX[4] + 0.12 + 0.16 * q2, ym, SWZ[lv]), r=0.06, h=0.22,
                       fill=('pasta', 'beans', 'candy', 'rice', 'coffee', 'lentils')[(q2 + lv) % 6])
    for (q, sd) in SWD:                                                          # oak doors (built closed)
        xa, xb = SWX[q] + 0.012, SWX[q + 1] - 0.012
        xm = (xa + xb) / 2
        a, b_ = (xa, xm - 0.002) if sd == 'L' else (xm + 0.002, xb)
        d = f'swd{q}{sd}'
        add(d, box(a, y0 - 0.024, HZ + 0.10, b_, y0 - 0.002, HZC - 0.012), 'oak_z')
        hx_ = b_ - 0.035 if sd == 'L' else a + 0.035
        add(d, box(hx_ - 0.006, y0 - 0.034, HZ + 1.05, hx_ + 0.006, y0 - 0.024, HZ + 1.45), 'brass')
    for (q, lv) in SWDR:                                                         # two deep drawers (packed)
        xa, xb = SWX[q] + 0.012, SWX[q + 1] - 0.012
        za, zb = SWZ[lv] + 0.004, SWZ[lv + 1] - 0.016
        d = f'swdr{q}{lv}'
        add(d, box(xa, y0 - 0.024, za, xb, y0 - 0.002, zb), 'oak_x')
        add(d, box((xa + xb) / 2 - 0.10, y0 - 0.034, zb - 0.06, (xa + xb) / 2 + 0.10, y0 - 0.024, zb - 0.045), 'brass')
        add(d, box(xa + 0.02, y0 - 0.002, za + 0.01, xb - 0.02, y1 - 0.03, za + 0.024), 'cab_in')
        for bb in (box(xa + 0.02, y0, za + 0.024, xa + 0.034, y1 - 0.03, zb - 0.06), box(xb - 0.034, y0, za + 0.024, xb - 0.02, y1 - 0.03, zb - 0.06),
                   box(xa + 0.034, y1 - 0.044, za + 0.024, xb - 0.034, y1 - 0.03, zb - 0.06)):
            add(d, bb, 'cab_in')
        c = f'swdrc{q}{lv}'
        zc0 = za + 0.024
        if lv == 0:                                                              # toys: blocks and balls
            for q2 in range(4):
                for r_ in range(2):
                    add(c, rbox((xa + 0.13 + 0.22 * q2, ym - 0.08 + 0.17 * r_, zc0 + 0.07), (0.15, 0.15, 0.14), 0.02, 2),
                        ('c_coral', 'c_blue', 'c_yel', 'c_grn', 'c_lilac', 'c_teal', 'c_pink', 'c_red')[(q2 + 3 * r_) % 8])
            add(c, ellipsoid((xa + 0.5, ym, zc0 + 0.24), (0.11, 0.11, 0.11), 12), 'c_red')
        else:                                                                    # knitwear, rolled
            for q2 in range(4):
                for r_ in range(2):
                    add(c, tube([(xa + 0.12 + 0.22 * q2, ym - 0.14, zc0 + 0.06 + 0.11 * r_), (xa + 0.12 + 0.22 * q2, ym + 0.12, zc0 + 0.06 + 0.11 * r_)],
                                0.055, 12), ('c_coral', 'cush_b', 'throw', 'c_yel', 'c_lilac', 'c_grn', 'c_pink', 'c_teal')[(2 * q2 + r_) % 8])
    # kitchen run (east wall): base units, marble top, open shelf, a lift-up cabinet, a drawer
    x0k, x1k = KX
    y0k, y1k = KY
    kk_ = 'kit'
    add(kk_, box(x0k, y0k, HZ + 0.10, x1k - 0.01, y1k, KWT - 0.04), 'white_cab')
    add(kk_, box(x0k + 0.05, y0k, HZ + 0.02, x1k - 0.01, y1k, HZ + 0.10), 'white_in')
    add(kk_, box(x0k - 0.02, y0k - 0.02, KWT - 0.04, x1k - 0.004, y1k + 0.02, KWT), 'marble')
    for yy in np.arange(y0k + 0.60, y1k - 0.1, 0.60):
        add(kk_, box(x0k - 0.006, yy - 0.002, HZ + 0.12, x0k, yy + 0.002, KWT - 0.06), 'cab_in')
    add(kk_, box(x1k - 0.30, y0k, HZ + 1.42, x1k - 0.004, KUC[0] - 0.05, HZ + 1.45), 'oak_y')     # open shelf
    for q in range(4):
        kp.jar(kk_, (x1k - 0.15, y0k + 0.12 + 0.17 * q, HZ + 1.45), r=0.055, h=0.18, fill=('pasta', 'beans', 'coffee', 'lentils')[q])
    add(kk_, box(x1k - 0.30, KUC[1] + 0.05, HZ + 1.42, x1k - 0.004, y1k, HZ + 1.45), 'oak_y')
    for (ya, yb) in ((y0k, KUC[0] - 0.05), (KUC[1] + 0.05, y1k)):                   # a second open shelf, full
        add(kk_, box(x1k - 0.30, ya, HZ + 1.92, x1k - 0.004, yb, HZ + 1.95), 'oak_y')
        n_ = int((yb - ya) / 0.15)
        for q in range(n_):
            yy = ya + 0.08 + 0.15 * q
            if q % 3 == 2:
                plates(kk_, x1k - 0.15, yy, HZ + 1.95, 0.065, 4, ('ceramic_b', 'ceramic_s', 'ceramic')[q % 3])
            else:
                kp.jar(kk_, (x1k - 0.15, yy, HZ + 1.95), r=0.05, h=0.17, fill=('rice', 'candy', 'beans', 'pasta', 'coffee', 'lentils')[q % 6])
    for q in range(6):                                                              # utensils on a rail
        add(kk_, tube([(x1k - 0.03, KY[0] + 0.3 + 0.12 * q, HZ + 1.30), (x1k - 0.03, KY[0] + 0.3 + 0.12 * q, HZ + 1.08)], 0.008, 5),
            ('oak_z', 'chrome', 'oak_z', 'chrome', 'ceramic_s', 'oak_z')[q])
    for q in range(5):
        add(kk_, lathe([(0, HZ + 1.45), (0.07, HZ + 1.45), (0.09, HZ + 1.55), (0, HZ + 1.55)], 16, (x1k - 0.15, KUC[1] + 0.20 + 0.18 * q)),
            ('ceramic', 'ceramic_b', 'ceramic_s', 'ceramic', 'ceramic_b')[q])
    add(kk_, box(x1k - 0.34, KUC[0], KUC[2], x1k - 0.004, KUC[1], KUC[2] + 0.02), 'cab_in')       # upper cabinet carcass
    add(kk_, box(x1k - 0.34, KUC[0], KUC[3] - 0.02, x1k - 0.004, KUC[1], KUC[3]), 'cab_in')
    add(kk_, box(x1k - 0.34, KUC[0], KUC[2], x1k - 0.004, KUC[0] + 0.02, KUC[3]), 'cab_in')
    add(kk_, box(x1k - 0.34, KUC[1] - 0.02, KUC[2], x1k - 0.004, KUC[1], KUC[3]), 'cab_in')
    add(kk_, box(x1k - 0.34, KUC[0], (KUC[2] + KUC[3]) / 2 - 0.01, x1k - 0.004, KUC[1], (KUC[2] + KUC[3]) / 2 + 0.01), 'cab_in')
    c = 'kucc'
    for q in range(6):
        kp.packet(c, (x1k - 0.18, KUC[0] + 0.12 + 0.17 * q, KUC[2] + 0.02), (0.14, 0.06, 0.24),
                  print_=('confetti', 'waves', 'dots', 'geo', 'stripes', 'check')[q], palette=('snack', 'fresh', 'berry', 'snack', 'fresh', 'berry')[q], seed=400 + q)
    for q in range(5):
        kp.can(c, (x1k - 0.17, KUC[0] + 0.14 + 0.2 * q, (KUC[2] + KUC[3]) / 2 + 0.01), r=0.045, h=0.13,
               print_=('waves', 'dots', 'stripes', 'geo', 'leaves')[q], palette=('berry', 'fresh', 'snack', 'berry', 'fresh')[q], seed=420 + q)
    add('kuf', box(x0k + 0.24, KUC[0], KUC[2], x0k + 0.262, KUC[1], KUC[3]), 'oak_y')               # the lift-up front
    add('kd', box(x0k - 0.024, y0k + 0.62, KD[0], x0k - 0.002, y0k + 1.18, KD[1]), 'oak_y')         # a drawer front
    add('kd', box(x0k - 0.002, y0k + 0.64, KD[0] + 0.01, x1k - 0.06, y0k + 1.16, KD[0] + 0.024), 'cab_in')
    c = 'kdc'
    for q in range(4):
        for r_ in range(3):
            add(c, box(x0k + 0.05 + 0.12 * q, y0k + 0.66 + 0.16 * r_, KD[0] + 0.024, x0k + 0.15 + 0.12 * q, y0k + 0.80 + 0.16 * r_, KD[0] + 0.09),
                ('c_wht', 'c_blue', 'c_grn', 'c_coral', 'c_yel', 'c_lilac')[(q + r_) % 6])
    # fruit bowl and a board on the worktop
    add(kk_, box(x0k + 0.06, y0k + 2.2, KWT, x0k + 0.40, y0k + 2.7, KWT + 0.02), 'wood_board')
    for q, mm in enumerate(('lemon', 'orange', 'lemon', 'greens')):
        add(kk_, ellipsoid((x0k + 0.25 + 0.06 * (q % 2), y0k + 1.8 + 0.07 * q, KWT + 0.045), (0.045, 0.045, 0.042), 10), mm)
    # living: sofa on the west wall, rug, coffee table, floor lamp, blind
    sv = 'sofa'
    sx0 = HX0 + 0.05
    sy0, sy1 = HY0 + 1.6, HY0 + 4.2
    add(sv, rbox((sx0 + 0.46, (sy0 + sy1) / 2, HZ + 0.25), (0.92, sy1 - sy0, 0.42), 0.08, 3), 'sofa_fab')
    add(sv, rbox((sx0 + 0.12, (sy0 + sy1) / 2, HZ + 0.65), (0.24, sy1 - sy0, 0.52), 0.08, 3), 'sofa_fab')
    for (yy, mm) in ((sy0 + 0.05, 'sofa_fab'), (sy1 - 0.05, 'sofa_fab')):
        add(sv, rbox((sx0 + 0.46, yy, HZ + 0.50), (0.92, 0.18, 0.40), 0.07, 3), mm)
    pillow(sv, (sx0 + 0.32, sy0 + 0.55, HZ + 0.70), (0.44, 0.15, 0.42), 0.25, 'cush_b', yaw=math.pi / 2)
    pillow(sv, (sx0 + 0.32, sy1 - 0.55, HZ + 0.70), (0.44, 0.15, 0.42), 0.25, 'cushion_o', yaw=math.pi / 2)
    add(sv, rbox((sx0 + 0.55, sy0 + 1.3, HZ + 0.49), (0.70, 0.9, 0.04), 0.02, 2), 'throw')
    add('rug', box(HX0 + 1.2, HY0 + 1.4, HZ + 0.022, HX0 + 3.6, HY0 + 4.6, HZ + 0.032), 'rug')
    add('ctable', box(HX0 + 1.6, HY0 + 2.3, HZ + 0.36, HX0 + 2.6, HY0 + 3.4, HZ + 0.40), 'oak_x')
    for (lx, ly) in ((1.65, 2.35), (2.55, 2.35), (1.65, 3.35), (2.55, 3.35)):
        add('ctable', box(HX0 + lx - 0.02, HY0 + ly - 0.02, HZ + 0.032, HX0 + lx + 0.02, HY0 + ly + 0.02, HZ + 0.36), 'oak_z')
    add('ctable', lathe([(0, HZ + 0.40), (0.10, HZ + 0.40), (0.13, HZ + 0.46), (0, HZ + 0.46)], 16, (HX0 + 2.0, HY0 + 2.8)), 'ceramic_s')
    kp.books('ctable', HX0 + 2.25, HY0 + 2.55, HZ + 0.40, 3, rng, along='y', depth=0.2, h=(0.03, 0.04))
    add('flamp', tube([(HX0 + 0.25, HY0 + 4.6, HZ + 0.03), (HX0 + 0.25, HY0 + 4.6, HZ + 1.45)], 0.012, 6), 'brass')
    add('flamp', lathe([(0, HZ + 1.35), (0.20, HZ + 1.35), (0.13, HZ + 1.62), (0, HZ + 1.62)], 18, (HX0 + 0.25, HY0 + 4.6)), 'shade')
    add('flamp', lathe([(0, HZ + 0.03), (0.14, HZ + 0.03), (0.14, HZ + 0.05), (0, HZ + 0.05)], 16, (HX0 + 0.25, HY0 + 4.6)), 'brass')
    fy = sh['fy']
    for q in range(26):                                                          # blind slats (lower 55 percent open)
        zz = HZC - 0.10 - 0.05 * q
        add('blind', box(BLIND[0] + 0.02, fy + 0.07, zz - 0.004, BLIND[1] - 0.02, fy + 0.11, zz), 'slat')
    add('blind', box(BLIND[0], fy + 0.06, HZC - 0.10, BLIND[1], fy + 0.12, HZC - 0.05), 'white_cab')


# ------------------------------------------------------------------------------------------- the diagonal lift
def build_lift(rng):
    # the inclined truss (dusty blue), its posts to the ground, and a landing bridge to each garden
    ya, za = LIFT_A; yb, zb = LIFT_B
    d = np.array([0.0, yb - ya, zb - za]); L = np.linalg.norm(d); u = d / L
    nrm = np.array([0.0, -u[2], u[1]])
    for sx in (-0.55, 0.55):
        p0 = np.array([LIFT_X + sx, ya, za]) - nrm * 0.35
        p1 = np.array([LIFT_X + sx, yb, zb]) - nrm * 0.35
        add('lift_rail', tube([tuple(p0), tuple(p1)], 0.09, 10), 'accent')
    for s in np.linspace(0.04, 0.96, 12):
        y, z = lift_at(s)
        q0 = np.array([LIFT_X - 0.55, y, z]) - nrm * 0.35; q1 = q0 + np.array([1.1, 0, 0])
        add('lift_rail', tube([tuple(q0), tuple(q1)], 0.05, 6), 'accent')
    for y in (-2.5, 7.5, 17.5, 27.5):
        z = float(np.interp(y, [ya, yb], [za, zb]))
        add('lift_rail', box(LIFT_X - 0.16, y - 0.16, 0.0, LIFT_X + 0.16, y + 0.16, z - 0.35), 'steel_w')
    for k in range(NT):                                          # landings at the east end of each garden
        y = SB * k - 2.5; z = FZ(k)
        add('lift_rail', box(XW + 0.02, y - 0.9, z - 0.12, LIFT_X - 0.95, y + 0.9, z + 0.02), 'deck_x')
        add('lift_rail', box(XW + 0.02, y - 0.95, z + 1.02, LIFT_X - 0.95, y - 0.89, z + 1.08), 'accent')
        add('lift_rail', box(XW + 0.02, y + 0.89, z + 1.02, LIFT_X - 0.95, y + 0.95, z + 1.08), 'accent')
    # the cabin (built at the bottom stop, level floor), glass on all four sides
    y, z = lift_at(0.0)
    c = 'cabin'
    cx0, cx1, cy0, cy1 = LIFT_X - 1.25, LIFT_X + 1.25, y - 1.35, y + 1.35
    add(c, box(cx0, cy0, z, cx1, cy1, z + 0.12), 'accent')
    add(c, box(cx0, cy0, z + 2.38, cx1, cy1, z + 2.56), 'accent')
    for (xx, yy) in ((cx0, cy0), (cx1 - 0.08, cy0), (cx0, cy1 - 0.08), (cx1 - 0.08, cy1 - 0.08)):
        add(c, box(xx, yy, z + 0.12, xx + 0.08, yy + 0.08, z + 2.38), 'accent')
    pane(c, 'x', cx0 + 0.04, cy0 + 0.08, cy1 - 0.08, z + 0.12, z + 2.38)
    pane(c, 'x', cx1 - 0.04, cy0 + 0.08, cy1 - 0.08, z + 0.12, z + 2.38)
    pane(c, 'y', cy0 + 0.04, cx0 + 0.08, cx1 - 0.08, z + 0.12, z + 2.38)
    pane(c, 'y', cy1 - 0.04, cx0 + 0.08, cx1 - 0.08, z + 0.12, z + 2.38)
    add(c, box(cx0 + 0.2, cy0 + 0.2, z + 2.36, cx1 - 0.2, cy1 - 0.2, z + 2.38), 'glow')


# ------------------------------------------------------------------------------------------- people
W1 = W2 = M1 = P4 = None
LOOK_W1 = dict(skin=(226, 186, 156), top=(150, 172, 196), bottom=(236, 232, 224), shoes=(244, 244, 242), sole=(250, 250, 250),
               hair=(92, 64, 46), hair_style='long', sleeves='long')
LOOK_W2 = dict(skin=(196, 150, 118), top=(176, 196, 168), bottom=(70, 86, 116), shoes=(244, 244, 242), sole=(250, 250, 250),
               hair=(40, 32, 28), hair_style='bun', sleeves='short')
LOOK_M1 = dict(skin=(214, 170, 140), top=(196, 210, 190), bottom=(150, 140, 126), shoes=(240, 238, 234), sole=(250, 250, 250),
               hair=(70, 54, 42), hair_style='short', sleeves='short')
EXTRAS = []                                      # static people on far terraces (rear / 3/4 views)


def build_people():
    global W1, W2, M1
    W1 = fg.Person('w1', 'woman', look=LOOK_W1).build('stand', at=(hx(SEC[1])[0] + 4.2, SB * SEC[0] + 1.2, 180.0), floor=FZ(SEC[0]) + 0.022)
    W2 = fg.Person('w2', 'woman', look=LOOK_W2).build('stand', at=(HX1 - 0.95, HY0 + 4.8, 70.0), floor=HZ + 0.022)
    M1 = fg.Person('m1', 'man', look=LOOK_M1).build('stand', at=(hx(HI)[0] + 2.0, HY0 - 1.0, 160.0), floor=HZ + 0.07)
    global P4
    k1, i1 = 1, SEC[1]
    P4 = fg.Person('p4', 'man', look=dict(skin=(200, 160, 128), top=(240, 214, 140), bottom=(80, 90, 110), shoes=(244, 244, 242),
                                         sole=(250, 250, 250), hair=(50, 40, 32), hair_style='short'))
    P4.build(P4.sit_pose(0.45), at=(hx(i1)[0] + 1.9, hy(k1)[0] + 4.30, 180.0), seat=FZ(k1) + 0.45)
    looks = [dict(top=(214, 170, 150), bottom=(236, 232, 224), hair=(60, 46, 36), hair_style='pony'),
             dict(top=(120, 150, 180), bottom=(80, 86, 96), hair=(48, 40, 34), hair_style='short'),
             dict(top=(240, 214, 140), bottom=(236, 236, 230), hair=(110, 80, 56), hair_style='long'),
             dict(top=(150, 172, 196), bottom=(236, 232, 224), hair=(70, 50, 38), hair_style='bun')]
    spots = [((4, 2), 'woman', 200.0, 'stand'), ((1, 3), 'man', 160.0, 'sit'), ((3, 7), 'girl', 190.0, 'stand'), ((1, 8), 'woman', 215.0, 'stand')]
    for j, ((k, i), kind, yaw, pose) in enumerate(spots):
        x0, x1 = hx(i)
        x = x0 + (3.4 if (i + k) % 2 == 0 else 2.6)
        y = SB * k - 2.6
        lk = dict(looks[j]); lk.update(skin=(210, 170, 140), shoes=(244, 244, 242), sole=(250, 250, 250))
        if pose == 'sit':
            f = fg.Person(f'ex{j}', kind, look=lk)
            f.build(f.sit_pose(0.46), at=(x0 + (3.6 if (i + k) % 2 == 0 else 1.9) + 0.72, SB * k - 0.85, 270.0), seat=FZ(k) + 0.5)
        else:
            f = fg.Person(f'ex{j}', kind, look=lk).build('stand', at=(x, y, yaw), floor=FZ(k) + 0.06)
        EXTRAS.append(f)


# ------------------------------------------------------------------------------------------- build
def build():
    materials()
    rng = np.random.default_rng(23)
    build_ground(rng)
    if not BLENDER_RUN:
        for bb in (box(-600, 800, -40, 600, 802, 400), box(-600, -600, -40, 600, -598, 400), box(-602, -600, -40, -600, 802, 400),
                   box(600, -600, -40, 602, 802, 400), box(-600, -600, 398, 600, 802, 400)):
            add('skybox', bb, 'sky')
    build_carpark(rng)
    build_cars(rng)
    build_homes(rng)
    build_hero(rng)
    build_gardens(rng)
    build_trees()
    build_section_bits(rng)
    build_ghosts()
    build_excavator()
    build_lift(rng)
    for q in range(6):
        card(f'dust{q}', 'dust')
    add('_t', (np.array([[[0, 0, -50.0], [0.001, 0, -50.0], [0, 0.001, -50.0]]]), np.array([[[0, 0, 1.0]] * 3])), 'white_in')
    build_people()
    if ph is not None and KIT:
        kit_looks()
        ph.model('hplant', 'potted_plant_01', at=(HX1 - 0.45, HY0 + 1.0, HZ + 0.022), height=1.25, yaw=40, proxy_mat='leaf2')
        ph.model('gplant', 'potted_plant_02', at=(hx(HI)[0] + 0.7, HY0 - 1.1, HZ + 0.07), height=0.80, yaw=10, proxy_mat='leaf2')
        ph.model('hbowl', 'wooden_bowl_01', at=(HX0 + 2.15, HY0 + 2.95, HZ + 0.40), size=0.28, proxy_mat='wood_board')
        ph.model('hfruit', 'food_apple_01', at=(HX0 + 2.15, HY0 + 2.95, HZ + 0.43), height=0.08, proxy_mat='c_red')
        ph.model('hvase', 'ceramic_vase_01', at=((SWX[3] + SWX[4]) / 2 + 0.25, (SWY[0] + SWY[1]) / 2, SWZ[5]), height=0.28, proxy_mat='ceramic')
        ph.model('hbask', 'wicker_basket_02', at=((SWX[1] + SWX[2]) / 2 - 0.2, (SWY[0] + SWY[1]) / 2, SWZ[4]), size=0.34, proxy_mat='c_tan')
        ph.model('splant', 'potted_plant_04', at=(KX[0] + 0.25, KY[0] + 0.25, KWT), height=0.30, yaw=20, proxy_mat='leaf2')
        ph.fetch_model('island_tree_02')
        ph.USED['island_tree_02'] = 'model'
        ph.USED[HDRI] = 'hdri'
        ph.credits(HERE)


# ------------------------------------------------------------------------------------------- camera
def P(x, y, z, yaw, pitch, vf=60.0):
    return dict(pos=(x, y, z), yaw=yaw, pitch=pitch, vf=vf)


def look(x, y, z, tx, ty, tz, vf=60.0):
    dx, dy, dz = tx - x, ty - y, tz - z
    return P(x, y, z, math.degrees(math.atan2(dx, dy)), math.degrees(math.atan2(dz, math.hypot(dx, dy))), vf)


# stations: (t0, t1, (start, end), cut-in?)
HK_ = FZ(HK)
ST = [
    (0.00, 4.55, (look(47.5, -7.0, 5.0, 38.0, 8.0, 6.0, 66), look(72.0, -30.0, 11.0, 24.0, 16.0, 10.0, 52)), False),      # 0 hook
    (4.75, 8.50, (look(72.0, -38.0, 28.0, 27.0, 14.0, 4.0, 58), look(56.0, -24.0, 17.0, 27.0, 14.0, 5.0, 56)), True),      # 1 the plot
    (8.70, 13.55, (look(63.0, -16.0, 10.0, 45.0, 8.0, -3.0, 60), look(52.0, -14.5, 5.5, 40.0, 8.0, -4.0, 58)), True),       # 2 x-ray dig
    (13.60, 18.30, (look(68.0, -27.0, 19.0, 28.0, 12.0, 3.0, 58), look(50.0, -15.5, 7.0, 30.0, 4.0, 1.5, 58)), True),    # 3 car park
    (18.50, 23.90, (look(50.0, -14.0, 4.0, 34.0, 10.0, 9.0, 62), look(74.0, -32.0, 12.0, 26.0, 15.0, 9.0, 56)), False),    # 4 homes land
    (24.05, 29.00, (look(-16.5, 8.2, 11.6, 4.0, 8.8, 10.2, 31), look(-13.5, 8.6, 11.3, 4.0, 8.4, 10.4, 27)), True),     # 5 section
    (29.15, 31.40, (look(66.0, -26.0, 30.0, 26.0, 16.0, 9.0, 52), look(72.0, -30.0, 12.0, 24.0, 16.0, 10.0, 52)), False),    # 6 cascade
    (31.55, 33.40, (look(38.6, 5.4, HK_ + 1.75, 33.4, 9.6, HK_ + 0.7, 64), look(36.6, 6.9, HK_ + 1.6, 35.2, 14.0, HK_ + 1.2, 64)), True),  # 7 garden
    (33.55, 35.80, (look(35.1, 10.3, HK_ + 1.5, 35.1, 16.0, HK_ + 1.25, 86), look(35.0, 10.8, HK_ + 1.45, 35.1, 16.0, HK_ + 1.15, 80)), False),  # 8 storage
    (35.95, 37.00, (look(34.9, 11.7, HK_ + 1.45, 37.4, 13.9, HK_ + 1.0, 66), look(35.3, 12.0, HK_ + 1.40, 37.4, 14.5, HK_ + 1.0, 64)), False),  # 9 kitchen
    (37.15, 38.80, (look(34.0, 15.0, HK_ + 1.6, 35.0, 8.0, HK_ + 0.9, 68), look(33.9, 14.4, HK_ + 1.55, 35.4, 8.0, HK_ + 0.9, 66)), False),    # 10 out to the garden
    (38.95, 42.90, (look(84.0, -22.0, 7.0, LIFT_X, -5.0, 2.5, 58), look(84.0, 8.0, 27.0, LIFT_X, 25.0, 23.0, 58)), True),  # 11 the lift
    (43.05, DUR, (look(74.0, -31.0, 11.5, 24.0, 16.0, 10.0, 52), look(69.0, -27.5, 12.0, 24.0, 16.0, 10.2, 51)), True),        # 12 final wide
]
SHAKES = ((0.22, 1.2), (13.88, 0.9), (12.30, 1.0))
PAN = 14.0


def pan_of(i):
    if i in (0, len(ST) - 1, 7, 8, 9, 10):            # the hook, the final wide and the interior keep their framing
        return 0.0
    return PAN * (1 if i % 2 else -1)


def _pose(a, b, s):
    c = lerp_cam(a, b, s, lift=0.0)
    c['vfov'] = a['vf'] + (b['vf'] - a['vf']) * s
    return c


def shake(c, t):
    for t0, amp in SHAKES:
        tau = t - t0
        if 0 < tau < 0.5:
            k = amp * math.exp(-tau / 0.10)
            p = np.array(c['pos']) + 0.05 * k * np.array([math.sin(2 * math.pi * 17 * tau), 0.4 * math.cos(2 * math.pi * 13 * tau),
                                                            math.sin(2 * math.pi * 23 * tau + 0.6)])
            c = dict(c); c['pos'] = tuple(p); c['pitch'] = c['pitch'] + 0.6 * k * math.sin(2 * math.pi * 19 * tau)
    return c


def camera(t):
    if REST and REST_CAM:
        q = [float(v) for v in REST_CAM.split(';')[min(int(t), REST_CAM.count(';'))].split(',')]
        c = look(*q[:6], q[6] if len(q) > 6 else 60); c['vfov'] = c.pop('vf')
        return c
    if REST:
        st = ST[min(len(ST) - 1, int(t))][2]
        c = dict(st[1] if REST_END else st[0])
        c['vfov'] = c.pop('vf')
        return c
    if ST[11][0] <= t < ST[11][1]:                    # the lift: track the cabin at 3/4, close
        s = smooth(c01((t - LIFT_T[0]) / (LIFT_T[1] - LIFT_T[0])))
        y, z = lift_at(s)
        u = c01((t - ST[11][0]) / (ST[11][1] - ST[11][0]))
        c = look(LIFT_X + 14.5 - 2.0 * u, y - 10.5 + 3.0 * u, z + 2.8, LIFT_X - 1.5, y + 2.0, z + 1.0, 50)
        c['vfov'] = c.pop('vf')
        return c
    for i, (t0, t1, (a, b), _) in enumerate(ST):
        if t < t1 or i == len(ST) - 1:
            u = c01((t - t0) / (t1 - t0))
            if i == len(ST) - 1:
                s = math.sin(math.pi * u / 2)
            elif i == 0:                                     # the hook: a fast swoop up and back (85% by 3 s), then a slow drift
                s = 0.86 * (1 - (1 - min(1.0, u / 0.66)) ** 2.6) + 0.14 * u
            else:
                s = 0.55 * u + 0.45 * (1 - (1 - u) ** 3)
            c = _pose(a, b, s)
            c['yaw'] += pan_of(i) * (s - 0.5)
            return shake(c, t)
        n0, _, (na, nb), cut = ST[i + 1]
        if t < n0:
            A, Bc = _pose(a, b, 1.0), _pose(na, nb, 0.0)
            A['yaw'] += pan_of(i) * 0.5
            Bc['yaw'] -= pan_of(i + 1) * 0.5
            if cut:
                return A if t < (t1 + n0) / 2 else Bc
            u = smooth((t - t1) / (n0 - t1))
            c = lerp_cam(A, Bc, u, lift=1.0)
            c['vfov'] = A['vfov'] + (Bc['vfov'] - A['vfov']) * u
            return c
    return _pose(*ST[-1][2], 1.0)


# ------------------------------------------------------------------------------------------- beat sheet (seconds)
# voice (voice_timing.json): L1 0.15  L2 4.79  L3 8.70  L4 13.77  L5 18.51  L6 24.07  L7 29.15  L8 33.58  L9 38.95
HOOK_T = 0.22                                    # the close tree lands
CAR_IN = 3.30                                    # a car rolls into the car park ("...car park?")
GH_T = [5.35 + 0.20 * r for r in range(NT)]      # ghost homes appear row by row ("lots of homes")
GC_T = [6.95 + 0.17 * r for r in range(NT)]      # ghost cars appear ("parking for every one")
XRAY_T = (8.75, 9.25)                            # the street chunk fades: section view
SINK_T = (9.30, 10.75)                           # ghost cars sink into the ghost basement
DIG = [(10.40, 11.70), (11.75, 12.95)]           # two slow scoops (down, up, swing, dump)
RED_T = (12.25, 12.55)                           # the basement turns coral ("really expensive")
REW_T = (13.05, 13.55)                           # rewind: ghosts lift and fade, the excavator leaves
XRAY_END = (13.40, 13.75)
CP0_T = 13.88                                    # the ground slab
CPL_T = [14.55 + 0.32 * m for m in range(NT)]    # each level (columns + slab) lands
FRONT_CARS_T = 16.20                             # the front row rolls in
TIER_T = [18.80 + 0.80 * k for k in range(NT)]   # the homes land tier by tier
EW_FADE = (24.15, 24.65)                         # the section's end walls fade
GLOW_T = (25.35, 26.35)                          # "the roof of each home"
TURF_T = (26.35, 27.55)                          # the turf rolls out
SECF_T = (27.60, 27.75, 28.05)                   # planter base, tree, chairs
SECDOOR_T = (28.15, 28.55)
W1_WALK = [(28.30, (hx(SEC[1])[0] + 4.25, SB * SEC[0] + 0.85, 180.0)), (29.05, (hx(SEC[1])[0] + 3.8, SB * SEC[0] - 0.6, 200.0))]
CASCADE_T = (29.30, 31.30)                       # every other garden lands, west from the east end
SUN_SWEEP = (29.20, 31.40)
HERO_T = dict(sofa=33.75, rug=33.85, ctable=33.95, sw=33.50, kit=33.65, flamp=34.05, blind=34.15)
SWD_OPEN = {'0': (34.30, 34.60, 39.6, 39.8), '4': (34.65, 34.95, 39.6, 39.8)}
SWDR_OPEN = {(2, 0): (35.00, 35.25, 39.6, 39.8), (2, 1): (35.30, 35.55, 39.6, 39.8)}
KUF_OPEN = (36.25, 36.55, 39.6, 39.8)
KD_OPEN = (36.50, 36.75, 39.6, 39.8)
HDOOR_T = (37.55, 37.95)
W2_WALK = [(37.15, (HX1 - 0.95, HY0 + 4.8, 70.0)), (38.10, (HX0 + 3.9, HY0 + 0.9, 180.0)), (38.95, (HX0 + 4.1, HY0 - 0.8, 200.0))]
LIFT_T = (39.40, 42.80)
FINAL_T = 43.05
BUILD_GONE = (4.62, 14.00)                       # the finished building is hidden from the rewind until it is rebuilt


# ------------------------------------------------------------------------------------------- lights (fixed slots)
LSKY = (2.4, 2.6, 3.0)
LSUN = (26000.0, 25000.0, 23000.0)
LFILL = (1.9, 1.88, 1.85)


def kk(L, f):
    return tuple(v * f for v in L)


def ramp(t, on, off=1e9, r=0.08):
    return c01((t - on) / r) * (1 - c01((t - off) / r))


def inside(t):
    c = camera(t)['pos']
    return 1.0 if (HX0 < c[0] < HX1 and HY0 + 0.1 < c[1] < HY1 and HZ < c[2] < HZC) else 0.0


def lights(mats4, vis):
    t = mats4['_t'][0, 3] if '_t' in mats4 else 0.0
    R_ = 1.0 if REST else 0.0
    pv = 0.0 if BLENDER_RUN else 1.0
    Ls = []
    Ls.append(rect_light((-900.0, -700.0, 390.0), (0.0, 1600.0, 0.0), (1800.0, 0.0, 0.0), kk(LSKY, pv), always=1))         # 0 sky (preview)
    sc = np.array([27.0, 15.0, 0.0]) - SUN_DIR * 120.0
    Ls.append(spot_rect(tuple(sc), tuple(SUN_DIR), 2.4, kk(LSUN, pv), 0.0))                                      # 1 sun (preview)
    cp = max(R_, c01((t - CPL_T[0]) / 0.3))
    for j in range(NT):                                                                                            # 2-7 car park levels
        ly0 = -5.0 if j == 0 else SB * j + SB
        Ls.append(rect_light((1.0, ly0 + 0.6, (j + 1) * HT - 0.34), (XW - 2.0, 0, 0), (0, YB - ly0 - 1.2, 0), kk(LFILL, (1.3 if j == 0 else 0.8) * cp)))
    hero_on = max(R_, max(c01((t - 33.3) / 0.3) * (1 - c01((t - 39.2) / 0.3)), 0.0))
    Ls.append(facing(((HX0 + HX1) / 2, HY0 + 1.0, HZC - 0.3), (0, 1, -0.5), 4.0, 1.4, kk(LFILL, 1.6 * hero_on)))     # 8 hero: fill on the storage wall
    Ls.append(facing((HX0 + 2.6, HY0 + 4.6, HZC - 0.25), (0, -0.3, -1), 3.0, 1.6, kk(LFILL, 0.7 * hero_on)))          # 9 hero: down fill
    sec_on = max(R_, ramp(t, 23.9, 29.3, 0.3))
    x0s = hx(SEC[1])[0]
    for k in (1, 2):                                                                                               # 10-11 section fills
        Ls.append(facing((x0s - 1.2, SB * k + 4.5, FZ(k) + 1.6), (1, 0, -0.2), 6.0, 2.2, kk(LFILL, 1.5 * sec_on)))
    return Ls


BLENDER = dict(
    exposure=-0.5,
    persistent=False,
    look='AgX - Medium High Contrast',
    separate=[],
    glass=[],
    translucent={},
    fill_lights=[2, 3, 4, 5, 6, 7, 8, 9, 10, 11],
    wood_scale=(55.0, 1.6),
    bake_px={'floor': 0.0015},
    shutter=0.35,
    geo_bevel=0.004,
    geo_bevel_skip=('room', 'chunk', 'soilx', 'plotsurf', 'city', 'skybox', 'gh', 'gc', 'gbase', 'tr', 'st', 'dust', 'heap', 'exc_load',
                    'w1_', 'w2_', 'm1_', 'ex', 'turf', 'roofglow', 'g', 'sec_', 'swc', 'swdrc', 'kucc', 'kdc', 'hplant', 'gplant', 'hbowl',
                    'hfruit', 'hvase', 'hbask', 'splant', 'blind', 'car', 'cabin', 'lift_rail', 'h', 'hero', 'sofa', 'rug'),
    transparent_bounces=10,
    sun=dict(strength=4.6, color=(1.0, 0.92, 0.82), dir=tuple(SUN_DIR), angle=1.5),
)

GHOST_MATS = ('ghost', 'ghost_line', 'ghost_car', 'ghost_b')


def chunk_alpha(t):
    return 1.0 - smooth(c01((t - XRAY_T[0]) / (XRAY_T[1] - XRAY_T[0]))) + smooth(c01((t - XRAY_END[0]) / (XRAY_END[1] - XRAY_END[0])))


def soilx_alpha(t):
    return 1.0 - 0.5 * (smooth(c01((t - XRAY_T[0]) / (XRAY_T[1] - XRAY_T[0]))) - smooth(c01((t - XRAY_END[0]) / (XRAY_END[1] - XRAY_END[0]))))


def ew_alpha(t):
    return 1.0 - smooth(c01((t - EW_FADE[0]) / (EW_FADE[1] - EW_FADE[0]))) + smooth(c01((t - 29.6) / 0.4))


def ghost_alpha(t):
    return smooth(c01((t - GH_T[0] + 0.1) / 0.2)) * (1 - smooth(c01((t - REW_T[0]) / (REW_T[1] - REW_T[0]))))


def ghost_red(t):
    return smooth(c01((t - RED_T[0]) / (RED_T[1] - RED_T[0]))) * (1 - smooth(c01((t - REW_T[0]) / 0.3)))


def _wrap_alpha(m, fac_fn, nfr, name):
    nt = m.node_tree
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    lk = out.inputs['Surface'].links
    if not lk:
        return
    src = lk[0].from_socket
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(tr.outputs['BSDF'], mx.inputs[1]); nt.links.new(src, mx.inputs[2])
    nt.links.new(mx.outputs['Shader'], out.inputs['Surface'])
    last = None
    for f in range(nfr):
        v = round(float(fac_fn(f / FPS_R)), 4)
        if v != last or f == nfr - 1:
            mx.inputs['Fac'].default_value = v
            mx.inputs['Fac'].keyframe_insert('default_value', frame=f + 1)
        last = v
    print(f'world_hook: alpha fade on {name}', flush=True)


FPS_R = FPS
EXP_KEYS = [(31.45, 33.55, 0.8), (-0.2, 1.3, 0.25), (24.05, 29.0, -0.15), (4.75, 8.6, -0.25), (38.95, 40.8, 0.3)]               # (t0, t1, extra EV) per shot, set from the Blender look test


def world_hook(bpy, sc, world):
    """Blender only: HDRI sky, instanced trees, glass, ghosts, x-ray fades, the sun sweep, per-shot exposure."""
    from mathutils import Matrix
    global FPS_R
    FPS_R = sc.render.fps                             # the render's frame rate (a 5 fps preview keys frames differently)
    nfr = sc.frame_end
    if sc.camera is not None:
        sc.camera.data.clip_end = 3000.0
    if ph is not None:
        path = os.path.join(ph.ASSETS, 'hdri', f'{HDRI}_1k.hdr')
        if not os.path.exists(path):
            url = ph._pick(ph.files(HDRI)['hdri'], '1k')['hdr']['url']
            ph._get(url, path)
        img = bpy.data.images.load(path)
        px = np.array(img.pixels[:], np.float32).reshape(img.size[1], img.size[0], 4)[..., :3].sum(-1)
        iy, ix = np.unravel_index(int(px.argmax()), px.shape)
        u = (ix + 0.5) / img.size[0]
        sun_az_img = 180.0 - (u - 0.5) * 360.0
        rot = math.radians(sun_az_img - (90.0 - SUN_AZ))
        nt = world.node_tree
        bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
        env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = img
        mp = nt.nodes.new('ShaderNodeMapping'); tc = nt.nodes.new('ShaderNodeTexCoord')
        mp.inputs['Rotation'].default_value = (0.0, 0.0, rot)
        nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
        nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
        nt.links.new(env.outputs['Color'], bg.inputs['Color'])
        bg.inputs['Strength'].default_value = float(os.environ.get('GP_HDRI', '1.2'))
    # instanced trees: one imported island tree, linked copies parented to each (emptied) proxy piece
    if ph is not None and KIT:
        meta = ph.fetch_model('island_tree_02')
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=meta['gltf'])
        new = [o for o in bpy.data.objects if o not in before]
        src = [o for o in new if o.type == 'MESH']
        bpy.context.view_layer.update()
        pts = []
        for o in src:
            Mw = np.array(o.matrix_world)
            V = np.array([v.co for v in o.data.vertices])
            pts.append(V @ Mw[:3, :3].T + Mw[:3, 3])
        allp = np.concatenate(pts); lo, hi = allp.min(0), allp.max(0)
        base = Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]))
        h0 = float(hi[2] - lo[2])
        datas = []
        for o in src:
            o.data.transform(base @ o.matrix_world)
            datas.append(o.data)
        for o in new:
            bpy.data.objects.remove(o)
        empty = bpy.data.meshes.new('empty_proxy')
        for pname, (x, y, z, h, yaw) in TREES.items():
            obj = bpy.data.objects.get(pname)
            if obj is None:
                continue
            obj.data = empty
            s = h / h0
            for j, dd in enumerate(datas):
                ch = bpy.data.objects.new(f'{pname}__t{j}', dd)
                sc.collection.objects.link(ch)
                ch.parent = obj
                ch.matrix_parent_inverse = Matrix.Identity(4)
                ch.matrix_basis = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Scale(s, 4)
        print(f'world_hook: {len(TREES)} instanced trees (height {h0:.2f} m in the file)', flush=True)
    glm = bpy.data.materials.get('glass')
    if glm is not None:
        gn, gl = glm.node_tree.nodes, glm.node_tree.links
        gn.clear()
        o = gn.new('ShaderNodeOutputMaterial'); tr = gn.new('ShaderNodeBsdfTransparent')
        gs = gn.new('ShaderNodeBsdfGlossy'); gs.inputs['Roughness'].default_value = 0.03
        fr = gn.new('ShaderNodeFresnel'); fr.inputs['IOR'].default_value = 1.5
        mx = gn.new('ShaderNodeMixShader')
        gl.new(fr.outputs['Fac'], mx.inputs['Fac']); gl.new(tr.outputs['BSDF'], mx.inputs[1]); gl.new(gs.outputs['BSDF'], mx.inputs[2])
        gl.new(mx.outputs['Shader'], o.inputs['Surface'])
    for nm in GHOST_MATS:                             # the ghosts: pale glowing glass; the basement blushes coral
        m = bpy.data.materials.get(nm)
        if m is None:
            continue
        gn, gl = m.node_tree.nodes, m.node_tree.links
        gn.clear()
        o = gn.new('ShaderNodeOutputMaterial'); tr = gn.new('ShaderNodeBsdfTransparent')
        em = gn.new('ShaderNodeEmission'); pr = gn.new('ShaderNodeBsdfPrincipled')
        pr.inputs['Roughness'].default_value = 0.4
        ad = gn.new('ShaderNodeAddShader'); mx = gn.new('ShaderNodeMixShader')
        gl.new(pr.outputs['BSDF'], ad.inputs[0]); gl.new(em.outputs['Emission'], ad.inputs[1])
        gl.new(tr.outputs['BSDF'], mx.inputs[1]); gl.new(ad.outputs['Shader'], mx.inputs[2])
        gl.new(mx.outputs['Shader'], o.inputs['Surface'])
        base_c = np.array({'ghost': (0.40, 0.56, 0.84), 'ghost_line': (0.22, 0.40, 0.76), 'ghost_car': (0.42, 0.56, 0.76),
                           'ghost_b': (0.62, 0.80, 0.98)}[nm])
        red = np.array((0.98, 0.50, 0.44))
        k0 = {'ghost': 0.70, 'ghost_line': 0.95, 'ghost_car': 0.92, 'ghost_b': 0.05}[nm]
        for f in range(nfr):
            t = f / FPS_R
            if (t < GH_T[0] - 0.4 or t > REW_T[1] + 0.3) and f not in (0, nfr - 1):
                continue
            rr = ghost_red(t) if nm in ('ghost_b', 'ghost_car') else 0.0
            col = tuple(base_c * (1 - rr) + red * rr) + (1.0,)
            mx.inputs['Fac'].default_value = k0 * (0.0 if REST else ghost_alpha(t)) * (1.0 + 0.8 * rr if nm == 'ghost_b' else 1.0)
            em.inputs['Color'].default_value = col; em.inputs['Strength'].default_value = 0.6
            pr.inputs['Base Color'].default_value = col
            mx.inputs['Fac'].keyframe_insert('default_value', frame=f + 1)
            em.inputs['Color'].keyframe_insert('default_value', frame=f + 1)
            pr.inputs['Base Color'].keyframe_insert('default_value', frame=f + 1)
    for nm, fn in (('soil_f', chunk_alpha), ('asphalt_f', chunk_alpha), ('pave_f', chunk_alpha), ('soil_x', soilx_alpha), ('render_x', ew_alpha)):
        m = bpy.data.materials.get(nm)
        if m is not None and not REST:
            _wrap_alpha(m, fn, nfr, nm)
    hm = bpy.data.materials.get('hedge')
    for nm in ('hedge', 'hedge2'):                    # leafy hedges: noisy colour and bump
        m = bpy.data.materials.get(nm)
        if m is None:
            continue
        N_, L_ = m.node_tree.nodes, m.node_tree.links
        bs = next(n for n in N_ if n.type == 'BSDF_PRINCIPLED')
        vo = N_.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 38.0
        cr = N_.new('ShaderNodeValToRGB')
        c0 = (0.06, 0.15, 0.04, 1) if nm == 'hedge' else (0.09, 0.20, 0.05, 1)
        cr.color_ramp.elements[0].color = c0; cr.color_ramp.elements[1].color = (0.20, 0.34, 0.10, 1)
        bm = N_.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = 0.8
        L_.new(vo.outputs['Distance'], cr.inputs['Fac']); L_.new(cr.outputs['Color'], bs.inputs['Base Color'])
        L_.new(vo.outputs['Distance'], bm.inputs['Height']); L_.new(bm.outputs['Normal'], bs.inputs['Normal'])
        bs.inputs['Roughness'].default_value = 0.75
    so = bpy.data.objects.get('sun')                  # the sun sweep across the slope ("every home gets sunlight")
    if so is not None and not REST:
        from mathutils import Vector
        for f in range(nfr):
            t = f / FPS_R
            if f not in (0, nfr - 1) and not (SUN_SWEEP[0] - 0.1 < t < SUN_SWEEP[1] + 0.1):
                continue
            u = smooth(c01((t - SUN_SWEEP[0]) / (SUN_SWEEP[1] - SUN_SWEEP[0])))
            az = math.radians(SUN_AZ + 38.0 * (1 - u)) if t < SUN_SWEEP[1] + 0.05 else math.radians(SUN_AZ)
            el = math.radians(SUN_EL - 14.0 * (1 - u)) if t < SUN_SWEEP[1] + 0.05 else math.radians(SUN_EL)
            if t < SUN_SWEEP[0]:
                az, el = math.radians(SUN_AZ), math.radians(SUN_EL)
            d = -Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
            so.rotation_mode = 'QUATERNION'
            so.rotation_quaternion = d.to_track_quat('-Z', 'Y')
            so.keyframe_insert('rotation_quaternion', frame=f + 1)
    base_ev = BLENDER['exposure']
    for f in range(nfr):
        t = f / FPS_R
        ins = sum(inside(t + d) for d in (-0.16, -0.08, 0.0, 0.08, 0.16)) / 5.0
        ev_ = 0.0
        for (a0, a1, v) in EXP_KEYS:
            ev_ += v * c01((t - a0 + 0.15) / 0.15) * c01((a1 + 0.15 - t) / 0.15)
        sc.view_settings.exposure = base_ev + ev_ + float(os.environ.get('GP_IN', '1.35')) * ins
        sc.keyframe_insert(data_path='view_settings.exposure', frame=f + 1)


# ------------------------------------------------------------------------------------------- motion helpers
def door_angle(t, o, c, deg, out=0.35, shut=0.24, ease=0.8):
    """Open over (o, o+out), hold, close over (c, c+shut): angle in degrees."""
    if t < o:
        return 0.0
    if t < o + out:
        return deg * eob(c01((t - o) / out), ease)
    if t < c:
        return deg
    if t < c + shut:
        return deg * (1 - smooth(c01((t - c) / shut)))
    return 0.0


def travel(t, o0, o1, c0, c1, dist):
    if t < o0 or t > c1:
        return 0.0
    if t < o1:
        return dist * eoc(c01((t - o0) / (o1 - o0)))
    if t < c0:
        return dist
    return dist * (1 - smooth(c01((t - c0) / (c1 - c0))))


def land_z(t, t1, dur, h, bounce=0.04):
    """Height offset for a piece that falls from h and lands at t1 with a small, weighty settle."""
    if t >= t1:
        tau = t - t1
        return -bounce * math.exp(-tau / 0.06) * math.sin(min(math.pi, tau / 0.10 * math.pi)) if tau < 0.25 else 0.0
    u = c01((t - (t1 - dur)) / dur)
    return h * (1 - u * u)


def sway(t, x, y):
    ph_ = (x * 0.37 + y * 0.61) % 6.283
    return R('x', math.radians(1.3 * math.sin(2 * math.pi * t / 3.1 + ph_))) @ R('y', math.radians(1.0 * math.sin(2 * math.pi * t / 3.7 + 1.3 * ph_)))


def pop_s(t, t0, dur=0.28):
    """Scale for a pop-in with a small overshoot (trees)."""
    if t < t0:
        return 0.001
    u = c01((t - t0) / dur)
    return max(0.001, eob(u, 1.4))


def timeline():
    tl = Timeline(rk, FPS)
    tl.custom('_t', lambda t: (T(t, 0, 0), False))
    ev = tl.ev

    def appear(name, t_on, t_off=None):
        tl.custom(name, lambda t: (I4, t >= t_on and (t_off is None or t < t_off)))

    def land(name, t1, h=0.5, dur=0.16, strength=0.6, kind='thud', bounce=0.04, off_xy=(0.0, 0.0), t_off=None):
        ox, oy = off_xy

        def f(t):
            if t < t1 - dur or (t_off is not None and t >= t_off):
                return I4, False
            u = c01((t - (t1 - dur)) / dur)
            return T(ox * (1 - eoc(u)), oy * (1 - eoc(u)), land_z(t, t1, dur, h, bounce)), True
        tl.custom(name, f)
        if kind:
            ev(t1, name, strength, kind)
        return f

    def slide(name, t0, t1, off, back=0.6, strength=0.7, kind='thud'):
        off_ = np.array(off, float)

        def f(t):
            if t < t0:
                return I4, False
            u = (t - t0) / (t1 - t0)
            k = 1 - eob(u, back) if u < 1 else 0.0
            return T(*(off_ * k)), True
        tl.custom(name, f)
        if kind:
            ev(t1, name, strength, kind)
        return f

    def tree_pop(name, t0, dur=0.28, kind='pip', strength=0.4):
        x, y, z, h, yaw = TREES[name]
        tl.custom(name, lambda t: (about((x, y, z), S(*(pop_s(t, t0, dur),) * 3)), True))
        if kind:
            ev(t0 + dur * 0.6, name, strength, kind)

    if REST:
        rest_poses(tl)
        return tl

    built = lambda t: t >= 0.0                          # (helper for readability)

    def finished(name, t_back):
        """A finished-building piece: shown 0..4.62 (the hook), hidden for the rewind, back from t_back."""
        return lambda t: (I4, t < BUILD_GONE[0] or t >= t_back)

    # ---------------- the street, the city, the street trees: always there
    for j, (x, y) in enumerate(STREET_TREES):
        on_chunk = GX0 < x < GX1
        b = TREES[f'st{j}'][:3]
        tl.custom(f'st{j}', lambda t, oc=on_chunk, b=b: (about(b, S(*((0.001 if (oc and ST[2][0] - 0.1 < t < ST[3][0] - 0.1) else 1.0),) * 3) @ sway(t, b[0], b[1])), True))
    # ---------------- 0-4.6: the hook (the finished hill); a garden tree pops in close to the lens, a car rolls in
    hook_tree = 'tr0_8'
    # ---------------- the car park: ground slab, levels, cars
    def cp_fn(m, t1):
        def f(t):
            if t < BUILD_GONE[0]:
                return I4, True
            if t < t1 - 0.22:
                return I4, False
            return T(0, 0, land_z(t, t1, 0.22, 3.0, 0.05)), True
        return f
    tl.custom('cp0', cp_fn(0, CP0_T)); ev(CP0_T, 'cp0', 1.0, 'deep')
    for m in range(1, NT + 1):
        tl.custom(f'cp{m}', cp_fn(m, CPL_T[m - 1])); ev(CPL_T[m - 1], f'cp{m}', 0.8, 'thud')
    for q in range(6):
        tl.custom(f'dust{q}', lambda t: (I4, False))
    front = [c for c in CARS if c[5] == 'front']
    end_ = [c for c in CARS if c[5] == 'end']
    for j, (nm, x, y, z, yaw, kind) in enumerate(front):
        t1 = FRONT_CARS_T + 0.11 * (len(front) - 1 - j)

        def f(t, t1=t1, j=j):
            if t < BUILD_GONE[0]:
                if j == 9:                                   # the hook: one car rolls into its bay
                    u = c01((t - (CAR_IN - 0.9)) / 0.9)
                    return T(0, -7.5 * (1 - eoc(u)), 0), True
                return I4, True
            if t < t1 - 0.6:
                return I4, False
            u = c01((t - (t1 - 0.6)) / 0.6)
            return T(0, -9.0 * (1 - eoc(u)), 0), True
        tl.custom(nm, f)
        ev(t1, nm, 0.30, 'roll' if j % 2 else 'thud')
    ev(CAR_IN, 'hook_car', 0.4, 'roll')
    for j, (nm, x, y, z, yaw, kind) in enumerate(end_):
        t1 = FRONT_CARS_T + 0.25 + 0.04 * j
        tl.custom(nm, (lambda t1: lambda t: (I4, t < BUILD_GONE[0] or t >= t1))(t1))
    # ---------------- the homes land tier by tier (east to west ripple)
    for k in range(NT):
        for i in range(NX):
            nm = 'hero' if (k, i) == HERO else f'h{k}_{i}'
            t1 = TIER_T[k] + 0.035 * (NX - 1 - i)

            def f(t, t1=t1):
                if t < BUILD_GONE[0]:
                    return I4, True
                if t < t1 - 0.24:
                    return I4, False
                return T(0, 0, land_z(t, t1, 0.24, 3.5, 0.12)), True
            tl.custom(nm, f)
        ev(TIER_T[k] + 0.17, f'tier{k}', 0.75, 'thud')
        ev(TIER_T[k] + 0.02, f'tier{k}a', 0.4, 'tick')
    for k in (1, 2):
        tl.custom(f'ew{k}', lambda t, k=k: (I4, t < BUILD_GONE[0] or t >= TIER_T[k]))
    # ---------------- gardens: the section garden (piece by piece), then the cascade
    ki = [(k, i) for k in range(NT) for i in range(NX) if (k, i) != SEC]
    order = sorted(ki, key=lambda q: (-(q[1] + 1.4 * q[0]),))        # a diagonal wave from the top-east corner
    n = len(order)
    for j, (k, i) in enumerate(order):
        t1 = CASCADE_T[0] + (CASCADE_T[1] - CASCADE_T[0]) * j / (n - 1)
        nm = f'g{k}_{i}'
        tl.custom(nm, (lambda t1: lambda t: (I4, True) if t < BUILD_GONE[0] else
                       ((T(0, 0, land_z(t, t1, 0.16, 0.9, 0.04)), True) if t >= t1 - 0.16 else (I4, False)))(t1))
        tr_ = f'tr{k}_{i}'
        if tr_ == hook_tree:
            tl.custom(tr_, lambda t, t1=t1: (about(TREES[hook_tree][:3], S(*(pop_s(t, HOOK_T - 0.20, 0.30),) * 3)), True) if t < BUILD_GONE[0]
                      else (about(TREES[hook_tree][:3], S(*(pop_s(t, t1 + 0.08, 0.26),) * 3)), True))
        else:
            tl.custom(tr_, lambda t, t1=t1, tr_=tr_: (about(TREES[tr_][:3], S(*((1.0 if t < BUILD_GONE[0] else pop_s(t, t1 + 0.08, 0.26)),) * 3)
                                                                @ sway(t, TREES[tr_][0], TREES[tr_][1])), True))
        if j % 4 == 0:
            ev(t1, f'gd{j}', 0.32, 'pluck_step' if j % 8 == 0 else 'pip')
    ev(HOOK_T, 'hook_tree', 0.9, 'thud')
    ev(HOOK_T + 0.05, 'hook_tree_b', 0.5, 'boing')
    # the section garden
    f_base = land('sec_base', SECF_T[0], h=0.6, dur=0.14, strength=0.55, kind='thud')
    tl.custom('sec_base', lambda t: (I4, True) if t < BUILD_GONE[0] else f_base(t))
    st_tr = f'tr{SEC[0]}_{SEC[1]}'
    tl.custom(st_tr, lambda t: (about(TREES[st_tr][:3], S(*((1.0 if t < BUILD_GONE[0] else pop_s(t, SECF_T[1], 0.60)),) * 3)), True))
    ev(SECF_T[1] + 0.36, 'sec_tree', 0.55, 'boing')
    f_furn = land('sec_furn', SECF_T[2], h=0.5, dur=0.14, strength=0.4, kind='clack')
    tl.custom('sec_furn', lambda t: (I4, True) if t < BUILD_GONE[0] else f_furn(t))
    k, i = SEC
    yf, yg = SB * k - SB, SB * k
    zt = FZ(k)

    def turf_f(t):
        if t < BUILD_GONE[0]:
            return I4, True
        if t < TURF_T[0]:
            return I4, False
        u = smooth(c01((t - TURF_T[0]) / (TURF_T[1] - TURF_T[0])))
        if u >= 1.0:
            return I4, True
        ytop = yg - 1.6
        L = (ytop - (yf + 0.55))
        sy = max(0.002, u)
        return about((0, ytop, 0), S(1, sy, 1)), True
    tl.custom('turf', turf_f)

    def roll_f(t):
        if t < TURF_T[0] or t > TURF_T[1] + 0.05:
            return I4, False
        u = smooth(c01((t - TURF_T[0]) / (TURF_T[1] - TURF_T[0])))
        ytop = yg - 1.6
        y = ytop - (ytop - (yf + 0.55)) * u
        r = 0.16 * (1 - 0.6 * u) + 0.05
        return T(0, y, zt + 0.06 + r) @ S(1, r / 0.16, r / 0.16), True
    tl.custom('turfroll', roll_f)
    ev(TURF_T[0] + 0.05, 'turf', 0.5, 'scrape')
    tl.custom('roofglow', lambda t: (about((0, yg, 0), S(1, max(0.01, smooth(c01((t - GLOW_T[0]) / 0.45))), 1)), GLOW_T[0] <= t < GLOW_T[1] + 0.1))
    ev(GLOW_T[0] + 0.02, 'roofglow', 0.5, 'chime2')
    tl.custom('roofglow', lambda t: (about((0, yg, 0), S(1, max(0.01, smooth(c01((t - GLOW_T[0]) / 0.45))), 1)), GLOW_T[0] <= t < GLOW_T[1] + 0.1))
    sd_f = lambda t: (T(-1.62 * travel(t, SECDOOR_T[0], SECDOOR_T[1], 60, 61, 1.0), 0, 0), t < BUILD_GONE[0] or t >= TIER_T[SEC[0]])
    tl.custom('secdoor', sd_f)
    ev(SECDOOR_T[0] + 0.05, 'secdoor', 0.4, 'zip')
    # ---------------- ghosts and digging
    for r, p in enumerate(GHOST_HOMES):
        t0 = GH_T[r]
        tl.custom(p, (lambda t0: lambda t: (T(0, 0, land_z(t, t0, 0.45, 3.0, 0.05)), t0 - 0.45 <= t < REW_T[1]))(t0))
        ev(t0, p, 0.35, 'pip')
    for r, p in enumerate(GHOST_CARS):
        t0 = GC_T[r]

        def gcf(t, t0=t0, r=r):
            if t < t0 - 0.30 or t >= REW_T[1]:
                return I4, False
            zz = land_z(t, t0, 0.30, 2.0, 0.04)
            depth = -3.45 if r < 3 else -7.05
            s = smooth(c01((t - SINK_T[0] - 0.22 * r) / 0.45))
            back = smooth(c01((t - REW_T[0]) / (REW_T[1] - REW_T[0])))
            return T(0, 0, zz + depth * s * (1 - back)), True
        tl.custom(p, gcf)
        ev(t0, p, 0.3, 'bip')
    tl.custom('gbase', lambda t: (I4, XRAY_T[0] <= t < REW_T[1]))
    ev(SINK_T[0] + 0.1, 'sink', 0.5, 'swish')
    for r in range(NT):
        ev(SINK_T[0] + 0.40 + 0.22 * r, f'sink{r}', 0.35, 'clunk')
    ev(RED_T[0] + 0.05, 'expensive', 0.7, 'kw_crack')
    ev(RED_T[0] + 0.20, 'expensive_b', 0.6, 'bwomp')
    ev(REW_T[0], 'rewind', 0.6, 'hs_rewind')
    tl.events[-1]['dur'] = 0.5 if isinstance(tl.events[-1], dict) else None
    tl.custom('chunk', lambda t: (I4, True))
    tl.custom('soilx', lambda t: (I4, True))
    d0 = DIG[0][0] + 0.86 * (DIG[0][1] - DIG[0][0]); d1 = DIG[1][0] + 0.86 * (DIG[1][1] - DIG[1][0])
    tl.custom('pittop', lambda t: (I4, not (XRAY_T[1] <= t < REW_T[0] + 0.25)))
    tl.custom('pit0', lambda t: (I4, not (DIG[0][0] + 0.45 * (DIG[0][1] - DIG[0][0]) <= t < REW_T[0] + 0.35)))
    tl.custom('pit1', lambda t: (I4, not (DIG[1][0] + 0.45 * (DIG[1][1] - DIG[1][0]) <= t < REW_T[0] + 0.45)))
    tl.custom('plotsurf', lambda t: (I4, True))
    exc_on = (XRAY_T[0] - 0.4, REW_T[1])
    ex = EXC['x']

    def exc_drive(t):
        if t < exc_on[0] or t >= REW_T[1] + 0.3:
            return I4, False
        u = smooth(c01((t - (XRAY_T[0] - 0.4)) / 0.9))
        back = smooth(c01((t - REW_T[0]) / 0.6))
        return T(9.0 * (1 - u) + 12.0 * back, 0, 0), True

    def arm_pose(t):
        """(boom, stick, bucket) angles in degrees: rest, then two scoops: down into the soil, curl, up, swing to the heap."""
        boom = stick = bucket = swing = 0.0
        for (a, b) in DIG:
            L = b - a
            u = c01((t - a) / L)
            if 0 < u < 1:
                if u < 0.35:
                    v = smooth(u / 0.35); boom = -22 * v; stick = 28 * v; bucket = 20 * v
                elif u < 0.55:
                    v = smooth((u - 0.35) / 0.2); boom = -22 + 4 * v; stick = 28 - 18 * v; bucket = 20 + 70 * v
                elif u < 0.80:
                    v = smooth((u - 0.55) / 0.25); boom = -18 + 34 * v; stick = 10 - 4 * v; bucket = 90; swing = -55 * v
                else:
                    v = smooth((u - 0.80) / 0.2); boom = 16 * (1 - v); stick = 6 * (1 - v); bucket = 90 - 110 * v + 20 * v * v; swing = -55 * (1 - v)
        return boom, stick, bucket, swing

    def exc_part(level):
        def f(t):
            Md, on = exc_drive(t)
            if not on:
                return I4, False
            boom, stick, bucket, swing = arm_pose(t)
            Msw = about((ex + 0.25, EXC['y'], 1.1), R('z', math.radians(swing)))
            M = Md @ Msw
            if level == 0:
                return M, True
            M = M @ about(EXC_PIV, R('y', math.radians(-boom)))
            if level == 1:
                return M, True
            M = M @ about(STICK_PIV, R('y', math.radians(-stick)))
            if level == 2:
                return M, True
            M = M @ about(BUCKET_PIV, R('y', math.radians(-bucket)))
            if level == 3:
                return M, True
            loaded = any(a + 0.40 * (b - a) < t < a + 0.86 * (b - a) for (a, b) in DIG)
            return M, loaded
        return f
    tl.custom('exc', lambda t: exc_drive(t))
    tl.custom('exc_top', exc_part(0))
    tl.custom('exc_boom', exc_part(1))
    tl.custom('exc_stick', exc_part(2))
    tl.custom('exc_bucket', exc_part(3))
    tl.custom('exc_load', exc_part(4))
    ev(XRAY_T[0] + 0.45, 'exc_in', 0.5, 'rumble'); tl.events[-1]['len'] = 0.8 if isinstance(tl.events[-1], dict) else None
    for q, (a, b) in enumerate(DIG):
        ev(a + 0.35 * (b - a), f'scoop{q}', 0.55, 'scrape')
        tdump = a + 0.86 * (b - a)
        ev(tdump, f'dump{q}', 0.5, 'thud')
    heap_t = [DIG[0][0] + 0.88 * (DIG[0][1] - DIG[0][0]), DIG[1][0] + 0.88 * (DIG[1][1] - DIG[1][0]), 99.0]
    tl.custom('heap0', lambda t: (I4, heap_t[0] <= t < REW_T[1]))
    tl.custom('heap1', lambda t: (I4, heap_t[1] <= t < REW_T[1]))
    tl.custom('heap2', lambda t: (I4, False))
    # ---------------- the hero interior builds
    hero_static = ('sw', 'swc1', 'swc2', 'swc3', 'kit')
    for nm in ('swc0', 'swc4', 'kucc', 'kdc'):
        tl.custom(nm, lambda t: (I4, t < BUILD_GONE[0] or t >= HERO_T['sw']))

    def hero_piece(nm, t1, h=0.5, kind='thud', strength=0.55):
        fl = land(nm, t1, h=h, dur=0.15, strength=strength, kind=kind)
        tl.custom(nm, lambda t: (I4, True) if t < BUILD_GONE[0] else fl(t))
    hero_piece('sofa', HERO_T['sofa'], 0.5, 'thud', 0.6)
    hero_piece('rug', HERO_T['rug'], 0.2, 'swish', 0.4)
    hero_piece('ctable', HERO_T['ctable'], 0.4, 'clack', 0.5)
    hero_piece('flamp', HERO_T['flamp'], 0.4, 'tick', 0.4)
    hero_piece('blind', HERO_T['blind'], 0.3, 'tick', 0.3)
    for nm in hero_static:
        fl = slide(nm, HERO_T['sw'] - 0.25 if nm != 'kit' else HERO_T['kit'] - 0.25, HERO_T['sw'] if nm != 'kit' else HERO_T['kit'],
                   (0, 0.8, 0) if nm != 'kit' else (0.7, 0, 0), back=0.4, strength=0.6, kind='thud' if nm in ('sw', 'kit') else None)
        tl.custom(nm, (lambda fl: lambda t: (I4, True) if t < BUILD_GONE[0] else fl(t))(fl))
    for nm in ('hplant', 'hbowl', 'hfruit', 'hvase', 'hbask', 'splant'):
        if nm in rk.INST:
            tl.custom(nm, lambda t: (I4, t < BUILD_GONE[0] or t >= HERO_T['kit'] + 0.1))
    if 'gplant' in rk.INST:
        tl.custom('gplant', lambda t: (I4, t < BUILD_GONE[0] or t >= CASCADE_T[0] + 0.6))
    y0s = SWY[0]
    for (q, sd) in SWD:
        xa, xb = SWX[q] + 0.012, SWX[q + 1] - 0.012
        hx_ = xa if sd == 'L' else xb
        sg = 1.0 if sd == 'L' else -1.0
        o, o1, c, c1 = SWD_OPEN[str(q)]
        d = f'swd{q}{sd}'
        tl.custom(d, lambda t, hx_=hx_, sg=sg, o=o, c=c: (about((hx_, y0s - 0.013, 0), R('z', sg * math.radians(door_angle(t, o, c, 100)))),
                                                         t < BUILD_GONE[0] or t >= HERO_T['sw']))
        ev(o + 0.05, d, 0.4, 'swish'); ev(c + 0.22, d + 'c', 0.35, 'click')
    for (q, lv) in SWDR:
        o0, o1, c0, c1 = SWDR_OPEN[(q, lv)]
        for nm in (f'swdr{q}{lv}', f'swdrc{q}{lv}'):
            tl.custom(nm, lambda t, o0=o0, o1=o1, c0=c0, c1=c1: (T(0, -travel(t, o0, o1, c0, c1, DR_OUT), 0), t < BUILD_GONE[0] or t >= HERO_T['sw']))
        ev(o0 + 0.05, f'swdr{q}{lv}', 0.4, 'zip')
    tl.custom('kuf', lambda t: (about((KX[0] + 0.25, 0, KUC[3]), R('y', -math.radians(door_angle(t, KUF_OPEN[0], KUF_OPEN[2], 95, out=0.30)))),
                                t < BUILD_GONE[0] or t >= HERO_T['kit']))
    ev(KUF_OPEN[0] + 0.05, 'kuf', 0.45, 'bs_hiss')
    for nm in ('kd', 'kdc'):
        tl.custom(nm, lambda t: (T(-travel(t, *KD_OPEN, 0.40), 0, 0), t < BUILD_GONE[0] or t >= HERO_T['kit']))
    ev(KD_OPEN[0] + 0.05, 'kd', 0.4, 'zip')
    tl.custom('herodoor', lambda t: (T(-1.62 * travel(t, HDOOR_T[0], HDOOR_T[1], 60, 61, 1.0), 0, 0), t < BUILD_GONE[0] or t >= TIER_T[HK]))
    ev(HDOOR_T[0] + 0.05, 'herodoor', 0.4, 'zip')
    # ---------------- the lift
    def cab_f(t):
        if t < BUILD_GONE[0]:
            s = 0.55
        elif t < TIER_T[NT - 1] + 0.3:
            return I4, False
        else:
            s = smooth(c01((t - LIFT_T[0]) / (LIFT_T[1] - LIFT_T[0]))) if t < 44.0 else 1.0
            if t < LIFT_T[0]:
                s = 0.0
        y, z = lift_at(s)
        return T(0, y - LIFT_A[0], z - LIFT_A[1]), True
    tl.custom('cabin', cab_f)
    tl.custom('lift_rail', lambda t: (I4, t < BUILD_GONE[0] or t >= TIER_T[NT - 1] + 0.3))
    ev(TIER_T[NT - 1] + 0.45, 'lift_rail', 0.5, 'clank')
    ev(LIFT_T[0], 'lift', 0.4, 'hum'); tl.events[-1]['dur'] = LIFT_T[1] - LIFT_T[0] if isinstance(tl.events[-1], dict) else None
    ev(LIFT_T[1] + 0.02, 'lift_top', 0.5, 'bell')
    # ---------------- the plot surface and city are static; the old ghosts are off in the finished state
    people(tl)
    duck_under_voice(tl)
    return tl


def duck_under_voice(tl):
    """Keep the words clear: landing sounds inside a spoken line play softer (the hook's first landings stay full)."""
    vt = os.path.join(HERE, 'voice_timing.json')
    if not os.path.exists(vt):
        return
    lines = [(v['t0'], v['t1']) for v in json.load(open(vt))]
    for e in tl.events:
        if e['t'] < 0.5:
            continue
        if any(a - 0.05 <= e['t'] <= b + 0.05 for a, b in lines):
            if e['kind'] == 'deep':
                e['kind'] = 'thud'
            e['strength'] = round(e['strength'] * 0.6, 3)


def rest_poses(tl):
    """ROOM_REST: the finished hill; ROOM_XRAY=1 shows the section view (street chunk hidden); ROOM_GHOST=1 the ghosts."""
    xr = os.environ.get('ROOM_XRAY') == '1'
    gh = os.environ.get('ROOM_GHOST') == '1'
    tl.custom('chunk', lambda t: (I4, not xr))
    for nm in ('roofglow', 'turfroll', 'exc_load', 'heap2'):
        tl.custom(nm, lambda t: (I4, False))
    for nm in GHOST_HOMES + GHOST_CARS + ['gbase']:
        tl.custom(nm, lambda t: (I4, gh))
    for nm in ('exc', 'exc_top', 'exc_boom', 'exc_stick', 'exc_bucket', 'heap0', 'heap1'):
        tl.custom(nm, lambda t: (I4, gh))
    for q in range(6):
        tl.custom(f'dust{q}', lambda t: (I4, False))
    tl.custom('cabin', lambda t: (T(0, *(lift_at(0.55) - LIFT_A)), True))
    if os.environ.get('ROOM_OPEN') == '1':
        for (q, sd) in SWD:
            xa, xb = SWX[q] + 0.012, SWX[q + 1] - 0.012
            hx_ = xa if sd == 'L' else xb
            sg = 1.0 if sd == 'L' else -1.0
            tl.custom(f'swd{q}{sd}', lambda t, hx_=hx_, sg=sg: (about((hx_, SWY[0] - 0.013, 0), R('z', sg * math.radians(100))), True))
        for (q, lv) in SWDR:
            tl.custom(f'swdr{q}{lv}', lambda t: (T(0, -DR_OUT, 0), True)); tl.custom(f'swdrc{q}{lv}', lambda t: (T(0, -DR_OUT, 0), True))
        tl.custom('kuf', lambda t: (about((KX[0] + 0.25, 0, KUC[3]), R('y', -math.radians(95))), True))
        tl.custom('kd', lambda t: (T(-0.4, 0, 0), True)); tl.custom('kdc', lambda t: (T(-0.4, 0, 0), True))
    people_rest(tl)


# ------------------------------------------------------------------------------------------- people motion
_W = {}


def _walk(fig, name, keys):
    if name not in _W:
        _W[name] = fg.walk(keys, fig)
    return _W[name]


def idle(t, ph_=0.0):
    q = dict(fg.POSES['stand'])
    w = math.sin(2 * math.pi * 0.3 * t + ph_)
    q['hip_l'] = 3 + 2 * w; q['knee_l'] = 6 + 3 * w; q['spine_side'] = 1.5 * w
    q['sh_l'] = 8; q['sh_r'] = 10; q['sh_l_out'] = 7; q['sh_r_out'] = 7; q['elbow_l'] = 22; q['elbow_r'] = 18
    q['neck_turn'] = 14 * math.sin(2 * math.pi * 0.08 * t + ph_)
    return q


def lounge(fig, t, seat):
    q = dict(fig.sit_pose(seat))
    q['spine'] = -12; q['neck'] = 4
    q['sh_l'] = 22; q['sh_r'] = 26; q['sh_l_out'] = 14; q['sh_r_out'] = 14; q['elbow_l'] = 44; q['elbow_r'] = 40
    q['neck_turn'] = -16 + 8 * math.sin(2 * math.pi * 0.09 * t)
    return q


M1_SEAT = FZ(HK) + 0.50
M1_AT = (hx(HI)[0] + (3.6 if (HI + HK) % 2 == 0 else 1.9) + 0.72, SB * HK - 0.85, 270.0)


def w1_state(t):
    k, i = SEC
    if W1_WALK[0][0] <= t < W1_WALK[-1][0]:
        pf, af = _walk(W1, 'w1', W1_WALK)
        return pf(t), W1.root(pf(t), af(t), floor=FZ(k) + 0.04), True
    if t >= W1_WALK[-1][0] and t < 29.6:
        q = idle(t)
        return q, W1.root(q, W1_WALK[-1][1], floor=FZ(k) + 0.06), True
    if LIFT_T[0] - 0.4 <= t:                                         # rides the lift
        s = smooth(c01((t - LIFT_T[0]) / (LIFT_T[1] - LIFT_T[0]))) if t >= LIFT_T[0] else 0.0
        y, z = lift_at(s)
        q = idle(t, 1.0)
        return q, W1.root(q, (LIFT_X - 0.2, y + 0.2, 150.0), floor=z + 0.12), True
    q = idle(t)
    return q, W1.root(q, W1_WALK[0][1], floor=FZ(k) + 0.022), W1_WALK[0][0] - 0.2 <= t < W1_WALK[0][0]


def w2_state(t):
    if W2_WALK[0][0] <= t < W2_WALK[-1][0]:
        pf, af = _walk(W2, 'w2', W2_WALK)
        fl = HZ + 0.022 if af(t)[1] > HY0 + 0.1 else HZ + 0.07
        return pf(t), W2.root(pf(t), af(t), floor=fl), True
    if t >= W2_WALK[-1][0]:
        q = idle(t, 0.7)
        return q, W2.root(q, W2_WALK[-1][1], floor=HZ + 0.07), t < 39.3
    q = idle(t, 0.7)
    return q, W2.root(q, W2_WALK[0][1], floor=HZ + 0.022), 34.4 <= t


def m1_state(t):
    q = lounge(M1, t, M1_SEAT)
    on = (CASCADE_T[1] <= t < 39.3) or t < BUILD_GONE[0]
    return q, M1.root(q, M1_AT, seat=M1_SEAT), on


def people(tl):
    for fig, fn in ((W1, w1_state), (W2, w2_state), (M1, m1_state)):
        cache = {}

        def st(t, fn=fn, cache=cache):
            if t not in cache:
                if len(cache) > 64:
                    cache.clear()
                cache[t] = fn(t)
            return cache[t]
        fig.animate(tl, pose=lambda t, st=st: st(t)[0], M=lambda t, st=st: st(t)[1], visible=lambda t, st=st: st(t)[2])
    for f in EXTRAS:
        f.animate(tl, visible=lambda t: t < BUILD_GONE[0] or t >= CASCADE_T[1] + 0.2)
    P4.animate(tl, visible=lambda t: ST[5][0] - 0.1 <= t < ST[6][0])
    for q in range(3):
        tl.ev(W1_WALK[0][0] + 0.18 + 0.36 * q, f'w1_step{q}', 0.14, 'pip')
    for q in range(4):
        tl.ev(W2_WALK[0][0] + 0.25 + 0.42 * q, f'w2_step{q}', 0.14, 'pip')


def people_rest(tl):
    q = idle(0.0)
    W1.animate(tl, pose=q, M=W1.root(q, W1_WALK[-1][1], floor=FZ(SEC[0]) + 0.06), visible=True)
    q2 = idle(0.0, 0.7)
    W2.animate(tl, pose=q2, M=W2.root(q2, W2_WALK[0][1], floor=HZ + 0.022), visible=True)
    q3 = lounge(M1, 0.0, M1_SEAT)
    M1.animate(tl, pose=q3, M=M1.root(q3, M1_AT, seat=M1_SEAT), visible=True)
    P4.animate(tl, visible=True)


def music_cfg():
    return dict(bpm=BPM, MUSIC=dict(drop_at=0, chords=[[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62]],
                                    roots=[45, 41, 43, 40], pluck_bars=[0, 1], riser=False, hush=[[8.6, 13.6]], mute=[[13.05, 13.5]]))


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(out, exist_ok=True)
    build()
    rk.write_scene(os.path.join(out, 'scene.bin'))
    timeline().export(DUR, camera, lights, out, subframes=int(os.environ.get('ROOM_SUB', '3')))
    json.dump(music_cfg(), open(os.path.join(out, 'music.json'), 'w'))
