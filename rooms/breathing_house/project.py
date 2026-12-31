"""How Does This House Breathe Through Its Garden? (V8): a narrated explainer, about 39 s, realism kit, a living room
plus a cut-block garden.

A white house with a bright living room stands on the west end of a cut block of soil (topsoil, clay, gravel). The
block's south face (the plane y = 0) is a section: it cuts the house open like a dollhouse, and it cuts the earth tube
(a pale-grey ribbed pipe about 2 m down) lengthwise, so the whole air path reads in section: the mushroom intake post
at the east end of the lawn, down, along under the lawn, up at the house end past a small fan, under the floor slab and
out of a low wooden vent in the living room.

1 Hook (payoff teased): swoop down past the intake into the x-ray block; air turns from coral to blue along the pipe;
  a cool puff out of the vent into the room.
2 Rewind: the room bakes (coral haze); she fans herself on the sofa; she slides the glass door open and bugs swirl in;
  it slides shut.
3 The wrong way: a translucent ghost air conditioner rattles on the facade; a ghost cable to a spinning ghost meter;
  both fade.
4 The lawn lifts off like a lid, the trench steps down, the pipe lands section by section, the intake post rises,
  the trench fills back.
5 X-ray: the section fades see-through; a cool blue glows deep down, the surface shimmers warm.
6 Money shot (half speed): coral air goes in at the intake and turns pale blue along the pipe; the fan spins.
7 Payoff: the cool puff sweeps the haze out; the curtain flutters; she sits up with a book; bugs stay outside.
8 Winter: snow; the pipe now warms freezing blue air to coral on its way in.
9 Final: a high 3/4 drift over the house and garden, summer again.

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
DUR = 39.2 if not REST else 30.0
BPM = 120.0
CAPTIONS = []                                    # no on-screen text
I4 = np.eye(4)

# ------------------------------------------------------------------------------------------- the site
BX0, BX1, BY0, BY1, BZ = -9.8, 9.0, 0.0, 12.0, -3.0     # the cut block
TOPSOIL, CLAY = -0.30, -1.50                     # layer bottoms (gravel below)
HX0, HX1, HY1 = -9.8, -2.0, 6.0                  # the house footprint (outer)
WT = 0.2                                         # wall thickness
RX0, RX1, RY1 = HX0 + WT, HX1 - WT, HY1 - WT      # the room (inner): x -9.6..-2.2, y 0..5.8
SLAB0, FLOOR, CEIL = -0.30, 0.20, 2.90           # slab bottom, finished floor, ceiling
ROOF = 3.14                                      # roof top (the ceiling is its underside, at ROOF - 0.24)
DOOR_Y0, DOOR_Y1, DOOR_Z1 = 1.55, 4.15, 2.50     # the glass sliding door in the east wall
PANE = (DOOR_Y1 - DOOR_Y0) / 2
VENT = (RX1 - 0.30, RX1, 0.30, 1.20, FLOOR, FLOOR + 0.42)   # the wall vent box x0, x1, y0, y1, z0, z1
TX0, TX1, TY1, TZ0 = -1.6, 8.2, 0.9, -2.4        # the trench (along the section face)
TCOLS = np.linspace(TX0, TX1, 8)
TLAYERS = [0.0, TOPSOIL, -0.9, CLAY, TZ0]
INTAKE_X = 7.6
PIPE_KEYS = [(INTAKE_X, 0.02), (INTAKE_X, -1.90), (-0.9, -2.15), (-0.9, -0.55), (-2.45, -0.55)]
FAN_Z = -1.05
R_IN, R_OUT, R_SLOT, R_RIM = 0.092, 0.106, 0.110, 0.120
SUN_AZ, SUN_EL = 218.0, 40.0                     # the sun from the south-west: the section face and the west window
_sd = np.array([math.sin(math.radians(SUN_AZ)) * math.cos(math.radians(SUN_EL)),
                math.cos(math.radians(SUN_AZ)) * math.cos(math.radians(SUN_EL)), math.sin(math.radians(SUN_EL))])
SUN_DIR = -_sd
HDRI = 'kloofendal_48d_partly_cloudy_puresky'
DUSTY = (110, 138, 166)
CORAL = (244, 138, 108)
COOL = (150, 206, 246)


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


def quads(Q, n):
    """Many quads [(a, b, c, d), ...] facing n."""
    Q = np.asarray(Q, float)
    if len(Q) == 0:
        return np.zeros((0, 3, 3)), np.zeros((0, 3, 3))
    P = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])
    return oriented((P, None), n)


def cat(parts):
    parts = [p for p in parts if len(p[0])]
    return np.concatenate([p[0] for p in parts]), np.concatenate([p[1] for p in parts])


def card(inst, m, s=1.0):
    add(inst, (np.array([[[-0.5 * s, 0, -0.5 * s], [0.5 * s, 0, -0.5 * s], [0.5 * s, 0, 0.5 * s]],
                         [[-0.5 * s, 0, -0.5 * s], [0.5 * s, 0, 0.5 * s], [-0.5 * s, 0, 0.5 * s]]]),
               np.array([[[0, -1.0, 0]] * 3] * 2)), m)


def layer_of(z):
    return 'topsoil' if z > TOPSOIL else ('clay' if z > CLAY else 'gravel')


# ------------------------------------------------------------------------------------------- the pipe path (x, z) on y = 0
def fillet_path(keys, rad=0.30, step=0.02):
    K = [np.array(k, float) for k in keys]
    pts = [K[0]]
    for i in range(1, len(K) - 1):
        a, b, c = K[i - 1], K[i], K[i + 1]
        d0 = (b - a) / np.linalg.norm(b - a); d1 = (c - b) / np.linalg.norm(c - b)
        th = math.acos(float(np.clip(d0 @ d1, -1, 1)))
        if th < 1e-3:
            pts.append(b); continue
        tdist = rad * math.tan(th / 2)
        p0, p1 = b - d0 * tdist, b + d1 * tdist
        n0 = np.array([-d0[1], d0[0]])
        if n0 @ d1 < 0:
            n0 = -n0
        cen = p0 + n0 * rad
        a0 = math.atan2(*(p0 - cen)[::-1]); a1 = math.atan2(*(p1 - cen)[::-1])
        da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        pts.append(p0)
        for u in np.linspace(0, 1, 12)[1:-1]:
            ang = a0 + da * u
            pts.append(cen + rad * np.array([math.cos(ang), math.sin(ang)]))
        pts.append(p1)
    pts.append(K[-1])
    # resample evenly
    P = np.array(pts)
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    L = np.concatenate([[0], np.cumsum(seg)])
    s = np.linspace(0, L[-1], max(2, int(L[-1] / step) + 1))
    x = np.interp(s, L, P[:, 0]); z = np.interp(s, L, P[:, 1])
    return np.stack([x, z], 1), s


PATH, PATH_S = fillet_path(PIPE_KEYS)
PATH_L = float(PATH_S[-1])


def path_at(s):
    s = float(np.clip(s, 0, PATH_L))
    return np.array([np.interp(s, PATH_S, PATH[:, 0]), 0.0, np.interp(s, PATH_S, PATH[:, 1])])


def path_s_of_x(x):
    """Arc length where the main run reaches x (the run is the part after the intake riser)."""
    i = int(np.argmin(np.abs(PATH[:, 0] - x) + 10 * (PATH[:, 1] > -1.5)))
    return float(PATH_S[i])


S_FAN = float(PATH_S[int(np.argmin(np.hypot(PATH[:, 0] + 0.9, PATH[:, 1] - FAN_Z)))])
S_RUN0 = float(PATH_S[int(np.argmin(np.hypot(PATH[:, 0] - INTAKE_X, PATH[:, 1] + 1.6)))])


def slot_intervals(x, R=R_SLOT):
    """z intervals on the section face (y = 0) at x where the pipe's slot is."""
    d = np.abs(PATH[:, 0] - x)
    k = d < R
    if not k.any():
        return []
    h = np.sqrt(R * R - d[k] ** 2)
    iv = sorted(zip(PATH[k, 1] - h, PATH[k, 1] + h))
    out = [list(iv[0])]
    for a, b in iv[1:]:
        if a <= out[-1][1] + 1e-4:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def section_face(name, x0, x1, zlo, zhi, slot, y=0.0, normal=(0, -1, 0), suffix='', dx=0.025, coarse=0.4):
    """The cut face in the plane y between x0 and x1, from zlo to zhi (floats), split by soil layer, with the pipe's
    slot cut out when slot is True."""
    xs = [x0]
    while xs[-1] < x1 - 1e-6:
        x = xs[-1]
        near = slot and (PATH[:, 0].min() - 0.2 < x < PATH[:, 0].max() + 0.2)
        xs.append(min(x1, x + (dx if near else coarse)))
    Qs = {'topsoil': [], 'clay': [], 'gravel': []}
    for xa, xb in zip(xs, xs[1:]):
        xc = 0.5 * (xa + xb)
        ivs = [[zlo, zhi]]
        if slot:
            for a, b in slot_intervals(xc):
                nxt = []
                for c, d in ivs:
                    if b <= c or a >= d:
                        nxt.append([c, d]); continue
                    if a > c:
                        nxt.append([c, a])
                    if b < d:
                        nxt.append([b, d])
                ivs = nxt
        for c, d in ivs:
            for z0, z1, m in ((-99, CLAY, 'gravel'), (CLAY, TOPSOIL, 'clay'), (TOPSOIL, 99, 'topsoil')):
                lo, hi = max(c, z0), min(d, z1)
                if hi - lo > 1e-4:
                    Qs[m].append([(xa, y, lo), (xb, y, lo), (xb, y, hi), (xa, y, hi)])
    for m, Q in Qs.items():
        if Q:
            add(name, quads(Q, normal), m + suffix)


def band_face_x(ys, zlo, zhi, x, normal, name):
    for z0, z1, m in ((BZ - 9, CLAY, 'gravel'), (CLAY, TOPSOIL, 'clay'), (TOPSOIL, 0.0, 'topsoil')):
        lo, hi = max(zlo, z0), min(zhi, z1)
        if hi - lo < 1e-4:
            continue
        add(name, quad((x, ys[0], lo), (x, ys[1], lo), (x, ys[1], hi), (x, ys[0], hi), normal), m)


# ------------------------------------------------------------------------------------------- pipe geometry
def frames2d():
    T2 = np.gradient(PATH, axis=0); T2 /= np.linalg.norm(T2, axis=1, keepdims=True)
    Nn = np.stack([-T2[:, 1], T2[:, 0]], 1)
    return T2, Nn


def rib(s, amp):
    return amp * (0.5 + 0.5 * np.cos(2 * math.pi * s / 0.055))


def half_pipe(name, s0=0.0, s1=None, m_in='pipe_in', m_out='pipe', m_rim='pipe_rim'):
    """The pipe cut lengthwise by the section: the back half (y >= 0), ribbed, with flat cut rims at y = -0.003."""
    s1 = PATH_L if s1 is None else s1
    k = (PATH_S >= s0 - 1e-6) & (PATH_S <= s1 + 1e-6)
    P2, s = PATH[k], PATH_S[k]
    T2, Nn = frames2d(); Nn = Nn[k]
    phis = np.linspace(0, math.pi, 13)
    for rad_fn, m, sign in ((lambda ss: R_IN + rib(ss, 0.006), m_in, -1), (lambda ss: R_OUT - rib(ss, 0.010), m_out, 1)):
        r = rad_fn(s)
        V = np.zeros((len(s), len(phis), 3)); Nv = np.zeros_like(V)
        for j, ph_ in enumerate(phis):
            dirn = np.stack([Nn[:, 0] * math.cos(ph_), np.full(len(s), math.sin(ph_)), Nn[:, 1] * math.cos(ph_)], 1)
            V[:, j] = np.stack([P2[:, 0], np.zeros(len(s)), P2[:, 1]], 1) + dirn * r[:, None]
            Nv[:, j] = dirn * sign
        PN = gtri(V, Nv)
        # wind the triangles to match the wanted normals
        P, N = PN
        fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
        flip = np.einsum('ij,ij->i', fn, N[:, 0]) < 0
        P = P.copy(); P[flip] = P[flip][:, [0, 2, 1]]; N = N.copy(); N[flip] = N[flip][:, [0, 2, 1]]
        add(name, (P, N), m)
    # the cut rims on both sides (flat strips in the plane y = -0.003)
    rin = R_IN + rib(s, 0.006)
    for sg in (1, -1):
        V = np.zeros((len(s), 2, 3))
        a = P2 + sg * Nn * rin[:, None]; b = P2 + sg * Nn * R_RIM
        V[:, 0] = np.stack([a[:, 0], np.full(len(s), -0.003), a[:, 1]], 1)
        V[:, 1] = np.stack([b[:, 0], np.full(len(s), -0.003), b[:, 1]], 1)
        add(name, oriented(gtri(V), (0, -1, 0)), m_rim)
    return P2, Nn


def whole_pipe(name, s0, s1, m='pipe', n=14):
    k = (PATH_S >= s0 - 1e-6) & (PATH_S <= s1 + 1e-6)
    P2, s = PATH[k], PATH_S[k]
    T2, Nn = frames2d(); Nn = Nn[k]
    phis = np.linspace(0, 2 * math.pi, n + 1)
    r = R_OUT - rib(s, 0.010)
    V = np.zeros((len(s), len(phis), 3)); Nv = np.zeros_like(V)
    for j, ph_ in enumerate(phis):
        dirn = np.stack([Nn[:, 0] * math.cos(ph_), np.full(len(s), math.sin(ph_)), Nn[:, 1] * math.cos(ph_)], 1)
        V[:, j] = np.stack([P2[:, 0], np.zeros(len(s)), P2[:, 1]], 1) + dirn * r[:, None]
        Nv[:, j] = dirn
    P, N = gtri(V, Nv)
    fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    flip = np.einsum('ij,ij->i', fn, N[:, 0]) < 0
    P = P.copy(); P[flip] = P[flip][:, [0, 2, 1]]; N = N.copy(); N[flip] = N[flip][:, [0, 2, 1]]
    add(name, (P, N), m)
    for e in (0, -1):                                 # end caps (discs) so a landing segment looks solid
        c = np.array([P2[e, 0], 0.0, P2[e, 1]])
        t3 = np.array([T2[k][e, 0], 0, T2[k][e, 1]]) * (1 if e else -1)
        ring = V[e]
        tris = [(c, ring[j], ring[j + 1]) for j in range(len(ring) - 1)]
        add(name, oriented((np.array(tris), None), t3), 'pipe_rim')


