"""Why Does This House Sit on Wheels? (V12): a narrated explainer, about 42 s, realism kit, a whole round house.

A round single-storey house (12 m across) stands on a round cut block of lawn and soil. Its floor platform rides on a
ring of 16 steel wheels that roll on a circular steel rail, set on a concrete ring foundation; a small electric motor
under the platform edge drives a pinion gear round a fixed ring gear, so the whole house turns slowly to follow the sun.
Inside, four wedge rooms (bedroom, living room, kitchen, study) sit round a white core, with floor-to-ceiling glass
wedges and packed curved storage on every solid stretch of the outer wall.

Narration (voice.json, Kokoro am_michael, pro chain) drives every beat; see PLAN.md for the shot list.

Units: metres. x = east, y = north, z = up, lawn at z = 0. The house turns about the z axis through the origin by
theta(t) (counter-clockwise positive). House-frame geometry is built at theta = 0: the bedroom faces +x (local 0 deg),
the study +y (90), the kitchen -x (180), the living room -y (-90).

    ROOM_REST=1 ...   the finished scene; the camera steps through the stations (start poses; ROOM_END=1 end poses)
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'pipeline'))
import roomkit as rk
from roomkit import (srgb, mat, add, box, lathe, tube, ellipsoid, rbox, T, S, R, about, xform, rect_light, spot_rect)
from animkit import Timeline, c01, eoc, eob, smooth
from camkit import lerp_cam
import figure as fg
try:
    import polyhaven as ph
    import kitprops as kp
    import textures
except Exception:
    ph = kp = textures = None

REST = os.environ.get('ROOM_REST') == '1'
REST_END = os.environ.get('ROOM_END') == '1'
KIT = os.environ.get('NOKIT') != '1'
BLENDER_RUN = 'bpy' in sys.modules

FPS = 25
DUR = 42.4 if not REST else 30.0
BPM = 120.0
CAPTIONS = []                                    # no on-screen text
I4 = np.eye(4)
D2R = math.pi / 180.0

# ------------------------------------------------------------------------------------------- dimensions
RS, BZ = 15.0, -2.6                              # the cut block: lawn disc radius, block bottom
TOPSOIL, CLAY = -0.35, -1.40                     # soil layer bottoms (gravel below)
HR = 5.82                                        # inner face of the outer wall
HW = 6.00                                        # outer face of the outer wall
PR = 6.12                                        # the floor platform's outer edge (a slim ledge round the wall)
PB, FLOOR = 0.95, 1.00                           # platform underside, finished floor
CEIL = FLOOR + 2.70                              # ceiling
ROOF0, ROOF1, ROOFR = CEIL, CEIL + 0.24, 6.30    # the roof slab (its underside is the ceiling), overhanging
CORE = 1.20                                      # the white central core
PART_R = 4.55                                    # partitions run from the core to here (a walkway ring by the glass)
RAIL_R = 5.30                                    # the circular rail
RAIL_Z = 0.33                                    # rail head top
WR = 0.30                                        # wheel radius
WZ = RAIL_Z + WR                                 # wheel axle height
N_WHEEL = 16
N_CHEV = 6
FND0, FND1, FNDZ = 5.00, 5.62, 0.18              # the concrete ring foundation: inner / outer radius, top
GEAR_R0, GEAR_R1 = FND1, FND1 + 0.024             # the fixed ring gear on the foundation's outer face (teeth)
GEAR_Z0, GEAR_Z1 = 0.07, 0.15
N_TEETH = 540
PIN_R = 0.11                                     # the motor's pinion gear
PIN_N = max(8, int(round(N_TEETH * PIN_R / (GEAR_R1 + 0.005))))
PIN_C = GEAR_R1 + PIN_R + 0.004                  # pinion centre radius
MOTOR_A = -135.0                                 # the motor sits under the ledge between the living room and kitchen
ROOMS = {'bed': 0.0, 'study': 90.0, 'kitchen': 180.0, 'living': -90.0}
GLASS_HALF = 26.0                                # each room's glass wedge spans its centre +- this (degrees)
PANEL_DIR = -47.4                                # the solar panels tilt toward this local angle (noon: faces the sun)
PANEL_TILT = 20.0
DUSTY = (112, 140, 168)
HDRI = 'kloofendal_48d_partly_cloudy_puresky'

# the fixed world: two trees and a path (they stay put, so the turn reads), sunflowers, the meadow side
TREES = [(2.6, 10.2, 4.6), (-3.6, 11.4, 3.8)]       # x, y, height
PATH_A = -62.0                                     # the path leaves the house towards this angle (world)


def pol(r, a_deg, z=0.0):
    a = a_deg * D2R
    return np.array([r * math.cos(a), r * math.sin(a), z])


SUNFLOWERS = [tuple(list(pol(10.8, -127.5)[:2]) + [1.55]), tuple(list(pol(11.5, -132.0)[:2]) + [1.78]),
              tuple(list(pol(10.5, -135.5)[:2]) + [1.42])]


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


def wind(PN):
    """Flip triangles whose winding disagrees with their shading normals."""
    P, N = PN
    P = np.array(P, float); N = np.array(N, float)
    fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    flip = np.einsum('ij,ij->i', fn, N.mean(1)) < 0
    P[flip] = P[flip][:, [0, 2, 1]]; N[flip] = N[flip][:, [0, 2, 1]]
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


def card(inst, m, s=1.0):
    add(inst, (np.array([[[-0.5 * s, 0, -0.5 * s], [0.5 * s, 0, -0.5 * s], [0.5 * s, 0, 0.5 * s]],
                         [[-0.5 * s, 0, -0.5 * s], [0.5 * s, 0, 0.5 * s], [-0.5 * s, 0, 0.5 * s]]]),
               np.array([[[0, -1.0, 0]] * 3] * 2)), m)


def nseg(a0, a1, r, step=0.08):
    return max(3, int(abs(a1 - a0) * D2R * r / step) + 1)


def arc_slab(r0, r1, z0, z1, a0, a1, step=0.06, caps=True, faces='all'):
    """An annular sector (a curved board or wall): radii r0 < r1, heights z0 < z1, angles a0 < a1 (degrees)."""
    n = nseg(a0, a1, r1, step)
    A = np.linspace(a0, a1, n) * D2R
    out = []

    def surf(rr, zz, nrm):
        V = np.zeros((n, len(rr), 3)); Nn = np.zeros_like(V)
        for i, a in enumerate(A):
            ca, sa = math.cos(a), math.sin(a)
            for j, (r, z) in enumerate(zip(rr, zz)):
                V[i, j] = (r * ca, r * sa, z)
                Nn[i, j] = nrm(ca, sa)
        return wind(gtri(V, Nn))
    if faces in ('all', 'outer'):
        out.append(surf([r1, r1], [z0, z1], lambda c, s: (c, s, 0)))
    if faces in ('all', 'inner'):
        out.append(surf([r0, r0], [z0, z1], lambda c, s: (-c, -s, 0)))
    if faces in ('all',):
        out.append(surf([r0, r1], [z1, z1], lambda c, s: (0, 0, 1)))
        out.append(surf([r0, r1], [z0, z0], lambda c, s: (0, 0, -1)))
    if caps and faces == 'all':
        for a, sg in ((A[0], -1), (A[-1], 1)):
            ca, sa = math.cos(a), math.sin(a)
            nrm = (-sa * sg, ca * sg, 0)
            p = lambda r, z: (r * ca, r * sa, z)
            out.append(quad(p(r0, z0), p(r1, z0), p(r1, z1), p(r0, z1), nrm))
    P = np.concatenate([o[0] for o in out]); N = np.concatenate([o[1] for o in out])
    return P, N


def disc(r, z, a0=0.0, a1=360.0, n=96, up=True, r_in=0.0):
    A = np.linspace(a0, a1, n) * D2R
    rr = [r_in + 1e-4, r]
    V = np.array([[(q * math.cos(a), q * math.sin(a), z) for q in rr] for a in A])
    return oriented(gtri(V), (0, 0, 1 if up else -1))


def ring_lathe(prof, n=180, a0=0.0, a1=360.0):
    return lathe(prof, n=n, a0=a0 * D2R, a1=a1 * D2R)


def local_frame(a_deg, r, z=0.0):
    """A frame on the circle at angle a, radius r: local +y points radially outward (to the wall), +x clockwise along
    the wall (seen from inside), z up; so kitprops items whose fronts face -y face the room."""
    a = a_deg * D2R
    ur = np.array([math.cos(a), math.sin(a), 0.0])
    x = np.array([math.sin(a), -math.cos(a), 0.0])
    M = np.eye(4)
    M[:3, 0] = x; M[:3, 1] = ur; M[:3, 2] = (0, 0, 1); M[:3, 3] = ur * r + np.array([0, 0, z])
    return M


def into(piece, M, fn):
    """Run fn(tmp) to build items in a local frame, then bake them into `piece` with transform M."""
    tmp = '__tmp'
    fn(tmp)
    if tmp in rk.INST:
        for P, N, mi in rk.INST.pop(tmp):
            P2, N2 = xform((P.astype(float), N.astype(float)), M)
            rk.INST.setdefault(piece, [])
            if piece not in rk.ORDER:
                rk.ORDER.append(piece)
            rk.INST[piece].append((P2.astype(np.float32), N2.astype(np.float32), mi))
        rk.ORDER.remove(tmp)


def radial_box(piece, a_deg, r0, r1, half_t, z0, z1, m):
    """A box running radially from r0 to r1 at angle a (a partition or a divider), thickness 2 * half_t."""
    add(piece, xform(box(r0, -half_t, z0, r1, half_t, z1), R('z', a_deg * D2R)), m)


# ------------------------------------------------------------------------------------------- materials
STORE_COLS = {                                    # the storage palette: sage, dusty blue, butter yellow, white, wood
    'bx_sage': (132, 166, 128), 'bx_blue': (112, 146, 182), 'bx_butter': (236, 206, 122), 'bx_white': (240, 238, 232),
    'bx_coral': (226, 136, 112), 'bx_grey': (196, 200, 204), 'bx_teal': (92, 150, 148),
}
BOOK_PAL = [(150, 176, 146), (236, 228, 210), (118, 148, 184), (236, 204, 120), (244, 242, 238), (96, 136, 132),
            (186, 196, 204), (210, 132, 110), (76, 96, 128), (226, 218, 196), (160, 190, 170), (140, 164, 200)]
DISH_COLS = [(132, 170, 136), (120, 152, 190), (240, 212, 128), (244, 242, 236), (226, 140, 116), (170, 196, 176)]


def materials():
    mat('grass', tex=3, col=srgb(112, 172, 84), p=(0.10,))
    mat('topsoil', tex=3, col=srgb(188, 168, 140), p=(0.06,))
    mat('clay', tex=3, col=srgb(222, 206, 180), p=(0.05,))
    mat('gravel', tex=3, col=srgb(212, 206, 196), p=(0.18,))
    mat('gravel_bed', tex=3, col=srgb(228, 226, 222), p=(0.2,))
    mat('base', col=srgb(214, 224, 212), rough=0.9)
    mat('concrete', tex=3, col=srgb(214, 214, 210), p=(0.05,))
    mat('steel', col=srgb(170, 176, 182), rough=0.32, f0=0.5, metal=1, glossy=True)
    mat('steel_d', col=srgb(150, 156, 164), rough=0.4, f0=0.4, metal=1, glossy=True)
    mat('railhead', col=srgb(206, 210, 214), rough=0.22, f0=0.6, metal=1, glossy=True)
    mat('gearm', col=srgb(196, 200, 204), rough=0.42)
    mat('walkway', col=srgb(214, 216, 218), rough=0.7)
    mat('bogie', col=srgb(124, 146, 178), rough=0.45)
    mat('motor', col=srgb(*DUSTY), rough=0.4)
    mat('motor_w', col=srgb(236, 238, 240), rough=0.4)
    mat('glow', col=srgb(150, 186, 226), rough=0.5, emis=(1.1, 1.6, 2.5))
    mat('railglow', col=srgb(170, 200, 236), rough=0.5, emis=(0.0, 0.0, 0.0))    # Blender: keyed glow
    mat('platform', col=srgb(240, 240, 238), rough=0.6)
    mat('ledge', col=srgb(226, 228, 230), rough=0.7)
    mat('wall_w', col=srgb(246, 246, 244), rough=0.75)
    mat('wall_out', col=srgb(244, 245, 246), rough=0.7)
    mat('ceil', col=srgb(248, 248, 246), rough=0.85)
    mat('roof', col=srgb(232, 234, 236), rough=0.7)
    mat('floor', tex=1, col=srgb(224, 200, 166), col2=srgb(208, 182, 146), p=(0.16, 1.9), rough=0.6)
    mat('oak', col=srgb(216, 190, 152), rough=0.55)
    mat('oak_d', col=srgb(198, 170, 132), rough=0.6)
    mat('trim', col=srgb(232, 232, 230), rough=0.45)
    mat('alu', col=srgb(200, 204, 208), rough=0.3, f0=0.3, glossy=True)
    mat('glass', col=srgb(206, 222, 228), rough=0.05, f0=0.06, glossy=True)
    mat('panel', col=srgb(54, 66, 86), rough=0.24, f0=0.06, glossy=True)
    mat('panel_f', col=srgb(214, 218, 222), rough=0.35)
    mat('glint', col=srgb(255, 255, 255), rough=0.5, emis=(0.0, 0.0, 0.0))        # Blender: keyed flash card
    mat('sunglow', col=srgb(255, 250, 240), rough=0.5, emis=(0.0, 0.0, 0.0))     # Blender: a soft halo with rays round the sun
    mat('sundisc', col=(0, 0, 0), emis=(34.0, 32.5, 30.0))
    mat('sofa', col=srgb(*DUSTY), rough=0.9)
    mat('throw', col=srgb(*DUSTY), rough=0.95)
    mat('duvet', col=srgb(246, 246, 244), rough=0.9)
    mat('pillow', col=srgb(240, 240, 238), rough=0.9)
    mat('sheet', col=srgb(236, 238, 240), rough=0.9)
    mat('cushion_w', col=srgb(238, 236, 230), rough=0.9)
    mat('cushion_s', col=srgb(170, 190, 162), rough=0.9)
    mat('rug', tex=7, col=srgb(238, 236, 230), col2=srgb(140, 162, 186), p=(0.34, 0.06, 0.0), rough=0.95)
    mat('rug2', tex=7, col=srgb(236, 234, 226), col2=srgb(170, 192, 164), p=(0.30, 0.05, 0.0), rough=0.95)
    mat('stone', tex=11, col=srgb(238, 236, 232), col2=srgb(184, 182, 180), rough=0.25, f0=0.04, glossy=True)
    mat('pave', tex=3, col=srgb(230, 226, 218), p=(0.04,))
    mat('blind', col=srgb(248, 248, 246), rough=0.6)
    mat('switch', col=srgb(250, 250, 248), rough=0.35)
    mat('pot', col=srgb(238, 234, 226), rough=0.6)
    mat('pot_s', col=srgb(176, 196, 170), rough=0.6)
    mat('leaf', col=srgb(70, 118, 56), rough=0.8)
    mat('lamp', col=srgb(248, 246, 240), rough=0.6, emis=(0.0, 0.0, 0.0))
    mat('sky', col=(0, 0, 0), emis=(0.78, 0.86, 0.98))
    mat('dark', col=srgb(74, 76, 80), rough=0.6)
    mat('basket', col=srgb(206, 178, 132), rough=0.95)
    mat('petal', col=srgb(242, 200, 76), rough=0.7)
    mat('seedhead', tex=3, col=srgb(96, 72, 46), p=(0.3,))
    mat('stem', col=srgb(90, 134, 66), rough=0.8)
    mat('book_c', col=srgb(118, 148, 184), rough=0.7)
    mat('pages', col=srgb(244, 240, 228), rough=0.8)
    for nm, c in STORE_COLS.items():
        mat(nm, col=srgb(*c), rough=0.7)
    for k, c in enumerate(DISH_COLS):
        mat(f'dish{k}', col=srgb(*c), rough=0.3, f0=0.05, glossy=True)


def kit_looks():
    if ph is None or not KIT:
        return
    ph.texture('grass', 'grass_ground', tile=2.2, tint=srgb(122, 182, 90), tint_amount=0.62, detail=0.75, rough=0.95)
    ph.texture('topsoil', 'brown_mud_dry', tile=1.4, tint=srgb(190, 170, 142), tint_amount=0.85, detail=0.55, rough=0.95)
    ph.texture('clay', 'excavated_soil_wall', tile=2.4, tint=srgb(226, 210, 184), tint_amount=0.85, detail=0.55, rough=0.95)
    ph.texture('gravel', 'gravel_stones', tile=0.9, tint=srgb(200, 190, 172), tint_amount=0.8, detail=1.0)
    ph.texture('gravel_bed', 'gravel_stones', tile=0.7, tint=srgb(228, 226, 222), tint_amount=0.9, detail=0.7)
    ph.texture('concrete', 'concrete_floor_02', tile=1.6, tint=srgb(216, 216, 212), tint_amount=0.92, detail=0.6, normal=0.9)
    ph.texture('base', 'grass_ground', tile=6.0, tint=srgb(196, 214, 194), tint_amount=0.92, detail=0.35, rough=0.95)
    for m, c in (('wall_w', (246, 246, 244)), ('ceil', (248, 248, 246)), ('wall_out', (244, 245, 246))):
        ph.texture(m, 'white_plaster_02', tile=2.0, tint=srgb(*c), tint_amount=0.95, detail=0.18)
    ph.texture('floor', 'laminate_floor_02', rot=90, tint=srgb(238, 220, 192), tint_amount=0.8, rough=0.9)
    ph.texture('oak', 'oak_veneer_01', tile=0.9, tint=srgb(220, 194, 156), tint_amount=0.85, rough=0.85, normal=0.6)
    ph.texture('oak_d', 'oak_veneer_01', tile=0.9, rot=90, tint=srgb(204, 176, 138), tint_amount=0.85, rough=0.85, normal=0.6)
    ph.texture('sofa', 'rough_linen', tile=0.3, tint=srgb(*DUSTY), tint_amount=0.9, detail=0.5)
    ph.shade('sofa', sheen=0.35)
    ph.texture('throw', 'knitted_fleece', tile=0.2, tint=srgb(*DUSTY), tint_amount=0.9, detail=0.6)
    ph.texture('duvet', 'cotton_jersey', tile=0.25, tint=srgb(246, 246, 244), tint_amount=0.9, detail=0.4)
    ph.texture('pillow', 'rough_linen', tile=0.3, tint=srgb(240, 240, 238), tint_amount=0.9, detail=0.4)
    ph.texture('sheet', 'rough_linen', tile=0.3, tint=srgb(236, 238, 240), tint_amount=0.9, detail=0.4)
    ph.texture('cushion_w', 'rough_linen', tile=0.3, tint=srgb(238, 236, 230), tint_amount=0.9, detail=0.5)
    ph.texture('cushion_s', 'rough_linen', tile=0.3, tint=srgb(170, 190, 162), tint_amount=0.9, detail=0.5)
    ph.image('rug', textures.make_print('stripes', 4, [(238, 236, 228), (132, 156, 182), (222, 214, 196)]), tile=(0.9, 0.9), rough=0.95)
    ph.image('rug2', textures.make_print('stripes', 7, [(236, 234, 226), (166, 190, 160), (240, 218, 150)]), tile=(0.8, 0.8), rough=0.95)
    ph.texture('pave', 'white_sandstone_blocks_02', tile=1.2, tint=srgb(230, 226, 218), tint_amount=0.9, detail=0.45)
    ph.texture('basket', 'hessian_230', tile=0.12, tint=srgb(206, 178, 132), tint_amount=0.9, detail=0.9, normal=1.3)
    ph.texture('stone', 'marble_01', tile=1.2, tint=srgb(240, 238, 234), tint_amount=0.9, detail=0.6)
    for nm in STORE_COLS:
        ph.texture(nm, 'rough_linen', tile=0.25, tint=rk.MATS[rk.MATIDX[nm]][1:4], tint_amount=0.9, detail=0.5)


# ------------------------------------------------------------------------------------------- the fixed world
def build_block():
    # lawn (outside the foundation ring) and the gravel bed inside it
    add('lawn', disc(RS, 0.0, n=160, r_in=FND1), 'grass')
    add('lawn', disc(FND0, 0.02, n=120), 'gravel_bed')
    # the cut block's round side: soil layers
    for z0, z1, m in ((BZ, CLAY, 'gravel'), (CLAY, TOPSOIL, 'clay'), (TOPSOIL, 0.0, 'topsoil')):
        add('block', wind(ring_lathe([(RS, z0), (RS, z1)], n=200)), m)
    add('block', disc(RS, BZ, n=160, up=False), 'gravel')
    add('base', quad((-300, -300, BZ - 0.02), (300, -300, BZ - 0.02), (300, 300, BZ - 0.02), (-300, 300, BZ - 0.02), (0, 0, 1)), 'base')
    # the stone path from the house edge to the block edge, and a fixed stone step block at the platform
    ua = pol(1.0, PATH_A)
    for k, r in enumerate(np.arange(7.2, RS - 0.5, 0.95)):
        c = ua * r + pol(0.10 * math.sin(k * 1.7), PATH_A + 90)
        M = T(c[0], c[1], 0.02) @ R('z', PATH_A * D2R + 0.06 * math.sin(k * 2.3))
        add('path', xform(rbox((0, 0, 0), (0.50, 0.70, 0.045), 0.012), M), 'pave')
    for k, (r0, r1, z1) in enumerate(((6.22, 6.60, FLOOR - 0.02), (6.60, 6.95, 0.66), (6.95, 7.30, 0.33))):
        add('step', xform(box(r0, -0.75, 0.0, r1, 0.75, z1), R('z', PATH_A * D2R)), 'pave')
    # two oak garden benches: fixed references in the sunrise and sunset shots (the house turns past them)
    for a_deg in (-157.0, 6.0):
        M = T(*pol(10.0, a_deg)) @ R('z', a_deg * D2R)
        for k in range(4):
            add('bench', xform(box(-0.22 + k * 0.12, -0.80, 0.42, -0.13 + k * 0.12, 0.80, 0.455), M), 'oak')
        for k in range(2):
            add('bench', xform(box(0.24, -0.80, 0.55 + k * 0.14, 0.27, 0.80, 0.64 + k * 0.14), M), 'oak')
        for sy in (-0.68, 0.68):
            add('bench', xform(box(-0.22, sy - 0.03, 0.0, 0.27, sy + 0.03, 0.42), M), 'oak_d')
            add('bench', xform(box(0.22, sy - 0.03, 0.42, 0.27, sy + 0.03, 0.86), M), 'oak_d')
    # sunflowers by the path (their heads follow the sun)
    for k, (x, y, h) in enumerate(SUNFLOWERS):
        add('sfstem', tube([(x, y, 0), (x + 0.02, y, h * 0.5), (x, y + 0.02, h - 0.06)], 0.018, n=8), 'stem')
        for j in range(3):
            a = j * 2.2 + k
            zl = h * (0.35 + 0.18 * j)
            P = ellipsoid((0, 0, 0), (0.16, 0.06, 0.012), 8)
            add('sfstem', xform(P, T(x + 0.12 * math.cos(a), y + 0.12 * math.sin(a), zl) @ R('z', a) @ R('y', -0.35)), 'stem')
        nm = f'sfhead{k}'
        add(nm, lathe([(0, 0.035), (0.10, 0.03), (0.13, 0.0), (0, -0.01)], n=24), 'seedhead')
        for j in range(22):
            a = 2 * math.pi * j / 22
            P = ellipsoid((0, 0, 0), (0.085, 0.030, 0.008), 8)
            add(nm, xform(P, R('z', a) @ T(0.185, 0, 0.012) @ R('y', 0.12 * (j % 2))), 'petal')
        add(nm, lathe([(0.0, -0.01), (0.12, -0.012), (0.04, -0.06), (0.0, -0.07)], n=16), 'stem')


def build_foundation():
    # the concrete ring foundation (rises 18 cm out of the lawn) and its footing
    add('fnd', wind(ring_lathe([(FND0, -0.45), (FND0, FNDZ)], n=240)), 'concrete')
    add('fnd', wind(ring_lathe([(FND1, FNDZ), (FND1, -0.45)], n=240)), 'concrete')
    add('fnd', disc(FND1, FNDZ, n=240, r_in=FND0), 'concrete')
    # the rail: a steel rail (foot, web, head) on the ring, with clips every few degrees
    prof = [(RAIL_R - 0.075, FNDZ), (RAIL_R - 0.075, FNDZ + 0.025), (RAIL_R - 0.016, FNDZ + 0.035), (RAIL_R - 0.014, RAIL_Z - 0.045),
            (RAIL_R - 0.036, RAIL_Z - 0.035), (RAIL_R - 0.036, RAIL_Z), (RAIL_R + 0.036, RAIL_Z), (RAIL_R + 0.036, RAIL_Z - 0.035),
            (RAIL_R + 0.014, RAIL_Z - 0.045), (RAIL_R + 0.016, FNDZ + 0.035), (RAIL_R + 0.075, FNDZ + 0.025), (RAIL_R + 0.075, FNDZ)]
    add('rail', wind(ring_lathe(prof[::-1], n=360)), 'steel')
    add('rail', disc(RAIL_R + 0.034, RAIL_Z + 0.001, n=360, r_in=RAIL_R - 0.034), 'railhead')
    for k in range(72):
        a = 5.0 * k
        add('rail', xform(box(RAIL_R - 0.11, -0.03, FNDZ, RAIL_R - 0.075, 0.03, FNDZ + 0.05), R('z', a * D2R)), 'steel_d')
        add('rail', xform(box(RAIL_R + 0.075, -0.03, FNDZ, RAIL_R + 0.11, 0.03, FNDZ + 0.05), R('z', a * D2R)), 'steel_d')
    # a faint glow strip along the rail's inner foot (Blender keys it on for the x-ray moments)
    add('railglow', disc(RAIL_R - 0.09, FNDZ + 0.003, n=360, r_in=RAIL_R - 0.14), 'railglow')
    # the fixed ring gear on the foundation's outer face: a steel band with teeth
    add('gear', wind(ring_lathe([(GEAR_R0 + 0.006, GEAR_Z0), (GEAR_R0 + 0.006, GEAR_Z1)], n=360)), 'gearm')
    tw = 2 * math.pi * GEAR_R1 / N_TEETH * 0.68
    for k in range(N_TEETH):
        a = 360.0 * k / N_TEETH
        add('gear', xform(box(GEAR_R0 + 0.003, -tw / 2, GEAR_Z0, GEAR_R1, tw / 2, GEAR_Z1), R('z', a * D2R)), 'gearm')
    # the central pivot pier and its bearing (seen when the house lifts off)
    add('pier', lathe([(0, FNDZ + 0.30), (0.55, FNDZ + 0.30), (0.55, -0.3), (0, -0.3)][::-1], n=40), 'concrete')
    add('pier', lathe([(0, 0.62), (0.26, 0.62), (0.30, 0.56), (0.30, FNDZ + 0.30), (0, FNDZ + 0.30)][::-1], n=40), 'steel')
    # three chevron glows that travel round the ring (the direction of the turn)
    for k in range(N_CHEV):
        nm = f'chev{k}'
        for sg in (1, -1):
            add(nm, xform(rbox((0.0, 1.15, 0.012), (0.50, 2.30, 0.024), 0.011), T(0, 0, FNDZ + 0.004) @ R('z', sg * 0.72)), 'glow')


# ------------------------------------------------------------------------------------------- the house shell (house frame)
def glass_spans():
    return [(c - GLASS_HALF, c + GLASS_HALF) for c in ROOMS.values()]


def solid_spans():
    return [(c + GLASS_HALF, c + 90 - GLASS_HALF) for c in ROOMS.values()]


def build_shell():
    # the floor platform (a white steel deck ring) and the oak floor
    add('house', wind(ring_lathe([(PR, PB), (PR, FLOOR)], n=200)), 'platform')
    add('house', disc(PR, PB, n=200, up=False), 'platform')
    add('house', disc(PR, FLOOR, n=200, r_in=HW), 'ledge')
    add('house', disc(HR + 0.02, FLOOR, n=200), 'floor')
    # the outer wall: solid stretches (white plaster in and out), floor-to-ceiling glass wedges between them
    for a0, a1 in solid_spans():
        add('house', arc_slab(HR, HW, FLOOR - 0.01, CEIL, a0, a1, faces='outer'), 'wall_out')
        add('house', arc_slab(HR, HW, FLOOR - 0.01, CEIL, a0, a1, faces='inner'), 'wall_w')
        for a in (a0, a1):
            ca, sa = math.cos(a * D2R), math.sin(a * D2R)
            sg = 1 if a == a0 else -1
            add('house', quad((HR * ca, HR * sa, FLOOR - 0.01), (HW * ca, HW * sa, FLOOR - 0.01), (HW * ca, HW * sa, CEIL),
                              (HR * ca, HR * sa, CEIL), (sa * sg, -ca * sg, 0)), 'trim')
    GR = 0.5 * (HR + HW)
    for a0, a1 in glass_spans():
        n = nseg(a0, a1, GR, 0.12)
        A = np.linspace(a0, a1, n) * D2R
        V = np.array([[(GR * math.cos(a), GR * math.sin(a), z) for z in (FLOOR + 0.05, CEIL - 0.06)] for a in A])
        Nn = np.array([[(math.cos(a), math.sin(a), 0)] * 2 for a in A])
        add('glass', wind(gtri(V, Nn)), 'glass')
        # frames: a slim head and sill arc and vertical mullions every 13 degrees
        add('house', arc_slab(GR - 0.05, GR + 0.05, FLOOR, FLOOR + 0.05, a0, a1), 'alu')
        add('house', arc_slab(GR - 0.05, GR + 0.05, CEIL - 0.06, CEIL - 0.001, a0, a1), 'alu')
        for a in np.linspace(a0, a1, 5):
            add('house', xform(box(GR - 0.045, -0.022, FLOOR + 0.05, GR + 0.045, 0.022, CEIL - 0.06), R('z', a * D2R)), 'alu')
    # the core and the partitions (they stop short of the glass: a walkway ring runs round the house)
    add('house', wind(ring_lathe([(CORE, FLOOR - 0.01), (CORE, CEIL)], n=80)), 'wall_w')
    for c in ROOMS.values():
        a = c + 45.0
        radial_box('house', a, CORE - 0.02, PART_R, 0.06, FLOOR - 0.01, CEIL, 'wall_w')
        add('house', xform(box(PART_R, -0.061, FLOOR - 0.01, PART_R + 0.012, 0.061, CEIL), R('z', a * D2R)), 'trim')
    # a flush oak door into the core (bathroom) from the kitchen side
    add('house', xform(box(CORE - 0.01, -0.42, FLOOR, CORE + 0.025, 0.42, FLOOR + 2.1), R('z', 150 * D2R)), 'oak')
    # the roof (its own piece: it lifts off for the storage tour): ceiling, slab, fascia, the solar disc
    add('roof', disc(ROOFR, ROOF0, n=200, up=False), 'ceil')
    add('roof', wind(ring_lathe([(ROOFR, ROOF0), (ROOFR, ROOF1)], n=200)), 'roof')
    add('roof', disc(ROOFR, ROOF1, n=200), 'roof')
    build_solar()


def build_solar():
    """A disc of dark blue-grey panels on low frames, all tilted a few degrees toward PANEL_DIR (no text)."""
    u = np.array([math.cos(PANEL_DIR * D2R), math.sin(PANEL_DIR * D2R)])      # tilt direction (the low edge points away)
    v = np.array([-u[1], u[0]])
    pw, pd, gap = 1.02, 0.66, 0.08                   # panel width (along v), depth (along u)
    rows = np.arange(-5.0, 5.01, pd + gap + 0.14)
    th = PANEL_TILT * D2R
    z0 = ROOF1 + 0.16
    for ru in rows:
        half = math.sqrt(max(0.0, (ROOFR - 0.55) ** 2 - ru ** 2))
        cols = np.arange(-half + pw / 2, half - pw / 2 + 1e-6, pw + 0.03)
        for cv in cols:
            c = u * ru + v * cv
            if np.hypot(*c) > ROOFR - 0.5 or abs(cv) < 0.62:
                continue
            M = T(c[0], c[1], z0) @ R('z', math.atan2(u[1], u[0])) @ R('y', -th)
            add('roof', xform(box(-pd / 2, -pw / 2, 0.0, pd / 2, pw / 2, 0.025), M), 'panel_f')
            add('roof', xform(box(-pd / 2 + 0.018, -pw / 2 + 0.018, 0.0255, pd / 2 - 0.018, pw / 2 - 0.018, 0.03), M), 'panel')
            for sx in (-pd / 2 + 0.05, pd / 2 - 0.05):        # the low legs
                add('roof', xform(box(sx - 0.02, -0.02, -0.16 - 0.08 * sx, sx + 0.02, 0.02, 0.0), M), 'panel_f')
    add('roof', xform(box(-(ROOFR - 0.45), -0.40, ROOF1 + 0.001, ROOFR - 0.45, 0.40, ROOF1 + 0.02), R('z', math.atan2(u[1], u[0]))), 'walkway')
    # the glint card: a soft flash above the panels, facing the sun at noon (keyed in Blender)
    card('glintc', 'glint', 1.0)


# ------------------------------------------------------------------------------------------- undercarriage (house frame)
WHEEL_A = [360.0 * k / N_WHEEL + 11.25 for k in range(N_WHEEL)]


def build_undercarriage():
    """Bogies under the platform, 16 wheels (each its own piece, spinning on a radial axle), the motor and pinion."""
    for k, a in enumerate(WHEEL_A):
        # the bogie: a top plate bolted under the platform and two cheek plates either side of the wheel
        M = R('z', a * D2R)
        add('bogies', xform(box(RAIL_R - 0.20, -0.30, PB - 0.06, RAIL_R + 0.20, 0.30, PB - 0.002), M), 'bogie')
        for sr in (-1, 1):
            r0 = RAIL_R + sr * 0.085
            add('bogies', xform(box(min(r0, r0 + sr * 0.025), -0.22, WZ - 0.06, max(r0, r0 + sr * 0.025), 0.22, PB - 0.06), M), 'bogie')
        add('bogies', xform(tube([(RAIL_R - 0.13, 0, WZ), (RAIL_R + 0.13, 0, WZ)], 0.028, n=10), M), 'steel_d')
        # the wheel: a flanged steel wheel (the flange on the inside), five lightening holes to show it rolling
        prof = [(0.0, -0.05), (WR - 0.035, -0.05), (WR, -0.045), (WR, 0.038), (WR + 0.035, 0.048), (WR + 0.035, 0.064),
                (WR - 0.05, 0.064), (0.09, 0.034), (0.0, 0.034)]
        nm = f'wheel{k}'
        W = lathe(prof, n=40)
        Mw = T(*pol(RAIL_R, a, WZ)) @ R('z', a * D2R) @ R('y', -math.pi / 2)     # local z -> radial inward
        add(nm, xform(W, Mw), 'steel')
        for j in range(5):
            b = 2 * math.pi * j / 5
            add(nm, xform(lathe([(0.0, 0.032), (0.045, 0.032), (0.045, 0.036), (0.0, 0.036)], n=16, c=(0.17 * math.cos(b), 0.17 * math.sin(b))), Mw), 'steel_d')
            add(nm, xform(lathe([(0.0, -0.052), (0.045, -0.052), (0.045, -0.056), (0.0, -0.056)], n=16, c=(0.17 * math.cos(b), 0.17 * math.sin(b)))[::1], Mw), 'steel_d')
        add(nm, xform(lathe([(0.0, 0.05), (0.06, 0.05), (0.06, -0.07), (0.0, -0.07)], n=20), Mw), 'bogie')
    # the motor unit: a dusty-blue housing under the ledge at MOTOR_A, a vertical shaft down to the pinion
    Mm = R('z', MOTOR_A * D2R)
    add('motor', xform(rbox((PIN_C, 0, 0.62), (0.34, 0.42, 0.42), 0.04), Mm), 'motor')
    add('motor', xform(rbox((PIN_C, 0, 0.88), (0.30, 0.36, 0.10), 0.02), Mm), 'motor_w')
    add('motor', xform(box(PIN_C - 0.24, -0.28, PB - 0.05, PIN_C + 0.24, 0.28, PB - 0.002), Mm), 'bogie')
    for sz in (0.50, 0.58, 0.66, 0.74):                  # cooling fins
        add('motor', xform(box(PIN_C + 0.17, -0.19, sz, PIN_C + 0.19, 0.19, sz + 0.02), Mm), 'motor_w')
    add('motor', xform(tube([(PIN_C, 0, 0.41), (PIN_C, 0, GEAR_Z1 + 0.01)], 0.03, n=12), Mm), 'steel')
    # the pinion (its own piece: it spins as it walks round the fixed ring gear)
    add('pinion', lathe([(0.0, GEAR_Z0 + 0.005), (PIN_R - 0.03, GEAR_Z0 + 0.005), (PIN_R - 0.03, GEAR_Z1 - 0.005), (0.0, GEAR_Z1 - 0.005)], n=28), 'steel')
    tw = 2 * math.pi * PIN_R / PIN_N * 0.5
    for j in range(PIN_N):
        b = 2 * math.pi * j / PIN_N
        add('pinion', xform(box(PIN_R - 0.035, -tw / 2, GEAR_Z0 + 0.008, PIN_R + 0.004, tw / 2, GEAR_Z1 - 0.008), R('z', b)), 'gearm')
    add('pinion', lathe([(0.0, GEAR_Z1 - 0.004), (0.045, GEAR_Z1 - 0.004), (0.045, GEAR_Z1 + 0.03), (0.0, GEAR_Z1 + 0.03)], n=16), 'motor')
    PIN_LOCAL[:] = [PIN_C * math.cos(MOTOR_A * D2R), PIN_C * math.sin(MOTOR_A * D2R)]


PIN_LOCAL = [0.0, 0.0]


# ------------------------------------------------------------------------------------------- curved storage (house frame)
ANIMS = {}                                           # piece -> dict(kind, t, ...) filled by the room builders
RNG = np.random.default_rng(5)


def span_deg(r, metres):
    return metres / r / D2R


def bounds_of(a0, a1, n):
    return list(np.linspace(a0, a1, n + 1))


def carcass(piece, bnds, d, z0, z1, shelves, m='oak', top=True):
    """Radial side panels at each boundary, curved shelves between them, a plinth and a top."""
    rf, rb = HR - d, HR - 0.004
    for a in bnds:
        radial_box(piece, a, rf, rb, 0.011, z0, z1, m)
    for a0, a1 in zip(bnds, bnds[1:]):
        g = span_deg(rf, 0.0125)
        zs = [z0] + list(shelves) + ([z1 - 0.024] if top else [])
        for z in zs:
            add(piece, arc_slab(rf, rb, z, z + 0.024, a0 + g, a1 - g, step=0.05), m)


def cell_frame(a0, a1, z, d):
    """Local frame at the middle of a cell (front edge at y = -d, back at y = 0, floor of the cell at z)."""
    ac = 0.5 * (a0 + a1)
    w = (a1 - a0) * D2R * (HR - d) - 0.03
    return local_frame(ac, HR - 0.006, z), w, ac


def book_row(piece, a0, a1, z, d, h_max, pal=None, fill=1.0, lean=True):
    M, w, _ = cell_frame(a0, a1, z + 0.024, d)

    def fn(tmp):
        n = int(w * fill / 0.032)
        kp.books(tmp, -w / 2 + 0.01, -d + 0.03, 0.0, n, RNG, along='x', depth=min(0.24, d - 0.06),
                 h=(0.6 * h_max, h_max), pal=pal or BOOK_PAL)
    if kp is not None:
        into(piece, M, fn)


def deco_row(piece, a0, a1, z, d, h_max, seed):
    """Jars, a vase, a small box and a bowl: the 'not only books' shelf."""
    M, w, _ = cell_frame(a0, a1, z + 0.024, d)

    def fn(tmp):
        if kp is None:
            add(tmp, box(-w / 2 + 0.02, -d + 0.05, 0, w / 2 - 0.02, -0.04, 0.2), 'bx_sage'); return
        fills = ['pasta', 'beans', 'rice', 'lentils', 'coffee', 'candy']
        x = -w / 2 + 0.07
        k = seed
        while x < w / 2 - 0.08:
            sel = k % 4
            if sel == 0:
                kp.jar(tmp, (x, -d / 2, 0.0), 0.05, min(0.2, h_max), fills[k % 6]); x += 0.13
            elif sel == 1:
                add(tmp, lathe([(0, 0), (0.05, 0), (0.07, 0.05), (0.05, min(0.24, h_max)), (0.03, min(0.26, h_max + 0.02)), (0, min(0.26, h_max + 0.02))], n=20, c=(x + 0.02, -d / 2)), ['pot', 'pot_s', 'bx_blue'][k % 3]); x += 0.16
            elif sel == 2:
                kp.boxed(tmp, (x + 0.03, -d / 2, 0.0), (0.12, 0.09, min(0.22, h_max)), 'geo', 'pastel', k); x += 0.16
            else:
                add(tmp, lathe([(0.0, 0.0), (0.05, 0.0), (0.09, 0.06), (0.085, 0.065), (0.0, 0.02)], n=22, c=(x + 0.03, -d / 2)), f'dish{k % len(DISH_COLS)}'); x += 0.2
            k += 1
    into(piece, M, fn)


def basket_cell(piece, a0, a1, z, d, h, m):
    M, w, _ = cell_frame(a0, a1, z + 0.024, d)
    into(piece, M, lambda tmp: add(tmp, rbox((0, -d / 2 - 0.01, 0.42 * h), (w - 0.03, d - 0.06, 0.84 * h), 0.03), m))


def folded_cell(piece, a0, a1, z, d, cols, n=6):
    M, w, _ = cell_frame(a0, a1, z + 0.024, d)

    def fn(tmp):
        if kp is None:
            add(tmp, box(-w / 2 + 0.03, -d + 0.06, 0, w / 2 - 0.03, -0.06, 0.25), 'bx_blue'); return
        k = 0
        for x in np.linspace(-w / 2 + 0.17, w / 2 - 0.17, max(1, int(w / 0.34))):
            kp.folded(tmp, x, -d / 2, 0.0, (0.30, d - 0.14, 0.04), cols[k % len(cols):] + cols[:k % len(cols)], n, RNG, axis='x')
            k += 1
    into(piece, M, fn)


def drawer(piece, a0, a1, z0, z1, d, contents=None):
    """A curved oak drawer front with a plain pull and a straight box behind it; contents(tmp, w, dd) fills it."""
    rf = HR - d
    g = span_deg(rf, 0.014)
    add(piece, arc_slab(rf - 0.02, rf, z0 + 0.004, z1 - 0.004, a0 + g, a1 - g, step=0.05), 'oak')
    M, w, ac = cell_frame(a0, a1, z0, d)
    dd = d - 0.06

    def fn(tmp):
        add(tmp, box(-w / 2 + 0.03, -d + 0.01, 0.02, w / 2 - 0.03, -d + dd, 0.035), 'oak_d')         # bottom
        for sx in (-1, 1):
            add(tmp, box(sx * (w / 2 - 0.03) - (0.012 if sx > 0 else 0), -d + 0.01, 0.02, sx * (w / 2 - 0.03) + (0.0 if sx > 0 else 0.012), -d + dd, z1 - z0 - 0.06), 'oak_d')
        add(tmp, box(-w / 2 + 0.03, -d + dd - 0.012, 0.02, w / 2 - 0.03, -d + dd, z1 - z0 - 0.06), 'oak_d')
        add(tmp, box(-0.09, -d - 0.045, (z1 - z0) * 0.62, 0.09, -d - 0.02, (z1 - z0) * 0.62 + 0.016), 'oak_d')  # pull
        if contents is not None:
            contents(tmp, w - 0.1, dd - 0.04)
    into(piece, M, fn)
    return ac


def tee_rail(piece, a0, a1, z_rail, d, cols):
    M, w, _ = cell_frame(a0, a1, 0.0, d)

    def fn(tmp):
        add(tmp, tube([(-w / 2, -d / 2, z_rail), (w / 2, -d / 2, z_rail)], 0.012, n=8), 'alu')
        if kp is None:
            return
        xs = np.linspace(-w / 2 + 0.2, w / 2 - 0.2, max(2, int(w / 0.18)))
        for k, x in enumerate(xs):
            col = cols[k % len(cols)]
            kp.tee(tmp, x, -d / 2 - 0.01 * (k % 2), z_rail, col, axis='x', print_=['stripes', None, 'dots', None][k % 4], seed=k,
                   length=0.72 + 0.06 * (k % 3), width=0.44)
    into(piece, M, fn)


def module_run(kind, tag, a0, a1, n):
    """A run of n storage modules between angles a0 < a1 on the outer wall. Returns the cell bounds."""
    b = bounds_of(a0, a1, n)
    if kind == 'books':
        d, z1 = 0.36, CEIL - 0.05
        sh = [FLOOR + 0.12 + k * 0.40 for k in range(6)]
        carcass(f'{tag}_c', b, d, FLOOR, z1, sh[1:])
        k = 0
        for i, (c0, c1) in enumerate(zip(b, b[1:])):
            for j, z in enumerate(sh):
                top = sh[j + 1] if j + 1 < len(sh) else z1 - 0.024
                hh = top - z - 0.05
                nm = f'{tag}_r{i}_{j}'
                if (i + j) % 3 == 1:
                    deco_row(nm, c0, c1, z, d, hh, k)
                elif (i * 2 + j) % 5 == 0:
                    basket_cell(nm, c0, c1, z, d, hh, ['basket', 'bx_sage', 'bx_blue', 'bx_butter', 'bx_white'][k % 5])
                else:
                    book_row(nm, c0, c1, z, d, min(0.34, hh))
                ANIMS[nm] = dict(kind='pop', a=0.5 * (c0 + c1), z=z, order=i * len(sh) + j)
                k += 1
    elif kind == 'baskets':
        d, z1 = 0.42, CEIL - 0.05
        sh = [FLOOR + 0.12 + k * 0.48 for k in range(5)]
        carcass(f'{tag}_c', b, d, FLOOR, z1, sh[1:])
        cols = ['basket', 'bx_sage', 'bx_blue', 'bx_butter', 'bx_sage', 'basket', 'bx_blue', 'bx_coral']
        k = 0
        for i, (c0, c1) in enumerate(zip(b, b[1:])):
            for j, z in enumerate(sh):
                top = sh[j + 1] if j + 1 < len(sh) else z1 - 0.024
                hh = top - z - 0.06
                nm = f'{tag}_r{i}_{j}'
                if j == 4:
                    deco_row(nm, c0, c1, z, d, hh, k + 3)
                elif j == 2 and i == 1:
                    book_row(nm, c0, c1, z, d, min(0.34, hh))
                else:
                    m = cols[(i * 3 + j) % len(cols)]
                    if m == 'bx_coral' and (i + j) % 2:
                        m = 'bx_white'
                    basket_cell(nm, c0, c1, z, d, hh, m)
                ANIMS[nm] = dict(kind='slide', a=0.5 * (c0 + c1), z=z, order=i * len(sh) + j)
                k += 1
    elif kind == 'wardrobe':
        d, z1 = 0.60, CEIL - 0.05
        dz = [FLOOR + 0.10, FLOOR + 0.34, FLOOR + 0.58, FLOOR + 0.82]
        carcass(f'{tag}_c', b, d, FLOOR, z1, [dz[-1], FLOOR + 1.22, CEIL - 0.42])
        cloth = [[(118, 148, 184), (244, 242, 238), (150, 176, 146), (236, 206, 122)], [(236, 228, 210), (112, 140, 168), (244, 242, 238)],
                 [(150, 176, 146), (240, 212, 128), (190, 200, 210)]]
        for i, (c0, c1) in enumerate(zip(b, b[1:])):
            for j in range(3):
                nm = f'{tag}_d{i}_{j}'

                def cont(tmp, w, dd, i=i, j=j):
                    if kp is None:
                        return
                    for x in np.linspace(-w / 2 + 0.12, w / 2 - 0.12, max(1, int(w / 0.25))):
                        kp.folded(tmp, x, -0.06 - dd / 2, 0.035, (0.22, dd - 0.08, 0.035), cloth[(i + j) % 3], 4, RNG, axis='x')
                drawer(nm, c0, c1, dz[j], dz[j + 1], d, cont)
                ANIMS[nm] = dict(kind='drawer', a=0.5 * (c0 + c1), order=i * 3 + j)
            folded_cell(f'{tag}_f{i}', c0, c1, dz[-1], d, cloth[i % 3], 7)
            ANIMS[f'{tag}_f{i}'] = dict(kind='pop', a=0.5 * (c0 + c1), z=dz[-1], order=i)
            tee_rail(f'{tag}_t{i}', c0, c1, CEIL - 0.52, d, [(244, 242, 238), (118, 148, 184), (150, 176, 146), (236, 206, 122), (226, 140, 116), (190, 200, 210)][i:] + [(244, 242, 238)])
            ANIMS[f'{tag}_t{i}'] = dict(kind='slide', a=0.5 * (c0 + c1), z=FLOOR + 1.3, order=i)
            basket_cell(f'{tag}_u{i}', c0, c1, CEIL - 0.42, d, 0.30, ['bx_white', 'basket', 'bx_grey'][i % 3])
    elif kind == 'seat':
        d = 0.50
        zs = FLOOR + 0.46
        carcass(f'{tag}_c', b, d, FLOOR, zs - 0.04, [], top=False)
        # lids (each its own piece, hinged at the back) with a cushion; blankets inside
        for i, (c0, c1) in enumerate(zip(b, b[1:])):
            nm = f'{tag}_lid{i}'
            rf = HR - d
            g = span_deg(rf, 0.012)
            add(nm, arc_slab(rf, HR - 0.01, zs - 0.04, zs - 0.012, c0 + g, c1 - g, step=0.05), 'oak')
            M, w, ac = cell_frame(c0, c1, zs - 0.012, d)
            into(nm, M, lambda tmp, w=w: add(tmp, rbox((0, -d / 2 - 0.01, 0.045), (w - 0.04, d - 0.06, 0.09), 0.035), 'cushion_s'))
            ANIMS[nm] = dict(kind='lid', a=ac, z=zs - 0.03, order=i)
            folded_cell(f'{tag}_bl{i}', c0, c1, FLOOR + 0.03, d, [(112, 140, 168), (236, 228, 210), (150, 176, 146), (240, 212, 128), (244, 242, 238)], 5)
        # shelves above the seat
        sh = [FLOOR + 1.20 + k * 0.40 for k in range(3)]
        carcass(f'{tag}_s', b, 0.32, FLOOR + 1.20, CEIL - 0.05, sh[1:])
        for i, (c0, c1) in enumerate(zip(b, b[1:])):
            for j, z in enumerate(sh):
                nm = f'{tag}_r{i}_{j}'
                if (i + j) % 2:
                    deco_row(nm, c0, c1, z, 0.32, 0.30, i + j)
                else:
                    book_row(nm, c0, c1, z, 0.32, 0.33)
                ANIMS[nm] = dict(kind='pop', a=0.5 * (c0 + c1), z=z, order=i * 3 + j)
    elif kind == 'kitchen':
        d = 0.60
        zt = FLOOR + 0.90
        dz = [FLOOR + 0.10, FLOOR + 0.36, FLOOR + 0.62, zt - 0.04]
        carcass(f'{tag}_c', b, d, FLOOR, zt - 0.04, [], top=False)
        for a0_, a1_ in zip(b, b[1:]):
            pass
        add(f'{tag}_c', arc_slab(HR - d - 0.03, HR - 0.004, zt - 0.04, zt, b[0], b[-1], step=0.05), 'stone')
        add(f'{tag}_c', arc_slab(HR - 0.03, HR - 0.004, zt, zt + 0.55, b[0], b[-1], step=0.05), 'stone')     # marble upstand
        jars = ['pasta', 'rice', 'beans', 'lentils', 'coffee', 'candy']
        for i, (c0, c1) in enumerate(zip(b, b[1:])):
            for j in range(3):
                nm = f'{tag}_d{i}_{j}'

                def cont(tmp, w, dd, i=i, j=j):
                    if kp is None:
                        return
                    yc = -0.06 - dd / 2
                    if j == 2:                                   # a drawer packed with jars, two rows
                        for k, x in enumerate(np.linspace(-w / 2 + 0.06, w / 2 - 0.06, max(3, int(w / 0.115)))):
                            for q, yo in enumerate((-0.11, 0.11)):
                                kp.jar(tmp, (x, yc + yo, 0.035), 0.05, 0.13, jars[(k + q + i) % 6])
                    elif j == 1:                                 # nested bowls and cups
                        for k, x in enumerate(np.linspace(-w / 2 + 0.1, w / 2 - 0.1, max(2, int(w / 0.19)))):
                            m = f'dish{(k + i) % len(DISH_COLS)}'
                            for q in range(3):
                                add(tmp, lathe([(0.0, 0.035 + q * 0.04), (0.045, 0.035 + q * 0.04), (0.085, 0.09 + q * 0.04), (0.079, 0.092 + q * 0.04), (0.0, 0.05 + q * 0.04)], n=22, c=(x, yc - 0.1)), m)
                            add(tmp, lathe([(0.0, 0.035), (0.036, 0.035), (0.042, 0.12), (0.0, 0.12)], n=18, c=(x, yc + 0.12)), f'dish{(k + i + 2) % len(DISH_COLS)}')
                    else:                                        # stacks of plates
                        for k, x in enumerate(np.linspace(-w / 2 + 0.11, w / 2 - 0.11, max(2, int(w / 0.23)))):
                            m = f'dish{(k + i + j) % len(DISH_COLS)}'
                            for yo in (-0.1, 0.12):
                                for q in range(7):
                                    add(tmp, lathe([(0, 0.035 + q * 0.018), (0.10, 0.035 + q * 0.018), (0.11, 0.051 + q * 0.018), (0.0, 0.041 + q * 0.018)], n=24, c=(x, yc + yo)), m)
                drawer(nm, c0, c1, dz[j], dz[j + 1], d, cont)
                ANIMS[nm] = dict(kind='drawer', a=0.5 * (c0 + c1), order=i * 3 + j)
        # open shelves above the worktop: stacks of coloured dishes, bowls, cups, then jars on top
        sh = [FLOOR + 1.52, FLOOR + 1.88, FLOOR + 2.24]
        for z in sh:
            for c0, c1 in zip(b, b[1:]):
                g = span_deg(HR - 0.30, 0.004)
                add(f'{tag}_c', arc_slab(HR - 0.30, HR - 0.004, z, z + 0.026, c0 + g, c1 - g, step=0.05), 'oak')
        for i, (c0, c1) in enumerate(zip(b, b[1:])):
            for j, z in enumerate(sh):
                nm = f'{tag}_sh{i}_{j}'
                M, w, ac = cell_frame(c0, c1, z + 0.026, 0.30)

                def fn(tmp, w=w, i=i, j=j):
                    if j == 2 and kp is not None:
                        for k, x in enumerate(np.linspace(-w / 2 + 0.08, w / 2 - 0.08, max(2, int(w / 0.14)))):
                            kp.jar(tmp, (x, -0.15, 0.0), 0.052, 0.2, jars[(k + i + 2) % 6])
                        return
                    x = -w / 2 + 0.11
                    k = i * 3 + j
                    while x < w / 2 - 0.1:
                        m = f'dish{k % len(DISH_COLS)}'
                        if (k + j) % 3 == 0:                         # a stack of plates
                            for q in range(6):
                                add(tmp, lathe([(0, q * 0.018), (0.10, q * 0.018), (0.11, q * 0.018 + 0.016), (0.0, q * 0.018 + 0.006)], n=24, c=(x, -0.15)), m)
                            x += 0.24
                        elif (k + j) % 3 == 1:                       # bowls
                            for q in range(3):
                                add(tmp, lathe([(0.0, q * 0.045), (0.045, q * 0.045), (0.085, q * 0.045 + 0.06), (0.079, q * 0.045 + 0.062), (0.0, q * 0.045 + 0.02)], n=22, c=(x, -0.15)), m)
                            x += 0.2
                        else:                                        # cups
                            for q in range(2):
                                add(tmp, lathe([(0.0, 0.0), (0.036, 0.0), (0.042, 0.085), (0.0, 0.085)], n=18, c=(x + q * 0.09 - 0.045, -0.15)), m)
                            x += 0.2
                        k += 1
                into(nm, M, fn)
                ANIMS[nm] = dict(kind='pop', a=ac, z=z, order=i * 3 + j)
    return b


# ------------------------------------------------------------------------------------------- rooms (house frame)
def soft_box(piece, c, size, rad, m, M=None):
    P = rbox(c, size, rad)
    add(piece, xform(P, M) if M is not None else P, m)


def build_rooms():
    runs = {}
    cb, cs, ck, cl = ROOMS['bed'], ROOMS['study'], ROOMS['kitchen'], ROOMS['living']
    # the storage runs on the solid wall stretches (two per room)
    runs['bw'] = module_run('wardrobe', 'bw', cb + GLASS_HALF, cb + 45.0, 3)              # bedroom, north side
    runs['bb'] = module_run('books', 'bb', cb - 45.0, cb - GLASS_HALF, 3)                 # bedroom, south side
    runs['sb'] = module_run('books', 'sb', cs - 45.0, cs - GLASS_HALF, 3)                 # study
    runs['sk'] = module_run('baskets', 'sk', cs + GLASS_HALF, cs + 45.0, 3)
    runs['k1'] = module_run('kitchen', 'k1', ck - 45.0, ck - GLASS_HALF, 3)               # kitchen (both sides)
    runs['k2'] = module_run('kitchen', 'k2', ck + GLASS_HALF, ck + 45.0, 3)
    runs['lb'] = module_run('books', 'lb', cl + GLASS_HALF, cl + 45.0, 3)                 # living room
    runs['ls'] = module_run('seat', 'ls', cl - 45.0, cl - GLASS_HALF, 3)

    # ---- bedroom: a bed pointing at the glass, white bedding, the dusty-blue throw, a nightstand and a lamp
    Mb = R('z', cb * D2R)                         # local x = radial outward for this room
    bx0, bx1, bw = 1.55, 3.70, 0.82               # bed from r 1.55 (head, against the core side) to 3.70 (foot)
    add('bed', xform(box(bx0, -bw, FLOOR, bx1, bw, FLOOR + 0.30), Mb), 'oak')
    add('bed', xform(box(bx0 - 0.08, -bw - 0.02, FLOOR, bx0, bw + 0.02, FLOOR + 1.05), Mb), 'oak')       # headboard
    soft_box('bed', (0.5 * (bx0 + bx1) + 0.02, 0, FLOOR + 0.40), (bx1 - bx0 - 0.06, 2 * bw - 0.06, 0.22), 0.06, 'sheet', Mb)
    # the duvet: a soft quilt over the lower two thirds, hanging a little over the sides, a folded top edge, the throw
    soft_box('duvet', (0.5 * (bx0 + bx1) + 0.36, 0, FLOOR + 0.535), (bx1 - bx0 - 0.62, 2 * bw + 0.10, 0.06), 0.03, 'duvet', Mb)
    for sg in (-1, 1):
        soft_box('duvet', (0.5 * (bx0 + bx1) + 0.36, sg * (bw + 0.035), FLOOR + 0.42), (bx1 - bx0 - 0.64, 0.04, 0.22), 0.018, 'duvet', Mb)
    soft_box('duvet', (bx0 + 0.92, 0, FLOOR + 0.575), (0.16, 2 * bw + 0.08, 0.05), 0.024, 'duvet', Mb)
    soft_box('duvet', (bx1 - 0.40, 0, FLOOR + 0.572), (0.52, 2 * bw + 0.12, 0.025), 0.012, 'throw', Mb)
    for sy in (-0.40, 0.40):
        soft_box('bed', (bx0 + 0.24, sy, FLOOR + 0.62), (0.26, 0.66, 0.16), 0.07, 'pillow', Mb)
    add('bed', xform(box(bx0 + 0.05, bw + 0.12, FLOOR, bx0 + 0.50, bw + 0.58, FLOOR + 0.52), Mb), 'oak')  # nightstand
    add('bed', xform(lathe([(0, FLOOR + 0.52), (0.07, FLOOR + 0.52), (0.05, FLOOR + 0.8), (0, FLOOR + 0.8)], n=16, c=(bx0 + 0.27, bw + 0.35)), Mb), 'pot')
    add('bed', xform(lathe([(0.06, FLOOR + 0.98), (0.14, FLOOR + 0.80), (0.145, FLOOR + 0.80)], n=20, c=(bx0 + 0.27, bw + 0.35)), Mb), 'lamp')
    add('bed', xform(box(1.9, -1.6, FLOOR, 4.0, -1.0, FLOOR + 0.012), Mb), 'rug2')

    # ---- living room: the dusty-blue sofa facing the glass, a striped rug, a round stone table, a floor lamp
    Ml = R('z', cl * D2R)
    sx0, sx1, sw = 1.75, 2.70, 1.25
    add('sofa', xform(rbox((0.5 * (sx0 + sx1), 0, FLOOR + 0.26), (sx1 - sx0, 2 * sw, 0.30), 0.05), Ml), 'sofa')
    for sy in (-sw + 0.1, sw - 0.1):
        for sx in (sx0 + 0.1, sx1 - 0.08):
            add('sofa', xform(box(sx - 0.025, sy - 0.025, FLOOR, sx + 0.025, sy + 0.025, FLOOR + 0.11), Ml), 'oak_d')
    for yc in (-0.53, 0.53):
        add('sofa', xform(rbox((sx0 + 0.52, yc, FLOOR + 0.47), (0.78, 1.04, 0.15), 0.06), Ml), 'sofa')
        add('sofa', xform(rbox((sx0 + 0.14, yc, FLOOR + 0.73), (0.22, 1.02, 0.50), 0.09), Ml), 'sofa')
    for sy in (-sw + 0.09, sw - 0.09):
        add('sofa', xform(rbox((0.5 * (sx0 + sx1), sy, FLOOR + 0.44), (sx1 - sx0, 0.18, 0.40), 0.07), Ml), 'sofa')
    add('sofa', xform(rbox((sx0 + 0.24, sw - 0.5, FLOOR + 0.80), (0.14, 0.42, 0.40), 0.08), Ml), 'cushion_w')
    add('sofa', xform(rbox((sx0 + 0.24, -sw + 0.5, FLOOR + 0.80), (0.14, 0.42, 0.40), 0.08), Ml), 'cushion_s')
    add('sofa', xform(rbox((sx0 + 0.36, -0.25, FLOOR + 0.66), (0.44, 0.62, 0.05), 0.02), Ml), 'throw')
    add('lrug', xform(box(2.5, -1.6, FLOOR, 4.9, 1.6, FLOOR + 0.012), Ml), 'rug')
    add('ltable', xform(lathe([(0, FLOOR + 0.40), (0.40, FLOOR + 0.40), (0.40, FLOOR + 0.43), (0, FLOOR + 0.43)], n=36, c=(3.55, 0.0)), Ml), 'stone')
    add('ltable', xform(lathe([(0.0, FLOOR), (0.13, FLOOR), (0.09, FLOOR + 0.40), (0.0, FLOOR + 0.40)], n=20, c=(3.55, 0.0)), Ml), 'oak')
    add('ltable', xform(lathe([(0.0, FLOOR + 0.43), (0.05, FLOOR + 0.43), (0.09, FLOOR + 0.48), (0.085, FLOOR + 0.485), (0.0, FLOOR + 0.45)], n=20, c=(3.45, 0.12)), Ml), 'dish1')
    # the wall switch: a blank white plate on the partition's living-room face
    Msw = R('z', (cl + 45.0) * D2R)
    add('switch', xform(rbox((3.05, -0.066, FLOOR + 1.15), (0.085, 0.012, 0.085), 0.006), Msw), 'switch')
    add('switch', xform(rbox((3.05, -0.073, FLOOR + 1.15), (0.05, 0.006, 0.05), 0.004), Msw), 'trim')

    # ---- kitchen: a curved stone island
    add('island', arc_slab(2.55, 3.35, FLOOR, FLOOR + 0.86, ck - 22, ck + 22, step=0.05), 'oak')
    add('island', arc_slab(2.50, 3.42, FLOOR + 0.86, FLOOR + 0.90, ck - 24, ck + 24, step=0.05), 'stone')
    for k, a in enumerate((ck - 12, ck + 8)):
        p = pol(3.0, a, FLOOR + 0.90)
        add('island', lathe([(0.0, p[2]), (0.13, p[2]), (0.15, p[2] + 0.07), (0.145, p[2] + 0.075), (0.0, p[2] + 0.02)], n=24, c=(p[0], p[1])), f'dish{k + 1}')

    # ---- study: a desk facing the glass, a chair, a lamp; a half-lowered venetian blind on the study glass
    Ms = R('z', cs * D2R)
    add('desk', xform(box(4.05, -0.75, FLOOR + 0.72, 4.65, 0.75, FLOOR + 0.755), Ms), 'oak')
    for sy in (-0.70, 0.70):
        add('desk', xform(box(4.08, sy - 0.02, FLOOR, 4.62, sy + 0.02, FLOOR + 0.72), Ms), 'oak_d')
    add('desk', xform(rbox((3.55, 0.0, FLOOR + 0.46), (0.46, 0.46, 0.07), 0.03), Ms), 'cushion_s')
    add('desk', xform(rbox((3.33, 0.0, FLOOR + 0.78), (0.06, 0.44, 0.52), 0.03), Ms), 'oak')
    add('desk', xform(tube([(3.55, 0, FLOOR), (3.55, 0, FLOOR + 0.42)], 0.025, n=8), Ms), 'alu')
    add('desk', xform(box(4.2, -0.42, FLOOR + 0.755, 4.45, -0.12, FLOOR + 0.77), Ms), 'bx_white')
    add('desk', xform(lathe([(0.06, FLOOR + 1.12), (0.12, FLOOR + 0.98), (0.125, FLOOR + 0.98)], n=20, c=(4.4, 0.55)), Ms), 'lamp')
    add('desk', xform(tube([(4.4, 0.55, FLOOR + 0.755), (4.4, 0.55, FLOOR + 1.0)], 0.01, n=6), Ms), 'oak_d')
    GR = 0.5 * (HR + HW) - 0.10
    zb0, zb1 = CEIL - 1.05, CEIL - 0.08
    for k, z in enumerate(np.arange(zb0, zb1, 0.06)):
        for a0, a1 in ((cs - GLASS_HALF + 0.6, cs + GLASS_HALF - 0.6),):
            P = arc_slab(GR - 0.025, GR + 0.025, -0.002, 0.002, a0, a1, step=0.08)
            add('blind', xform(P, T(0, 0, z)), 'blind')
    add('blind', arc_slab(GR - 0.04, GR + 0.03, zb1, zb1 + 0.05, cs - GLASS_HALF + 0.5, cs + GLASS_HALF - 0.5, step=0.08), 'trim')
    return runs


# ------------------------------------------------------------------------------------------- beats (seconds, from voice_timing.json)
VO = [(0.08, 2.43), (2.65, 6.27), (6.49, 9.76), (9.98, 13.62), (13.85, 16.85), (17.07, 20.36), (20.58, 23.74),
      (23.96, 27.50), (27.72, 30.83), (31.05, 33.78), (34.00, 37.10), (37.57, 40.24)]
LIFT_UP = (4.12, 4.62)                           # "underneath": the house lifts off (an exploded view)
WHEELS_IN = (4.72, 5.72)                         # the 16 wheels pop onto the rail, one by one round the ring
LIFT_DOWN = (9.32, 9.74)                         # ... and the house settles back onto them (end of the rail line)
MORNING = (13.85, 17.06)
NOON = (17.07, 20.57)
EVENING = (20.58, 23.95)
MONEY = (23.96, 27.71)
STORE = (27.72, 37.56)
ROOF_OFF = (27.74, 28.24)                        # the roof flies off for the dollhouse view; back on at ROOF_BACK
ROOF_BACK = 29.30
WAKE = (15.55, 16.25)                            # she sits up in bed
TAP = (38.05, 38.45)                             # her finger reaches the switch
TURN = (38.62, 40.45)                            # the half turn
PAYOFF = 37.57
HOOK_RIDE = 0.55
GLINT_T = 19.45


# ------------------------------------------------------------------------------------------- the sun and the turn
def ramp(t, a, b):
    return smooth(c01((t - a) / (b - a)))


DAY = dict(a=-52.0, e=40.0, col=(1.0, 0.975, 0.94), k=1.0)


def sun(t):
    """(azimuth as a math angle in degrees, elevation in degrees, colour, strength factor)."""
    if REST:
        return DAY['a'], DAY['e'], DAY['col'], 1.0
    soft = (1.0, 0.82, 0.70)
    if t < MORNING[0]:
        return DAY['a'], DAY['e'], DAY['col'], 1.0
    if t < NOON[0]:
        u = c01((t - MORNING[0]) / (MORNING[1] - MORNING[0]))
        return 12.0 - 6.0 * u, 9.0 + 7.0 * u, soft, 1.15
    if t < EVENING[0]:
        u = smooth(c01((t - NOON[0]) / 2.6))
        col = tuple(a + (b - a) * u for a, b in zip((1.0, 0.93, 0.87), (1.0, 0.985, 0.97)))
        return -30.0 - 60.0 * u, 30.0 + 38.0 * u, col, 0.95 + 0.1 * u
    if t < MONEY[0]:
        u = c01((t - EVENING[0]) / (EVENING[1] - EVENING[0]))
        return -174.0 - 6.0 * u, 13.0 - 6.0 * u, soft, 0.85
    if t < STORE[0]:
        u = c01((t - MONEY[0]) / (MONEY[1] - MONEY[0]))
        a = 14.0 - 204.0 * u
        e = 8.0 + 60.0 * math.sin(math.pi * u)
        w = 1.0 - math.sin(math.pi * u)
        col = tuple(1.0 + (s - 1.0) * w for s in soft)
        return a, e, col, 0.9 + 0.1 * (1 - w)
    return -58.0, 50.0, DAY['col'], 1.0


def sun_dir(t):
    a, e, _, _ = sun(t)
    a, e = a * D2R, e * D2R
    return np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])


def track(a_sun):
    """The house angle that follows the sun: bedroom at sunrise (10 deg), living room at sunset (-180)."""
    return 10.0 + (a_sun - 10.0) * 100.0 / 190.0


def theta(t):
    """House angle (degrees, counter-clockwise)."""
    if REST:
        return 0.0
    if t < MORNING[0]:
        return -30.0 - 5.0 * t
    if t < NOON[0]:
        return -25.0 + 35.0 * ramp(t, MORNING[0] + 0.05, 15.15) + 0.8 * max(0.0, t - 15.15)
    if t < EVENING[0]:
        a = sun(t)[0]
        return track(a) + 6.0 * (1 - ramp(t, NOON[0], 19.2))
    if t < MONEY[0]:
        return -52.0 - 38.0 * ramp(t, EVENING[0] + 0.05, 21.95) - 0.6 * max(0.0, t - 21.95)
    if t < STORE[0]:
        return track(sun(t)[0])
    if t < PAYOFF:
        return -14.0 + 1.6 * (t - STORE[0])
    return 170.0 + 180.0 * ramp(t, *TURN) + 4.0 * max(0.0, t - TURN[1]) + 1.2 * (t - PAYOFF)


def lift(t):
    if REST or not (LIFT_UP[0] <= t < LIFT_DOWN[1] + 0.5):
        return 0.0
    if t < LIFT_UP[1]:
        return 2.6 * eoc(c01((t - LIFT_UP[0]) / (LIFT_UP[1] - LIFT_UP[0])))
    if t < LIFT_DOWN[0]:
        return 2.6 + 0.05 * math.sin(2 * math.pi * 0.9 * (t - LIFT_UP[1]))
    if t < LIFT_DOWN[1]:
        u = c01((t - LIFT_DOWN[0]) / (LIFT_DOWN[1] - LIFT_DOWN[0]))
        return 2.6 * (1 - u * u)
    tau = t - LIFT_DOWN[1]
    return 0.035 * math.exp(-tau / 0.06) * abs(math.sin(math.pi * tau / 0.1))


def house_M(t):
    return T(0, 0, lift(t)) @ R('z', theta(t) * D2R)


def wheel_spin(t):
    """Rolling: arc length over wheel radius (the wheel turns as the house turns)."""
    return theta(t) * D2R * RAIL_R / WR


def pinion_spin(t):
    return theta(t) * D2R * (GEAR_R1 / PIN_R)          # spin in the house frame (it rolls round the ring gear)


# ------------------------------------------------------------------------------------------- build
LOOK = dict(skin=(226, 188, 160), top=(150, 176, 146), bottom=(234, 232, 228), shoes=(236, 232, 224), sole=(220, 214, 204),
            hair=(86, 62, 46), hair_style='bun', sleeves='long')
WM = None
HOUSE = set()                                     # pieces that ride the turning house
WHEELS = [f'wheel{k}' for k in range(N_WHEEL)]


def build():
    global WM
    materials()
    build_block()
    build_foundation()
    n0 = len(rk.ORDER)
    build_shell()
    build_undercarriage()
    build_rooms()
    WM = fg.Person('wm', 'woman', look=LOOK).build('stand', at=(0.53, -2.25, 180.0), floor=FLOOR)
    add('book', box(-0.11, -0.075, -0.012, 0.11, 0.075, 0.012), 'book_c')
    add('book', box(-0.105, -0.072, 0.012, 0.105, 0.072, 0.016), 'pages')
    if ph is not None and KIT:
        kit_looks()
        Ml = R('z', ROOMS['living'] * D2R); Ms = R('z', ROOMS['study'] * D2R); Mb = R('z', ROOMS['bed'] * D2R)
        p = Ml @ np.array([2.15, -1.55, 0, 1]); ph.model('lplant', 'potted_plant_04', at=(p[0], p[1], FLOOR), height=1.15, yaw=20, proxy_mat='leaf')
        p = Ms @ np.array([4.3, -0.95, 0, 1]); ph.model('splant', 'potted_plant_01', at=(p[0], p[1], FLOOR), height=0.55, yaw=70, proxy_mat='leaf')
        p = Mb @ np.array([1.82, 1.17, 0, 1]); ph.model('bvase', 'ceramic_vase_01', at=(p[0], p[1], FLOOR + 0.52), height=0.22, yaw=0, proxy_mat='pot')
        p = R('z', ROOMS['kitchen'] * D2R) @ np.array([2.9, 0.35, 0, 1]); ph.model('kfruit', 'food_apple_01', at=(p[0], p[1], FLOOR + 0.92), height=0.08, yaw=0, proxy_mat='bx_coral')
    HOUSE.update(rk.ORDER[n0:])
    HOUSE.difference_update(WHEELS)
    # the fixed world's models: two trees, a shrub by the step
    if ph is not None and KIT:
        ph.model('tree0', 'island_tree_02', at=(TREES[0][0], TREES[0][1], 0.0), height=TREES[0][2], yaw=30, proxy_mat='leaf')
        ph.model('tree1', 'tree_small_02', at=(TREES[1][0], TREES[1][1], 0.0), height=TREES[1][2], yaw=200, proxy_mat='leaf')
        sp = pol(8.0, PATH_A + 14); ph.model('shrub0', 'shrub_02', at=(sp[0], sp[1], 0.0), height=0.8, yaw=60, proxy_mat='leaf')
        ph.credits(HERE)
    else:
        for k, (x, y, h) in enumerate(TREES):
            add(f'tree{k}', lathe([(0.0, 0.3 * h), (0.32 * h, 0.55 * h), (0.0, h)], n=10, c=(x, y)), 'leaf')
    # fx: the sun disc far away, travelling glow chevrons (built with the foundation), the noon glint
    add('sundisc', ellipsoid((0, 0, 0), (26.0, 26.0, 26.0), 14), 'sundisc')
    card('sunhalo', 'sunglow', 1.0)
    if not BLENDER_RUN:
        for bb in (box(-900, 900, -40, 900, 902, 600), box(-900, -902, -40, 900, -900, 600), box(-902, -900, -40, -900, 900, 600),
                   box(900, -900, -40, 902, 900, 600), box(-900, -900, 598, 900, 900, 600)):
            add('skybox', bb, 'sky')
    add('_t', (np.array([[[0, 0, -60.0], [0.001, 0, -60.0], [0, 0.001, -60.0]]]), np.array([[[0, 0, 1.0]] * 3])), 'base')


# ------------------------------------------------------------------------------------------- storage schedule
# run tag -> (shot start, first reveal, step between reveals, shot end): items hide at the shot start and arrive in order
SCHED = {
    'bw': (29.30, 29.42, 0.085, 30.86),          # bedroom wardrobe: drawers slide open in a cascade
    'lb': (31.05, 31.08, 0.045, 32.02),          # "books": the living-room shelves fill
    'sk': (32.02, 32.05, 0.05, 32.92),           # "baskets": baskets slide into the study cubbies
    'ls': (32.92, 32.98, 0.10, 33.80),           # "blankets": the window-seat lids lift
    'k2': (34.00, 34.45, 0.12, 35.62),           # the kitchen: drawers open
    'k1': (35.62, 35.70, 0.11, 37.20),           # "a shelf for every dish"
}


def axis_rot(p, d, a):
    d = np.asarray(d, float); d = d / np.linalg.norm(d)
    x, y, z = d
    c, s, C = math.cos(a), math.sin(a), 1 - math.cos(a)
    Rm = np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s], [y * x * C + z * s, c + y * y * C, y * z * C - x * s],
                   [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])
    M = np.eye(4); M[:3, :3] = Rm
    return about(tuple(p), M)


def store_fn(name, spec, tag):
    t_sh, t_first, dt, t_end = SCHED[tag]
    order = spec['order']
    a = spec['a'] * D2R
    ur = np.array([math.cos(a), math.sin(a), 0.0])
    kind = spec['kind']
    n_run = max(1, sum(1 for k in ANIMS if k.split('_')[0] == tag))
    head = int(0.45 * n_run) if spec['kind'] in ('pop', 'slide') else 0
    t_on = t_sh - 1.0 if order < head else t_first + dt * (order - head)
    cen = None

    def f(t):
        nonlocal cen
        if REST or not (t_sh <= t < t_end):
            return I4, True
        if kind == 'drawer':
            if tag == 'k1':
                return I4, True
            u = eob(c01((t - t_on) / 0.28), 1.1) if t >= t_on else 0.0
            return T(*(-ur * 0.40 * u)), True
        if kind == 'lid':
            u = eob(c01((t - t_on) / 0.35), 1.05) if t >= t_on else 0.0
            p = ur * (HR - 0.03) + np.array([0, 0, spec['z']])
            tang = np.array([-ur[1], ur[0], 0.0])
            return axis_rot(p, tang, -68 * D2R * u), True
        if t < t_on:
            return I4, False
        tau = t - t_on
        if cen is None:
            lo, hi = rk.bounds(name); cen = (lo + hi) / 2
        if kind == 'slide':
            u = c01(tau / 0.22)
            k = 1 - eoc(u)
            s = tl_settle(tau - 0.22) if u >= 1 else 1.0
            return T(*(-ur * 0.55 * k)) @ about(tuple(cen), S(s, s, s)), True
        u = c01(tau / 0.16)                                     # pop
        s = 0.55 + 0.45 * eob(u, 1.6)
        z = 0.06 * (1 - eoc(u))
        return T(0, 0, z) @ about(tuple(cen), S(s, s, s)), True
    return f, t_on, kind


def tl_settle(tau, amp=0.025):
    if tau < 0:
        return 1.0
    return 1 + amp * math.exp(-tau / 0.07) * math.sin(2 * math.pi * tau / 0.15)


# ------------------------------------------------------------------------------------------- the person
BED = dict(x=2.25, y=0.36)                        # bedroom local (= house frame): pelvis over here
SOFA = (0.53, -2.25)                              # house frame: the right-hand sofa cushion
SWITCH_A = ROOMS['living'] + 45.0


def yaw_of(dx, dy):
    return math.degrees(math.atan2(dx, dy))


def bed_M(q, b):
    """Reclined by b degrees (0 = sitting up), pelvis on the mattress, facing +x (the glass)."""
    M0 = T(BED['x'], BED['y'], 0.0) @ R('z', -math.radians(90.0)) @ R('x', math.radians(b))
    Ms = WM.fk(q, M0)
    z = FLOOR + 0.50 - WM._minz(('pelvis',), Ms, WM.seat_vtx)
    return T(0, 0, z) @ M0


def wm_state(t):
    """(pose, M, visible) in the house frame."""
    q = dict(fg.POSES['stand'])
    if not REST and t < MORNING[0]:                   # standing at the bedroom glass, looking out
        w = math.sin(2 * math.pi * 0.35 * t)
        q.update(neck_turn=-14 + 6 * w, neck=4, sh_l=8, sh_r=14, elbow_l=20, elbow_r=28, sh_l_out=6, sh_r_out=7,
                 hip_l=4, knee_l=8, spine_side=2 * w)
        return q, WM.root(q, (5.05, -0.55, 80.0), floor=FLOOR), True
    if not REST and t < EVENING[0]:                   # in bed: reclined, then she sits up and looks out at the sunrise
        b = 64.0 * (1 - ramp(t, *WAKE)) if t < NOON[0] else 0.0
        up = 1 - b / 64.0
        w = math.sin(2 * math.pi * 0.3 * t)
        q = dict(spine=4 * up, neck=10 - 18 * (1 - up), neck_turn=-10 * up + 3 * w, sh_l=6 + 14 * up, sh_r=6 + 16 * up,
                 sh_l_out=10 - 2 * up, sh_r_out=10 - 2 * up, elbow_l=14 + 22 * up, elbow_r=14 + 24 * up)
        for s_ in 'lr':
            q[f'hip_{s_}'] = 90.0 - b - 4; q[f'knee_{s_}'] = 6 + (4 if s_ == 'l' else 0); q[f'ankle_{s_}'] = 10
        return q, bed_M(q, b), True
    if not REST and t >= PAYOFF:                      # at the switch: she reaches and taps it, then turns to the view
        u = ramp(t, TAP[0] - 0.35, TAP[0]) * (1 - ramp(t, TAP[1] + 0.25, TAP[1] + 0.6))
        q.update(neck_turn=18 * ramp(t, TAP[1] + 0.3, TAP[1] + 0.9), neck=4, sh_l=6, elbow_l=18, sh_l_out=6,
                 sh_r=12 + 60 * u, sh_r_out=8 + 6 * u, elbow_r=22 + 8 * u, spine=3, hip_l=3, knee_l=6)
        pa = pol(3.05, SWITCH_A - 8.4)
        tang = np.array([-math.sin(SWITCH_A * D2R), math.cos(SWITCH_A * D2R)])     # toward the partition face
        M = WM.root(q, (pa[0], pa[1], yaw_of(*tang)), floor=FLOOR)
        if u > 0:
            hand = (WM.fk(q, M)['farm_r'] @ np.array([0, 0, -WM.p['fore'] - WM.p['hand'][2] * 0.85, 1.0]))[:3]
            plate = np.array([*pol(3.05, SWITCH_A)[:2], FLOOR + 1.15]) - np.array([*tang, 0]) * 0.085
            d = (plate - hand) * smooth(c01(u / 0.999))
            M = T(d[0], d[1], 0.0) @ M
        return q, M, True
    # on the sofa with a book
    q = dict(WM.sit_pose(FLOOR + 0.52, floor=FLOOR))
    b = math.sin(2 * math.pi * 0.25 * t)
    q.update(spine=8 + 1.5 * b, neck=22, neck_turn=10 + 4 * b, sh_l=34, sh_r=34, sh_l_out=6, sh_r_out=6, elbow_l=72, elbow_r=72)
    q['knee_l'] += 4; q['hip_r'] += 5
    return q, WM.root(q, (SOFA[0], SOFA[1], 180.0), seat=FLOOR + 0.52), True


def people(tl):
    cache = {}

    def sw(t):
        if t not in cache:
            if len(cache) > 64:
                cache.clear()
            cache[t] = wm_state(t)
        return cache[t]
    WM.animate(tl, pose=lambda t: sw(t)[0], M=lambda t: sw(t)[1], visible=lambda t: sw(t)[2])

    def hand(t, side):
        q, M, vis = sw(t)
        Ms = WM.fk(q, M)
        return Ms[f'farm_{side}'] @ T(0, 0.0, -WM.p['fore'] - WM.p['hand'][2] * 0.9)

    def book(t):
        q, M, vis = sw(t)
        on_sofa = REST or (t >= EVENING[0] and t < PAYOFF)
        if not on_sofa:
            return I4, False
        Hl, Hr = hand(t, 'l'), hand(t, 'r')
        c = 0.5 * (Hl[:3, 3] + Hr[:3, 3])
        return T(*(c + np.array([0.0, -0.02, 0.03]))) @ R('z', math.radians(-180.0) + math.pi / 2) @ R('y', math.radians(-50)) @ R('z', math.pi / 2), True
    tl.custom('book', book)


# ------------------------------------------------------------------------------------------- camera
def P_(x, y, z, yaw, pitch, vf=60.0):
    return dict(pos=(x, y, z), yaw=yaw, pitch=pitch, vf=vf)


def look(p, tgt, vf=60.0):
    x, y, z = p; tx, ty, tz = tgt
    dx, dy, dz = tx - x, ty - y, tz - z
    return P_(x, y, z, math.degrees(math.atan2(dx, dy)), math.degrees(math.atan2(dz, math.hypot(dx, dy))), vf)


def lc(r, a, z, tr, ta, tz, vf=60.0):
    """look() from polar coordinates (radius, angle in degrees, height) to polar target."""
    return look(pol(r, a, z), pol(tr, ta, tz), vf)


def lcl(room, p, tgt, vf=60.0):
    """look() in a room's local frame (x radial outward from the core, y to its left), in house coordinates."""
    Mr = R('z', ROOMS[room] * D2R)
    a = Mr @ np.array([*p, 1.0]); b = Mr @ np.array([*tgt, 1.0])
    return look(a[:3], b[:3], vf)


