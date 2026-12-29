"""How Do You Build a House on a Slope This Steep? (E2): an explainer told without words. 40 s, realism kit, outdoors.

Frame 1: a steep (35 deg) grassy slope seen from beside the top, the valley falling away behind, a man at the edge. By
0.28 s a steel pile slams into the slope near the lens. The ground in front of a vertical cut fades away (x-ray): sandy
soil over pale grey rock. A translucent ghost house sits straight on the soil, slips, slides 2 m with a soil slump and
rewinds. Steel piles punch through the soil and bite into the rock; a retaining wall rises with gravel behind it and a
drain pipe; rain soaks into the hill, drains through the gravel and out of the pipe past the house. Columns, beams and a
level floor build out over the slope, the beams run 4 m past the last pile (the cantilever), the walls, glass and roof
land and the ground comes back. Inside: a packed storage wall, a window seat with drawers over the view, a sofa and a
kitchen with an island. The oak deck runs out over thin air, the man walks out and sits. Pull back across the valley.

    ROOM_REST=1 python3 ../../pipeline/run.py project.py <workdir> probe 0.5,1.5,...   # finished house, station start poses
    ROOM_REST=1 ROOM_END=1 ...                                                         # station end poses
Units: metres. x = east along the contour, y = downhill (toward the valley), z = up. House floor top z = FZ.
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
DUR = 40.0 if not REST else 30.0
BPM = 120.0
CAPTIONS = []                                    # no on-screen text
I4 = np.eye(4)

# ------------------------------------------------------------------------------------------- the hill
SLOPE = math.tan(math.radians(35.0))             # 0.700
EDGE = 0.25                                      # the plateau edge (front face of the retaining wall)
KNEE = 0.35                                      # rounding of the edge
VALLEY_Z = -25.0
XC = 8.70                                        # the x-ray cut plane (x); the ground east of it fades
ZBOT = -30.0                                     # bottom of the hill block
FZ = 0.30                                        # house floor top
BEAM = (FZ - 0.58, FZ - 0.28)                    # steel beams z (under the floor slab)
PX = (0.30, 3.10, 5.90, 8.70)                    # pile rows (x)
PY = (1.20, 3.20, 5.00)                          # pile columns (y)
PILE_R = 0.16
HX0, HX1, HY0, HY1 = 0.0, 9.0, 0.40, 5.60        # house platform
WY0, WY1 = 0.40, 0.55                            # back wall (y)
GY0, GY1 = 5.45, 5.55                            # glass wall (y)
ZCEIL = FZ + 2.85
DECK = (2.80, 9.00, 5.60, 9.00)                  # deck x0, x1, y0, y1
CANT_Y1 = 9.00
SUN_AZ, SUN_EL = 72.0, 38.0                      # sun azimuth (deg east of north = +y) and elevation
_sd = np.array([math.sin(math.radians(SUN_AZ)) * math.cos(math.radians(SUN_EL)),
                math.cos(math.radians(SUN_AZ)) * math.cos(math.radians(SUN_EL)), math.sin(math.radians(SUN_EL))])
SUN_DIR = -_sd
HDRI = 'kloofendal_48d_partly_cloudy_puresky'
EXT_BOOST = float(os.environ.get('HS_EXT', '0.30'))


def ground(y, x=None):
    """The hill's surface height at y (and x far from the house: gentle bumps)."""
    if y <= EDGE - KNEE:
        z = 0.0
    elif y < EDGE + KNEE:                                    # rounded edge: quadratic blend from flat to the slope
        u = (y - (EDGE - KNEE)) / (2 * KNEE)
        z = -SLOPE * 2 * KNEE * 0.5 * u * u
    else:
        z = -SLOPE * KNEE - SLOPE * (y - EDGE - KNEE) + 0.0
    zs = -SLOPE * (33.0 - EDGE)                              # ease into the valley floor
    if z < zs + 2.0:
        z = zs + 2.0 - 2.0 * (1 - math.exp(-(zs + 2.0 - z) / 2.0))
        z = max(z, VALLEY_Z)
    if y < -8.0:                                             # the hilltop behind rises gently
        z += 0.10 * (-8.0 - y) + 0.002 * (-8.0 - y) ** 2
    if x is not None:
        far = c01((abs(x - 4.5) - 14.0) / 10.0) + c01((y - 26.0) / 10.0) * 0.6
        z += far * (0.9 * math.sin(x * 0.11 + 1.3) * math.sin(y * 0.09 + 0.4) + 0.5 * math.sin(x * 0.05 - y * 0.03))
    return z


def soil_depth(y):
    return 2.8 + 0.28 * math.sin(0.55 * y + 1.0) + 0.14 * math.sin(1.7 * y + 0.3)


def rock_top(y):
    return ground(y) - soil_depth(y)


def oriented(PN, want):
    P, N = PN
    if float((N.reshape(-1, 3) @ np.array(want, float)).mean()) < 0:
        N = -N
    return P, N


# ------------------------------------------------------------------------------------------- materials
def materials():
    mat('grass', tex=3, col=srgb(126, 170, 88), p=(0.10,))
    mat('grass_c', tex=3, col=srgb(126, 170, 88), p=(0.10,))          # the fading ground east of the cut
    mat('grass_s', tex=3, col=srgb(126, 170, 88), p=(0.10,))          # the slumping slab
    mat('meadow', tex=3, col=srgb(150, 186, 110), p=(0.10,))
    mat('hill_far', col=srgb(140, 182, 128), rough=0.9)
    mat('hill_far2', col=srgb(176, 204, 190), rough=0.9)
    mat('river', col=srgb(150, 196, 226), rough=0.15, f0=0.04, glossy=True)
    mat('field1', col=srgb(176, 200, 120), rough=0.9); mat('field2', col=srgb(200, 206, 140), rough=0.9)
    mat('field3', col=srgb(128, 172, 100), rough=0.9)
    mat('soil', tex=3, col=srgb(204, 164, 116), p=(0.05,))
    mat('topsoil', tex=3, col=srgb(150, 112, 78), p=(0.05,))
    mat('soil_s', tex=3, col=srgb(186, 140, 96), p=(0.05,))
    mat('rock', tex=3, col=srgb(196, 194, 190), p=(0.07,))
    mat('studio', col=srgb(236, 238, 240), rough=0.9)
    mat('sky', col=(0, 0, 0), emis=(0.78, 0.86, 0.98))
    mat('ghost', col=srgb(214, 232, 248), rough=0.3)
    mat('ghost_line', col=srgb(170, 200, 232), rough=0.3)
    mat('water', col=srgb(90, 168, 240), rough=0.1, emis=(0.18, 0.42, 0.85))
    mat('rain', col=srgb(150, 196, 240), rough=0.1, emis=(0.12, 0.22, 0.36))
    mat('pile', col=srgb(116, 138, 162), rough=0.30, f0=0.08, glossy=True)          # dusty-blue steel (the accent)
    mat('pile_tip', col=srgb(150, 156, 164), rough=0.3, metal=1)
    mat('steel_w', col=srgb(214, 218, 222), rough=0.35, f0=0.05, glossy=True)        # pale grey painted steel frame
    mat('bolt', col=srgb(170, 176, 184), rough=0.3, metal=1)
    mat('concrete', tex=3, col=srgb(214, 214, 210), p=(0.04,))
    mat('gravel', tex=3, col=srgb(226, 224, 218), p=(0.18,))
    mat('pebble1', col=srgb(206, 200, 186), rough=0.7); mat('pebble2', col=srgb(176, 172, 164), rough=0.7)
    mat('pebble3', col=srgb(222, 214, 198), rough=0.7)
    mat('pipe', col=srgb(196, 202, 208), rough=0.4, f0=0.04, glossy=True)
    mat('pipe_in', col=srgb(96, 104, 114), rough=0.4)
    mat('dust', col=srgb(214, 190, 156), rough=0.95)
    mat('chip', col=srgb(196, 198, 198), rough=0.8)
    mat('render', col=srgb(244, 244, 243), rough=0.6)                             # exterior white render
    mat('white_in', col=srgb(246, 246, 245), rough=0.55)
    mat('ceiling', col=srgb(248, 248, 247))
    mat('slab', col=srgb(226, 226, 224), rough=0.7)
    mat('floor', tex=1, col=srgb(228, 206, 174), col2=srgb(210, 186, 152), rough=0.4, f0=0.04, glossy=True, p=(0.19, 1.5))
    wood_mats('oak', srgb(222, 194, 158), seed=3.0)
    wood_mats('deck', srgb(206, 176, 138), seed=7.0)
    wood_mats('clad', srgb(226, 202, 170), seed=5.0)
    mat('white_cab', col=srgb(244, 244, 242), rough=0.42)
    mat('cab_in', col=srgb(238, 238, 236))
    mat('alu_w', col=srgb(222, 224, 226), rough=0.35, f0=0.04, glossy=True)
    mat('glass', col=srgb(236, 242, 240), rough=0.05)
    mat('chrome', col=srgb(226, 228, 232), rough=0.12, metal=1)
    mat('brass', col=srgb(214, 186, 132), rough=0.3, metal=1)
    mat('marble', tex=11, col=srgb(242, 242, 240), col2=srgb(188, 192, 198), rough=0.25, f0=0.04, glossy=True, p=(0.45,))
    mat('slat', col=srgb(242, 242, 240), rough=0.35, f0=0.04, glossy=True)
    mat('led', col=(0, 0, 0), emis=(7.0, 6.6, 6.0))
    mat('led_off', col=srgb(238, 238, 236))
    mat('bulb', col=(0, 0, 0), emis=(9.0, 8.2, 6.8))
    mat('bulb_off', col=srgb(246, 244, 240))
    mat('shade', col=srgb(246, 244, 240), rough=0.8)
    mat('ceramic', col=srgb(246, 245, 242), rough=0.22, f0=0.04, glossy=True)
    mat('ceramic_b', col=srgb(150, 172, 194), rough=0.25, f0=0.04, glossy=True)      # dusty-blue plates
    mat('ceramic_s', col=srgb(196, 214, 196), rough=0.25, f0=0.04, glossy=True)      # sage bowls
    mat('blackm', col=srgb(70, 70, 74), rough=0.4, f0=0.04, glossy=True)
    mat('sofa_fab', tex=6, col=srgb(222, 220, 216))
    mat('cush_b', tex=6, col=srgb(150, 172, 196))
    mat('cush_w', tex=3, col=srgb(246, 246, 244), rough=0.9, p=(0.04,))
    mat('seat_fab', tex=3, col=srgb(236, 234, 230), rough=0.9, p=(0.04,))
    mat('throw', tex=5, col=srgb(196, 210, 190), p=(2, 0.015))
    mat('rug', tex=7, col=srgb(240, 238, 232), col2=srgb(160, 180, 200), p=(1, 0.11))
    mat('leaf', col=srgb(74, 122, 66)); mat('leaf2', col=srgb(104, 150, 80))
    mat('pine', col=srgb(58, 92, 62), rough=0.9); mat('pine2', col=srgb(74, 110, 72), rough=0.9); mat('pine3', col=srgb(66, 100, 78), rough=0.9)
    mat('bark', col=srgb(120, 96, 76), rough=0.9)
    mat('pine_c', col=srgb(58, 92, 62), rough=0.9); mat('pine2_c', col=srgb(74, 110, 72), rough=0.9); mat('pine3_c', col=srgb(66, 100, 78), rough=0.9)
    mat('bark_c', col=srgb(120, 96, 76), rough=0.9)
    for nm, c in (('c_red', (214, 92, 80)), ('c_blue', (90, 138, 200)), ('c_yel', (240, 196, 80)), ('c_grn', (110, 170, 120)),
                  ('c_pink', (232, 150, 170)), ('c_wht', (246, 244, 240)), ('c_tan', (196, 150, 108)), ('c_navy', (60, 74, 110)),
                  ('c_teal', (70, 160, 160)), ('c_grey', (150, 152, 158)), ('c_lilac', (176, 160, 210)), ('c_coral', (236, 128, 110))):
        mat(nm, col=srgb(*c), rough=0.55)
    mat('leather', col=srgb(176, 124, 84), rough=0.45, f0=0.04, glossy=True)
    mat('wood_board', col=srgb(214, 182, 140), rough=0.6)
    mat('lemon', col=srgb(246, 214, 86), rough=0.45)
    mat('orange', col=srgb(238, 152, 64), rough=0.5)
    mat('tomato', col=srgb(214, 72, 56), rough=0.3, f0=0.04, glossy=True)
    mat('greens', col=srgb(96, 156, 76), rough=0.6)
    mat('print_art', tex=7, col=srgb(244, 236, 224), col2=srgb(150, 172, 196), p=(1, 0.05))
    mat('print_art2', tex=7, col=srgb(236, 240, 236), col2=srgb(196, 150, 120), p=(0, 0.04))


def kit_looks():
    if ph is None or not KIT:
        return
    gr = srgb(120, 156, 94)
    for m in ('grass', 'grass_c', 'grass_s'):
        ph.texture(m, 'grass_ground' if not os.environ.get('HS_GRASS') else os.environ['HS_GRASS'], tile=2.2, tint=gr,
                   tint_amount=0.55, detail=0.8, rough=0.95)
    ph.texture('meadow', 'grass_ground', tile=6.0, tint=srgb(150, 186, 110), tint_amount=0.7, detail=0.5, rough=0.95)
    for m in ('soil', 'soil_s', 'topsoil'):
        ph.texture(m, 'brown_mud_dry', tile=1.6, tint=rk.MATS[rk.MATIDX[m]][1:4], tint_amount=0.85, detail=0.55, rough=0.95)
    ph.texture('rock', 'marble_cliff_02', tile=5.0, tint=srgb(200, 197, 192), tint_amount=0.8, detail=0.7, rough=0.9)
    ph.texture('concrete', 'concrete_floor_02', tile=1.8, tint=rk.MATS[rk.MATIDX['concrete']][1:4], tint_amount=0.8, detail=0.5)
    ph.texture('gravel', 'sandy_gravel', tile=0.9, tint=rk.MATS[rk.MATIDX['gravel']][1:4], tint_amount=0.6, detail=0.9)
    ph.texture('floor', 'laminate_floor_02', rot=90, tint=srgb(228, 206, 174), tint_amount=0.75, rough=0.9)
    for i, ax in enumerate('xyz'):
        ph.texture(f'oak_{ax}', 'oak_veneer_01', tile=0.45, tint=srgb(222, 194, 158), tint_amount=0.92, grain=i, rough=0.85, normal=0.4)
        ph.texture(f'deck_{ax}', 'oak_veneer_01', tile=0.9, tint=srgb(206, 176, 138), tint_amount=0.9, grain=i, rough=0.9, normal=0.6)
        ph.texture(f'clad_{ax}', 'oak_veneer_01', tile=0.9, tint=srgb(226, 202, 170), tint_amount=0.95, grain=i, rough=0.9, normal=0.6)
    for m in ('white_in', 'ceiling', 'render'):
        ph.texture(m, 'white_plaster_02', tile=1.6, tint=rk.MATS[rk.MATIDX[m]][1:4], detail=0.18 if m != 'render' else 0.25, normal=0.25)
    ph.texture('marble', 'marble_01', tile=0.8, tint=srgb(242, 242, 240), tint_amount=0.6, rough=0.6, detail=0.6)
    for m, tex, tile in (('sofa_fab', 'rough_linen', 0.25), ('cush_b', 'rough_linen', 0.22), ('cush_w', 'rough_linen', 0.2),
                         ('seat_fab', 'rough_linen', 0.22), ('throw', 'knitted_fleece', 0.15)):
        ph.texture(m, tex, tile=tile, tint=rk.MATS[rk.MATIDX[m]][1:4], detail=0.5, normal=0.8)
        ph.shade(m, sheen=0.35)
    ph.texture('leather', 'brown_leather', tile=0.3, tint=rk.MATS[rk.MATIDX['leather']][1:4], detail=0.6)
    for nm in ('c_red', 'c_blue', 'c_yel', 'c_grn', 'c_pink', 'c_wht', 'c_tan', 'c_navy', 'c_teal', 'c_grey', 'c_lilac', 'c_coral'):
        ph.texture(nm, 'denim_fabric' if nm in ('c_navy', 'c_blue') else 'cotton_jersey', tile=0.12,
                   tint=rk.MATS[rk.MATIDX[nm]][1:4], detail=0.5, normal=0.6)
    ph.shade('glass', glass=True)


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


def pillow(inst, c, size, tilt, m, yaw=0.0):
    c = np.array(c, float)
    hw, t0, hh = size[0] / 2, size[1], size[2] / 2
    n = 14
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
        add(inst, xform(ellipsoid(c, (0.016, 0.016, L * 0.55), 7), about(c, R('z', a) @ R('x', lean * 0.6))), 'leaf' if k % 2 else 'leaf2')


def mug(inst, x, y, z, m='ceramic', r=0.04, h=0.09, yaw=0.0):
    add(inst, lathe([(0, z), (r, z), (r * 1.04, z + h), (r * 0.9, z + h), (r * 0.86, z + 0.012), (0, z + 0.012)], 18, (x, y)), m)
    a = math.radians(yaw)
    hx, hy = x + math.cos(a) * r * 1.05, y + math.sin(a) * r * 1.05
    pts = [(hx + math.cos(a) * 0.028 * math.sin(s), hy + math.sin(a) * 0.028 * math.sin(s), z + h * 0.5 + 0.03 * math.cos(s))
           for s in np.linspace(0, math.pi, 7)]
    add(inst, tube(pts, 0.006, 6), m)


def plates(inst, x, y, z, r, n, m, gap=0.016):
    for i in range(n):
        zz = z + i * gap
        add(inst, lathe([(0, zz), (r * 0.6, zz), (r * 0.72, zz + 0.004), (r, zz + 0.012), (r * 0.97, zz + 0.014), (r * 0.7, zz + 0.007),
                         (0, zz + 0.007)], 26, (x, y)), m)


def bowl(inst, x, y, z, r, m):
    add(inst, lathe([(0, z), (r * 0.5, z), (r * 0.85, z + r * 0.35), (r, z + r * 0.65), (r * 0.94, z + r * 0.66), (r * 0.8, z + r * 0.36),
                     (r * 0.45, z + 0.008), (0, z + 0.008)], 24, (x, y)), m)


def bottle(inst, x, y, z, r, h, m, cap='chrome'):
    add(inst, lathe([(0, z), (r, z), (r, z + h * 0.8), (r * 0.45, z + h * 0.86), (0, z + h * 0.86)], 14, (x, y)), m)
    add(inst, lathe([(0, z + h * 0.86), (r * 0.42, z + h * 0.86), (r * 0.42, z + h), (0, z + h)], 10, (x, y)), cap)


