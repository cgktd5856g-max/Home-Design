"""Why Does This Pool Have a Hatch at the Bottom? (V16): a narrated explainer, 43 s, realism kit, outdoors + a whole room
under a pool.

A bright back garden on a cut block of soil. The block's south face (y = 0) is a section: it cuts the pool and the room
under it along their south walls, so both read like a doll's house (the pool as an aquarium). The "front" pieces (the
soil and walls south of y = 0) are shown only in the whole-garden and interior shots.
 1 Hook (teaser): looking up through the domed window from the room below, a swimmer glides over it; a fast pull back
   shows the cosy room under the pool.  2 Rewind to the garden; the ground cuts away to show the room below.
 3 Rewind to an empty lawn: the pit digs down in steps, twice the depth of a ghosted normal pool.
 4 Money shot: the concrete box builds (floor slab, glowing steel cage, walls in stages, roof slab).
 5 The pool shell builds on top (cage, walls, a wave of tiles).  6 The acrylic dome is lowered into its ring; an x-ray
   cut shows it is thicker than a hand.  7 The water fills; pale-blue pressure arrows press the dome into its seat.
 8 A stair pops in under the shed; a woman opens the shed door and walks down.  9-10 Packed storage cascade, sofa drawers,
   the lamp.  11 Payoff: she lies on the bed as a swimmer passes over the window.  12 Final wide.

Units: metres. x = east, y = north, z = up, lawn at z = 0.
    ROOM_REST=1 ...   the finished garden; the camera steps through the stations (start poses; ROOM_END=1 end poses)
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'pipeline'))
import roomkit as rk
from roomkit import (srgb, mat, add, box, lathe, tube, ellipsoid, rbox, T, S, R, about, xform, rect_light, spot_rect,
                     sphere_light, grid_tris)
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
KIT = os.environ.get('NOKIT') != '1'
BLENDER_RUN = 'bpy' in sys.modules

FPS = 25
DUR = 43.0 if not REST else 31.0
BPM = 120.0
CAPTIONS = []                                    # no on-screen text
I4 = np.eye(4)

# ------------------------------------------------------------------------------------------- the site
BX0, BX1, BY0F, BY1, BZ = -8.5, 12.5, -3.0, 10.0, -6.2   # the cut block (front soil y BY0F..0)
TOPSOIL, CLAY, SAND = -0.35, -1.60, -3.40
# the room under the pool (interior) and the box around it
RX0, RX1, RY0, RY1 = -2.6, 2.6, 0.0, 4.0
WT = 0.30                                          # box wall thickness
FZ = -4.45                                         # room floor (top of the floor slab)
CZ = -1.95                                         # room ceiling (underside of the roof slab = pool floor slab)
PFZ = -1.60                                        # pool floor (top of the slab)
FSZ = FZ - 0.30                                    # floor slab underside
PIT_Z = FSZ - 0.20                                 # pit floor (gravel bed under the slab)
# the pool (interior) and its shell
PX0, PX1, PY0, PY1 = -3.6, 3.6, 0.0, 4.3
PWT = 0.30
WTOP = -0.10                                       # water surface
WIN = (0.0, 2.6)                                   # the window centre (x, y)
WR = 0.80                                          # dome base radius (outer)
HOLE_R = 0.82                                      # the round hole in the slab
DOME_H = 0.30                                      # dome height above the pool floor
DOME_T = 0.12                                      # acrylic thickness
DOME_RS = (WR ** 2 + DOME_H ** 2) / (2 * DOME_H)   # sphere radius of the outer surface
DOME_CZ = PFZ + DOME_H - DOME_RS                   # sphere centre z
FLANGE_R = 1.10
# the stair tunnel: inner y 0..TUN_Y1, from the room's east wall up to the shed
TUN_Y1 = 1.0
COR_X0, ST_X0, ST_X1 = RX1 + WT, 3.6, 10.0         # corridor from the box to the stair foot, stair top at ST_X1
N_STEP = 20
RISE = -FZ / N_STEP
TREAD = (ST_X1 - ST_X0) / N_STEP
SHED = (7.0, 10.3, 0.0, 2.2, 2.35)                 # x0, x1, y0, y1, wall height
DOOR_X = (9.35, 10.15)
HOUSE = (-7.6, 1.6, 7.4, 10.6)
HOUSE_H = 3.3
PATIO = (-7.8, 2.2, 5.6, 7.4)
SUN_AZ, SUN_EL = 150.0, 55.0
_sd = np.array([math.sin(math.radians(SUN_AZ)) * math.cos(math.radians(SUN_EL)),
                math.cos(math.radians(SUN_AZ)) * math.cos(math.radians(SUN_EL)), math.sin(math.radians(SUN_EL))])
SUN_DIR = -_sd
HDRI = 'kloofendal_48d_partly_cloudy_puresky'


def tun_floor(x):
    """Tunnel floor / stair envelope z at x."""
    if x <= ST_X0:
        return FZ
    return FZ + (min(x, ST_X1) - ST_X0) / (ST_X1 - ST_X0) * (-FZ)


def tun_ceil(x):
    """Tunnel ceiling z at x (None under the shed: open to it)."""
    if x >= SHED[0]:
        return None
    return min(tun_floor(x) + 2.20, -0.38)


# ------------------------------------------------------------------------------------------- mesh helpers
def gtri(V, Nn=None):
    V = np.asarray(V, float)
    if Nn is None:
        du = np.gradient(V, axis=0); dv = np.gradient(V, axis=1)
        Nn = np.cross(du, dv)
        Nn /= (np.linalg.norm(Nn, axis=2, keepdims=True) + 1e-12)
    a, b, c, d = V[:-1, :-1], V[1:, :-1], V[1:, 1:], V[:-1, 1:]
    na, nb, nc, nd = Nn[:-1, :-1], Nn[1:, :-1], Nn[1:, 1:], Nn[:-1, 1:]
    P = np.concatenate([np.stack([a, b, c], 2).reshape(-1, 3, 3), np.stack([a, c, d], 2).reshape(-1, 3, 3)])
    N = np.concatenate([np.stack([na, nb, nc], 2).reshape(-1, 3, 3), np.stack([na, nc, nd], 2).reshape(-1, 3, 3)])
    return P, N


def oriented(PN, want):
    P, N = PN
    want = np.array(want, float)
    fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    flip = (fn @ want) < 0
    P = P.copy(); P[flip] = P[flip][:, [0, 2, 1]]
    N = np.tile(want / np.linalg.norm(want), (len(P), 3, 1))
    return P, N


def quad(a, b, c, d, n):
    return oriented((np.array([[a, b, c], [a, c, d]], float), None), n)


def card(inst, m):
    add(inst, (np.array([[[-0.5, 0, -0.5], [0.5, 0, -0.5], [0.5, 0, 0.5]], [[-0.5, 0, -0.5], [0.5, 0, 0.5], [-0.5, 0, 0.5]]]),
               np.array([[[0, -1.0, 0]] * 3] * 2)), m)


def layer_of(z):
    return 'topsoil' if z > TOPSOIL else ('clay' if z > CLAY else ('sand' if z > SAND else 'gravel'))


LAYERS = ((BZ - 9, SAND, 'gravel'), (SAND, CLAY, 'sand'), (CLAY, TOPSOIL, 'clay'), (TOPSOIL, 0.0, 'topsoil'))


def band_face(xs, zlo, zhi, y, normal, name):
    for z0, z1, m in LAYERS:
        lo = np.clip(zlo(xs), z0, z1); hi = np.clip(zhi(xs), z0, z1)
        if np.all(hi - lo < 1e-4):
            continue
        V = np.zeros((len(xs), 2, 3))
        V[:, 0] = np.stack([xs, np.full_like(xs, y), lo], 1); V[:, 1] = np.stack([xs, np.full_like(xs, y), hi], 1)
        add(name, oriented(gtri(V), normal), m)


def band_face_x(ys, zlo, zhi, x, normal, name):
    for z0, z1, m in LAYERS:
        lo = np.clip(zlo(ys), z0, z1); hi = np.clip(zhi(ys), z0, z1)
        if np.all(hi - lo < 1e-4):
            continue
        V = np.zeros((len(ys), 2, 3))
        V[:, 0] = np.stack([np.full_like(ys, x), ys, lo], 1); V[:, 1] = np.stack([np.full_like(ys, x), ys, hi], 1)
        add(name, oriented(gtri(V), normal), m)


def soil_box(inst, x0, y0, z0, x1, y1, z1):
    """A box of soil, split into layer bands (so its faces show the right soil)."""
    for a, b, m in LAYERS:
        lo, hi = max(z0, a), min(z1, b)
        if hi - lo > 1e-4:
            add(inst, box(x0, y0, lo, x1, y1, hi), m)
    if z1 >= -1e-6:
        add(inst, quad((x0, y0, z1 + 0.001), (x1, y0, z1 + 0.001), (x1, y1, z1 + 0.001), (x0, y1, z1 + 0.001), (0, 0, 1)), 'grass')


def bx(inst, x0, y0, z0, x1, y1, z1, m):
    add(inst, box(x0, y0, z0, x1, y1, z1), m)


FRONT = set()                                      # pieces south of the section plane


def fbx(inst, x0, y0, z0, x1, y1, z1, m):
    """A box that may cross the section plane y = 0: the part south of it goes to <inst>_f (a front piece)."""
    if y1 > 0.0:
        bx(inst, x0, max(y0, 0.0), z0, x1, y1, z1, m)
    if y0 < 0.0:
        bx(inst + '_f', x0, y0, z0, x1, min(y1, 0.0), z1, m)
        FRONT.add(inst + '_f')


def rect_ring(cx, cy, r, x0, y0, x1, y1, z, normal, n=96):
    """The face z of the rectangle x0..x1, y0..y1 minus the circle (cx, cy, r): a fan of quads."""
    corners = [(x1, y1), (x0, y1), (x0, y0), (x1, y0)]
    angs = set(np.linspace(0, 2 * math.pi, n, endpoint=False).tolist())
    for (px, py) in corners:
        angs.add(math.atan2(py - cy, px - cx) % (2 * math.pi))
    angs = sorted(angs)
    P = []
    for k in range(len(angs)):
        a, b = angs[k], angs[(k + 1) % len(angs)]
        if b <= a:
            b += 2 * math.pi
        pts = []
        for ang in (a, b):
            dx, dy = math.cos(ang), math.sin(ang)
            ts = []
            if dx > 1e-9: ts.append((x1 - cx) / dx)
            if dx < -1e-9: ts.append((x0 - cx) / dx)
            if dy > 1e-9: ts.append((y1 - cy) / dy)
            if dy < -1e-9: ts.append((y0 - cy) / dy)
            tt = min(ts)
            pts.append(((cx + r * dx, cy + r * dy, z), (cx + tt * dx, cy + tt * dy, z)))
        (ia, oa), (ib, ob) = pts
        P.append([ia, oa, ob]); P.append([ia, ob, ib])
    return oriented((np.array(P, float), None), normal)


def slab_with_hole(inst, x0, y0, x1, y1, z0, z1, cx, cy, r, m, m_in=None):
    add(inst, rect_ring(cx, cy, r, x0, y0, x1, y1, z1, (0, 0, 1)), m)
    add(inst, rect_ring(cx, cy, r, x0, y0, x1, y1, z0, (0, 0, -1)), m)
    for (a, b, nn) in (((x0, y0), (x1, y0), (0, -1, 0)), ((x1, y0), (x1, y1), (1, 0, 0)), ((x1, y1), (x0, y1), (0, 1, 0)), ((x0, y1), (x0, y0), (-1, 0, 0))):
        add(inst, quad((*a, z0), (*b, z0), (*b, z1), (*a, z1), nn), m)
    P, N = lathe([(r, z1), (r, z0)], 72, (cx, cy))
    add(inst, (P, -N), m_in or m)


# ------------------------------------------------------------------------------------------- materials
SAGE = (150, 172, 150)
CORAL = (230, 128, 108)
BUTTER = (238, 208, 120)
DUSTY = (120, 150, 184)
WHITE = (246, 244, 238)
CALM = [
    [(150, 172, 150), (246, 244, 238), (200, 214, 196)],          # sage
    [(120, 150, 184), (246, 244, 238), (184, 204, 224)],          # dusty blue
    [(238, 208, 120), (250, 246, 236), (222, 206, 160)],          # butter
    [(246, 244, 238), (214, 204, 186), (150, 172, 150)],          # white and wood
    [(230, 128, 108), (250, 246, 236), (240, 196, 178)],          # coral (rare)
]
BOOK_PAL = [(150, 172, 150), (120, 150, 184), (238, 208, 120), (244, 242, 236), (196, 178, 150), (176, 198, 220),
            (214, 220, 206), (230, 128, 108), (90, 120, 160), (170, 190, 160)]


def calm(i):
    """(palette, seed offset): coral for at most one in five."""
    k = 4 if (i % 5 == 2) else [0, 1, 2, 3][(i * 3 + 1) % 4]
    return CALM[k], 1000 * (k + 1)


def materials():
    mat('grass', tex=3, col=srgb(110, 170, 80), p=(0.10,))
    mat('topsoil', tex=3, col=srgb(170, 160, 144), p=(0.06,))
    mat('clay', tex=3, col=srgb(214, 210, 200), p=(0.05,))
    mat('sand', tex=3, col=srgb(226, 224, 216), p=(0.05,))
    mat('gravel', tex=3, col=srgb(210, 206, 196), p=(0.16,))
    mat('dirt_in', tex=3, col=srgb(212, 210, 204), p=(0.05,))
    mat('base', col=srgb(236, 236, 234), rough=0.9)
    mat('concrete', tex=3, col=srgb(222, 222, 218), p=(0.04,))
    mat('conc_cut', tex=3, col=srgb(206, 208, 206), p=(0.05,))
    mat('wall_in', col=srgb(246, 246, 245), rough=0.7)              # the room's white plaster
    mat('ceil_in', col=srgb(248, 248, 248), rough=0.7)
    mat('tun_in', col=srgb(244, 244, 243), rough=0.7)
    rk.wood_mats('oak', srgb(222, 196, 160))
    mat('oakfloor', tex=1, col=srgb(226, 202, 168), col2=srgb(210, 184, 146), p=(0.16, 1.4), rough=0.6)
    mat('tread', tex=2, col=srgb(222, 196, 160), p=(0, 3.0), rough=0.6)
    mat('tile', tex=12, col=srgb(200, 226, 234), col2=srgb(236, 242, 244), p=(0.10, 0.006), rough=0.25, f0=0.04, glossy=True)
    mat('tile_line', tex=12, col=srgb(120, 166, 196), col2=srgb(206, 214, 220), p=(0.10, 0.006), rough=0.25, f0=0.04, glossy=True)
    mat('coping', tex=3, col=srgb(236, 232, 224), p=(0.03,))
    mat('pave', tex=3, col=srgb(230, 226, 218), p=(0.04,))
    mat('water', col=srgb(70, 190, 200), rough=0.04, f0=0.03, glossy=True)
    mat('wsec', col=srgb(90, 200, 214), rough=0.1)
    mat('acrylic', col=srgb(220, 236, 242), rough=0.03, f0=0.05, glossy=True)
    mat('acr_cut', col=srgb(150, 196, 236), rough=0.1, f0=0.05, glossy=True, emis=(0.10, 0.18, 0.24))
    mat('acr_edge', col=srgb(*DUSTY), rough=0.3, emis=(0.35, 0.55, 0.95))
    mat('steel', col=srgb(186, 192, 198), rough=0.22, f0=0.45, glossy=True)
    mat('rebar', col=srgb(70, 96, 132), rough=0.35, f0=0.2, glossy=True, emis=(0.10, 0.20, 0.45))
    mat('ghost', col=srgb(170, 210, 240), rough=0.5, emis=(0.30, 0.50, 0.80))
    mat('ghost_e', col=srgb(150, 200, 245), rough=0.5, emis=(0.6, 1.0, 1.6))
    mat('arrow', col=srgb(190, 225, 250), rough=0.5, emis=(0.7, 1.1, 1.6))
    mat('shed_w', tex=2, col=srgb(224, 204, 172), p=(2, 2.0), rough=0.7)
    mat('shed_roof', col=srgb(92, 98, 104), rough=0.6)
    mat('door_b', col=srgb(*DUSTY), rough=0.5)
    mat('handle', col=srgb(70, 74, 80), rough=0.4, f0=0.2, glossy=True)
    mat('wall_w', col=srgb(244, 244, 242), rough=0.7)
    mat('trim', col=srgb(70, 74, 80), rough=0.5)
    mat('glass', col=srgb(196, 214, 222), rough=0.05, f0=0.06, glossy=True)
    mat('int_w', col=srgb(238, 236, 232), rough=0.8)
    mat('int_floor', col=srgb(214, 190, 158), rough=0.6)
    mat('sofa', col=srgb(232, 230, 224), rough=0.9)                    # the daybed's linen cushions
    mat('cush_b', col=srgb(*DUSTY), rough=0.9)
    mat('cush_s', col=srgb(*SAGE), rough=0.9)
    mat('mattress', col=srgb(244, 244, 242), rough=0.9)
    mat('duvet', tex=7, col=srgb(244, 244, 242), col2=srgb(150, 176, 204), p=(0, 0.08), rough=0.95)
    mat('throw', tex=5, col=srgb(*BUTTER), p=(0, 0.012), rough=0.95)
    for m_, c_ in (('roll_s', SAGE), ('roll_b', DUSTY), ('roll_y', BUTTER), ('roll_w', (240, 238, 232))):
        mat(m_, tex=5, col=srgb(*c_), p=(0, 0.012), rough=0.95)
    mat('pillow', col=srgb(246, 246, 244), rough=0.9)
    mat('rug', tex=7, col=srgb(*DUSTY), col2=srgb(180, 198, 218), p=(0, 0.22), rough=0.95)
    mat('lounger', col=srgb(244, 244, 242), rough=0.8)
    mat('lounger_f', col=srgb(200, 204, 208), rough=0.4, f0=0.1, glossy=True)
    mat('lamp_base', col=srgb(236, 232, 224), rough=0.4, f0=0.04, glossy=True)
    mat('shade_off', col=srgb(246, 242, 232), rough=0.9)
    mat('shade_on', col=srgb(255, 246, 228), emis=(2.6, 2.4, 2.1))
    mat('led', col=srgb(255, 250, 240), emis=(3.0, 2.9, 2.7))
    mat('dust', col=srgb(216, 204, 184), rough=0.95)
    mat('leaf', col=srgb(64, 114, 50), rough=0.7)
    mat('hedge', col=srgb(70, 120, 58), rough=0.8)
    mat('sky', col=(0, 0, 0), emis=(0.78, 0.86, 0.98))
    mat('dark', col=srgb(90, 92, 96), rough=0.6)
    mat('hand_skin', col=srgb(226, 186, 158), rough=0.5)
    mat('cuff', col=srgb(*SAGE), rough=0.85)
    mat('game_w', col=srgb(246, 244, 238), rough=0.5)
    mat('fence', tex=2, col=srgb(214, 196, 168), p=(2, 2.0), rough=0.8)


def kit_looks():
    if ph is None or not KIT:
        return
    ph.texture('grass', 'grass_ground', tile=2.2, tint=srgb(122, 180, 88), tint_amount=0.62, detail=0.75, rough=0.95)
    ph.texture('topsoil', 'brown_mud_dry', tile=1.4, tint=srgb(200, 180, 150), tint_amount=0.92, detail=0.3, rough=0.95)
    ph.texture('clay', 'excavated_soil_wall', tile=2.4, tint=srgb(218, 214, 204), tint_amount=0.95, detail=0.18, rough=0.95)
    ph.texture('sand', 'excavated_soil_wall', tile=1.8, tint=srgb(230, 228, 220), tint_amount=0.95, detail=0.16, rough=0.95)
    ph.texture('dirt_in', 'excavated_soil_wall', tile=2.0, tint=srgb(214, 212, 206), tint_amount=0.95, detail=0.22, rough=0.95)
    ph.texture('gravel', 'sandy_gravel', tile=1.1, tint=srgb(222, 216, 204), tint_amount=0.9, detail=0.5)
    ph.texture('concrete', 'concrete_floor_02', tile=1.2, tint=srgb(224, 224, 220), tint_amount=0.92, detail=0.5, normal=0.8)
    ph.texture('conc_cut', 'concrete_floor_02', tile=0.9, tint=srgb(210, 212, 210), tint_amount=0.92, detail=0.6, normal=0.8)
    for m in ('wall_in', 'ceil_in', 'tun_in'):
        ph.texture(m, 'white_plaster_02', tile=1.6, tint=srgb(246, 246, 246), tint_amount=0.95, detail=0.18, normal=0.35)
    ph.texture('wall_w', 'white_plaster_02', tile=2.0, tint=srgb(244, 244, 242), tint_amount=0.95, detail=0.18)
    ph.texture('oakfloor', 'laminate_floor_02', rot=90, tint=srgb(228, 206, 174), tint_amount=0.75, rough=0.85)
    oak = srgb(228, 204, 170)
    for i, ax in enumerate('xyz'):
        ph.texture(f'oak_{ax}', 'oak_veneer_01', tile=0.9, tint=oak, tint_amount=0.85, grain=i, rough=0.8, normal=0.6)
    ph.texture('tread', 'oak_veneer_01', tile=0.9, tint=oak, tint_amount=0.85, grain=1, rough=0.8, normal=0.6)
    ph.texture('shed_w', 'oak_veneer_01', tile=1.2, tint=srgb(226, 208, 178), tint_amount=0.85, grain=2, rough=0.85, normal=0.6)
    ph.texture('fence', 'oak_veneer_01', tile=1.2, tint=srgb(214, 196, 168), tint_amount=0.85, grain=2, rough=0.85)
    ph.texture('coping', 'white_sandstone_blocks_02', tile=1.0, tint=srgb(236, 232, 224), tint_amount=0.9, detail=0.4)
    ph.texture('pave', 'white_sandstone_blocks_02', tile=1.2, tint=srgb(230, 226, 218), tint_amount=0.9, detail=0.45)
    ph.texture('int_floor', 'wood_floor_deck', tile=1.6, rot=90, tint=srgb(214, 190, 158), tint_amount=0.75, detail=0.5)
    ph.texture('sofa', 'rough_linen', tile=0.3, tint=srgb(232, 230, 224), tint_amount=0.9, detail=0.5)
    ph.texture('cush_b', 'rough_linen', tile=0.3, tint=srgb(*DUSTY), tint_amount=0.9, detail=0.5)
    ph.texture('cush_s', 'rough_linen', tile=0.3, tint=srgb(*SAGE), tint_amount=0.9, detail=0.5)
    ph.texture('mattress', 'cotton_jersey', tile=0.3, tint=srgb(244, 244, 242), tint_amount=0.9, detail=0.5)
    ph.texture('pillow', 'cotton_jersey', tile=0.3, tint=srgb(246, 246, 244), tint_amount=0.9, detail=0.5)
    ph.texture('throw', 'knitted_fleece', tile=0.25, tint=srgb(*BUTTER), tint_amount=0.9, detail=0.6)
    for m_, c_ in (('roll_s', SAGE), ('roll_b', DUSTY), ('roll_y', BUTTER), ('roll_w', (240, 238, 232))):
        ph.texture(m_, 'knitted_fleece', tile=0.22, tint=srgb(*c_), tint_amount=0.9, detail=0.6)
        ph.shade(m_, sheen=0.25)
    ph.texture('lounger', 'rough_linen', tile=0.4, tint=srgb(244, 244, 242), tint_amount=0.9, detail=0.5)
    ph.texture('stone_top', 'marble_01', tile=0.8, tint=srgb(242, 242, 240), tint_amount=0.6, rough=0.4, detail=0.6)
    for m in ('sofa', 'cush_b', 'cush_s', 'mattress', 'pillow', 'throw', 'duvet', 'rug', 'lounger'):
        ph.shade(m, sheen=0.25)


# ------------------------------------------------------------------------------------------- the section face (cells)
PIT_TOP = (-3.9, 3.9, -1.95)                       # the pool part of the pit: x range, bottom
PIT_LOW = (-3.2, 3.2, PIT_Z)                       # the box part
PIT_Y1 = 4.6


def in_pit(x, z):
    return (PIT_TOP[0] <= x <= PIT_TOP[1] and z >= PIT_TOP[2]) or (PIT_LOW[0] <= x <= PIT_LOW[1] and z >= PIT_LOW[2])


def tun_env(x, z):
    """0 outside, 1 the tunnel's structure (concrete shell), 2 inside the tunnel."""
    if x < PIT_LOW[1] or x > ST_X1 + 0.3:
        return 0
    f = tun_floor(x) if x <= ST_X1 else 0.0
    c = tun_ceil(x)
    if x > ST_X1:                                  # the landing under the shed
        if f - 0.22 <= z:
            return 2 if z >= f else 1
        return 0
    top = 0.5 if c is None else c + 0.16
    if f - 0.22 <= z <= top:
        if z >= f and (c is None or z <= c):
            return 2
        return 1
    return 0


