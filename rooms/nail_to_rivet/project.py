"""How a Nail Becomes an Airplane Rivet (V4): a narrated 3D explainer. About 42 s, realism kit, outdoors + hangar.

Frame 1: a macro on an airliner's wing skin, rows of rivet heads receding to the fuselage; a shiny rivet spins down and
slams into its hole at 0.28 s. Crane out to the whole airliner on a bright apron. In the hangar's factory corner a coil of
aluminium wire feeds a heading machine: x-ray, snip, the punch slams a head; a ghost nail shows "a nail without the
point"; rivets pour into a packed tray. At the wing workstation a hole is drilled through two sheets (x-ray section),
the rivet slides in, the gun hammers while a bucking bar pushes back, and the tail mushrooms into a second head in slow
motion. A ghost rivet fails to come out either way; blue pressure cones clamp the sheets into one. Rows of rivets light up
across the airliner, and the camera pulls back to the final wide.

    ROOM_REST=1 python3 ../../pipeline/run.py project.py <workdir> probe 0.5,1.5,...   # station start poses (finished set)
    ROOM_REST=1 ROOM_END=1 ...                                                         # station end poses
Units: metres, real scale (the rivet shank is 6.4 mm). x = east, y = north, z = up. The airliner's nose points west.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'pipeline'))
import roomkit as rk
from roomkit import (srgb, mat, add, box, grid_tris, lathe, tube, ellipsoid, rbox, T, S, R, about, xform,
                     rect_light, sphere_light, spot_rect)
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
DUR = 42.2 if not REST else 30.0
BPM = 112.0
CAPTIONS = []                                    # no on-screen text
I4 = np.eye(4)
PI = math.pi

# ------------------------------------------------------------------------------------------- the rivet (real scale)
RV_R = 0.0032                                    # shank radius (6.4 mm rivet)
HOLE_R = 0.00335
HEAD_A, HEAD_H = 0.0060, 0.0026                  # factory (universal) head: radius, height
HEAD_LIFT = 0.00006                              # the head sits a hair above the sheet (no coplanar faces)
T1, T2 = 0.0020, 0.0020                          # sheet 1 (skin) and sheet 2 (doubler)
G = T1 + T2                                      # grip
TAIL_L = 0.0096                                  # tail protrusion before bucking (1.5 D)
BUCK_H = 0.0034                                  # bucked tail height
BUCK_K, BARREL, SWELL = 1.55, 0.10, 0.03         # bucked radial factor, barrel bulge, shank swell in the hole
EDGE = 0.0007                                    # rounding of the tail end
NZT = 14                                         # rings along the tail


def tail_profile(z0, u=0.0):
    """(r, z) outline of the tail, bottom centre up to the tail root (z0 - G), squashed by u (0 raw .. 1 bucked)."""
    zr = z0 - G
    h = TAIL_L + (BUCK_H - TAIL_L) * u
    zb = zr - TAIL_L
    raw = [(0.0, zb), (0.5 * (RV_R - EDGE), zb), (RV_R - EDGE, zb)]
    for k in range(1, 5):
        a = -PI / 2 + PI / 2 * k / 4
        raw.append((RV_R - EDGE + EDGE * math.cos(a), zb + EDGE + EDGE * math.sin(a)))
    for k in range(1, NZT + 1):
        raw.append((RV_R, zb + EDGE + (zr - zb - EDGE) * k / NZT))
    out = []
    k_ = 1 + (BUCK_K - 1) * u
    for r, z in raw:
        zt = zr - z
        s = min(max(zt / TAIL_L, 0.0), 1.0)
        bar = 1 + BARREL * u * math.sin(PI * s) + 0.05 * u * s * s
        out.append((r * k_ * bar, zr - zt * h / TAIL_L))
    return out


def top_profile(z0, swell=0.0, head=True):
    """(r, z) outline from the tail root (z0 - G) up the shank and over the factory head to the apex."""
    rs = RV_R * (1 + SWELL * swell)
    pts = [(rs, z0 - G + G * k / 4) for k in range(0, 5)]
    if not head:
        return pts
    zh = z0 + HEAD_LIFT
    pts.append((rs + 0.3 * (HEAD_A - rs), zh))
    pts.append((HEAD_A - 0.0003, zh))
    for k in range(0, 13):
        f = k / 12 * PI / 2
        pts.append((HEAD_A * math.cos(f) ** 0.9 if k < 12 else 0.0, zh + HEAD_H * math.sin(f)))
    return pts


def widths(prof):
    """Rows (z, half width) of the cut face under a profile (drops the rows that repeat a z)."""
    rows = []
    for r, z in prof:
        if rows and abs(z - rows[-1][0]) < 1e-7:
            rows[-1] = (z, max(rows[-1][1], r))
        else:
            rows.append((z, r))
    rows.sort()
    return rows


def cut_face(inst, cx, cy, prof, m, nj=9, eps=0.0):
    """The flat cut face (y = cy, facing -y) of a half solid of revolution."""
    rows = widths(prof)
    V = np.zeros((len(rows), nj, 3))
    for i, (z, w) in enumerate(rows):
        for j in range(nj):
            V[i, j] = (cx + w * (2 * j / (nj - 1) - 1), cy - eps, z)
    Nn = np.zeros_like(V); Nn[..., 1] = -1.0
    add(inst, grid_tris(V, Nn), m)


def half(inst, cx, cy, prof, m, side, cut_m=None, n=20):
    """Half a solid of revolution: side 'b' (y >= cy, with the cut face) or 'f' (y <= cy, open)."""
    a0, a1 = (0.0, PI) if side == 'b' else (PI, 2 * PI)
    add(inst, lathe(prof, n, (cx, cy), a0, a1), m)
    if side == 'b' and cut_m:
        cut_face(inst, cx, cy, prof, cut_m)


def lite_profile(z0, u=0.0):
    """A light outline (12 points) for the many background rivets."""
    zr = z0 - G
    if u > 0.5:
        rb, hb = RV_R * BUCK_K * 1.05, BUCK_H
        tail = [(0.0, zr - hb), (rb * 0.85, zr - hb), (rb, zr - hb * 0.5), (rb * 0.9, zr)]
    else:
        tail = [(0.0, zr - TAIL_L), (RV_R * 0.8, zr - TAIL_L), (RV_R, zr - TAIL_L + 0.0007)]
    head = [(RV_R, z0), (HEAD_A, z0 + HEAD_LIFT), (HEAD_A * 0.85, z0 + HEAD_H * 0.55), (HEAD_A * 0.5, z0 + HEAD_H * 0.9), (0.0, z0 + HEAD_H)]
    return tail + [(RV_R, zr)] + head


def full_rivet(inst, cx, cy, z0, m, u=1.0, n=18, M=None, lite=False):
    """A whole rivet (factory head on top) with its tail squashed by u, optionally placed by M."""
    prof = lite_profile(z0, u) if lite else tail_profile(z0, u) + top_profile(z0, swell=u)[1:]
    PN = lathe(prof, n, (cx, cy))
    add(inst, PN if M is None else xform(PN, M), m)


def slug_profile(zd, u=0.0):
    """The heading machine's wire slug standing in the die (die face at zd), its top end upset into a head by u."""
    Lh = 0.0049                                  # length above the die face that becomes the head
    zb = zd - (G + TAIL_L)
    raw = [(0.0, zb), (0.5 * (RV_R - EDGE), zb), (RV_R - EDGE, zb)]
    for k in range(1, 5):
        a = -PI / 2 + PI / 2 * k / 4
        raw.append((RV_R - EDGE + EDGE * math.cos(a), zb + EDGE + EDGE * math.sin(a)))
    for k in range(1, 9):
        raw.append((RV_R, zb + EDGE + (zd - zb - EDGE) * k / 8))
    side = [(RV_R, zd + Lh * k / 10) for k in range(1, 11)]
    topf = [(RV_R * (1 - k / 6), zd + Lh) for k in range(1, 7)]
    out = list(raw)
    W = Lh + RV_R
    for (r, z), w in zip(side + topf, [Lh * k / 10 for k in range(1, 11)] + [Lh + RV_R * k / 6 for k in range(1, 7)]):
        f = (w / W) * PI / 2
        rd, zdd = HEAD_A * math.cos(f) ** 0.9, zd + HEAD_LIFT + HEAD_H * math.sin(f)
        if w >= W - 1e-9:
            rd = 0.0
        out.append((r + (rd - r) * u, z + (zdd - z) * u))
    return out


def nail_profile(z0):
    """A ghost nail: the same head and shank, but the shank runs on to a point (split at the rivet's tail end)."""
    zb = z0 - G - TAIL_L
    pt = [(0.0, zb - 0.013)]
    for k in range(1, 9):
        f = k / 8
        pt.append((RV_R * 1.07 * f ** 0.9, zb - 0.013 * (1 - f)))
    body = [(RV_R, zb + (z0 - zb) * k / 8) for k in range(0, 9)]
    return pt, body + top_profile(z0, head=True)[5:]


# ------------------------------------------------------------------------------------------- materials
def materials():
    mat('apron', tex=3, col=srgb(214, 214, 210), p=(0.05,))
    mat('grass', tex=3, col=srgb(150, 182, 112), p=(0.10,))
    mat('hfloor', col=srgb(226, 228, 228), rough=0.35, f0=0.04, glossy=True)          # pale epoxy hangar floor
    mat('hwall', col=srgb(244, 245, 246), rough=0.7)                                  # white hangar walls (inside)
    mat('hclad', col=srgb(238, 240, 242), rough=0.5)                                  # exterior cladding
    mat('hrib', col=srgb(228, 231, 234), rough=0.45)
    mat('hroof', col=srgb(246, 247, 248), rough=0.8)
    mat('truss', col=srgb(236, 238, 240), rough=0.4, f0=0.04, glossy=True)
    mat('skylight', col=(0, 0, 0), emis=(5.0, 5.1, 5.3))
    mat('sky', col=(0, 0, 0), emis=(0.78, 0.86, 0.98))
    mat('line_b', col=srgb(128, 152, 182), rough=0.6)                                  # dusty-blue floor line
    mat('paint', col=srgb(246, 247, 248), rough=0.22, f0=0.05, glossy=True)          # airliner white
    mat('paint_b', col=srgb(118, 146, 178), rough=0.25, f0=0.05, glossy=True)        # dusty-blue fin / cheat line
    mat('paint_g', col=srgb(214, 218, 222), rough=0.3, f0=0.05, glossy=True)         # pale grey belly / wing walk
    mat('seam', col=srgb(176, 182, 188), rough=0.4)
    mat('seam2', col=srgb(120, 132, 150), rough=0.4)
    mat('pwin', col=srgb(46, 58, 74), rough=0.08, f0=0.06, glossy=True)              # windows
    mat('tyre', col=srgb(62, 62, 66), rough=0.7)
    mat('strut', col=srgb(206, 210, 214), rough=0.25, metal=1)
    mat('inlet', col=srgb(70, 74, 80), rough=0.5)
    mat('fan', col=srgb(170, 176, 184), rough=0.3, metal=1)
    mat('lip', col=srgb(214, 218, 224), rough=0.15, metal=1)
    mat('alu', tex=14, col=srgb(222, 226, 230), rough=0.34, metal=1, p=(0,))         # brushed aluminium
    mat('alu_f', tex=14, col=srgb(222, 226, 230), rough=0.34, metal=1, p=(0,))       # the x-ray front of the skin
    mat('dbl', col=srgb(184, 196, 104), rough=0.55, f0=0.04, glossy=True)         # sheet 2 (doubler)
    mat('dbl_f', col=srgb(184, 196, 104), rough=0.55, f0=0.04, glossy=True)
    mat('cut1', tex=14, col=srgb(150, 160, 176), rough=0.30, f0=0.06, glossy=True, p=(0,))          # cut face of sheet 1
    mat('cut2', col=srgb(170, 186, 88), rough=0.45, f0=0.05, glossy=True)          # cut face of sheet 2 (blue tint)
    mat('rivet', col=srgb(232, 234, 238), rough=0.24, metal=1)                         # shiny rivet
    mat('riv_f', col=srgb(232, 234, 238), rough=0.24, metal=1)                         # the x-ray front halves
    mat('rcut', tex=14, col=srgb(206, 210, 218), rough=0.22, f0=0.08, glossy=True, p=(0,))          # rivet cut face (lightest)
    mat('steel', col=srgb(214, 218, 224), rough=0.20, metal=1)
    mat('steel_d', col=srgb(160, 166, 176), rough=0.38, metal=1)
    mat('scut', col=srgb(206, 210, 216), rough=0.35, f0=0.05, glossy=True)          # cut face of steel tooling
    mat('mach', col=srgb(132, 158, 188), rough=0.40, f0=0.04, glossy=True)          # machine body
    mat('mach_b', col=srgb(236, 238, 240), rough=0.4, f0=0.04, glossy=True)         # the machine's dusty-blue band
    mat('mach_in', col=srgb(238, 240, 242), rough=0.6)
    mat('hm_cover', col=srgb(132, 158, 188), rough=0.40, f0=0.04, glossy=True)      # front cover (x-ray fade)
    mat('rubber', col=srgb(70, 74, 80), rough=0.6)
    mat('gun', col=srgb(212, 216, 220), rough=0.3, f0=0.05, glossy=True)
    mat('gun_b', col=srgb(118, 146, 178), rough=0.4, f0=0.04, glossy=True)
    mat('hose', col=srgb(150, 176, 204), rough=0.5)
    mat('ghost', col=srgb(214, 232, 248), rough=0.3)
    mat('ghost_pt', col=srgb(214, 232, 248), rough=0.3)
    mat('ghost_r', col=srgb(214, 232, 248), rough=0.3)
    mat('amber', col=(0, 0, 0), emis=(3.2, 1.7, 0.45))
    mat('blueglow', col=(0, 0, 0), emis=(0.9, 2.0, 4.4))
    mat('coral', col=(0, 0, 0), emis=(3.0, 0.9, 0.7))
    mat('rline', col=(0, 0, 0), emis=(1.4, 2.0, 2.9))
    mat('glint', col=(0, 0, 0), emis=(2.6, 4.6, 8.0))
    mat('wire', col=srgb(222, 226, 232), rough=0.18, metal=1)
    mat('die_f', col=srgb(214, 218, 224), rough=0.20, metal=1)
    mat('set_f', col=srgb(176, 182, 190), rough=0.28, metal=1)
    mat('primer', col=srgb(184, 196, 104), rough=0.55, f0=0.04, glossy=True)          # zinc-chromate primer
    mat('ano_g', col=srgb(214, 178, 92), rough=0.22, metal=1)
    mat('ano_b', col=srgb(92, 140, 206), rough=0.22, metal=1)
    mat('ano_v', col=srgb(150, 112, 196), rough=0.22, metal=1)
    mat('swarf', col=srgb(226, 230, 236), rough=0.15, metal=1)
    mat('oak', tex=2, col=srgb(222, 196, 160), p=(0, 3.0))
    mat('slat', col=srgb(244, 244, 242), rough=0.5)
    mat('frame', col=srgb(236, 238, 240), rough=0.4)
    mat('glass', col=srgb(236, 242, 240), rough=0.05)
    mat('tray', col=srgb(196, 202, 210), rough=0.3, metal=1)
    mat('jig', col=srgb(124, 150, 180), rough=0.4, f0=0.04, glossy=True)            # dusty-blue jig stands
    mat('plat', col=srgb(232, 234, 236), rough=0.5)
    mat('plat_t', col=srgb(196, 200, 206), rough=0.5)
    mat('bin_b', col=srgb(150, 176, 204), rough=0.5); mat('bin_w', col=srgb(242, 242, 240), rough=0.5)
    mat('bin_s', col=srgb(184, 204, 186), rough=0.5); mat('bin_c', col=srgb(232, 170, 150), rough=0.5)


def kit_looks():
    if ph is None or not KIT:
        return
    ph.texture('apron', 'concrete_floor_02', tile=3.0, tint=srgb(220, 220, 216), tint_amount=0.8, detail=0.45, rough=0.9)
    ph.texture('grass', 'grass_ground', tile=4.0, tint=srgb(150, 182, 112), tint_amount=0.6, detail=0.5, rough=0.95)
    ph.texture('hfloor', 'concrete_floor_02', tile=2.4, tint=srgb(230, 231, 231), tint_amount=0.9, detail=0.22, rough=0.45)
    for m in ('hwall', 'hroof'):
        ph.texture(m, 'white_plaster_02', tile=2.0, tint=rk.MATS[rk.MATIDX[m]][1:4], detail=0.18, normal=0.25)
    ph.texture('oak', 'oak_veneer_01', tile=0.6, tint=srgb(222, 196, 160), tint_amount=0.92, grain=0, rough=0.85, normal=0.4)
    ph.shade('glass', glass=True)


# ------------------------------------------------------------------------------------------- small geometry helpers
def quad(inst, a, b, c, d, m, n=None):
    a, b, c, d = (np.asarray(v, float) for v in (a, b, c, d))
    if n is None:
        n = np.cross(b - a, c - a); n = n / (np.linalg.norm(n) + 1e-12)
    P = np.array([[a, b, c], [a, c, d]]); N = np.array([[n, n, n], [n, n, n]], float)
    add(inst, (P, N), m)


