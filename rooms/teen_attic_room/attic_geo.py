"""Geometry for The Teenager's Hidden Attic Room (see PLAN.md section 3). Every piece is built where it finally rests.

Axes: x east, y north, z up (metres). Room between the knee walls: x 1.75..5.65, y 0..4.30. Roof: z = x (west) and
z = 7.40 - x (east), ridge at x 3.70, z 3.70. The section group 'south_skin' holds every piece at y < 0.
"""
import math

import numpy as np

import roomkit as rk
from roomkit import (srgb, mat, add, box, grid_tris, lathe, rprof, tube, ellipsoid, rbox, T, S, R, about, xform,
                     wood_mats)

SQ, XE, L = math.sqrt(0.5), 7.40, 4.30
RX = 3.70                                    # ridge x

# ------------------------------------------------------------------------------------------- palette
COL = dict(mustard=(226, 182, 74), sage=(150, 178, 142), mint=(164, 206, 190), slate=(98, 124, 158),
           sky=(150, 190, 222), terra=(196, 112, 88), rose=(224, 150, 156), denim=(84, 110, 150),
           white=(240, 238, 234), charcoal=(70, 72, 78))
PAL = ['mustard', 'sage', 'mint', 'slate', 'sky', 'terra', 'rose', 'denim', 'white', 'charcoal']
BOOKPAL = ['b_slate', 'b_sage', 'b_mustard', 'b_rose', 'b_sky', 'b_mint', 'b_white', 'b_terra', 'b_denim', 'b_sky',
           'b_mustard', 'b_white']


def materials():
    mat('wall', tex=3, col=srgb(244, 243, 240), p=(0.012,))
    mat('front', col=srgb(244, 243, 240), rough=0.42)
    mat('lining', tex=3, col=srgb(247, 246, 243), p=(0.010,))
    mat('core', col=srgb(214, 216, 220), rough=0.8)
    mat('snow', tex=3, col=srgb(250, 251, 253), rough=0.9, p=(0.02,))
    mat('studio', col=srgb(236, 237, 239), rough=0.9, emis=(0.62, 0.63, 0.66))     # pale, never a grey void
    mat('slab', col=srgb(226, 228, 231), rough=0.85)
    mat('subfloor', tex=3, col=srgb(112, 112, 116), p=(0.10,))
    mat('white_in', col=srgb(238, 237, 234), rough=0.6)
    wood_mats('oak', srgb(214, 182, 140), seed=2.0)
    wood_mats('birch', srgb(232, 220, 200), seed=6.0)
    wood_mats('flA', srgb(222, 194, 156), seed=3.0)
    wood_mats('flB', srgb(210, 180, 142), seed=9.0)
    mat('fig_lilac', col=srgb(166, 152, 192), rough=0.5, f0=0.04)
    mat('lilac', tex=6, col=srgb(172, 158, 198))
    mat('lilac_s', col=srgb(172, 158, 198), rough=0.45, f0=0.04)
    for nm, c in COL.items():
        mat('k_' + nm, tex=5, col=srgb(*c), p=(2, 0.008))          # knit (clothes, yarn)
        mat('b_' + nm, col=srgb(*c), rough=0.6)                      # books, boxes, ceramics
        mat('p_' + nm, tex=6, col=srgb(*c))                          # plush / pillows
    mat('metal', col=srgb(200, 202, 206), rough=0.45, f0=0.04)
    mat('cushion', tex=6, col=srgb(226, 227, 229))
    mat('duvet', tex=3, col=srgb(242, 241, 238), rough=0.9, p=(0.04,))
    mat('mattress', tex=5, col=srgb(245, 244, 240), p=(0, 0.02))
    mat('rug', tex=6, col=srgb(222, 224, 226))
    mat('laptop', col=srgb(206, 208, 212), rough=0.35, f0=0.04)
    mat('paper', col=srgb(246, 245, 242))
    mat('ceramic', col=srgb(244, 243, 240), rough=0.22, f0=0.04, glossy=True)
    mat('terra', col=srgb(200, 140, 112))
    mat('leaf', col=srgb(70, 118, 64)); mat('leaf2', col=srgb(100, 146, 78))
    mat('speaker', tex=5, col=srgb(214, 216, 220), p=(1, 0.004))
    mat('rubber', col=srgb(196, 198, 202), rough=0.7)
    # glows
    mat('card', col=(0, 0, 0), emis=(3.4, 4.0, 4.9))                 # w1 channel card (200,225,255)
    mat('hair', col=(0, 0, 0), emis=(3.0, 3.6, 4.4))
    mat('skyp', col=(0, 0, 0), emis=(1.55, 1.65, 1.80))              # sky above the roof windows
    mat('denp', col=(0, 0, 0), emis=(6.0, 6.0, 6.0))                 # den panel face
    mat('led_on', col=(0, 0, 0), emis=(7.0, 7.0, 6.7))
    mat('led_off', col=srgb(236, 236, 234), rough=0.5)
    mat('bulb', col=(0, 0, 0), emis=(9.0, 8.4, 7.4))
    for k in range(6):                                                # the sky card behind the south window
        u = k / 5.0
        c = (np.array([250, 251, 253]) * (1 - u) + np.array([228, 236, 246]) * u) / 255.0
        mat(f'sky{k}', col=(0, 0, 0), emis=tuple(1.45 * c ** 2.2))
    mat('skyline', col=(0, 0, 0), emis=tuple(1.45 * (np.array([214, 222, 232]) / 255.0) ** 2.2))


# ------------------------------------------------------------------------------------------- build helpers
def prism_y(poly, y0, y1):
    """Convex polygon [(x, z), ...] extruded y0..y1, outward winding (checked against the centroid)."""
    poly = [tuple(map(float, p)) for p in poly]
    k = len(poly)
    v0 = [np.array((x, y0, z)) for x, z in poly]; v1 = [np.array((x, y1, z)) for x, z in poly]
    cen = (sum(v0) + sum(v1)) / (2 * k)
    P, N = [], []

    def tri(a, b, c):
        n = np.cross(b - a, c - a); ln = np.linalg.norm(n)
        if ln < 1e-12:
            return
        n = n / ln
        if np.dot(n, (a + b + c) / 3 - cen) < 0:
            b, c, n = c, b, -n
        P.append((a, b, c)); N.append((n, n, n))
    for i in range(1, k - 1):
        tri(v0[0], v0[i], v0[i + 1]); tri(v1[0], v1[i + 1], v1[i])
    for i in range(k):
        j = (i + 1) % k
        tri(v0[i], v1[i], v1[j]); tri(v0[i], v1[j], v0[j])
    return np.array(P, float), np.array(N, float)


def uw(u, w):
    return (SQ * (u - w), SQ * (u + w))


def rot_e(PN):
    """West piece -> east piece: 180 degrees about the vertical line (3.70, 2.15)."""
    return rk.xform(PN, rk.about((RX, L / 2, 0.0), rk.R('z', math.pi)))


def slope_box(side, u0, u1, w0, w1, y0, y1):
    if side == 'w':
        return prism_y([uw(u0, w0), uw(u1, w0), uw(u1, w1), uw(u0, w1)], y0, y1)
    return rot_e(slope_box('w', u0, u1, w0, w1, L - y1, L - y0))


def ridge_band(side, u0, w0, w1, y0, y1):
    ur = 3.69975 / SQ
    if side == 'w':
        return prism_y([uw(u0, w0), uw(ur + w0, w0), uw(ur + w1, w1), uw(u0, w1)], y0, y1)
    return rot_e(ridge_band('w', u0, w0, w1, L - y1, L - y0))


def clip_poly(poly, a, b, c):
    """Keep the part of a convex polygon where a*x + b*z <= c (Sutherland-Hodgman)."""
    out = []
    for i in range(len(poly)):
        p, q = poly[i], poly[(i + 1) % len(poly)]
        fp, fq = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if fp <= 0:
            out.append(p)
        if (fp < 0 < fq) or (fq < 0 < fp):
            s = fp / (fp - fq)
            out.append((p[0] + s * (q[0] - p[0]), p[1] + s * (q[1] - p[1])))
    return out