def build_section():
    dx = 0.05
    xs = np.arange(BX0, BX1 + 1e-9, dx)
    zs = np.arange(BZ, 0.0 + 1e-9, dx)
    for j in range(len(zs) - 1):
        z0, z1 = zs[j], zs[j + 1]
        zc = 0.5 * (z0 + z1)
        run = None
        for i in range(len(xs)):
            if i < len(xs) - 1:
                xc = 0.5 * (xs[i] + xs[i + 1])
                if in_pit(xc, zc):
                    key = None
                else:
                    e = tun_env(xc, zc)
                    if e == 0:
                        key = ('sec', layer_of(zc))
                    elif e == 1:
                        key = ('sec_tun0', layer_of(zc))   # soil until the stair goes in, then the concrete shell
                    else:
                        key = ('sec_tun0', layer_of(zc))
            else:
                key = '__end'
            if run is not None and key != run[0]:
                k0, xa = run
                if k0 is not None:
                    add(k0[0], quad((xa, 0.0, z0), (xs[i], 0.0, z0), (xs[i], 0.0, z1), (xa, 0.0, z1), (0, -1, 0)), k0[1])
                run = None
            if run is None and key != '__end':
                run = (key, xs[i])
    # the tunnel's concrete shell in section (shown once the stair is in)
    for j in range(len(zs) - 1):
        z0, z1 = zs[j], zs[j + 1]
        zc = 0.5 * (z0 + z1)
        run = None
        for i in range(len(xs)):
            key = None
            if i < len(xs) - 1:
                xc = 0.5 * (xs[i] + xs[i + 1])
                e_ = tun_env(xc, zc) if not in_pit(xc, zc) else 0
                if e_ == 1 or (e_ == 2 and ST_X0 <= xc <= ST_X1 and zc < stair_z(xc) - 0.035):
                    key = 'tun_cut'
            else:
                key = '__end'
            if run is not None and key != run[0]:
                k0, xa = run
                if k0 is not None:
                    add('tun_cut', quad((xa, -0.003, z0), (xs[i], -0.003, z0), (xs[i], -0.003, z1), (xa, -0.003, z1), (0, -1, 0)), os.environ.get('PH_TC', 'concrete'))
                run = None
            if run is None and key not in (None, '__end'):
                run = (key, xs[i])
    # the block's other faces
    bz = lambda x: np.full_like(x, BZ)
    top = lambda x: np.zeros_like(x)
    ys = np.linspace(0.0, BY1, 14)
    band_face_x(ys, bz, top, BX1, (1, 0, 0), 'blk')
    band_face_x(ys, bz, top, BX0, (-1, 0, 0), 'blk')
    band_face(np.linspace(BX0, BX1, 21), bz, top, BY1, (0, 1, 0), 'blk')
    add('base', quad((-90, -90, BZ - 0.02), (90, -90, BZ - 0.02), (90, 90, BZ - 0.02), (-90, 90, BZ - 0.02), (0, 0, 1)), 'base')
    # the pit's dug faces (seen while it is empty)
    x0, x1, zt = PIT_TOP
    add('pitw', quad((x0, PIT_Y1, zt), (x1, PIT_Y1, zt), (x1, PIT_Y1, 0), (x0, PIT_Y1, 0), (0, -1, 0)), 'dirt_in')
    for x, n in ((x0, (1, 0, 0)), (x1, (-1, 0, 0))):
        add('pitw', quad((x, 0, zt), (x, PIT_Y1, zt), (x, PIT_Y1, 0), (x, 0, 0), n), 'dirt_in')
    a0, a1, zb = PIT_LOW
    add('pitw', quad((a0, PIT_Y1, zb), (a1, PIT_Y1, zb), (a1, PIT_Y1, zt), (a0, PIT_Y1, zt), (0, -1, 0)), 'dirt_in')
    for x, n in ((a0, (1, 0, 0)), (a1, (-1, 0, 0))):
        add('pitw', quad((x, 0, zb), (x, PIT_Y1, zb), (x, PIT_Y1, zt), (x, 0, zt), n), 'dirt_in')
    for (xa, xb) in ((x0, a0), (a1, x1)):                           # the ledges where the pit narrows
        add('pitw', quad((xa, 0, zt), (xb, 0, zt), (xb, PIT_Y1, zt), (xa, PIT_Y1, zt), (0, 0, 1)), 'dirt_in')
    add('pitw', quad((a0, 0, zb), (a1, 0, zb), (a1, PIT_Y1, zb), (a0, PIT_Y1, zb), (0, 0, 1)), 'dirt_in')


def build_lawn():
    """The lawn (z = 0) minus the pit, the patio and the pool surround."""
    holes = [(PIT_TOP[0], PIT_TOP[1], 0.0, PIT_Y1), (PATIO[0], PATIO[1], PATIO[2], PATIO[3]), (HOUSE[0], HOUSE[1], HOUSE[2], HOUSE[3])]
    rects = [(BX0, BX1, 0.0, BY1)]
    for h in holes:
        nr = []
        for r in rects:
            nr += rect_minus(r, h)
        rects = nr
    for (x0, x1, y0, y1) in rects:
        add('lawn', quad((x0, y0, 0.0), (x1, y0, 0.0), (x1, y1, 0.0), (x0, y1, 0.0), (0, 0, 1)), 'grass')


def rect_minus(r, s):
    x0, x1, y0, y1 = r
    a0, a1, b0, b1 = s
    if a1 <= x0 or a0 >= x1 or b1 <= y0 or b0 >= y1:
        return [r]
    out = []
    if a0 > x0:
        out.append((x0, a0, y0, y1))
    if a1 < x1:
        out.append((a1, x1, y0, y1))
    mx0, mx1 = max(x0, a0), min(x1, a1)
    if b0 > y0:
        out.append((mx0, mx1, y0, b0))
    if b1 < y1:
        out.append((mx0, mx1, b1, y1))
    return out


def build_front():
    """The soil and walls south of the section plane (shown in whole-garden and interior shots)."""
    nm = 'front'
    FRONT.add(nm)
    y0, y1 = BY0F, -PWT
    for (xa, xb) in ((BX0, BX1),):
        soil_box(nm, xa, y0, BZ, xb, y1, 0.0)
    # the strip y -0.3..0: soil beside the structures
    soil_box(nm, BX0, y1, BZ, PIT_TOP[0], 0.0, 0.0)
    soil_box(nm, PIT_TOP[1], y1, BZ, BX1, 0.0, 0.0)
    soil_box(nm, PIT_TOP[0], y1, BZ, -RX1 - WT, 0.0, PIT_TOP[2])
    soil_box(nm, RX1 + WT, y1, BZ, PIT_TOP[1], 0.0, PIT_TOP[2])
    soil_box(nm, -RX1 - WT, y1, BZ, RX1 + WT, 0.0, PIT_Z)


# ------------------------------------------------------------------------------------------- the dig
DIG_Z = [0.0, TOPSOIL, -1.0, -1.95, -2.95, -3.95, PIT_Z]
DIG = []                        # (name, layer k, chunk j, centre)
GAP = 0.004


def build_dig():
    for k in range(len(DIG_Z) - 1):
        zt, zb = DIG_Z[k] - (GAP if k else 0.0), DIG_Z[k + 1]
        xa_, xb_ = (PIT_TOP[0], PIT_TOP[1]) if zb >= PIT_TOP[2] - 1e-6 else (PIT_LOW[0], PIT_LOW[1])
        xs = np.linspace(xa_, xb_, 9)
        for j in range(8):
            nm = f'dig{k}_{j}'
            xa = xs[j] + (GAP if j > 0 else 0.0); xb = xs[j + 1] - (GAP if j < 7 else 0.0)
            soil_box(nm, xa, 0.0, zb, xb, PIT_Y1 - 0.004, zt)
            DIG.append((nm, k, j, np.array([0.5 * (xa + xb), PIT_Y1 / 2, 0.5 * (zt + zb)])))


def build_ghost():
    """A ghosted normal pool (pale blue, 1.9 m deep) and a second one under it: twice the depth."""
    for k, (za, zb) in enumerate(((-1.95, 0.0), (PIT_Z, -1.95))):
        nm = f'ghost{k}'
        x0, x1, y0, y1 = PIT_TOP[0] + 0.05, PIT_TOP[1] - 0.05, 0.02, PIT_Y1 - 0.05
        if k == 1:
            x0, x1 = PIT_LOW[0] + 0.05, PIT_LOW[1] - 0.05
        zb_ = zb - 0.03
        add(nm, quad((x0, y1, za + 0.03), (x1, y1, za + 0.03), (x1, y1, zb_), (x0, y1, zb_), (0, -1, 0)), 'ghost')
        add(nm, quad((x0, y0, za + 0.03), (x1, y0, za + 0.03), (x1, y1, za + 0.03), (x0, y1, za + 0.03), (0, 0, 1)), 'ghost')
        for x, n in ((x0, (1, 0, 0)), (x1, (-1, 0, 0))):
            add(nm, quad((x, y0, za + 0.03), (x, y1, za + 0.03), (x, y1, zb_), (x, y0, zb_), n), 'ghost')
        E = [((x0, y0, za + 0.03), (x1, y0, za + 0.03)), ((x0, y1, za + 0.03), (x1, y1, za + 0.03)),
             ((x0, y0, zb_), (x1, y0, zb_)), ((x0, y1, zb_), (x1, y1, zb_)),
             ((x0, y0, za + 0.03), (x0, y0, zb_)), ((x1, y0, za + 0.03), (x1, y0, zb_)),
             ((x0, y1, za + 0.03), (x0, y1, zb_)), ((x1, y1, za + 0.03), (x1, y1, zb_)),
             ((x0, y0, za + 0.03), (x0, y1, za + 0.03)), ((x1, y0, za + 0.03), (x1, y1, za + 0.03))]
        for a, b in E:
            add(nm + 'e', tube([a, b], 0.055, 8), 'ghost_e')


# ------------------------------------------------------------------------------------------- the concrete box
BOX_X0, BOX_X1, BOX_Y0, BOX_Y1 = RX0 - WT, RX1 + WT, RY0 - WT, RY1 + WT
WALL_STAGES = 3


def rebar_grid(inst, pts0, pts1, nu, nv, r=0.020):
    """Bars on the plane spanned by corner points: a grid of nu x nv bars."""
    p00, p10, p01 = (np.array(p, float) for p in (pts0[0], pts0[1], pts1))
    eu, ev = p10 - p00, p01 - p00
    for i in range(nu + 1):
        a = p00 + eu * (i / nu)
        add(inst, tube([tuple(a), tuple(a + ev)], r, 6), 'rebar')
    for j in range(nv + 1):
        a = p00 + ev * (j / nv)
        add(inst, tube([tuple(a), tuple(a + eu)], r, 6), 'rebar')


def build_box():
    # floor slab (front part separate)
    fbx('floor', BOX_X0, BOX_Y0, FSZ, BOX_X1, BOX_Y1, FZ, 'concrete')
    bx('gbed', PIT_LOW[0], 0.0, PIT_Z, PIT_LOW[1], PIT_Y1 - 0.005, FSZ, 'gravel')
    # walls in stages (height fractions): west, east (with the corridor doorway), north, south (front)
    zs = np.linspace(FZ, CZ, WALL_STAGES + 1)
    for s in range(WALL_STAGES):
        za, zb = zs[s], zs[s + 1]
        nm = f'bw{s}'
        fbx(nm, BOX_X0, BOX_Y0, za, RX0, BOX_Y1, zb, 'concrete')                      # west
        # east, with a doorway at y 0..TUN_Y1, z FZ..FZ + 2.15
        dz = FZ + 2.15
        if za < dz:
            bx(nm, RX1, TUN_Y1, za, BOX_X1, BOX_Y1, zb, 'concrete')
            if zb > dz:
                bx(nm, RX1, 0.0, dz, BOX_X1, TUN_Y1, zb, 'concrete')
        else:
            bx(nm, RX1, 0.0, za, BOX_X1, BOX_Y1, zb, 'concrete')
        bx(nm + '_f', RX1, BOX_Y0, za, BOX_X1, 0.0, zb, 'concrete'); FRONT.add(nm + '_f')
        bx(nm, RX0, RY1, za, RX1, BOX_Y1, zb, 'concrete')                              # north
        bx(nm + '_f', RX0, BOX_Y0, za, RX1, RY0, zb, 'concrete')                       # south (front)
    # the room's interior finishes (white plaster, oak floor), shown once the box is whole
    e = 0.004
    add('rin', quad((RX0 + e, RY0, FZ + 0.005), (RX1 - e, RY0, FZ + 0.005), (RX1 - e, RY1 - e, FZ + 0.005), (RX0 + e, RY1 - e, FZ + 0.005), (0, 0, 1)), 'oakfloor')
    add('rin', quad((RX0 + e, RY1 - e, FZ), (RX1 - e, RY1 - e, FZ), (RX1 - e, RY1 - e, CZ), (RX0 + e, RY1 - e, CZ), (0, -1, 0)), 'wall_in')
    add('rin', quad((RX0 + e, RY0, FZ), (RX0 + e, RY1, FZ), (RX0 + e, RY1, CZ), (RX0 + e, RY0, CZ), (1, 0, 0)), 'wall_in')
    dz = FZ + 2.15
    add('rin', quad((RX1 - e, TUN_Y1, FZ), (RX1 - e, RY1, FZ), (RX1 - e, RY1, CZ), (RX1 - e, TUN_Y1, CZ), (-1, 0, 0)), 'wall_in')
    add('rin', quad((RX1 - e, RY0, dz), (RX1 - e, TUN_Y1, dz), (RX1 - e, TUN_Y1, CZ), (RX1 - e, RY0, CZ), (-1, 0, 0)), 'wall_in')
    add('rin_f', quad((RX0, RY0 + e, FZ), (RX1, RY0 + e, FZ), (RX1, RY0 + e, CZ), (RX0, RY0 + e, CZ), (0, 1, 0)), 'wall_in'); FRONT.add('rin_f')
    add('rin', rect_ring(WIN[0], WIN[1], HOLE_R + 0.09, RX0, RY0, RX1, RY1, CZ - e, (0, 0, -1)), 'ceil_in')
    # steel cage inside the walls (glows in x-ray)
    y_w, x_w = (RY1 + BOX_Y1) / 2, None
    rebar_grid('bcage', ((BOX_X0 + 0.08, y_w, FZ), (BOX_X1 - 0.08, y_w, FZ)), (BOX_X0 + 0.08, y_w, CZ), 14, 6)
    for xw in ((BOX_X0 + RX0) / 2, (RX1 + BOX_X1) / 2):
        rebar_grid('bcage', ((xw, 0.0, FZ), (xw, BOX_Y1 - 0.08, FZ)), (xw, 0.0, CZ), 10, 6)
    rebar_grid('bcage', ((BOX_X0 + 0.08, 0.05, FSZ + 0.15), (BOX_X1 - 0.08, 0.05, FSZ + 0.15)), (BOX_X0 + 0.08, BOX_Y1 - 0.08, FSZ + 0.15), 22, 16, r=0.010)
    # the roof slab (the pool floor above the room) with the round hole
    slab_with_hole('roof', BOX_X0, 0.0, BOX_X1, BOX_Y1, CZ, PFZ, WIN[0], WIN[1], HOLE_R, 'concrete')
    bx('roof_f', BOX_X0, BOX_Y0, CZ, BOX_X1, 0.0, PFZ, 'concrete'); FRONT.add('roof_f')
    # the section cut faces of the box (slightly darker concrete)
    # the backfill in the pit margins (around the box, under the pool slab), minus the corridor
    bx('bfill', PIT_LOW[0], 0.0, FSZ, BOX_X0, PIT_Y1 - 0.005, PIT_TOP[2], 'sand')
    bx('bfill', BOX_X1, TUN_Y1 + 0.15, FSZ, PIT_LOW[1], PIT_Y1 - 0.005, PIT_TOP[2], 'sand')
    bx('bfill', BOX_X1, 0.0, FSZ, PIT_LOW[1], TUN_Y1 + 0.15, FZ - 0.2, 'sand')
    bx('bfill', BOX_X1, 0.0, FZ + 2.35, PIT_LOW[1], TUN_Y1 + 0.15, PIT_TOP[2], 'sand')
    bx('bfill_c', BOX_X1, 0.0, FZ - 0.2, PIT_LOW[1], TUN_Y1 + 0.15, FZ + 2.35, 'sand')
    bx('bfill', PIT_LOW[0], BOX_Y1, FSZ, PIT_LOW[1], PIT_Y1 - 0.005, PIT_TOP[2], 'sand')


# ------------------------------------------------------------------------------------------- the pool shell
TILE_PANELS = []                # (name, key position for the wave)


