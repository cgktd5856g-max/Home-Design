"""How a Hole in Your Backyard Becomes a Secret Bunker (V10): a narrated explainer, 42 s, realism kit, outdoors + a whole
hidden room.

A bright back garden on a cut block of soil. The block's south face (y = 0) is a section: it cuts the hole, and later the
buried white corrugated-steel capsule, slightly south of its axis, so the packed bunker reads like a doll's house.
 1 Hook (teaser): a wooden planter slides aside at the lens, the hatch flips open, the camera dives down the shaft into the
   glowing packed bunker and pulls back out through the section. Then a rewind cut to the empty lawn.
 2 Lawn tiles pop out towards the lens; the hole drops down in steps (section).
 3 A crane lowers the capsule in; it lands with a dust puff; the access shaft lands on top.
 4 Soil layers fill back in; the lawn tiles snap back; the hatch lid and the planter cover it.
 5 X-ray: the soil fades to 25%; the air pipe pops in with its filter cap; pale-blue air streams down.
 6-7 Money shot: the empty white shell fills wall by wall (cubbies, food, water, games, a kitchen, a pegboard).
 8 Bunks swing down from the wall, a floor hatch opens on stored boxes, the table rises out of the floor.
 9 A woman climbs down the ladder.  10 Payoff: the calm garden above, her at the table with a mug below.  11 Final wide.

Units: metres. x = east, y = north, z = up, lawn at z = 0.

    ROOM_REST=1 ...   the finished garden and bunker; the camera steps through the stations (start poses; ROOM_END=1 end)
    ROOM_XRAY=1       with ROOM_REST: the soil faded (Blender)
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
                     sphere_light)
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
REST_XRAY = os.environ.get('ROOM_XRAY') == '1'
KIT = os.environ.get('NOKIT') != '1'
BLENDER_RUN = 'bpy' in sys.modules

FPS = 25
DUR = 42.0 if not REST else 30.0
BPM = 120.0
CAPTIONS = []                                    # no on-screen text
I4 = np.eye(4)

# ------------------------------------------------------------------------------------------- the site
BX0, BX1, BY0, BY1, BZ = -7.5, 7.5, 0.0, 12.0, -5.4     # the cut block
TOPSOIL, CLAY, SAND = -0.35, -2.10, -3.70          # soil layer bottoms (gravel below SAND)
HX0, HX1, HY1, HF = -4.10, 4.10, 2.70, -4.40       # the hole: x range, north edge (the section y = 0 is its south edge), floor
# the capsule: a horizontal corrugated tube along x
AY, AZ = 0.75, -2.70                               # axis (y, z): the section cuts it 0.75 m south of the axis
RO, RIB, RP, TH = 1.50, 0.028, 0.25, 0.022         # outer radius, rib amplitude, rib pitch, wall
RI = RO - TH                                       # inner radius (at mid rib)
CX0, CX1 = -3.50, 3.50                             # tube ends (end caps inside)
FZ = AZ - 1.0                                      # the bunker floor (top)
FY1 = AY + math.sqrt(RI ** 2 - 1.0 ** 2) - 0.03    # floor's north edge
PHI_CUT = math.degrees(math.acos(-AY / RO))        # the shell exists for |phi| < PHI_CUT (phi = 0 points north)
# the access shaft (square), the hatch and the planter
SX0, SX1, SY0, SY1 = 2.53, 3.37, 0.63, 1.47        # shaft inside
SW = 0.05                                          # shaft wall
COL = (2.38, 3.52, 0.48, 1.62)                     # collar square (outer)
PLANTER = (2.25, 3.65, 0.40, 1.70, 0.56)           # x0, x1, y0, y1, height
PL_SLIDE = 1.55                                    # the planter slides east by this much
LAD_Y = 1.40                                       # ladder rails (against the shaft's north side)
LAD_X = (2.73, 3.17)
PIPE_XY = (-1.55, 1.65)                            # the air pipe (vertical) and its filter cap among flowers
TUBE_XY = (1.75, 1.05)                             # the daylight tube (dome on the lawn, diffuser over the kitchen)
HOUSE = (-5.6, 3.4, 8.8, 11.8)
HOUSE_H = 3.3
DECK = (-6.0, 3.8, 7.2, 8.8, 0.16)
SUN_AZ, SUN_EL = 150.0, 55.0
_sd = np.array([math.sin(math.radians(SUN_AZ)) * math.cos(math.radians(SUN_EL)),
                math.cos(math.radians(SUN_AZ)) * math.cos(math.radians(SUN_EL)), math.sin(math.radians(SUN_EL))])
SUN_DIR = -_sd
HDRI = 'kloofendal_48d_partly_cloudy_puresky'


def shell_y(z, r=RI):
    """North wall y of the inner shell at height z."""
    d = r * r - (z - AZ) ** 2
    return AY + math.sqrt(max(d, 0.0))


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


def orient_by(P, N, want_fn):
    """Flip triangles (and smooth normals) so each faces want_fn(centroid) (an (n, 3) array of wanted directions)."""
    P = P.copy(); N = N.copy()
    ctr = P.mean(1)
    w = want_fn(ctr)
    fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    flip = (fn * w).sum(1) < 0
    P[flip] = P[flip][:, [0, 2, 1]]; N[flip] = N[flip][:, [0, 2, 1]]
    s = np.sign((N * w[:, None, :]).sum(2, keepdims=True)); s[s == 0] = 1
    N = N * s
    area = np.linalg.norm(fn, axis=1)
    keep = area > 1e-10
    return P[keep], N[keep]


def quad(a, b, c, d, n):
    return oriented((np.array([[a, b, c], [a, c, d]], float), None), n)


def cat(parts):
    parts = [p for p in parts if p is not None and len(p[0])]
    return np.concatenate([p[0] for p in parts]), np.concatenate([p[1] for p in parts])


def card(inst, m):
    add(inst, (np.array([[[-0.5, 0, -0.5], [0.5, 0, -0.5], [0.5, 0, 0.5]], [[-0.5, 0, -0.5], [0.5, 0, 0.5], [-0.5, 0, 0.5]]]),
               np.array([[[0, -1.0, 0]] * 3] * 2)), m)


def layer_of(z):
    return 'topsoil' if z > TOPSOIL else ('clay' if z > CLAY else ('sand' if z > SAND else 'gravel'))


LAYERS = ((BZ - 9, SAND, 'gravel'), (SAND, CLAY, 'sand'), (CLAY, TOPSOIL, 'clay'), (TOPSOIL, 0.0, 'topsoil'))


def band_face(xs, zlo, zhi, y, normal, name):
    """A vertical face in the plane y = const from zlo(x) to zhi(x), split into soil-layer bands."""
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


def bx(inst, x0, y0, z0, x1, y1, z1, m):
    add(inst, box(x0, y0, z0, x1, y1, z1), m)


# ------------------------------------------------------------------------------------------- materials
SAGE = (150, 172, 150)
CORAL = (230, 128, 108)
BUTTER = (238, 208, 120)
DUSTY = (120, 150, 184)
CALM = [
    [(150, 172, 150), (246, 244, 238), (200, 214, 196)],          # sage
    [(120, 150, 184), (246, 244, 238), (184, 204, 224)],          # dusty blue
    [(238, 208, 120), (250, 246, 236), (222, 206, 160)],          # butter
    [(246, 244, 238), (214, 204, 186), (150, 172, 150)],          # white and wood
    [(230, 128, 108), (250, 246, 236), (240, 196, 178)],          # coral (rare)
]
BOOK_PAL = [(150, 172, 150), (120, 150, 184), (238, 208, 120), (244, 242, 236), (196, 178, 150), (176, 198, 220), (214, 220, 206),
            (230, 128, 108), (90, 120, 160)]


def calm(i):
    """(palette, seed offset): coral for at most one in five."""
    k = (i * 7 + 3) % 5
    k = 4 if (i % 5 == 2) else (k if k != 4 else (i % 4))
    return CALM[k], 1000 * (k + 1)


PAL = [CORAL, BUTTER, DUSTY, SAGE, (176, 160, 210), (90, 138, 200), (214, 92, 80), (236, 234, 228), (100, 170, 160)]


def materials():
    mat('grass', tex=3, col=srgb(110, 170, 80), p=(0.10,))
    mat('topsoil', tex=3, col=srgb(168, 146, 122), p=(0.06,))
    mat('clay', tex=3, col=srgb(214, 198, 172), p=(0.05,))
    mat('sand', tex=3, col=srgb(224, 212, 188), p=(0.05,))
    mat('gravel', tex=3, col=srgb(206, 200, 188), p=(0.16,))
    mat('dirt_in', tex=3, col=srgb(204, 188, 164), p=(0.05,))
    mat('base', col=srgb(236, 236, 234), rough=0.9)
    mat('shell', col=srgb(244, 245, 246), rough=0.38, f0=0.04, glossy=True)        # white-painted corrugated steel
    mat('shell_in', col=srgb(246, 246, 246), rough=0.55)
    mat('shell_cut', col=srgb(238, 240, 242), rough=0.6)
    rk.wood_mats('oak', srgb(222, 196, 160))
    mat('oakfloor', tex=1, col=srgb(222, 196, 160), col2=srgb(206, 178, 140), p=(0.16, 1.4), rough=0.6)
    mat('sagef', col=srgb(*SAGE), rough=0.55)                                      # the one accent: cabinet fronts, lid
    mat('stone', tex=11, col=srgb(240, 240, 238), col2=srgb(196, 198, 204), p=(0.6, 0.02, 3.0, 0.5), rough=0.3, f0=0.04, glossy=True)
    mat('steel', col=srgb(196, 200, 204), rough=0.3, f0=0.3, glossy=True)
    mat('hob', col=srgb(236, 236, 236), rough=0.25, f0=0.05, glossy=True)
    mat('hobring', col=srgb(150, 152, 156), rough=0.4)
    mat('led', col=srgb(255, 250, 240), emis=(3.2, 3.05, 2.8))
    mat('led_off', col=srgb(236, 236, 236), rough=0.5)
    mat('diffuser', col=srgb(250, 252, 255), emis=(2.6, 2.75, 3.0))
    mat('concrete', tex=3, col=srgb(214, 214, 210), p=(0.04,))
    mat('pgrav', tex=3, col=srgb(222, 218, 208), p=(0.2,))
    mat('pipe', col=srgb(*SAGE), rough=0.35, f0=0.05, glossy=True)
    mat('filter', col=srgb(196, 204, 210), rough=0.4, f0=0.06, glossy=True)
    mat('air', col=srgb(100, 175, 255), rough=0.15, f0=0.05, glossy=True, emis=(0.22, 0.70, 2.1))
    mat('dome', col=srgb(214, 232, 240), rough=0.05, f0=0.08, glossy=True)
    mat('planter', tex=2, col=srgb(206, 176, 136), p=(0, 2.0), rough=0.7)
    mat('psoil', tex=3, col=srgb(150, 126, 104), p=(0.1,))
    mat('leaf', col=srgb(64, 114, 50), rough=0.7)
    mat('fl_c', col=srgb(*CORAL), rough=0.6)
    mat('fl_y', col=srgb(*BUTTER), rough=0.6)
    mat('fl_w', col=srgb(246, 246, 244), rough=0.6)
    mat('fl_b', col=srgb(*DUSTY), rough=0.6)
    mat('deck', tex=1, col=srgb(214, 186, 150), col2=srgb(198, 166, 128), p=(0.14, 1.8), rough=0.6)
    mat('pave', tex=3, col=srgb(226, 222, 214), p=(0.04,))
    mat('wall_w', col=srgb(244, 244, 242), rough=0.7)
    mat('trim', col=srgb(70, 74, 80), rough=0.5)
    mat('glass', col=srgb(196, 214, 222), rough=0.05, f0=0.06, glossy=True)
    mat('int_w', col=srgb(238, 236, 232), rough=0.8)
    mat('int_floor', col=srgb(214, 190, 158), rough=0.6)
    mat('sofa', col=srgb(214, 210, 202), rough=0.9)
    mat('crane_y', col=srgb(238, 196, 64), rough=0.4, f0=0.05, glossy=True)
    mat('cable', col=srgb(70, 72, 76), rough=0.5)
    mat('strap', col=srgb(232, 104, 84), rough=0.8)
    mat('helmet', col=srgb(246, 246, 244), rough=0.3, f0=0.05, glossy=True)
    mat('dust', col=srgb(216, 200, 176), rough=0.95)
    mat('mattress', col=srgb(244, 244, 242), rough=0.9)
    mat('blk_c', tex=5, col=srgb(*CORAL), p=(0, 0.012), rough=0.95)
    mat('blk_y', tex=5, col=srgb(*BUTTER), p=(0, 0.012), rough=0.95)
    mat('blk_b', tex=5, col=srgb(*DUSTY), p=(0, 0.012), rough=0.95)
    mat('pillow', col=srgb(246, 246, 244), rough=0.9)
    mat('pouf', col=srgb(*SAGE), rough=0.9)
    mat('rug', tex=7, col=srgb(*SAGE), col2=srgb(242, 240, 234), p=(0, 0.16), rough=0.95)
    mat('peg', tex=3, col=srgb(230, 214, 186), p=(0.03,))
    mat('mug', col=srgb(*CORAL), rough=0.3, f0=0.04, glossy=True)
    mat('mug_w', col=srgb(244, 244, 242), rough=0.3, f0=0.04, glossy=True)
    mat('bottle', col=srgb(170, 210, 236), rough=0.12, f0=0.06, glossy=True)
    mat('cap_w', col=srgb(244, 246, 248), rough=0.4)
    mat('jug', col=srgb(150, 196, 232), rough=0.12, f0=0.06, glossy=True)
    mat('vent', col=srgb(226, 228, 230), rough=0.4)
    mat('dark', col=srgb(90, 92, 96), rough=0.6)
    mat('bird', col=srgb(120, 128, 140), rough=0.7)
    mat('bird_b', col=srgb(230, 150, 110), rough=0.7)
    mat('sky', col=(0, 0, 0), emis=(0.78, 0.86, 0.98))
    mat('shaftw', col=srgb(218, 222, 222), rough=0.6)


def kit_looks():
    if ph is None or not KIT:
        return
    ph.texture('grass', 'grass_ground', tile=2.2, tint=srgb(122, 180, 88), tint_amount=0.62, detail=0.75, rough=0.95)
    ph.texture('topsoil', 'brown_mud_dry', tile=1.4, tint=srgb(196, 172, 140), tint_amount=0.9, detail=0.35, rough=0.95)
    ph.texture('clay', 'excavated_soil_wall', tile=2.4, tint=srgb(222, 204, 170), tint_amount=0.92, detail=0.22, rough=0.95)
    ph.texture('sand', 'excavated_soil_wall', tile=1.8, tint=srgb(232, 218, 190), tint_amount=0.92, detail=0.2, rough=0.95)
    ph.texture('dirt_in', 'excavated_soil_wall', tile=2.0, tint=srgb(216, 200, 170), tint_amount=0.9, detail=0.3, rough=0.95)
    ph.texture('gravel', 'sandy_gravel', tile=1.1, tint=srgb(222, 212, 192), tint_amount=0.88, detail=0.6)
    ph.texture('pgrav', 'sandy_gravel', tile=0.6, tint=srgb(222, 218, 210), tint_amount=0.85, detail=1.0)
    ph.texture('concrete', 'concrete_floor_02', tile=1.2, tint=srgb(214, 214, 210), tint_amount=0.92, detail=0.6, normal=0.9)
    ph.texture('shell_in', 'white_plaster_02', tile=1.6, tint=srgb(246, 246, 246), tint_amount=0.95, detail=0.12, normal=0.3)
    ph.texture('shaftw', 'white_plaster_02', tile=1.6, tint=srgb(216, 222, 222), tint_amount=0.95, detail=0.3)
    ph.texture('wall_w', 'white_plaster_02', tile=2.0, tint=srgb(244, 244, 242), tint_amount=0.95, detail=0.18)
    ph.texture('oakfloor', 'laminate_floor_02', rot=0, tint=srgb(226, 204, 172), tint_amount=0.75, rough=0.85)
    oak = srgb(226, 202, 166)
    for i, ax in enumerate('xyz'):
        ph.texture(f'oak_{ax}', 'oak_veneer_01', tile=0.9, tint=oak, tint_amount=0.85, grain=i, rough=0.8, normal=0.6)
    ph.texture('planter', 'oak_veneer_01', tile=0.9, tint=srgb(206, 178, 140), tint_amount=0.85, grain=0, rough=0.8)
    ph.texture('peg', 'oak_veneer_01', tile=0.6, tint=srgb(230, 212, 182), tint_amount=0.9, grain=0, rough=0.85, normal=0.3)
    ph.texture('stone', 'marble_01', tile=0.8, tint=srgb(242, 242, 240), tint_amount=0.6, rough=0.4, detail=0.6)
    ph.texture('pave', 'white_sandstone_blocks_02', tile=1.2, tint=srgb(226, 222, 214), tint_amount=0.9, detail=0.45)
    ph.texture('deck', 'wood_floor_deck', tile=2.2, rot=90, tint=srgb(210, 188, 160), tint_amount=0.88, detail=0.45)
    ph.texture('int_floor', 'wood_floor_deck', tile=1.6, rot=90, tint=srgb(214, 190, 158), tint_amount=0.75, detail=0.5)
    ph.texture('sofa', 'rough_linen', tile=0.3, tint=srgb(214, 210, 202), tint_amount=0.9, detail=0.5)
    ph.texture('pouf', 'rough_linen', tile=0.3, tint=srgb(*SAGE), tint_amount=0.9, detail=0.5)
    ph.texture('mattress', 'cotton_jersey', tile=0.3, tint=srgb(244, 244, 242), tint_amount=0.9, detail=0.5)
    ph.texture('pillow', 'cotton_jersey', tile=0.3, tint=srgb(246, 246, 244), tint_amount=0.9, detail=0.5)
    for m, c in (('blk_c', CORAL), ('blk_y', BUTTER), ('blk_b', DUSTY)):
        ph.texture(m, 'knitted_fleece', tile=0.25, tint=srgb(*c), tint_amount=0.9, detail=0.6)
    ph.shade('pouf', sheen=0.25)
    for m in ('blk_c', 'blk_y', 'blk_b', 'mattress', 'pillow'):
        ph.shade(m, sheen=0.25)


# ------------------------------------------------------------------------------------------- the block
def build_block():
    for (x0, x1, y0, y1) in ((BX0, BX1, HY1, BY1), (BX0, HX0, BY0, HY1), (HX1, BX1, BY0, HY1)):
        add('lawn', quad((x0, y0, 0.0), (x1, y0, 0.0), (x1, y1, 0.0), (x0, y1, 0.0), (0, 0, 1)), 'grass')
    bz = lambda x: np.full_like(x, BZ)
    top = lambda x: np.zeros_like(x)
    band_face(np.linspace(BX0, HX0, 9), bz, top, BY0, (0, -1, 0), 'sec')
    band_face(np.linspace(HX1, BX1, 9), bz, top, BY0, (0, -1, 0), 'sec')
    band_face(np.linspace(HX0, HX1, 17), bz, lambda x: np.full_like(x, HF), BY0, (0, -1, 0), 'sec')
    ys = np.linspace(BY0, BY1, 14)
    band_face_x(ys, lambda y: np.full_like(y, BZ), lambda y: np.zeros_like(y), BX1, (1, 0, 0), 'sec')
    band_face_x(ys, lambda y: np.full_like(y, BZ), lambda y: np.zeros_like(y), BX0, (-1, 0, 0), 'sec')
    band_face(np.linspace(BX0, BX1, 17), bz, top, BY1, (0, 1, 0), 'sec')
    # the hole's dug faces
    add('hole', quad((HX0, HY1, HF), (HX1, HY1, HF), (HX1, HY1, 0.0), (HX0, HY1, 0.0), (0, -1, 0)), 'dirt_in')
    for x, n in ((HX0, (1, 0, 0)), (HX1, (-1, 0, 0))):
        add('hole', quad((x, 0.0, HF), (x, HY1, HF), (x, HY1, 0.0), (x, 0.0, 0.0), n), 'dirt_in')
    add('hole', quad((HX0, 0.0, HF), (HX1, 0.0, HF), (HX1, HY1, HF), (HX0, HY1, HF), (0, 0, 1)), 'dirt_in')
    add('bed', box(-3.7, 0.0, HF, 3.7, 1.9, HF + 0.10), 'gravel')                 # the gravel bed under the capsule
    add('base', quad((-80, -80, BZ - 0.02), (80, -80, BZ - 0.02), (80, 80, BZ - 0.02), (-80, 80, BZ - 0.02), (0, 0, 1)), 'base')


# the lawn tiles over the hole (out in the dig, back in the burial) and the dig layers
TCOLS = np.linspace(HX0, HX1, 9)
TROWS = np.linspace(0.0, HY1, 4)
TILES = []                      # (name, cx, cy)
DIG_Z = [TOPSOIL, -1.15, -1.95, -2.75, -3.55, HF]
DIG = []                        # (name, layer k, chunk j, centre)
GAP = 0.004


def rect_minus(r, s):
    """Rectangle r minus rectangle s, as up to four rectangles (x0, x1, y0, y1)."""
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


def build_tiles():
    for i in range(8):
        for j in range(3):
            xa = TCOLS[i] + (GAP if i > 0 else 0.0); xb = TCOLS[i + 1] - (GAP if i < 7 else 0.0)
            ya = TROWS[j] + (GAP if j > 0 else 0.0); yb = TROWS[j + 1] - (GAP if j < 2 else 0.0)
            nm = f'tile{i}_{j}'
            for (x0, x1, y0, y1) in rect_minus((xa, xb, ya, yb), (COL[0], COL[1], COL[2], COL[3])):
                add(nm, quad((x0, y0, 0.0), (x1, y0, 0.0), (x1, y1, 0.0), (x0, y1, 0.0), (0, 0, 1)), 'grass')
                for (p, q, n) in (((x0, y0), (x1, y0), (0, -1, 0)), ((x1, y0), (x1, y1), (1, 0, 0)), ((x1, y1), (x0, y1), (0, 1, 0)), ((x0, y1), (x0, y0), (-1, 0, 0))):
                    add(nm, quad((*p, TOPSOIL), (*q, TOPSOIL), (*q, 0.0), (*p, 0.0), n), 'topsoil')
                add(nm, quad((x0, y0, TOPSOIL), (x1, y0, TOPSOIL), (x1, y1, TOPSOIL), (x0, y1, TOPSOIL), (0, 0, -1)), 'topsoil')
            TILES.append((nm, 0.5 * (xa + xb), 0.5 * (ya + yb)))
    for (x0, x1, y0, y1) in rect_minus((HX0, HX1, 0.0, HY1), (COL[0], COL[1], COL[2], COL[3])):
        add('lawn_h', quad((x0, y0, 0.0), (x1, y0, 0.0), (x1, y1, 0.0), (x0, y1, 0.0), (0, 0, 1)), 'grass')
        add('lawn_h', quad((x0, y0, TOPSOIL), (x1, y0, TOPSOIL), (x1, y1, TOPSOIL), (x0, y1, TOPSOIL), (0, 0, -1)), 'topsoil')
        if y0 < 1e-6:
            add('lawn_h', quad((x0, 0.0, TOPSOIL), (x1, 0.0, TOPSOIL), (x1, 0.0, 0.0), (x0, 0.0, 0.0), (0, -1, 0)), 'topsoil')
    for (a, b, c_, d, n) in (((COL[0], COL[2]), (COL[1], COL[2]), None, None, (0, 1, 0)),):
        pass
    for (x0, x1, y0, y1, n) in ((COL[0], COL[1], COL[2], COL[2], (0, 1, 0)), (COL[0], COL[1], COL[3], COL[3], (0, -1, 0)),
                                (COL[0], COL[0], COL[2], COL[3], (1, 0, 0)), (COL[1], COL[1], COL[2], COL[3], (-1, 0, 0))):
        add('lawn_h', quad((x0, y0, TOPSOIL), (x1, y1, TOPSOIL), (x1, y1, 0.0), (x0, y0, 0.0), n), 'topsoil')
    # the patch of lawn where the collar goes (only dug out, never put back)
    x0, x1, y0, y1 = COL
    add('tile_c', box(x0 + 0.004, y0 + 0.004, TOPSOIL, x1 - 0.004, y1 - 0.004, 0.0), 'topsoil')
    add('tile_c', quad((x0, y0, 0.001), (x1, y0, 0.001), (x1, y1, 0.001), (x0, y1, 0.001), (0, 0, 1)), 'grass')
    # the dig layers, four chunks each
    xs = np.linspace(HX0, HX1, 9)
    for k in range(len(DIG_Z) - 1):
        zt, zb = DIG_Z[k] - GAP, DIG_Z[k + 1] + (0.004 if k == len(DIG_Z) - 2 else 0.0)
        for j in range(8):
            nm = f'dig{k}_{j}'
            xa = xs[j] + (GAP if j > 0 else 0.0); xb = xs[j + 1] - (GAP if j < 7 else 0.0)
            add(nm, box(xa, 0.0, zb, xb, HY1 - 0.004, zt), layer_of(0.5 * (zt + zb)))
            DIG.append((nm, k, j, np.array([0.5 * (xa + xb), HY1 / 2, 0.5 * (zt + zb)])))


# the backfill: soil layers round the capsule
FILL_Z = [HF + 0.10, -3.50, -2.70, -1.90, -1.10, TOPSOIL]
FILLS = []
RD = RO + RIB + 0.008


def _poly_strip(pts, xa, xb, outward):
    """Extrude a polyline in (y, z) along x from xa to xb; outward: (n, 2) wanted normals per segment."""
    P, N = [], []
    for k in range(len(pts) - 1):
        (ya, za), (yb, zb) = pts[k], pts[k + 1]
        if math.hypot(yb - ya, zb - za) < 1e-6:
            continue
        a, b, c, d = (xa, ya, za), (xb, ya, za), (xb, yb, zb), (xa, yb, zb)
        n = (0.0, outward[k][0], outward[k][1])
        q = quad(a, b, c, d, n)
        P.append(q[0]); N.append(q[1])
    if not P:
        return None
    return np.concatenate(P), np.concatenate(N)


def _mid_parts(xa, xb, ya, yb, zb, zt):
    ys = np.linspace(ya, yb, max(8, int(100 * (yb - ya) / HY1) + 1))
    parts = []
    for which in ('lo', 'hi'):
        lo = np.zeros_like(ys); hi = np.zeros_like(ys)
        for i, y in enumerate(ys):
            d = RD * RD - (y - AY) ** 2
            if d <= 0:
                lo[i], hi[i] = (zb, zt) if which == 'lo' else (zt, zt)
                continue
            h = math.sqrt(d)
            if which == 'lo':
                lo[i], hi[i] = zb, min(zt, max(zb, AZ - h))
            else:
                lo[i], hi[i] = max(zb, min(zt, AZ + h)), zt
        ok = (hi - lo) > 1e-5
        if not ok.any():
            continue
        # keep the run(s) of non-degenerate columns (plus one degenerate neighbour each side to close the tip)
        idx = np.where(ok)[0]
        runs, s0 = [], idx[0]
        for a, b in zip(idx, idx[1:]):
            if b != a + 1:
                runs.append((s0, a)); s0 = b
        runs.append((s0, idx[-1]))
        for (r0, r1) in runs:
            i0, i1 = max(0, r0 - 1), min(len(ys) - 1, r1 + 1)
            yy, ll, hh = ys[i0:i1 + 1], lo[i0:i1 + 1], hi[i0:i1 + 1]
            nz = 3
            V = np.zeros((len(yy), nz, 3))
            for k in range(nz):
                V[:, k] = np.stack([np.zeros_like(yy), yy, ll + (hh - ll) * k / (nz - 1)], 1)
            for x, s in ((xa, -1.0), (xb, 1.0)):
                Vx = V.copy(); Vx[..., 0] = x
                Pc, Nc = gtri(Vx)
                Pc, Nc = orient_by(Pc, Nc, lambda c, s=s: np.tile([s, 0, 0], (len(c), 1)))
                parts.append((Pc, np.tile(np.array([s, 0, 0.0]), (len(Pc), 3, 1))))
            bot = list(zip(yy, ll)); topl = list(zip(yy, hh))
            ob = [(zz2 - zz1, -(y2 - y1)) for (y1, zz1), (y2, zz2) in zip(bot, bot[1:])]
            ot = [(-(zz2 - zz1), (y2 - y1)) for (y1, zz1), (y2, zz2) in zip(topl, topl[1:])]
            parts.append(_poly_strip(bot, xa, xb, ob))
            parts.append(_poly_strip(topl, xa, xb, ot))
            if hh[0] - ll[0] > 1e-5:
                parts.append(_poly_strip([(yy[0], ll[0]), (yy[0], hh[0])], xa, xb, [(-1.0, 0.0)]))
            if hh[-1] - ll[-1] > 1e-5:
                parts.append(_poly_strip([(yy[-1], ll[-1]), (yy[-1], hh[-1])], xa, xb, [(1.0, 0.0)]))
    return parts


def fill_layer(nm, zb, zt):
    m = layer_of(0.5 * (zb + zt))
    yh = HY1 - 0.004
    for (xa, xb) in ((HX0, CX0 - 0.03), (CX1 + 0.03, HX1)):
        add(nm, box(xa, 0.0, zb, xb, yh, zt), m)
    parts = []
    sx0, sx1, sy0, sy1 = SX0 - SW - 0.003, SX1 + SW + 0.003, SY0 - SW - 0.003, SY1 + SW + 0.003
    segs = [(CX0 - 0.03, sx0, 0.0, yh), (sx1, CX1 + 0.03, 0.0, yh)]
    if zt > -1.6:                                  # the shaft passes through the top layers
        segs += [(sx0, sx1, 0.0, sy0), (sx0, sx1, sy1, yh)]
    else:
        segs += [(sx0, sx1, 0.0, yh)]
    for (xa, xb, ya, yb) in segs:
        parts += _mid_parts(xa, xb, ya, yb, zb, zt)
    if parts:
        add(nm, cat(parts), m)


def build_fill():
    for k in range(len(FILL_Z) - 1):
        nm = f'fill{k}'
        fill_layer(nm, FILL_Z[k] + (GAP if k > 0 else 0.0), FILL_Z[k + 1])
        FILLS.append(nm)


# ------------------------------------------------------------------------------------------- the capsule
def _tube_surface(phi0, phi1, nphi, roff, want_out):
    xs = np.linspace(CX0, CX1, 225)
    ph_ = np.radians(np.linspace(phi0, phi1, nphi))
    r = RO + RIB * np.cos(2 * math.pi * (xs - CX0) / RP) + roff
    V = np.zeros((len(xs), len(ph_), 3))
    V[..., 0] = xs[:, None]
    V[..., 1] = AY + r[:, None] * np.cos(ph_)[None, :]
    V[..., 2] = AZ + r[:, None] * np.sin(ph_)[None, :]
    P, N = gtri(V)

    def want(c):
        w = np.zeros_like(c); w[:, 1] = c[:, 1] - AY; w[:, 2] = c[:, 2] - AZ
        w /= (np.linalg.norm(w, axis=1, keepdims=True) + 1e-12)
        return w if want_out else -w
    return orient_by(P, N, want)


def _drop_shaft_hole(PN):
    P, N = PN
    c = P.mean(1)
    keep = ~((c[:, 0] > SX0 - SW) & (c[:, 0] < SX1 + SW) & (c[:, 1] > SY0 - SW) & (c[:, 1] < SY1 + SW) & (c[:, 2] > AZ))
    return P[keep], N[keep]


def _cap_disc(x, phis, r, normal):
    pts = [(x, AY + r * math.cos(math.radians(p)), AZ + r * math.sin(math.radians(p))) for p in phis]
    tris = [[pts[0], pts[k], pts[k + 1]] for k in range(1, len(pts) - 1)]
    return oriented((np.array(tris, float), None), normal)


def build_capsule():
    # north part (kept after the cut), south part (only while it is lowered)
    pc = PHI_CUT
    for nm, a0, a1, n in (('cap', -pc, pc, 120), ('cap_s', pc, 360 - pc, 60)):
        out = _tube_surface(a0, a1, n, 0.0, True)
        inn = _tube_surface(a0, a1, n, -TH, False)
        if nm == 'cap':
            out = _drop_shaft_hole(out); inn = _drop_shaft_hole(inn)
        add(nm, out, 'shell')
        add(nm, inn, 'shell_in')
        phis = np.linspace(a0, a1, 64)
        for x, nn, rr, m in ((CX0, (-1, 0, 0), RO + RIB, 'shell'), (CX1, (1, 0, 0), RO + RIB, 'shell'),
                             (CX0 + 0.03, (1, 0, 0), RI - RIB, 'shell_in'), (CX1 - 0.03, (-1, 0, 0), RI - RIB, 'shell_in')):
            add(nm, _cap_disc(x, phis, rr, nn), m)
        if nm == 'cap':
            # the cut edges at y = 0 (a ring of steel thickness) along x, top and bottom
            for zs in (1, -1):
                zc_o = AZ + zs * math.sqrt(RO ** 2 - AY ** 2)
                zc_i = AZ + zs * math.sqrt((RO - TH) ** 2 - AY ** 2)
                add(nm, quad((CX0, 0.0, zc_i), (CX1, 0.0, zc_i), (CX1, 0.0, zc_o), (CX0, 0.0, zc_o), (0, -1, 0)), 'shell_cut')
            # end-cap cut faces at y = 0
            for x0_, x1_ in ((CX0, CX0 + 0.03), (CX1 - 0.03, CX1)):
                zt_ = AZ + math.sqrt(RO ** 2 - AY ** 2)
                add(nm, quad((x0_, 0.0, AZ - math.sqrt(RO ** 2 - AY ** 2)), (x1_, 0.0, AZ - math.sqrt(RO ** 2 - AY ** 2)), (x1_, 0.0, zt_),
                             (x0_, 0.0, zt_), (0, -1, 0)), 'shell_cut')
    # the floor (light oak) and the plinth under it at the cut
    rects = [(CX0 + 0.03, CX1 - 0.03, 0.0, FY1)]
    for hole_ in (FH_RECT, (TABLE[0] - 0.01, TABLE[1] + 0.01, TABLE[2] - 0.01, TABLE[3] + 0.01)):
        rects = [q for r_ in rects for q in rect_minus(r_, hole_)]
    for (x0_, x1_, y0_, y1_) in rects:
        add('cap', box(x0_, y0_, FZ - 0.04, x1_, y1_, FZ), 'oakfloor')
    zb = AZ - math.sqrt((RO - TH) ** 2 - AY ** 2)
    add('cap', quad((CX0 + 0.03, 0.0, zb), (CX1 - 0.03, 0.0, zb), (CX1 - 0.03, 0.0, FZ - 0.04), (CX0 + 0.03, 0.0, FZ - 0.04), (0, -1, 0)), 'oak_x')
    # LED strips along the ceiling (two rows), the air vent and the daylight diffuser
    for yy in (AY - 0.42, AY + 0.42):
        zz = AZ + math.sqrt((RI - RIB) ** 2 - (yy - AY) ** 2) - 0.015
        add('led', box(CX0 + 0.25, yy - 0.025, zz - 0.012, CX1 - 0.25, yy + 0.025, zz), 'led')
    vx, vy = PIPE_XY
    zz = AZ + math.sqrt((RI - RIB) ** 2 - (vy - AY) ** 2)
    add('cap', lathe([(0.0, zz - 0.05), (0.13, zz - 0.05), (0.15, zz - 0.02), (0.15, zz + 0.02)], n=20, c=(vx, vy)), 'vent')
    tx, ty = TUBE_XY
    zz = AZ + math.sqrt((RI - RIB) ** 2 - (ty - AY) ** 2)
    add('cap', lathe([(0.20, zz + 0.03), (0.20, zz - 0.04), (0.23, zz - 0.04), (0.23, zz + 0.03)], n=24, c=(tx, ty)), 'steel')
    add('ltd', lathe([(0.0, zz - 0.035), (0.20, zz - 0.035), (0.20, zz - 0.02), (0.0, zz - 0.02)], n=24, c=(tx, ty)), 'diffuser')


def build_shaft():
    z0, z1 = AZ + 1.20, 0.0
    x0, x1, y0, y1 = SX0 - SW, SX1 + SW, SY0 - SW, SY1 + SW
    for b in ((x0, y0, z0, SX0, y1, z1), (SX1, y0, z0, x1, y1, z1), (SX0, y0, z0, SX1, SY0, z1), (SX0, SY1, z0, SX1, y1, z1)):
        add('shaft', box(*b), 'shaftw')
    # the ladder (light wood), from the bunker floor up to just under the lid
    for lx in LAD_X:
        add('ladder', box(lx - 0.025, LAD_Y - 0.03, FZ, lx + 0.025, LAD_Y + 0.03, -0.06), 'oak_z')
    for zr in np.arange(FZ + 0.28, -0.10, 0.28):
        add('ladder', tube([(LAD_X[0] + 0.025, LAD_Y, zr), (LAD_X[1] - 0.025, LAD_Y, zr)], 0.016, n=10), 'oak_x')
    # the collar (concrete frame) and its gravel corners
    cx0, cx1, cy0, cy1 = COL
    for b in ((cx0, cy0, x0, cy1), (x1, cy0, cx1, cy1), (x0, cy0, x1, y0), (x0, y1, x1, cy1)):
        add('collar', box(b[0], b[1], TOPSOIL, b[2], b[3], -0.06), 'pgrav')
        add('collar', box(b[0], b[1], -0.06, b[2], b[3], 0.035), 'concrete')
    # the hatch lid (sage, hinged on its north edge) with a recessed grip
    add('lid', box(x0 - 0.02, y0 - 0.02, 0.035, x1 + 0.02, y1 + 0.02, 0.075), 'sagef')
    add('lid', box(0.5 * (x0 + x1) - 0.14, y0 + 0.05, 0.075, 0.5 * (x0 + x1) + 0.14, y0 + 0.09, 0.095), 'steel')


def build_planter(rng):
    x0, x1, y0, y1, h = PLANTER
    w = 0.045
    nm = 'planter'
    for b in ((x0, y0, 0.0, x1, y0 + w, h), (x0, y1 - w, 0.0, x1, y1, h), (x0, y0 + w, 0.0, x0 + w, y1 - w, h), (x1 - w, y0 + w, 0.0, x1, y1 - w, h)):
        add(nm, box(*b), 'planter')
    # a few boards' joints: thin battens round the top
    for b in ((x0 - 0.02, y0 - 0.02, h, x1 + 0.02, y0 + w + 0.01, h + 0.035), (x0 - 0.02, y1 - w - 0.01, h, x1 + 0.02, y1 + 0.02, h + 0.035),
              (x0 - 0.02, y0 + w + 0.01, h, x0 + w + 0.01, y1 - w - 0.01, h + 0.035), (x1 - w - 0.01, y0 + w + 0.01, h, x1 + 0.02, y1 - w - 0.01, h + 0.035)):
        add(nm, box(*b), 'oak_x' if b[3] - b[0] > b[4] - b[1] else 'oak_y')
    add(nm, box(x0 + w, y0 + w, 0.02, x1 - w, y1 - w, h - 0.06), 'psoil')
    if True:
        for k in range(26):
            cx = rng.uniform(x0 + 0.15, x1 - 0.15); cy = rng.uniform(y0 + 0.15, y1 - 0.15)
            add('planter', ellipsoid((cx, cy, h + 0.06), (0.13, 0.13, 0.12), 8), 'leaf')
    for k in range(34):
        cx = rng.uniform(x0 + 0.12, x1 - 0.12); cy = rng.uniform(y0 + 0.12, y1 - 0.12)
        m = ('fl_c', 'fl_w', 'fl_y', 'fl_b')[k % 4]
        add('planter', ellipsoid((cx, cy, h + 0.17 + rng.uniform(0, 0.10)), (0.045, 0.045, 0.022), 8), m)


def build_beds(rng):
    """The flower bed round the air pipe's cap, the light-tube dome, the pipe and its filter cap."""
    px, py = PIPE_XY
    add('fbed', lathe([(0.0, 0.0), (0.95, 0.0), (0.95, 0.06), (0.0, 0.07)], n=28, c=(px + 0.1, py + 0.2)), 'psoil')
    for k in range(18):
        a = rng.uniform(0, 2 * math.pi); rr = rng.uniform(0.25, 0.85)
        cx, cy = px + 0.1 + rr * math.cos(a), py + 0.2 + rr * math.sin(a)
        add('fbed', ellipsoid((cx, cy, 0.12), (0.16, 0.16, 0.14), 8), 'leaf')
        m = ('fl_c', 'fl_w', 'fl_y', 'fl_b')[k % 4]
        add('fbed', ellipsoid((cx, cy, 0.27 + rng.uniform(0, 0.06)), (0.05, 0.05, 0.025), 8), m)
    # the light tube dome
    tx, ty = TUBE_XY
    add('ldome', lathe([(0.0, 0.18), (0.10, 0.16), (0.17, 0.09), (0.19, 0.02), (0.21, 0.0)], n=24, c=(tx, ty)), 'dome')
    zz = AZ + math.sqrt((RI - RIB) ** 2 - (ty - AY) ** 2)
    add('ltube', lathe([(0.18, zz), (0.18, 0.0), (0.2, 0.0), (0.2, zz)], n=24, c=(tx, ty)), 'steel')
    # the air pipe: segments from the capsule top up to the cap (vertical), then the mushroom filter cap
    ztop = AZ + math.sqrt((RO + RIB) ** 2 - (py - AY) ** 2)
    zs = np.linspace(ztop - 0.05, 0.55, 5)
    for k in range(4):
        add(f'pipe{k}', tube([(px, py, zs[k]), (px, py, zs[k + 1] + 0.002)], 0.12, n=20), 'pipe')
        add(f'pipe{k}', lathe([(0.12, zs[k + 1] - 0.04), (0.14, zs[k + 1] - 0.04), (0.14, zs[k + 1] + 0.01), (0.12, zs[k + 1] + 0.01)], n=20, c=(px, py)), 'pipe')
    add('fcap', lathe([(0.0, 0.92), (0.18, 0.89), (0.30, 0.80), (0.33, 0.74), (0.27, 0.72), (0.09, 0.72), (0.09, 0.55), (0.0, 0.55)], n=28, c=(px, py)), 'filter')
    add('fcap', lathe([(0.10, 0.60), (0.24, 0.62), (0.24, 0.72), (0.10, 0.72)], n=24, c=(px, py)), 'dark')