# ------------------------------------------------------------------------------------------- materials
def materials():
    mat('grass', tex=3, col=srgb(116, 178, 86), p=(0.10,))
    mat('topsoil', tex=3, col=srgb(184, 158, 128), p=(0.06,))
    mat('clay', tex=3, col=srgb(222, 200, 168), p=(0.05,))
    mat('gravel', tex=3, col=srgb(214, 208, 196), p=(0.18,))
    mat('dirt_in', tex=3, col=srgb(176, 150, 118), p=(0.05,))
    mat('base', col=srgb(226, 230, 236), rough=0.9)
    mat('xline', col=srgb(250, 250, 250), rough=0.6, emis=(0.4, 0.4, 0.4))
    mat('xglow', col=srgb(200, 228, 250), rough=0.9, emis=(0.0, 0.0, 0.0))     # the x-ray depth backing (Blender only)
    mat('pipe', col=srgb(214, 218, 220), rough=0.45, f0=0.04, glossy=True)
    mat('pipe_in', col=srgb(190, 196, 200), rough=0.6)
    mat('pipe_rim', col=srgb(232, 234, 234), rough=0.5)
    mat('mesh', tex=7, col=srgb(120, 124, 130), col2=srgb(200, 204, 208), p=(0.012, 0.5, 0.0), rough=0.5)
    mat('fanm', col=srgb(242, 244, 246), rough=0.3, f0=0.04, glossy=True, emis=(0.12, 0.12, 0.13))
    mat('slab', tex=3, col=srgb(214, 214, 210), p=(0.04,))
    mat('wall_w', col=srgb(246, 246, 244), rough=0.75)
    mat('ceil', col=srgb(248, 248, 246), rough=0.85)
    mat('cut_w', col=srgb(240, 240, 238), rough=0.8)
    mat('floor', tex=1, col=srgb(222, 196, 160), col2=srgb(206, 178, 140), p=(0.16, 1.9), rough=0.6)
    mat('oak', col=srgb(214, 186, 148), rough=0.55)
    mat('oak_d', col=srgb(196, 166, 128), rough=0.6)
    mat('trim', col=srgb(232, 232, 230), rough=0.45)
    mat('alu', col=srgb(196, 200, 204), rough=0.3, f0=0.3, glossy=True)
    mat('glass', col=srgb(206, 222, 228), rough=0.05, f0=0.06, glossy=True)
    mat('sofa', col=srgb(*DUSTY), rough=0.9)
    mat('sofa_leg', col=srgb(196, 166, 128), rough=0.6)
    mat('cushion_w', col=srgb(238, 236, 230), rough=0.9)
    mat('rug', tex=7, col=srgb(236, 232, 224), col2=srgb(126, 150, 170), p=(0.34, 0.06, 0.0), rough=0.95)
    mat('throw', col=srgb(226, 214, 196), rough=0.95)
    mat('blind', col=srgb(248, 248, 246), rough=0.6)
    mat('sheer', col=srgb(250, 250, 248), rough=0.9)
    mat('stone', tex=11, col=srgb(236, 234, 230), col2=srgb(180, 178, 176), rough=0.25, f0=0.04, glossy=True)
    mat('pave', tex=3, col=srgb(226, 222, 214), p=(0.04,))
    mat('vent_d', col=srgb(200, 176, 140), rough=0.7)
    mat('ghost', col=srgb(214, 232, 246), rough=0.4)
    mat('ghost_d', col=srgb(150, 172, 192), rough=0.5)
    mat('ghost_line', col=srgb(236, 244, 250), rough=0.5, emis=(0.5, 0.55, 0.6))
    mat('air', col=srgb(*COOL), rough=0.5, emis=(0.55, 0.85, 1.25))              # Blender: coloured by position
    mat('cool', col=srgb(*COOL), rough=0.5, emis=(0.45, 0.75, 1.1))
    mat('haze', col=srgb(*CORAL), rough=0.9, emis=(0.8, 0.35, 0.22))
    mat('heat', col=srgb(*CORAL), rough=0.5, emis=(1.1, 0.5, 0.3))
    mat('bug', col=srgb(54, 56, 60), rough=0.6)
    mat('wing', col=srgb(210, 214, 220), rough=0.3)
    mat('flake', col=srgb(250, 252, 255), rough=0.9, emis=(0.3, 0.32, 0.35))
    mat('paper', col=srgb(246, 244, 238), rough=0.8)
    mat('book_c', col=srgb(92, 132, 120), rough=0.7)
    mat('pages', col=srgb(244, 240, 228), rough=0.8)
    mat('pot', col=srgb(236, 232, 224), rough=0.6)
    mat('leaf', col=srgb(92, 140, 72), rough=0.8)
    mat('lamp', col=srgb(248, 246, 240), rough=0.6, emis=(0.0, 0.0, 0.0))
    mat('sky', col=(0, 0, 0), emis=(0.78, 0.86, 0.98))
    mat('dark', col=srgb(70, 72, 76), rough=0.6)
    # cubby storage
    for nm, c in (('bx_sage', (118, 168, 120)), ('bx_blue', (86, 138, 196)), ('bx_terra', (212, 112, 80)),
                  ('bx_mustard', (230, 180, 70)), ('bx_rose', (224, 138, 148)), ('bx_white', (240, 238, 232)),
                  ('bx_teal', (54, 150, 150)), ('bx_lilac', (160, 136, 208))):
        mat(nm, col=srgb(*c), rough=0.7)
    mat('basket', col=srgb(206, 174, 126), rough=0.95)


def kit_looks():
    if ph is None or not KIT:
        return
    ph.texture('grass', 'grass_ground', tile=2.2, tint=srgb(126, 186, 92), tint_amount=0.62, detail=0.75, rough=0.95)
    ph.texture('topsoil', 'brown_mud_dry', tile=1.4, tint=srgb(184, 160, 132), tint_amount=0.85, detail=0.55, rough=0.95)
    ph.texture('clay', 'excavated_soil_wall', tile=2.4, tint=srgb(226, 206, 178), tint_amount=0.85, detail=0.55, rough=0.95)
    ph.texture('dirt_in', 'brown_mud_dry', tile=1.2, tint=srgb(170, 146, 116), tint_amount=0.85, detail=0.6, rough=0.95)
    ph.texture('gravel', 'gravel_stones', tile=0.9, tint=srgb(198, 186, 166), tint_amount=0.8, detail=1.0)
    ph.texture('slab', 'concrete_floor_02', tile=1.6, tint=srgb(214, 214, 210), tint_amount=0.92, detail=0.6, normal=0.9)
    for m, c in (('wall_w', (246, 246, 244)), ('ceil', (248, 248, 246)), ('cut_w', (240, 240, 238))):
        ph.texture(m, 'white_plaster_02', tile=2.0, tint=srgb(*c), tint_amount=0.95, detail=0.18)
    ph.texture('floor', 'laminate_floor_02', rot=90, tint=srgb(224, 202, 170), tint_amount=0.75, rough=0.9)
    ph.texture('oak', 'oak_veneer_01', tile=0.9, tint=srgb(218, 190, 152), tint_amount=0.85, rough=0.85, normal=0.6)
    ph.texture('oak_d', 'oak_veneer_01', tile=0.9, rot=90, tint=srgb(200, 170, 132), tint_amount=0.85, rough=0.85, normal=0.6)
    ph.texture('sofa', 'rough_linen', tile=0.3, tint=srgb(*DUSTY), tint_amount=0.9, detail=0.5)
    ph.shade('sofa', sheen=0.35)
    ph.texture('cushion_w', 'rough_linen', tile=0.3, tint=srgb(238, 236, 230), tint_amount=0.9, detail=0.5)
    ph.texture('throw', 'knitted_fleece', tile=0.2, tint=srgb(226, 214, 196), tint_amount=0.9, detail=0.6)
    ph.image('rug', textures.make_print('stripes', 4, [(238, 234, 226), (120, 148, 174), (222, 206, 184)]), tile=(0.9, 0.9), rough=0.95)
    ph.texture('base', 'concrete_floor_02', tile=2.4, tint=srgb(228, 232, 236), tint_amount=0.9, detail=0.5, normal=0.8)
    ph.texture('pave', 'white_sandstone_blocks_02', tile=1.2, tint=srgb(228, 224, 216), tint_amount=0.9, detail=0.45)
    ph.texture('basket', 'hessian_230', tile=0.12, tint=srgb(206, 174, 126), tint_amount=0.9, detail=0.9, normal=1.3)
    ph.texture('stone', 'marble_01', tile=1.2, tint=srgb(238, 236, 232), tint_amount=0.9, detail=0.6)
    for nm in ('bx_sage', 'bx_blue', 'bx_terra', 'bx_mustard', 'bx_rose', 'bx_white', 'bx_teal', 'bx_lilac'):
        ph.texture(nm, 'rough_linen', tile=0.25, tint=rk.MATS[rk.MATIDX[nm]][1:4], tint_amount=0.9, detail=0.5)


# ------------------------------------------------------------------------------------------- the block
def build_block():
    # lawn: everything outside the house and the trench lid
    for (x0, x1, y0, y1) in ((HX1, TX0, 0.0, TY1), (TX1, BX1, 0.0, TY1), (HX1, BX1, TY1, BY1), (BX0, HX1, HY1, BY1)):
        add('lawn', quad((x0, y0, 0.0), (x1, y0, 0.0), (x1, y1, 0.0), (x0, y1, 0.0), (0, 0, 1)), 'grass')
    # the section face: static parts
    section_face('sec', BX0, -2.75, BZ, SLAB0, False)                    # under the house (no pipe)
    section_face('sec_a', -2.75, HX1, BZ, SLAB0, False)                  # under the house east edge: before the pipe
    section_face('sec_b', -2.75, HX1, BZ, SLAB0, True)                   # ... and with it (hook, after the backfill)
    section_face('sec_a', HX1, TX0, BZ, 0.0, False)
    section_face('sec_b', HX1, TX0, BZ, 0.0, True)
    section_face('sec', TX0, TX1, BZ, TZ0, False)                        # below the trench
    section_face('sec', TX1, BX1, BZ, 0.0, False)
    band_face_x((BY0, BY1), BZ, 0.0, BX1, (1, 0, 0), 'sec')
    band_face_x((BY0, BY1), BZ, 0.0, BX0, (-1, 0, 0), 'sec')
    section_face('sec', BX0, BX1, BZ, 0.0, False, y=BY1, normal=(0, 1, 0))
    # the trench's dug faces (seen only while it is open)
    add('trench', quad((TX0, TY1, TZ0), (TX1, TY1, TZ0), (TX1, TY1, 0.0), (TX0, TY1, 0.0), (0, -1, 0)), 'dirt_in')
    add('trench', quad((TX0, 0, TZ0), (TX1, 0, TZ0), (TX1, TY1, TZ0), (TX0, TY1, TZ0), (0, 0, 1)), 'dirt_in')
    add('trench', quad((TX0, 0, TZ0), (TX0, TY1, TZ0), (TX0, TY1, 0), (TX0, 0, 0), (1, 0, 0)), 'dirt_in')
    add('trench', quad((TX1, 0, TZ0), (TX1, TY1, TZ0), (TX1, TY1, 0), (TX1, 0, 0), (-1, 0, 0)), 'dirt_in')
    # the x-ray depth backing: a soft gradient plane inside the block (visible only through the faded section)
    add('xglow', quad((BX0 + 0.05, 1.6, BZ + 0.05), (BX1 - 0.05, 1.6, BZ + 0.05), (BX1 - 0.05, 1.6, -0.05),
                      (BX0 + 0.05, 1.6, -0.05), (0, -1, 0)), 'xglow')
    # crisp layer lines on the section face (shown with the x-ray)
    for z in (TOPSOIL, CLAY):
        add('xline', quad((BX0, -0.006, z - 0.012), (BX1, -0.006, z - 0.012), (BX1, -0.006, z + 0.012), (BX0, -0.006, z + 0.012), (0, -1, 0)), 'xline')
    # the pale ground round the block
    add('base', quad((-90, -90, BZ - 0.02), (90, -90, BZ - 0.02), (90, 90, BZ - 0.02), (-90, 90, BZ - 0.02), (0, 0, 1)), 'base')


TBLOCKS = []                                      # dict(name, i, k, x0, x1, z0, z1)


def build_trench_blocks():
    """The soil that fills the trench: 7 columns x 4 layers. Each block has a plain front face (before the pipe) and a
    slotted one (after the backfill), a top, and sides that show only while it flies."""
    for i in range(len(TCOLS) - 1):
        x0, x1 = TCOLS[i], TCOLS[i + 1]
        for k in range(len(TLAYERS) - 1):
            z1, z0 = TLAYERS[k], TLAYERS[k + 1]
            nm = f'tb{i}_{k}'
            section_face(nm, x0, x1, z0, z1, False)
            section_face(nm + 's', x0, x1, z0, z1, True)
            m_side = layer_of(0.5 * (z0 + z1))
            if k == 0:                                # the lawn lid (notched round the intake post)
                for nm_, notch in ((nm, False), (nm + 's', True)):
                    Q = []
                    xs = np.arange(x0, x1 + 1e-6, 0.03 if (notch and x0 - 0.2 < INTAKE_X < x1 + 0.2) else (x1 - x0))
                    for xa, xb in zip(xs, xs[1:]):
                        xc = 0.5 * (xa + xb)
                        y0 = math.sqrt(max(0.0, 0.17 ** 2 - (xc - INTAKE_X) ** 2)) if notch and abs(xc - INTAKE_X) < 0.17 else 0.0
                        Q.append([(xa, y0, z1), (xb, y0, z1), (xb, TY1, z1), (xa, TY1, z1)])
                    add(nm_, quads(Q, (0, 0, 1)), 'grass')
            sides = nm + 'x'
            add(sides, quad((x0, TY1, z0), (x1, TY1, z0), (x1, TY1, z1), (x0, TY1, z1), (0, 1, 0)), m_side)
            add(sides, quad((x0, 0, z0), (x1, 0, z0), (x1, TY1, z0), (x0, TY1, z0), (0, 0, -1)), m_side)
            add(sides, quad((x0, 0, z0), (x0, TY1, z0), (x0, TY1, z1), (x0, 0, z1), (-1, 0, 0)), m_side)
            add(sides, quad((x1, 0, z0), (x1, TY1, z0), (x1, TY1, z1), (x1, 0, z1), (1, 0, 0)), m_side)
            if k > 0:
                add(sides, quad((x0, 0, z1), (x1, 0, z1), (x1, TY1, z1), (x0, TY1, z1), (0, 0, 1)), m_side)
            TBLOCKS.append(dict(name=nm, i=i, k=k, x0=x0, x1=x1, z0=z0, z1=z1))