SLAB_F = (('-z', (0, 3, 2, 1), (0, 0, -1)), ('+z', (4, 5, 6, 7), (0, 0, 1)), ('-y', (0, 1, 5, 4), (0, -1, 0)),
          ('+y', (2, 3, 7, 6), (0, 1, 0)), ('+x', (1, 2, 6, 5), (1, 0, 0)), ('-x', (3, 0, 4, 7), (-1, 0, 0)))


def slab(inst, x0, y0, z0, x1, y1, z1, m, skip=(), fm=None):
    """A box with optional per-face materials (fm = {'-y': 'cut1', ...}) and skipped faces."""
    fm = fm or {}
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    for key, (a, b, c, d), n in SLAB_F:
        if key not in skip:
            quad(inst, v[a], v[b], v[c], v[d], fm.get(key, m), n)


def cyl_x(inst, x0, x1, cy, cz, r, m, n=20, caps=True):
    """A cylinder along x."""
    prof = [(0, 0), (r, 0), (r, x1 - x0), (0, x1 - x0)] if caps else [(r, 0), (r, x1 - x0)]
    PN = lathe(prof, n)
    M = T(x0, cy, cz) @ np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, 0], [0, 0, 0, 1]], float)
    add(inst, xform(PN, M), m)


def along_x(PN, x0, cy, cz):
    """Turn a lathe built along +z (profile z = distance) into one along +x starting at x0."""
    M = T(x0, cy, cz) @ np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, 0], [0, 0, 0, 1]], float)
    return xform(PN, M)


# ------------------------------------------------------------------------------------------- the airliner (original)
PL_XN, PL_XT = -15.0, 15.0                        # nose tip, tail tip (x)
ZF, RF = 3.30, 1.75                               # fuselage centre height and radius
W_LE0, W_C0, W_CT = -3.2, 5.6, 1.6                # wing root leading edge (x), root and tip chords
W_Y0, W_B = 1.40, 14.5                            # wing root (inside the fuselage), semi-span
W_SW, W_DI = math.radians(26.0), math.radians(5.5)
W_Z0 = ZF - 1.18                                  # wing chord plane at the root
ENG_Y, ENG_Z, ENG_R = 5.0, 1.30, 0.86


def fus_r(x):
    if x < -10.5:
        s = (-10.5 - x) / (PL_XN + 10.5) * -1     # 0 at -10.5 .. 1 at the nose
        return RF * max(0.0, 1 - s ** 2.1) ** 0.5
    if x > 6.5:
        s = (x - 6.5) / (PL_XT - 6.5)
        return RF * (1 - 0.84 * s ** 1.25)
    return RF


def fus_zc(x):
    if x > 6.5:
        s = (x - 6.5) / (PL_XT - 6.5)
        return ZF + 0.62 * RF * s ** 1.4
    if x < -10.5:
        s = (-10.5 - x) / 4.5
        return ZF - 0.22 * s ** 1.6
    return ZF


def fus_pt(x, th, dr=0.0):
    """A point on the fuselage at station x, angle th (0 = +y side, pi/2 = top)."""
    r = fus_r(x) + dr
    return np.array([x, r * math.cos(th), fus_zc(x) + r * math.sin(th)])


def wing_geo(s):
    """Wing station s in 0..1 (root..tip): (y, x_le, chord, z_chord, thickness ratio)."""
    y = W_Y0 + (W_B - W_Y0) * s
    xle = W_LE0 + math.tan(W_SW) * (y - W_Y0)
    c = W_C0 + (W_CT - W_C0) * s
    z = W_Z0 + math.tan(W_DI) * (y - W_Y0)
    tr = 0.13 - 0.03 * s
    return y, xle, c, z, tr


def airfoil(xi, tr):
    """Half thickness (fraction of chord) and camber at chord fraction xi."""
    t = 5 * tr * (0.2969 * math.sqrt(max(xi, 0.0)) - 0.1260 * xi - 0.3516 * xi ** 2 + 0.2843 * xi ** 3 - 0.1036 * xi ** 4)
    cam = 0.018 * 4 * xi * (1 - xi)
    return t, cam


def wing_upper(s, xi, side=-1, dz=0.0):
    """A point on the upper wing skin (side -1 = the left / south wing)."""
    y, xle, c, z, tr = wing_geo(s)
    t, cam = airfoil(xi, tr)
    return np.array([xle + xi * c, side * y, z + (cam + t) * c + dz])


def wing_normal(s, xi, side=-1):
    e = 1e-3
    a = wing_upper(min(s + e, 1), xi, side) - wing_upper(max(s - e, 0), xi, side)
    b = wing_upper(s, min(xi + e, 1), side) - wing_upper(s, max(xi - e, 0), side)
    n = np.cross(b, a) if side < 0 else np.cross(a, b)
    n = n / np.linalg.norm(n)
    return n if n[2] > 0 else -n


def build_plane():
    # fuselage
    xs = np.concatenate([PL_XN + (np.linspace(0, 1, 18) ** 1.8) * 4.5, np.linspace(-10.3, 6.3, 34), np.linspace(6.5, PL_XT, 22)])
    ths = np.linspace(-PI, PI, 56)
    V = np.array([[fus_pt(x, th) for th in ths] for x in xs])
    add('pl_body', grid_tris(V, closed_v=False), 'paint')
    # tail cap
    add('pl_body', along_x(lathe([(fus_r(PL_XT) + 0.002, 0.0), (0.0, 0.08)], 24), PL_XT, 0.0, fus_zc(PL_XT)), 'paint_g')
    # cheat line (dusty blue) and a pale-grey belly band, a hair outside the skin
    for th0, th1, m, x0, x1 in ((0.05, 0.13, 'paint_b', -11.2, 9.0), (-0.13, -0.05, 'paint_b', -11.2, 9.0)):
        for sgn in (1, -1):
            xx = np.linspace(x0, x1, 40)
            tt = np.linspace(th0, th1, 3) if sgn > 0 else np.linspace(PI - th1, PI - th0, 3)
            Vb = np.array([[fus_pt(x, t, 0.004) for t in tt] for x in xx])
            add('pl_body', grid_tris(Vb), m)
    # passenger windows (both sides) and the cockpit windows
    for sgn in (1, -1):
        for k in range(30):
            x = -9.2 + 0.56 * k
            if abs(x + 8.0) < 0.5 or abs(x - 6.0) < 0.4:
                continue
            th = 0.30 if sgn > 0 else PI - 0.30
            g5 = np.linspace(-1, 1, 5)
            Vw = np.array([[fus_pt(x + 0.10 * u * math.sqrt(1 - v * v / 2), th + 0.085 * v * math.sqrt(1 - u * u / 2), 0.006)
                            for v in g5] for u in g5])
            add('pl_body', grid_tris(Vw), 'pwin')
        # doors: thin grey outlines
        for xd in (-8.0, 6.0):
            th = 0.0 if sgn > 0 else PI
            for (a0, a1, b0, b1) in ((-0.42, 0.42, 0.95, 1.0), (-0.42, 0.42, -0.62, -0.57), (-0.42, -0.38, -0.62, 1.0), (0.38, 0.42, -0.62, 1.0)):
                Vd = np.array([[fus_pt(xd + a, th + (b / RF) * (1 if sgn > 0 else -1), 0.005) for b in (b0, b1)] for a in (a0, a1)])
                add('pl_body', grid_tris(Vd), 'seam')
        # cockpit
        for k, (xa, xb) in enumerate(((-13.15, -12.55), (-12.5, -11.95))):
            th0 = 0.62 if sgn > 0 else PI - 0.62
            Vc = np.array([[fus_pt(x, th0 + dt * (1 if sgn > 0 else -1), 0.008) for dt in np.linspace(0.0, 0.32 - 0.06 * k, 3)]
                           for x in np.linspace(xa, xb, 3)])
            add('pl_body', grid_tris(Vc), 'pwin')
    # wings (both), closed at the tip by collapsing the thickness
    for side in (-1, 1):
        ss = np.concatenate([np.linspace(0, 0.97, 26), [0.985, 1.0]])
        xis = np.concatenate([np.linspace(0, 1, 32) ** 1.7])
        loop = [(xi, 1) for xi in xis[::-1]] + [(xi, -1) for xi in xis[1:]]
        Vw = np.zeros((len(ss), len(loop), 3))
        for i, s in enumerate(ss):
            y, xle, c, z, tr = wing_geo(s)
            tip = 1.0 if s <= 0.97 else max(0.02, 1 - (s - 0.97) / 0.03)
            for j, (xi, up) in enumerate(loop):
                t, cam = airfoil(xi, tr)
                Vw[i, j] = (xle + xi * c, side * y, z + (cam + up * t * tip) * c)
        add('pl_wing_l' if side < 0 else 'pl_wing_r', grid_tris(Vw), 'paint')
        # engine on a pylon
        ey = side * ENG_Y
        y, xle, c, z, tr = wing_geo((ENG_Y - W_Y0) / (W_B - W_Y0))
        x0 = xle - 2.6
        prof = [(0.70, 0.0), (0.80, 0.08), (0.86, 0.5), (0.88, 1.2), (0.84, 2.4), (0.70, 3.2), (0.52, 3.7), (0.40, 3.95)]
        add('pl_eng', along_x(lathe(prof, 36), x0, ey, ENG_Z), 'paint')
        add('pl_eng', along_x(lathe([(0.70, 0.0), (0.74, -0.02), (0.80, 0.08)], 36), x0, ey, ENG_Z), 'lip')
        add('pl_eng', along_x(lathe([(0.0, 0.55), (0.70, 0.55)], 36), x0, ey, ENG_Z), 'inlet')
        add('pl_eng', along_x(lathe([(0.0, 0.42), (0.18, 0.40), (0.66, 0.47), (0.69, 0.50)], 24), x0, ey, ENG_Z), 'fan')
        add('pl_eng', along_x(lathe([(0.40, 3.95), (0.30, 4.1), (0.0, 4.6)], 24), x0, ey, ENG_Z), 'inlet')
        add('pl_eng', box(x0 + 1.4, ey - 0.12, ENG_Z + 0.75, x0 + 3.9, ey + 0.12, z - 0.02), 'paint')
    # tail fin (dusty blue) and stabilisers
    Vf = []
    for k in range(12):
        s = k / 11
        zz = fus_zc(11.0) + RF * 0.55 + 6.0 * s
        xle = 9.4 + math.tan(math.radians(40)) * 6.0 * s
        c = 5.0 - 3.2 * s
        row = []
        xis = np.linspace(0, 1, 20) ** 1.7
        for xi, up in [(xi, 1) for xi in xis[::-1]] + [(xi, -1) for xi in xis[1:]]:
            t, _ = airfoil(xi, 0.11)
            tip = 1.0 if k < 11 else 0.05
            row.append((xle + xi * c, up * t * c * tip, zz))
        Vf.append(row)
    add('pl_fin', grid_tris(np.array(Vf)), 'paint_b')
    for side in (-1, 1):
        Vs = []
        for k in range(10):
            s = k / 9
            y = 0.3 + 5.6 * s
            xle = 11.6 + math.tan(math.radians(32)) * 5.6 * s
            c = 3.0 - 1.7 * s
            zz = fus_zc(12.8) + 0.35 + math.tan(math.radians(6)) * 5.6 * s
            row = []
            xis = np.linspace(0, 1, 16) ** 1.7
            for xi, up in [(xi, 1) for xi in xis[::-1]] + [(xi, -1) for xi in xis[1:]]:
                t, _ = airfoil(xi, 0.10)
                tip = 1.0 if k < 9 else 0.05
                row.append((xle + xi * c, side * y, zz + up * t * c * tip))
            Vs.append(row)
        add('pl_fin', grid_tris(np.array(Vs)), 'paint')
    # landing gear
    add('pl_gear', tube([(-11.6, 0, ZF - RF + 0.2), (-11.6, 0, 0.42)], 0.07, 10), 'strut')
    for dy in (-0.16, 0.16):
        add('pl_gear', xform(lathe(rk.rprof(0.40, -0.11, 0.11, 0.06), 20), T(-11.6, dy, 0.40) @ R('x', PI / 2)), 'tyre')
    for side in (-1, 1):
        y = side * 2.9
        zw = wing_upper((2.9 - W_Y0) / (W_B - W_Y0), 0.6, side)[2] - 0.6
        add('pl_gear', tube([(1.6, y, zw), (1.6, y, 0.56)], 0.11, 12), 'strut')
        for dx in (-0.35, 0.35):
            add('pl_gear', xform(lathe(rk.rprof(0.55, -0.16, 0.16, 0.08), 24), T(1.6 + dx, y, 0.55) @ R('x', PI / 2)), 'tyre')


# ------------------------------------------------------------------------------------------- the hangar and apron
HX0, HX1, HY0, HY1, HZ = -40.0, 40.0, 25.0, 75.0, 15.0
WT = 0.30                                          # wall thickness
DOOR = (-25.0, 25.0, 12.0)                         # door opening x0, x1, height
WIN = (-37.0, -32.0, 1.0, 3.0)                     # factory-corner window x0, x1, z0, z1 (south wall)
SKY_Y = (32.0, 42.0, 52.0, 62.0)                   # skylight strips (centre y), 3 m wide


def build_site():
    # apron around the hangar footprint, grass beyond
    add('room', box(-160, -120, -0.05, 160, HY0, 0.0), 'apron')
    add('room', box(-160, HY0, -0.05, HX0, HY1 + 40, 0.0), 'apron')
    add('room', box(HX1, HY0, -0.05, 160, HY1 + 40, 0.0), 'apron')
    add('room', box(HX0, HY1, -0.05, HX1, HY1 + 40, 0.0), 'apron')
    for b in ((-900, -900, -0.08, 900, -120, -0.02), (-900, -120, -0.08, -160, 900, -0.02), (160, -120, -0.08, 900, 900, -0.02),
              (-160, HY1 + 40, -0.08, 160, 900, -0.02)):
        add('room', box(*b), 'grass')
    # a dusty-blue taxi line on the apron
    add('room', box(-60, -6.06, 0.0, 60, -5.94, 0.003), 'line_b')
    add('room', box(-0.06, -6.0, 0.0, 0.06, HY0 - 0.2, 0.003), 'line_b')
    # hangar floor
    add('hangar', box(HX0, HY0, -0.05, HX1, HY1, 0.0), 'hfloor')
    for xl in (-20.0, 20.0):
        add('hangar', box(xl - 0.06, HY0 + 1.0, 0.0, xl + 0.06, HY1 - 1.0, 0.002), 'line_b')
    # south wall around the door and the two windows (boxes butt, never overlap)
    wx0, wx1, wz0, wz1 = WIN
    for sgn in (1, -1):
        xa, xb = (wx0, wx1) if sgn > 0 else (-wx1, -wx0)
        segs = [(HX0, xa, 0, HZ), (xb, DOOR[0], 0, HZ), (xa, xb, 0, wz0), (xa, xb, wz1, HZ)] if sgn > 0 else \
               [(DOOR[1], xa, 0, HZ), (xb, HX1, 0, HZ), (xa, xb, 0, wz0), (xa, xb, wz1, HZ)]
        for (x0, x1, z0, z1) in segs:
            slab('hangar', x0, HY0, z0, x1, HY0 + WT, z1, 'hwall', fm={'-y': 'hclad'})
        # window frame (inside the reveal), glass and the blind's slats
        fr = 0.05
        slab('hangar', xa, HY0 + 0.10, wz0, xb, HY0 + 0.16, wz0 + fr, 'frame')
        slab('hangar', xa, HY0 + 0.10, wz1 - fr, xb, HY0 + 0.16, wz1, 'frame')
        slab('hangar', xa, HY0 + 0.10, wz0 + fr, xa + fr, HY0 + 0.16, wz1 - fr, 'frame')
        slab('hangar', xb - fr, HY0 + 0.10, wz0 + fr, xb, HY0 + 0.16, wz1 - fr, 'frame')
        quad('glass_' + ('w' if sgn > 0 else 'e'), (xa + fr, HY0 + 0.13, wz0 + fr), (xb - fr, HY0 + 0.13, wz0 + fr),
             (xb - fr, HY0 + 0.13, wz1 - fr), (xa + fr, HY0 + 0.13, wz1 - fr), 'glass', (0, -1, 0))
        n = 26
        for k in range(n):
            zc = wz0 + 0.08 + (wz1 - wz0 - 0.16) * k / (n - 1)
            PN = box(xa + 0.02, -0.032, -0.0025, xb - 0.02, 0.032, 0.0025)
            add('blinds', xform(PN, T(0, HY0 + WT + 0.06, zc) @ R('x', math.radians(-38))), 'slat')
        slab('blinds', xa, HY0 + WT + 0.02, wz1 - 0.06, xb, HY0 + WT + 0.10, wz1, 'slat')
    slab('hangar', DOOR[0], HY0, DOOR[2], DOOR[1], HY0 + WT, HZ, 'hwall', fm={'-y': 'hclad'})
    # door track and the parked door leaves (inside, at the sides)
    slab('hangar', DOOR[0] - 0.4, HY0 + WT, DOOR[2], DOOR[1] + 0.4, HY0 + WT + 0.25, DOOR[2] + 0.35, 'truss')
    # other walls
    slab('hangar', HX0 - WT, HY0, 0, HX0, HY1, HZ, 'hwall', fm={'-x': 'hclad'})
    slab('hangar', HX1, HY0, 0, HX1 + WT, HY1, HZ, 'hwall', fm={'+x': 'hclad'})
    slab('hangar', HX0 - WT, HY1, 0, HX1 + WT, HY1 + WT, HZ, 'hwall', fm={'+y': 'hclad'})
    # roof with skylight strips (open to the sky in Blender)
    ys = [HY0]
    for yc in SKY_Y:
        ys += [yc - 1.5, yc + 1.5]
    ys.append(HY1 + WT)
    for y0, y1 in zip(ys[0::2], ys[1::2]):
        slab('hangar', HX0 - WT, y0, HZ, HX1 + WT, y1, HZ + 0.4, 'hroof', fm={'+z': 'hclad'})
    for yc in SKY_Y:
        for sgn in (-1, 1):
            slab('hangar', HX0, yc + sgn * 1.5 - (0.05 if sgn > 0 else 0.0) , HZ - 0.5, HX1, yc + sgn * 1.5 + (0.0 if sgn > 0 else 0.05), HZ, 'truss')
        if not BLENDER_RUN:
            add('skyl', box(HX0, yc - 1.5, HZ + 0.38, HX1, yc + 1.5, HZ + 0.40), 'skylight')
    # roof trusses across x
    for x in np.arange(-32.0, 33.0, 8.0):
        slab('hangar', x - 0.12, HY0 + WT, HZ - 1.2, x + 0.12, HY1, HZ - 0.9, 'truss')
        slab('hangar', x - 0.05, HY0 + WT, HZ - 0.9, x + 0.05, HY1, HZ - 0.5, 'truss')
    # exterior: vertical cladding ribs on the south face (1 mm clear of the wall)
    for x in np.arange(HX0 + 0.5, HX1, 1.0):
        if DOOR[0] - 0.2 < x < DOOR[1] + 0.2:
            z0r = DOOR[2] + 0.1
        elif WIN[0] - 0.1 < x < WIN[1] + 0.1 or -WIN[1] - 0.1 < x < -WIN[0] + 0.1:
            continue
        else:
            z0r = 0.0
        slab('hangar', x - 0.04, HY0 - 0.081, z0r, x + 0.04, HY0 - 0.001, HZ, 'hrib')
    if not BLENDER_RUN:                            # the code renderer's sky dome
        for bb in (box(-800, 800, -40, 800, 802, 400), box(-800, -802, -40, 800, -800, 400), box(-802, -800, -40, -800, 800, 400),
                   box(800, -800, -40, 802, 800, 400), box(-800, -800, 398, 800, 800, 400)):
            add('skybox', bb, 'sky')