# ------------------------------------------------------------------------------------------- the inside
CUB_X = np.linspace(-1.38, 0.98, 8)          # 7 columns
TABLE = (-0.78, 0.12, 0.30, 0.92)            # x0, x1, y0, y1
FH_RECT = (-1.40, -0.72, 0.18, 0.86)         # the floor hatch
CUB_Z = [FZ + v for v in (0.0, 0.34, 0.68, 1.00, 1.30, 1.58, 1.86, 2.18)]
CUB_YF = 1.28                                # the cubby wall's front plane
CUBBIES = []                                 # (name, row, col)
KIT_X = (1.10, 2.42)
BUNK_X = (-3.40, -1.50)
BUNKS = []                                   # dict(name, zh, yh, a_store)
BOARD = 0.022


def cubby_back(r):
    za, zb = CUB_Z[r], CUB_Z[r + 1]
    return min(shell_y(za, RI - RIB), shell_y(zb, RI - RIB)) - 0.015


def fill_cubby(nm, r, c, x0, x1, z0, z1, yf, yb, rng):
    w, d, h = x1 - x0, yb - yf, z1 - z0
    kind = [['basket', 'water', 'jars', 'cans', 'games', 'jars', 'water'],
            ['cans', 'jars', 'packets', 'books', 'jars', 'cans', 'boxes'],
            ['jars', 'games', 'cans', 'jars', 'books', 'packets', 'jars'],
            ['books', 'jars', 'boxes', 'cans', 'games', 'jars', 'books'],
            ['packets', 'cans', 'jars', 'boxes', 'jars', 'books', 'cans'],
            ['jars', 'boxes', 'books', 'jars', 'cans', 'jars', 'packets'],
            ['cans', 'jars', 'cans', 'jars', 'cans', 'jars', 'cans']][r][c]
    xc = 0.5 * (x0 + x1)
    if kind == 'jars':
        n = 3
        rj = min(0.045, w / 7.0)
        hj = min(0.16, h - 0.05)
        fills = ('pasta', 'rice', 'coffee', 'pasta', 'beans', 'rice')
        for q in range(n):
            kp.jar(nm, (x0 + w * (q + 0.5) / n, yf + 0.03 + rj + 0.01 * (q % 2), z0 + 0.002), rj, hj, fills[(r * 3 + c + q) % 6])
        if d > 0.24:
            for q in range(n):
                kp.jar(nm, (x0 + w * (q + 0.5) / n, yf + 0.06 + 3 * rj, z0 + 0.002), rj, hj * 0.9, fills[(r + c + q + 2) % 6])
    elif kind == 'cans':
        rc = min(0.036, w / 9.0); hc = min(0.115, (h - 0.02) / 2)
        for q in range(4):
            for lv in range(2 if h > 0.26 else 1):
                pr_ = ('waves', 'stripes', 'dots')[(q + r + lv) % 3]
                pal_, so = calm(r * 7 + c + q + lv)
                kp.can(nm, (x0 + w * (q + 0.5) / 4, yf + 0.03 + rc, z0 + 0.002 + lv * (hc + 0.003)), rc, hc, print_=pr_, palette=pal_, seed=so + r * 7 + c + q)
    elif kind == 'water':
        for q in range(3):
            bxx = x0 + w * (q + 0.5) / 3
            hb = min(0.27, h - 0.04)
            add(nm, lathe([(0.0, z0), (0.034, z0), (0.036, z0 + 0.02), (0.036, z0 + hb * 0.72), (0.018, z0 + hb * 0.88), (0.012, z0 + hb * 0.92),
                           (0.0, z0 + hb * 0.92)], n=16, c=(bxx, yf + 0.06)), 'bottle')
            add(nm, lathe([(0.0, z0 + hb * 0.92), (0.014, z0 + hb * 0.92), (0.014, z0 + hb), (0.0, z0 + hb)], n=12, c=(bxx, yf + 0.06)), 'cap_w')
    elif kind == 'books':
        kp.books(nm, x0 + 0.01, yf + 0.11, z0, max(4, int(w / 0.035)), rng, along='x', depth=min(0.19, d - 0.03), h=(0.18, min(0.27, h - 0.03)), pal=BOOK_PAL)
    elif kind == 'games':
        for q, pr_ in enumerate(('geo', 'check', 'dots', 'stripes')):
            pal_, so = calm(r * 11 + c + q)
            hb = 0.06
            if q * (hb + 0.004) + hb > h - 0.03:
                break
            kp.boxed(nm, (xc + 0.01 * (q % 2), yf + 0.03 + min(0.14, d / 2 - 0.02), z0 + 0.002 + q * (hb + 0.004)), (w - 0.04, min(0.28, d - 0.06), hb),
                     print_=pr_, palette=pal_, seed=so + r * 11 + c + q)
    elif kind == 'boxes':
        for q in range(2):
            pal_, so = calm(r * 5 + c + q + 1)
            kp.boxed(nm, (x0 + w * (q + 0.5) / 2, yf + 0.03 + min(0.10, d / 2 - 0.02), z0 + 0.002), (w / 2 - 0.03, min(0.2, d - 0.06), min(0.18, h - 0.06)),
                     print_=('stripes', 'waves')[q], palette=pal_, seed=so + r * 5 + c + q)
    elif kind == 'packets':
        for q in range(3):
            pal_, so = calm(r * 3 + c + q + 2)
            kp.packet(nm, (x0 + w * (q + 0.5) / 3, yf + 0.06, z0 + 0.002), (0.085, 0.05, min(0.20, h - 0.05)), print_=('confetti', 'waves', 'dots')[q],
                      palette=pal_, seed=so + r * 3 + c + q)
    elif kind == 'basket':
        kp.folded(nm, xc, yf + 0.03 + min(0.15, d / 2), z0 + 0.002, (w - 0.05, min(0.28, d - 0.06), 0.05), [SAGE, BUTTER, DUSTY, (236, 234, 228)], 4, rng, axis='x')