def under_roof(x0, x1, z0, z1, gap=0.0007, west_only=False):
    """Rectangle in (x, z) clipped under the roof lines z <= x - gap and z <= 7.40 - x - gap."""
    poly = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    poly = clip_poly(poly, -1.0, 1.0, -gap)                # z - x <= -gap
    if not west_only:
        poly = clip_poly(poly, 1.0, 1.0, XE - gap)        # z + x <= 7.40 - gap
    return poly if len(poly) >= 3 else None


def rect_minus(a0, a1, b0, b1, holes):
    """Rectangle [a0,a1]x[b0,b1] minus axis-aligned holes [(a0,a1,b0,b1)], as a list of rectangles (grid split)."""
    As = sorted({a0, a1, *[h[0] for h in holes], *[h[1] for h in holes]})
    Bs = sorted({b0, b1, *[h[2] for h in holes], *[h[3] for h in holes]})
    As = [a for a in As if a0 <= a <= a1]; Bs = [b for b in Bs if b0 <= b <= b1]
    out = []
    for i in range(len(As) - 1):
        col = []
        for j in range(len(Bs) - 1):
            ca, cb = (As[i] + As[i + 1]) / 2, (Bs[j] + Bs[j + 1]) / 2
            if any(h[0] <= ca <= h[1] and h[2] <= cb <= h[3] for h in holes):
                if col:
                    out.append(col); col = []
                continue
            if col and abs(col[3] - Bs[j]) < 1e-9:
                col = [col[0], col[1], col[2], Bs[j + 1]]
            else:
                if col:
                    out.append(col)
                col = [As[i], As[i + 1], Bs[j], Bs[j + 1]]
        if col:
            out.append(col)
    return out


def disc(inst, c, r, z0, z1, m, n=28):
    add(inst, lathe(rprof(r, z0, z1, min(0.004, (z1 - z0) * 0.45), 3), n, c), m)


def open_box(inst, x0, y0, z0, x1, y1, z1, m, t=0.012, open_face='z+'):
    """Five-sided box (a drawer, a crate, a cubby liner); open_face in z+, x+, x-, y+, y-."""
    faces = {'z-': box(x0, y0, z0, x1, y1, z0 + t), 'z+': box(x0, y0, z1 - t, x1, y1, z1),
             'x-': box(x0, y0, z0, x0 + t, y1, z1), 'x+': box(x1 - t, y0, z0, x1, y1, z1),
             'y-': box(x0, y0, z0, x1, y0 + t, z1), 'y+': box(x0, y1 - t, z0, x1, y1, z1)}
    for k, b in faces.items():
        if k != open_face:
            add(inst, b, m)


def books_x(inst, x_front, y0, y1, z0, hmax, rng, palette, depth=(0.15, 0.19), sign=1):
    """Spine-out books standing on z0 filling y0..y1, spines at x_front facing +x (sign=-1: facing -x)."""
    y = y0 + 0.004
    while y < y1 - 0.02:
        th = rng.uniform(0.018, 0.040)
        if y + th > y1 - 0.003:
            break
        h = hmax * rng.uniform(0.70, 0.97)
        d = rng.uniform(*depth)
        xf = x_front - sign * rng.uniform(0.003, 0.012)
        xa, xb = sorted((xf, xf - sign * d))
        add(inst, box(xa, y, z0, xb, y + th, z0 + h), palette[int(rng.integers(len(palette)))])
        y += th + 0.0015


def books_y(inst, y_front, x0, x1, z0, hmax, rng, palette, depth=(0.15, 0.19)):
    """Spine-out books facing -y (spines at y_front), filling x0..x1."""
    x = x0 + 0.004
    while x < x1 - 0.02:
        th = rng.uniform(0.018, 0.040)
        if x + th > x1 - 0.003:
            break
        h = hmax * rng.uniform(0.70, 0.97)
        d = rng.uniform(*depth)
        yf = y_front + rng.uniform(0.003, 0.012)
        add(inst, box(x, yf, z0, x + th, yf + d, z0 + h), palette[int(rng.integers(len(palette)))])
        x += th + 0.0015


def plant(inst, cx, cy, z0, r, h, rng, n=9, pot='ceramic', leaf=1.0):
    add(inst, lathe([(0, z0), (r * 0.8, z0), (r, z0 + h), (r * 1.06, z0 + h + 0.006), (0, z0 + h + 0.006)], 20, (cx, cy)), pot)
    for k in range(n):
        a = 2 * math.pi * k / n + rng.uniform(-0.25, 0.25)
        lean = rng.uniform(0.3, 0.8)
        Ln = rng.uniform(0.07, 0.13) * (r / 0.05) * leaf
        c = np.array([cx + math.cos(a) * Ln * 0.4 * lean, cy + math.sin(a) * Ln * 0.4 * lean, z0 + h + Ln * 0.55])
        add(inst, xform(ellipsoid(c, (0.016 * leaf ** 0.5, 0.016 * leaf ** 0.5, Ln * 0.55), 7),
                        about(c, R('z', a) @ R('x', lean * 0.6))), 'leaf' if k % 2 else 'leaf2')


def pillow(inst, c, size, tilt, m, yaw=0.0):
    """Puffy pillow: size = (width, thickness, height) before yaw; tilt leans it back."""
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
        P, N = grid_tris(V)
        if sg < 0:
            P = P[:, ::-1]; N = N[:, ::-1]
        add(inst, xform((P, N), T(*c) @ R('z', yaw) @ R('x', tilt)), m)


def roll(inst, c, r, length, axis, m):
    """A rolled tee / jeans / paper roll: a short rounded cylinder along axis 'x' or 'y'."""
    c = np.array(c, float)
    prof = rprof(r, -length / 2, length / 2, min(r * 0.5, length * 0.3), 3)
    M = T(*c) @ (R('y', math.pi / 2) if axis == 'x' else R('x', math.pi / 2))
    add(inst, xform(lathe(prof, 16), M), m)


def plush(inst, c, s, m, yaw=0.0):
    """A round, faceless plush blob with two little ears."""
    c = np.array(c, float)
    M = T(*c) @ R('z', yaw) @ S(s, s, s)
    for p in (ellipsoid((0, 0, 0), (0.07, 0.06, 0.065), 12), ellipsoid((-0.035, 0, 0.06), (0.018, 0.014, 0.02), 7),
              ellipsoid((0.035, 0, 0.06), (0.018, 0.014, 0.02), 7)):
        add(inst, xform(p, M), m)


def yarn(inst, c, r, m):
    add(inst, ellipsoid(c, (r, r, r * 0.92), 10), m)


def stack(inst, cx, cy, z0, size, mats_, n, rng):
    z = z0
    for i in range(n):
        sx, sy, sz = size
        jx, jy = rng.uniform(-0.006, 0.006, 2)
        add(inst, rbox((cx + jx, cy + jy, z + sz / 2), (sx * rng.uniform(0.95, 1.0), sy * rng.uniform(0.95, 1.0), sz), sz * 0.45, 3),
            mats_[i % len(mats_)])
        z += sz * 0.96


def garment(inst, x, y, z_top, length, width, m):
    """Hanging garment on a rail along y, its flat face toward x (parallel to a front facing x)."""
    add(inst, tube([(x, y - width * 0.45, z_top - 0.05), (x, y, z_top), (x, y + width * 0.45, z_top - 0.05)], 0.004, 6), 'metal')
    add(inst, rbox((x, y, z_top - 0.06 - length / 2), (0.035, width, length), 0.016, 3), m)


def shoe(inst, c, yaw, m, s=1.0):
    c = np.array(c, float)
    M = T(*c) @ R('z', yaw) @ S(s, s, s)
    add(inst, xform(rbox((0, 0, 0.025), (0.09, 0.25, 0.05), 0.02, 3), M), m)
    add(inst, xform(rbox((0, -0.045, 0.065), (0.08, 0.13, 0.05), 0.022, 3), M), m)
    add(inst, xform(box(-0.046, -0.125, 0.0, 0.046, 0.125, 0.012), M), 'rubber')


