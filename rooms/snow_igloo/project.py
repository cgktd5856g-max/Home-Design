"""How a Pile of Snow Becomes a Warm Little House (V14): a narrated explainer, 41.5 s, realism kit, a whole igloo on a
cut block of snow.

A bright snowfield at midday. A person packs a round pad of powder flat, saws blocks out of a packed quarry and the
blocks spiral up, each course leaning in further, until the key block closes the dome. A cut-block section (the east
half of the block and the dome removed) then shows the low entrance tunnel (the cold trap), the raised sleeping
platform (warm air rises), the vent and the lantern, and the packed interior: blankets, a rug, carved shelves with a
flask, mugs, books, gloves and hats, a duffel, a basket, a stove with a kettle and boots.

Units: metres. x = east, y = north, z = up; the snowfield's top is z = 0 and the igloo's centre is the origin.
    ROOM_REST=1 ...   the finished scene; the camera steps through the stations (ROOM_END=1: end poses)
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
DUR = 41.5 if not REST else 25.0
BPM = 120.0
CAPTIONS = []                                    # no on-screen text
I4 = np.eye(4)
PI = math.pi

# ------------------------------------------------------------------------------------------- the site
BX0, BX1, BY0, BY1, BZ = -6.0, 6.0, -6.5, 6.0, -1.5   # the cut block of snow (top at 0)
STRATA = [-1.08, -0.70, -0.32]                   # faint layer lines in the snow section
SUN_AZ, SUN_EL = 118.0, 40.0                     # the sun from the east-south-east: it shines into the cut
_sd = np.array([math.sin(math.radians(SUN_AZ)) * math.cos(math.radians(SUN_EL)),
                math.cos(math.radians(SUN_AZ)) * math.cos(math.radians(SUN_EL)), math.sin(math.radians(SUN_EL))])
SUN_DIR = -_sd
HDRI = 'kloofendal_48d_partly_cloudy_puresky'
DUSTY = (110, 138, 166)
SAGE = (134, 170, 138)
BUTTER = (238, 208, 122)
CORAL = (226, 128, 106)
WHITE = (242, 242, 238)
OAT = (222, 208, 184)
PINE = (46, 96, 44)

# ------------------------------------------------------------------------------------------- the dome
A_M, B_M = 1.70, 1.98                            # mid-surface of the shell: a half ellipse (radius, height)
TH = 0.24                                        # block thickness
HC = 0.40                                        # course height along the profile
BLEN = 0.62                                      # block length along the course
OFF0 = 0.85                                      # the first block's height (in courses): the spiral's start
EPS = 0.013                                      # joint inset on the faces
GD = 0.022                                       # joint groove depth
GAP = 0.0015                                     # half gap between neighbouring blocks
_PHI = np.linspace(0.0, PI / 2, 4001)
_ds = np.hypot(np.diff(A_M * np.cos(_PHI)), np.diff(B_M * np.sin(_PHI)))
S_TAB = np.concatenate([[0.0], np.cumsum(_ds)])
S_END = float(S_TAB[-1])
R_KEY = 0.30                                     # the key block's radius (mid-surface)
S_KEY = float(np.interp(math.acos(R_KEY / A_M), _PHI, S_TAB))
R_VENT = 0.07
S_VENT = float(np.interp(math.acos(R_VENT / A_M), _PHI, S_TAB))


def phi_of(s):
    return float(np.interp(s, S_TAB, _PHI))


def prof(s, d):
    """(r, z, n_r, n_z) of the shell at arc position s and depth d (+ out, - in)."""
    f = phi_of(s)
    nr, nz = math.cos(f) / A_M, math.sin(f) / B_M
    k = math.hypot(nr, nz); nr /= k; nz /= k
    return A_M * math.cos(f) + d * nr, B_M * math.sin(f) + d * nz, nr, nz


def tan_s(s):
    f = phi_of(s)
    tr, tz = -A_M * math.sin(f), B_M * math.cos(f)
    k = math.hypot(tr, tz)
    return tr / k, tz / k


def P3(th, s, d):
    r, z, _, _ = prof(s, d)
    return np.array([r * math.cos(th), r * math.sin(th), z])


def N3(th, s):
    _, _, nr, nz = prof(s, 0.0)
    return np.array([nr * math.cos(th), nr * math.sin(th), nz])


def TS3(th, s):
    tr, tz = tan_s(s)
    return np.array([tr * math.cos(th), tr * math.sin(th), tz])


def ETH(th):
    return np.array([-math.sin(th), math.cos(th), 0.0])


def vtop(th):
    return HC * (OFF0 + th / (2 * PI))


def band(th):
    v = vtop(th)
    return max(0.0, v - HC), min(S_KEY, v)


_rin_z = np.array([prof(s, -TH / 2)[1] for s in np.linspace(0, S_END, 400)])
_rin_r = np.array([prof(s, -TH / 2)[0] for s in np.linspace(0, S_END, 400)])


def r_in(z):
    """Inner radius of the dome at height z."""
    return float(np.interp(z, _rin_z, _rin_r))


BLOCKS = []                                      # (th0, th1)
_th = 0.0
while True:
    lo, hi = band(_th)
    if lo >= S_KEY - 0.03:
        break
    sm = 0.5 * (lo + hi)
    rr = prof(sm, 0.0)[0]
    dth = min(BLEN / max(rr, 0.2), 1.15)
    BLOCKS.append((_th, _th + dth))
    _th += dth
NB = len(BLOCKS)
KEEP = [(PI / 2, 3 * PI / 2)]                    # the kept half in the section (x < 0)


def kept_range(th0, th1):
    """The part of [th0, th1] in the kept half (x < 0): None, (a, b, cap_lo, cap_hi)."""
    for k in range(-1, 6):
        a0, b0 = PI / 2 + 2 * PI * k, 3 * PI / 2 + 2 * PI * k
        a, b = max(th0, a0), min(th1, b0)
        if b - a > 1e-6:
            return a, b, a > th0 + 1e-9, b < th1 - 1e-9
    return None


# ------------------------------------------------------------------------------------------- mesh helpers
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


def rect_z(name, x0, x1, y0, y1, z, m, up=True):
    if x1 - x0 > 1e-5 and y1 - y0 > 1e-5:
        add(name, quad((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), (0, 0, 1 if up else -1)), m)


def gridtris(G, NG):
    """A grid of points (nu+1, nv+1, 3) with vertex normals -> triangles, wound to match the normals."""
    G = np.asarray(G, float); NG = np.asarray(NG, float)
    a, b, c, d = G[:-1, :-1], G[1:, :-1], G[1:, 1:], G[:-1, 1:]
    na, nb, nc, nd = NG[:-1, :-1], NG[1:, :-1], NG[1:, 1:], NG[:-1, 1:]
    P = np.concatenate([np.stack([a, b, c], -2).reshape(-1, 3, 3), np.stack([a, c, d], -2).reshape(-1, 3, 3)])
    N = np.concatenate([np.stack([na, nb, nc], -2).reshape(-1, 3, 3), np.stack([na, nc, nd], -2).reshape(-1, 3, 3)])
    fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    flip = np.einsum('ij,ij->i', fn, N.mean(1)) < 0
    P[flip] = P[flip][:, [0, 2, 1]]; N[flip] = N[flip][:, [0, 2, 1]]
    ok = np.linalg.norm(fn, axis=1) > 1e-12
    return P[ok], N[ok]


def card(inst, m, s=1.0):
    add(inst, (np.array([[[-0.5 * s, 0, -0.5 * s], [0.5 * s, 0, -0.5 * s], [0.5 * s, 0, 0.5 * s]],
                         [[-0.5 * s, 0, -0.5 * s], [0.5 * s, 0, 0.5 * s], [-0.5 * s, 0, 0.5 * s]]]),
               np.array([[[0, -1.0, 0]] * 3] * 2)), m)


def disc_z(name, cx, cy, z, rx, ry, m, n=16):
    a = np.linspace(0, 2 * PI, n + 1)
    tris = [((cx, cy, z), (cx + rx * math.cos(p), cy + ry * math.sin(p), z), (cx + rx * math.cos(q), cy + ry * math.sin(q), z))
            for p, q in zip(a, a[1:])]
    add(name, oriented((np.array(tris), None), (0, 0, 1)), m)


def section_x0(name, prof_yz, y0, y1, m_sec='snow_sec', m_line='snow_line', x=0.0, nx=1):
    """A section face in the plane x = x (facing +x), from BZ up to the ground profile over y0..y1.
    prof_yz: a polyline [(y, z_top), ...] (increasing y). Faint strata lines at STRATA."""
    pts = [(y, z) for (y, z) in prof_yz if y0 - 1e-9 <= y <= y1 + 1e-9]
    if not pts or pts[0][0] > y0 + 1e-9:
        pts = [(y0, float(np.interp(y0, [p[0] for p in prof_yz], [p[1] for p in prof_yz])))] + pts
    if pts[-1][0] < y1 - 1e-9:
        pts = pts + [(y1, float(np.interp(y1, [p[0] for p in prof_yz], [p[1] for p in prof_yz])))]
    for (ya, za), (yb, zb) in zip(pts, pts[1:]):
        if yb - ya < 1e-6:
            continue
        zlo = min(za, zb)
        cuts = [BZ] + [s for s in STRATA if s < zlo - 0.02] + [zlo]
        for k in range(len(cuts) - 1):
            z0, z1 = cuts[k], cuts[k + 1]
            for zz0, zz1, m in ((z0, min(z1, z0 + 0.025), m_line if k > 0 else m_sec), (min(z1, z0 + 0.025), z1, m_sec)):
                if zz1 - zz0 > 1e-5:
                    add(name, quad((x, ya, zz0), (x, yb, zz0), (x, yb, zz1), (x, ya, zz1), (nx, 0, 0)), m)
        if abs(za - zb) > 1e-6:                    # the sloped top: a triangle
            tri = ((x, ya, zlo), (x, yb, zlo), (x, ya, za) if za > zb else (x, yb, zb))
            add(name, oriented((np.array([tri], float), None), (nx, 0, 0)), m_sec)


# ------------------------------------------------------------------------------------------- materials
def materials():
    mat('snow', col=srgb(246, 249, 252), rough=0.65)
    mat('powder', col=srgb(248, 250, 253), rough=0.85)
    mat('snow_pack', col=srgb(222, 234, 250), rough=0.30, f0=0.04, glossy=True)
    mat('snow_sec', col=srgb(152, 182, 226), rough=0.75)
    mat('snow_line', col=srgb(112, 144, 198), rough=0.8)
    mat('base', col=srgb(244, 247, 251), rough=0.7)
    mat('blk', col=srgb(246, 249, 253), rough=0.6)
    mat('blk_in', col=srgb(246, 248, 252), rough=0.7)
    mat('blk_side', col=srgb(232, 240, 250), rough=0.7)
    mat('blk_sec', col=srgb(230, 238, 250), rough=0.7)
    mat('joint', col=srgb(190, 206, 230), rough=0.7)
    mat('qline', col=srgb(150, 174, 206), rough=0.7)
    mat('qhole', col=srgb(196, 214, 238), rough=0.8)
    mat('guide', col=srgb(110, 170, 240), rough=0.4, emis=(0.5, 0.8, 1.4))
    mat('pine', col=srgb(*PINE), rough=0.75)
    mat('pine_far', col=srgb(60, 106, 56), rough=0.8)
    mat('bark', col=srgb(112, 88, 70), rough=0.9)
    mat('rock', col=srgb(164, 172, 184), rough=0.85)
    mat('cap', col=srgb(244, 247, 251), rough=0.7)
    mat('sky', col=(0, 0, 0), emis=(0.70, 0.82, 0.98))
    mat('puff', col=srgb(250, 252, 255), rough=0.9, emis=(0.25, 0.27, 0.3))
    mat('flake', col=srgb(250, 252, 255), rough=0.9, emis=(0.3, 0.32, 0.35))
    mat('cold', col=srgb(150, 196, 246), rough=0.9, emis=(0.3, 0.45, 0.7))
    mat('warm', col=srgb(246, 170, 140), rough=0.9, emis=(0.7, 0.4, 0.3))
    mat('fprint', col=srgb(168, 190, 224), rough=0.8)
    mat('trench', col=srgb(214, 226, 244), rough=0.75)
    mat('coldtint', col=srgb(170, 214, 250), rough=0.9)
    mat('xedge', col=srgb(70, 100, 150), rough=0.5, emis=(0.04, 0.06, 0.1))
    mat('metal', col=srgb(150, 156, 164), rough=0.35, f0=0.3, glossy=True)
    mat('dark_metal', col=srgb(70, 74, 80), rough=0.4, f0=0.2, glossy=True)
    mat('oak', col=srgb(218, 192, 156), rough=0.55)
    mat('flame', col=srgb(250, 226, 190), rough=0.6, emis=(1.6, 1.2, 0.8))
    mat('lampglow', col=srgb(255, 244, 222), rough=0.5, emis=(0.0, 0.0, 0.0))
    for nm, c in (('c_sage', SAGE), ('c_blue', DUSTY), ('c_butter', BUTTER), ('c_coral', CORAL), ('c_white', WHITE),
                  ('c_oat', OAT), ('c_grey', (176, 180, 186)), ('c_navy', (70, 86, 118)), ('c_teal', (88, 150, 150))):
        mat(nm, col=srgb(*c), rough=0.85)
    mat('rug', tex=7, col=srgb(240, 236, 228), col2=srgb(126, 150, 172), p=(0.30, 0.06, 0.0), rough=0.95)
    mat('wrapm', col=srgb(*SAGE), rough=0.95)
    mat('beanie', col=srgb(*SAGE), rough=0.95)
    mat('mugc', col=srgb(*CORAL), rough=0.35, f0=0.04)
    mat('mugw', col=srgb(244, 244, 240), rough=0.35, f0=0.04)
    mat('mugs', col=srgb(*SAGE), rough=0.35, f0=0.04)
    mat('flask', col=srgb(*DUSTY), rough=0.3, f0=0.05)
    mat('duffel', col=srgb(*SAGE), rough=0.8)
    mat('strap', col=srgb(92, 100, 112), rough=0.7)
    mat('basket', col=srgb(206, 174, 126), rough=0.95)


def kit_looks():
    if ph is None or not KIT:
        return
    for m, c, d in (('snow', (248, 250, 253), 0.14), ('powder', (250, 251, 254), 0.30), ('snow_sec', (152, 182, 226), 0.30),
                    ('base', (246, 248, 252), 0.12), ('blk', (248, 250, 254), 0.22), ('blk_in', (248, 250, 253), 0.22),
                    ('blk_side', (234, 242, 251), 0.25), ('blk_sec', (232, 240, 251), 0.28), ('cap', (246, 248, 252), 0.15),
                    ('snow_pack', (222, 234, 250), 0.10), ('trench', (214, 226, 244), 0.25)):
        ph.texture(m, 'snow_02', tile=1.6, tint=srgb(*c), tint_amount=0.9, detail=d, rough=0.7)
    ph.texture('bark', 'bark_brown_02', tile=0.8, tint=srgb(120, 96, 76), tint_amount=0.8, detail=0.8)
    ph.texture('rock', 'aerial_rocks_02', tile=60.0, tint=srgb(176, 184, 196), tint_amount=0.97, detail=0.15)
    ph.texture('oak', 'oak_veneer_01', tile=0.9, tint=srgb(232, 206, 168), tint_amount=0.88, rough=0.85, normal=0.6)
    ph.texture('basket', 'hessian_230', tile=0.12, tint=srgb(206, 174, 126), tint_amount=0.9, detail=0.9, normal=1.3)
    ph.texture('duffel', 'rough_linen', tile=0.25, tint=srgb(*SAGE), tint_amount=0.9, detail=0.5)
    ph.texture('beanie', 'knitted_fleece', tile=0.08, tint=srgb(*SAGE), tint_amount=0.9, detail=0.6)
    ph.image('wrapm', textures.make_print('check', 6, [(136, 170, 140), (240, 238, 230), (120, 148, 172)]), tile=(0.35, 0.35), rough=0.95,
             normal_from='knitted_fleece')
    ph.image('rug', textures.make_print('stripes', 4, [(240, 236, 228), (120, 148, 174), (222, 210, 190)]), tile=(0.8, 0.8), rough=0.95)
    for nm in ('c_sage', 'c_blue', 'c_butter', 'c_coral', 'c_white', 'c_oat', 'c_grey', 'c_navy', 'c_teal'):
        ph.texture(nm, 'knitted_fleece', tile=0.15, tint=rk.MATS[rk.MATIDX[nm]][1:4], tint_amount=0.9, detail=0.5)


# ------------------------------------------------------------------------------------------- snow blocks
def block_geom(name, th0, th1, m_out='blk', m_in='blk_in', m_side='blk_side', caps=(False, False), shrink=True):
    """One spiral block between th0 and th1 (band from the helix). caps = (at th0, at th1): a flat section face."""
    g0 = GAP / 1.6 if shrink else 0.0
    t0, t1 = th0 + g0, th1 - g0
    if caps[0]:
        t0 = th0
    if caps[1]:
        t1 = th1
    n_t = max(3, int(math.ceil((t1 - t0) * 1.7 / 0.12)))
    ths = np.linspace(t0, t1, n_t + 1)
    n_v = 3

    def sgrid(thv, d, inset_t, inset_v):
        G, NG = [], []
        for th in thv:
            lo, hi = band(th)
            lo2, hi2 = lo + inset_v[0], hi - inset_v[1]
            if hi2 < lo2:
                hi2 = lo2
            row, nrow = [], []
            for w in np.linspace(0, 1, n_v + 1):
                s = lo2 + (hi2 - lo2) * w
                row.append(P3(th, s, d)); nrow.append(N3(th, s) * (1 if d > 0 else -1))
            G.append(row); NG.append(nrow)
        return np.array(G), np.array(NG)

    rr = A_M
    it0 = 0.0 if caps[0] else EPS / rr
    it1 = 0.0 if caps[1] else EPS / rr
    inner_ths = np.linspace(t0 + it0, t1 - it1, n_t + 1)
    # outer and inner faces (inset for the joints)
    for d, m in ((TH / 2, m_out), (-TH / 2, m_in)):
        G, NG = sgrid(inner_ths, d, None, (EPS, EPS))
        add(name, gridtris(G, NG), m)
        dd = d - GD if d > 0 else d + GD
        # grooves: from the inset edge on the face to the true edge at depth dd
        Gi = G
        Go, _ = sgrid(ths, dd, None, (0.0, 0.0))
        # bottom and top grooves along the course
        for side in (0, -1):
            A = np.stack([Gi[:, side], _interp_rows(Go, ths, inner_ths)[:, side]], 1)
            nn = np.array([(-TS3(th, band(th)[0]) if side == 0 else TS3(th, band(th)[1])) + N3(th, 0.5 * sum(band(th))) * (1 if d > 0 else -1)
                           for th in inner_ths])
            add(name, gridtris(A, np.stack([nn, nn], 1)), 'joint')
        for k, (th_in, th_out, sg, cp) in enumerate(((inner_ths[0], t0, -1, caps[0]), (inner_ths[-1], t1, 1, caps[1]))):
            if cp:
                continue
            a = sgrid([th_in], d, None, (EPS, EPS))[0][0]
            b = sgrid([th_out], dd, None, (0.0, 0.0))[0][0]
            nn = ETH(th_out) * sg + N3(th_out, 0.5 * sum(band(th_out))) * (1 if d > 0 else -1)
            add(name, gridtris(np.stack([a, b], 1), np.tile(nn, (n_v + 1, 2, 1))), 'joint')
    # the block's bed, top and end faces (between the groove bottoms)
    Gp, _ = sgrid(ths, TH / 2 - GD, None, (0.0, 0.0))
    Gn, _ = sgrid(ths, -TH / 2 + GD, None, (0.0, 0.0))
    for side, sg in ((0, -1), (-1, 1)):
        A = np.stack([Gp[:, side], Gn[:, side]], 1)
        nn = np.array([TS3(th, band(th)[0 if side == 0 else 1]) * sg for th in ths])
        add(name, gridtris(A, np.stack([nn, nn], 1)), m_side)
    for j, (th_e, sg, cp) in enumerate(((t0, -1, caps[0]), (t1, 1, caps[1]))):
        row = 0 if j == 0 else -1
        if cp:
            cap_face(name, th_e, sg)
        else:
            A = np.stack([Gp[row], Gn[row]], 1)
            add(name, gridtris(A, np.tile(ETH(th_e) * sg, (n_v + 1, 2, 1))), m_side)


def _interp_rows(G, ths_src, ths_dst):
    """Resample a grid along its first axis from ths_src to ths_dst."""
    out = np.zeros((len(ths_dst),) + G.shape[1:])
    for i in range(G.shape[1]):
        for c in range(3):
            out[:, i, c] = np.interp(ths_dst, ths_src, G[:, i, c])
    return out


def cap_face(name, th, sg, s_lo=None, s_hi=None):
    """A flat section face of the shell at angle th (facing sg * e_theta), with a joint border."""
    lo, hi = band(th) if s_lo is None else (s_lo, s_hi)
    nn = ETH(th) * sg
    off = nn * 0.0015
    ss = np.linspace(lo, hi, 5)
    dd = np.linspace(-TH / 2, TH / 2, 3)
    # the border (joint colour) and the inner face
    e = 0.012
    inner_s = np.linspace(lo + e, hi - e, 5) if hi - lo > 3 * e else ss
    G = np.array([[P3(th, s, d) + off for d in np.linspace(-TH / 2 + e, TH / 2 - e, 3)] for s in inner_s])
    add(name, gridtris(G, np.tile(nn, G.shape[:2] + (1,))), 'blk_sec')
    for (sa, sb, da, db) in ((lo, lo + e, -TH / 2, TH / 2), (hi - e, hi, -TH / 2, TH / 2), (lo + e, hi - e, -TH / 2, -TH / 2 + e),
                             (lo + e, hi - e, TH / 2 - e, TH / 2)):
        if sb - sa < 1e-5:
            continue
        G = np.array([[P3(th, s, d) + off for d in (da, db)] for s in np.linspace(sa, sb, 4)])
        add(name, gridtris(G, np.tile(nn, G.shape[:2] + (1,))), 'joint')


def revolve(name, s0, s1, d, th0, th1, m, n_t=32, n_s=6, flip=False):
    ths = np.linspace(th0, th1, n_t + 1)
    ss = np.linspace(s0, s1, n_s + 1)
    G = np.array([[P3(th, s, d) for s in ss] for th in ths])
    NG = np.array([[N3(th, s) * (-1 if (d < 0) ^ flip else 1) for s in ss] for th in ths])
    add(name, gridtris(G, NG), m)


def key_geom(name, th0, th1, vent=False, cut=False):
    """The key block: the cap of the dome above S_KEY, with a joint groove round its rim; optional vent hole."""
    s_hi = S_VENT if vent else S_END
    for d, m in ((TH / 2, 'blk'), (-TH / 2, 'blk_in')):
        revolve(name, S_KEY + EPS, s_hi, d, th0, th1, m)
        dd = d - GD if d > 0 else d + GD
        ths = np.linspace(th0, th1, 33)
        Ga = np.array([[P3(th, S_KEY + EPS, d), P3(th, S_KEY, dd)] for th in ths])
        nn = np.array([[-TS3(th, S_KEY) + N3(th, S_KEY) * (1 if d > 0 else -1)] * 2 for th in ths])
        add(name, gridtris(Ga, nn), 'joint')
    ths = np.linspace(th0, th1, 33)
    Gb = np.array([[P3(th, S_KEY, TH / 2 - GD), P3(th, S_KEY, -TH / 2 + GD)] for th in ths])
    add(name, gridtris(Gb, np.array([[-TS3(th, S_KEY)] * 2 for th in ths])), 'blk_side')
    if vent:                                      # the vent wall
        Gv = np.array([[P3(th, S_VENT, TH / 2), P3(th, S_VENT, -TH / 2)] for th in ths])
        add(name, gridtris(Gv, np.array([[TS3(th, S_VENT)] * 2 for th in ths])), 'blk_side')
    if cut:
        for th, sg in ((th0, -1), (th1, 1)):
            cap_face(name, th, sg, S_KEY, s_hi)


def build_dome():
    for j, (th0, th1) in enumerate(BLOCKS):
        block_geom(f'b{j}', th0, th1)
        kr = kept_range(th0, th1)
        if kr is not None and (kr[2] or kr[3]):
            block_geom(f'bc{j}', kr[0], kr[1], caps=(kr[2], kr[3]))
    key_geom('key', 0.0, 2 * PI)
    key_geom('keyh', 0.0, 2 * PI)
    key_geom('keyc', PI / 2, 3 * PI / 2, cut=True)
    key_geom('keyv', 0.0, 2 * PI, vent=True)
    key_geom('keyvc', PI / 2, 3 * PI / 2, vent=True, cut=True)


def block_kind(j):
    """'kept' (wholly in x < 0), 'gone' (wholly in x > 0) or 'split'."""
    th0, th1 = BLOCKS[j]
    kr = kept_range(th0, th1)
    if kr is None:
        return 'gone'
    return 'split' if (kr[2] or kr[3]) else 'kept'


def block_centre(j):
    th0, th1 = BLOCKS[j]
    th = 0.5 * (th0 + th1)
    lo, hi = band(th)
    return P3(th, 0.5 * (lo + hi), 0.0), th


# ------------------------------------------------------------------------------------------- ground, dig, tunnel, platform
TW = 0.42                                         # half width of the tunnel trench
PW = 0.62                                         # half width of the pit inside the dome
Y_MOUTH, Y_RAMP = -5.05, -4.35                    # the ramp down into the trench
Y_STEP, Y_PIT1 = -1.25, -0.55                     # trench -> pit step, pit -> platform edge
Z_TR, Z_PIT, Z_PL = -0.85, -0.50, 0.40
DZ = (-PW, PW, -5.2, -0.55)                       # the dig zone (x0, x1, y0, y1)


def dig_boxes(stage):
    """Dug boxes (x0, x1, y0, y1, z_floor) and the ramp for each stage (0 = flat)."""
    if stage <= 0:
        return [], None
    if stage == 1:
        return [(-PW, PW, Y_STEP, Y_PIT1, -0.26)], None
    if stage == 2:
        return [(-PW, PW, Y_STEP, Y_PIT1, Z_PIT), (-TW, TW, -2.6, Y_STEP, Z_TR)], None
    return [(-PW, PW, Y_STEP, Y_PIT1, Z_PIT), (-TW, TW, Y_RAMP, Y_STEP, Z_TR)], (Y_MOUTH, Y_RAMP)


def ground_profile(stage):
    """The ground top along x = 0 (polyline in y, z)."""
    bx, rp = dig_boxes(stage)
    pts = [(BY0, 0.0)]
    if rp is not None:
        pts += [(rp[0], 0.0), (rp[1], Z_TR)]
    for (x0, x1, y0, y1, zf) in sorted(bx, key=lambda b: b[2]):
        if rp is None or y0 > rp[1] + 1e-6:
            pts += [(y0, pts[-1][1]), (y0, zf)]
        pts += [(y1, zf)]
    pts += [(pts[-1][0], 0.0), (BY1, 0.0)]
    out = []
    for p in pts:
        if out and abs(out[-1][0] - p[0]) < 1e-9 and abs(out[-1][1] - p[1]) < 1e-9:
            continue
        out.append(p)
    return out


def dig_geom(name, stage, cut):
    x0z, x1z, y0z, y1z = DZ
    if cut:
        x1z = 0.0
    bx, rp = dig_boxes(stage)
    # the top surface of the zone where it is not dug: slice the zone into y strips
    ys = sorted(set([y0z, y1z] + [b[2] for b in bx] + [b[3] for b in bx] + ([rp[0], rp[1]] if rp else [])))
    for ya, yb in zip(ys, ys[1:]):
        ym = 0.5 * (ya + yb)
        holes = [(b[0], b[1]) for b in bx if b[2] <= ym <= b[3]]
        if rp and rp[0] <= ym <= rp[1]:
            holes.append((-TW, TW))
        xs = [x0z]
        for h0, h1 in sorted(holes):
            rect_z(name, xs[-1], min(h0, x1z), ya, yb, 0.0, 'snow')
            xs.append(max(h1, xs[-1]))
        rect_z(name, min(xs[-1], x1z), x1z, ya, yb, 0.0, 'snow')
    for (bx0, bx1, by0, by1, zf) in bx:
        xe = min(bx1, x1z)
        rect_z(name, bx0, xe, by0, by1, zf, 'snow_pack')
        add(name, quad((bx0, by0, zf), (bx0, by1, zf), (bx0, by1, 0), (bx0, by0, 0), (1, 0, 0)), 'trench')
        if not cut:
            add(name, quad((bx1, by0, zf), (bx1, by1, zf), (bx1, by1, 0), (bx1, by0, 0), (-1, 0, 0)), 'snow_sec')
        # the end walls (only where the neighbour is higher)
        for yy, n in ((by0, 1), (by1, -1)):
            nb = [b for b in bx if (abs(b[3] - yy) < 1e-6 and n == 1) or (abs(b[2] - yy) < 1e-6 and n == -1)]
            ztop = 0.0
            xa, xb = bx0, xe
            if nb:
                zn = nb[0][4]
                if zn <= zf:
                    continue
                ztop = zn
                xa, xb = max(bx0, nb[0][0]), min(xe, nb[0][1])
                # the side strips where the neighbour is narrower
                for (ua, ub) in ((bx0, xa), (xb, xe)):
                    if ub - ua > 1e-4:
                        add(name, quad((ua, yy, zf), (ub, yy, zf), (ub, yy, 0), (ua, yy, 0), (0, n, 0)), 'snow_sec')
            if rp and abs(yy - rp[1]) < 1e-6 and n == 1:
                continue
            add(name, quad((xa, yy, zf), (xb, yy, zf), (xb, yy, ztop), (xa, yy, ztop), (0, n, 0)), 'snow_sec')
    if rp:
        ya, yb = rp
        xe = min(TW, x1z)
        add(name, quads_([[(-TW, ya, 0.0), (xe, ya, 0.0), (xe, yb, Z_TR), (-TW, yb, Z_TR)]], (0, 0.6, 1)), 'snow_pack')
        tri = [(-TW, ya, 0.0), (-TW, yb, Z_TR), (-TW, yb, 0.0)]
        add(name, oriented((np.array([tri], float), None), (1, 0, 0)), 'snow_sec')
        if not cut:
            tri = [(TW, ya, 0.0), (TW, yb, Z_TR), (TW, yb, 0.0)]
            add(name, oriented((np.array([tri], float), None), (-1, 0, 0)), 'snow_sec')
    if cut:                                        # the section face within the zone
        section_x0(name, ground_profile(stage), y0z, y1z)


def quads_(Q, n):
    Q = np.asarray(Q, float)
    P = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])
    return oriented((P, None), n)


def build_ground():
    x0z, x1z, y0z, y1z = DZ
    for name, cut in (('gnd', False), ('gndc', True)):
        xe = 0.0 if cut else BX1
        rect_z(name, BX0, xe, BY0, y0z, 0.0, 'snow')
        rect_z(name, BX0, xe, y1z, BY1, 0.0, 'snow')
        rect_z(name, BX0, x0z, y0z, y1z, 0.0, 'snow')
        if not cut:
            rect_z(name, x1z, BX1, y0z, y1z, 0.0, 'snow')
        flat = [(BY0, 0.0), (BY1, 0.0)]
        # the block's outer section faces
        section_x0(name, flat, BY0, BY1, x=BX0, nx=-1)
        if not cut:
            section_x0(name, flat, BY0, BY1, x=BX1, nx=1)
        else:
            section_x0(name, flat, BY0, y0z)
            section_x0(name, flat, y1z, BY1)
        for y, n in ((BY0, -1), (BY1, 1)):
            cuts = [BZ] + sorted(STRATA) + [0.0]
            for k in range(len(cuts) - 1):
                z0, z1 = cuts[k], cuts[k + 1]
                for zz0, zz1, m in ((z0, z0 + 0.025, 'snow_line' if k > 0 else 'snow_sec'), (z0 + 0.025, z1, 'snow_sec')):
                    add(name, quad((BX0, y, zz0), (xe, y, zz0), (xe, y, zz1), (BX0, y, zz1), (0, n, 0)), m)
    for s in range(4):
        dig_geom(f'dig{s}', s, False)
        dig_geom(f'digc{s}', s, True)
        if s == 3:                                   # the faint pale-blue cold pool filling the trench (seen through the cut)
            add('coldtint', quad((-0.02, Y_RAMP + 0.05, Z_TR + 0.01), (-0.02, Y_STEP + 0.6, Z_TR + 0.01), (-0.02, Y_STEP + 0.6, Z_TR + 0.42),
                                 (-0.02, Y_RAMP + 0.05, Z_TR + 0.42), (1, 0, 0)), 'coldtint')
        pr = ground_profile(s)
        pts = [(0.012, y, z + 0.004) for (y, z) in pr]
        add(f'xedge{s}', tube(pts, 0.022, n=6), 'xedge')
    # the valley floor below the block
    add('base', quad((-400, -400, BZ - 0.02), (400, -400, BZ - 0.02), (400, 400, BZ - 0.02), (-400, 400, BZ - 0.02), (0, 0, 1)), 'base')


TR_Y = np.linspace(-4.30, -1.86, 6)               # tunnel roof segments along y
TR_RI, TR_RO = 0.46, 0.66


def build_tunnel():
    """The tunnel roof: an arch of snow over the trench, in 5 segments (full and cut)."""
    for i in range(len(TR_Y) - 1):
        ya, yb = TR_Y[i] + 0.003, TR_Y[i + 1] - 0.003
        for name, a0, a1 in ((f'tr{i}', 0.0, PI), (f'trc{i}', PI / 2, PI)):
            a = np.linspace(a0, a1, 17)
            for r, m, sg in ((TR_RO, 'blk', 1), (TR_RI, 'blk_in', -1)):
                G = np.array([[(r * math.cos(t), y, r * math.sin(t)) for y in (ya, yb)] for t in a])
                NG = np.array([[(sg * math.cos(t), 0, sg * math.sin(t))] * 2 for t in a])
                add(name, gridtris(G, NG), m)
            for y, n in ((ya, -1), (yb, 1)):
                G = np.array([[(r * math.cos(t), y, r * math.sin(t)) for r in (TR_RI, TR_RO)] for t in a])
                add(name, gridtris(G, np.tile((0, n, 0), G.shape[:2] + (1,))), 'blk_side')
            if a0 == PI / 2:                          # the cut face at x = 0
                add(name, quad((0.0015, ya, TR_RI), (0.0015, yb, TR_RI), (0.0015, yb, TR_RO), (0.0015, ya, TR_RO), (1, 0, 0)), 'blk_sec')
            else:
                add(name, quad((TR_RO, ya, 0.002), (TR_RO, yb, 0.002), (TR_RI, yb, 0.002), (TR_RI, ya, 0.002), (0, 0, -1)), 'blk_side')
            add(name, quad((-TR_RO, ya, 0.002), (-TR_RO, yb, 0.002), (-TR_RI, yb, 0.002), (-TR_RI, ya, 0.002), (0, 0, -1)), 'blk_side')


PL_X = [-1.56, -0.55, 0.55, 1.56]


def platform_poly(xa, xb, n=14):
    """Outline (in xy) of the platform slab between x = xa and xb: y from Y_PIT1 to the dome wall."""
    rr = r_in(Z_PL) - 0.04
    xs = np.linspace(xa, xb, n)
    top = [(x, math.sqrt(max(rr * rr - x * x, 0.0))) for x in xs]
    bot = [(x, max(Y_PIT1, -math.sqrt(max(rr * rr - x * x, 0.0)))) for x in xs[::-1]]
    return top + bot


def slab(name, poly, z0, z1, m_top='snow_pack', m_side='blk_side', cut_x=None):
    P = np.array(poly)
    c = P.mean(0)
    tris = [((c[0], c[1], z1), (P[i][0], P[i][1], z1), (P[(i + 1) % len(P)][0], P[(i + 1) % len(P)][1], z1)) for i in range(len(P))]
    add(name, oriented((np.array(tris), None), (0, 0, 1)), m_top)
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        if np.linalg.norm(b - a) < 1e-6:
            continue
        e = b - a
        nrm = np.array([e[1], -e[0]])
        if nrm @ ((a + b) / 2 - c) < 0:
            nrm = -nrm
        m = 'blk_sec' if (cut_x is not None and abs(a[0] - cut_x) < 1e-6 and abs(b[0] - cut_x) < 1e-6) else m_side
        add(name, quad((a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1), (nrm[0], nrm[1], 0)), m)


def build_platform():
    slab('plA', platform_poly(PL_X[0] + 0.003, PL_X[1] - 0.003), 0.0, Z_PL)
    slab('plB', platform_poly(PL_X[1] + 0.003, PL_X[2] - 0.003), 0.0, Z_PL)
    slab('plBc', platform_poly(PL_X[1] + 0.003, 0.0), 0.0, Z_PL, cut_x=0.0)
    slab('plC', platform_poly(PL_X[2] + 0.003, PL_X[3] - 0.003), 0.0, Z_PL)
    slab('plABc', platform_poly(PL_X[0] + 0.003, 0.0, n=24), 0.0, Z_PL, cut_x=0.0)      # the kept half in one piece (no seam)


# ------------------------------------------------------------------------------------------- the powder pad and the quarry
PAD_R = 2.55
N_PK = 7                                          # packing stages
QX0, QX1, QY0, QY1 = 2.45, 3.75, -0.95, 0.95      # the quarry (packed, east of the ring)


def powder_h(x, y):
    r = math.hypot(x, y)
    fade = smooth(c01((PAD_R - r) / 0.5))
    n = (0.55 + 0.25 * math.sin(3.1 * x + 1.3) * math.cos(2.7 * y - 0.4) + 0.2 * math.sin(7.3 * x - 5.1 * y)
         + 0.12 * math.cos(11.0 * x + 9.0 * y))
    return 0.17 * max(0.0, n) * fade + 0.004


STOMP = [(3.45, (-1.60, 0.70, 190.0)), (4.30, (-1.25, -1.05, 160.0)), (5.15, (0.25, -1.70, 100.0)), (6.05, (1.60, -1.15, 70.0)),
         (6.85, (3.58, 0.02, 270.0))]
WALK_END = STOMP[-1][0]


def lin(u):
    return c01(u)


def _stomp_pts():
    pf, af = fg.walk(STOMP[:-1], None, ease=lin)
    ts = np.linspace(STOMP[0][0], STOMP[-1][0], 60)
    return ts, np.array([af(t)[:2] for t in ts])


def pack_mask(x, y, frac):
    """0..1 how packed (x, y) is at packing progress frac (0..1): along the stomp path, then a final sweep."""
    ts, P = _PK_PATH
    n = int(round(frac * (len(P) - 1)))
    d = np.min(np.hypot(P[: n + 1, 0] - x, P[: n + 1, 1] - y)) if n >= 0 else 9.0
    near = smooth(c01((0.95 - d) / 0.45)) if frac > 0 else 0.0
    return near


_PK_PATH = None


def build_pad():
    global _PK_PATH
    _PK_PATH = _stomp_pts()
    nr, na = 26, 80
    rs = np.linspace(0.0, PAD_R, nr + 1)
    angs = np.linspace(0, 2 * PI, na + 1)
    for k in range(N_PK):
        frac = k / (N_PK - 1)
        G = np.zeros((na + 1, nr + 1, 3))
        for i, a in enumerate(angs):
            for j, r in enumerate(rs):
                x, y = r * math.cos(a), r * math.sin(a)
                h = powder_h(x, y) * (1 - pack_mask(x, y, frac) * 0.92) if k < N_PK - 1 else 0.004
                G[i, j] = (x, y, h)
        # normals from the grid
        du = np.gradient(G, axis=0); dv = np.gradient(G, axis=1)
        NG = np.cross(dv, du)
        NG[np.linalg.norm(NG, axis=2) < 1e-9] = (0, 0, 1)
        NG /= np.linalg.norm(NG, axis=2, keepdims=True)
        NG[NG[..., 2] < 0] *= -1
        if k == N_PK - 1:
            add(f'pw{k}', gridtris(G, NG), 'snow_pack')
            continue
        Mk = np.array([[pack_mask(x, y, frac) for (x, y, _) in row] for row in G])
        Pt, Nt = gridtris(G, NG)
        cen = Pt.mean(1)
        mk = np.array([pack_mask(c[0], c[1], frac) for c in cen]) > 0.5
        if mk.any():
            add(f'pw{k}', (Pt[mk], Nt[mk]), 'snow_pack')
        if (~mk).any():
            add(f'pw{k}', (Pt[~mk], Nt[~mk]), 'powder')
    # the quarry: a packed patch, the brick lines, the hole left by the first block
    rect_z('quarry', QX0, QX1, QY0, QY1, 0.003, 'snow_pack')
    for x in np.arange(QX0 + 0.24, QX1 - 0.05, 0.26):
        add('qgrid', box(x - 0.007, QY0 + 0.04, 0.003, x + 0.007, QY1 - 0.04, 0.0065), 'qline')
    for y in np.arange(QY0 + 0.04, QY1 - 0.02, 0.62):
        add('qgrid', box(QX0 + 0.04, y - 0.007, 0.003, QX1 - 0.04, y + 0.007, 0.0065), 'qline')
    hx, hy = QHOLE
    rect_z('qhole', hx[0], hx[1], hy[0], hy[1], 0.0045, 'qhole')
    for (a0, a1, b0, b1) in ((hx[0], hx[1], hy[0], hy[0] + 0.02), (hx[0], hx[1], hy[1] - 0.02, hy[1]), (hx[0], hx[0] + 0.02, hy[0], hy[1]),
                             (hx[1] - 0.02, hx[1], hy[0], hy[1])):
        rect_z('qhole', a0, a1, b0, b1, 0.0050, 'qline')


QHOLE = ((2.99, 3.23), (-0.31, 0.31))


# ------------------------------------------------------------------------------------------- the valley
PINES = [(-4.9, 4.6, 4.2), (-5.4, 2.0, 3.0), (-4.2, 5.4, 2.6), (4.6, 4.9, 3.6), (5.3, 3.0, 2.6), (-5.3, -5.4, 2.8), (5.2, -5.6, 2.4)]


def pine_mesh(inst, inst_sn, x, y, h, m='pine', rng=None):
    add(inst, tube([(x, y, -0.05), (x, y, 0.35 * h)], 0.045 * h ** 0.7, n=7), 'bark')
    r0 = 0.30 * h
    for i in range(4):
        zb = (0.14 + 0.20 * i) * h
        zt = zb + (0.42 - 0.03 * i) * h
        r = r0 * (1 - 0.2 * i)
        a0 = 0.7 * i + (rng.uniform(0, 1) if rng is not None else 0)
        add(inst, lathe([(0.0, zb - 0.04 * h), (r, zb), (r * 0.15, zt - 0.08 * h), (0.0, zt)], n=9, c=(x, y), a0=a0, a1=a0 + 2 * PI), m)
        u = 0.5
        zc = zb + (zt - zb) * u
        rc = r * (1 - u) * 1.10
        add(inst_sn, lathe([(0.0, zc), (rc, zc + 0.01 * h), (rc * 0.2, zt - 0.06 * h), (0.0, zt + 0.02 * h)], n=9, c=(x, y), a0=a0,
                           a1=a0 + 2 * PI), 'cap')


def mountain(inst, inst_cap, cx, cy, h, r, seed):
    rng = np.random.default_rng(seed)
    na, nz = 26, 10
    angs = np.linspace(0, 2 * PI, na + 1)
    jag = rng.uniform(0.75, 1.2, na + 1); jag[-1] = jag[0]
    V = np.zeros((na + 1, nz + 1, 3))
    for i, a in enumerate(angs):
        for j in range(nz + 1):
            u = j / nz
            rr = r * (1 - u) ** 1.25 * jag[i] * (1 + 0.15 * math.sin(3 * a + seed))
            V[i, j] = (cx + rr * math.cos(a), cy + rr * math.sin(a), BZ - 0.5 + (h + 0.5) * u ** 0.95)
    cap_u = 0.35
    for j in range(nz):
        u = (j + 0.5) / nz
        tris = []
        for i in range(na):
            a, b, c, d = V[i, j], V[i + 1, j], V[i + 1, j + 1], V[i, j + 1]
            tris += [(a, b, c), (a, c, d)]
        P = np.array(tris)
        fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
        cen = P.mean(1) - np.array([cx, cy, 0]); cen[:, 2] = 0
        flip = np.einsum('ij,ij->i', fn, cen) < 0
        P[flip] = P[flip][:, [0, 2, 1]]
        fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12
        add(inst_cap if u > cap_u else inst, (P, np.repeat(fn[:, None, :], 3, 1)), 'cap' if u > cap_u else 'rock')


def build_valley():
    rng = np.random.default_rng(3)
    for k, (x, y, h) in enumerate(PINES):
        pine_mesh(f'pine{k}', f'pinesn{k}', x, y, h, rng=rng)
    for g in range(3):
        for j in range(16):
            a = rng.uniform(0, 2 * PI)
            d = rng.uniform(12.0, 46.0)
            x, y = d * math.cos(a), d * math.sin(a)
            h = rng.uniform(4.0, 8.5)
            pine_mesh(f'fpine{g}', f'fpinesn{g}', x, y, h - 1.4, m='pine_far', rng=rng)
    for k, (a, d, h, r) in enumerate([(70, 150, 62, 60), (95, 125, 48, 52), (120, 160, 70, 70), (50, 170, 55, 60),
                                      (140, 135, 44, 50), (30, 140, 40, 46), (160, 165, 52, 58), (10, 180, 46, 60),
                                      (185, 150, 38, 50), (-5, 150, 34, 44), (-40, 160, 44, 60), (215, 170, 50, 60)]):
        ax = math.radians(a)
        mountain('mtn', 'mtncap', d * math.cos(ax), d * math.sin(ax), h, r, k)


# ------------------------------------------------------------------------------------------- interior: shelves and storage
def wall_pt(az_deg, z, inset=0.0):
    a = math.radians(az_deg)
    r = r_in(z) - inset
    return np.array([r * math.cos(a), r * math.sin(a), z])


NICHES = dict(A=(204.0, 0.95, 19.0), B=(131.0, 1.05, 17.0), C=(233.0, 0.45, 14.0))   # (azimuth of the centre, ledge top z, half span degrees)


def niche(name, az, z, span):
    """A carved shelf: a curved ledge, two side cheeks and a lintel, set into the inner wall."""
    depth, th = 0.24, 0.06
    a0, a1 = math.radians(az - span), math.radians(az + span)
    hh = 0.34
    rr = r_in(z) + 0.02
    for zb, zt in ((z - th, z), (z + hh, z + hh + 0.05)):
        arc_slab(name, a0, a1, rr - depth, rr, zb, zt)


def arc_slab(name, a0, a1, r0, r1, z0, z1, n=13, m_top='blk_in', m_side='blk_sec'):
    """An annular-sector slab (a curved shelf), triangulated as a strip."""
    angs = np.linspace(a0, a1, n)
    for z, nz in ((z1, 1), (z0, -1)):
        G = np.array([[(r * math.cos(a), r * math.sin(a), z) for r in (r0, r1)] for a in angs])
        add(name, gridtris(G, np.tile((0, 0, nz), G.shape[:2] + (1,))), m_top if nz > 0 else m_side)
    G = np.array([[(r0 * math.cos(a), r0 * math.sin(a), z) for z in (z0, z1)] for a in angs])
    add(name, gridtris(G, np.array([[(-math.cos(a), -math.sin(a), 0)] * 2 for a in angs])), m_side)
    for a, sg in ((a0, -1), (a1, 1)):
        e = ETH(a) * sg
        add(name, quad((r0 * math.cos(a), r0 * math.sin(a), z0), (r1 * math.cos(a), r1 * math.sin(a), z0), (r1 * math.cos(a), r1 * math.sin(a), z1),
                       (r0 * math.cos(a), r0 * math.sin(a), z1), tuple(e)), m_side)


def move_piece(name, M):
    """Transform a piece's geometry in place (for kit props built at the origin)."""
    out = []
    for P, N, m in rk.INST[name]:
        P2 = P @ M[:3, :3].T + M[:3, 3]
        N2 = N @ M[:3, :3].T
        out.append((P2, N2, m))
    rk.INST[name] = out