def build_cubbies(rng):
    nm = 'cub'
    x0, x1 = CUB_X[0], CUB_X[-1]
    nr = len(CUB_Z) - 1
    for r in range(nr):
        yb = cubby_back(r)
        z0 = CUB_Z[r]
        # shelf board under this row (the floor row sits on a plinth board)
        add(nm, box(x0, CUB_YF, z0, x1, yb, z0 + BOARD), 'oak_x')
        for c in range(len(CUB_X)):
            xa = CUB_X[c] - (BOARD / 2 if 0 < c < len(CUB_X) - 1 else (0.0 if c == 0 else BOARD))
            xb = xa + BOARD
            add(nm, box(xa, CUB_YF, z0 + BOARD, xb, yb, CUB_Z[r + 1]), 'oak_y')
    add(nm, box(x0, CUB_YF, CUB_Z[-1], x1, cubby_back(nr - 1), CUB_Z[-1] + BOARD), 'oak_x')
    for r in range(nr):
        add(nm, box(x0, cubby_back(r), CUB_Z[r] + BOARD, x1, cubby_back(r) + 0.012, CUB_Z[r + 1]), 'shell_in')
    ztop = AZ + math.sqrt((RI - RIB) ** 2 - (CUB_YF - AY) ** 2) - 0.01
    add(nm, box(x0, CUB_YF, CUB_Z[-1] + BOARD, x1, CUB_YF + 0.02, ztop), 'oak_x')
    for r in range(nr):
        yb = cubby_back(r)
        for c in range(len(CUB_X) - 1):
            xa = CUB_X[c] + (BOARD / 2 if c > 0 else BOARD)
            xb = CUB_X[c + 1] - (BOARD / 2 if c < len(CUB_X) - 2 else BOARD)
            cn = f'cb{r}_{c}'
            fill_cubby(cn, r, c, xa + 0.01, xb - 0.01, CUB_Z[r] + BOARD, CUB_Z[r + 1], CUB_YF, yb, rng)
            CUBBIES.append((cn, r, c))