def pine(inst, x, y, z, h, rng, sfx=''):
    """A layered conifer: trunk and seven drooping tiers with ragged, toothed edges."""
    add(inst, lathe([(0, z), (0.04 * h, z), (0.02 * h, z + 0.9 * h), (0, z + 0.9 * h)], 7, (x, y)), 'bark' + sfx)
    nt = 7
    for k in range(nt):
        f = k / (nt - 1)
        z0 = z + h * (0.14 + 0.72 * f)
        r = 0.27 * h * (1 - 0.82 * f) + 0.03 * h
        n = 14
        a0 = rng.uniform(0, 6.28)
        V = np.zeros((n + 1, 3, 3))
        for i_ in range(n + 1):
            a = a0 + 2 * math.pi * i_ / n
            rr = r * (1.0 if i_ % 2 == 0 else 0.72) * rng.uniform(0.9, 1.08)
            V[i_, 0] = (x, y, z0 + 0.20 * h * (1 - 0.5 * f))
            V[i_, 1] = (x + 0.6 * rr * math.cos(a), y + 0.6 * rr * math.sin(a), z0 + 0.05 * h)
            V[i_, 2] = (x + rr * math.cos(a), y + rr * math.sin(a), z0 - 0.04 * h)
        add(inst, oriented(grid_tris(V), (0, 0, 1)), ('pine', 'pine2', 'pine3')[(k + int(x * 7)) % 3] + sfx)


def facing(center, normal, w, h, L, always=0):
    n = np.array(normal, float); n /= np.linalg.norm(n)
    ref = np.array([0, 0, 1.0]) if abs(n[2]) < 0.9 else np.array([0, 1.0, 0])
    u = np.cross(ref, n); u /= np.linalg.norm(u); v = np.cross(n, u)
    eu, ev = u * w, v * h
    if np.dot(np.cross(eu, ev), n) < 0:
        eu, ev = ev, eu
    c = np.array(center, float) - eu / 2 - ev / 2
    return rect_light(tuple(c), tuple(eu), tuple(ev), L, always=always)


# ------------------------------------------------------------------------------------------- terrain
def ys_fine():
    a = list(np.arange(-60.0, -12.0, 2.0)) + list(np.arange(-12.0, -2.0, 0.5)) + list(np.arange(-2.0, 1.2, 0.1))
    a += list(np.arange(1.2, 14.0, 0.25)) + list(np.arange(14.0, 30.0, 0.6)) + list(np.arange(30.0, 40.01, 2.0))
    return np.array(sorted(set(round(v, 3) for v in a)))


def surface(inst, x0, x1, ys, m, dz=0.0, nx=None):
    xs = np.linspace(x0, x1, nx or max(2, int((x1 - x0) / 1.0) + 1))
    V = np.zeros((len(xs), len(ys), 3))
    for i, x in enumerate(xs):
        for j, y in enumerate(ys):
            V[i, j] = (x, y, ground(y, x) + dz)
    add(inst, oriented(grid_tris(V), (0, 0, 1)), m)


def build_terrain(rng):
    ys = ys_fine()
    # the hill west of the cut (static): grass, then the section face at x = XC (soil over rock)
    xs_w = np.concatenate([np.linspace(-120, -20, 11), np.arange(-19.0, XC + 0.001, 0.5)])
    xs_w = np.array(sorted(set(np.round(np.append(xs_w, XC), 3))))
    V = np.zeros((len(xs_w), len(ys), 3))
    for i, x in enumerate(xs_w):
        for j, y in enumerate(ys):
            V[i, j] = (x, y, ground(y, x))
    add('room', oriented(grid_tris(V), (0, 0, 1)), 'grass')
    ysf = ys[ys <= 40.0]
    for top, bot, m in ((lambda y: ground(y), lambda y: ground(y) - 0.16, 'topsoil'),
                        (lambda y: ground(y) - 0.16, rock_top, 'soil'),
                        (rock_top, lambda y: ZBOT, 'rock')):
        V = np.zeros((len(ysf), 2, 3))
        for i, y in enumerate(ysf):
            V[i, 0] = (XC, y, top(y)); V[i, 1] = (XC, y, bot(y))
        add('room', oriented(grid_tris(V), (1, 0, 0)), m)
    # the ground east of the cut: grass surface only (it fades for the x-ray)
    xs_e = np.array(sorted(set(np.round(np.concatenate([np.arange(XC, 30.0, 0.5), np.linspace(30, 140, 12)]), 3))))
    V = np.zeros((len(xs_e), len(ys), 3))
    for i, x in enumerate(xs_e):
        for j, y in enumerate(ys):
            V[i, j] = (x, y, ground(y, x))
    add('chunk', oriented(grid_tris(V), (0, 0, 1)), 'grass_c')
    # a pale studio floor under the cut-away ground, and the far end of the valley block
    add('room', box(XC, -80, ZBOT - 0.6, 160, 40.0, ZBOT - 0.5), 'studio')
    yv = 40.0
    V = np.zeros((2, 2, 3))
    V[0, 0] = (XC, yv, ground(yv)); V[1, 0] = (140, yv, ground(yv)); V[0, 1] = (XC, yv, ZBOT); V[1, 1] = (140, yv, ZBOT)
    add('room', oriented(grid_tris(V), (0, -1, 0)), 'soil')
    # the valley floor and the far hills (static)
    xs = np.linspace(-220, 220, 45); yv = np.concatenate([np.arange(40.0, 160.0, 8.0), np.arange(160.0, 461.0, 20.0)])
    V = np.zeros((len(xs), len(yv), 3))
    for i, x in enumerate(xs):
        for j, y in enumerate(yv):
            hill = 0.0
            if y > 110:
                hill = (y - 110) * 0.16 * (0.7 + 0.3 * math.sin(x * 0.012 + 0.8)) + 9.0 * math.sin(x * 0.02 + 1.1) * c01((y - 150) / 80)
            V[i, j] = (x, y, ground(40.0, x) + 0.4 * math.sin(x * 0.07) * math.sin(y * 0.05) + max(0.0, hill))
    add('room', oriented(grid_tris(V), (0, 0, 1)), 'meadow')
    # a ring of soft far hills all round (two bands: nearer sage, farther hazy blue-green)
    for k, (r0, r1, hgt, m) in enumerate(((520.0, 820.0, 120.0, 'hill_far'), (800.0, 1300.0, 260.0, 'hill_far2'))):
        na, nr = 61, 7
        V = np.zeros((na, nr, 3))
        for i_ in range(na):
            a = 2 * math.pi * i_ / (na - 1)
            hh = hgt * (0.55 + 0.30 * math.sin(3 * a + 1.0 + k) + 0.15 * math.sin(7 * a + 0.3))
            for j_ in range(nr):
                q = j_ / (nr - 1)
                r = r0 + (r1 - r0) * q
                V[i_, j_] = (4.5 + r * math.sin(a), 10.0 + r * math.cos(a), -26.0 + hh * math.sin(math.pi * q) ** 0.7)
        add('room', oriented(grid_tris(V), (0, 0, 1)), m)
    # the valley: a river and a patchwork of fields
    pts = [(x, 78.0 + 9.0 * math.sin(x * 0.03) + 4.0 * math.sin(x * 0.011 + 1.0), ground(40.0, x) + 0.08) for x in np.arange(-220, 221, 10.0)]
    V = np.zeros((len(pts), 2, 3))
    for i_, (x, y, z) in enumerate(pts):
        V[i_, 0] = (x, y - 3.0, z); V[i_, 1] = (x, y + 3.0, z)
    add('room', oriented(grid_tris(V), (0, 0, 1)), 'river')
    for k in range(26):
        x0, y0 = rng.uniform(-200, 180), rng.uniform(95, 230)
        w_, d_ = rng.uniform(18, 40), rng.uniform(12, 26)
        add('room', box(x0, y0, ground(40.0, x0) + 0.02, x0 + w_, y0 + d_, ground(40.0, x0) + 0.05), ('field1', 'field2', 'field3')[k % 3])
    # pines: a forest on the hilltop behind, a few on the slope's flanks, groves in the valley
    for k in range(190):
        if k < 6:
            continue
        elif k < 34:
            x, y = rng.uniform(-50, 40), rng.uniform(-60, -10)
        elif k < 46:
            x, y = (rng.uniform(-30, -9) if k % 2 else rng.uniform(19, 36)), rng.uniform(1, 20)
        else:
            x, y = rng.uniform(-200, 200), rng.uniform(46, 240)
        if -7 < x < 22 and y > -14 and y < 40 and k >= 6:
            continue
        if -18 < x < 28 and -30 < y < -9:
            continue
        h = rng.uniform(5.0, 9.0) if y < 40 else rng.uniform(6.0, 10.0)
        pine('trees_w' if x < XC else 'trees_e', x, y, ground(y, x) - 0.2, h, rng, '' if x < XC else '_c')


# ------------------------------------------------------------------------------------------- the slump slab and the ghost
SLAB = (1.0, XC + 0.012, 1.48, 10.4, 1.05)          # x0, x1, y0, y1, thickness
GHOST_Y = (1.50, 6.50)
GHOST_FZ = -1.05


def build_slab_ghost():
    x0, x1, y0, y1, th = SLAB
    ys = np.arange(y0, y1 + 0.001, 0.2)
    xs = np.linspace(x0, x1, 9)
    V = np.zeros((len(xs), len(ys), 3))
    for i, x in enumerate(xs):
        for j, y in enumerate(ys):
            V[i, j] = (x, y, ground(y) + 0.012)
    add('slab', oriented(grid_tris(V), (0, 0, 1)), 'grass_s')
    V = np.zeros((len(ys), 2, 3))
    for i, y in enumerate(ys):
        V[i, 0] = (x1, y, ground(y) + 0.012); V[i, 1] = (x1, y, ground(y) - th)
    add('slab', oriented(grid_tris(V), (1, 0, 0)), 'soil_s')
    # the ghost: a level house on a wedge of fill that follows the slope (built at rest; it slides in the timeline)
    g = 'ghost'
    ga, gb = GHOST_Y
    zf = GHOST_FZ
    add(g, box(0.15, ga, zf, 8.85, gb, zf + 2.7), 'ghost')                        # the house volume
    add(g, box(0.05, ga - 0.12, zf + 2.7, 8.95, gb + 0.12, zf + 2.92), 'ghost')   # roof
    n = 12
    yy = np.linspace(ga, gb, n)
    for xx, sgn in ((0.15, -1), (8.85, 1)):                                       # the fill wedge sides
        V = np.zeros((n, 2, 3))
        for i, y in enumerate(yy):
            V[i, 0] = (xx, y, zf); V[i, 1] = (xx, y, min(zf, ground(y)) - 0.05)
        add(g, oriented(grid_tris(V), (sgn, 0, 0)), 'ghost')
    V = np.zeros((2, n, 3))
    for j, y in enumerate(yy):
        V[0, j] = (0.15, y, min(zf, ground(y)) - 0.05); V[1, j] = (8.85, y, min(zf, ground(y)) - 0.05)
    add(g, oriented(grid_tris(V), (0, 0, -1)), 'ghost')
    for k in range(5):                                                              # window lines on the end walls
        yw = ga + 0.6 + k * 0.95
        add(g, box(8.86, yw, zf + 0.9, 8.875, yw + 0.55, zf + 2.0), 'ghost_line')
    add(g, box(8.86, ga, zf - 0.02, 8.875, gb, zf + 0.02), 'ghost_line')
    add(g, box(8.86, ga, zf + 2.68, 8.875, gb, zf + 2.72), 'ghost_line')


# ------------------------------------------------------------------------------------------- piles, wall, gravel, drain
PILES = [(x, y) for x in PX for y in PY]
HOOK = PILES.index((XC, 1.20))


def pile_geom(x, y):
    g = ground(y)
    tip = rock_top(y) - 1.3
    top = min(g + 0.30, BEAM[0] - 0.06)
    return tip, top


def build_piles():
    for k, (x, y) in enumerate(PILES):
        tip, top = pile_geom(x, y)
        cx = x - 0.06 if x == XC else x                     # the cut row sits half proud of the section face
        p = f'pile{k}'
        add(p, tube([(cx, y, tip + 0.25), (cx, y, top - 0.035)], PILE_R, 18), 'pile')
        add(p, lathe([(0, tip), (0.03, tip), (PILE_R, tip + 0.25), (0, tip + 0.25)], 18, (cx, y)), 'pile_tip')
        add(p, box(cx - 0.21, y - 0.21, top - 0.03, cx + 0.21, y + 0.21, top), 'pile')        # cap plate
        if k == HOOK:                                        # the hook's copy (it leaves before the ghost beat)
            for P_, N_, mi in rk.INST[p]:
                rk.INST.setdefault(p + '_h', []).append((P_, N_, mi))
            rk.ORDER.append(p + '_h')
        c = f'col{k}'                                        # the steel column bolted on top
        add(c, box(cx - 0.11, y - 0.11, top, cx + 0.11, y + 0.11, BEAM[0]), 'steel_w')
        add(c, box(cx - 0.20, y - 0.20, top, cx + 0.20, y + 0.20, top + 0.025), 'steel_w')
        for dx in (-0.15, 0.15):
            for dy in (-0.15, 0.15):
                add(c, lathe([(0, top + 0.025), (0.018, top + 0.025), (0.018, top + 0.05), (0, top + 0.05)], 8, (cx + dx, y + dy)), 'bolt')


RW = (-0.05, EDGE, -3.4, 0.05)                    # retaining wall y0, y1, z0, z1
GRAVEL = (-0.95, -0.05, -3.0, -0.22)
PIPE_PTS = [(-0.80, -2.92), (EDGE + 0.05, -3.00), (10.5, ground(10.5) + 0.05)]


def build_wall_gravel_pipe(rng):
    y0, y1, z0, z1 = RW
    w = 'rwall'
    add(w, box(-1.0, y0, z0 + 0.4, XC + 0.03, y1, z1), 'concrete')
    add(w, box(-1.0, -0.95, z0, XC + 0.03, 0.95, z0 + 0.4), 'concrete')           # footing (heel under the gravel, toe downhill)
    add(w, box(-1.0, y0 - 0.02, z1, XC + 0.03, y1 + 0.02, z1 + 0.04), 'concrete')         # cap
    ga, gb, gz0, gz1 = GRAVEL
    add('gravel', box(-1.0, ga, gz0, XC + 0.015, gb, gz1), 'gravel')
    for k in range(60):                                                             # pebbles that pour in at the face
        yy = rng.uniform(ga + 0.08, gb - 0.08); zz = rng.uniform(gz0 + 0.1, gz1 - 0.1)
        r = rng.uniform(0.06, 0.11)
        add(f'peb{k % 6}', ellipsoid((XC + 0.03, yy, zz), (r * 0.8, r, r * 0.8), 7), ('pebble1', 'pebble2', 'pebble3')[k % 3])
    # the drain: a half-cut pipe (the channel is open toward the camera), from the gravel's foot through the wall
    pts = []
    for (ya, za), (yb, zb) in zip(PIPE_PTS[:-1], PIPE_PTS[1:]):
        n = max(2, int(math.hypot(yb - ya, zb - za) / 0.25))
        for s in np.linspace(0, 1, n, endpoint=False):
            pts.append((ya + (yb - ya) * s, za + (zb - za) * s))
    pts.append(PIPE_PTS[-1])
    r, xc = 0.16, XC + 0.02
    na = 16
    V = np.zeros((len(pts), na, 3)); Vi = np.zeros((len(pts), na, 3))
    for i, (y, z) in enumerate(pts):
        j0 = max(0, i - 1); j1 = min(len(pts) - 1, i + 1)
        ty, tz = pts[j1][0] - pts[j0][0], pts[j1][1] - pts[j0][1]
        L = math.hypot(ty, tz); ty, tz = ty / L, tz / L
        ny, nz = -tz, ty
        for j, a in enumerate(np.linspace(0.0, 2 * math.pi, na)):
            V[i, j] = (xc + r * math.cos(a), y + ny * r * math.sin(a), z + nz * r * math.sin(a))
            Vi[i, j] = (xc + 0.88 * r * math.cos(a), y + ny * 0.88 * r * math.sin(a), z + nz * 0.88 * r * math.sin(a))
    add('pipe', grid_tris(V), 'pipe')
    add('pipe', grid_tris(Vi), 'pipe_in')
    for i in (0, len(pts) - 1):                                                     # rims
        ring = [tuple(V[i, j]) for j in range(na)]
        add('pipe', tube(ring, 0.012, 6, caps=False), 'pipe')


# ------------------------------------------------------------------------------------------- the frame and the house
def build_frame():
    zb0, zb1 = BEAM
    for r, x in enumerate(PX):
        cx = x - 0.06 if x == XC else x
        add(f'by{r}', box(cx - 0.09, HY0, zb0, cx + 0.09, HY1, zb1), 'steel_w')
        add(f'cant{r}', box(cx - 0.085, HY1, zb0 + 0.01, cx + 0.085, CANT_Y1, zb1 - 0.005), 'steel_w')
        add(f'cant{r}', box(cx - 0.10, CANT_Y1 - 0.01, zb0 + 0.01, cx + 0.10, CANT_Y1, zb1 - 0.005), 'steel_w')
    for c, y in enumerate(PY + (HY0 + 0.08, HY1 - 0.08)):
        add(f'bx{c}', box(HX0 - 0.10, y - 0.07, zb0 + 0.03, HX1 + 0.10, y + 0.07, zb1 - 0.002), 'steel_w')
    add('bxd', box(DECK[0], CANT_Y1 - 0.12, zb0 + 0.03, DECK[1], CANT_Y1 - 0.02, zb1 - 0.006), 'steel_w')
    # the floor platform (slab) with its white edge
    add('plat', box(HX0 - 0.10, HY0, zb1, HX1 + 0.10, HY1, FZ - 0.03), 'slab')