STORE = []                                          # (piece, t_pop, kind, f0)


def mug(name, c, m, yaw=0.0, r=0.042, h=0.095):
    x, y, z = c
    add(name, lathe([(0.0, z), (r * 0.9, z), (r, z + 0.01), (r, z + h), (r * 0.9, z + h), (r * 0.9, z + 0.012), (0.0, z + 0.012)], n=18, c=(x, y)), m)
    a = math.radians(yaw)
    hx, hy = x + (r + 0.018) * math.cos(a), y + (r + 0.018) * math.sin(a)
    add(name, tube([(x + r * 0.9 * math.cos(a), y + r * 0.9 * math.sin(a), z + h * 0.78), (hx, hy, z + h * 0.7), (hx, hy, z + h * 0.35),
                    (x + r * 0.9 * math.cos(a), y + r * 0.9 * math.sin(a), z + h * 0.28)], 0.008, n=6), m)


def flask(name, c):
    x, y, z = c
    add(name, lathe([(0.0, z), (0.036, z), (0.040, z + 0.01), (0.040, z + 0.22), (0.030, z + 0.245), (0.0, z + 0.25)], n=18, c=(x, y)), 'flask')
    add(name, lathe([(0.0, z + 0.245), (0.033, z + 0.245), (0.033, z + 0.30), (0.0, z + 0.305)], n=18, c=(x, y)), 'dark_metal')