def build_kitchen(rng):
    x0, x1 = KIT_X
    yf, yb = 1.22, 1.80
    # base cabinet: oak carcass, sage fronts (three doors), toe kick
    add('kbase', box(x0, yf + 0.06, FZ, x1, yb, FZ + 0.10), 'oak_x')
    add('kbase', box(x0, yf + 0.02, FZ + 0.10, x1, yb, FZ + 0.86), 'oak_x')
    xs = np.linspace(x0 + 0.01, x1 - 0.01, 4)
    for k in range(3):
        add('kbase', box(xs[k] + 0.004, yf, FZ + 0.115, xs[k + 1] - 0.004, yf + 0.018, FZ + 0.845), 'sagef')
        add('kbase', box(xs[k + 1] - 0.06, yf - 0.012, FZ + 0.70, xs[k + 1] - 0.045, yf, FZ + 0.80), 'steel')
    # the stone worktop, a backsplash board, the hob and the sink
    zt = FZ + 0.90
    add('ktop', box(x0 - 0.02, yf - 0.02, FZ + 0.86, x1 + 0.02, 2.06, zt), 'stone')
    add('ktop', box(x0 - 0.02, 2.02, zt, x1 + 0.02, 2.06, zt + 0.10), 'stone')
    hx = x0 + 0.34
    add('ktop', box(hx - 0.26, 1.42, zt, hx + 0.26, 1.90, zt + 0.008), 'hob')
    for (ox, oy, rr) in ((-0.12, -0.1, 0.085), (0.12, 0.1, 0.07)):
        add('ktop', lathe([(rr - 0.012, zt + 0.0085), (rr, zt + 0.0085), (rr, zt + 0.0095), (rr - 0.012, zt + 0.0095)], n=24, c=(hx + ox, 1.66 + oy)), 'hobring')
    sx = x1 - 0.36
    add('ktop', box(sx - 0.22, 1.40, zt + 0.0005, sx + 0.22, 1.86, zt + 0.004), 'steel')
    add('ktop', tube([(sx, 1.93, zt), (sx, 1.93, zt + 0.26), (sx, 1.78, zt + 0.30)], 0.014, n=10), 'steel')
    # open oak shelves on the curved wall, a pegboard between
    for k, zs in enumerate((FZ + 1.38, FZ + 1.72)):
        ywall = min(shell_y(zs, RI - RIB), shell_y(zs + 0.30, RI - RIB)) - 0.02
        add('kshelf', box(x0, ywall - 0.30, zs, x1, ywall, zs + 0.03), 'oak_x')
        for bxx in (x0 + 0.1, x1 - 0.1):
            add('kshelf', box(bxx - 0.015, ywall - 0.02, zs - 0.12, bxx + 0.015, ywall, zs), 'oak_z')
    yp = min(shell_y(zt + 0.12, RI - RIB), shell_y(FZ + 1.34, RI - RIB)) - 0.03
    add('peg', box(x0 + 0.05, yp - 0.018, zt + 0.12, x1 - 0.05, yp, FZ + 1.34), 'peg')
    # shelf contents: jars, plates, mugs
    za = FZ + 1.41
    ywall = min(shell_y(za, RI - RIB), shell_y(za + 0.30, RI - RIB)) - 0.02
    fills = ('pasta', 'rice', 'coffee', 'pasta', 'rice', 'coffee', 'pasta')
    for q in range(7):
        kp.jar(f'kj{q}', (x0 + 0.10 + q * 0.17, ywall - 0.15, za), 0.05, 0.17, fills[q])
    zb_ = FZ + 1.75
    ywall2 = min(shell_y(zb_, RI - RIB), shell_y(zb_ + 0.30, RI - RIB)) - 0.02
    for q in range(4):                                # stacked plates
        add('kplates', lathe([(0.0, zb_ + q * 0.018), (0.11, zb_ + q * 0.018), (0.12, zb_ + q * 0.018 + 0.014), (0.0, zb_ + q * 0.018 + 0.006)], n=24,
                             c=(x0 + 0.20, ywall2 - 0.15)), 'mug_w')
    for q in range(3):
        cx = x0 + 0.48 + q * 0.16
        add('kmugs', lathe([(0.0, zb_), (0.04, zb_), (0.042, zb_ + 0.09), (0.036, zb_ + 0.09), (0.034, zb_ + 0.01), (0.0, zb_ + 0.01)], n=18, c=(cx, ywall2 - 0.13)),
            ('mug_w', 'pouf', 'mug_w')[q])
    kp.boxed('kmugs', (x1 - 0.22, ywall2 - 0.13, zb_), (0.20, 0.12, 0.22), print_='waves', palette=CALM[0], seed=5007)
    # the pegboard tools: ladle, spatula, pan, a whisk shape (simple)
    for q, (dx, ln) in enumerate(((0.18, 0.30), (0.36, 0.26), (0.62, 0.0), (0.92, 0.28), (1.10, 0.24))):
        px = x0 + dx
        nm = f'pegu{q}'
        if ln > 0.0:
            add(nm, tube([(px, yp - 0.03, FZ + 1.30), (px, yp - 0.03, FZ + 1.30 - ln)], 0.008, n=8), 'steel')
            add(nm, ellipsoid((px, yp - 0.035, FZ + 1.30 - ln - 0.03), (0.035, 0.012, 0.04), 8), 'steel' if q % 2 else 'oak_z')


def build_pan():
    """A frying pan hanging on the pegboard (built separately so it can be rotated to face the room)."""
    x0, x1 = KIT_X
    zt = FZ + 0.90
    yp = min(shell_y(zt + 0.12, RI - RIB), shell_y(FZ + 1.34, RI - RIB)) - 0.03
    P, N = lathe([(0.0, 0.0), (0.12, 0.0), (0.13, 0.035), (0.0, 0.006)], n=24)
    add('pan', xform((P, N), T(x0 + 0.66, yp - 0.04, FZ + 1.12) @ R('x', math.radians(90))), 'dark')
    add('pan', tube([(x0 + 0.66, yp - 0.03, FZ + 1.25), (x0 + 0.66, yp - 0.03, FZ + 1.33)], 0.01, n=8), 'dark')


def build_bunks(rng):
    """Two fold-down bunks on the west end of the north wall: hinged at the wall, stored tilted against the curve."""
    BUNKS.clear()
    x0, x1 = BUNK_X
    for k, (zh, blk) in enumerate(((FZ + 0.42, 'blk_c'), (FZ + 1.30, 'blk_y'))):
        yh = shell_y(zh, RI - RIB) - 0.07
        depth = 0.72
        # rest pose: horizontal, pointing south from the hinge
        nm = f'bunk{k}'
        add(nm, box(x0, yh - depth, zh - 0.05, x1, yh, zh), 'oak_x')                       # the board
        add(nm, box(x0, yh - depth, zh, x0 + 0.03, yh, zh + 0.08), 'oak_y')                 # end rails
        add(nm, box(x1 - 0.03, yh - depth, zh, x1, yh, zh + 0.08), 'oak_y')
        add(nm, box(x0 + 0.03, yh - depth, zh, x1 - 0.03, yh - depth + 0.03, zh + 0.06), 'oak_x')    # front rail
        add(nm, rbox((0.5 * (x0 + x1), yh - depth / 2 + 0.01, zh + 0.07), (x1 - x0 - 0.08, depth - 0.06, 0.12), 0.035), 'mattress')
        add(nm, rbox((x0 + 0.24, yh - depth / 2 + 0.01, zh + 0.165), (0.36, 0.52, 0.10), 0.045), 'pillow')
        # the blanket (lands after the bunk is down): a soft folded throw on the foot half
        add(f'blk{k}', rbox((0.5 * (x0 + x1) + 0.25, yh - depth / 2 + 0.01, zh + 0.145), (1.15, depth - 0.02, 0.04), 0.018), blk)
        add(f'blk{k}', rbox((x1 - 0.10, yh - depth / 2 + 0.01, zh + 0.11), (0.06, depth - 0.02, 0.10), 0.02), blk)
        # wall brackets (stay on the wall)
        for bxx in (x0 + 0.06, x1 - 0.06):
            add('bbrk', box(bxx - 0.02, yh - 0.02, zh - 0.10, bxx + 0.02, yh + 0.05, zh), 'steel')
        # stored angle: rotated up about the hinge until the far edge clears the curved wall
        a_store = 84.0 if k == 0 else 66.0
        BUNKS.append(dict(name=nm, blk=f'blk{k}', zh=zh, yh=yh, depth=depth, a_store=a_store))
    # baskets under the lower bunk (Poly Haven, or boxes)
    if not (ph is not None and KIT):
        for q in range(3):
            add(f'bas{q}', box(x0 + 0.1 + q * 0.62, 1.40, FZ, x0 + 0.55 + q * 0.62, 1.75, FZ + 0.26), 'planter')