def build_house(rng):
    zc = ZCEIL
    # back wall (uphill), with the entry door at its west end
    b = 'wback'
    add(b, box(HX0, WY0, FZ - 0.03, 1.15, WY1, zc), 'render')
    add(b, box(2.05, WY0, FZ - 0.03, HX1, WY1, zc), 'render')
    add(b, box(1.15, WY0, FZ + 2.15, 2.05, WY1, zc), 'render')
    add(b, box(1.16, WY0 + 0.04, FZ, 2.04, WY0 + 0.08, FZ + 2.14), 'oak_z')       # the door (closed)
    add(b, box(HX0 + 0.002, WY1, FZ, HX1 - 0.002, WY1 + 0.004, zc), 'white_in')
    # west gable
    w = 'wwest'
    add(w, box(HX0, WY1, FZ - 0.03, HX0 + 0.15, GY0, zc), 'render')
    add(w, box(HX0 + 0.15, WY1 + 0.004, FZ, HX0 + 0.154, GY0, zc), 'white_in')
    for k in range(5):                                                              # oak strip by the glass corner
        y = 4.12 + k * 0.285
        add(w, box(HX0 - 0.03, y, FZ - 0.03, HX0, y + 0.27, zc + 0.10), 'clad_z')
    # east gable with the kitchen window (opening y 1.70..3.40, z FZ+1.00..FZ+2.35)
    e = 'weast'
    wy0, wy1, wz0, wz1 = 1.70, 3.40, FZ + 1.00, FZ + 2.35
    x0, x1 = HX1 - 0.15, HX1
    for bb in (box(x0, WY1, FZ - 0.03, x1, wy0, zc), box(x0, wy1, FZ - 0.03, x1, GY0, zc), box(x0, wy0, FZ - 0.03, x1, wy1, wz0),
               box(x0, wy0, wz1, x1, wy1, zc)):
        add(e, bb, 'render')
    for (ya, yb) in ((WY1, wy0), (wy1, GY0)):
        add(e, box(x0 - 0.004, ya, FZ, x0, yb, zc), 'white_in')
    add(e, box(x0 - 0.004, wy0, FZ, x0, wy1, wz0), 'white_in'); add(e, box(x0 - 0.004, wy0, wz1, x0, wy1, zc), 'white_in')
    for k in range(5):                                                              # oak strip by the glass corner
        y = 4.12 + k * 0.285
        add(e, box(x1, y, FZ - 0.03, x1 + 0.03, y + 0.27, zc + 0.10), 'clad_z')
    for bb in (box(x0, wy0, wz0, x1, wy0 + 0.04, wz1), box(x0, wy1 - 0.04, wz0, x1, wy1, wz1), box(x0, wy0, wz0, x1, wy1, wz0 + 0.04),
               box(x0, wy0, wz1 - 0.04, x1, wy1, wz1)):
        add(e, bb, 'alu_w')
    if BLENDER_RUN:
        pane(e, 'x', HX1 - 0.07, wy0 + 0.04, wy1 - 0.04, wz0 + 0.04, wz1 - 0.04)
    for i in range(24):                                                             # the slatted blind (inside), tilted
        z = wz1 - 0.06 - i * ((wz1 - wz0 - 0.12) / 23)
        add('blind', xform(box(-0.014, wy0 + 0.05, -0.0015, 0.014, wy1 - 0.05, 0.0015), T(x0 - 0.05, 0, z) @ R('y', math.radians(26))), 'slat')
    add('blind', box(x0 - 0.075, wy0 + 0.04, wz1 - 0.04, x0 - 0.03, wy1 - 0.04, wz1 - 0.005), 'slat')
    # the glass wall (valley side): frame, fixed panes and the sliding door at x 4.5..6.0
    gw = 'gwall'
    add(gw, box(HX0 + 0.003, GY0, FZ - 0.027, HX1 - 0.003, GY1, FZ + 0.015), 'alu_w')
    add(gw, box(HX0, GY0, zc - 0.06, HX1, GY1, zc), 'alu_w')
    for x in (HX0 + 0.15, 1.6, 3.05, 4.5, 6.0, 7.45, HX1 - 0.15):
        add(gw, box(x - 0.025, GY0, FZ, x + 0.025, GY1, zc - 0.06), 'alu_w')
    if BLENDER_RUN:
        for (a, b_) in ((HX0 + 0.175, 1.575), (1.625, 3.025), (3.075, 4.475), (6.025, 7.425), (7.475, HX1 - 0.175)):
            pane(gw, 'y', (GY0 + GY1) / 2, a, b_, FZ + 0.015, zc - 0.06)
    d = 'gdoor'                                                                     # on its own track just inside
    yd0, yd1 = GY0 - 0.07, GY0 - 0.03
    add(d, box(4.52, yd0, FZ + 0.015, 4.56, yd1, zc - 0.07), 'alu_w')
    add(d, box(5.96, yd0, FZ + 0.015, 6.0, yd1, zc - 0.07), 'alu_w')
    add(d, box(4.56, yd0, FZ + 0.015, 5.96, yd1, FZ + 0.06), 'alu_w')
    add(d, box(4.56, yd0, zc - 0.11, 5.96, yd1, zc - 0.07), 'alu_w')
    add(d, box(5.86, yd0 - 0.03, FZ + 0.9, 5.88, yd0, FZ + 1.3), 'chrome')
    if BLENDER_RUN:
        pane(d, 'y', (yd0 + yd1) / 2, 4.56, 5.96, FZ + 0.06, zc - 0.11)
    # roof: slab with an overhang, white fascia and a ceiling
    r = 'roof'
    add(r, box(HX0 - 0.30, WY0 - 0.30, zc, HX1 + 0.30, GY1 + 0.70, zc + 0.10), 'render')
    add(r, box(HX0 - 0.30, WY0 - 0.30, zc + 0.10, HX1 + 0.30, GY1 + 0.70, zc + 0.18), 'render')
    add(r, box(HX0 + 0.15, WY1, zc - 0.012, HX1 - 0.15, GY0, zc), 'ceiling')
    add(r, box(HX0 - 0.30, GY1, zc - 0.02, HX1 + 0.30, GY1 + 0.70, zc), 'clad_x')                   # oak soffit outside
    # downlights (off; on at the lights-on beat)
    for k, (x, y) in enumerate(DL):
        add('dl_off', lathe([(0, zc - 0.014), (0.06, zc - 0.014), (0.06, zc - 0.012), (0, zc - 0.012)], 16, (x, y)), 'led_off')
        add('dl_on', lathe([(0, zc - 0.015), (0.058, zc - 0.015), (0.058, zc - 0.013), (0, zc - 0.013)], 16, (x, y)), 'led')
    # oak floor boards (6 strips) inside
    for k in range(6):
        ya, yb = WY1 + k * (GY0 - WY1) / 6, WY1 + (k + 1) * (GY0 - WY1) / 6
        add(f'fl{k}', box(HX0 + 0.15, ya + (0.001 if k else 0.0), FZ - 0.03, HX1 - 0.15, yb, FZ), 'floor')


DL = [(1.2, 2.2), (3.4, 2.2), (1.2, 4.2), (3.4, 4.2), (5.4, 3.0), (5.4, 1.4)]


# ------------------------------------------------------------------------------------------- inside: the storage wall
SWY = (WY1 + 0.004, 0.95)                         # storage wall back / front plane (y)
SWX = [0.15 + 0.95 * k for k in range(7)]         # module edges x 0.15 .. 5.85
SWZ = [FZ + 0.08 + 0.38 * k for k in range(7)] + [ZCEIL - 0.02]   # shelf levels
SWD = ((0, 'L'), (0, 'R'), (4, 'L'), (4, 'R'))    # door leaves (module, side)
SWDR = ((2, 0), (2, 1), (5, 0), (5, 1))           # drawers (module, level)
DR_OUT = 0.44


def sw_shelves(inst, k, skip=()):
    xa, xb = SWX[k] + 0.009, SWX[k + 1] - 0.009
    for j, z in enumerate(SWZ[1:-1], 1):
        if j in skip:
            continue
        add(inst, box(xa, SWY[0], z - 0.022, xb, SWY[1] - 0.012, z), 'white_cab')


def build_storage(rng):
    s = 'sw'
    y0, y1 = SWY
    for x in SWX:                                                                   # uprights
        add(s, box(x - 0.009, y0, FZ, x + 0.009, y1, ZCEIL - 0.004), 'white_cab')
    add(s, box(SWX[0], y0, FZ, SWX[-1], y1 - 0.03, SWZ[0]), 'white_cab')           # plinth
    add(s, box(SWX[0] + 0.009, y0, FZ + 0.004, SWX[-1] - 0.009, y0 + 0.004, ZCEIL - 0.01), 'cab_in')
    for k in range(6):
        sw_shelves(s, k, skip=(1,) if k in (2, 5) else ())
    for k in (2, 5):                                                                 # drawer housing divider
        add(s, box(SWX[k] + 0.009, y0, SWZ[1] - 0.012, SWX[k + 1] - 0.009, y1 - 0.012, SWZ[1]), 'cab_in')
    add('swled', box(SWX[0] + 0.02, y1 - 0.06, SWZ[-2] - 0.0245, SWX[-1] - 0.02, y1 - 0.04, SWZ[-2] - 0.0225), 'led_off')
    add('swled_on', box(SWX[0] + 0.02, y1 - 0.06, SWZ[-2] - 0.0250, SWX[-1] - 0.02, y1 - 0.04, SWZ[-2] - 0.0235), 'led')
    # contents per module (level j sits on SWZ[j])
    cx = lambda k: (SWX[k] + SWX[k + 1]) / 2
    ym = (y0 + y1) / 2
    linen = [[(246, 244, 240), (196, 210, 190), (150, 172, 196)], [(236, 170, 170), (246, 244, 240), (230, 214, 190)],
             [(150, 172, 196), (240, 214, 140), (246, 244, 240)], [(110, 170, 120), (236, 128, 110), (246, 244, 240)]]
    c = 'swc0'                                                                       # behind doors: linens, towels, baskets
    for j in range(1, 6):
        for q, xx in enumerate((cx(0) - 0.22, cx(0) + 0.22)):
            if j == 3 and q == 1:
                add(c, rbox((xx, ym, SWZ[j] + 0.13), (0.40, 0.32, 0.26), 0.03, 3), 'c_tan')
                continue
            kp.folded(c, xx, ym, SWZ[j], (0.40, 0.30, 0.05), linen[(j + q) % 4], 5 if j != 5 else 4, rng, axis='x',
                      tex='knitted_fleece' if j % 2 else 'cotton_jersey', prints=([None, 'stripes', None] if (j + q) % 3 == 0 else None))
    for q in range(3):
        kp.boxed(c, (cx(0) - 0.29 + 0.29 * q, ym, SWZ[6]), (0.27, 0.32, 0.30), print_=('check', 'geo', 'dots')[q],
                 palette=('pastel', 'earth', 'fresh')[q], seed=200 + q)
    c = 'swc1'                                                                       # open: books, basket, vase, boxes
    kp.books(c, SWX[1] + 0.03, y1 - 0.03, SWZ[1], 22, rng, along='x', depth=0.24, h=(0.24, 0.32))
    kp.books(c, SWX[1] + 0.03, y1 - 0.03, SWZ[2], 12, rng, along='x', depth=0.22, h=(0.22, 0.30))
    add(c, rbox((cx(1) + 0.24, ym, SWZ[2] + 0.12), (0.36, 0.30, 0.24), 0.03, 3), 'c_tan')
    kp.boxed(c, (cx(1) - 0.20, ym, SWZ[3]), (0.38, 0.30, 0.22), print_='stripes', palette='pastel', seed=210)
    kp.boxed(c, (cx(1) - 0.20, ym, SWZ[3] + 0.22), (0.34, 0.28, 0.12), print_='dots', palette='pastel', seed=211)
    kp.books(c, cx(1) + 0.05, y1 - 0.03, SWZ[3], 10, rng, along='x', depth=0.22, h=(0.20, 0.28))
    kp.books(c, SWX[1] + 0.03, y1 - 0.03, SWZ[4], 9, rng, along='x', depth=0.2, h=(0.18, 0.26))
    add(c, lathe([(0, SWZ[4]), (0.07, SWZ[4]), (0.09, SWZ[4] + 0.12), (0.05, SWZ[4] + 0.24), (0.055, SWZ[4] + 0.27), (0, SWZ[4] + 0.27)], 22,
                 (cx(1) + 0.28, ym)), 'ceramic_b')
    for q in range(3):
        kp.boxed(c, (cx(1) - 0.29 + 0.29 * q, ym, SWZ[5]), (0.27, 0.30, 0.26), print_=('geo', 'check', 'stripes')[q],
                 palette=('fresh', 'pastel', 'earth')[q], seed=215 + q)
    kp.books(c, SWX[1] + 0.03, y1 - 0.03, SWZ[6], 20, rng, along='x', depth=0.22, h=(0.24, 0.33))
    c = 'swc2'                                                                       # records above the drawers
    for q in range(16):
        xx = SWX[2] + 0.05 + q * 0.052
        sk = rng.uniform(-0.05, 0.05)
        m = kp.print_mat(f'rec{q % 8}', ('geo', 'dots', 'waves', 'stripes', 'confetti', 'check', 'leaves', 'motif')[q % 8],
                         ('fresh', 'fresh', 'pastel', 'earth', 'pastel', 'earth', 'navy', 'pastel')[q % 8], seed=300 + q % 8, tile=(0.31, 0.31))
        add(c, xform(box(-0.003, -0.155, 0, 0.003, 0.155, 0.31), T(xx, ym, SWZ[2]) @ R('y', sk)), m)
    kp.books(c, SWX[2] + 0.03, y1 - 0.03, SWZ[3], 18, rng, along='x', depth=0.2, h=(0.18, 0.27))
    kp.boxed(c, (cx(2) - 0.20, ym, SWZ[4]), (0.38, 0.30, 0.20), print_='geo', palette='fresh', seed=220)
    kp.boxed(c, (cx(2) + 0.21, ym, SWZ[4]), (0.36, 0.30, 0.26), print_='check', palette='fresh', seed=221)
    kp.books(c, SWX[2] + 0.03, y1 - 0.03, SWZ[5], 16, rng, along='x', depth=0.2, h=(0.2, 0.3))
    for q in range(3):
        kp.boxed(c, (cx(2) - 0.29 + 0.29 * q, ym, SWZ[6]), (0.27, 0.30, 0.28), print_=('stripes', 'dots', 'geo')[q],
                 palette=('pastel', 'earth', 'pastel')[q], seed=225 + q)
    c = 'swc3'
    kp.books(c, SWX[3] + 0.03, y1 - 0.03, SWZ[0], 20, rng, along='x', depth=0.26, h=(0.28, 0.35))
    for q in range(2):
        add(c, rbox((cx(3) - 0.21 + 0.42 * q, ym, SWZ[1] + 0.12), (0.38, 0.30, 0.24), 0.03, 3), 'c_tan')
    kp.books(c, SWX[3] + 0.03, y1 - 0.03, SWZ[2], 8, rng, along='x', depth=0.22, h=(0.2, 0.28))
    add(c, box(cx(3) + 0.02, y0 + 0.06, SWZ[2], cx(3) + 0.40, y0 + 0.09, SWZ[2] + 0.30), 'oak_y')       # a framed print
    add(c, box(cx(3) + 0.04, y0 + 0.09, SWZ[2] + 0.02, cx(3) + 0.38, y0 + 0.095, SWZ[2] + 0.28), 'print_art')
    kp.boxed(c, (cx(3), ym, SWZ[3]), (0.80, 0.30, 0.16), print_='stripes', palette='fresh', seed=230)
    kp.books(c, SWX[3] + 0.03, y1 - 0.03, SWZ[3] + 0.16, 14, rng, along='x', depth=0.2, h=(0.16, 0.2))
    kp.books(c, SWX[3] + 0.03, y1 - 0.03, SWZ[4], 21, rng, along='x', depth=0.22, h=(0.22, 0.31))
    for q in range(2):
        add(c, rbox((cx(3) - 0.21 + 0.42 * q, ym, SWZ[5] + 0.12), (0.38, 0.30, 0.24), 0.03, 3), 'c_tan')
    for q in range(3):
        kp.boxed(c, (cx(3) - 0.29 + 0.29 * q, ym, SWZ[6]), (0.27, 0.30, 0.28), print_=('dots', 'geo', 'check')[q],
                 palette=('fresh', 'fresh', 'pastel')[q], seed=235 + q)
    c = 'swc4'                                                                       # behind doors: boxes, games, clothes
    for j in range(1, 6):
        if j % 2:
            for q in range(4):
                kp.boxed(c, (SWX[4] + 0.13 + 0.225 * q, ym, SWZ[j]), (0.21, 0.30, 0.06 + 0.02 * (q % 2)),
                         print_=('geo', 'confetti', 'dots', 'stripes')[(q + j) % 4], palette=('pastel', 'earth', 'fresh', 'fresh')[(q + j) % 4],
                         seed=240 + 4 * j + q)
                kp.boxed(c, (SWX[4] + 0.13 + 0.225 * q, ym, SWZ[j] + 0.09), (0.21, 0.30, 0.07),
                         print_=('stripes', 'dots', 'geo', 'check')[(q + j) % 4], palette=('pastel', 'earth', 'pastel', 'fresh')[(q + j) % 4],
                         seed=260 + 4 * j + q)
                kp.boxed(c, (SWX[4] + 0.13 + 0.225 * q, ym, SWZ[j] + 0.17), (0.20, 0.28, 0.12),
                         print_=('check', 'geo', 'stripes', 'dots')[(q + j) % 4], palette=('fresh', 'fresh', 'pastel', 'pastel')[(q + j) % 4],
                         seed=280 + 4 * j + q)
        else:
            for q, xx in enumerate((cx(4) - 0.22, cx(4) + 0.22)):
                kp.folded(c, xx, ym, SWZ[j], (0.40, 0.30, 0.045), linen[(j + q + 1) % 4], 6, rng, axis='x', prints=['stripes', None, 'dots'])
    for q in range(3):
        kp.boxed(c, (cx(4) - 0.29 + 0.29 * q, ym, SWZ[6]), (0.27, 0.32, 0.30), print_=('geo', 'stripes', 'check')[q],
                 palette=('earth', 'pastel', 'fresh')[q], seed=300 + q)
    c = 'swc5'
    kp.books(c, SWX[5] + 0.03, y1 - 0.03, SWZ[2], 9, rng, along='x', depth=0.22, h=(0.2, 0.3))
    add(c, rbox((cx(5) + 0.23, ym, SWZ[2] + 0.12), (0.36, 0.30, 0.24), 0.03, 3), 'c_tan')
    kp.boxed(c, (cx(5) - 0.20, ym, SWZ[3]), (0.36, 0.30, 0.24), print_='dots', palette='fresh', seed=310)
    kp.books(c, cx(5) + 0.02, y1 - 0.03, SWZ[3], 9, rng, along='x', depth=0.2, h=(0.2, 0.28))
    kp.books(c, SWX[5] + 0.03, y1 - 0.03, SWZ[4], 20, rng, along='x', depth=0.22, h=(0.22, 0.32))
    kp.boxed(c, (cx(5), ym, SWZ[5]), (0.78, 0.30, 0.14), print_='geo', palette='pastel', seed=311)
    kp.boxed(c, (cx(5), ym, SWZ[5] + 0.14), (0.70, 0.28, 0.12), print_='stripes', palette='fresh', seed=312)
    for q in range(3):
        kp.boxed(c, (cx(5) - 0.29 + 0.29 * q, ym, SWZ[6]), (0.27, 0.30, 0.28), print_=('check', 'dots', 'geo')[q],
                 palette=('fresh', 'pastel', 'earth')[q], seed=315 + q)
    # doors (oak, hinged at the module's outer edges, built closed) and drawers (oak fronts, packed)
    for (k, sd) in SWD:
        xa, xb = SWX[k] + 0.012, SWX[k + 1] - 0.012
        xm = (xa + xb) / 2
        a, b_ = (xa, xm - 0.002) if sd == 'L' else (xm + 0.002, xb)
        d = f'swd{k}{sd}'
        add(d, box(a, y1 + 0.002, FZ + 0.085, b_, y1 + 0.024, ZCEIL - 0.012), 'oak_z')
        hx = b_ - 0.035 if sd == 'L' else a + 0.035
        add(d, box(hx - 0.006, y1 + 0.024, FZ + 1.05, hx + 0.006, y1 + 0.034, FZ + 1.45), 'brass')
    for (k, lv) in SWDR:
        xa, xb = SWX[k] + 0.012, SWX[k + 1] - 0.012
        za, zb = SWZ[lv] + 0.004, SWZ[lv + 1] - 0.016
        d = f'swdr{k}{lv}'
        add(d, box(xa, y1 + 0.002, za, xb, y1 + 0.024, zb), 'oak_x')
        add(d, box((xa + xb) / 2 - 0.10, y1 + 0.024, zb - 0.06, (xa + xb) / 2 + 0.10, y1 + 0.034, zb - 0.045), 'brass')
        add(d, box(xa + 0.02, y0 + 0.03, za + 0.01, xb - 0.02, y1 + 0.002, za + 0.024), 'cab_in')
        for bb in (box(xa + 0.02, y0 + 0.03, za + 0.024, xa + 0.034, y1, zb - 0.06), box(xb - 0.034, y0 + 0.03, za + 0.024, xb - 0.02, y1, zb - 0.06),
                   box(xa + 0.034, y0 + 0.03, za + 0.024, xb - 0.034, y0 + 0.044, zb - 0.06)):
            add(d, bb, 'cab_in')
        c = f'swdrc{k}{lv}'
        zc0 = za + 0.024
        if (k, lv) == (2, 0):                                                      # vinyl records, sleeves up
            for q in range(15):
                m = f'rec{q % 8}'
                add(c, xform(box(-0.003, -0.15, 0, 0.003, 0.15, 0.30), T(xa + 0.06 + q * 0.055, ym + 0.02, zc0) @ R('y', 0.12 * math.sin(q * 1.7))), m)
        elif (k, lv) == (2, 1):                                                    # board games and puzzles
            for q in range(3):
                kp.boxed(c, (xa + 0.16 + 0.3 * q, ym + 0.02, zc0), (0.28, 0.30, 0.07), print_=('confetti', 'geo', 'dots')[q],
                         palette=('pastel', 'earth', 'fresh')[q], seed=330 + q)
                kp.boxed(c, (xa + 0.16 + 0.3 * q, ym + 0.02, zc0 + 0.07), (0.27, 0.29, 0.06), print_=('stripes', 'check', 'waves')[q],
                         palette=('fresh', 'pastel', 'pastel')[q], seed=335 + q)
                kp.boxed(c, (xa + 0.16 + 0.3 * q, ym + 0.02, zc0 + 0.13), (0.26, 0.28, 0.08), print_=('dots', 'confetti', 'geo')[q],
                         palette=('fresh', 'fresh', 'earth')[q], seed=340 + q)
        elif (k, lv) == (5, 0):                                                    # shoes
            for q, m in enumerate(('c_wht', 'c_coral', 'c_navy', 'c_tan')):
                for s_ in (-0.05, 0.05):
                    xx = xa + 0.12 + 0.21 * q + s_
                    add(c, rbox((xx, ym + 0.02, zc0 + 0.012), (0.085, 0.26, 0.024), 0.01, 3), 'c_wht')
                    add(c, ellipsoid((xx, ym, zc0 + 0.06), (0.04, 0.10, 0.045), 10), m)
        else:                                                                       # knitwear and scarves, rolled
            for q in range(4):
                for r_ in range(2):
                    add(c, tube([(xa + 0.11 + 0.21 * q, ym - 0.12, zc0 + 0.06 + 0.11 * r_), (xa + 0.11 + 0.21 * q, ym + 0.14, zc0 + 0.06 + 0.11 * r_)],
                                0.055, 12), ('c_coral', 'cush_b', 'throw', 'c_yel', 'c_lilac', 'c_grn', 'c_pink', 'c_teal')[(2 * q + r_) % 8])