def build_storage():
    rng = np.random.default_rng(11)
    niche('nicheA', *NICHES['A'])
    niche('nicheB', *NICHES['B'])
    niche('nicheC', *NICHES['C'])
    STORE.append(('nicheA', T_SHELF[0], 'niche', 0)); STORE.append(('nicheB', T_SHELF[1], 'niche', 1))
    STORE.append(('nicheC', T_NICHEC, 'niche', 2))
    # niche C: food packets, tins and jars, packed two deep
    az, z, sp = NICHES['C']
    pal = [[(120, 150, 176), (240, 240, 236), (134, 170, 138)], [(238, 208, 122), (250, 246, 236), (110, 138, 166)],
           [(134, 170, 138), (244, 242, 236), (238, 208, 122)], [(244, 242, 236), (110, 138, 166), (134, 170, 138)]]
    for i in range(7):
        nm = f'foodC{i}'
        p = wall_pt(az - sp + 3 + i * (2 * sp - 6) / 6, z, inset=0.08 + 0.08 * (i % 2))
        if kp is None:
            add(nm, rbox(tuple(p + np.array([0, 0, 0.08])), (0.1, 0.06, 0.16), 0.02), 'c_butter')
        elif i % 3 == 0:
            kp.packet(nm, tuple(p), (0.13, 0.05, 0.19), 'dots', pal[i % 4], 100 + i, yaw=az + 90)
        elif i % 3 == 1:
            kp.jar(nm, tuple(p), 0.042, 0.15, ['beans', 'lentils', 'rice'][i % 3])
        else:
            kp.can(nm, tuple(p), 0.036, 0.11, 'waves', pal[(i + 1) % 4], 200 + i)
        STORE.append((nm, T_NICHEC + 0.02 + 0.045 * i, 'item', 480 + 40 * i))
    # a second row on top of shelf A: bowls and a folded cloth stack
    az, z, sp = NICHES['A']
    ztop = z + 0.34 + 0.05
    for i, (nm, m) in enumerate((('bowlA0', 'mugw'), ('bowlA1', 'mugs'), ('bowlA2', 'c_blue'))):
        p = wall_pt(az - sp + 5 + i * 7, ztop, inset=0.12)
        add(nm, lathe([(0.0, ztop), (0.05, ztop), (0.085, ztop + 0.05), (0.08, ztop + 0.055), (0.0, ztop + 0.01)], n=18, c=(p[0], p[1])), m)
        STORE.append((nm, T_SHELF[0] + 0.40 + 0.05 * i, 'item', 760 + 40 * i))
    if kp is not None:
        p = wall_pt(az + sp - 9, ztop, inset=0.12)
        kp.folded('clothA', p[0], p[1], ztop, (0.26, 0.18, 0.045), [SAGE, WHITE, DUSTY, BUTTER], 4, rng, axis='x')
        STORE.append(('clothA', T_SHELF[0] + 0.55, 'item', 880))
    # shelf A: a flask, three mugs, a jar of coffee, a tin
    az, z, sp = NICHES['A']
    items = [('flaskA', 'flask'), ('mugA0', 'mugs'), ('mugA1', 'mugw'), ('jarA', 'jar'), ('mugA2', 'mugc'), ('canA', 'can'), ('jarA2', 'jar2'),
             ('mugA3', 'mugb')]
    for i, (nm, kind) in enumerate(items):
        p = wall_pt(az - sp + 4 + i * (2 * sp - 8) / (len(items) - 1), z, inset=0.11 + 0.05 * (i % 2))
        if kind == 'flask':
            flask(nm, p)
        elif kind == 'jar' and kp is not None:
            kp.jar(nm, tuple(p), 0.045, 0.17, 'coffee')
        elif kind == 'jar2' and kp is not None:
            kp.jar(nm, tuple(p), 0.042, 0.14, 'pasta')
        elif kind == 'can' and kp is not None:
            kp.can(nm, tuple(p), 0.036, 0.11, 'waves', [(120, 150, 176), (240, 240, 236), (134, 170, 138)], 3)
        elif kind.startswith('mug'):
            mug(nm, p, 'flask' if kind == 'mugb' else kind, yaw=az + 180 + 40)
        else:
            add(nm, rbox(tuple(p + np.array([0, 0, 0.06])), (0.08, 0.08, 0.12), 0.02), 'c_sage')
        STORE.append((nm, T_SHELF[0] + 0.02 + 0.045 * i, 'item', 520 + 45 * i))
    # shelf B: books, rolled gloves and two knit hats
    az, z, sp = NICHES['B']
    if kp is not None:
        a = math.radians(az)
        # books standing along the curved ledge (built straight along y, then turned to the wall)
        yend = kp.books('booksB', 0.0, 0.0, 0.0, 6, rng, along='y', depth=0.17, h=(0.17, 0.24),
                        pal=[(110, 138, 166), (240, 238, 230), (134, 170, 138), (238, 208, 122), (176, 180, 186), (120, 148, 174)])
        pb = wall_pt(az + sp - 9, z, inset=0.205)
        move_piece('booksB', T(pb[0], pb[1], z) @ R('z', math.radians(az)) @ T(0, -0.5 * float(yend), 0))
    else:
        add('booksB', rbox(tuple(wall_pt(az + sp - 17, z + 0.1, inset=0.12)), (0.12, 0.3, 0.2), 0.01), 'c_blue')
    STORE.append(('booksB', T_SHELF[1] + 0.08, 'books', 0))
    for i, (nm, c1, c2) in enumerate((('glovesB0', 'c_blue', 'c_white'), ('glovesB1', 'c_butter', 'c_sage'))):
        p = wall_pt(az - 1 - i * 6, z, inset=0.13)
        for k, m in enumerate((c1, c2)):
            add(nm, rbox(tuple(p + np.array([0.0, 0.0, 0.03 + 0.055 * k])), (0.16, 0.10, 0.05), 0.022), m)
        STORE.append((nm, T_SHELF[1] + 0.18 + 0.07 * i, 'item', 600 + 40 * i))
    for i, (nm, m) in enumerate((('hatB0', 'c_butter'), ('hatB1', 'c_sage'))):
        p = wall_pt(az - 12 - i * 4.5, z, inset=0.12 + 0.04 * i)
        zu = z
        add(nm, lathe([(0.0, zu), (0.085, zu), (0.09, zu + 0.04), (0.08, zu + 0.10), (0.05, zu + 0.145), (0.0, zu + 0.155)], n=16, c=(p[0], p[1])), m)
        add(nm, ellipsoid((p[0], p[1], zu + 0.18), (0.036, 0.036, 0.036), 8), 'c_white')
        STORE.append((nm, T_SHELF[1] + 0.32 + 0.07 * i, 'item', 700 + 40 * i))
    # the duffel on the platform's back, packed (a rolled bag with an open top showing folded clothes)
    dx, dy = -0.55, 1.18
    add('duffel', tube([(dx - 0.33, dy, Z_PL + 0.16), (dx + 0.33, dy, Z_PL + 0.16)], 0.16, n=16), 'duffel')
    for sgn in (-1, 1):
        add('duffel', tube([(dx + sgn * 0.20, dy - 0.165, Z_PL + 0.05), (dx + sgn * 0.20, dy - 0.10, Z_PL + 0.36), (dx + sgn * 0.20, dy + 0.10, Z_PL + 0.36),
                            (dx + sgn * 0.20, dy + 0.165, Z_PL + 0.05)], 0.012, n=6), 'strap')
    if kp is not None:
        kp.folded('duffel', dx, dy - 0.02, Z_PL + 0.28, (0.40, 0.18, 0.045), [DUSTY, WHITE, BUTTER, CORAL], 3, rng, axis='x')
    STORE.append(('duffel', T_DUFFEL, 'thud', 0))
    # the basket of rolled scarves and socks by the west wall on the platform
    bxc, byc = -1.22, 0.42
    if kp is not None and ph is not None and KIT:
        ph.model('basket', 'wicker_basket_01', at=(bxc, byc, Z_PL), height=0.30, yaw=20, proxy_mat='basket')
    else:
        add('basket', rbox((bxc, byc, Z_PL + 0.15), (0.34, 0.34, 0.30), 0.04), 'basket')
    for j, m in enumerate(['c_butter', 'c_blue', 'c_white', 'c_sage', 'c_oat']):
        a = 2 * PI * j / 5
        add('basketfill', tube([(bxc + 0.07 * math.cos(a), byc + 0.07 * math.sin(a), Z_PL + 0.20),
                                (bxc + 0.09 * math.cos(a), byc + 0.09 * math.sin(a), Z_PL + 0.36)], 0.045, n=10), m)
    STORE.append(('basket', T_BASKET, 'thud', 1)); STORE.append(('basketfill', T_BASKET + 0.12, 'item', 560))
    # the stove with a kettle in the pit, boots in the trench
    sx, sy = -0.33, -0.92
    add('stove', box(sx - 0.15, sy - 0.12, Z_PIT, sx + 0.15, sy + 0.12, Z_PIT + 0.10), 'dark_metal')
    add('stove', tube([(sx + 0.13, sy, Z_PIT + 0.07), (sx + 0.24, sy, Z_PIT + 0.07)], 0.015, n=6), 'metal')
    add('stove', lathe([(0.055, Z_PIT + 0.101), (0.07, Z_PIT + 0.101), (0.07, Z_PIT + 0.112), (0.055, Z_PIT + 0.112)], n=16, c=(sx, sy)), 'metal')
    add('stove', lathe([(0.0, Z_PIT + 0.103), (0.045, Z_PIT + 0.103), (0.01, Z_PIT + 0.135), (0.0, Z_PIT + 0.14)], n=12, c=(sx, sy)), 'flame')
    STORE.append(('stove', T_STOVE, 'clank', 0))
    if ph is not None and KIT:
        ph.model('kettle', 'pot_enamel_01', at=(sx, sy, Z_PIT + 0.112), height=0.15, yaw=30, proxy_mat='c_white')
        ph.model('boots', 'rubber_boots', at=(-0.22, -1.62, Z_TR), height=0.34, yaw=75, proxy_mat='c_navy')
        ph.model('gloves', 'garden_gloves_01', at=(-0.90, 0.02, Z_PL + 0.005), size=0.24, yaw=35, proxy_mat='c_sage')
    else:
        add('kettle', lathe([(0.0, Z_PIT + 0.112), (0.075, Z_PIT + 0.112), (0.08, Z_PIT + 0.19), (0.0, Z_PIT + 0.20)], n=14, c=(sx, sy)), 'c_white')
        add('boots', rbox((-0.22, -1.62, Z_TR + 0.17), (0.2, 0.26, 0.34), 0.05), 'c_navy')
        add('gloves', rbox((-0.90, 0.02, Z_PL + 0.03), (0.2, 0.14, 0.05), 0.02), 'c_sage')
    STORE.append(('kettle', T_STOVE + 0.16, 'clink', 0)); STORE.append(('boots', T_STOVE + 0.42, 'thud', 2))
    STORE.append(('gloves', T_BASKET + 0.24, 'item', 640))
    if kp is not None:
        kp.folded('stackP', -0.05 - 0.22, 1.30, Z_PL, (0.36, 0.26, 0.055), [BUTTER, DUSTY, WHITE, SAGE, DUSTY, OAT], 6, rng, axis='x')
        yb = kp.books('booksP', 0.0, 0.0, 0.0, 7, rng, along='y', depth=0.16, h=(0.16, 0.22),
                      pal=[(110, 138, 166), (134, 170, 138), (238, 208, 122), (240, 238, 230), (120, 148, 174), (134, 170, 138), (176, 180, 186)])
        move_piece('booksP', T(-1.30, -0.15, Z_PL) @ R('z', math.radians(0)) @ T(0, -0.5 * float(yb), 0))
        STORE.append(('stackP', T_BASKET + 0.14, 'item', 540)); STORE.append(('booksP', T_BASKET + 0.20, 'books', 0))
    # the lantern on a snow block at the platform's back
    add('lanblock', rbox((-1.02, 0.92, Z_PL + 0.09), (0.26, 0.26, 0.18), 0.03), 'blk_in')
    if ph is not None and KIT:
        ph.model('lantern', 'Lantern_01', at=(-1.02, 0.92, Z_PL + 0.18), height=0.30, yaw=25, proxy_mat='metal')
    else:
        add('lantern', rbox((-1.02, 0.92, Z_PL + 0.33), (0.14, 0.14, 0.30), 0.03), 'metal')
    add('langlow', ellipsoid((-1.02, 0.92, Z_PL + 0.31), (0.035, 0.035, 0.05), 10), 'lampglow')
    # blankets and the sleeping bag on the platform, the rug at its front
    BLANKETS.clear()
    for i, (nm, m, c, sz) in enumerate((('blk0', 'c_sage', (-0.95, 0.80), (0.95, 0.95)), ('sbag', 'c_blue', (-0.35, 0.78), (0.62, 1.10)),
                                        ('blk1', 'c_butter', (-0.80, 0.70), (0.80, 0.70)), ('blk2', 'c_white', (-0.62, 0.90), (0.70, 0.55)))):
        z = Z_PL + 0.045 + 0.055 * i
        add(nm, rbox((c[0], c[1], z), (sz[0], sz[1], 0.05), 0.024), m)
        for sgn in (-1, 1):                          # soft rolled edges
            add(nm, tube([(c[0] - sz[0] / 2 + 0.03, c[1] + sgn * (sz[1] / 2 - 0.02), z - 0.005), (c[0] + sz[0] / 2 - 0.03, c[1] + sgn * (sz[1] / 2 - 0.02), z - 0.005)],
                         0.032, n=10), m)
        BLANKETS.append((nm, T_BLANK + 0.24 * i))
    add('pillow', rbox((-0.30, 1.22, Z_PL + 0.28), (0.52, 0.26, 0.13), 0.06), 'c_white')
    BLANKETS.append(('pillow', T_BLANK + 0.24 * 4))
    add('rug', box(-1.35, -0.50, Z_PL + 0.002, 0.0 - 0.02, 0.22, Z_PL + 0.016), 'rug')