# ------------------------------------------------------------------------------------------- the factory corner
MX0, MX1, MY0, MY1 = -35.6, -34.4, 27.0, 27.7      # heading machine footprint
CAV = (-35.45, -34.55, 27.03, 27.62, 0.90, 1.22)   # the x-ray cavity x0, x1, y0, y1, z0, z1
WX = -35.0                                         # wire axis x
DY = 27.33                                         # mechanism plane (y)
GZ = 1.100                                         # guide tube tip
LS = G + TAIL_L + 0.0049                           # slug length (18.5 mm)
XD = WX + 0.045                                    # die axis x
ZD = 1.040                                         # die face (jaw tops)
ZSTOP = ZD - (G + TAIL_L)                          # stop plate top
COIL_C, COIL_RO, COIL_RI, COIL_W = (-37.05, DY, 0.62), 0.30, 0.17, 0.16
PUL_C, PUL_R = (WX - 0.08, DY, 1.40), 0.08
TRAY = (-35.22, -34.78, 26.52, 26.86, 0.80, 0.86)  # x0, x1, y0, y1, z0 (bottom), z1 (rim)


def build_coil():
    th = np.linspace(0, 2 * PI, 220)
    ys = np.linspace(-COIL_W / 2, COIL_W / 2, 48)
    cx, cy, cz = COIL_C
    V = np.zeros((len(th), len(ys), 3))
    for i, a in enumerate(th):
        for j, y in enumerate(ys):
            r = COIL_RO - 0.0032 + 0.0032 * abs(math.sin(PI * (y / 0.0068 + a / (2 * PI))))
            V[i, j] = (cx + r * math.cos(a), cy + y, cz + r * math.sin(a))
    add('hm_coil', grid_tris(V, closed_u=True), 'wire')
    for sgn in (-1, 1):                               # the coil's side faces: concentric turns
        rr = np.linspace(COIL_RI, COIL_RO - 0.0032, 22)
        Vs = np.zeros((len(th), len(rr), 3))
        for i, a in enumerate(th):
            for j, r in enumerate(rr):
                Vs[i, j] = (cx + r * math.cos(a), cy + sgn * (COIL_W / 2 - 0.0015 + 0.0015 * abs(math.sin(PI * r / 0.0068))), cz + r * math.sin(a))
        add('hm_coil', grid_tris(Vs, closed_u=True), 'wire')
    # reel: side plates, hub and a stand
    for sgn in (-1, 1):
        y = cy + sgn * (COIL_W / 2 + 0.012)
        PN = lathe(rk.rprof(COIL_RI + 0.035, -0.006, 0.006, 0.004), 40)
        add('hm_reel', xform(PN, T(cx, y, cz) @ R('x', PI / 2)), 'mach_b')
    add('hm_reel', xform(lathe([(COIL_RI, -COIL_W / 2 - 0.01), (COIL_RI, COIL_W / 2 + 0.01)], 40), T(cx, cy, cz) @ R('x', PI / 2)), 'steel')
    add('stand', xform(lathe([(0.03, -0.16), (0.03, 0.16)], 16), T(cx, cy, cz) @ R('x', PI / 2)), 'steel')
    for sgn in (-1, 1):
        y = cy + sgn * 0.15
        add('stand', tube([(cx - 0.28, y, 0.02), (cx, y, cz), (cx + 0.28, y, 0.02)], 0.022, 10), 'mach')
    add('stand', box(cx - 0.34, cy - 0.20, 0.0, cx + 0.34, cy + 0.20, 0.03), 'mach')
    # the wire's run: from the top of the coil over the guide pulley into the machine
    a0 = math.atan2(PUL_C[2] + PUL_R - (cz + COIL_RO), PUL_C[0] - cx)
    pts = [(cx, cy, cz + COIL_RO - 0.003)]
    pts += [(PUL_C[0] - PUL_R * math.sin(a0), cy, PUL_C[2] + PUL_R * math.cos(a0))]
    for k in range(1, 9):
        a = -a0 + (PI / 2 + a0) * k / 8
        pts.append((PUL_C[0] + PUL_R * math.sin(a), cy, PUL_C[2] + PUL_R * math.cos(a)))
    pts.append((WX, cy, 1.30))
    pts.append((WX, cy, GZ + 0.02))
    add('hm_wire', tube(pts, RV_R, 10, caps=False), 'wire')
    add('hm_pulley', xform(lathe([(0, -0.012), (PUL_R - 0.004, -0.012), (PUL_R + 0.006, -0.010), (PUL_R - 0.002, 0.0),
                                  (PUL_R + 0.006, 0.010), (PUL_R - 0.004, 0.012), (0, 0.012)], 36),
                           T(*PUL_C) @ R('x', PI / 2)), 'steel')
    add('hm_pulley', xform(box(-0.01, -0.01, -0.01, 0.01, 0.01, 0.01), T(*PUL_C)), 'mach_b')
    slab('hm_body', PUL_C[0] - 0.012, DY + 0.016, 1.30, PUL_C[0] + 0.012, DY + 0.028, PUL_C[2], 'mach_b')
    for k, dx in enumerate((-0.026, 0.026)):           # feed rollers pinching the wire above the machine
        add(f'hm_roll{k}', xform(lathe(rk.rprof(0.022, -0.012, 0.012, 0.004), 28), T(WX + dx - (0.0032 if dx > 0 else -0.0032) * 0, DY, 1.335) @ R('x', PI / 2)), 'rubber')
    slab('hm_body', WX - 0.06, DY + 0.014, 1.30, WX + 0.06, DY + 0.030, 1.37, 'mach_b')


def jaw(inst, x0, x1, m='steel'):
    slab(inst, x0, DY - 0.020, ZSTOP, x1, DY + 0.020, ZD, m, skip=('-z',), fm={'+z': 'steel'})


PUNCH_R = 0.013


def punch_profile():
    """Punch (bottom up): the cup's apex, out along the cup to the rim, up the outside, to the top."""
    pts = []
    for k in range(0, 11):
        f = (1 - k / 10) * PI / 2
        pts.append((HEAD_A * math.cos(f) ** 0.9, HEAD_LIFT + HEAD_H * math.sin(f)))
    pts += [(PUNCH_R - 0.0008, 0.0), (PUNCH_R, 0.0008), (PUNCH_R, 0.060), (0.0, 0.060)]
    return pts


def build_punch(z_rim):
    """Cut-in-half punch: back half with its own cut face (the cup is open), front half fades with the cover."""
    prof = [(r, z + z_rim) for r, z in punch_profile()]
    add('hm_punch_b', lathe(prof, 28, (XD, DY), 0.0, PI), 'steel')
    add('hm_punch_f', lathe(prof, 28, (XD, DY), PI, 2 * PI), 'die_f')
    za = z_rim + HEAD_LIFT + HEAD_H
    zs = [z_rim + HEAD_LIFT + HEAD_H * math.sin(k / 10 * PI / 2) for k in range(0, 11)]
    ri = [HEAD_A * math.cos(k / 10 * PI / 2) ** 0.9 for k in range(0, 11)]
    for sgn in (-1, 1):                               # the cup's side walls (annulus strips)
        V = np.zeros((len(zs) + 1, 2, 3))
        V[0] = [(XD + sgn * (PUNCH_R - 0.0008), DY, z_rim), (XD + sgn * PUNCH_R, DY, z_rim)]
        for i, (z, r) in enumerate(zip(zs, ri)):
            V[i + 1] = [(XD + sgn * max(r, 0.0), DY, z), (XD + sgn * PUNCH_R, DY, z)]
        Nn = np.zeros_like(V); Nn[..., 1] = -1
        add('hm_punch_b', grid_tris(V, Nn), 'scut')
    quad('hm_punch_b', (XD - PUNCH_R, DY, za), (XD + PUNCH_R, DY, za), (XD + PUNCH_R, DY, z_rim + 0.060), (XD - PUNCH_R, DY, z_rim + 0.060),
         'scut', (0, -1, 0))
    # the ram above it (back half and front half)
    add('hm_punch_b', lathe([(0.018, z_rim + 0.060), (0.018, z_rim + 0.16)], 24, (XD, DY), 0.0, PI), 'steel_d')
    add('hm_punch_f', lathe([(0.018, z_rim + 0.060), (0.018, z_rim + 0.16)], 24, (XD, DY), PI, 2 * PI), 'die_f')
    quad('hm_punch_b', (XD - 0.018, DY, z_rim + 0.060), (XD + 0.018, DY, z_rim + 0.060), (XD + 0.018, DY, z_rim + 0.16),
         (XD - 0.018, DY, z_rim + 0.16), 'scut', (0, -1, 0))


SLUG_STAGES = 9
POUR_AT = []
PUNCH_UP = 0.075                                   # punch rim height above the die face when raised


def build_machine():
    x0, x1, y0, y1 = MX0, MX1, MY0, MY1
    cx0, cx1, cy0, cy1, cz0, cz1 = CAV
    slab('hm_body', x0 - 0.02, y0 - 0.02, 0.0, x1 + 0.02, y1 + 0.02, 0.08, 'steel_d')                     # plinth
    slab('hm_body', x0, y0, 0.08, x1, y1, cz0, 'mach', skip=('-z',))                                        # lower body
    slab('hm_body', x0, y0, cz1, x1, y1, 1.30, 'mach', skip=('-z',), fm={})                                 # top block
    quad('hm_body', (cx0, cy0, cz1), (cx0, cy1, cz1), (cx1, cy1, cz1), (cx1, cy0, cz1), 'mach_in', (0, 0, -1))
    slab('hm_body', x0, y0, cz0, cx0, y1, cz1, 'mach', skip=('-z', '+z'), fm={'+x': 'mach_in'})             # side columns
    slab('hm_body', cx1, y0, cz0, x1, y1, cz1, 'mach', skip=('-z', '+z'), fm={'-x': 'mach_in'})
    slab('hm_body', cx0, cy1, cz0, cx1, y1, cz1, 'mach', skip=('-z', '+z', '-x', '+x'), fm={'-y': 'mach_in'})  # back wall
    slab('hm_body', cx0, y0 + 0.001, cz0 - 0.001, cx1, cy0, cz0, 'mach', skip=('-z', '+z', '-x', '+x', '+y'))   # sill lip
    slab('hm_body', x0 - 0.001, y0 - 0.012, 0.70, x1 + 0.001, y0, 0.78, 'mach_b', skip=('+y',))             # blue band
    slab('hm_body', x0 + 0.08, y0 - 0.008, 0.18, x0 + 0.56, y0, 0.62, 'mach', skip=('+y',))                 # door panels
    slab('hm_body', x0 + 0.64, y0 - 0.008, 0.18, x1 - 0.08, y0, 0.62, 'mach', skip=('+y',))
    for xh in (x0 + 0.50, x0 + 0.70):
        slab('hm_body', xh - 0.006, y0 - 0.03, 0.36, xh + 0.006, y0 - 0.008, 0.46, 'steel')
    add('hm_body', xform(lathe(rk.rprof(0.022, 0.0, 0.012, 0.004), 20), T(x1 - 0.12, y0 - 0.002, 1.08) @ R('x', -PI / 2)), 'bin_c')
    add('hm_body', xform(lathe(rk.rprof(0.016, 0.0, 0.010, 0.003), 20), T(x1 - 0.12, y0 - 0.002, 0.98) @ R('x', -PI / 2)), 'gun_b')
    # the x-ray cover (fades) with a frame
    slab('hm_cover', cx0, y0, cz0, cx1, y0 + 0.006, cz1, 'hm_cover', skip=('+y',))
    # mechanism
    add('hm_guide', lathe([(0.010, GZ), (0.010, cz1)], 20, (WX, DY)), 'steel')
    add('hm_guide', lathe([(RV_R + 0.0002, GZ), (0.010, GZ)], 20, (WX, DY)), 'steel_d')
    slab('hm_guide', WX - 0.024, DY + 0.010, GZ + 0.03, WX + 0.024, cy1, GZ + 0.05, 'steel_d')
    slab('hm_guide', WX - 0.04, DY + 0.020, ZSTOP - 0.04, XD + 0.04, cy1, ZSTOP, 'steel_d')                  # bed
    slab('hm_stop', XD - 0.03, DY - 0.022, ZSTOP - 0.03, XD + 0.03, DY + 0.020, ZSTOP, 'steel')              # stop plate
    jaw('hm_jaw_l', XD - 0.030, XD - RV_R - 0.00005)
    jaw('hm_jaw_r', XD + RV_R + 0.00005, XD + 0.030)
    slab('hm_cutter', WX - 0.030, DY - 0.012, GZ - LS + 0.0005, WX - RV_R - 0.0003, DY + 0.012, GZ - 0.0012, 'steel')
    slab('hm_cutter', WX - 0.060, DY - 0.008, GZ - LS + 0.003, WX - 0.030, DY + 0.008, GZ - 0.004, 'steel_d')
    build_punch(ZD + PUNCH_UP)
    # the fed wire end (slides down out of the guide), then the slug stages and the hero rivet
    add('hm_wend', lathe([(RV_R, GZ - LS), (RV_R, GZ + 0.004)], 16, (WX, DY)) , 'wire')
    add('hm_wend', lathe([(0.0, GZ - LS), (RV_R - 0.0004, GZ - LS), (RV_R, GZ - LS + 0.0004)], 16, (WX, DY)), 'wire')
    for k in range(SLUG_STAGES):
        u = k / (SLUG_STAGES - 1)
        add(f'hm_slug{k}', lathe(slug_profile(ZD, u), 24, (XD, DY)), 'rivet' if k else 'wire')
    # nail ghost around the hero rivet (built at the die; it rides the hero's transform)
    pt, body = nail_profile(ZD)
    add('gh_nail', lathe([(r * 1.07 + 0.0002, z) for r, z in body], 24, (XD, DY)), 'ghost')
    add('gh_point', lathe(pt, 24, (XD, DY)), 'ghost_pt')
    # chute and tray with a PACKED pile of rivets, on a small white stand
    tx0, tx1, ty0, ty1, tz0, tz1 = TRAY
    slab('tray', tx0, ty0, tz0, tx1, ty1, tz0 + 0.004, 'tray')
    for (a, b, c, d) in ((tx0, ty0, tx1, ty0 + 0.003), (tx0, ty1 - 0.003, tx1, ty1), (tx0, ty0 + 0.003, tx0 + 0.003, ty1 - 0.003),
                         (tx1 - 0.003, ty0 + 0.003, tx1, ty1 - 0.003)):
        slab('tray', a, b, tz0 + 0.004, c, d, tz1, 'tray')
    slab('stand', tx0 - 0.03, ty0 - 0.03, tz0 - 0.03, tx1 + 0.03, ty1 + 0.03, tz0, 'mach')
    for (lx, ly) in ((tx0, ty0), (tx1 - 0.03, ty0), (tx0, ty1 - 0.03), (tx1 - 0.03, ty1 - 0.03)):
        slab('stand', lx, ly, 0.0, lx + 0.03, ly + 0.03, tz0 - 0.03, 'mach')
    rng = np.random.default_rng(5)
    for k in range(520):
        x = rng.uniform(tx0 + 0.012, tx1 - 0.012); y = rng.uniform(ty0 + 0.012, ty1 - 0.012)
        dx = (x - (tx0 + tx1) / 2) / ((tx1 - tx0) / 2); dy = (y - (ty0 + ty1) / 2) / ((ty1 - ty0) / 2)
        hz = tz0 + 0.008 + 0.032 * max(0.0, 1 - 0.55 * dx * dx - 0.55 * dy * dy) * rng.uniform(0.55, 1.0)
        M = T(x, y, hz) @ R('z', rng.uniform(0, 2 * PI)) @ R('x', rng.uniform(0.9, 2.2)) @ T(0, 0, 0.0015)
        full_rivet('tr_pile', 0.0, 0.0, G, ('ano_g', 'ano_b', 'ano_v', 'rivet')[k % 4], u=0.0, n=8, M=M, lite=True)
    # rivets that pour into the tray (each built where it lands)
    for k in range(POUR_N):
        x = rng.uniform(tx0 + 0.05, tx1 - 0.05); y = rng.uniform(ty0 + 0.05, ty1 - 0.05)
        POUR_AT.append((x, y))
        M = T(x, y, tz0 + 0.040 + 0.004 * (k % 3)) @ R('z', rng.uniform(0, 2 * PI)) @ R('x', PI / 2 + rng.uniform(-0.3, 0.3)) @ T(0, 0, 0.0015)
        full_rivet(f'tr_r{k}', 0.0, 0.0, G, ('ano_g', 'ano_b', 'ano_v')[k % 3], u=0.0, n=14, M=M)
    # the shelf of coloured rivet bins behind the machine (colour from filled storage)
    sx0, sx1, sy = -38.6, -33.4, 29.6
    for z in (0.0, 0.55, 1.10, 1.65):
        slab('shelf', sx0, sy, z + 0.42 if z else 0.06, sx1, sy + 0.45, (z + 0.42 if z else 0.06) + 0.03, 'frame')
    for x in (sx0, sx1 - 0.04):
        slab('shelf', x, sy, 0.0, x + 0.04, sy + 0.45, 2.10, 'jig')
    bins = ('bin_b', 'bin_w', 'bin_s', 'bin_c', 'bin_w', 'bin_b', 'bin_s', 'bin_w')
    for row, zb in enumerate((0.09, 0.45, 1.00, 1.55)):
        for k in range(8):
            bx = sx0 + 0.10 + k * 0.63
            m = bins[(k + row * 3) % len(bins)]
            slab('bins', bx, sy + 0.04, zb, bx + 0.55, sy + 0.42, zb + 0.30, m, fm={'+z': 'mach_in'})
            slab('bins', bx + 0.04, sy + 0.02, zb + 0.04, bx + 0.30, sy + 0.04 - 0.001, zb + 0.20, m)
            for j in range(10):
                M = T(bx + 0.06 + 0.043 * j, sy + 0.23, zb + 0.30 - 0.002) @ R('z', 0.3 * j) @ R('x', PI / 2 * (j % 2)) @ T(0, 0, -(G + TAIL_L) / 2)
                full_rivet('bins', 0.0, 0.0, G, ('ano_g', 'ano_b', 'ano_v', 'rivet')[(k + row) % 4], u=0.0, n=6, M=M, lite=True)