def build_pool():
    z0, z1 = PIT_TOP[2], PFZ
    # the pool floor beyond the box, and the walls
    bx('pslab', PIT_TOP[0], 0.0, z0, BOX_X0, PIT_Y1, z1, 'concrete')
    bx('pslab', BOX_X1, 0.0, z0, PIT_TOP[1], PIT_Y1, z1, 'concrete')
    bx('pslab', BOX_X0, BOX_Y1, z0, BOX_X1, PIT_Y1, z1, 'concrete')
    bx('pslab_f', PIT_TOP[0], -PWT, z0, BOX_X0, 0.0, z1, 'concrete'); bx('pslab_f', BOX_X1, -PWT, z0, PIT_TOP[1], 0.0, z1, 'concrete')
    FRONT.add('pslab_f')
    for s, (za, zb) in enumerate(((PFZ, -0.80), (-0.80, 0.0))):
        nm = f'pw{s}'
        bx(nm, PIT_TOP[0], 0.0, za, PX0, PIT_Y1, zb, 'concrete')
        bx(nm, PX1, 0.0, za, PIT_TOP[1], PIT_Y1, zb, 'concrete')
        bx(nm, PX0, PY1, za, PX1, PIT_Y1, zb, 'concrete')
        bx(nm + '_f', PIT_TOP[0], -PWT, za, PIT_TOP[1], 0.0, zb, 'concrete'); FRONT.add(nm + '_f')
    # the pool cage
    yw = (PY1 + PIT_Y1) / 2
    rebar_grid('pcage', ((PIT_TOP[0] + 0.08, yw, PFZ), (PIT_TOP[1] - 0.08, yw, PFZ)), (PIT_TOP[0] + 0.08, yw, -0.05), 30, 6)
    for xw in ((PIT_TOP[0] + PX0) / 2, (PX1 + PIT_TOP[1]) / 2):
        rebar_grid('pcage', ((xw, 0.0, PFZ), (xw, PIT_Y1 - 0.08, PFZ)), (xw, 0.0, -0.05), 18, 6)
    rebar_grid('pcage', ((PIT_TOP[0] + 0.08, 0.05, PFZ - 0.12), (PIT_TOP[1] - 0.08, 0.05, PFZ - 0.12)), (PIT_TOP[0] + 0.08, PIT_Y1 - 0.08, PFZ - 0.12), 30, 18, r=0.010)
    # tiles: floor cells (around the window flange) and wall panels, in a wave along x
    t = 0.012
    cw = 0.05
    nx = int(round((PX1 - PX0) / 0.9))
    for k in range(nx):
        xa, xb = PX0 + k * 0.9, PX0 + (k + 1) * 0.9
        nm = f'tl{k}'
        xs = np.arange(xa, xb - 1e-9, cw)
        ys_ = np.arange(PY0 + 0.012, PY1 - 1e-9, cw)
        for yv in ys_:
            run = None
            for xv in list(xs) + [None]:
                ok = False
                if xv is not None:
                    cx_, cy_ = xv + cw / 2, yv + cw / 2
                    ok = math.hypot(cx_ - WIN[0], cy_ - WIN[1]) > FLANGE_R - 0.06
                if ok and run is None:
                    run = xv
                if (not ok) and run is not None:
                    xe = xv if xv is not None else xb
                    y2 = min(yv + cw, PY1)
                    add(nm, quad((run, yv, PFZ + t), (xe, yv, PFZ + t), (xe, y2, PFZ + t), (run, y2, PFZ + t), (0, 0, 1)), 'tile')
                    run = None
        add(nm, quad((xa, PY1 - t, PFZ), (xb, PY1 - t, PFZ), (xb, PY1 - t, -0.15), (xa, PY1 - t, -0.15), (0, -1, 0)), 'tile')
        add(nm, quad((xa, PY1 - t, -0.15), (xb, PY1 - t, -0.15), (xb, PY1 - t, -0.002), (xa, PY1 - t, -0.002), (0, -1, 0)), 'tile_line')
        add(nm + '_f', quad((xa, PY0 + t, PFZ), (xb, PY0 + t, PFZ), (xb, PY0 + t, -0.002), (xa, PY0 + t, -0.002), (0, 1, 0)), 'tile')
        FRONT.add(nm + '_f')
        TILE_PANELS.append((nm, 0.5 * (xa + xb)))
    for x, n, nm in ((PX0 + t, (1, 0, 0), 'tlw'), (PX1 - t, (-1, 0, 0), 'tle')):
        add(nm, quad((x, PY0, PFZ), (x, PY1, PFZ), (x, PY1, -0.15), (x, PY0, -0.15), n), 'tile')
        add(nm, quad((x, PY0, -0.15), (x, PY1, -0.15), (x, PY1, -0.002), (x, PY0, -0.002), n), 'tile_line')
    TILE_PANELS.insert(0, ('tlw', PX0 - 0.2))
    TILE_PANELS.append(('tle', PX1 + 0.2))
    # coping stones around the pool, and the pool surround (pale stone)
    for (xa, xb, ya, yb) in ((PIT_TOP[0] - 0.5, PIT_TOP[1] + 0.5, PY1, PIT_Y1 + 0.5), (PIT_TOP[0] - 0.5, PX0, 0.0, PY1), (PX1, PIT_TOP[1] + 0.5, 0.0, PY1)):
        bx('coping', xa, ya, 0.0, xb, yb, 0.05, 'coping')
    bx('coping_f', PIT_TOP[0] - 0.5, -0.8, 0.0, PIT_TOP[1] + 0.5, 0.0, 0.05, 'coping'); FRONT.add('coping_f')
    # the water: surface and its section face ("aquarium")
    add('wtop', quad((PX0 + 0.013, 0.013, 0.0), (PX1 - 0.013, 0.013, 0.0), (PX1 - 0.013, PY1 - 0.013, 0.0), (PX0 + 0.013, PY1 - 0.013, 0.0), (0, 0, 1)), 'water')
    add('wsec', quad((PX0 + 0.013, 0.02, 0.0), (PX1 - 0.013, 0.02, 0.0), (PX1 - 0.013, 0.02, 1.0), (PX0 + 0.013, 0.02, 1.0), (0, -1, 0)), 'wsec')


# ------------------------------------------------------------------------------------------- the window
def build_window():
    cx, cy = WIN
    # steel ring lining the hole, a flange on the pool floor, a trim ring on the ceiling
    add('ring', lathe([(HOLE_R, CZ - 0.02), (HOLE_R, PFZ + 0.03)], 72, (cx, cy)), 'steel')
    P, N = lathe([(HOLE_R - 0.045, PFZ + 0.03), (HOLE_R - 0.045, CZ + 0.02)], 72, (cx, cy))
    add('ring', (P, N), 'steel')
    add('ring', lathe([(HOLE_R - 0.045, PFZ + 0.032), (FLANGE_R, PFZ + 0.032), (FLANGE_R, PFZ + 0.013)], 72, (cx, cy)), 'steel')
    add('ring', lathe([(HOLE_R + 0.035, CZ - 0.012), (HOLE_R - 0.045, CZ - 0.012), (HOLE_R - 0.045, CZ + 0.02)], 72, (cx, cy)), 'steel')
    # the dome: a thick spherical cap, split in a north and a south half (the south half hides in the x-ray cut)
    ro, ri = DOME_RS, DOME_RS - DOME_T
    zb = PFZ + 0.034
    th_o = math.acos((zb - DOME_CZ) / ro)
    th_i = math.acos(min(1.0, (zb - DOME_CZ) / ri))
    for half, (a0, a1) in (('dome_n', (0.0, math.pi)), ('dome_s', (math.pi, 2 * math.pi))):
        nu, nv = 40, 18
        for r_, thm, sgn in ((ro, th_o, 1), (ri, th_i, -1)):
            V = np.zeros((nu, nv, 3)); Nn = np.zeros_like(V)
            for i, a in enumerate(np.linspace(a0, a1, nu)):
                for j, th in enumerate(np.linspace(1e-3, thm, nv)):
                    d = np.array([math.sin(th) * math.cos(a), math.sin(th) * math.sin(a), math.cos(th)])
                    V[i, j] = (cx, cy, DOME_CZ) + r_ * d
                    Nn[i, j] = d * sgn
            P, N = grid_tris(V, Nn)
            fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
            flip = (fn * N.mean(1)).sum(1) < 0
            P[flip] = P[flip][:, [0, 2, 1]]; N[flip] = N[flip][:, [0, 2, 1]]
            add(half, (P, N), 'acrylic')
        # the base rim (vertical band from the outer to the inner edge)
        ro_b = ro * math.sin(th_o); ri_b = ri * math.sin(th_i)
        angs = np.linspace(a0, a1, nu)
        V = np.zeros((nu, 2, 3))
        for i, a in enumerate(angs):
            V[i, 0] = (cx + ri_b * math.cos(a), cy + ri_b * math.sin(a), zb)
            V[i, 1] = (cx + ro_b * math.cos(a), cy + ro_b * math.sin(a), zb)
        add(half, oriented(gtri(V), (0, 0, -1)), 'acrylic')
        # the cut face (at y = cy), shown from the south when the south half is hidden
        if half == 'dome_n':
            prof_o = [(ro * math.sin(th), DOME_CZ + ro * math.cos(th)) for th in np.linspace(0, th_o, 16)]
            prof_i = [(ri * math.sin(th), DOME_CZ + ri * math.cos(th)) for th in np.linspace(0, th_i, 16)]
            for sx in (-1, 1):
                V = np.zeros((16, 2, 3))
                for k in range(16):
                    V[k, 0] = (cx + sx * prof_i[k][0], cy - 0.001, prof_i[k][1])
                    V[k, 1] = (cx + sx * prof_o[k][0], cy - 0.001, prof_o[k][1])
                add('dome_cut', oriented(gtri(V), (0, -1, 0)), 'acr_cut')
                pts = [(cx + sx * p[0], cy - 0.004, p[1]) for p in prof_o]
                add('dome_out', tube(pts, 0.014, 6), 'acr_edge')
                pts = [(cx + sx * p[0], cy - 0.004, p[1]) for p in prof_i]
                add('dome_out', tube(pts, 0.014, 6), 'acr_edge')
                add('dome_out', tube([(cx + sx * ri_b, cy - 0.004, zb), (cx + sx * ro_b, cy - 0.004, zb)], 0.014, 6), 'acr_edge')


def build_hand():
    """A relaxed hand and wrist (skin) with a sage cuff, palm towards the camera (south), fingers up: the scale cue."""
    nm = 'hand'
    W_, L_ = 0.086, 0.10                             # palm width, palm length
    add(nm, rbox((0, 0, L_ / 2), (W_, 0.028, L_), 0.012, 4), 'hand_skin')
    for k, (dx, fl) in enumerate(((-0.031, 0.072), (-0.010, 0.082), (0.011, 0.078), (0.031, 0.062))):
        pts = [(dx, 0.001, L_ - 0.005), (dx * 1.05, 0.004, L_ + fl * 0.45), (dx * 1.08, 0.008, L_ + fl)]
        add(nm, tube(pts, [0.0095, 0.0088, 0.0078], 10), 'hand_skin')
        add(nm, ellipsoid((dx * 1.08, 0.008, L_ + fl), (0.0078, 0.0078, 0.008), 8), 'hand_skin')
    add(nm, tube([(-0.042, 0.002, 0.030), (-0.060, 0.010, 0.062), (-0.068, 0.016, 0.088)], [0.012, 0.0105, 0.009], 10), 'hand_skin')
    add(nm, ellipsoid((-0.068, 0.016, 0.088), (0.009, 0.009, 0.009), 8), 'hand_skin')
    add(nm, tube([(0, 0.002, 0.0), (0, 0.006, -0.30)], [0.030, 0.036], 16), 'hand_skin')
    add(nm, tube([(0, 0.006, -0.08), (0, 0.008, -0.40)], [0.044, 0.048], 16), 'cuff')


# ------------------------------------------------------------------------------------------- the stair and the shed
def build_stair():
    # steps (concrete with an oak tread), cut at y = 0
    for k in range(N_STEP):
        xa, xb = ST_X0 + k * TREAD, ST_X0 + (k + 1) * TREAD
        zt = FZ + (k + 1) * RISE
        nm = f'step{k}'
        bx(nm, xa, 0.006, tun_floor(xa) - 0.22, xb, TUN_Y1, zt - 0.032, 'concrete')
        bx(nm, xa - 0.01, 0.0, zt - 0.03, xb, TUN_Y1, zt, 'tread')
    # a sloped concrete band in the section face under the steps (closes the stepped underside)
    add('tun', quad((ST_X0, -0.004, FZ - 0.30), (ST_X1, -0.004, -0.30), (ST_X1, -0.004, -0.02), (ST_X0, -0.004, FZ - 0.02), (0, -1, 0)), 'concrete')
    # corridor floor (oak) and the landing under the shed
    bx('tun', COR_X0 - 0.02, 0.0, FZ - 0.20, ST_X0, TUN_Y1, FZ - 0.002, 'concrete')
    add('tun', quad((COR_X0 - 0.02, 0.0, FZ + 0.002), (ST_X0, 0.0, FZ + 0.002), (ST_X0, TUN_Y1, FZ + 0.002), (COR_X0 - 0.02, TUN_Y1, FZ + 0.002), (0, 0, 1)), 'oakfloor')
    bx('tun', ST_X1, 0.0, -0.20, SHED[1] - 0.08, TUN_Y1, -0.03, 'concrete')
    bx('tun', ST_X1, 0.0, -0.03, SHED[1] - 0.08, TUN_Y1, 0.0, 'tread')
    # the north wall (inner face) and the ceiling, as strips along x
    xs = np.linspace(COR_X0 - 0.02, ST_X1, 60)
    fl = np.array([tun_floor(x) - 0.2 for x in xs])
    ce = np.array([(tun_ceil(x) if tun_ceil(x) is not None else 0.0) for x in xs])
    V = np.zeros((len(xs), 2, 3))
    V[:, 0] = np.stack([xs, np.full_like(xs, TUN_Y1), fl], 1); V[:, 1] = np.stack([xs, np.full_like(xs, TUN_Y1), ce], 1)
    add('tun', oriented(gtri(V), (0, -1, 0)), 'tun_in')
    V2 = np.zeros((len(xs), 2, 3))
    V2[:, 0] = np.stack([xs, np.full_like(xs, TUN_Y1), fl], 1); V2[:, 1] = np.stack([xs, np.full_like(xs, TUN_Y1 + 0.15), fl], 1)
    xs_c = xs[xs < SHED[0]]
    if len(xs_c) > 1:
        cc = np.array([tun_ceil(x) for x in xs_c])
        V3 = np.zeros((len(xs_c), 2, 3))
        V3[:, 0] = np.stack([xs_c, np.zeros_like(xs_c), cc], 1); V3[:, 1] = np.stack([xs_c, np.full_like(xs_c, TUN_Y1), cc], 1)
        add('tun', oriented(gtri(V3), (0, 0, -1)), 'tun_in')
        V4 = np.zeros((len(xs_c), 2, 3))
        V4[:, 0] = np.stack([xs_c, np.zeros_like(xs_c), cc + 0.16], 1); V4[:, 1] = np.stack([xs_c, np.full_like(xs_c, TUN_Y1 + 0.15), cc + 0.16], 1)
        add('tun', oriented(gtri(V4), (0, 0, 1)), 'concrete')
        V5 = np.zeros((len(xs_c), 2, 3))                 # the ceiling slab in the section face (closes the seam)
        V5[:, 0] = np.stack([xs_c, np.full_like(xs_c, -0.004), cc - 0.03], 1); V5[:, 1] = np.stack([xs_c, np.full_like(xs_c, -0.004), cc + 0.17], 1)
        add('tun', oriented(gtri(V5), (0, -1, 0)), 'concrete')
    # the handrail on the north wall (oak on steel brackets) and a soft LED strip under it
    rail = [(x, TUN_Y1 - 0.06, tun_floor(x) + 0.92) for x in np.linspace(ST_X0 - 0.5, ST_X1 - 0.1, 14)]
    add('rail', tube(rail, 0.022, 10), 'oak_x')
    for x in np.linspace(ST_X0, ST_X1 - 0.3, 6):
        z = tun_floor(x) + 0.92
        add('rail', tube([(x, TUN_Y1 - 0.06, z - 0.02), (x, TUN_Y1 - 0.004, z - 0.06)], 0.007, 6), 'steel')
    led = [(x, TUN_Y1 - 0.01, tun_floor(x) + 0.35) for x in np.linspace(ST_X0 - 0.5, ST_X1 - 0.2, 14)]
    add('tled', tube(led, 0.012, 6), 'led')
    # the corridor ceiling/lintel over the doorway
    bx('tun', COR_X0, 0.0, FZ + 2.15, ST_X0, TUN_Y1, FZ + 2.35, 'concrete')


def build_shed():
    x0, x1, y0, y1, h = SHED
    nm = 'shed'
    d0, d1 = DOOR_X
    bx(nm, x0, y0, 0.0, x0 + 0.08, y1, h, 'shed_w')
    bx(nm, x1 - 0.08, y0, 0.0, x1, y1, h, 'shed_w')
    bx(nm, x0 + 0.08, y1 - 0.08, 0.0, x1 - 0.08, y1, h, 'shed_w')
    bx(nm, x0 + 0.08, y0, 0.0, d0, y0 + 0.08, h, 'shed_w')
    bx(nm, d1, y0, 0.0, x1 - 0.08, y0 + 0.08, h, 'shed_w')
    bx(nm, d0, y0, 2.02, d1, y0 + 0.08, h, 'shed_w')
    bx(nm, x0 - 0.12, y0 - 0.16, h, x1 + 0.12, y1 + 0.16, h + 0.10, 'shed_roof')
    bx(nm, x0 + 0.08, TUN_Y1 + 0.02, 0.0, x1 - 0.08, y1 - 0.08, 0.03, 'tread')
    # a small window on the west face with a soft inside
    add(nm, quad((x0 - 0.004, 0.9, 1.2), (x0 - 0.004, 1.7, 1.2), (x0 - 0.004, 1.7, 1.8), (x0 - 0.004, 0.9, 1.8), (-1, 0, 0)), 'glass')
    # the door (hinged at its west edge, opens inward)
    add('door', box(d0 + 0.005, y0 + 0.01, 0.01, d1 - 0.005, y0 + 0.055, 2.0), 'door_b')
    add('door', tube([(d1 - 0.10, y0 + 0.005, 1.02), (d1 - 0.10, y0 - 0.03, 1.02), (d1 - 0.20, y0 - 0.03, 1.02)], 0.010, 8), 'handle')
    # a few garden tools in the shed's back corner (plain shapes)
    add('shed', tube([(x1 - 0.25, y1 - 0.15, 0.02), (x1 - 0.22, y1 - 0.12, 1.3)], 0.014, 6), 'oak_z')
    add('shed', box(x1 - 0.32, y1 - 0.18, 0.02, x1 - 0.14, y1 - 0.10, 0.22), 'dark')


# ------------------------------------------------------------------------------------------- the room's furniture
SH_Y0 = RY1 - 0.38                                 # built-in shelves (north wall) front plane
BED = (-0.80, 0.80, 1.95, RY1 - 0.02)              # x0, x1, y0, y1
BED_Z = FZ + 0.30                                  # frame top
MAT_Z = BED_Z + 0.22                               # mattress top
SOFA = (RX0, RX0 + 0.86, 0.40, 2.40)               # daybed along the west wall
SOFA_Z = FZ + 0.40
CAB = (RX1 - 0.42, RX1, 1.40, 3.00)                # low cabinet (east wall)
CAB_Z = FZ + 0.62
RUG = (-1.55, 1.45, 0.25, 1.75)
SH_ROWS = [FZ + v for v in (0.0, 0.40, 0.80, 1.20, 1.60, 2.00, 2.50)]
TOWERS = [(RX0, -0.86), (0.86, RX1)]               # x ranges of the two shelf towers
SH_CELLS = []                                      # (name, tower, col, row, kind)
BOARD = 0.022


def build_shelves(rng):
    """Two floor-to-ceiling oak shelf towers beside the bed and a bridge over it; every cell gets its own piece of
    contents (books, baskets, lidded boxes, folded towels and blankets)."""
    yb, yf = SH_Y0, RY1 - 0.005
    cells = []
    for ti, (xa, xb) in enumerate(TOWERS):
        cols = np.linspace(xa, xb, 4)
        for x in cols:
            xx0 = max(xa, x - BOARD / 2); xx1 = min(xb, x + BOARD / 2)
            bx('shelf', xx0, yb, FZ, xx1, yf, CZ - 0.005, 'oak_z')
        for z in SH_ROWS[1:-1]:
            for c in range(3):
                bx('shelf', cols[c] + BOARD / 2 + 0.002, yb, z - BOARD, cols[c + 1] - BOARD / 2 - 0.002, yf, z, 'oak_x')
        bx('shelf', xa, yb - 0.004, FZ, xb, yb + 0.03, FZ + 0.08, 'oak_x')
        for c in range(3):
            for r in range(len(SH_ROWS) - 1):
                cells.append((ti, c, r, cols[c] + BOARD / 2 + 0.004, cols[c + 1] - BOARD / 2 - 0.004,
                              SH_ROWS[r] + (0.08 if r == 0 else 0.0), SH_ROWS[r + 1] - BOARD - 0.004))
    # the bridge over the bed (two shelves)
    zb0 = FZ + 1.62
    bx('shelf', -0.86, yb, zb0 - BOARD, 0.86, yf, zb0, 'oak_x')
    bx('shelf', -0.86, yb, FZ + 2.06 - BOARD, 0.86, yf, FZ + 2.06, 'oak_x')
    bx('shelf', -0.011, yb, zb0, 0.011, yf, CZ - 0.005, 'oak_z')
    for c, (xa, xb) in enumerate(((-0.86 + 0.004, -0.015), (0.015, 0.86 - 0.004))):
        for r, (za, zb) in enumerate(((zb0, FZ + 2.06 - BOARD - 0.004), (FZ + 2.06, CZ - 0.01))):
            cells.append((2, c, r, xa, xb, za + 0.002, zb))
    bx('shelf', -0.86, RY1 - 0.02, FZ, 0.86, RY1 - 0.005, zb0, 'oak_z')       # headboard panel
    bx('shelf', -0.86, RY1 - 0.06, FZ + 0.55, 0.86, RY1 - 0.02, FZ + 1.05, 'cush_s')
    for q, (ti, c, r, xa, xb, za, zb) in enumerate(cells):
        nm = f'sc{ti}_{c}_{r}'
        inner = (ti == 0 and c == 2) or (ti == 1 and c == 0)
        if ti < 2 and inner and r <= 1:
            kind = 'folded'
        elif ti < 2 and r == 0:
            kind = 'basket'
        elif ti < 2 and r == 5:
            kind = 'boxes'
        elif ti == 2:
            kind = 'books' if c == 0 else 'mixed'
        else:
            kind = ['books', 'books', 'mixed', 'boxes', 'books'][(q * 7 + r) % 5]
        fill_cell(nm, kind, q, xa, xb, za, zb, yb + 0.02, rng)
        SH_CELLS.append((nm, ti, c, r, kind))