BLANKETS = []


# ------------------------------------------------------------------------------------------- fx pieces
N_FLAKE = 230
N_PUFF = 30
N_FP = 14
N_COLD = 34
N_WARM = 24
N_GUIDE = 12


def build_fx():
    for k in range(N_FLAKE):
        if BLENDER_RUN:
            card(f'flk{k}', 'flake', 1.0)
        else:
            add(f'flk{k}', ellipsoid((0, 0, 0), (0.03, 0.03, 0.03), 5), 'flake')
    for k in range(N_PUFF):
        if BLENDER_RUN:
            card(f'puf{k}', 'puff', 1.0)
        else:
            add(f'puf{k}', ellipsoid((0, 0, 0), (0.5, 0.05, 0.5), 8), 'puff')
    for k in range(N_COLD):
        if BLENDER_RUN:
            card(f'cld{k}', 'cold', 1.0)
        else:
            add(f'cld{k}', ellipsoid((0, 0, 0), (0.06, 0.06, 0.06), 6), 'cold')
    for k in range(N_WARM):
        if BLENDER_RUN:
            card(f'wrm{k}', 'warm', 1.0)
        else:
            add(f'wrm{k}', ellipsoid((0, 0, 0), (0.06, 0.06, 0.06), 6), 'warm')
    for k in range(N_FP):
        disc_z(f'fp{k}', 0.0, 0.0, 0.0, 0.10, 0.19, 'fprint', 14)
    # lean guides: at each course crossing of the section plane (north and south), a slim line along the block's tilt
    GUIDES.clear()
    for thc in (PI / 2, 3 * PI / 2):
        for kk in range(7):
            th = thc + 2 * PI * kk
            lo, hi = band(th)
            if hi - lo < 0.15 or lo >= S_KEY - 0.05:
                continue
            j = next((i for i, (a, b) in enumerate(BLOCKS) if a <= th < b), None)
            if j is None:
                continue
            sm = 0.5 * (lo + hi)
            c = P3(th, sm, 0.0) + np.array([0.02, 0.0, 0.0])
            tdir = TS3(th, sm)
            nm = f'lg{len(GUIDES)}'
            add(nm, tube([tuple(c - tdir * 0.42), tuple(c + tdir * 0.42)], 0.02, n=8), 'guide')
            GUIDES.append((nm, j))
    # the saw, the ski pole
    add('saw', box(-0.13, -0.016, -0.016, 0.13, 0.016, 0.016), 'oak')                           # the two-hand grip
    add('saw', box(-0.012, -0.004, -0.03, 0.012, 0.004, 0.0), 'dark_metal')
    add('saw', box(-0.002, -0.06, -0.66, 0.002, 0.06, -0.03), 'dark_metal')   # the blade (along -z)
    add('saw', box(-0.0035, 0.045, -0.66, 0.0035, 0.065, -0.05), 'metal')    # its toothed edge
    add('pole', tube([(0, 0, -0.55), (0, 0, 1.15)], 0.011, n=8), 'dark_metal')
    add('pole', tube([(0, 0, -0.60), (0, 0, -0.35)], 0.016, n=8), 'c_navy')
    # the mug in the hands (coral)
    mug('hmug', (0.0, 0.0, -0.045), 'mugc', yaw=0.0)