# ------------------------------------------------------------------------------------------- the wing workstation
PX0, PX1, PY0, PY1 = 8.0, 11.4, 28.6, 30.8         # wing-skin panel
ZS = 1.750                                         # skin top (sheet 1: ZS - T1 .. ZS; sheet 2 below it)
XJ, YJ = 10.80, 28.95                              # the joint (rivet axis); the x-ray cut plane is y = YJ
DBL = 0.025                                        # doubler half width (y)
RIBS = (8.15, 9.15, 10.15, 11.25)
SQ_STAGES = 41
LOC = 0.05                                         # local half size around the hole (x)


def holed(inst, z0, z1, ay, side, m, cut_m, hole=True):
    """The plate around the hole: a rectangle (x XJ +- LOC, y from YJ to YJ +- ay) with a half hole on the cut line."""
    sg = 1 if side == 'b' else -1
    a_c = math.atan2(ay, LOC)
    ths = sorted(set(list(np.linspace(0, PI, 31)) + [a_c, PI - a_c]))
    if sg < 0:
        ths = [-t for t in ths]
    def bnd(t):
        c, s_ = math.cos(t), math.sin(t)
        k = min(LOC / max(abs(c), 1e-9), ay / max(abs(s_), 1e-9))
        return np.array([XJ + c * k, YJ + s_ * k])
    rr = HOLE_R if hole else 0.0
    for z, nz in ((z1, 1.0), (z0, -1.0)):
        V = np.zeros((len(ths), 4, 3))
        for i, t in enumerate(ths):
            p0 = np.array([XJ + rr * math.cos(t), YJ + rr * math.sin(t)]); p1 = bnd(t)
            for j in range(4):
                q = p0 + (p1 - p0) * (j / 3)
                V[i, j] = (q[0], q[1], z)
        Nn = np.zeros_like(V); Nn[..., 2] = nz
        add(inst, grid_tris(V, Nn), m)
    if hole:
        a0, a1 = (0.0, PI) if sg > 0 else (PI, 2 * PI)
        PN = lathe([(HOLE_R, z1), (HOLE_R, z0)], 24, (XJ, YJ), a0, a1)
        P_, N_ = PN
        add(inst, (P_, -N_), m)                     # the hole wall faces the axis
    if sg > 0 and cut_m:
        for xa, xb in ((XJ - LOC, XJ - rr), (XJ + rr, XJ + LOC)):
            quad(inst, (xa, YJ, z0), (xb, YJ, z0), (xb, YJ, z1), (xa, YJ, z1), cut_m, (0, -1, 0))


def sheet(prefix, z0, z1, ya, yb, m, mf, cut_m):
    """A sheet from y = ya to yb split on the cut line into a back piece (with the cut face) and a front piece."""
    ay_b, ay_f = min(LOC, yb - YJ), min(LOC, YJ - ya)
    # back
    slab(prefix + '_b', PX0, YJ, z0, XJ - LOC, yb, z1, m, skip=('+x',), fm={'-y': cut_m})
    slab(prefix + '_b', XJ + LOC, YJ, z0, PX1, yb, z1, m, skip=('-x',), fm={'-y': cut_m})
    if YJ + ay_b < yb - 1e-6:
        slab(prefix + '_b', XJ - LOC, YJ + ay_b, z0, XJ + LOC, yb, z1, m, skip=('-x', '+x', '-y'))
    holed(prefix + '_b', z0, z1, ay_b, 'b', m, cut_m)
    # front (fades in x-ray)
    slab(prefix + '_f', PX0, ya, z0, XJ - LOC, YJ, z1, mf, skip=('+x', '+y'))
    slab(prefix + '_f', XJ + LOC, ya, z0, PX1, YJ, z1, mf, skip=('-x', '+y'))
    if YJ - ay_f > ya + 1e-6:
        slab(prefix + '_f', XJ - LOC, ya, z0, XJ + LOC, YJ - ay_f, z1, mf, skip=('-x', '+x', '+y'))
    holed(prefix + '_f', z0, z1, ay_f, 'f', mf, None)


def plug(prefix, z0, z1, cut_m, m, mf):
    r = HOLE_R - 0.00003
    prof = [(0.0, z0), (r, z0), (r, z1), (0.0, z1)]
    half(prefix + '_b', XJ, YJ, prof, m, 'b', cut_m, n=20)
    half(prefix + '_f', XJ, YJ, prof, mf, 'f', n=20)


def build_joint():
    """Sheet 1 (the skin), sheet 2 (the doubler), the hole plugs, the rivet (halves) and its squash stages."""
    sheet('sk', ZS - T1, ZS, PY0, PY1, 'alu', 'alu_f', 'cut1')
    sheet('db', ZS - G, ZS - T1, YJ - DBL, YJ + DBL, 'dbl', 'dbl_f', 'cut2')
    plug('plug1', ZS - T1, ZS, 'cut1', 'alu', 'alu_f')
    plug('plug2', ZS - G, ZS - T1, 'cut2', 'dbl', 'dbl_f')
    half('rv_top_b', XJ, YJ, top_profile(ZS), 'rivet', 'b', 'rcut', n=28)
    half('rv_top_f', XJ, YJ, top_profile(ZS), 'riv_f', 'f', n=28)
    half('rv_topsw_b', XJ, YJ, top_profile(ZS, swell=1.0), 'rivet', 'b', 'rcut', n=28)
    half('rv_topsw_f', XJ, YJ, top_profile(ZS, swell=1.0), 'riv_f', 'f', n=28)
    for k in range(SQ_STAGES):
        u = k / (SQ_STAGES - 1)
        prof = tail_profile(ZS, u)
        half(f'rv_tail{k}_b', XJ, YJ, prof, 'rivet', 'b', 'rcut', n=28)
        half(f'rv_tail{k}_f', XJ, YJ, prof, 'riv_f', 'f', n=28)
    # the ghost rivet (bucked) for "can't come out either way", and the contact flashes
    full_rivet('gh_rivet', XJ, YJ, ZS, 'ghost_r', u=1.0, n=28)
    for nm, z, r0, r1 in (('fl_tail', ZS - G - 0.0002, RV_R * 1.1, RV_R * BUCK_K * 1.12), ('fl_head', ZS + 0.0002, RV_R * 1.1, HEAD_A * 1.02)):
        add(nm, lathe([(r0, z - 0.0003), (r1, z - 0.0003), (r1, z + 0.0003), (r0, z + 0.0003)], 28, (XJ, YJ), PI, 2 * PI), 'coral')


def build_panel():
    """The open wing-skin panel on its jig: skin + doubler (split for the x-ray), ribs, rear spar, posts, rows of rivets."""
    build_joint()
    for x in RIBS:
        slab('wp_ribs', x - 0.0015, PY0 + 0.01, ZS - T1 - 0.12, x + 0.0015, PY1 - 0.01, ZS - T1 - 0.0004, 'primer')
        slab('wp_ribs', x - 0.012, PY0 + 0.01, ZS - T1 - 0.12, x + 0.012, PY1 - 0.01, ZS - T1 - 0.117, 'primer')
    slab('wp_ribs', PX0 + 0.02, 30.598, ZS - T1 - 0.15, PX1 - 0.02, 30.602, ZS - T1 - 0.0004, 'primer')
    for (x, y) in ((RIBS[0], PY0 + 0.12), (RIBS[0], PY1 - 0.12), (RIBS[-1], PY0 + 0.12), (RIBS[-1], PY1 - 0.12)):
        slab('wp_jig', x - 0.04, y - 0.04, 0.03, x + 0.04, y + 0.04, ZS - T1 - 0.12 - 0.0005, 'jig')
        slab('wp_jig', x - 0.16, y - 0.16, 0.0, x + 0.16, y + 0.16, 0.03, 'jig')
    slab('wp_jig', RIBS[0] - 0.03, PY0 + 0.10, 0.40, RIBS[-1] + 0.03, PY0 + 0.14, 0.46, 'jig')
    slab('wp_jig', RIBS[0] - 0.03, PY1 - 0.14, 0.40, RIBS[-1] + 0.03, PY1 - 0.10, 0.46, 'jig')
    # rows of finished rivets: the second doubler row (behind the cut), the joint row (away from the joint), rib rows
    pts = [(x, YJ + 0.016) for x in np.arange(PX0 + 0.04, PX1 - 0.03, 0.025)]
    pts += [(x, YJ) for x in np.arange(PX0 + 0.0525, PX1 - 0.03, 0.025) if abs(x - XJ) > 0.07]
    for xr in RIBS:
        pts += [(xr, y) for y in np.arange(PY0 + 0.05, PY1 - 0.04, 0.03) if abs(y - YJ) > 0.04]
    pts += [(x, 30.60) for x in np.arange(PX0 + 0.05, PX1 - 0.04, 0.03)]
    for (x, y) in pts:
        add('wp_rivets', lathe(lite_profile(ZS, 1.0), 10, (x, y)), 'rivet')
    # step platform for the technician (south of the panel)
    px0, px1, py0, py1, pz = 10.40, 11.20, 27.70, 28.42, 0.55
    slab('wp_plat', px0, py0, pz - 0.04, px1, py1, pz, 'plat', fm={'+z': 'plat_t'})
    for (x, y) in ((px0, py0), (px1 - 0.05, py0), (px0, py1 - 0.05), (px1 - 0.05, py1 - 0.05)):
        slab('wp_plat', x, y, 0.0, x + 0.05, y + 0.05, pz - 0.04, 'jig')
    for x in (px0 + 0.02, px1 - 0.02):
        add('wp_plat', tube([(x, py0 + 0.05, pz), (x, py0 + 0.05, pz + 0.95), (x, py1 - 0.30, pz + 0.95)], 0.016, 10), 'jig')
    for k in range(2):                              # two steps up from the south
        z = 0.18 + 0.18 * k
        slab('wp_plat', px0 + 0.06, py0 - 0.30 + 0.15 * k, z - 0.03, px1 - 0.06, py0 - 0.15 + 0.15 * k, z, 'plat', fm={'+z': 'plat_t'})
    for x in (px0 + 0.06, px1 - 0.10):
        slab('wp_plat', x, py0 - 0.30, 0.0, x + 0.04, py0, 0.36, 'jig')


# ------------------------------------------------------------------------------------------- tools
def build_drill():
    """Drill bit (fluted), its chuck and a pistol drill body; built with the bit tip at the skin top."""
    zt = ZS
    th = np.linspace(0, 2 * PI, 40, endpoint=False)
    zs = np.linspace(0, 0.050, 60)
    Rb = HOLE_R - 0.00005
    V = np.zeros((len(th), len(zs), 3))
    for i, a in enumerate(th):
        for j, z in enumerate(zs):
            ph_ = z * 2 * PI / 0.020
            r = Rb * (0.80 + 0.20 * abs(math.cos(a - ph_)) ** 0.6)
            r *= min(1.0, 0.05 + z / 0.0020)
            V[i, j] = (XJ + r * math.cos(a), YJ + r * math.sin(a), zt + z)
    add('dr_bit', grid_tris(V, closed_u=True), 'steel')
    add('dr_bit', lathe([(0.0, zt + 0.050), (Rb * 0.95, zt + 0.050)], 20, (XJ, YJ)), 'steel')
    add('dr_body', lathe(rk.rprof(0.011, zt + 0.050, zt + 0.085, 0.003), 24, (XJ, YJ)), 'steel_d')
    add('dr_body', lathe(rk.rprof(0.024, zt + 0.085, zt + 0.25, 0.008), 28, (XJ, YJ)), 'gun')
    add('dr_body', lathe(rk.rprof(0.027, zt + 0.15, zt + 0.17, 0.004), 28, (XJ, YJ)), 'gun_b')
    add('dr_body', tube([(XJ, YJ - 0.01, zt + 0.21), (XJ, YJ - 0.10, zt + 0.17), (XJ, YJ - 0.13, zt + 0.10)], 0.017, 12), 'gun_b')
    add('dr_body', tube([(XJ, YJ - 0.13, zt + 0.10), (XJ, YJ - 0.20, zt + 0.02), (XJ + 0.05, YJ - 0.40, zt - 0.20)], 0.007, 8), 'hose')


SET_R = 0.0065


def build_gun():
    """Rivet gun: the set (cut in half for the x-ray), barrel, handle; built with the set on the head's apex."""
    za = ZS + HEAD_LIFT + HEAD_H
    prof = [(0.0, za), (SET_R - 0.001, za), (SET_R, za + 0.001), (SET_R, za + 0.045), (0.0, za + 0.045)]
    half('gn_set_b', XJ, YJ, prof, 'steel', 'b', 'scut', n=24)
    half('gn_set_f', XJ, YJ, prof, 'set_f', 'f', n=24)
    add('gn_body', lathe(rk.rprof(0.016, za + 0.045, za + 0.07, 0.003), 24, (XJ, YJ)), 'steel_d')
    add('gn_body', lathe(rk.rprof(0.028, za + 0.07, za + 0.25, 0.009), 28, (XJ, YJ)), 'gun')
    add('gn_body', lathe(rk.rprof(0.030, za + 0.11, za + 0.13, 0.004), 28, (XJ, YJ)), 'gun_b')
    add('gn_body', tube([(XJ, YJ - 0.01, za + 0.23), (XJ, YJ - 0.11, za + 0.20), (XJ, YJ - 0.14, za + 0.12)], 0.019, 12), 'gun_b')
    add('gn_body', tube([(XJ, YJ - 0.14, za + 0.12), (XJ, YJ - 0.22, za + 0.03), (XJ + 0.06, YJ - 0.45, ZS - 0.25)], 0.008, 8), 'hose')


BAR = (0.11, 0.034, 0.032)                         # bucking bar x, y, z