# (t0, t1, (start, end), frame 'W' world or 'H' house, ease)
ST = [
    (0.00, 2.43, (lc(6.45, -18.5, 0.58, 5.3, -11.25, 0.62, 52), lc(12.5, -30.0, 2.6, 0.0, 0.0, 1.25, 58)), 'W', 'hook'),      # 0 wheel at the lens -> the whole house
    (2.43, 4.02, (lc(12.0, -74.0, 15.5, 0.0, 0.0, 1.6, 52), lc(11.6, -52.0, 14.8, 0.0, 0.0, 1.6, 52)), 'W', 'glide'),     # 1 "it's round": high over the roof
    (4.02, 6.27, (lc(15.2, -32.0, 8.6, 0.0, 0.0, 1.4, 54), lc(14.6, -16.0, 7.8, 0.0, 0.0, 1.2, 54)), 'W', 'glide'),      # 2 the lift, the ring of wheels
    (6.27, 8.10, (lc(9.6, -2.0, 2.5, 5.3, 28.0, 0.30, 54), lc(9.1, 12.0, 2.1, 5.3, 42.0, 0.30, 54)), 'W', 'glide'),  # 3 along the rail
    (8.10, 9.87, (lc(7.5, -126.0, 1.45, 5.3, -113.0, 0.35, 52), lc(7.1, -121.0, 1.02, 5.3, -111.0, 0.45, 52)), 'W', 'glide'),  # 4 set in concrete
    (9.87, 11.85, (lc(7.2, -128.0, 0.62, PIN_C, MOTOR_A, 0.22, 42), lc(6.75, -131.0, 0.42, PIN_C, MOTOR_A, 0.14, 40)), 'H', 'glide'),  # 5 the motor and pinion
    (11.85, 13.75, (lc(15.5, -72.0, 8.5, 0.0, 0.0, 0.2, 54), lc(14.8, -56.0, 8.0, 0.0, 0.0, 0.2, 54)), 'W', 'glide'),     # 6 "very slowly": the wide, chevrons
    (13.75, 15.35, (lc(17.0, -160.0, 2.3, 0.0, 0.0, 3.6, 54), lc(15.6, -166.0, 2.1, 0.0, 0.0, 3.7, 54)), 'W', 'glide'),       # 7 morning: the bedroom swings to the sun
    (15.35, 16.96, (lcl('bed', (1.36, 0.30, 2.85), (5.0, 0.10, 1.35), 76), lcl('bed', (1.44, 0.22, 2.80), (5.0, 0.02, 1.37), 76)), 'H', 'glide'),  # 8 she wakes
    (16.96, 18.45, (look(tuple(pol(6.9, 128.0, 4.95)), tuple(pol(20.0, -44.0, 7.6)), 64), look(tuple(pol(6.7, 120.0, 4.90)), tuple(pol(20.0, -52.0, 8.4)), 64)), 'W', 'glide'),   # 9 noon: sun climbs
    (18.45, 20.47, (lc(8.6, -96.0, 11.0, 0.0, 0.0, 4.2, 50), lc(8.0, -82.0, 10.0, 0.0, 0.0, 4.2, 50)), 'W', 'glide'),     # 10 the glint
    (20.47, 22.05, (lc(17.0, 8.0, 2.3, 0.0, 0.0, 3.5, 54), lc(15.6, 2.0, 2.1, 0.0, 0.0, 3.6, 54)), 'W', 'glide'),   # 11 evening swing
    (22.05, 23.86, (lcl('living', (1.36, 0.48, 2.85), (5.0, 0.28, 1.35), 76), lcl('living', (1.44, 0.40, 2.80), (5.0, 0.20, 1.37), 76)), 'H', 'glide'),  # 12 sofa, sunset
    (23.86, 26.30, (P_(0.6, -0.9, 27.5, 0.0, -87.5, 56), P_(0.6, -0.9, 25.0, 8.0, -87.5, 56)), 'W', 'money'),          # 13 money: top-down day
    (26.30, 27.72, (lc(13.9, -131.0, 1.40, 0.0, 0.0, 2.3, 48), lc(13.3, -129.0, 1.32, 0.0, 0.0, 2.2, 48)), 'W', 'glide'),  # 14 "like a sunflower"
    (27.72, 29.30, (lc(12.0, -62.0, 12.5, 0.0, 0.0, 0.8, 52), lc(11.2, -44.0, 11.5, 0.0, 0.0, 0.9, 52)), 'W', 'glide'),   # 15 the roof flies off: dollhouse
    (29.30, 30.90, (lc(4.15, 8.0, 1.70, 5.35, 38.0, 1.55, 60), lc(4.05, 13.0, 1.62, 5.35, 39.0, 1.50, 60)), 'H', 'glide'),  # 16 wardrobe drawers
    (30.90, 32.02, (lc(3.05, -60.0, 1.75, 5.6, -54.5, 2.05, 60), lc(3.15, -51.0, 1.70, 5.6, -54.5, 2.05, 60)), 'H', 'glide'),  # 17 books
    (32.02, 32.92, (lc(3.05, 120.0, 1.60, 5.6, 125.5, 1.85, 60), lc(3.15, 129.0, 1.60, 5.6, 125.5, 1.85, 60)), 'H', 'glide'),  # 18 baskets
    (32.92, 33.90, (lc(4.55, -120.0, 2.0, 5.45, -125.5, 0.85, 48), lc(4.45, -123.0, 2.05, 5.45, -125.5, 0.82, 48)), 'H', 'glide'),  # 19 blankets
    (33.90, 35.62, (lc(3.9, 178.0, 2.05, 5.5, 212.0, 1.05, 64), lc(4.1, 190.0, 1.95, 5.5, 214.0, 1.05, 60)), 'H', 'glide'),  # 20 the kitchen curves
    (35.62, 37.32, (lc(4.15, 152.0, 2.30, 5.6, 144.5, 2.55, 56), lc(4.05, 147.0, 2.26, 5.6, 144.5, 2.55, 56)), 'H', 'glide'),  # 21 dishes
    (37.32, 38.62, (lc(5.35, -79.0, 1.80, 3.05, -51.0, 1.42, 54), lc(5.15, -75.0, 1.74, 3.05, -51.0, 1.42, 54)), 'H', 'glide'),  # 22 the switch
    (38.62, 39.70, (lc(15.8, -126.0, 3.0, 0.0, 0.0, 1.9, 54), lc(15.0, -120.0, 2.8, 0.0, 0.0, 1.9, 54)), 'W', 'glide'),     # 23 the half turn, seen whole
    (39.70, 40.45, (lc(9.2, -118.0, 0.95, 5.3, -96.0, 0.65, 54), lc(8.8, -108.0, 0.90, 5.3, -88.0, 0.65, 54)), 'W', 'glide'),  # 24 the wheels roll, the meadow behind
    (40.45, DUR, (lc(18.5, -78.0, 8.2, 0.0, 0.0, 0.9, 56), lc(17.0, -88.0, 6.4, 0.0, 0.0, 1.0, 56)), 'W', 'final'),       # 25 final wide
]
CUTS = [s[0] for s in ST[1:]]
PAN = 7.0