PIPE_SEGS = []                                    # (name, s0, s1)


def build_pipe():
    half_pipe('pipe')                             # the cut pipe (hook, and after the backfill)
    # the end under the slab: a flat cap and a rim disc over the slot's round end
    e = PATH[-1]
    add('pipe', quad((e[0], 0.0, e[1] - R_RIM), (e[0], 0.0, e[1] + R_RIM), (e[0], R_RIM, e[1] + R_RIM), (e[0], R_RIM, e[1] - R_RIM), (1, 0, 0)), 'pipe_rim')
    ang = np.linspace(math.pi / 2, 3 * math.pi / 2, 13)
    tris = [((e[0], -0.003, e[1]), (e[0] + R_RIM * math.cos(a), -0.003, e[1] + R_RIM * math.sin(a)),
             (e[0] + R_RIM * math.cos(b), -0.003, e[1] + R_RIM * math.sin(b))) for a, b in zip(ang, ang[1:])]
    add('pipe', oriented((np.array(tris), None), (0, -1, 0)), 'pipe_rim')
    # the hidden duct from the slab end up into the vent (seen only in x-ray)
    add('duct', tube([(e[0], 0.08, e[1]), (e[0], 0.75, e[1]), (e[0], 0.75, FLOOR + 0.05)], R_OUT, n=12), 'pipe')
    # whole pipe sections that land in the open trench (swapped for the cut pipe at the backfill)
    s_house = float(PATH_S[int(np.argmin(np.abs(PATH[:, 0] - TX0) + 10 * (PATH[:, 1] < -0.8)))])
    cuts = [0.0, 1.3] + list(np.linspace(S_RUN0 + 0.6, path_s_of_x(-0.9) - 0.2, 6)) + [s_house]
    for k, (a, b) in enumerate(zip(cuts, cuts[1:])):
        nm = f'pw{k}'
        whole_pipe(nm, a, b)
        PIPE_SEGS.append((nm, a, b))
    # the fan in the house-end riser (a hub and five blades; the shader clips what is in front of the section)
    zc = FAN_Z
    add('fan', lathe([(0, zc - 0.035), (0.03, zc - 0.035), (0.03, zc + 0.035), (0, zc + 0.035)], n=16, c=(-0.9, 0.0)), 'fanm')
    for b in range(5):
        a = 2 * math.pi * b / 5
        Mb = T(-0.9, 0.0, zc) @ R('z', a) @ R('x', math.radians(28))
        add('fan', xform(rbox((0.052, 0, 0), (0.078, 0.062, 0.008), 0.003), Mb), 'fanm')
    add('fan', box(-0.9 - 0.006, 0.0, zc - 0.006, -0.9 + 0.006, R_IN, zc + 0.006), 'pipe_in')       # the strut
    # the intake post at the east end of the lawn (cut open by the section too): a hollow stem, a mesh band, a cap
    c = (INTAKE_X, 0.0)
    add('intake', lathe([(R_IN, 0.0), (0.17, 0.0), (0.17, 0.86), (R_IN, 0.86)], n=24, c=c, a0=0.0, a1=math.pi), 'pipe')
    add('intake', lathe([(R_IN, 0.86), (R_IN, 0.0)], n=24, c=c, a0=0.0, a1=math.pi), 'pipe_in')
    for sg in (1, -1):
        add('intake', quad((INTAKE_X + sg * R_IN, -0.003, 0.0), (INTAKE_X + sg * 0.17, -0.003, 0.0), (INTAKE_X + sg * 0.17, -0.003, 0.86),
                           (INTAKE_X + sg * R_IN, -0.003, 0.86), (0, -1, 0)), 'pipe_rim')
    add('intake', lathe([(0.20, 0.86), (0.20, 0.99)], n=24, c=c, a0=0.0, a1=math.pi), 'mesh')
    prof = [(0.0, 1.16), (0.12, 1.15), (0.24, 1.11), (0.33, 1.05), (0.36, 0.99), (0.0, 0.99)]
    add('intake', lathe(prof, n=28, c=c, a0=0.0, a1=math.pi), 'pipe')
    pts = [(INTAKE_X + r, z) for r, z in prof[:-1]] + [(INTAKE_X - r, z) for r, z in prof[-2:0:-1]]
    tris = [((INTAKE_X, -0.003, 1.07), (a[0], -0.003, a[1]), (b[0], -0.003, b[1])) for a, b in zip(pts, pts[1:] + pts[:1])]
    add('intake', oriented((np.array(tris), None), (0, -1, 0)), 'pipe_rim')


# ------------------------------------------------------------------------------------------- the house and the room
def build_house():
    y0, y1 = 0.0, HY1
    add('house', box(SLAB0 * 0 + HX0, y0, SLAB0, HX1, y1, FLOOR - 0.02), 'slab')
    add('house', box(RX0, y0, FLOOR - 0.02, RX1, RY1, FLOOR), 'floor')
    add('house', box(RX0, RY1, FLOOR - 0.02, RX1, y1, ROOF - 0.24), 'wall_w')                # north wall
    # east wall with the glass door opening
    add('house', box(RX1, y0, FLOOR - 0.02, HX1, DOOR_Y0, ROOF - 0.24), 'wall_w')
    add('house', box(RX1, DOOR_Y1, FLOOR - 0.02, HX1, y1, ROOF - 0.24), 'wall_w')
    add('house', box(RX1, DOOR_Y0, DOOR_Z1, HX1, DOOR_Y1, ROOF - 0.24), 'wall_w')
    add('house', box(HX0 - 0.35, y0, ROOF - 0.24, HX1 + 0.55, y1 + 0.35, ROOF), 'ceil')     # roof slab (its underside is the ceiling)
    # the west window (above the sofa) with a white blind of slats
    wy0, wy1, wz0, wz1 = 2.05, 3.45, 1.32, 2.48
    # the west wall, built round the window
    for (ya, yb, za, zb) in ((0.0, wy0, FLOOR - 0.02, ROOF - 0.24), (wy1, HY1, FLOOR - 0.02, ROOF - 0.24),
                             (wy0, wy1, FLOOR - 0.02, wz0), (wy0, wy1, wz1, ROOF - 0.24)):
        add('house', box(HX0, ya, za, RX0, yb, zb), 'wall_w')
    add('house', box(HX0 + 0.06, wy0, wz0 - 0.03, RX0 + 0.04, wy1, wz0), 'trim')              # sill
    add('glass', quad((HX0 + 0.07, wy0, wz0), (HX0 + 0.07, wy1, wz0), (HX0 + 0.07, wy1, wz1), (HX0 + 0.07, wy0, wz1), (1, 0, 0)), 'glass')
    for k, z in enumerate(np.arange(wz0 + 0.07, wz1 - 0.02, 0.075)):
        P, N = box(RX0 + 0.03, wy0 + 0.03, -0.004, RX0 + 0.034, wy1 - 0.03, 0.004)
        add('blind', xform((P, N), T(0, 0, z) @ about((RX0 + 0.032, 0, 0), R('y', math.radians(-62)))), 'blind')
    add('blind', box(RX0 + 0.01, wy0 + 0.01, wz1 - 0.05, RX0 + 0.06, wy1 - 0.01, wz1), 'trim')
    # the glass door: a fixed north pane and a sliding south pane (single-surface glass, slim frames)
    fx = RX1 + 0.07
    add('house', box(RX1 + 0.04, DOOR_Y0, FLOOR - 0.02, HX1 - 0.02, DOOR_Y1, FLOOR + 0.02), 'alu')
    add('house', box(RX1 + 0.04, DOOR_Y0, DOOR_Z1 - 0.04, HX1 - 0.02, DOOR_Y1, DOOR_Z1), 'alu')
    for nm, xa, ya in (('dfix', fx + 0.05, DOOR_Y0 + PANE), ('dslide', fx, DOOR_Y0)):
        yb = ya + PANE
        add(nm, box(xa - 0.02, ya, FLOOR + 0.02, xa + 0.02, ya + 0.045, DOOR_Z1 - 0.04), 'alu')
        add(nm, box(xa - 0.02, yb - 0.045, FLOOR + 0.02, xa + 0.02, yb, DOOR_Z1 - 0.04), 'alu')
        add(nm, box(xa - 0.02, ya + 0.045, FLOOR + 0.02, xa + 0.02, yb - 0.045, FLOOR + 0.08), 'alu')
        add(nm, box(xa - 0.02, ya + 0.045, DOOR_Z1 - 0.10, xa + 0.02, yb - 0.045, DOOR_Z1 - 0.04), 'alu')
        add(nm + 'g', quad((xa, ya + 0.045, FLOOR + 0.08), (xa, yb - 0.045, FLOOR + 0.08), (xa, yb - 0.045, DOOR_Z1 - 0.10),
                           (xa, ya + 0.045, DOOR_Z1 - 0.10), (-1, 0, 0)), 'glass')
    add('dslide', box(fx - 0.05, DOOR_Y0 + 0.06, 1.0, fx - 0.02, DOOR_Y0 + 0.09, 1.25), 'alu')     # the handle
    # the wall vent (light-wood slatted box, dark inside)
    x0, x1, vy0, vy1, z0, z1 = VENT
    add('vent', box(x0, vy0, z0, x1, vy0 + 0.03, z1), 'oak')
    add('vent', box(x0, vy1 - 0.03, z0, x1, vy1, z1), 'oak')
    add('vent', box(x0, vy0 + 0.03, z1 - 0.03, x1, vy1 - 0.03, z1), 'oak')
    add('vent', box(x0, vy0 + 0.03, z0, x1, vy1 - 0.03, z0 + 0.03), 'oak')
    add('vent', quad((x0 + 0.08, vy0, z0), (x0 + 0.08, vy1, z0), (x0 + 0.08, vy1, z1), (x0 + 0.08, vy0, z1), (-1, 0, 0)), 'vent_d')
    for z in np.linspace(z0 + 0.06, z1 - 0.06, 6):
        P, N = box(x0 - 0.002, vy0 + 0.03, -0.012, x0 + 0.05, vy1 - 0.03, 0.012)
        add('vent', xform((P, N), T(0, 0, z) @ about((x0, 0, 0), R('y', math.radians(-20)))), 'oak')
    # the meter box on the exterior east wall (a real one, plain) is not shown: the ghost meter carries it