def build_bar():
    """The bucking bar, built with its top face on the raw tail's end."""
    zt = ZS - G - TAIL_L
    bx, by, bz = BAR
    add('bk_bar', rbox((XJ + 0.025, YJ + 0.004, zt - bz / 2), (bx, by, bz), 0.004), 'steel_d')


# ------------------------------------------------------------------------------------------- explainer graphics
def arrow(inst, base, d, L, r, m, head=0.4):
    """A flat-shaded 3D arrow from base along unit d (length L, shaft radius r)."""
    d = np.asarray(d, float); d /= np.linalg.norm(d)
    b = np.asarray(base, float)
    hl = L * head
    prof = [(0.0, 0.0), (r, 0.0), (r, L - hl), (r * 2.6, L - hl), (0.0, L)]
    PN = lathe(prof, 18)
    z = np.array([0, 0, 1.0])
    ax = np.cross(z, d)
    if np.linalg.norm(ax) < 1e-8:
        Rm = np.eye(4) if d[2] > 0 else R('x', PI)
    else:
        ang = math.acos(max(-1, min(1, float(np.dot(z, d)))))
        ax /= np.linalg.norm(ax)
        K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
        Rm = np.eye(4); Rm[:3, :3] = np.eye(3) + math.sin(ang) * K + (1 - math.cos(ang)) * K @ K
    add(inst, xform(PN, T(*b) @ Rm), m)


def build_graphics():
    zt = ZS - G
    # hammer pulses (amber, from above, either side of the set) and the bar's push (blue, from below)
    for sgn in (-1, 1):
        arrow('ga_amber', (XJ + sgn * 0.0125, YJ - 0.004, ZS + 0.016), (0, 0, -1), 0.011, 0.0011, 'amber')
        arrow('ga_blue', (XJ + sgn * 0.0125, YJ - 0.004, zt - 0.018), (0, 0, 1), 0.011, 0.0011, 'blueglow')
    # clamp: pressure cones under each head through both sheets (flat, just in front of the cut face)
    yb = YJ - 0.00035
    for sgn in (-1, 1):
        for (za, zb, wa, wb) in ((ZS, ZS - G, HEAD_A, HEAD_A + 0.0060), (ZS - G, ZS, RV_R * BUCK_K * 1.06, RV_R * BUCK_K * 1.06 + 0.0060)):
            pa = (XJ + sgn * HOLE_R, yb, za); pb = (XJ + sgn * wa, yb, za); pc = (XJ + sgn * wb, yb, zb); pd = (XJ + sgn * HOLE_R, yb, zb)
            if sgn > 0:
                quad('gp_cone', pa, pb, pc, pd, 'blueglow', (0, -1, 0))
            else:
                quad('gp_cone', pb, pa, pd, pc, 'blueglow', (0, -1, 0))
        arrow('gp_arrow', (XJ + sgn * 0.0085, YJ - 0.004, ZS + 0.013), (0, 0, -1), 0.008, 0.0009, 'blueglow')
        arrow('gp_arrow', (XJ + sgn * 0.0085, YJ - 0.004, zt - 0.013), (0, 0, 1), 0.008, 0.0009, 'blueglow')
    # the seam between the two sheets on the cut face (fades when they "act as one piece")
    quad('gp_seam', (XJ - 0.05, YJ - 0.0002, ZS - T1 - 0.00012), (XJ - HOLE_R, YJ - 0.0002, ZS - T1 - 0.00012),
         (XJ - HOLE_R, YJ - 0.0002, ZS - T1 + 0.00012), (XJ - 0.05, YJ - 0.0002, ZS - T1 + 0.00012), 'seam2', (0, -1, 0))
    quad('gp_seam', (XJ + HOLE_R, YJ - 0.0002, ZS - T1 - 0.00012), (XJ + 0.05, YJ - 0.0002, ZS - T1 - 0.00012),
         (XJ + 0.05, YJ - 0.0002, ZS - T1 + 0.00012), (XJ + HOLE_R, YJ - 0.0002, ZS - T1 + 0.00012), 'seam2', (0, -1, 0))


SWARF_N = 7


def build_swarf():
    for k in range(SWARF_N):
        pts = []
        rr = 0.0018 + 0.0004 * (k % 3)
        for j in range(40):
            a = j / 39 * 2.4 * 2 * PI
            pts.append((rr * math.cos(a), rr * math.sin(a), 0.0016 * j / 39 * 2.4))
        add(f'sw{k}', xform(tube(pts, 0.00042, 6), T(XJ, YJ, ZS)), 'swarf')


# ------------------------------------------------------------------------------------------- rivet rows on the airliner
HOOK_S, HOOK_XI = 0.70, 0.42                       # the hook rivet on the left (south) wing
GROUPS = []                                         # (piece, glint piece, time, kind) for the cascades
LINES = []                                          # (piece, reveal time) glowing rivet lines in the final wide


def head_mesh(c, n, scale=1.0, nseg=8):
    """A rivet head (dome) at c on a surface with normal n."""
    prof = [(0.0, 0.0), (HEAD_A * scale, 0.0)] + [(HEAD_A * scale * math.cos(f) ** 0.9, HEAD_H * scale * math.sin(f))
                                                  for f in np.linspace(0.25, PI / 2, 4)]
    prof[-1] = (0.0, HEAD_H * scale)
    PN = lathe(prof, nseg)
    z = np.array([0, 0, 1.0]); n = np.asarray(n, float) / np.linalg.norm(n)
    ax = np.cross(z, n); s_ = np.linalg.norm(ax)
    M = np.eye(4)
    if s_ > 1e-8:
        ax /= s_; ang = math.atan2(s_, float(np.dot(z, n)))
        K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
        M[:3, :3] = np.eye(3) + math.sin(ang) * K + (1 - math.cos(ang)) * K @ K
    M[:3, 3] = c
    return xform(PN, M)


def strip(inst, pts, normals, w, m, lift=0.012):
    """A flat strip of width w along a polyline lying on a surface (for the glowing rivet lines)."""
    pts = np.asarray(pts, float); normals = np.asarray(normals, float)
    tg = np.gradient(pts, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True) + 1e-12
    side = np.cross(normals, tg); side /= np.linalg.norm(side, axis=1, keepdims=True) + 1e-12
    base = pts + normals * lift
    V = np.stack([base - side * w / 2, base + side * w / 2], axis=1)
    Nn = np.repeat(normals[:, None, :], 2, axis=1)
    add(inst, grid_tris(V, Nn), m)


def build_plane_rivets():
    # wing (left): spanwise rows at three chord lines + chordwise rib rows near the hook, in 0.6 m groups
    for side in (-1,):
        for xi in (0.17, HOOK_XI, 0.66):
            y0s = np.arange(W_Y0 + 1.6, W_B - 0.3, 0.025)
            for gk in range(int(math.ceil(len(y0s) / 24))):
                seg = y0s[gk * 24:(gk + 1) * 24]
                if not len(seg):
                    continue
                nm = f'wr_{int(xi * 100)}_{gk}'
                for y in seg:
                    s = (y - W_Y0) / (W_B - W_Y0)
                    if xi == HOOK_XI and abs(s - HOOK_S) < 0.0012:
                        continue
                    c = wing_upper(s, xi, side); n = wing_normal(s, xi, side)
                    add(nm, head_mesh(c, n, 1.0, 7), 'rivet')
                    add(nm + 'g', head_mesh(c + n * 0.0004, n, 1.9, 5), 'glint')
                ym = float(np.mean(seg))
                GROUPS.append((nm, nm + 'g', ym, 'wing'))
        for s0 in np.arange(0.06, 0.99, 0.045):
            nm = f'wc_{int(s0 * 1000)}'
            for xi in np.arange(0.08, 0.86, 0.022 / max(0.5, wing_geo(s0)[2]) * 2):
                c = wing_upper(s0, xi, side); n = wing_normal(s0, xi, side)
                add(nm, head_mesh(c, n, 1.0, 7), 'rivet')
            GROUPS.append((nm, None, wing_geo(s0)[0], 'rib'))
    # the hook rivet's hole (a dark disc, covered when the rivet lands)
    c = wing_upper(HOOK_S, HOOK_XI, -1); n = wing_normal(HOOK_S, HOOK_XI, -1)
    add('hook_hole', xform(lathe([(0, 0), (HOLE_R, 0)], 16), _orient(c + n * 0.00006, n)), 'inlet')
    # fuselage (south side): longitudinal rows and circumferential frames, in groups
    th_rows = (PI - 0.52, PI - 0.08, PI + 0.30)
    for ri, th in enumerate(th_rows):
        xs = np.arange(-9.6, 6.4, 0.04)
        for gk in range(int(math.ceil(len(xs) / 14))):
            seg = xs[gk * 14:(gk + 1) * 14]
            nm = f'fr_{ri}_{gk}'
            for x in seg:
                c = fus_pt(x, th); n = (c - np.array([x, 0.0, fus_zc(x)])); n /= np.linalg.norm(n)
                add(nm, head_mesh(c, n, 1.0, 7), 'rivet')
                add(nm + 'g', head_mesh(c + n * 0.0004, n, 1.9, 5), 'glint')
            GROUPS.append((nm, nm + 'g', float(np.mean(seg)), 'fus'))
    for fk, x in enumerate(np.arange(-9.3, 6.4, 0.53)):
        nm = f'ff_{fk}'
        for th in np.arange(PI - 0.95, PI + 0.62, 0.04 / RF):
            c = fus_pt(x, th); n = (c - np.array([x, 0.0, fus_zc(x)])); n /= np.linalg.norm(n)
            add(nm, head_mesh(c, n, 1.0, 7), 'rivet')
            add(nm + 'g', head_mesh(c + n * 0.0004, n, 1.9, 5), 'glint')
        GROUPS.append((nm, nm + 'g', x, 'frame'))
    # glowing rivet lines over the whole airliner (the final wide): fuselage rows + rings, wing spars + ribs
    k = 0
    for th in np.linspace(-PI + 0.25, PI - 0.25, 9):
        for x0, x1 in ((-13.0, -4.0), (-4.0, 4.0), (4.0, 13.0)):
            xs = np.linspace(x0, x1, 30)
            pts = [fus_pt(x, th) for x in xs]; ns = [(p - np.array([p[0], 0.0, fus_zc(p[0])])) / np.linalg.norm(p - np.array([p[0], 0.0, fus_zc(p[0])])) for p in pts]
            strip(f'ln{k}', pts, ns, 0.035, 'rline'); LINES.append((f'ln{k}', abs((x0 + x1) / 2) )); k += 1
    for x in np.arange(-12.5, 13.5, 1.0):
        ths = np.linspace(-PI, PI, 60)
        pts = [fus_pt(x, th) for th in ths]; ns = [(p - np.array([x, 0.0, fus_zc(x)])) / np.linalg.norm(p - np.array([x, 0.0, fus_zc(x)])) for p in pts]
        strip(f'ln{k}', pts, ns, 0.035, 'rline'); LINES.append((f'ln{k}', abs(x))); k += 1
    for side in (-1, 1):
        for xi in (0.15, 0.40, 0.66):
            ss = np.linspace(0.02, 0.98, 40)
            pts = [wing_upper(s, xi, side) for s in ss]; ns = [wing_normal(s, xi, side) for s in ss]
            strip(f'ln{k}', pts, ns, 0.04, 'rline'); LINES.append((f'ln{k}', 3.0)); k += 1
        for s0 in np.linspace(0.05, 0.95, 12):
            xis = np.linspace(0.05, 0.92, 16)
            pts = [wing_upper(s0, xi, side) for xi in xis]; ns = [wing_normal(s0, xi, side) for xi in xis]
            strip(f'ln{k}', pts, ns, 0.04, 'rline'); LINES.append((f'ln{k}', 2.0 + 8.0 * s0)); k += 1


def _orient(c, n):
    z = np.array([0, 0, 1.0]); n = np.asarray(n, float) / np.linalg.norm(n)
    ax = np.cross(z, n); s_ = np.linalg.norm(ax)
    M = np.eye(4)
    if s_ > 1e-8:
        ax /= s_; ang = math.atan2(s_, float(np.dot(z, n)))
        K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
        M[:3, :3] = np.eye(3) + math.sin(ang) * K + (1 - math.cos(ang)) * K @ K
    M[:3, 3] = c
    return M


def build_hook_rivet():
    """The hook rivet: whole, built seated in the wing; the timeline flies it in."""
    c = wing_upper(HOOK_S, HOOK_XI, -1); n = wing_normal(HOOK_S, HOOK_XI, -1)
    prof = tail_profile(0.0, 0.0) + top_profile(0.0)[1:]
    add('hook_rv', xform(lathe(prof, 32), _orient(c, n)), 'rivet')


# ------------------------------------------------------------------------------------------- people
TECH = BUCK = None
TECH_AT = (XJ + 0.02, 28.10, 0.0)
BUCK_AT = (XJ - 0.02, 29.30, 180.0)
OVERALL = (150, 186, 214)


def rv_hair(fig, top=(0.0, 0.0)):
    """A fuller short cut (the kit's 'short' shell reads as a cap from behind)."""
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
            nn = d / r; nn /= np.linalg.norm(nn)
            pos = c + d * r + nn * (0.020 * size)
            td = back - np.dot(back, nn) * nn
            if np.linalg.norm(td) < 1e-3:
                td = np.array([0, 0, -1.0]) - np.dot([0, 0, -1.0], nn) * nn
            td /= np.linalg.norm(td)
            xd = np.cross(td, nn)
            M = np.eye(4); M[:3, 0] = xd; M[:3, 1] = td; M[:3, 2] = nn; M[:3, 3] = pos
            parts.append(xform(ellipsoid((0, 0, 0), (0.030 * size, 0.050 * size, 0.014 * size), 10), M @ R('z', 0.25 * ((k % 3) - 1))))
    for PN in parts:
        add(f'{fig.inst}_head', xform(PN, fig.bind['head']), fig.mats['hair'])


def tech_pose(t, tool=True):
    q = dict(fg.POSES['stand'])
    q.update(spine=26, neck=14, hip_l=12, hip_r=8, knee_l=10, knee_r=6, ankle_l=2, ankle_r=2,
             sh_r=62, sh_r_out=12, elbow_r=58, sh_l=78, sh_l_out=6, elbow_l=46, neck_turn=-6, spine_twist=-4)
    w = math.sin(2 * PI * 0.4 * t)
    q['spine_side'] = 1.5 * w
    if not tool:
        q.update(sh_r=12, sh_l=12, elbow_r=20, elbow_l=20, spine=8, neck=6)
    return q


def buck_pose(t):
    q = dict(fg.POSES['stand'])
    q.update(spine=-6, neck=-22, sh_r=106, sh_l=102, sh_r_out=8, sh_l_out=10, elbow_r=78, elbow_l=82,
             hip_l=4, hip_r=-2, knee_l=6, knee_r=2, neck_turn=8)
    q['spine_side'] = 1.2 * math.sin(2 * PI * 0.33 * t)
    if t > BAR_OFF[1]:
        q.update(sh_r=14, sh_l=12, elbow_r=24, elbow_l=20, neck=-4, spine=2)
    return q


def build_people():
    global TECH, BUCK
    TECH = fg.Person('tech', 'man', look=dict(top=OVERALL, bottom=OVERALL, shoes=(240, 240, 238), hair=(46, 36, 30),
                                               hair_style='short', sleeves='long', skin=(206, 164, 132)))
    TECH.build(tech_pose(0.0), at=TECH_AT, floor=0.55)
    rv_hair(TECH)
    BUCK = fg.Person('buck', 'woman', look=dict(top=OVERALL, bottom=OVERALL, shoes=(240, 240, 238), hair=(70, 46, 32),
                                                 hair_style='bun', sleeves='long', skin=(232, 192, 166)))
    BUCK.build(buck_pose(0.0), at=BUCK_AT)


def build():
    materials()
    rng = np.random.default_rng(11)
    build_site()
    build_plane()
    build_plane_rivets()
    build_hook_rivet()
    build_coil()
    build_machine()
    build_panel()
    build_drill()
    build_gun()
    build_bar()
    build_graphics()
    build_swarf()
    build_people()
    if ph is not None and KIT:
        ph.model('pm_chest', 'metal_tool_chest', at=(12.9, 30.3, 0.0), yaw=-90, height=0.65)
        ph.model('pm_cart', 'industrial_storage_cart', at=(-38.2, 31.4, 0.0), yaw=90, height=1.38)
        ph.model('pm_plant', 'potted_plant_04', at=(-38.9, 26.0, 0.0), yaw=30, height=0.9)
        ph.model('pm_stool', 'metal_stool_02', at=(-33.6, 26.25, 0.0), yaw=15, height=0.46)
        ph.model('pm_box', 'metal_toolbox', at=(12.9, 30.3, 0.65), yaw=-80, height=0.30)
    kit_looks()


# ------------------------------------------------------------------------------------------- camera
def P(x, y, z, yaw, pitch, vf=60.0):
    return dict(pos=(x, y, z), yaw=yaw, pitch=pitch, vf=vf)


def look(x, y, z, tx, ty, tz, vf=60.0):
    dx, dy, dz = tx - x, ty - y, tz - z
    return P(x, y, z, math.degrees(math.atan2(dx, dy)), math.degrees(math.atan2(dz, math.hypot(dx, dy))), vf)