def fill_cell(nm, kind, q, xa, xb, za, zb, y0, rng):
    w = xb - xa
    if kind == 'books':
        x = xa + 0.01
        while x < xb - 0.05:
            n = int(rng.integers(5, 10))
            x = kp.books(nm, x, y0, za, n, rng, along='x', depth=0.28, h=(0.20, min(0.31, zb - za - 0.02)), pal=BOOK_PAL) + 0.004
            if x < xb - 0.12 and rng.uniform() < 0.35:
                pal, sd = calm(q + int(x * 10))
                kp.boxed(nm, (x + 0.055, y0 + 0.14, za), (0.09, 0.24, min(0.16, zb - za - 0.03)), print_='stripes', palette=pal, seed=sd + q)
                x += 0.125
        return
    if kind == 'basket':
        return                                   # Poly Haven baskets (added in build())
    if kind == 'boxes':
        n = 2 if w > 0.4 else 1
        for k in range(n):
            pal, sd = calm(q * 3 + k)
            cx = xa + w * (k + 0.5) / n
            kp.boxed(nm, (cx, y0 + 0.15, za), (w / n - 0.03, 0.29, min(0.24, zb - za - 0.03)), print_=['geo', 'stripes', 'dots'][(q + k) % 3], palette=pal, seed=sd + q * 5 + k)
        return
    if kind == 'folded':
        cols = [[SAGE, WHITE, (200, 214, 196)], [DUSTY, WHITE, (184, 204, 224)], [BUTTER, WHITE, (222, 206, 160)], [WHITE, (214, 220, 206), SAGE]][q % 4]
        n = max(3, int((zb - za - 0.04) / 0.055))
        kp.folded(nm, (xa + xb) / 2, y0 + 0.15, za, (w - 0.05, 0.30, 0.055), cols, n, rng)
        return
    # mixed: a few books, then a jar and a small box
    x = kp.books(nm, xa + 0.01, y0, za, int(rng.integers(4, 7)), rng, along='x', depth=0.26, h=(0.18, min(0.27, zb - za - 0.02)), pal=BOOK_PAL) + 0.02
    if x < xb - 0.10:
        kp.jar(nm, (x + 0.05, y0 + 0.14, za), 0.045, min(0.16, zb - za - 0.04), fill=['pasta', 'rice', 'lentils'][q % 3])
        x += 0.11
    if x < xb - 0.12:
        pal, sd = calm(q + 11)
        kp.boxed(nm, (x + 0.06, y0 + 0.15, za), (0.11, 0.22, min(0.12, zb - za - 0.03)), print_='dots', palette=pal, seed=sd + q)


def cloth(inst, x0, x1, y0, y1, z_top, z_hem, r, m, seed, sides=('w', 'e', 's'), puff=0.012):
    ph_ = np.random.default_rng(seed).uniform(0, 6.283, 5)
    xc, hw = (x0 + x1) / 2, (x1 - x0) / 2

    def wob(x, y):
        return (0.009 * math.sin(x * 9 + ph_[0]) * math.sin(y * 5 + ph_[1]) + 0.005 * math.sin(x * 17 + y * 11 + ph_[2])
                + puff * max(0.0, 1 - ((x - xc) / hw) ** 2))
    nx, ny = 34, 30
    V = np.zeros((nx, ny, 3))
    for i, x in enumerate(np.linspace(x0, x1, nx)):
        for j, y in enumerate(np.linspace(y0, y1, ny)):
            V[i, j] = (x, y, z_top + wob(x, y))
    add(inst, grid_tris(V), m)

    def skirt(along, fixed, sign, lo, hi):
        nu, nv = 30, 11
        V = np.zeros((nu, nv, 3))
        for i, u in enumerate(np.linspace(lo, hi, nu)):
            fold = 0.011 * math.sin(u * 14 + ph_[3]) + 0.005 * math.sin(u * 31 + ph_[4])
            for j in range(nv):
                tt = j / (nv - 1)
                if tt < 0.4:
                    th = (tt / 0.4) * math.pi / 2
                    o, dz = r * math.sin(th), -r * (1 - math.cos(th))
                else:
                    qq = (tt - 0.4) / 0.6
                    o, dz = r + fold * qq, -r - (z_top - r - z_hem) * qq
                w = wob(fixed, u) if along == 'y' else wob(u, fixed)
                if along == 'y':
                    V[i, j] = (fixed + sign * o, u, z_top + w * (1 - tt) + dz)
                else:
                    V[i, j] = (u, fixed + sign * o, z_top + w * (1 - tt) + dz)
        add(inst, grid_tris(V), m)
    if 'w' in sides:
        skirt('y', x0, -1, y0 - (r * 0.85 if 's' in sides else 0.0), y1)
    if 'e' in sides:
        skirt('y', x1, +1, y0 - (r * 0.85 if 's' in sides else 0.0), y1)
    if 's' in sides:
        skirt('x', y0, -1, x0 - r * 0.85, x1 + r * 0.85)


def pillow(inst, c, size, tilt, m, yaw=0.0):
    c = np.array(c, float)
    hw, t0, hh = size[0] / 2, size[1], size[2] / 2
    n = 22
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


def build_bed():
    x0, x1, y0, y1 = BED
    bx('bed', x0, y0, FZ, x1, y1, FZ + 0.06, 'oak_x')
    bx('bed', x0, y0, FZ + 0.06, x1, y0 + 0.03, BED_Z, 'oak_x')
    bx('bed', x0, y0 + 0.03, FZ + 0.06, x0 + 0.03, y1, BED_Z, 'oak_y')
    bx('bed', x1 - 0.03, y0 + 0.03, FZ + 0.06, x1, y1, BED_Z, 'oak_y')
    add('bed', rbox(((x0 + x1) / 2, (y0 + y1) / 2 + 0.01, BED_Z + 0.11), (x1 - x0 - 0.06, y1 - y0 - 0.05, 0.22), 0.05, 5), 'mattress')
    cloth('duvet', x0 - 0.01, x1 + 0.01, y0 - 0.01, y1 - 0.42, MAT_Z + 0.03, BED_Z + 0.06, 0.05, 'duvet', 3)
    cloth('duvet', x0 + 0.02, x1 - 0.02, y0 + 0.02, y0 + 0.55, MAT_Z + 0.065, MAT_Z - 0.10, 0.03, 'throw', 5, puff=0.004)
    for k, px in enumerate((-0.38, 0.38)):
        pillow('pillows', (px, y1 - 0.22, MAT_Z + 0.13), (0.62, 0.15, 0.40), -1.15, 'pillow')
    pillow('pillows', (0.0, y1 - 0.38, MAT_Z + 0.11), (0.42, 0.12, 0.28), -1.05, 'cush_b')
    # a wide drawer under the bed foot, packed with folded towels
    za, zb = FZ + 0.07, BED_Z - 0.02
    bx('bdr', -0.68, y0 - 0.024, za, 0.68, y0 - 0.004, zb, 'oak_x')
    bx('bdr', -0.64, y0 - 0.004, za, 0.64, y0 + 0.52, za + 0.012, 'oak_x')
    for xx in (-0.64, 0.625):
        bx('bdr', xx, y0 - 0.004, za + 0.012, xx + 0.015, y0 + 0.52, zb - 0.04, 'oak_y')
    add('bdr', tube([(-0.12, y0 - 0.026, zb - 0.05), (-0.12, y0 - 0.05, zb - 0.05), (0.12, y0 - 0.05, zb - 0.05), (0.12, y0 - 0.026, zb - 0.05)], 0.007, 8), 'handle')
    rng = np.random.default_rng(77)
    for q, (xc, cols) in enumerate(((-0.42, [SAGE, WHITE]), (0.0, [DUSTY, (184, 204, 224)]), (0.42, [BUTTER, WHITE]))):
        kp.folded('bdr', xc, y0 + 0.24, za + 0.012, (0.36, 0.40, 0.05), cols, 3, rng)


def build_sofa():
    x0, x1, y0, y1 = SOFA
    # the base carcass with two deep drawers facing east
    bx('sofa', x0 + 0.004, y0, FZ, x1, y0 + 0.03, SOFA_Z, 'oak_y')
    bx('sofa', x0 + 0.004, y1 - 0.03, FZ, x1, y1, SOFA_Z, 'oak_y')
    bx('sofa', x0 + 0.004, (y0 + y1) / 2 - 0.012, FZ, x1, (y0 + y1) / 2 + 0.012, SOFA_Z - 0.02, 'oak_y')
    bx('sofa', x0 + 0.004, y0, SOFA_Z - 0.02, x1, y1, SOFA_Z, 'oak_x')
    bx('sofa', x0 + 0.004, y0, FZ, x0 + 0.03, y1, SOFA_Z - 0.02, 'oak_y')
    add('sofa', rbox(((x0 + x1) / 2 + 0.01, (y0 + y1) / 2, SOFA_Z + 0.08), (x1 - x0 - 0.02, y1 - y0 - 0.02, 0.16), 0.045, 5), 'sofa')
    for k, (ya, yb) in enumerate(((y0 + 0.08, (y0 + y1) / 2 - 0.02), ((y0 + y1) / 2 + 0.02, y1 - 0.08))):
        pillow('sofa_c', (x0 + 0.13, (ya + yb) / 2, SOFA_Z + 0.36), (yb - ya, 0.16, 0.42), 0.0, 'sofa', yaw=90)
    pillow('sofa_c', (x0 + 0.26, y0 + 0.55, SOFA_Z + 0.30), (0.42, 0.13, 0.36), -0.25, 'cush_b', yaw=80)
    pillow('sofa_c', (x0 + 0.26, y1 - 0.55, SOFA_Z + 0.30), (0.42, 0.13, 0.36), -0.25, 'cush_s', yaw=100)
    # drawers: fronts and boxes, each its own piece with its contents
    rng = np.random.default_rng(41)
    for k, (ya, yb) in enumerate(((y0 + 0.035, (y0 + y1) / 2 - 0.016), ((y0 + y1) / 2 + 0.016, y1 - 0.035))):
        nm = f'dr{k}'
        za, zb = FZ + 0.02, SOFA_Z - 0.03
        bx(nm, x1 - 0.004, ya, za, x1 + 0.018, yb, zb, 'oak_y')
        bx(nm, x0 + 0.05, ya + 0.01, za + 0.01, x1 - 0.006, ya + 0.025, zb - 0.06, 'oak_y')
        bx(nm, x0 + 0.05, yb - 0.025, za + 0.01, x1 - 0.006, yb - 0.01, zb - 0.06, 'oak_y')
        bx(nm, x0 + 0.05, ya + 0.01, za, x1 - 0.006, yb - 0.01, za + 0.012, 'oak_x')
        bx(nm, x0 + 0.05, ya + 0.025, za + 0.01, x0 + 0.065, yb - 0.025, zb - 0.06, 'oak_y')
        add(nm, tube([(x1 + 0.022, (ya + yb) / 2 - 0.12, zb - 0.06), (x1 + 0.045, (ya + yb) / 2 - 0.12, zb - 0.06),
                      (x1 + 0.045, (ya + yb) / 2 + 0.12, zb - 0.06), (x1 + 0.022, (ya + yb) / 2 + 0.12, zb - 0.06)], 0.008, 8), 'handle')
        # contents: blankets (left part) and board games (right part)
        xm = (x0 + 0.07 + x1 - 0.02) / 2
        if k == 0:                                   # rolled knit blankets, side by side, and a folded stack
            for q, (m_, yy) in enumerate((('roll_s', -0.31), ('roll_b', -0.11), ('roll_y', 0.09), ('roll_w', 0.29))):
                yc, zc = (ya + yb) / 2 + yy, za + 0.013 + 0.092
                add(nm + 'c', tube([(x0 + 0.10, yc, zc), (x1 - 0.24, yc, zc)], 0.092, 20), m_)
            kp.folded(nm + 'c', x1 - 0.13, (ya + yb) / 2, za + 0.013, (0.16, 0.6, 0.05), [SAGE, (200, 214, 196), WHITE], 5, rng, axis='y')
        else:
            for g in range(3):
                pal, sd = calm(20 + g)
                zz = za + 0.013 + g * 0.072
                kp.boxed(nm + 'c', (x0 + 0.33, (ya + yb) / 2 - 0.15 + 0.01 * g, zz), (0.42, 0.40, 0.068), print_=['geo', 'confetti', 'stripes'][g], palette=pal, seed=sd + 7 * g)
            kp.folded(nm + 'c', x1 - 0.16, (ya + yb) / 2 + 0.2, za + 0.013, (0.2, 0.34, 0.06), [DUSTY, (184, 204, 224), WHITE], 4, rng, axis='y')


def build_cabinet():
    x0, x1, y0, y1 = CAB
    bx('cab', x0, y0, FZ, x1 - 0.004, y0 + 0.022, CAB_Z, 'oak_y')
    bx('cab', x0, y1 - 0.022, FZ, x1 - 0.004, y1, CAB_Z, 'oak_y')
    bx('cab', x0, y0 + 0.022, CAB_Z - 0.03, x1 - 0.004, y1 - 0.022, CAB_Z, 'oak_x')
    bx('cab', x0, y0 + 0.022, FZ, x1 - 0.004, y1 - 0.022, FZ + 0.06, 'oak_x')
    bx('cab', x0, y0 + 0.022, FZ + 0.32, x1 - 0.004, y1 - 0.022, FZ + 0.34, 'oak_x')
    bx('cab', x1 - 0.02, y0 + 0.022, FZ + 0.06, x1 - 0.004, y1 - 0.022, CAB_Z - 0.03, 'oak_x')
    bx('cab', x0, (y0 + y1) / 2 - 0.011, FZ + 0.06, x1 - 0.02, (y0 + y1) / 2 + 0.011, CAB_Z - 0.03, 'oak_y')
    add('cab', quad((x0 - 0.002, y0, CAB_Z + 0.001), (x1, y0, CAB_Z + 0.001), (x1, y1, CAB_Z + 0.001), (x0 - 0.002, y1, CAB_Z + 0.001), (0, 0, 1)), 'stone_top')
    # board games in the open cubbies (stacked flat, spines towards the room)
    for c, (ya, yb) in enumerate(((y0 + 0.03, (y0 + y1) / 2 - 0.02), ((y0 + y1) / 2 + 0.02, y1 - 0.03))):
        for lv, zb in enumerate((FZ + 0.06, FZ + 0.34)):
            nm = f'cg{c}_{lv}'
            for g in range(3):
                pal, sd = calm(30 + c * 7 + lv * 3 + g)
                kp.boxed(nm, (x0 + 0.20, (ya + yb) / 2 + 0.01 * (g - 1), zb + 0.002 + g * 0.078), (0.36, yb - ya - 0.04 - 0.03 * (g % 2), 0.074),
                         print_=['geo', 'stripes', 'dots'][g], palette=pal, seed=sd + 13 * g + c)
    # two doors over the cubbies (they swing open to show the games)
    ym = (y0 + y1) / 2
    bx('cdoor0', x0 - 0.022, y0 + 0.004, FZ + 0.065, x0 - 0.004, ym - 0.004, CAB_Z - 0.035, 'oak_y')
    bx('cdoor1', x0 - 0.022, ym + 0.004, FZ + 0.065, x0 - 0.004, y1 - 0.004, CAB_Z - 0.035, 'oak_y')
    for k, yy in ((0, ym - 0.06), (1, ym + 0.06)):
        add(f'cdoor{k}', tube([(x0 - 0.024, yy, FZ + 0.42), (x0 - 0.05, yy, FZ + 0.42), (x0 - 0.05, yy, FZ + 0.26), (x0 - 0.024, yy, FZ + 0.26)], 0.007, 8), 'handle')
    # the lamp on the stone top (base, stem, shade)
    lx, ly = x0 + 0.20, y1 - 0.22
    add('lamp', lathe(rk.rprof(0.08, CAB_Z, CAB_Z + 0.20, 0.04), 28, (lx, ly)), 'lamp_base')
    add('lamp', tube([(lx, ly, CAB_Z + 0.20), (lx, ly, CAB_Z + 0.30)], 0.008, 8), 'steel')
    add('lamp_sh', lathe([(0.10, CAB_Z + 0.27), (0.13, CAB_Z + 0.27), (0.10, CAB_Z + 0.46), (0.07, CAB_Z + 0.46)], 32, (lx, ly)), 'shade_off')
    add('lamp_on', lathe([(0.10, CAB_Z + 0.27), (0.13, CAB_Z + 0.27), (0.10, CAB_Z + 0.46), (0.07, CAB_Z + 0.46)], 32, (lx, ly)), 'shade_on')
    # two board-game boxes on top
    for g in range(2):
        pal, sd = calm(44 + g)
        kp.boxed('cab_top', (x0 + 0.22, y0 + 0.30, CAB_Z + 0.002 + g * 0.07), (0.32, 0.32 - 0.04 * g, 0.066), print_=['confetti', 'geo'][g], palette=pal, seed=sd + 3 * g)


def build_rug():
    x0, x1, y0, y1 = RUG
    add('rug', box(x0, y0, FZ + 0.004, x1, y1, FZ + 0.016), 'rug')


# ------------------------------------------------------------------------------------------- the garden
def build_house():
    x0, x1, y0, y1 = HOUSE
    h = HOUSE_H
    nm = 'house'
    bx(nm, x0, y0 + 0.2, 0.0, x1, y1, h, 'wall_w')
    bx(nm, x0 - 0.15, y0, h, x1 + 0.15, y1 + 0.15, h + 0.18, 'wall_w')
    for gx in np.linspace(x0 + 1.0, x1 - 2.6, 3):
        add(nm, quad((gx, y0 + 0.195, 0.02), (gx + 2.2, y0 + 0.195, 0.02), (gx + 2.2, y0 + 0.195, 2.6), (gx, y0 + 0.195, 2.6), (0, -1, 0)), 'glass')
        for x in (gx, gx + 1.1, gx + 2.2):
            bx(nm, x - 0.025, y0 + 0.17, 0.0, x + 0.025, y0 + 0.2, 2.62, 'trim')
        bx(nm, gx - 0.025, y0 + 0.17, 2.6, gx + 2.225, y0 + 0.2, 2.66, 'trim')
    bx('patio', PATIO[0], PATIO[2], 0.0, PATIO[1], PATIO[3], 0.04, 'pave')
    # a low hedge and fence along the back, beds of shrubs
    bx('fence', BX0 + 0.1, BY1 - 0.15, 0.0, BX1 - 0.1, BY1 - 0.08, 1.6, 'fence')
    bx('fence', BX1 - 0.15, 1.0, 0.0, BX1 - 0.08, BY1 - 0.15, 1.6, 'fence')


def build_loungers():
    for k, x in enumerate((-1.6, 0.4)):
        nm = f'lng{k}'
        y0, y1 = PIT_Y1 + 0.75, PIT_Y1 + 0.75 + 1.9
        for yy in (y0 + 0.1, y1 - 0.1):
            for xx in (x + 0.05, x + 0.6):
                add(nm, tube([(xx, yy, 0.05), (xx, yy, 0.30)], 0.018, 8), 'lounger_f')
        add(nm, rbox((x + 0.325, y0 + 0.65, 0.34), (0.66, 1.3, 0.09), 0.04, 4), 'lounger')
        add(nm, xform(rbox((0, 0.30, 0.0), (0.66, 0.62, 0.08), 0.04, 4), T(x + 0.325, y0 + 1.3, 0.36) @ R('x', 0.75)), 'lounger')
        pillow(nm, (x + 0.325, y0 + 1.55, 0.62), (0.44, 0.11, 0.30), -0.75, 'cush_s' if k == 0 else 'cush_b')


# ------------------------------------------------------------------------------------------- people
WOMAN = dict(skin=(232, 196, 170), top=(236, 226, 206), bottom=(150, 172, 190), shoes=(244, 244, 242), sole=(220, 220, 216),
             hair=(92, 62, 42), hair_style='long', sleeves='long')
SWIM = dict(skin=(226, 186, 158), top=(230, 128, 108), bottom=(230, 128, 108), shoes=(226, 186, 158), sole=(226, 186, 158),
            hair=(64, 46, 34), hair_style='bun', sleeves='short', fabric=False)


class Swimmer(fg.Person):
    """A person in a one-piece swimsuit: bare arms and legs (the 'bottom' role only on the hips)."""
    def _meshes(self):
        out = super()._meshes()
        for s in ('thigh_l', 'thigh_r', 'shin_l', 'shin_r', 'foot_l', 'foot_r', 'uarm_l', 'uarm_r'):
            new = []
            for k, (PN, role) in enumerate(self.parts[s]):
                if s.startswith('thigh') and k == 0:
                    new.append((PN, role))                 # the hip ball stays in the suit colour
                    continue
                new.append((PN, 'skin' if role in ('bottom', 'shoes', 'sole', 'top') else role))
            self.parts[s] = new
        return out