def build_room():
    # the sofa against the west wall (dusty blue), facing east
    sx0, sx1, sy0, sy1 = RX0 + 0.02, RX0 + 0.94, 1.55, 3.95
    for sy in (sy0 + 0.08, sy1 - 0.08):
        for sx in (sx0 + 0.1, sx1 - 0.08):
            add('sofa', box(sx - 0.025, sy - 0.025, FLOOR, sx + 0.025, sy + 0.025, FLOOR + 0.10), 'sofa_leg')
    add('sofa', rbox((0.5 * (sx0 + sx1), 0.5 * (sy0 + sy1), FLOOR + 0.24), (sx1 - sx0, sy1 - sy0, 0.28), 0.05), 'sofa')
    for k in range(2):                                 # seat cushions
        ya = sy0 + 0.17 + k * 1.03
        add('sofa', rbox((sx0 + 0.52, ya + 0.515, FLOOR + 0.445), (0.76, 1.01, 0.15), 0.06), 'sofa')
        add('sofa', rbox((sx0 + 0.15, ya + 0.515, FLOOR + 0.70), (0.22, 0.98, 0.50), 0.09), 'sofa')   # back cushions
    for sy in (sy0 + 0.09, sy1 - 0.09):                # arms
        add('sofa', rbox((0.5 * (sx0 + sx1), sy, FLOOR + 0.42), (sx1 - sx0, 0.18, 0.40), 0.07), 'sofa')
    add('sofa', rbox((sx0 + 0.20, sy1 - 0.45, FLOOR + 0.78), (0.14, 0.42, 0.40), 0.08), 'cushion_w')
    add('sofa', rbox((sx0 + 0.28, sy0 + 0.40, FLOOR + 0.62), (0.40, 0.55, 0.05), 0.02), 'throw')
    # the rug (a muted stripe) and a round stone coffee table
    add('rug', box(-8.1, 1.2, FLOOR, -4.9, 4.3, FLOOR + 0.012), 'rug')
    add('table', lathe([(0, FLOOR + 0.40), (0.42, FLOOR + 0.40), (0.42, FLOOR + 0.43), (0, FLOOR + 0.43)], n=36, c=(-7.2, 2.75)), 'stone')
    add('table', lathe([(0.0, FLOOR), (0.14, FLOOR), (0.10, FLOOR + 0.40), (0.0, FLOOR + 0.40)], n=20, c=(-7.2, 2.75)), 'oak')
    # the packed cubby wall (light oak) along the north wall
    cx0, cx1, cy0, cy1, cz0, cz1 = -8.85, -3.55, RY1 - 0.40, RY1, FLOOR, FLOOR + 2.40
    ncol, nrow = 8, 5
    xs = np.linspace(cx0, cx1, ncol + 1); zs = np.linspace(cz0 + 0.06, cz1, nrow + 1)
    t = 0.025
    add('cubby', box(cx0, cy0, cz0, cx1, cy1, cz0 + 0.06), 'oak_d')            # plinth
    add('cubby', box(cx0, cy1 - 0.01, cz0, cx1, cy1, cz1), 'oak')              # back
    for x in xs:
        add('cubby', box(x - t / 2, cy0, cz0 + 0.06, x + t / 2, cy1 - 0.01, cz1), 'oak')
    for z in zs:
        for xa, xb in zip(xs, xs[1:]):
            add('cubby', box(xa + t / 2, cy0, z - t / 2, xb - t / 2, cy1 - 0.01, z + t / 2), 'oak')
    rng = np.random.default_rng(5)
    boxes = ['bx_sage', 'bx_blue', 'bx_terra', 'bx_mustard', 'bx_rose', 'bx_white', 'bx_teal', 'bx_lilac']
    plants = []
    for i in range(ncol):
        for j in range(nrow):
            xa, xb = xs[i] + t / 2 + 0.012, xs[i + 1] - t / 2 - 0.012
            za, zb = zs[j] + t / 2, zs[j + 1] - t / 2
            w, h = xb - xa, zb - za
            kind = (i * 3 + j * 5) % 6
            if (i, j) in ((1, 4), (6, 2)):
                plants.append((0.5 * (xa + xb), cy0 + 0.2, za)); kind = -1
            if kind in (0, 3):                         # a fabric storage box (front a touch proud)
                m = boxes[(i + 2 * j) % len(boxes)]
                add('cubby', rbox((0.5 * (xa + xb), cy0 + 0.19, za + 0.42 * h), (w - 0.02, 0.36, 0.84 * h), 0.02), m)
                add('cubby', rbox((0.5 * (xa + xb), cy0 + 0.005, za + 0.62 * h), (0.10, 0.012, 0.03), 0.006), 'oak_d')
            elif kind in (1, 4) and kp is not None:    # books with plain spines
                n = int(w / 0.03)
                end = kp.books('cubby', xa + 0.01, cy0 + 0.04, za, n - 2, rng, along='x', depth=0.26, h=(0.20, min(0.34, h - 0.03)))
                if kind == 4 and xb - end > 0.06:
                    add('cubby', rbox((0.5 * (end + xb), cy0 + 0.2, za + 0.06), (min(0.09, xb - end - 0.01), 0.09, 0.12), 0.02), 'pot')
            elif kind in (1, 4):
                add('cubby', box(xa + 0.01, cy0 + 0.04, za, xb - 0.01, cy0 + 0.30, za + 0.26), 'bx_blue')
            elif kind == 2:                            # a woven basket
                add('cubby', rbox((0.5 * (xa + xb), cy0 + 0.20, za + 0.36 * h), (w - 0.03, 0.34, 0.72 * h), 0.03), 'basket')
            elif kind == 5:                            # jars, a small box and a bowl
                if kp is not None:
                    kp.jar('cubby', (xa + 0.10, cy0 + 0.16, za), 0.05, 0.18, ['pasta', 'beans', 'candy', 'lentils'][(i + j) % 4])
                    kp.jar('cubby', (xa + 0.24, cy0 + 0.16, za), 0.045, 0.14, ['rice', 'coffee', 'pasta', 'candy'][(i + j) % 4])
                    kp.boxed('cubby', (xb - 0.12, cy0 + 0.18, za), (0.16, 0.10, min(0.26, h - 0.04)), 'geo', 'pastel', i + j)
                else:
                    add('cubby', box(xa + 0.02, cy0 + 0.06, za, xb - 0.02, cy0 + 0.30, za + 0.2), 'bx_rose')
    # a sideboard-height oak bench under the cubbies' east end, a floor lamp, a plant by the door
    add('lampst', tube([(-3.0, 4.9, FLOOR), (-3.0, 4.9, FLOOR + 1.45)], 0.012, n=8), 'oak_d')
    add('lampst', lathe([(0, FLOOR), (0.16, FLOOR), (0.16, FLOOR + 0.02), (0, FLOOR + 0.02)], n=20, c=(-3.0, 4.9)), 'oak_d')
    add('lampst', lathe([(0.10, FLOOR + 1.62), (0.20, FLOOR + 1.36), (0.21, FLOOR + 1.36)], n=24, c=(-3.0, 4.9)), 'lamp')
    # the sheer curtain beside the glass door (6 strips that flutter)
    for k in range(6):
        ya = DOOR_Y0 - 0.62 + k * 0.10
        add(f'cur{k}', box(RX1 - 0.16, ya, FLOOR + 0.04, RX1 - 0.15, ya + 0.10, DOOR_Z1 + 0.25), 'sheer')
    add('curtrack', box(RX1 - 0.19, DOOR_Y0 - 0.70, DOOR_Z1 + 0.25, RX1 - 0.12, DOOR_Y1 + 0.2, DOOR_Z1 + 0.28), 'trim')
    return plants


def build_garden():
    # the stone path from the door to the lawn, a little paved terrace
    add('path', box(HX1, DOOR_Y0 - 0.2, 0.0, HX1 + 1.6, DOOR_Y1 + 0.2, 0.04), 'pave')
    for k, x in enumerate(np.arange(HX1 + 2.1, 6.6, 0.95)):
        add('path', rbox((x, 2.9 + 0.12 * math.sin(k * 1.9), 0.018), (0.62, 0.48, 0.035), 0.01), 'pave')


# ------------------------------------------------------------------------------------------- fx pieces
N_AIR = 70                                         # air bits travelling along the pipe
N_PUFF = 36                                        # cool puff / streaks out of the vent
N_HAZE = 10                                        # warm haze cards in the room
N_HEAT = 24                                        # small warm motes in the room (and over the lawn)
N_BUG = 40
N_FLAKE = 120
N_SHAKE = 6


def build_fx():
    for k in range(N_AIR):
        add(f'air{k}', ellipsoid((0, 0, 0), (0.062, 0.062, 0.062), 8), 'air')
    for k in range(N_PUFF):
        add(f'puff{k}', ellipsoid((0, 0, 0), (0.15, 0.035, 0.035), 8), 'cool')
    for k in range(N_HAZE):
        if BLENDER_RUN:
            card(f'haze{k}', 'haze')
        else:
            add(f'haze{k}', ellipsoid((0, 0, 0), (0.5, 0.05, 0.5), 8), 'haze')
    for k in range(N_HEAT):
        add(f'heat{k}', ellipsoid((0, 0, 0), (0.026, 0.026, 0.026), 6), 'heat')
    for k in range(N_BUG):
        add(f'bug{k}', ellipsoid((0, 0, 0), (0.010, 0.016, 0.009), 6), 'bug')
        add(f'bug{k}', ellipsoid((-0.012, -0.002, 0.008), (0.012, 0.006, 0.002), 5), 'wing')
        add(f'bug{k}', ellipsoid((0.012, -0.002, 0.008), (0.012, 0.006, 0.002), 5), 'wing')
    for k in range(N_FLAKE):
        if BLENDER_RUN:
            card(f'flk{k}', 'flake', 1.0)
        else:
            add(f'flk{k}', ellipsoid((0, 0, 0), (0.02, 0.02, 0.02), 5), 'flake')
    # the ghost air conditioner (an outdoor box with a round fan grille, no logo, no display) on the east facade
    gx = HX1 + 0.01
    gy0, gy1, gz0, gz1 = 4.45, 5.35, 0.55, 1.25
    add('ghost_ac', box(gx, gy0, gz0, gx + 0.34, gy1, gz1), 'ghost')
    ang = np.linspace(0, 2 * math.pi, 25)
    cy_, cz_ = 0.5 * (gy0 + gy1) - 0.08, 0.5 * (gz0 + gz1)
    tris = [((gx + 0.343, cy_, cz_), (gx + 0.343, cy_ + 0.26 * math.cos(a), cz_ + 0.26 * math.sin(a)),
             (gx + 0.343, cy_ + 0.26 * math.cos(b), cz_ + 0.26 * math.sin(b))) for a, b in zip(ang, ang[1:])]
    add('ghost_ac', oriented((np.array(tris), None), (1, 0, 0)), 'ghost_d')
    for b in range(4):                                # the fan blades behind the grille
        add('ghost_fan', xform(box(-0.004, -0.035, 0.0, 0.004, 0.035, 0.23), T(gx + 0.35, cy_, cz_) @ R('x', b * math.pi / 2)), 'ghost')
    add('ghost_ac', tube([(gx + 0.17, gy1 - 0.12, gz1), (gx + 0.17, gy1 - 0.12, gz1 + 0.5), (gx + 0.1, gy1 + 0.25, gz1 + 0.6),
                          (gx + 0.06, 5.60, 1.45)], 0.03, n=8), 'ghost')
    # the ghost meter (a box with a round window and a spinning disc), further along the facade, and its cable
    mz = 1.55
    add('ghost_meter', box(gx, 5.55, mz - 0.20, gx + 0.14, 5.95, mz + 0.20), 'ghost')
    add('ghost_disc', lathe([(0.0, -0.004), (0.14, -0.004), (0.14, 0.004), (0.0, 0.004)], n=32), 'ghost_d')
    add('ghost_disc', box(0.02, -0.02, 0.004, 0.14, 0.02, 0.010), 'ghost_line')
    for k in range(N_SHAKE):                          # the rattle lines (soft arcs beside the box)
        a0 = np.linspace(-0.5, 0.5, 8)
        pts = [(0.0, 0.16 * math.sin(a), 0.16 * math.cos(a)) for a in a0]
        add(f'shk{k}', tube(pts, 0.008, n=6), 'ghost_line')
    # the book (she fans herself with it in the heat, and reads it after)
    add('book', box(-0.11, -0.075, -0.012, 0.11, 0.075, 0.012), 'book_c')
    add('book', box(-0.105, -0.072, 0.012, 0.105, 0.072, 0.016), 'pages')


LOOK = dict(skin=(224, 186, 158), top=(150, 176, 146), bottom=(236, 232, 224), shoes=(232, 226, 214), sole=(214, 206, 192),
            hair=(78, 56, 42), hair_style='long', sleeves='short')
WM = None


def build():
    global WM
    materials()
    build_block()
    build_trench_blocks()
    build_pipe()
    build_house()
    plants = build_room()
    build_garden()
    build_fx()
    if not BLENDER_RUN:
        for bb in (box(-400, 600, -40, 400, 602, 300), box(-400, -602, -40, 400, -600, 300), box(-402, -600, -40, -400, 600, 300),
                   box(400, -600, -40, 402, 600, 300), box(-400, -600, 298, 400, 600, 300)):
            add('skybox', bb, 'sky')
    add('_t', (np.array([[[0, 0, -60.0], [0.001, 0, -60.0], [0, 0.001, -60.0]]]), np.array([[[0, 0, 1.0]] * 3])), 'base')
    WM = fg.Person('wm', 'woman', look=LOOK).build('stand', at=(-6.0, 2.6, 90.0), floor=FLOOR)
    if ph is not None and KIT:
        kit_looks()
        ph.model('tree0', 'island_tree_02', at=(4.6, 8.6, 0.0), height=4.2, yaw=30, proxy_mat='leaf')
        ph.model('tree1', 'tree_small_02', at=(1.2, 10.2, 0.0), height=3.4, yaw=200, proxy_mat='leaf')
        ph.model('shrub0', 'shrub_02', at=(-1.4, 6.9, 0.0), height=0.9, yaw=60, proxy_mat='leaf')
        ph.model('plant0', 'potted_plant_04', at=(-2.75, 4.65, FLOOR), height=1.05, yaw=20, proxy_mat='leaf')
        for k, (x, y, z) in enumerate(plants):
            ph.model(f'cplant{k}', 'potted_plant_01', at=(x, y, z), height=0.30, yaw=40 * k, proxy_mat='leaf')
        ph.credits(HERE)
    else:
        add('tree0', lathe([(0.0, 1.2), (1.4, 2.2), (0.0, 4.2)], n=10, c=(4.6, 8.6)), 'leaf')
        add('tree1', lathe([(0.0, 1.0), (1.0, 1.8), (0.0, 3.4)], n=10, c=(1.2, 10.2)), 'leaf')


# ------------------------------------------------------------------------------------------- beat sheet (seconds)
VO = [(0.08, 2.88), (3.10, 6.89), (7.11, 10.85), (11.06, 15.48), (15.70, 19.41), (19.63, 24.14), (24.61, 28.90),
      (29.12, 33.06), (33.28, 36.89)]
HOOK_END = 2.06                                   # the hook's x-ray and pipe until the cut into the room ...
HOOK_ROOM = 3.02                                  # ... and the payoff room until the rewind
DOOR_OPEN = (5.05, 5.55)                          # she slides the door open ...
DOOR_SHUT = (6.25, 6.65)                          # ... and shut
BUGS = (5.30, 6.70)
GHOST = (7.10, 10.55)                             # the ghost fades in .. out
LID_T0, LID_DT = 11.12, 0.085                     # the lawn lid tiles lift
DIG_T = (11.95, 12.25, 12.55)                     # the trench steps down (layers 1..3)
PIPE_T0, PIPE_DT = 12.85, 0.17                    # pipe sections land
POST_T = 14.25                                    # the intake post rises
FILL_T = (14.70, 14.92, 15.12, 15.34)             # backfill: layer 3, 2, 1, then the lid
XRAY = (15.70, 16.00)                             # the section fades see-through (and stays until the money shot ends)
XRAY_OFF = (24.30, 24.50)
MONEY = (19.55, 24.40)                            # half-speed flow
PAYOFF = 24.61
SNOW = (29.15, 29.90)                             # snow falls, the lawn dusts white
WINTER_END = 33.20
FINAL_T = 35.80


# ------------------------------------------------------------------------------------------- camera
def P_(x, y, z, yaw, pitch, vf=60.0):
    return dict(pos=(x, y, z), yaw=yaw, pitch=pitch, vf=vf)


def look(x, y, z, tx, ty, tz, vf=60.0):
    dx, dy, dz = tx - x, ty - y, tz - z
    return P_(x, y, z, math.degrees(math.atan2(dx, dy)), math.degrees(math.atan2(dz, math.hypot(dx, dy))), vf)