def lookv(p, t, vf):
    return look(p[0], p[1], p[2], t[0], t[1], t[2], vf)


_HP = wing_upper(HOOK_S, HOOK_XI, -1)
_HN = wing_normal(HOOK_S, HOOK_XI, -1)
_HD = wing_upper(HOOK_S - 0.05, HOOK_XI, -1) - wing_upper(HOOK_S + 0.05, HOOK_XI, -1)
_HD = _HD / np.linalg.norm(_HD)
HOOK_A = lookv(_HP - _HD * 0.065 + _HN * 0.022, _HP + _HN * 0.060 + _HD * 0.02, 60)
HOOK_M = lookv(_HP - _HD * 0.10 + _HN * 0.030, _HP + _HD * 3.0 + _HN * 0.42, 62)
HOOK_B = lookv(_HP - _HD * 0.55 + _HN * 0.30, _HP + _HD * 2.4 + _HN * 0.40, 60)
WIDE1 = look(-14.0, -44.0, 7.5, 0.5, 0.5, 3.2, 32)
FUS_A = look(-10.0, -RF - 0.55, ZF + 0.55, -2.0, -RF + 0.10, ZF - 0.05, 46)
FUS_B = look(-3.6, -RF - 0.95, ZF - 0.10, 4.5, -RF + 0.40, ZF - 0.20, 46)
WIDE2 = look(-38.0, -31.0, 6.5, -1.5, 0.5, 3.4, 30)
WIDE3 = look(-31.0, -38.0, 6.2, -1.5, 0.5, 3.4, 30)
Z8 = ZS - 0.008
ST = [  # (t0, t1, (start, end), ease)
    (0.00, 1.75, (HOOK_M, HOOK_B), 'hook'),                                                                                  # 0 hook
    (1.75, 4.30, (HOOK_B, WIDE1), 'crane'),                                                                                 # 1 crane out
    (4.30, 7.10, (look(-36.05, 26.30, 1.05, -37.05, 27.33, 0.66, 56), look(-35.85, 26.30, 1.28, -35.30, DY, 1.18, 52)), 'lin'),  # 2 coil
    (7.10, 8.40, (look(-34.925, 26.60, 1.105, WX + 0.022, DY, 1.075, 30), look(-34.985, 27.08, 1.098, WX, DY, 1.088, 22)), 'lin'),  # 3 x-ray, feed
    (8.40, 9.30, (look(WX + 0.035, 27.13, 1.098, WX + 0.020, DY, 1.080, 26), look(WX + 0.045, 27.15, 1.085, XD - 0.005, DY, 1.055, 28)), 'lin'),  # 3b snip
    (9.30, 12.00, (look(XD + 0.025, DY - 0.185, ZD + 0.038, XD, DY, ZD + 0.006, 24), look(XD - 0.012, DY - 0.160, ZD + 0.030, XD, DY, ZD + 0.006, 23)), 'lin'),  # 4 die
    (12.00, 13.45, (look(XD + 0.010, 27.095, ZD + 0.040, XD, 27.22, ZD + 0.022, 30), look(XD - 0.008, 27.105, ZD + 0.040, XD, 27.22, ZD + 0.022, 29)), 'lin'),  # 5 ghost nail
    (13.45, 15.00, (look(-35.00, 26.34, 1.13, -35.0, 26.70, 0.86, 48), look(-34.94, 26.41, 1.06, -35.0, 26.70, 0.87, 45)), 'lin'),  # 6 tray
    (15.00, 16.00, (look(13.70, 32.20, 1.50, 10.7, 28.7, 1.62, 56), look(12.80, 31.50, 1.42, 10.6, 28.75, 1.66, 54)), 'lin'),  # 7 wing station
    (16.00, 18.40, (look(XJ - 0.006, YJ - 0.086, ZS + 0.010, XJ, YJ, ZS + 0.0005, 30), look(XJ - 0.003, YJ - 0.072, ZS + 0.006, XJ, YJ, ZS - 0.001, 30)), 'lin'),  # 8 drill
    (18.40, 20.20, (look(XJ + 0.008, YJ - 0.080, ZS + 0.006, XJ, YJ, ZS + 0.000, 32), look(XJ + 0.004, YJ - 0.068, ZS + 0.002, XJ, YJ, ZS - 0.003, 32)), 'lin'),  # 9 slide in
    (20.20, 21.40, (look(12.85, 26.75, 2.05, 10.78, 28.55, 1.60, 50), look(12.55, 26.95, 2.10, 10.78, 28.60, 1.65, 48)), 'lin'),  # 10 gun
    (21.40, 22.55, (look(XJ + 0.13, YJ + 0.11, ZS + 0.07, XJ, YJ, ZS + 0.025, 42), look(XJ + 0.08, YJ + 0.08, ZS + 0.045, XJ, YJ, ZS + 0.018, 40)), 'lin'),  # 10b gun tip
    (22.55, 24.10, (look(11.14, 28.90, 1.722, 10.80, 28.96, 1.735, 32), look(11.10, 28.86, 1.718, 10.80, 28.96, 1.735, 30)), 'lin'),  # 11 bucker
    (24.10, 25.85, (look(XJ + 0.010, YJ - 0.100, ZS - 0.002, XJ, YJ, ZS - 0.004, 36), look(XJ + 0.006, YJ - 0.088, ZS - 0.003, XJ, YJ, ZS - 0.004, 36)), 'lin'),  # 12 forces
    (25.85, 28.85, (look(XJ + 0.024, YJ - 0.052, ZS - 0.0060, XJ, YJ, ZS - 0.0065, 30), look(XJ - 0.020, YJ - 0.054, ZS - 0.0065, XJ, YJ, ZS - 0.0065, 30)), 'ease'),  # 13 MONEY
    (28.85, 31.10, (look(XJ + 0.006, YJ - 0.066, ZS + 0.001, XJ, YJ, ZS - 0.004, 32), look(XJ - 0.004, YJ - 0.058, ZS - 0.001, XJ, YJ, ZS - 0.004, 32)), 'lin'),  # 14 ghost
    (31.10, 33.70, (look(XJ - 0.014, YJ - 0.100, ZS + 0.006, XJ, YJ, ZS - 0.002, 38), look(XJ + 0.006, YJ - 0.062, ZS + 0.003, XJ, YJ, ZS - 0.002, 34)), 'lin'),  # 15 clamp
    (33.70, 36.00, (look(XJ + 0.010, YJ - 0.096, ZS + 0.006, XJ, YJ, ZS - 0.002, 40), look(XJ + 0.42, YJ + 0.58, ZS + 0.42, XJ - 0.02, YJ - 0.06, ZS, 50)), 'late'),  # 16 one piece
    (36.00, 38.20, (FUS_A, FUS_B), 'lin'),                                                                                  # 17 fuselage rows
    (38.20, 40.20, (FUS_B, WIDE2), 'crane'),                                                                                # 18 pull back
    (40.20, DUR, (WIDE2, WIDE3), 'drift'),                                                                                  # 19 final drift
]
SHAKES = ((0.28, 1.0), (10.40, 0.7), (28.15, 0.5))


def _pose(a, b, s):
    c = lerp_cam(a, b, s, lift=0.0)
    c['vfov'] = a['vf'] + (b['vf'] - a['vf']) * s
    return c


def _crane(a, b, u):
    """Macro to wide: position on an exponential path (the scale changes evenly), angles eased."""
    s = smooth(u)
    k = 5.0
    w = (math.exp(k * s) - 1) / (math.exp(k) - 1)
    pa, pb = np.array(a['pos']), np.array(b['pos'])
    c = lerp_cam(a, b, s, lift=0.0)
    c['pos'] = tuple(pa + (pb - pa) * w)
    c['vfov'] = a['vf'] + (b['vf'] - a['vf']) * s
    return c


def shake(c, t):
    for t0, amp in SHAKES:
        tau = t - t0
        if 0 < tau < 0.45:
            k = amp * math.exp(-tau / 0.09)
            c = dict(c); c['pitch'] = c['pitch'] + 0.8 * k * math.sin(2 * PI * 19 * tau)
            c['yaw'] = c['yaw'] + 0.5 * k * math.sin(2 * PI * 13 * tau + 0.7)
    for b0, b1 in HAMMER:
        if b0 <= t <= b1 and not (24.1 <= t <= 28.9):
            c = dict(c); c['pitch'] = c['pitch'] + 0.12 * math.sin(2 * PI * 8.33 * t)
    return c


def camera(t):
    if REST and REST_CAM:
        q = [float(v) for v in REST_CAM.split(';')[min(int(t), REST_CAM.count(';'))].split(',')]
        c = look(*q[:6], q[6] if len(q) > 6 else 60); c['vfov'] = c.pop('vf')
        return c
    if REST:
        st = ST[min(len(ST) - 1, int(t))][2]
        c = dict(st[1] if REST_END else st[0]); c['vfov'] = c.pop('vf')
        return c
    for i, (t0, t1, (a, b), ease) in enumerate(ST):
        if t < t1 or i == len(ST) - 1:
            u = c01((t - t0) / (t1 - t0))
            if ease == 'crane':
                return shake(_crane(a, b, u), t)
            if ease == 'hook':
                if t < HOOK_LAND:
                    return _pose(HOOK_A, HOOK_M, smooth(t / HOOK_LAND))
                return shake(_pose(a, b, c01((t - HOOK_LAND) / (t1 - HOOK_LAND))), t)
            if ease == 'drift':
                s = math.sin(PI * u / 2)
            elif ease == 'ease':
                s = smooth(u) * 0.7 + 0.3 * u
            elif ease == 'late':
                s = smooth(c01((u - 0.55) / 0.45)) * 0.92 + 0.08 * u
            else:
                s = 0.55 * u + 0.45 * (1 - (1 - u) ** 2)
            return shake(_pose(a, b, s), t)
    return _pose(*ST[-1][2], 1.0)


# ------------------------------------------------------------------------------------------- beat sheet (seconds)
HOOK_LAND = 0.28
GLINT_WING = (2.35, 3.60)                          # glints run inboard along the wing rows during the crane
COIL_SPIN = (4.30, 8.35)
XRAY_M = (7.00, 7.45)                              # machine cover fades (x-ray)
FEED = (7.80, 8.30)
SNIP = (8.50, 8.62)
SDROP = (8.66, 8.80)
JAW_C, JAW_O = (8.92, 9.02), (11.10, 11.20)
BLADE_BACK = (9.05, 9.35)
P_DOWN, P_FORM, P_UP = (10.18, 10.40), (10.40, 10.64), (10.95, 11.28)
EJECT = (11.32, 12.35)                             # rises slowly (slow motion) to the hero spot
HOVER = (12.35, 13.22)
GH_NAIL = (12.30, 12.55, 12.78, 13.02, 13.25)      # fade in, blush start, blush full, fade start, gone
FALL = (13.22, 13.58)
POUR = (13.55, 14.85)
POUR_N = 16
DR_T = dict(on=15.0, s1=(16.55, 17.10), s2=(17.22, 17.78), through=(17.78, 17.95), out=(18.00, 18.35))
XRAY_W = ((16.10, 16.50), 20.20, 24.10, (34.55, 35.15))   # fade in, off at the cut, on at the cut, fade back
SW_T = (16.70, 16.86, 17.02, 17.32, 17.46, 17.60, 17.74)
RIV_IN = (18.40, 18.55, 18.98)                     # appears above, starts to slide, seats
GUN_ON = 20.20
HAMMER = ((20.70, 21.30), (21.50, 22.20), (22.75, 23.55), (24.40, 24.98), (25.18, 25.78))
SQ_HITS = (26.30, 26.66, 27.02, 27.38, 27.74)             # slow-motion hits, each advancing the squash by a quarter
SNAP = 28.15                                       # real speed again: one last hit
GUN_OFF = (28.40, 28.62)
BAR_OFF = (28.42, 28.66)
GH_R = dict(on=(29.05, 29.22), up=(29.30, 29.50), back1=(29.72, 29.95), down=(30.12, 30.32), back2=(30.52, 30.75), off=(30.82, 31.02))
CLAMP = dict(cones=(31.35, 31.75), pulses=(31.85, 32.45, 33.05))
ONE = dict(seam=(33.85, 34.25), merge=(33.85, 34.35), cones_off=(34.30, 34.60), sweep=(34.95, 35.95))
ROWS = (36.10, 38.10)
LINES_T = (38.30, 39.70, 40.50, 41.30)             # reveal start, reveal end, fade start, faded
FINAL_T = 40.20


def ramp(t, on, off=1e9, r=0.08):
    return c01((t - on) / r) * (1 - c01((t - off) / r))


def xray_m(t):
    return 1.0 - smooth(c01((t - XRAY_M[0]) / (XRAY_M[1] - XRAY_M[0]))) if t < 15.0 else 1.0


def xray_w(t):
    """Opacity of the wing joint's front halves (1 = solid, 0 = cut away)."""
    (a0, a1), off, on, (b0, b1) = XRAY_W
    if t < a0:
        return 1.0
    if t < off:
        return 1.0 - smooth(c01((t - a0) / (a1 - a0)))
    if t < on:
        return 1.0
    return smooth(c01((t - b0) / (b1 - b0)))


def squash_u(t):
    if t < SQ_HITS[0]:
        return 0.0
    u = 0.0
    for k, th in enumerate(SQ_HITS):
        if t >= th:
            u = k / len(SQ_HITS) + (1 / len(SQ_HITS)) * eoc(c01((t - th) / 0.34))
    return min(1.0, u)


def hammer_dz(t):
    """The gun's set bouncing on the head during a burst (metres up)."""
    for b0, b1 in HAMMER:
        if b0 <= t <= b1:
            return 0.0011 * abs(math.sin(PI * (t - b0) * 8.33))
    for th in SQ_HITS:                               # slow motion: the set lifts and slams each hit
        tau = th - t
        if 0 < tau < 0.34:
            return 0.0016 * math.sin(PI * tau / 0.34)
    tau = SNAP - t
    if 0 < tau < 0.10:
        return 0.0010 * math.sin(PI * tau / 0.10)
    return 0.0


def land_z(t, t1, dur, h, bounce=0.04):
    if t < t1:
        u = c01((t - (t1 - dur)) / dur)
        return h * (1 - u * u)
    tau = t - t1
    return bounce * h * math.exp(-tau / 0.06) * abs(math.sin(PI * tau / 0.11))


# ------------------------------------------------------------------------------------------- timeline
def _stage(u, n):
    return int(round(c01(u) * (n - 1)))


def hero_M(t):
    """The freshly headed rivet: eject (slow motion), hover with the ghost nail, fall into the tray."""
    base = np.array([XD, DY, ZD])
    cen = base + np.array([0, 0, -0.004])
    hero = np.array([0.0, -0.11, 0.030])
    if t < EJECT[0]:
        return I4
    if t < EJECT[1]:
        u = (t - EJECT[0]) / (EJECT[1] - EJECT[0])
        up = 0.030 * eoc(c01(u / 0.45)) ** 0.8
        fy = -0.11 * smooth(c01((u - 0.40) / 0.60))
        spin = 0.9 * smooth(u)
        return T(0, fy, up) @ about(cen, R('z', spin))
    if t < FALL[0]:
        tau = t - EJECT[1]
        bob = 0.0006 * math.sin(2 * PI * 0.8 * tau)
        return T(*(hero + np.array([0, 0, bob]))) @ about(cen, R('z', 0.9 + 0.35 * tau))
    land = np.array([-34.985 - XD, 26.705 - DY, 0.872 - ZD])
    a = 0.9 + 0.35 * (FALL[0] - EJECT[1])
    if t < FALL[1]:
        u = (t - FALL[0]) / (FALL[1] - FALL[0])
        p = hero + (land - hero) * u
        p[2] = hero[2] + (land[2] - hero[2]) * u * u + 0.010 * math.sin(PI * u)
        return T(*p) @ about(cen, R('z', a) @ R('x', 1.45 * u))
    return T(*land) @ about(cen, R('z', a) @ R('x', 1.45))