WM = SW = None


def build_people():
    global WM, SW
    WM = fg.Person('wm', 'woman', look=WOMAN).build('stand', at=(1.6, 0.8, 270.0), floor=FZ)
    SW = Swimmer('sw', 'woman', look=SWIM).build('stand', at=(0.0, 2.6, 0.0), floor=PFZ)


N_BUB = 14
N_DUST = 8


def build_fx():
    for k in range(N_BUB):
        add(f'bub{k}', ellipsoid((0, 0, 0), (0.018, 0.018, 0.018), 8), 'acrylic')
    for k in range(4):                               # pressure arrows: a shaft and a head, pointing down
        nm = f'arw{k}'
        add(nm, tube([(0, 0, 0.42), (0, 0, 0.14)], 0.045, 14), 'arrow')
        add(nm, lathe([(0.0, 0.0), (0.11, 0.16), (0.0, 0.16)], 24), 'arrow')


def build():
    rng = np.random.default_rng(16)
    materials()
    mat('stone_top', tex=11, col=srgb(240, 240, 238), col2=srgb(196, 198, 204), p=(0.6, 0.02, 3.0, 0.5), rough=0.3, f0=0.04, glossy=True)
    build_section()
    build_lawn()
    build_front()
    build_dig()
    build_ghost()
    build_box()
    build_pool()
    build_window()
    build_hand()
    build_stair()
    build_shed()
    build_shelves(rng)
    build_bed()
    build_sofa()
    build_cabinet()
    build_rug()
    build_house()
    build_loungers()
    build_fx()
    build_people()
    if not BLENDER_RUN:
        for bb in (box(-400, 600, -40, 400, 602, 300), box(-400, -602, -40, 400, -600, 300), box(-402, -600, -40, -400, 600, 300),
                   box(400, -600, -40, 402, 600, 300), box(-400, -600, 298, 400, 600, 300)):
            add('skybox', bb, 'sky')
    add('_t', (np.array([[[0, 0, -60.0], [0.001, 0, -60.0], [0, 0.001, -60.0]]]), np.array([[[0, 0, 1.0]] * 3])), 'base')
    if ph is not None and KIT:
        kit_looks()
        ph.model('tree0', 'island_tree_02', at=(-6.6, 8.8, 0.0), height=5.2, yaw=30, proxy_mat='leaf')
        ph.model('tree1', 'tree_small_02', at=(11.0, 7.8, 0.0), height=3.8, yaw=200, proxy_mat='leaf')
        for q, (x, y) in enumerate(((5.2, 8.9), (7.0, 9.1), (3.6, 9.2), (-3.5, 9.9))):
            ph.model(f'shrub{q}', 'shrub_04', at=(x, y, 0.0), height=1.1, yaw=40 * q, proxy_mat='hedge')
        ph.model('pplant', 'potted_plant_04', at=(CAB[0] + 0.22, CAB[2] + 0.60, CAB_Z), height=0.42, yaw=30)
        ph.model('fplant', 'potted_plant_01', at=(RX0 + 0.35, 3.25, FZ), height=1.05, yaw=60)
        for q, (ti, c) in enumerate(((0, 0), (0, 1), (1, 1), (1, 2))):
            xa, xb = TOWERS[ti]
            cols = np.linspace(xa, xb, 4)
            ph.model(f'bas{q}', 'wicker_basket_02', at=(0.5 * (cols[c] + cols[c + 1]), SH_Y0 + 0.19, FZ + 0.08), height=0.27, yaw=0)
        ph.model('cab_top', 'ceramic_vase_01', at=(CAB[0] + 0.24, CAB[2] + 0.95, CAB_Z), height=0.22, yaw=0, mode='ride')
        ph.credits(HERE)


# ------------------------------------------------------------------------------------------- beat sheet (seconds)
VO = [(0.08, 2.96), (3.18, 5.70), (5.92, 9.22), (9.44, 13.62), (13.85, 17.34), (17.56, 21.23), (21.45, 24.91),
      (25.13, 28.71), (28.93, 33.05), (33.27, 36.73), (37.20, 39.87), (40.09, 41.41)]
HOOK_END = 3.18                                   # the hook (teaser) ends
REWIND = 5.92                                     # the garden (finished) ends: rewind to the empty lawn
T_FIN = 42.0                                      # the teaser shows the build state at this time
CUT_T = (4.62, 5.05)                              # the front soil drops away (the section)
DIG_T = [6.12, 6.58, 7.04, 7.50, 8.00, 8.50]      # the pit drops a layer at each
GHOST = (6.02, 8.92, 9.44)                        # ghost pool in, the second ghost (twice as deep), out
FLOOR_T = 9.78
BCAGE_T = (10.18, 10.62)
BWALL_T = [11.05, 11.48, 11.91]
XR_BOX = (10.95, 11.15, 12.40)
ROOF_T = 12.62
GLOW_T = 13.10
BFILL_T = 13.92
PCAGE_T = (14.02, 14.42)
PWALL_T = [14.66, 15.02]
XR_POOL = (14.55, 14.75, 15.30)
TILE_T = (15.42, 16.30)
COP_T = 16.52
RING_T = 17.66
DOME_T0, DOME_LAND = 17.78, 18.56
DCUT = (18.95, 21.45)                             # the dome's south half hides (x-ray cut)
HAND_T = (20.22, 20.80)
FILL = (20.30, 22.70)                             # the water fills (it starts in the hand shot)
ARW = (23.12, 24.95)
SEAT_T = 24.40
SHED_T = 25.22
STEP_T = (25.40, 25.98)
DOOR_T = (26.36, 26.70)
WALK1 = (26.40, 27.40)                            # to the shed door
WALK2 = (27.40, 28.93)                            # the last steps down into the room
SHELF_T = 29.00
BOOK_T = (29.15, 29.95)
BASK_T = (30.08, 30.80)
FOLD_T = (31.08, 31.80)
BED_T = 32.08
DUV_T = 32.34
RUG_T = 32.58
CAB_T = 32.80
SOFA_T = 33.30
DR_T = [(33.70, 34.05), (34.35, 34.70)]
DR_CLOSE = 36.6
LAMP_T = 36.40
CDOOR_T = (35.86, 36.18)
BDR_T = (32.86, 33.14)
PAYOFF = 37.20
FINAL_T = 40.09


def remap(t):
    """The hook and the garden intro show the finished room: every build function sees T_FIN before REWIND."""
    return T_FIN if (REST or t < REWIND) else t


def built(t, t0):
    return REST or remap(t) >= t0


def front_on(t):
    if REST:
        return False
    return t < CUT_T[1] or (26.25 <= t < 27.40) or (28.93 <= t < 38.45)


# ------------------------------------------------------------------------------------------- camera
def P_(x, y, z, yaw, pitch, vf=60.0):
    return dict(pos=(x, y, z), yaw=yaw, pitch=pitch, vf=vf)


def look(x, y, z, tx, ty, tz, vf=60.0):
    dx, dy, dz = tx - x, ty - y, tz - z
    return P_(x, y, z, math.degrees(math.atan2(dx, dy)), math.degrees(math.atan2(dz, math.hypot(dx, dy))), vf)


F = FZ
WX, WY = WIN
# (t0, t1, (start, end), hard cut into this station)
ST = [
    (0.00, 1.25, (look(0.62, 1.30, -3.45, WX, WY + 0.15, -1.05, 66), look(0.30, 1.80, -3.05, WX, WY + 0.12, -1.05, 66)), False),        # 0 hook: up through the window
    (1.25, 3.18, (look(0.30, 1.80, -3.05, WX, WY + 0.12, -1.05, 66), look(2.30, 0.22, F + 1.62, -0.55, 2.75, F + 0.85, 62)), False),     # 1 fast pull down and back
    (3.18, 4.55, (look(6.4, -7.6, 7.2, 0.2, 2.4, -1.2, 50), look(3.2, -4.6, 4.6, 0.0, 2.4, -1.4, 50)), True),                             # 2 the garden, whole
    (4.55, 5.92, (look(3.2, -4.6, 4.6, 0.0, 2.4, -1.4, 50), look(3.8, -8.6, 1.2, 0.2, 2.2, -2.4, 54)), False),                            # 3 the ground cuts away
    (5.92, 7.55, (look(-6.4, -8.6, 2.6, 0.0, 2.0, -1.6, 54), look(-5.2, -8.2, 1.6, 0.0, 2.0, -2.0, 54)), True),                           # 4 empty lawn, the dig
    (7.55, 9.44, (look(5.0, -10.2, 0.4, 0.0, 2.0, -2.6, 54), look(3.6, -9.6, -0.8, 0.0, 2.0, -2.8, 54)), True),                           # 5 deeper: twice a pool
    (9.44, 11.00, (look(6.4, -6.6, 1.2, 0.0, 2.0, -3.5, 56), look(5.4, -6.0, 0.5, 0.0, 2.0, -3.5, 56)), True),                            # 6 floor slab, cage
    (11.00, 12.40, (look(-3.6, -4.6, -2.0, 0.0, 2.2, -3.3, 60), look(-2.9, -4.2, -2.5, 0.0, 2.2, -3.3, 60)), True),                       # 7 walls rise (x-ray)
    (12.40, 13.85, (look(5.2, -8.4, 1.6, 0.0, 2.0, -2.8, 54), look(2.4, -6.4, -1.4, 0.0, 2.0, -3.1, 56)), True),                          # 8 roof slab, the dry room
    (13.85, 15.30, (look(-6.2, -6.2, 3.2, 0.0, 2.2, -1.3, 56), look(-5.2, -5.6, 2.5, 0.0, 2.2, -1.3, 56)), True),                         # 9 pool cage, walls
    (15.30, 16.40, (look(3.0, 0.55, -0.95, -1.4, 3.3, -1.55, 64), look(2.3, 0.85, -1.05, -1.6, 3.3, -1.55, 64)), True),                   # 10 tiles wave
    (16.40, 17.56, (look(0.9, -0.9, 6.8, 0.0, 2.2, -1.6, 50), look(0.5, 0.2, 5.6, 0.0, 2.2, -1.6, 50)), True),                           # 11 coping, the empty pool
    (17.56, 18.95, (look(1.75, 0.75, -0.62, WX, WY, -1.45, 60), look(1.40, 1.00, -0.88, WX, WY, -1.45, 60)), True),                       # 12 the dome goes in
    (18.95, 20.15, (look(0.95, 0.65, -1.30, WX, WY, -1.45, 56), look(0.62, 0.95, -1.34, WX, WY, -1.45, 56)), True),                       # 13 x-ray cut: thickness
    (20.15, 21.45, (look(0.75, 0.55, -1.50, WX + 0.02, WY, -1.42, 36), look(0.35, 1.25, -1.50, WX + 0.02, WY, -1.42, 34)), True),         # 14 thicker than a hand
    (21.45, 23.05, (look(2.6, -4.2, -0.5, WX, WY, -1.35, 56), look(2.0, -3.8, -0.8, WX, WY, -1.40, 56)), True),                           # 15 the water fills
    (23.05, 24.10, (look(1.6, -2.9, -0.95, WX, WY, -1.35, 56), look(0.9, -2.3, -1.20, WX, WY, -1.40, 56)), True),
    (24.10, 25.13, (look(-1.1, -0.9, -1.05, WX, WY, -1.42, 52), look(-0.7, -0.5, -1.22, WX, WY, -1.42, 52)), True),                         # 16 the pressure arrows
    (25.13, 26.25, (look(9.6, -8.6, 0.8, 7.4, 1.0, -0.9, 58), look(7.4, -8.2, -0.2, 6.6, 1.0, -1.5, 58)), True),                         # 17 the stair pops in
    (26.25, 27.40, (look(9.15, -3.4, 1.55, 9.75, 1.0, 1.0, 58), look(9.45, -2.6, 1.45, 9.75, 1.0, 1.0, 58)), True),                       # 18 the shed door
    (27.40, 28.93, (look(4.6, -3.4, F + 1.9, 4.2, 0.6, F + 0.9, 58), look(3.6, -3.2, F + 1.7, 3.2, 0.6, F + 0.9, 58)), True),              # 19 down the stair
    (28.93, 30.00, (look(-0.30, 0.55, F + 1.55, -1.75, 4.0, F + 1.25, 60), look(-0.55, 0.90, F + 1.50, -1.75, 4.0, F + 1.20, 60)), True),   # 20 shelves, books
    (30.00, 31.00, (look(0.55, 1.15, F + 1.05, 1.80, 4.0, F + 0.70, 60), look(0.85, 1.45, F + 0.95, 1.80, 4.0, F + 0.65, 60)), True),      # 21 baskets, boxes
    (31.00, 32.00, (look(-0.05, 2.35, F + 0.95, -1.20, 4.0, F + 0.45, 58), look(-0.25, 2.55, F + 0.85, -1.20, 4.0, F + 0.45, 58)), True),  # 22 towels, blankets
    (32.00, 33.27, (look(2.20, 0.25, F + 1.80, -0.6, 2.9, F + 0.70, 62), look(1.80, 0.30, F + 1.60, -0.6, 2.9, F + 0.70, 62)), True),     # 23 bed, rug, cabinet
    (33.27, 34.60, (look(0.35, 0.25, F + 1.65, -1.70, 1.40, F + 0.20, 60), look(0.05, 0.45, F + 1.50, -1.70, 1.40, F + 0.20, 60)), True),   # 24 the sofa drawers
    (34.60, 35.75, (look(-0.55, 0.55, F + 1.40, -1.55, 0.95, F + 0.20, 56), look(-0.75, 1.05, F + 1.30, -1.55, 1.40, F + 0.20, 56)), True),  # 25 into a drawer
    (35.75, 37.20, (look(0.95, 0.60, F + 1.35, 2.35, 2.30, F + 0.85, 58), look(1.30, 0.85, F + 1.30, 2.35, 2.30, F + 0.85, 58)), True),   # 26 the lamp
    (37.20, 37.85, (look(2.25, 1.30, F + 1.45, 0.0, 3.05, -2.45, 74), look(2.10, 1.45, F + 1.45, 0.0, 3.05, -2.45, 74)), True),
    (37.85, 38.45, (look(0.55, 3.36, F + 0.92, WX, WY - 0.10, -1.10, 74), look(0.48, 3.26, F + 1.00, WX, WY - 0.10, -1.10, 74)), True),       # 27 payoff: on the bed
    (38.45, FINAL_T, (look(1.3, -2.6, -2.5, 0.0, 2.6, -2.25, 66), look(0.9, -2.2, -2.6, 0.0, 2.6, -2.25, 66)), True),                       # 28 payoff: the section
    (FINAL_T, 41.55, (look(7.0, -8.6, 2.4, 1.2, 2.2, -2.9, 50), look(5.2, -9.4, 1.5, 0.9, 2.2, -3.5, 50)), True),
    (41.55, DUR, (look(-5.2, -7.8, 1.2, 0.2, 2.2, -3.0, 52), look(-3.2, -7.0, 0.4, 0.3, 2.2, -3.6, 52)), True),                         # 29 final wide
]
PAN = 5.0
SHAKES = [(0.05, 0.6), (FLOOR_T, 0.7), (ROOF_T, 0.8)]
CUTS = [st[0] for st in ST if st[3]]


def _pose(a, b, s):
    c = lerp_cam(a, b, s, lift=0.0)
    c['vfov'] = a['vf'] + (b['vf'] - a['vf']) * s
    return c


def shake(c, t):
    for t0, amp in SHAKES:
        tau = t - t0
        if 0 < tau < 0.45:
            k = amp * math.exp(-tau / 0.09)
            p = np.array(c['pos']) + 0.025 * k * np.array([math.sin(2 * math.pi * 17 * tau), 0.4 * math.cos(2 * math.pi * 13 * tau),
                                                             math.sin(2 * math.pi * 23 * tau + 0.6)])
            c = dict(c); c['pos'] = tuple(p); c['pitch'] = c['pitch'] + 0.6 * k * math.sin(2 * math.pi * 19 * tau)
    return c


def pan_of(i):
    if i in (0, 1, 3, len(ST) - 1) or ST[i][0] == PAYOFF:
        return 0.0
    return PAN * (1 if i % 2 else -1)


def camera(t):
    if REST:
        st = ST[min(len(ST) - 1, int(t))][2]
        c = dict(st[1] if REST_END else st[0])
        c['vfov'] = c.pop('vf')
        return c
    for i, (t0, t1, (a, b), _) in enumerate(ST):
        if t < t1 or i == len(ST) - 1:
            u = c01((t - t0) / (t1 - t0))
            if i == 0:
                s = 0.5 * u + 0.5 * (1 - (1 - u) ** 2)
                c = _pose(a, b, s)
                c['yaw'] += 20.0 * (1 - (1 - u) ** 2) - 20.0
                return shake(c, t)
            elif i == 1:
                s = smooth(u) * 0.35 + 0.65 * (1 - (1 - u) ** 3)
            elif i == 3:
                s = smooth(u)
            elif i == len(ST) - 1:
                s = 0.6 * u + 0.4 * math.sin(math.pi * u / 2)
            else:
                s = 0.55 * u + 0.45 * (1 - (1 - u) ** 3)
            c = _pose(a, b, s)
            c['yaw'] += pan_of(i) * (s - 0.5)
            return shake(c, t)
    return _pose(*ST[-1][2], 1.0)


# ------------------------------------------------------------------------------------------- lights (fixed slots)
LSKY = (2.4, 2.6, 3.0)
LSUN = (26000.0, 25000.0, 23000.0)
LFILL = (1.9, 1.88, 1.85)
LPOOL = (2.2, 2.75, 3.3)


def kk(L, f):
    return tuple(v * f for v in L)


def facing(center, normal, w, h, L, always=0):
    n = np.array(normal, float); n /= np.linalg.norm(n)
    up = np.array([0, 0, 1.0]) if abs(n[2]) < 0.9 else np.array([0, 1.0, 0])
    eu = np.cross(up, n); eu /= np.linalg.norm(eu)
    ev = np.cross(n, eu)
    if np.dot(np.cross(eu, ev), n) < 0:
        eu = -eu
    c = np.array(center, float) - eu * w / 2 - ev * h / 2
    return rect_light(tuple(c), tuple(eu * w), tuple(ev * h), L, always=always)


def water_level(t):
    """The water surface z (PFZ = empty)."""
    tt = remap(t)
    if REST or tt >= FILL[1]:
        return WTOP
    if tt < FILL[0]:
        return PFZ
    u = (tt - FILL[0]) / (FILL[1] - FILL[0])
    return PFZ + (WTOP - PFZ) * smooth(u)


def room_on(t):
    tt = remap(t)
    if REST or tt >= GLOW_T:
        return 1.0
    if tt >= ROOF_T:
        return 0.35
    return 0.0


def lamp_on(t):
    tt = remap(t)
    return 1.0 if (REST or tt >= LAMP_T) else 0.0


def lights(mats4, vis):
    t = mats4['_t'][0, 3] if '_t' in mats4 else 0.0
    pv = 0.0 if BLENDER_RUN else 1.0
    rm = room_on(t)
    wl = c01((water_level(t) - PFZ) / (WTOP - PFZ))
    tt = remap(t)
    Ls = []
    Ls.append(rect_light((-600.0, -600.0, 290.0), (0.0, 1200.0, 0.0), (1200.0, 0.0, 0.0), kk(LSKY, pv), always=1))     # 0 sky
    sc = np.array([0.0, 2.0, 0.0]) - SUN_DIR * 60.0
    Ls.append(spot_rect(tuple(sc), tuple(SUN_DIR), 1.2, kk(LSUN, pv), 0.0))                                   # 1 sun
    fr = 0.0 if front_on(t) else 1.0
    Ls.append(facing((1.5, -7.0, -2.6), (0, 1, 0.10), 18.0, 5.0, kk(LFILL, 0.55 * fr)))                     # 2 section fill
    Ls.append(facing((WX, WY, CZ - 0.06), (0, 0, -1), 1.3, 1.3, kk(LPOOL, 2.2 * rm * (0.35 + 0.65 * wl))))  # 3 the pool light under the window
    Ls.append(facing((0.0, 0.35, CZ - 0.08), (0, 0.55, -1), 4.6, 0.6, kk(LFILL, 1.25 * rm)))                # 4 room fill (south, high)
    Ls.append(facing((RX1 - 0.15, 2.3, CZ - 0.25), (-1, 0, -0.35), 0.5, 3.0, kk(LFILL, 0.7 * rm)))          # 5 room fill (east, towards the sofa)
    Ls.append(facing((RX0 + 0.15, 2.0, CZ - 0.25), (1, 0, -0.35), 0.5, 3.0, kk(LFILL, 0.55 * rm)))          # 6 room fill (west)
    Ls.append(facing((0.0, 2.2, CZ - 0.10), (0, 1, -0.6), 4.4, 0.5, kk(LFILL, 0.9 * rm)))                   # 7 shelf wall fill
    st = 1.0 if (REST or tt >= STEP_T[0]) else 0.0
    Ls.append(facing((6.2, 0.35, -1.2), (-0.5, 0.1, -1), 4.0, 0.6, kk(LFILL, 1.1 * st)))                    # 8 stair fill
    lx, ly = CAB[0] + 0.20, CAB[3] - 0.22
    Ls.append(sphere_light((lx, ly, CAB_Z + 0.36), 0.05, kk((30.0, 25.0, 19.0), lamp_on(t))))                # 9 the lamp
    Ls.append(facing((0.0, 1.2, -0.35), (0, 0.6, -1), 6.0, 1.2, kk(LFILL, 0.35 * wl)))                      # 10 under-water fill
    sh = 1.0 if (26.25 <= t < 27.40) else 0.0
    Ls.append(facing((8.6, 1.1, 2.1), (0.3, -0.2, -1), 1.2, 0.8, kk(LFILL, 1.2 * sh)))                      # 11 shed inside
    return Ls