# ------------------------------------------------------------------------------------------- shell
WIN_W = [(0.55, 1.30), (2.60, 3.35)]            # roof window y ranges (both slopes), u 3.25..4.24
U_WIN = (3.25, 4.24)
DEN_WIN = (1.25, 1.95, 1.131, 1.838)            # y0, y1, u0, u1 (west slope)


def build_shell():
    sk = 'south_skin'
    # roof slabs: three layers, u bands with window gaps
    layers = [(0.0, 0.0195, 'lining'), (0.020, 0.2195, 'core'), (0.220, 0.300, 'snow')]
    for side in ('w', 'e'):
        piece = 'roof_' + side
        for (w0, w1, m) in layers:
            bands = [(0.0007, 1.131, []), (1.1315, 1.838, [DEN_WIN[:2]] if side == 'w' else []),
                     (1.8385, 3.25, []), (3.2505, 4.24, WIN_W), (4.2405, None, [])]
            for (u0, u1, gaps) in bands:
                ys = [0.0]
                for g0, g1 in gaps:
                    ys += [g0, g1]
                ys += [4.50]
                for k in range(0, len(ys), 2):
                    y0, y1 = ys[k], ys[k + 1]
                    PN = ridge_band(side, u0, w0, w1, y0, y1) if u1 is None else slope_box(side, u0, u1, w0, w1, y0, y1)
                    add(piece, PN, m)
                # the south overhang belongs to the section group
                PN = ridge_band(side, u0, w0, w1, -0.20, -0.0005) if u1 is None else slope_box(side, u0, u1, w0, w1, -0.20, -0.0005)
                add(sk, PN, m)
    # window reveals (15 mm white boards), snow drifts and sky panels
    wins = [('w', y0, y1, U_WIN[0], U_WIN[1]) for (y0, y1) in WIN_W] + [('e', y0, y1, U_WIN[0], U_WIN[1]) for (y0, y1) in WIN_W]
    wins.append(('w', DEN_WIN[0], DEN_WIN[1], DEN_WIN[2], DEN_WIN[3]))
    for i, (side, y0, y1, u0, u1) in enumerate(wins):
        rv = 'reveal'
        add(rv, slope_box(side, u0, u1, -0.0005, 0.2995, y0, y0 + 0.015), 'front')
        add(rv, slope_box(side, u0, u1, -0.0005, 0.2995, y1 - 0.015, y1), 'front')
        add(rv, slope_box(side, u0, u0 + 0.015, -0.0005, 0.2995, y0 + 0.0155, y1 - 0.0155), 'front')
        add(rv, slope_box(side, u1 - 0.015, u1, -0.0005, 0.2995, y0 + 0.0155, y1 - 0.0155), 'front')
        # snow drift along the lower outside edge
        x, z = uw(u0 - 0.02, 0.33)
        c = np.array([x, (y0 + y1) / 2, z])
        dr = ellipsoid((0, 0, 0), ((y1 - y0) / 2 + 0.03, 0.10, 0.05), 12)
        Mw = T(*c) @ R('z', math.pi / 2) @ R('x', -math.pi / 4)
        PN = xform(dr, Mw)
        add('snowdrift', PN if side == 'w' else rot_e(xform(dr, T(x, L - (y0 + y1) / 2, z) @ R('z', math.pi / 2) @ R('x', -math.pi / 4))), 'snow')
        add(f'skyp{i}', slope_box(side, u0 - 0.15, u1 + 0.15, 0.55, 0.56, y0 - 0.15, y1 + 0.15), 'skyp')
    # knee wall header over the west bays
    add('room', prism_y([(1.4505, 1.4005), (1.7495, 1.4005), (1.7495, 1.7488), (1.4505, 1.4498)], 0.0005, 4.2995), 'wall')
    # gables (south one in the section group), with window holes
    for (y0, y1, piece, hole) in ((-0.20, -0.0005, sk, (3.25, 4.15, 0.90, 2.40)), (4.3005, 4.50, 'room', (3.45, 3.95, 2.00, 2.80))):
        for (x0, x1, z0, z1) in rect_minus(0.0, XE, -0.025, RX, [hole]):
            poly = under_roof(x0, x1, z0, z1)
            if poly:
                add(piece, prism_y(poly, y0, y1), 'wall')
        hx0, hx1, hz0, hz1 = hole
        yy0, yy1 = (y0, y1)
        # window reveal boards and a sill
        rv = sk if y0 < 0 else 'room'
        add(rv, box(hx0, yy0, hz0, hx0 + 0.012, yy1, hz1), 'front'); add(rv, box(hx1 - 0.012, yy0, hz0, hx1, yy1, hz1), 'front')
        add(rv, box(hx0 + 0.0125, yy0, hz1 - 0.012, hx1 - 0.0125, yy1, hz1), 'front')
        add(rv, box(hx0 + 0.0125, yy0, hz0, hx1 - 0.0125, yy1, hz0 + 0.015), 'front')
    # the sky card behind the south window (south_skin) and the north one (backdrop_n)
    for k in range(6):
        z0, z1 = -1.0 + k * 1.0, -1.0 + (k + 1) * 1.0
        add(sk, box(1.0, -1.64, 4.6 - (k + 1) * 0.9 + 0.0003, 6.4, -1.62, 4.6 - k * 0.9 - 0.0003), f'sky{5 - k}')
    add(sk, box(1.0, -1.618, 0.55, 6.4, -1.612, 0.57), 'skyline')
    add('backdrop_n', box(2.0, 5.60, 0.5, 5.4, 5.62, 4.5), 'sky1')
    # floor: structural slab (three pieces, hatch hole), subfloor sheet, eaves sheets
    add(sk, box(0.0, -0.20, -0.30, XE, -0.0005, -0.0255), 'slab')
    for (x0, x1, y0, y1) in rect_minus(0.0, XE, 0.0, 4.30, [(3.35, 4.05, 3.15, 4.25)]):
        add('room', box(x0, y0, -0.30, x1, y1, -0.0255), 'slab')
    add('room', box(0.0, 4.3005, -0.30, XE, 4.50, -0.0255), 'slab')
    for (x0, x1, y0, y1) in rect_minus(1.7725, 5.6275, 0.0005, 4.2995, [(3.35, 4.05, 3.15, 4.25)]):
        add('room', box(x0, y0, -0.025, x1, y1, -0.0205), 'subfloor')
    add('room', box(5.628, 0.0005, -0.0205, 7.3995, 4.2995, -0.0005), 'front')         # east eaves sheet
    add('room', box(0.3205, 0.0005, -0.0205, 1.7720, 4.2995, -0.0005), 'front')        # den + west bays sheet
    add('room', box(0.30, 0.0005, 0.0, 0.32, 4.2995, 0.30), 'wall')                    # den upstand
    add('room', box(0.0005, 0.0005, -0.0255, 0.2995, 4.2995, -0.0005), 'slab')          # west eaves fill
    # lower storey (four pieces around the hatch shaft) + white shaft lining + ladder
    for (x0, x1, y0, y1) in rect_minus(0.0, XE, 0.0, 4.30, [(3.35, 4.05, 3.15, 4.25)]):
        add('room', box(x0, y0, -2.70, x1, y1, -0.3005), 'slab')
    sh = 'shaft'
    add(sh, box(3.3505, 3.1505, -2.6995, 3.362, 4.2495, -0.026), 'front'); add(sh, box(4.038, 3.1505, -2.6995, 4.0495, 4.2495, -0.026), 'front')
    add(sh, box(3.3625, 3.1505, -2.6995, 4.0375, 3.162, -0.026), 'front'); add(sh, box(3.3625, 4.238, -2.6995, 4.0375, 4.2495, -0.026), 'front')
    add(sh, box(3.3625, 3.1625, -2.6995, 4.0375, 4.2375, -2.69), 'front')
    for x in (3.52, 3.88):
        add('ladder', tube([(x, 3.19, -0.03), (x, 3.92, -2.68)], 0.018, 10), 'oak_z')
    d = 0.14
    while d < 2.68:
        y = 3.19 + 0.73 * (d - 0.03) / 2.65
        add('ladder', tube([(3.52, y, -d), (3.88, y, -d)], 0.014, 8), 'oak_x')
        d += 0.28
    # floor planks: a band present at t = 0 (around the hatch) and six bands that land near to far
    rng = np.random.default_rng(5)
    bands = [(3.15, 4.2995), (2.60, 3.1495), (2.05, 2.5995), (1.50, 2.0495), (0.95, 1.4995), (0.40, 0.9495), (0.0005, 0.3995)]
    k = 0
    for bi, (y0, y1) in enumerate(bands):
        name = 'planks0' if bi == 0 else f'planks{bi}'
        y = y0
        while y < y1 - 0.01:
            ya, yb = y, min(y + 0.18, y1)
            m = 'flA_x' if k % 2 == 0 else 'flB_x'
            xs = sorted([1.7725, 5.6275, float(rng.uniform(2.3, 3.2)), float(rng.uniform(3.9, 5.0))])
            for j in range(3):
                xa, xb = xs[j] + (0.00025 if j else 0), xs[j + 1] - (0.00025 if j < 2 else 0)
                for (pa, pb, qa, qb) in rect_minus(xa, xb, ya, yb, [(3.35, 4.05, 3.15, 4.25)]):
                    add(name, box(pa, qa, -0.02, pb, qb, 0.0), m if j != 1 else ('flB_x' if m == 'flA_x' else 'flA_x'))
            y = yb + 0.0005
            k += 1
    # hatch lid
    add('lid', box(3.353, 3.153, -0.025, 4.047, 4.247, -0.0005), 'oak_y')
    add('lid', box(3.66, 3.18, -0.0005, 3.74, 3.20, 0.0), 'oak_x')       # finger recess lip (flush strip)
    # ridge beam + smoke alarm + LED strip; purlins with LED strips
    add('ridge', box(3.63, 0.0005, 3.48, 3.77, 4.2995, 3.6245), 'oak_y')
    disc('ridge', (3.70, 2.15), 0.06, 3.452, 3.4795, 'front')
    for (ya, yb) in ((0.10, 2.05), (2.25, 4.20)):
        add('ridge_led_off', box(3.665, ya, 3.476, 3.735, yb, 3.4795), 'led_off')
        add('ridge_led', box(3.665, ya, 3.476, 3.735, yb, 3.4795), 'led_on')
    for side in ('w', 'e'):
        for j, (u0, u1) in enumerate(((2.75, 2.87), (4.68, 4.80))):
            nm = f'purlin{j + 1}{side}'
            add(nm, slope_box(side, u0, u1, -0.14, -0.0005, 0.0005, 4.2995), 'oak_y')
            add(nm + '_led_off', slope_box(side, u0 + 0.02, u1 - 0.02, -0.142, -0.1405, 0.10, 4.20), 'led_off')
            add(nm + '_led', slope_box(side, u0 + 0.02, u1 - 0.02, -0.142, -0.1405, 0.10, 4.20), 'led_on')
    # studio box
    st = 'studio'
    add(st, box(-3.0, -4.5, -3.05, 10.4, 8.0, -3.0), 'studio'); add(st, box(-3.0, -4.5, 6.5, 10.4, 8.0, 6.55), 'studio')
    add(st, box(-3.05, -4.5, -3.0, -3.0, 8.0, 6.5), 'studio'); add(st, box(10.4, -4.5, -3.0, 10.45, 8.0, 6.5), 'studio')
    add(st, box(-3.0, -4.55, -3.0, 10.4, -4.5, 6.5), 'studio'); add(st, box(-3.0, 8.0, -3.0, 10.4, 8.05, 6.5), 'studio')