def _push(a, d):
    """Pose a moved d metres forward along its view."""
    yw, pt = math.radians(a['yaw']), math.radians(a['pitch'])
    f = np.array([math.sin(yw) * math.cos(pt), math.cos(yw) * math.cos(pt), math.sin(pt)])
    b = dict(a); b['pos'] = tuple(np.array(a['pos']) + f * d)
    return b


def _pose(a, b, s):
    c = lerp_cam(a, b, s, lift=0.0)
    c['vfov'] = a['vf'] + (b['vf'] - a['vf']) * s
    return c


def to_world(c, t):
    th = theta(t)
    p = R('z', th * D2R) @ np.array([*c['pos'], 1.0])
    c = dict(c); c['pos'] = (float(p[0]), float(p[1]), float(p[2] + lift(t))); c['yaw'] = c['yaw'] - th
    return c


def station(t):
    for i, s in enumerate(ST):
        if t < s[1] or i == len(ST) - 1:
            return i
    return len(ST) - 1


def camera(t):
    if REST:
        st = ST[min(len(ST) - 1, int(t))]
        c = dict(st[2][1] if REST_END else st[2][0])
        c['vfov'] = c.pop('vf')
        tt = st[1] - 0.01 if REST_END else st[0]
        return to_world(c, tt) if st[3] == 'H' else c
    i = station(t)
    t0, t1, (a, b), fr, ease = ST[i]
    u = c01((t - t0) / (t1 - t0))
    if ease == 'hook':
        # 0-HOOK_RIDE: ride the house beside the wheel (the wheel stays big and sharp, the rail and lawn slide past),
        # then a fast eased pull back and up from where that ride ended, in the world frame
        if t < HOOK_RIDE:
            c = _pose(a, _push(a, 0.18), t / HOOK_RIDE)
            return to_world(c, t)
        c0 = to_world(_pose(a, _push(a, 0.18), 1.0), HOOK_RIDE)
        c0['vf'] = c0['vfov']
        u = c01((t - HOOK_RIDE) / (t1 - HOOK_RIDE))
        return _pose(c0, b, 1 - (1 - u) ** 3.6)
    elif ease == 'final':
        s = 0.6 * u + 0.4 * math.sin(math.pi * u / 2)
    elif ease == 'money':
        s = smooth(u)
    else:
        s = 0.55 * u + 0.45 * (1 - (1 - u) ** 3)
    c = _pose(a, b, s)
    if ease == 'glide':
        c['yaw'] += PAN * (1 if i % 2 else -1) * (s - 0.5)
    if fr == 'H':
        c = to_world(c, t)
    return c