# ------------------------------------------------------------------------------------------- window seat, living
WS = (0.25, 3.05, 4.90, GY0 - 0.02, FZ + 0.44)
WSD = ((0.29, 1.19), (1.21, 2.11), (2.13, 3.01))
WSD_OUT = 0.40


def build_seat_living(rng):
    x0, x1, y0, y1, zt = WS
    s = 'ws'
    add(s, box(x0, y0 + 0.02, FZ, x1, y1, FZ + 0.06), 'white_cab')
    for x in (x0, WSD[0][1] + 0.01, WSD[1][1] + 0.01, x1 - 0.02):
        add(s, box(x, y0 + 0.02, FZ, x + 0.02, y1, zt - 0.04), 'white_cab')
    add(s, box(x0 + 0.02, y1 - 0.02, FZ + 0.06, x1 - 0.02, y1, zt - 0.04), 'cab_in')
    wood(s, x0 - 0.02, y0 - 0.01, zt - 0.04, x1 + 0.02, y1, zt, 'oak')
    add('wscu', rbox(((x0 + x1) / 2, (y0 + y1) / 2 + 0.01, zt + 0.05), (x1 - x0 - 0.04, y1 - y0 - 0.04, 0.10), 0.04, 5), 'seat_fab')
    pillow('wspil', (0.75, y1 - 0.10, zt + 0.28), (0.50, 0.15, 0.40), -0.25, 'cush_b')
    pillow('wspil', (1.30, y1 - 0.10, zt + 0.27), (0.46, 0.14, 0.38), -0.22, 'throw')
    pillow('wspil', (2.55, y1 - 0.10, zt + 0.27), (0.46, 0.14, 0.38), -0.22, 'cush_w')
    for i, (a, b_) in enumerate(WSD):
        d = f'wsd{i}'
        za, zb = FZ + 0.07, zt - 0.05
        add(d, box(a, y0 - 0.002, za, b_, y0 + 0.02, zb), 'oak_x')
        add(d, box((a + b_) / 2 - 0.08, y0 - 0.012, zb - 0.07, (a + b_) / 2 + 0.08, y0 - 0.002, zb - 0.055), 'brass')
        add(d, box(a + 0.02, y0 + 0.02, za + 0.01, b_ - 0.02, y1 - 0.04, za + 0.025), 'cab_in')
        for bb in (box(a + 0.02, y0 + 0.02, za + 0.025, a + 0.035, y1 - 0.04, zb - 0.05), box(b_ - 0.035, y0 + 0.02, za + 0.025, b_ - 0.02, y1 - 0.04, zb - 0.05),
                   box(a + 0.035, y1 - 0.055, za + 0.025, b_ - 0.035, y1 - 0.04, zb - 0.05)):
            add(d, bb, 'cab_in')
        c = f'wsdc{i}'
        z0 = za + 0.025
        ym = (y0 + y1) / 2
        if i == 0:                                                                   # blankets
            for q, xx in enumerate((a + 0.22, b_ - 0.22)):
                kp.folded(c, xx, ym, z0, (0.38, 0.40, 0.055), [(196, 210, 190), (236, 170, 170), (246, 244, 240), (150, 172, 196)][q:] +
                          [(240, 214, 140)], 4, rng, axis='x', tex='knitted_fleece')
        elif i == 1:                                                                 # board games
            for q in range(2):
                for r_ in range(3):
                    kp.boxed(c, (a + 0.23 + 0.42 * q, ym, z0 + 0.075 * r_), (0.40, 0.38, 0.07),
                             print_=('confetti', 'geo', 'dots', 'stripes', 'check', 'waves')[(q * 3 + r_) % 6],
                             palette=('kids', 'snack', 'fresh', 'berry', 'pastel', 'kids')[(q * 3 + r_) % 6], seed=360 + q * 3 + r_)
        else:                                                                        # books and a basket of slippers
            kp.books(c, a + 0.04, ym + 0.16, z0, 13, rng, along='x', depth=0.2, h=(0.18, 0.26))
            add(c, rbox((b_ - 0.20, ym - 0.06, z0 + 0.09), (0.32, 0.28, 0.18), 0.03, 3), 'c_tan')
            for q in range(2):
                add(c, ellipsoid((b_ - 0.26 + 0.10 * q, ym - 0.06, z0 + 0.19), (0.045, 0.11, 0.035), 10), 'c_pink')
    # rug, sofa, coffee table, floor lamp
    add('rug', rbox((2.70, 3.10, FZ + 0.006), (3.50, 2.70, 0.012), 0.005, 3), 'rug')
    sx0, sx1, sy0, sy1 = 1.45, 3.95, 1.78, 2.70
    f = 'sofa'
    add(f, rbox((sx0 + 0.08, (sy0 + sy1) / 2, FZ + 0.33), (0.16, sy1 - sy0, 0.50), 0.05, 5), 'sofa_fab')
    add(f, rbox((sx1 - 0.08, (sy0 + sy1) / 2, FZ + 0.33), (0.16, sy1 - sy0, 0.50), 0.05, 5), 'sofa_fab')
    add(f, rbox(((sx0 + sx1) / 2, sy0 + 0.10, FZ + 0.48), (sx1 - sx0 - 0.30, 0.20, 0.72), 0.06, 5), 'sofa_fab')
    add(f, box(sx0 + 0.16, sy0 + 0.18, FZ + 0.08, sx1 - 0.16, sy1 - 0.02, FZ + 0.26), 'sofa_fab')
    xm = (sx0 + sx1) / 2
    for a, b_ in ((sx0 + 0.16, xm - 0.005), (xm + 0.005, sx1 - 0.16)):
        add(f, rbox(((a + b_) / 2, (sy0 + 0.20 + sy1) / 2, FZ + 0.34), (b_ - a, sy1 - sy0 - 0.20, 0.17), 0.05, 5), 'sofa_fab')
    for (x, y) in ((sx0 + 0.06, sy0 + 0.06), (sx1 - 0.06, sy0 + 0.06), (sx0 + 0.06, sy1 - 0.06), (sx1 - 0.06, sy1 - 0.06)):
        add(f, lathe([(0, FZ), (0.025, FZ), (0.02, FZ + 0.08), (0, FZ + 0.08)], 14, (x, y)), 'oak_z')
    pillow('spil', (sx0 + 0.42, sy0 + 0.30, FZ + 0.62), (0.46, 0.14, 0.42), -0.25, 'cush_b')
    pillow('spil', (sx0 + 0.95, sy0 + 0.30, FZ + 0.61), (0.44, 0.14, 0.40), -0.22, 'cush_w')
    pillow('spil', (sx1 - 0.42, sy0 + 0.30, FZ + 0.62), (0.46, 0.14, 0.42), -0.25, 'throw')
    add('sthrow', rbox((sx1 - 0.30, (sy0 + sy1) / 2 + 0.08, FZ + 0.44), (0.42, 0.62, 0.035), 0.015, 3), 'c_coral')
    t = 'ctab'
    add(t, lathe([(0, FZ + 0.38), (0.48, FZ + 0.38), (0.48, FZ + 0.42), (0, FZ + 0.42)], 40, (2.70, 3.62)), 'oak_z')
    add(t, lathe([(0, FZ), (0.20, FZ), (0.12, FZ + 0.06), (0.10, FZ + 0.38), (0, FZ + 0.38)], 24, (2.70, 3.62)), 'oak_z')
    kp.books('cbooks', 2.45, 3.50, FZ + 0.42, 3, rng, along='x', depth=0.22, h=(0.03, 0.04), lean_last=False)
    l = 'flamp'
    add(l, lathe([(0, FZ), (0.15, FZ), (0.15, FZ + 0.02), (0, FZ + 0.03)], 24, (4.35, 1.85)), 'brass')
    add(l, tube([(4.35, 1.85, FZ + 0.02), (4.35, 1.85, FZ + 1.42)], 0.012, 8), 'brass')
    add(l, lathe([(0.0, FZ + 1.68), (0.10, FZ + 1.68), (0.20, FZ + 1.42), (0.21, FZ + 1.40), (0.0, FZ + 1.46)], 28, (4.35, 1.85)), 'shade')
    add('flamp_on', ellipsoid((4.35, 1.85, FZ + 1.48), (0.04, 0.04, 0.03), 10), 'bulb')


# ------------------------------------------------------------------------------------------- kitchen
KR = (6.00, 8.80)
KY1 = 1.18                                        # base run front (y)
KWT = (FZ + 0.88, FZ + 0.92)
ISL = (6.40, 8.40, 2.45, 3.30)                    # island x0, x1, y0, y1 (drawers face +y)
IDZ = ((FZ + 0.10, FZ + 0.34), (FZ + 0.36, FZ + 0.60), (FZ + 0.62, FZ + 0.85))
IDX = (6.44, 7.38)
ID_OUT = 0.46
KUC = (6.02, 7.10, FZ + 1.55, FZ + 2.25)          # lift-up upper cabinet x0, x1, z0, z1


def build_kitchen(rng):
    x0, x1 = KR
    k = 'kb'
    add(k, box(x0, WY1 + 0.004, FZ + 0.08, x1, KY1, KWT[0]), 'white_cab')
    add(k, box(x0 + 0.02, WY1 + 0.004, FZ, x1 - 0.02, KY1 - 0.06, FZ + 0.08), 'white_cab')
    for i in range(4):                                                               # oak fronts
        a = x0 + 0.01 + i * (x1 - x0 - 0.02) / 4
        b_ = a + (x1 - x0 - 0.02) / 4 - 0.006
        add(k, box(a, KY1, FZ + 0.09, b_, KY1 + 0.022, KWT[0] - 0.01), 'oak_z')
        add(k, box((a + b_) / 2 - 0.08, KY1 + 0.022, KWT[0] - 0.08, (a + b_) / 2 + 0.08, KY1 + 0.03, KWT[0] - 0.068), 'brass')
    add('kwt', box(x0 - 0.01, WY1 + 0.004, KWT[0], x1 - 0.004, KY1 + 0.03, KWT[1]), 'marble')
    add('kwt', box(x0, WY1 + 0.004, KWT[1], x1 - 0.004, WY1 + 0.024, FZ + 1.50), 'marble')                     # stone splashback
    add('ksink', box(6.95, 0.70, KWT[1] - 0.18, 7.55, 1.06, KWT[1] + 0.002), 'chrome')
    add('ktap', tube([(7.25, 0.66, KWT[1]), (7.25, 0.66, KWT[1] + 0.32), (7.25, 0.80, KWT[1] + 0.36), (7.25, 0.86, KWT[1] + 0.26)], 0.012, 8), 'chrome')
    add('khob', box(7.85, 0.70, KWT[1], 8.45, 1.10, KWT[1] + 0.006), 'blackm')
    # open shelves with jars, plates and bowls (right of the lift-up cabinet)
    for nm, z in (('ks1', FZ + 1.62), ('ks2', FZ + 2.02)):
        wood(nm, 7.16, WY1 + 0.024, z, x1 - 0.01, WY1 + 0.30, z + 0.035, 'oak')
    c = 'ksc'
    z = FZ + 1.655
    for j, fill in enumerate(('pasta', 'rice', 'beans', 'lentils', 'coffee', 'candy', 'pasta', 'beans')):
        kp.jar(c, (7.26 + 0.19 * j, WY1 + 0.16, z), 0.055, 0.20 - 0.03 * (j % 2), fill)
    z = FZ + 2.055
    plates(c, 7.35, WY1 + 0.16, z, 0.12, 9, 'ceramic_b')
    plates(c, 7.65, WY1 + 0.16, z, 0.12, 9, 'ceramic')
    for j in range(3):
        bowl(c, 7.95, WY1 + 0.16, z + 0.04 * j, 0.09, 'ceramic_s')
    for j, mm in enumerate(('ceramic', 'ceramic_b', 'ceramic_s', 'ceramic')):
        mug(c, 8.20 + 0.13 * j, WY1 + 0.15, z, mm, yaw=-90)
    # the lift-up upper cabinet and its contents
    ua, ub, uz0, uz1 = KUC
    u = 'kuc'
    fy = WY1 + 0.36
    add(u, box(ua, WY1 + 0.004, uz0, ua + 0.018, fy, uz1), 'white_cab')
    add(u, box(ub - 0.018, WY1 + 0.004, uz0, ub, fy, uz1), 'white_cab')
    add(u, box(ua + 0.018, WY1 + 0.004, uz0, ub - 0.018, fy, uz0 + 0.018), 'white_cab')
    add(u, box(ua + 0.018, WY1 + 0.004, uz1 - 0.018, ub - 0.018, fy, uz1), 'white_cab')
    add(u, box(ua + 0.018, WY1 + 0.03, (uz0 + uz1) / 2 - 0.009, ub - 0.018, fy - 0.01, (uz0 + uz1) / 2 + 0.009), 'cab_in')
    add('kuf', box(ua + 0.004, fy, uz0 + 0.004, ub - 0.004, fy + 0.022, uz1 - 0.004), 'oak_x')
    add('kuf', box((ua + ub) / 2 - 0.12, fy + 0.022, uz0 + 0.02, (ua + ub) / 2 + 0.12, fy + 0.03, uz0 + 0.035), 'brass')
    c = 'kucc'
    z = uz0 + 0.018
    for j in range(5):
        kp.packet(c, (ua + 0.13 + 0.205 * j, WY1 + 0.20, z), (0.17, 0.07, 0.25), print_=('confetti', 'waves', 'dots', 'geo', 'stripes')[j],
                  palette=('snack', 'berry', 'fresh', 'kids', 'pastel')[j], seed=400 + j)
    z = (uz0 + uz1) / 2 + 0.009
    for j in range(4):
        kp.boxed(c, (ua + 0.15 + 0.26 * j, WY1 + 0.20, z), (0.20, 0.14, 0.26 - 0.04 * (j % 2)), print_=('stripes', 'check', 'geo', 'dots')[j],
                 palette=('fresh', 'pastel', 'earth', 'kids')[j], seed=410 + j)
    # the island: carcass, marble top, 3 packed drawers (west column), doors (east column)
    ix0, ix1, iy0, iy1 = ISL
    i_ = 'isl'
    add(i_, box(ix0, iy0, FZ + 0.08, ix1, iy1 - 0.025, KWT[0]), 'white_cab')
    add(i_, box(ix0 + 0.03, iy0 + 0.03, FZ, ix1 - 0.03, iy1 - 0.08, FZ + 0.08), 'white_cab')
    add(i_, box(IDX[1] + 0.02, iy1 - 0.025, FZ + 0.10, ix1 - 0.02, iy1 - 0.003, KWT[0] - 0.02), 'oak_z')
    add(i_, box(IDX[1] + 0.05, iy1 - 0.003, KWT[0] - 0.10, IDX[1] + 0.06, iy1 + 0.007, KWT[0] - 0.25), 'brass')
    add('iwt', box(ix0 - 0.04, iy0 - 0.04, KWT[0], ix1 + 0.04, iy1 + 0.04, KWT[1]), 'marble')
    for i, (za, zb) in enumerate(IDZ):
        d = f'id{i}'
        add(d, box(IDX[0], iy1 - 0.025, za, IDX[1], iy1 - 0.003, zb), 'oak_x')
        add(d, box((IDX[0] + IDX[1]) / 2 - 0.12, iy1 - 0.003, zb - 0.055, (IDX[0] + IDX[1]) / 2 + 0.12, iy1 + 0.007, zb - 0.042), 'brass')
        add(d, box(IDX[0] + 0.02, iy0 + 0.05, za + 0.01, IDX[1] - 0.02, iy1 - 0.025, za + 0.025), 'cab_in')
        for bb in (box(IDX[0] + 0.02, iy0 + 0.05, za + 0.025, IDX[0] + 0.035, iy1 - 0.025, zb - 0.03),
                   box(IDX[1] - 0.035, iy0 + 0.05, za + 0.025, IDX[1] - 0.02, iy1 - 0.025, zb - 0.03),
                   box(IDX[0] + 0.035, iy0 + 0.05, za + 0.025, IDX[1] - 0.035, iy0 + 0.065, zb - 0.03)):
            add(d, bb, 'cab_in')
    ym = (iy0 + iy1) / 2
    c0, z0 = 'idc0', IDZ[0][0] + 0.025
    for i, (x, y, r) in enumerate(((6.68, ym - 0.18, 0.13), (7.10, ym - 0.18, 0.12), (6.68, ym + 0.20, 0.11), (7.12, ym + 0.20, 0.10))):
        add(c0, lathe([(0, z0), (r, z0), (r, z0 + 0.12 - 0.03 * (i % 2)), (r * 0.94, z0 + 0.12 - 0.03 * (i % 2)), (r * 0.94, z0 + 0.008), (0, z0 + 0.008)], 28, (x, y)),
            ('chrome', 'ceramic_b', 'chrome', 'c_coral')[i])
    for i, (x, y) in enumerate(((6.88, ym - 0.18), (6.90, ym + 0.20))):                         # lids and a colander
        add(c0, lathe([(0, z0 + 0.14), (0.10, z0 + 0.14), (0.10, z0 + 0.15), (0.015, z0 + 0.17), (0, z0 + 0.17)], 22, (x, y)), 'chrome')
    kp.jar(c0, (7.28, ym - 0.18, z0), 0.05, 0.17, 'pasta'); kp.jar(c0, (7.28, ym + 0.02, z0), 0.05, 0.17, 'beans')
    kp.jar(c0, (7.28, ym + 0.22, z0), 0.05, 0.17, 'rice')
    c1, z1 = 'idc1', IDZ[1][0] + 0.025
    plates(c1, 6.66, ym - 0.17, z1, 0.13, 10, 'ceramic')
    plates(c1, 6.66, ym + 0.19, z1, 0.11, 10, 'ceramic_b')
    for i, (x, y) in enumerate(((6.98, ym - 0.17), (7.20, ym - 0.17), (6.98, ym + 0.17), (7.20, ym + 0.17))):
        for j in range(3):
            bowl(c1, x, y, z1 + 0.035 * j, 0.08, ('ceramic_s', 'ceramic', 'ceramic_b', 'ceramic_s')[i])
    c2, z2 = 'idc2', IDZ[2][0] + 0.025
    add(c2, box(IDX[0] + 0.05, iy0 + 0.08, z2, IDX[1] - 0.05, iy1 - 0.05, z2 + 0.012), 'oak_x')
    for j in range(5):
        xx = IDX[0] + 0.05 + (j + 1) * (IDX[1] - IDX[0] - 0.10) / 6
        add(c2, box(xx - 0.004, iy0 + 0.08, z2 + 0.012, xx + 0.004, iy1 - 0.05, z2 + 0.06), 'oak_x')
    for j in range(6):
        xc = IDX[0] + 0.05 + (j + 0.5) * (IDX[1] - IDX[0] - 0.10) / 6
        for q in range(4):
            xx = xc - 0.036 + 0.024 * q
            add(c2, tube([(xx, iy0 + 0.14, z2 + 0.022), (xx, iy1 - 0.12, z2 + 0.022)], 0.006 if j % 2 else 0.009, 6),
                ('chrome', 'chrome', 'wood_board', 'chrome', 'c_coral', 'wood_board')[j])
    # pendant over the island
    p = 'pend'
    for x in (6.95, 7.85):
        add(p, tube([(x, ym, ZCEIL), (x, ym, FZ + 2.20)], 0.004, 6), 'blackm')
        add(p, lathe([(0.0, FZ + 2.23), (0.025, FZ + 2.23), (0.13, FZ + 2.07), (0.135, FZ + 2.05), (0.0, FZ + 2.09)], 28, (x, ym)), 'shade')
        add('pend_on', ellipsoid((x, ym, FZ + 2.10), (0.035, 0.035, 0.03), 10), 'bulb')