# (t0, t1, (start, end), hard cut into this station)
ST = [
    (0.00, 0.80, (look(10.6, -2.6, 1.3, 1.65, 1.86, -0.8, 72), look(9.6, -2.0, 0.9, 1.4, 1.6, -1.1, 70)), False),       # 0 hook: house, pipe, garden
    (0.80, 1.45, (look(9.0, -1.7, 1.9, 7.6, 0.2, 0.5, 56), look(8.6, -1.5, 0.8, 7.6, 0.2, -0.5, 56)), True),           # 1 coral air into the intake
    (1.45, 2.06, (look(5.2, -1.15, -1.55, 2.0, 0.8, -2.05, 54), look(0.6, -1.15, -1.55, -2.6, 0.8, -1.6, 54)), True),   # 2 chase along the pipe
    (2.06, 3.02, (look(-5.6, 0.45, 0.75, -2.4, 0.9, 0.40, 60), look(-5.0, 0.55, 0.70, -2.4, 0.9, 0.42, 60)), True),    # 3 the vent puff
    (3.02, 3.95, (look(-3.6, 0.30, 1.75, -7.8, 3.9, 1.0, 56), look(-4.6, 0.55, 1.50, -7.8, 3.9, 1.0, 54)), True),      # 4 the hot room
    (3.95, 4.85, (look(-6.3, 1.0, 1.20, -8.7, 2.8, 1.0, 54), look(-6.7, 1.45, 1.10, -8.7, 2.7, 1.0, 52)), True),       # 5 she fans herself
    (4.85, 5.95, (look(-3.95, 4.45, 1.55, -2.3, 2.2, 1.15, 60), look(-3.5, 3.9, 1.45, -2.3, 2.2, 1.15, 60)), True),     # 6 the door opens
    (5.95, 7.04, (look(-6.0, 3.9, 1.75, -2.6, 2.3, 1.15, 60), look(-5.2, 3.3, 1.55, -2.6, 2.3, 1.15, 60)), True),      # 7 bugs, door shuts
    (7.04, 7.90, (look(3.6, 2.0, 1.6, -2.0, 4.9, 1.0, 50), look(2.8, 2.7, 1.45, -2.0, 4.9, 0.95, 48)), True),          # 8 ghost AC fades on
    (7.90, 8.75, (look(1.0, 2.9, 0.65, -1.8, 4.8, 0.95, 52), look(0.6, 3.5, 0.75, -1.8, 4.8, 0.95, 52)), True),        # 9 low on the rattling AC
    (8.75, 9.50, (look(2.6, 4.4, 1.8, -2.0, 5.3, 1.3, 46), look(2.0, 5.1, 1.8, -2.0, 5.5, 1.35, 44)), True),          # 10 the cable to the meter
    (9.50, 10.00, (look(0.3, 4.9, 1.7, -2.0, 5.75, 1.5, 48), look(-0.1, 5.2, 1.65, -2.0, 5.75, 1.5, 48)), True),      # 11 the meter spins
    (10.00, 10.98, (look(4.4, 0.4, 2.4, -2.4, 4.2, 1.0, 54), look(5.6, -0.8, 3.0, -2.4, 4.2, 1.0, 56)), True),         # 12 the ghosts fade
    (10.98, 12.78, (look(11.8, -6.6, 5.6, 3.2, 1.6, -0.8, 52), look(10.0, -8.0, 4.6, 3.0, 1.4, -1.0, 52)), True),      # 13 lid lifts, trench steps
    (12.78, 14.20, (look(7.2, -2.6, 4.2, 4.8, 0.6, -1.6, 56), look(2.8, -2.6, 3.9, 0.6, 0.6, -1.7, 56)), True),        # 14 pipe sections land
    (14.20, 15.62, (look(10.6, -3.2, 1.6, 7.2, 0.8, 0.0, 54), look(9.2, -4.6, 2.4, 5.6, 0.8, -0.6, 54)), True),        # 15 intake rises, backfill
    (15.62, 16.90, (look(12.6, -8.4, 3.2, 2.6, 1.0, -1.2, 50), look(10.4, -9.4, 2.0, 2.0, 1.0, -1.3, 50)), True),      # 16 x-ray rises (oblique wide)
    (16.90, 18.20, (look(-4.6, -6.6, 1.0, 3.2, 0.8, -1.3, 50), look(-3.2, -7.4, 0.5, 3.6, 0.8, -1.4, 50)), True),        # 17 her on the lawn above the 2 m
    (18.20, 19.55, (look(4.2, -5.6, -0.4, 3.2, 0.8, -1.5, 50), look(3.8, -4.6, -0.8, 3.0, 0.8, -1.7, 50)), True),     # 18 push down to the pipe
    (19.55, 22.60, (look(8.7, -1.35, 0.35, 6.9, 0.5, -1.0, 50), look(1.8, -1.45, -1.25, -0.4, 0.5, -2.0, 50)), True),      # 19 money: one wide slide, intake to house
    (22.60, 24.40, (look(-0.45, -0.72, -0.40, -0.9, 0.05, -1.05, 58), look(-0.55, -0.70, -0.10, -0.9, 0.05, -0.70, 58)), True),  # 20 the fan, up into the house
    (24.40, 26.25, (look(-3.4, 0.30, 1.35, -8.0, 3.3, 1.0, 56), look(-4.8, 0.70, 1.15, -8.0, 3.3, 1.0, 54)), True),    # 21 payoff: the cool puff sweeps
    (26.25, 27.75, (look(-6.3, 4.5, 1.55, -8.7, 2.6, 0.9, 54), look(-6.7, 4.1, 1.35, -8.7, 2.6, 0.9, 52)), True),     # 22 she reads, relaxed
    (27.75, 29.14, (look(-3.7, 1.2, 1.45, -1.9, 2.4, 1.3, 58), look(-3.3, 1.4, 1.40, -1.9, 2.4, 1.3, 56)), True),  # 23 bugs outside the glass
    (29.14, 31.20, (look(12.8, -9.6, 7.4, 1.2, 3.6, -0.4, 48), look(9.8, -11.0, 5.4, 0.4, 3.4, -0.6, 48)), True),     # 24 snow
    (31.20, 33.20, (look(11.0, -4.6, 1.8, 3.0, 0.6, -1.4, 50), look(7.0, -5.8, 0.9, 0.0, 0.6, -1.6, 50)), True),      # 25 winter: cold in, warm out
    (33.20, 35.30, (look(-1.2, -5.2, 1.0, -5.6, 2.8, 0.9, 54), look(2.4, -9.4, 5.0, -3.6, 2.8, 0.2, 52)), True),       # 26 crane up
    (35.30, 37.20, (look(9.0, -9.6, 6.0, 0.0, 2.0, -0.8, 50), look(6.0, -11.6, 6.8, -1.4, 2.2, -0.6, 50)), True),      # 27 wide over the garden
    (37.20, DUR, (look(-1.4, -8.6, 4.4, -4.8, 2.6, 0.4, 50), look(0.8, -8.2, 5.4, -4.2, 2.6, 0.2, 50)), True),         # 28 final drift
]
PAN = 13.0
SHAKES = []                                      # (t, amplitude)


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
    if i in (0, 1, 2, 11, 20):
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
                s = 1 - (1 - u) ** 3.0                  # the hook: the push starts fast
            elif i == len(ST) - 1:
                s = 0.6 * u + 0.4 * math.sin(math.pi * u / 2)
            elif i in (2, 19):
                s = u
            else:
                s = 0.55 * u + 0.45 * (1 - (1 - u) ** 3)
            c = _pose(a, b, s)
            c['yaw'] += pan_of(i) * (s - 0.5)
            return shake(c, t)
    return _pose(*ST[-1][2], 1.0)


# ------------------------------------------------------------------------------------------- lights (fixed slots)
LSKY = (2.4, 2.6, 3.0)
LSUN = (26000.0, 25000.0, 23000.0)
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


def lights(mats4, vis):
    pv = 0.0 if BLENDER_RUN else 1.0
    Ls = []
    Ls.append(rect_light((-600.0, -600.0, 290.0), (0.0, 1200.0, 0.0), (1200.0, 0.0, 0.0), kk(LSKY, pv), always=1))     # 0 sky
    sc = np.array([-4.0, 2.0, 0.0]) - SUN_DIR * 60.0
    Ls.append(spot_rect(tuple(sc), tuple(SUN_DIR), 1.2, kk(LSUN, pv), 0.0))                                    # 1 sun
    Ls.append(facing((-5.9, 2.9, CEIL - 0.02), (0, 0, -1), 5.2, 3.6, kk(LFILL, 0.85)))                         # 2 room ceiling fill
    Ls.append(facing((-5.9, -2.5, 1.4), (0, 1, -0.1), 6.0, 2.4, kk(LFILL, 0.55)))                             # 3 room front fill
    Ls.append(facing((3.0, -7.0, -1.2), (0, 1, 0.05), 16.0, 4.0, kk(LFILL, 0.55)))                            # 4 section fill
    tr_on = 1.0 if (LID_T0 - 0.1 <= tl_t(mats4) < FILL_T[3] + 0.4) else 0.0
    Ls.append(facing((3.3, -1.2, 2.2), (0, 0.45, -1), 10.0, 1.6, kk(LFILL, 0.9 * tr_on)))                     # 5 into the open trench
    return Ls