def timeline():
    tl = Timeline(rk, FPS)
    tl.custom('_t', lambda t: (T(t, 0, 0), False))
    ev = tl.ev
    B = BLENDER_RUN

    def appear(name, t_on, t_off=None):
        tl.custom(name, lambda t: (I4, t >= t_on and (t_off is None or t < t_off)))

    def hide(name):
        tl.custom(name, lambda t: (I4, False))

    def macro(t):
        c = camera(t)['pos']
        if 22.55 <= t < 24.10:
            return True
        return math.hypot(c[0] - XJ, c[1] - YJ) < 0.14 and abs(c[2] - ZS) < 0.1

    # ================= 0-4.3 hook rivet and the airliner
    c0, n0 = wing_upper(HOOK_S, HOOK_XI, -1), wing_normal(HOOK_S, HOOK_XI, -1)
    side_ax = np.cross(n0, _HD); side_ax /= np.linalg.norm(side_ax)

    def hook(t):
        if t >= HOOK_LAND:
            tau = t - HOOK_LAND
            b = 0.0012 * math.exp(-tau / 0.05) * abs(math.sin(PI * tau / 0.09))
            return T(*(n0 * b)), True
        u = c01(t / HOOK_LAND)
        off = n0 * 0.065 * (1 - u * u) - _HD * 0.010 * (1 - u) + side_ax * 0.012 * (1 - u)
        ang = 2.6 * PI * (1 - u) ** 1.3
        K = np.array([[0, -_HD[2], _HD[1]], [_HD[2], 0, -_HD[0]], [-_HD[1], _HD[0], 0]])
        Rm = np.eye(4); Rm[:3, :3] = np.eye(3) + math.sin(ang) * K + (1 - math.cos(ang)) * K @ K
        return T(*off) @ about(c0, Rm), True
    tl.custom('hook_rv', hook)
    appear('hook_hole', 0.0, HOOK_LAND)
    ev(HOOK_LAND, 'hook_clink', 1.0, 'clink'); ev(HOOK_LAND + 0.005, 'hook_thud', 0.9, 'thud'); ev(HOOK_LAND + 0.02, 'hook_tink', 0.8, 'tink')
    ev(1.85, 'crane', 0.45, 'swish')
    for nm, g, key, kind in GROUPS:
        if g is None:
            continue
        if kind == 'wing':
            tg = GLINT_WING[0] + (W_B - abs(key)) / (W_B - W_Y0) * (GLINT_WING[1] - GLINT_WING[0])
        elif kind == 'fus':
            ri = int(nm.split('_')[1])
            tg = ROWS[0] + 0.15 * ri + (key + 9.6) / 16.0 * (ROWS[1] - ROWS[0] - 0.45)
        else:
            tg = ROWS[0] + 0.35 + (key + 9.3) / 15.7 * (ROWS[1] - ROWS[0] - 0.5)
        appear(g, tg, tg + 0.16)
    for k in range(8):
        ev(GLINT_WING[0] + 0.15 * k, f'wg{k}', 0.25, 'pluck_step'); tl.events[-1]['note'] = k
    for k in range(14):
        ev(ROWS[0] + 0.14 * k, f'rz{k}', 0.32, 'pluck_step'); tl.events[-1]['note'] = (k * 2) % 10
    for nm, key in LINES:
        tline = LINES_T[0] + min(1.0, key / 13.0) * (LINES_T[1] - LINES_T[0])
        appear(nm, tline, LINES_T[3] if B else 0.5 * (LINES_T[2] + LINES_T[3]))
    for k in range(10):
        ev(LINES_T[0] + 0.14 * k, f'ln{k}', 0.3, 'pluck_step'); tl.events[-1]['note'] = 5 + k
    ev(38.25, 'pullback', 0.5, 'swish')

    # ================= 4.3-15 the factory corner
    def spin_y(c, w, t0, t1):
        def f(t):
            a = w * (min(max(t, t0), t1) - t0)
            return about(c, R('y', a)), True
        return f
    tl.custom('hm_coil', spin_y(COIL_C, 0.9, *COIL_SPIN)); tl.custom('hm_reel', spin_y(COIL_C, 0.9, *COIL_SPIN))
    tl.custom('hm_pulley', spin_y(PUL_C, 0.9 * COIL_RO / PUL_R, *COIL_SPIN))
    for k, sg in enumerate((1, -1)):
        tl.custom(f'hm_roll{k}', lambda t, k=k, sg=sg: (about((WX + (-0.026 if k == 0 else 0.026), DY, 1.335),
                                                              R('y', sg * 6.0 * (min(max(t, COIL_SPIN[0]), COIL_SPIN[1]) - COIL_SPIN[0]))), True))
    ev(4.45, 'coil_hum', 0.35, 'hum'); tl.events[-1]['dur'] = 3.6
    tl.custom('hm_cover', lambda t: (I4, xray_m(t) > (0.002 if B else 0.5)))
    tl.custom('hm_punch_f', lambda t: (T(0, 0, punch_z(t)), xray_m(t) > (0.002 if B else 0.5)))
    tl.custom('hm_punch_b', lambda t: (T(0, 0, punch_z(t)), True))
    ev(XRAY_M[0] + 0.05, 'xray_m', 0.5, 'swish'); ev(XRAY_M[1] - 0.05, 'xray_m2', 0.4, 'chime2')

    def wend(t):
        if t < FEED[0] or t >= SNIP[0]:
            return I4, False
        return T(0, 0, LS * (1 - smooth(c01((t - FEED[0]) / (FEED[1] - FEED[0]))))), True
    tl.custom('hm_wend', wend)
    ev(FEED[0] + 0.05, 'feed', 0.3, 'hum'); tl.events[-1]['dur'] = 0.5
    ev(FEED[1], 'feed_stop', 0.4, 'click')

    def blade_x(t):
        if t < SNIP[0]:
            return 0.0
        if t < BLADE_BACK[0]:
            return 0.045 * eoc(c01((t - SNIP[0]) / (SNIP[1] - SNIP[0])))
        return 0.045 * (1 - smooth(c01((t - BLADE_BACK[0]) / (BLADE_BACK[1] - BLADE_BACK[0]))))
    tl.custom('hm_cutter', lambda t: (T(blade_x(t), 0, 0), True))
    ev(SNIP[0] + 0.03, 'snip', 0.9, 'click'); ev(SNIP[0] + 0.035, 'snip2', 0.6, 'tink')

    def slug_off(t):
        dz0 = (GZ - LS) - (ZD - (G + TAIL_L))
        if t < SNIP[1]:
            return T(-0.045 + blade_x(t), 0, dz0)
        if t < SDROP[1]:
            return T(0, 0, land_z(t, SDROP[1], SDROP[1] - SDROP[0], dz0, 0.0))
        tau = t - SDROP[1]
        return T(0, 0, 0.0008 * math.exp(-tau / 0.05) * abs(math.sin(PI * tau / 0.08)))
    ev(SDROP[1], 'slug_in', 0.6, 'tink')

    def form_u(t):
        return eoc(c01((t - P_FORM[0]) / (P_FORM[1] - P_FORM[0])))

    def slug_piece(k):
        def f(t):
            if t < SNIP[0]:
                return I4, False
            st = _stage(form_u(t), SLUG_STAGES) if t >= P_FORM[0] else 0
            M = slug_off(t) if t < EJECT[0] else hero_M(t)
            return M, st == k
        return f
    for k in range(SLUG_STAGES):
        tl.custom(f'hm_slug{k}', slug_piece(k))
    for nm in ('gh_nail', 'gh_point'):
        tl.custom(nm, lambda t, nm=nm: (hero_M(t), GH_NAIL[0] <= t < (GH_NAIL[4] if B else (GH_NAIL[3] + 0.1 if nm == 'gh_nail' else GH_NAIL[3]))))
    ev(GH_NAIL[0] + 0.1, 'ghost_nail', 0.4, 'chime2'); ev(GH_NAIL[1] + 0.05, 'point_red', 0.5, 'bwomp')
    ev(GH_NAIL[3] + 0.08, 'point_gone', 0.4, 'boing')

    def jaw_dx(t):
        if t < JAW_C[0]:
            return 0.004
        if t < JAW_O[0]:
            return 0.004 * (1 - smooth(c01((t - JAW_C[0]) / (JAW_C[1] - JAW_C[0]))))
        return 0.004 * smooth(c01((t - JAW_O[0]) / (JAW_O[1] - JAW_O[0])))
    tl.custom('hm_jaw_l', lambda t: (T(-jaw_dx(t), 0, 0), True))
    tl.custom('hm_jaw_r', lambda t: (T(jaw_dx(t), 0, 0), True))
    ev(JAW_C[1], 'jaws', 0.5, 'clunk'); ev(JAW_O[1], 'jaws_o', 0.3, 'click')
    ev(P_DOWN[0] + 0.02, 'punch_go', 0.35, 'swish')
    ev(P_FORM[0], 'punch_slam', 1.0, 'deep'); ev(P_FORM[0] + 0.01, 'punch_clank', 0.9, 'clank'); ev(P_FORM[1], 'punch_set', 0.5, 'clunk')
    ev(P_UP[0] + 0.05, 'punch_up', 0.3, 'swish')
    ev(EJECT[0] + 0.02, 'eject', 0.5, 'tink'); ev(EJECT[0] + 0.15, 'eject_b', 0.35, 'boing')
    ev(FALL[1], 'hero_tray', 0.7, 'tink')
    tx0, tx1, ty0, ty1, tz0, tz1 = TRAY
    for k in range(POUR_N):
        tk = POUR[0] + (POUR[1] - POUR[0]) * k / (POUR_N - 1)
        x, y = POUR_AT[k]
        start = np.array([XD + 0.02 * math.sin(k * 1.7) - x, 27.02 - y, 0.955 - (tz0 + 0.04)])

        def pour(t, tk=tk, start=start, k=k):
            if t < tk - 0.30:
                return I4, False
            if t < tk:
                u = (t - (tk - 0.30)) / 0.30
                p = start * (1 - u)
                p[2] = start[2] * (1 - u * u)
                cen = np.array([x, y, tz0 + 0.04])
                return T(*p) @ about(cen, R('x', 3.0 * (1 - u)) @ R('y', 2.0 * (1 - u))), True
            tau = t - tk
            return T(0, 0, 0.0015 * math.exp(-tau / 0.05) * abs(math.sin(PI * tau / 0.08))), True
        tl.custom(f'tr_r{k}', pour)
        ev(tk, f'pour{k}', 0.35 + 0.25 * (k % 2), 'tink')
    ev(POUR[1] - 0.2, 'pour_end', 0.4, 'clink')

    # ================= 15-36 the wing joint
    def tip(t):
        s1, s2, th, out = DR_T['s1'], DR_T['s2'], DR_T['through'], DR_T['out']
        if t < s1[0]:
            return 0.0
        if t < s1[1]:
            return -T1 * smooth(c01((t - s1[0]) / (s1[1] - s1[0])))
        if t < s2[0]:
            return -T1
        if t < s2[1]:
            return -T1 - T2 * smooth(c01((t - s2[0]) / (s2[1] - s2[0])))
        if t < th[1]:
            return -G - 0.004 * smooth(c01((t - th[0]) / (th[1] - th[0])))
        return -G - 0.004 + 0.12 * smooth(c01((t - out[0]) / (out[1] - out[0])))
    vis_dr = lambda t: DR_T['on'] <= t < DR_T['out'][1]
    tl.custom('dr_bit', lambda t: (T(0, 0, tip(t)) @ about((XJ, YJ, 0), R('z', 2 * PI * 5.0 * (t - DR_T['on']))), vis_dr(t)))
    tl.custom('dr_body', lambda t: (T(0, 0, tip(t) + 0.0003 * math.sin(2 * PI * 7.7 * t)), vis_dr(t)))
    ev(DR_T['s1'][0], 'drill1', 0.45, 'tr_drill'); tl.events[-1]['dur'] = 0.6
    ev(DR_T['s2'][0], 'drill2', 0.45, 'tr_drill'); tl.events[-1]['dur'] = 0.6
    ev(DR_T['through'][1], 'drill_through', 0.5, 'click')
    fv = lambda t: xray_w(t) > (0.002 if B else 0.5)

    def plug_fn(z0, ta, tb, front):
        def f(t):
            frac = c01((t - ta) / (tb - ta)) if t >= ta else 0.0
            frac = smooth(frac)
            vis = frac < 0.97 and (fv(t) if front else True)
            return about((0, 0, z0), S(1, 1, max(1 - frac, 0.03))), vis
        return f
    for side in ('b', 'f'):
        tl.custom(f'plug1_{side}', plug_fn(ZS - T1, *DR_T['s1'], side == 'f'))
        tl.custom(f'plug2_{side}', plug_fn(ZS - G, *DR_T['s2'], side == 'f'))
    for nm in ('sk_f', 'db_f'):
        tl.custom(nm, lambda t: (I4, fv(t)))
    ev(XRAY_W[0][0] + 0.05, 'xray_w', 0.5, 'swish'); ev(XRAY_W[0][1] - 0.05, 'xray_w2', 0.4, 'chime2')
    rng = np.random.default_rng(3)
    for k, tk in enumerate(SW_T):
        dxy = np.array([rng.uniform(-1, 1) * 0.014, -0.004 - rng.uniform(0, 0.010)])
        spn = rng.uniform(8, 14) * (1 if k % 2 else -1)

        def chip(t, tk=tk, dxy=dxy, spn=spn):
            tau = t - tk
            if tau < 0 or t >= 20.2:
                return I4, False
            u = c01(tau / 0.55)
            z = 0.016 * math.sin(PI * min(u, 1.0) * 0.85) - 0.003 * u
            p = (dxy[0] * eoc(u), dxy[1] * eoc(u), max(z, -0.0004 + 0.0))
            return T(*p) @ about((XJ, YJ, ZS), R('z', spn * min(tau, 0.55)) @ R('x', 1.2 * u)), True
        tl.custom(f'sw{k}', chip)
        ev(tk + 0.02, f'chip{k}', 0.25, 'pip')

    def rv_dz(t):
        if t < RIV_IN[1]:
            return 0.024 - 0.004 * c01((t - RIV_IN[0]) / (RIV_IN[1] - RIV_IN[0]))
        if t < RIV_IN[2]:
            u = (t - RIV_IN[1]) / (RIV_IN[2] - RIV_IN[1])
            return 0.020 * (1 - eoc(u))
        tau = t - RIV_IN[2]
        return 0.0004 * math.exp(-tau / 0.05) * abs(math.sin(PI * tau / 0.08))
    sq = lambda t: _stage(squash_u(t), SQ_STAGES)
    for side in ('b', 'f'):
        vf_ = (lambda t: fv(t)) if side == 'f' else (lambda t: True)
        tl.custom(f'rv_top_{side}', lambda t, vf_=vf_: (T(0, 0, rv_dz(t)), t >= RIV_IN[0] and squash_u(t) < 0.5 and vf_(t)))
        tl.custom(f'rv_topsw_{side}', lambda t, vf_=vf_: (I4, squash_u(t) >= 0.5 and vf_(t)))
        for k in range(SQ_STAGES):
            tl.custom(f'rv_tail{k}_{side}', lambda t, k=k, vf_=vf_: (T(0, 0, rv_dz(t)), t >= RIV_IN[0] and sq(t) == k and vf_(t)))
    ev(RIV_IN[2], 'rivet_in', 0.8, 'tink'); ev(RIV_IN[2] + 0.01, 'rivet_in2', 0.4, 'click')

    def gun(t, front=False):
        lift = 0.20 * smooth(c01((t - GUN_OFF[0]) / (GUN_OFF[1] - GUN_OFF[0])))
        vis = GUN_ON <= t < GUN_OFF[1] and (fv(t) if front else True)
        return T(0, 0, hammer_dz(t) + lift), vis
    tl.custom('gn_set_b', gun); tl.custom('gn_set_f', lambda t: gun(t, True)); tl.custom('gn_body', gun)
    for b0, b1 in HAMMER:
        n = int((b1 - b0) / 0.12)
        for k in range(n):
            ev(b0 + 0.12 * k, f'ham{b0:.1f}_{k}', 0.32 if k % 3 else 0.45, 'clack')
        ev(b0, f'hamr{b0:.1f}', 0.5, 'ratchet')
    for k, th in enumerate(SQ_HITS):
        ev(th, f'sq{k}', 0.9, 'deep'); ev(th + 0.02, f'sqc{k}', 0.5, 'clank')
    ev(SNAP, 'snap', 0.8, 'clank'); ev(SNAP + 0.01, 'snap2', 0.6, 'tink')
    ev(GUN_OFF[0] + 0.02, 'gun_off', 0.3, 'swish')

    def bar(t):
        dz = (TAIL_L - (TAIL_L + (BUCK_H - TAIL_L) * squash_u(t)))
        drop = -0.08 * smooth(c01((t - BAR_OFF[0]) / (BAR_OFF[1] - BAR_OFF[0])))
        return T(0, 0, dz + drop), 15.0 <= t < BAR_OFF[1]
    tl.custom('bk_bar', bar)

    # explainer graphics
    def amber(t):
        on = (24.10 <= t < 25.85 and any(b0 <= t <= b1 for b0, b1 in HAMMER)) or any(0 <= th - t < 0.30 or 0 <= t - th < 0.12 for th in SQ_HITS)
        ph_ = (t * 8.33) % 1.0 if t < 25.85 else 0.5
        return T(0, 0, -0.002 * ph_), on
    tl.custom('ga_amber', amber)
    tl.custom('ga_blue', lambda t: (T(0, 0, 0.0008 * math.sin(2 * PI * 1.5 * t)), 24.25 <= t < 28.30))
    tl.custom('gp_cone', lambda t: (I4, CLAMP['cones'][0] <= t < (ONE['cones_off'][1] if B else sum(ONE['cones_off']) / 2)))

    def garrow(t):
        p = 0.0
        for tp in CLAMP['pulses']:
            tau = t - tp
            if 0 <= tau < 0.4:
                p = max(p, math.sin(PI * tau / 0.4))
        z = 0.0015 * p
        return I4 if True else None, CLAMP['cones'][0] <= t < ONE['cones_off'][0]
    tl.custom('gp_arrow', lambda t: (I4, False))
    for k, tp in enumerate(CLAMP['pulses']):
        ev(tp, f'clamp{k}', 0.45, 'clunk')
    ev(CLAMP['cones'][0] + 0.05, 'cones', 0.4, 'hum'); tl.events[-1]['dur'] = 1.6
    tl.custom('gp_seam', lambda t: (I4, t < (ONE['seam'][1] if B else sum(ONE['seam']) / 2)))
    ev(ONE['merge'][0] + 0.1, 'merge', 0.55, 'chime2')
    ev(ONE['sweep'][0] + 0.1, 'sweep', 0.4, 'swish')

    def ghost_r(t):
        g = GH_R
        if t < g['on'][0] or t >= g['off'][1]:
            return I4, False
        dz = 0.0
        if t < g['up'][1]:
            dz = 0.0050 * smooth(c01((t - g['up'][0]) / (g['up'][1] - g['up'][0])))
        elif t < g['back1'][0]:
            tau = t - g['up'][1]; dz = 0.0050 + 0.0004 * math.sin(2 * PI * 14 * tau) * math.exp(-tau / 0.1)
        elif t < g['down'][0]:
            dz = 0.0050 * (1 - smooth(c01((t - g['back1'][0]) / (g['back1'][1] - g['back1'][0]))))
        elif t < g['down'][1]:
            dz = -0.0050 * smooth(c01((t - g['down'][0]) / (g['down'][1] - g['down'][0])))
        elif t < g['back2'][0]:
            tau = t - g['down'][1]; dz = -0.0050 + 0.0004 * math.sin(2 * PI * 14 * tau) * math.exp(-tau / 0.1)
        else:
            dz = -0.0050 * (1 - smooth(c01((t - g['back2'][0]) / (g['back2'][1] - g['back2'][0]))))
        return T(0, 0, dz), True
    tl.custom('gh_rivet', ghost_r)
    appear('fl_tail', GH_R['up'][1] - 0.04, GH_R['back1'][0] + 0.12)
    appear('fl_head', GH_R['down'][1] - 0.04, GH_R['back2'][0] + 0.12)
    ev(GH_R['on'][0] + 0.05, 'gr_on', 0.35, 'chime2')
    ev(GH_R['up'][1], 'gr_block1', 0.7, 'bonk'); ev(GH_R['back1'][0], 'gr_rew1', 0.4, 'hs_rewind'); tl.events[-1]['dur'] = 0.25
    ev(GH_R['down'][1], 'gr_block2', 0.7, 'bonk'); ev(GH_R['back2'][0], 'gr_rew2', 0.4, 'hs_rewind'); tl.events[-1]['dur'] = 0.25

    for nm in ('sk_b', 'db_b', 'wp_rivets', 'wp_ribs', 'wp_jig', 'wp_plat'):
        pass
    people(tl, macro)
    ev(FINAL_T + 0.25, 'final', 0.45, 'chime2')
    return tl