def build_floor_hatch(rng):
    """A floor hatch near the bunks (hinged on its west edge) over a bin of stored boxes; and the rising table."""
    hx0, hx1, hy0, hy1 = FH_RECT
    add('fh_lid', box(hx0 + 0.006, hy0 + 0.006, FZ - 0.04, hx1 - 0.006, hy1 - 0.006, FZ - 0.002), 'oakfloor')
    add('fh_lid', box(hx1 - 0.12, 0.5 * (hy0 + hy1) - 0.05, FZ - 0.002, hx1 - 0.08, 0.5 * (hy0 + hy1) + 0.05, FZ + 0.004), 'steel')
    add('fh_bin', box(hx0, hy0, FZ - 0.36, hx1, hy1, FZ - 0.34), 'oak_x')
    for b in ((hx0, hy0, hx0 + 0.015, hy1), (hx1 - 0.015, hy0, hx1, hy1), (hx0 + 0.015, hy0, hx1 - 0.015, hy0 + 0.015), (hx0 + 0.015, hy1 - 0.015, hx1 - 0.015, hy1)):
        add('fh_bin', box(b[0], b[1], FZ - 0.34, b[2], b[3], FZ - 0.045), 'oak_y')
    for q, pr_ in enumerate(('geo', 'stripes', 'dots', 'check')):
        pal_ = CALM[q]
        cx = hx0 + 0.17 + 0.34 * (q % 2); cy = hy0 + 0.17 + 0.34 * (q // 2)
        kp.boxed('fh_box', (cx, cy, FZ - 0.34), (0.30, 0.30, 0.22 + 0.04 * (q % 2)), print_=pr_, palette=pal_, seed=4040 + q)
    # the table: top flush in the floor when stowed; rises on a pedestal
    tx0, tx1, ty0, ty1 = TABLE
    add('tab', box(tx0, ty0, TAB_H - 0.035, tx1, ty1, TAB_H), 'oak_x')
    add('tab_leg', box(0.5 * (tx0 + tx1) - 0.06, 0.5 * (ty0 + ty1) - 0.06, FZ - 0.12, 0.5 * (tx0 + tx1) + 0.06, 0.5 * (ty0 + ty1) + 0.06, TAB_H - 0.035), 'steel')
    add('tab_well', box(tx0 - 0.01, ty0 - 0.01, FZ - 0.14, tx1 + 0.01, ty1 + 0.01, FZ - 0.12), 'oakfloor')
    # the mug she drinks from (rides her hand) and a bowl on the table
    add('mug', lathe([(0.0, 0.0), (0.04, 0.0), (0.043, 0.095), (0.037, 0.095), (0.035, 0.01), (0.0, 0.01)], n=18), 'mug')
    add('mug', tube([(0.043, 0.0, 0.025), (0.07, 0.0, 0.035), (0.072, 0.0, 0.065), (0.043, 0.0, 0.075)], 0.008, n=8), 'mug')
    # a pouf to sit on, a striped rug
    add('pouf', rbox((POUF[0], POUF[1], FZ + 0.21), (0.46, 0.46, 0.42), 0.09), 'pouf')
    add('rug', rbox((RUG_C[0], RUG_C[1], FZ + 0.006), (1.9, 0.92, 0.012), 0.005), 'rug')


TAB_H = FZ + 0.74
POUF = (0.52, 0.60)
RUG_C = (1.20, 0.62)


def build_end(rng):
    """The east end behind the ladder: water jugs on a low oak shelf, a basket; west end: a tall narrow shelf."""
    x0, x1 = 3.15, CX1 - 0.04
    add('eshelf', box(x0, 0.70, FZ + 0.42, x1, 1.72, FZ + 0.45), 'oak_x')
    for q in range(3):
        cy = 0.88 + q * 0.32
        for lv, zb_ in enumerate((FZ, FZ + 0.45)):
            nm = f'jug{q}_{lv}'
            add(nm, lathe([(0.0, zb_), (0.11, zb_), (0.12, zb_ + 0.03), (0.12, zb_ + 0.26), (0.06, zb_ + 0.33), (0.03, zb_ + 0.36), (0.0, zb_ + 0.36)], n=20,
                          c=(0.5 * (x0 + x1) + 0.02, cy)), 'jug')
            add(nm, lathe([(0.0, zb_ + 0.36), (0.032, zb_ + 0.36), (0.032, zb_ + 0.40), (0.0, zb_ + 0.40)], n=14, c=(0.5 * (x0 + x1) + 0.02, cy)), 'cap_w')


# ------------------------------------------------------------------------------------------- the garden
def build_house():
    x0, x1, y0, y1 = HOUSE
    t = 0.2
    H = HOUSE_H
    gx0, gx1, gz1 = -3.6, 2.0, 2.45
    add('house', box(x0, y0, 0.0, gx0, y0 + t, H), 'wall_w')
    add('house', box(gx1, y0, 0.0, x1, y0 + t, H), 'wall_w')
    add('house', box(gx0, y0, gz1, gx1, y0 + t, H), 'wall_w')
    add('house', box(x0, y1 - t, 0.0, x1, y1, H), 'wall_w')
    add('house', box(x0, y0 + t, 0.0, x0 + t, y1 - t, H), 'wall_w')
    add('house', box(x1 - t, y0 + t, 0.0, x1, y1 - t, H), 'wall_w')
    add('house', box(x0 - 0.35, y0 - 0.55, H, x1 + 0.35, y1 + 0.2, H + 0.22), 'wall_w')
    add('house', box(x0 + t, y0 + t, 0.0, x1 - t, y1 - t, 0.02), 'int_floor')
    add('house', box(x0 + t, y0 + t, H - 0.02, x1 - t, y1 - t, H - 0.001), 'int_w')
    for gx in np.linspace(gx0, gx1, 4):
        add('house', box(gx - 0.03, y0 + 0.06, 0.02, gx + 0.03, y0 + 0.14, gz1), 'trim')
    add('house', box(gx0, y0 + 0.06, gz1 - 0.06, gx1, y0 + 0.14, gz1), 'trim')
    add('house', box(gx0, y0 + 0.06, 0.0, gx1, y0 + 0.14, 0.04), 'trim')
    xs = np.linspace(gx0, gx1, 4)
    for k in (0, 2):
        add('glass', quad((xs[k] + 0.03, y0 + 0.10, 0.04), (xs[k + 1] - 0.03, y0 + 0.10, 0.04), (xs[k + 1] - 0.03, y0 + 0.10, gz1 - 0.06),
                          (xs[k] + 0.03, y0 + 0.10, gz1 - 0.06), (0, -1, 0)), 'glass')
    add('house', rbox((-0.8, 11.0, 0.22), (2.4, 0.9, 0.42), 0.08), 'sofa')
    add('house', rbox((-0.8, 11.35, 0.55), (2.4, 0.22, 0.45), 0.08), 'sofa')


def build_deck():
    x0, x1, y0, y1, zt = DECK
    add('deck', box(x0, y0, 0.002, x1, y1, zt), 'deck')
    add('deck', box(-1.6, y0 - 0.42, 0.002, 0.2, y0, zt * 0.5), 'deck')
    for k, (x, y) in enumerate(((-0.6, 6.15), (0.2, 5.2), (1.0, 4.25), (1.7, 3.3), (2.3, 2.35))):
        add('path', rbox((x, y, 0.018), (0.72, 0.44, 0.035), 0.01), 'pave')


def build_crane():
    """The crane's hook block, its cables up out of frame, a spreader bar and two coral lifting straps (ride the capsule)."""
    top = AZ + RO + RIB
    add('crane', box(-0.22, AY - 0.12, top + 1.55, 0.22, AY + 0.12, top + 1.95), 'crane_y')
    add('cable', tube([(0.0, 0.0, 0.0), (0.0, 0.0, 1.0)], 0.028, n=8), 'cable')
    tip = np.array(JIB_TIP); base = np.array(JIB_BASE)
    add('jib', tube([tuple(base), tuple(tip)], [0.26, 0.16], n=14), 'crane_y')
    add('jib', lathe([(0.0, tip[2] - 0.25), (0.22, tip[2] - 0.25), (0.22, tip[2] + 0.2), (0.0, tip[2] + 0.2)], n=16, c=(tip[0], tip[1])), 'crane_y')
    cx, cy = base[0] - 0.4, base[1] + 0.8
    add('jib', rbox((cx, cy, 0.55), (1.9, 3.6, 0.9), 0.12), 'crane_y')
    add('jib', rbox((cx + 0.4, cy - 1.3, 1.45), (0.9, 0.9, 0.9), 0.08), 'crane_y')
    add('jib', box(cx + 0.03, cy - 1.76, 1.15, cx + 0.77, cy - 1.74, 1.75), 'glass')
    for sx in (-0.8, 0.8):
        for sy in (-1.2, 1.2):
            add('jib', lathe([(0.0, -0.32), (0.32, -0.32), (0.32, 0.0), (0.0, 0.0)], n=16, c=(0, 0)) if False else
                xform(tube([(0, -0.18, 0), (0, 0.18, 0)], 0.33, n=16), T(cx + sx * 1.05, cy + sy, 0.33) @ R('z', math.pi / 2)), 'cable')
    add('crane', lathe([(0.0, top + 1.55), (0.05, top + 1.55), (0.05, top + 1.38), (0.0, top + 1.38)], n=12, c=(0.0, AY)), 'steel')
    add('crane', box(-2.6, AY - 0.06, top + 1.14, 2.6, AY + 0.06, top + 1.24), 'crane_y')
    for sx in (-2.5, 2.5):
        add('crane', tube([(sx, AY, top + 1.14), (sx, AY, top + 0.02)], 0.012, n=6), 'cable')
        add('crane', tube([(0.0, AY, top + 1.38), (sx * 0.98, AY, top + 1.24)], 0.012, n=6), 'cable')
        # strap round the tube (a ring just outside the shell)
        ang = np.linspace(0, 2 * math.pi, 41)
        pts = [(sx, AY + (RO + RIB + 0.012) * math.cos(a), AZ + (RO + RIB + 0.012) * math.sin(a)) for a in ang]
        add('crane', tube(pts, 0.022, n=6, caps=False), 'strap')


def build_people():
    global WM, BD
    WM = fg.Person('wm', 'woman', look=WOMAN).build('stand', at=(POUF[0], POUF[1], 270.0), floor=FZ)
    BD = fg.Person('bd', 'man', look=BUILDER).build('stand', at=(-2.4, 3.8, 200.0))
    add_helmet(BD)
    global WM_SIT
    WM_SIT = WM.sit_pose(SEAT, floor=FZ)


def add_helmet(fig):
    p = fig.p
    hx, hy, hz = p['head']
    zc = p['neck'] + 0.6 * hz
    prof = [(0.0, zc + hz * 1.02), (hx * 0.6, zc + hz * 0.95), (hx * 1.0, zc + hz * 0.55), (hx * 1.12, zc + hz * 0.12),
            (hx * 1.30, zc + hz * 0.02), (hx * 1.30, zc - hz * 0.02), (hx * 1.05, zc + hz * 0.04)]
    P, N = lathe(prof, n=24, c=(0.0, 0.010))
    add(f'{fig.inst}_head', xform((P, N), fig.bind['head']), 'helmet')


WOMAN = dict(skin=(232, 196, 170), top=(176, 198, 220), bottom=(236, 232, 222), shoes=(244, 244, 242), sole=(220, 220, 216),
             hair=(92, 62, 42), hair_style='pony', sleeves='long')
BUILDER = dict(skin=(206, 160, 128), top=(206, 224, 72), bottom=(64, 78, 104), shoes=(70, 64, 58), sole=(60, 58, 56),
               hair=(70, 54, 42), hair_style='short', sleeves='long')
WM = BD = None


N_DUST = 8
N_AIR = 36


def build_fx():
    for k in range(N_DUST):
        if BLENDER_RUN:
            card(f'dst{k}', 'dust')
        else:
            add(f'dst{k}', ellipsoid((0, 0, 0), (0.5, 0.5, 0.3), 8), 'dust')
    for k in range(N_AIR):
        add(f'air{k}', ellipsoid((0, 0, 0), (0.095, 0.095, 0.095), 12), 'air')
    # a small bird on the lawn (body, head, beak, tail)
    add('bird', ellipsoid((0, 0, 0.07), (0.05, 0.08, 0.045), 10), 'bird')
    add('bird', ellipsoid((0, 0.065, 0.115), (0.032, 0.032, 0.032), 10), 'bird')
    add('bird', ellipsoid((0, 0.03, 0.075), (0.042, 0.05, 0.035), 8), 'bird_b')
    add('bird', ellipsoid((0, 0.105, 0.112), (0.008, 0.02, 0.008), 6), 'dark')
    add('bird', box(-0.02, -0.13, 0.07, 0.02, -0.06, 0.085), 'bird')
    add('bird', tube([(-0.015, 0.0, 0.03), (-0.015, 0.0, 0.0)], 0.004, n=5), 'dark')
    add('bird', tube([(0.015, 0.0, 0.03), (0.015, 0.0, 0.0)], 0.004, n=5), 'dark')


def build():
    rng = np.random.default_rng(10)
    materials()
    build_block()
    build_tiles()
    build_fill()
    build_capsule()
    build_shaft()
    build_planter(rng)
    build_beds(rng)
    build_cubbies(rng)
    build_kitchen(rng)
    build_pan()
    build_bunks(rng)
    build_floor_hatch(rng)
    build_end(rng)
    build_house()
    build_deck()
    build_crane()
    build_fx()
    build_people()
    if not BLENDER_RUN:
        for bb in (box(-400, 600, -40, 400, 602, 300), box(-400, -602, -40, 400, -600, 300), box(-402, -600, -40, -400, 600, 300),
                   box(400, -600, -40, 402, 600, 300), box(-400, -600, 298, 400, 600, 300)):
            add('skybox', bb, 'sky')
    add('_t', (np.array([[[0, 0, -60.0], [0.001, 0, -60.0], [0, 0.001, -60.0]]]), np.array([[[0, 0, 1.0]] * 3])), 'base')
    if ph is not None and KIT:
        kit_looks()
        ph.model('tree0', 'island_tree_02', at=(-6.4, 10.4, 0.0), height=4.8, yaw=30, proxy_mat='leaf')
        ph.model('tree1', 'tree_small_02', at=(5.8, 9.6, 0.0), height=3.6, yaw=200, proxy_mat='leaf')
        ph.model('planter', 'flower_heliophila', at=(2.95, 1.05, PLANTER[4] - 0.06), size=1.25, yaw=0, mode='ride')
        ph.model('table0', 'outdoor_table_chair_set_01', at=(-3.8, 7.9, DECK[4]), size=1.9, yaw=10, proxy_mat='sofa')
        ph.model('ktop', 'vintage_electric_kettle', at=(KIT_X[0] + 0.24, 1.58, FZ + 0.908), height=0.24, yaw=200, mode='ride')
        ph.model('kplant', 'potted_plant_04', at=(KIT_X[1] - 0.16, 1.92, FZ + 1.75), height=0.26, yaw=30)
        ph.model('bowl', 'wooden_bowl_01', at=(-0.50, 0.66, TAB_H), height=0.08, yaw=0, proxy_mat='planter')
        ph.model('bowl', 'food_apple_01', at=(-0.50, 0.66, TAB_H + 0.02), height=0.075, yaw=30, mode='ride')
        for q in range(3):
            ph.model(f'bas{q}', 'wicker_basket_02', at=(BUNK_X[0] + 0.32 + q * 0.62, 1.55, FZ), height=0.24, yaw=0)
        ph.credits(HERE)


# ------------------------------------------------------------------------------------------- beat sheet (seconds)
VO = [(0.08, 3.45), (3.67, 6.93), (7.16, 11.21), (11.43, 15.54), (15.77, 19.18), (19.40, 24.24), (24.46, 27.96),
      (28.18, 31.91), (32.13, 35.25), (35.72, 39.13), (39.35, 40.55)]
HOOK_END = 3.52                                   # the teaser ends: rewind cut to the empty lawn
T_FIN = 41.5                                      # the teaser shows the build state at this time
PL_HOOK = (0.02, 0.50)                            # the planter slides aside (east)
LID_HOOK = (0.70, 0.98)                           # the hatch flips open
TILE_OUT = (3.56, 4.70)                           # the lawn tiles pop out (near the lens first)
DIG_T = [5.16, 5.48, 5.80, 6.12, 6.44]            # the hole drops a layer at each
CAP_IN, CAP_LAND = 7.10, 9.85                     # the capsule is lowered in by crane
CRANE_UP = (10.20, 11.25)
SHAFT_T = 10.78
CUT_S = 11.30                                     # the section cut: the capsule's south part goes
FILL_T = [11.52, 11.86, 12.20, 12.54, 12.88]
TILE_BACK = (13.02, 13.92)
LAWN_SEAL = 14.05                                 # the tiles are swapped for one seamless lawn (no seams)
COLLAR_T, LID_T = 14.08, 14.42
PL_BACK = (14.78, 15.28)
BED_T = 15.42
XR = (15.80, 16.12, 19.30)                        # the x-ray: fade in, full, snap back at the cut
PIPE_T = [16.42, 16.58, 16.74, 16.90]
FCAP_T = 17.06
AIR = (16.95, 19.20)
LED_T = 19.48
CUB_T = (19.36, 19.72)
CB_T0, CB_DT = 19.82, 0.034
KB_T, KT_T, KS_T, PEG_T = 22.98, 23.26, 23.46, 23.56
KJ_T0 = 23.70
PAN_T0 = 24.42
JUG_T0 = 24.98
BUNKS_IN = (25.62, 25.84)
BAS_T0 = 25.98
RUG_T, POUF_T = 26.42, 26.72
BUNK_T = [(28.30, 28.86), (29.06, 29.56)]
BLK_T = [28.98, 29.68]
FH_T = (29.96, 30.32, 32.05)
TAB_T = (30.86, 31.56)
CLIMB = (31.95, 33.65)
WALK = (33.65, 35.25)
SIT_T = (35.25, 35.62)
PAYOFF = 35.72
SIP = (36.35, 37.15)
BIRD = [(35.72, (1.70, 0.45)), (36.45, (1.45, 0.80)), (37.40, (1.15, 0.65)), (38.35, (0.90, 1.00))]
FINAL_T = 39.30


def remap(t):
    """The teaser (hook) shows the finished bunker: every build function sees t = T_FIN before HOOK_END."""
    return T_FIN if t < HOOK_END else t


# ------------------------------------------------------------------------------------------- camera
def P_(x, y, z, yaw, pitch, vf=60.0):
    return dict(pos=(x, y, z), yaw=yaw, pitch=pitch, vf=vf)


def look(x, y, z, tx, ty, tz, vf=60.0):
    dx, dy, dz = tx - x, ty - y, tz - z
    return P_(x, y, z, math.degrees(math.atan2(dx, dy)), math.degrees(math.atan2(dz, math.hypot(dx, dy))), vf)


F = FZ


def orbit(tx, ty, tz, az, el, dist, vf=60.0):
    """A camera looking at (tx, ty, tz) from azimuth az (degrees from north, toward the camera), elevation el."""
    a, e = math.radians(az), math.radians(el)
    x = tx - dist * math.cos(e) * math.sin(a); y = ty - dist * math.cos(e) * math.cos(a); z = tz + dist * math.sin(e)
    return look(x, y, z, tx, ty, tz, vf)


# (t0, t1, (start, end), hard cut into this station)
ST = [
    (0.00, 0.74, (orbit(1.45, 0.9, -1.40, 8.0, 34.0, 6.6, 55), orbit(1.45, 0.9, -1.40, 5.0, 34.0, 4.9, 55)), False),        # 0 hook: split from above, fast push in
    (0.74, 1.04, (look(2.20, -0.50, 1.70, 2.95, 1.05, -0.4, 66), look(2.90, 0.70, 1.15, 2.95, 1.05, -0.6, 66)), True),           # 1 over the hatch: lid flips
    (1.04, 1.56, (look(2.90, 0.70, 1.15, 2.95, 1.05, -0.6, 66), P_(2.95, 0.98, AZ + 0.45, -72.0, -30.0, 68)), False),             # 2 the dive down the shaft
    (1.56, 3.52, (P_(2.95, 0.98, AZ + 0.45, -72.0, -30.0, 68), look(4.2, -6.4, 1.6, 0.6, 1.5, -1.4, 54)), False),                 # 3 pull back out and up
    (3.52, 5.06, (look(-5.4, -1.8, 1.25, -1.8, 1.6, -0.35, 60), look(-4.9, -1.2, 1.05, -1.6, 1.6, -0.40, 60)), True),           # 3 lawn tiles pop
    (5.06, 7.02, (look(-1.2, -9.6, 0.9, 0.0, 1.0, -2.2, 54), look(0.6, -8.8, 0.2, 0.2, 1.0, -2.6, 54)), True),                # 5 section: steps down (builder on the lawn)
    (7.02, 9.10, (look(-8.6, -11.0, 3.2, -0.6, 2.0, 1.4, 56), look(-7.6, -11.4, 2.6, -0.4, 2.0, 0.6, 56)), True),             # 6 the crane lowers it (jib, hook, straps, hole)
    (9.10, 11.30, (look(8.0, -10.2, 3.2, 0.0, 1.4, -0.9, 56), look(7.0, -10.8, 2.6, 0.0, 1.4, -1.2, 56)), True),             # 7 it lands (wide, with the crane)
    (11.30, 13.55, (orbit(2.6, 1.0, -1.70, -22.0, 24.0, 7.0, 56), orbit(2.4, 1.0, -1.55, -14.0, 27.0, 6.2, 56)), True),              # 8 backfill (east end in section, layers dropping in)
    (13.55, 15.62, (look(5.6, -2.8, 3.3, 2.7, 1.1, 0.10, 54), look(4.7, -2.1, 2.6, 2.8, 1.1, 0.15, 54)), True),                 # 8 tiles, lid, planter
    (15.62, 17.45, (orbit(-0.8, 1.0, -1.85, 16.0, 20.0, 8.6, 58), orbit(-1.0, 1.0, -1.90, 7.0, 18.0, 7.8, 58)), True),              # 10 x-ray wide: garden to den
    (17.45, 19.30, (look(-3.3, -3.1, 0.9, -1.55, 1.6, -0.9, 56), look(-2.3, -1.8, -0.5, -1.45, 1.4, -2.1, 58)), True),            # 11 air down the pipe, pushing in
    (19.30, 21.30, (orbit(-0.30, 1.30, AZ - 0.10, 52.0, 10.0, 5.6, 58), orbit(-0.25, 1.30, AZ - 0.05, 46.0, 9.0, 3.9, 58)), True),  # 12 money shot: 3/4 of the shell, pushing in
    (21.30, 22.90, (look(-1.70, -1.55, F + 0.95, -0.25, 1.5, F + 1.20, 56), look(-1.25, -1.30, F + 1.25, -0.20, 1.5, F + 1.20, 56)), True),  # 12 cubbies close
    (22.90, 24.35, (look(1.05, -1.95, F + 1.45, 1.80, 1.7, F + 0.95, 58), look(1.40, -1.55, F + 1.55, 1.85, 1.7, F + 1.05, 58)), True),    # 13 kitchen
    (24.35, 26.20, (look(1.65, -1.70, F + 1.25, 2.70, 1.5, F + 0.85, 58), look(2.15, -1.40, F + 1.10, 2.85, 1.5, F + 0.80, 58)), True),    # 14 pegboard, water
    (26.20, 28.05, (look(-1.9, -2.2, F + 1.25, -1.2, 1.5, F + 0.9, 58), look(1.4, -2.2, F + 1.20, 1.2, 1.5, F + 0.9, 58)), True),       # 16 slide along the packed wall
    (28.05, 29.85, (look(-0.30, -0.95, F + 1.30, -2.45, 1.45, F + 0.80, 62), look(-0.55, -1.20, F + 1.15, -2.45, 1.45, F + 0.85, 62)), True),  # 16 bunks
    (29.85, 30.75, (look(-0.55, -1.25, F + 1.65, -1.06, 0.55, F - 0.05, 56), look(-0.70, -1.05, F + 1.50, -1.06, 0.55, F - 0.05, 56)), True),  # 17 floor hatch
    (30.75, 32.05, (look(1.05, -1.65, F + 1.05, -0.35, 0.62, F + 0.40, 58), look(0.85, -1.45, F + 0.95, -0.35, 0.62, F + 0.45, 58)), True),   # 18 table rises
    (32.05, 34.05, (look(1.75, -0.85, F + 0.55, 2.95, 1.25, F + 1.75, 62), look(1.90, -0.95, F + 0.60, 2.95, 1.25, F + 1.05, 62)), True),     # 19 the climb
    (34.05, 35.72, (look(2.20, -1.90, F + 1.35, 1.8, 0.9, F + 0.85, 58), look(1.55, -1.85, F + 1.25, 0.9, 0.8, F + 0.80, 58)), True),       # 20 walk to the table
    (35.72, 37.55, (orbit(1.05, 0.9, -1.45, 4.0, 34.0, 4.9, 55), orbit(1.10, 0.9, -1.45, 1.0, 35.0, 5.4, 55)), True),      # 22 payoff: split from above
    (37.55, 39.30, (orbit(1.20, 0.9, -1.50, -34.0, 32.0, 4.5, 55), orbit(1.20, 0.9, -1.50, -24.0, 33.0, 5.0, 55)), True),      # 23 payoff: orbit from the east
    (39.30, DUR, (look(4.6, -7.2, 3.2, 0.3, 2.0, -1.5, 50), look(6.6, -8.6, 4.6, 0.0, 2.4, -1.4, 48)), True),                           # 23 final wide
]
PAN = 7.0
SHAKES = [(0.05, 0.8), (CAP_LAND, 1.1)]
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
            p = np.array(c['pos']) + 0.03 * k * np.array([math.sin(2 * math.pi * 17 * tau), 0.4 * math.cos(2 * math.pi * 13 * tau),
                                                            math.sin(2 * math.pi * 23 * tau + 0.6)])
            c = dict(c); c['pos'] = tuple(p); c['pitch'] = c['pitch'] + 0.7 * k * math.sin(2 * math.pi * 19 * tau)
    return c


def pan_of(i):
    if i in (0, 1, 2, 3, 20, 21, len(ST) - 1):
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
                s = 1 - (1 - u) ** 3
            elif i in (1, 2, 3):                          # the hook: accelerating dive, easing pull-back
                s = (u * u * (3 - 2 * u)) if i == 3 else (0.35 * u + 0.65 * u * u if i == 2 else 0.6 * u + 0.4 * (1 - (1 - u) ** 2))
            elif i == len(ST) - 1:
                s = 0.6 * u + 0.4 * math.sin(math.pi * u / 2)
            else:
                s = 0.55 * u + 0.45 * (1 - (1 - u) ** 3)
            c = _pose(a, b, s)
            c['yaw'] += pan_of(i) * (s - 0.5)
            if i == 21:
                c = track_woman(c, t)
            return shake(c, t)
    return _pose(*ST[-1][2], 1.0)


def track_woman(c, t):
    x, y, z = woman_at(t)
    p = np.array(c['pos'])
    d = np.array([x, y, FZ + 0.95]) - p
    c = dict(c)
    c['yaw'] = math.degrees(math.atan2(d[0], d[1]))
    c['pitch'] = math.degrees(math.atan2(d[2], math.hypot(d[0], d[1])))
    return c


# ------------------------------------------------------------------------------------------- lights (fixed slots)
LSKY = (2.4, 2.6, 3.0)
LSUN = (26000.0, 25000.0, 23000.0)
LFILL = (1.9, 1.88, 1.85)
LLED = (5.6, 5.3, 4.8)
LDAY = (3.0, 3.2, 3.6)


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


def ramp(t, on, off=1e9, r=0.08):
    return c01((t - on) / r) * (1 - c01((t - off) / r))


def cap_dz(t):
    """The capsule's height offset while it is lowered."""
    if REST:
        return 0.0
    t = remap(t)
    if t < CAP_IN:
        return 60.0
    if t < CAP_LAND:
        u = c01((t - CAP_IN) / (CAP_LAND - CAP_IN))
        return 6.0 * (1 - u) ** 1.4
    tau = t - CAP_LAND
    return 0.05 * math.exp(-tau / 0.07) * abs(math.sin(math.pi * tau / 0.12))


def cap_swing(t):
    t = remap(t)
    if REST or t >= CAP_LAND or t < CAP_IN:
        return 0.0
    u = (t - CAP_IN) / (CAP_LAND - CAP_IN)
    return 2.2 * math.sin(2 * math.pi * (t - CAP_IN) / 1.7) * (1 - u) ** 1.2


HOOK_PT = (0.0, AY, AZ + RO + RIB + 1.95)
JIB_TIP = (0.0, AY, 7.6)
JIB_BASE = (-5.2, 6.6, 1.6)


def cap_M(t):
    a = cap_swing(t)
    M = T(0, 0, cap_dz(t))
    if abs(a) > 1e-6:
        M = M @ about(HOOK_PT, R('y', math.radians(a)))
    return M


def interior_on(t):
    t = remap(t)
    return 1.0 if (REST or t >= CAP_LAND) else 0.0


def led_on(t):
    t = remap(t)
    if REST:
        return 1.0
    if t < LED_T:
        return 0.0
    if LED_T + 0.06 <= t < LED_T + 0.12:
        return 0.25
    return 1.0


def lights(mats4, vis):
    t = mats4['_t'][0, 3] if '_t' in mats4 else 0.0
    pv = 0.0 if BLENDER_RUN else 1.0
    ins = interior_on(t)
    led = led_on(t)
    tt = remap(t)
    dz = cap_dz(t)
    Ls = []
    Ls.append(rect_light((-600.0, -600.0, 290.0), (0.0, 1200.0, 0.0), (1200.0, 0.0, 0.0), kk(LSKY, pv), always=1))     # 0 sky
    sc = np.array([0.0, 2.0, 0.0]) - SUN_DIR * 60.0
    Ls.append(spot_rect(tuple(sc), tuple(SUN_DIR), 1.2, kk(LSUN, pv), 0.0))                                   # 1 sun
    Ls.append(facing((0.0, -6.5, -2.2), (0, 1, 0.08), 15.0, 5.0, kk(LFILL, 0.55)))                          # 2 section fill
    for k, yy in enumerate((AY - 0.42, AY + 0.42)):                                                         # 3, 4 LED rows
        zz = AZ + math.sqrt((RI - RIB) ** 2 - (yy - AY) ** 2) - 0.05 + dz
        Ls.append(facing((0.0, yy, zz), (0, -0.15 if k == 0 else 0.15, -1), 6.4, 0.10, kk(LLED, 1.4 * led * ins)))
    Ls.append(facing((0.0, 0.10, AZ + 0.55 + dz), (0, 1, -0.25), 6.6, 1.4, kk(LFILL, (0.55 + 0.35 * led) * ins)))   # 5 interior fill
    tx, ty = TUBE_XY
    zz = AZ + math.sqrt((RI - RIB) ** 2 - (ty - AY) ** 2) - 0.06 + dz
    day = ins * (1.0 if (REST or tt >= BED_T) else 0.0)
    Ls.append(facing((tx, ty, zz), (0, 0, -1), 0.36, 0.36, kk(LDAY, 3.2 * day)))                             # 6 daylight tube
    sh = 1.0 if (t < 1.7 or (CLIMB[0] - 0.1 <= t < WALK[1])) else 0.0
    Ls.append(facing((2.95, 1.05, -0.15), (0, 0, -1), 0.7, 0.7, kk(LFILL, 2.0 * sh)))                       # 7 shaft light
    Ls.append(facing((-3.20, 0.80, AZ + 0.3 + dz), (1, 0.1, -0.2), 1.6, 1.4, kk(LFILL, 0.55 * ins)))         # 8 west-end fill (bunks)
    Ls.append(facing((3.20, 0.60, AZ + 0.4 + dz), (-1, 0.1, -0.2), 1.6, 1.4, kk(LFILL, 0.45 * ins)))         # 9 east-end fill
    Ls.append(facing((-0.2, 0.35, FZ + 2.05 + dz), (0, 1, -0.45), 2.6, 0.5, kk(LFILL, 0.9 * ins)))           # 10 cubby-wall fill (top rows)
    return Ls


BLENDER = dict(
    exposure=-0.30,
    persistent=False,
    look='AgX - Medium High Contrast',
    separate=[],
    glass=[],
    translucent={},
    fill_lights=[2, 5, 7, 8, 9, 10],
    bake_px={},
    shutter=0.25,
    geo_bevel=0.004,
    geo_bevel_skip=('lawn', 'sec', 'hole', 'base', 'bed', 'tile', 'dig', 'fill', 'cap', 'led', 'ltd', 'shaft', 'house', 'glass', 'deck', 'path',
                    'dst', 'air', 'wm', 'bd', 'tree', 'table0', 'skybox', '_t', 'crane', 'fbed', 'pipe', 'fcap', 'ldome', 'ltube', 'rug',
                    'blk', 'bird', 'mug', 'kplates', 'kmugs', 'pan', 'pegu', 'jug', 'cb', 'kj', 'fh_box', 'bas', 'kplant', 'planter'),
    transparent_bounces=32,
    mp_cuts=None,
)


# ------------------------------------------------------------------------------------------- motion helpers
def land_z(t, t1, dur, h, bounce=0.04):
    if t < t1:
        u = c01((t - (t1 - dur)) / dur)
        return h * (1 - u * u)
    tau = t - t1
    return bounce * h * math.exp(-tau / 0.06) * abs(math.sin(math.pi * tau / 0.11))


def settle_s(t, t1, amp=0.03):
    tau = t - t1
    if tau < 0:
        return 1.0
    return 1 + amp * math.exp(-tau / 0.07) * math.sin(2 * math.pi * tau / 0.15)


def pop_s(t, t0, dur=0.20):
    """Scale for a pop-in: 0 before t0, overshoots slightly, settles to 1 (crisp, not rubbery)."""
    if t < t0:
        return 0.0
    u = (t - t0) / dur
    if u < 1:
        return max(0.0, eob(u, 1.2))
    return 1.0


def billboard(t, c, g, squash=0.75):
    cp = np.array(camera(t)['pos'])
    d = cp - c; d /= np.linalg.norm(d) + 1e-9
    yaw = math.atan2(d[0], -d[1])
    pitch = math.atan2(d[2], math.hypot(d[0], d[1]))
    return T(*c) @ R('z', yaw) @ R('x', pitch) @ S(g, g, g * squash)


def xr(t):
    """X-ray transparency of the soil (0 opaque .. 0.75 = 25% opacity)."""
    if REST:
        return 0.96 if REST_XRAY else 0.0
    a0, a1, b = XR
    if a0 <= t < b:
        return 0.96 * smooth(c01((t - a0) / (a1 - a0)))
    return 0.0


def bunk_angle(k, t):
    """Degrees the bunk is raised from horizontal (stored = a_store, down = 0)."""
    t = remap(t)
    a_st = BUNKS[k]['a_store']
    if REST:
        return 0.0
    t0, t1 = BUNK_T[k]
    if t < t0:
        return a_st
    if t < t1:
        u = (t - t0) / (t1 - t0)
        return a_st * (1 - u * u)                     # gravity: accelerates down
    tau = t - t1
    return -2.5 * math.exp(-tau / 0.07) * math.sin(math.pi * tau / 0.13) if tau < 0.4 else 0.0


def bunk_M(k, t):
    b = BUNKS[k]
    piv = (0.0, b['yh'], b['zh'])
    return about(piv, R('x', math.radians(-bunk_angle(k, t))))


def fh_angle(t):
    t = remap(t)
    if REST:
        return 0.0
    a0, a1, c = FH_T
    if t < a0 or t >= c:
        return 0.0
    u = c01((t - a0) / (a1 - a0))
    return 100.0 * eob(u, 0.8) if u < 1 else 100.0


def tab_rise(t):
    t = remap(t)
    if REST:
        return 1.0
    a, b = TAB_T
    if t < a:
        return 0.0
    if t < b:
        return smooth((t - a) / (b - a))
    return 1.0 + 0.012 * math.exp(-(t - b) / 0.07) * math.sin(2 * math.pi * (t - b) / 0.14)


# ------------------------------------------------------------------------------------------- the woman
SEAT = FZ + 0.42
WM_SIT = None


N_STEP = 6
RUNG = 0.28


def climb_phase(t):
    """(step index k, progress within the step 0..1) on the way down."""
    u = c01((t - CLIMB[0]) / (CLIMB[1] - CLIMB[0])) * N_STEP
    k = min(N_STEP - 1, int(u))
    return k, u - k


def climb_pose(t):
    """Facing the ladder: hands on the rails at chest height, one foot on a higher rung (bent), one lower (straighter).
    Each step the lower foot leads down and the legs swap; the hands slide down the rails."""
    k, f = climb_phase(t)
    w = smooth(c01(f / 0.7))                           # the swap happens in the first 70% of the step
    side = k % 2
    bent = dict(hip=62, knee=92, ankle=8)
    low = dict(hip=14, knee=18, ankle=4)
    A, B = (bent, low) if side == 0 else (low, bent)  # A = left, B = right at the step start; they swap during the step
    L = {kk: A[kk] + (B[kk] - A[kk]) * w for kk in A}
    Rr = {kk: B[kk] + (A[kk] - B[kk]) * w for kk in A}
    swing = math.sin(math.pi * w) * 10                 # the moving foot lifts off its rung a little
    q = dict(hip_l=L['hip'] + (swing if side == 1 else 0), knee_l=L['knee'] + (swing * 1.6 if side == 1 else 0), ankle_l=L['ankle'],
             hip_r=Rr['hip'] + (swing if side == 0 else 0), knee_r=Rr['knee'] + (swing * 1.6 if side == 0 else 0), ankle_r=Rr['ankle'],
             sh_l=118 + 8 * math.sin(math.pi * (w + side)), sh_r=118 - 8 * math.sin(math.pi * (w + side)),
             elbow_l=62, elbow_r=62, sh_l_out=14, sh_r_out=14, spine=8, neck=-4, neck_turn=-18)
    return q


def woman_at(t):
    """Pelvis (x, y, z) during the climb and the walk."""
    if t < CLIMB[1]:
        k, f = climb_phase(t)
        z1 = FZ + 0.98
        z0 = z1 + N_STEP * RUNG
        zz = z0 - RUNG * (k + smooth(c01(f / 0.7)))
        return 2.95, LAD_Y - 0.34, zz
    u = c01((t - WALK[0]) / (WALK[1] - WALK[0]))
    pts = [(2.95, LAD_Y - 0.36), (2.55, 0.85), (1.45, 0.62), (POUF[0] + 0.30, POUF[1])]
    L = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])]
    d = smooth(u) * sum(L)
    for (a, b), l in zip(zip(pts, pts[1:]), L):
        if d <= l:
            w = d / l
            return a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w, FZ + 0.98
        d -= l
    return pts[-1][0], pts[-1][1], FZ + 0.98