BLENDER = dict(
    exposure=-0.25,
    persistent=False,
    look='AgX - Medium High Contrast',
    separate=[],
    glass=[],
    translucent={'sheer': 0.5, 'blind': 0.25},
    fill_lights=[2, 3, 4, 5],
    bake_px={},
    shutter=0.25,
    geo_bevel=0.004,
    geo_bevel_skip=('lawn', 'sec', 'trench', 'xglow', 'base', 'tb', 'pipe', 'pw', 'duct', 'fan', 'intake', 'house', 'glass',
                    'blind', 'dfix', 'dslide', 'vent', 'rug', 'table', 'cubby', 'lampst', 'cur', 'path', 'air', 'puff', 'haze',
                    'heat', 'bug', 'flk', 'ghost', 'shk', 'pfan', 'book', 'wm', 'tree', 'shrub', 'plant', 'cplant', 'skybox', '_t'),
    transparent_bounces=4,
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


def billboard(t, c, g, squash=1.0):
    cp = np.array(camera(t)['pos'])
    d = cp - c; d /= np.linalg.norm(d) + 1e-9
    yaw = math.atan2(d[0], -d[1])
    pitch = math.atan2(d[2], math.hypot(d[0], d[1]))
    return T(*c) @ R('z', yaw) @ R('x', pitch) @ S(g, g, g * squash)


def ramp(t, a, b):
    return smooth(c01((t - a) / (b - a)))


def pipe_on(t):
    """The cut pipe shows in the hook and after the backfill."""
    return REST or t < HOOK_END or t >= FILL_T[1]


def xray(t):
    """0..1: how see-through the section is."""
    if REST:
        return 0.0
    if t < HOOK_END:
        return 0.0
    if XRAY[0] <= t < XRAY_OFF[1]:
        k = 1.0 - 0.6 * ramp(t, MONEY[0] - 0.2, MONEY[0])
        return k * ramp(t, *XRAY) * (1 - ramp(t, *XRAY_OFF))
    if WINTER_END - 2.0 <= t < WINTER_END:
        return ramp(t, WINTER_END - 2.0, WINTER_END - 1.6)
    return 0.0


def hot(t):
    """0..1: the coral heat haze in the room."""
    if REST:
        return 0.0
    if t < HOOK_ROOM:
        return 0.0
    if t < 11.0:
        return ramp(t, HOOK_ROOM, HOOK_ROOM + 0.3)
    if 24.0 <= t < 26.4:
        return 1 - ramp(t, 24.0, 24.55)
    return 0.0


def xlevel(t):
    """The top of the x-ray tint: it rises from deep down when the x-ray comes on."""
    if XRAY[0] - 0.1 <= t < XRAY_OFF[1]:
        return -3.2 + 3.8 * smooth(c01((t - XRAY[0]) / 1.3))
    if WINTER_END - 2.1 <= t < WINTER_END:
        return -3.2 + 3.8 * smooth(c01((t - (WINTER_END - 2.0)) / 0.9))
    return 0.6


def snow(t):
    if REST:
        return 0.0
    return ramp(t, *SNOW) if SNOW[0] <= t < WINTER_END else 0.0


def winter(t):
    return 1.0 if SNOW[0] <= t < WINTER_END else 0.0


def flow_speed(t):
    """Air speed along the pipe (m/s of arc length): fast in the hook, half speed in the money shot."""
    if t < HOOK_END:
        return 4.2
    if MONEY[0] <= t < MONEY[1]:
        return 1.6
    return 2.4


def flow_pos(t):
    """Accumulated flow distance (integral of flow_speed)."""
    ks = [(0.0, 4.2), (HOOK_END, 2.4), (MONEY[0], 1.6), (MONEY[1], 2.4)]
    d, last_t, v = 0.0, 0.0, 4.2
    for tk, vk in ks:
        if t <= tk:
            break
        d += v * (tk - last_t); last_t, v = tk, vk
    return d + v * (t - last_t)


def fan_angle(t):
    """The fan's angle: 3 turns a second, slowing to 1.3 for the close-up so the blades read."""
    a = 2 * math.pi * 3.0 * min(t, 22.4)
    if t > 22.4:
        a += 2 * math.pi * (1.3 * min(t, 24.4) - 1.3 * 22.4 + 3.0 * max(0.0, t - 24.4))
    return a


def flow_on(t):
    return REST or t < HOOK_END or (XRAY[0] + 0.6 <= t < XRAY_OFF[1]) or (WINTER_END - 2.0 <= t < WINTER_END) or (PAYOFF - 0.4 <= t < 29.2)


AIR_S = {}


def air_s(k, t):
    return (flow_pos(t) + AIR_S['off'][k] * AIR_S['span']) % AIR_S['span'] - 1.2


def air_tc(k, t):
    """0 warm .. 1 cool: summer air cools along the run; winter air warms along it."""
    if not AIR_S:
        return 1.0
    s = air_s(k, t)
    run1 = path_s_of_x(1.0)
    u = 0.0 if s < S_RUN0 else c01((s - S_RUN0) / (run1 - S_RUN0))
    return 1.0 - u if winter(t) > 0.5 else u


# ------------------------------------------------------------------------------------------- timeline
def timeline():
    tl = Timeline(rk, FPS)
    tl.custom('_t', lambda t: (T(t, 0, 0), False))
    ev = tl.ev

    def evd(t, name, strength, kind, **kw):
        ev(t, name, strength, kind)
        tl.events[-1].update(kw)

    if REST:
        rest_poses(tl)
        return tl

    # ================= the section face variants, the pipe and its pieces
    tl.custom('sec_a', lambda t: (I4, not pipe_on(t)))
    tl.custom('sec_b', lambda t: (I4, pipe_on(t)))
    tl.custom('pipe', lambda t: (I4, pipe_on(t)))
    tl.custom('duct', lambda t: (I4, pipe_on(t)))
    tl.custom('fan', lambda t: (about((-0.9, 0.0, 0.0), R('z', fan_angle(t))), pipe_on(t)))
    tl.custom('xglow', lambda t: (I4, False))
    tl.custom('xline', lambda t: (I4, xray(t) > 0.3))

    # ================= the trench: the lid lifts, the layers step out, the pipe lands, the soil comes back
    lid_sched = {}
    for b in TBLOCKS:
        i, k = b['i'], b['k']
        cx = 0.5 * (b['x0'] + b['x1'])
        if k == 0:
            t_out = LID_T0 + LID_DT * (6 - i)
            t_back = FILL_T[3] + 0.035 * i
        else:
            t_out = DIG_T[k - 1] + 0.03 * (6 - i)
            t_back = FILL_T[3 - k] + 0.03 * i
        lid_sched[b['name']] = (t_out, t_back)

        def blk(t, b=b, t_out=t_out, t_back=t_back, kind=('lid' if k == 0 else 'dig')):
            """Returns (M, which) with which in ('a', 's', None) and whether the sides show."""
            if t < HOOK_END:
                return I4, 's', False
            if t < t_out:
                return I4, 'a', False
            if t >= t_back:
                return I4, 's', False
            dur_o, dur_b = (0.70, 0.30) if kind == 'lid' else (0.45, 0.26)
            if t < t_out + dur_o:                     # flying away
                u = (t - t_out) / dur_o
                if kind == 'lid':
                    p = np.array([0.0, 4.0 * u * u, 3.6 * eoc(u)])
                    if u > 0.8:
                        return I4, None, False
                    return T(*p) @ about((0.5 * (b['x0'] + b['x1']), 0.45, 0.0), R('x', math.radians(-70 * u))), 'a', True
                p = np.array([0.3 * u, 2.6 * u, 3.2 * u + 1.2 * math.sin(math.pi * u)])
                s = 1 - smooth(c01((u - 0.5) / 0.5))
                if s < 0.03:
                    return I4, None, False
                c = np.array([0.5 * (b['x0'] + b['x1']), 0.45, 0.5 * (b['z0'] + b['z1'])])
                return T(*(c + p)) @ S(s, s, s) @ T(*(-c)), 'a', True
            if t < t_back - dur_b:                     # away
                return I4, None, False
            u = (t - (t_back - dur_b)) / dur_b           # coming back (the slotted version)
            dz = land_z(t, t_back, dur_b, 2.2, 0.03)
            return T(0, 0, dz), 's', True

        cache = {}

        def st(t, blk=blk, cache=cache):
            if t not in cache:
                if len(cache) > 8:
                    cache.clear()
                cache[t] = blk(t)
            return cache[t]
        nm = b['name']
        tl.custom(nm, lambda t, st=st: (st(t)[0], st(t)[1] == 'a'))
        tl.custom(nm + 's', lambda t, st=st: (st(t)[0], st(t)[1] == 's'))
        tl.custom(nm + 'x', lambda t, st=st: (st(t)[0], st(t)[2]))
    tl.custom('trench', lambda t: (I4, LID_T0 - 0.05 <= t < FILL_T[3] + 0.5))
    for i in range(7):
        evd(LID_T0 + LID_DT * (6 - i) + 0.02, f'lid{i}', 0.5 + 0.1 * (i % 2), 'pop', f0=240 + 28 * i)
    for k, td in enumerate(DIG_T):
        ev(td + 0.05, f'dig{k}', 0.7, 'thud')
    for k, tf in enumerate(FILL_T[:3]):
        ev(tf, f'fill{k}', 0.55, 'thud')
    for i in range(7):
        evd(FILL_T[3] + 0.035 * i, f'lidb{i}', 0.35, 'pop', f0=420 - 20 * i)

    # whole pipe sections land in the trench, east to west
    for k, (nm, a, b) in enumerate(PIPE_SEGS):
        tp = PIPE_T0 + PIPE_DT * k

        def pw(t, tp=tp):
            if not (tp - 0.2 <= t < FILL_T[1]):
                return I4, False
            return T(0, 0, land_z(t, tp, 0.2, 1.6, 0.035)), True
        tl.custom(nm, pw)
        evd(tp, f'pipe{k}', 0.6, 'clunk')
    ev(POST_T, 'post_pop', 0.6, 'pop')
    evd(POST_T + 0.22, 'post_ding', 0.6, 'ding', note=84)

    def intake(t):
        if t < HOOK_END:
            return I4, True
        if t < POST_T - 0.25:
            return I4, False
        u = c01((t - (POST_T - 0.25)) / 0.25)
        return T(0, 0, -1.2 * (1 - eob(u, 1.4))) @ about((INTAKE_X, 0, 0), S(1, 1, 1)), True
    tl.custom('intake', intake)

    # ================= air along the pipe
    rnga = np.random.default_rng(2)
    a_off = rnga.uniform(0, 1, N_AIR)
    a_j = rnga.uniform(-1, 1, (N_AIR, 2))
    span = PATH_L + 1.4
    AIR_S.update(off=a_off, span=span)

    def air_fn(k):
        def f(t):
            if not flow_on(t) or not pipe_on(t):
                return I4, False
            s = (flow_pos(t) + a_off[k] * span) % span - 1.2        # starts 1.2 m above the intake (sucked in)
            if s < -0.9:                                            # outside the post: drawn in through the mesh band
                u = (s + 1.2) / 0.3
                band = np.array([INTAKE_X, 0.10, 0.92])
                start = band + np.array([0.9 * a_j[k, 0], 0.35 + 0.3 * abs(a_j[k, 1]), 0.35 * a_j[k, 1] + 0.1])
                p = start + (band - start) * smooth(u)
                g = 1.1
            elif s < 0:                                             # down the post's hollow stem
                p = np.array([INTAKE_X + 0.03 * a_j[k, 0], 0.045, 0.02 + 0.88 * (-s) / 0.9])
                g = 1.0
            else:
                p = path_at(s)
                T2 = np.gradient(PATH, axis=0)
                i = int(np.clip(np.searchsorted(PATH_S, s), 0, len(PATH) - 1))
                d = T2[i] / (np.linalg.norm(T2[i]) + 1e-9)
                nrm = np.array([-d[1], d[0]])
                off = 0.045 * a_j[k, 0]
                p = p + np.array([nrm[0] * off, 0.035 + 0.02 * a_j[k, 1], nrm[1] * off])
                g = 1.0
                if s > PATH_L - 0.1 or abs(s - S_FAN) < 0.16:      # the bits pass through the fan out of sight
                    return I4, False
            return T(*p) @ S(g, g, g), True
        return f
    for k in range(N_AIR):
        tl.custom(f'air{k}', air_fn(k))

    # ================= the cool puff out of the vent (hook and payoff), drifting west across the room
    rngp = np.random.default_rng(4)
    p_off = rngp.uniform(0, 1, N_PUFF); p_j = rngp.uniform(-1, 1, (N_PUFF, 3))
    vx0, vx1, vy0, vy1, vz0, vz1 = VENT

    def puff_fn(k):
        def f(t):
            if t < HOOK_ROOM:
                a = t * 1.1 + p_off[k] * 0.9
                L = 3.2
            elif PAYOFF - 0.2 <= t < 29.2:
                a = (t - PAYOFF + 0.2) * 0.75 + p_off[k] * 1.8
                L = 5.2
            elif REST:
                a, L = p_off[k] * 1.5, 4.0
            else:
                return I4, False
            u = (a % 1.6) / 1.6
            x = vx0 - 0.05 - L * u
            y = 0.5 * (vy0 + vy1) + 0.4 * p_j[k, 0] + 0.6 * p_j[k, 1] * u
            z = vz0 + 0.12 + 0.15 * (p_j[k, 2] + 1) + 0.35 * u * u + 0.05 * math.sin(6 * u + 3 * p_j[k, 0])
            g = (0.6 + 1.2 * u) * (1 - smooth(c01((u - 0.7) / 0.3)))
            if g < 0.05:
                return I4, False
            return T(x, y, z) @ S(g * 1.3, g, g), True
        return f
    for k in range(N_PUFF):
        tl.custom(f'puff{k}', puff_fn(k))
    evd(HOOK_END + 0.04, 'puff_pop', 0.6, 'pop', f0=520)
    evd(HOOK_END + 0.10, 'puff_swish', 0.5, 'swish')

    # ================= the heat haze and warm motes in the room
    rngh = np.random.default_rng(6)
    h_c = np.stack([rngh.uniform(RX0 + 1.0, RX1 - 0.8, N_HAZE), rngh.uniform(0.6, RY1 - 0.8, N_HAZE), rngh.uniform(0.7, 2.3, N_HAZE)], 1)
    h_g = rngh.uniform(1.1, 1.9, N_HAZE); h_ph = rngh.uniform(0, 6.3, N_HAZE)

    def haze_fn(k):
        def f(t):
            hv = hot(t)
            if hv < 0.02:
                return I4, False
            c = h_c[k] + np.array([0.25 * math.sin(0.5 * t + h_ph[k]), 0.2 * math.cos(0.4 * t + h_ph[k]), 0.12 * math.sin(0.7 * t + h_ph[k])])
            if t >= PAYOFF - 0.2:                        # swept out of the room by the cool air (toward the open south side)
                u = ramp(t, PAYOFF, 26.2)
                c = c + np.array([-0.8 * u, -4.5 * u, 0.3 * u])
            g = h_g[k] * (0.4 + 0.6 * hv)
            if BLENDER_RUN:
                return billboard(t, c, g), True
            return T(*c) @ S(g * 0.6, g * 0.6, g * 0.6), True
        return f
    for k in range(N_HAZE):
        tl.custom(f'haze{k}', haze_fn(k))
    m_c = np.stack([rngh.uniform(RX0 + 0.8, RX1 - 0.5, N_HEAT), rngh.uniform(0.4, RY1 - 0.6, N_HEAT), rngh.uniform(0.3, 2.4, N_HEAT)], 1)
    m_ph = rngh.uniform(0, 1, N_HEAT)

    def heat_fn(k):
        def f(t):
            hv = hot(t)
            outside = XRAY[0] + 0.3 <= t < MONEY[0]           # in the x-ray: warm shimmer over the lawn
            soak = MONEY[0] <= t < MONEY[1]                   # the money shot: heat leaves the pipe into the soil
            if soak:
                x0 = np.interp(k, [0, N_HEAT - 1], [6.6, 2.2])
                u = (t * 0.6 + m_ph[k]) % 1.0
                zc = float(np.interp(x0, PATH[::-1, 0], PATH[::-1, 1])) if x0 < INTAKE_X - 0.4 else -1.95
                side = 1 if k % 2 else -1
                c = np.array([x0 + 0.15 * math.sin(4 * u + k), -0.015, zc + side * (0.10 + 0.55 * u)])
                g = 1.8 * math.sin(math.pi * u) * (1.0 - 0.7 * (6.6 - x0) / 4.4)
                if g < 0.05:
                    return I4, False
                return T(*c) @ S(g, g, g), True
            if hv < 0.02 and not outside:
                return I4, False
            if outside:
                c0 = np.array([np.interp(k, [0, N_HEAT - 1], [-1.2, 8.4]), 0.25 + 0.5 * m_ph[k], 0.0])
                u = (t * 0.35 + m_ph[k]) % 1.0
                c = c0 + np.array([0.15 * math.sin(3 * u + k), 0.0, 0.1 + 1.2 * u])
                g = 1.6 * math.sin(math.pi * u)
            else:
                u = (t * 0.12 + m_ph[k]) % 1.0
                c = m_c[k] + np.array([0.1 * math.sin(5 * u + k), 0.1 * math.cos(4 * u + k), 0.9 * u - 0.45])
                if t >= PAYOFF - 0.2:
                    w = ramp(t, PAYOFF, 26.0)
                    c = c + np.array([-0.6 * w, -4.0 * w, 0.0])
                g = hv * math.sin(math.pi * u) * 1.3
            if g < 0.05:
                return I4, False
            return T(*c) @ S(g, g, g), True
        return f
    for k in range(N_HEAT):
        tl.custom(f'heat{k}', heat_fn(k))

    # ================= the door slides open and shut; the bugs
    def dslide(t):
        if DOOR_OPEN[0] <= t < DOOR_SHUT[1]:
            u = ramp(t, *DOOR_OPEN) * (1 - ramp(t, *DOOR_SHUT))
        else:
            u = 0.0
        return T(0, (PANE - 0.06) * u, 0), True
    tl.custom('dslide', dslide)
    tl.custom('dslideg', dslide)
    evd(DOOR_OPEN[0] + 0.02, 'door_open', 0.45, 'zip')
    ev(DOOR_SHUT[1], 'door_shut', 0.7, 'click')
    rngb = np.random.default_rng(9)
    b_ph = rngb.uniform(0, 2 * math.pi, (N_BUG, 3)); b_r = rngb.uniform(0.2, 0.7, N_BUG); b_t = rngb.uniform(0.0, 0.45, N_BUG)
    b_c = np.stack([rngb.uniform(-4.6, -3.0, N_BUG), rngb.uniform(1.6, 3.6, N_BUG), rngb.uniform(0.9, 1.9, N_BUG)], 1)

    def bug_fn(k):
        def f(t):
            if BUGS[0] + b_t[k] <= t < BUGS[1]:
                a = t - (BUGS[0] + b_t[k])
                u = smooth(c01(a / 0.6))
                start = np.array([-1.2, 2.2 + 1.4 * math.sin(b_ph[k, 0]), 1.2 + 0.5 * math.cos(b_ph[k, 1])])
                c = start + (b_c[k] - start) * u
                w = 2 * math.pi * (1.3 + 0.4 * math.sin(b_ph[k, 2]))
                c = c + b_r[k] * np.array([math.sin(w * a + b_ph[k, 0]), math.cos(1.3 * w * a + b_ph[k, 1]), 0.6 * math.sin(1.7 * w * a + b_ph[k, 2])])
                s = 1.0 - smooth(c01((t - (DOOR_SHUT[1] - 0.05)) / 0.08))
                if s < 0.05:
                    return I4, False
                yaw = w * a + b_ph[k, 0]
                return T(*c) @ R('z', yaw) @ S(s * 1.7, s * 1.7, s * 1.7), True
            if 27.7 <= t < 29.2 and k < 14:               # a few bump against the closed glass, outside
                a = t - 27.7
                c = np.array([HX1 + 0.12 + 0.10 * abs(math.sin(5 * a + b_ph[k, 0])), 1.75 + 0.95 * (k / 14.0) + 0.15 * math.sin(1.3 * a + b_ph[k, 1]),
                              0.9 + 1.1 * ((k * 7) % 14) / 14.0 + 0.2 * math.sin(2.1 * a + b_ph[k, 2])])
                return T(*c) @ R('z', 3 * a + k) @ S(2.3, 2.3, 2.3), True
            return I4, False
        return f
    for k in range(N_BUG):
        tl.custom(f'bug{k}', bug_fn(k))
    for k in range(9):
        evd(BUGS[0] + 0.05 + 0.09 * k, f'bugpop{k}', 0.35, 'pop', f0=600 + 40 * k)
    evd(BUGS[0] + 0.1, 'buzz', 0.25, 'hum', dur=1.2)

    # ================= the ghost air conditioner and meter
    def ghost_vis(t):
        return GHOST[0] <= t < GHOST[1]

    def g_alpha(t):
        if not ghost_vis(t):
            return 0.0
        return ramp(t, GHOST[0], GHOST[0] + 0.45) * (1 - ramp(t, GHOST[1] - 0.45, GHOST[1]))

    def ghost_ac(t):
        if not ghost_vis(t):
            return I4, False
        j = 0.012 * math.sin(2 * math.pi * 23 * t) + 0.008 * math.sin(2 * math.pi * 31 * t + 1.0)
        return T(0, j, 0.6 * j), True
    tl.custom('ghost_ac', ghost_ac)
    cy_, cz_ = 0.5 * (4.45 + 5.35) - 0.08, 0.5 * (0.55 + 1.25)
    tl.custom('ghost_fan', lambda t: (ghost_ac(t)[0] @ about((0, cy_, cz_), R('x', 2 * math.pi * 6 * t)), ghost_vis(t)))
    tl.custom('ghost_meter', lambda t: (I4, ghost_vis(t)))
    tl.custom('ghost_disc', lambda t: (T(HX1 + 0.155, 5.75, 1.55) @ R('y', math.pi / 2) @ R('z', 2 * math.pi * 3.2 * t), ghost_vis(t)))
    for k in range(N_SHAKE):
        side = 1 if k % 2 else -1

        def shk(t, k=k, side=side):
            if not ghost_vis(t) or t > GHOST[1] - 0.5:
                return I4, False
            on = math.sin(2 * math.pi * 3.5 * t + k * 1.3) > -0.2
            y = (5.35 + 0.12) if side > 0 else (4.45 - 0.12)
            z = 0.75 + 0.18 * (k // 2)
            M = T(HX1 + 0.25, y, z) @ R('z', 0.0 if side > 0 else math.pi) @ S(1, 1 + 0.2 * math.sin(30 * t + k), 1)
            return M, on
        tl.custom(f'shk{k}', shk)
    evd(GHOST[0] + 0.05, 'ghost_in', 0.5, 'swish')
    evd(GHOST[0] + 0.25, 'ac_hum', 0.75, 'hum', dur=GHOST[1] - GHOST[0] - 0.6)
    for k in range(6):
        ev(GHOST[0] + 0.5 + 0.42 * k, f'rattle{k}', 0.35, 'ratchet')
    evd(8.95, 'meter_tick', 0.4, 'riffle')
    evd(GHOST[1] - 0.45, 'ghost_out', 0.6, 'tr_rewind', dur=0.5)
    evd(GHOST[1] - 0.40, 'ghost_swish', 0.6, 'swish')

    # ================= snow
    rngs = np.random.default_rng(12)
    f_c = np.stack([rngs.uniform(-3.0, 9.5, N_FLAKE), rngs.uniform(-2.5, 10.0, N_FLAKE)], 1)
    f_ph = rngs.uniform(0, 1, N_FLAKE)

    def flake_fn(k):
        def f(t):
            if not (SNOW[0] - 0.2 <= t < WINTER_END):
                return I4, False
            u = ((t - SNOW[0]) * 0.15 + f_ph[k]) % 1.0
            z = 6.0 - 6.6 * u
            if z < 0.02 and f_c[k, 1] > 0:
                return I4, False
            c = np.array([f_c[k, 0] + 0.2 * math.sin(4 * u + k), f_c[k, 1] + 0.15 * math.cos(3 * u + k), z])
            if BLENDER_RUN:
                dcam = float(np.linalg.norm(np.array(camera(t)['pos']) - c))
                return billboard(t, c, 0.20 * (1.0 + 1.6 * max(0.0, 1.0 - dcam / 8.0))), True
            return T(*c), True
        return f
    for k in range(N_FLAKE):
        tl.custom(f'flk{k}', flake_fn(k))
    evd(SNOW[0] + 0.02, 'snow_swish', 0.6, 'swish')
    evd(SNOW[0] + 0.30, 'snow_chime', 0.45, 'chime2')
    evd(31.6, 'winter_ding', 0.6, 'ding', note=79)

    # ================= curtain flutter (in the cool air)
    for k in range(6):
        def cur(t, k=k):
            ya = DOOR_Y0 - 0.62 + k * 0.10
            amp = 0.0
            if PAYOFF - 0.1 <= t < 29.2:
                amp = 5.0 * ramp(t, PAYOFF, PAYOFF + 0.5)
            elif HOOK_END <= t < HOOK_ROOM:
                amp = 4.0
            a = amp * math.sin(2 * math.pi * 0.9 * t + 0.8 * k)
            return about((RX1 - 0.155, ya + 0.05, DOOR_Z1 + 0.25), R('y', math.radians(a)) @ R('x', math.radians(0.5 * a))), True
        tl.custom(f'cur{k}', cur)

    # ================= sounds: hook, money shot, payoff, cuts
    ev(0.05, 'hook_hit', 1.0, 'hit')
    evd(0.10, 'hook_swish', 0.55, 'swish')
    evd(1.02, 'hook_riser', 0.45, 'riser', len=1.0)
    SHAKES.extend([(0.05, 0.8)])
    evd(XRAY[0] + 0.05, 'xray_in', 0.5, 'swish')
    evd(XRAY[0] + 1.7, 'xray_riser', 0.45, 'riser', len=1.6)
    evd(17.62, 'deep_ding', 0.55, 'ding', note=76)
    evd(MONEY[0] + 0.05, 'money_whoosh', 0.55, 'swish')
    evd(MONEY[0] + 0.1, 'fan_hum', 0.35, 'hum', dur=MONEY[1] - MONEY[0] - 0.3)
    for k in range(8):
        evd(MONEY[0] + 0.5 + 0.55 * k, f'money_tink{k}', 0.28, 'tink')
    evd(22.95, 'cool_ding', 0.6, 'ding', note=84)
    ev(PAYOFF, 'payoff_hit', 1.0, 'hit')
    evd(PAYOFF + 0.06, 'payoff_swish', 0.55, 'swish')
    evd(PAYOFF + 1.6, 'page', 0.3, 'riffle')
    evd(33.25, 'summer_back', 0.45, 'chime2')
    ev(FINAL_T + 0.05, 'final_chime', 0.4, 'chime2')
    for i, (t0, t1, st, cut) in enumerate(ST):
        if cut:
            evd(t0, f'cut{i}', 0.5, 'cut', len=0.22)
    people(tl)
    return tl


def rest_poses(tl):
    hide = [b['name'] for b in TBLOCKS] + [b['name'] + 'x' for b in TBLOCKS] + ['sec_a', 'trench', 'xglow', 'book']
    hide += [nm for nm in rk.ORDER if nm.startswith(('pw', 'puff', 'haze', 'heat', 'bug', 'flk', 'ghost', 'shk'))]
    for nm in hide:
        tl.custom(nm, lambda t: (I4, False))
    pose = WM.sit_pose(FLOOR + 0.44, floor=FLOOR)
    WM.animate(tl, pose=pose, at=(SOFA_X, 2.75, 90.0), seat=FLOOR + 0.44)


# ------------------------------------------------------------------------------------------- the person
SOFA_X = RX0 + 0.62


def seated(t, kind):
    q = dict(WM.sit_pose(FLOOR + 0.44, floor=FLOOR))
    if kind == 'hot':                                 # slumped back, legs out, fanning with the right hand
        q['spine'] = -26; q['neck'] = -10; q['neck_turn'] = 16; q['spine_side'] = 4
        for s in 'lr':
            q[f'knee_{s}'] = q[f'knee_{s}'] - 28; q[f'hip_{s}'] = q[f'hip_{s}'] - 14
        q['hip_l_out'] = 6; q['hip_r_out'] = 4
        w = math.sin(2 * math.pi * 2.4 * t)
        q['sh_r'] = 14 + 4 * w; q['sh_r_out'] = 18 + 12 * w; q['elbow_r'] = 88 + 8 * w
        q['sh_l'] = 6; q['sh_l_out'] = 14; q['elbow_l'] = 38
    else:                                             # sitting up, reading a book on her knees
        b = math.sin(2 * math.pi * 0.25 * t)
        q['spine'] = 10 + 1.5 * b; q['neck'] = 24; q['neck_turn'] = 12 + 4 * b
        q['sh_l'] = 34; q['sh_r'] = 34; q['sh_l_out'] = 6; q['sh_r_out'] = 6
        q['elbow_l'] = 72; q['elbow_r'] = 72
        q['knee_l'] += 4; q['hip_r'] += 6
    return q


def wm_state(t):
    """(pose, M, visible) of the woman."""
    if REST:
        q = seated(t, 'relax')
        return q, WM.root(q, (SOFA_X, 2.75, 90.0), seat=FLOOR + 0.44), True
    if t < HOOK_ROOM or t >= PAYOFF - 0.25 and t < 29.14:
        q = seated(t, 'relax')
        return q, WM.root(q, (SOFA_X, 2.75, 90.0), seat=FLOOR + 0.44), True
    if HOOK_ROOM <= t < 4.85 or 7.04 <= t < 11.0:
        q = seated(t, 'hot')
        return q, WM.root(q, (SOFA_X + 0.16, 2.75, 90.0), seat=FLOOR + 0.40), True
    if False:                                         # (dropped: on the lawn, above the pipe: a scale for "two metres down"
        w = math.sin(2 * math.pi * 0.45 * t)
        q = dict(fg.POSES['stand']); q['neck_turn'] = 14 + 8 * w; q['neck'] = 16; q['sh_l'] = 10; q['sh_r'] = 26; q['elbow_l'] = 30
        q['elbow_r'] = 34; q['sh_l_out'] = 8; q['sh_r_out'] = 8; q['hip_l'] = 5 + 4 * w; q['knee_l'] = 8 + 6 * w
        q['spine_side'] = 2 * w; q['spine'] = 6
        return q, WM.root(q, (3.4, 0.9, 200.0), floor=0.0), True
    if 4.85 <= t < 7.04:                              # at the door: hand on the handle, starts the slide, recoils, shuts it
        u = ramp(t, *DOOR_OPEN) * (1 - ramp(t, *DOOR_SHUT))
        rec = ramp(t, BUGS[0] + 0.25, BUGS[0] + 0.55) * (1 - ramp(t, DOOR_SHUT[0] - 0.25, DOOR_SHUT[0]))
        hold = 1.0 - rec                               # her right hand is on the handle except while she recoils
        q = dict(fg.POSES['stand'])
        q['sh_r'] = 48 * hold + 18 * rec; q['sh_r_out'] = 10; q['elbow_r'] = 58 * hold + 70 * rec
        q['sh_l'] = 10 + 30 * rec; q['elbow_l'] = 30 + 60 * rec; q['sh_l_out'] = 10
        q['spine'] = 6 - 10 * rec; q['neck'] = 6 - 10 * rec; q['neck_turn'] = -20
        q['knee_l'] = 6; q['hip_l'] = 4
        base = (RX1 - 0.62, DOOR_Y0 + 0.28, 80.0)
        M = WM.root(q, base, floor=FLOOR)
        hand_xy = (WM.fk(q, M)['farm_r'] @ np.array([0, 0, -WM.p['fore'] - WM.p['hand'][2] * 0.6, 1.0]))[:2]
        uh = min(u, 0.35)                              # she pushes the first part; the door glides on by itself
        handle = np.array([RX1 + 0.035, DOOR_Y0 + 0.075 + (PANE - 0.06) * uh])
        sh = (handle - hand_xy) * hold
        return q, T(sh[0], sh[1] - 0.05 * rec, 0) @ M, True
    return 'stand', I4, False


def prop_state(t):
    """The paper fan rides her right hand in the heat; the book rides both hands when she relaxes."""
    return None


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
        if not vis:
            return None
        Ms = WM.fk(q, M)
        Mf = Ms[f'farm_{side}']
        p = WM.p
        return Mf @ T(0, 0.0, -p['fore'] - p['hand'][2] * 0.9)

    def book(t):
        q, M, vis = sw(t)
        if not vis:
            return I4, False
        if HOOK_ROOM <= t < 4.85 or 7.04 <= t < 11.0:     # fanning herself with the book in the heat
            H = hand(t, 'r')
            return H @ T(0, 0.0, -0.07) @ R('z', math.radians(90)), True
        if not (t < HOOK_ROOM or PAYOFF - 0.25 <= t < 29.14 or REST):
            return I4, False
        Hl, Hr = hand(t, 'l'), hand(t, 'r')
        c = 0.5 * (Hl[:3, 3] + Hr[:3, 3])
        yaw = math.radians(90.0)
        return T(*(c + np.array([0.02, 0, 0.03]))) @ R('z', -yaw + math.pi / 2) @ R('y', math.radians(-50)) @ R('z', math.pi / 2), True
    tl.custom('book', book)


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


def _surface(m):
    nt, N, L = _nodes(m)
    out = next(n for n in N if n.type == 'OUTPUT_MATERIAL')
    lk = out.inputs['Surface'].links
    return nt, N, L, out, (lk[0].from_socket if lk else None)


def _xray_soil(m, nfr, fps):
    """The section soil in x-ray: the texture stays, tinted by depth (cool blue deep down, warm near the surface),
    and turns partly see-through; the keyed x-ray value blends it in."""
    nt, N, L, out, src = _surface(m)
    if src is None:
        return
    val = N.new('ShaderNodeValue')
    _key_series(val.outputs[0], xray, nfr, fps)
    geo = N.new('ShaderNodeNewGeometry'); sep = N.new('ShaderNodeSeparateXYZ')
    L.new(geo.outputs['Position'], sep.inputs['Vector'])
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -2.8; mr.inputs['From Max'].default_value = -0.05
    L.new(sep.outputs['Z'], mr.inputs['Value'])
    rp = N.new('ShaderNodeValToRGB')
    rp.color_ramp.elements[0].position = 0.0; rp.color_ramp.elements[0].color = (0.10, 0.36, 1.0, 1)
    rp.color_ramp.elements[1].position = 1.0; rp.color_ramp.elements[1].color = (1.0, 0.34, 0.18, 1)
    e = rp.color_ramp.elements.new(0.60); e.color = (0.42, 0.70, 1.0, 1)
    e2 = rp.color_ramp.elements.new(0.84); e2.color = (0.88, 0.93, 1.0, 1)
    e3 = rp.color_ramp.elements.new(0.92); e3.color = (1.0, 0.62, 0.42, 1)
    L.new(mr.outputs['Result'], rp.inputs['Fac'])
    rw = N.new('ShaderNodeValToRGB')
    rw.color_ramp.elements[0].position = 0.0; rw.color_ramp.elements[0].color = (1.0, 0.70, 0.55, 1)
    rw.color_ramp.elements[1].position = 1.0; rw.color_ramp.elements[1].color = (0.55, 0.80, 1.0, 1)
    L.new(mr.outputs['Result'], rw.inputs['Fac'])
    wv = N.new('ShaderNodeValue'); _key_series(wv.outputs[0], winter, nfr, fps)
    sw_ = N.new('ShaderNodeMix'); sw_.data_type = 'RGBA'
    L.new(wv.outputs[0], sw_.inputs['Factor']); L.new(rp.outputs['Color'], sw_.inputs[6]); L.new(rw.outputs['Color'], sw_.inputs[7])
    em = N.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 0.80
    L.new(sw_.outputs[2], em.inputs['Color'])
    tint = N.new('ShaderNodeMixShader'); tint.inputs['Fac'].default_value = 0.66
    L.new(src, tint.inputs[1]); L.new(em.outputs['Emission'], tint.inputs[2])
    lev = N.new('ShaderNodeValue'); _key_series(lev.outputs[0], xlevel, nfr, fps)
    dz = N.new('ShaderNodeMath'); dz.operation = 'SUBTRACT'
    L.new(lev.outputs[0], dz.inputs[0]); L.new(sep.outputs['Z'], dz.inputs[1])
    wp = N.new('ShaderNodeMapRange'); wp.inputs['From Min'].default_value = 0.0; wp.inputs['From Max'].default_value = 0.35
    L.new(dz.outputs['Value'], wp.inputs['Value'])
    fm = N.new('ShaderNodeMath'); fm.operation = 'MULTIPLY'
    L.new(val.outputs[0], fm.inputs[0]); L.new(wp.outputs['Result'], fm.inputs[1])
    mx = N.new('ShaderNodeMixShader')
    L.new(fm.outputs['Value'], mx.inputs['Fac']); L.new(src, mx.inputs[1]); L.new(tint.outputs['Shader'], mx.inputs[2])
    L.new(mx.outputs['Shader'], out.inputs['Surface'])


def _xglow_shader(m, nfr, fps):
    nt, N, L = _nodes(m); N.clear()
    o = N.new('ShaderNodeOutputMaterial')
    geo = N.new('ShaderNodeNewGeometry'); sep = N.new('ShaderNodeSeparateXYZ')
    L.new(geo.outputs['Position'], sep.inputs['Vector'])
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -2.9; mr.inputs['From Max'].default_value = -0.1
    L.new(sep.outputs['Z'], mr.inputs['Value'])
    rp = N.new('ShaderNodeValToRGB')
    rp.color_ramp.elements[0].position = 0.0; rp.color_ramp.elements[0].color = (0.35, 0.62, 1.0, 1)
    rp.color_ramp.elements[1].position = 1.0; rp.color_ramp.elements[1].color = (1.0, 0.62, 0.45, 1)
    e = rp.color_ramp.elements.new(0.6); e.color = (0.72, 0.86, 1.0, 1)
    L.new(mr.outputs['Result'], rp.inputs['Fac'])
    em = N.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 0.9
    L.new(rp.outputs['Color'], em.inputs['Color'])
    L.new(em.outputs['Emission'], o.inputs['Surface'])


def _air_shader(m, nfr, fps):
    """Air bits: colour from the object's keyed property 'tc' (0 warm coral .. 1 cool blue)."""
    nt, N, L = _nodes(m); N.clear()
    o = N.new('ShaderNodeOutputMaterial')
    at = N.new('ShaderNodeAttribute'); at.attribute_type = 'OBJECT'; at.attribute_name = 'tc'
    rp = N.new('ShaderNodeValToRGB')
    rp.color_ramp.elements[0].color = (1.0, 0.30, 0.16, 1); rp.color_ramp.elements[1].color = (0.20, 0.62, 1.0, 1)
    e = rp.color_ramp.elements.new(0.5); e.color = (0.85, 0.62, 0.80, 1)
    L.new(at.outputs['Fac'], rp.inputs['Fac'])
    em = N.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.6
    L.new(rp.outputs['Color'], em.inputs['Color'])
    L.new(em.outputs['Emission'], o.inputs['Surface'])


def _alpha_mat(m, col, emis, alpha_fn, nfr, fps, rough=0.4):
    """A soft see-through material whose opacity is keyed by alpha_fn(t)."""
    nt, N, L = _nodes(m); N.clear()
    o = N.new('ShaderNodeOutputMaterial'); tr = N.new('ShaderNodeBsdfTransparent')
    pr = N.new('ShaderNodeBsdfPrincipled')
    pr.inputs['Base Color'].default_value = (*col, 1.0); pr.inputs['Roughness'].default_value = rough
    pr.inputs['Emission Color'].default_value = (*col, 1.0); pr.inputs['Emission Strength'].default_value = emis
    val = N.new('ShaderNodeValue'); _key_series(val.outputs[0], alpha_fn, nfr, fps)
    mx = N.new('ShaderNodeMixShader')
    L.new(val.outputs[0], mx.inputs['Fac']); L.new(tr.outputs['BSDF'], mx.inputs[1]); L.new(pr.outputs['BSDF'], mx.inputs[2])
    L.new(mx.outputs['Shader'], o.inputs['Surface'])


def _card_shader(m, col, emis, k_alpha=0.75, noise=4.0, alpha_fn=None, nfr=0, fps=25):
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
    if alpha_fn is not None:
        val = N.new('ShaderNodeValue'); _key_series(val.outputs[0], alpha_fn, nfr, fps)
        m3 = N.new('ShaderNodeMath'); m3.operation = 'MULTIPLY'
        L.new(mc.outputs['Value'], m3.inputs[0]); L.new(val.outputs[0], m3.inputs[1])
        L.new(m3.outputs['Value'], mx.inputs['Fac'])
    else:
        L.new(mc.outputs['Value'], mx.inputs['Fac'])
    L.new(tr.outputs['BSDF'], mx.inputs[1]); L.new(df.outputs['BSDF'], mx.inputs[2])
    L.new(mx.outputs['Shader'], o.inputs['Surface'])


def _glass_shader(m):
    nt, N, L = _nodes(m)
    N.clear()
    o = N.new('ShaderNodeOutputMaterial')
    tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (0.92, 0.95, 0.96, 1.0)
    gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.03
    fr = N.new('ShaderNodeFresnel'); fr.inputs['IOR'].default_value = 1.5
    mx = N.new('ShaderNodeMixShader')
    L.new(fr.outputs['Fac'], mx.inputs['Fac']); L.new(tr.outputs['BSDF'], mx.inputs[1]); L.new(gl.outputs['BSDF'], mx.inputs[2])
    L.new(mx.outputs['Shader'], o.inputs['Surface'])


def _clip_front(m):
    """Transparent where world y < 0 (in front of the section): the fan blades are cut by the section too."""
    nt, N, L, out, src = _surface(m)
    if src is None:
        return
    geo = N.new('ShaderNodeNewGeometry'); sep = N.new('ShaderNodeSeparateXYZ')
    L.new(geo.outputs['Position'], sep.inputs['Vector'])
    lt = N.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0.0
    L.new(sep.outputs['Y'], lt.inputs[0])
    tr = N.new('ShaderNodeBsdfTransparent')
    mx = N.new('ShaderNodeMixShader')
    L.new(lt.outputs['Value'], mx.inputs['Fac']); L.new(src, mx.inputs[1]); L.new(tr.outputs['BSDF'], mx.inputs[2])
    L.new(mx.outputs['Shader'], out.inputs['Surface'])


def _snow_grass(m, nfr, fps):
    nt, N, L, out, src = _surface(m)
    if src is None:
        return
    val = N.new('ShaderNodeValue'); _key_series(val.outputs[0], snow, nfr, fps)
    wh = N.new('ShaderNodeBsdfPrincipled'); wh.inputs['Base Color'].default_value = (0.86, 0.89, 0.93, 1); wh.inputs['Roughness'].default_value = 0.75
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0; nz.inputs['Detail'].default_value = 6.0
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.35; mr.inputs['From Max'].default_value = 0.6
    mr.inputs['To Min'].default_value = 0.80; mr.inputs['To Max'].default_value = 0.97
    L.new(nz.outputs['Fac'], mr.inputs['Value'])
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    L.new(mr.outputs['Result'], mul.inputs[0]); L.new(val.outputs[0], mul.inputs[1])
    mx = N.new('ShaderNodeMixShader')
    L.new(mul.outputs['Value'], mx.inputs['Fac']); L.new(src, mx.inputs[1]); L.new(wh.outputs['BSDF'], mx.inputs[2])
    L.new(mx.outputs['Shader'], out.inputs['Surface'])


def world_hook(bpy, sc, world):
    """Blender only: HDRI sky, x-ray soil, the air colours, ghosts, glass, soft cards, snow, per-shot exposure."""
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
        wt = float(os.environ.get('BP_WARM', '0.5'))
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
    for nm in ('topsoil', 'clay', 'gravel'):
        m = bpy.data.materials.get(nm)
        if m is not None:
            _xray_soil(m, nfr, fps)
    m = bpy.data.materials.get('xglow')
    if m is not None:
        _xglow_shader(m, nfr, fps)
    m = bpy.data.materials.get('air')
    if m is not None:
        _air_shader(m, nfr, fps)
        for k in range(N_AIR):
            o = bpy.data.objects.get(f'air{k}')
            if o is None:
                continue
            last, keyed = None, -1
            for f in range(nfr):
                v = round(air_tc(k, f / fps), 3)
                if last is None or abs(v - last) > 0.004 or f == nfr - 1:
                    if last is not None and keyed < f - 1:
                        o['tc'] = last
                        o.keyframe_insert('["tc"]', frame=f)
                    o['tc'] = v
                    o.keyframe_insert('["tc"]', frame=f + 1)
                    keyed = f
                last = v
    m = bpy.data.materials.get('glass')
    if m is not None:
        _glass_shader(m)
    for nm in ('fanm',):
        m = bpy.data.materials.get(nm)
        if m is not None:
            _clip_front(m)
    m = bpy.data.materials.get('grass')
    if m is not None:
        _snow_grass(m, nfr, fps)

    def g_alpha(t):
        if not (GHOST[0] <= t < GHOST[1]):
            return 0.0
        return 0.85 * ramp(t, GHOST[0], GHOST[0] + 0.45) * (1 - ramp(t, GHOST[1] - 0.45, GHOST[1]))
    for nm, col, em in (('ghost', (0.72, 0.80, 0.88), 0.25), ('ghost_d', (0.10, 0.13, 0.17), 0.0), ('ghost_line', (0.92, 0.96, 1.0), 0.9)):
        m = bpy.data.materials.get(nm)
        if m is not None:
            _alpha_mat(m, col, em, g_alpha, nfr, fps)
    m = bpy.data.materials.get('cool')
    if m is not None:
        _alpha_mat(m, (0.55, 0.80, 1.0), 1.2, lambda t: 0.45, nfr, fps)
    m = bpy.data.materials.get('haze')
    if m is not None:
        _card_shader(m, (1.0, 0.56, 0.42), 0.45, 0.55, alpha_fn=lambda t: max(0.0, min(1.0, hot(t))), nfr=nfr, fps=fps)
    m = bpy.data.materials.get('flake')
    if m is not None:
        _card_shader(m, (0.97, 0.98, 1.0), 0.6, 1.1, noise=8.0)
    if os.environ.get('BH_DEBUG'):
        print('DEBUG', flush=True)
    base = BLENDER['exposure']
    for f in range(nfr):
        t = f / fps
        sc.view_settings.exposure = base + exposure_extra(t)
        sc.keyframe_insert(data_path='view_settings.exposure', frame=f + 1)


EXPO = [(0.0, 0.0), (26.2, 0.0), (26.3, 0.22), (27.7, 0.22), (27.8, 0.0), (29.1, 0.0), (29.14, -0.16), (31.15, -0.16), (31.2, 0.0)]                               # (t, extra exposure) keys, tuned on look tests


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
