"""Why Is There a Door Behind This Waterfall? (V18): a narrated explainer, 42.4 s, realism kit, outdoors + a whole hidden
room.

A bright back garden on a cut block. The block's east face (x = X_CUT) is a section: it cuts the pond (its water shows as a
turquoise slab), the pale rock wall at the end of the garden, the pump pocket and pipe slot (x-ray), the stone lip at
the top, the falling water sheet (its profile is the money shot), and later the den carved into the rock (a doll's
house view). The south face (y = 0), the west face and the north face are plain cut faces.
 1 Hook (teaser): the camera pushes through the falling water and the open door into the finished den (the woman reading
   on the window seat). Rewind to the plain rock wall.
 2 Stepping stones, lily pads and ferns pop in.  3 X-ray pocket: the pump switches on, water climbs the hidden pipe.
 4 A ghost sheet hugs the rock and fails; the sharp lip slides out; the water leaps forward in slow motion (side section).
 5 The dry gap behind the curtain is traced; chevrons glide through it.  6 The ledge builds stone by stone; the doorway
   opens in the rock; the woman walks behind the falls (a hand on the rock) and opens the door.
 7 The section face is carved away: the den shell, the membrane (x-ray), the drain, the plaster.  8-9 Packed storage.
 10 Payoff: she reads on the window seat, ripple light from the falls.  11 Final wide.

Units: metres. x = east, y = north, z = up, lawn at z = 0.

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
KIT = os.environ.get('NOKIT') != '1'
BLENDER_RUN = 'bpy' in sys.modules

FPS = 25
DUR = 42.4 if not REST else 40.0
BPM = 120.0
CAPTIONS = []                                    # no on-screen text
I4 = np.eye(4)

# ------------------------------------------------------------------------------------------- the site
X_CUT = 2.0                                      # the east section plane
BX0, BY0, BY1, BZ = -6.0, 0.0, 14.0, -2.4        # block west edge, south edge, north edge, bottom
TOPSOIL, CLAY = -0.30, -1.20                     # soil layer bottoms (sand below)
RF, RT = 9.0, 3.95                               # rock front (y) and top (z)
PCX, PCY, PA, PB = -0.15, 7.0, 2.6, 1.25         # the pond (an ellipse)
WZ = -0.08                                       # water level
LEDGE_Y = (8.28, 8.96)                           # the ledge path behind the falls
LX0 = -2.05                                      # west end of the lip and the trough
LY, LZ0, LZ1 = 8.45, 3.40, 3.56                  # lip front edge (y), bottom and top at the rock
TR_Y1, TR_Z = 9.60, 3.45                         # trough back (y) and floor (z)
CX0 = -1.95                                      # west edge of the water sheet (east edge = the section)
V0 = 1.50                                        # the sheet's forward speed over the lip (m/s)
G = 9.81
# the den (plaster interior), its membrane (outside it) and openings
DX0, DY0, DY1, DZ0, DZ1, RC = -2.50, 9.60, 13.10, 0.30, 2.90, 0.40
MEM = 0.03
DOOR = (0.50, 1.30, DZ0, 2.35)
WIN = (-1.55, -0.35, 1.05, 1.95)
# the pump pocket, the inlet slot and the riser slot (open on the section face)
PK = (1.20, 7.00, -1.40, 9.55, -0.80)            # x back, y0, z0, y1, z1
SLOT = (1.58, 9.10, 9.50)                        # x back, y0, y1 (from the pocket top to the trough floor)
INL = (1.62, 7.20, 7.40)                         # the inlet slot (pocket top up to the basin)
PIPE_X, PIPE_Y, PIPE_R = 1.80, 9.30, 0.085
INL_Y = 7.30
HDRI = 'kloofendal_48d_partly_cloudy_puresky'
SUN_AZ, SUN_EL = 150.0, 52.0
_sd = np.array([math.sin(math.radians(SUN_AZ)) * math.cos(math.radians(SUN_EL)),
                math.cos(math.radians(SUN_AZ)) * math.cos(math.radians(SUN_EL)), math.sin(math.radians(SUN_EL))])
SUN_DIR = -_sd


# ------------------------------------------------------------------------------------------- smooth noise
_RNG = np.random.default_rng(18)
_WAVES = [(_RNG.uniform(0, 2 * math.pi), _RNG.uniform(0, 2 * math.pi), f, a)
          for f, a in ((0.9, 0.45), (1.7, 0.30), (3.1, 0.18), (5.3, 0.10), (8.9, 0.06))]


def noise2(u, v, seed=0):
    """Smooth value in about -1..1 from a sum of rotated sines."""
    u = np.asarray(u, float); v = np.asarray(v, float)
    out = np.zeros(np.broadcast(u, v).shape)
    for k, (th, ph_, f, a) in enumerate(_WAVES):
        th2 = th + 1.3 * seed + 0.7 * k
        out = out + a * np.sin(f * (u * math.cos(th2) + v * math.sin(th2)) + ph_ + 2.1 * seed)
    return out / 0.75


def _sstep(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _rect_dist(x, z, r):
    x0, x1, z0, z1 = r
    dx = np.maximum(np.maximum(x0 - x, x - x1), 0); dz = np.maximum(np.maximum(z0 - z, z - z1), 0)
    return np.hypot(dx, dz)


def front_w(x, z):
    """How much the rock front may wander (0 = flat at y = RF): flat round the openings, the lip band and the section."""
    w = np.ones(np.broadcast(np.asarray(x, float), np.asarray(z, float)).shape)
    for r in ((DOOR[0], DOOR[1], DOOR[2], DOOR[3]), (WIN[0], WIN[1], WIN[2], WIN[3])):
        w = w * _sstep(0.06, 0.40, _rect_dist(x, z, r))
    w = w * (1 - _sstep(1.05, 1.45, x))                                   # flat at the section
    inlip = (np.asarray(x) > LX0 - 0.25)
    w = w * np.where(inlip, 1 - _sstep(2.85, 3.25, z), 1.0)              # flat under the lip
    w = w * (1 - _sstep(RT - 0.45, RT - 0.10, z))                          # flat at the top edge (meets the top face)
    w = w * _sstep(0.02, 0.30, z)                                          # flat at the foot (meets the ground)
    return w


def y_front(x, z):
    return RF + front_w(x, z) * (0.12 + 0.11 * noise2(np.asarray(x) * 0.9, np.asarray(z) * 0.9, 1))


def z_top(x, y):
    return RT + 0.07 * noise2(np.asarray(x) * 0.7, np.asarray(y) * 0.7, 2)


def z_basin(x, y):
    """The pond basin (z) at (x, y); 0 outside the pond."""
    r2 = ((np.asarray(x) - PCX) / PA) ** 2 + ((np.asarray(y) - PCY) / PB) ** 2
    inside = r2 < 1.0
    d = -0.02 - 0.75 * np.sqrt(np.clip(1 - r2, 0, 1))
    z = np.where(inside, d, 0.0)
    rim = (r2 >= 1.0) & (r2 < 1.06)                                       # a soft rim into the lawn
    return np.where(rim, -0.02 * (1 - (r2 - 1.0) / 0.06), z)


def den_inside(y, z, off=0.0):
    """Inside the den's cross-section (the plaster profile grown by off)."""
    y = np.asarray(y, float); z = np.asarray(z, float)
    y0, y1, z0, z1, r = DY0 - off, DY1 + off, DZ0 - off, DZ1 + off, RC + off
    ins = (y > y0) & (y < y1) & (z > z0) & (z < z1)
    cy = np.clip(y, y0 + r, y1 - r); cz = np.minimum(z, z1 - r)
    corner = (z > z1 - r) & ((y < y0 + r) | (y > y1 - r))
    return ins & ~(corner & (np.hypot(y - cy, z - cz) > r))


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


def orient_by(P, N, want):
    """Flip triangles so each faces `want` (a vector or an (n, 3) array); normals follow."""
    P = P.copy(); N = N.copy()
    w = np.broadcast_to(np.asarray(want, float), (len(P), 3))
    fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    flip = (fn * w).sum(1) < 0
    P[flip] = P[flip][:, [0, 2, 1]]; N[flip] = N[flip][:, [0, 2, 1]]
    s = np.sign((N * w[:, None, :]).sum(2, keepdims=True)); s[s == 0] = 1
    N = N * s
    keep = np.linalg.norm(fn, axis=1) > 1e-12
    return P[keep], N[keep]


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


def bx(inst, x0, y0, z0, x1, y1, z1, m):
    add(inst, box(min(x0, x1), min(y0, y1), min(z0, z1), max(x0, x1), max(y0, y1), max(z0, z1)), m)


def card(inst, m):
    add(inst, (np.array([[[-0.5, 0, -0.5], [0.5, 0, -0.5], [0.5, 0, 0.5]], [[-0.5, 0, -0.5], [0.5, 0, 0.5], [-0.5, 0, 0.5]]]),
               np.array([[[0, -1.0, 0]] * 3] * 2)), m)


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


def plane_strips(axis_val, normal, u_rng, v_rng, du, dv, matfn, inst_of, axis='x'):
    """A flat face in the plane x = axis_val (axis 'x': u = y, v = z) or y = axis_val (axis 'y': u = x, v = z), built from
    horizontal strips. matfn(u_array, v) -> array of material names (or '' for empty); inst_of(material) -> piece name."""
    us = np.arange(u_rng[0], u_rng[1] + du * 0.5, du)
    vs = np.arange(v_rng[0], v_rng[1] + dv * 0.5, dv)
    acc = {}
    for k in range(len(vs) - 1):
        v0, v1 = vs[k], vs[k + 1]
        vm = 0.5 * (v0 + v1)
        um = 0.5 * (us[:-1] + us[1:])
        ms = matfn(um, vm)
        i = 0
        n = len(um)
        while i < n:
            m = ms[i]
            j = i
            while j + 1 < n and ms[j + 1] == m:
                j += 1
            if m:
                a, b = us[i], us[j + 1]
                acc.setdefault(m, []).append((a, b, v0, v1))
            i = j + 1
    for m, rects in acc.items():
        P = []
        for (a, b, v0, v1) in rects:
            if axis == 'x':
                p = [(axis_val, a, v0), (axis_val, b, v0), (axis_val, b, v1), (axis_val, a, v1)]
            else:
                p = [(a, axis_val, v0), (b, axis_val, v0), (b, axis_val, v1), (a, axis_val, v1)]
            P += [[p[0], p[1], p[2]], [p[0], p[2], p[3]]]
        P = np.array(P, float)
        add(inst_of(m), orient_by(P, np.zeros_like(P), normal), m)


def soil_of(z):
    return 'topsoil' if z > TOPSOIL else ('clay' if z > CLAY else 'sand')


def rot_into(src, dst, M):
    """Move every part of the staging piece src into piece dst, transformed by M."""
    if src not in rk.INST:
        return
    for (P, N, mi) in rk.INST.pop(src):
        rk.ORDER.remove(src) if src in rk.ORDER else None
        name = next(n for n, i in rk.MATIDX.items() if i == mi)
        add(dst, xform((P.astype(float), N.astype(float)), M), name)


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
BOOK_PAL = [(150, 172, 150), (120, 150, 184), (238, 208, 120), (244, 242, 236), (196, 178, 150), (176, 198, 220), (214, 220, 206),
            (230, 128, 108), (90, 120, 160), (200, 214, 196)]


def calm(i):
    """(palette, seed offset): coral for at most one in five."""
    k = (i * 7 + 3) % 5
    k = 4 if (i % 5 == 2) else (k if k != 4 else (i % 4))
    return CALM[k], 1000 * (k + 1)


def materials():
    mat('grass', tex=3, col=srgb(112, 172, 82), p=(0.10,))
    mat('gravel', tex=3, col=srgb(222, 218, 208), p=(0.16,))
    mat('basin', tex=3, col=srgb(196, 206, 200), p=(0.12,))
    mat('topsoil', tex=3, col=srgb(176, 156, 130), p=(0.06,))
    mat('clay', tex=3, col=srgb(218, 204, 180), p=(0.05,))
    mat('sand', tex=3, col=srgb(228, 218, 196), p=(0.05,))
    mat('base', col=srgb(206, 208, 202), rough=0.9)
    mat('rock', tex=3, col=srgb(218, 214, 206), p=(0.10,), rough=0.85)
    mat('rock_cut', tex=3, col=srgb(224, 224, 220), p=(0.07,), rough=0.85)
    mat('rock_top', tex=3, col=srgb(208, 210, 204), p=(0.10,), rough=0.9)
    mat('lipstone', tex=11, col=srgb(236, 236, 234), col2=srgb(196, 198, 204), p=(0.6, 0.02, 3.0, 0.4), rough=0.35, f0=0.04, glossy=True)
    mat('stone', tex=3, col=srgb(226, 224, 218), p=(0.08,), rough=0.8)
    mat('moss', tex=3, col=srgb(92, 140, 70), p=(0.2,), rough=0.95)
    mat('pocket', col=srgb(226, 230, 232), rough=0.8)
    mat('outline', col=srgb(170, 215, 250), rough=0.4, emis=(0.55, 1.05, 1.9))
    mat('pump', col=srgb(*DUSTY), rough=0.35, f0=0.05, glossy=True)
    mat('pump_glow', col=srgb(150, 190, 230), rough=0.3, emis=(0.5, 0.9, 1.7))
    mat('steel', col=srgb(196, 200, 204), rough=0.3, f0=0.3, glossy=True)
    mat('pipe', col=srgb(236, 238, 240), rough=0.35, f0=0.05, glossy=True)
    mat('pipe_glass', col=srgb(210, 226, 234), rough=0.05, f0=0.06, glossy=True)
    mat('flow', col=srgb(90, 175, 245), rough=0.2, emis=(0.3, 1.6, 5.5))
    mat('bead', col=srgb(120, 190, 255), rough=0.15, f0=0.05, glossy=True, emis=(0.35, 1.0, 2.6))
    mat('fall', col=srgb(236, 246, 248), rough=0.2)
    mat('fall2', col=srgb(236, 246, 248), rough=0.2)
    mat('fall_cut', col=srgb(150, 214, 226), rough=0.2)
    mat('ghost', col=srgb(240, 176, 160), rough=0.3)
    mat('pond', col=srgb(120, 196, 204), rough=0.05, f0=0.04, glossy=True)
    mat('water_cut', col=srgb(140, 208, 220), rough=0.25)
    mat('spray', col=srgb(246, 250, 252), rough=1.0)
    mat('lily', col=srgb(84, 142, 72), rough=0.6)
    mat('lily_f', col=srgb(248, 246, 244), rough=0.6)
    mat('leaf', col=srgb(64, 114, 50), rough=0.7)
    mat('plaster', tex=3, col=srgb(246, 246, 244), p=(0.03,), rough=0.8)
    mat('membrane', col=srgb(150, 198, 236), rough=0.35, f0=0.05, glossy=True, emis=(0.03, 0.07, 0.14))
    mat('drain', col=srgb(170, 176, 182), rough=0.4, f0=0.2, glossy=True)
    mat('drain_glow', col=srgb(120, 190, 255), rough=0.2, emis=(0.5, 1.5, 3.6))
    rk.wood_mats('oak', srgb(222, 196, 160))
    mat('oakfloor', tex=1, col=srgb(222, 196, 160), col2=srgb(206, 178, 140), p=(0.16, 1.4), rough=0.6)
    mat('door', col=srgb(*DUSTY), rough=0.5)
    mat('brass', col=srgb(214, 190, 140), rough=0.3, f0=0.5, metal=1)
    mat('glass', col=srgb(206, 222, 230), rough=0.05, f0=0.06, glossy=True)
    mat('cushion', col=srgb(*DUSTY), rough=0.9)
    mat('pillow_b', col=srgb(*DUSTY), rough=0.9)
    mat('pillow_y', col=srgb(*BUTTER), rough=0.9)
    mat('pillow_w', col=srgb(*WHITE), rough=0.9)
    mat('rug', tex=7, col=srgb(*SAGE), col2=srgb(242, 240, 234), p=(0, 0.16), rough=0.95)
    mat('lamp_w', col=srgb(244, 244, 242), rough=0.4)
    mat('bulb', col=srgb(255, 248, 236), emis=(4.0, 3.8, 3.4))
    mat('ceil_light', col=srgb(252, 252, 250), emis=(2.2, 2.2, 2.15))
    mat('caustic', col=srgb(230, 246, 255), rough=1.0)
    mat('book_c', col=srgb(*CORAL), rough=0.6)
    mat('book_pg', col=srgb(244, 240, 228), rough=0.8)
    mat('mug', col=srgb(244, 244, 242), rough=0.3, f0=0.04, glossy=True)
    mat('fence', col=srgb(244, 244, 242), rough=0.6)
    mat('house_w', col=srgb(244, 244, 242), rough=0.7)
    mat('trim', col=srgb(70, 74, 80), rough=0.5)
    mat('hill', col=srgb(140, 168, 128), rough=0.95)
    mat('hill2', col=srgb(158, 182, 146), rough=0.95)
    mat('treeblob', col=srgb(82, 128, 70), rough=0.9)
    mat('chev', col=srgb(200, 235, 255), rough=0.4, emis=(1.0, 1.5, 2.0))
    mat('gapglow', col=srgb(200, 232, 255), rough=1.0)
    mat('sky', col=(0, 0, 0), emis=(0.78, 0.86, 0.98))


def kit_looks():
    if ph is None or not KIT:
        return
    ph.texture('grass', 'grass_ground', tile=2.2, tint=srgb(122, 182, 88), tint_amount=0.62, detail=0.75, rough=0.95)
    ph.texture('topsoil', 'brown_mud_dry', tile=1.4, tint=srgb(198, 176, 146), tint_amount=0.9, detail=0.35, rough=0.95)
    ph.texture('clay', 'excavated_soil_wall', tile=2.4, tint=srgb(224, 208, 176), tint_amount=0.92, detail=0.22, rough=0.95)
    ph.texture('sand', 'excavated_soil_wall', tile=1.8, tint=srgb(234, 222, 196), tint_amount=0.92, detail=0.2, rough=0.95)
    ph.texture('gravel', 'sandy_gravel', tile=1.1, tint=srgb(226, 222, 212), tint_amount=0.88, detail=0.6)
    ph.texture('basin', 'river_small_rocks', tile=1.2, tint=srgb(206, 214, 208), tint_amount=0.85, detail=0.5)
    ph.texture('rock', 'rock_face', tile=2.0, tint=srgb(216, 216, 215), tint_amount=1.0, detail=0.55, rough=0.9, normal=1.7)
    ph.texture('rock_top', 'rock_face', tile=2.0, tint=srgb(214, 214, 212), tint_amount=1.0, detail=0.5, rough=0.92)
    ph.texture('rock_cut', 'rock_face', tile=3.0, tint=srgb(230, 230, 228), tint_amount=1.0, detail=0.30, rough=0.9, normal=0.6)
    ph.texture('stone', 'rock_boulder_dry', tile=0.9, tint=srgb(228, 226, 220), tint_amount=0.85, detail=0.5, rough=0.85)
    ph.texture('lipstone', 'marble_01', tile=0.9, tint=srgb(236, 236, 234), tint_amount=0.6, rough=0.4, detail=0.6)
    ph.texture('moss', 'forest_ground_04', tile=0.8, tint=srgb(96, 146, 72), tint_amount=0.8, detail=0.6)
    ph.texture('plaster', 'white_plaster_02', tile=1.6, tint=srgb(246, 246, 244), tint_amount=0.95, detail=0.18, normal=0.4)
    ph.texture('pocket', 'white_plaster_02', tile=1.2, tint=srgb(226, 230, 232), tint_amount=0.95, detail=0.3)
    ph.texture('house_w', 'white_plaster_02', tile=2.0, tint=srgb(244, 244, 242), tint_amount=0.95, detail=0.18)
    ph.texture('oakfloor', 'laminate_floor_02', rot=0, tint=srgb(226, 204, 172), tint_amount=0.75, rough=0.85)
    oak = srgb(226, 202, 166)
    for i, ax in enumerate('xyz'):
        ph.texture(f'oak_{ax}', 'oak_veneer_01', tile=0.9, tint=oak, tint_amount=0.85, grain=i, rough=0.8, normal=0.6)
    ph.texture('cushion', 'rough_linen', tile=0.3, tint=srgb(*DUSTY), tint_amount=0.9, detail=0.5)
    for m, c in (('pillow_b', DUSTY), ('pillow_y', BUTTER), ('pillow_w', WHITE)):
        ph.texture(m, 'cotton_jersey', tile=0.25, tint=srgb(*c), tint_amount=0.9, detail=0.5)
        ph.shade(m, sheen=0.25)
    ph.shade('cushion', sheen=0.25)