def seated_pose(t):
    q = dict(WM_SIT)
    q['neck_turn'] = -22
    # the mug: right hand near the chest; a sip lifts it
    lift = 0.0
    if SIP[0] <= t < SIP[1]:
        lift = math.sin(math.pi * (t - SIP[0]) / (SIP[1] - SIP[0]))
    q.update(sh_r=48 + 40 * lift, elbow_r=92 + 30 * lift, sh_r_out=10, sh_l=34, elbow_l=58, sh_l_out=8, neck=8 - 12 * lift)
    return q


def wm_state(t):
    """(pose, M, visible) for the woman."""
    if REST or t < HOOK_END or t >= SIT_T[1]:
        q = seated_pose(t if t >= HOOK_END else 37.0)
        return q, WM.root(q, (POUF[0], POUF[1], 270.0), seat=SEAT), True
    if t < CLIMB[0]:
        return 'stand', I4, False
    if t < CLIMB[1]:
        x, y, z = woman_at(t)
        q = climb_pose(t)
        if t > CLIMB[1] - 0.25:                        # last rung: arms come down
            q = fg.lerp_pose(q, 'stand', smooth((t - (CLIMB[1] - 0.25)) / 0.25))
        M0 = WM.root(q, (x, y, 0.0))
        M = M0.copy(); M[2, 3] = z - 0.98 + (M0[2, 3] - 0.0) + 0.98 - (M0[2, 3])
        M[2, 3] = z
        return q, M, True
    if t < SIT_T[0]:
        x, y, z = woman_at(t)
        dist = smooth(c01((t - WALK[0]) / (WALK[1] - WALK[0]))) * 2.2
        q = fg.walk_pose(dist / 1.25, 1.0)
        # heading along the path
        x2, y2, _ = woman_at(t + 0.05)
        yaw = math.degrees(math.atan2(x2 - x, y2 - y)) if math.hypot(x2 - x, y2 - y) > 1e-4 else 270.0
        if t < WALK[0] + 0.25:
            q = fg.lerp_pose('stand', q, smooth((t - WALK[0]) / 0.25))
        return q, WM.root(q, (x, y, yaw), floor=FZ), True
    # sitting down onto the pouf
    u = smooth((t - SIT_T[0]) / (SIT_T[1] - SIT_T[0]))
    q = fg.lerp_pose('stand', seated_pose(SIT_T[1]), u)
    Ma = WM.root('stand', (POUF[0] + 0.30 * (1 - u), POUF[1], 270.0), floor=FZ)
    Mb = WM.root(seated_pose(SIT_T[1]), (POUF[0], POUF[1], 270.0), seat=SEAT)
    M = Ma.copy(); M[:3, 3] = Ma[:3, 3] * (1 - u) + Mb[:3, 3] * u
    return q, M, True