# ------------------------------------------------------------------------------------------- timeline
def wheel_rest_axis(k):
    a = WHEEL_A[k]
    c = pol(RAIL_R, a, WZ)
    return c, -np.array([math.cos(a * D2R), math.sin(a * D2R), 0.0])


def timeline():
    tl = Timeline(rk, FPS)
    tl.custom('_t', lambda t: (T(t, 0, 0), False))
    ev = tl.ev

    def evd(t, name, strength, kind, **kw):
        ev(t, name, strength, kind)
        tl.events[-1].update(kw)

    # ---- the person and the storage reveals (house frame; wrapped by the turn below)
    people(tl)
    for nm, spec in ANIMS.items():
        tag = nm.split('_')[0]
        if tag in SCHED and nm in rk.INST:
            f, t_on, kind = store_fn(nm, spec, tag)
            tl.custom(nm, f)
    # the roof: it flies up and off for the dollhouse view, and is back by the next cut
    def roof(t):
        if REST or not (ROOF_OFF[0] <= t < ROOF_BACK):
            return I4, True
        u = c01((t - ROOF_OFF[0]) / (ROOF_OFF[1] - ROOF_OFF[0]))
        e = u * u * (3 - 2 * u)
        return T(-9.0 * e * e, 6.0 * e * e, 7.0 * e) @ about((0, 0, ROOF1), R('x', -0.5 * e)), u < 1.0
    tl.custom('roof', roof)
    tl.custom('glintc', lambda t: glint(t))
    # the pinion: it walks round the ring gear with the house and spins as it goes
    tl.custom('pinion', lambda t: (T(PIN_LOCAL[0], PIN_LOCAL[1], 0.0) @ R('z', pinion_spin(t)), True))
    # wrap every house piece in the turn (and the lift)
    for nm in HOUSE:
        f = tl.anims.get(nm)
        tl.custom(nm, (lambda f: lambda t: (house_M(t) @ (f(t)[0] if f else I4), (f(t)[1] if f else True)))(f))
    # the wheels: they stay on the rail when the house lifts, roll as it turns, and pop one by one round the ring
    for k in range(N_WHEEL):
        c, ax = wheel_rest_axis(k)
        t_pop = WHEELS_IN[0] + (WHEELS_IN[1] - WHEELS_IN[0]) * k / (N_WHEEL - 1)

        def wf(t, c=c, ax=ax, t_pop=t_pop):
            Ms = axis_rot(c, ax, wheel_spin(t))
            s = 1.0
            if not REST and t_pop <= t < t_pop + 0.45:
                tau = t - t_pop
                s = 1.0 + 0.32 * math.sin(math.pi * min(1.0, tau / 0.16)) if tau < 0.16 else tl_settle(tau - 0.16, 0.04)
            return R('z', theta(t) * D2R) @ about(tuple(c), S(s, s, s)) @ Ms, True
        tl.custom(f'wheel{k}', wf)
        evd(t_pop + 0.05, f'wheel{k}', 0.5, 'pop', f0=300 + 18 * k)
    # the sun disc (far away), the sunflowers, the travelling chevrons, the rail glow piece (keyed in Blender)
    tl.custom('sundisc', lambda t: (T(*(sun_dir(t) * 900.0)), True))

    def halo(t):
        c = sun_dir(t) * 880.0
        cp = np.array(camera(t)['pos'])
        d = cp - c; d /= np.linalg.norm(d) + 1e-9
        yaw = math.atan2(d[0], -d[1]); pitch = math.atan2(d[2], math.hypot(d[0], d[1]))
        return T(*c) @ R('z', yaw) @ R('x', pitch) @ S(420.0, 420.0, 420.0), True
    tl.custom('sunhalo', halo)
    for k, (x, y, h) in enumerate(SUNFLOWERS):
        def sf(t, x=x, y=y, h=h, k=k):
            a, e, _, _ = sun(t)
            a += 10 * math.sin(k * 2.1); e = max(12.0, min(60.0, e))
            return T(x, y, h) @ R('z', a * D2R) @ R('y', (90.0 - e) * D2R), True
        tl.custom(f'sfhead{k}', sf)
    for k in range(N_CHEV):
        def cf(t, k=k):
            if REST or not (11.85 <= t < 13.75):
                return I4, False
            a = -20.0 - 26.0 * (t - 11.85) - 60.0 * k
            ap = a * D2R
            p = pol(8.2, a, 0.03)
            # the chevron's apex points along the turn (clockwise); built at z = FNDZ about the origin, opening +y
            return T(p[0], p[1], p[2] - FNDZ) @ R('z', ap), True
        tl.custom(f'chev{k}', cf)

    if REST:
        return tl

    # ---- sound design
    evd(0.05, 'hook', 1.0, 'hit')
    evd(2.43, 'rumble', 0.55, 'rumble', len=2.2)
    evd(LIFT_UP[0] + 0.12, 'house', 0.6, 'swish')
    evd(LIFT_DOWN[1], 'house', 1.0, 'clunk')
    evd(LIFT_DOWN[1] + 0.02, 'house', 0.6, 'deep')
    evd(8.0, 'rumble', 0.5, 'rumble', len=1.6)
    for k, tt in enumerate(np.arange(10.05, 11.8, 0.22)):
        evd(float(tt), 'pinion', 0.35 + 0.05 * (k % 2), 'tick')
    evd(13.75, 'riser', 0.6, 'riser', len=1.6)
    evd(15.12, 'house', 0.6, 'swish')
    evd(16.18, 'wm', 0.7, 'ding', note=84)
    evd(GLINT_T, 'glint', 0.8, 'hit')
    evd(GLINT_T + 0.02, 'glint', 0.6, 'ding', note=91)
    evd(21.92, 'house', 0.7, 'swish')
    evd(23.0, 'rumble', 0.4, 'rumble', len=1.2)
    evd(27.70, 'riser', 0.75, 'riser', len=1.35)
    evd(27.74, 'roof', 1.0, 'hit')
    evd(28.24, 'roof', 0.5, 'swish')
    # the storage reveals: every item with its own sound (the kitchen's lower drawers stay shut under the dish shelves)
    last = {}
    for nm, spec in sorted(ANIMS.items(), key=lambda kv: SCHED.get(kv[0].split('_')[0], (0, 0, 0, 0))[1] + 0.001 * kv[1]['order']):
        tag = nm.split('_')[0]
        if tag not in SCHED or nm not in rk.INST:
            continue
        t_sh, t_first, dt, t_end = SCHED[tag]
        t_on = store_fn(nm, spec, tag)[1]
        if t_on > t_end - 0.15 or t_on < t_sh:
            continue
        kind = spec['kind']
        if tag == 'k1' and kind == 'drawer':
            continue
        snd = {'drawer': 'click', 'lid': 'clack'}.get(kind, 'tink' if tag == 'k1' else 'pop')
        if t_on - last.get(snd, -9.0) < 0.07:
            continue
        last[snd] = t_on
        if kind == 'drawer':
            evd(t_on + 0.28, nm, 0.5, 'click')
        elif kind == 'lid':
            evd(t_on + 0.33, nm, 0.6, 'clack')
        elif kind == 'slide':
            evd(t_on + 0.22, nm, 0.45, 'pop', f0=260 + 14 * spec['order'])
        elif tag == 'k1':
            evd(t_on + 0.16, nm, 0.5, 'tink')
        else:
            evd(t_on + 0.16, nm, 0.45, 'pop', f0=300 + 16 * spec['order'])
    evd(TAP[1], 'switch', 0.7, 'click')
    evd(PAYOFF, 'payoff', 1.0, 'hit')
    evd(TURN[0] + 0.1, 'house', 0.8, 'swish')
    evd(TURN[1], 'rumble', 0.7, 'rumble', len=1.7)
    evd(TURN[1] + 0.02, 'house', 0.6, 'clunk')
    for tc in CUTS:
        if tc not in (PAYOFF,):
            evd(tc, 'cut', 0.45, 'cut', len=0.22)
    return tl