# ------------------------------------------------------------------------------------------- the garden ground
def build_ground():
    """One heightfield for the lawn, the pond basin and the gravel strip under the falls (x BX0..X_CUT, y 0..RF)."""
    xs = np.linspace(BX0, X_CUT, 201)
    ys = np.linspace(BY0, RF + 0.08, 231)
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    Z = z_basin(X, Y)
    V = np.stack([X, Y, Z], -1)
    P, N = gtri(V)
    P, N = orient_by(P, N, (0, 0, 1))
    c = P.mean(1)
    r2 = ((c[:, 0] - PCX) / PA) ** 2 + ((c[:, 1] - PCY) / PB) ** 2
    basin = r2 < 1.02
    grav = (~basin) & (c[:, 1] > LEDGE_Y[0] - 0.08)
    lawn = ~basin & ~grav
    for sel, m in ((lawn, 'grass'), (grav, 'gravel'), (basin, 'basin')):
        add('ground', (P[sel], N[sel]), m)
    # the ground under the rock (hidden, closes the block) and a pale base round the block
    add('ground', quad((BX0, RF, 0.0), (X_CUT, RF, 0.0), (X_CUT, BY1, 0.0), (BX0, BY1, 0.0), (0, 0, 1)), 'gravel')
    add('base', quad((-90, -90, BZ - 0.02), (90, -90, BZ - 0.02), (90, 90, BZ - 0.02), (-90, 90, BZ - 0.02), (0, 0, 1)), 'base')


def build_pond():
    """The water surface (ellipse clipped at the section) and lily pads."""
    n = 64
    th = np.linspace(0, 2 * math.pi, n + 1)[:-1]
    rr = np.linspace(0.0, 0.995, 14)
    V = np.zeros((len(rr), n + 1, 3))
    for i, r in enumerate(rr):
        for j in range(n + 1):
            a = th[j % n]
            x = PCX + PA * r * math.cos(a); y = PCY + PB * r * math.sin(a)
            V[i, j] = (min(x, X_CUT), y, WZ)
    P, N = gtri(V)
    P, N = orient_by(P, N, (0, 0, 1))
    N[:] = (0, 0, 1)
    add('pond', (P, N), 'pond')


LILIES = [(-1.6, 6.55, 0.0), (-1.15, 6.25, 40.0), (-0.55, 6.05, 110.0), (0.9, 6.15, 200.0), (1.35, 6.5, 300.0), (-1.9, 7.15, 250.0)]


def build_lilies():
    for k, (x, y, a) in enumerate(LILIES):
        nm = f'lily{k}'
        r = 0.16 + 0.03 * (k % 3)
        pts = [(0.0, WZ + 0.004)]
        P, N = lathe([(0.0, WZ + 0.006), (r, WZ + 0.004), (r, WZ + 0.001), (0.0, WZ + 0.001)], n=20, c=(x, y), a0=math.radians(a + 25), a1=math.radians(a + 360))
        add(nm, (P, N), 'lily')
        if k % 2 == 0:
            add(nm, ellipsoid((x + 0.03, y + 0.02, WZ + 0.035), (0.045, 0.045, 0.03), 8), 'lily_f')


STEPS = [(-2.9, 0.7), (-2.55, 1.55), (-2.85, 2.45), (-2.5, 3.35), (-2.85, 4.25), (-3.25, 5.1), (-3.45, 6.0), (-3.55, 6.95), (-3.6, 7.85)]


def build_steps(rng):
    for k, (x, y) in enumerate(STEPS):
        add(f'step{k}', rbox((x, y, 0.012), (0.62 + 0.06 * (k % 2), 0.46, 0.05), 0.02), 'stone')


COPING = []


def build_coping(rng):
    """Pale stones round the pond rim (not on the north side, where the ledge runs)."""
    n = 30
    for k in range(n):
        a = 2 * math.pi * k / n
        x = PCX + (PA + 0.10) * math.cos(a); y = PCY + (PB + 0.10) * math.sin(a)
        if y > PCY + 0.55 or x > X_CUT - 0.18:
            continue
        w = 0.42 + 0.08 * rng.uniform(); d = 0.30 + 0.05 * rng.uniform()
        M = T(x, y, 0.0) @ R('z', a + math.pi / 2 + rng.uniform(-0.1, 0.1))
        add('coping', xform(rbox((0, 0, 0.04), (w, d, 0.10), 0.03), M), 'stone')
        COPING.append((x, y))


# ------------------------------------------------------------------------------------------- the rock
FX = None


def _xs_front():
    xs = list(np.arange(BX0, X_CUT + 1e-6, 0.10))
    for v in (DOOR[0], DOOR[1], WIN[0], WIN[1], LX0):
        xs.append(v)
    xs = np.array(sorted(set(round(v, 4) for v in xs)))
    return xs


def build_rock():
    """Front face (with the door and window holes in 'rfront_o'; solid in 'rfront_s'), top, west, north and the trough."""
    xs = _xs_front()
    zs_o = sorted(set([round(v, 4) for v in np.arange(0.0, RT + 0.3, 0.10)] + [DOOR[3], WIN[2], WIN[3], LZ0]))
    for variant in ('s', 'o'):
        Vs, Ps, Ns = [], [], []
        quads = []
        for i in range(len(xs) - 1):
            xa, xb = xs[i], xs[i + 1]
            xm = 0.5 * (xa + xb)
            inlip = xm > LX0
            for k in range(len(zs_o) - 1):
                za, zb = zs_o[k], zs_o[k + 1]
                zm = 0.5 * (za + zb)
                ztop_a = LZ0 if inlip else float(z_top(xa, RF))
                ztop_b = LZ0 if inlip else float(z_top(xb, RF))
                if za >= max(ztop_a, ztop_b) - 1e-6:
                    continue
                if variant == 'o':
                    if DOOR[0] <= xm <= DOOR[1] and DOOR[2] <= zm <= DOOR[3]:
                        continue
                    if WIN[0] <= xm <= WIN[1] and WIN[2] <= zm <= WIN[3]:
                        continue
                zb_a, zb_b = min(zb, ztop_a), min(zb, ztop_b)
                quads.append(((xa, za), (xb, za), (xb, zb_b), (xa, zb_a)))
        P = []
        for qd in quads:
            pts = [(x, float(y_front(x, z)), z) for (x, z) in qd]
            P += [[pts[0], pts[1], pts[2]], [pts[0], pts[2], pts[3]]]
        P = np.array(P, float)
        P, N = orient_by(P, np.zeros_like(P), (0, -1, 0))
        # smooth normals from the analytic face
        c = P.reshape(-1, 3)
        e = 0.01
        dyx = (y_front(c[:, 0] + e, c[:, 2]) - y_front(c[:, 0] - e, c[:, 2])) / (2 * e)
        dyz = (y_front(c[:, 0], c[:, 2] + e) - y_front(c[:, 0], c[:, 2] - e)) / (2 * e)
        Nn = np.stack([dyx, -np.ones_like(dyx), dyz], 1); Nn /= np.linalg.norm(Nn, axis=1, keepdims=True)
        add(f'rfront_{variant}', (P, Nn.reshape(-1, 3, 3)), 'rock')
    # the top face: x columns, y rows from the front edge to the back; the trough cells are left out
    ys_b = np.concatenate([[0.0], np.linspace(0.0, 1.0, 26)[1:]])
    quads = []
    for i in range(len(xs) - 1):
        xa, xb = xs[i], xs[i + 1]
        xm = 0.5 * (xa + xb)
        inlip = xm > LX0
        rows_a = [RF] + ([TR_Y1] if inlip else []) + list(np.arange(RF + 0.25, BY1 + 1e-6, 0.25))
        rows = sorted(set(round(v, 4) for v in rows_a if v <= BY1 + 1e-6))
        if rows[-1] < BY1:
            rows.append(BY1)
        for k in range(len(rows) - 1):
            ya, yb = rows[k], rows[k + 1]
            if inlip and yb <= TR_Y1 + 1e-6:
                continue
            quads.append((xa, xb, ya, yb))
    P = []
    for (xa, xb, ya, yb) in quads:
        pts = [(xa, ya), (xb, ya), (xb, yb), (xa, yb)]
        p3 = [(x, y, float(z_top(x, y))) for (x, y) in pts]
        P += [[p3[0], p3[1], p3[2]], [p3[0], p3[2], p3[3]]]
    P = np.array(P, float)
    P, N = orient_by(P, np.zeros_like(P), (0, 0, 1))
    add('rtop', (P, np.tile(np.array([0, 0, 1.0]), (len(P), 3, 1))), 'rock_top')
    # the trough: floor, back wall, west wall (the slot opening in the floor left open)
    for (x0, x1, y0, y1) in rect_minus((LX0, X_CUT, RF, TR_Y1), (SLOT[0], X_CUT + 0.1, SLOT[1], SLOT[2])):
        add('trough', quad((x0, y0, TR_Z), (x1, y0, TR_Z), (x1, y1, TR_Z), (x0, y1, TR_Z), (0, 0, 1)), 'rock')
    xb_ = _xs_front(); xb_ = xb_[xb_ >= LX0 - 1e-6]
    P = []
    for xa, xb in zip(xb_, xb_[1:]):
        za, zb = float(z_top(xa, TR_Y1)), float(z_top(xb, TR_Y1))
        P += [[(xa, TR_Y1, TR_Z), (xb, TR_Y1, TR_Z), (xb, TR_Y1, zb)], [(xa, TR_Y1, TR_Z), (xb, TR_Y1, zb), (xa, TR_Y1, za)]]
    P = np.array(P, float)
    add('trough', orient_by(P, np.zeros_like(P), (0, -1, 0)), 'rock')
    yy = np.linspace(RF, TR_Y1, 7)
    P = []
    for ya, yb in zip(yy, yy[1:]):
        za, zb = float(z_top(LX0, ya)), float(z_top(LX0, yb))
        P += [[(LX0, ya, TR_Z), (LX0, yb, TR_Z), (LX0, yb, zb)], [(LX0, ya, TR_Z), (LX0, yb, zb), (LX0, ya, za)]]
    P = np.array(P, float)
    add('trough', orient_by(P, np.zeros_like(P), (1, 0, 0)), 'rock')
    # the lip: a wedge of smooth stone, sharp at its front edge
    for (inst, y_tip) in (('lip', LY),):
        a, b = (RF + 0.002, LZ0), (y_tip, LZ1 - 0.035)
        prof = [(RF + 0.002, LZ0), (y_tip, LZ1 - 0.035), (y_tip, LZ1), (RF + 0.002, LZ1)]
        for x0_, x1_ in ((LX0, X_CUT),):
            P = []
            for (pa, pb) in zip(prof, prof[1:] + prof[:1]):
                P += [[(x0_, *pa), (x1_, *pa), (x1_, *pb)], [(x0_, *pa), (x1_, *pb), (x0_, *pb)]]
            P = np.array(P, float)
            cy, cz = np.mean([p[0] for p in prof]), np.mean([p[1] for p in prof])
            ctr = P.mean(1)
            want = np.stack([np.zeros(len(P)), ctr[:, 1] - cy, ctr[:, 2] - cz], 1)
            add(inst, orient_by(P, np.zeros_like(P), want), 'lipstone')
            for x_, nx in ((x0_, -1.0), (x1_, 1.0)):
                Pc = np.array([[(x_, *prof[0]), (x_, *prof[1]), (x_, *prof[2])], [(x_, *prof[0]), (x_, *prof[2]), (x_, *prof[3])]], float)
                add(inst, orient_by(Pc, np.zeros_like(Pc), (nx, 0, 0)), 'lipstone')
    # west and north cut faces
    def wmat(u, v):
        out = np.full(len(u), '', dtype=object)
        top = z_top(BX0, u)
        fr = y_front(BX0, v)
        rock = (u >= fr) & (v < top) & (v >= 0)
        out[rock] = 'rock_cut'
        return out
    plane_strips(BX0, (-1, 0, 0), (RF - 0.05, BY1), (0.0, RT + 0.2), 0.02, 0.02, wmat, lambda m: 'rside', 'x')
    def nmat(u, v):
        out = np.full(len(u), '', dtype=object)
        out[(v < z_top(u, BY1)) & (v >= 0)] = 'rock_cut'
        return out
    plane_strips(BY1, (0, 1, 0), (BX0, X_CUT), (0.0, RT + 0.2), 0.02, 0.02, nmat, lambda m: 'rside', 'y')


def sec_rock_mat(u, v):
    """Materials of the rock part of the east section (x = X_CUT) at height v for y values u (the den and slot left out)."""
    out = np.full(len(u), '', dtype=object)
    if v < 0:
        return out
    top = z_top(X_CUT, u)
    rock = (u >= RF) & (v < top)
    rock &= ~((u > RF - 1e-6) & (u < TR_Y1) & (v > TR_Z))                  # the trough
    rock &= ~((u > SLOT[1]) & (u < SLOT[2]) & (v < TR_Z))                   # the pipe slot
    rock &= ~den_inside(u, v, MEM)
    out[rock] = 'rock_cut'
    return out


def pocket_in(u, v):
    u = np.asarray(u)
    x0, y0, z0, y1, z1 = PK
    a = (u > y0) & (u < y1) & (v > z0) & (v < z1)
    b = (u > SLOT[1]) & (u < SLOT[2]) & (v >= z1) & (v < TR_Z)
    zb = z_basin(X_CUT - 0.2, INL_Y)
    c = (u > INL[1]) & (u < INL[2]) & (v >= z1) & (v < zb)
    return a | b | c


def build_section():
    """The east cut face: soil layers, the pond water slab, the rock, the pocket cover, the den plug and its rim."""
    def soil(u, v):
        out = np.full(len(u), '', dtype=object)
        if v >= 0:
            return out
        zb = z_basin(X_CUT, u)
        s = (v < zb) & ~pocket_in(u, v)
        out[s] = soil_of(v)
        w = (v >= zb) & (v <= WZ)
        out[w] = 'water_cut'
        return out
    plane_strips(X_CUT, (1, 0, 0), (BY0, BY1), (BZ, 0.0), 0.01, 0.01, soil,
                 lambda m: 'wcut' if m == 'water_cut' else 'scut', 'x')
    plane_strips(X_CUT, (1, 0, 0), (RF - 0.02, BY1), (0.0, RT + 0.2), 0.005, 0.01, sec_rock_mat, lambda m: 'rcut', 'x')

    def cover(u, v):
        out = np.full(len(u), '', dtype=object)
        p = pocket_in(u, v)
        out[p] = soil_of(v) if v < 0 else 'rock_cut'
        return out
    plane_strips(X_CUT + 0.004, (1, 0, 0), (6.9, 9.7), (PK[2] - 0.02, TR_Z + 0.02), 0.005, 0.01, cover, lambda m: 'pcov', 'x')

    def plug(u, v):
        out = np.full(len(u), '', dtype=object)
        out[den_inside(u, v, MEM)] = 'rock_cut'
        return out
    plane_strips(X_CUT, (1, 0, 0), (DY0 - 0.1, DY1 + 0.1), (DZ0 - 0.1, DZ1 + 0.1), 0.005, 0.005, plug, lambda m: 'plug', 'x')

    def rim(u, v):
        out = np.full(len(u), '', dtype=object)
        out[den_inside(u, v, MEM) & ~den_inside(u, v, 0.0)] = 'membrane'
        return out
    plane_strips(X_CUT, (1, 0, 0), (DY0 - 0.1, DY1 + 0.1), (DZ0 - 0.1, DZ1 + 0.1), 0.0025, 0.0025, rim, lambda m: 'drim', 'x')
    # the soil cut faces on the south and west sides of the block
    def south(u, v):
        out = np.full(len(u), '', dtype=object)
        out[:] = soil_of(v)
        return out
    plane_strips(BY0, (0, -1, 0), (BX0, X_CUT), (BZ, 0.0), 0.05, 0.05, south, lambda m: 'scut2', 'y')
    plane_strips(BX0, (-1, 0, 0), (BY0, BY1), (BZ, 0.0), 0.05, 0.05, south, lambda m: 'scut2', 'x')
    plane_strips(BY1, (0, 1, 0), (BX0, X_CUT), (BZ, 0.0), 0.05, 0.05, south, lambda m: 'scut2', 'y')