def hand_M(q, M, side='r'):
    Ms = WM.fk(q, M)
    return Ms[f'farm_{side}'] @ T(0, 0, -WM.p['fore'] - 0.05)


def builder_state(t):
    if REST or t < HOOK_END or t >= CUT_S:
        return 'stand', I4, False
    look_ = 0.0
    if t < 5.0:
        look_ = -15.0
    elif t < 7.0:
        look_ = 10.0
    else:
        look_ = 25.0 * smooth((t - 7.0) / 1.5)
    q = dict(sh_l=18, sh_r=18, sh_l_out=38, sh_r_out=38, elbow_l=105, elbow_r=105, sh_l_rot=-30, sh_r_rot=-30, neck_turn=look_, neck=6 if t > 7.0 else 0)
    if 7.2 <= t < CAP_LAND + 0.3:                    # looks up at the load
        q['neck'] = -20 * smooth((t - 7.2) / 0.6) * (1 - smooth((t - CAP_LAND) / 0.3))
    return q, BD.root(q, (-2.4, 3.8, 200.0)), True


# ------------------------------------------------------------------------------------------- timeline
def timeline():
    tl = Timeline(rk, FPS)
    tl.custom('_t', lambda t: (T(t, 0, 0), False))
    ev = tl.ev

    def evd(t, name, strength, kind, **kw):
        ev(t, name, strength, kind)
        tl.events[-1].update(kw)

    def cus(name, fn):
        """fn(t) evaluated on the remapped (teaser) clock."""
        if name in rk.INST or name in getattr(ph, 'MODELS', {}):
            tl.custom(name, lambda t, fn=fn: fn(remap(t)))

    vis_after = lambda t0: (lambda t: (I4, REST or t >= t0))
    # ================= the hook (real clock): the planter slides aside, the lid flips open
    def planter_M(t):
        if REST:
            return I4, True
        if t < HOOK_END:
            u = c01((t - PL_HOOK[0]) / (PL_HOOK[1] - PL_HOOK[0]))
            return T(PL_SLIDE * eoc(u), 0, 0), True
        if t < PL_BACK[0]:
            return I4, False
        u = c01((t - PL_BACK[0]) / (PL_BACK[1] - PL_BACK[0]))
        return T(PL_SLIDE * (1 - eoc(u)), 0, 0), True
    tl.custom('planter', planter_M)
    lx0, ly1 = SX0 - SW - 0.02, SY1 + SW + 0.02

    def lid_M(t):
        if REST:
            return I4, True
        if t < HOOK_END:
            u = c01((t - LID_HOOK[0]) / (LID_HOOK[1] - LID_HOOK[0]))
            a = 112.0 * eob(u, 0.6) if u < 1 else 112.0
            return about((0.0, ly1, 0.035), R('x', math.radians(a))), True
        if t < LID_T - 0.25:
            return I4, False
        return T(0, 0, land_z(t, LID_T, 0.25, 0.9)), True
    tl.custom('lid', lid_M)
    evd(0.05, 'hook_hit', 1.0, 'hit')
    evd(0.45, 'pl_scrape', 0.5, 'scrape', len=0.4)
    ev(0.95, 'lid_open', 0.7, 'clunk')
    evd(1.60, 'dive_riser', 0.6, 'riser', len=0.9)
    ev(1.62, 'reveal_hit', 0.8, 'hit')
    evd(HOOK_END, 'rewind', 0.6, 'tr_rewind', dur=0.45)

    # ================= lawn tiles: out in the dig (toward the lens), back in the burial
    cam_hook = np.array(ST[4][2][0]['pos'])
    rng = np.random.default_rng(4)
    order = sorted(TILES + [('tile_c', 0.5 * (COL[0] + COL[1]), 0.5 * (COL[2] + COL[3]))],
                   key=lambda e: math.hypot(e[1] - cam_hook[0], e[2] - cam_hook[1]))
    n = len(order)
    for q, (nm, cx, cy) in enumerate(order):
        t_out = TILE_OUT[0] + (TILE_OUT[1] - TILE_OUT[0]) * (q / (n - 1)) ** 0.9
        t_back = TILE_BACK[0] + (TILE_BACK[1] - TILE_BACK[0]) * ((n - 1 - q) / (n - 1))
        c = np.array([cx, cy, TOPSOIL / 2])
        spin = rng.uniform(-1, 1, 3)
        back = nm != 'tile_c'

        def tf(t, t_out=t_out, t_back=t_back, c=c, spin=spin, back=back):
            if REST or t < HOOK_END:
                return I4, False
            if t < t_out:
                return I4, (not back) or t >= TILE_OUT[0]
            a = t - t_out
            if a < 0.75 and t < CAP_IN:
                u = a / 0.75
                hd = np.array([c[0] - cam_hook[0], 4.0, 0.0]); hd /= np.linalg.norm(hd) + 1e-9
                p = c + hd * 2.2 * u + np.array([0, 0, 1.6 * 4 * u * (1 - u) + 1.4 * u])
                rot = R('x', spin[0] * 2.4 * u) @ R('y', spin[1] * 2.4 * u)
                s = 1.0 - smooth(c01((u - 0.7) / 0.3))
                if s < 0.02:
                    return I4, False
                return T(*p) @ rot @ S(s, s, s) @ T(*(-c)), True
            if not back or t < t_back - 0.32 or t >= LAWN_SEAL:
                return I4, False
            return T(0, 0, land_z(t, t_back, 0.32, 1.3, 0.02)), True
        tl.custom(nm, tf)
        if q % 2 == 0:
            evd(t_out + 0.02, f'tpop{q}', 0.45 + 0.15 * (q % 3), 'pop', f0=250 + 18 * (q % 9))
        if back and q % 2 == 1:
            evd(t_back, f'tback{q}', 0.45, 'pop', f0=420 - 10 * (q % 9))

    tl.custom('lawn_h', lambda t: (I4, REST or t < TILE_OUT[0] or t >= LAWN_SEAL))

    # ================= the dig: four chunks per layer fly up and away
    for (nm, k, j, c) in DIG:
        t0 = DIG_T[k] + 0.018 * j

        def df(t, t0=t0, c=c, j=j):
            if REST or t < HOOK_END:
                return I4, False
            if t < t0:
                return I4, True
            a = t - t0
            if a > 0.55:
                return I4, False
            u = a / 0.55
            p = c + np.array([(j - 3.5) * 0.3 * u, 4.5 * u, 4.2 * u * (1.4 - 0.6 * u)])
            rot = R('x', 0.9 * u * (1 if j % 2 else -1)) @ R('y', 0.6 * u)
            s = 1.0 - 0.95 * smooth(c01((u - 0.35) / 0.65))
            return T(*p) @ rot @ S(s, s, s) @ T(*(-c)), True
        tl.custom(nm, df)
    for k, t0 in enumerate(DIG_T):
        ev(t0 + 0.02, f'dig{k}', 0.6 + 0.06 * k, 'thud')
    ev(DIG_T[-1] + 0.3, 'hole_done', 0.6, 'deep')
    tl.custom('bed', lambda t: (I4, REST or remap(t) >= DIG_T[-1] + 0.35))

    # ================= the builder
    cache = {}

    def mk(fn, store):
        def g(t):
            if t not in store:
                if len(store) > 64:
                    store.clear()
                store[t] = fn(t)
            return store[t]
        return g
    sb = mk(builder_state, {})
    BD.animate(tl, pose=lambda t: sb(t)[0], M=lambda t: sb(t)[1], visible=lambda t: sb(t)[2])

    # ================= the capsule and the crane
    def cap_f(t):
        tt = remap(t)
        if not REST and tt < CAP_IN:
            return I4, False
        return cap_M(t), True
    for nm in ('cap', 'led', 'ltd', 'fh_lid', 'fh_bin', 'fh_box', 'tab_well'):
        tl.custom(nm, cap_f)

    def cap_s_f(t):
        tt = remap(t)
        if REST or tt >= CUT_S or tt < CAP_IN or t < HOOK_END:
            return I4, False
        return cap_M(t), True
    tl.custom('cap_s', cap_s_f)

    def crane_f(t):
        tt = remap(t)
        if REST or t < HOOK_END or tt < CAP_IN or tt >= CRANE_UP[1]:
            return I4, False
        M = cap_M(t)
        if tt > CRANE_UP[0]:
            u = (tt - CRANE_UP[0]) / (CRANE_UP[1] - CRANE_UP[0])
            M = T(0, 0, min(JIB_TIP[2] - 0.6 - (AZ + RO + RIB + 1.95), 8.0) * smooth(u)) @ M
        return M, True
    tl.custom('crane', crane_f)

    def cable_f(t):
        tt = remap(t)
        if REST or t < HOOK_END or tt < CAP_IN - 0.6 or tt >= CRANE_UP[1] + 0.6:
            return I4, False
        hp = np.array(HOOK_PT) + np.array([0, 0, 1.95 * 0])
        hp = (crane_f(t)[0] @ np.array([*HOOK_PT, 1.0]))[:3] if crane_f(t)[1] else np.array([0.0, AY, JIB_TIP[2] - 1.0])
        L = max(0.05, JIB_TIP[2] - 0.25 - hp[2])
        return T(*hp) @ S(1, 1, L), True
    tl.custom('cable', cable_f)
    tl.custom('jib', lambda t: (I4, (not REST) and t >= HOOK_END and CAP_IN - 1.2 <= remap(t) < CRANE_UP[1] + 1.0))
    evd(CAP_IN + 0.15, 'crane_in', 0.5, 'swish')
    evd(CAP_LAND, 'cap_riser', 0.5, 'riser', len=1.2)
    ev(CAP_LAND, 'cap_land', 1.0, 'hit')
    ev(CAP_LAND + 0.01, 'cap_deep', 0.9, 'deep')
    ev(CRANE_UP[0] + 0.05, 'unhook', 0.4, 'clank')
    SPECS = []
    rngd = np.random.default_rng(9)
    for k in range(N_DUST):
        x = -3.4 + 6.8 * k / (N_DUST - 1)
        SPECS.append((CAP_LAND + 0.02 + 0.015 * k, np.array([x, 0.25 + rngd.uniform(0, 1.2), HF + 0.25]), rngd.uniform(1.0, 1.5)))
    for k, (t0, c, g) in enumerate(SPECS):
        def dfx(t, t0=t0, c=c, g=g):
            a = t - t0
            if REST or a < 0 or a > 1.1:
                return I4, False
            u = a / 1.1
            cc = c + np.array([0, -0.5 * u, 0.9 * eoc(u)])
            gg = g * (0.5 + 1.2 * eoc(u)) * (1 - smooth(c01((u - 0.55) / 0.45)))
            if gg < 0.02:
                return I4, False
            return billboard(t, cc, gg), True
        tl.custom(f'dst{k}', dfx)

    # the shaft (with its ladder) drops onto the capsule
    def shaft_f(t):
        tt = remap(t)
        if REST:
            return I4, True
        if tt < SHAFT_T - 0.3:
            return I4, False
        return T(0, 0, land_z(tt, SHAFT_T, 0.3, 3.0, 0.02)), True
    tl.custom('shaft', shaft_f); tl.custom('ladder', shaft_f)
    ev(SHAFT_T, 'shaft', 0.8, 'clunk')

    # ================= the backfill
    for k, nm in enumerate(FILLS):
        t1 = FILL_T[k]
        tl.custom(nm, lambda t, t1=t1: (T(0, 0, land_z(remap(t), t1, 0.26, 1.1, 0.02)), REST or remap(t) >= t1 - 0.26))
        ev(t1, f'fill{k}', 0.55 + 0.05 * k, 'thud')

    # ================= collar, lid, planter back, beds, the light tube dome
    tl.custom('collar', lambda t: (T(0, 0, land_z(remap(t), COLLAR_T, 0.22, 0.6)), REST or remap(t) >= COLLAR_T - 0.22))
    ev(COLLAR_T, 'collar', 0.5, 'tink')
    ev(LID_T, 'lid', 0.8, 'clunk')
    evd(PL_BACK[0] + 0.05, 'pl_back', 0.45, 'scrape', len=0.45)
    ev(PL_BACK[1], 'pl_clack', 0.7, 'clack')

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
    px, py = PIPE_XY
    tl.custom('fbed', popf(BED_T, (px + 0.1, py + 0.2, 0.0)))
    tl.custom('ldome', popf(BED_T + 0.12, (TUBE_XY[0], TUBE_XY[1], 0.0)))
    tl.custom('ltube', popf(BED_T + 0.12, (TUBE_XY[0], TUBE_XY[1], 0.0)))
    evd(BED_T, 'bed', 0.4, 'pop', f0=300)
    evd(BED_T + 0.12, 'dome', 0.4, 'pop', f0=380)

    # ================= the x-ray: pipe segments pop in, the filter cap, the air
    ztop = AZ + math.sqrt((RO + RIB) ** 2 - (py - AY) ** 2)
    zs = np.linspace(ztop - 0.05, 0.55, 5)
    for k, t0 in enumerate(PIPE_T):
        tl.custom(f'pipe{k}', popf(t0, (px, py, zs[k]), 0.16))
        evd(t0, f'pipe{k}', 0.5, 'pop', f0=320 + 60 * k)
    tl.custom('fcap', lambda t: (T(0, 0, land_z(remap(t), FCAP_T, 0.20, 0.5)), REST or remap(t) >= FCAP_T - 0.2))
    ev(FCAP_T, 'fcap', 0.6, 'tink')
    path = [np.array([px, py, 0.80]), np.array([px, py, 0.55]), np.array([px, py, ztop - 0.25]),
            np.array([px, py - 0.05, AZ + 1.05]), np.array([px, py - 0.45, AZ + 0.45]), np.array([px + 0.3, py - 1.1, AZ - 0.2])]
    segL = [float(np.linalg.norm(b - a)) for a, b in zip(path, path[1:])]

    def along(sv):
        d = sv * sum(segL)
        for (a, b), l in zip(zip(path, path[1:]), segL):
            if d <= l:
                return a + (b - a) * (d / l)
            d -= l
        return path[-1]
    for k in range(N_AIR):
        t0 = AIR[0] + 0.060 * k

        def af(t, t0=t0, k=k):
            if REST:
                return I4, False
            a = t - t0
            if a < 0 or a > 1.5 or t >= XR[2]:
                return I4, False
            sv = a / 1.5
            p = along(sv) + np.array([0.03 * math.sin(7 * a + k), 0.03 * math.cos(5 * a + k), 0.0])
            g = 1.0 + 0.6 * sv
            g *= 1 - smooth(c01((sv - 0.8) / 0.2))
            return T(*p) @ S(g, g, g), True
        tl.custom(f'air{k}', af)
    evd(AIR[0] + 0.05, 'air_whoosh', 0.6, 'swish')
    evd(18.32, 'air_ding', 0.6, 'ding', note=84)

    # ================= inside: LEDs, cubbies, kitchen, end shelf, bunks stored, baskets, rug, pouf
    tl.custom('led', lambda t: (cap_M(t), REST or (remap(t) >= LED_T and remap(t) >= CAP_IN)))
    for q in range(2):
        evd(LED_T + 0.12 * q, f'led{q}', 0.5, 'bip')
    tl.custom('cub', lambda t: tl_slide(remap(t), CUB_T, (0, -1.6, 0)))
    ev(CUB_T[1], 'cub', 0.8, 'clunk')
    evd(CUB_T[1], 'cub_hit', 0.5, 'hit')
    for q, (cn, r, c) in enumerate(sorted(CUBBIES, key=lambda e: (e[1], e[2]))):
        t0 = CB_T0 + CB_DT * q
        xa, xb = CUB_X[c], CUB_X[c + 1]
        piv = (0.5 * (xa + xb), CUB_YF + 0.1, CUB_Z[r])
        tl.custom(cn, popf(t0, piv, 0.22))
        if q % 2 == 0:
            evd(t0 + 0.05, f'cbp{q}', 0.4, 'pop', f0=260 + 8 * q)
    ev(KB_T, 'kbase', 0.7, 'thud')
    tl.custom('kbase', lambda t: (T(0, 0, land_z(remap(t), KB_T, 0.28, 1.2)), REST or remap(t) >= KB_T - 0.28))
    tl.custom('ktop', lambda t: (T(0, 0, land_z(remap(t), KT_T, 0.22, 0.7)), REST or remap(t) >= KT_T - 0.22))
    ev(KT_T, 'ktop', 0.6, 'clack')
    tl.custom('kshelf', lambda t: tl_slide(remap(t), (KS_T - 0.22, KS_T), (0, -0.8, 0)))
    ev(KS_T, 'kshelf', 0.5, 'clunk')
    tl.custom('peg', lambda t: tl_slide(remap(t), (PEG_T - 0.22, PEG_T), (0, -0.8, 0)))
    ev(PEG_T, 'peg', 0.5, 'clack')
    for q in range(7):
        t0 = KJ_T0 + 0.07 * q
        tl.custom(f'kj{q}', popf(t0, (KIT_X[0] + 0.10 + q * 0.17, 1.9, FZ + 1.41), 0.18))
        evd(t0 + 0.04, f'kj{q}', 0.4, 'pop', f0=420 + 30 * q)
    tl.custom('kplates', popf(KJ_T0 + 0.55, (KIT_X[0] + 0.2, 1.85, FZ + 1.75), 0.18))
    tl.custom('kmugs', popf(KJ_T0 + 0.65, (KIT_X[0] + 0.6, 1.85, FZ + 1.75), 0.18))
    ev(KJ_T0 + 0.60, 'plates', 0.5, 'clink')
    ev(KJ_T0 + 0.70, 'mugs', 0.4, 'clink')
    for q, nm in enumerate(['pan'] + [f'pegu{k}' for k in range(5)]):
        if nm in rk.INST:
            t0 = PAN_T0 + 0.09 * q
            tl.custom(nm, lambda t, t0=t0: (T(0, 0, land_z(remap(t), t0, 0.16, 0.25)), REST or remap(t) >= t0 - 0.16))
            ev(t0, f'peg{q}', 0.4, 'tink')
    tl.custom('eshelf', lambda t: tl_slide(remap(t), (JUG_T0 - 0.24, JUG_T0), (0, -1.0, 0)))
    ev(JUG_T0, 'eshelf', 0.5, 'clunk')
    jq = 0
    for q in range(3):
        for lv in range(2):
            t0 = JUG_T0 + 0.10 + 0.08 * jq
            tl.custom(f'jug{q}_{lv}', popf(t0, (3.32, 0.88 + q * 0.32, FZ + 0.45 * lv), 0.18))
            evd(t0 + 0.04, f'jug{jq}', 0.4, 'pop', f0=360 + 40 * jq)
            jq += 1
    # the bunks drop in stored (folded against the wall), then swing down in line 8
    for k in range(2):
        tin = BUNKS_IN[k]
        tl.custom(BUNKS[k]['name'], lambda t, k=k, tin=tin: (T(0, 0, land_z(remap(t), tin, 0.24, 0.8)) @ bunk_M(k, t), REST or remap(t) >= tin - 0.24))
        tl.custom(BUNKS[k]['blk'], lambda t, k=k: (T(0, 0, land_z(remap(t), BLK_T[k], 0.22, 0.6)), REST or remap(t) >= BLK_T[k] - 0.22))
        ev(tin, f'bunk_in{k}', 0.5, 'clack')
    tl.custom('bbrk', lambda t: (I4, REST or remap(t) >= BUNKS_IN[0] - 0.24))
    for q in range(3):
        t0 = BAS_T0 + 0.10 * q
        tl.custom(f'bas{q}', popf(t0, (BUNK_X[0] + 0.32 + q * 0.62, 1.55, FZ), 0.2))
        evd(t0 + 0.04, f'bas{q}', 0.4, 'pop', f0=300 + 40 * q)
    tl.custom('rug', lambda t: (about((RUG_C[0] - 0.95, RUG_C[1], FZ), S(max(0.02, eoc(c01((remap(t) - RUG_T + 0.3) / 0.3))), 1, 1)), REST or remap(t) >= RUG_T - 0.3))
    ev(RUG_T, 'rug', 0.5, 'swish')
    tl.custom('pouf', lambda t: (T(0, 0, land_z(remap(t), POUF_T, 0.25, 0.9, 0.08)), REST or remap(t) >= POUF_T - 0.25))
    ev(POUF_T, 'pouf', 0.5, 'boing')
    tl.custom('kplant', popf(KJ_T0 + 0.85, (KIT_X[1] - 0.16, 1.92, FZ + 1.75), 0.2))
    evd(KJ_T0 + 0.90, 'kplant', 0.4, 'pop', f0=520)

    # ================= line 8: bunks swing down, blankets, the floor hatch, the table rises
    for k in range(2):
        ev(BUNK_T[k][1], f'bunk{k}', 0.8, 'clunk')
        ev(BLK_T[k], f'blk{k}', 0.5, 'swish')
    piv = (FH_RECT[0], 0.5 * (FH_RECT[2] + FH_RECT[3]), FZ)

    def fh_f(t):
        a = fh_angle(t)
        return cap_M(t) @ about(piv, R('y', math.radians(-a))), REST or remap(t) >= CAP_IN
    tl.custom('fh_lid', fh_f)
    ev(FH_T[0], 'fh_click', 0.6, 'click')
    ev(FH_T[1], 'fh_open', 0.4, 'swish')
    tz = TAB_H - FZ

    def tab_f(t):
        tt = remap(t)
        if not REST and tt < CAP_IN:
            return I4, False
        return cap_M(t) @ T(0, 0, -tz * (1 - tab_rise(t))), True
    tl.custom('tab', tab_f)
    lz0 = FZ - 0.12

    def leg_f(t):
        tt = remap(t)
        if not REST and tt < CAP_IN:
            return I4, False
        r_ = tab_rise(t)
        top = FZ + tz * r_ - 0.035
        sz = max(0.02, (top - lz0) / (TAB_H - 0.035 - lz0))
        return cap_M(t) @ about((0, 0, lz0), S(1, 1, sz)), True
    tl.custom('tab_leg', leg_f)
    evd(TAB_T[1], 'tab_riser', 0.6, 'riser', len=0.9)
    tl.custom('bowl', popf(TAB_T[1] + 0.20, (-0.50, 0.66, TAB_H), 0.18))
    evd(TAB_T[1] + 0.24, 'bowl', 0.4, 'pop', f0=560)
    ev(TAB_T[1] + 0.06, 'tab_ding', 0.6, 'ding')

    # ================= the woman, the mug, the bird
    sw = mk(wm_state, {})
    WM.animate(tl, pose=lambda t: sw(t)[0], M=lambda t: sw(t)[1], visible=lambda t: sw(t)[2])

    def mug_f(t):
        if REST or t < HOOK_END or t >= SIT_T[1] - 0.05:
            q, M, v = sw(t) if not REST else wm_state(t)
            Hm = hand_M(q, M)
            p = Hm[:3, 3] + np.array([0.0, 0.0, -0.03])
            return T(*p) @ R('z', math.radians(30)), True
        if remap(t) < TAB_T[1]:
            return I4, False
        return T(-0.12, 0.62, TAB_H + 0.001), True
    tl.custom('mug', mug_f)
    for k in range(N_STEP):
        ev(CLIMB[0] + (CLIMB[1] - CLIMB[0]) * (k + 0.7) / N_STEP, f'rung{k}', 0.28, 'pip')
    for k in range(4):
        ev(WALK[0] + 0.15 + 0.30 * k, f'step{k}', 0.2, 'pip')
    ev(SIT_T[1] - 0.05, 'sit', 0.4, 'bonk')

    def bird_f(t):
        if REST:
            return T(BIRD[1][1][0], BIRD[1][1][1], 0.0), True
        if t < PAYOFF:
            return I4, False
        for (ta, pa), (tb, pb) in zip(BIRD, BIRD[1:]):
            if t < tb:
                u = c01((t - ta) / 0.32)
                x = pa[0] + (pb[0] - pa[0]) * smooth(u); y = pa[1] + (pb[1] - pa[1]) * smooth(u)
                z = 0.22 * 4 * u * (1 - u) if u < 1 else 0.0
                yaw = math.atan2(pb[0] - pa[0], pb[1] - pa[1])
                peck = math.radians(25) * max(0.0, math.sin(2 * math.pi * (t - ta) * 1.6)) if u >= 1 else 0.0
                return T(x, y, z) @ R('z', -yaw) @ R('x', -peck), True
        return T(BIRD[-1][1][0], BIRD[-1][1][1], 0.0), True
    tl.custom('bird', bird_f)
    for (ta, _) in BIRD[1:]:
        ev(ta + 0.30, f'bird{ta}', 0.25, 'pip')

    # ================= the payoff and the cuts
    ev(PAYOFF, 'payoff', 1.0, 'hit')
    for tc in CUTS:
        if tc not in (HOOK_END,) or True:
            evd(tc, f'cut{tc}', 0.45, 'cut', len=0.22)
    return tl