def punch_z(t):
    """Punch offset from its raised build pose (metres, negative = down)."""
    contact = -(PUNCH_UP - (0.0049 - HEAD_LIFT - HEAD_H))
    full = -PUNCH_UP
    if t < P_DOWN[0]:
        return 0.0
    if t < P_DOWN[1]:
        u = (t - P_DOWN[0]) / (P_DOWN[1] - P_DOWN[0])
        return contact * u * u
    if t < P_FORM[1]:
        u = eoc(c01((t - P_FORM[0]) / (P_FORM[1] - P_FORM[0])))
        return contact + (full - contact) * u
    if t < P_UP[0]:
        return full
    return full * (1 - smooth(c01((t - P_UP[0]) / (P_UP[1] - P_UP[0]))))


def people(tl, macro):
    cache = {}

    def st(fig, t):
        key = (fig.inst, round(t, 4))
        if key not in cache:
            if len(cache) > 256:
                cache.clear()
            if fig is TECH:
                q = tech_pose(t, tool=not (GUN_OFF[1] < t))
                if any(b0 <= t <= b1 for b0, b1 in HAMMER):
                    q['spine'] += 0.8 * math.sin(2 * PI * 8.33 * t)
                M = fig.root(q, TECH_AT, floor=0.55)
            else:
                q = buck_pose(t)
                M = fig.root(q, BUCK_AT)
            cache[key] = (q, M, not macro(t))
        return cache[key]
    for fig in (TECH, BUCK):
        fig.animate(tl, pose=lambda t, fig=fig: st(fig, t)[0], M=lambda t, fig=fig: st(fig, t)[1],
                    visible=lambda t, fig=fig: st(fig, t)[2])


# ------------------------------------------------------------------------------------------- lights (fixed slots)
SUN_EL, SUN_AZ = 40.0, 135.0                       # elevation, azimuth (deg east of north): sun in the south-east
_se, _sa = math.radians(SUN_EL), math.radians(SUN_AZ)
SUN_DIR = -np.array([math.cos(_se) * math.sin(_sa), math.cos(_se) * math.cos(_sa), math.sin(_se)])   # travel direction
LSKY = (2.3, 2.5, 2.9)
LSUN = (26000.0, 25000.0, 23000.0)
LFILL = (1.9, 1.88, 1.85)


def kk(L, f):
    return tuple(v * f for v in L)


def facing(center, normal, w, h, L, always=0):
    """A w x h rect light centred at center shining along normal."""
    n = np.asarray(normal, float); n /= np.linalg.norm(n)
    up = np.array([0, 0, 1.0]) if abs(n[2]) < 0.9 else np.array([0, 1.0, 0])
    eu = np.cross(up, n); eu /= np.linalg.norm(eu)
    ev = np.cross(n, eu)
    eu, ev = eu * w, ev * h
    if np.dot(np.cross(eu, ev), n) < 0:
        eu = -eu
    c = np.asarray(center, float) - (eu + ev) / 2
    return rect_light(tuple(c), tuple(eu), tuple(ev), L, always=always)


def lights(mats4, vis):
    t = mats4['_t'][0, 3] if '_t' in mats4 else 0.0
    pv = 0.0 if BLENDER_RUN else 1.0
    Ls = []
    Ls.append(rect_light((-900.0, -900.0, 390.0), (0.0, 1800.0, 0.0), (1800.0, 0.0, 0.0), kk(LSKY, pv), always=1))   # 0 sky
    sc = np.array([0.0, 10.0, 0.0]) - SUN_DIR * 300.0
    Ls.append(spot_rect(tuple(sc), tuple(SUN_DIR), 6.0, kk(LSUN, pv), 0.0))                                            # 1 sun
    Ls.append(facing((0.0, 50.0, HZ - 1.6), (0, 0, -1), 70.0, 44.0, kk(LFILL, 0.55)))                                    # 2 hangar fill
    Ls.append(facing((-35.0, 27.6, 3.4), (0, -0.3, -1), 6.0, 4.0, kk(LFILL, 0.9)))                                      # 3 factory fill
    cx0, cx1, cy0, cy1, cz0, cz1 = CAV
    Ls.append(facing(((cx0 + cx1) / 2, 27.20, cz1 - 0.004), (0, 0, -1), cx1 - cx0 - 0.08, 0.20, kk(LFILL, 1.6)))         # 4 cavity light
    Ls.append(facing((XJ - 0.05, YJ - 0.22, ZS + 0.42), (0.1, 0.45, -1), 0.5, 0.3, kk(LFILL, 1.5)))                       # 5 joint key
    Ls.append(facing((XJ, YJ - 0.55, ZS + 0.05), (0, 1, 0.05), 0.6, 0.5, kk(LFILL, 0.9)))                              # 6 joint front fill
    sw = ramp(t, ONE['sweep'][0], ONE['sweep'][1], 0.12)
    xs = XJ - 0.5 + 1.0 * c01((t - ONE['sweep'][0]) / (ONE['sweep'][1] - ONE['sweep'][0]))
    Ls.append(rect_light((xs - 0.015, YJ - 0.2, ZS + 0.55), (0.03, 0, 0), (0, 1.6, 0), kk(LFILL, 12.0 * sw)))         # 7 light sweep
    Ls.append(facing((10.5, 29.2, 4.2), (0, -0.2, -1), 6.0, 5.0, kk(LFILL, 0.8)))                                      # 8 station fill
    Ls.append(facing((-34.8, 26.2, 1.6), (0, 1, -0.5), 1.2, 0.8, kk(LFILL, 0.9)))                                      # 9 machine front fill
    return Ls


BLENDER = dict(
    exposure=-0.5,
    persistent=False,
    look='AgX - Medium High Contrast',
    separate=[],
    glass=['glass'],
    translucent={},
    fill_lights=[2, 3, 6, 8, 9],
    shutter=0.35,
    geo_bevel=0.004,
    geo_bevel_skip=('room', 'skybox', 'skyl', 'glass', 'blinds', 'pl_', 'wr_', 'wc_', 'fr_', 'ff_', 'ln', 'hook', 'gh_',
                    'hm_coil', 'hm_reel', 'hm_wire', 'hm_pulley', 'hm_roll', 'hm_guide', 'hm_stop', 'hm_jaw', 'hm_cutter', 'hm_punch', 'hm_wend', 'hm_slug', 'hm_cover', 'tr_', 'bins', 'sk_', 'db_', 'plug', 'rv_', 'gn_', 'dr_', 'bk_', 'ga_', 'gp_', 'fl_', 'sw', 'wp_rivets',
                    'wp_ribs', 'tech', 'buck', 'pm_', 'stand', 'tray'),
    transparent_bounces=8,
)
HDRI = 'kloofendal_48d_partly_cloudy_puresky'
FADES = {'alu_f': 'w', 'dbl_f': 'w', 'riv_f': 'w', 'set_f': 'w', 'hm_cover': 'm', 'die_f': 'm'}


def blue_alpha(t):
    a = ramp(t, 24.25, 28.30, 0.15)
    b = ramp(t, CLAMP['cones'][0], ONE['cones_off'][0], CLAMP['cones'][1] - CLAMP['cones'][0])
    return max(a, b * (1 - smooth(c01((t - ONE['cones_off'][0]) / (ONE['cones_off'][1] - ONE['cones_off'][0])))))


def expo(t):
    """Per-shot exposure offsets (Blender), tuned from the look tests."""
    offs = [(0.0, 4.30, 0.0), (4.30, 15.0, 0.60), (15.0, 16.0, 0.25), (16.0, 20.2, 0.35), (20.2, 24.1, 0.25),
            (24.1, 36.0, 0.35), (36.0, DUR + 1, 0.0)]
    for a, b, v in offs:
        if a <= t < b:
            return v
    return 0.0


def _wrap_alpha(m, fac_fn, nfr):
    nt = m.node_tree
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    lk = out.inputs['Surface'].links
    if not lk:
        return None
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
    return mx


def _ghost_mat(m, alpha_fn, red_fn, nfr, k0=0.30):
    gn, gl = m.node_tree.nodes, m.node_tree.links
    gn.clear()
    o = gn.new('ShaderNodeOutputMaterial'); tr = gn.new('ShaderNodeBsdfTransparent')
    em = gn.new('ShaderNodeEmission'); pr = gn.new('ShaderNodeBsdfPrincipled')
    pr.inputs['Roughness'].default_value = 0.3
    ad = gn.new('ShaderNodeAddShader'); mx = gn.new('ShaderNodeMixShader')
    gl.new(pr.outputs['BSDF'], ad.inputs[0]); gl.new(em.outputs['Emission'], ad.inputs[1])
    gl.new(tr.outputs['BSDF'], mx.inputs[1]); gl.new(ad.outputs['Shader'], mx.inputs[2])
    gl.new(mx.outputs['Shader'], o.inputs['Surface'])
    base, red = np.array((0.62, 0.80, 0.98)), np.array((0.98, 0.42, 0.36))
    last = None
    for f in range(nfr):
        t = f / FPS
        a, rr = alpha_fn(t), red_fn(t)
        key = (round(a, 3), round(rr, 3))
        if key == last and f != nfr - 1:
            continue
        last = key
        col = tuple(base * (1 - rr) + red * rr) + (1.0,)
        mx.inputs['Fac'].default_value = k0 * a
        em.inputs['Color'].default_value = col; em.inputs['Strength'].default_value = 0.9 + 1.2 * rr
        pr.inputs['Base Color'].default_value = col
        for sock in (mx.inputs['Fac'], em.inputs['Color'], em.inputs['Strength'], pr.inputs['Base Color']):
            sock.keyframe_insert('default_value', frame=f + 1)


def world_hook(bpy, sc, world):
    """Blender only: HDRI sky, macro clip, x-ray fades, ghosts, glows, the cut-face colour merge, per-shot exposure."""
    nfr = int(round(DUR * FPS))
    if sc.camera is not None:
        sc.camera.data.clip_start = 0.002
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
        bg.inputs['Strength'].default_value = float(os.environ.get('RV_HDRI', '1.4'))
        print(f'world_hook: {HDRI}, rotation {math.degrees(rot):.1f} deg', flush=True)
    for nm in ('alu', 'alu_f', 'dbl', 'dbl_f'):                    # brushed aluminium: a touch of anisotropy
        m = bpy.data.materials.get(nm)
        if m is not None:
            b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
            if b is not None and 'Anisotropic' in b.inputs:
                b.inputs['Anisotropic'].default_value = 0.55
    if REST:
        return
    for nm, which in FADES.items():
        m = bpy.data.materials.get(nm)
        if m is not None:
            _wrap_alpha(m, xray_w if which == 'w' else xray_m, nfr)
            print(f'world_hook: x-ray fade on {nm}', flush=True)
    gm = bpy.data.materials.get('ghost')
    nail_a = lambda t: smooth(c01((t - GH_NAIL[0]) / (GH_NAIL[1] - GH_NAIL[0]))) * (1 - smooth(c01((t - GH_NAIL[3]) / (GH_NAIL[4] - GH_NAIL[3]))))
    if gm is not None:
        _ghost_mat(gm, nail_a, lambda t: 0.0, nfr, 0.45)
    gp = bpy.data.materials.get('ghost_pt')
    if gp is not None:
        _ghost_mat(gp, nail_a, lambda t: smooth(c01((t - GH_NAIL[1]) / (GH_NAIL[2] - GH_NAIL[1]))), nfr, 0.55)
    gr = bpy.data.materials.get('ghost_r')
    if gr is not None:
        g = GH_R
        ga = lambda t: smooth(c01((t - g['on'][0]) / (g['on'][1] - g['on'][0]))) * (1 - smooth(c01((t - g['off'][0]) / (g['off'][1] - g['off'][0]))))
        gred = lambda t: max(ramp(t, g['up'][1] - 0.05, g['back1'][0] + 0.1, 0.06), ramp(t, g['down'][1] - 0.05, g['back2'][0] + 0.1, 0.06))
        _ghost_mat(gr, ga, gred, nfr, 0.45)
    for nm, fn in (('blueglow', lambda t: 0.85 * blue_alpha(t)),
                   ('rline', lambda t: smooth(c01((t - LINES_T[0]) / 0.3)) * (1 - smooth(c01((t - LINES_T[2]) / (LINES_T[3] - LINES_T[2]))))),
                   ('seam2', lambda t: 1 - smooth(c01((t - ONE['seam'][0]) / (ONE['seam'][1] - ONE['seam'][0])))),
                   ('amber', lambda t: 0.9), ('coral', lambda t: 0.9)):
        m = bpy.data.materials.get(nm)
        if m is not None:
            _wrap_alpha(m, fn, nfr)
    c1, c2 = bpy.data.materials.get('cut1'), bpy.data.materials.get('cut2')
    if c1 is not None and c2 is not None:                        # "one piece": the two sheets' cut faces become one colour
        b1 = next(n for n in c1.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        b2 = next(n for n in c2.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        ca, cb = tuple(b1.inputs['Base Color'].default_value), tuple(b2.inputs['Base Color'].default_value)
        one = tuple(0.5 * (np.array(ca) + np.array(cb)))
        for f in (int(ONE['merge'][0] * FPS), int(ONE['merge'][1] * FPS)):
            u = 0.0 if f == int(ONE['merge'][0] * FPS) else 1.0
            for b, c in ((b1, ca), (b2, cb)):
                b.inputs['Base Color'].default_value = tuple(np.array(c) * (1 - u) + np.array(one) * u)
                b.inputs['Base Color'].keyframe_insert('default_value', frame=f + 1)
    base = BLENDER['exposure']
    last = None
    for f in range(nfr):
        v = base + expo(f / FPS)
        if v != last or f == nfr - 1:
            sc.view_settings.exposure = v
            sc.keyframe_insert(data_path='view_settings.exposure', frame=f + 1)
            if last is not None and f > 0:                       # step changes only on cuts
                sc.view_settings.exposure = last
                sc.keyframe_insert(data_path='view_settings.exposure', frame=f)
                sc.view_settings.exposure = v
        last = v


def music_cfg():
    return dict(bpm=BPM, MUSIC=dict(drop_at=0, chords=[[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62]],
                                    roots=[45, 41, 43, 40], pluck_bars=[0, 1], riser=False,
                                    hush=[[0.0, 1.6], [11.3, 13.5], [24.0, 25.9], [28.3, 31.1]], mute=[[26.15, 28.20]]))


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(out, exist_ok=True)
    build()
    rk.write_scene(os.path.join(out, 'scene.bin'))
    timeline().export(DUR, camera, lights, out, subframes=int(os.environ.get('ROOM_SUB', '3')))
    json.dump(music_cfg(), open(os.path.join(out, 'music.json'), 'w'))