def _chan(inst, x0, x1, y0, y1, z0, z1, m, skip=()):
    """The inner walls of a box channel that is open on its +x side (the section)."""
    if 'back' not in skip:
        add(inst, quad((x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1), (1, 0, 0)), m)
    if 'bottom' not in skip:
        add(inst, quad((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (0, 0, 1)), m)
    if 'top' not in skip:
        add(inst, quad((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), (0, 0, -1)), m)
    if 's' not in skip:
        add(inst, quad((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), (0, 1, 0)), m)
    if 'n' not in skip:
        add(inst, quad((x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1), (0, -1, 0)), m)


def build_pocket():
    x0, y0, z0, y1, z1 = PK
    _chan('pocket', x0, X_CUT, y0, y1, z0, z1, 'pocket', skip=('top',))
    for (a, b, c, d) in rect_minus((x0, X_CUT, y0, y1), (SLOT[0], X_CUT + 0.1, SLOT[1], SLOT[2])):
        for (p0, p1, q0, q1) in rect_minus((a, b, c, d), (INL[0], X_CUT + 0.1, INL[1], INL[2])):
            add('pocket', quad((p0, q0, z1), (p1, q0, z1), (p1, q1, z1), (p0, q1, z1), (0, 0, -1)), 'pocket')
    _chan('pocket', SLOT[0], X_CUT, SLOT[1], SLOT[2], z1, TR_Z, 'pocket', skip=('top', 'bottom'))
    zb = float(z_basin(X_CUT - 0.2, INL_Y))
    _chan('pocket', INL[0], X_CUT, INL[1], INL[2], z1, zb, 'pocket', skip=('top', 'bottom'))
    # a pale-blue outline round the pocket (pops in with the x-ray)
    pts = [(PK[1], z0), (PK[3], z0), (PK[3], z1), (SLOT[2], z1), (SLOT[2], TR_Z), (SLOT[1], TR_Z), (SLOT[1], z1),
           (INL[2], z1), (INL[2], zb), (INL[1], zb), (INL[1], z1), (PK[1], z1), (PK[1], z0)]
    for k, ((ya, za), (yb, zb_)) in enumerate(zip(pts, pts[1:])):
        add(f'pko{k}', tube([(X_CUT + 0.02, ya, za), (X_CUT + 0.02, yb, zb_)], 0.022, n=8), 'outline')
    global PKO_N
    PKO_N = len(pts) - 1


PKO_N = 0


def build_pump():
    cx, cy = 1.60, 8.95
    zf = PK[2]
    add('pump', box(cx - 0.34, cy - 0.30, zf, cx + 0.30, cy + 0.32, zf + 0.06), 'steel')                  # base plate
    P, N = lathe([(0.0, -0.22), (0.16, -0.22), (0.17, -0.19), (0.17, 0.19), (0.16, 0.22), (0.0, 0.22)], n=24)
    add('pump', xform((P, N), T(cx, cy - 0.02, zf + 0.26) @ R('x', math.radians(90))), 'pump')              # the motor
    for k in range(5):                                                                                       # cooling ribs
        yy = cy - 0.18 + 0.08 * k
        P, N = lathe([(0.168, -0.012), (0.19, -0.012), (0.19, 0.012), (0.168, 0.012)], n=24)
        add('pump', xform((P, N), T(cx, yy, zf + 0.26) @ R('x', math.radians(90))), 'pump')
    P, N = lathe([(0.0, -0.09), (0.22, -0.09), (0.24, -0.05), (0.24, 0.05), (0.22, 0.09), (0.0, 0.09)], n=28)
    add('pump', xform((P, N), T(cx, cy + 0.30, zf + 0.26) @ R('x', math.radians(90))), 'pump')              # the volute
    add('pglow', xform(lathe([(0.0, 0.0), (0.10, 0.0), (0.10, 0.012), (0.0, 0.012)], n=20), T(cx + 0.18, cy - 0.02, zf + 0.26) @ R('y', math.radians(90))), 'pump_glow')
    # pipes: the inlet from the pond down to the pump, the riser from the pump up to the trough
    zb = float(z_basin(PIPE_X, INL_Y))
    add('pipe_in', tube([(PIPE_X, INL_Y, zb + 0.02), (PIPE_X, INL_Y, -1.02), (PIPE_X, INL_Y + 0.12, -1.14), (PIPE_X, cy - 0.35, -1.14),
                         (PIPE_X - 0.1, cy - 0.25, -1.14)], PIPE_R, n=16), 'pipe_glass')
    add('pipe_in', lathe([(0.0, zb + 0.02), (0.10, zb + 0.02), (0.10, zb + 0.07), (0.0, zb + 0.07)], n=20, c=(PIPE_X, INL_Y)), 'steel')
    add('pipe_up', tube([(cx, cy + 0.30, zf + 0.50), (cx, cy + 0.30, zf + 0.62), (PIPE_X, PIPE_Y, zf + 0.75), (PIPE_X, PIPE_Y, TR_Z + 0.02)],
                        PIPE_R, n=16), 'pipe_glass')
    add('pipe_up', lathe([(PIPE_R, TR_Z), (PIPE_R + 0.03, TR_Z), (PIPE_R + 0.03, TR_Z + 0.05), (PIPE_R, TR_Z + 0.05)], n=20, c=(PIPE_X, PIPE_Y)), 'steel')
    for zc in (0.6, 1.6, 2.6):                                                                               # clamps
        add('pipe_up', lathe([(PIPE_R, zc), (PIPE_R + 0.02, zc), (PIPE_R + 0.02, zc + 0.04), (PIPE_R, zc + 0.04)], n=20, c=(PIPE_X, PIPE_Y)), 'steel')


PIPE_PATH = None


def flow_path():
    """The water's path: pond strainer, down the inlet, into the pump, up the riser, into the trough."""
    cx, cy = 1.60, 8.95
    zf = PK[2]
    zb = float(z_basin(PIPE_X, INL_Y))
    pts = [(PIPE_X, INL_Y, zb), (PIPE_X, INL_Y, -1.02), (PIPE_X, INL_Y + 0.12, -1.14), (PIPE_X, cy - 0.35, -1.14), (cx, cy, zf + 0.26),
           (cx, cy + 0.30, zf + 0.62), (PIPE_X, PIPE_Y, zf + 0.75), (PIPE_X, PIPE_Y, TR_Z + 0.05)]
    return [np.array(p, float) for p in pts]


# ------------------------------------------------------------------------------------------- the water sheet
def sheet_path(n_lip=8, n_fall=44):
    """(points (y, z) along the centre of the sheet, thickness) from the trough front over the lip and down."""
    pts, th = [], []
    zc = 0.5 * (LZ1 + 0.006 + LZ1 + 0.060)
    for k in range(n_lip):
        u = k / (n_lip - 1)
        pts.append((RF - (RF - LY) * u, zc)); th.append(0.054 + 0.02 * u)
    tf = math.sqrt(2 * (zc - (WZ - 0.12)) / G)
    for k in range(1, n_fall + 1):
        tt = tf * (k / n_fall) ** 0.9
        pts.append((LY - V0 * tt, zc - 0.5 * G * tt * tt)); th.append(0.09 + 0.16 * (k / n_fall))
    return pts, th


def build_sheet():
    pts, th = sheet_path()
    pts = np.array(pts); th = np.array(th)
    d = np.gradient(pts, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True)
    nrm = np.stack([-d[:, 1], d[:, 0]], 1)                      # normal in (y, z): points "up/back" for the flow direction
    xs = np.linspace(CX0, X_CUT, 24)
    for side, sg in (('f', 1.0), ('b', -1.0)):
        V = np.zeros((len(xs), len(pts), 3))
        for i, x in enumerate(xs):
            edge = 1.0 - 0.5 * _sstep(0.0, 0.12, CX0 + 0.12 - x) if x < CX0 + 0.12 else 1.0
            for j in range(len(pts)):
                off = sg * 0.5 * th[j] * edge
                V[i, j] = (x, pts[j, 0] + nrm[j, 0] * off * -1, pts[j, 1] + nrm[j, 1] * off * -1)
        P, N = gtri(V)
        ctr = P.mean(1)
        # outward: front side faces away from the rock (south / up), back side faces the rock
        jn = np.clip(np.searchsorted(-pts[:, 0] if False else np.arange(len(pts)), 0), 0, len(pts) - 1)
        want = np.zeros((len(P), 3))
        for q in range(len(P)):
            # nearest path index by z / y
            j = int(np.argmin((pts[:, 0] - ctr[q, 1]) ** 2 + (pts[:, 1] - ctr[q, 2]) ** 2))
            want[q] = (0, -nrm[j, 0] * sg, -nrm[j, 1] * sg)
        add('sheet', orient_by(P, N, want), 'fall')
    # the section cap (the water's profile) and the west edge cap
    for x_, nx, m in ((X_CUT, 1.0, 'fall_cut'), (CX0, -1.0, 'fall')):
        P = []
        e = 1.0 if nx > 0 else 0.5
        for j in range(len(pts) - 1):
            a0 = pts[j] + nrm[j] * 0.5 * th[j] * e; a1 = pts[j] - nrm[j] * 0.5 * th[j] * e
            b0 = pts[j + 1] + nrm[j + 1] * 0.5 * th[j + 1] * e; b1 = pts[j + 1] - nrm[j + 1] * 0.5 * th[j + 1] * e
            P += [[(x_, *a0), (x_, *a1), (x_, *b1)], [(x_, *a0), (x_, *b1), (x_, *b0)]]
        P = np.array(P, float)
        add('sheet', orient_by(P, np.zeros_like(P), (nx, 0, 0)), m)
    # a second water layer just behind the sheet in front of the window (so the window view is full of moving water)
    add('wsheet', quad((-2.60, 7.80, 0.55), (1.60, 7.80, 0.55), (1.60, 7.80, 2.70), (-2.60, 7.80, 2.70), (0, 1, 0)), 'fall2')
    # the trough water (surface + its section)
    zw = LZ1 + 0.060
    add('twater', quad((LX0, RF, zw), (X_CUT, RF, zw), (X_CUT, TR_Y1, zw), (LX0, TR_Y1, zw), (0, 0, 1)), 'pond')
    add('twater', quad((X_CUT, RF, TR_Z), (X_CUT, TR_Y1, TR_Z), (X_CUT, TR_Y1, zw), (X_CUT, RF, zw), (1, 0, 0)), 'water_cut')
    # the ghost (a sheet that hugs the rock face: the wrong way)
    xs2 = np.linspace(CX0, X_CUT, 16); zs2 = np.linspace(LZ1 + 0.04, 0.02, 26)
    V = np.zeros((len(xs2), len(zs2), 3))
    for i, x in enumerate(xs2):
        for j, z in enumerate(zs2):
            V[i, j] = (x, float(y_front(x, z)) - 0.05 - 0.02 * (z < 0.3), z)
    P, N = gtri(V)
    add('ghost', orient_by(P, N, (0, -1, 0)), 'ghost')


# ------------------------------------------------------------------------------------------- the den
def _wall_grid(inst, y, normal, x0, x1, z0, z1, holes, m, dx=0.05):
    xs = sorted(set([round(v, 4) for v in np.arange(x0, x1 + 1e-6, 0.25)] + [x1] + [h[0] for h in holes] + [h[1] for h in holes]))
    zs = sorted(set([round(v, 4) for v in np.arange(z0, z1 + 1e-6, 0.25)] + [z1] + [h[2] for h in holes] + [h[3] for h in holes]))
    P = []
    for xa, xb in zip(xs, xs[1:]):
        for za, zb in zip(zs, zs[1:]):
            xm, zm = 0.5 * (xa + xb), 0.5 * (za + zb)
            if any(h[0] <= xm <= h[1] and h[2] <= zm <= h[3] for h in holes):
                continue
            if xb <= x0 or xa >= x1:
                continue
            P += [[(xa, y, za), (xb, y, za), (xb, y, zb)], [(xa, y, za), (xb, y, zb), (xa, y, zb)]]
    P = np.array(P, float)
    add(inst, orient_by(P, np.zeros_like(P), normal), m)


def build_shell(inst, off, m, holes=True):
    y0, y1, z0, z1, r = DY0 - off, DY1 + off, DZ0 - off, DZ1 + off, RC + off
    x0 = DX0 - off
    hl = [(DOOR[0], DOOR[1], DOOR[2] - 0.2, DOOR[3]), (WIN[0], WIN[1], WIN[2], WIN[3])] if holes else []
    _wall_grid(inst, y0, (0, 1, 0), x0, X_CUT, z0, z1 - r, hl, m)
    _wall_grid(inst, y1, (0, -1, 0), x0, X_CUT, z0, z1 - r, [], m)
    add(inst, quad((x0, y0 + r, z1), (X_CUT, y0 + r, z1), (X_CUT, y1 - r, z1), (x0, y1 - r, z1), (0, 0, -1)), m)
    # the two rounded ceiling corners
    for (cy, a0, a1) in ((y0 + r, 90, 180), (y1 - r, 0, 90)):
        an = np.radians(np.linspace(a0, a1, 10))
        V = np.zeros((2, len(an), 3)); Nn = np.zeros_like(V)
        for i, x in enumerate((x0, X_CUT)):
            for j, a in enumerate(an):
                V[i, j] = (x, cy + r * math.cos(a), z1 - r + r * math.sin(a))
                Nn[i, j] = (0, -math.cos(a), -math.sin(a))
        P, N = gtri(V, Nn)
        ctr = P.mean(1)
        want = np.stack([np.zeros(len(P)), cy - ctr[:, 1], (z1 - r) - ctr[:, 2]], 1)
        add(inst, orient_by(P, N, want), m)
    # the west end wall (a rounded-rectangle polygon)
    prof = [(y0, z0), (y1, z0)]
    for a in np.radians(np.linspace(0, 90, 10)):
        prof.append((y1 - r + r * math.cos(a), z1 - r + r * math.sin(a)))
    for a in np.radians(np.linspace(90, 180, 10)):
        prof.append((y0 + r + r * math.cos(a), z1 - r + r * math.sin(a)))
    cy, cz = 0.5 * (y0 + y1), 0.5 * (z0 + z1)
    P = [[(x0, cy, cz), (x0, *prof[k]), (x0, *prof[(k + 1) % len(prof)])] for k in range(len(prof))]
    P = np.array(P, float)
    add(inst, orient_by(P, np.zeros_like(P), (1, 0, 0)), m)


def build_den():
    build_shell('dpl', 0.0, 'plaster')
    build_shell('dmem', MEM, 'membrane')
    # the floor: light oak (and the membrane under it)
    ys = np.linspace(DY0 + 0.002, DY1 - 0.002, 11)
    for k in range(10):
        add(f'plank{k}', box(DX0 + 0.002, ys[k] + 0.002, DZ0 - 0.03, X_CUT, ys[k + 1] - 0.002, DZ0), 'oakfloor')
    add('dmem', quad((DX0 - MEM, DY0 - MEM, DZ0 - MEM), (X_CUT, DY0 - MEM, DZ0 - MEM), (X_CUT, DY1 + MEM, DZ0 - MEM), (DX0 - MEM, DY1 + MEM, DZ0 - MEM), (0, 0, 1)), 'pocket')
    add('dfloor', box(DOOR[0], RF + 0.02, DZ0 - 0.03, DOOR[1], DY0 + 0.002, DZ0), 'oakfloor')    # the threshold
    # the door and window reveals through the rock (front face to the plaster)
    for (x0, x1, z0, z1) in ((DOOR[0], DOOR[1], DZ0, DOOR[3]), (WIN[0], WIN[1], WIN[2], WIN[3])):
        add('reveal', quad((x0, RF, z1), (x1, RF, z1), (x1, DY0, z1), (x0, DY0, z1), (0, 0, -1)), 'plaster')
        if z0 > DZ0 + 0.01:
            add('reveal', quad((x0, RF, z0), (x1, RF, z0), (x1, DY0, z0), (x0, DY0, z0), (0, 0, 1)), 'plaster')
        add('reveal', quad((x0, RF, z0), (x0, DY0, z0), (x0, DY0, z1), (x0, RF, z1), (1, 0, 0)), 'plaster')
        add('reveal', quad((x1, RF, z0), (x1, DY0, z0), (x1, DY0, z1), (x1, RF, z1), (-1, 0, 0)), 'plaster')
    # the window: an oak frame, one clear pane, a sill
    x0, x1, z0, z1 = WIN
    yw = 9.32
    for b in ((x0, yw - 0.03, z0, x1, yw + 0.03, z0 + 0.05), (x0, yw - 0.03, z1 - 0.05, x1, yw + 0.03, z1),
              (x0, yw - 0.03, z0 + 0.05, x0 + 0.05, yw + 0.03, z1 - 0.05), (x1 - 0.05, yw - 0.03, z0 + 0.05, x1, yw + 0.03, z1 - 0.05),
              (0.5 * (x0 + x1) - 0.02, yw - 0.025, z0 + 0.05, 0.5 * (x0 + x1) + 0.02, yw + 0.025, z1 - 0.05)):
        add('win', box(*b), 'oak_z' if (b[5] - b[2]) > (b[3] - b[0]) else 'oak_x')
    add('win', quad((x0 + 0.05, yw, z0 + 0.05), (x1 - 0.05, yw, z0 + 0.05), (x1 - 0.05, yw, z1 - 0.05), (x0 + 0.05, yw, z1 - 0.05), (0, 1, 0)), 'glass')
    add('win', box(x0 - 0.04, DY0 - 0.02, z0 - 0.035, x1 + 0.04, DY0 + 0.07, z0), 'oak_x')
    # the door: dusty blue, hinged at the east jamb, with a brass knob; a ceiling light
    add('door', box(DOOR[0] + 0.03, RF + 0.02, DZ0 + 0.005, DOOR[1] - 0.01, RF + 0.065, DOOR[3] - 0.01), 'door')
    for zz in (DZ0 + 0.35, DOOR[3] - 0.35):
        add('door', box(DOOR[0] + 0.08, RF + 0.012, zz - 0.25, DOOR[1] - 0.10, RF + 0.02, zz + 0.25), 'door')
    add('door', ellipsoid((DOOR[1] - 0.12, RF + 0.08, DZ0 + 1.0), (0.03, 0.03, 0.03), 10), 'brass')
    add('door', ellipsoid((DOOR[1] - 0.12, RF + 0.005, DZ0 + 1.0), (0.03, 0.03, 0.03), 10), 'brass')
    add('clamp', lathe([(0.0, DZ1 - 0.035), (0.26, DZ1 - 0.035), (0.28, DZ1 - 0.01), (0.28, DZ1 - 0.001), (0.0, DZ1 - 0.001)], n=28, c=(-0.2, 11.35)), 'ceil_light')
    # the drain channel (behind the plaster, along the foot of the north and west walls) and its outlet pipe to the pond
    yd = DY1 + MEM * 0.5
    add('drain', box(DX0 - 0.02, DY1 - 0.02, DZ0 - 0.09, X_CUT, DY1 + 0.025, DZ0 - 0.035), 'drain')
    add('drain', box(DX0 - 0.025, DY0 + 0.02, DZ0 - 0.09, DX0 + 0.02, DY1 - 0.02, DZ0 - 0.035), 'drain')
    add('dglow', box(DX0 - 0.0, DY1 - 0.01, DZ0 - 0.06, X_CUT - 0.002, DY1 + 0.015, DZ0 - 0.04), 'drain_glow')
    add('dglow', box(DX0 - 0.015, DY0 + 0.03, DZ0 - 0.06, DX0 + 0.01, DY1 - 0.01, DZ0 - 0.04), 'drain_glow')
    add('dpipe', tube([(1.92, DY1, DZ0 - 0.07), (1.92, 9.75, DZ0 - 0.07), (1.92, 9.75, -0.25), (1.92, 8.2, -0.25)], 0.035, n=10), 'drain')


# ------------------------------------------------------------------------------------------- storage
WSH = dict(x0=DX0, x1=DX0 + 0.38, y0=9.78, y1=12.92, z0=DZ0, z1=2.62)
WSH_Z = [DZ0 + v for v in (0.0, 0.40, 0.76, 1.10, 1.44, 1.78, 2.06, 2.32)]
WSH_Y = np.linspace(WSH['y0'], WSH['y1'], 5)
WSH_CELLS = []          # (name, row, col)
BOARD = 0.022


def fill_cell(nm, kind, x0, x1, z0, z1, yf, yb, rng, q):
    """Contents of one storage cell in local coordinates: the opening faces -y at yf, the back at yb, width x0..x1."""
    w, d, h = x1 - x0, yb - yf, z1 - z0
    xc = 0.5 * (x0 + x1)
    if kind == 'books':
        kp.books(nm, x0 + 0.01, yf + 0.03, z0, max(5, int(w / 0.034)), rng, along='x', depth=min(0.22, d - 0.04), h=(0.19, min(0.29, h - 0.03)), pal=BOOK_PAL)
    elif kind == 'books2':
        kp.books(nm, x0 + 0.01, yf + 0.03, z0, max(3, int(w * 0.55 / 0.034)), rng, along='x', depth=min(0.22, d - 0.04), h=(0.17, min(0.26, h - 0.03)), pal=BOOK_PAL)
        pal_, so = calm(q)
        for s in range(3):
            kp.boxed(nm, (x1 - w * 0.22, yf + 0.03 + min(0.12, d / 2), z0 + 0.002 + s * 0.045), (w * 0.36, min(0.22, d - 0.05), 0.04), print_='stripes', palette=pal_, seed=so + q * 3 + s)
    elif kind == 'basket':
        if not (ph is not None and KIT):
            add(nm, box(x0 + 0.02, yf + 0.03, z0, x1 - 0.02, yb - 0.02, z0 + min(0.24, h - 0.04)), 'oak_x')
        BASKETS.append((nm, (xc, 0.5 * (yf + yb), z0), min(w - 0.04, 0.40)))
    elif kind == 'boxes':
        pal_, so = calm(q)
        hb = min(0.22, h - 0.05)
        kp.boxed(nm, (xc, yf + 0.03 + min(0.14, d / 2 - 0.01), z0 + 0.002), (w - 0.05, min(0.28, d - 0.05), hb), print_=('geo', 'stripes', 'dots', 'check')[q % 4], palette=pal_, seed=so + q)
        kp.boxed(nm, (xc, yf + 0.03 + min(0.14, d / 2 - 0.01), z0 + 0.004 + hb), (w - 0.07, min(0.26, d - 0.06), 0.012), print_='stripes', palette=pal_, seed=so + q + 500)
    elif kind == 'blankets':
        cols = [[SAGE, WHITE, BUTTER, DUSTY], [DUSTY, WHITE, SAGE, (214, 220, 206)], [BUTTER, WHITE, DUSTY, SAGE]][q % 3]
        kp.folded(nm, xc, yf + 0.03 + min(0.16, d / 2), z0 + 0.002, (w - 0.05, min(0.30, d - 0.06), 0.055), cols, max(2, int((h - 0.05) / 0.06)), rng, axis='x')
    elif kind == 'jars':
        n = max(2, int(w / 0.12))
        fills = ('pasta', 'rice', 'coffee', 'beans', 'lentils')
        for s in range(n):
            kp.jar(nm, (x0 + w * (s + 0.5) / n, yf + 0.09, z0 + 0.002), 0.045, min(0.17, h - 0.05), fills[(q + s) % 5])


BASKETS = []


def _unit_carcass(inst, xs, zs, depth):
    """An open oak unit in local coordinates: opening faces -y at y = 0, back at y = depth."""
    x0, x1 = xs[0], xs[-1]
    for k, z in enumerate(zs):
        add(inst, box(x0, 0.0, z, x1, depth, z + BOARD), 'oak_x')
    zt = zs[-1] + BOARD
    for k, x in enumerate(xs):
        xa = x - (0 if k == 0 else (BOARD if k == len(xs) - 1 else BOARD / 2))
        add(inst, box(xa, 0.0, zs[0] + BOARD, xa + BOARD, depth, zs[-1]), 'oak_y')
    add(inst, box(x0, depth - 0.012, zs[0] + BOARD, x1, depth, zs[-1]), 'plaster')


def build_storage(rng):
    """West wall shelves (floor to ceiling), north wall cubbies and a desk, the window seat with deep drawers."""
    # ---- the west wall unit, built facing -y in local coordinates then turned to face +x
    w = WSH['y1'] - WSH['y0']
    depth = WSH['x1'] - WSH['x0']
    xs = list(np.linspace(0.0, w, 5))
    _unit_carcass('S_wsh', xs, WSH_Z, depth)
    Mw = T(WSH['x1'], WSH['y0'], 0.0) @ R('z', math.radians(90))                     # local +x -> world +y, local -y -> world +x
    rot_into('S_wsh', 'wsh', Mw)
    kinds = [['blankets', 'basket', 'blankets', 'basket'],
             ['books', 'books2', 'books', 'books'],
             ['boxes', 'books', 'jars', 'books2'],
             ['books', 'books', 'books2', 'books'],
             ['books2', 'boxes', 'books', 'boxes'],
             ['basket', 'books', 'basket', 'books'],
             ['boxes', 'boxes', 'boxes', 'boxes']]
    q = 0
    for r in range(len(WSH_Z) - 1):
        for c in range(4):
            nm = f'wc{r}_{c}'
            xa = xs[c] + (BOARD if c == 0 else BOARD / 2) + 0.006
            xb = xs[c + 1] - (BOARD if c == 3 else BOARD / 2) - 0.006
            fill_cell(f'S_{nm}', kinds[r][c], xa, xb, WSH_Z[r] + BOARD, WSH_Z[r + 1], 0.0, depth - 0.012, rng, q)
            rot_into(f'S_{nm}', nm, Mw)
            _fix_baskets(f'S_{nm}', nm, Mw, 90.0)
            WSH_CELLS.append((nm, r, c))
            q += 1
    # ---- the north wall cubby unit (x -2.05..-0.15), 4 x 4
    ncx = list(np.linspace(-2.05, -0.15, 5)); ncz = [DZ0 + v for v in (0.0, 0.40, 0.80, 1.20, 1.60)]
    nd = 0.40
    _unit_carcass('S_nc', ncx, ncz, nd)
    Mn = T(0, DY1 - nd, 0)
    rot_into('S_nc', 'nc', Mn)
    kinds = [['basket', 'blankets', 'basket', 'blankets'], ['blankets', 'boxes', 'blankets', 'books'],
             ['books', 'blankets', 'jars', 'blankets'], ['boxes', 'books', 'boxes', 'basket']]
    for r in range(4):
        for c in range(4):
            nm = f'nc{r}_{c}'
            xa = ncx[c] + (BOARD if c == 0 else BOARD / 2) + 0.006
            xb = ncx[c + 1] - (BOARD if c == 3 else BOARD / 2) - 0.006
            fill_cell(f'S_{nm}', kinds[r][c], xa, xb, ncz[r] + BOARD, ncz[r + 1], 0.0, nd - 0.012, rng, q)
            rot_into(f'S_{nm}', nm, Mn)
            _fix_baskets(f'S_{nm}', nm, Mn, 0.0)
            NC_CELLS.append((nm, r, c))
            q += 1
    # ---- the desk (x 0.10..1.75) and two shelves above it
    dx0, dx1, dy0 = 0.10, 1.75, DY1 - 0.58
    dz = DZ0 + 0.74
    add('desk', box(dx0, dy0, dz - 0.035, dx1, DY1 - 0.005, dz), 'oak_x')
    add('desk', box(dx0, dy0 + 0.02, DZ0, dx0 + 0.035, DY1 - 0.01, dz - 0.035), 'oak_z')
    add('desk', box(dx1 - 0.40, dy0 + 0.02, DZ0, dx1, DY1 - 0.01, dz - 0.035), 'oak_x')                    # a drawer pedestal
    for k in range(3):
        zz = DZ0 + 0.04 + k * 0.21
        add('desk', box(dx1 - 0.39, dy0 + 0.005, zz, dx1 - 0.01, dy0 + 0.02, zz + 0.19), 'cushion' if k == 1 else 'oak_x')
    for zs_ in (DZ0 + 1.25, DZ0 + 1.62):
        add('dshelf', box(dx0 + 0.05, DY1 - 0.26, zs_, dx1 - 0.05, DY1 - 0.005, zs_ + 0.03), 'oak_x')
    kp.books('dsb0', dx0 + 0.08, DY1 - 0.24, DZ0 + 1.28, 14, rng, along='x', depth=0.19, h=(0.19, 0.27), pal=BOOK_PAL)
    for s, f in enumerate(('pasta', 'coffee', 'rice')):
        kp.jar('dsb0', (dx1 - 0.55 + s * 0.13, DY1 - 0.14, DZ0 + 1.28), 0.045, 0.16, f)
    kp.books('dsb1', dx0 + 0.55, DY1 - 0.24, DZ0 + 1.65, 16, rng, along='x', depth=0.19, h=(0.19, 0.27), pal=BOOK_PAL)
    kp.boxed('dsb1', (dx0 + 0.25, DY1 - 0.14, DZ0 + 1.65), (0.28, 0.20, 0.16), print_='dots', palette=CALM[1], seed=7101)
    add('mug', lathe([(0.0, dz), (0.04, dz), (0.042, dz + 0.09), (0.036, dz + 0.09), (0.034, dz + 0.01), (0.0, dz + 0.01)], n=18, c=(0.95, 12.72)), 'mug')
    kp.books('dbk', 0.55, 12.62, dz, 3, rng, along='x', depth=0.18, h=(0.20, 0.24), pal=BOOK_PAL)
    # ---- the window seat (x -2.10..0.25), three deep drawers facing the room
    sx0, sx1, sy1, sz = -2.10, 0.25, DY0 + 0.58, DZ0 + 0.46
    add('seat', box(sx0, DY0 + 0.005, DZ0, sx1, sy1 - 0.02, DZ0 + 0.06), 'oak_x')                         # plinth
    add('seat', box(sx0, DY0 + 0.005, sz - 0.03, sx1, sy1, sz), 'oak_x')                                  # top
    add('seat', box(sx0, DY0 + 0.005, DZ0 + 0.06, sx0 + 0.03, sy1, sz - 0.03), 'oak_y')
    add('seat', box(sx1 - 0.03, DY0 + 0.005, DZ0 + 0.06, sx1, sy1, sz - 0.03), 'oak_y')
    xs_ = np.linspace(sx0 + 0.03, sx1 - 0.03, 4)
    for k in range(2):
        add('seat', box(xs_[k + 1] - 0.012, DY0 + 0.005, DZ0 + 0.06, xs_[k + 1] + 0.012, sy1 - 0.02, sz - 0.03), 'oak_y')
    add('seat', box(sx0 + 0.03, DY0 + 0.005, DZ0 + 0.06, sx1 - 0.03, DY0 + 0.02, sz - 0.03), 'plaster')
    for k in range(3):
        nm = f'drw{k}'
        xa, xb = xs_[k] + 0.016, xs_[k + 1] - 0.016
        zb_, zt_ = DZ0 + 0.075, sz - 0.045
        add(nm, box(xa, sy1 - 0.02, zb_, xb, sy1, zt_), 'cushion' if k == 1 else 'oak_x')                  # the front
        add(nm, box(xa + 0.15, sy1, 0.5 * (zb_ + zt_) - 0.012, xb - 0.15, sy1 + 0.025, 0.5 * (zb_ + zt_) + 0.012), 'oak_x')   # pull
        add(nm, box(xa + 0.02, DY0 + 0.03, zb_, xb - 0.02, sy1 - 0.02, zb_ + 0.015), 'oak_x')               # the box
        for b in ((xa + 0.02, DY0 + 0.03, xa + 0.035, sy1 - 0.02), (xb - 0.035, DY0 + 0.03, xb - 0.02, sy1 - 0.02),
                  (xa + 0.035, DY0 + 0.03, xb - 0.035, DY0 + 0.045)):
            add(nm, box(b[0], b[1], zb_ + 0.015, b[2], b[3], zt_ - 0.03), 'oak_y')
        # contents: folded blankets or boxes, riding the drawer
        cols = [[SAGE, WHITE, DUSTY], [BUTTER, WHITE, SAGE], [DUSTY, WHITE, BUTTER]][k]
        kp.folded(nm, 0.5 * (xa + xb) - 0.15, DY0 + 0.30, zb_ + 0.016, (0.30, 0.42, 0.055), cols, 3, rng, axis='x')
        pal_, so = calm(40 + k)
        kp.boxed(nm, (0.5 * (xa + xb) + 0.17, DY0 + 0.30, zb_ + 0.016), (0.26, 0.40, 0.15), print_=('geo', 'dots', 'stripes')[k], palette=pal_, seed=so + 60 + k)
    add('cush', rbox((0.5 * (sx0 + sx1), DY0 + 0.30, sz + 0.055), (sx1 - sx0 - 0.04, 0.54, 0.11), 0.04), 'cushion')
    for k, (x, m) in enumerate(((-1.88, 'pillow_b'), (-1.58, 'pillow_w'), (0.02, 'pillow_y'))):
        add(f'pil{k}', xform(rbox((0, 0, 0), (0.42, 0.14, 0.38), 0.06), T(x, DY0 + 0.14, sz + 0.30) @ R('x', math.radians(-12))), m)
    # a narrow shelf over the seat's west end
    add('ssh', box(-2.10, DY0 + 0.005, 1.55, -1.70, DY0 + 0.26, 1.58), 'oak_x')
    add('ssh', box(-2.10, DY0 + 0.005, 2.00, -1.70, DY0 + 0.26, 2.03), 'oak_x')
    kp.books('S_sshb', -2.08, DY0 + 0.02, 1.58, 9, rng, along='x', depth=0.19, h=(0.18, 0.25), pal=BOOK_PAL)
    rot_into('S_sshb', 'sshb', T(0, 0, 0))
    kp.boxed('sshb', (-1.90, DY0 + 0.13, 2.03), (0.32, 0.22, 0.18), print_='waves', palette=CALM[0], seed=7201)
    # the rug
    add('rug', rbox((-0.35, 11.45, DZ0 + 0.006), (2.2, 1.5, 0.012), 0.005), 'rug')


NC_CELLS = []


def _fix_baskets(src, dst, M, yaw):
    for i, e in enumerate(BASKETS):
        nm, c, w = e[:3]
        if nm == src:
            p = (M @ np.array([c[0], c[1], c[2], 1.0]))[:3]
            BASKETS[i] = (dst, tuple(p), w, yaw)


# ------------------------------------------------------------------------------------------- the garden extras
def build_fence():
    for k in range(16):
        y = 0.35 + 0.55 * k
        if y > RF - 0.3:
            break
        add('fence', box(BX0 + 0.05, y - 0.04, 0.0, BX0 + 0.12, y + 0.04, 1.05), 'fence')
    add('fence', box(BX0 + 0.04, 0.2, 0.78, BX0 + 0.13, RF - 0.2, 0.84), 'fence')
    add('fence', box(BX0 + 0.04, 0.2, 0.30, BX0 + 0.13, RF - 0.2, 0.36), 'fence')


def build_moss(rng):
    """Soft moss accents: along the top edge and in a few ledges of the rock face."""
    for k in range(26):
        x = rng.uniform(BX0 + 0.3, X_CUT - 0.2)
        if LX0 - 0.1 < x < X_CUT + 0.1:
            y = rng.uniform(TR_Y1 + 0.05, TR_Y1 + 0.6)
        else:
            y = rng.uniform(RF + 0.02, RF + 0.5)
        z = float(z_top(x, y))
        add('moss', ellipsoid((x, y, z), (rng.uniform(0.12, 0.3), rng.uniform(0.1, 0.22), 0.045), 8), 'moss')
    for k in range(7):
        x = rng.uniform(BX0 + 0.4, LX0 - 0.4)
        z = rng.uniform(0.6, 3.2)
        y = float(y_front(x, z)) - 0.02
        add('moss', ellipsoid((x, y, z), (rng.uniform(0.10, 0.2), 0.05, rng.uniform(0.05, 0.09)), 8), 'moss')


def build_hills(rng):
    """A ring of low hills and tree clusters at a distance (no white void on the horizon)."""
    for k in range(18):
        a = 2 * math.pi * k / 18 + rng.uniform(-0.1, 0.1)
        rr = rng.uniform(55, 70)
        cx, cy = -2.0 + rr * math.sin(a), 7.0 + rr * math.cos(a)
        add('hills', ellipsoid((cx, cy, BZ - 2.0), (rng.uniform(18, 28), rng.uniform(14, 20), rng.uniform(6, 10)), 14), 'hill' if k % 2 else 'hill2')


def build_house():
    """A white house edge on the garden's south-west corner, a glass door onto the lawn."""
    x0, x1, y0, y1, H = BX0, BX0 + 2.4, -3.2, -0.15, 3.0
    add('house', box(x0, y0, 0.0, x1, y1, H), 'house_w')
    add('house', box(x0 - 0.2, y0 - 0.2, H, x1 + 0.25, y1 + 0.35, H + 0.18), 'house_w')
    add('house', box(x0 + 0.6, y1, 0.02, x0 + 1.8, y1 + 0.02, 2.2), 'trim')
    add('house', box(x0 + 0.66, y1 + 0.02, 0.08, x0 + 1.74, y1 + 0.025, 2.14), 'glass')
    add('house', box(x0, y1 + 0.001, -0.02, x1 + 0.6, y1 + 0.9, 0.02), 'stone')


N_SPRAY = 14
N_BEAD = 30
N_DRIP = 16
N_CHUNK = 12
N_DCH = 6
N_CHEV = 3


def build_fx():
    for k in range(N_SPRAY):
        if BLENDER_RUN:
            card(f'spr{k}', 'spray')
        else:
            add(f'spr{k}', ellipsoid((0, 0, 0), (0.5, 0.5, 0.3), 8), 'spray')
    for k in range(N_BEAD):
        add(f'bead{k}', ellipsoid((0, 0, 0), (0.05, 0.05, 0.05), 10), 'bead')
    for k in range(N_DRIP):
        add(f'drip{k}', ellipsoid((0, 0, 0), (0.05, 0.05, 0.07), 10), 'bead')
    # the flow inside the riser: a bright water column (scaled up as it climbs)
    add('flow', tube([(PIPE_X, PIPE_Y, PK[4] + 0.0), (PIPE_X, PIPE_Y, TR_Z)], PIPE_R * 0.72, n=14), 'flow')
    add('flow_in', tube([(PIPE_X, INL_Y, float(z_basin(PIPE_X, INL_Y))), (PIPE_X, INL_Y, -1.05)], PIPE_R * 0.72, n=14), 'flow')
    # the section chunks over the den (fly out when it is carved), and the doorway chunks
    ys = np.linspace(DY0 - MEM, DY1 + MEM, 5); zs = np.linspace(DZ0 - MEM, DZ1 + MEM, 4)
    k = 0
    for i in range(4):
        for j in range(3):
            add(f'dch{k}', box(X_CUT - 0.35, ys[i] + 0.003, zs[j] + 0.003, X_CUT + 0.003, ys[i + 1] - 0.003, zs[j + 1] - 0.003), 'rock_cut')
            k += 1
    xs = np.linspace(DOOR[0], DOOR[1], 3); zs = np.linspace(DZ0, DOOR[3], 4)
    k = 0
    for i in range(2):
        for j in range(3):
            add(f'drc{k}', box(xs[i] + 0.004, RF - 0.004, zs[j] + 0.004, xs[i + 1] - 0.004, RF + 0.35, zs[j + 1] - 0.004), 'rock')
            k += 1
    # the dry-gap outline (at the section) and the chevrons that glide through the gap
    global GAP_PTS
    pts, th = sheet_path()
    back = [(p[0] + 0.5 * t + 0.03, p[1]) for p, t in zip(pts, th) if p[1] < LZ0 - 0.02 and p[1] > 0.02]
    loop = [(RF - 0.03, 0.03)] + [(RF - 0.03, LZ0 - 0.03)] + [(LY + 0.05, LZ0 - 0.03)] + back + [(back[-1][0], 0.03), (RF - 0.03, 0.03)]
    GAP_PTS = loop
    for k, ((ya, za), (yb, zb)) in enumerate(zip(loop, loop[1:])):
        add(f'gapo{k}', tube([(X_CUT + 0.03, ya, za), (X_CUT + 0.03, yb, zb)], 0.028, n=8), 'outline')
    cy_, cz_ = np.mean([p[0] for p in loop[:-1]]), np.mean([p[1] for p in loop[:-1]])
    P = np.array([[(X_CUT + 0.02, cy_, cz_), (X_CUT + 0.02, *loop[k]), (X_CUT + 0.02, *loop[k + 1])] for k in range(len(loop) - 1)], float)
    add('gapf', orient_by(P, np.zeros_like(P), (1, 0, 0)), 'gapglow')
    for k in range(N_CHEV):
        P = []
        for sg in (1, -1):
            P.append(tube([(0.0, 0.0, 0.0), (-0.18, sg * 0.16, 0.0)], 0.028, n=8))
        add(f'chev{k}', (np.concatenate([p[0] for p in P]), np.concatenate([p[1] for p in P])), 'chev')
    # the lip outline (at the section)
    prof = [(RF + 0.002, LZ0), (LY, LZ1 - 0.035), (LY, LZ1), (RF + 0.002, LZ1)]
    for k, ((ya, za), (yb, zb)) in enumerate(zip(prof, prof[1:])):
        add('lipo', tube([(X_CUT + 0.025, ya, za), (X_CUT + 0.025, yb, zb)], 0.024, n=8), 'outline')
    # the den outline (membrane) at the section: segments round the profile
    prof = [(DY0 - MEM, DZ0 - MEM), (DY1 + MEM, DZ0 - MEM)]
    r = RC + MEM
    for a in np.radians(np.linspace(0, 90, 7)):
        prof.append((DY1 - RC + r * math.cos(a), DZ1 - RC + r * math.sin(a)))
    for a in np.radians(np.linspace(90, 180, 7)):
        prof.append((DY0 + RC + r * math.cos(a), DZ1 - RC + r * math.sin(a)))
    prof.append(prof[0])
    global DENO_N
    DENO_N = len(prof) - 1
    for k, ((ya, za), (yb, zb)) in enumerate(zip(prof, prof[1:])):
        add(f'deno{k}', tube([(X_CUT + 0.02, ya, za), (X_CUT + 0.02, yb, zb)], 0.026, n=8), 'outline')
    # ripple light on the den ceiling and the north wall (additive bands, Blender only)
    add('caus', quad((-1.9, 9.75, DZ1 - 0.004), (0.35, 9.75, DZ1 - 0.004), (0.35, 12.2, DZ1 - 0.004), (-1.9, 12.2, DZ1 - 0.004), (0, 0, -1)), 'caustic')
    add('caus2', quad((-0.12, DY1 - 0.42, 1.92), (1.9, DY1 - 0.42, 1.92), (1.9, DY1 - 0.42, 2.55), (-0.12, DY1 - 0.42, 2.55), (0, -1, 0)), 'caustic')
    add('caus2', quad((-1.9, 10.25, DZ0 + 0.018), (0.3, 10.25, DZ0 + 0.018), (0.3, 11.9, DZ0 + 0.018), (-1.9, 11.9, DZ0 + 0.018), (0, 0, 1)), 'caustic')
    add('caus2', quad((-2.08, DY0 + 0.59, DZ0 + 0.08), (0.23, DY0 + 0.59, DZ0 + 0.08), (0.23, DY0 + 0.59, DZ0 + 0.66), (-2.08, DY0 + 0.59, DZ0 + 0.66), (0, 1, 0)), 'caustic')


GAP_PTS = []
DENO_N = 0


# ------------------------------------------------------------------------------------------- people
WOMAN = dict(skin=(232, 196, 170), top=(176, 198, 220), bottom=(236, 232, 222), shoes=(244, 244, 242), sole=(220, 220, 216),
             hair=(92, 62, 42), hair_style='pony', sleeves='long')
WM = None
SEAT = DZ0 + 0.46 + 0.10
SEAT_AT = (-1.05, DY0 + 0.36, 0.0)


def build_people():
    global WM, WM_SIT
    WM = fg.Person('wm', 'woman', look=WOMAN).build('stand', at=(SEAT_AT[0], SEAT_AT[1], 0.0), floor=DZ0)
    WM_SIT = WM.sit_pose(SEAT, floor=DZ0)
    # the book she reads (rides her hands)
    add('book', box(-0.11, -0.075, -0.012, 0.11, 0.075, 0.012), 'book_c')
    add('book', box(-0.105, -0.072, 0.012, 0.105, 0.072, 0.016), 'book_pg')


WM_SIT = None


def build():
    rng = np.random.default_rng(18)
    materials()
    build_ground()
    build_pond()
    build_lilies()
    build_steps(rng)
    build_coping(rng)
    build_rock()
    build_section()
    build_pocket()
    build_pump()
    build_sheet()
    build_den()
    build_storage(rng)
    build_fence()
    build_moss(rng)
    build_hills(rng)
    build_house()
    build_fx()
    build_people()
    build_ledge(rng)
    if not BLENDER_RUN:
        for bb in (box(-400, 600, -40, 400, 602, 300), box(-400, -602, -40, 400, -600, 300), box(-402, -600, -40, -400, 600, 300),
                   box(400, -600, -40, 402, 600, 300), box(-400, -600, 298, 400, 600, 300)):
            add('skybox', bb, 'sky')
    add('_t', (np.array([[[0, 0, -60.0], [0.001, 0, -60.0], [0, 0.001, -60.0]]]), np.array([[[0, 0, 1.0]] * 3])), 'base')
    if ph is not None and KIT:
        kit_looks()
        ph.model('tree0', 'island_tree_02', at=(-4.3, 12.6, float(z_top(-4.3, 12.6)) - 0.05), height=4.6, yaw=30, proxy_mat='leaf')
        ph.model('tree1', 'tree_small_02', at=(-0.6, 13.3, float(z_top(-0.6, 13.3)) - 0.05), height=3.4, yaw=200, proxy_mat='leaf')
        ph.model('tree2', 'island_tree_01', at=(-10.0, 17.5, BZ), height=9.0, yaw=120, proxy_mat='leaf')
        ph.model('tree3', 'tree_small_02', at=(4.5, 18.0, BZ), height=7.0, yaw=40, proxy_mat='leaf')
        ph.model('tree4', 'island_tree_03', at=(-3.0, 21.0, BZ), height=8.5, yaw=300, proxy_mat='leaf')
        for k, (x, y, h, a) in enumerate(((-2.55, 5.30, 0.55, 20), (1.15, 5.30, 0.5, 200))):
            ph.model(f'fern{k}', 'fern_02', at=(x, y, 0.0), height=h, yaw=a, proxy_mat='leaf')
        ph.model('shrub0', 'shrub_04', at=(-4.9, 9.9, float(z_top(-4.9, 9.9)) - 0.03), height=0.7, yaw=60, proxy_mat='leaf')
        ph.model('lamp', 'desk_lamp_arm_01', at=(1.45, 12.85, DZ0 + 0.74), height=0.45, yaw=200, proxy_mat='lamp_w')
        ph.model('dplant', 'potted_plant_04', at=(0.30, 12.85, DZ0 + 0.74), height=0.30, yaw=30)
        ph.model('dplant', 'food_apple_01', at=(0.62, 12.80, DZ0 + 0.74), height=0.075, yaw=30, mode='ride')
        for k, (nm, c, wdt, yaw) in enumerate(BASKETS):
            ph.model(nm, 'wicker_basket_02', at=c, size=wdt, yaw=yaw, mode='ride' if nm in rk.INST else 'new', proxy_mat='oak_x')
        ph.credits(HERE)


LEDGE = []


def build_ledge(rng):
    """The stepping-stone ledge behind the falls, from the west end of the curtain to the door."""
    xs = np.linspace(-3.55, 1.15, 10)
    for k, x in enumerate(xs):
        w = 0.50 + 0.04 * (k % 3)
        yc = 0.5 * (LEDGE_Y[0] + LEDGE_Y[1]) + 0.03 * math.sin(k * 1.7)
        M = T(x, yc, 0.0) @ R('z', math.radians(rng.uniform(-6, 6)))
        add(f'ledge{k}', xform(rbox((0, 0, 0.11), (w, LEDGE_Y[1] - LEDGE_Y[0] - 0.02, 0.22), 0.035), M), 'stone')
        LEDGE.append((f'ledge{k}', x))


# ------------------------------------------------------------------------------------------- beat sheet (seconds)
VO = [(0.08, 3.02), (3.24, 6.64), (6.86, 10.78), (11.00, 14.31), (14.53, 17.96), (18.18, 21.96), (22.18, 26.70),
      (26.92, 31.06), (31.28, 35.33), (35.80, 38.79), (39.01, 40.29)]
HOOK_END = 3.24                                  # the teaser ends: rewind cut to the plain rock wall
T_FIN = 41.0                                     # the teaser shows the build state at this time
STEP_T0, STEP_DT = 3.52, 0.12                    # stepping stones pop in
LILY_T0 = 4.45
FERN_T = (5.55, 5.75, 5.95)
XR_PK = (6.95, 7.35)                             # the pocket cover fades (x-ray)
PKO_T0 = 7.02
PUMP_ON = 7.78
FLOW_IN = (8.05, 8.65)
FLOW_UP = (8.70, 10.25)
TROUGH_T = (10.15, 10.70)
GHOST = (11.08, 11.72, 11.86, 12.16)             # slides down, fails (flash), rewinds up
LIP_OUT = (12.08, 12.30)
LIPO_T = 12.34
SLOWMO = (12.42, 14.31, 0.72)                    # the money shot: the water leaps forward at 0.7x
GAPO_T = (14.62, 15.40)
CHEV_T = (16.30, 17.90)
LEDGE_T0, LEDGE_DT = 18.24, 0.10
DOOR_CARVE = 19.28
DOOR_LAND = 19.58
WALK1 = (19.30, 21.10, -1.60, 0.72)              # she walks along the ledge (t0, t1, x0, x1)
DOOR_OPEN = (21.25, 21.80)
DEN_CARVE = 22.08
DENO_T0 = 22.98
XD = (23.20, 23.50, 24.20, 24.50)                # the plaster fades (x-ray of the membrane) and comes back
DRIP_T = (23.20, 24.30)
DGLOW = (23.15, 24.30)
CEIL_ON = 25.38
PLANK_T0 = 24.60
WSH_IN = (25.42, 25.70)
WC_T0, WC_DT = 25.80, 0.045                      # rows 0-3 of the west wall fill (line 8)
SEAT_T = 26.95
CUSH_T = 27.15
PIL_T = (27.30, 27.40, 27.50)
DRW_T = [(27.55, 27.83), (27.70, 27.98), (27.85, 28.13)]
DRW_CLOSE = 32.30
NC_IN = (28.36, 28.62)
NC_T0, NC_DT = 29.66, 0.045
DESK_T = 28.42
DSH_T = 28.54
DSB_T = 28.66
LAMP_T = 28.84
LAMP_ON = 29.05
WC2_T0, WC2_DT = 31.24, 0.085                    # rows 4-6 (line 9, the crane up the wall)
SSH_T = 32.30
RUG_T = 32.48
WALK2 = (32.66, 34.55)
SIT_T = (34.55, 35.55)
DOOR_SHUT = (34.00, 34.40)
PAYOFF = 35.80
GAP_STAND = (-1.0, -1.0)
FINAL_T = 39.00


def remap(t):
    """The teaser (hook) shows the finished scene: every build function sees t = T_FIN before HOOK_END."""
    return T_FIN if (REST or t < HOOK_END) else t


def flow_time(t):
    a, b, k = SLOWMO
    if t < a:
        return t
    if t < b:
        return a + k * (t - a)
    return a + k * (b - a) + (t - b)


def sheet_front(t):
    """How far the water has run (metres along the lip, then metres of drop); 9.9 = the whole sheet."""
    t = remap(t)
    if t < SLOWMO[0]:
        return -1.0
    tau = flow_time(t) - SLOWMO[0]
    tl = (RF - LY) / V0
    if tau < tl:
        return 0.02 + V0 * tau
    return (RF - LY) + 0.5 * G * (tau - tl) ** 2 + 0.03


def sheet_on(t):
    return sheet_front(t) > 0


LAND_T = None


def _land_t():
    a = SLOWMO[0]
    tl = (RF - LY) / V0
    zc = 0.5 * (LZ1 + 0.006 + LZ1 + 0.060)
    tf = math.sqrt(2 * (zc - WZ) / G)
    return a + (tl + tf) / SLOWMO[2]


LAND_T = _land_t()


# ------------------------------------------------------------------------------------------- camera
def P_(x, y, z, yaw, pitch, vf=60.0):
    return dict(pos=(x, y, z), yaw=yaw, pitch=pitch, vf=vf)


def look(x, y, z, tx, ty, tz, vf=60.0):
    dx, dy, dz = tx - x, ty - y, tz - z
    return P_(x, y, z, math.degrees(math.atan2(dx, dy)), math.degrees(math.atan2(dz, math.hypot(dx, dy))), vf)


F = DZ0
# (t0, t1, (start, end), hard cut into this station)
ST = [
    (0.00, 0.75, (look(0.90, 6.35, 1.30, 0.90, 9.4, 1.30, 60), look(0.90, 9.95, 1.28, 0.75, 13.0, 1.10, 62)), False),
    (0.75, 1.55, (look(6.6, 6.1, 3.7, 0.9, 9.4, 1.35, 50), look(4.2, 7.4, 2.3, 0.9, 9.3, 1.25, 50)), True),           # 0 hook: along the gap, in at the door
    (1.55, 2.35, (look(1.25, 9.85, 1.65, -1.8, 12.2, 1.25, 60), look(0.95, 10.35, 1.55, -1.9, 12.3, 1.20, 60)), True),
    (2.35, 3.24, (look(-1.15, 11.75, 2.15, -0.55, 9.85, 0.90, 58), look(-1.45, 11.45, 2.00, -0.55, 9.85, 0.95, 58)), True),        # 1 hook: the den, her reading
    (3.24, 4.30, (look(7.6, 1.2, 3.5, -0.9, 8.2, 1.2, 50), look(7.0, 1.7, 3.2, -0.9, 8.2, 1.1, 50)), True),                   # 2 the plain rock wall (wide)
    (4.30, 5.40, (look(3.4, 4.3, 1.5, -0.5, 7.2, -0.1, 54), look(2.6, 4.7, 1.2, -0.5, 7.2, -0.1, 54)), True),                 # 3 the still pond: lilies
    (5.40, 6.86, (look(0.9, 2.0, 1.7, -0.6, 8.5, 1.3, 56), look(0.4, 2.8, 1.6, -0.8, 8.6, 1.5, 56)), True),                 # 4 ferns, tilt up the rock
    (6.86, 8.60, (look(3.7, 7.15, -0.35, 1.60, 8.75, -1.05, 52), look(3.1, 7.55, -0.55, 1.60, 8.85, -1.05, 52)), True),         # 5 the pocket: the pump
    (8.60, 9.75, (look(5.0, 8.4, 0.4, 1.9, 9.3, 0.70, 52), look(4.3, 8.6, 1.5, 1.9, 9.3, 1.60, 52)), True),                 # 6 the crane up the pipe
    (9.75, 10.90, (look(5.9, 6.3, 2.5, 1.9, 9.2, 1.6, 52), look(5.3, 6.8, 3.2, 1.9, 9.2, 2.4, 52)), True),                 # 7 up to the trough
    (10.90, 12.48, (look(5.6, 5.9, 4.5, 0.8, 8.9, 2.1, 55), look(4.9, 6.4, 4.2, 0.8, 8.9, 2.2, 55)), True),                   # 8 the ghost, the lip
    (12.48, 14.45, (look(7.9, 7.70, 1.90, 2.0, 8.05, 1.70, 52), look(7.3, 7.85, 1.80, 2.0, 8.05, 1.65, 52)), True),           # 9 money shot: the arc in section
    (14.45, 16.20, (look(6.6, 7.0, 2.3, 1.6, 8.35, 1.40, 50), look(5.8, 7.3, 2.1, 1.6, 8.40, 1.35, 50)), True),           # 10 the dry gap outline
    (16.20, 17.96, (look(-2.75, 8.32, 1.40, 1.6, 7.85, 0.70, 60), look(-2.15, 8.36, 1.34, 1.6, 7.90, 0.70, 60)), True),       # 11 behind the curtain: chevrons
    (17.96, 19.60, (look(-4.6, 8.0, 2.2, -0.6, 8.62, 0.10, 56), look(-4.4, 8.05, 2.1, -0.4, 8.65, 0.15, 56)), True),       # 12 the ledge builds, the doorway
    (19.60, 20.85, (look(-2.95, 8.48, 1.60, -1.2, 8.70, 1.10, 58), look(-2.00, 8.50, 1.55, 0.0, 8.90, 1.10, 58)), True),      # 13 she walks behind the falls
    (20.85, 22.05, (look(-1.70, 8.30, 1.75, 1.0, 9.05, 1.10, 58), look(-1.25, 8.38, 1.68, 1.0, 9.10, 1.10, 58)), True),       # 14 she opens the door
    (22.05, 23.15, (look(7.6, 10.2, 2.2, 2.0, 11.35, 1.55, 55), look(6.4, 11.6, 1.9, 2.0, 11.35, 1.55, 55)), True),       # 15 the den carved in section
    (23.15, 24.30, (look(5.8, 12.6, 2.40, 0.0, 11.4, 1.2, 55), look(4.4, 10.6, 2.10, -0.5, 11.8, 1.0, 55)), True),            # 16 membrane, drips into the drain
    (24.30, 25.40, (look(4.4, 9.55, 1.60, -1.0, 12.0, 0.6, 56), look(3.8, 10.2, 1.40, -1.0, 12.0, 0.6, 56)), True),           # 17 plaster back, the floor lands
    (25.40, 26.80, (look(4.7, 10.1, 1.95, -2.2, 11.4, 1.30, 56), look(4.0, 10.6, 1.80, -2.2, 11.4, 1.30, 56)), True),         # 18 the west wall fills
    (26.80, 28.30, (look(1.25, 11.80, 2.15, -0.9, 10.1, 0.50, 58), look(1.05, 11.60, 2.10, -0.9, 10.2, 0.50, 58)), True),       # 19 the window seat, drawers
    (28.30, 29.60, (look(0.65, 10.15, 1.50, 0.9, 13.0, 1.00, 58), look(0.95, 10.40, 1.45, 1.0, 13.0, 1.00, 58)), True),       # 20 the desk, the lamp
    (29.60, 31.06, (look(0.40, 10.60, 1.25, -1.2, 13.0, 0.95, 56), look(0.05, 10.90, 1.20, -1.2, 13.0, 0.95, 56)), True),     # 21 the north cubbies fill
    (31.06, 32.62, (look(0.85, 10.35, 0.95, -2.3, 11.3, 1.20, 58), look(0.70, 10.55, 2.15, -2.3, 11.3, 2.25, 58)), True),     # 22 the crane up the west wall
    (32.62, 34.10, (look(3.6, 11.3, 1.65, 0.6, 9.9, 1.05, 56), look(3.3, 11.0, 1.60, 0.3, 9.9, 1.05, 56)), True),             # 23 she comes in
    (34.10, 35.80, (look(1.55, 12.35, 1.55, -0.6, 10.0, 0.95, 58), look(1.30, 12.15, 1.50, -0.6, 10.0, 0.95, 58)), True),     # 24 she sits
    (35.80, 37.45, (look(1.30, 12.20, 1.70, -0.75, 9.95, 1.00, 56), look(0.95, 11.85, 1.60, -0.75, 9.95, 1.00, 56)), True),   # 25 payoff: reading, ripple light
    (37.45, 39.00, (look(1.05, 10.85, 1.95, -0.95, 9.35, 1.45, 56), look(0.75, 10.65, 1.85, -0.95, 9.35, 1.48, 56)), True),   # 26 over her shoulder: the window
    (39.00, 42.40, (look(10.4, 10.2, 5.2, -0.2, 10.2, 1.0, 48), look(9.0, 4.6, 4.6, -0.4, 9.8, 1.1, 48)), True),               # 27 final wide
]
PAN = 11.0
CUTS = [st[0] for st in ST if st[3]]


def _pose(a, b, s):
    c = lerp_cam(a, b, s, lift=0.0)
    c['vfov'] = a['vf'] + (b['vf'] - a['vf']) * s
    return c


def pan_of(i):
    if i in (0, 1, 15, 16, 28, len(ST) - 1):
        return 0.0
    return PAN * (1 if i % 2 else -1)


def camera(t):
    if os.environ.get('HOOKCAM') and t < 0.05:
        v = [float(q) for q in os.environ['HOOKCAM'].split(',')]
        c = look(*v); c['vfov'] = c.pop('vf')
        return c
    if REST:
        st = ST[min(len(ST) - 1, int(t))][2]
        c = dict(st[1] if REST_END else st[0])
        c['vfov'] = c.pop('vf')
        return c
    for i, (t0, t1, (a, b), _) in enumerate(ST):
        if t < t1 or i == len(ST) - 1:
            u = c01((t - t0) / (t1 - t0))
            if i == 0:
                return hook_cam(t)
            elif i == len(ST) - 1:
                s = 0.6 * u + 0.4 * math.sin(math.pi * u / 2)
            else:
                s = 0.55 * u + 0.45 * (1 - (1 - u) ** 3)
            c = _pose(a, b, s)
            c['yaw'] += pan_of(i) * (s - 0.5)
            if i == 15:
                c = track_pt(c, (wm_x(t) + 0.55, 8.68, 1.05))
            return c
    return _pose(*ST[-1][2], 1.0)


HOOK_KEYS = [(0.0, (0.90, 6.80, 1.30)), (0.18, (0.90, 7.28, 1.30)), (0.36, (0.90, 7.64, 1.30)), (0.56, (0.90, 8.95, 1.29)),
             (0.75, (0.90, 9.95, 1.28))]
HOOK_LOOK = [(0.0, (0.90, 9.40, 1.30)), (0.50, (0.90, 10.5, 1.25)), (0.75, (0.75, 13.0, 1.10))]


def _catmull(keys, t):
    ts = [k[0] for k in keys]; ps = [np.array(k[1], float) for k in keys]
    i = max(0, min(len(ts) - 2, int(np.searchsorted(ts, t, side='right')) - 1))
    u = c01((t - ts[i]) / (ts[i + 1] - ts[i]))
    p0 = ps[max(0, i - 1)]; p1 = ps[i]; p2 = ps[i + 1]; p3 = ps[min(len(ps) - 1, i + 2)]
    return 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3)