GUIDES = []
LOOK = dict(skin=(226, 186, 160), top=(76, 112, 138), bottom=(70, 76, 90), shoes=(112, 86, 66), sole=(126, 116, 104),
            hair=(92, 64, 44), hair_style='short', sleeves='long')
MAN = None


def build_person():
    global MAN
    MAN = fg.Person('man', 'man', look=LOOK).build('stand', at=(0.0, 0.0, 0.0), floor=0.0)
    p = MAN.p
    g, tz = p['girth'], p['tz']
    hx, hy, hz = p['head']
    zc = p['neck'] + 0.6 * hz
    c = np.array([0, 0.010 * g, zc + 0.012 * hz])
    # a plain knit beanie: a thick shell over the crown, down to the forehead (well above the eyes) and the nape
    bean = fg._hair_shell(c, (hx, hy, hz * 0.94), 62, 98, 1.6, 0.03)
    add('man_head', xform(bean, MAN.bind['head']), 'beanie')
    tor = [(r * g * 1.05, z * tz) for r, z in fg.TORSO_PERSON]
    for zb in (0.05, 0.15, 0.25):
        band_ = [(float(np.interp(z, [q[1] for q in tor], [q[0] for q in tor])) * 1.07, z) for z in np.linspace(zb - 0.045, zb + 0.045, 5)]
        band_ = [(r * (1 + 0.05 * math.sin(PI * k / 4)), z) for k, (r, z) in enumerate(band_)]
        add('man_torso', xform(xform(lathe(band_, 32), S(1, fg.DEPTH_TORSO, 1)), MAN.bind['torso']), 'man_top')
    add('man_torso', xform(xform(lathe([(0.075 * g, p['sh'][1] + 0.005), (0.09 * g, p['sh'][1] + 0.03), (0.085 * g, p['sh'][1] + 0.075), (0.07 * g, p['sh'][1] + 0.08)], 24),
                                S(1, 0.9, 1)), MAN.bind['torso']), 'man_top')
    # the blanket round the shoulders (in the torso frame: rides the torso when visible)
    sx, sz = p['sh']
    prof2 = [(0.10 * g, sz + 0.07), (0.20 * g, sz + 0.03), (0.25 * g, sz - 0.08), (0.27 * g, sz - 0.30), (0.29 * g, -0.08), (0.27 * g, -0.13)]
    wr = xform(lathe(prof2, 28, a0=math.radians(125), a1=math.radians(415)), S(1, 0.82, 1))
    add('wrap', wr, 'wrapm')


# ------------------------------------------------------------------------------------------- beat sheet (seconds)
VO = [(0.08, 3.28), (3.50, 7.28), (7.50, 11.68), (11.90, 15.70), (15.91, 19.46), (19.68, 23.64), (23.86, 27.13),
      (27.35, 31.46), (31.68, 34.86), (35.33, 39.45)]
REWIND = 3.40
HOOK_LAND = 0.22
PACK = (3.55, 6.15)                               # the packing stages step through this window
PACK_END = 6.35                                   # the smooth sheet (swish)
BRICKS = 6.95                                     # the brick lines appear on the quarry
SAW = (7.45, 8.55)
LIFT = (8.70, 9.62)                               # the first block lifts out and lands on the ring
CASC = (9.80, 14.80)                             # the spiral cascade (blocks 1 .. NB-1)
KEY_T = (15.90, 17.20, 17.78)                     # held at the chest, pushed up through the hole, lands
SHIM = (18.15, 19.25)                             # the shimmer down the joints
DIG_T = [19.85, 20.22, 20.60]
TR_T = [21.00 + 0.10 * i for i in range(5)]
COLD_T = (21.70, 23.40)
PL_T = [23.95, 24.22, 24.49]
WARM_T = (24.62, 25.40)
T_BLANK = 25.60
T_RUG = 26.62
POLE_T = (27.55, 27.92, 28.35)                    # lift, poke through, back down
VENT = 27.92
LAMP = 29.80
T_SHELF = (31.62, 32.33)
T_NICHEC = 32.98
T_DUFFEL = 33.68
T_BASKET = 33.90
T_STOVE = 34.36
PAYOFF = 35.33
GUST = (35.33, DUR)


def block_land(j):
    if j == 0:
        return LIFT[1]
    u = (j - 1) / max(1, NB - 2)
    # slower at first (each block reads), then quicker as the courses shrink
    w = u ** 1.5
    return CASC[0] + (CASC[1] - CASC[0]) * w


def finished(t):
    return REST or t < REWIND


# ------------------------------------------------------------------------------------------- camera
def P_(x, y, z, yaw, pitch, vf=60.0):
    return dict(pos=(x, y, z), yaw=yaw, pitch=pitch, vf=vf)


def look(x, y, z, tx, ty, tz, vf=60.0):
    dx, dy, dz = tx - x, ty - y, tz - z
    return P_(x, y, z, math.degrees(math.atan2(dx, dy)), math.degrees(math.atan2(dz, math.hypot(dx, dy))), vf)


# (t0, t1, (start, end), cut mode)
ST = [
    (0.00, 1.00, (look(0.85, -0.55, 2.42, -0.05, 0.05, 2.18, 58), look(3.6, -2.2, 2.05, -0.45, 0.15, 1.05, 52)), True),     # 0 hook: the key block slams in at the lens, glowing section below
    (1.00, 2.20, (look(5.6, -2.9, 2.55, -0.55, 0.15, 0.78, 46), look(4.5, -2.2, 2.15, -0.6, 0.2, 0.82, 46)), True),     # 1 the cut: the glowing packed interior
    (2.20, 3.40, (look(2.0, -1.35, 1.30, -0.75, 0.45, 0.82, 50), look(1.6, -1.0, 1.22, -0.75, 0.45, 0.84, 50)), True),  # 2 closer: wrapped up with a mug
    (3.40, 5.30, (look(1.2, -3.6, 0.75, -1.0, -0.5, 0.25, 50), look(2.0, -3.7, 0.80, 0.0, -1.3, 0.25, 50)), False),     # 3 rewind: powder, stomping (low, at the feet)
    (5.30, 7.40, (look(3.0, -3.9, 2.5, 0.9, -0.5, 0.0, 54), look(4.6, -2.9, 2.3, 2.7, 0.0, 0.0, 54)), False),          # 4 high: the pad flattens, bricks
    (7.40, 8.60, (look(4.35, -2.75, 1.55, 3.25, 0.05, 0.25, 46), look(4.10, -2.45, 1.40, 3.25, 0.05, 0.25, 46)), False),  # 5 sawing
    (8.60, 9.90, (look(3.25, -2.45, 0.35, 2.45, 0.15, 0.75, 54), look(2.95, -2.35, 0.38, 2.10, 0.20, 0.70, 54)), False),  # 6 the block lifts and lands
    (9.90, 11.80, (look(3.4, -2.2, 2.7, 0.0, 0.0, 0.45, 50), look(1.1, -3.7, 2.8, 0.0, 0.0, 0.55, 50)), False),         # 7 the spiral rises (orbit)
    (11.80, 13.80, (look(3.7, 1.15, 1.10, 0.0, 0.95, 0.85, 50), look(3.3, 0.95, 1.20, 0.0, 0.95, 0.90, 50)), True),       # 8 section: each row leans in
    (13.80, 15.85, (look(3.3, -0.9, 1.75, 0.0, -0.55, 1.45, 50), look(2.9, -0.7, 1.95, 0.0, -0.45, 1.60, 50)), True),        # 9 ... until they meet at the top
    (15.85, 17.55, (look(2.3, -1.0, 0.55, -0.15, 0.0, 1.70, 58), look(2.0, -0.8, 0.65, -0.15, 0.0, 1.80, 58)), True),   # 10 the key block, pushed up from inside (low, looking up)
    (17.55, 19.55, (look(0.65, -0.85, 2.50, 0.0, 0.0, 2.02, 58), look(3.4, -3.9, 3.3, 0.0, 0.0, 1.0, 50)), False),       # 11 it drops in; the shimmer
    (19.55, 21.60, (look(3.9, -5.9, 1.55, -0.2, -1.8, -0.35, 50), look(3.5, -5.3, 1.35, -0.2, -1.7, -0.35, 50)), True),  # 12 the tunnel digs in: tunnel, pit, platform in one 3/4
    (21.60, 23.75, (look(3.1, -4.9, 0.55, -0.2, -2.2, -0.50, 52), look(2.7, -4.3, 0.45, -0.2, -2.0, -0.45, 52)), True),  # 13 cold air slides down and pools
    (23.75, 25.45, (look(4.1, -1.0, 1.65, -0.6, 0.4, 0.45, 48), look(3.5, -0.7, 2.00, -0.6, 0.4, 0.60, 48)), True),     # 14 the platform rises, warm air
    (25.45, 27.30, (look(1.7, -1.0, 2.15, -0.7, 0.5, 0.45, 54), look(1.35, -0.6, 2.28, -0.7, 0.6, 0.45, 54)), True),    # 15 blankets and the rug
    (27.30, 29.25, (look(1.75, -0.75, 1.30, -0.15, 0.05, 1.72, 52), look(1.45, -0.55, 1.38, -0.15, 0.05, 1.78, 52)), True),  # 16 the vent
    (29.25, 31.60, (look(0.45, 1.20, 1.50, -0.95, 0.82, 0.62, 48), look(0.25, 1.12, 1.45, -0.95, 0.82, 0.62, 48)), True),  # 17 the lamp, big
    (31.60, 32.30, (look(0.40, -0.30, 1.28, -1.30, -0.62, 1.12, 44), look(0.28, -0.36, 1.25, -1.30, -0.62, 1.12, 44)), True),  # 18 shelf A
    (32.30, 32.95, (look(1.10, 0.35, 1.55, -0.86, 1.08, 1.12, 42), look(0.95, 0.45, 1.50, -0.86, 1.08, 1.12, 42)), True),    # 19 shelf B
    (32.95, 33.60, (look(0.15, -0.95, 0.75, -1.08, -1.20, 0.62, 48), look(0.00, -0.98, 0.72, -1.08, -1.20, 0.62, 48)), True),  # 20 niche C: food
    (33.60, 34.30, (look(0.95, -0.55, 1.55, -0.70, 0.90, 0.50, 50), look(0.75, -0.40, 1.48, -0.70, 0.90, 0.50, 50)), True),    # 21 duffel, basket
    (34.30, 35.33, (look(1.35, -2.25, 0.62, -0.30, -1.05, -0.45, 50), look(1.12, -1.95, 0.52, -0.30, -1.05, -0.45, 50)), True),  # 22 the pit: stove, boots
    (35.33, 37.45, (look(3.6, 3.0, 1.75, -0.5, 0.1, 0.80, 48), look(3.1, 2.5, 1.65, -0.5, 0.1, 0.80, 48)), True),       # 23 payoff: gust outside, warm inside (from the north-east)
    (37.45, 39.45, (look(1.55, -0.75, 1.75, -0.8, 0.45, 0.85, 46), look(1.75, -0.30, 1.70, -0.8, 0.45, 0.85, 46)), True),   # 24 inside, warm, with the lantern
    (39.45, DUR, (look(5.0, -4.4, 2.9, -0.4, 0.1, 0.55, 46), look(5.9, -2.2, 3.0, -0.4, 0.1, 0.55, 46)), True),         # 25 final wide
]
PAN = 10.0
TRAVEL = 1.45                                     # each glide covers this much more ground than its two poses
SHAKES = []


def _pose(a, b, s):
    c = lerp_cam(a, b, s, lift=0.0)
    c['vfov'] = a['vf'] + (b['vf'] - a['vf']) * s
    return c


def shake(c, t):
    for t0, amp in SHAKES:
        tau = t - t0
        if 0 < tau < 0.45:
            k = amp * math.exp(-tau / 0.09)
            p = np.array(c['pos']) + 0.02 * k * np.array([math.sin(2 * PI * 17 * tau), 0.4 * math.cos(2 * PI * 13 * tau),
                                                           math.sin(2 * PI * 23 * tau + 0.6)])
            c = dict(c); c['pos'] = tuple(p); c['pitch'] = c['pitch'] + 0.6 * k * math.sin(2 * PI * 19 * tau)
    return c


def pan_of(i):
    if i in (0, 7, 11, len(ST) - 1):
        return 0.0
    return PAN * (1 if i % 2 else -1)


def shot_of(t):
    if REST:
        return min(len(ST) - 1, int(t))
    for i, (t0, t1, _, _) in enumerate(ST):
        if t < t1:
            return i
    return len(ST) - 1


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
                s = 0.5 * (1 - math.cos(PI * u))            # eases out of a still, sharp first frame
            elif i == len(ST) - 1:
                s = 0.6 * u + 0.4 * math.sin(PI * u / 2)
            elif i == 11:
                s = 0.15 * u + 0.85 * smooth(c01((u - 0.12) / 0.88))
            else:
                s = 0.55 * u + 0.45 * (1 - (1 - u) ** 3)
            tr = 1.0 if i in (0, 11) else TRAVEL
            c = _pose(a, b, 0.5 + (s - 0.5) * tr)
            c['vfov'] = a['vf']
            c['yaw'] += pan_of(i) * (s - 0.5)
            return shake(c, t)
    return _pose(*ST[-1][2], 1.0)


def cut_on(t):
    return ST[shot_of(t)][3]


# ------------------------------------------------------------------------------------------- lights (fixed slots)
LSKY = (2.4, 2.6, 3.0)
LSUN = (26000.0, 25000.0, 23000.0)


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


def lamp_level(t):
    if finished(t):
        return 1.0
    return smooth(c01((t - LAMP) / 0.35))