BLENDER = dict(
    exposure=-0.30,
    persistent=False,
    look='AgX - Medium High Contrast',
    separate=[],
    glass=[],
    translucent={},
    fill_lights=[2, 4, 5, 6, 7, 8, 10, 11],
    bake_px={},
    shutter=0.20,
    geo_bevel=0.004,
    geo_bevel_skip=('lawn', 'sec', 'blk', 'base', 'front', 'pitw', 'dig', 'ghost', 'floor', 'gbed', 'bw', 'rin', 'bcage', 'roof',
                    'bfill', 'pslab', 'pw', 'pcage', 'tl', 'coping', 'wtop', 'wsec', 'ring', 'dome', 'hand', 'step', 'tun', 'rail',
                    'tled', 'shed', 'door', 'duvet', 'pillows', 'sofa_c', 'dr', 'cg', 'cab_top', 'lamp', 'rug', 'house', 'patio',
                    'fence', 'lng', 'wm', 'sw', 'bub', 'arw', 'dst', 'tree', 'shrub', 'pplant', 'fplant', 'bas', 'sc', 'skybox', '_t'),
    transparent_bounces=int(os.environ.get('PH_TB', '16')),
    mp_cuts=CUTS,
)


# ------------------------------------------------------------------------------------------- motion helpers
def land_z(t, t1, dur, h, bounce=0.04):
    if t < t1:
        u = c01((t - (t1 - dur)) / dur)
        return h * (1 - u * u)
    tau = t - t1
    return bounce * h * math.exp(-tau / 0.06) * abs(math.sin(math.pi * tau / 0.11))


def pop_s(t, t0, dur=0.20):
    if t < t0:
        return 0.0
    u = (t - t0) / dur
    if u < 1:
        return max(0.0, eob(u, 1.2))
    return 1.0


def tl_slide(t, tt, off):
    if REST:
        return I4, True
    t0, t1 = tt
    if t < t0:
        return I4, False
    u = (t - t0) / (t1 - t0)
    k = 1 - eob(u, 0.9) if u < 1 else 0.0
    return T(*(np.array(off, float) * k)), True


def billboard(t, c, g, squash=0.75):
    cp = np.array(camera(t)['pos'])
    d = cp - c; d /= np.linalg.norm(d) + 1e-9
    yaw = math.atan2(d[0], -d[1])
    pitch = math.atan2(d[2], math.hypot(d[0], d[1]))
    return T(*c) @ R('z', yaw) @ R('x', pitch) @ S(g, g, g * squash)


def xr_box(t):
    if REST:
        return 0.0
    a0, a1, b = XR_BOX
    if a0 <= t < b:
        return 0.62 * smooth(c01((t - a0) / (a1 - a0))) * (1 - smooth(c01((t - (b - 0.25)) / 0.25)))
    return 0.0


def xr_pool(t):
    if REST:
        return 0.0
    a0, a1, b = XR_POOL
    if a0 <= t < b:
        return 0.62 * smooth(c01((t - a0) / (a1 - a0))) * (1 - smooth(c01((t - (b - 0.2)) / 0.2)))
    return 0.0


def dome_dz(t):
    """The dome's height offset: lowered in, then pressed a little further into its seat by the water."""
    tt = remap(t)
    if REST:
        return 0.0
    if tt < DOME_T0:
        return 50.0
    if tt < DOME_LAND:
        u = (tt - DOME_T0) / (DOME_LAND - DOME_T0)
        return 1.6 * (1 - smooth(u)) + 0.012
    if tt < SEAT_T - 0.25:
        tau = tt - DOME_LAND
        return 0.012 + 0.02 * math.exp(-tau / 0.06) * abs(math.sin(math.pi * tau / 0.11))
    if tt < SEAT_T:
        return 0.012 * (1 - smooth((tt - (SEAT_T - 0.25)) / 0.25))
    return 0.0


# ------------------------------------------------------------------------------------------- the swimmer
SW_Z = -0.78                                        # the swimmer's body line (well above the dome)


def swim_pose(ph_):
    """A calm breaststroke: arms sweep out and back in front of the head, a frog kick, then a long glide."""
    c = ph_ % 1.0
    kick = 0.5 - 0.5 * math.cos(2 * math.pi * c)             # a slow, small flutter of the lower legs
    q = dict(sh_l=172, sh_r=172, sh_l_out=-2, sh_r_out=-2, elbow_l=6, elbow_r=6,
             hip_l=4 + 6 * kick, hip_r=4 + 6 * (1 - kick), hip_l_out=1, hip_r_out=1,
             knee_l=8 + 22 * kick, knee_r=8 + 22 * (1 - kick), ankle_l=-55, ankle_r=-55,
             spine=-4, neck=-18, neck_turn=0)
    return q


SWIMS = [(-1.25, 1.55, (-2.3, 2.48), (2.3, 2.74)),     # (t0, t1, start xy, end xy) on the real clock
         (3.0, 6.0, (-2.4, 3.1), (2.6, 2.2)),
         (36.6, 39.4, (-2.1, 2.45), (2.0, 2.75)),
         (39.4, 43.6, (2.9, 3.3), (-2.2, 1.9))]


def sw_state(t):
    if REST:
        return swim_pose(0.0), _swim_M(0.0, 2.6, 90.0), True
    for (t0, t1, a, b) in SWIMS:
        if t0 <= t < t1:
            u = (t - t0) / (t1 - t0)
            x = a[0] + (b[0] - a[0]) * u; y = a[1] + (b[1] - a[1]) * u
            yaw = math.degrees(math.atan2(b[0] - a[0], b[1] - a[1]))
            ph_ = (t - t0) / 1.35
            bob = 0.03 * math.sin(2 * math.pi * ph_)
            return swim_pose(ph_), _swim_M(x, y, yaw, bob + _swim_z(t) - SW_Z), True
    return 'stand', I4, False


def _swim_M(x, y, yaw, bob=0.0):
    """Prone, heading yaw (east of north): the figure's up axis points along the heading, its front faces down."""
    h = math.radians(yaw)
    return T(x, y, SW_Z + bob) @ R('z', -h) @ R('x', math.radians(-96)) @ R('z', math.radians(18)) @ T(0, 0, -0.55)


def _swim_z(t):
    return -1.08 if (t < 3.0 or 36.8 <= t < 39.4) else SW_Z


# ------------------------------------------------------------------------------------------- the woman
LIE_Y = BED[3] - 0.95                              # pelvis along the bed


def lie_pose():
    return dict(sh_l=2, sh_r=4, sh_l_out=18, sh_r_out=14, elbow_l=14, elbow_r=18, hip_l=2, hip_r=10, knee_l=4, knee_r=16,
                ankle_l=-40, ankle_r=-36, neck=-4, neck_turn=30, spine=1)


def lie_M():
    return T(0.12, LIE_Y, MAT_Z + 0.165) @ R('z', math.pi) @ R('x', math.radians(90))


def stair_z(x):
    """Walking surface z on the stair at x (step tops)."""
    if x <= ST_X0:
        return FZ
    if x >= ST_X1:
        return 0.0
    k = int((x - ST_X0) / TREAD)
    return FZ + (k + 1) * RISE


def wm_state(t):
    if REST or t < REWIND or t >= PAYOFF - 0.4:
        q = lie_pose()
        return q, lie_M(), (REST or t < HOOK_END or t >= PAYOFF - 0.4)
    if WALK1[0] <= t < WALK1[1]:                   # across the lawn into the shed door (rear view)
        u = (t - WALK1[0]) / (WALK1[1] - WALK1[0])
        y = -2.1 + 2.5 * u
        dist = 2.5 * u
        q = fg.walk_pose(dist / 1.25, 1.0)
        return q, WM.root(q, (9.78, y, 0.0), floor=0.0), True
    if WALK2[0] <= t < WALK2[1]:                   # the last steps down the stair, right hand on the rail
        u = (t - WALK2[0]) / (WALK2[1] - WALK2[0])
        x = 5.05 - 3.1 * smooth(u) if u < 1 else 1.95
        x = 5.05 - 3.1 * u
        dist = 3.1 * u
        q = fg.walk_pose(dist / 1.15, 1.0)
        if x > ST_X0:
            q['knee_l'] = q.get('knee_l', 0) + 12; q['knee_r'] = q.get('knee_r', 0) + 12; q['spine'] = q.get('spine', 0) + 4
            q.update(sh_r=38, sh_r_out=28, elbow_r=40)
        y = 0.52
        z = stair_z(x) if x > ST_X0 else FZ
        zf = z
        if x > ST_X0:                              # glide smoothly between step heights
            z0 = stair_z(x + 0.16); z1 = stair_z(x - 0.16)
            zf = 0.5 * (z0 + z1)
        M = WM.root(q, (x, y, 270.0), floor=zf)
        return q, M, True
    return 'stand', I4, False