def _lin(keys, t):
    ts = [k[0] for k in keys]; ps = [np.array(k[1], float) for k in keys]
    if t <= ts[0]:
        return ps[0]
    for (a, pa), (b, pb) in zip(zip(ts, ps), zip(ts[1:], ps[1:])):
        if t < b:
            return pa + (pb - pa) * smooth((t - a) / (b - a))
    return ps[-1]


def hook_cam(t):
    p = _catmull(HOOK_KEYS, t)
    c = dict(pos=tuple(p), yaw=0.0, pitch=0.0, vfov=60.0 + 2.0 * c01(t / 0.75))
    return track_pt(c, _lin(HOOK_LOOK, t))


def track_pt(c, p):
    d = np.array(p) - np.array(c['pos'])
    c = dict(c)
    c['yaw'] = math.degrees(math.atan2(d[0], d[1]))
    c['pitch'] = math.degrees(math.atan2(d[2], math.hypot(d[0], d[1])))
    return c


# ------------------------------------------------------------------------------------------- lights (fixed slots)
LSKY = (2.4, 2.6, 3.0)
LSUN = (26000.0, 24300.0, 21200.0)
LFILL = (1.9, 1.88, 1.85)
LDEN = (1.92, 1.92, 1.90)
LWIN = (3.2, 3.5, 3.8)
LBULB = (9.0, 8.2, 7.0)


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