def glint(t):
    """A soft sparkle above the solar disc, facing the camera, flashing as the panels line up with the sun."""
    if REST or not (GLINT_T - 0.35 <= t < GLINT_T + 0.9):
        return I4, False
    tau = t - GLINT_T
    g = (1.0 - math.exp(-max(0.0, tau + 0.35) / 0.08)) * math.exp(-max(0.0, tau) / 0.28) if tau > -0.35 else 0.0
    g = max(0.02, 6.5 * g)
    c = house_M(t) @ np.array([0.0, 0.0, ROOF1 + 0.55, 1.0])
    cp = np.array(camera(t)['pos'])
    d = cp - c[:3]; d /= np.linalg.norm(d) + 1e-9
    yaw = math.atan2(d[0], -d[1]); pitch = math.atan2(d[2], math.hypot(d[0], d[1]))
    return T(*c[:3]) @ R('z', yaw) @ R('x', pitch) @ S(g, g, g), True


# ------------------------------------------------------------------------------------------- lights (fixed slots)
LSKY = (2.4, 2.6, 3.0)
LFILL = (1.9, 1.9, 1.9)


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


def tl_t(mats4):
    return float(mats4['_t'][0, 3])


# per station: (ceiling fill in that room or None, its strength, camera fill strength, under-platform fill strength)
FILL = {0: (None, 0, 0.45, 2.6), 4: (None, 0, 0.3, 1.2), 5: (None, 0, 1.2, 2.4), 6: (None, 0, 0.0, 1.4), 7: (None, 0, 0.0, 1.4),
        11: (None, 0, 0.0, 1.4), 14: (None, 0, 0.3, 2.0), 25: (None, 0, 0.0, 1.2),
        8: ('bed', 1.3, 0.45, 0), 12: ('living', 1.3, 0.45, 0), 16: ('bed', 1.8, 0.9, 0), 17: ('living', 1.8, 0.9, 0),
        18: ('study', 1.8, 0.9, 0), 19: ('living', 1.8, 0.9, 0), 20: ('kitchen', 1.8, 0.9, 0), 21: ('kitchen', 1.8, 0.9, 0),
        22: ('living', 1.5, 0.55, 0), 23: (None, 0, 0.0, 1.4), 24: (None, 0, 0.3, 1.8)}