def lights(mats4, vis):
    t = tl_t(mats4)
    pv = 0.0 if BLENDER_RUN else 1.0
    cut = 1.0 if (REST or cut_on(t)) else 0.0
    lm = lamp_level(t)
    Ls = []
    Ls.append(rect_light((-800.0, -800.0, 390.0), (0.0, 1600.0, 0.0), (1600.0, 0.0, 0.0), kk(LSKY, pv), always=1))     # 0 sky
    sc = -SUN_DIR * 80.0
    Ls.append(spot_rect(tuple(sc), tuple(SUN_DIR), 1.6, kk(LSUN, pv), 0.0))                                      # 1 sun
    W = (1.9, 1.9, 1.95)
    Ls.append(facing((1.4, 0.1, 1.15), (-1, 0, -0.15), 1.8, 1.6, kk(W, 2.2 * cut)))                              # 2 interior fill from the cut
    Ls.append(facing((-0.5, 0.2, 1.78), (0, 0, -1), 1.2, 1.2, kk(W, 1.6 * cut)))                                 # 3 from the top, inside
    Ls.append(sphere_light((-1.02, 0.92, Z_PL + 0.31), 0.03, kk((40.0, 38.0, 34.0), lm * cut)))                  # 4 the lantern (warm white)
    Ls.append(facing((0.7, -1.9, 0.35), (-1, 0.2, -0.7), 2.8, 1.3, kk(W, 2.2 * cut)))                            # 5 the trench and pit in section
    Ls.append(facing((-0.2, 0.7, 1.2), (-0.3, 0.2, -1), 1.0, 0.8, kk((2.0, 2.0, 2.05), lm * cut)))                # 6 lantern bounce (soft warm)
    return Ls


BLENDER = dict(
    exposure=-0.75,
    persistent=False,
    look='AgX - Medium High Contrast',
    separate=[],
    glass=[],
    translucent={},
    fill_lights=[2, 3, 4, 5, 6],
    bake_px={},
    shutter=0.25,
    geo_bevel=0.004,
    geo_bevel_skip=('gnd', 'dig', 'xedge', 'coldtint', 'stackP', 'booksP', 'foodC', 'bowlA', 'clothA', 'base', 'pw', 'quarry', 'qgrid', 'qhole', 'pine', 'fpine', 'mtn', 'flk', 'puf', 'cld', 'wrm', 'fp',
                    'man', 'skybox', '_t', 'b', 'key', 'tr', 'pl', 'lg', 'saw', 'pole', 'hmug', 'wrap', 'niche', 'flask', 'mug',
                    'jar', 'can', 'books', 'gloves', 'hat', 'duffel', 'basket', 'stove', 'kettle', 'boots', 'lan', 'sbag',
                    'pillow', 'rug'),
    transparent_bounces=24,
    sun=dict(strength=4.0, color=(1.0, 0.975, 0.95), dir=tuple(SUN_DIR), angle=1.2),
)


# ------------------------------------------------------------------------------------------- motion helpers
def land_z(t, t1, dur, h, bounce=0.04):
    if t < t1:
        u = c01((t - (t1 - dur)) / dur)
        return h * (1 - u * u)
    tau = t - t1
    return bounce * h * math.exp(-tau / 0.06) * abs(math.sin(PI * tau / 0.11))


def settle_s(t, t1, amp=0.03):
    tau = t - t1
    if tau < 0:
        return 1.0
    return 1 + amp * math.exp(-tau / 0.07) * math.sin(2 * PI * tau / 0.15)


def billboard(t, c, g, squash=1.0):
    cp = np.array(camera(t)['pos'])
    d = cp - c; d /= np.linalg.norm(d) + 1e-9
    yaw = math.atan2(d[0], -d[1])
    pitch = math.atan2(d[2], math.hypot(d[0], d[1]))
    return T(*c) @ R('z', yaw) @ R('x', pitch) @ S(g, g, g * squash)


def ramp(t, a, b):
    return smooth(c01((t - a) / (b - a)))


def arrive(t, t1, off, dur=0.30):
    """A piece arriving from off (a vector) and landing at t1: an eased path with a crisp stop and a small settle."""
    if t >= t1:
        tau = t - t1
        return T(0, 0, -0.012 * math.exp(-tau / 0.05) * math.sin(PI * min(1.0, tau / 0.10)))
    u = c01((t - (t1 - dur)) / dur)
    e = u * u * (1.6 - 0.6 * u)                   # accelerating into the landing
    v = np.array(off) * (1 - e)
    return T(*v)


# ------------------------------------------------------------------------------------------- the person
def idle(t, turn=0.0):
    w = math.sin(2 * PI * 0.35 * t)
    q = dict(fg.POSES['stand'])
    q.update(sh_l=6, sh_r=8, sh_l_out=7, sh_r_out=7, elbow_l=16, elbow_r=18, spine=3 + 1.0 * w, neck=4, neck_turn=turn + 4 * w)
    q['hip_l'] = 3; q['knee_l'] = 5
    return q


def saw_pose(t):
    """Kneeling on the right knee, bent over the quarry, both hands on the saw's grip; a stroke every 0.37 s."""
    ph_ = (t - SAW[0]) / 0.37
    s = math.sin(2 * PI * ph_) if SAW[0] <= t <= SAW[1] else 0.0
    q = dict(fg.POSES['stand'])
    q.update(hip_l=100, knee_l=118, ankle_l=22, hip_r=92, knee_r=122, ankle_r=26, hip_l_out=12, hip_r_out=12, spine=30 + 3 * s, neck=14,
             sh_l=58 + 10 * s, sh_r=58 + 10 * s, sh_l_out=-14, sh_r_out=-14, elbow_l=34 - 14 * s, elbow_r=34 - 14 * s)
    return q


def lift_pose(t):
    """Both hands on the key block: from the chest, up overhead and through the hole."""
    u1 = smooth(c01((t - KEY_T[0] - 0.10) / 0.70))
    u2 = smooth(c01((t - KEY_T[0] - 0.85) / 0.45))
    q = dict(fg.POSES['stand'])
    sh = 70 + 80 * u1 + 18 * u2
    el = 95 - 45 * u1 - 38 * u2
    q.update(sh_l=sh, sh_r=sh, sh_l_out=12 - 4 * u1, sh_r_out=12 - 4 * u1, elbow_l=el, elbow_r=el, spine=4 - 10 * u1, neck=-8 - 24 * u1,
             ankle_l=-10 * u2, ankle_r=-10 * u2, hip_l=4, hip_r=-2)
    return q


def sit_mug(t):
    """Sitting cross-knees on the platform, wrapped up, both hands round the mug; a slow sip."""
    w = math.sin(2 * PI * 0.22 * t)
    q = dict(fg.POSES['sit_knees'])
    q.update(sh_l=48 + 3 * w, sh_r=50 + 3 * w, sh_l_out=-6, sh_r_out=-6, elbow_l=88 + 4 * w, elbow_r=90 + 4 * w, spine=10, neck=10 - 3 * w,
             neck_turn=14 + 3 * w)
    return q


def poke_pose(t):
    """Seated, both hands on the ski pole, raised toward the roof; a push up at the poke."""
    a, b, c = POLE_T
    u = smooth(c01((t - a) / (b - a))) * (1 - smooth(c01((t - c) / 0.4)))
    q = dict(fg.POSES['sit_knees'])
    q.update(sh_l=52, sh_r=70 + 80 * u, sh_l_out=6, sh_r_out=-4, elbow_l=46, elbow_r=70 - 50 * u, spine=10 - 6 * u,
             neck=10 - 30 * u, neck_turn=10)
    return q


def build_pose(t):
    """Facing the block that is landing now, reaching both hands toward it as it sets (elbows bent, never straight)."""
    lands = _LANDS
    i = int(np.searchsorted(lands, t))
    j = min(max(i, 1), NB - 1)
    th = block_centre(j)[1]
    th_prev = block_centre(max(1, j - 1))[1]
    t0 = lands[j - 1] if j >= 1 else lands[0]
    u = smooth(c01((t - t0) / max(0.05, lands[j] - t0))) if j < NB else 1.0
    tht = th_prev + (th - th_prev) * u
    yaw = math.degrees(math.atan2(math.cos(tht), math.sin(tht)))
    g = max([math.exp(-((t - tl_) / 0.16) ** 2) for tl_ in lands[max(0, i - 2):i + 2]] + [0.0])
    q = dict(fg.POSES['stand'])
    q.update(sh_l=16 + 34 * g, sh_r=20 + 34 * g, sh_l_out=12, sh_r_out=12, elbow_l=38 + 42 * g, elbow_r=36 + 42 * g, spine=4 + 12 * g,
             neck=2 + 4 * g, hip_l=4, knee_l=6 + 6 * g, knee_r=4 * g)
    return q, yaw


_LANDS = None


SEAT_AT = (-0.78, 0.30, 70.0)                    # on the platform, facing east-south-east (3/4 to the cut cameras)
SEAT_Z = Z_PL + 0.045 + 0.016
STAND_IN = (-0.30, 0.02, 24.0)                    # inside the ring, under the key hole
SAW_AT = (3.58, 0.02, 270.0)


def man_state(t):
    """(pose, M, visible) of the man."""
    w = MAN
    if finished(t):
        q = sit_mug(t)
        return q, w.root(q, SEAT_AT, seat=SEAT_Z), True
    if t < WALK_END:                                             # stomping the powder flat, then over to the quarry
        pf, af = _walk('stomp', STOMP)
        q = dict(pf(t))
        if t < PACK[1]:
            for k_, f_ in (('knee_l', 1.3), ('knee_r', 1.3), ('hip_l', 1.25), ('hip_r', 1.25)):
                q[k_] = q.get(k_, 0.0) * f_
            q['neck'] = 16; q['spine'] = 7
        return q, w.root(q, af(t), floor=0.0), True
    if t < SAW[0]:                                              # kneels down at the quarry
        u = smooth(c01((t - WALK_END) / (SAW[0] - 0.05 - WALK_END)))
        q = fg.lerp_pose(idle(t), saw_pose(SAW[0]), u)
        return q, w.root(q, SAW_AT, floor=0.0), True
    if t < ST[7][0]:
        q = saw_pose(t)
        if t > SAW[1]:
            q = fg.lerp_pose(q, dict(q, spine=20, neck=-10, sh_l=30, sh_r=30, elbow_l=40, elbow_r=40), smooth(c01((t - SAW[1]) / 0.4)))
        return q, w.root(q, SAW_AT, floor=0.0), True
    if t < KEY_T[0]:                                           # inside the ring, turning to guide each block as it lands
        q, yaw = build_pose(t)
        return q, w.root(q, (STAND_IN[0], STAND_IN[1], yaw), floor=0.0), True
    if t < KEY_T[2] + 0.35:                                    # the key block
        q = lift_pose(t)
        if t > KEY_T[1]:
            q = fg.lerp_pose(q, idle(t, 20), smooth(c01((t - KEY_T[1]) / 0.28)))
        return q, w.root(q, STAND_IN, floor=0.0), True
    if t < POLE_T[0] - 0.3:
        return 'stand', w.root('stand', STAND_IN, floor=0.0), False
    if t < POLE_T[2] + 0.5:                                    # seated, poking the vent with a ski pole
        q = poke_pose(t)
        return q, w.root(q, SEAT_AT, seat=SEAT_Z), True
    q = sit_mug(t)
    return q, w.root(q, SEAT_AT, seat=SEAT_Z), True


_WALKS = {}


def _walk(key, keys):
    if key not in _WALKS:
        _WALKS[key] = fg.walk(keys, MAN, ease=lin)
    return _WALKS[key]


_MS = {}


def man_fk(t):
    if t not in _MS:
        if len(_MS) > 96:
            _MS.clear()
        q, M, vis = man_state(t)
        _MS[t] = (q, M, vis, MAN.fk(q, M))
    return _MS[t]


def hand(Ms, side):
    p = MAN.p
    hw, hd, hl = p['hand']
    return (Ms[f'farm_{side}'] @ np.array([0, 0.004, -p['fore'] - hl * 0.92, 1.0]))[:3]


def elbow(Ms, side):
    return Ms[f'farm_{side}'][:3, 3]


def frame_from(x_axis, z_axis, origin):
    z = np.array(z_axis, float); z /= np.linalg.norm(z) + 1e-12
    x = np.array(x_axis, float); x = x - z * (x @ z); x /= np.linalg.norm(x) + 1e-12
    y = np.cross(z, x)
    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, y, z, origin
    return M


def people(tl):
    MAN.animate(tl, pose=lambda t: man_fk(t)[0], M=lambda t: man_fk(t)[1], visible=lambda t: man_fk(t)[2])

    def saw_fn(t):
        if not (BRICKS - 0.1 < t < LIFT[1] + 0.2) or finished(t):
            return I4, False
        _, _, vis, Ms = man_fk(t)
        hl_, hr_ = hand(Ms, 'l'), hand(Ms, 'r')
        mid = 0.5 * (hl_ + hr_)
        fa = (hl_ - elbow(Ms, 'l')) + (hr_ - elbow(Ms, 'r'))
        fa[2] = 0.0
        fa = fa / (np.linalg.norm(fa) + 1e-9) + np.array([0, 0, -0.55])     # forward and down, the tip biting into the snow
        blade_dir = fa / (np.linalg.norm(fa) + 1e-9)
        return frame_from(hr_ - hl_, -blade_dir, mid), vis and t < SAW[1] + 0.25
    tl.custom('saw', saw_fn)

    def pole_fn(t):
        if not (POLE_T[0] - 0.3 <= t < POLE_T[2] + 0.5) or finished(t):
            return I4, False
        _, _, vis, Ms = man_fk(t)
        mid = hand(Ms, 'r')
        tip = np.array([0.0, 0.0, 2.2])
        d = tip - mid
        return frame_from(np.cross(d, [0, 0, 1.0]) + np.array([1e-3, 0, 0]), d, mid), vis
    tl.custom('pole', pole_fn)

    def mug_fn(t):
        q, M, vis, Ms = man_fk(t)
        if not vis or not (finished(t) or t >= POLE_T[2] + 0.5):
            return I4, False
        mid = 0.5 * (hand(Ms, 'l') + hand(Ms, 'r'))
        yaw = math.radians(SEAT_AT[2])
        fwd = np.array([math.sin(yaw), math.cos(yaw), 0.0])
        return T(*(mid + fwd * 0.045 + np.array([0, 0, 0.02]))) @ R('z', -yaw + PI / 2), True
    tl.custom('hmug', mug_fn)

    def wrap_fn(t):
        q, M, vis, Ms = man_fk(t)
        if not vis or not (finished(t) or t >= POLE_T[0] - 0.3):
            return I4, False
        return Ms['torso'], True
    tl.custom('wrap', wrap_fn)


def keyh_pos(t):
    """The hand-held key block: its offset from its seat (it is built seated at the apex)."""
    _, _, vis, Ms = man_fk(t)
    mid = 0.5 * (hand(Ms, 'l') + hand(Ms, 'r'))
    seat = np.array([0.0, 0.0, prof(S_END, -TH / 2)[1]])          # the key block's underside at the apex
    return mid + np.array([0, 0, 0.03]) - seat


def key_fn_state(t):
    """(M, which) for the key block: which = 'none', 'held', 'seat'."""
    if finished(t):
        return T(0, 0, land_z(t, HOOK_LAND, 0.22, 0.50, 0.02)) if t < HOOK_LAND + 0.3 and not REST else I4, 'seat'
    if t < KEY_T[0] - 0.05:
        return I4, 'none'
    if t < KEY_T[1]:
        return T(*keyh_pos(t)), 'held'
    if t < KEY_T[2]:                                  # released above the hole: rises a touch, then settles in
        p1 = keyh_pos(KEY_T[1])
        u = c01((t - KEY_T[1]) / (KEY_T[2] - KEY_T[1]))
        up = np.array([0, 0, 0.30]) * math.sin(PI * min(1.0, u * 1.25))
        p = p1 * (1 - smooth(u)) + up * (1 - u)
        return T(*p), 'held'
    tau = t - KEY_T[2]
    return T(0, 0, -0.01 * math.exp(-tau / 0.05) * math.sin(PI * min(1.0, tau / 0.1))), 'seat'


# ------------------------------------------------------------------------------------------- music
def music_cfg():
    M = dict(drop_at=0, chords=[[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62]],
             roots=[45, 41, 43, 40], pluck_bars=[0, 1], riser=False)
    M.update(pluck_bars='all', mute=[[PAYOFF - 0.25, PAYOFF]])
    return dict(bpm=BPM, MUSIC=M)


# ------------------------------------------------------------------------------------------- timeline
PUFF_EVENTS = []                                  # (t0, centre, drift, size, count, life)


