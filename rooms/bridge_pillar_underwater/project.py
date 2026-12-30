"""How Do You Build a Bridge Pillar Underwater? (V3): a narrated explainer, about 41 s, realism kit, outdoors.

A calm, bright blue-green river between green banks. Half a bridge reaches out from the west bank and ends in mid-air.
1 The hook: a steel sheet pile slams into the river by the lens (0.28 s); a wide shows the bridge ending mid-river.
2 X-ray: the river in front of a vertical cut fades away, so the water reads as a pale clear section over the riverbed
  layers (silt, gravel, pale bedrock). A ghost pour drops into the moving water, clouds away downstream (coral) and
  rewinds.
3 Fourteen double sheet piles (dusty blue, the accent) slam in around a ring, one by one.
4 The pump-out (the money shot): the water inside the ring drains in about 2 s while the river keeps flowing outside.
5 X-ray again: workers dig the silt out; six piles drive down through the gravel deep into the rock.
6 A rebar cage lowers in on the crane; concrete pours layer by layer: the pile cap, then the column.
7 The column rises above the waterline and the pier head lands; the sheet piles lift out one by one.
8 The river rushes back in around the pillar; the deck segment slides across and lands; a drifting wide.

Units: metres. x = east (across the river, along the bridge), y = north (downstream: the river flows toward +y),
z = up, water level z = 0. The x-ray cut is the plane x = 0: everything in the water or the ground east of it fades.

    ROOM_REST=1 ...   finished bridge, the camera steps through the stations (start poses; ROOM_END=1 end poses)
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'pipeline'))
import roomkit as rk
from roomkit import (srgb, mat, add, box, lathe, tube, ellipsoid, rbox, T, S, R, about, xform, rect_light, sphere_light,
                     spot_rect)
from animkit import Timeline, c01, eoc, eob, smooth
from camkit import lerp_cam
import figure as fg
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
DUR = 41.0 if not REST else 30.0
BPM = 112.0
CAPTIONS = []                                    # no on-screen text
I4 = np.eye(4)

# ------------------------------------------------------------------------------------------- the site
R0 = 4.5                                         # cofferdam radius (sheet mid-line)
NSH = 28                                         # sheets around the ring (one corrugation each)
NPC = 14                                         # pieces (double sheets)
AMP = 0.16                                       # corrugation depth (half)
TK = 0.012                                       # half the steel thickness
ZS_TOP, ZS_BOT = 1.6, -10.5                      # sheet top / toe after driving
BED = -5.0                                       # riverbed level in the middle
SILT_B, GRAV_B, ZB = -6.6, -9.0, -17.0           # layer bottoms (silt, gravel) and the section bottom
Q = 12.0                                         # half size of the polar patch round the ring
XR, XB = 13.6, 20.0                              # water edge (x) and bank top start (|x|)
BANK_Z = 7.6
YW = 90.0                                        # river length each way (y)
YS = 44.0                                        # section face half length (y)
DECK0, DECK1 = 6.6, 7.8                          # girder bottom / deck top
COL_R, CAP_R = 1.5, 3.5
HEAD_Z = (5.2, 6.4)
PILES_XY = [(0.0, 0.0), (0.0, -2.1), (0.0, 2.1), (-2.1, 0.0), (-2.1, -2.1), (-2.1, 2.1)]
PILE_R, PILE_TOP, PILE_BOT = 0.42, -6.4, -15.0
P1X = -15.0                                      # the existing pier
TIP = np.array([0.0, 0.0, 21.0])                 # crane boom tip (over the ring centre)
PIV = np.array([-7.6, -12.2, 2.6])               # crane boom foot
SUN_AZ, SUN_EL = 118.0, 50.0                     # sun from the east-south-east: the section face is sunlit
_sd = np.array([math.sin(math.radians(SUN_AZ)) * math.cos(math.radians(SUN_EL)),
                math.cos(math.radians(SUN_AZ)) * math.cos(math.radians(SUN_EL)), math.sin(math.radians(SUN_EL))])
SUN_DIR = -_sd
HDRI = 'kloofendal_48d_partly_cloudy_puresky'
FLOW = 1.1                                       # river speed (m/s, +y) for the ripples and the drifting cloud


def trap(phase):
    return np.clip(1.7 * np.sin(phase), -1.0, 1.0)


def rmid(th):
    """The sheet mid-line radius at angle th (radians): a trapezoid corrugation, one wave per sheet."""
    return R0 + AMP * trap(NSH * np.asarray(th, float))


def bank_z(ax):
    """Ground height across the river (|x|): bed, shore, steep bank, top."""
    ax = np.abs(ax)
    z = np.where(ax < 9.0, BED, BED + (0.0 - BED) * np.clip((ax - 9.0) / (XR - 9.0), 0, 1) ** 1.3)
    u = np.clip((ax - XR) / (XB - XR), 0, 1)
    z = np.where(ax >= XR, BANK_Z * (u * u * (3 - 2 * u)), z)
    z = np.where(ax >= XB, BANK_Z, z)
    return z


def ground(x, y):
    x = np.asarray(x, float); y = np.asarray(y, float)
    z = bank_z(x)
    far = np.clip((np.abs(x) - 26.0) / 30.0, 0, 1)
    z = z + far * (2.5 * np.sin(x * 0.07 + 1.1) * np.sin(y * 0.05 + 0.3) + 1.6 * np.sin(y * 0.031 - x * 0.02) + 2.0) * far
    shore = np.clip(1 - np.abs(np.abs(x) - XR) / 2.5, 0, 1)
    z = z + shore * 0.12 * np.sin(y * 0.7 + x) + 0.06 * np.sin(y * 0.23 + 2 * x) * (np.abs(x) > 9)
    return z


def layer_wave(y, k):
    a = 0.28 * np.clip((np.abs(y) - 7.0) / 6.0, 0, 1)
    return a * np.sin(y * (0.21 + 0.07 * k) + 1.3 * k) + 0.6 * a * np.sin(y * 0.53 + k)


# ------------------------------------------------------------------------------------------- mesh helpers
def gtri(V, Nn=None, closed_u=False):
    """Vectorised grid_tris for big (nu, nv, 3) grids."""
    V = np.asarray(V, float)
    if Nn is None:
        du = np.roll(V, -1, 0) - np.roll(V, 1, 0) if closed_u else np.gradient(V, axis=0)
        dv = np.gradient(V, axis=1)
        Nn = np.cross(du, dv)
        Nn /= (np.linalg.norm(Nn, axis=2, keepdims=True) + 1e-12)
    if closed_u:
        V = np.concatenate([V, V[:1]], 0); Nn = np.concatenate([Nn, Nn[:1]], 0)
    a, b, c, d = V[:-1, :-1], V[1:, :-1], V[1:, 1:], V[:-1, 1:]
    na, nb, nc, nd = Nn[:-1, :-1], Nn[1:, :-1], Nn[1:, 1:], Nn[:-1, 1:]
    P = np.concatenate([np.stack([a, b, c], 2).reshape(-1, 3, 3), np.stack([a, c, d], 2).reshape(-1, 3, 3)])
    N = np.concatenate([np.stack([na, nb, nc], 2).reshape(-1, 3, 3), np.stack([na, nc, nd], 2).reshape(-1, 3, 3)])
    return P, N


def facing_up(PN):
    P, N = PN
    flip = N[..., 2].mean(1) < 0
    N = N.copy(); N[flip] *= -1
    return P, N


def oriented(PN, want):
    P, N = PN
    if float((N.reshape(-1, 3) @ np.array(want, float)).mean()) < 0:
        N = -N
    return P, N


def polar_patch(th0, th1, r_in_fn, r_out_fn, zfn, nth, nr):
    th = np.linspace(th0, th1, nth)
    s = np.linspace(0.0, 1.0, nr)
    ri, ro = r_in_fn(th), r_out_fn(th)
    rr = ri[:, None] + (ro - ri)[:, None] * s[None, :] ** 1.15
    X = rr * np.cos(th)[:, None]; Y = rr * np.sin(th)[:, None]
    Z = zfn(X, Y)
    return facing_up(gtri(np.dstack([X, Y, Z])))


def sq_out(th):
    return Q / np.maximum(np.abs(np.cos(th)), np.abs(np.sin(th)))


def rect_patch(x0, x1, y0, y1, zfn, dx, dy):
    xs = np.linspace(x0, x1, max(2, int(abs(x1 - x0) / dx) + 1))
    ys = np.linspace(y0, y1, max(2, int(abs(y1 - y0) / dy) + 1))
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    return facing_up(gtri(np.dstack([X, Y, zfn(X, Y)])))


def xs_dense(x0, x1):
    """x samples: fine near the river, coarse far out."""
    out = [x0]
    x = x0
    while x < x1 - 1e-6:
        ax = min(abs(x), abs(x + 0.01))
        step = 0.45 if ax < 24 else (1.5 if ax < 45 else 5.0)
        x = min(x1, x + step)
        out.append(x)
    return np.array(out)


def surf_rect(x0, x1, y0, y1, zfn, dy):
    xs = xs_dense(x0, x1)
    ys = np.linspace(y0, y1, max(2, int(abs(y1 - y0) / dy) + 1))
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    return facing_up(gtri(np.dstack([X, Y, zfn(X, Y)])))


def split_by_z(PN, cuts):
    """Split triangles by centroid height into bands: [(zmax, mat), ...] ascending; returns {mat: PN}."""
    P, N = PN
    zc = P[:, :, 2].mean(1)
    out = {}
    lo = -1e9
    for zmax, m in cuts:
        sel = (zc >= lo) & (zc < zmax)
        if sel.any():
            out.setdefault(m, []).append((P[sel], N[sel]))
        lo = zmax
    return {m: (np.concatenate([a for a, _ in v]), np.concatenate([b for _, b in v])) for m, v in out.items()}


def half_cyl(cx, cy, r, z0, z1, side, n=20, face_dx=0.02, top=True, bottom=False):
    """A cylinder cut by the plane x = 0: side -1 keeps x <= 0 (flat face at +face_dx), +1 keeps x >= 0."""
    if side < 0:
        a0, a1 = math.pi / 2, 3 * math.pi / 2
    else:
        a0, a1 = -math.pi / 2, math.pi / 2
    P, N = lathe([(r, z0), (r, z1)], n=n, c=(cx, cy), a0=a0, a1=a1)
    parts = [oriented((P, N), (side, 0, 0)) if False else (P, N)]
    fx = cx + (face_dx if side < 0 else -face_dx)
    y0, y1 = cy - r, cy + r
    nface = (-side, 0, 0)
    fv = np.array([[fx, y0, z0], [fx, y1, z0], [fx, y1, z1], [fx, y0, z1]])
    parts.append((np.array([[fv[0], fv[1], fv[2]], [fv[0], fv[2], fv[3]]]), np.array([[nface] * 3] * 2, float)))
    angs = np.linspace(a0, a1, n)
    for zz, nz, on in ((z1, 1.0, top), (z0, -1.0, bottom)):
        if not on:
            continue
        ring = np.stack([cx + r * np.cos(angs), cy + r * np.sin(angs), np.full(n, zz)], 1)
        c = np.array([fx, cy, zz])
        tris = np.array([[c, ring[i], ring[i + 1]] for i in range(n - 1)])
        parts.append((tris, np.tile([[0, 0, nz]], (len(tris), 3, 1)).astype(float)))
    return np.concatenate([p[0] for p in parts]), np.concatenate([p[1] for p in parts])


def quad(a, b, c, d, n):
    return np.array([[a, b, c], [a, c, d]], float), np.array([[n] * 3] * 2, float)


# ------------------------------------------------------------------------------------------- materials
def materials():
    mat('water', col=srgb(70, 168, 170), rough=0.06, f0=0.03, glossy=True)
    mat('water_e', col=srgb(70, 168, 170), rough=0.06, f0=0.03, glossy=True)
    mat('wsec', col=srgb(196, 232, 238), rough=0.1)
    mat('bed', tex=3, col=srgb(196, 172, 132), p=(0.06,))
    mat('bed_e', tex=3, col=srgb(196, 172, 132), p=(0.06,))
    mat('shore', tex=3, col=srgb(206, 196, 176), p=(0.10,))
    mat('shore_e', tex=3, col=srgb(206, 196, 176), p=(0.10,))
    mat('grass', tex=3, col=srgb(124, 170, 90), p=(0.10,))
    mat('grass_e', tex=3, col=srgb(124, 170, 90), p=(0.10,))
    mat('hill_far', col=srgb(146, 186, 126), rough=0.9)
    mat('silt', tex=3, col=srgb(206, 176, 128), p=(0.05,))
    mat('silt_e', tex=3, col=srgb(206, 176, 128), p=(0.05,))
    mat('gravel', tex=3, col=srgb(196, 186, 170), p=(0.18,))
    mat('gravel_e', tex=3, col=srgb(196, 186, 170), p=(0.18,))
    mat('rock', tex=3, col=srgb(200, 200, 198), p=(0.07,))
    mat('base', col=srgb(234, 236, 238), rough=0.9)
    mat('steel', col=srgb(112, 140, 168), rough=0.30, f0=0.08, glossy=True)          # dusty-blue sheet piles (the accent)
    mat('steel_e', col=srgb(112, 140, 168), rough=0.30, f0=0.08, glossy=True)
    mat('waler', col=srgb(96, 122, 150), rough=0.45, f0=0.05, glossy=True)
    mat('waler_e', col=srgb(96, 122, 150), rough=0.45, f0=0.05, glossy=True)
    mat('conc', tex=3, col=srgb(212, 212, 208), p=(0.04,))
    mat('conc_e', tex=3, col=srgb(212, 212, 208), p=(0.04,))
    mat('conc_old', tex=3, col=srgb(206, 206, 202), p=(0.04,))
    mat('conc_line', col=srgb(176, 176, 172), rough=0.8)
    mat('conc_line_e', col=srgb(176, 176, 172), rough=0.8)
    mat('rebar', col=srgb(118, 96, 84), rough=0.45, f0=0.06, glossy=True)
    mat('rebar_e', col=srgb(118, 96, 84), rough=0.45, f0=0.06, glossy=True)
    mat('asphalt', tex=3, col=srgb(150, 152, 156), p=(0.08,))
    mat('line', col=srgb(246, 246, 244), rough=0.5)
    mat('parapet', col=srgb(236, 236, 234), rough=0.5)
    mat('rail', col=srgb(206, 210, 214), rough=0.35, f0=0.05, glossy=True)
    mat('pontoon', col=srgb(150, 168, 182), rough=0.6)
    mat('pontoon_e', col=srgb(150, 168, 182), rough=0.6)
    mat('pump_e', col=srgb(238, 238, 236), rough=0.4, f0=0.04, glossy=True)
    mat('pumpb_e', col=srgb(112, 140, 168), rough=0.45, f0=0.04, glossy=True)
    mat('hose', col=srgb(92, 98, 106), rough=0.5)
    mat('hose_e', col=srgb(92, 98, 106), rough=0.5)
    mat('jet', col=srgb(236, 246, 250), rough=0.2, emis=(0.25, 0.28, 0.30))
    mat('barge', col=srgb(150, 168, 182), rough=0.6)
    mat('deckw', col=srgb(214, 206, 192), rough=0.8)
    mat('crane_w', col=srgb(240, 240, 238), rough=0.4, f0=0.04, glossy=True)
    mat('crane_b', col=srgb(112, 140, 168), rough=0.45, f0=0.04, glossy=True)
    mat('glass_d', col=srgb(150, 176, 194), rough=0.08, f0=0.06, glossy=True)
    mat('cable', col=srgb(70, 74, 80), rough=0.5)
    mat('exc', col=srgb(216, 192, 112), rough=0.5, f0=0.04, glossy=True)
    mat('exc_d', col=srgb(78, 82, 88), rough=0.7)
    mat('helmet', col=srgb(246, 246, 244), rough=0.3, f0=0.05, glossy=True)
    mat('ghost', col=srgb(214, 232, 248), rough=0.3)
    mat('ghost_line', col=srgb(170, 200, 232), rough=0.3)
    mat('cloud', col=srgb(236, 150, 130), rough=0.9)
    mat('splash', col=srgb(246, 250, 252), rough=0.9)
    mat('drop', col=srgb(230, 244, 248), rough=0.1, emis=(0.15, 0.17, 0.18))
    mat('foam', col=srgb(244, 248, 250), rough=0.9)
    mat('dust', col=srgb(196, 172, 132), rough=0.95)
    mat('bark', col=srgb(120, 96, 76), rough=0.9)
    mat('leaf', col=srgb(92, 140, 72), rough=0.8)
    mat('stone', col=srgb(190, 188, 182), rough=0.8)
    mat('sky', col=(0, 0, 0), emis=(0.78, 0.86, 0.98))


def kit_looks():
    if ph is None or not KIT:
        return
    for m in ('grass', 'grass_e'):
        ph.texture(m, 'grass_ground', tile=2.4, tint=srgb(146, 190, 104), tint_amount=0.6, detail=0.8, rough=0.95)
    ph.texture('hill_far', 'grass_ground', tile=8.0, tint=srgb(146, 186, 126), tint_amount=0.75, detail=0.4, rough=0.95)
    for m in ('bed', 'bed_e'):
        ph.texture(m, 'brown_mud_dry', tile=2.2, tint=srgb(196, 172, 132), tint_amount=0.8, detail=0.55, rough=0.95)
    for m in ('silt', 'silt_e'):
        ph.texture(m, 'brown_mud_dry', tile=1.8, tint=srgb(210, 180, 132), tint_amount=0.85, detail=0.5, rough=0.95)
    for m in ('shore', 'shore_e'):
        ph.texture(m, 'clean_pebbles', tile=1.6, tint=srgb(210, 200, 182), tint_amount=0.6, detail=0.8, rough=0.9)
    for m in ('gravel', 'gravel_e'):
        ph.texture(m, 'sandy_gravel', tile=1.1, tint=srgb(206, 176, 136), tint_amount=0.8, detail=0.9)
    ph.texture('rock', 'marble_cliff_02', tile=9.0, tint=srgb(206, 212, 220), tint_amount=0.9, detail=0.35, rough=0.9, normal=0.5)
    for m in ('conc', 'conc_e', 'conc_old', 'parapet'):
        ph.texture(m, 'concrete_floor_02', tile=2.0, tint=rk.MATS[rk.MATIDX[m]][1:4], tint_amount=0.92, detail=0.6, normal=0.9)
    ph.texture('asphalt', 'asphalt_02', tile=3.0, tint=srgb(150, 152, 156), tint_amount=0.8, detail=0.6)
    ph.texture('deckw', 'brown_planks_09', tile=1.5, tint=srgb(214, 206, 192), tint_amount=0.9, detail=0.5)


# ------------------------------------------------------------------------------------------- the river, ground, section
WATER_CUTS = [(1e9, 'water')]


def build_terrain():
    yr = 140.0
    for side, sfx in ((-1, ''), (1, '_e')):
        nm = 'terr' if side < 0 else 'terrE'
        a0, a1 = (math.pi / 2, 3 * math.pi / 2) if side < 0 else (-math.pi / 2, math.pi / 2)
        parts = [polar_patch(a0, a1, rmid, sq_out, ground, 14 * 48 // 2 + 1, 16)]
        xin, xout = (-Q, 0.0) if side < 0 else (0.0, Q)
        xfar0, xfar1 = (-160.0, -Q) if side < 0 else (Q, 160.0)
        parts.append(surf_rect(xin, xout, -yr, -Q, ground, 0.9))
        parts.append(surf_rect(xin, xout, Q, yr, ground, 0.9))
        parts.append(surf_rect(xfar0, xfar1, -yr, yr, ground, 0.9))
        P = np.concatenate([p[0] for p in parts]); N = np.concatenate([p[1] for p in parts])
        P = P.astype(np.float32); N = N.astype(np.float32)
        x_c = np.abs(P[:, :, 0].mean(1))
        zc = P[:, :, 2].mean(1)
        mats = np.where(zc < -0.35, 'bed', np.where(zc < 0.55, 'shore', np.where(x_c > 48, 'hill_far', 'grass')))
        for m in ('bed', 'shore', 'grass', 'hill_far'):
            sel = mats == m
            if sel.any():
                mm = m if (side < 0 or m == 'hill_far') else m + '_e'
                if side > 0 and m == 'hill_far':
                    mm = 'grass_e'
                add(nm, (P[sel], N[sel]), mm)
    # the pale base under the cut-away (seen only in x-ray)
    add('base', quad((0.0, -70, ZB - 0.02), (70.0, -70, ZB - 0.02), (70.0, 70, ZB - 0.02), (0.0, 70, ZB - 0.02), (0, 0, 1)), 'base')


def water_z(x, y):
    return np.zeros_like(np.asarray(x, float))


def build_water():
    for side in (-1, 1):
        nm, m = ('wat', 'water') if side < 0 else ('watE', 'water_e')
        a0, a1 = (math.pi / 2, 3 * math.pi / 2) if side < 0 else (-math.pi / 2, math.pi / 2)
        parts = [polar_patch(a0, a1, rmid, sq_out, water_z, 14 * 48 // 2 + 1, 10)]
        xin, xout = (-Q, 0.0) if side < 0 else (0.0, Q)
        parts.append(rect_patch(xin, xout, -YW, -Q, water_z, 1.0, 2.0))
        parts.append(rect_patch(xin, xout, Q, YW, water_z, 1.0, 2.0))
        xe = -(XR + 1.2) if side < 0 else XR + 1.2
        parts.append(rect_patch(min(xe, side * Q), max(xe, side * Q), -YW, YW, water_z, 0.6, 2.0))
        add(nm, (np.concatenate([p[0] for p in parts]), np.concatenate([p[1] for p in parts])), m)
        # the water inside the ring (its level drops in the pump-out and rises again at the end)
        dn, dm = ('disk', 'water') if side < 0 else ('diskE', 'water_e')
        add(dn, polar_patch(a0, a1, lambda th: np.zeros_like(th) + 0.01, rmid, water_z, 14 * 48 // 2 + 1, 8), dm)


def build_section():
    """The x-ray cut at x = 0: water (pale clear), silt, gravel and rock bands; the silt inside the ring is the plug."""
    ys = np.linspace(-YS, YS, 177)

    def band(y0, y1, zlo_fn, zhi_fn, m, name):
        sel = (ys >= y0 - 1e-9) & (ys <= y1 + 1e-9)
        yy = ys[sel]
        if y0 not in yy:
            yy = np.concatenate([[y0], yy])
        if y1 not in yy:
            yy = np.concatenate([yy, [y1]])
        yy = np.unique(yy)
        lo, hi = zlo_fn(yy), zhi_fn(yy)
        V = np.zeros((len(yy), 2, 3))
        V[:, 0] = np.stack([np.zeros_like(yy), yy, lo], 1); V[:, 1] = np.stack([np.zeros_like(yy), yy, hi], 1)
        Nn = np.zeros_like(V); Nn[..., 0] = 1.0
        add(name, gtri(V, Nn), m)

    silt_b = lambda y: SILT_B + layer_wave(y, 1)
    grav_b = lambda y: GRAV_B + layer_wave(y, 2)
    bedz = lambda y: np.full_like(y, BED) + 0.0 * y
    for y0, y1 in ((-YS, -R0), (R0, YS)):
        band(y0, y1, silt_b, bedz, 'silt', 'sec')
    band(-YS, YS, grav_b, silt_b, 'gravel', 'sec')
    band(-YS, YS, lambda y: np.full_like(y, ZB), grav_b, 'rock', 'sec')
    if BLENDER_RUN:
        for y0, y1 in ((-YS, -R0), (R0, YS)):
            band(y0, y1, bedz, lambda y: np.zeros_like(y) - 0.01, 'wsec', 'wsec')
        band(-R0, R0, bedz, lambda y: np.zeros_like(y) - 0.01, 'wsec', 'wsec_in')
    # the plug: the silt inside the ring (dug out in line 5)
    for side in (-1, 1):
        a0, a1 = (math.pi / 2, 3 * math.pi / 2) if side < 0 else (-math.pi / 2, math.pi / 2)
        nm = 'plug' if side < 0 else 'plugE'
        add(nm, polar_patch(a0, a1, lambda th: np.zeros_like(th) + 0.01, rmid, lambda X, Y: np.full_like(X, BED), 14 * 48 // 2 + 1, 8),
            'bed' if side < 0 else 'bed_e')
        if side < 0:
            add(nm, quad((0.004, -R0, SILT_B), (0.004, R0, SILT_B), (0.004, R0, BED), (0.004, -R0, BED), (1, 0, 0)), 'silt')
        # the pit floor (gravel top), uncovered when the plug is dug out
        pn = 'pit' if side < 0 else 'pitE'
        add(pn, polar_patch(a0, a1, lambda th: np.zeros_like(th) + 0.01, rmid, lambda X, Y: np.full_like(X, SILT_B - 0.003),
                            14 * 48 // 2 + 1, 8), 'gravel' if side < 0 else 'gravel_e')


# ------------------------------------------------------------------------------------------- sheet piles
def sheet_geom(th0, th1, z0, z1, n=48):
    th = np.linspace(th0, th1, n)
    rm = rmid(th)
    parts = []
    for sgn in (1, -1):
        r = rm + sgn * TK
        V = np.zeros((n, 2, 3))
        V[:, 0] = np.stack([r * np.cos(th), r * np.sin(th), np.full(n, z0)], 1)
        V[:, 1] = np.stack([r * np.cos(th), r * np.sin(th), np.full(n, z1)], 1)
        PN = gtri(V)
        thm = 0.5 * (th0 + th1)
        parts.append(oriented(PN, (sgn * math.cos(thm), sgn * math.sin(thm), 0)))
    V = np.zeros((n, 2, 3))
    for j, sgn in enumerate((-1, 1)):
        r = rm + sgn * TK
        V[:, j] = np.stack([r * np.cos(th), r * np.sin(th), np.full(n, z1)], 1)
    parts.append(facing_up(gtri(V)))
    return np.concatenate([p[0] for p in parts]), np.concatenate([p[1] for p in parts])


SH_SPAN = 2 * math.pi / NPC


def sheet_theta(k):
    th0 = math.pi / 2 + k * SH_SPAN
    return th0, th0 + SH_SPAN


def sheet_mat(k):
    th0, th1 = sheet_theta(k)
    return 'steel' if math.cos(0.5 * (th0 + th1)) < 0 else 'steel_e'


def build_sheets():
    for k in range(NPC):
        th0, th1 = sheet_theta(k)
        add(f'sh{k}', sheet_geom(th0 + 0.0015, th1 - 0.0015, ZS_BOT, ZS_TOP), sheet_mat(k))
    # the hook sheet (frame 1), a double sheet standing off the ring close to the lens
    PN = sheet_geom(-0.5 * SH_SPAN, 0.5 * SH_SPAN, ZS_BOT, ZS_TOP)
    th = math.radians(-58.0)
    M = T(HOOK_AT[0], HOOK_AT[1], 0) @ R('z', th + math.pi) @ T(-R0, 0, 0)
    add('hook', xform(PN, M), 'steel_e')
    # the waler: an H-beam ring braced inside the top of the wall
    for side in (-1, 1):
        a0, a1 = (math.pi / 2, 3 * math.pi / 2) if side < 0 else (-math.pi / 2, math.pi / 2)
        prof = [(R0 - 0.30, 0.95), (R0 - 0.30, 1.30), (R0 - 0.62, 1.30), (R0 - 0.62, 0.95), (R0 - 0.30, 0.95)]
        P, N = lathe(prof, n=60, a0=a0, a1=a1)
        add('waler' if side < 0 else 'walerE', (P, N), 'waler' if side < 0 else 'waler_e')
        for a in (a0, a1):                                  # close the ends at the cut
            y = math.sin(a)
            r0, r1, z0_, z1_ = R0 - 0.62, R0 - 0.30, 0.95, 1.30
            n = (math.cos(a + (math.pi / 2 if a == a0 else -math.pi / 2)), math.sin(a + (math.pi / 2 if a == a0 else -math.pi / 2)), 0)
            add('waler' if side < 0 else 'walerE', quad((r0 * math.cos(a), r0 * y, z0_), (r1 * math.cos(a), r1 * y, z0_), (r1 * math.cos(a), r1 * y, z1_), (r0 * math.cos(a), r0 * y, z1_), n), 'waler' if side < 0 else 'waler_e')


HOOK_AT = (1.7, -7.4)

# ------------------------------------------------------------------------------------------- foundation and pier
CAP_L = [(SILT_B, -5.8), (-5.8, BED - 0.06)]
COL_L = [(BED - 0.06, -3.0), (-3.0, -1.0), (-1.0, 1.0), (1.0, 3.1), (3.1, HEAD_Z[0])]


def build_foundation():
    for k, (x, y) in enumerate(PILES_XY):
        if x == 0.0:
            add(f'pile{k}', half_cyl(0.0, y, PILE_R, PILE_BOT, PILE_TOP, -1, n=18, face_dx=0.025, bottom=True), 'conc')
        else:
            add(f'pile{k}', lathe([(0.0, PILE_BOT - 0.05), (PILE_R, PILE_BOT + 0.05), (PILE_R, PILE_TOP), (0.0, PILE_TOP)], n=20,
                                 c=(x, y)), 'conc')
    for i, (z0, z1) in enumerate(CAP_L):
        add(f'cap{i}', half_cyl(0.0, 0.0, CAP_R, z0, z1, -1, n=40, face_dx=0.03), 'conc')
        add(f'capE{i}', half_cyl(0.0, 0.0, CAP_R, z0, z1, 1, n=40, face_dx=-0.002), 'conc_e')
    for i, (z0, z1) in enumerate(COL_L):
        add(f'col{i}', half_cyl(0.0, 0.0, COL_R, z0, z1, -1, n=32, face_dx=0.035), 'conc')
        add(f'colE{i}', half_cyl(0.0, 0.0, COL_R, z0, z1, 1, n=32, face_dx=-0.002), 'conc_e')
        for zl in np.arange(math.ceil(z0 / 1.2) * 1.2, z1 - 0.05, 1.2):      # faint formwork joints
            if zl - z0 < 0.05:
                continue
            for side, nm, m in ((-1, f'col{i}', 'conc_line'), (1, f'colE{i}', 'conc_line_e')):
                a0, a1 = (math.pi / 2 + 0.02, 3 * math.pi / 2 - 0.02) if side < 0 else (-math.pi / 2 + 0.02, math.pi / 2 - 0.02)
                add(nm, lathe([(COL_R + 0.006, zl - 0.012), (COL_R + 0.006, zl + 0.012)], n=32, a0=a0, a1=a1), m)
    head(0.0, 'head', 'conc')
    # the rebar cage (west half / east half)
    rc, z0, z1 = 1.18, -6.45, 4.9
    for side, nm, m in ((-1, 'cage', 'rebar'), (1, 'cageE', 'rebar_e')):
        angs = [a for a in np.linspace(0, 2 * math.pi, 26, endpoint=False) if (math.cos(a) < 1e-6) == (side < 0)]
        for a in angs:
            add(nm, tube([(rc * math.cos(a), rc * math.sin(a), z0), (rc * math.cos(a), rc * math.sin(a), z1)], 0.032, n=6, caps=False), m)
        a0, a1 = (math.pi / 2, 3 * math.pi / 2) if side < 0 else (-math.pi / 2, math.pi / 2)
        for z in np.linspace(z0 + 0.3, z1 - 0.1, 20):
            pts = [((rc + 0.04) * math.cos(a), (rc + 0.04) * math.sin(a), z) for a in np.linspace(a0, a1, 15)]
            add(nm, tube(pts, 0.022, n=5, caps=False), m)
    # the lifting sling and crane line (shown while the cage lowers)
    add('sling', tube([(0, 0, z1 + 2.2), (-rc * 0.7, rc * 0.7, z1)], 0.03, n=5), 'cable')
    add('sling', tube([(0, 0, z1 + 2.2), (rc * 0.7, -rc * 0.7, z1)], 0.03, n=5), 'cable')
    add('sling', tube([(0, 0, z1 + 2.2), (-rc * 0.7, -rc * 0.7, z1)], 0.03, n=5), 'cable')
    add('sling', tube([(0, 0, z1 + 2.2), (rc * 0.7, rc * 0.7, z1)], 0.03, n=5), 'cable')
    add('sling', ellipsoid((0, 0, z1 + 2.3), (0.18, 0.18, 0.25), 8), 'crane_b')
    # the tremie (concrete pour pipe) and its stream
    add('tremie', tube([(-0.55, 0.85, 4.0), (-0.55, 0.85, 22.0)], 0.16, n=10), 'hose')
    add('stream', tube([(-0.55, 0.85, 0.0), (-0.55, 0.85, 1.0)], 0.13, n=10), 'conc')


def head(x, nm, m):
    z0, z1 = HEAD_Z
    hw = 5.2
    # a hammerhead: a tapered beam across the deck width, two bearings on top
    V = np.array([[x - 1.5, -2.0, z0], [x + 1.5, -2.0, z0], [x + 1.5, 2.0, z0], [x - 1.5, 2.0, z0],
                  [x - 1.5, -hw, z1 - 0.55], [x + 1.5, -hw, z1 - 0.55], [x + 1.5, hw, z1 - 0.55], [x - 1.5, hw, z1 - 0.55]])
    add(nm, box(x - 1.5, -hw, z1 - 0.55, x + 1.5, hw, z1), m)
    for sgn in (-1, 1):
        a, b, c, d = (V[0], V[1], V[5], V[4]) if sgn < 0 else (V[3], V[2], V[6], V[7])
        if sgn < 0:
            P = np.array([[a, b, c], [a, c, d]]); n = np.cross(b - a, c - a); n /= np.linalg.norm(n)
        else:
            P = np.array([[a, c, b], [a, d, c]]); n = np.cross(c - a, b - a); n /= np.linalg.norm(n)
        add(nm, (P, np.array([[n] * 3] * 2)), m)
    add(nm, box(x - 1.5, -2.0, z0, x + 1.5, 2.0, z1 - 0.55), m)
    for y in (-3.0, 3.0):
        add(nm, box(x - 0.5, y - 0.5, z1, x + 0.5, y + 0.5, DECK0 - 0.005), 'rail')


def build_existing_pier():
    zb = float(ground(P1X, 0.0)) - 0.3
    add('p1', lathe([(0.0, zb), (COL_R, zb), (COL_R, HEAD_Z[0]), (0.0, HEAD_Z[0])], n=40, c=(P1X, 0.0)), 'conc_old')
    head(P1X, 'p1', 'conc_old')


# ------------------------------------------------------------------------------------------- the bridge deck
def deck_geom(x0, x1):
    parts = []
    hw = 5.6
    parts.append((box(x0, -hw, DECK1 - 0.32, x1, hw, DECK1 - 0.04), 'parapet'))                 # slab
    parts.append((box(x0, -3.6, DECK0, x1, 3.6, DECK1 - 0.32), 'parapet'))                       # box girder
    parts.append((box(x0, -hw + 0.4, DECK1 - 0.04, x1, hw - 0.4, DECK1), 'asphalt'))
    for y in (-hw + 0.2, hw - 0.2):
        parts.append((box(x0, y - 0.2, DECK1 - 0.04, x1, y + 0.2, DECK1 + 0.55), 'parapet'))
        parts.append((box(x0, y - 0.04, DECK1 + 0.55, x1, y + 0.04, DECK1 + 1.05), 'rail'))
    for y in (-3.9, 3.9):
        parts.append((box(x0, y - 0.06, DECK1 + 0.001, x1, y + 0.06, DECK1 + 0.008), 'line'))
    return parts


def build_deck():
    for g, m in deck_geom(-XB - 0.5, -5.62):
        add('deckW', g, m)
    for g, m in deck_geom(-5.52, XB + 0.4):
        add('deckS', g, m)
    for sgn in (-1, 1):
        nm = 'abutW' if sgn < 0 else 'abutE'
        x0, x1 = (-XB - 1.5, -XB - 0.5) if sgn < 0 else (XB + 0.4, XB + 1.4)
        add(nm, box(x0, -6.2, BANK_Z - 4.0, x1, 6.2, DECK0 - 0.01), 'conc_old' if sgn < 0 else 'conc_e')
        # the road on the bank
        xa, xb = (-120.0, -XB - 0.5) if sgn < 0 else (XB + 0.4, 120.0)
        add(nm, box(xa, -5.6, BANK_Z - 0.2, xb, 5.6, DECK1 - 0.04), 'conc_old' if sgn < 0 else 'conc_e')
        add(nm, box(xa, -5.2, DECK1 - 0.04, xb, 5.2, DECK1), 'asphalt' if sgn < 0 else 'conc_e')


# ------------------------------------------------------------------------------------------- site kit
PONT = (5.1, 7.6, -4.8, -2.0)                     # pontoon x0, x1, y0, y1
PONT_Z = 0.45


def build_pump():
    x0, x1, y0, y1 = PONT
    add('pont', rbox(((x0 + x1) / 2, (y0 + y1) / 2, PONT_Z - 0.35), (x1 - x0, y1 - y0, 0.7), 0.08), 'pontoon_e')
    add('pump', rbox((6.55, -3.55, PONT_Z + 0.42), (1.3, 0.9, 0.84), 0.06), 'pump_e')
    add('pump', lathe([(0.0, PONT_Z + 0.85), (0.22, PONT_Z + 0.85), (0.22, PONT_Z + 1.2), (0.0, PONT_Z + 1.2)], n=16, c=(6.2, -3.4)), 'pumpb_e')
    add('pump', box(5.95, -4.1, PONT_Z, 7.15, -3.0, PONT_Z + 0.06), 'pumpb_e')
    for x in (x0 + 0.1, x1 - 0.1):
        add('pont', tube([(x, y0 + 0.1, PONT_Z + 0.9), (x, y1 - 0.1, PONT_Z + 0.9)], 0.03, n=6), 'pumpb_e')
        for y in (y0 + 0.1, y1 - 0.1):
            add('pont', tube([(x, y, PONT_Z), (x, y, PONT_Z + 0.9)], 0.03, n=6), 'pumpb_e')
    # suction hose: from the pump over the wall top and down inside to the floor
    th = math.radians(-32.0)
    rw = R0 + 0.05
    pts = [(6.0, -3.3, PONT_Z + 0.6), (5.5, -3.1, PONT_Z + 1.4), (rw * math.cos(th) + 0.3, rw * math.sin(th) - 0.2, ZS_TOP + 0.55),
           (rw * math.cos(th) - 0.4, rw * math.sin(th) + 0.25, ZS_TOP + 0.3), (3.2, -1.9, -1.0), (2.9, -1.75, -3.5), (2.7, -1.6, BED + 0.25)]
    add('hose_s', tube(pts, 0.11, n=10), 'hose_e')
    # discharge hose: out over the side into the river
    add('hose_d', tube([(7.1, -3.9, PONT_Z + 0.5), (7.6, -4.6, PONT_Z + 0.7), (8.0, -5.4, PONT_Z + 0.5)], 0.12, n=10), 'hose_e')
    add('jet', tube([(8.05, -5.5, PONT_Z + 0.48), (8.6, -6.4, 0.55), (9.0, -7.0, 0.05)], [0.11, 0.16, 0.24], n=10), 'jet')


def build_barge():
    bx0, bx1, by0, by1 = -12.0, -4.8, -17.0, -9.6
    add('barge', box(bx0, by0, -0.55, bx1, by1, 0.75), 'barge')
    add('barge', box(bx0 + 0.15, by0 + 0.15, 0.75, bx1 - 0.15, by1 - 0.15, 0.80), 'deckw')
    # crane: turntable, cab, counterweight, boom, A-frame and pendants
    cx, cy = -8.6, -13.6
    add('barge', lathe([(0.0, 0.8), (1.5, 0.8), (1.5, 1.2), (0.0, 1.2)], n=24, c=(cx, cy)), 'crane_b')
    add('barge', rbox((cx - 0.4, cy - 0.6, 2.15), (2.6, 3.6, 1.9), 0.12), 'crane_w')
    add('barge', box(cx + 0.95, cy - 0.2, 1.75, cx + 1.02, cy + 1.0, 2.75), 'glass_d')
    add('barge', rbox((cx - 1.6, cy - 2.0, 2.0), (2.0, 1.4, 1.5), 0.1), 'crane_b')
    d = TIP - PIV
    L = float(np.linalg.norm(d))
    for k in range(4):
        s0, s1 = k / 4, (k + 1) / 4
        w0, w1 = 0.80 - 0.45 * s0, 0.80 - 0.45 * s1
        a, b = PIV + d * s0, PIV + d * s1
        n = 6
        prof = []
        for (ox, oy) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            prof.append((ox, oy))
        u = d / L
        e1 = np.cross(u, [0, 0, 1.0]); e1 /= np.linalg.norm(e1); e2 = np.cross(e1, u)
        for (ox, oy) in prof:
            p0 = a + e1 * ox * w0 / 2 + e2 * oy * w0 / 2
            p1 = b + e1 * ox * w1 / 2 + e2 * oy * w1 / 2
            add('barge', tube([tuple(p0), tuple(p1)], 0.07, n=n), 'crane_w')
        for j in range(5):
            s = s0 + (s1 - s0) * j / 5
            w = 0.80 - 0.45 * s
            c = PIV + d * s
            for (o1, o2), (q1, q2) in ((((-1, -1), (1, 1))), (((1, -1), (-1, 1)))):
                p0 = c + e1 * o1 * w / 2 + e2 * o2 * w / 2
                c2 = PIV + d * (s + (s1 - s0) / 5)
                w2 = 0.80 - 0.45 * (s + (s1 - s0) / 5)
                p1 = c2 + e1 * q1 * w2 / 2 + e2 * q2 * w2 / 2
                add('barge', tube([tuple(p0), tuple(p1)], 0.035, n=5, caps=False), 'crane_w')
    add('barge', tube([tuple(TIP), tuple(TIP + np.array([0, 0, -0.6]))], 0.28, n=10), 'crane_b')       # sheave block
    af = np.array([cx - 1.4, cy - 1.8, 6.5])
    add('barge', tube([(cx - 0.2, cy - 1.2, 2.4), tuple(af)], 0.09, n=6), 'crane_w')
    add('barge', tube([tuple(af), tuple(PIV + d * 0.98)], 0.03, n=5), 'cable')
    add('barge', tube([tuple(af), tuple(PIV + d * 0.98 + np.array([0.3, -0.3, 0]))], 0.03, n=5), 'cable')
    # the crane line (shown while lifting)
    add('line', tube([(0, 0, 0.0), (0, 0, 1.0)], 0.03, n=5), 'cable')


def build_excavator():
    """A compact excavator, built facing +y at the origin; its arm is a separate piece (pivot at the boom foot)."""
    for sx in (-0.55, 0.55):
        add('exc', rbox((sx, 0.0, 0.22), (0.34, 1.9, 0.44), 0.12), 'exc_d')
    add('exc', rbox((0.0, -0.1, 0.62), (1.35, 1.5, 0.46), 0.08), 'exc')
    add('exc', rbox((-0.25, 0.15, 1.2), (0.8, 0.85, 0.75), 0.08), 'exc')
    add('exc', box(-0.58, 0.40, 0.95, -0.12, 0.60, 1.45), 'glass_d')
    add('exc', rbox((0.0, -0.85, 0.8), (1.25, 0.32, 0.5), 0.1), 'exc_d')
    add('excarm', tube([(0.35, 0.55, 0.85), (0.35, 1.5, 1.9), (0.35, 2.5, 1.6)], 0.11, n=8), 'exc')
    add('excarm', tube([(0.35, 2.5, 1.6), (0.35, 2.75, 0.55)], 0.085, n=8), 'exc')
    add('excarm', rbox((0.35, 2.75, 0.35), (0.5, 0.35, 0.35), 0.06), 'exc_d')


def add_helmet(fig):
    p = fig.p
    hx, hy, hz = p['head']
    zc = p['neck'] + 0.6 * hz
    prof = [(0.0, zc + hz * 1.02), (hx * 0.6, zc + hz * 0.95), (hx * 1.0, zc + hz * 0.55), (hx * 1.12, zc + hz * 0.12),
            (hx * 1.30, zc + hz * 0.02), (hx * 1.30, zc - hz * 0.02), (hx * 1.05, zc + hz * 0.04)]
    P, N = lathe(prof, n=24, c=(0.0, 0.010))
    add(f'{fig.inst}_head', xform((P, N), fig.bind['head']), 'helmet')


WORKER = dict(skin=(206, 160, 128), top=(206, 224, 72), bottom=(64, 78, 104), shoes=(70, 64, 58), sole=(60, 58, 56),
              hair=(70, 54, 42), hair_style='short', sleeves='long')
W1 = W2 = W3 = None


def build():
    global W1, W2, W3
    materials()
    build_terrain()
    build_water()
    build_section()
    build_sheets()
    build_foundation()
    build_existing_pier()
    build_deck()
    build_pump()
    build_barge()
    build_excavator()
    build_ghost()
    build_fx()
    if not BLENDER_RUN:
        for bb in (box(-400, 600, -40, 400, 602, 300), box(-400, -602, -40, 400, -600, 300), box(-402, -600, -40, -400, 600, 300),
                   box(400, -600, -40, 402, 600, 300), box(-400, -600, 298, 400, 600, 300)):
            add('skybox', bb, 'sky')
    add('_t', (np.array([[[0, 0, -60.0], [0.001, 0, -60.0], [0, 0.001, -60.0]]]), np.array([[[0, 0, 1.0]] * 3])), 'base')
    W1 = fg.Person('w1', 'man', look=dict(WORKER, skin=(214, 172, 140))).build('stand', at=(W1_AT[0], W1_AT[1], W1_AT[2]))
    W2 = fg.Person('w2', 'man', look=dict(WORKER, skin=(176, 128, 96), hair=(40, 34, 30))).build('stand', at=(0, 0, 0))
    W3 = fg.Person('w3', 'woman', look=dict(WORKER, skin=(226, 186, 156), hair=(150, 104, 66), hair_style='bun')).build('stand', at=(0, 0, 0))
    for w in (W1, W2, W3):
        add_helmet(w)
    if ph is not None and KIT:
        kit_looks()
        for i, (x, y, h, yaw) in enumerate(((-27.0, 14.0, 7.0, 10), (-31.0, -9.0, 8.5, 70), (-25.5, -31.0, 6.5, 150), (-36.0, 30.0, 9.0, 200))):
            ph.model(f'treeW{i}', 'fir_sapling' if i % 2 else 'pine_sapling_small', at=(x, y, float(ground(x, y))), height=h, yaw=yaw,
                     proxy_mat='leaf')
        for i, (x, y, h, yaw) in enumerate(((27.0, 16.0, 7.5, 40), (30.0, -12.0, 8.0, 120))):
            ph.model(f'treeE{i}', 'fir_sapling' if i % 2 else 'pine_sapling_small', at=(x, y, float(ground(x, y))), height=h, yaw=yaw,
                     proxy_mat='leaf')
        for i, (x, y, s) in enumerate(((-14.6, -4.0, 1.3), (-15.2, 6.5, 1.0), (-14.2, 18.0, 1.5))):
            ph.model(f'rockW{i}', 'rock_moss_set_01' if False else 'boulder_01', at=(x, y, float(ground(x, y)) - 0.2), size=s, yaw=37 * i,
                     proxy_mat='stone')
        ph.model('shrubW', 'shrub_02', at=(-22.0, -3.0, float(ground(-22.0, -3.0))), height=1.4, yaw=30, proxy_mat='leaf')
        ph.credits(HERE)
    else:
        for i, (x, y, h) in enumerate(((-27.0, 14.0, 7.0), (-31.0, -9.0, 8.5), (-25.5, -31.0, 6.5), (-36.0, 30.0, 9.0))):
            z = float(ground(x, y))
            add(f'treeW{i}', lathe([(0.0, z + 1.0), (h * 0.18, z + 1.2), (0.0, z + h)], n=10, c=(x, y)), 'leaf')
        for i, (x, y, h) in enumerate(((27.0, 16.0, 7.5), (30.0, -12.0, 8.0))):
            z = float(ground(x, y))
            add(f'treeE{i}', lathe([(0.0, z + 1.0), (h * 0.18, z + 1.2), (0.0, z + h)], n=10, c=(x, y)), 'leaf')


# ------------------------------------------------------------------------------------------- the ghost (line 2)
GH_X, GH_Y = -1.6, -2.0


def build_ghost():
    add('g_hop', lathe([(0.15, 4.0), (0.9, 5.2), (0.9, 6.2), (0.0, 6.2)], n=24, c=(GH_X, GH_Y)), 'ghost')
    add('g_str', tube([(GH_X, GH_Y, 0.0), (GH_X, GH_Y, 1.0)], 0.32, n=12), 'ghost')
    add('g_lump', ellipsoid((0, 0, 0), (1.0, 1.0, 1.0), 14), 'ghost')
    if BLENDER_RUN:
        for k in range(N_CLOUD):
            card(f'cl{k}', 'cloud')
    else:
        for k in range(N_CLOUD):
            add(f'cl{k}', ellipsoid((0, 0, 0), (0.5, 0.5, 0.5), 8), 'cloud')


N_CLOUD = 30


def card(inst, m):
    n = 1
    add(inst, (np.array([[[-0.5, 0, -0.5], [0.5, 0, -0.5], [0.5, 0, 0.5]], [[-0.5, 0, -0.5], [0.5, 0, 0.5], [-0.5, 0, 0.5]]]),
               np.array([[[0, -1.0, 0]] * 3] * 2)), m)


# ------------------------------------------------------------------------------------------- splashes, foam, dust
SPLASH = []                                      # (t, x, y, z, size)
N_DROPS = 6


def build_fx():
    for k in range(len(SPLASH_SPEC)):
        if BLENDER_RUN:
            card(f'spl{k}', 'splash')
        else:
            add(f'spl{k}', ellipsoid((0, 0, 0), (0.5, 0.5, 0.3), 8), 'splash')
        for j in range(N_DROPS):
            add(f'spd{k}_{j}', ellipsoid((0, 0, 0), (0.07, 0.07, 0.09), 6), 'drop')
    for k in range(len(DUST_SPEC)):
        if BLENDER_RUN:
            card(f'dst{k}', 'dust')
        else:
            add(f'dst{k}', ellipsoid((0, 0, 0), (0.5, 0.5, 0.3), 8), 'dust')
    for k in range(N_FOAM):
        if BLENDER_RUN:
            card(f'fm{k}', 'splash')
        else:
            add(f'fm{k}', ellipsoid((0, 0, 0), (0.5, 0.5, 0.25), 8), 'foam')
    if BLENDER_RUN:
        card('jsp', 'splash')
    else:
        add('jsp', ellipsoid((0, 0, 0), (0.5, 0.5, 0.3), 8), 'foam')


N_FOAM = 14


# ------------------------------------------------------------------------------------------- camera
def P_(x, y, z, yaw, pitch, vf=60.0):
    return dict(pos=(x, y, z), yaw=yaw, pitch=pitch, vf=vf)


def look(x, y, z, tx, ty, tz, vf=60.0):
    dx, dy, dz = tx - x, ty - y, tz - z
    return P_(x, y, z, math.degrees(math.atan2(dx, dy)), math.degrees(math.atan2(dz, math.hypot(dx, dy))), vf)


ST = [
    (0.00, 1.40, (look(9.0, -16.0, 9.0, -4.8, 0.0, 3.4, 68), look(8.4, -15.0, 9.4, -4.9, 0.2, 3.4, 66)), False),          # 0 hook
    (1.55, 3.55, (look(26.0, -25.0, 13.0, -3.0, 0.0, 4.0, 54), look(24.0, -24.0, 14.5, -3.0, 0.0, 4.0, 52)), False),      # 1 wide
    (3.70, 5.75, (look(17.0, -20.0, 7.0, -2.0, -1.0, -4.0, 52), look(15.0, -17.0, 4.5, -1.5, -0.5, -4.2, 52)), True),      # 2 x-ray, ghost
    (5.90, 8.20, (look(16.0, -10.0, 0.0, -1.5, 2.0, -3.8, 54), look(15.0, -4.0, -0.5, -1.5, 5.5, -4.0, 52)), False),       # 3 the cloud
    (8.35, 10.10, (look(9.2, -11.2, 2.8, 2.2, -3.0, 0.0, 66), look(8.2, -10.2, 3.6, 2.0, -2.5, 0.0, 64)), False),         # 4 first sheets
    (10.25, 13.95, (look(15.0, -16.0, 15.0, 0.0, 0.0, -1.0, 54), look(12.0, -16.0, 17.0, 0.0, 0.0, -1.5, 52)), False),    # 5 the ring
    (14.10, 15.20, (look(13.0, -10.0, 6.0, 3.0, -2.0, -1.0, 58), look(12.0, -8.5, 7.5, 2.0, -1.5, -2.0, 56)), False),     # 6 pump
    (15.35, 19.25, (look(9.5, -9.5, 5.2, 0.0, 0.0, -3.2, 56), look(6.0, -13.0, 16.5, 0.0, 0.0, -4.0, 54)), False),       # 7 the drain: rim level, craning up
    (19.40, 21.40, (look(13.0, -4.0, -3.0, -1.5, 0.0, -6.0, 60), look(10.5, 2.0, -3.5, -1.5, 0.3, -6.0, 58)), True),      # 8 dig (x-ray)
    (21.55, 23.75, (look(17.0, -1.0, -7.0, -0.5, 0.0, -10.5, 58), look(15.5, 1.5, -6.0, -0.5, 0.0, -10.0, 56)), True),    # 9 piles
    (23.90, 25.85, (look(15.0, -7.0, 3.0, -0.5, 0.0, -3.0, 58), look(13.5, -5.0, 1.5, -0.5, 0.0, -3.5, 56)), False),      # 10 cage
    (26.00, 29.05, (look(14.0, 5.0, -2.0, -0.5, 0.0, -3.5, 58), look(15.0, 2.5, 0.5, -0.5, 0.0, -2.0, 56)), False),       # 11 pour
    (29.20, 31.20, (look(13.0, -13.0, 3.0, 0.0, 0.0, 3.0, 58), look(11.0, -12.0, 4.5, 0.0, 0.0, 3.5, 56)), False),        # 12 above water
    (31.35, 33.65, (look(14.0, -15.0, 13.0, 0.0, 0.0, 0.0, 54), look(12.0, -14.0, 14.0, 0.0, 0.0, 0.0, 52)), False),      # 13 walls out
    (33.80, 35.90, (look(10.0, -12.0, 11.0, 0.0, 0.0, -2.0, 54), look(8.0, -11.0, 9.0, 0.0, 0.0, -1.5, 54)), False),     # 14 the river back
    (36.05, 38.55, (look(14.0, -14.0, 9.5, 1.0, 0.0, 6.5, 54), look(11.5, -12.0, 10.0, -0.5, 0.0, 6.6, 54)), False),      # 15 the deck
    (38.55, DUR, (look(11.5, -12.0, 10.0, -0.5, 0.0, 6.6, 54), look(25.0, -27.0, 15.0, -1.0, 0.0, 5.0, 50)), False),       # 16 final drift
]
PAN = 12.0
SHAKES = []                                      # (t, amplitude)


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
        c = look(*q[:6], q[6] if len(q) > 6 else 60); c['vfov'] = c.pop('vf')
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
            else:
                s = 0.55 * u + 0.45 * (1 - (1 - u) ** 3)
            c = _pose(a, b, s)
            c['yaw'] += pan_of(i) * (s - 0.5)
            if i == 0:                                   # frame 1 tilts down with the falling sheet
                k = 1 - smooth(c01(t / 0.34))
                c['pitch'] += 9.0 * k
            return shake(c, t)
        n0, _, (na, nb), cut = ST[i + 1]
        if t < n0:
            if cut:
                return shake(_pose(a, b, 1.0 + (t - t1) / (t1 - t0)), t) if t < (t1 + n0) / 2 else _pose(na, nb, 0.0)
            u = smooth((t - t1) / (n0 - t1))
            A, Bc = _pose(a, b, 1.0), _pose(na, nb, 0.0)
            A['yaw'] += pan_of(i) * 0.5
            Bc['yaw'] -= pan_of(i + 1) * 0.5
            c = lerp_cam(A, Bc, u, lift=1.5)
            c['vfov'] = A['vfov'] + (Bc['vfov'] - A['vfov']) * u
            return c
    return _pose(*ST[-1][2], 1.0)


# ------------------------------------------------------------------------------------------- beat sheet (seconds)
XA = (3.72, 4.32, 8.30, 8.65)                     # x-ray A: fade in, full, fade out
XB_ = (18.75, 19.30, 29.08, 29.28)                # x-ray B
HOOK_T = 0.28
G_T = dict(hop=4.30, pour=4.62, hit=4.90, bed=5.20, stop=5.55, wash=5.90, rew0=7.40, rew1=7.92, off=8.05)
SH_ORDER = [8, 9, 10, 11, 12, 13, 0, 1, 2, 3, 4, 5, 6, 7]
SH_T = {k: 8.62 + 0.29 * i for i, k in enumerate(SH_ORDER)}
WALER_T = 13.20
PONT_T, HOSE_T, PUMP_ON = 14.30, 14.55, 14.75
JET = (14.85, 17.40)
DRAIN = (15.15, 17.15)
EXC_T, EXC_OUT = 19.62, (21.20, 21.55)
DIG_T = (20.05, 20.50, 20.95)
PILE_T = [21.62 + 0.34 * k for k in range(len(PILES_XY))]
CAGE = (23.95, 24.95, 25.40)                      # lowering starts, lands, line released
POUR = (25.70, 30.05)
CAP_T = (26.05, 26.50)
COL_T = (27.00, 27.60, 28.25, 29.35, 29.95)
LAYER_RISE = 0.40
HEAD_T = 30.60
PULL_ORDER = [10, 3, 11, 4, 12, 5, 13, 6, 0, 7, 1, 8, 2, 9]
PULL_T = {k: 31.35 + 0.14 * i for i, k in enumerate(PULL_ORDER)}
REFILL = (32.40, 35.10)
LEAVE = (34.40, 36.60)                            # the barge and pontoon float away downstream
DECK_T = (36.05, 37.95, 38.40)                    # slide in, slide ends, set down
FINAL_T = 38.55
BACKFILL = 35.97                                  # the pit is filled back in (under water, at a swing)
W1_AT = (6.0, -2.45, 200.0)


def xray(t):
    def f(a):
        return smooth(c01((t - a[0]) / (a[1] - a[0]))) * (1 - smooth(c01((t - a[2]) / (a[3] - a[2]))))
    return max(f(XA), f(XB_))


def chunk_alpha(t):
    return 1.0 - xray(t)


def level(t):
    """Water level inside the ring."""
    if t < DRAIN[0]:
        return 0.0
    if t < DRAIN[1]:
        u = (t - DRAIN[0]) / (DRAIN[1] - DRAIN[0])
        return BED * (0.5 - 0.5 * math.cos(math.pi * u)) ** 0.9
    if t < REFILL[0]:
        return -99.0
    if t < REFILL[1]:
        u = (t - REFILL[0]) / (REFILL[1] - REFILL[0])
        return SILT_B * (1 - eoc(u))
    return 0.0


# ------------------------------------------------------------------------------------------- lights (fixed slots)
LSKY = (2.4, 2.6, 3.0)
LSUN = (26000.0, 25000.0, 23000.0)
LFILL = (1.9, 1.9, 1.9)


def kk(L, f):
    return tuple(v * f for v in L)


def ramp(t, on, off=1e9, r=0.3):
    return c01((t - on) / r) * (1 - c01((t - off) / r))


def facing(center, normal, w, h, L, always=0):
    n = np.array(normal, float); n /= np.linalg.norm(n)
    up = np.array([0, 0, 1.0]) if abs(n[2]) < 0.9 else np.array([0, 1.0, 0])
    eu = np.cross(up, n); eu /= np.linalg.norm(eu)
    ev = np.cross(n, eu)
    if np.dot(np.cross(eu, ev), n) < 0:
        eu = -eu
    c = np.array(center, float) - eu * w / 2 - ev * h / 2
    return rect_light(tuple(c), tuple(eu * w), tuple(ev * h), L, always=always)


def lights(mats4, vis):
    t = mats4['_t'][0, 3] if '_t' in mats4 else 0.0
    pv = 0.0 if BLENDER_RUN else 1.0
    Ls = []
    Ls.append(rect_light((-600.0, -600.0, 290.0), (0.0, 1200.0, 0.0), (1200.0, 0.0, 0.0), kk(LSKY, pv), always=1))     # 0 sky
    sc = np.array([0.0, 0.0, 0.0]) - SUN_DIR * 60.0
    Ls.append(spot_rect(tuple(sc), tuple(SUN_DIR), 1.2, kk(LSUN, pv), 0.0))                                   # 1 sun
    dry = 0.0 if REST else ramp(t, DRAIN[1] - 0.6, REFILL[0] + 1.0, 0.5)
    Ls.append(facing((0.0, 0.0, 2.6), (0, 0, -1), 7.0, 7.0, kk(LFILL, 1.6 * dry)))                            # 2 pit fill
    xr = 0.0 if REST else xray(t)
    Ls.append(facing((14.0, 0.0, -6.0), (-1, 0, 0.15), 30.0, 14.0, kk(LFILL, 0.9 * xr)))                    # 3 section fill
    return Ls


BLENDER = dict(
    exposure=-0.25,
    persistent=False,
    look='AgX - Medium High Contrast',
    separate=[],
    glass=[],
    translucent={},
    fill_lights=[2, 3],
    bake_px={},
    shutter=0.35,
    geo_bevel=0.004,
    geo_bevel_skip=('terr', 'wat', 'disk', 'sec', 'wsec', 'plug', 'pit', 'sh', 'hook', 'waler', 'cage',
                    'sling', 'tremie', 'stream', 'p1', 'deck', 'abut', 'pont', 'pump', 'hose', 'jet', 'barge', 'line', 'exc',
                    'g_', 'cl', 'spl', 'spd', 'dst', 'fm', 'jsp', 'w1', 'w2', 'w3', 'tree', 'rock', 'shrub', 'base', 'skybox', '_t'),
    transparent_bounces=8,
)


# ------------------------------------------------------------------------------------------- fx specs (built in build_fx)
def _sheet_mid(k, r=R0 + 0.45):
    th0, th1 = sheet_theta(k)
    a = 0.5 * (th0 + th1)
    return r * math.cos(a), r * math.sin(a)


SPLASH_SPEC = [(HOOK_T, HOOK_AT[0], HOOK_AT[1], 2.4), (G_T['hit'], GH_X, GH_Y, 1.5)] + \
              [(SH_T[k], *_sheet_mid(k), 1.6) for k in SH_ORDER]
DUST_SPEC = [(t, -1.8, 1.0, 1.3) for t in DIG_T] + [(PILE_T[k] + 0.20, x + 0.3, y, 1.0) for k, (x, y) in enumerate(PILES_XY)]


# ------------------------------------------------------------------------------------------- Blender shading (world_hook)
def _nodes(m):
    nt = m.node_tree
    return nt, nt.nodes, nt.links


def _key_series(sock, fn, nfr, fps, eps=1e-4):
    last = None
    for f in range(nfr):
        v = round(float(fn(f / fps)), 4)
        if last is None or abs(v - last) > eps or f == nfr - 1:
            sock.default_value = v
            sock.keyframe_insert('default_value', frame=f + 1)
        last = v


def _wrap_alpha(m, fac_fn, nfr, fps, name):
    nt, N, L = _nodes(m)
    out = next(n for n in N if n.type == 'OUTPUT_MATERIAL')
    lk = out.inputs['Surface'].links
    if not lk:
        return
    src = lk[0].from_socket
    tr = N.new('ShaderNodeBsdfTransparent')
    mx = N.new('ShaderNodeMixShader')
    L.new(tr.outputs['BSDF'], mx.inputs[1]); L.new(src, mx.inputs[2])
    L.new(mx.outputs['Shader'], out.inputs['Surface'])
    _key_series(mx.inputs['Fac'], fac_fn, nfr, fps)
    print(f'world_hook: alpha fade on {name}', flush=True)


def _water_shader(bpy, m, nfr, fps):
    nt, N, L = _nodes(m)
    N.clear()
    o = N.new('ShaderNodeOutputMaterial')
    pr = N.new('ShaderNodeBsdfPrincipled')
    pr.inputs['Base Color'].default_value = (0.055, 0.36, 0.36, 1.0)
    pr.inputs['Roughness'].default_value = 0.045
    for nm_, v in (('IOR', 1.33), ('Specular IOR Level', 0.55)):
        if nm_ in pr.inputs:
            pr.inputs[nm_].default_value = v
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping')
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.55; nz.inputs['Detail'].default_value = 4.0
    nz.inputs['Roughness'].default_value = 0.55
    nz2 = N.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = 2.6; nz2.inputs['Detail'].default_value = 2.0
    mp.inputs['Scale'].default_value = (1.0, 0.55, 0.0)
    L.new(tc.outputs['Object'], mp.inputs['Vector']); L.new(mp.outputs['Vector'], nz.inputs['Vector'])
    L.new(mp.outputs['Vector'], nz2.inputs['Vector'])
    ad = N.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = 0.35
    L.new(nz2.outputs['Fac'], ad.inputs[0]); L.new(nz.outputs['Fac'], ad.inputs[2])
    bu = N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = 0.32; bu.inputs['Distance'].default_value = 0.12
    L.new(ad.outputs['Value'], bu.inputs['Height']); L.new(bu.outputs['Normal'], pr.inputs['Normal'])
    for f in (0, nfr - 1):                            # the ripples drift downstream (+y)
        t = f / fps
        mp.inputs['Location'].default_value = (0.0, -FLOW * t * 0.55, 0.0)
        mp.inputs['Location'].keyframe_insert('default_value', frame=f + 1)
    tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (0.62, 0.90, 0.88, 1.0)
    mx = N.new('ShaderNodeMixShader'); mx.inputs['Fac'].default_value = 0.70
    L.new(tr.outputs['BSDF'], mx.inputs[1]); L.new(pr.outputs['BSDF'], mx.inputs[2])
    lp = N.new('ShaderNodeLightPath')
    mxm = N.new('ShaderNodeMath'); mxm.operation = 'MAXIMUM'
    L.new(lp.outputs['Is Shadow Ray'], mxm.inputs[0]); L.new(lp.outputs['Is Diffuse Ray'], mxm.inputs[1])
    tr2 = N.new('ShaderNodeBsdfTransparent')
    mx2 = N.new('ShaderNodeMixShader')
    L.new(mxm.outputs['Value'], mx2.inputs['Fac']); L.new(mx.outputs['Shader'], mx2.inputs[1]); L.new(tr2.outputs['BSDF'], mx2.inputs[2])
    L.new(mx2.outputs['Shader'], o.inputs['Surface'])


def _wsec_shader(m):
    nt, N, L = _nodes(m)
    N.clear()
    o = N.new('ShaderNodeOutputMaterial')
    tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (0.44, 0.78, 0.90, 1.0)
    em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (0.28, 0.70, 0.90, 1.0); em.inputs['Strength'].default_value = 0.6
    ad = N.new('ShaderNodeAddShader')
    mx = N.new('ShaderNodeMixShader'); mx.inputs['Fac'].default_value = 0.30
    L.new(tr.outputs['BSDF'], ad.inputs[0]); L.new(em.outputs['Emission'], ad.inputs[1])
    L.new(tr.outputs['BSDF'], mx.inputs[1]); L.new(ad.outputs['Shader'], mx.inputs[2])
    lp = N.new('ShaderNodeLightPath')
    tr2 = N.new('ShaderNodeBsdfTransparent')
    mx2 = N.new('ShaderNodeMixShader')
    L.new(lp.outputs['Is Camera Ray'], mx2.inputs['Fac']); L.new(tr2.outputs['BSDF'], mx2.inputs[1]); L.new(mx.outputs['Shader'], mx2.inputs[2])
    L.new(mx2.outputs['Shader'], o.inputs['Surface'])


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


def ghost_tau(t):
    if t < G_T['rew0']:
        return t
    if t < G_T['rew1']:
        u = (t - G_T['rew0']) / (G_T['rew1'] - G_T['rew0'])
        return G_T['rew0'] - (G_T['rew0'] - G_T['hop']) * smooth(u)
    return G_T['hop'] - 1.0


def ghost_alpha(t):
    if t >= G_T['rew1']:
        return 1.0 - smooth(c01((t - G_T['rew1']) / 0.12)) if t < G_T['rew1'] + 0.12 else 0.0
    tau = ghost_tau(t)
    return smooth(c01((tau - G_T['hop']) / 0.22))


def ghost_red(t):
    tau = ghost_tau(t)
    return smooth(c01((tau - G_T['stop']) / 0.5))


def world_hook(bpy, sc, world):
    """Blender only: HDRI sky, the water, the section, the ghost, soft cards, the x-ray fades, per-shot exposure."""
    fps = sc.render.fps
    nfr = sc.frame_end
    if sc.camera is not None:
        sc.camera.data.clip_end = 4000.0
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
        wt = float(os.environ.get('BP_WARM', '1.0'))           # warm only the light that falls on surfaces
        lp = nt.nodes.new('ShaderNodeLightPath'); mulc = nt.nodes.new('ShaderNodeMix'); mulc.data_type = 'RGBA'
        mulc.blend_type = 'MULTIPLY'; mulc.inputs['Factor'].default_value = 1.0
        mulc.inputs[7].default_value = (1.0 + 0.14 * wt, 1.0 + 0.01 * wt, 1.0 - 0.16 * wt, 1.0)
        mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
        nt.links.new(env.outputs['Color'], mulc.inputs[6])
        nt.links.new(lp.outputs['Is Diffuse Ray'], mix.inputs['Factor'])
        nt.links.new(env.outputs['Color'], mix.inputs[6]); nt.links.new(mulc.outputs[2], mix.inputs[7])
        nt.links.new(mix.outputs[2], bg.inputs['Color'])
        bg.inputs['Strength'].default_value = float(os.environ.get('BP_HDRI', '1.5'))
        print(f'world_hook: {HDRI}, rotation {math.degrees(rot):.1f} deg', flush=True)
    for nm in ('water', 'water_e'):
        m = bpy.data.materials.get(nm)
        if m is not None:
            _water_shader(bpy, m, nfr, fps)
    m = bpy.data.materials.get('wsec')
    if m is not None:
        _wsec_shader(m)
        if not REST:
            _wrap_alpha(m, xray, nfr, fps, 'wsec')
    for nm, col, em, ka in (('cloud', (0.97, 0.46, 0.36), 0.6, 1.0), ('splash', (0.95, 0.98, 1.0), 0.45, 0.85),
                            ('dust', (0.70, 0.58, 0.42), 0.25, 0.75)):
        m = bpy.data.materials.get(nm)
        if m is not None:
            _card_shader(m, col, em, ka)
    for nm in ('ghost', 'ghost_line'):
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
        base = np.array((0.62, 0.80, 0.98)); red = np.array((0.92, 0.56, 0.48))
        k0 = 0.42
        for f in range(nfr):
            t = f / fps
            if (t < G_T['hop'] - 0.2 or t > G_T['rew1'] + 0.3) and f not in (0, nfr - 1):
                continue
            rr = ghost_red(t)
            col = tuple(base * (1 - rr) + red * rr) + (1.0,)
            mx.inputs['Fac'].default_value = k0 * ghost_alpha(t)
            em.inputs['Color'].default_value = col; em.inputs['Strength'].default_value = 0.7
            pr.inputs['Base Color'].default_value = col
            mx.inputs['Fac'].keyframe_insert('default_value', frame=f + 1)
            em.inputs['Color'].keyframe_insert('default_value', frame=f + 1)
            pr.inputs['Base Color'].keyframe_insert('default_value', frame=f + 1)
    if not REST:
        for nm in FADE_MATS:
            m = bpy.data.materials.get(nm)
            if m is not None:
                _wrap_alpha(m, chunk_alpha, nfr, fps, nm)
    base = BLENDER['exposure']
    for f in range(nfr):
        t = f / fps
        sc.view_settings.exposure = base + exposure_extra(t)
        sc.keyframe_insert(data_path='view_settings.exposure', frame=f + 1)


FADE_MATS = ('water_e', 'bed_e', 'shore_e', 'grass_e', 'silt_e', 'gravel_e', 'steel_e', 'waler_e', 'conc_e', 'conc_line_e', 'rebar_e',
             'pontoon_e', 'pump_e', 'pumpb_e', 'hose_e')
EXPO = [(0.0, 0.0), (13.8, 0.0), (14.2, 0.40), (15.2, 0.45), (15.3, 0.60), (16.4, 0.62), (17.1, 0.40), (18.4, 0.20), (19.3, 0.0), (29.2, 0.0), (29.6, 0.22), (31.0, 0.22), (31.5, 0.22), (35.8, 0.12), (36.1, 0.0)]                               # (t, extra exposure) keys, linear in between (tuned on look tests)


def exposure_extra(t):
    ks = EXPO
    if t <= ks[0][0]:
        return ks[0][1]
    for (a, va), (b, vb) in zip(ks, ks[1:]):
        if t < b:
            return va + (vb - va) * smooth((t - a) / (b - a))
    return ks[-1][1]


# ------------------------------------------------------------------------------------------- motion helpers
def land_z(t, t1, dur, h, bounce=0.04):
    if t < t1:
        u = c01((t - (t1 - dur)) / dur)
        return h * (1 - u * u)
    tau = t - t1
    return bounce * h * math.exp(-tau / 0.06) * abs(math.sin(math.pi * tau / 0.11))


def steps(u, n):
    """0..1 in n hammer steps (each a quick drop then a hold)."""
    u = c01(u)
    k = min(n - 1, int(u * n))
    f = u * n - k
    return (k + eoc(c01(f / 0.45))) / n


def sheet_off(t, T0, TF=0.16, H=8.0):
    """A sheet pile: falls into the water (T0), slices through the water to the bed (0.12 s), three hammer steps."""
    Dw = -ZS_BOT                                      # toe at the water surface
    Db = -ZS_BOT + BED                                # toe at the bed
    if t < T0:
        u = c01((t - (T0 - TF)) / TF)
        return Dw + H * (1 - u * u)
    if t < T0 + 0.12:
        u = (t - T0) / 0.12
        return Dw + (Db - Dw) * u
    if t < T0 + 0.48:
        return Db * (1 - steps((t - T0 - 0.12) / 0.36, 3))
    tau = t - T0 - 0.48
    return 0.015 * math.exp(-tau / 0.05) * abs(math.sin(math.pi * tau / 0.08))


def pile_off(t, T0, TF=0.22, H=14.0):
    """A foundation pile: falls into the pit (tip on the gravel at T0), punches through the gravel, three steps into rock."""
    Dg = PILE_BOT - SILT_B
    Dg = -Dg                                          # offset with the toe on the pit floor
    Dr = GRAV_B - PILE_BOT                            # offset with the toe on the rock
    Dr = -(PILE_BOT - GRAV_B)
    Dg, Dr = SILT_B - PILE_BOT, GRAV_B - PILE_BOT
    if t < T0:
        u = c01((t - (T0 - TF)) / TF)
        return Dg + H * (1 - u * u)
    if t < T0 + 0.12:
        u = (t - T0) / 0.12
        return Dg - (Dg - Dr) * (1 - (1 - u) ** 1.4)
    if t < T0 + 0.42:
        return Dr * (1 - steps((t - T0 - 0.12) / 0.30, 3))
    tau = t - T0 - 0.42
    return 0.012 * math.exp(-tau / 0.05) * abs(math.sin(math.pi * tau / 0.08))


def plug_h(t):
    if t < DIG_T[0] - 0.3:
        return 1.0
    h = 1.0
    for k, td in enumerate(DIG_T):
        h -= (1.0 / 3.0) * smooth(c01((t - (td - 0.30)) / 0.30))
    return max(0.0, h)


def plug_top(t):
    return SILT_B + (BED - SILT_B) * plug_h(t)


def layer_s(t, T1, rise=LAYER_RISE):
    return eoc(c01((t - (T1 - rise)) / rise))


def conc_top(t):
    z = SILT_B
    for (z0, z1), T1 in list(zip(CAP_L, CAP_T)) + list(zip(COL_L, COL_T)):
        s = layer_s(t, T1)
        if s > 0:
            z = max(z, z0 + (z1 - z0) * s)
    return z


def cage_dz(t):
    if t < CAGE[0]:
        return 16.0
    if t < CAGE[1]:
        u = (t - CAGE[0]) / (CAGE[1] - CAGE[0])
        return 16.0 * (1 - smooth(u) ** 0.8) ** 1.0 * (1 - u) ** 0.3
    tau = t - CAGE[1]
    return 0.03 * math.exp(-tau / 0.06) * abs(math.sin(math.pi * tau / 0.11))


def line_M(p, q):
    """The unit line piece (0,0,0)-(0,0,1) stretched from p to q."""
    p, q = np.array(p, float), np.array(q, float)
    d = q - p
    L = float(np.linalg.norm(d)) + 1e-9
    z = d / L
    x = np.cross([0, 1.0, 0], z)
    if np.linalg.norm(x) < 1e-6:
        x = np.array([1.0, 0, 0])
    x /= np.linalg.norm(x)
    y = np.cross(z, x)
    M = np.eye(4); M[:3, 0] = x; M[:3, 1] = y; M[:3, 2] = z * L; M[:3, 3] = p
    return M


def billboard(t, c, g, squash=0.75):
    cp = np.array(camera(t)['pos'])
    d = cp - c; d /= np.linalg.norm(d) + 1e-9
    yaw = math.atan2(d[0], -d[1])
    pitch = math.atan2(d[2], math.hypot(d[0], d[1]))
    return T(*c) @ R('z', yaw) @ R('x', pitch) @ S(g, g, g * squash)


EXC_AT = (-2.3, 1.9)
LEAVE_D = np.array([0.0, -34.0, 0.0])


def leave_off(t):
    return LEAVE_D * smooth(c01((t - LEAVE[0]) / (LEAVE[1] - LEAVE[0]))) ** 1.4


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
    ch = lambda t: chunk_alpha(t) > (0.002 if BLENDER_RUN else 0.5)
    for nm in ('terrE', 'watE', 'abutE', 'treeE0', 'treeE1'):
        if nm.startswith('tree'):
            tl.custom(nm, lambda t: (I4, chunk_alpha(t) > 0.5))
        else:
            tl.custom(nm, lambda t: (I4, ch(t)))
    if BLENDER_RUN:
        tl.custom('wsec', lambda t: (I4, xray(t) > 0.002))
        tl.custom('wsec_in', lambda t: (I4, xray(t) > 0.002 and t < 9.0))

    # ================= the hook sheet
    def hook(t):
        if t < HOOK_T - 0.16:
            return I4, False
        return T(0, 0, sheet_off(t, HOOK_T)), ch(t) and t < 4.6
    tl.custom('hook', hook)
    evd(HOOK_T, 'hook_spl', 0.9, 'bp_splash'); ev(HOOK_T + 0.02, 'hook_c', 1.0, 'bp_clang')
    for j in range(3):
        ev(HOOK_T + 0.12 + 0.12 * j + 0.02, f'hook_s{j}', 0.55, 'clank')
    SHAKES.extend([(HOOK_T, 1.6)])

    # ================= x-ray A and the ghost pour
    ev(XA[0] + 0.03, 'xa_in', 0.5, 'swish'); ev(XA[1] - 0.02, 'xa_in2', 0.4, 'chime2')
    ev(XA[2] + 0.05, 'xa_out', 0.4, 'swish')

    def gvis(t):
        return G_T['hop'] - 0.05 <= ghost_tau(t) and t < G_T['rew1'] + 0.12

    def g_hop(t):
        tau = ghost_tau(t)
        z = land_z(tau, G_T['hop'] + 0.2, 0.2, 2.0, 0.02)
        return T(0, 0, z), gvis(t)
    tl.custom('g_hop', g_hop)

    def g_str(t):
        tau = ghost_tau(t)
        if tau < G_T['pour']:
            return I4, False
        zb = 4.0 - 10.3 * c01((tau - G_T['pour']) / (G_T['bed'] - G_T['pour'])) ** 1.6
        zb = max(BED + 0.3, zb)
        zt = 4.0 - 9.8 * c01((tau - G_T['stop']) / 0.35) ** 1.4
        if zt <= zb + 0.05:
            return I4, False
        return T(0, 0, zb) @ S(1, 1, zt - zb), gvis(t)
    tl.custom('g_str', g_str)

    def lump_state(tau):
        g = smooth(c01((tau - G_T['bed']) / (G_T['stop'] + 0.2 - G_T['bed'])))
        w = c01((tau - G_T['wash']) / (G_T['rew0'] - G_T['wash']))
        cx, cy = GH_X, GH_Y + 3.2 * eoc(w) * 1.0
        rx, ry, rz = 1.5 * g, 1.5 * g * (1 + 1.4 * w), 0.7 * g * (1 - 0.6 * w)
        sc_ = 1 - 0.85 * smooth(c01((w - 0.35) / 0.65))
        return (cx, cy, BED + rz * sc_ * 0.7), (rx * sc_, ry * sc_, rz * sc_)

    def g_lump(t):
        tau = ghost_tau(t)
        if tau < G_T['bed']:
            return I4, False
        c, r = lump_state(tau)
        if r[0] < 0.02:
            return I4, False
        return T(*c) @ S(*r), gvis(t)
    tl.custom('g_lump', g_lump)
    rng = np.random.default_rng(5)
    CL = [(G_T['bed'] + 1.6 * k / N_CLOUD, rng.uniform(-1.4, 0.9), rng.uniform(-0.4, 1.4), rng.uniform(0.8, 1.6)) for k in range(N_CLOUD)]
    for k, (t0, ox, oz, sz) in enumerate(CL):
        def cloud(t, t0=t0, ox=ox, oz=oz, sz=sz):
            tau = ghost_tau(t)
            a = tau - t0
            if a < 0 or not gvis(t):
                return I4, False
            c0, _ = lump_state(max(t0, G_T['bed'] + 0.01))
            c = np.array([GH_X + ox, c0[1] + FLOW * 3.2 * a + 0.4, BED + 0.4 + oz + 0.8 * eoc(c01(a / 1.2))])
            g = sz * (0.4 + 1.3 * eoc(c01(a / 0.9))) * (1 - 0.9 * smooth(c01((a - 1.0) / 1.0)))
            if g < 0.03:
                return I4, False
            if BLENDER_RUN:
                return billboard(t, c, g), True
            return T(*c) @ S(g * 0.6, g * 0.6, g * 0.4), True
        tl.custom(f'cl{k}', cloud)
    ev(G_T['hop'] + 0.2, 'g_hop', 0.35, 'pip')
    evd(G_T['pour'], 'g_pour', 0.5, 'bp_pour', dur=0.9)
    evd(G_T['hit'], 'g_hit', 0.45, 'bp_splash')
    ev(G_T['bed'], 'g_bed', 0.5, 'bwomp')
    evd(G_T['wash'], 'g_wash', 0.45, 'bp_rush', dur=1.4)
    evd(G_T['rew0'], 'g_rew', 0.6, 'hs_rewind', dur=0.5)

    # ================= splashes, drops, dust
    rng = np.random.default_rng(7)
    for k, (t0, x, y, sz) in enumerate(SPLASH_SPEC):
        z0 = 0.05
        def spl(t, t0=t0, x=x, y=y, sz=sz):
            a = t - t0
            if a < 0 or a > 0.9:
                return I4, False
            g = sz * (0.5 + 1.0 * eoc(c01(a / 0.35))) * (1 - smooth(c01((a - 0.35) / 0.55)))
            c = np.array([x, y, 0.15 + 0.5 * sz * math.sin(math.pi * c01(a / 0.9))])
            if g < 0.03:
                return I4, False
            vis = ch(t) if x > 0 else True
            if BLENDER_RUN:
                return billboard(t, c, g, 0.9), vis
            return T(*c) @ S(g * 0.5, g * 0.5, g * 0.4), vis
        tl.custom(f'spl{k}', spl)
        for j in range(N_DROPS):
            ang = rng.uniform(0, 2 * math.pi); vh = rng.uniform(0.8, 2.2) * sz / 1.6; vz = rng.uniform(2.5, 4.5) * (sz / 1.6) ** 0.5
            def drop(t, t0=t0, x=x, y=y, ang=ang, vh=vh, vz=vz):
                a = t - t0 - 0.02
                if a < 0:
                    return I4, False
                z = 0.1 + vz * a - 4.9 * a * a
                if z < -0.05:
                    return I4, False
                vis = ch(t) if x > 0 else True
                return T(x + vh * a * math.cos(ang), y + vh * a * math.sin(ang), z), vis
            tl.custom(f'spd{k}_{j}', drop)
    for k, (t0, x, y, sz) in enumerate(DUST_SPEC):
        def dust(t, t0=t0, x=x, y=y, sz=sz, k=k):
            a = t - t0
            if a < 0 or a > 1.0:
                return I4, False
            zb = plug_top(t) if k < 3 else SILT_B
            g = sz * (0.4 + 1.0 * eoc(c01(a / 0.6))) * (1 - 0.9 * smooth(c01((a - 0.4) / 0.6)))
            c = np.array([x, y, zb + 0.3 + 0.5 * eoc(c01(a / 1.0))])
            if BLENDER_RUN:
                return billboard(t, c, g), True
            return T(*c) @ S(g * 0.5, g * 0.5, g * 0.35), True
        tl.custom(f'dst{k}', dust)

    # ================= the ring of sheet piles
    for k in range(NPC):
        T0 = SH_T[k]
        Tp = PULL_T[k]
        east = sheet_mat(k) == 'steel_e'

        def sh(t, T0=T0, Tp=Tp, east=east):
            if t < T0 - 0.17:
                return I4, False
            dz = sheet_off(t, T0)
            if t > Tp:
                a = t - Tp
                if a > 0.62:
                    return I4, False
                dz += 15.0 * smooth(c01(a / 0.6)) ** 1.5 + 0.03 * math.sin(2 * math.pi * 21 * a) * (a < 0.3)
            return T(0, 0, dz), (ch(t) if east else True)
        tl.custom(f'sh{k}', sh)
        evd(T0, f'sh{k}_spl', 0.35, 'bp_splash')
        ev(T0 + 0.12, f'sh{k}_c', 0.55, 'bp_clang')
        ev(T0 + 0.30, f'sh{k}_s', 0.35, 'clank')
        evd(Tp + 0.02, f'sh{k}_up', 0.25, 'scrape', len=0.4)
    SHAKES.extend([(SH_T[k] + 0.12, 0.35) for k in SH_ORDER[:4]])
    ev(SH_T[SH_ORDER[-1]] + 0.55, 'ring_done', 0.55, 'chime2')
    WALER_OUT = PULL_T[PULL_ORDER[0]] - 0.35
    for nm in ('waler', 'walerE'):
        def wal(t, nm=nm):
            if t < WALER_T - 0.2:
                return I4, False
            dz = land_z(t, WALER_T, 0.2, 2.5, 0.03)
            if t > WALER_OUT:
                a = t - WALER_OUT
                if a > 0.5:
                    return I4, False
                dz += 14 * smooth(c01(a / 0.5)) ** 1.5
            return T(0, 0, dz), (ch(t) if nm.endswith('E') else True)
        tl.custom(nm, wal)
    ev(WALER_T, 'waler', 0.6, 'thud')

    # ================= the water inside the ring, the plug, the pit
    for nm in ('disk', 'diskE'):
        def dk(t, nm=nm):
            lv = level(t)
            ok = (lv > BED + 0.03) if t < REFILL[0] else (lv > SILT_B + 0.03)
            return T(0, 0, lv), ok and (ch(t) if nm.endswith('E') else True)
        tl.custom(nm, dk)
    for nm in ('plug', 'plugE'):
        def pl(t, nm=nm):
            h = plug_h(t)
            if t > 34.0:
                h = max(h, smooth(c01((t - 34.0) / 1.1)))
            return about((0, 0, SILT_B), S(1, 1, max(h, 1e-3))), h > 0.01 and (ch(t) if nm.endswith('E') else True)
        tl.custom(nm, pl)
    tl.custom('pitE', lambda t: (I4, ch(t)))

    # ================= the pump-out
    def pont(t):
        if t < PONT_T - 0.5:
            return I4, False
        u = c01((t - (PONT_T - 0.5)) / 0.5)
        M = T(*(np.array([1.5, -5.0, 0.0]) * (1 - eoc(u)) + leave_off(t)))
        M = M @ T(0, 0, 0.04 * math.sin(2 * math.pi * 0.35 * t))
        return M, ch(t) and t < LEAVE[1]
    for nm in ('pont', 'pump', 'hose_d'):
        tl.custom(nm, pont)

    def hose_s(t):
        if t < HOSE_T - 0.25:
            return I4, False
        M, v = pont(t)
        z = land_z(t, HOSE_T, 0.25, 3.0, 0.03)
        if t > 31.0:
            a = t - 31.0
            if a > 0.4:
                return I4, False
            z += 10 * smooth(c01(a / 0.4))
        return M @ T(0, 0, z), v
    tl.custom('hose_s', hose_s)

    def jet(t):
        if not (JET[0] <= t < JET[1]):
            return I4, False
        u = c01((t - JET[0]) / 0.25) * (1 - c01((t - (JET[1] - 0.3)) / 0.3))
        w = 0.9 + 0.1 * math.sin(2 * math.pi * 7.0 * t)
        M, v = pont(t)
        return M @ about((8.05, -5.5, PONT_Z + 0.48), S(max(u, 0.05) * w, max(u, 0.05) * w, max(u, 0.05))), v
    tl.custom('jet', jet)

    def jsp(t):
        if not (JET[0] + 0.15 <= t < JET[1]):
            return I4, False
        g = 1.4 + 0.25 * math.sin(2 * math.pi * 5.0 * t) + 0.15 * math.sin(2 * math.pi * 11.3 * t)
        g *= c01((t - JET[0] - 0.15) / 0.2) * (1 - c01((t - (JET[1] - 0.3)) / 0.3))
        c = np.array([9.0, -7.0, 0.25])
        if g < 0.05:
            return I4, False
        if BLENDER_RUN:
            return billboard(t, c, g, 0.8), ch(t)
        return T(*c) @ S(g * 0.4, g * 0.4, g * 0.3), ch(t)
    tl.custom('jsp', jsp)
    ev(PONT_T, 'pont', 0.6, 'thud'); ev(HOSE_T, 'hose', 0.45, 'clunk')
    evd(PUMP_ON, 'pump_on', 0.6, 'hum', dur=3.0)
    evd(DRAIN[0], 'drain', 0.6, 'bp_drain', dur=DRAIN[1] - DRAIN[0] + 0.2)
    ev(DRAIN[1] + 0.1, 'dry', 0.5, 'chime2')

    # ================= x-ray B: dig, piles
    ev(XB_[0] + 0.03, 'xb_in', 0.5, 'swish'); ev(XB_[1] - 0.02, 'xb_in2', 0.4, 'chime2')
    ev(XB_[2] + 0.05, 'xb_out', 0.4, 'swish')
    EXC_M0 = T(EXC_AT[0], EXC_AT[1], 0) @ R('z', math.radians(150))

    def exc_z(t):
        z = plug_top(t)
        if t < EXC_T:
            z += land_z(t, EXC_T, 0.35, 9.0, 0.02)
        if t > EXC_OUT[0]:
            z += 16 * smooth(c01((t - EXC_OUT[0]) / (EXC_OUT[1] - EXC_OUT[0]))) ** 1.4
        return z

    def exc(t):
        if t < EXC_T - 0.35 or t > EXC_OUT[1]:
            return I4, False
        return T(0, 0, exc_z(t)) @ EXC_M0, True
    tl.custom('exc', exc)

    def excarm(t):
        M, v = exc(t)
        if not v:
            return M, v
        a = 0.0
        for td in DIG_T:
            u = c01((t - (td - 0.40)) / 0.55)
            a += math.sin(math.pi * u) * 26.0
        return M @ about((0.35, 0.55, 0.85), R('x', math.radians(-a))), True
    tl.custom('excarm', excarm)
    ev(EXC_T, 'exc', 0.6, 'thud')
    for i, td in enumerate(DIG_T):
        evd(td - 0.1, f'dig{i}', 0.5, 'scrape', len=0.45)
    ev(EXC_OUT[0] + 0.05, 'exc_out', 0.35, 'swish')

    def crane_line(t):
        """The crane line: down to the excavator, the cage hook."""
        if EXC_T - 0.35 <= t < EXC_T + 0.3 or EXC_OUT[0] - 0.1 <= t < EXC_OUT[1]:
            p = np.array([EXC_AT[0], EXC_AT[1], exc_z(t) + 1.62])
            return line_M(p, TIP), True
        if CAGE[0] <= t < CAGE[2] + 0.35:
            zt = 4.9 + 2.3 + cage_dz(t)
            if t > CAGE[2]:
                zt += 14 * smooth(c01((t - CAGE[2]) / 0.35))
            return line_M((0, 0, zt), TIP), True
        return I4, False
    tl.custom('line', crane_line)

    for k, (x, y) in enumerate(PILES_XY):
        T0 = PILE_T[k]

        def pile(t, T0=T0):
            if t < T0 - 0.22:
                return I4, False
            return T(0, 0, pile_off(t, T0)), True
        tl.custom(f'pile{k}', pile)
        ev(T0, f'pile{k}_in', 0.6, 'thud')
        ev(T0 + 0.12, f'pile{k}_rock', 0.85 if x == 0 else 0.6, 'deep')
        ev(T0 + 0.13, f'pile{k}_rock2', 0.6, 'clank')
        ev(T0 + 0.42, f'pile{k}_set', 0.4, 'clunk')
        SHAKES.append((T0 + 0.12, 0.45))

    # ================= the cage, the pour
    for nm in ('cage', 'cageE'):
        def cg(t, nm=nm):
            if t < CAGE[0]:
                return I4, False
            return T(0, 0, cage_dz(t)), (ch(t) if nm.endswith('E') else True)
        tl.custom(nm, cg)

    def sling(t):
        if t < CAGE[0] or t > CAGE[2] + 0.35:
            return I4, False
        dz = cage_dz(t)
        if t > CAGE[2]:
            dz += 14 * smooth(c01((t - CAGE[2]) / 0.35))
        return T(0, 0, dz), True
    tl.custom('sling', sling)
    ev(CAGE[1], 'cage', 0.8, 'clank'); ev(CAGE[1] + 0.02, 'cage2', 0.5, 'thud')
    ev(CAGE[0] + 0.05, 'cage_down', 0.3, 'swish')

    def tremie(t):
        if t < POUR[0] - 0.35 or t > POUR[1] + 0.4:
            return I4, False
        top = conc_top(t)
        zb = max(top + 1.6, 1.5) if t < POUR[1] else top + 1.6 + 14 * smooth(c01((t - POUR[1]) / 0.4))
        z = zb - 4.0
        if t < POUR[0]:
            z += 12 * (1 - smooth(c01((t - (POUR[0] - 0.35)) / 0.35)))
        return T(0, 0, z), True
    tl.custom('tremie', tremie)

    def stream(t):
        if not (POUR[0] + 0.05 <= t < POUR[1]):
            return I4, False
        top = conc_top(t)
        zb_t = max(top + 1.6, 1.5)
        L = zb_t - top
        w = 1.0 + 0.08 * math.sin(2 * math.pi * 9 * t)
        return T(0, 0, top) @ about((-0.55, 0.85, 0), S(w, w, max(L, 0.05))), True
    tl.custom('stream', stream)
    evd(POUR[0] + 0.05, 'pour', 0.5, 'bp_pour', dur=0.9)
    for i, ((z0, z1), T1) in enumerate(list(zip(CAP_L, CAP_T)) + list(zip(COL_L, COL_T))):
        nmw, nme = (f'cap{i}', f'capE{i}') if i < len(CAP_L) else (f'col{i - len(CAP_L)}', f'colE{i - len(CAP_L)}')
        for nm in (nmw, nme):
            def lay(t, z0=z0, T1=T1, nm=nm):
                s = layer_s(t, T1)
                return about((0, 0, z0), S(1, 1, max(s, 1e-3))), s > 0.01 and (ch(t) if 'E' in nm else True)
            tl.custom(nm, lay)
        ev(T1, f'lay{i}', 0.65, 'thud')
        SHAKES.append((T1, 0.4))
        if i in (2, 4, 6):
            evd(T1 - LAYER_RISE, f'lay{i}_p', 0.35, 'bp_pour', dur=0.5)

    def head_(t):
        if t < HEAD_T - 0.25:
            return I4, False
        return T(0, 0, land_z(t, HEAD_T, 0.25, 3.5, 0.03)), True
    tl.custom('head', head_)
    ev(HEAD_T, 'head', 0.9, 'thud'); ev(HEAD_T + 0.02, 'head2', 0.5, 'clank')

    # ================= refill, foam, leaving
    rng = np.random.default_rng(9)
    for j in range(N_FOAM):
        k = PULL_ORDER[j % NPC]
        x0, y0 = _sheet_mid(k, R0 - 0.3)
        tj = max(PULL_T[k] + 0.25, REFILL[0] + 0.12 * j)
        ang = math.atan2(y0, x0)
        sz = rng.uniform(1.4, 2.2)

        def foam(t, tj=tj, ang=ang, sz=sz, x0=x0):
            a = t - tj
            if a < 0 or a > 2.2:
                return I4, False
            lv = level(t)
            r = (R0 - 0.3) - 1.6 * eoc(c01(a / 1.5))
            c = np.array([r * math.cos(ang), r * math.sin(ang), max(lv, SILT_B) + 0.15])
            g = sz * (0.5 + 0.8 * eoc(c01(a / 0.5))) * (1 - smooth(c01((a - 1.2) / 1.0)))
            if g < 0.04:
                return I4, False
            vis = ch(t) if x0 > 0 else True
            if BLENDER_RUN:
                return billboard(t, c, g, 0.6), vis
            return T(*c) @ S(g * 0.5, g * 0.5, g * 0.2), vis
        tl.custom(f'fm{j}', foam)
    evd(REFILL[0] + 0.1, 'rush', 0.7, 'bp_rush', dur=2.8)
    tl.custom('barge', lambda t: (T(*leave_off(t)), t < LEAVE[1]))

    # ================= the deck
    def deck(t):
        if t < DECK_T[0]:
            return I4, False
        u = c01((t - DECK_T[0]) / (DECK_T[1] - DECK_T[0]))
        dx = 27.0 * (1 - smooth(u) ** 0.85) if u < 1 else 0.0
        dz = 0.55 if t < DECK_T[2] - 0.2 else 0.55 * (1 - c01((t - (DECK_T[2] - 0.2)) / 0.2) ** 2)
        if t >= DECK_T[2]:
            tau = t - DECK_T[2]
            dz = 0.02 * math.exp(-tau / 0.06) * abs(math.sin(math.pi * tau / 0.11))
        return T(dx, 0, dz), True
    tl.custom('deckS', deck)
    evd(DECK_T[1], 'deck_slide', 0.55, 'rumble', len=1.7)
    ev(DECK_T[2], 'deck', 1.0, 'deep'); ev(DECK_T[2] + 0.01, 'deck2', 0.8, 'thud')
    ev(DECK_T[2] + 0.25, 'final', 0.55, 'chime2')
    SHAKES.append((DECK_T[2], 0.7))
    people(tl)
    return tl


def rest_poses(tl):
    """ROOM_REST: the finished bridge (ROOM_XRAY=1: the x-ray cut; ROOM_WORK=1: the ring, dry pit and the pier rising)."""
    xr = os.environ.get('ROOM_XRAY') == '1'
    work = os.environ.get('ROOM_WORK') == '1'
    hide = ['hook', 'g_hop', 'g_str', 'g_lump', 'line', 'sling', 'tremie', 'stream', 'exc', 'excarm', 'jet', 'jsp']
    hide += [nm for nm in rk.ORDER if nm.startswith(('cl', 'spl', 'spd', 'dst', 'fm'))]
    for nm in hide:
        tl.custom(nm, lambda t: (I4, False))
    if not work:
        for nm in [f'sh{k}' for k in range(NPC)] + ['waler', 'walerE', 'pont', 'pump', 'hose_s', 'hose_d', 'barge', 'plug', 'plugE']:
            tl.custom(nm, lambda t: (I4, False))
    else:
        tl.custom('deckS', lambda t: (I4, False))
        for nm in ('disk', 'diskE', 'plug', 'plugE', 'head'):
            tl.custom(nm, lambda t: (I4, False))
    if xr:
        for nm in rk.ORDER:
            if nm.endswith('E') or nm.startswith(('terrE', 'watE', 'capE', 'colE', 'cageE', 'abutE', 'treeE', 'hose', 'pont', 'pump')) \
                    or (nm.startswith('sh') and sheet_mat(int(nm[2:])) == 'steel_e' if nm[2:].isdigit() else False):
                tl.custom(nm, lambda t: (I4, False))
    if not BLENDER_RUN:
        pass
    for w in (W1, W2, W3):
        w.animate(tl, visible=False)


# ------------------------------------------------------------------------------------------- the workers
W2_KEYS = [(19.45, (-3.1, -1.6, 60.0)), (20.30, (-2.2, -0.6, 40.0)), (21.40, (-2.0, -0.2, 20.0))]
W3_AT = (-0.9, -2.9, 330.0)
_W = {}


def stand_idle(t, look=0.0):
    q = dict(fg.POSES['stand'])
    w = math.sin(2 * math.pi * 0.3 * t)
    q['hip_l'] = 3 + 2 * w; q['knee_l'] = 6 + 3 * w; q['spine_side'] = 1.5 * w
    q['elbow_l'] = 24; q['elbow_r'] = 20; q['sh_l'] = 8; q['sh_r'] = 10; q['sh_l_out'] = 9; q['sh_r_out'] = 8
    q['spine'] = 6; q['neck'] = 10; q['neck_turn'] = look
    return q


def people(tl):
    # W1: the pump operator on the pontoon (rides it)
    def w1_state(t):
        if t < PONT_T + 0.1 or t > LEAVE[0] + 0.6 or chunk_alpha(t) < 0.5:
            return 'stand', I4, False
        q = stand_idle(t, 18 + 10 * math.sin(2 * math.pi * 0.2 * t))
        Mp = T(*(np.array([1.5, -5.0, 0.0]) * (1 - eoc(c01((t - (PONT_T - 0.5)) / 0.5))) + leave_off(t)))
        return q, Mp @ W1.root(q, W1_AT, floor=PONT_Z), True
    c1 = {}

    def s1(t):
        if t not in c1:
            if len(c1) > 64:
                c1.clear()
            c1[t] = w1_state(t)
        return c1[t]
    W1.animate(tl, pose=lambda t: s1(t)[0], M=lambda t: s1(t)[1], visible=lambda t: s1(t)[2])
    # W2 walks across the pit floor toward the excavator; W3 stands by and watches it dig
    pf, af = fg.walk(W2_KEYS, W2)

    def w2_state(t):
        if not (W2_KEYS[0][0] - 0.05 <= t < EXC_OUT[0] + 0.25):
            return 'stand', I4, False
        q = pf(t)
        x, y, yaw = af(t)
        return q, W2.root(q, (x, y, yaw), floor=plug_top(t)), True

    def w3_state(t):
        if not (19.45 <= t < EXC_OUT[0] + 0.25):
            return 'stand', I4, False
        q = stand_idle(t, -20 + 8 * math.sin(2 * math.pi * 0.25 * t))
        q['sh_r'] = 30; q['elbow_r'] = 70; q['sh_r_out'] = 12
        return q, W3.root(q, W3_AT, floor=plug_top(t)), True
    c2, c3 = {}, {}

    def mk(cache, fn):
        def g(t):
            if t not in cache:
                if len(cache) > 64:
                    cache.clear()
                cache[t] = fn(t)
            return cache[t]
        return g
    s2, s3 = mk(c2, w2_state), mk(c3, w3_state)
    W2.animate(tl, pose=lambda t: s2(t)[0], M=lambda t: s2(t)[1], visible=lambda t: s2(t)[2])
    W3.animate(tl, pose=lambda t: s3(t)[0], M=lambda t: s3(t)[1], visible=lambda t: s3(t)[2])
    for k in range(3):
        tl.ev(19.65 + 0.42 * k, f'w2_step{k}', 0.12, 'pip')


def music_cfg():
    return dict(bpm=BPM, MUSIC=dict(drop_at=0, chords=[[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62]],
                                    roots=[45, 41, 43, 40], pluck_bars=[0, 1], riser=False,
                                    hush=[[7.2, 8.0]], mute=[[G_T['rew0'], G_T['rew1']]]))


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(out, exist_ok=True)
    build()
    rk.write_scene(os.path.join(out, 'scene.bin'))
    timeline().export(DUR, camera, lights, out, subframes=int(os.environ.get('ROOM_SUB', '1')))
    json.dump(music_cfg(), open(os.path.join(out, 'music.json'), 'w'))