# ------------------------------------------------------------------------------------------- deck
CHAIRS = ((5.15, 7.30), (6.65, 7.30))
SEAT_Z = FZ - 0.02 + 0.40


def build_deck(rng):
    x0, x1, y0, y1 = DECK
    d = 'deck'
    n = int((x1 - x0) / 0.145)
    for k in range(n):
        xa = x0 + k * (x1 - x0) / n + 0.004
        add(d, box(xa, y0 + 0.012, FZ - 0.07, xa + (x1 - x0) / n - 0.008, y1, FZ - 0.02), 'deck_y')
    add(d, box(x0, y1 - 0.03, FZ - 0.16, x1, y1, FZ - 0.02), 'deck_x')                     # fascia
    # glass rail: three runs, each a group that slots up
    for g, (axis, at, a0, a1) in enumerate((('y', y1 - 0.06, x0 + 0.03, x1 - 0.03), ('x', x0 + 0.06, y0 + 0.15, y1 - 0.06),
                                             ('x', x1 - 0.06, y0 + 0.15, y1 - 0.06))):
        r = f'rail{g}'
        if axis == 'y':
            add(r, box(a0, at - 0.03, FZ - 0.02, a1, at + 0.03, FZ + 0.04), 'alu_w')
            add(r, box(a0, at - 0.025, FZ + 1.02, a1, at + 0.025, FZ + 1.06), 'oak_x')
        else:
            add(r, box(at - 0.03, a0, FZ - 0.02, at + 0.03, a1, FZ + 0.04), 'alu_w')
            add(r, box(at - 0.025, a0, FZ + 1.02, at + 0.025, a1, FZ + 1.06), 'oak_y')
        if BLENDER_RUN:
            pane(r, axis, at, a0, a1, FZ + 0.04, FZ + 1.02)
    for i, (cx, cy) in enumerate(CHAIRS):
        c = f'chair{i}'
        z = FZ - 0.02
        for sx in (-0.33, 0.33):                                                         # oak side frames
            add(c, tube([(cx + sx, cy + 0.32, z), (cx + sx, cy + 0.22, z + 0.36), (cx + sx, cy - 0.28, z + 0.34), (cx + sx, cy - 0.42, z + 0.85)],
                        0.022, 8), 'oak_z')
            add(c, tube([(cx + sx, cy - 0.32, z), (cx + sx, cy - 0.26, z + 0.34)], 0.022, 8), 'oak_z')
            add(c, box(cx + sx - 0.025, cy - 0.20, z + 0.56, cx + sx + 0.025, cy + 0.26, z + 0.59), 'oak_y')
            add(c, tube([(cx + sx, cy + 0.22, z + 0.36), (cx + sx, cy + 0.22, z + 0.57)], 0.018, 8), 'oak_z')
        add(c, rbox((cx, cy - 0.01, z + 0.40), (0.62, 0.56, 0.10), 0.04, 5), 'seat_fab')
        add(c, xform(rbox((0, 0, 0), (0.60, 0.10, 0.50), 0.045, 5), T(cx, cy - 0.33, z + 0.66) @ R('x', 0.30)), 'seat_fab')
        pillow(c, (cx, cy - 0.24, z + 0.68), (0.40, 0.12, 0.30), 0.30, 'cush_b' if i == 0 else 'throw')
    t = 'dtab'
    add(t, lathe([(0, FZ - 0.02), (0.14, FZ - 0.02), (0.08, FZ + 0.05), (0.05, FZ + 0.44), (0, FZ + 0.44)], 20, (7.50, 7.45)), 'oak_z')
    add(t, lathe([(0, FZ + 0.44), (0.24, FZ + 0.44), (0.24, FZ + 0.47), (0, FZ + 0.47)], 32, (7.50, 7.45)), 'oak_z')
    mug(t, 7.44, 7.41, FZ + 0.47, 'ceramic_b', yaw=30)
    mug(t, 7.58, 7.51, FZ + 0.47, 'ceramic', yaw=160)
    add('dpot', lathe([(0, FZ - 0.02), (0.20, FZ - 0.02), (0.25, FZ + 0.42), (0.27, FZ + 0.43), (0, FZ + 0.43)], 24, (8.55, 8.55)), 'concrete')


# ------------------------------------------------------------------------------------------- dust, chips, rain, water
DUST = []                                         # (t, x, y, z, size, out_y)


def dust_at(t, x, y, n=3, size=0.9, out=1.0):
    for k in range(n):
        DUST.append((t + 0.015 * k, x + (k - (n - 1) / 2) * 0.35, y + 0.15 * k * out, ground(y) + 0.15, size * (1.0 - 0.12 * k), out))


N_DROP, N_RAIN = 26, 30


# ------------------------------------------------------------------------------------------- build
MAN = None
LOOK = dict(skin=(214, 170, 140), top=(132, 160, 146), bottom=(70, 86, 116), shoes=(244, 244, 242), sole=(250, 250, 250),
            hair=(58, 44, 34), hair_style='short', sleeves='long', print=None, fabric=True)


def build():
    global MAN
    materials()
    rng = np.random.default_rng(11)
    build_terrain(rng)
    if not BLENDER_RUN:
        for bb in (box(-400, 600, -40, 400, 602, 300), box(-400, -200, -40, 400, -198, 300), box(-402, -200, -40, -400, 602, 300),
                   box(400, -200, -40, 402, 602, 300), box(-400, -200, 298, 400, 602, 300)):
            add('skybox', bb, 'sky')
    build_slab_ghost()
    build_piles()
    build_wall_gravel_pipe(rng)
    build_frame()
    build_house(rng)
    build_storage(rng)
    build_seat_living(rng)
    build_kitchen(rng)
    build_deck(rng)
    # dust cards, rock chips, rain streaks and water drops (each its own piece)
    dust_at(0.26, PILES[HOOK][0], PILES[HOOK][1], 3, 1.6)
    for i, (k, tt) in enumerate(zip(CUT_PILES, PILE_T)):
        dust_at(tt, PILES[k][0] + 0.25, PILES[k][1], 2, 0.8)
    for i, k in enumerate(OTHER_PILES):
        dust_at(OTHER_T[i], PILES[k][0], PILES[k][1], 1, 0.7)
    for k in range(4):
        DUST.append((SLIDE[0] + 0.15 + 0.12 * k, XC + 0.25, 9.0 + 0.35 * k, ground(9.0 + 0.35 * k) + 0.2, 1.0, 1.0))
    if BLENDER_RUN:
        for k in range(len(DUST)):
            card(f'dust{k}', 'dust')
    for i in range(len(CUT_PILES)):
        for j in range(5):
            add(f'chip{i}_{j}', ellipsoid((0, 0, 0), (0.05, 0.04, 0.035), 6), 'chip')
    for j in range(N_RAIN):
        add(f'rain{j}', ellipsoid((0, 0, 0), (0.010, 0.010, 0.34), 6), 'rain')
    for j in range(N_DROP):
        add(f'drop{j}', ellipsoid((0, 0, 0), (0.085, 0.085, 0.095), 10), 'water')
    add('_t', (np.array([[[0, 0, -50.0], [0.001, 0, -50.0], [0, 0.001, -50.0]]]), np.array([[[0, 0, 1.0]] * 3])), 'white_in')
    MAN = fg.Person('m', 'man', look=LOOK).build('stand', at=(TOP_AT[0], TOP_AT[1], TOP_AT[2]))
    hs_hair(MAN)
    if ph is not None and KIT:
        kit_looks()
        ph.model('shrub0', 'shrub_02', at=(-4.6, -1.6, 0.0), height=1.3, yaw=30, proxy_mat='leaf2')
        ph.model('shrub1', 'shrub_02', at=(-7.8, -3.2, ground(-3.2)), height=1.1, yaw=200, proxy_mat='leaf2')
        ph.model('iplant', 'potted_plant_01', at=(4.55, 4.85, FZ), height=1.25, yaw=40, proxy_mat='leaf2')
        ph.model('splant', 'potted_plant_04', at=(SWX[2] + 0.75, (SWY[0] + SWY[1]) / 2, SWZ[5]), height=0.30, yaw=20, proxy_mat='leaf2')
        ph.model('ibowl', 'wooden_bowl_01', at=(7.85, 2.88, KWT[1]), size=0.30, proxy_mat='wood_board')
        ph.model('ifruit', 'food_apple_01', at=(7.87, 2.88, KWT[1] + 0.03), height=0.08, proxy_mat='c_red')
        ph.model('ifruit2', 'food_apple_01', at=(7.79, 2.92, KWT[1] + 0.03), height=0.075, proxy_mat='c_red')
        ph.model('svase', 'ceramic_vase_01', at=(SWX[3] + 0.20, (SWY[0] + SWY[1]) / 2, SWZ[2]), height=0.30, proxy_mat='ceramic')
        ph.model('sbask', 'wicker_basket_02', at=((SWX[1] + SWX[2]) / 2 + 0.24, (SWY[0] + SWY[1]) / 2, SWZ[2]), size=0.36, mode='new',
                 proxy_mat='c_tan')
        ph.model('grove_w', 'fir_sapling', at=(-1.0, -14.5, ground(-14.5)), height=6.5, yaw=8, proxy_mat='pine')
        ph.model('grove_w2', 'pine_sapling_small', at=(-9.0, -19.0, ground(-19.0)), height=6.0, yaw=40, proxy_mat='pine')
        ph.model('grove_e', 'fir_sapling', at=(16.0, -13.5, ground(-13.5)), height=6.0, yaw=-12, proxy_mat='pine')
        ph.model('dplant', 'potted_plant_02', at=(8.55, 8.55, FZ + 0.43), height=0.75, yaw=60, proxy_mat='leaf2')
        ph.credits(HERE)
    else:
        plant('iplant', 4.55, 4.85, FZ, 0.16, 0.34, rng, n=12)
        plant('splant', SWX[2] + 0.75, (SWY[0] + SWY[1]) / 2, SWZ[5], 0.05, 0.09, rng, n=9)
        plant('dplant', 8.55, 8.55, FZ + 0.43, 0.10, 0.10, rng, n=10)
        for nm in ('ibowl', 'ifruit', 'ifruit2', 'svase', 'sbask', 'shrub0', 'shrub1'):
            add(nm, box(7.8, 2.8, KWT[1], 7.9, 2.9, KWT[1] + 0.05) if nm[0] == 'i' else box(0, 0, -40, 0.01, 0.01, -39.99), 'wood_board')


def hs_hair(fig):
    """A fuller short cut for the man (the kit's 'short' shell reads as a cap from behind)."""
    p = fig.p
    g = p['girth']
    hx, hy, hz = p['head']
    zc = p['neck'] + 0.6 * hz
    c = np.array((0, 0.010 * g, zc + 0.012 * hz)); r = np.array((hx, hy, hz * 0.94))
    parts = [fg._hair_shell(tuple(c), tuple(r), 50, 104, 1.6, 0.022)]
    back = np.array([0.0, -1.0, 0.0])
    for th, phs, size in ((14, (-40, 0, 40), 1.0), (30, (-70, -35, 0, 35, 70), 1.0), (46, (-100, -60, 60, 100, 150, -150, 180), 0.9),
                          (64, (-120, 120, 160, -160, 180), 0.75), (76, (-100, 100), 0.6)):
        for k, ph_ in enumerate(phs):
            a, b_ = math.radians(th + 4 * ((k * 7) % 3 - 1)), math.radians(ph_)
            d = np.array([math.sin(a) * math.sin(b_), math.sin(a) * math.cos(b_), math.cos(a)])
            n = d / r; n /= np.linalg.norm(n)
            pos = c + d * r + n * (0.020 * size)
            td = back - np.dot(back, n) * n
            if np.linalg.norm(td) < 1e-3:
                td = np.array([0, 0, -1.0]) - np.dot([0, 0, -1.0], n) * n
            td /= np.linalg.norm(td)
            xd = np.cross(td, n)
            M = np.eye(4); M[:3, 0] = xd; M[:3, 1] = td; M[:3, 2] = n; M[:3, 3] = pos
            parts.append(xform(ellipsoid((0, 0, 0), (0.030 * size, 0.050 * size, 0.014 * size), 10), M @ R('z', 0.25 * ((k % 3) - 1))))
    for PN in parts:
        add(f'{fig.inst}_head', xform(PN, fig.bind['head']), fig.mats['hair'])


# ------------------------------------------------------------------------------------------- camera
def P(x, y, z, yaw, pitch, vf=74.0):
    return dict(pos=(x, y, z), yaw=yaw, pitch=pitch, vf=vf)


def look(x, y, z, tx, ty, tz, vf=74.0):
    dx, dy, dz = tx - x, ty - y, tz - z
    return P(x, y, z, math.degrees(math.atan2(dx, dy)), math.degrees(math.atan2(dz, math.hypot(dx, dy))), vf)


F = FZ
ST = [
    (0.00, 1.45, (look(13.4, -1.2, 1.20, 3.4, 1.8, -1.2, 78), look(11.6, -0.3, 0.95, 3.4, 2.1, -1.5, 76)), False),           # 0 hook
    (1.65, 5.05, (look(25.5, 11.5, 3.6, XC, 4.6, -2.6, 64), look(24.5, 9.5, 3.0, XC, 4.6, -2.8, 62)), False),               # 1 x-ray, ghost
    (5.25, 7.65, (look(17.8, 5.0, -1.6, XC, 3.4, -4.8, 64), look(17.0, 2.8, -2.6, XC, 3.2, -5.2, 62)), False),               # 2 piles
    (7.85, 10.45, (look(16.4, -2.2, 0.6, XC, -0.9, -1.0, 66), look(15.8, -1.2, 0.0, XC, -0.4, -1.5, 64)), False),           # 3 wall, rain soaks in
    (10.65, 12.00, (look(15.4, 3.2, -1.8, XC, 3.4, -4.2, 64), look(16.4, 9.4, -4.6, XC, 8.2, -6.4, 66)), False),            # 3b down the drain
    (12.20, 15.45, (look(30.2, 5.4, 0.0, XC, 4.9, -0.3, 46), look(29.4, 4.4, -0.2, XC, 4.9, -0.4, 45)), False),            # 4 the frame, side-on
    (15.65, 18.05, (look(3.30, 4.95, F + 1.45, 3.0, 0.6, F + 1.20, 80), look(2.70, 4.60, F + 1.40, 2.8, 0.6, F + 1.25, 76)), True),  # 5 storage
    (18.25, 20.65, (look(0.55, 3.40, F + 1.40, 0.7, 0.9, F + 1.05, 76), look(3.90, 3.30, F + 1.30, 4.4, 0.9, F + 1.00, 72)), False),  # 6 reveals
    (20.85, 23.05, (look(2.30, 2.55, F + 1.25, 1.6, 5.4, F + 0.40, 74), look(1.65, 3.05, F + 1.05, 1.6, 5.4, F + 0.35, 70)), True),   # 7 seat
    (23.25, 25.65, (look(4.10, 4.95, F + 1.60, 2.5, 1.6, F + 0.55, 74), look(3.30, 4.55, F + 1.35, 2.6, 1.6, F + 0.50, 70)), False),  # 8 living
    (25.85, 29.25, (look(6.70, 5.15, F + 1.30, 7.4, 2.0, F + 0.75, 74), look(7.50, 4.55, F + 1.35, 7.1, 2.9, F + 0.35, 68)), False),  # 9 kitchen
    (29.45, 31.85, (look(19.5, 16.5, -4.6, 5.2, 6.4, -0.2, 52), look(18.0, 14.8, -2.2, 5.2, 6.6, 0.2, 52)), True),        # 10 deck, side-on
    (32.05, 35.65, (look(7.65, 5.75, F + 2.30, 5.3, 7.9, F + 0.45, 70), look(7.45, 6.05, F + 2.15, 5.2, 8.0, F + 0.45, 68)), True),   # 11 man
    (35.85, 38.30, (look(6.10, 5.70, F + 2.10, 5.0, 8.4, F + 0.45, 70), look(22.5, 17.0, -2.6, 5.2, 4.6, -0.6, 54)), False),   # 12 pull back
    (38.30, DUR, (look(22.5, 17.0, -2.6, 5.2, 4.6, -0.6, 54), look(21.6, 16.1, -2.5, 5.2, 4.6, -0.7, 53)), False),             # 13 final drift
]
LAND = 0.26
PAN = 10.0