def lights(mats4, vis):
    pv = 0.0 if BLENDER_RUN else 1.0
    t = tl_t(mats4)
    i = station(t) if not REST else min(len(ST) - 1, int(t))
    room, k_ceil, k_cam, k_under = FILL.get(i, (None, 0, 0.0, 0))
    Ls = []
    Ls.append(rect_light((-900.0, -900.0, 590.0), (0.0, 1800.0, 0.0), (1800.0, 0.0, 0.0), kk(LSKY, pv), always=1))     # 0 sky (preview)
    sd = sun_dir(t); a, e, col, ks = sun(t)
    Ls.append(spot_rect(tuple(sd * 300.0), tuple(-sd), 6.0, tuple(v * 2600.0 * ks * pv for v in col), 0.0))              # 1 sun (preview)
    th = theta(t) * D2R
    if room is not None:
        c = R('z', th) @ np.array([*pol(3.3, ROOMS[room], CEIL - 0.03), 1.0])
        Ls.append(facing(tuple(c[:3]), (0, 0, -1), 2.8, 2.2, kk(LFILL, k_ceil)))                                      # 2 room ceiling fill
    else:
        Ls.append(facing((0, 0, -50.0), (0, 0, -1), 1.0, 1.0, (0, 0, 0)))
    cam = camera(t)
    yw, pt = math.radians(cam['yaw']), math.radians(cam['pitch'])
    fwd = np.array([math.sin(yw) * math.cos(pt), math.cos(yw) * math.cos(pt), math.sin(pt)])
    cp = np.array(cam['pos']) - fwd * 0.6 + np.array([0, 0, 0.25])
    Ls.append(facing(tuple(cp), tuple(fwd), 2.4, 1.6, kk(LFILL, k_cam)))                                                # 3 camera fill
    if k_under > 0:                                                                                                      # 4 under the platform
        ca = math.atan2(cam['pos'][1], cam['pos'][0])
        c = np.array([5.55 * math.cos(ca), 5.55 * math.sin(ca), 0.78])
        Ls.append(facing(tuple(c), (math.cos(ca), math.sin(ca), -0.9), 2.6, 0.5, kk(LFILL, k_under)))
    else:
        Ls.append(facing((0, 0, -50.0), (0, 0, -1), 1.0, 1.0, (0, 0, 0)))
    for k, rc in enumerate(ROOMS.values()):                                                                     # 5-8 room glow
        c = R('z', th) @ np.array([*pol(3.0, rc, CEIL - 0.03), 1.0])
        c[2] += lift(t)
        Ls.append(facing(tuple(c[:3]), (0, 0, -1), 2.4, 1.8, kk(LFILL, 0.75 if room is None else 0.35)))
    return Ls