def tl_slide(t, tt, off):
    if REST:
        return I4, True
    t0, t1 = tt
    if t < t0:
        return I4, False
    u = (t - t0) / (t1 - t0)
    k = 1 - eob(u, 0.9) if u < 1 else 0.0
    return T(*(np.array(off, float) * k)), True


def music_cfg():
    M = dict(drop_at=0, chords=[[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62]],
             roots=[45, 41, 43, 40], pluck_bars=[0, 1], riser=False)
    M.update(pluck_bars='all', mute=[[PAYOFF - 0.25, PAYOFF]])
    return dict(bpm=BPM, MUSIC=M)


# ------------------------------------------------------------------------------------------- Blender shading (world_hook)
def _nodes(m):
    nt = m.node_tree
    return nt, nt.nodes, nt.links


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


def _glass_shader(m):
    nt, N, L = _nodes(m)
    N.clear()
    o = N.new('ShaderNodeOutputMaterial')
    tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (0.88, 0.93, 0.95, 1.0)
    gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.03
    fr = N.new('ShaderNodeFresnel'); fr.inputs['IOR'].default_value = 1.5
    mx = N.new('ShaderNodeMixShader')
    L.new(fr.outputs['Fac'], mx.inputs['Fac']); L.new(tr.outputs['BSDF'], mx.inputs[1]); L.new(gl.outputs['BSDF'], mx.inputs[2])
    L.new(mx.outputs['Shader'], o.inputs['Surface'])


def xr_pieces():
    return list(FILLS) + [nm for (nm, _, _) in TILES] + ['lawn_h']


def world_hook(bpy, sc, world):
    """Blender only: HDRI sky, glass, dust cards, the x-ray soil fade, per-shot exposure."""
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
    m = bpy.data.materials.get('glass')
    if m is not None:
        _glass_shader(m)
    m = bpy.data.materials.get('dust')
    if m is not None:
        _card_shader(m, (0.80, 0.74, 0.64), 0.25, 0.75)
    # the x-ray: soil pieces mix to transparent by the object attribute "xa"
    fade = set(xr_pieces())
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
        if o.name not in fade:
            continue
        o['xa'] = 0.0
        vals = [round(float(xr(f / fps)), 4) for f in range(nfr)]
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


EXPO = [(0.0, 0.0), (15.55, 0.0), (15.75, 0.22), (19.25, 0.22), (19.30, 0.0)]                               # (t, extra exposure) keys, tuned on look tests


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