def timeline():
    tl = Timeline(rk, FPS)
    tl.custom('_t', lambda t: (T(t, 0, 0), False))
    ev = tl.ev

    def evd(t, name, strength, kind, **kw):
        ev(t, name, strength, kind)
        tl.events[-1].update(kw)

    # ================= ground, dig, pad, quarry
    def dstage(t):
        if finished(t):
            return 3
        return sum(1 for d in DIG_T if t >= d)
    tl.custom('gnd', lambda t: (I4, not cut_on(t)))
    tl.custom('gndc', lambda t: (I4, cut_on(t)))
    for s in range(4):
        tl.custom(f'dig{s}', lambda t, s=s: (I4, dstage(t) == s and not cut_on(t)))
        tl.custom(f'digc{s}', lambda t, s=s: (I4, dstage(t) == s and cut_on(t)))
        tl.custom(f'xedge{s}', lambda t, s=s: (I4, dstage(t) == s and cut_on(t)))
    tl.custom('coldtint', lambda t: (I4, cut_on(t) and (finished(t) or t >= COLD_T[0] + 0.3)))
    for i, td in enumerate(DIG_T):
        evd(td, f'dig{i}', 0.55, 'thud')
        PUFF_EVENTS.append((td, (-0.1, -0.9 - 0.9 * i, 0.15), (0.2, -0.3, 0.5), 0.35, 3, 0.7))

    def pack_stage(t):
        if t < PACK[0]:
            return 0
        return min(N_PK - 2, int((t - PACK[0]) / (PACK[1] - PACK[0]) * (N_PK - 1)))
    for k in range(N_PK):
        if k < N_PK - 1:
            tl.custom(f'pw{k}', lambda t, k=k: (I4, (not finished(t)) and t < PACK_END and pack_stage(t) == k and not cut_on(t)))
        else:
            tl.custom(f'pw{k}', lambda t: (I4, (not cut_on(t)) and (finished(t) or t >= PACK_END) and (finished(t) or t < DIG_T[0])))
    evd(PACK_END, 'pack_swish', 0.6, 'swish')
    tl.custom('quarry', lambda t: (I4, (not cut_on(t)) and (finished(t) or t >= PACK_END)))
    tl.custom('qgrid', lambda t: (I4, (not cut_on(t)) and (finished(t) or t >= BRICKS)))
    tl.custom('qhole', lambda t: (I4, (not cut_on(t)) and (finished(t) or t >= LIFT[0] + 0.1)))
    evd(BRICKS, 'bricks', 0.55, 'pop', f0=480)
    evd(BRICKS + 0.06, 'bricks2', 0.35, 'tink')

    # ================= the blocks
    for j in range(NB):
        t1 = block_land(j)
        c, th = block_centre(j)
        outward = np.array([math.cos(th), math.sin(th), 0.0])
        kind = block_kind(j)

        if j == 0:
            qc = np.array([0.5 * (QHOLE[0][0] + QHOLE[0][1]), 0.0, 0.0])
            lo, hi = band(th)
            hgt = P3(th, hi, 0)[2] - P3(th, lo, 0)[2]
            q_off = np.array([qc[0] - c[0], qc[1] - c[1], -hgt * 0.98 - (c[2] - 0.5 * hgt) + 0.0])

            def bfn(t, q_off=q_off, t1=t1):
                if finished(t) or t >= t1:
                    return arrive(t, t1, (0, 0, 0)), True
                if t < LIFT[0]:
                    return T(*q_off), t >= BRICKS
                u = c01((t - LIFT[0]) / (t1 - LIFT[0]))
                up = smooth(c01(u / 0.35))
                e = smooth(c01((u - 0.25) / 0.75))
                p = q_off * (1 - e) + np.array([0, 0, 0.75 * up * (1 - e) + 0.45 * math.sin(PI * e)]) + np.array([0, 0, -q_off[2]]) * up * (1 - e)
                return T(*p), True
        else:
            off = outward * 0.75 + np.array([0, 0, 0.55])

            def bfn(t, off=off, t1=t1):
                if finished(t):
                    return I4, True
                if t < t1 - 0.30:
                    return I4, False
                return arrive(t, t1, off, 0.30), True
        tl.custom(f'b{j}', lambda t, bfn=bfn, kind=kind: (bfn(t)[0], bfn(t)[1] and (kind == 'kept' or not cut_on(t))))
        if kind == 'split':
            tl.custom(f'bc{j}', lambda t, bfn=bfn: (bfn(t)[0], bfn(t)[1] and cut_on(t)))
        if j == 0:
            evd(t1, 'b0_thud', 0.85, 'thud')
        elif j < 14 or j % 2 == 0:
            f0 = 58 + 40 * (1 - j / NB)
            evd(t1, f'b{j}_thud', 0.35 + 0.25 * j / NB, 'thud', f0=f0)
            if j % 3 == 0:
                evd(t1 + 0.01, f'b{j}_pop', 0.3, 'pop', f0=260 + 6 * j)
    for i, (nm, j) in enumerate(GUIDES):
        t1 = block_land(j)
        tl.custom(nm, lambda t, t1=t1: (I4, cut_on(t) and (not finished(t)) and t >= t1 + 0.08 and t < KEY_T[0]))
        evd(t1 + 0.08, f'{nm}_tink', 0.35, 'tink')
    # the key block
    def kf(t):
        return key_fn_state(t)
    vent = lambda t: finished(t) or t >= VENT
    tl.custom('keyh', lambda t: (kf(t)[0], kf(t)[1] == 'held'))
    tl.custom('key', lambda t: (kf(t)[0], kf(t)[1] == 'seat' and not cut_on(t) and not vent(t)))
    tl.custom('keyc', lambda t: (kf(t)[0], kf(t)[1] == 'seat' and cut_on(t) and not vent(t)))
    tl.custom('keyv', lambda t: (kf(t)[0], kf(t)[1] == 'seat' and not cut_on(t) and vent(t)))
    tl.custom('keyvc', lambda t: (kf(t)[0], kf(t)[1] == 'seat' and cut_on(t) and vent(t)))
    evd(KEY_T[2], 'key_clunk', 0.8, 'clunk')
    evd(KEY_T[2] + 0.02, 'key_thud', 0.6, 'thud')
    PUFF_EVENTS.append((KEY_T[2], (0.0, 0.0, 2.15), (0.0, 0.0, 0.25), 0.30, 5, 0.7))
    evd(SHIM[0], 'shim_hit', 0.85, 'hit')
    evd(SHIM[0] + 0.05, 'shim_chime', 0.45, 'chime2')
    PUFF_EVENTS.append((HOOK_LAND, (0.0, 0.0, 2.15), (0.0, 0.0, 0.25), 0.36, 6, 0.8))
    # the tunnel roof and the platform
    for i in range(len(TR_Y) - 1):
        off = np.array([0.0, 0.0, 0.55])
        t1 = TR_T[i]
        fn = lambda t, t1=t1, off=off: (I4 if finished(t) else arrive(t, t1, off, 0.26), finished(t) or t >= t1 - 0.26)
        tl.custom(f'tr{i}', lambda t, fn=fn: (fn(t)[0], fn(t)[1] and not cut_on(t)))
        tl.custom(f'trc{i}', lambda t, fn=fn: (fn(t)[0], fn(t)[1] and cut_on(t)))
        evd(t1, f'tr{i}_thud', 0.45, 'thud', f0=78 + 6 * i)
        evd(t1 + 0.01, f'tr{i}_pop', 0.35, 'pop', f0=340 + 40 * i)
    for i, nm in enumerate(('plA', 'plB', 'plC')):
        t1 = PL_T[i]
        fn = lambda t, t1=t1: (I4 if finished(t) else arrive(t, t1, (0, 0, 0.7), 0.28), finished(t) or t >= t1 - 0.28)
        if nm == 'plB':
            tl.custom('plB', lambda t, fn=fn: (fn(t)[0], fn(t)[1] and not cut_on(t)))
            tl.custom('plBc', lambda t, fn=fn, t1=t1: (fn(t)[0], fn(t)[1] and cut_on(t) and not (finished(t) or t >= t1 + 0.25)))
            tl.custom('plABc', lambda t, t1=t1: (I4, cut_on(t) and (finished(t) or t >= t1 + 0.25)))
        elif nm == 'plC':
            tl.custom('plC', lambda t, fn=fn: (fn(t)[0], fn(t)[1] and not cut_on(t)))
        else:
            tl.custom(nm, lambda t, fn=fn: (fn(t)[0], fn(t)[1] and not (cut_on(t) and (finished(t) or t >= PL_T[1] + 0.25))))
        evd(t1, f'{nm}_thud', 0.7, 'thud')
        PUFF_EVENTS.append((t1, (-0.9 + 0.6 * i, -0.45, Z_PL), (0.0, -0.3, 0.3), 0.3, 2, 0.6))

    # ================= storage, blankets, lantern, rug
    for nm, tp, kind, f0 in STORE:
        lo, hi = rk.bounds(nm)
        cb = (0.5 * (lo[0] + hi[0]), 0.5 * (lo[1] + hi[1]), lo[2])

        def pop(t, tp=tp, cb=cb, kind=kind):
            if finished(t):
                return I4, True
            if t < tp - (0.22 if kind in ('thud', 'niche') else 0.0):
                return I4, False
            if kind in ('thud', 'niche'):
                return arrive(t, tp, (0.0, 0.0, 0.45) if kind == 'thud' else (0.25, 0.0, 0.0), 0.22), True
            tau = t - tp
            s = 0.5 + 0.5 * eob(c01(tau / 0.16), 1.6) if tau < 0.16 else settle_s(t, tp + 0.16, 0.025)
            return about(cb, S(s, s, s)), True
        tl.custom(nm, pop)
        if kind in ('thud', 'niche'):
            evd(tp, f'{nm}_thud', 0.55, 'thud')
        elif kind == 'books':
            evd(tp, f'{nm}_riffle', 0.5, 'riffle')
        elif kind in ('clank', 'clink'):
            evd(tp, f'{nm}_{kind}', 0.5, kind)
        else:
            evd(tp, f'{nm}_pop', 0.45, 'pop', f0=f0)
    for nm, tp in BLANKETS:
        fn = lambda t, tp=tp: (I4 if finished(t) else arrive(t, tp, (0.0, -0.1, 0.5), 0.26) @ about((-0.6, 0.8, Z_PL), R('x', 0.25 * c01((tp - t) / 0.26))),
                               finished(t) or t >= tp - 0.26)
        tl.custom(nm, fn)
        evd(tp, f'{nm}_swish', 0.5, 'swish')
    fnr = lambda t: (I4 if finished(t) else arrive(t, T_RUG, (0.0, 0.0, 0.45), 0.26), finished(t) or t >= T_RUG - 0.26)
    tl.custom('rug', fnr)
    evd(T_RUG, 'rug_swish', 0.55, 'swish')
    t_lan = LAMP - 0.55
    for nm in ('lanblock', 'lantern'):
        tl.custom(nm, lambda t: (I4 if finished(t) else arrive(t, t_lan, (0, 0, 0.35), 0.22), finished(t) or t >= t_lan - 0.22))
    tl.custom('langlow', lambda t: (I4, finished(t) or t >= LAMP))
    evd(t_lan, 'lan_thud', 0.45, 'thud')
    evd(LAMP - 0.04, 'lamp_click', 0.6, 'click')
    evd(LAMP + 0.22, 'lamp_ding', 0.6, 'ding', note=84)

    # ================= particles: cold air pools in the trench, warm air gathers over the platform, vent wisps
    rg = np.random.default_rng(21)
    cold_end = np.stack([rg.uniform(-0.38, -0.06, N_COLD), rg.uniform(-4.25, -1.0, N_COLD), rg.uniform(-0.80, -0.50, N_COLD)], 1)
    for k in range(N_COLD):
        if cold_end[k, 1] > Y_STEP:
            cold_end[k, 2] = rg.uniform(-0.48, -0.30)
    cold_start = np.stack([rg.uniform(-0.38, -0.06, N_COLD), rg.uniform(-5.6, -4.8, N_COLD), rg.uniform(0.15, 0.6, N_COLD)], 1)
    cold_t = rg.uniform(0, 0.8, N_COLD)
    cph = rg.uniform(0, 2 * PI, N_COLD)

    def cold_fn(k):
        def f(t):
            if not cut_on(t) and not REST:
                return I4, False
            if not finished(t) and t < COLD_T[0] + cold_t[k]:
                return I4, False
            if finished(t) or t > COLD_T[1] + 0.5:
                u = 1.0
            else:
                u = c01((t - COLD_T[0] - cold_t[k]) / (COLD_T[1] - COLD_T[0] - 0.6))
            e = smooth(u)
            p = cold_start[k] * (1 - e) + cold_end[k] * e
            p = p + np.array([0, 0, 0.35 * math.sin(PI * e) * (1 - e)]) + 0.025 * np.array([0, math.sin(1.3 * t + cph[k]), math.cos(1.1 * t + cph[k])])
            g = 0.075 * (0.6 + 0.4 * smooth(c01(u * 4)))
            return (billboard(t, p, g) if BLENDER_RUN else T(*p)), True
        return f
    for k in range(N_COLD):
        tl.custom(f'cld{k}', cold_fn(k))
    evd(COLD_T[0] + 0.1, 'cold_whoosh', 0.45, 'tr_wind', dur=1.3)
    evd(COLD_T[0] + 0.3, 'cold_swish', 0.35, 'swish')

    warm_end = np.stack([rg.uniform(-1.20, -0.35, N_WARM), rg.uniform(0.35, 1.30, N_WARM), rg.uniform(1.50, 1.82, N_WARM)], 1)
    for k in range(N_WARM):                         # keep clear of the person's head
        d = warm_end[k, :2] - np.array(SEAT_AT[:2])
        if np.linalg.norm(d) < 0.5:
            warm_end[k, :2] = np.array(SEAT_AT[:2]) + d / (np.linalg.norm(d) + 1e-6) * 0.5
    for k in range(N_WARM):
        rr = math.hypot(warm_end[k, 0], warm_end[k, 1])
        lim = r_in(warm_end[k, 2]) - 0.15
        if rr > lim:
            warm_end[k, :2] *= lim / rr
    warm_start = warm_end * np.array([1, 1, 0]) + np.array([0, 0, Z_PL + 0.15])
    warm_t = rg.uniform(0, 0.45, N_WARM)
    wph = rg.uniform(0, 2 * PI, N_WARM)
    vent_k = set()

    def warm_fn(k):
        def f(t):
            if REST or finished(t) or not (WARM_T[0] <= t < POLE_T[2] + 0.9) or not cut_on(t):
                return I4, False
            if not finished(t) and t < WARM_T[0] + warm_t[k]:
                return I4, False
            u = 1.0 if finished(t) else c01((t - WARM_T[0] - warm_t[k]) / (WARM_T[1] - WARM_T[0]))
            e = smooth(u)
            p = warm_start[k] * (1 - e) + warm_end[k] * e + 0.04 * np.array([math.sin(0.9 * t + wph[k]), math.cos(0.7 * t + wph[k]), math.sin(1.2 * t + wph[k])])
            if k in vent_k and not finished(t) and t >= VENT + 0.15:     # a few wisps stream up and out of the vent, then loop
                v = ((t - VENT - 0.15) * 0.55 + k * 0.13) % 1.0
                p = np.array([0.0, 0.0, 1.55]) * (1 - v) + np.array([0.0, 0.0, 2.55]) * v + np.array([-0.05 * math.sin(6 * v + k), 0.0, 0.0])
                p = warm_end[k] * (1 - smooth(c01((t - VENT - 0.15) / 0.5))) + p * smooth(c01((t - VENT - 0.15) / 0.5))
            g = 0.06 * (0.5 + 0.5 * smooth(c01(u * 3)))
            return (billboard(t, p, g) if BLENDER_RUN else T(*p)), True
        return f
    for k in range(N_WARM):
        tl.custom(f'wrm{k}', warm_fn(k))
    evd(WARM_T[0], 'warm_riser', 0.4, 'riser', len=0.8)
    evd(WARM_T[0] + 0.05, 'warm_swish', 0.4, 'swish')
    # the vent
    evd(VENT, 'vent_pop', 0.7, 'pop', f0=620)
    evd(VENT + 0.03, 'vent_tink', 0.4, 'tink')
    PUFF_EVENTS.append((VENT, (0.0, 0.0, 2.15), (0.0, 0.0, 0.4), 0.22, 4, 0.7))
    for k in range(10):                             # soft white steam wisps out of the vent
        PUFF_EVENTS.append((VENT + 0.25 + 0.28 * k, (0.0, 0.0, 2.12), (0.05 * math.sin(k), 0.0, 0.55), 0.16, 1, 1.0))

    # ================= flakes: the gust at the payoff (outside the dome only)
    rngs = np.random.default_rng(12)
    f_c = np.stack([rngs.uniform(-6.0, 6.0, N_FLAKE), rngs.uniform(-6.0, 6.0, N_FLAKE), rngs.uniform(0.2, 4.2, N_FLAKE)], 1)
    f_ph = rngs.uniform(0, 1, N_FLAKE)

    def flake_fn(k):
        def f(t):
            if not (GUST[0] <= t < GUST[1]) or REST:
                return I4, False
            u = ((t - GUST[0]) * 0.32 + f_ph[k]) % 1.0
            x = -7.0 + 14.0 * u
            c = np.array([x, f_c[k, 1] + 0.3 * math.sin(3 * u + k), f_c[k, 2] + 1.0 - 2.6 * u + 0.15 * math.sin(5 * u + k)])
            if math.hypot(c[0], c[1]) < A_M + 0.35 and c[2] < 2.4:
                return I4, False
            if c[2] < 0.0 or (cut_on(t) and 0.0 < c[0] < 2.2 and abs(c[1]) < 2.0 and c[2] < 2.2):
                return I4, False
            if BLENDER_RUN:
                dcam = float(np.linalg.norm(np.array(camera(t)['pos']) - c))
                return billboard(t, c, 0.11 * (1.0 + 0.07 * dcam), 0.7), True
            return T(*c), True
        return f
    for k in range(N_FLAKE):
        tl.custom(f'flk{k}', flake_fn(k))
    evd(GUST[0] + 0.05, 'gust', 0.55, 'tr_wind', dur=3.0)
    evd(GUST[0] + 3.2, 'gust2', 0.4, 'tr_wind', dur=2.5)

    # ================= footprints and crunches on the pad
    pf, af = fg.walk(STOMP, MAN, ease=lin)
    ts = np.linspace(STOMP[0][0], PACK[1], 200)
    P = np.array([af(t)[:2] for t in ts])
    seg = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    d, side, pts = 0.15, 1, []
    while d < seg[-1] and len(pts) < N_FP:
        i = min(int(np.searchsorted(seg, d)), len(P) - 2)
        dv = P[i + 1] - P[i]; dv /= np.linalg.norm(dv) + 1e-9
        q = P[i] + np.array([-dv[1], dv[0]]) * 0.10 * side
        pts.append((q[0], q[1], math.degrees(math.atan2(dv[0], dv[1])), float(ts[i]) + 0.10))
        side = -side
        d += 0.34
    for k in range(N_FP):
        if k < len(pts):
            x, y, yaw, ta = pts[k]
            tl.custom(f'fp{k}', lambda t, x=x, y=y, yaw=yaw, ta=ta: (T(x, y, 0.006) @ R('z', -math.radians(yaw)),
                                                                        (not finished(t)) and ta <= t < PACK_END and not cut_on(t)))
            evd(ta - 0.08, f'crunch{k}', 0.5, 'sd_crunch')
            PUFF_EVENTS.append((ta - 0.06, (x, y, 0.08), (0.0, 0.0, 0.18), 0.22, 2, 0.5))
        else:
            tl.custom(f'fp{k}', lambda t: (I4, False))
    for k in range(N_PK - 1):
        evd(PACK[0] + (k + 0.5) * (PACK[1] - PACK[0]) / (N_PK - 1), f'pack{k}', 0.25, 'swish')

    # ================= puffs
    rngp = np.random.default_rng(5)
    slots = []
    for (t0, c, d, sz, n, life) in PUFF_EVENTS:
        for j in range(n):
            slots.append((t0 + 0.03 * j, np.array(c) + rngp.uniform(-0.25, 0.25, 3) * np.array([1, 1, 0.3]),
                          np.array(d) * rngp.uniform(0.7, 1.3) + rngp.uniform(-0.2, 0.2, 3), sz * rngp.uniform(0.7, 1.3), life))
    slots.sort(key=lambda s: s[0])
    per = [[] for _ in range(N_PUFF)]
    for i, s in enumerate(slots):
        per[i % N_PUFF].append(s)

    def puff_fn(k):
        def f(t):
            for (t0, c, d, sz, life) in per[k]:
                if t0 <= t < t0 + life:
                    u = (t - t0) / life
                    p = c + d * (1 - (1 - u) ** 2)
                    g = sz * (0.5 + 1.1 * u) * (1 - smooth(c01((u - 0.55) / 0.45)))
                    if g < 0.03:
                        return I4, False
                    if cut_on(t) and p[0] > 0.3:
                        return I4, False
                    return (billboard(t, p, g) if BLENDER_RUN else T(*p) @ S(g, g, g)), True
            return I4, False
        return f
    for k in range(N_PUFF):
        tl.custom(f'puf{k}', puff_fn(k))

    # ================= the saw, lift
    for i in range(3):
        evd(SAW[0] + 0.08 + 0.37 * i, f'rasp{i}', 0.6, 'ig_rasp', dur=0.30)
    evd(LIFT[0] + 0.02, 'lift_pop', 0.45, 'pop', f0=300)
    evd(LIFT[0] + 0.05, 'lift_swish', 0.45, 'swish')

    # ================= sounds: hook, rewind, payoff, cuts
    ev(0.05, 'hook_hit', 1.0, 'hit')
    evd(HOOK_LAND, 'hook_thud', 0.8, 'thud')
    evd(0.08, 'hook_swish', 0.45, 'swish')
    evd(ST[1][0], 'hook_riser', 0.45, 'riser', len=0.9)
    SHAKES.extend([(HOOK_LAND, 0.7), (KEY_T[2], 0.35), (PAYOFF, 0.3)])
    evd(REWIND - 0.05, 'rewind', 0.7, 'tr_rewind', dur=0.5)
    ev(PAYOFF, 'payoff_hit', 1.0, 'hit')
    evd(PAYOFF + 0.06, 'payoff_swish', 0.45, 'swish')
    evd(39.55, 'final_chime', 0.45, 'chime2')
    for i, (t0, t1, st, cut) in enumerate(ST):
        if i in (0, 3, 23):
            continue
        evd(t0, f'cut{i}', 0.5, 'cut', len=0.22)
    people(tl)
    return tl