def _pose(a, b, s):
    c = lerp_cam(a, b, s, lift=0.0)
    c['vfov'] = a['vf'] + (b['vf'] - a['vf']) * s
    return c


def shake(c, t):
    for t0, amp in SHAKES:
        tau = t - t0
        if 0 < tau < 0.5:
            k = amp * math.exp(-tau / 0.10)
            p = np.array(c['pos']) + 0.035 * k * np.array([math.sin(2 * math.pi * 17 * tau), 0.4 * math.cos(2 * math.pi * 13 * tau),
                                                             math.sin(2 * math.pi * 23 * tau + 0.6)])
            c = dict(c); c['pos'] = tuple(p); c['pitch'] = c['pitch'] + 0.9 * k * math.sin(2 * math.pi * 19 * tau)
    return c


def pan_of(i):
    if i in (0, len(ST) - 1, len(ST) - 2):
        return 0.0
    return PAN * (1 if i % 2 else -1)


def camera(t):
    if REST and REST_CAM:
        q = [float(v) for v in REST_CAM.split(';')[min(int(t), REST_CAM.count(';'))].split(',')]
        c = look(*q[:6], q[6] if len(q) > 6 else 74); c['vfov'] = c.pop('vf')
        return c
    if REST:
        st = ST[min(len(ST) - 1, int(t))][2]
        c = dict(st[1] if REST_END else st[0])
        c['vfov'] = c.pop('vf')
        return c
    for i, (t0, t1, (a, b), _) in enumerate(ST):
        if t < t1 or i == len(ST) - 1:
            u = c01((t - t0) / (t1 - t0))
            if i == len(ST) - 1:
                s = math.sin(math.pi * u / 2)
            elif i == len(ST) - 2:
                s = smooth(u)
            else:
                s = 0.55 * u + 0.45 * (1 - (1 - u) ** 3)
            c = _pose(a, b, s)
            c['yaw'] += pan_of(i) * (s - 0.5)
            if i == 0:                                   # frame 1 tilts down with the falling pile
                k = 1 - smooth(c01(t / 0.36))
                c['pitch'] += 7.0 * k; c['yaw'] -= 4.0 * k
            return shake(c, t)
        n0, _, (na, nb), cut = ST[i + 1]
        if t < n0:
            if cut:
                return shake(_pose(a, b, 1.0 + (t - t1) / (t1 - t0)), t) if t < (t1 + n0) / 2 else _pose(na, nb, 0.0)
            u = smooth((t - t1) / (n0 - t1))
            A, Bc = _pose(a, b, 1.0), _pose(na, nb, 0.0)
            A['yaw'] += pan_of(i) * 0.5
            Bc['yaw'] -= pan_of(i + 1) * 0.5
            c = lerp_cam(A, Bc, u, lift=2.0)
            c['vfov'] = A['vfov'] + (Bc['vfov'] - A['vfov']) * u
            return c
    return _pose(*ST[-1][2], 1.0)


# ------------------------------------------------------------------------------------------- beat sheet (seconds)
TOP_AT = (5.40, -0.45, -30.0)
XRAY_T = (1.75, 2.30)
GHOST_ON = 2.36
CREEP = (2.85, 3.30)
SLIDE = (3.30, 4.00)
REW = (4.28, 4.72)
GOFF = (4.82, 5.02)
CUT_PILES = [PILES.index((XC, y)) for y in PY]
PILE_T = (5.40, 5.92, 6.44)
OTHER_PILES = [k for k in range(len(PILES)) if k not in CUT_PILES and k != HOOK]
OTHER_T = [6.80 + 0.09 * i for i in range(len(OTHER_PILES))]
RW_T = (7.98, 8.32)
GRAV_T = (8.40, 8.78)
PIPE_T = (8.88, 9.12)
RAIN_T = (9.20, 10.55)
DROP0, DROP_DT = 9.28, 0.042
DROP_LEGS = (0.25, 0.55, 0.25, 0.95, 0.30)        # fall, soak, gravel, pipe, out
COL_T = [12.40 + 0.045 * k for k in range(len(PILES))]
BY_T = [13.00 + 0.07 * r for r in range(4)]
BX_T = [13.30 + 0.05 * c for c in range(5)]
PLAT_T = (13.62, 13.92)
CANT_T = (14.05, 14.50)
BXD_T = 14.58
WALL_T = dict(wback=14.70, wwest=14.80, gwall=14.92, weast=15.04, roof=15.20)
BACK_T = (15.00, 15.45)                           # the ground east of the cut fades back
FL_T = [15.74 + 0.07 * k for k in range(6)]
SW_T = 16.08
SWC_T = dict(swc1=16.34, swc3=16.52, swc5=16.70, swc2=16.90)
SWLED_T = 17.12
SWD_T = {('0', 'L'): 17.32, ('0', 'R'): 17.42, ('4', 'L'): 17.54, ('4', 'R'): 17.64}
SWDR_T0 = 17.76
SWD_OPEN = {'0': (18.28, 18.60, 19.45, 19.70), '4': (18.95, 19.30, 20.08, 20.33)}
SWDR_OPEN = {(2, 0): (19.50, 19.80, 20.32, 20.55), (2, 1): (19.78, 20.08, 20.40, 20.63), (5, 0): (19.98, 20.28, 20.50, 20.72),
             (5, 1): (20.18, 20.48, 20.58, 20.80)}
WS_T, WSCU_T, WSPIL_T = 20.96, 21.14, (21.26, 21.36, 21.46)
WSD_OPEN = ((21.58, 21.88, 22.62, 22.86), (21.98, 22.28, 22.72, 22.96), (22.38, 22.68, 22.84, 23.08))
RUG_T, SOFA_T, SPIL_T, STHROW_T, CTAB_T, CBOOK_T, FLAMP_T, IPLANT_T = 23.34, 23.58, (23.80, 23.90, 24.00), 24.10, 24.28, 24.42, 24.58, 24.76
KB_T, KWT_T, KSINK_T, KTAP_T, KHOB_T, KS_T, KSC_T, KUC_T = 25.95, 26.12, 26.22, 26.30, 26.38, (26.48, 26.56), 26.66, 26.78
KUF_OPEN = (26.98, 27.30, 27.95, 28.20)
ISL_T, IWT_T, PEND_T, IBOWL_T = 27.02, 27.18, 27.28, 27.36
ID_OPEN = {2: (27.45, 27.72, 28.02, 28.25), 1: (28.00, 28.27, 28.58, 28.80), 0: (28.55, 28.82, 29.05, 29.28)}
DECK_T = (29.55, 30.15)
RAIL_T = (30.30, 30.42, 30.54)
CHAIR_T = (30.80, 30.95)
DTAB_T, DPOT_T, DPLANT_T = 31.10, 31.24, 31.36
GDOOR_T = (31.95, 32.30)
WALK_D = [(32.10, (5.25, 4.85, 0.0)), (32.55, (5.25, 5.50, None)), (33.45, (4.30, 6.95, None)), (34.35, (5.15, 7.80, 30.0))]
TURN_T = (34.35, 34.62)
SIT_T = (34.62, 35.20)
LIGHTS_T = dict(dl=36.00, pend=36.18, flamp=36.32, swled=36.46)
FINAL_T = 38.30
SHAKES = ((0.26, 1.8), (0.39, 0.5), (5.53, 0.5), (6.05, 0.5), (6.57, 0.5), (13.92, 0.4), (15.20, 0.4))


# ------------------------------------------------------------------------------------------- lights (fixed slots)
LSKY = (2.4, 2.6, 3.0)
LSUN = (26000.0, 25000.0, 23000.0)
LFILL = (1.9, 1.88, 1.85)
LBOX = (7.5, 7.3, 7.0)


def kk(L, f):
    return tuple(v * f for v in L)


def ramp(t, on, off=1e9, r=0.08):
    return c01((t - on) / r) * (1 - c01((t - off) / r))


def inside(t):
    c = camera(t)['pos']
    return 1.0 if (HX0 < c[0] < HX1 and HY0 < c[1] < GY1 and FZ < c[2] < ZCEIL) else 0.0


def lights(mats4, vis):
    t = mats4['_t'][0, 3] if '_t' in mats4 else 0.0
    R_ = 1.0 if REST else 0.0
    pv = 0.0 if BLENDER_RUN else 1.0
    house = max(R_, c01((t - WALL_T['roof']) / 0.3))
    Ls = []
    Ls.append(rect_light((-600.0, -200.0, 290.0), (0.0, 800.0, 0.0), (1200.0, 0.0, 0.0), kk(LSKY, pv), always=1))          # 0 sky (down)
    sc = np.array([4.5, 3.0, 0.0]) - SUN_DIR * 60.0
    Ls.append(spot_rect(tuple(sc), tuple(SUN_DIR), 1.2, kk(LSUN, pv), 0.0))                                     # 1 sun
    Ls.append(facing((4.5, GY0 - 0.15, F + 1.5), (0, -1, -0.15), 8.4, 2.4, kk(LFILL, 1.0 * house)))           # 2 fill from the glass side
    Ls.append(facing((3.0, 1.6, F + 2.6), (0, 1, -0.6), 4.0, 0.8, kk(LFILL, 0.8 * house)))                    # 3 fill toward the glass
    for k, (x, y) in enumerate(DL):
        on = max(R_, ramp(t, LIGHTS_T['dl'] + 0.05 * k, r=0.06))
        Ls.append(rect_light((x - 0.05, y - 0.05, ZCEIL - 0.016), (0.10, 0, 0), (0, 0.10, 0), kk(LBOX, 9.0 * on)))   # 4-9 downlights
    on = max(R_, ramp(t, LIGHTS_T['pend'], r=0.06))
    Ls.append(sphere_light((7.40, 2.875, F + 2.10), 0.05, kk((60.0, 52.0, 40.0), 1.4 * on)))                  # 10 pendants
    on = max(R_, ramp(t, LIGHTS_T['flamp'], r=0.06))
    Ls.append(sphere_light((4.35, 1.85, F + 1.48), 0.04, kk((60.0, 52.0, 40.0), on)))                          # 11 floor lamp
    on = max(R_, ramp(t, LIGHTS_T['swled'], r=0.06))
    Ls.append(rect_light((SWX[0] + 0.02, SWY[1] - 0.06, SWZ[-2] - 0.026), (SWX[-1] - SWX[0] - 0.04, 0, 0), (0, 0.02, 0), kk(LBOX, 2.0 * on)))  # 12
    Ls.append(facing((11.0, 9.0, -3.0), (-1, -0.3, 0.6), 4.0, 3.0, kk(LFILL, 0.9 * pv)))                       # 13 under the deck (preview)
    Ls.append(facing((7.5, 2.4, F + 2.5), (0, 0.4, -1), 2.4, 1.2, kk(LFILL, 0.7 * house)))                    # 14 kitchen fill (down)
    Ls.append(facing((1.6, 3.6, F + 2.5), (0, 0.6, -1), 2.4, 1.0, kk(LFILL, 0.6 * house)))                    # 15 window-seat fill
    return Ls


BLENDER = dict(
    exposure=-0.6,
    persistent=False,
    look='AgX - Medium High Contrast',
    separate=[],
    glass=[],
    translucent={},
    fill_lights=[2, 3, 13, 14, 15],
    wood_scale=(55.0, 1.6),
    bake_px={'floor': 0.0015},
    shutter=0.35,
    geo_bevel=0.004,
    geo_bevel_skip=('room', 'chunk', 'skybox', 'slab', 'ghost', 'trees', 'dust', 'chip', 'rain', 'drop', 'peb', 'pipe', 'gravel',
                    'rwall', 'm_', 'swc', 'swdrc', 'wsdc', 'idc', 'kucc', 'ksc', 'spil', 'wspil', 'wscu', 'sthrow', 'rug', 'cbooks',
                    'iplant', 'splant', 'dplant', 'shrub', 'ibowl', 'ifruit', 'svase', 'sbask', 'ktap', 'pend', 'blind', 'chair',
                    'gwall', 'gdoor', 'rail', 'flamp', 'dl_', 'fl'),
    transparent_bounces=6,
)

FADE_MATS = ('grass_c',)                          # materials of the ground east of the cut
GHOST_MATS = ('ghost', 'ghost_line')


XRAY2_T = (37.40, 38.40)                         # the final wide turns x-ray again: what's under it


def chunk_alpha(t):
    return (1.0 - smooth(c01((t - XRAY_T[0]) / (XRAY_T[1] - XRAY_T[0]))) + smooth(c01((t - BACK_T[0]) / (BACK_T[1] - BACK_T[0])))
            - smooth(c01((t - XRAY2_T[0]) / (XRAY2_T[1] - XRAY2_T[0]))))


def ghost_alpha(t):
    return smooth(c01((t - GHOST_ON) / 0.22)) * (1 - smooth(c01((t - GOFF[0]) / (GOFF[1] - GOFF[0]))))


def ghost_red(t):
    return smooth(c01((t - SLIDE[0] - 0.1) / 0.4)) * (1 - smooth(c01((t - REW[0]) / 0.3)))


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
        v = round(float(fac_fn(f / FPS)), 4)
        if v != last or f == nfr - 1:
            mx.inputs['Fac'].default_value = v
            mx.inputs['Fac'].keyframe_insert('default_value', frame=f + 1)
        last = v
    print(f'world_hook: alpha fade on {name}', flush=True)


def world_hook(bpy, sc, world):
    """Blender only: HDRI sky, soft dust cards, the x-ray fade, the ghost, and per-shot exposure."""
    nfr = int(round(DUR * FPS))
    if sc.camera is not None:                         # the valley and far hills lie 80 m-1.3 km out (the bridge clips at 80 m)
        sc.camera.data.clip_end = 4000.0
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
        want = 90.0 - SUN_AZ
        rot = math.radians(sun_az_img - want)
        nt = world.node_tree
        bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
        env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = img
        mp = nt.nodes.new('ShaderNodeMapping'); tc = nt.nodes.new('ShaderNodeTexCoord')
        mp.inputs['Rotation'].default_value = (0.0, 0.0, rot)
        nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
        nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
        nt.links.new(env.outputs['Color'], bg.inputs['Color'])
        bg.inputs['Strength'].default_value = float(os.environ.get('HS_HDRI', '1.5'))
        print(f'world_hook: {HDRI}, rotation {math.degrees(rot):.1f} deg', flush=True)
    dm = bpy.data.materials.get('dust')
    if dm is not None:
        dn, dl = dm.node_tree.nodes, dm.node_tree.links
        dn.clear()
        o = dn.new('ShaderNodeOutputMaterial'); tr = dn.new('ShaderNodeBsdfTransparent')
        df = dn.new('ShaderNodeBsdfPrincipled')
        df.inputs['Base Color'].default_value = (0.72, 0.58, 0.42, 1.0); df.inputs['Roughness'].default_value = 1.0
        df.inputs['Emission Color'].default_value = (0.80, 0.70, 0.56, 1.0); df.inputs['Emission Strength'].default_value = 0.3
        tc = dn.new('ShaderNodeTexCoord')
        ln = dn.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'
        mr = dn.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 0.5
        mr.inputs['To Min'].default_value = 1.0; mr.inputs['To Max'].default_value = 0.0
        pw = dn.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.0
        nz = dn.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 4.0; nz.inputs['Detail'].default_value = 4.0
        m1 = dn.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'
        m2 = dn.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; m2.inputs[1].default_value = 0.7
        mc = dn.new('ShaderNodeMath'); mc.operation = 'MINIMUM'; mc.inputs[1].default_value = 0.85
        mx = dn.new('ShaderNodeMixShader')
        dl.new(tc.outputs['Object'], ln.inputs[0]); dl.new(ln.outputs['Value'], mr.inputs['Value'])
        dl.new(mr.outputs['Result'], pw.inputs[0]); dl.new(tc.outputs['Object'], nz.inputs['Vector'])
        dl.new(pw.outputs['Value'], m1.inputs[0]); dl.new(nz.outputs['Fac'], m1.inputs[1])
        dl.new(m1.outputs['Value'], m2.inputs[0]); dl.new(m2.outputs['Value'], mc.inputs[0])
        dl.new(mc.outputs['Value'], mx.inputs['Fac'])
        dl.new(tr.outputs['BSDF'], mx.inputs[1]); dl.new(df.outputs['BSDF'], mx.inputs[2])
        dl.new(mx.outputs['Shader'], o.inputs['Surface'])
    for nm in FADE_MATS:
        m = bpy.data.materials.get(nm)
        if m is not None and not REST:
            _wrap_alpha(m, chunk_alpha, nfr, nm)
    for nm in GHOST_MATS:                             # the ghost: pale glowing glass that blushes red as it fails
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
        base = np.array((0.62, 0.80, 0.98) if nm == 'ghost' else (0.40, 0.62, 0.92))
        red = np.array((0.98, 0.50, 0.44))
        k0 = 0.26 if nm == 'ghost' else 0.85
        for f in range(nfr):
            t = f / FPS
            if t < GHOST_ON - 0.1 or t > GOFF[1] + 0.1:
                if not (f in (0, nfr - 1)):
                    continue
            rr = ghost_red(t)
            col = tuple(base * (1 - rr) + red * rr) + (1.0,)
            mx.inputs['Fac'].default_value = k0 * ghost_alpha(t)
            em.inputs['Color'].default_value = col; em.inputs['Strength'].default_value = 0.6
            pr.inputs['Base Color'].default_value = col
            mx.inputs['Fac'].keyframe_insert('default_value', frame=f + 1)
            em.inputs['Color'].keyframe_insert('default_value', frame=f + 1)
            pr.inputs['Base Color'].keyframe_insert('default_value', frame=f + 1)
    base = BLENDER['exposure']
    in_boost = float(os.environ.get('HS_IN', '0.55'))
    for f in range(nfr):
        t = f / FPS
        ins = sum(inside(t + d) for d in (-0.16, -0.08, 0.0, 0.08, 0.16)) / 5.0
        extra = 0.40 * ramp(t, 1.5, 12.1, 0.3) + 0.45 * ramp(t, 29.35, 31.9, 0.15) + 0.45 * c01((t - 36.6) / 1.5)
        sc.view_settings.exposure = base + in_boost * ins + (EXT_BOOST + extra) * (1 - ins)
        sc.keyframe_insert(data_path='view_settings.exposure', frame=f + 1)