# ------------------------------------------------------------------------------------------- timeline
def timeline():
    tl = Timeline(rk, FPS)
    tl.custom('_t', lambda t: (T(t, 0, 0), False))
    ev = tl.ev

    def evd(t, name, strength, kind, **kw):
        ev(t, name, strength, kind)
        tl.events[-1].update(kw)

    def cus(name, fn):
        if name in rk.INST or name in getattr(ph, 'MODELS', {}):
            tl.custom(name, fn)

    def vis_fn(cond):
        return lambda t: (I4, cond(t))

    def frontify(name, fn):
        """Register fn for name and for its front part (visible only when the front is on)."""
        cus(name, fn)
        if name + '_f' in rk.INST:
            tl.custom(name + '_f', lambda t, fn=fn: (fn(t)[0], fn(t)[1] and front_on(t)))

    def mk(fn, store):
        def g(t):
            if t not in store:
                if len(store) > 64:
                    store.clear()
                store[t] = fn(t)
            return store[t]
        return g

    # ================= the section and the front
    tl.custom('front', lambda t: _front_M(t))
    tl.custom('sec_tun0', vis_fn(lambda t: not built(t, STEP_T[0])))
    tl.custom('tun_cut', vis_fn(lambda t: built(t, STEP_T[1] + 0.05)))
    evd(0.05, 'hook_hit', 1.0, 'hit')
    evd(0.30, 'hook_whoosh', 0.5, 'swish')
    for k in range(7):
        evd(0.35 + 0.11 * k, f'bub{k}', 0.32, 'hs_drip', note=k % 4)
    evd(HOOK_END, 'reveal_riser', 0.5, 'riser', len=1.6)
    evd(HOOK_END, 'rewind1', 0.55, 'tr_rewind', dur=0.40)
    evd(3.45, 'garden', 0.4, 'swish')
    evd(CUT_T[0] + 0.1, 'cutaway', 0.7, 'swish')
    ev(CUT_T[1], 'cut_land', 0.8, 'hit')
    evd(REWIND, 'rewind2', 0.6, 'tr_rewind', dur=0.45)

    # ================= the dig: chunks fly up and away
    for (nm, k, j, c) in DIG:
        t0 = DIG_T[k] + 0.02 * j

        def df(t, t0=t0, c=c, j=j):
            if REST or t < REWIND:
                return I4, False
            if t < t0:
                return I4, True
            a = t - t0
            if a > 0.55:
                return I4, False
            u = a / 0.55
            p = c + np.array([(j - 3.5) * 0.35 * u, 2.5 * u, 4.0 * u * (1.5 - 0.6 * u)])
            rot = R('x', 0.9 * u * (1 if j % 2 else -1)) @ R('y', 0.6 * u)
            s = 1.0 - 0.95 * smooth(c01((u - 0.15) / 0.6))
            return T(*p) @ rot @ S(s, s, s) @ T(*(-c)), True
        tl.custom(nm, df)
    for k, t0 in enumerate(DIG_T):
        ev(t0 + 0.03, f'dig{k}', 0.6 + 0.06 * k, 'thud')
    ev(DIG_T[-1] + 0.3, 'pit_done', 0.7, 'deep')
    tl.custom('pitw', vis_fn(lambda t: (not REST) and REWIND <= t and remap(t) < BFILL_T + 0.5))

    def ghost_f(k):
        def f(t):
            if REST or t < GHOST[0] or t >= GHOST[2]:
                return I4, False
            t0 = GHOST[0] if k == 0 else GHOST[1]
            s = pop_s(t, t0, 0.22)
            if s <= 0:
                return I4, False
            piv = (0.0, 2.0, 0.0 if k == 0 else -1.95)
            return about(piv, S(1, 1, s)), True
        return f
    for k in range(2):
        tl.custom(f'ghost{k}', ghost_f(k)); tl.custom(f'ghost{k}e', ghost_f(k))
    evd(GHOST[0] + 0.05, 'ghost0', 0.45, 'pop', f0=420)
    evd(GHOST[1] + 0.05, 'ghost1', 0.6, 'pop', f0=520)
    evd(GHOST[1] + 0.15, 'twice', 0.6, 'ding', note=84)

    # ================= the concrete box
    def drop_f(t1, dur, h, bounce=0.03):
        def f(t):
            tt = remap(t)
            if REST:
                return I4, True
            if tt < t1 - dur:
                return I4, False
            return T(0, 0, land_z(tt, t1, dur, h, bounce)), True
        return f
    frontify('floor', drop_f(FLOOR_T, 0.32, 3.0))
    tl.custom('gbed', vis_fn(lambda t: built(t, FLOOR_T - 0.3)))
    evd(FLOOR_T, 'floor', 0.85, 'clunk', f0=44)
    ev(FLOOR_T + 0.01, 'floor_hit', 0.5, 'hit')

    def cage_f(t0, t1, piv_z):
        def f(t):
            tt = remap(t)
            if REST:
                return I4, False
            if tt < t0:
                return I4, False
            u = c01((tt - t0) / (t1 - t0))
            s = max(0.02, eob(u, 0.6))
            vis = tt < (ROOF_T + 0.05 if piv_z < -2 else PWALL_T[1] + 0.35) or xr_box(t) > 0 or xr_pool(t) > 0
            return about((0, 2.0, piv_z), S(1, 1, s)), vis
        return f
    tl.custom('bcage', cage_f(*BCAGE_T, FSZ))
    for k in range(6):
        evd(BCAGE_T[0] + 0.07 * k, f'bcage{k}', 0.35, 'tink', freq=2200 + 120 * k)
    for s_, t1 in enumerate(BWALL_T):
        zb = FZ + (CZ - FZ) * s_ / WALL_STAGES
        frontify(f'bw{s_}', (lambda t1=t1: (lambda t: (_rise(t, t1), built(t, t1 - 0.30))))())
        evd(t1, f'bw{s_}', 0.7 + 0.05 * s_, 'clunk', f0=48 + 8 * s_)
    tl.custom('rin', vis_fn(lambda t: built(t, ROOF_T)))
    tl.custom('rin_f', vis_fn(lambda t: built(t, ROOF_T) and front_on(t)))
    frontify('roof', drop_f(ROOF_T, 0.30, 2.2))
    evd(ROOF_T, 'roof', 0.95, 'clunk', f0=68)
    ev(ROOF_T + 0.01, 'roof_hit', 0.6, 'hit')
    evd(GLOW_T, 'glow', 0.5, 'bip')
    evd(GLOW_T + 0.05, 'glow_ding', 0.5, 'ding', note=88)

    # ================= the pool shell
    tl.custom('bfill', vis_fn(lambda t: built(t, BFILL_T)))
    tl.custom('bfill_c', vis_fn(lambda t: built(t, BFILL_T) and not built(t, STEP_T[0])))
    ev(BFILL_T, 'bfill', 0.5, 'thud')
    tl.custom('pcage', cage_f(*PCAGE_T, PFZ - 0.15))
    for k in range(6):
        evd(PCAGE_T[0] + 0.065 * k, f'pcage{k}', 0.35, 'tink', freq=2500 + 110 * k)
    frontify('pslab', drop_f(PWALL_T[0], 0.26, 1.0))
    for s_, t1 in enumerate(PWALL_T):
        frontify(f'pw{s_}', drop_f(t1, 0.26, 1.2, 0.02))
        ev(t1, f'pw{s_}', 0.7 + 0.08 * s_, 'thud')
    n = len(TILE_PANELS)
    for q, (nm, xk) in enumerate(sorted(TILE_PANELS, key=lambda e: -e[1])):
        t0 = TILE_T[0] + (TILE_T[1] - TILE_T[0]) * q / (n - 1)

        def tf(t, t0=t0):
            tt = remap(t)
            if REST:
                return I4, True
            s = pop_s(tt, t0, 0.16)
            if s <= 0:
                return I4, False
            return T(0, 0, 0.7 * (1 - min(1.0, s))), True
        frontify(nm, tf)
        evd(t0 + 0.03, f'tile{q}', 0.35, 'tink', freq=2300 + 90 * q)
    frontify('coping', drop_f(COP_T, 0.2, 0.5, 0.02))
    ev(COP_T, 'coping', 0.6, 'clack')

    # ================= the window: ring, dome, x-ray cut, the hand
    tl.custom('ring', lambda t: (T(0, 0, land_z(remap(t), RING_T, 0.2, 0.4)), built(t, RING_T - 0.2)))
    ev(RING_T, 'ring', 0.5, 'tink')

    def dome_f(half):
        def f(t):
            tt = remap(t)
            if not REST and tt < DOME_T0:
                return I4, False
            v = True
            if half == 's' and (not REST) and DCUT[0] <= t < DCUT[1]:
                v = False
            if half in ('cut', 'out'):
                v = (not REST) and DCUT[0] <= t < DCUT[1]
            return T(0, 0, dome_dz(t)), v
        return f
    tl.custom('dome_n', dome_f('n')); tl.custom('dome_s', dome_f('s'))
    tl.custom('dome_cut', dome_f('cut')); tl.custom('dome_out', dome_f('out'))
    evd(DOME_T0 + 0.05, 'dome_in', 0.45, 'swish')
    evd(DOME_LAND, 'dome', 0.9, 'clunk', f0=60)
    ev(DOME_LAND + 0.01, 'dome_hit', 0.6, 'hit')
    evd(DCUT[0] + 0.02, 'xray', 0.5, 'swish')
    evd(DCUT[0] + 0.10, 'xray_pop', 0.45, 'pop', f0=380)
    HR = np.eye(4); HR[:3, :3] = np.array([[0, -1, 0], [0, 0, -1], [1, 0, 0]], float).T    # palm up, fingers east
    HR[:3, :3] = np.array([[0, 0, 1], [-1, 0, 0], [0, -1, 0]], float)
    z_in = DOME_CZ + DOME_RS - DOME_T                  # the dome's inner crown
    tilt = math.radians(36)
    fd = np.array([math.cos(tilt), 0.0, math.sin(tilt)])
    wrist = np.array([WX + 0.02, WY + 0.045, z_in - 0.012]) - 0.185 * fd

    def hand_f(t):
        if REST or t < HAND_T[0] or t >= DCUT[1]:
            return I4, False
        u = c01((t - HAND_T[0]) / (HAND_T[1] - HAND_T[0]))
        k = 1 - eoc(u)
        p = wrist - fd * 0.40 * k + np.array([0, 0, dome_dz(t)])
        return T(*p) @ R('y', -tilt) @ HR, True
    tl.custom('hand', hand_f)
    evd(HAND_T[0] + 0.02, 'hand_in', 0.35, 'swish')
    evd(HAND_T[1] + 0.02, 'hand_ding', 0.7, 'ding', note=86)

    # ================= the water, the pressure arrows
    def wtop_f(t):
        lv = water_level(t)
        if lv <= PFZ + 0.005:
            return I4, False
        return T(0, 0, lv), True
    tl.custom('wtop', wtop_f)

    def wsec_f(t):
        lv = water_level(t)
        if lv <= PFZ + 0.005 or front_on(t):
            return I4, False
        return T(0, 0, PFZ) @ S(1, 1, lv - PFZ), True
    tl.custom('wsec', wsec_f)
    evd(FILL[1], 'fill_riser', 0.6, 'riser', len=1.45)
    evd(FILL[0] + 0.05, 'fill_gush', 0.5, 'hs_gush')
    for k in range(4):
        t0 = ARW[0] + 0.12 * k
        ang = [-0.55, -0.18, 0.18, 0.55][k]
        ax_, ay_ = WX + 0.62 * ang, WY + 0.0

        def af(t, t0=t0, ax_=ax_, ay_=ay_, k=k):
            if REST or t < t0 or t >= ARW[1]:
                return I4, False
            a = t - t0
            per = 0.75
            u = (a % per) / per
            z = PFZ + DOME_H + 0.75 - 0.45 * smooth(u) - 0.05 * (1 - math.cos(math.pi * abs(ax_ - WX) / 0.8))
            s = min(1.0, a / 0.12) * (1 - smooth(c01((u - 0.78) / 0.22)))
            if s < 0.03:
                return I4, False
            return T(ax_, ay_ - 0.02, z) @ S(1.6 * s, 1.6 * s, 1.6 * s), True
        tl.custom(f'arw{k}', af)
    evd(ARW[0] + 0.05, 'press', 0.55, 'swish')
    evd(SEAT_T, 'seat', 0.85, 'clunk', f0=56)
    evd(SEAT_T + 0.02, 'seat_ding', 0.5, 'ding', note=81)

    # ================= the stair, the shed, the door, the woman
    tl.custom('shed', lambda t: (T(0, 0, land_z(remap(t), SHED_T, 0.30, 3.5, 0.02)), built(t, SHED_T - 0.30)))
    ev(SHED_T, 'shed', 0.7, 'thud')
    for k in range(N_STEP):
        t0 = STEP_T[0] + (STEP_T[1] - STEP_T[0]) * (N_STEP - 1 - k) / (N_STEP - 1)
        piv = (ST_X0 + (k + 0.5) * TREAD, 0.5, FZ + (k + 1) * RISE)

        def sf(t, t0=t0, piv=piv):
            tt = remap(t)
            if REST:
                return I4, True
            if tt < t0 - 0.16:
                return I4, False
            return T(0, 0, land_z(tt, t0, 0.16, 0.45, 0.03)), True
        tl.custom(f'step{k}', sf)
        if k % 3 == 0:
            evd(t0 + 0.03, f'step{k}', 0.35, 'pop', f0=300 + 14 * (N_STEP - k))
    for nm in ('tun', 'rail', 'tled'):
        tl.custom(nm, vis_fn(lambda t: built(t, STEP_T[0])))

    def door_f(t):
        tt = remap(t)
        if not REST and tt < SHED_T - 0.3:
            return I4, False
        M0 = T(0, 0, land_z(tt, SHED_T, 0.30, 3.5, 0.02)) if not REST else I4
        a = 0.0
        if (not REST) and tt >= DOOR_T[0]:
            u = c01((tt - DOOR_T[0]) / (DOOR_T[1] - DOOR_T[0]))
            a = 96.0 * eoc(u)
            if tt >= 28.9:
                a = 0.0
        return M0 @ about((DOOR_X[0], SHED[2] + 0.03, 0), R('z', math.radians(-a))), True
    tl.custom('door', door_f)
    ev(DOOR_T[0], 'door_click', 0.6, 'click')
    evd(DOOR_T[0] + 0.05, 'door_creak', 0.3, 'creak', dur=0.5)
    sw = mk(wm_state, {})
    WM.animate(tl, pose=lambda t: sw(t)[0], M=lambda t: sw(t)[1], visible=lambda t: sw(t)[2])
    for k in range(4):
        ev(WALK1[0] + 0.15 + 0.25 * k, f'wstep{k}', 0.22, 'pip')
    for k in range(5):
        ev(WALK2[0] + 0.15 + 0.28 * k, f'sstep{k}', 0.25, 'pluck_step', )
        tl.events[-1].update(note=4 - k)
    ss = mk(sw_state, {})
    SW.animate(tl, pose=lambda t: ss(t)[0], M=lambda t: ss(t)[1], visible=lambda t: ss(t)[2])

    # bubbles from the swimmer (hook and payoff)
    rngb = np.random.default_rng(5)
    specs = [(0.05 + 0.08 * k, rngb.uniform(-0.2, 0.2, 2)) for k in range(N_BUB)]

    def bub_f(k):
        t0, off = specs[k]

        def f(t):
            for base in (0.0, 37.3):
                a = t - (base + t0)
                if 0 <= a < 1.4 and not REST:
                    q, M, v = ss(base + t0)
                    if not v:
                        return I4, False
                    head = (M @ np.array([0, 0, 1.5, 1.0]))[:3]
                    p = head + np.array([off[0], off[1], 0.55 * a + 0.05 * math.sin(9 * a + k)])
                    if p[2] > WTOP - 0.02:
                        return I4, False
                    g = 0.6 + 0.8 * a
                    return T(*p) @ S(g, g, g), True
            return I4, False
        return f
    for k in range(N_BUB):
        tl.custom(f'bub{k}', bub_f(k))

    # ================= the room fills
    tl.custom('shelf', lambda t: tl_slide(remap(t), (SHELF_T - 0.26, SHELF_T), (0, -2.4, 0)))
    ev(SHELF_T, 'shelf', 0.8, 'clunk')
    evd(SHELF_T + 0.01, 'shelf_hit', 0.4, 'hit')

    def popf(t0, piv, dur=0.20):
        piv = np.array(piv, float)

        def f(t):
            tt = remap(t)
            if REST:
                return I4, True
            s = pop_s(tt, t0, dur)
            if s <= 0.0:
                return I4, False
            return about(tuple(piv), S(s, s, s)), True
        return f
    groups = {'books': [], 'mixed': [], 'boxes': [], 'basket': [], 'folded': []}
    for (nm, ti, c, r, kind) in SH_CELLS:
        groups[kind].append((nm, ti, c, r))
    seq = []
    bk = sorted(groups['books'] + groups['mixed'], key=lambda e: (-e[3], e[1], e[2]))
    for q, e in enumerate(bk):
        seq.append((e[0], BOOK_T[0] + (BOOK_T[1] - BOOK_T[0]) * q / max(1, len(bk) - 1), 'pop'))
    bb = sorted(groups['boxes'], key=lambda e: (e[1], e[2]))
    for q, e in enumerate(bb):
        seq.append((e[0], BASK_T[0] + 0.32 * (BASK_T[1] - BASK_T[0]) * q / max(1, len(bb) - 1) + 0.30, 'pop'))
    fo = sorted(groups['folded'], key=lambda e: (e[3], e[1]))
    for q, e in enumerate(fo):
        seq.append((e[0], FOLD_T[0] + (FOLD_T[1] - FOLD_T[0]) * q / max(1, len(fo) - 1), 'fold'))
    for q, (nm, t0, kind) in enumerate(seq):
        lo, hi = rk.bounds(nm) if nm in rk.INST else (np.zeros(3), np.zeros(3))
        if kind == 'fold':
            cus(nm, (lambda t0=t0, lo=lo: (lambda t: (T(0, 0, land_z(remap(t), t0, 0.22, 0.55, 0.03)), built(t, t0 - 0.22))))())
            evd(t0, f'fold{q}', 0.4, 'swish')
            evd(t0 + 0.01, f'foldp{q}', 0.3, 'pop', f0=280 + 30 * (q % 6))
        else:
            cus(nm, popf(t0, ((lo[0] + hi[0]) / 2, SH_Y0, lo[2]), 0.2))
            if q % 2 == 0:
                evd(t0 + 0.04, f'bp{q}', 0.4, 'pop', f0=300 + 12 * (q % 20))
    for q in range(4):
        t0 = BASK_T[0] + 0.09 * q
        xa, xb = TOWERS[[0, 0, 1, 1][q]]
        cols = np.linspace(xa, xb, 4)
        c = [0, 1, 1, 2][q]
        cus(f'bas{q}', popf(t0, (0.5 * (cols[c] + cols[c + 1]), SH_Y0 + 0.19, FZ + 0.08), 0.2))
        evd(t0 + 0.04, f'bas{q}', 0.45, 'pop', f0=260 + 40 * q)
    cus('bed', lambda t: (T(0, 0, land_z(remap(t), BED_T, 0.26, 1.2, 0.03)), built(t, BED_T - 0.26)))
    ev(BED_T, 'bed', 0.75, 'thud')
    cus('duvet', lambda t: (T(0, 0, land_z(remap(t), DUV_T, 0.22, 0.6, 0.02)), built(t, DUV_T - 0.22)))
    evd(DUV_T, 'duvet', 0.5, 'swish')
    cus('pillows', popf(DUV_T + 0.12, (0.0, BED[3] - 0.3, MAT_Z), 0.2))
    ev(DUV_T + 0.15, 'pillows', 0.4, 'boing')
    cus('rug', lambda t: (about((RUG[0], 0, FZ), S(max(0.02, eoc(c01((remap(t) - RUG_T + 0.3) / 0.3))), 1, 1)), built(t, RUG_T - 0.3)))
    evd(RUG_T, 'rug', 0.5, 'swish')
    cus('cab', lambda t: (T(0, 0, land_z(remap(t), CAB_T, 0.24, 0.9, 0.03)), built(t, CAB_T - 0.24)))
    ev(CAB_T, 'cab', 0.6, 'clunk')
    for q, nm in enumerate(['cg0_0', 'cg0_1', 'cg1_0', 'cg1_1', 'cab_top', 'lamp', 'lamp_sh', 'pplant']):
        t0 = CAB_T + 0.10 + 0.06 * q
        lo, hi = rk.bounds(nm) if nm in rk.INST else (np.array([CAB[0], CAB[2], CAB_Z]),) * 2
        cus(nm, popf(t0, ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]), 0.18))
        if q % 2 == 0:
            evd(t0 + 0.03, f'cabp{q}', 0.4, 'pop', f0=420 + 30 * q)
    cus('lamp_on', lambda t: (I4, lamp_on(t) > 0.5))
    f_sh = tl.anims.get('lamp_sh')
    if f_sh is not None:
        tl.custom('lamp_sh', lambda t, f_sh=f_sh: (f_sh(t)[0], f_sh(t)[1] and lamp_on(t) < 0.5))
    cus('fplant', popf(RUG_T + 0.18, (RX0 + 0.35, 3.25, FZ), 0.2))
    evd(RUG_T + 0.2, 'fplant', 0.4, 'pop', f0=360)
    # the sofa, its drawers
    sofa_f = lambda t: (T(0, 0, land_z(remap(t), SOFA_T, 0.26, 1.1, 0.03)), built(t, SOFA_T - 0.26))
    cus('sofa', sofa_f)
    cus('sofa_c', sofa_f)
    ev(SOFA_T, 'sofa', 0.7, 'thud')

    def drawer_f(k):
        a, b = DR_T[k]

        def f(t):
            tt = remap(t)
            if not REST and tt < SOFA_T - 0.26:
                return I4, False
            M0 = T(0, 0, land_z(tt, SOFA_T, 0.26, 1.1, 0.03)) if not REST else I4
            o = 0.0
            if (not REST) and a <= tt < DR_CLOSE:
                u = c01((tt - a) / (b - a))
                o = 0.62 * eob(u, 0.5)
            return M0 @ T(o, 0, 0), True
        return f
    for k in range(2):
        cus(f'dr{k}', drawer_f(k)); cus(f'dr{k}c', drawer_f(k))
        evd(DR_T[k][0] + 0.02, f'dr{k}', 0.55, 'swish')
        evd(DR_T[k][1], f'drc{k}', 0.6, 'clunk', f0=84)
    ev(LAMP_T, 'lamp', 0.7, 'click')
    x0c, x1c, y0c, y1c = CAB

    def cdoor_f(k):
        hy = y0c + 0.004 if k == 0 else y1c - 0.004
        sg = 1 if k == 0 else -1

        def f(t):
            tt = remap(t)
            if not REST and tt < CAB_T - 0.24:
                return I4, False
            M0 = T(0, 0, land_z(tt, CAB_T, 0.24, 0.9, 0.03)) if not REST else I4
            a = 0.0
            if (not REST) and CDOOR_T[0] <= tt < 36.95:
                u = c01((tt - CDOOR_T[0]) / (CDOOR_T[1] - CDOOR_T[0]))
                a = 100.0 * eob(u, 0.5)
            return M0 @ about((x0c - 0.013, hy, 0), R('z', math.radians(sg * a))), True
        return f
    for k in range(2):
        tl.custom(f'cdoor{k}', cdoor_f(k))
    evd(CDOOR_T[0] + 0.02, 'cdoor', 0.5, 'swish')
    ev(CDOOR_T[1], 'cdoor_clack', 0.5, 'clack')

    def bdr_f(t):
        tt = remap(t)
        if not REST and tt < BED_T - 0.26:
            return I4, False
        M0 = T(0, 0, land_z(tt, BED_T, 0.26, 1.2, 0.03)) if not REST else I4
        o = 0.0
        if (not REST) and BDR_T[0] <= tt < 36.9:
            o = 0.46 * eob(c01((tt - BDR_T[0]) / (BDR_T[1] - BDR_T[0])), 0.5)
        return M0 @ T(0, -o, 0), True
    tl.custom('bdr', bdr_f)
    evd(BDR_T[0] + 0.02, 'bdr', 0.45, 'swish')
    evd(BDR_T[1], 'bdr_c', 0.5, 'clunk', f0=90)
    evd(LAMP_T + 0.04, 'lamp_ding', 0.4, 'chime2')
    # the payoff and the cuts
    ev(PAYOFF, 'payoff', 1.0, 'hit')
    evd(PAYOFF + 0.2, 'pay_whoosh', 0.4, 'swish')
    for k in range(5):
        evd(PAYOFF + 0.35 + 0.13 * k, f'pbub{k}', 0.25, 'hs_drip', note=(k * 2) % 5)
    for tc in CUTS:
        evd(tc, f'cut{tc}', 0.45, 'cut', len=0.22)
    hide = [h for h in os.environ.get('PH_HIDE', '').split(',') if h]
    for nm in list(rk.ORDER):
        if any(nm.startswith(h) for h in hide):
            tl.custom(nm, lambda t: (I4, False))
    return tl


def _rise(t, t1):
    """A wall stage rises out of the ground below its place (a crisp landing at t1)."""
    tt = remap(t)
    if REST or tt >= t1:
        tau = tt - t1 if not REST else 1.0
        return T(0, 0, 0.02 * math.exp(-tau / 0.05) * math.sin(math.pi * min(tau, 0.12) / 0.12) if tau < 0.3 else 0.0)
    u = c01((tt - (t1 - 0.30)) / 0.30)
    return T(0, 0, -0.9 * (1 - eoc(u)))


def _front_M(t):
    if REST:
        return I4, False
    if t < CUT_T[0]:
        return I4, True
    if t < CUT_T[1]:
        u = (t - CUT_T[0]) / (CUT_T[1] - CUT_T[0])
        return T(0, -2.0 * u * u, -9.0 * u * u), True
    return I4, front_on(t)


def music_cfg():
    M = dict(drop_at=0, chords=[[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62]],
             roots=[45, 41, 43, 40], pluck_bars=[0, 1], riser=False)
    M.update(pluck_bars='all', mute=[[PAYOFF - 0.25, PAYOFF]])
    return dict(bpm=BPM, MUSIC=M)


# ------------------------------------------------------------------------------------------- Blender shading (world_hook)
def _nodes(m):
    nt = m.node_tree
    return nt, nt.nodes, nt.links


def _key_series(sock, fn, nfr, fps, eps=1e-4):
    last = None
    vals = [round(float(fn(f / fps)), 4) for f in range(nfr)]
    for f in range(nfr):
        v = vals[f]
        if f == 0 or f == nfr - 1 or v != vals[f - 1] or v != vals[f + 1]:
            sock.default_value = v
            sock.keyframe_insert('default_value', frame=f + 1)


def _card_shader(m, col, emis, k_alpha=0.75, noise=4.0):
    nt, N, L = _nodes(m)
    N.clear()
    o = N.new('ShaderNodeOutputMaterial'); tr = N.new('ShaderNodeBsdfTransparent')
    df = N.new('ShaderNodeBsdfPrincipled')
    df.inputs['Base Color'].default_value = (*col, 1.0); df.inputs['Roughness'].default_value = 1.0
    df.inputs['Emission Color'].default_value = (*col, 1.0); df.inputs['Emission Strength'].default_value = emis
    tc = N.new('ShaderNodeTexCoord')
    ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 0.5
    mr.inputs['To Min'].default_value = 1.0; mr.inputs['To Max'].default_value = 0.0
    pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 1.6
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = noise; nz.inputs['Detail'].default_value = 4.0
    m1 = N.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'
    m2 = N.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; m2.inputs[1].default_value = 1.4 * k_alpha
    mc = N.new('ShaderNodeMath'); mc.operation = 'MINIMUM'; mc.inputs[1].default_value = 0.92
    mx = N.new('ShaderNodeMixShader')
    L.new(tc.outputs['Object'], ln.inputs[0]); L.new(ln.outputs['Value'], mr.inputs['Value'])
    L.new(mr.outputs['Result'], pw.inputs[0]); L.new(tc.outputs['Object'], nz.inputs['Vector'])
    L.new(pw.outputs['Value'], m1.inputs[0]); L.new(nz.outputs['Fac'], m1.inputs[1])
    L.new(m1.outputs['Value'], m2.inputs[0]); L.new(m2.outputs['Value'], mc.inputs[0])
    L.new(mc.outputs['Value'], mx.inputs['Fac'])
    L.new(tr.outputs['BSDF'], mx.inputs[1]); L.new(df.outputs['BSDF'], mx.inputs[2])
    L.new(mx.outputs['Shader'], o.inputs['Surface'])


def _glass_shader(m, tint=(0.88, 0.93, 0.95), rough=0.03, edge=None):
    nt, N, L = _nodes(m)
    N.clear()
    o = N.new('ShaderNodeOutputMaterial')
    tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (*tint, 1.0)
    gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = rough
    fr = N.new('ShaderNodeFresnel'); fr.inputs['IOR'].default_value = 1.5
    mx = N.new('ShaderNodeMixShader')
    L.new(fr.outputs['Fac'], mx.inputs['Fac']); L.new(tr.outputs['BSDF'], mx.inputs[1]); L.new(gl.outputs['BSDF'], mx.inputs[2])
    if edge is not None:                           # a faint blue edge tint where the surface is seen edge-on
        lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.3
        em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*edge, 1.0); em.inputs['Strength'].default_value = 0.5
        ad = N.new('ShaderNodeAddShader')
        mm = N.new('ShaderNodeMixShader')
        tr2 = N.new('ShaderNodeBsdfTransparent')
        L.new(lw.outputs['Facing'], mm.inputs['Fac']); L.new(tr2.outputs['BSDF'], mm.inputs[1]); L.new(em.outputs['Emission'], mm.inputs[2])
        L.new(mx.outputs['Shader'], ad.inputs[0]); L.new(mm.outputs['Shader'], ad.inputs[1])
        L.new(ad.outputs['Shader'], o.inputs['Surface'])
    else:
        L.new(mx.outputs['Shader'], o.inputs['Surface'])


def _ghost_shader(m, col, emis, alpha):
    nt, N, L = _nodes(m)
    N.clear()
    o = N.new('ShaderNodeOutputMaterial')
    tr = N.new('ShaderNodeBsdfTransparent')
    em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*col, 1.0); em.inputs['Strength'].default_value = emis
    mx = N.new('ShaderNodeMixShader'); mx.inputs['Fac'].default_value = alpha
    L.new(tr.outputs['BSDF'], mx.inputs[1]); L.new(em.outputs['Emission'], mx.inputs[2])
    L.new(mx.outputs['Shader'], o.inputs['Surface'])


def _water_shader(m, nfr, fps):
    nt, N, L = _nodes(m)
    N.clear()
    o = N.new('ShaderNodeOutputMaterial')
    pr = N.new('ShaderNodeBsdfPrincipled')
    pr.inputs['Base Color'].default_value = (0.0, 0.30, 0.38, 1.0)
    pr.inputs['Roughness'].default_value = 0.03
    for nm_, v in (('IOR', 1.33), ('Specular IOR Level', 0.6)):
        if nm_ in pr.inputs:
            pr.inputs[nm_].default_value = v
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping')
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.6; nz.inputs['Detail'].default_value = 3.0
    nz2 = N.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = 5.0; nz2.inputs['Detail'].default_value = 2.0
    L.new(tc.outputs['Object'], mp.inputs['Vector']); L.new(mp.outputs['Vector'], nz.inputs['Vector'])
    L.new(mp.outputs['Vector'], nz2.inputs['Vector'])
    ad = N.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = 0.4
    L.new(nz2.outputs['Fac'], ad.inputs[0]); L.new(nz.outputs['Fac'], ad.inputs[2])
    bu = N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = 0.32; bu.inputs['Distance'].default_value = 0.05
    L.new(ad.outputs['Value'], bu.inputs['Height']); L.new(bu.outputs['Normal'], pr.inputs['Normal'])
    for f in (0, nfr - 1):
        t = f / fps
        mp.inputs['Location'].default_value = (0.12 * t, 0.07 * t, 0.05 * t)
        mp.inputs['Location'].keyframe_insert('default_value', frame=f + 1)
    tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (0.30, 0.78, 0.84, 1.0)
    mx = N.new('ShaderNodeMixShader'); mx.inputs['Fac'].default_value = 0.52
    L.new(tr.outputs['BSDF'], mx.inputs[1]); L.new(pr.outputs['BSDF'], mx.inputs[2])
    lp = N.new('ShaderNodeLightPath')
    mxm = N.new('ShaderNodeMath'); mxm.operation = 'MAXIMUM'
    L.new(lp.outputs['Is Shadow Ray'], mxm.inputs[0]); L.new(lp.outputs['Is Diffuse Ray'], mxm.inputs[1])
    tr2 = N.new('ShaderNodeBsdfTransparent'); tr2.inputs['Color'].default_value = (0.80, 0.95, 1.0, 1.0)
    mx2 = N.new('ShaderNodeMixShader')
    L.new(mxm.outputs['Value'], mx2.inputs['Fac']); L.new(mx.outputs['Shader'], mx2.inputs[1]); L.new(tr2.outputs['BSDF'], mx2.inputs[2])
    # seen from below (a back face): mostly clear turquoise with a soft sheen, so the swimmer and the sky show through
    geo = N.new('ShaderNodeNewGeometry')
    tru = N.new('ShaderNodeBsdfTransparent'); tru.inputs['Color'].default_value = (0.26, 0.72, 0.82, 1.0)
    glu = N.new('ShaderNodeBsdfGlossy'); glu.inputs['Roughness'].default_value = 0.08
    L.new(bu.outputs['Normal'], glu.inputs['Normal'])
    emu = N.new('ShaderNodeEmission'); emu.inputs['Color'].default_value = (0.05, 0.55, 0.74, 1.0); emu.inputs['Strength'].default_value = 0.90
    mu = N.new('ShaderNodeMixShader'); mu.inputs['Fac'].default_value = 0.10
    L.new(tru.outputs['BSDF'], mu.inputs[1]); L.new(glu.outputs['BSDF'], mu.inputs[2])
    au = N.new('ShaderNodeAddShader'); L.new(mu.outputs['Shader'], au.inputs[0]); L.new(emu.outputs['Emission'], au.inputs[1])
    mb = N.new('ShaderNodeMixShader')
    L.new(geo.outputs['Backfacing'], mb.inputs['Fac']); L.new(mx2.outputs['Shader'], mb.inputs[1]); L.new(au.outputs['Shader'], mb.inputs[2])
    L.new(mb.outputs['Shader'], o.inputs['Surface'])