# ------------------------------------------------------------------------------------------- west knee wall
DZ = [(0.06, 0.39), (0.40, 0.73), (0.74, 1.07), (1.08, 1.40)]       # drawer front z ranges
XF0, XF1 = 1.752, 1.772                                             # drawer front x
W1_HINGE = (1.772, 0.07)


def carcass(inst, y0, y1, back='birch_x', z1=1.40):
    t = 0.018
    add(inst, box(1.45, y0, 0.0005, 1.75, y0 + t, z1), 'front')
    add(inst, box(1.45, y1 - t, 0.0005, 1.75, y1, z1), 'front')
    add(inst, box(1.468, y0 + t, 0.0005, 1.75, y1 - t, 0.058), 'front')            # plinth
    add(inst, box(1.468, y0 + t, z1 - t, 1.75, y1 - t, z1), 'front')               # top
    add(inst, box(1.45, y0 + t, 0.0005, 1.468, y1 - t, z1), back)                  # back (den side)


def drawer(inst, y0, y1, z0, z1, depth=0.25, lip=True, by=None):
    """Front (x 1.752..1.772) with a finger lip on its top edge, plus an open box behind it."""
    add(inst, box(XF0, y0, z0, XF1, y1, z1 - (0.012 if lip else 0.0)), 'front')
    if lip:
        add(inst, box(XF0, y0, z1 - 0.012, XF1 - 0.008, y1, z1), 'front')
    yi0, yi1 = by if by else (y0 + 0.02, y1 - 0.02)
    open_box(inst, XF0 - depth, yi0, z0 + 0.01, XF0 - 0.0005, yi1, z1 - 0.03, 'white_in', 0.012, 'z+')