def den_on(t):
    t = remap(t)
    return 1.0 if t >= DOOR_CARVE else 0.0


def lights(mats4, vis):
    t = mats4['_t'][0, 3] if '_t' in mats4 else 0.0
    pv = 0.0 if BLENDER_RUN else 1.0
    tt = remap(t)
    den = den_on(t)
    Ls = []
    Ls.append(rect_light((-600.0, -600.0, 290.0), (0.0, 1200.0, 0.0), (1200.0, 0.0, 0.0), kk(LSKY, pv), always=1))     # 0 sky
    sc = np.array([0.0, 6.0, 0.0]) - SUN_DIR * 60.0
    Ls.append(spot_rect(tuple(sc), tuple(SUN_DIR), 1.2, kk(LSUN, pv), 0.0))                                  # 1 sun
    Ls.append(facing((9.5, 9.0, 0.6), (-1, 0, 0.06), 12.0, 6.0, kk(LFILL, 0.50)))                          # 2 section fill (east)
    Ls.append(facing((-0.25, 11.35, DZ1 - 0.06), (0, 0, -1), 3.6, 2.6, kk(LDEN, 1.05 * den)))               # 3 den ceiling fill
    Ls.append(facing((-0.95, DY0 + 0.05, 1.50), (0, 1, 0.05), 1.15, 0.85, kk(LWIN, 1.6 * den)))             # 4 the window light
    Ls.append(facing((1.90, 11.35, 1.65), (-1, 0, -0.1), 3.0, 2.0, kk(LDEN, 0.75 * den)))                  # 5 den fill from the section side
    lamp = 1.0 if tt >= LAMP_ON else 0.0
    Ls.append(sphere_light((1.33, 12.74, DZ0 + 1.13), 0.03, kk(LBULB, lamp)))                              # 6 desk lamp
    pk = c01((tt - XR_PK[0]) / 0.3)
    Ls.append(facing((2.7, 8.4, -1.0), (-1, 0, 0.1), 2.0, 0.8, kk(LFILL, 0.9 * pk)))                       # 7 pocket fill
    Ls.append(facing((0.0, 8.62, LZ0 - 0.10), (0, -0.15, -1), 4.2, 0.6, kk(LFILL, 1.6)))                  # 8 the gap behind the curtain
    Ls.append(facing((0.90, 9.75, 2.0), (0, -1, -0.5), 0.7, 0.5, kk(LDEN, (2.4 if t < 1.6 else 0.9) * den)))                   # 9 the doorway spill
    return Ls