# ------------------------------------------------------------------------------------------- Blender shading (world_hook)
def _nodes(m):
    nt = m.node_tree
    return nt, nt.nodes, nt.links


def _key_series(sock, fn, nfr, fps, eps=1e-4):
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


def _add_emission(m, col, strength_fn, nfr, fps, zband=None):
    """Add an emission on top of the material's surface, keyed per frame; zband = (centre_fn, width) limits it to a
    horizontal band (the shimmer running down the joints)."""
    nt, N, L, out, src = _surface(m)
    if src is None:
        return
    em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*col, 1.0)
    val = N.new('ShaderNodeValue'); _key_series(val.outputs[0], strength_fn, nfr, fps)
    strength = val.outputs[0]
    if zband is not None:
        cfn, w = zband
        zc = N.new('ShaderNodeValue'); _key_series(zc.outputs[0], cfn, nfr, fps)
        geo = N.new('ShaderNodeNewGeometry'); sep = N.new('ShaderNodeSeparateXYZ')
        L.new(geo.outputs['Position'], sep.inputs['Vector'])
        sub = N.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'
        L.new(sep.outputs['Z'], sub.inputs[0]); L.new(zc.outputs[0], sub.inputs[1])
        dv = N.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[1].default_value = w
        L.new(sub.outputs[0], dv.inputs[0])
        sq = N.new('ShaderNodeMath'); sq.operation = 'MULTIPLY'
        L.new(dv.outputs[0], sq.inputs[0]); L.new(dv.outputs[0], sq.inputs[1])
        ng = N.new('ShaderNodeMath'); ng.operation = 'MULTIPLY'; ng.inputs[1].default_value = -1.0
        L.new(sq.outputs[0], ng.inputs[0])
        ex = N.new('ShaderNodeMath'); ex.operation = 'EXPONENT'
        L.new(ng.outputs[0], ex.inputs[0])
        ml = N.new('ShaderNodeMath'); ml.operation = 'MULTIPLY'
        L.new(ex.outputs[0], ml.inputs[0]); L.new(val.outputs[0], ml.inputs[1])
        strength = ml.outputs[0]
    L.new(strength, em.inputs['Strength'])
    ad = N.new('ShaderNodeAddShader')
    L.new(src, ad.inputs[0]); L.new(em.outputs['Emission'], ad.inputs[1])
    L.new(ad.outputs['Shader'], out.inputs['Surface'])


def _card_shader(m, col, emis, k_alpha=0.75, noise=4.0, glow=False):
    nt, N, L = _nodes(m)
    N.clear()
    o = N.new('ShaderNodeOutputMaterial'); tr = N.new('ShaderNodeBsdfTransparent')
    if glow:                                       # pure light: never reads darker than the snow behind it
        df = N.new('ShaderNodeEmission')
        df.inputs['Color'].default_value = (*col, 1.0); df.inputs['Strength'].default_value = emis
    else:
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
    mc = N.new('ShaderNodeMath'); mc.operation = 'MINIMUM'; mc.inputs[1].default_value = 0.95
    mx = N.new('ShaderNodeMixShader')
    L.new(tc.outputs['Object'], ln.inputs[0]); L.new(ln.outputs['Value'], mr.inputs['Value'])
    L.new(mr.outputs['Result'], pw.inputs[0]); L.new(tc.outputs['Object'], nz.inputs['Vector'])
    L.new(pw.outputs['Value'], m1.inputs[0]); L.new(nz.outputs['Fac'], m1.inputs[1])
    L.new(m1.outputs['Value'], m2.inputs[0]); L.new(m2.outputs['Value'], mc.inputs[0])
    L.new(mc.outputs['Value'], mx.inputs['Fac'])
    L.new(tr.outputs['BSDF'], mx.inputs[1]); L.new(df.outputs[0], mx.inputs[2])
    L.new(mx.outputs['Shader'], o.inputs['Surface'])


def world_hook(bpy, sc, world):
    """Blender only: HDRI sky, soft cards, the shimmer, the lamp glow on the inner faces, per-frame exposure."""
    fps = sc.render.fps
    nfr = sc.frame_end
    if sc.camera is not None:
        sc.camera.data.clip_end = 3000.0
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
        mp = nt.nodes.new('ShaderNodeMapping'); tc = nt.nodes.new('ShaderNodeTexCoord')
        mp.inputs['Rotation'].default_value = (0.0, 0.0, math.radians(float(os.environ.get('IG_HDRI_ROT', '0'))))
        nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
        nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
        lp = nt.nodes.new('ShaderNodeLightPath')
        sky = nt.nodes.new('ShaderNodeMix'); sky.data_type = 'RGBA'; sky.blend_type = 'MULTIPLY'
        sky.inputs['Factor'].default_value = 1.0; sky.inputs[7].default_value = (0.86, 0.90, 0.98, 1.0)
        nt.links.new(env.outputs['Color'], sky.inputs[6])
        cam = nt.nodes.new('ShaderNodeMix'); cam.data_type = 'RGBA'
        nt.links.new(lp.outputs['Is Camera Ray'], cam.inputs['Factor'])
        nt.links.new(env.outputs['Color'], cam.inputs[6]); nt.links.new(sky.outputs[2], cam.inputs[7])
        nt.links.new(cam.outputs[2], bg.inputs['Color'])
        bg.inputs['Strength'].default_value = float(os.environ.get('IG_HDRI', '1.5'))
        print(f'world_hook: {HDRI}', flush=True)
    m = bpy.data.materials.get('joint')
    if m is not None:
        zc = lambda t: 2.4 - 2.8 * c01((t - SHIM[0]) / (SHIM[1] - SHIM[0]))
        st = lambda t: 2.2 * math.sin(PI * c01((t - SHIM[0]) / (SHIM[1] - SHIM[0]))) if SHIM[0] <= t <= SHIM[1] and not REST else 0.0
        _add_emission(m, (0.80, 0.90, 1.0), st, nfr, fps, zband=(zc, 0.22))
    for nm, k in (('blk_in', 0.0), ('blk_sec', 0.0)):
        m = bpy.data.materials.get(nm)
        if m is not None:
            _add_emission(m, (1.0, 0.93, 0.84), lambda t, k=k: k * lamp_level(t), nfr, fps)
    m = bpy.data.materials.get('lampglow')
    if m is not None:
        _add_emission(m, (1.0, 0.92, 0.80), lambda t: 14.0 * lamp_level(t), nfr, fps)
    for nm, col, em, ka, nz in (('flake', (0.97, 0.98, 1.0), 0.7, 1.2, 8.0), ('puff', (0.97, 0.98, 1.0), 0.45, 0.85, 3.0),
                                ('cold', (0.62, 0.92, 1.0), 4.5, 1.6, 1.5), ('warm', (1.0, 0.84, 0.58), 4.5, 1.6, 1.5)):
        m = bpy.data.materials.get(nm)
        if m is not None:
            _card_shader(m, col, em, ka, noise=nz, glow=nm in ('cold', 'warm', 'puff'))
    m = bpy.data.materials.get('coldtint')
    if m is not None:
        nt, N, L = _nodes(m); N.clear()
        o = N.new('ShaderNodeOutputMaterial'); tr = N.new('ShaderNodeBsdfTransparent'); em = N.new('ShaderNodeEmission')
        em.inputs['Color'].default_value = (0.62, 0.84, 1.0, 1.0); em.inputs['Strength'].default_value = 1.1
        mx = N.new('ShaderNodeMixShader'); mx.inputs['Fac'].default_value = 0.20
        L.new(tr.outputs['BSDF'], mx.inputs[1]); L.new(em.outputs['Emission'], mx.inputs[2]); L.new(mx.outputs['Shader'], o.inputs['Surface'])
    base = BLENDER['exposure']
    for f in range(nfr):
        t = f / fps
        sc.view_settings.exposure = base + exposure_extra(t)
        sc.view_settings.keyframe_insert(data_path='exposure', frame=f + 1)


OUT_EXPO = -0.30                                  # exteriors (snow) a touch darker
CUT_EXPO = -0.10                                   # the section shots
SHOT_EXPO = {10: 0.45, 12: -0.25, 13: -0.25, 16: 0.45, 17: 0.30}                                    # per-shot tweaks from the look tests


def exposure_extra(t):
    i = shot_of(t)
    return (CUT_EXPO if ST[i][3] else OUT_EXPO) + SHOT_EXPO.get(i, 0.0)


def build():
    global _LANDS
    _LANDS = np.array([block_land(j) for j in range(NB)])
    materials()
    build_ground()
    build_tunnel()
    build_platform()
    build_dome()
    build_pad()
    build_valley()
    build_person()
    build_storage()
    build_fx()
    if not BLENDER_RUN:
        for bb in (box(-600, 800, -40, 600, 802, 400), box(-600, -802, -40, 600, -800, 400), box(-802, -800, -40, -800, 800, 400),
                   box(800, -800, -40, 802, 800, 400), box(-800, -800, 398, 800, 800, 400)):
            add('skybox', bb, 'sky')
    add('_t', (np.array([[[0, 0, -60.0], [0.001, 0, -60.0], [0, 0.001, -60.0]]]), np.array([[[0, 0, 1.0]] * 3])), 'base')
    if ph is not None and KIT:
        kit_looks()
        ph.model('sapling0', 'fir_sapling', at=(-3.2, 2.6, 0.0), height=1.5, yaw=20, proxy_mat='pine')
        ph.credits(HERE)


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(out, exist_ok=True)
    build()
    rk.write_scene(os.path.join(out, 'scene.bin'))
    timeline().export(DUR, camera, lights, out, subframes=int(os.environ.get('ROOM_SUB', '1')))
    json.dump(music_cfg(), open(os.path.join(out, 'music.json'), 'w'))