# ------------------------------------------------------------------------------------------- motion helpers
def door_angle(t, o, c, deg, out=0.35, shut=0.24, ease=0.8):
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
    if t < o0:
        return 0.0
    if t < o1:
        return dist * eob((t - o0) / (o1 - o0), 0.6)
    if t < c0:
        tau = t - o1
        return dist + 0.005 * math.exp(-tau / 0.07) * math.sin(2 * math.pi * tau / 0.14)
    if t < c1:
        u = (t - c0) / (c1 - c0)
        return dist * (1 - u * u)
    tau = t - c1
    return -0.004 * math.exp(-tau / 0.05) * abs(math.sin(math.pi * tau / 0.10))


def land_z(t, t1, dur, h, bounce=0.04):
    """A weighty landing: falls h over dur ending at t1 (gravity ease), then a small crisp settle."""
    if t < t1:
        u = c01((t - (t1 - dur)) / dur)
        return h * (1 - u * u)
    tau = t - t1
    return bounce * h * math.exp(-tau / 0.06) * abs(math.sin(math.pi * tau / 0.11))


def pile_off(t, T0, Dg, Dr=1.3, H=7.0, TF=0.20):
    """Pile drive: falls (T0-0.20..T0, tip reaches the ground), punches through the soil (0.13 s), then bites into the rock
    in three steps (0.26 s). Returns the z offset above the rest pose."""
    if t < T0:
        u = c01((t - (T0 - TF)) / TF)
        return Dg + H * (1 - u * u)
    if t < T0 + 0.13:
        u = (t - T0) / 0.13
        return Dg - (Dg - Dr) * (1 - (1 - u) ** 1.4)
    if t < T0 + 0.39:
        u = (t - T0 - 0.13) / 0.26
        g = u - math.sin(2 * math.pi * 3 * u) / (2 * math.pi * 3)
        return Dr * (1 - g)
    tau = t - T0 - 0.39
    return 0.012 * math.exp(-tau / 0.05) * abs(math.sin(math.pi * tau / 0.08))


SLOPE_DIR = np.array([0.0, math.cos(math.radians(35)), -math.sin(math.radians(35))])


def ghost_state(t):
    """(slide metres along the slope, tilt degrees)."""
    if t < CREEP[0]:
        return 0.0, 0.0
    if t < CREEP[1]:
        u = smooth((t - CREEP[0]) / (CREEP[1] - CREEP[0]))
        return 0.12 * u, 1.0 * u
    if t < SLIDE[1]:
        u = (t - SLIDE[0]) / (SLIDE[1] - SLIDE[0])
        return 0.12 + 2.68 * u ** 1.7, 1.0 + 9.0 * u ** 1.4
    if t < REW[0]:
        tau = t - SLIDE[1]
        return 2.8 + 0.04 * math.exp(-tau / 0.06) * math.sin(math.pi * tau / 0.12), 10.0
    if t < REW[1]:
        u = smooth((t - REW[0]) / (REW[1] - REW[0]))
        return 2.8 * (1 - u), 10.0 * (1 - u)
    return 0.0, 0.0


def ghost_M(t, tilt=True):
    s, a = ghost_state(t)
    M = T(*(SLOPE_DIR * s))
    if tilt:
        piv = (4.5, GHOST_Y[1], ground(GHOST_Y[1]))
        M = M @ about(piv, R('x', -math.radians(a)))
    return M


def drop_path(j):
    """Water drop j: a polyline of (t, x, y, z) keys from the sky to the pipe outlet and onto the slope."""
    rng = np.random.default_rng(700 + j)
    t0 = DROP0 + DROP_DT * j
    y0 = rng.uniform(-4.4, -1.4)
    xd = XC + 0.10
    a, b, c, d, e = DROP_LEGS
    gy = rng.uniform(GRAVEL[0] + 0.15, GRAVEL[1] - 0.15)
    zs = ground(y0)
    pts = [(t0, xd, y0, zs + 3.2), (t0 + a, xd, y0, zs - 0.10)]
    for q in range(1, 5):                                     # soak down through the soil toward the gravel, wiggling
        f = q / 4
        pts.append((t0 + a + b * f, xd, y0 + (gy - y0) * f + 0.08 * math.sin(q * 2.1 + j), zs - 0.1 - (1.2 + 0.5 * rng.uniform()) * f))
    pts.append((t0 + a + b + c, xd, PIPE_PTS[0][0] + 0.05, PIPE_PTS[0][1] + 0.02))
    (ya, za), (yb, zb), (yc, zc) = PIPE_PTS
    L1, L2 = math.hypot(yb - ya, zb - za), math.hypot(yc - yb, zc - zb)
    tp = t0 + a + b + c
    pts.append((tp + d * L1 / (L1 + L2), XC + 0.24, yb, zb + 0.06))
    pts.append((tp + d, XC + 0.24, yc, zc + 0.06))
    for q in range(1, 4):                                     # out of the pipe in a little arc, onto the slope
        f = q / 3
        yy = yc + 0.9 * f
        pts.append((tp + d + e * f, XC + 0.08, yy, zc + 0.02 + 0.25 * math.sin(math.pi * f * 0.8) - 0.5 * f * f))
    return pts


def path_at(pts, t):
    if t < pts[0][0] or t > pts[-1][0] + 0.12:
        return None
    for (ta, *pa), (tb, *pb) in zip(pts[:-1], pts[1:]):
        if t <= tb:
            u = c01((t - ta) / max(tb - ta, 1e-6))
            return np.array(pa) + (np.array(pb) - np.array(pa)) * u
    return np.array(pts[-1][1:])


# ------------------------------------------------------------------------------------------- timeline
def timeline():
    tl = Timeline(rk, FPS)
    tl.custom('_t', lambda t: (T(t, 0, 0), False))
    ev = tl.ev

    def appear(name, t_on, t_off=None):
        tl.custom(name, lambda t: (I4, t >= t_on and (t_off is None or t < t_off)))

    def ride(name, base, rider=None):
        if rider is None:
            tl.custom(name, lambda t: base(t))
        else:
            tl.custom(name, lambda t: (base(t)[0] @ rider(t), base(t)[1]))

    def land(name, t1, h=0.5, dur=0.16, strength=0.6, kind='thud', bounce=0.04, parent=None, off_xy=(0.0, 0.0)):
        ox, oy = off_xy

        def f(t):
            if t < t1 - dur:
                return I4, False
            u = c01((t - (t1 - dur)) / dur)
            M = T(ox * (1 - eoc(u)), oy * (1 - eoc(u)), land_z(t, t1, dur, h, bounce))
            if parent is not None:
                M = parent(t)[0] @ M
            return M, True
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

    if REST:
        rest_poses(tl)
        return tl

    # ================= 0-1.5 the hook: a pile slams into the slope
    hidden_until = lambda t_on: (lambda t: (I4, t >= t_on))

    def pile_anim(k, T0, H=7.0, TF=0.20):
        x, y = PILES[k]
        Dg = soil_depth(y) + 1.3
        return lambda t: (T(0, 0, pile_off(t, T0, Dg, H=H, TF=TF)), t >= T0 - TF)

    def pile_events(k, T0, cut):
        ev(T0, f'pile{k}_in', 0.75 if cut else 0.5, 'thud')
        ev(T0 + 0.13, f'pile{k}_rock', 1.0 if cut else 0.6, 'deep')
        ev(T0 + 0.14, f'pile{k}_rock2', 0.8 if cut else 0.4, 'clank')
        ev(T0 + 0.39, f'pile{k}_set', 0.5, 'clunk')

    hook = pile_anim(HOOK, LAND, H=2.6, TF=LAND + 0.01)
    fat = about((XC - 0.06, PILES[HOOK][1], 0.0), S(1.7, 1.7, 1.0))              # the hook pile reads fatter near the lens
    tl.custom(f'pile{HOOK}_h', lambda t: (hook(t)[0] @ fat, hook(t)[1] and t < 1.55))
    ev(LAND, 'hook', 1.0, 'deep'); ev(LAND + 0.01, 'hook2', 0.9, 'thud'); ev(LAND + 0.13, 'hook_rock', 0.8, 'clank')
    ev(LAND + 0.39, 'hook_set', 0.5, 'clunk')
    for k in range(len(DUST) if BLENDER_RUN else 0):
        t0, x, y, z, sz, out = DUST[k]

        def dust(t, t0=t0, x=x, y=y, z=z, sz=sz, out=out, k=k):
            tau = t - t0
            if tau < 0 or tau > 1.2:
                return I4, False
            g = sz * (0.45 + 1.1 * eoc(tau / 0.7)) * (1 - 0.85 * smooth((tau - 0.5) / 0.7))
            c = np.array([x, y, z]) + np.array([0.0, 0.5 * out, 0.0]) * eoc(tau / 1.0) + np.array([0, 0, 0.35 * eoc(tau / 1.0)])
            cp = np.array(camera(t)['pos'])
            d = cp - c; d /= np.linalg.norm(d) + 1e-9
            yaw = math.atan2(d[0], -d[1])
            pitch = math.atan2(d[2], math.hypot(d[0], d[1]))
            return T(*c) @ R('z', yaw) @ R('x', pitch) @ S(g, g, g * 0.7), True
        tl.custom(f'dust{k}', dust)
    ev(LAND + 0.05, 'hook_dust', 0.45, 'swish')

    # ================= 1.7-5.0 x-ray: the ground in front fades; the ghost house slides and rewinds
    tl.custom('chunk', lambda t: (I4, chunk_alpha(t) > (0.002 if BLENDER_RUN else 0.5)))
    tl.custom('trees_e', lambda t: (I4, chunk_alpha(t) > 0.5))
    tl.custom('grove_e', lambda t: (I4, chunk_alpha(t) > 0.5))
    ev(XRAY_T[0] + 0.05, 'xray', 0.5, 'swish'); ev(XRAY_T[1] - 0.05, 'xray2', 0.45, 'chime2')
    tl.custom('slab', lambda t: (T(*(SLOPE_DIR * ghost_state(t)[0] * 0.96)), GHOST_ON - 0.1 <= t < GOFF[1]))

    def ghost(t):
        if t < GHOST_ON or t >= GOFF[1]:
            return I4, False
        z = land_z(t, GHOST_ON + 0.22, 0.22, 0.6, 0.03)
        return T(0, 0, z) @ ghost_M(t), True
    tl.custom('ghost', ghost)
    ev(GHOST_ON + 0.22, 'ghost_land', 0.5, 'bwomp')
    ev(CREEP[0] + 0.02, 'creep', 0.5, 'creak'); tl.events[-1]['dur'] = CREEP[1] - CREEP[0] + 0.2
    ev(SLIDE[1], 'slump', 0.9, 'rumble'); tl.events[-1]['len'] = SLIDE[1] - SLIDE[0]
    ev(SLIDE[1], 'slump2', 0.7, 'scrape'); tl.events[-1]['len'] = 0.5
    ev(SLIDE[1] + 0.05, 'uhoh', 0.6, 'bwomp')
    ev(REW[0], 'rewind', 0.8, 'hs_rewind'); tl.events[-1]['dur'] = REW[1] - REW[0]
    ev(REW[1], 'rewind_stop', 0.45, 'click')
    ev(GOFF[0], 'ghost_off', 0.3, 'swish')

    # ================= 5.2-7.7 piles punch through the soil and bite into the rock
    for i, k in enumerate(CUT_PILES):
        tl.custom(f'pile{k}', pile_anim(k, PILE_T[i]))
        pile_events(k, PILE_T[i], True)
        x, y = PILES[k]
        rt = rock_top(y)
        for j in range(5):
            a = (j - 2) * 0.55

            def chip(t, T0=PILE_T[i] + 0.13, y=y, rt=rt, a=a, j=j):
                tau = t - T0
                if tau < 0 or tau > 0.7:
                    return I4, False
                vy, vz = 1.6 * math.sin(a) + (0.3 if j % 2 else -0.3), 1.4 + 0.3 * (j % 3)
                pos = (XC + 0.12, y + (PILE_R + 0.05) * (1 if a >= 0 else -1) + vy * tau, rt + 0.05 + vz * tau - 4.9 * tau * tau)
                return T(*pos) @ R('z', 3 * tau + j) @ R('x', 4 * tau), True
            tl.custom(f'chip{i}_{j}', chip)
    for i, k in enumerate(OTHER_PILES):
        tl.custom(f'pile{k}', pile_anim(k, OTHER_T[i]))
        ev(OTHER_T[i], f'pile{k}_in', 0.4, 'thud')
        if i % 2 == 0:
            ev(OTHER_T[i] + 0.13, f'pile{k}_rock', 0.45, 'clank')

    # ================= 7.9-12.0 retaining wall, gravel, drain; rain drains away
    def rwall(t):
        if t < RW_T[0]:
            return I4, False
        u = c01((t - RW_T[0]) / (RW_T[1] - RW_T[0]))
        z = -3.6 * (1 - eob(u, 0.5)) if u < 1 else 0.0
        return T(0, 0, z), True
    tl.custom('rwall', rwall)
    ev(RW_T[1], 'rwall', 1.0, 'deep'); ev(RW_T[1] + 0.01, 'rwall2', 0.6, 'clunk')
    ga, gb, gz0, gz1 = GRAVEL

    def gravel(t):
        if t < GRAV_T[0]:
            return I4, False
        u = smooth(c01((t - GRAV_T[0]) / (GRAV_T[1] - GRAV_T[0])))
        s_ = 0.03 + 0.97 * u
        return about((0, 0, gz0), S(1, 1, s_)), True
    tl.custom('gravel', gravel)
    ev(GRAV_T[0] + 0.05, 'gravel', 0.6, 'riffle'); ev(GRAV_T[1], 'gravel2', 0.5, 'riffle')
    for k in range(6):
        land(f'peb{k}', GRAV_T[0] + 0.06 * k + 0.12, h=1.2, dur=0.14, strength=0.3, kind='tick' if k % 2 else 'pip', bounce=0.08)
    slide('pipe', PIPE_T[0], PIPE_T[1], (0, -2.0, 0.9), 0.5, 0.6, 'clank')
    for j in range(N_RAIN):
        rng = np.random.default_rng(900 + j)
        rx, ry = rng.uniform(XC - 2.5, XC + 1.2), rng.uniform(-4.8, -0.6)
        ph0 = rng.uniform(0, 0.35)

        def rain(t, rx=rx, ry=ry, ph0=ph0):
            if t < RAIN_T[0] + ph0 or t > RAIN_T[1]:
                return I4, False
            u = ((t - RAIN_T[0] - ph0) / 0.40) % 1.0
            z = ground(ry) + 3.4 * (1 - u)
            return T(rx, ry, z), True
        tl.custom(f'rain{j}', rain)
    ev(RAIN_T[0] + 0.1, 'rain', 0.4, 'hs_rain'); tl.events[-1]['dur'] = RAIN_T[1] - RAIN_T[0]
    for j in range(N_DROP):
        pts = drop_path(j)

        def drop(t, pts=pts):
            p = path_at(pts, t)
            if p is None:
                return I4, False
            sc = 1.0 - 0.7 * c01((t - pts[-1][0]) / 0.12)
            return T(*p) @ S(sc, sc, sc), True
        tl.custom(f'drop{j}', drop)
        if j % 3 == 0:
            ev(pts[1][0], f'drop{j}_hit', 0.35, 'hs_drip'); tl.events[-1]['note'] = j
        if j % 4 == 1:
            ev(pts[8][0], f'drop{j}_out', 0.5, 'hs_gush')

    # ================= 12.2-15.5 the frame: columns, beams, the level floor, the cantilever; walls, glass, roof
    for k in range(len(PILES)):
        land(f'col{k}', COL_T[k], h=0.9, dur=0.14, strength=0.5, kind='clank' if k % 2 == 0 else 'tink')
    for r in range(4):
        land(f'by{r}', BY_T[r], h=0.8, dur=0.15, strength=0.6, kind='clank')
    for c in range(5):
        land(f'bx{c}', BX_T[c], h=0.6, dur=0.13, strength=0.45, kind='clack')
    slide('plat', PLAT_T[0], PLAT_T[1], (0, -5.6, 0), 0.4, 1.0, 'deep')
    ev(PLAT_T[1] - 0.02, 'plat_scrape', 0.4, 'scrape'); tl.events[-1]['len'] = PLAT_T[1] - PLAT_T[0]
    for r in range(4):
        slide(f'cant{r}', CANT_T[0] + 0.04 * r, CANT_T[1] + 0.04 * r, (0, -(CANT_Y1 - HY1), 0), 0.5, 0.6, 'clank' if r % 2 == 0 else None)
    ev(CANT_T[1] - 0.05, 'cant_zip', 0.55, 'zip'); tl.events[-1]['len'] = CANT_T[1] - CANT_T[0]
    ev(CANT_T[1] + 0.16, 'cant_wow', 0.5, 'chime2')
    land('bxd', BXD_T, h=0.5, dur=0.12, strength=0.5, kind='clack')
    slide('wback', WALL_T['wback'] - 0.22, WALL_T['wback'], (0, 0, -3.0), 0.4, 0.8, 'thud')
    land('wwest', WALL_T['wwest'], h=0.9, dur=0.16, strength=0.7, kind='thud')
    slide('gwall', WALL_T['gwall'] - 0.20, WALL_T['gwall'], (-9.5, 0, 0), 0.4, 0.6, 'zip')
    land('weast', WALL_T['weast'], h=0.9, dur=0.16, strength=0.7, kind='thud')
    appear('blind', WALL_T['weast'])
    land('roof', WALL_T['roof'], h=1.0, dur=0.17, strength=1.0, kind='deep')
    ev(BACK_T[0] + 0.1, 'grass_back', 0.4, 'swish')
    ev(XRAY2_T[0] + 0.05, 'xray_end', 0.45, 'swish'); ev(XRAY2_T[1] - 0.05, 'xray_end2', 0.5, 'chime2')

    # ================= 15.7-20.7 inside: floor, storage wall fills, reveals
    for k in range(6):
        land(f'fl{k}', FL_T[k], h=0.45, dur=0.13, strength=0.45, kind='clack')
    sw = slide('sw', SW_T - 0.24, SW_T, (0, 1.6, 0), 0.5, 0.9, 'thud')
    for nm, tt in SWC_T.items():
        kind = 'riffle' if nm in ('swc1', 'swc3', 'swc5') else 'tick'
        land(nm, tt, h=0.35, dur=0.14, strength=0.45, kind=kind, parent=sw)
    for nm, base in (('sbask', 'swc1'), ('svase', 'swc3'), ('splant', 'swc2')):
        ride(nm, tl.anims[base])
    ev(SWC_T['swc2'] + 0.05, 'records', 0.4, 'riffle')
    tl.custom('swled', lambda t: (I4, t >= SW_T - 0.24 and t < SWLED_T)); appear('swled_on', SWLED_T)
    ev(SWLED_T, 'swled', 0.45, 'chime')
    t_hide = list(SWD_T.values())[0]
    appear('swc0', t_hide); appear('swc4', t_hide)
    for (k, sd), tt in SWD_T.items():
        nm = f'swd{k}{sd}'
        xa, xb = SWX[int(k)] + 0.012, SWX[int(k) + 1] - 0.012
        hx = xa if sd == 'L' else xb
        sg = -1.0 if sd == 'L' else 1.0
        o0, o1, c0, c1 = SWD_OPEN[k]

        def door(t, tt=tt, hx=hx, sg=sg, o0=o0, o1=o1, c0=c0, c1=c1):
            if t < tt - 0.16:
                return I4, False
            z = land_z(t, tt, 0.16, 0.5, 0.03)
            a = door_angle(t, o0, c0, 105, out=o1 - o0, shut=c1 - c0)
            return T(0, 0, z) @ about((hx, SWY[1] + 0.013, 0), R('z', sg * a)), True
        tl.custom(nm, door)
        ev(tt, nm, 0.45, 'clack')
        if sd == 'L':
            ev(o0 + 0.03, f'{nm}_open', 0.45, 'swish'); ev(o1 + 0.05, f'{nm}_wow', 0.5, 'chime2'); ev(c1, f'{nm}_shut', 0.7, 'thud')
    for i, (k, lv) in enumerate(SWDR):
        o0, o1, c0, c1 = SWDR_OPEN[(k, lv)]
        tin = SWDR_T0 + 0.07 * i
        dr = (lambda t, o0=o0, o1=o1, c0=c0, c1=c1, tin=tin: (T(0, travel(t, o0, o1, c0, c1, DR_OUT) + 0.5 * (1 - eoc(c01((t - tin + 0.14) / 0.14))), 0),
                                                                t >= tin - 0.14))
        tl.custom(f'swdr{k}{lv}', dr)
        ride(f'swdrc{k}{lv}', dr)
        ev(tin, f'swdr{k}{lv}_in', 0.4, 'clack')
        ev(o0 + 0.02, f'swdr{k}{lv}_click', 0.4, 'click')
        ev(o1, f'swdr{k}{lv}_out', 0.5, 'zip'); tl.events[-1]['len'] = o1 - o0
        ev(c1, f'swdr{k}{lv}_shut', 0.6, 'thud')

    # ================= 20.9-23.1 the window seat over the view
    ws = slide('ws', WS_T - 0.22, WS_T, (0, -1.2, 0), 0.5, 0.8, 'thud')
    land('wscu', WSCU_T, h=0.35, dur=0.14, strength=0.5, kind='bwomp')
    land('wspil', WSPIL_T[1], h=0.3, dur=0.14, strength=0.4, kind='boing')
    ev(WSPIL_T[0], 'wspil0', 0.3, 'tick'); ev(WSPIL_T[2], 'wspil2', 0.3, 'tick')
    for i in range(3):
        o0, o1, c0, c1 = WSD_OPEN[i]
        dr = (lambda t, o0=o0, o1=o1, c0=c0, c1=c1: (T(0, -travel(t, o0, o1, c0, c1, WSD_OUT), 0) @ ws(t)[0], ws(t)[1]))
        tl.custom(f'wsd{i}', dr)
        ride(f'wsdc{i}', dr)
        ev(o0 + 0.02, f'wsd{i}_click', 0.4, 'click')
        ev(o1, f'wsd{i}_out', 0.55, 'zip'); tl.events[-1]['len'] = o1 - o0
        ev(o1 + 0.08, f'wsd{i}_note', 0.45, 'pluck_step'); tl.events[-1]['note'] = 2 + 2 * i
        ev(c1, f'wsd{i}_shut', 0.6, 'thud')

    # ================= 23.3-25.7 living
    land('rug', RUG_T, h=0.25, dur=0.12, strength=0.5, kind='swish')
    slide('sofa', SOFA_T - 0.22, SOFA_T, (0, 1.4, 0), 0.5, 0.85, 'bwomp')
    sofa = tl.anims['sofa']
    land('spil', SPIL_T[1], h=0.35, dur=0.14, strength=0.4, kind='boing', parent=sofa)
    ev(SPIL_T[0], 'spil0', 0.3, 'tick'); ev(SPIL_T[2], 'spil2', 0.3, 'tick')
    land('sthrow', STHROW_T, h=0.3, dur=0.14, strength=0.35, kind='swish', parent=sofa)
    land('ctab', CTAB_T, h=0.45, dur=0.15, strength=0.6, kind='thud')
    land('cbooks', CBOOK_T, h=0.3, dur=0.13, strength=0.35, kind='riffle')
    land('flamp', FLAMP_T, h=0.5, dur=0.15, strength=0.4, kind='tink')
    tl.custom('flamp_on', lambda t: (tl.anims['flamp'](t)[0], t >= LIGHTS_T['flamp']))
    land('iplant', IPLANT_T, h=0.4, dur=0.14, strength=0.4, kind='pip')

    # ================= 25.9-29.3 kitchen: run, island, packed drawers
    kb = slide('kb', KB_T - 0.22, KB_T, (0, 1.4, 0), 0.5, 0.85, 'thud')
    land('kwt', KWT_T, h=0.35, dur=0.13, strength=0.8, kind='thud')
    land('ksink', KSINK_T, h=0.3, dur=0.12, strength=0.45, kind='clank')
    land('ktap', KTAP_T, h=0.3, dur=0.12, strength=0.35, kind='tink')
    land('khob', KHOB_T, h=0.3, dur=0.12, strength=0.45, kind='clack')
    land('ks1', KS_T[0], h=0.3, dur=0.12, strength=0.45, kind='clack')
    land('ks2', KS_T[1], h=0.3, dur=0.12, strength=0.45, kind='clack')
    land('ksc', KSC_T, h=0.25, dur=0.12, strength=0.4, kind='clink')
    kuc = slide('kuc', KUC_T - 0.2, KUC_T, (0, 1.0, 0), 0.5, 0.7, 'thud')
    ride('kucc', kuc)
    ua, ub, uz0, uz1 = KUC
    fy = WY1 + 0.36
    tl.custom('kuf', lambda t: (kuc(t)[0] @ about((0, fy, uz1), R('x', door_angle(t, KUF_OPEN[0], KUF_OPEN[2], 98, out=KUF_OPEN[1] - KUF_OPEN[0],
                                                                                   shut=KUF_OPEN[3] - KUF_OPEN[2], ease=0.5))), kuc(t)[1]))
    ev(KUF_OPEN[0] + 0.03, 'kuf_open', 0.45, 'swish'); ev(KUF_OPEN[1], 'kuf_up', 0.45, 'boing'); ev(KUF_OPEN[3], 'kuf_shut', 0.6, 'clack')
    isl = slide('isl', ISL_T - 0.22, ISL_T, (0, 1.5, 0), 0.5, 0.9, 'thud')
    land('iwt', IWT_T, h=0.35, dur=0.13, strength=0.8, kind='thud')
    land('pend', PEND_T, h=0.5, dur=0.14, strength=0.35, kind='tink')
    tl.custom('pend_on', lambda t: (tl.anims['pend'](t)[0], t >= LIGHTS_T['pend']))
    land('ibowl', IBOWL_T, h=0.25, dur=0.12, strength=0.35, kind='tick')
    land('ifruit', IBOWL_T + 0.08, h=0.3, dur=0.12, strength=0.35, kind='boing')
    land('ifruit2', IBOWL_T + 0.14, h=0.3, dur=0.12, strength=0.3, kind='pip')
    for i in range(3):
        o0, o1, c0, c1 = ID_OPEN[i]
        dr = (lambda t, o0=o0, o1=o1, c0=c0, c1=c1: (T(0, travel(t, o0, o1, c0, c1, ID_OUT), 0) @ isl(t)[0], isl(t)[1]))
        tl.custom(f'id{i}', dr)
        ride(f'idc{i}', dr)
        ev(o0 + 0.02, f'id{i}_click', 0.4, 'click')
        ev(o1, f'id{i}_out', 0.55, 'zip'); tl.events[-1]['len'] = o1 - o0
        ev(o1 + 0.06, f'id{i}_wow', 0.4, 'chime2' if i == 0 else 'clink')
        ev(c1, f'id{i}_shut', 0.65, 'thud')

    # ================= 29.5-31.9 the deck runs out over thin air; rail, chairs
    slide('deck', DECK_T[0], DECK_T[1], (0, -(DECK[3] - DECK[2]), 0), 0.4, 1.0, 'deep')
    ev(DECK_T[1] - 0.02, 'deck_scrape', 0.5, 'scrape'); tl.events[-1]['len'] = DECK_T[1] - DECK_T[0]
    for g in range(3):
        slide(f'rail{g}', RAIL_T[g] - 0.16, RAIL_T[g], (0, 0, -1.1), 0.5, 0.45, 'tink')
    for i in range(2):
        land(f'chair{i}', CHAIR_T[i], h=0.5, dur=0.15, strength=0.5, kind='bwomp' if i == 0 else 'thud')
    land('dtab', DTAB_T, h=0.4, dur=0.13, strength=0.4, kind='clack')
    land('dpot', DPOT_T, h=0.4, dur=0.13, strength=0.5, kind='thud')
    land('dplant', DPLANT_T, h=0.4, dur=0.13, strength=0.35, kind='pip')

    # ================= 32-35.7 he walks out and sits; 36 lights on
    def gdoor(t):
        a = -1.40 * smooth(c01((t - GDOOR_T[0]) / (GDOOR_T[1] - GDOOR_T[0])))
        u = c01((t - WALL_T['gwall'] + 0.20) / 0.20)
        return T(a - 9.5 * (1 - eob(u, 0.4)), 0, 0), t >= WALL_T['gwall'] - 0.20
    tl.custom('gdoor', gdoor)
    ev(GDOOR_T[1], 'gdoor', 0.45, 'zip'); tl.events[-1]['len'] = GDOOR_T[1] - GDOOR_T[0]
    tl.custom('dl_off', lambda t: (tl.anims['roof'](t)[0], tl.anims['roof'](t)[1] and t < LIGHTS_T['dl']))
    appear('dl_on', LIGHTS_T['dl'])
    for nm in ('dl', 'pend', 'flamp', 'swled'):
        ev(LIGHTS_T[nm], f'lights_{nm}', 0.45, 'chime' if nm != 'swled' else 'chime2')
    people(tl)
    ev(FINAL_T + 0.15, 'final', 0.45, 'chime2')
    return tl