def build_west(rng):
    # fillers and pilasters
    add('room', box(1.45, 0.0005, 0.0005, 1.772, 0.0695, 1.40), 'front')
    add('room', box(1.45, 1.07, 0.0005, 1.772, 1.12, 1.40), 'front')
    add('room', box(1.45, 2.12, 0.0005, 1.772, 2.17, 1.40), 'front')
    add('room', box(1.45, 3.17, 0.0005, 1.772, 3.22, 1.40), 'front')
    add('room', box(1.45, 3.92, 0.0005, 1.772, 4.2995, 1.40), 'front')
    # W1 secret bay: carcass + four drawers (d2 slides, holds socks)
    carcass('w1_car', 0.07, 1.012)
    add('w1_car', box(1.7505, 0.075, 0.0005, 1.7515, 1.012, 0.06), 'front')          # toe strip under d1
    # front overhang (fronts run past the carcass end to 1.062, like a chamfer)
    for k, (z0, z1) in enumerate(DZ):
        nm = 'w1_d2' if k == 1 else 'w1_car'
        if k == 1:
            drawer(nm, 0.075, 1.062, z0, z1, depth=0.26, by=(0.095, 0.985))
        else:
            add(nm, box(XF0, 0.075, z0, XF1, 1.062, z1 - 0.012), 'front')
            add(nm, box(XF0, 0.075, z1 - 0.012, XF1 - 0.008, 1.062, z1), 'front')
    # socks: a grid of rolled socks in W1 d2 (rides in the drawer) and the coiled sock
    socks = ['k_mustard', 'k_rose', 'k_mint', 'k_sky', 'k_white', 'k_sage']
    i = 0
    for yy in np.arange(0.14, 0.96, 0.075):
        for xx in (1.545, 1.615, 1.685):
            if xx > 1.6 and abs(yy - 0.59) < 0.05:
                continue
            roll('w1_socks', (xx, yy, 0.453), 0.028, 0.06, 'x', socks[i % 6]); i += 1
    sp = 'w1_sock'
    pts = [(1.65 + 0.032 * math.cos(a), 0.59 + 0.032 * math.sin(a), 0.437 + 0.016 * a / (2 * math.pi)) for a in np.linspace(0, 6 * math.pi, 60)]
    add(sp, tube(pts, 0.011, 8), 'k_rose')
    add(sp, ellipsoid((1.65, 0.59, 0.50), (0.036, 0.036, 0.024), 10), 'k_rose')
    # the channel card (pilaster's south face) and the hairline in the reveal
    add('w1_card', box(1.46, 1.0690, 0.10, 1.74, 1.0695, 1.35), 'card')
    add('w1_hairline', box(1.7695, 1.063, 0.06, 1.770, 1.069, 1.38), 'hair')
    # W2: 3 x 3 open cubbies with books (one piece per cubby so they fly in one by one)
    t = 0.018
    add('w2', box(1.45, 1.12, 0.0005, 1.772, 1.13, 1.40), 'front'); add('w2', box(1.45, 2.11, 0.0005, 1.772, 2.12, 1.40), 'front')
    for (y0, y1) in ((1.45, 1.46), (1.78, 1.79)):
        add('w2', box(1.468, y0, 0.0005, 1.772, y1, 1.40), 'front')
    for (z0, z1) in ((0.0005, 0.04), (0.46, 0.48), (0.92, 0.94), (1.38, 1.40)):
        add('w2', box(1.468, 1.1305, z0, 1.772, 2.1095, z1), 'front')
    add('w2', box(1.45, 1.13, 0.04, 1.468, 2.11, 1.38), 'birch_x')
    rows = [(0.04, 0.46), (0.48, 0.92), (0.94, 1.38)]
    cols = [(1.13, 1.45), (1.46, 1.78), (1.79, 2.11)]
    ci = 0
    for (z0, z1) in rows:
        for (y0, y1) in cols:
            books_x(f'w2bk{ci}', 1.765, y0 + 0.002, y1 - 0.002, z0, (z1 - z0) - 0.04, rng, BOOKPAL)
            ci += 1
    # W3 and W4: drawers
    carcass('w3_car', 2.17, 3.17)
    carcass('w4_car', 3.22, 3.92)
    for k, (z0, z1) in enumerate(DZ):
        nm = f'w3_d{k + 1}' if k < 3 else 'w3_car'
        if k < 3:
            drawer(nm, 2.175, 3.165, z0, z1)
        else:
            add(nm, box(XF0, 2.175, z0, XF1, 3.165, z1 - 0.012), 'front'); add(nm, box(XF0, 2.175, z1 - 0.012, XF1 - 0.008, 3.165, z1), 'front')
        nm = f'w4_d{k + 1}' if k in (1, 2) else 'w4_car'
        if k in (1, 2):
            drawer(nm, 3.225, 3.915, z0, z1)
        else:
            add(nm, box(XF0, 3.225, z0, XF1, 3.915, z1 - 0.012), 'front'); add(nm, box(XF0, 3.225, z1 - 0.012, XF1 - 0.008, 3.915, z1), 'front')
    # W4 d2: 8 rolled tees, d3: jeans rolls (built at rest inside the closed drawers)
    tees = ['k_sky', 'k_rose', 'k_mint', 'k_white', 'k_mustard', 'k_slate', 'k_sage', 'k_charcoal']
    for i, m in enumerate(tees):
        roll(f'tee{i}', (1.625, 3.285 + 0.08 * i, 0.457), 0.034, 0.19, 'x', m)
    for i, m in enumerate(('k_denim', 'k_slate', 'k_denim', 'k_sky', 'k_denim')):
        roll(f'jeans{i}', (1.625, 3.29 + 0.13 * i, 0.805), 0.042, 0.20, 'x', m)
    # W3 d1: a rainbow tray of markers; d2: plain game boxes; d3: balls of yarn
    add('w3_c1', box(1.53, 2.24, 0.0825, 1.74, 3.10, 0.0895), 'white_in')
    mk = ['b_terra', 'b_rose', 'b_mustard', 'b_sage', 'b_mint', 'b_sky', 'b_slate', 'b_denim', 'b_charcoal', 'b_white']
    for i in range(22):
        y = 2.27 + 0.037 * i
        add('w3_c1', tube([(1.55, y, 0.099), (1.72, y, 0.099)], 0.0085, 8), mk[i % len(mk)])
    for i, m in enumerate(('b_slate', 'b_mustard', 'b_sky', 'b_terra', 'b_mint', 'b_rose')):
        add('w3_c2', box(1.52, 2.215 + 0.152 * i, 0.4225, 1.74, 2.355 + 0.152 * i, 0.47 + 0.03 * (i % 3)), m)
    ycol = ['k_mustard', 'k_rose', 'k_sage', 'k_sky', 'k_mint', 'k_terra', 'k_slate', 'k_white']
    for i in range(12):
        yarn('w3_c3', (1.57 + 0.11 * (i % 2), 2.27 + 0.16 * (i // 2), 0.813), 0.05, ycol[i % 8])


# ------------------------------------------------------------------------------------------- the den
def build_den(rng):
    # partition (y 2.10..2.12) with five cubby openings
    holes = [(0.64, 0.88, 0.27, 0.55), (0.90, 1.14, 0.27, 0.55), (0.90, 1.14, 0.57, 0.85),
             (1.16, 1.40, 0.27, 0.55), (1.16, 1.40, 0.57, 0.85)]
    for (x0, x1, z0, z1) in rect_minus(0.3205, 1.4495, 0.0, 1.4495, holes):
        poly = under_roof(x0, x1, z0, z1, west_only=True)
        if poly:
            add('den', prism_y(poly, 2.10, 2.12), 'wall')
    for (x0, x1, z0, z1) in holes:
        open_box('den', x0, 2.1205, z0, x1, 2.38, z1, 'white_in', 0.01, 'y-')
    # cubby contents
    yarn('den_c', (0.70, 2.25, 0.327), 0.045, 'k_mustard'); yarn('den_c', (0.80, 2.27, 0.324), 0.042, 'k_rose')
    yarn('den_c', (0.75, 2.27, 0.40), 0.04, 'k_rose')
    plush('den_c', (1.02, 2.25, 0.345), 0.95, 'p_mint')
    books_y('den_c', 2.14, 0.91, 1.13, 0.58, 0.24, rng, ['b_slate', 'b_sky', 'b_terra'], depth=(0.15, 0.20))
    plush('den_c', (1.28, 2.25, 0.345), 0.95, 'p_sky', yaw=0.2)
    yarn('den_c', (1.22, 2.26, 0.627), 0.045, 'k_sage'); yarn('den_c', (1.30, 2.27, 0.622), 0.04, 'k_sage')
    books_y('den_c', 2.14, 1.33, 1.395, 0.58, 0.24, rng, ['b_mustard', 'b_white'], depth=(0.15, 0.20))
    # platform, seat cushion, pillows
    add('den', box(0.55, 0.03, 0.0, 1.435, 2.09, 0.25), 'birch_y')
    add('den', rbox((1.19, 1.06, 0.29), (0.48, 2.02, 0.08), 0.02, 3), 'cushion')
    for (y0, y1, m) in ((0.86, 1.08, 'p_sky'), (1.15, 1.37, 'p_mint'), (1.45, 1.67, 'p_mustard'), (1.78, 2.00, 'lilac')):
        pillow('den_pil', (1.34, (y0 + y1) / 2, 0.47), (0.22, 0.12, 0.28), 0.0, m, yaw=math.pi / 2)
    # den light panel on the slope (face emissive), housing
    add('den_panel', slope_box('w', 0.45, 1.05, -0.012, -0.006, 0.12, 1.12), 'denp')
    # book ledge on W2's back (spines facing -x, into the den)
    for z in (0.70, 1.02):
        add('den', box(1.33, 1.15, z - 0.018, 1.4495, 2.05, z), 'birch_y')
        books_x('den_books', 1.338, 1.16, 2.04, z, 0.20, rng, BOOKPAL, depth=(0.08, 0.095), sign=-1)
    # headphones (rides on W1 until 37.75): band + two cups
    hp = 'phones'
    cx, cy, cz = 1.405, 0.35, 1.18
    pts = [(cx, cy + 0.085 * math.cos(a), cz - 0.09 + 0.10 * math.sin(a)) for a in np.linspace(0.1, math.pi - 0.1, 16)]
    add(hp, tube(pts, 0.009, 8), 'metal')
    for sg in (-1, 1):
        add(hp, xform(lathe(rprof(0.038, -0.018, 0.018, 0.012, 3), 18), T(cx, cy + sg * 0.085, cz - 0.10) @ R('x', math.pi / 2)), 'lilac_s')
    add('w1_car', box(1.432, 0.345, 1.16, 1.4495, 0.355, 1.20), 'metal')          # the hook on the bay back
    # snack crate (birch) + lid (hinged on its south edge) + three plain packs
    open_box('crate', 0.68, 0.15, 0.25, 0.90, 0.35, 0.40, 'birch_x', 0.012, 'z+')
    add('crate_lid', box(0.68, 0.15, 0.40, 0.90, 0.35, 0.412), 'birch_x')
    for i, m in enumerate(('b_mustard', 'b_rose', 'b_mint')):
        add(f'pack{i}', rbox((0.725 + 0.065 * i, 0.25, 0.345), (0.05, 0.14, 0.09), 0.012, 3), m)


# ------------------------------------------------------------------------------------------- east wall
def build_east(rng):
    # east knee wall panel around the openings
    holes = [(0.12, 0.82, 0.02, 1.68), (0.95, 1.60, 0.03, 0.88), (0.98, 1.57, 1.00, 1.55), (2.30, 4.00, 0.80, 1.40)]
    for (y0, y1, z0, z1) in rect_minus(0.0005, 4.2995, 0.0005, 1.7495, holes):
        add('room', box(5.6505, y0, z0, 5.67, y1, z1), 'wall')
    # cavity sleeves (white) behind E1, E2
    for (ya, yb) in ((0.10, 0.11), (0.83, 0.84)):
        add('room', prism_y(under_roof(5.6705, 6.62, 0.0, 1.70, gap=0.002), ya, yb), 'white_in')
    add('room', box(6.61, 0.11, 0.0, 6.62, 0.83, 0.77), 'white_in')
    open_box('room', 5.6705, 0.93, 0.0, 6.50, 1.62, 0.88, 'white_in', 0.01, 'x-')
    # E1 pull-out wardrobe: front, base, sloped top, back, south side; open on the north side
    e1 = 'e1'
    add(e1, box(5.628, 0.12, 0.02, 5.65, 0.82, 1.68), 'front')
    add(e1, box(5.6505, 0.12, 0.02, 6.55, 0.82, 0.04), 'front')
    add(e1, prism_y([(5.6505, 1.68 - 0.018), (5.6505, 1.68), (6.55, 0.78), (6.55, 0.78 - 0.018)], 0.12, 0.82), 'front')
    add(e1, box(6.532, 0.12, 0.04, 6.55, 0.82, 0.7615), 'front')
    add(e1, prism_y([(5.6505, 0.04), (6.5315, 0.04), (6.5315, 0.7805), (5.6505, 1.6615)], 0.12, 0.138), 'front')
    add(e1, box(6.22, 0.14, 0.44, 6.5315, 0.80, 0.458), 'birch_x')                    # shelf at 0.45 (low end)
    add(e1, tube([(5.69, 0.47, 1.14), (6.16, 0.47, 1.14)], 0.0095, 10), 'metal')        # rail (along x)
    gcol = ['k_sage', 'k_sky', 'k_rose', 'k_mustard', 'k_denim']
    for i, m in enumerate(gcol):
        gx = 5.73 + 0.10 * i
        add(f'e1_g{i}', tube([(gx, 0.47 - 0.14, 1.09), (gx, 0.47, 1.14), (gx, 0.47 + 0.14, 1.09)], 0.004, 6), 'metal')
        ln = [0.62, 0.50, 0.58, 0.46, 0.54][i]
        add(f'e1_g{i}', rbox((gx, 0.47, 1.08 - ln / 2), (0.035, 0.32, ln), 0.016, 3), m)
    stack('e1_st', 6.37, 0.33, 0.458, (0.24, 0.24, 0.045), ['k_sky', 'k_white', 'k_charcoal'], 3, rng)
    stack('e1_st', 6.37, 0.62, 0.458, (0.24, 0.24, 0.045), ['k_white', 'k_charcoal', 'k_sky'], 2, rng)
    shoe('e1_sh', (5.78, 0.30, 0.04), 0.0, 'b_white', 0.9); shoe('e1_sh', (5.88, 0.30, 0.04), 0.0, 'b_white', 0.9)
    shoe('e1_sh', (6.02, 0.62, 0.04), 0.0, 'b_sage', 0.9); shoe('e1_sh', (6.12, 0.62, 0.04), 0.0, 'b_sage', 0.9)
    # E2 eaves drawer: deep bin with a false bottom, nine folded sweaters on top
    e2 = 'e2'
    add(e2, box(5.628, 0.955, 0.03, 5.65, 1.595, 0.868), 'front')
    add(e2, box(5.628, 0.955, 0.868, 5.642, 1.595, 0.88), 'front')
    open_box(e2, 5.6505, 0.96, 0.03, 6.45, 1.59, 0.86, 'white_in', 0.014, 'z+')
    add(e2, box(5.664, 0.974, 0.70, 6.436, 1.576, 0.715), 'white_in')
    sw = ['k_terra', 'k_slate', 'k_sage', 'k_mustard', 'k_rose', 'k_sky', 'k_denim', 'k_white', 'k_mint']
    for i, m in enumerate(sw):
        cx = 5.80 + 0.25 * (i % 3); cy = 1.07 + 0.205 * (i // 3)
        stack(f'sw{i}', cx, cy, 0.7155, (0.22, 0.18, 0.05), [m, m], 2, rng)
    # niche above E2: white lined, plant, speaker, globe lamp
    open_box('room', 5.6505, 0.98, 1.00, 5.80, 1.57, 1.55, 'white_in', 0.01, 'x-')
    plant('niche_pl', 5.725, 1.10, 1.01, 0.04, 0.07, rng, 8)
    add('niche_sp', rbox((5.725, 1.28, 1.10), (0.09, 0.12, 0.18), 0.02, 3), 'speaker')
    add('niche_lamp', lathe(rprof(0.035, 1.01, 1.03, 0.008, 2), 18, (5.725, 1.46)), 'front')
    add('niche_lamp', ellipsoid((5.725, 1.46, 1.09), (0.055, 0.055, 0.055), 12), 'paper')
    add('niche_on', ellipsoid((5.725, 1.46, 1.09), (0.056, 0.056, 0.056), 12), 'bulb')
    # bed: oak platform with two drawers facing west, mattress, duvet, pillows, lilac throw
    bd = 'bed'
    add(bd, box(4.60, 2.20, 0.0005, 5.60, 2.30, 0.36), 'oak_x')                           # south end
    add(bd, box(4.60, 4.05, 0.0005, 5.60, 4.10, 0.36), 'oak_x')
    add(bd, box(4.60, 3.15, 0.0005, 4.65, 3.20, 0.33), 'oak_z')
    add(bd, box(4.60, 2.30, 0.33, 5.60, 4.05, 0.36), 'oak_y')
    add(bd, box(5.15, 2.30, 0.0005, 5.60, 4.05, 0.33), 'white_in')
    add(bd, box(4.65, 2.30, 0.0005, 5.15, 4.05, 0.012), 'white_in')
    for nm, (y0, y1), dep in (('bedA', (2.30, 3.15), 0.50), ('bedB', (3.20, 4.05), 0.40)):
        add(nm, box(4.60, y0 + 0.004, 0.03, 4.622, y1 - 0.004, 0.325), 'oak_y')
        add(nm, box(4.60, (y0 + y1) / 2 - 0.08, 0.30, 4.596, (y0 + y1) / 2 + 0.08, 0.31), 'oak_y')
        open_box(nm, 4.622, y0 + 0.02, 0.035, 4.622 + dep - 0.01, y1 - 0.02, 0.30, 'white_in', 0.012, 'z+')
    stack('bedA_c', 4.78, 2.48, 0.05, (0.26, 0.30, 0.06), ['k_sky', 'k_sky'], 2, rng)
    stack('bedA_c', 4.78, 2.82, 0.05, (0.26, 0.30, 0.06), ['k_mint', 'k_mint'], 2, rng)
    for i, m in enumerate(('p_mint', 'p_rose', 'p_mustard')):
        plush('bedA_c', (5.01, 2.45 + 0.24 * i, 0.12), 0.9, m, yaw=0.3 * i)
    for i, m in enumerate(('b_white', 'b_charcoal', 'b_sage', 'b_terra')):
        y = 3.32 + 0.19 * i
        shoe('bedB_c', (4.74, y - 0.03, 0.047), math.pi / 2, m, 0.8); shoe('bedB_c', (4.74, y + 0.05, 0.047), math.pi / 2, m, 0.8)
    add('mattress', rbox((5.10, 3.15, 0.45), (0.98, 1.88, 0.18), 0.05, 5), 'mattress')
    add('duvet', rbox((5.10, 2.98, 0.565), (1.04, 1.50, 0.06), 0.025, 4), 'duvet')
    add('duvet', rbox((5.10, 3.72, 0.58), (1.04, 0.16, 0.08), 0.035, 4), 'duvet')
    for x in (4.86, 5.34):
        pillow('pillows', (x, 3.92, 0.62), (0.44, 0.12, 0.30), -1.2, 'duvet')
    add('throw', rbox((5.10, 2.50, 0.605), (1.06, 0.40, 0.035), 0.015, 4), 'lilac')
    # headboard cubbies (three, open to the south) + lamp on top
    hb = 'headboard'
    add(hb, box(4.60, 4.10, 0.0005, 5.65, 4.2995, 0.02), 'front')
    add(hb, box(4.60, 4.10, 1.082, 5.65, 4.2995, 1.10), 'front')
    add(hb, box(4.60, 4.28, 0.02, 5.65, 4.2995, 1.082), 'front')
    for x in (4.60, 4.94, 5.28, 5.632):
        add(hb, box(x, 4.10, 0.02, x + 0.018, 4.28, 1.082), 'front')
    for (xa, xb) in ((4.618, 4.94), (4.958, 5.28), (5.298, 5.632)):
        add(hb, box(xa, 4.10, 0.55, xb, 4.28, 0.568), 'front')
    # (open faces at y 4.10 above the mattress are visible from the south: z 0.62..1.08 shelf)
    books_y('hb_c', 4.105, 4.625, 4.93, 0.568, 0.30, rng, BOOKPAL, depth=(0.12, 0.15))
    plant('hb_c', 5.11, 4.20, 0.568, 0.045, 0.07, rng, 8)
    books_y('hb_c', 4.105, 5.30, 5.62, 0.568, 0.30, rng, BOOKPAL, depth=(0.12, 0.15))
    lp = 'hb_lamp'
    add(lp, lathe(rprof(0.05, 1.10, 1.115, 0.005, 2), 24, (5.10, 4.20)), 'front')
    add(lp, tube([(5.10, 4.20, 1.11), (5.10, 4.20, 1.24)], 0.006, 8), 'metal')
    add(lp, lathe([(0.01, 1.36), (0.05, 1.355), (0.085, 1.25), (0.088, 1.24)], 24, (5.10, 4.20)), 'paper')
    add('hb_lamp_on', ellipsoid((5.10, 4.20, 1.29), (0.025, 0.025, 0.02), 8), 'bulb')
    # E3: five cubbies recessed above the bed
    e3 = 'e3'
    add(e3, box(5.6505, 2.30, 0.80, 5.82, 4.00, 0.818), 'front')
    add(e3, box(5.6505, 2.30, 1.382, 5.82, 4.00, 1.40), 'front')
    add(e3, box(5.80, 2.30, 0.818, 5.82, 4.00, 1.382), 'white_in')
    ys = [2.30 + k * 0.34 for k in range(6)]
    for y in ys:
        y0 = min(y, 4.00 - 0.02)
        add(e3, box(5.6505, y0, 0.818, 5.80, y0 + 0.02, 1.382), 'front')
    for k in range(5):
        y0 = ys[k] + 0.02
        if k in (0, 3):
            books_x(f'e3_c{k}', 5.658, y0 + 0.01, y0 + 0.30, 0.818, 0.30, rng, BOOKPAL, depth=(0.10, 0.12), sign=-1)
        elif k == 1:
            plush(f'e3_c{k}', (5.73, y0 + 0.16, 0.89), 1.0, 'p_rose', yaw=math.pi / 2)
        elif k == 2:
            plant(f'e3_c{k}', 5.73, y0 + 0.16, 0.818, 0.045, 0.07, rng, 8)
        else:
            plush(f'e3_c{k}', (5.73, y0 + 0.16, 0.89), 1.0, 'p_sky', yaw=math.pi / 2)


# ------------------------------------------------------------------------------------------- south: desk
def build_desk(rng):
    d = 'desk'
    add(d, box(2.90, 0.0005, 0.72, 4.50, 0.60, 0.75), 'oak_x')
    add(d, box(2.90, 0.0005, 0.0005, 2.92, 0.58, 0.7195), 'oak_z')
    add(d, box(2.92, 0.0005, 0.45, 4.06, 0.015, 0.7195), 'front')                     # modesty panel
    pd = 'pedestal'
    add(pd, box(4.06, 0.0005, 0.0005, 4.078, 0.60, 0.7195), 'front')
    add(pd, box(4.482, 0.0005, 0.0005, 4.50, 0.60, 0.7195), 'front')
    add(pd, box(4.078, 0.0005, 0.0005, 4.482, 0.60, 0.05), 'front')
    add(pd, box(4.078, 0.0005, 0.05, 4.482, 0.018, 0.7195), 'front')
    for nm, (z0, z1) in (('ped_d1', (0.40, 0.71)), ('ped_d2', (0.06, 0.39))):
        add(nm, box(4.08, 0.585, z0, 4.48, 0.60, z1 - 0.01), 'front')
        add(nm, box(4.08, 0.585, z1 - 0.01, 4.48, 0.592, z1), 'front')
        open_box(nm, 4.09, 0.06, z0 + 0.01, 4.47, 0.5845, z1 - 0.04, 'white_in', 0.01, 'z+')
    pc = ['b_terra', 'b_mustard', 'b_sage', 'b_sky', 'b_rose', 'b_slate', 'b_mint']
    for k, m in enumerate(pc):
        add('ped_c1', tube([(4.12 + 0.022 * k, 0.12, 0.43), (4.12 + 0.022 * k, 0.30, 0.43)], 0.0065, 6), m)
    for k, m in enumerate(('b_mustard', 'b_sky', 'b_rose')):
        add('ped_c1', box(4.30, 0.10 + 0.14 * k, 0.42, 4.45, 0.22 + 0.14 * k, 0.435 + 0.01 * k), m)
    for k, m in enumerate(('k_mustard', 'k_rose', 'k_sky', 'k_mustard', 'k_sage')):
        roll('ped_c2', (4.13 + 0.075 * k, 0.32, 0.12), 0.035, 0.46, 'y', m.replace('k_', 'b_'))
    # pegboard + items
    pg = 'pegboard'
    add(pg, box(2.94, 0.0005, 1.00, 3.21, 0.02, 1.85), 'front')
    pgi = 'peg_items'
    add('peg0', xform(lathe(rprof(0.035, -0.012, 0.012, 0.004, 2), 18), T(3.02, 0.045, 1.70) @ R('x', math.pi / 2)), 'b_mint')
    add('peg1', lathe([(0, 1.40), (0.03, 1.40), (0.031, 1.50), (0.027, 1.50), (0.026, 1.41), (0, 1.41)], 18, (3.13, 0.055)), 'ceramic')
    for k, m in enumerate(('b_terra', 'b_sky', 'b_mustard')):
        add('peg1', tube([(3.12 + 0.01 * k, 0.05, 1.42), (3.12 + 0.016 * k, 0.05 + 0.005 * k, 1.56)], 0.005, 6), m)
    open_box('peg2', 2.97, 0.025, 1.12, 3.12, 0.10, 1.22, 'b_sage', 0.008, 'z+')
    add('peg3', tube([(3.08, 0.03, 1.80), (3.15, 0.03, 1.66)], 0.005, 6), 'metal')
    add('peg3', tube([(3.15, 0.03, 1.80), (3.08, 0.03, 1.66)], 0.005, 6), 'metal')
    # clamp lamp (white) at the west end
    lp = 'dlamp'
    add(lp, box(2.95, 0.17, 0.75, 3.01, 0.23, 0.77), 'front')
    add(lp, tube([(2.98, 0.20, 0.76), (2.98, 0.20, 1.10), (2.99, 0.24, 1.20)], 0.007, 8), 'front')
    add(lp, xform(lathe([(0.01, 0.06), (0.03, 0.05), (0.055, -0.01), (0.058, -0.02)], 24), T(2.99, 0.25, 1.17) @ R('x', 0.5)), 'front')
    add('dlamp_on', ellipsoid((2.99, 0.255, 1.155), (0.018, 0.018, 0.014), 8), 'bulb')
    # closed laptop, plant, sketchbook
    add('laptop', rbox((3.65, 0.30, 0.758), (0.32, 0.22, 0.016), 0.006, 3), 'laptop')
    plant('dplant', 4.00, 0.15, 0.75, 0.045, 0.08, rng, 9)
    add('sketch', box(3.475, 0.375, 0.75, 3.625, 0.525, 0.762), 'b_sage')
    add('sketch', box(3.478, 0.378, 0.7625, 3.622, 0.522, 0.7635), 'paper')
    # round white stool (lands pulled out), rug
    add('stool', lathe(rprof(0.20, 0.42, 0.46, 0.02, 3), 32, (3.55, 1.10)), 'front')
    add('stool', lathe(rprof(0.13, 0.0005, 0.03, 0.01, 2), 28, (3.55, 1.10)), 'front')
    add('stool', tube([(3.55, 1.10, 0.03), (3.55, 1.10, 0.42)], 0.03, 14), 'metal')
    for k, m in enumerate(('p_sky', 'p_mint', 'lilac', 'p_mustard')):          # striped rug, four muted bands
        y0 = 1.40 + 0.375 * k
        add(f'rug{k}', rbox((3.40, y0 + 0.1875, 0.004), (2.00, 0.373, 0.008), 0.003, 3), m)
    for k, m in enumerate(('b_rose', 'b_sky', 'b_mustard')):                   # plain coloured cards on the pegboard
        add('peg_cards', box(2.97 + 0.075 * k, 0.0205, 1.30 + 0.04 * (k % 2), 3.035 + 0.075 * k, 0.024, 1.40 + 0.04 * (k % 2)), m)
    add('pen_pot', lathe([(0, 0.75), (0.035, 0.75), (0.036, 0.85), (0.031, 0.85), (0.030, 0.76), (0, 0.76)], 20, (3.30, 0.45)), 'b_mint')
    for k, m in enumerate(('b_terra', 'b_sky', 'b_mustard', 'b_rose')):
        add('pen_pot', tube([(3.30 + 0.012 * math.cos(k * 1.6), 0.45 + 0.012 * math.sin(k * 1.6), 0.77), (3.30 + 0.02 * math.cos(k * 1.6), 0.45 + 0.02 * math.sin(k * 1.6), 0.90)], 0.005, 6), m)
    for k, m in enumerate(('b_slate', 'b_mustard', 'b_rose')):
        add('desk_bk', box(4.18 - 0.01 * k, 0.25 + 0.008 * k, 0.75 + 0.03 * k, 4.42 - 0.01 * k, 0.42 + 0.008 * k, 0.78 + 0.03 * k - 0.0005), m)


# ------------------------------------------------------------------------------------------- north: collection wall
ROW_Z = [0.30, 0.65, 1.00, 1.35, 1.70, 2.05, 2.40, 2.75]
ROW_X0 = [1.80, 1.80, 1.80, 1.80, 2.05, 2.40, 2.75, 3.10]


def build_collection(rng):
    cw = 'coll'
    add(cw, box(3.28, 4.02, 0.0005, 3.30, 4.2995, 2.77), 'front')                       # east end
    add(cw, box(2.58, 4.02, 0.0005, 2.60, 4.2995, 0.28), 'front')
    add(cw, box(3.10, 4.02, 0.0005, 3.12, 4.2995, 0.28), 'front')
    for k, (z, x0) in enumerate(zip(ROW_Z, ROW_X0)):
        add(f'shelf{k}', box(x0, 4.02, z - 0.02, 3.28, 4.2995, z), 'front')
        add(f'shelf{k}_led_off', box(x0 + 0.02, 4.03, z - 0.0215, 3.26, 4.045, z - 0.0205), 'led_off')
        add(f'shelf{k}_led', box(x0 + 0.02, 4.03, z - 0.0215, 3.26, 4.045, z - 0.0205), 'led_on')
    # the teen's box (white, lands by the hatch, later slides into the slot under row 1)
    bx = 'tbox'
    open_box(bx, 2.65, 4.03, 0.0005, 3.05, 4.29, 0.24, 'front', 0.012, 'z+')
    # 16 items, each built on its shelf
    items = []
    def it(name, fn):
        items.append(name); fn(name)
    z = ROW_Z
    it('ci0', lambda n: add(n, lathe([(0, z[0]), (0.04, z[0]), (0.05, z[0] + 0.10), (0.03, z[0] + 0.14), (0, z[0] + 0.14)], 18, (1.95, 4.16)), 'b_mint'))
    it('ci1', lambda n: add(n, lathe([(0, z[0]), (0.045, z[0]), (0.04, z[0] + 0.09), (0, z[0] + 0.09)], 18, (2.15, 4.16)), 'b_rose'))
    it('ci2', lambda n: add(n, box(2.40, 4.25, z[0], 2.70, 4.27, z[0] + 0.30), 'b_mustard'))
    it('ci3', lambda n: add(n, box(2.75, 4.24, z[0], 3.05, 4.26, z[0] + 0.30), 'b_sky'))
    it('ci4', lambda n: add(n, rbox((2.00, 4.15, z[1] + 0.05), (0.13, 0.08, 0.10), 0.015, 3), 'laptop'))
    it('ci5', lambda n: plant(n, 2.40, 4.16, z[1], 0.045, 0.07, rng, 8))
    it('ci6', lambda n: [shoe(n, (2.75, 4.16, z[1]), math.pi / 2, 'b_white', 0.85), shoe(n, (2.75, 4.16, z[1] + 0.105), math.pi / 2, 'b_sage', 0.85)])
    it('ci7', lambda n: plush(n, (3.12, 4.16, z[1] + 0.07), 1.0, 'p_mustard'))
    it('ci8', lambda n: stack(n, 2.00, 4.16, z[2], (0.17, 0.24, 0.018), ['b_terra', 'b_sky', 'b_mint', 'b_mustard', 'b_rose'], 5, rng))
    it('ci9', lambda n: plush(n, (2.40, 4.16, z[2] + 0.07), 1.0, 'p_sky'))
    it('ci10', lambda n: add(n, lathe([(0, z[2]), (0.05, z[2]), (0.045, z[2] + 0.12), (0, z[2] + 0.12)], 18, (2.80, 4.16)), 'b_sky'))
    it('ci11', lambda n: plant(n, 3.12, 4.16, z[2], 0.05, 0.08, rng, 9))
    it('ci12', lambda n: plush(n, (2.10, 4.16, z[3] + 0.07), 1.0, 'p_rose'))
    it('ci13', lambda n: add(n, rbox((2.60, 4.16, z[3] + 0.06), (0.14, 0.14, 0.12), 0.03, 3), 'b_sage'))
    it('ci14', lambda n: plant(n, 3.05, 4.16, z[3], 0.04, 0.06, rng, 7))
    it('ci15', lambda n: plush(n, (2.55, 4.16, z[4] + 0.07), 1.0, 'p_mint'))
    # a few fixed pieces on the high rows so the stepped wall is never bare
    books_y('coll_bk', 4.03, 2.85, 3.26, z[4], 0.28, rng, BOOKPAL, depth=(0.14, 0.18))
    books_y('coll_bk', 4.03, 2.45, 3.00, z[5], 0.28, rng, BOOKPAL, depth=(0.14, 0.18))
    add('coll_bk', lathe([(0, z[6]), (0.05, z[6]), (0.04, z[6] + 0.12), (0, z[6] + 0.12)], 18, (3.05, 4.16)), 'b_terra')
    plant('coll_bk', 3.20, 4.16, z[7], 0.035, 0.06, rng, 7)
    return items


def build_all(rng):
    materials()
    build_shell()
    build_west(rng)
    build_den(rng)
    build_east(rng)
    build_desk(rng)
    return build_collection(rng)