BLENDER = dict(
    exposure=-0.30,
    persistent=False,
    look='AgX - Medium High Contrast',
    separate=[],
    glass=[],
    translucent={},
    fill_lights=[2, 3, 5, 7, 8, 9],
    bake_px={},
    shutter=0.25,
    geo_bevel=0.004,
    geo_bevel_skip=('ground', 'base', 'pond', 'lily', 'step', 'coping', 'rfront', 'rtop', 'trough', 'lip', 'rside', 'scut', 'wcut', 'rcut',
                    'pcov', 'plug', 'drim', 'wsheet', 'fall2', 'pocket', 'pko', 'pump', 'pglow', 'pipe', 'sheet', 'twater', 'ghost', 'dpl', 'dmem', 'dfloor',
                    'reveal', 'win', 'clamp', 'drain', 'dglow', 'dpipe', 'plank', 'fence', 'moss', 'hills', 'house', 'spr', 'hspr', 'bead', 'drip',
                    'flow', 'dch', 'drc', 'gapo', 'gapf', 'chev', 'lipo', 'deno', 'caus', 'caus2', 'wm', 'book', 'tree', 'fern', 'shrub', 'lamp', 'dplant',
                    'ledge', 'tree2', 'tree3', 'tree4', 'skybox', '_t', 'cush', 'pil', 'rug', 'mug', 'dsb', 'dbk', 'sshb', 'wc', 'nc'),
    transparent_bounces=16,
    mp_cuts=None,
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


def billboard(t, c, g, squash=0.75):
    cp = np.array(camera(t)['pos'])
    d = cp - c; d /= np.linalg.norm(d) + 1e-9
    yaw = math.atan2(d[0], -d[1])
    pitch = math.atan2(d[2], math.hypot(d[0], d[1]))
    return T(*c) @ R('z', yaw) @ R('x', pitch) @ S(g, g, g * squash)


def slide_in(t, tt, off):
    if REST:
        return I4, True
    t0, t1 = tt
    if t < t0:
        return I4, False
    u = (t - t0) / (t1 - t0)
    k = 1 - eob(u, 0.9) if u < 1 else 0.0
    return T(*(np.array(off, float) * k)), True


def fade_pcov(t):
    t = remap(t)
    return 0.0 if t < XR_PK[0] else 0.97 * smooth(c01((t - XR_PK[0]) / (XR_PK[1] - XR_PK[0])))


def fade_dpl(t):
    t = remap(t)
    a, b, c, d = XD
    if t < a or t >= d:
        return 0.0
    if t < b:
        return 0.38 * smooth((t - a) / (b - a))
    if t < c:
        return 0.38
    return 0.38 * (1 - smooth((t - c) / (d - c)))


FADES = {'pcov': fade_pcov, 'dpl': fade_dpl}


# ------------------------------------------------------------------------------------------- the woman
LEDGE_TOP = 0.22


def wm_x(t):
    if t < 1.55:
        return -1.45 + (t / 1.55) * 1.10
    a, b, x0, x1 = WALK1
    return x0 + (x1 - x0) * smooth(c01((t - a) / (b - a))) if t < b + 1.0 else x1


def reading_pose():
    q = dict(fg.POSES['sit_floor']) if 'sit_floor' in fg.POSES else dict(WM_SIT)
    q.update(sh_l=42, sh_r=42, elbow_l=98, elbow_r=98, sh_l_out=14, sh_r_out=14, neck=20, neck_turn=-18, spine=10,
             hip_r=122, knee_r=72, ankle_r=-10, hip_l=92, knee_l=16)
    return q


SIT_AT = (-0.22, DY0 + 0.30, 270.0)


def wm_state(t):
    """(pose, M, visible)"""
    if REST or t >= SIT_T[1] or 2.35 <= t < HOOK_END:
        q = reading_pose()
        return q, WM.root(q, SIT_AT, seat=SEAT), True
    if t < 1.55:
        x = min(0.70, -0.45 + 0.85 * t)
        q = fg.walk_pose((x + 0.45) / 1.25, 1.0)
        q.update(sh_l_out=36, elbow_l=20, sh_l=10)
        return q, WM.root(q, (x, 8.62, 90.0), floor=LEDGE_TOP), True
    if t < HOOK_END:
        return 'stand', I4, False
    if GAP_STAND[0] <= t < GAP_STAND[1]:
        q = dict(fg.POSES['stand'], neck=-6, neck_turn=20)
        return q, WM.root(q, (1.05, 8.62, 200.0), floor=0.0), True
    if t < WALK1[0] or (DEN_CARVE - 0.3 <= t < WALK2[0]):
        return 'stand', I4, False
    if t < WALK2[0]:
        a, b, x0, x1 = WALK1
        x = wm_x(t)
        if t < b:
            dist = x - x0
            q = fg.walk_pose(dist / 1.25, 1.0)
            q.update(sh_l_out=36, elbow_l=20, sh_l=10)                # the left hand trails the rock
            if t < a + 0.2:
                q = fg.lerp_pose('stand', q, smooth((t - a) / 0.2))
            return q, WM.root(q, (x, 8.62, 90.0), floor=LEDGE_TOP), True
        # she turns to the door and reaches for the knob
        u = smooth(c01((t - b) / 0.35))
        yaw = 90.0 - 60.0 * u
        r = smooth(c01((t - (b + 0.10)) / 0.30)) * (1 - smooth(c01((t - (DOOR_OPEN[1] + 0.05)) / 0.3)))
        q = fg.lerp_pose('stand', dict(sh_r=74, elbow_r=16, sh_r_out=4, neck=6, spine=5), r)
        return q, WM.root(q, (x1, 8.62, yaw), floor=LEDGE_TOP), True
    if t < SIT_T[0]:
        pts = [(0.90, 9.05), (0.85, 10.35), (0.05, 10.42), (SIT_AT[0] + 0.05, 10.30)]
        L = [math.hypot(b_[0] - a_[0], b_[1] - a_[1]) for a_, b_ in zip(pts, pts[1:])]
        u = smooth(c01((t - WALK2[0]) / (WALK2[1] - WALK2[0])))
        d = u * sum(L)
        dd = d
        x, y = pts[-1]
        hd = 270.0
        for (a_, b_), l in zip(zip(pts, pts[1:]), L):
            if dd <= l:
                w = dd / l
                x, y = a_[0] + (b_[0] - a_[0]) * w, a_[1] + (b_[1] - a_[1]) * w
                hd = math.degrees(math.atan2(b_[0] - a_[0], b_[1] - a_[1]))
                break
            dd -= l
        q = fg.walk_pose(d / 1.25, 1.0)
        return q, WM.root(q, (x, y, hd), floor=DZ0), True
    tm = 0.5 * (SIT_T[0] + SIT_T[1])
    qs = reading_pose()
    qe = dict(fg.POSES['sit'], sh_l=36, sh_r=36, elbow_l=70, elbow_r=70)
    if t < tm:                                          # turn round and sit on the seat's edge, facing the room
        u = smooth((t - SIT_T[0]) / (tm - SIT_T[0]))
        q = fg.lerp_pose('stand', qe, u)
        yaw = 180.0 + 180.0 * u
        Ma = WM.root('stand', (SIT_AT[0] + 0.05, 10.30, yaw), floor=DZ0)
        Mb = WM.root(qe, (SIT_AT[0], DY0 + 0.40, 0.0), seat=SEAT)
        M = WM.root(q, (SIT_AT[0], 10.0, yaw), floor=DZ0)
        M[:3, 3] = Ma[:3, 3] * (1 - u) + Mb[:3, 3] * u
        return q, M, True
    u = smooth((t - tm) / (SIT_T[1] - tm))              # swing the legs up onto the seat, turning to face west
    q = fg.lerp_pose(qe, qs, u)
    Ma = WM.root(qe, (SIT_AT[0], DY0 + 0.40, 0.0), seat=SEAT)
    Mb = WM.root(qs, SIT_AT, seat=SEAT)
    M = WM.root(q, (SIT_AT[0], SIT_AT[1], 360.0 - 90.0 * u), seat=SEAT)
    M[:3, 3] = Ma[:3, 3] * (1 - u) + Mb[:3, 3] * u
    return q, M, True


def hands_mid(q, M):
    Ms = WM.fk(q, M)
    a = (Ms['farm_l'] @ T(0, 0, -WM.p['fore'] - 0.04))[:3, 3]
    b = (Ms['farm_r'] @ T(0, 0, -WM.p['fore'] - 0.04))[:3, 3]
    return 0.5 * (a + b), Ms['torso']


# ------------------------------------------------------------------------------------------- timeline
def timeline():
    tl = Timeline(rk, FPS)
    tl.custom('_t', lambda t: (T(t, 0, 0), False))
    ev = tl.ev

    def evd(t, name, strength, kind, **kw):
        ev(t, name, strength, kind)
        tl.events[-1].update(kw)

    def has(nm):
        return nm in rk.INST or nm in getattr(ph, 'MODELS', {})

    def popf(t0, piv, dur=0.20):
        piv = np.array(piv, float)

        def f(t):
            tt = remap(t)
            s = pop_s(tt, t0, dur)
            if s <= 0.0:
                return I4, False
            return about(tuple(piv), S(s, s, s)), True
        return f

    def after(t0):
        return lambda t: (I4, remap(t) >= t0)

    def dropf(t1, dur, h, bounce=0.04):
        return lambda t: (T(0, 0, land_z(remap(t), t1, dur, h, bounce)), remap(t) >= t1 - dur)

    # ================= the hook
    evd(0.05, 'hook_hit', 1.0, 'hit')
    evd(0.30, 'hook_whoosh', 0.6, 'swish')
    evd(0.55, 'hook_splash', 0.7, 'bp_splash')
    evd(1.55, 'reveal_riser', 0.5, 'riser', len=1.0)
    ev(1.58, 'reveal_hit', 0.7, 'hit')
    evd(HOOK_END, 'rewind', 0.6, 'tr_rewind', dur=0.45)

    # ================= line 2: stepping stones, lilies, ferns, shrub
    for k in range(len(STEPS)):
        t0 = STEP_T0 + STEP_DT * k
        tl.custom(f'step{k}', popf(t0, (STEPS[k][0], STEPS[k][1], 0.0), 0.18))
        evd(t0 + 0.04, f'step{k}', 0.45, 'pop', f0=280 + 22 * k)
    for k in range(len(LILIES)):
        t0 = LILY_T0 + 0.09 * k
        tl.custom(f'lily{k}', popf(t0, (LILIES[k][0], LILIES[k][1], WZ), 0.2))
        evd(t0 + 0.04, f'lily{k}', 0.35, 'pop', f0=420 + 25 * k)
    for k, t0 in enumerate(FERN_T[:2]):
        if has(f'fern{k}'):
            tl.custom(f'fern{k}', popf(t0, ((-2.55, 5.30, 0.0), (1.15, 5.30, 0.0))[k], 0.24))
            evd(t0 + 0.05, f'fern{k}', 0.45, 'pop', f0=300)
    if has('shrub0'):
        tl.custom('shrub0', popf(FERN_T[2], (-4.9, 9.9, float(z_top(-4.9, 9.9))), 0.24))
        evd(FERN_T[2] + 0.05, 'shrub', 0.4, 'pop', f0=340)
    evd(3.40, 'glide', 0.35, 'swish')

    # ================= line 3: the pocket, the pump, the flow up the pipe
    for k in range(PKO_N):
        tl.custom(f'pko{k}', popf(PKO_T0 + 0.03 * k, (X_CUT + 0.012, 8.6, -0.5), 0.12))
    evd(PKO_T0 + 0.05, 'pko', 0.5, 'swish')
    tl.custom('pglow', lambda t: (I4, remap(t) >= PUMP_ON))

    def pump_f(t):
        tt = remap(t)
        if PUMP_ON <= tt < FLOW_UP[1] + 0.4 and not REST:
            a = 0.0025 * math.sin(2 * math.pi * 31 * tt)
            return T(a, 0, 0.6 * a), True
        return I4, True
    tl.custom('pump', pump_f)
    ev(PUMP_ON, 'pump_click', 0.7, 'click')
    evd(PUMP_ON + 0.05, 'pump_hum', 0.5, 'hum', dur=FLOW_UP[1] - PUMP_ON + 0.3)
    zb_in = float(z_basin(PIPE_X, INL_Y))

    def flow_in_f(t):
        tt = remap(t)
        if tt < FLOW_IN[0]:
            return I4, False
        u = smooth(c01((tt - FLOW_IN[0]) / (FLOW_IN[1] - FLOW_IN[0])))
        L = zb_in - (-1.05)
        return about((PIPE_X, INL_Y, zb_in), S(1, 1, max(0.02, u))), True
    tl.custom('flow_in', flow_in_f)

    def flow_up_f(t):
        tt = remap(t)
        if tt < FLOW_UP[0]:
            return I4, False
        u = c01((tt - FLOW_UP[0]) / (FLOW_UP[1] - FLOW_UP[0]))
        u = 0.5 * u + 0.5 * u * u
        return about((PIPE_X, PIPE_Y, PK[4]), S(1, 1, max(0.02, u))), True
    tl.custom('flow', flow_up_f)
    evd(FLOW_IN[0] + 0.05, 'flow_in', 0.4, 'swish')
    evd(FLOW_UP[1], 'flow_riser', 0.55, 'riser', len=FLOW_UP[1] - FLOW_UP[0])
    ev(FLOW_UP[1] + 0.02, 'flow_top', 0.5, 'ding')
    # beads: down the inlet into the pump (line 3), then up with the pulse
    path = flow_path()
    segL = [float(np.linalg.norm(b - a)) for a, b in zip(path, path[1:])]
    Ltot = sum(segL)

    def along(sv):
        d = sv * Ltot
        for (a, b), l in zip(zip(path, path[1:]), segL):
            if d <= l:
                return a + (b - a) * (d / l)
            d -= l
        return path[-1]
    for k in range(N_BEAD):
        t0 = FLOW_IN[0] + 0.07 * k

        def bf(t, t0=t0, k=k):
            if REST or t < HOOK_END:
                return I4, False
            a = t - t0
            if a < 0 or a > 2.1:
                return I4, False
            sv = (a / 2.1) ** 0.85
            p = along(sv) + np.array([0.0, 0.012 * math.sin(9 * a + k), 0.0])
            g = 0.9 * (1 - smooth(c01((sv - 0.9) / 0.1)))
            if g < 0.02:
                return I4, False
            return T(*p) @ S(g, g, g), True
        tl.custom(f'bead{k}', bf)

    # ================= the trough water, the ghost, the lip, the sheet
    def tw_f(t):
        tt = remap(t)
        if tt < TROUGH_T[0]:
            return I4, False
        u = smooth(c01((tt - TROUGH_T[0]) / (TROUGH_T[1] - TROUGH_T[0])))
        return about((0, 0, TR_Z), S(1, 1, max(0.03, u))), True
    tl.custom('twater', tw_f)
    evd(TROUGH_T[0] + 0.1, 'trough', 0.4, 'bp_pour', dur=0.6)

    def ghost_f(t):
        tt = remap(t)
        return I4, (not REST) and GHOST[0] <= tt < GHOST[3] and t >= HOOK_END
    tl.custom('ghost', ghost_f)
    evd(GHOST[0] + 0.05, 'ghost_in', 0.45, 'swish')
    ev(GHOST[1], 'ghost_fail', 0.6, 'bonk')
    evd(GHOST[2], 'ghost_rew', 0.5, 'tr_rewind', dur=0.30)

    def lip_f(t):
        tt = remap(t)
        if tt < LIP_OUT[0]:
            return I4, False
        u = c01((tt - LIP_OUT[0]) / (LIP_OUT[1] - LIP_OUT[0]))
        k = 1 - eob(u, 0.9) if u < 1 else 0.0
        return T(0, (RF - LY + 0.02) * k, 0), True
    tl.custom('lip', lip_f)
    ev(LIP_OUT[1], 'lip_clack', 0.7, 'clack')
    tl.custom('lipo', popf(LIPO_T, (X_CUT + 0.02, 8.7, 3.5), 0.16))
    evd(LIPO_T + 0.04, 'lip_ding', 0.6, 'ding', note=84)
    tl.custom('sheet', lambda t: (I4, sheet_on(t)))
    tl.custom('wsheet', lambda t: (I4, (not REST) and t >= 34.10))
    evd(SLOWMO[0] + 0.05, 'spill', 0.5, 'swish')
    evd(LAND_T, 'sheet_land', 0.8, 'bp_splash')
    ev(LAND_T + 0.01, 'sheet_hit', 0.5, 'hit')
    # the spray at the foot (soft white cards, once the water lands)
    for k in range(N_SPRAY):
        x = CX0 + 0.15 + (X_CUT - CX0 - 0.3) * ((k * 0.618) % 1.0)
        ph0 = (k * 0.37) % 1.0

        def sf(t, x=x, ph0=ph0, k=k):
            tt = remap(t)
            if tt < LAND_T:
                return I4, False
            per = 0.9
            a = ((flow_time(tt) / per) + ph0) % 1.0
            c = np.array([x + 0.05 * math.sin(k), 7.20 - 0.10 * a, WZ + 0.05 + 0.45 * a])
            g = (0.35 + 0.55 * a) * (1 - smooth(c01((a - 0.55) / 0.45)))
            if tt - LAND_T < 0.9:
                g *= 1.0 + 1.2 * (1 - c01((tt - LAND_T) / 0.9))
            if g < 0.02:
                return I4, False
            return billboard(t, c, g), True
        tl.custom(f'spr{k}', sf)

    # ================= line 5: the gap outline, the chevrons
    ng = len(GAP_PTS) - 1
    for k in range(ng):
        t0 = GAPO_T[0] + (GAPO_T[1] - GAPO_T[0]) * k / max(1, ng - 1)
        tl.custom(f'gapo{k}', (lambda t0: (lambda t: (I4, (not REST) and t0 <= remap(t) < CHEV_T[1] + 0.3 and t >= HOOK_END)))(t0))
    tl.custom('gapf', lambda t: (I4, (not REST) and GAPO_T[1] <= remap(t) < CHEV_T[1] + 0.3 and t >= HOOK_END))
    evd(GAPO_T[0] + 0.05, 'gap_swish', 0.5, 'swish')
    evd(GAPO_T[1] + 0.05, 'gap_ding', 0.6, 'ding', note=88)
    for k in range(N_CHEV):
        def cf(t, k=k):
            tt = remap(t)
            if REST or t < HOOK_END or tt < CHEV_T[0] or tt >= CHEV_T[1]:
                return I4, False
            u = (tt - CHEV_T[0]) / (CHEV_T[1] - CHEV_T[0])
            x = -1.9 + 3.4 * u + 0.45 * k
            g = smooth(c01(u / 0.12)) * (1 - smooth(c01((u - 0.88) / 0.12)))
            if g < 0.02:
                return I4, False
            return T(x, 8.62, 0.32) @ S(g, g, g), True
        tl.custom(f'chev{k}', cf)
    evd(CHEV_T[0] + 0.05, 'chev', 0.45, 'swish')

    # ================= line 6: the ledge, the doorway, the door, the walk
    for k, (nm, x) in enumerate(LEDGE):
        t1 = LEDGE_T0 + LEDGE_DT * k
        tl.custom(nm, dropf(t1, 0.22, 0.9, 0.03))
        ev(t1, f'ledge{k}', 0.85 - 0.04 * k, 'thud')
        evd(t1 + 0.01, f'ledgep{k}', 0.3, 'pop', f0=240 + 30 * k)
    tl.custom('rfront_s', lambda t: (I4, remap(t) < DOOR_CARVE))
    for nm in ('rfront_o', 'reveal', 'win', 'dpl', 'dmem', 'dfloor', 'clamp', 'drain', 'dpipe', 'caus'):
        if nm == 'caus':
            tl.custom(nm, lambda t: (I4, (t < HOOK_END or t >= 34.10) and sheet_on(t)))
            tl.custom('caus2', lambda t: (I4, (t < HOOK_END or t >= 35.70) and sheet_on(t)))
        else:
            tl.custom(nm, after(DOOR_CARVE))
    for k in range(2 * 3):
        cx = DOOR[0] + 0.2 + 0.4 * (k // 3); cz = DZ0 + 0.34 + 0.68 * (k % 3)

        def dcf(t, k=k, cx=cx, cz=cz):
            tt = remap(t)
            if REST or t < HOOK_END or tt >= DOOR_CARVE + 0.55:
                return I4, False
            if tt < DOOR_CARVE:
                return I4, False
            a = (tt - DOOR_CARVE - 0.03 * k) / 0.5
            if a < 0:
                return I4, True
            c = np.array([cx, RF + 0.17, cz])
            p = c + np.array([(cx - 0.9) * 1.2 * a, -2.4 * a, 1.0 * a * (1.2 - a)])
            s = max(0.02, 1 - smooth(c01((a - 0.4) / 0.6)))
            return T(*p) @ R('x', 1.5 * a) @ S(s, s, s) @ T(*(-c)), True
        tl.custom(f'drc{k}', dcf)
    evd(DOOR_CARVE + 0.02, 'door_carve', 0.6, 'hit')
    for k in range(3):
        evd(DOOR_CARVE + 0.04 + 0.06 * k, f'dcp{k}', 0.45, 'pop', f0=260 + 60 * k)
    hinge = (DOOR[0] + 0.03, RF + 0.065, 0.0)

    def door_f(t):
        tt = remap(t)
        if tt < DOOR_LAND - 0.22:
            return I4, False
        if REST or t < HOOK_END:
            return about(hinge, R('z', math.radians(95))), True
        M = T(0, 0, land_z(tt, DOOR_LAND, 0.22, 0.5, 0.02))
        a = 0.0
        if tt >= DOOR_OPEN[0]:
            u = c01((tt - DOOR_OPEN[0]) / (DOOR_OPEN[1] - DOOR_OPEN[0]))
            a = 95.0 * eoc(u)
        if tt >= DOOR_SHUT[0]:
            u = c01((tt - DOOR_SHUT[0]) / (DOOR_SHUT[1] - DOOR_SHUT[0]))
            a = 95.0 * (1 - u * u)
        return M @ about(hinge, R('z', math.radians(a))), True
    tl.custom('door', door_f)
    ev(DOOR_LAND, 'door_land', 0.7, 'clunk')
    ev(DOOR_OPEN[0], 'door_click', 0.6, 'click')
    evd(DOOR_OPEN[0] + 0.1, 'door_swish', 0.45, 'swish')
    ev(DOOR_SHUT[1], 'door_shut', 0.45, 'clack')
    for k in range(4):
        ev(WALK1[0] + 0.25 + 0.42 * k, f'step_l{k}', 0.18, 'pip')

    # ================= line 7: the den carved in section, the membrane, the drain, the plaster
    tl.custom('plug', lambda t: (I4, remap(t) < DEN_CARVE))
    tl.custom('drim', after(DEN_CARVE))
    ys = np.linspace(DY0 - MEM, DY1 + MEM, 5); zs = np.linspace(DZ0 - MEM, DZ1 + MEM, 4)
    k = 0
    for i in range(4):
        for j in range(3):
            c = np.array([X_CUT - 0.17, 0.5 * (ys[i] + ys[i + 1]), 0.5 * (zs[j] + zs[j + 1])])
            t0 = DEN_CARVE + 0.035 * (i * 3 + j)
            spin = np.array([math.sin(k * 1.3), math.cos(k * 0.7), math.sin(k * 2.1)])

            def chf(t, c=c, t0=t0, spin=spin):
                tt = remap(t)
                if REST or t < HOOK_END or tt < DEN_CARVE:
                    return I4, False
                a = (tt - t0) / 0.6
                if a < 0:
                    return I4, True
                if a > 1:
                    return I4, False
                p = c + np.array([2.0 * a, (c[1] - 11.35) * 0.7 * a, 1.8 * a * (1.1 - a)])
                s = max(0.02, 1 - smooth(c01((a - 0.25) / 0.6)))
                return T(*p) @ R('y', spin[1] * 1.8 * a) @ R('z', spin[2] * 1.2 * a) @ S(s, s, s) @ T(*(-c)), True
            tl.custom(f'dch{k}', chf)
            if k % 2 == 0:
                evd(t0 + 0.05, f'dchp{k}', 0.45, 'pop', f0=240 + 25 * k)
            k += 1
    evd(DEN_CARVE + 0.02, 'den_hit', 0.8, 'hit')
    for k in range(DENO_N):
        tl.custom(f'deno{k}', (lambda t0: (lambda t: (I4, (not REST) and t0 <= remap(t) < XD[3] + 0.2 and t >= HOOK_END)))(DENO_T0 + 0.025 * k))
    evd(DENO_T0 + 0.05, 'deno', 0.55, 'swish')
    evd(XD[0] + 0.05, 'xray_in', 0.45, 'swish')
    tl.custom('dglow', lambda t: (I4, (not REST) and DGLOW[0] <= remap(t) < DGLOW[1] and t >= HOOK_END))
    ev(DGLOW[0], 'dglow', 0.4, 'bip')
    # drips: water seeping through the rock, down the membrane, into the drain, out to the pond
    rngd = np.random.default_rng(5)
    for k in range(N_DRIP):
        t0 = DRIP_T[0] + (DRIP_T[1] - DRIP_T[0] - 0.7) * k / (N_DRIP - 1)
        on_north = k % 3 != 0
        if on_north:
            x = rngd.uniform(-1.9, 1.5); path = [(x, DY1 + MEM + 0.03, DZ1 + 0.5), (x, DY1 + MEM + 0.015, DZ0 + 0.4), (x, DY1 + 0.005, DZ0 - 0.05)]
        else:
            y = rngd.uniform(10.0, 12.8); path = [(DX0 - MEM - 0.03, y, DZ1 + 0.5), (DX0 - MEM - 0.015, y, DZ0 + 0.4), (DX0 - 0.005, y, DZ0 - 0.05)]
        path = [np.array(p) for p in path]

        def drf(t, t0=t0, path=path):
            tt = remap(t)
            if REST or t < HOOK_END:
                return I4, False
            a = (tt - t0) / 0.75
            if a < 0 or a > 1.0:
                return I4, False
            if a < 0.5:
                p = path[0] + (path[1] - path[0]) * smooth(a / 0.5)
            else:
                p = path[1] + (path[2] - path[1]) * ((a - 0.5) / 0.5) ** 2
            g = 1.0 if a < 0.9 else (1 - (a - 0.9) / 0.1)
            return T(*p) @ S(g, g, g), True
        tl.custom(f'drip{k}', drf)
        evd(t0 + 0.75, f'drip{k}', 0.35, 'hs_drip', note=k % 5)
        if k % 2 == 0:
            ev(t0 + 0.76, f'dript{k}', 0.3, 'tink')
    evd(XD[3], 'plaster_ding', 0.6, 'ding', note=86)
    for k in range(10):
        t1 = PLANK_T0 + 0.075 * k
        tl.custom(f'plank{k}', dropf(t1, 0.18, 0.7, 0.03))
        ev(t1, f'plank{k}', 0.45 + 0.02 * k, 'clack')
    evd(CEIL_ON, 'ceil_on', 0.5, 'bip')
    tl.custom('clamp', after(DOOR_CARVE))

    # ================= line 8-9: storage
    tl.custom('wsh', lambda t: slide_in(remap(t), WSH_IN, (3.2, 0, 0)))
    ev(WSH_IN[1], 'wsh', 0.8, 'clunk')
    evd(WSH_IN[1], 'wsh_hit', 0.5, 'hit')
    cells = sorted(WSH_CELLS, key=lambda e: (e[1], e[2]))
    q1 = 0
    for (nm, r, c) in cells:
        if r < 4:
            t0 = WC_T0 + WC_DT * q1; q1 += 1
        else:
            t0 = WC2_T0 + WC2_DT * ((r - 4) * 4 + c)
        piv = (DX0 + 0.2, WSH_Y[c] + 0.35, WSH_Z[r])
        tl.custom(nm, popf(t0, piv, 0.2))
        if (r < 4 and q1 % 2 == 0) or r >= 4:
            evd(t0 + 0.05, f'wcp{nm}', 0.4, 'pop', f0=260 + 14 * (r * 4 + c))
    tl.custom('seat', dropf(SEAT_T, 0.24, 1.0, 0.03))
    ev(SEAT_T, 'seat', 0.8, 'thud')
    tl.custom('cush', dropf(CUSH_T, 0.2, 0.6, 0.08))
    ev(CUSH_T, 'cush', 0.5, 'boing')
    for k, t0 in enumerate(PIL_T):
        tl.custom(f'pil{k}', popf(t0, (-1.88 + 0.3 * k, DY0 + 0.14, DZ0 + 0.6), 0.2))
        evd(t0 + 0.05, f'pil{k}', 0.4, 'pop', f0=380 + 50 * k)
    for k in range(3):
        t0, t1 = DRW_T[k]

        def drw_f(t, t0=t0, t1=t1, k=k):
            tt = remap(t)
            if tt < SEAT_T - 0.24:
                return I4, False
            M = T(0, 0, land_z(tt, SEAT_T, 0.24, 1.0, 0.03))
            if REST or t < HOOK_END:
                return M, True
            o = 0.0
            if tt >= t0:
                o = 0.42 * eoc(c01((tt - t0) / (t1 - t0)))
            if tt >= DRW_CLOSE + 0.1 * k:
                o = 0.42 * (1 - smooth(c01((tt - DRW_CLOSE - 0.1 * k) / 0.3)))
            return M @ T(0, o, 0), True
        tl.custom(f'drw{k}', drw_f)
        evd(t0 + 0.02, f'drw_s{k}', 0.45, 'swish')
        ev(t1, f'drw_c{k}', 0.55, 'clunk')
    tl.custom('nc', lambda t: slide_in(remap(t), NC_IN, (0, -2.2, 0)))
    ev(NC_IN[1], 'nc', 0.7, 'clunk')
    for q, (nm, r, c) in enumerate(sorted(NC_CELLS, key=lambda e: (e[1], e[2]))):
        t0 = NC_T0 + NC_DT * q
        tl.custom(nm, popf(t0, (-2.05 + 0.475 * (c + 0.5), DY1 - 0.2, DZ0 + 0.4 * r), 0.2))
        if q % 2 == 0:
            evd(t0 + 0.05, f'ncp{q}', 0.4, 'pop', f0=300 + 18 * q)
    tl.custom('desk', dropf(DESK_T, 0.24, 1.0, 0.03))
    ev(DESK_T, 'desk', 0.7, 'thud')
    tl.custom('dshelf', lambda t: slide_in(remap(t), (DSH_T - 0.2, DSH_T), (0, -0.8, 0)))
    ev(DSH_T, 'dshelf', 0.5, 'clack')
    for k, nm in enumerate(('dsb0', 'dsb1', 'mug', 'dbk', 'dplant')):
        if has(nm):
            tl.custom(nm, popf(DSB_T + 0.06 * k, (0.9, 12.9, DZ0 + 0.74 + (0.55 if k == 0 else (0.92 if k == 1 else 0.0))), 0.2))
            evd(DSB_T + 0.06 * k + 0.04, f'dsbp{k}', 0.4, 'pop', f0=440 + 40 * k)
    if has('lamp'):
        tl.custom('lamp', popf(LAMP_T, (1.45, 12.85, DZ0 + 0.74), 0.2))
    evd(LAMP_T + 0.04, 'lamp', 0.4, 'pop', f0=520)
    ev(LAMP_ON, 'lamp_click', 0.6, 'click')
    tl.custom('ssh', lambda t: slide_in(remap(t), (SSH_T - 0.2, SSH_T), (0, 0.6, 0)))
    tl.custom('sshb', popf(SSH_T + 0.1, (-1.9, DY0 + 0.13, 1.58), 0.2))
    ev(SSH_T, 'ssh', 0.45, 'clack')
    evd(SSH_T + 0.14, 'sshb', 0.4, 'pop', f0=600)
    tl.custom('rug', lambda t: (about((-0.35 + 1.1, 11.45, DZ0), S(max(0.02, eoc(c01((remap(t) - RUG_T + 0.3) / 0.3))), 1, 1)), remap(t) >= RUG_T - 0.3))
    ev(RUG_T, 'rug', 0.5, 'swish')

    # ================= the woman, the book, the ripple light
    cache = {}

    def sw(t):
        if t not in cache:
            if len(cache) > 64:
                cache.clear()
            cache[t] = wm_state(t)
        return cache[t]
    WM.animate(tl, pose=lambda t: sw(t)[0], M=lambda t: sw(t)[1], visible=lambda t: sw(t)[2])

    def book_f(t):
        q, M, v = sw(t)
        if not v or not (REST or t >= SIT_T[1] - 0.2 or 2.35 <= t < HOOK_END):
            return I4, False
        p, Mt = hands_mid(q, M)
        Rt = Mt.copy(); Rt[:3, 3] = 0
        return T(*p) @ Rt @ R('x', math.radians(-55)), True
    tl.custom('book', book_f)
    for k in range(5):
        ev(WALK2[0] + 0.3 + 0.38 * k, f'step_d{k}', 0.16, 'pip')
    ev(SIT_T[1] - 0.05, 'sit', 0.4, 'bonk')

    # ================= the payoff, the cuts
    ev(PAYOFF, 'payoff', 1.0, 'hit')
    evd(PAYOFF + 0.4, 'payoff_ding', 0.45, 'ding', note=91)
    for tc in CUTS:
        evd(tc, f'cut{tc}', 0.45, 'cut', len=0.22)
    return tl


def music_cfg():
    M = dict(drop_at=0, chords=[[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62]],
             roots=[45, 41, 43, 40], pluck_bars=[0, 1], riser=False)
    M.update(pluck_bars='all', mute=[[PAYOFF - 0.25, PAYOFF]])
    return dict(bpm=BPM, MUSIC=M)


# ------------------------------------------------------------------------------------------- Blender shading (world_hook)
def _nodes(m):
    nt = m.node_tree
    return nt, nt.nodes, nt.links


def _math(N, L, op, a, b=None, val=None):
    n = N.new('ShaderNodeMath'); n.operation = op
    if isinstance(a, (int, float)):
        n.inputs[0].default_value = a
    else:
        L.new(a, n.inputs[0])
    if b is not None:
        if isinstance(b, (int, float)):
            n.inputs[1].default_value = b
        else:
            L.new(b, n.inputs[1])
    return n.outputs[0]


def _attr(N, name):
    at = N.new('ShaderNodeAttribute'); at.attribute_type = 'OBJECT'; at.attribute_name = name
    return at.outputs['Fac']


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


def _glass_shader(m, tint=(0.88, 0.93, 0.95)):
    nt, N, L = _nodes(m)
    N.clear()
    o = N.new('ShaderNodeOutputMaterial')
    tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (*tint, 1.0)
    gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.03
    fr = N.new('ShaderNodeFresnel'); fr.inputs['IOR'].default_value = 1.5
    mx = N.new('ShaderNodeMixShader')
    L.new(fr.outputs['Fac'], mx.inputs['Fac']); L.new(tr.outputs['BSDF'], mx.inputs[1]); L.new(gl.outputs['BSDF'], mx.inputs[2])
    L.new(mx.outputs['Shader'], o.inputs['Surface'])


def _water_sheet_shader(m, base, white, alpha0, emis, ghost=False):
    """The falling water: streaks scrolling down (flow time 'wt'), a leading edge ('cf'), soft foam, partly clear."""
    nt, N, L = _nodes(m)
    N.clear()
    o = N.new('ShaderNodeOutputMaterial')
    tc = N.new('ShaderNodeTexCoord')
    sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sp.inputs[0])
    x, y, z = sp.outputs[0], sp.outputs[1], sp.outputs[2]
    wt = _attr(N, 'wt')
    zf = _math(N, L, 'ADD', z, _math(N, L, 'MULTIPLY', wt, 2.6))
    cv = N.new('ShaderNodeCombineXYZ')
    L.new(_math(N, L, 'MULTIPLY', x, 9.0), cv.inputs[0]); L.new(_math(N, L, 'MULTIPLY', y, 3.0), cv.inputs[1])
    L.new(_math(N, L, 'MULTIPLY', zf, 0.26), cv.inputs[2])
    nz = N.new('ShaderNodeTexNoise'); nz.noise_dimensions = '4D'
    nz.inputs['Scale'].default_value = 1.0; nz.inputs['Detail'].default_value = 6.0; nz.inputs['Roughness'].default_value = 0.6
    L.new(cv.outputs[0], nz.inputs['Vector']); L.new(_math(N, L, 'MULTIPLY', wt, 0.25), nz.inputs['W'])
    nz2 = N.new('ShaderNodeTexNoise'); nz2.noise_dimensions = '4D'
    nz2.inputs['Scale'].default_value = 3.2; nz2.inputs['Detail'].default_value = 4.0
    L.new(cv.outputs[0], nz2.inputs['Vector']); L.new(_math(N, L, 'MULTIPLY', wt, 0.6), nz2.inputs['W'])
    n1 = nz.outputs['Fac']; n2 = nz2.outputs['Fac']
    streak = _math(N, L, 'MULTIPLY_ADD', _math(N, L, 'SUBTRACT', n1, 0.5), 2.2) if False else None
    s1 = _math(N, L, 'SUBTRACT', n1, 0.5)
    a = _math(N, L, 'ADD', _math(N, L, 'MULTIPLY', s1, 3.6), alpha0)
    a = _math(N, L, 'ADD', a, _math(N, L, 'MULTIPLY', _math(N, L, 'SUBTRACT', n2, 0.5), 0.6))
    a = _math(N, L, 'MAXIMUM', _math(N, L, 'MINIMUM', a, 0.93), 0.10)
    # the leading edge: prog = min(RF - y, RF - LY) + max(zc - z, 0) must stay under cf
    prog = _math(N, L, 'ADD', _math(N, L, 'MINIMUM', _math(N, L, 'SUBTRACT', RF + 0.01, y), RF - LY),
                 _math(N, L, 'MAXIMUM', _math(N, L, 'SUBTRACT', LZ1 + 0.033, z), 0.0))
    if ghost:
        prog = _math(N, L, 'SUBTRACT', LZ1 + 0.05, z)
    cf = _attr(N, 'cf')
    edge = _math(N, L, 'SUBTRACT', cf, prog)                    # > 0 where the water has arrived
    mask = _math(N, L, 'MINIMUM', _math(N, L, 'MAXIMUM', _math(N, L, 'MULTIPLY', edge, 14.0), 0.0), 1.0)
    a = _math(N, L, 'MULTIPLY', a, mask)
    foam = _math(N, L, 'MINIMUM', _math(N, L, 'MAXIMUM', _math(N, L, 'SUBTRACT', 1.0, _math(N, L, 'MULTIPLY', edge, 5.0)), 0.0), 1.0)
    mixc = N.new('ShaderNodeMix'); mixc.data_type = 'RGBA'
    L.new(_math(N, L, 'MAXIMUM', n1, foam), mixc.inputs['Factor'])
    mixc.inputs[6].default_value = (*base, 1.0); mixc.inputs[7].default_value = (*white, 1.0)
    bs = N.new('ShaderNodeBsdfPrincipled')
    L.new(mixc.outputs[2], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = 0.16
    L.new(mixc.outputs[2], bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value = emis
    tr = N.new('ShaderNodeBsdfTransparent')
    mx = N.new('ShaderNodeMixShader')
    L.new(a, mx.inputs['Fac']); L.new(tr.outputs['BSDF'], mx.inputs[1]); L.new(bs.outputs['BSDF'], mx.inputs[2])
    L.new(mx.outputs['Shader'], o.inputs['Surface'])


def _pond_shader(m):
    nt, N, L = _nodes(m)
    N.clear()
    o = N.new('ShaderNodeOutputMaterial')
    tc = N.new('ShaderNodeTexCoord')
    wt = _attr(N, 'wt')
    nz = N.new('ShaderNodeTexNoise'); nz.noise_dimensions = '4D'; nz.inputs['Scale'].default_value = 2.2; nz.inputs['Detail'].default_value = 3.0
    L.new(tc.outputs['Object'], nz.inputs['Vector']); L.new(_math(N, L, 'MULTIPLY', wt, 0.5), nz.inputs['W'])
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.18
    L.new(nz.outputs['Fac'], bump.inputs['Height'])
    gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.05
    L.new(bump.outputs['Normal'], gl.inputs['Normal'])
    tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (0.62, 0.90, 0.92, 1.0)
    em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (0.35, 0.68, 0.74, 1.0); em.inputs['Strength'].default_value = 0.12
    ad = N.new('ShaderNodeAddShader'); L.new(tr.outputs['BSDF'], ad.inputs[0]); L.new(em.outputs['Emission'], ad.inputs[1])
    fr = N.new('ShaderNodeLayerWeight'); fr.inputs['Blend'].default_value = 0.18
    L.new(bump.outputs['Normal'], fr.inputs['Normal'])
    mx = N.new('ShaderNodeMixShader')
    L.new(fr.outputs['Fresnel'], mx.inputs['Fac']); L.new(ad.outputs['Shader'], mx.inputs[1]); L.new(gl.outputs['BSDF'], mx.inputs[2])
    L.new(mx.outputs['Shader'], o.inputs['Surface'])


def _water_cut_shader(m):
    nt, N, L = _nodes(m)
    N.clear()
    o = N.new('ShaderNodeOutputMaterial')
    bs = N.new('ShaderNodeBsdfPrincipled')
    c = (0.30, 0.66, 0.76, 1.0)
    bs.inputs['Base Color'].default_value = c; bs.inputs['Roughness'].default_value = 0.25
    bs.inputs['Emission Color'].default_value = c; bs.inputs['Emission Strength'].default_value = 0.22
    L.new(bs.outputs['BSDF'], o.inputs['Surface'])


def _caustic_shader(m):
    nt, N, L = _nodes(m)
    N.clear()
    o = N.new('ShaderNodeOutputMaterial')
    tc = N.new('ShaderNodeTexCoord')
    wt = _attr(N, 'wt')
    nz = N.new('ShaderNodeTexNoise'); nz.noise_dimensions = '4D'; nz.inputs['Scale'].default_value = 1.8; nz.inputs['Detail'].default_value = 1.0
    L.new(tc.outputs['Object'], nz.inputs['Vector']); L.new(_math(N, L, 'MULTIPLY', wt, 0.55), nz.inputs['W'])
    r = _math(N, L, 'ABSOLUTE', _math(N, L, 'SUBTRACT', _math(N, L, 'MULTIPLY', nz.outputs['Fac'], 2.0), 1.0))
    r = _math(N, L, 'POWER', _math(N, L, 'SUBTRACT', 1.0, r), 4.0)
    sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sp.inputs[0])
    gy = _math(N, L, 'MINIMUM', _math(N, L, 'MAXIMUM', _math(N, L, 'SUBTRACT', 1.5, _math(N, L, 'MULTIPLY', _math(N, L, 'SUBTRACT', sp.outputs[1], 9.7), 0.55)), 0.0), 1.0)
    st = _math(N, L, 'MULTIPLY', _math(N, L, 'MULTIPLY', r, 0.9), gy)
    em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (0.86, 0.95, 1.0, 1.0)
    L.new(st, em.inputs['Strength'])
    tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (1, 1, 1, 1)
    ad = N.new('ShaderNodeAddShader'); L.new(tr.outputs['BSDF'], ad.inputs[0]); L.new(em.outputs['Emission'], ad.inputs[1])
    L.new(ad.outputs['Shader'], o.inputs['Surface'])


def _key(o, name, vals):
    nfr = len(vals)
    o[name] = float(vals[0])
    for f in range(nfr):
        v = vals[f]
        if f == 0 or f == nfr - 1 or v != vals[f - 1] or v != vals[f + 1]:
            o[name] = v
            o.keyframe_insert(f'["{name}"]', frame=f + 1)


def _fade_material(bpy, mats):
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


def world_hook(bpy, sc, world):
    """Blender only: HDRI sky, the water shaders, glass, spray cards, the x-ray fades, per-shot exposure."""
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
        wt = float(os.environ.get('BP_WARM', '1.0'))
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
    for nm in ('glass', 'pipe_glass', 'kit_glass'):
        m = bpy.data.materials.get(nm)
        if m is not None:
            _glass_shader(m, (0.92, 0.96, 0.98) if nm == 'pipe_glass' else (0.88, 0.93, 0.95))
    m = bpy.data.materials.get('spray')
    if m is not None:
        _card_shader(m, (0.92, 0.96, 0.98), 0.8, 0.7)
    if bpy.data.materials.get('fall') is not None:
        _water_sheet_shader(bpy.data.materials['fall'], (0.58, 0.84, 0.92), (0.97, 0.99, 1.0), 0.40, 0.24)
        _water_sheet_shader(bpy.data.materials['fall_cut'], (0.30, 0.66, 0.82), (0.90, 0.97, 1.0), 0.95, 0.45)
        _water_sheet_shader(bpy.data.materials['ghost'], (0.96, 0.58, 0.48), (1.0, 0.78, 0.70), 0.75, 0.35, ghost=True)
        _water_sheet_shader(bpy.data.materials['fall2'], (0.42, 0.78, 0.88), (1.0, 1.0, 1.0), 0.82, 0.55)
    _pond_shader(bpy.data.materials['pond'])
    _water_cut_shader(bpy.data.materials['water_cut'])
    _caustic_shader(bpy.data.materials['caustic'])
    m = bpy.data.materials.get('gapglow')
    if m is not None:
        nt, N, L = _nodes(m); N.clear()
        o = N.new('ShaderNodeOutputMaterial'); tr = N.new('ShaderNodeBsdfTransparent')
        em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (0.70, 0.86, 1.0, 1.0); em.inputs['Strength'].default_value = 0.9
        mx = N.new('ShaderNodeMixShader'); mx.inputs['Fac'].default_value = 0.32
        L.new(tr.outputs['BSDF'], mx.inputs[1]); L.new(em.outputs['Emission'], mx.inputs[2]); L.new(mx.outputs['Shader'], o.inputs['Surface'])
    # per-object animated attributes: flow time, the sheet's front, the ghost's front, the fades
    wts = [round(flow_time(remap(f / fps)), 4) for f in range(nfr)]
    cfs = [round(9.9 if (REST or (f / fps) < HOOK_END) else max(-1.0, min(9.9, sheet_front(f / fps))), 4) for f in range(nfr)]

    def ghost_front(t):
        tt = remap(t)
        a, b, c, d = GHOST
        if tt < a or tt >= d:
            return -1.0
        if tt < b:
            return 0.2 + 3.6 * smooth((tt - a) / (b - a))
        if tt < c:
            return 3.8
        return 3.8 * (1 - smooth((tt - c) / (d - c)))
    gfs = [round(ghost_front(f / fps), 4) for f in range(nfr)]
    for o in bpy.data.objects:
        base = o.name.split('__')[0]
        if base in ('sheet', 'pond', 'caus', 'caus2', 'twater', 'wsheet'):
            _key(o, 'wt', wts)
        if base in ('sheet', 'wsheet'):
            _key(o, 'cf', cfs)
        if base == 'ghost':
            _key(o, 'wt', wts); _key(o, 'cf', gfs)
    mats = set()
    for o in bpy.data.objects:
        if o.name in FADES and o.type == 'MESH':
            for sl in o.material_slots:
                if sl.material is not None:
                    mats.add(sl.material.name)
    _fade_material(bpy, mats)
    for o in bpy.data.objects:
        if o.name in FADES:
            _key(o, 'xa', [round(float(FADES[o.name](f / fps)), 4) for f in range(nfr)])
    base = BLENDER['exposure']
    vals = [round(base + exposure_extra(f / fps), 4) for f in range(nfr)]
    for f in range(nfr):
        v = vals[f]
        if f == 0 or f == nfr - 1 or v != vals[f - 1] or v != vals[f + 1]:
            sc.view_settings.exposure = v
            sc.keyframe_insert(data_path='view_settings.exposure', frame=f + 1)


EXPO = [(0.0, 0.0), (5.30, 0.0), (5.45, 0.15), (6.80, 0.15), (6.86, 0.0), (17.90, 0.0), (17.96, 0.25), (22.00, 0.25), (22.05, 0.0), (23.10, 0.0),
        (23.15, -0.30), (24.20, -0.30), (24.25, 0.0)]                               # (t, extra exposure) keys, tuned on look tests


def exposure_extra(t):
    ks = EXPO
    if t <= ks[0][0] or len(ks) == 1:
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