def rest_poses(tl):
    """ROOM_REST: the finished house; ROOM_XRAY=1 hides the ground east of the cut; ROOM_OPEN=1 opens every reveal."""
    xr = os.environ.get('ROOM_XRAY') == '1'
    tl.custom('chunk', lambda t: (I4, not xr)); tl.custom('trees_e', lambda t: (I4, not xr))
    for nm in ('slab', 'ghost', 'dl_off', 'swled', 'gdoor'):
        tl.custom(nm, lambda t: (I4, False))
    if os.environ.get('ROOM_GHOST') == '1':
        tl.custom('ghost', lambda t: (I4, True)); tl.custom('slab', lambda t: (I4, True))
    tl.custom('gdoor', lambda t: (I4, True))
    for k in range(len(DUST) if BLENDER_RUN else 0):
        tl.custom(f'dust{k}', lambda t: (I4, False))
    for nm in list(rk.ORDER):
        if nm.startswith(('chip', 'rain', 'drop')):
            tl.custom(nm, lambda t: (I4, False))
    if os.environ.get('ROOM_M') == '1':
        q = sit_chair(30.0)
        MAN.animate(tl, pose=q, M=MAN.root(q, SIT_AT, seat=SEAT_Z + 0.05), visible=True)
    elif os.environ.get('ROOM_M') == '2':
        q = top_pose(0.5)
        MAN.animate(tl, pose=q, M=MAN.root(q, TOP_AT), visible=True)
    else:
        MAN.animate(tl, visible=False)
    if os.environ.get('ROOM_BARE') == '1':                          # only the hill, the hook pile and the man (frame-1 search)
        keep = ('room', 'chunk', 'trees_w', 'trees_e', 'shrub', 'm_', 'skybox', f'pile{HOOK}')
        for nm in list(rk.ORDER):
            if not (nm.startswith(keep[:-1]) or nm == keep[-1]):
                tl.custom(nm, lambda t: (I4, False))
    if os.environ.get('ROOM_OPEN') == '1':
        for (k, sd) in SWD:
            xa, xb = SWX[k] + 0.012, SWX[k + 1] - 0.012
            hx = xa if sd == 'L' else xb
            sg = -1.0 if sd == 'L' else 1.0
            tl.custom(f'swd{k}{sd}', lambda t, hx=hx, sg=sg: (about((hx, SWY[1] + 0.013, 0), R('z', sg * math.radians(105))), True))
        for (k, lv) in SWDR:
            tl.custom(f'swdr{k}{lv}', lambda t: (T(0, DR_OUT, 0), True)); tl.custom(f'swdrc{k}{lv}', lambda t: (T(0, DR_OUT, 0), True))
        for i in range(3):
            tl.custom(f'wsd{i}', lambda t: (T(0, -WSD_OUT, 0), True)); tl.custom(f'wsdc{i}', lambda t: (T(0, -WSD_OUT, 0), True))
            tl.custom(f'id{i}', lambda t: (T(0, ID_OUT, 0), True)); tl.custom(f'idc{i}', lambda t: (T(0, ID_OUT, 0), True))
        tl.custom('kuf', lambda t: (about((0, WY1 + 0.36, KUC[3]), R('x', math.radians(98))), True))


# ------------------------------------------------------------------------------------------- the man
SIT_AT = (CHAIRS[0][0], CHAIRS[0][1] + 0.06, 0.0)
_W = {}


def _walk(name, keys):
    if name not in _W:
        _W[name] = fg.walk(keys, MAN)
    return _W[name]


def top_pose(t):
    """At the top edge, looking down the drop; he flinches and turns toward the pile as it slams in."""
    q = dict(fg.POSES['stand'])
    w = math.sin(2 * math.pi * 0.35 * t)
    q['hip_l'] = 4 + 2 * w; q['knee_l'] = 8 + 3 * w; q['spine_side'] = 2.0 * w
    q['elbow_l'] = 26; q['elbow_r'] = 22; q['sh_l'] = 8; q['sh_r'] = 10; q['sh_l_out'] = 8; q['sh_r_out'] = 7
    q['spine'] = 8; q['neck'] = 22
    g = smooth(c01((t - 0.30) / 0.25))
    fl = math.exp(-max(0.0, t - 0.28) / 0.25) * (1 if t > 0.28 else 0)
    q['neck_turn'] = 28 * g
    q['spine_twist'] = 10 * g
    q['spine'] = 8 - 10 * fl
    q['sh_l'] = 8 + 18 * fl; q['sh_r'] = 10 + 14 * fl; q['elbow_l'] = 26 + 20 * fl; q['elbow_r'] = 22 + 16 * fl
    return q


def sit_chair(t):
    q = dict(MAN.sit_pose(SEAT_Z + 0.05))
    q['spine'] = -8; q['neck'] = 2
    q['sh_l'] = 22; q['sh_r'] = 26; q['sh_l_out'] = 14; q['sh_r_out'] = 14; q['elbow_l'] = 40; q['elbow_r'] = 44
    q['neck_turn'] = -18 + 8 * math.sin(2 * math.pi * 0.09 * t)
    q['knee_l'] = q.get('knee_l', 90) - 12; q['hip_l'] = q.get('hip_l', 88) - 6
    return q


def man_state(t):
    w = MAN
    if t < 1.55:
        q = top_pose(t)
        return q, w.root(q, TOP_AT), True
    if t < WALK_D[0][0]:
        return 'stand', w.root('stand', WALK_D[0][1]), False
    if t < WALK_D[-1][0]:
        pf, af = _walk('wd', WALK_D)
        return pf(t), w.root(pf(t), af(t)), True
    x, y, _ = WALK_D[-1][1]
    if t < TURN_T[1]:
        u = smooth(c01((t - TURN_T[0]) / (TURN_T[1] - TURN_T[0])))
        q = fg.lerp_pose('stand', dict(fg.POSES['stand'], neck=6), u)
        return q, w.root(q, (x, y, 30.0 * (1 - u))), True
    sq = sit_chair(t)
    if t < SIT_T[1]:
        u = c01((t - SIT_T[0]) / (SIT_T[1] - SIT_T[0]))
        e = smooth(u)
        qs = dict(fg.POSES['stand'], neck=6)
        q = fg.lerp_pose(qs, sq, e)
        q['spine'] = q.get('spine', 0) + 22 * math.sin(math.pi * u)
        Ms = w.root(qs, (x, y, 0.0))
        Mt = w.root(sq, SIT_AT, seat=SEAT_Z + 0.05)
        M = Mt.copy(); M[:3, 3] = Ms[:3, 3] + (Mt[:3, 3] - Ms[:3, 3]) * e
        return q, M, True
    return sq, w.root(sq, SIT_AT, seat=SEAT_Z + 0.05), True


def people(tl):
    cache = {}

    def st(t):
        if t not in cache:
            if len(cache) > 64:
                cache.clear()
            cache[t] = man_state(t)
        return cache[t]
    MAN.animate(tl, pose=lambda t: st(t)[0], M=lambda t: st(t)[1], visible=lambda t: st(t)[2])
    for k in range(5):
        tl.ev(32.30 + 0.42 * k, f'm_step{k}', 0.14, 'pip')
    tl.ev(SIT_T[1], 'm_sit', 0.45, 'bwomp')


def music_cfg():
    return dict(bpm=BPM, MUSIC=dict(drop_at=0, chords=[[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62]],
                                    roots=[45, 41, 43, 40], pluck_bars=[0, 1], riser=False, hush=[[3.3, 4.75]], mute=[[4.28, 4.72]]))


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(out, exist_ok=True)
    build()
    rk.write_scene(os.path.join(out, 'scene.bin'))
    timeline().export(DUR, camera, lights, out, subframes=int(os.environ.get('ROOM_SUB', '3')))
    json.dump(music_cfg(), open(os.path.join(out, 'music.json'), 'w'))