BLENDER = dict(
    exposure=-0.2,
    persistent=False,
    look='AgX - Medium High Contrast',
    separate=['sundisc', 'sunglow'],
    glass=[],
    translucent={'blind': 0.25},
    fill_lights=[2, 3, 4, 5, 6, 7, 8],
    bake_px={},
    shutter=0.25,
    mp_cuts=CUTS,
    geo_bevel=0.004,
    geo_bevel_skip=('bench', 'lawn', 'block', 'base', 'path', 'step', 'sf', 'meadow', 'fnd', 'rail', 'gear', 'pier', 'chev', 'house', 'glass',
                    'roof', 'glintc', 'sunhalo', 'bogies', 'wheel', 'motor', 'pinion', 'wm', 'tree', 'shrub', 'sundisc', 'skybox', '_t', 'book',
                    'blind', 'lrug', 'bed', 'duvet', 'sofa', 'lplant', 'splant', 'bvase', 'kfruit'),
    transparent_bounces=int(os.environ.get('RH_TB', '4')),
)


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
    """Key fn(t) per frame where it changes; the frame before each change is keyed too, so a jump stays a jump."""
    last, keyed = None, -1
    for f in range(nfr):
        v = round(float(fn(f / fps)), 4)
        if last is None or abs(v - last) > eps or f == nfr - 1:
            if last is not None and keyed < f - 1:
                sock.default_value = last
                sock.keyframe_insert('default_value', frame=f)
            sock.default_value = v
            sock.keyframe_insert('default_value', frame=f + 1)
            keyed = f
        last = v