def _wsec_shader(m):
    nt, N, L = _nodes(m)
    N.clear()
    o = N.new('ShaderNodeOutputMaterial')
    tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (0.36, 0.80, 0.88, 1.0)
    em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (0.06, 0.52, 0.66, 1.0); em.inputs['Strength'].default_value = 0.36
    ad = N.new('ShaderNodeAddShader')
    L.new(tr.outputs['BSDF'], ad.inputs[0]); L.new(em.outputs['Emission'], ad.inputs[1])
    gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.04
    fr = N.new('ShaderNodeFresnel'); fr.inputs['IOR'].default_value = 1.33
    mg = N.new('ShaderNodeMixShader')
    L.new(fr.outputs['Fac'], mg.inputs['Fac']); L.new(ad.outputs['Shader'], mg.inputs[1]); L.new(gl.outputs['BSDF'], mg.inputs[2])
    lp = N.new('ShaderNodeLightPath')
    tr2 = N.new('ShaderNodeBsdfTransparent')
    mx2 = N.new('ShaderNodeMixShader')
    L.new(lp.outputs['Is Camera Ray'], mx2.inputs['Fac']); L.new(tr2.outputs['BSDF'], mx2.inputs[1]); L.new(mg.outputs['Shader'], mx2.inputs[2])
    L.new(mx2.outputs['Shader'], o.inputs['Surface'])


def _add_emission(m, strength_sock_fn, col):
    """Add an emission term (driven by a node socket) to a material's Principled BSDF."""
    nt, N, L = _nodes(m)
    pr = next((n for n in N if n.type == 'BSDF_PRINCIPLED'), None)
    if pr is None:
        return None
    pr.inputs['Emission Color'].default_value = (*col, 1.0)
    s = strength_sock_fn(N, L)
    L.new(s, pr.inputs['Emission Strength'])
    return pr


def _caustic_net(N, L, nfr, fps, proj=None, scale=2.4, width=0.06, speed=0.32):
    """A moving caustic-like net: Voronoi distance-to-edge (4D, W animated) on world position (or a projection)."""
    geo = N.new('ShaderNodeNewGeometry')
    vec = geo.outputs['Position']
    if proj is not None:
        vec = proj(N, L, vec)
    vo = N.new('ShaderNodeTexVoronoi'); vo.voronoi_dimensions = '3D'; vo.feature = 'DISTANCE_TO_EDGE'
    vo.inputs['Scale'].default_value = scale
    if proj is not None:                           # a 2D projection: time slides the third coordinate
        cb = N.new('ShaderNodeCombineXYZ')
        for f in (0, nfr - 1):
            cb.inputs['Z'].default_value = speed * f / fps
            cb.inputs['Z'].keyframe_insert('default_value', frame=f + 1)
        ad = N.new('ShaderNodeVectorMath'); ad.operation = 'ADD'
        L.new(vec, ad.inputs[0]); L.new(cb.outputs['Vector'], ad.inputs[1])
        vec = ad.outputs['Vector']
    else:                                          # world position: drift the pattern sideways and in z
        cb = N.new('ShaderNodeCombineXYZ')
        for f in (0, nfr - 1):
            cb.inputs['X'].default_value = 0.25 * speed * f / fps
            cb.inputs['Z'].default_value = 0.9 * speed * f / fps
            cb.inputs['X'].keyframe_insert('default_value', frame=f + 1)
            cb.inputs['Z'].keyframe_insert('default_value', frame=f + 1)
        ad = N.new('ShaderNodeVectorMath'); ad.operation = 'ADD'
        L.new(vec, ad.inputs[0]); L.new(cb.outputs['Vector'], ad.inputs[1])
        vec = ad.outputs['Vector']
    L.new(vec, vo.inputs['Vector'])
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = width
    mr.inputs['To Min'].default_value = 1.0; mr.inputs['To Max'].default_value = 0.0
    L.new(vo.outputs['Distance'], mr.inputs['Value'])
    return mr.outputs['Result'], geo


def _ripple_net(N, L, nfr, fps, proj, scale=2.2, width=0.055, speed=0.22):
    """Soft ripple bands (light only): thin contours of a warped, slowly moving noise, 0 between the bands."""
    geo = N.new('ShaderNodeNewGeometry')
    vec = proj(N, L, geo.outputs['Position'])
    cb = N.new('ShaderNodeCombineXYZ')
    for f in (0, nfr - 1):
        cb.inputs['Z'].default_value = speed * f / fps
        cb.inputs['Z'].keyframe_insert('default_value', frame=f + 1)
    ad = N.new('ShaderNodeVectorMath'); ad.operation = 'ADD'
    L.new(vec, ad.inputs[0]); L.new(cb.outputs['Vector'], ad.inputs[1])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 1.5
    if 'Distortion' in nz.inputs:
        nz.inputs['Distortion'].default_value = 0.9
    L.new(ad.outputs['Vector'], nz.inputs['Vector'])
    sb = N.new('ShaderNodeMath'); sb.operation = 'SUBTRACT'; sb.inputs[1].default_value = 0.5
    L.new(nz.outputs['Fac'], sb.inputs[0])
    ab = N.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; L.new(sb.outputs['Value'], ab.inputs[0])
    mr = N.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'
    mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = width
    mr.inputs['To Min'].default_value = 1.0; mr.inputs['To Max'].default_value = 0.0
    L.new(ab.outputs['Value'], mr.inputs['Value'])
    return mr.outputs['Result'], geo


def _window_proj(N, L, pos):
    """Project a world position from a point above the window: (p.xy - w.xy) / (wz - p.z), so the net spreads in a cone."""
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(pos, sep.inputs['Vector'])
    dz = N.new('ShaderNodeMath'); dz.operation = 'SUBTRACT'; dz.inputs[0].default_value = -0.9
    L.new(sep.outputs['Z'], dz.inputs[1])
    mxz = N.new('ShaderNodeMath'); mxz.operation = 'MAXIMUM'; mxz.inputs[1].default_value = 0.25
    L.new(dz.outputs['Value'], mxz.inputs[0])
    dx = N.new('ShaderNodeMath'); dx.operation = 'SUBTRACT'; dx.inputs[1].default_value = WIN[0]
    dy = N.new('ShaderNodeMath'); dy.operation = 'SUBTRACT'; dy.inputs[1].default_value = WIN[1]
    L.new(sep.outputs['X'], dx.inputs[0]); L.new(sep.outputs['Y'], dy.inputs[0])
    qx = N.new('ShaderNodeMath'); qx.operation = 'DIVIDE'; qy = N.new('ShaderNodeMath'); qy.operation = 'DIVIDE'
    L.new(dx.outputs['Value'], qx.inputs[0]); L.new(mxz.outputs['Value'], qx.inputs[1])
    L.new(dy.outputs['Value'], qy.inputs[0]); L.new(mxz.outputs['Value'], qy.inputs[1])
    cmb = N.new('ShaderNodeCombineXYZ')
    L.new(qx.outputs['Value'], cmb.inputs['X']); L.new(qy.outputs['Value'], cmb.inputs['Y'])
    return cmb.outputs['Vector']


def _room_caustics(m, nfr, fps, gain):
    """The rippling pool light on the room's walls, ceiling and floor: a projected net, brightest under the window."""
    def sock(N, L):
        net, geo = _ripple_net(N, L, nfr, fps, _window_proj)
        # cone falloff: r = |p.xy - w.xy| / (wz - p.z)
        sep = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'], sep.inputs['Vector'])
        dx = N.new('ShaderNodeMath'); dx.operation = 'SUBTRACT'; dx.inputs[1].default_value = WIN[0]
        dy = N.new('ShaderNodeMath'); dy.operation = 'SUBTRACT'; dy.inputs[1].default_value = WIN[1]
        L.new(sep.outputs['X'], dx.inputs[0]); L.new(sep.outputs['Y'], dy.inputs[0])
        cx = N.new('ShaderNodeCombineXYZ'); L.new(dx.outputs['Value'], cx.inputs['X']); L.new(dy.outputs['Value'], cx.inputs['Y'])
        ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L.new(cx.outputs['Vector'], ln.inputs[0])
        dz = N.new('ShaderNodeMath'); dz.operation = 'SUBTRACT'; dz.inputs[0].default_value = -0.9
        L.new(sep.outputs['Z'], dz.inputs[1])
        mxz = N.new('ShaderNodeMath'); mxz.operation = 'MAXIMUM'; mxz.inputs[1].default_value = 0.25
        L.new(dz.outputs['Value'], mxz.inputs[0])
        r = N.new('ShaderNodeMath'); r.operation = 'DIVIDE'; L.new(ln.outputs['Value'], r.inputs[0]); L.new(mxz.outputs['Value'], r.inputs[1])
        fo = N.new('ShaderNodeMapRange'); fo.inputs['From Min'].default_value = 0.3; fo.inputs['From Max'].default_value = 2.2
        fo.inputs['To Min'].default_value = 1.0; fo.inputs['To Max'].default_value = 0.12
        L.new(r.outputs['Value'], fo.inputs['Value'])
        # only inside the room (below the ceiling, above the floor) and only when the pool is full
        lz = N.new('ShaderNodeMath'); lz.operation = 'LESS_THAN'; lz.inputs[1].default_value = CZ + 0.01
        L.new(sep.outputs['Z'], lz.inputs[0])
        inx = N.new('ShaderNodeMath'); inx.operation = 'LESS_THAN'; inx.inputs[1].default_value = RX1 + 0.05
        ax = N.new('ShaderNodeMath'); ax.operation = 'ABSOLUTE'; L.new(sep.outputs['X'], ax.inputs[0]); L.new(ax.outputs['Value'], inx.inputs[0])
        m1 = N.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'; L.new(net, m1.inputs[0]); L.new(fo.outputs['Result'], m1.inputs[1])
        m2 = N.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; L.new(m1.outputs['Value'], m2.inputs[0]); L.new(lz.outputs['Value'], m2.inputs[1])
        m3 = N.new('ShaderNodeMath'); m3.operation = 'MULTIPLY'; L.new(m2.outputs['Value'], m3.inputs[0]); L.new(inx.outputs['Value'], m3.inputs[1])
        val = N.new('ShaderNodeValue')
        _key_series(val.outputs[0], lambda t: gain * c01((water_level(t) - PFZ) / (WTOP - PFZ)) * room_on(t), nfr, fps)
        m4 = N.new('ShaderNodeMath'); m4.operation = 'MULTIPLY'; L.new(m3.outputs['Value'], m4.inputs[0]); L.new(val.outputs[0], m4.inputs[1])
        return m4.outputs['Value']
    _add_emission(m, sock, (0.78, 0.92, 1.0))


def _pool_caustics(m, nfr, fps, gain=0.5):
    """Tiles under the water: a moving caustic net and a soft aqua tint, masked to below the water level."""
    nt, N, L = _nodes(m)
    pr = next((n for n in N if n.type == 'BSDF_PRINCIPLED'), None)
    if pr is None:
        return
    net, geo = _caustic_net(N, L, nfr, fps, scale=2.0, width=0.07, speed=0.35)
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'], sep.inputs['Vector'])
    val = N.new('ShaderNodeValue')
    _key_series(val.outputs[0], lambda t: water_level(t) - 0.02, nfr, fps)
    lt = N.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'
    L.new(sep.outputs['Z'], lt.inputs[0]); L.new(val.outputs[0], lt.inputs[1])
    gt = N.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = PFZ - 0.05
    L.new(sep.outputs['Z'], gt.inputs[0])
    mask = N.new('ShaderNodeMath'); mask.operation = 'MULTIPLY'; L.new(lt.outputs['Value'], mask.inputs[0]); L.new(gt.outputs['Value'], mask.inputs[1])
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; L.new(net, mul.inputs[0]); L.new(mask.outputs['Value'], mul.inputs[1])
    mul2 = N.new('ShaderNodeMath'); mul2.operation = 'MULTIPLY'; mul2.inputs[1].default_value = gain
    L.new(mul.outputs['Value'], mul2.inputs[0])
    pr.inputs['Emission Color'].default_value = (0.62, 0.95, 1.0, 1.0)
    L.new(mul2.outputs['Value'], pr.inputs['Emission Strength'])
    lk = pr.inputs['Base Color'].links
    src = lk[0].from_socket if lk else None
    tint = N.new('ShaderNodeMix'); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    f2 = N.new('ShaderNodeMath'); f2.operation = 'MULTIPLY'; f2.inputs[1].default_value = 0.85
    L.new(mask.outputs['Value'], f2.inputs[0]); L.new(f2.outputs['Value'], tint.inputs['Factor'])
    if src is not None:
        L.new(src, tint.inputs[6])
    else:
        tint.inputs[6].default_value = pr.inputs['Base Color'].default_value
    tint.inputs[7].default_value = (0.42, 0.84, 0.92, 1.0)
    L.new(tint.outputs[2], pr.inputs['Base Color'])


def xr_roof(t):
    """The roof slab goes see-through for the hand shot, so the forearm shows rising through the ring."""
    if REST:
        return 0.0
    a, b = 20.12, 21.45
    if a <= t < b:
        return max(xr_box(t), 0.82 * smooth(c01((t - a) / 0.12)))
    return xr_box(t)


def xr_pieces():
    box_ = [f'bw{s}' for s in range(WALL_STAGES)] + ['floor']
    pool_ = ['pw0', 'pw1', 'pslab']
    return box_, pool_


def world_hook(bpy, sc, world):
    """Blender only: HDRI sky, water, the water section, caustics, glass, ghost and arrow glow, x-ray fades, exposure."""
    fps = sc.render.fps
    nfr = sc.frame_end
    if sc.camera is not None:
        sc.camera.data.clip_end = 2000.0
        sc.camera.data.clip_start = 0.02
    if ph is not None:
        path = os.path.join(ph.ASSETS, 'hdri', f'{HDRI}_1k.hdr')
        if not os.path.exists(path):
            os.makedirs(os.path.dirname(path), exist_ok=True)
            url = ph._pick(ph.files(HDRI)['hdri'], '1k')['hdr']['url']
            ph._get(url, path)
        img = bpy.data.images.load(path)
        px_ = np.array(img.pixels[:], np.float32).reshape(img.size[1], img.size[0], 4)[..., :3].sum(-1)
        iy, ix = np.unravel_index(int(px_.argmax()), px_.shape)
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
        wt = float(os.environ.get('BP_WARM', '0.6'))
        lp = nt.nodes.new('ShaderNodeLightPath'); mulc = nt.nodes.new('ShaderNodeMix'); mulc.data_type = 'RGBA'
        mulc.blend_type = 'MULTIPLY'; mulc.inputs['Factor'].default_value = 1.0
        mulc.inputs[7].default_value = (1.0 + 0.14 * wt, 1.0 + 0.01 * wt, 1.0 - 0.16 * wt, 1.0)
        mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
        nt.links.new(env.outputs['Color'], mulc.inputs[6])
        nt.links.new(lp.outputs['Is Diffuse Ray'], mix.inputs['Factor'])
        nt.links.new(env.outputs['Color'], mix.inputs[6]); nt.links.new(mulc.outputs[2], mix.inputs[7])
        sky = nt.nodes.new('ShaderNodeMix'); sky.data_type = 'RGBA'; sky.blend_type = 'MULTIPLY'
        sky.inputs['Factor'].default_value = 1.0; sky.inputs[7].default_value = (0.50, 0.58, 0.70, 1.0)
        nt.links.new(mix.outputs[2], sky.inputs[6])
        cam = nt.nodes.new('ShaderNodeMix'); cam.data_type = 'RGBA'
        nt.links.new(lp.outputs['Is Camera Ray'], cam.inputs['Factor'])
        nt.links.new(mix.outputs[2], cam.inputs[6]); nt.links.new(sky.outputs[2], cam.inputs[7])
        nt.links.new(cam.outputs[2], bg.inputs['Color'])
        bg.inputs['Strength'].default_value = float(os.environ.get('BP_HDRI', '1.5'))
        print(f'world_hook: {HDRI}, rotation {math.degrees(rot):.1f} deg', flush=True)
    m = bpy.data.materials.get('water')
    if m is not None:
        _water_shader(m, nfr, fps)
    m = bpy.data.materials.get('wsec')
    if m is not None:
        _wsec_shader(m)
    for nm in ('tile', 'tile_line'):
        m = bpy.data.materials.get(nm)
        if m is not None:
            _pool_caustics(m, nfr, fps, 0.45)
            if hasattr(m, 'emission_sampling'):
                m.emission_sampling = 'NONE'
    for nm, g in (() if os.environ.get('PH_NOCAUST') else (('wall_in', 0.22), ('ceil_in', 0.20), ('oakfloor', 0.18))):
        m = bpy.data.materials.get(nm)
        if m is not None:
            _room_caustics(m, nfr, fps, g)
            if hasattr(m, 'emission_sampling'):
                m.emission_sampling = 'NONE'           # seen, not sampled as a light (it halved the render time)
    for nm in ('glass',):
        m = bpy.data.materials.get(nm)
        if m is not None:
            _glass_shader(m)
    m = bpy.data.materials.get('acrylic')
    if m is not None:
        _glass_shader(m, tint=(0.93, 0.97, 0.99), rough=0.02, edge=(0.45, 0.70, 0.95))
    m = bpy.data.materials.get('acr_cut')
    if m is not None:
        _ghost_shader(m, (0.22, 0.46, 0.88), 0.75, 0.97)
    for nm, col, em, a in (('ghost', (0.62, 0.82, 1.0), 0.45, 0.22), ('ghost_e', (0.62, 0.84, 1.0), 2.2, 0.9),
                           ('arrow', (0.70, 0.88, 1.0), 1.5, 0.72)):
        m = bpy.data.materials.get(nm)
        if m is not None:
            _ghost_shader(m, col, em, a)
    m = bpy.data.materials.get('dust')
    if m is not None:
        _card_shader(m, (0.82, 0.78, 0.70), 0.25, 0.75)
    # the x-ray fades on the box and pool walls (an object attribute "xa")
    box_, pool_ = xr_pieces()
    fade = {n: xr_box for n in box_}
    fade.update({n: xr_pool for n in pool_})
    fade.update({'roof': xr_box, 'roof_f': xr_box})
    mats = set()
    for o in bpy.data.objects:
        if o.name in fade and o.type == 'MESH':
            for sl in o.material_slots:
                if sl.material is not None:
                    mats.add(sl.material.name)
    for mn in mats:
        m = bpy.data.materials[mn]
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
    for o in bpy.data.objects:
        fn = fade.get(o.name)
        if fn is None:
            continue
        o['xa'] = 0.0
        vals = [round(float(fn(f / fps)), 4) for f in range(nfr)]
        for f in range(nfr):
            v = vals[f]
            if f == 0 or f == nfr - 1 or v != vals[f - 1] or v != vals[f + 1]:
                o['xa'] = v
                o.keyframe_insert('["xa"]', frame=f + 1)
    base = BLENDER['exposure']
    vals = [base + exposure_extra(f / fps) for f in range(nfr)]
    for f in range(nfr):
        v = vals[f]
        if f == 0 or f == nfr - 1 or v != vals[f - 1] or v != vals[f + 1]:
            sc.view_settings.exposure = v
            sc.keyframe_insert(data_path='view_settings.exposure', frame=f + 1)


EXPO = [(0.0, -0.28), (1.20, -0.28), (1.60, 0.0), (26.20, 0.0), (26.30, 0.15), (27.35, 0.15), (27.45, 0.0), (28.88, 0.0), (28.98, 0.38), (31.0, 0.38), (31.2, 0.28), (38.40, 0.28), (38.45, 0.0), (43.0, 0.0)]                  # (t, extra exposure) keys, tuned on look tests


def exposure_extra(t):
    ks = EXPO
    if t <= ks[0][0]:
        return ks[0][1]
    for (a, va), (b, vb) in zip(ks, ks[1:]):
        if t < b:
            return va + (vb - va) * smooth((t - a) / (b - a))
    return ks[-1][1]


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(out, exist_ok=True)
    build()
    rk.write_scene(os.path.join(out, 'scene.bin'))
    timeline().export(DUR, camera, lights, out, subframes=int(os.environ.get('ROOM_SUB', '1')))
    json.dump(music_cfg(), open(os.path.join(out, 'music.json'), 'w'))