def _glass_shader(m):
    nt, N, L = _nodes(m)
    N.clear()
    o = N.new('ShaderNodeOutputMaterial')
    tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (0.93, 0.96, 0.97, 1.0)
    gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.03
    fr = N.new('ShaderNodeFresnel'); fr.inputs['IOR'].default_value = 1.45
    mx = N.new('ShaderNodeMixShader')
    L.new(fr.outputs['Fac'], mx.inputs['Fac']); L.new(tr.outputs['BSDF'], mx.inputs[1]); L.new(gl.outputs['BSDF'], mx.inputs[2])
    L.new(mx.outputs['Shader'], o.inputs['Surface'])


def _glow_shader(m, col, fn, nfr, fps):
    """Emission whose strength is keyed by fn(t)."""
    nt, N, L = _nodes(m); N.clear()
    o = N.new('ShaderNodeOutputMaterial')
    em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*col, 1.0)
    _key_series(em.inputs['Strength'], fn, nfr, fps)
    L.new(em.outputs['Emission'], o.inputs['Surface'])


def _star_shader(m, fn, nfr, fps):
    """The glint: a soft round glow with four thin rays, transparent elsewhere; strength keyed by fn(t)."""
    nt, N, L = _nodes(m); N.clear()
    o = N.new('ShaderNodeOutputMaterial'); tr = N.new('ShaderNodeBsdfTransparent')
    em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (1.0, 0.99, 0.96, 1.0)
    _key_series(em.inputs['Strength'], fn, nfr, fps)
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ')
    L.new(tc.outputs['Object'], sep.inputs['Vector'])
    ax = N.new('ShaderNodeMath'); ax.operation = 'ABSOLUTE'; L.new(sep.outputs['X'], ax.inputs[0])
    az = N.new('ShaderNodeMath'); az.operation = 'ABSOLUTE'; L.new(sep.outputs['Z'], az.inputs[0])
    ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L.new(tc.outputs['Object'], ln.inputs[0])
    core = N.new('ShaderNodeMapRange'); core.inputs['From Min'].default_value = 0.0; core.inputs['From Max'].default_value = 0.22
    core.inputs['To Min'].default_value = 1.0; core.inputs['To Max'].default_value = 0.0
    L.new(ln.outputs['Value'], core.inputs['Value'])
    rays = []
    for a_, b_ in ((ax, az), (az, ax)):
        thin = N.new('ShaderNodeMapRange'); thin.inputs['From Min'].default_value = 0.0; thin.inputs['From Max'].default_value = 0.012
        thin.inputs['To Min'].default_value = 1.0; thin.inputs['To Max'].default_value = 0.0
        L.new(a_.outputs['Value'], thin.inputs['Value'])
        fade = N.new('ShaderNodeMapRange'); fade.inputs['From Min'].default_value = 0.0; fade.inputs['From Max'].default_value = 0.5
        fade.inputs['To Min'].default_value = 1.0; fade.inputs['To Max'].default_value = 0.0
        L.new(b_.outputs['Value'], fade.inputs['Value'])
        mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
        L.new(thin.outputs['Result'], mul.inputs[0]); L.new(fade.outputs['Result'], mul.inputs[1])
        rays.append(mul)
    mx1 = N.new('ShaderNodeMath'); mx1.operation = 'MAXIMUM'
    L.new(rays[0].outputs['Value'], mx1.inputs[0]); L.new(rays[1].outputs['Value'], mx1.inputs[1])
    pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.0
    L.new(core.outputs['Result'], pw.inputs[0])
    mx2 = N.new('ShaderNodeMath'); mx2.operation = 'MAXIMUM'
    L.new(mx1.outputs['Value'], mx2.inputs[0]); L.new(pw.outputs['Value'], mx2.inputs[1])
    mix = N.new('ShaderNodeMixShader')
    L.new(mx2.outputs['Value'], mix.inputs['Fac']); L.new(tr.outputs['BSDF'], mix.inputs[1]); L.new(em.outputs['Emission'], mix.inputs[2])
    L.new(mix.outputs['Shader'], o.inputs['Surface'])


def rail_glow(t):
    """The faint x-ray glow along the rail: on for the lift and the rail shots, faint in the final wide."""
    if REST:
        return 0.0
    if LIFT_UP[0] <= t < 9.87:
        return 2.2 * ramp(t, LIFT_UP[0], LIFT_UP[1])
    if t >= ST[-1][0]:
        return 1.2 * ramp(t, ST[-1][0], ST[-1][0] + 0.6)
    return 0.0


def glint_k(t):
    tau = t - GLINT_T
    if tau < -0.35 or tau > 0.9:
        return 0.0
    return 16.0 * (1.0 - math.exp(-(tau + 0.35) / 0.08)) * math.exp(-max(0.0, tau) / 0.32)


def world_hook(bpy, sc, world):
    """Blender only: HDRI sky with its baked sun removed, a keyed sun lamp through the day, glass, glows, exposure."""
    fps = sc.render.fps
    nfr = sc.frame_end
    if sc.camera is not None:
        sc.camera.data.clip_end = 2000.0
    if ph is not None:
        path = os.path.join(ph.ASSETS, 'hdri', f'{HDRI}_1k.hdr')
        if not os.path.exists(path):
            os.makedirs(os.path.dirname(path), exist_ok=True)
            url = ph._pick(ph.files(HDRI)['hdri'], '1k')['hdr']['url']
            ph._get(url, path)
        img = bpy.data.images.load(path)
        nt = world.node_tree
        bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
        env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = img
        # clamp the HDRI so its own sun disc drops out (the keyed sun lamp below lights the scene)
        sep = nt.nodes.new('ShaderNodeSeparateColor'); comb = nt.nodes.new('ShaderNodeCombineColor')
        nt.links.new(env.outputs['Color'], sep.inputs['Color'])
        for ch in range(3):
            mn = nt.nodes.new('ShaderNodeMath'); mn.operation = 'MINIMUM'; mn.inputs[1].default_value = float(os.environ.get('RH_CLAMP', '2.5'))
            nt.links.new(sep.outputs[ch], mn.inputs[0]); nt.links.new(mn.outputs[0], comb.inputs[ch])
        lp = nt.nodes.new('ShaderNodeLightPath')
        # camera rays: a bluer, slightly deeper sky, tinted soft pink-gold at sunrise and sunset (keyed)
        tint = nt.nodes.new('ShaderNodeMix'); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
        tint.inputs['Factor'].default_value = 1.0
        nt.links.new(comb.outputs['Color'], tint.inputs[6])
        rgb = nt.nodes.new('ShaderNodeCombineColor')
        vals = []
        for ch in range(3):
            v = nt.nodes.new('ShaderNodeValue'); _key_series(v.outputs[0], (lambda ch: lambda t: sky_tint(t)[ch])(ch), nfr, fps)
            nt.links.new(v.outputs[0], rgb.inputs[ch]); vals.append(v)
        nt.links.new(rgb.outputs['Color'], tint.inputs[7])
        wm_ = nt.nodes.new('ShaderNodeMix'); wm_.data_type = 'RGBA'; wm_.blend_type = 'MULTIPLY'
        wm_.inputs['Factor'].default_value = 1.0; wm_.inputs[7].default_value = (1.06, 1.0, 0.92, 1.0)
        nt.links.new(comb.outputs['Color'], wm_.inputs[6])
        dif = nt.nodes.new('ShaderNodeMix'); dif.data_type = 'RGBA'
        nt.links.new(lp.outputs['Is Diffuse Ray'], dif.inputs['Factor'])
        nt.links.new(comb.outputs['Color'], dif.inputs[6]); nt.links.new(wm_.outputs[2], dif.inputs[7])
        cam = nt.nodes.new('ShaderNodeMix'); cam.data_type = 'RGBA'
        nt.links.new(lp.outputs['Is Camera Ray'], cam.inputs['Factor'])
        nt.links.new(dif.outputs[2], cam.inputs[6]); nt.links.new(tint.outputs[2], cam.inputs[7])
        nt.links.new(cam.outputs[2], bg.inputs['Color'])
        bg.inputs['Strength'].default_value = float(os.environ.get('RH_HDRI', '1.3'))
    # the sun lamp: direction, colour and strength keyed per frame
    sd_ = bpy.data.lights.new('rh_sun', 'SUN')
    sd_.angle = math.radians(1.2)
    so = bpy.data.objects.new('rh_sun', sd_); sc.collection.objects.link(so)
    so.rotation_mode = 'QUATERNION'
    from mathutils import Vector
    k_sun = float(os.environ.get('RH_SUN', '4.2'))
    for f in range(nfr):
        t = f / fps
        d = sun_dir(t)
        so.rotation_quaternion = Vector((float(-d[0]), float(-d[1]), float(-d[2]))).to_track_quat('-Z', 'Y')
        so.keyframe_insert('rotation_quaternion', frame=f + 1)
        _, e, col, ks = sun(t)
        sd_.energy = k_sun * ks * min(1.0, 0.55 + e / 40.0)
        sd_.color = col
        sd_.keyframe_insert('energy', frame=f + 1); sd_.keyframe_insert('color', frame=f + 1)
    m = bpy.data.materials.get('glass')
    if m is not None:
        _glass_shader(m)
    m = bpy.data.materials.get('railglow')
    if m is not None:
        _glow_shader(m, (0.62, 0.80, 1.0), rail_glow, nfr, fps)
    m = bpy.data.materials.get('glint')
    if m is not None:
        _star_shader(m, glint_k, nfr, fps)
    m = bpy.data.materials.get('sunglow')
    if m is not None:
        _star_shader(m, lambda t: 2.2, nfr, fps)
    base = BLENDER['exposure']
    for f in range(nfr):
        t = f / fps
        sc.view_settings.exposure = base + exposure_extra(t)
        sc.keyframe_insert(data_path='view_settings.exposure', frame=f + 1)


def sky_tint(t):
    """Camera-ray sky multiplier: a clean blue by day, a soft low-saturation pink-gold at sunrise and sunset."""
    day = (0.78, 0.86, 1.0)
    warm = (1.0, 0.80, 0.74)
    a, e, col, ks = sun(t)
    w = c01((24.0 - e) / 16.0) if not REST else 0.0
    return tuple(d + (c - d) * w * 0.95 for d, c in zip(day, warm))


EXPO_ST = {0: 0.35, 5: 0.95, 7: 0.60, 8: 0.25, 9: 0.12, 11: 0.70, 12: 0.30, 13: 0.35, 16: 0.95, 17: 1.10, 18: 0.85, 19: 0.55, 20: 0.60,
           21: 0.65, 22: 0.35, 23: 0.45, 24: 0.40}   # tuned on look tests


def exposure_extra(t):
    return EXPO_ST.get(station(t), 0.0)


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(out, exist_ok=True)
    build()
    rk.write_scene(os.path.join(out, 'scene.bin'))
    timeline().export(DUR, camera, lights, out, subframes=int(os.environ.get('ROOM_SUB', '1')))
    json.dump(music_cfg(), open(os.path.join(out, 'music.json'), 'w'))
