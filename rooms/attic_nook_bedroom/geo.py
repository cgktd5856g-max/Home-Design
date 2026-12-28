"""Geometry for The Sad Attic Nook Becomes a Dream Bedroom (N7). Every piece is built where it finally rests.

Axes: x east, y north, z up (metres). Attic x 0..W, y 0..D. Knee walls 1.20 m at x = 0 and x = W; ridge at x = RX,
z = RZ. Roof inner surface: z = KW + K x (west), z = KW + K (W - x) (east). See PLAN.md for the layout.
"""
import math

import numpy as np

import roomkit as rk
from roomkit import (srgb, mat, add, box, grid_tris, lathe, rprof, tube, ellipsoid, rbox, T, S, R, about, xform, wood,
                     wood_mats)
import kitprops as kp

W, D = 3.4, 4.2
KW, RZ = 1.20, 2.60
RX = W / 2
K = (RZ - KW) / RX                               # 0.8235: 39.5 degrees
TH = 0.16                                        # roof slab thickness (vertical)
EAVE = 0.70                                      # the roof runs on behind the knee walls to x = -EAVE / W + EAVE
RAFT_Y = (0.30, 1.00, 1.70, 2.95, 3.65)          # rafter centres (the gap 1.70..2.95 holds the skylight)
RAFT_W, RAFT_D = 0.07, 0.08                      # rafter width (y) and depth below the plaster (vertical)

# west knee wall built-ins (y ranges), the slope wardrobe, the east side
WU_Y = [(0.25 + 0.40 * i, 0.65 + 0.40 * i) for i in range(5)]
WU_KIND = ('cub', 'drw', 'drwA', 'drwB', 'cub')
WU_D = (0.50, 0.30)                              # lower / upper depth into the eaves
WU_Z = (0.03, 0.50, 0.53, 0.96)                  # lower front z0..z1, upper front z0..z1
WR_Y = (2.40, 3.60)                              # wardrobe build-out y range
WR_X = 0.85                                      # its front plane (x)
WR_PO = [(2.43, 3.00), (3.02, 3.57)]             # the two pull-outs (y ranges)
WR_GAP = 0.09                                    # top under the roof surface (under the rafters)
WR_OUT = 0.75                                    # pull-out travel (+x)
EC_Y = [(1.55 + 0.45 * i, 2.00 + 0.45 * i) for i in range(4)]   # east cubbies above the mattress
EC_Z = (0.62, 1.02)
EC_D = 0.22
EU_Y = [(0.25, 0.75), (0.75, 1.25)]              # east drawer units, south of the bed
BX0, BX1, BY0, BY1 = 2.22, 3.38, 1.40, 3.38      # bed platform
BZ, MZ = 0.30, 0.52                              # platform top, mattress top
HB = (2.22, 3.38, 3.40, 3.62, 0.92)              # headboard cabinet x0, x1, y0, y1, top
SKY = (2.30, 2.86, 1.95, 2.75)                   # skylight: x range along the east slope, y range
NI = (1.00, 2.40, 4.75, 2.00)                    # dormer alcove x0, x1, back wall y, ceiling z
WIN = (1.18, 2.22, 0.98, 1.84)                   # window in the alcove's back wall: x0, x1, z0, z1
DESK_Z = 0.74
HA = (1.30, 2.10, 0.10, 1.05)                    # stair hatch x0, x1, y0, y1
BEN = (2.10, 2.50, 0.10, 1.05, 0.45)             # bench beside the hatch x0, x1, y0, y1, top
NSL = 30                                         # blind slats
BL_TOP, BL_BOT = WIN[3] - 0.07, WIN[2] + 0.05


def zin(x):
    """Roof inner surface height over x (both slopes)."""
    return KW + K * min(x, W - x)


COL = dict(blue=(132, 156, 184), dblue=(98, 122, 152), sage=(156, 180, 158), coral=(226, 132, 112), mustard=(232, 196, 104),
           rose=(228, 160, 164), navy=(62, 76, 108), white=(246, 245, 242), sand=(222, 204, 178), teal=(84, 152, 156),
           grey=(160, 162, 168), lilac=(176, 162, 206), red=(204, 84, 72), green=(110, 166, 116), sky=(150, 192, 226))


def materials():
    mat('subfloor', tex=1, col=srgb(172, 170, 168), col2=srgb(160, 158, 156), rough=0.8, p=(0.24, 2.2))
    mat('floor', tex=1, col=srgb(226, 204, 172), col2=srgb(210, 186, 152), rough=0.4, f0=0.04, glossy=True, p=(0.19, 1.5))
    mat('wall', tex=3, col=srgb(246, 246, 245), p=(0.010,))
    mat('slope', tex=3, col=srgb(248, 248, 247), p=(0.010,))
    mat('rafter', col=srgb(240, 238, 234), rough=0.7)
    mat('white_cab', col=srgb(244, 244, 242), rough=0.42)
    mat('white_in', col=srgb(238, 238, 236))
    mat('lining', col=srgb(236, 236, 234), rough=0.8)
    mat('studio', col=srgb(236, 237, 239), rough=0.9, emis=(0.62, 0.63, 0.66))
    mat('ground', col=srgb(236, 236, 234), emis=(0.80, 0.80, 0.80))
    wood_mats('oak', srgb(220, 192, 156), seed=3.0)
    mat('marble', tex=11, col=srgb(242, 242, 240), col2=srgb(190, 194, 200), rough=0.25, f0=0.04, glossy=True, p=(0.45,))
    mat('slat', col=srgb(240, 240, 238), rough=0.35, f0=0.04, glossy=True)
    mat('alu', col=srgb(206, 208, 212), rough=0.3, metal=1)
    mat('brass', col=srgb(214, 186, 132), rough=0.3, metal=1)
    mat('mattress', tex=5, col=srgb(240, 240, 242), p=(0, 0.02))
    mat('oldmat', tex=5, col=srgb(226, 226, 228), p=(0, 0.02))
    mat('duvet', tex=7, col=srgb(248, 248, 247), col2=srgb(140, 162, 190), p=(0, 0.07))       # white + dusty-blue stripes
    mat('throw', tex=5, col=srgb(132, 156, 184), p=(2, 0.015))
    mat('pil_white', tex=3, col=srgb(248, 248, 247), rough=0.9, p=(0.04,))
    mat('pil_blue', tex=6, col=srgb(132, 156, 184))
    mat('pil_sand', tex=6, col=srgb(226, 212, 190))
    mat('blue_fab', tex=6, col=srgb(132, 156, 184))
    mat('rug', tex=7, col=srgb(246, 243, 238), col2=srgb(132, 156, 184), p=(1, 0.26))
    mat('backdrop', tex=9, emis=(1.75, 1.75, 1.75), p=(0.0, 0.0))
    mat('skyp', col=(0, 0, 0), emis=(1.25, 1.36, 1.52))
    mat('blind_glow', col=srgb(246, 246, 244), emis=(1.3, 1.32, 1.36))
    mat('bulb', col=(0, 0, 0), emis=(9.0, 8.2, 6.6))
    mat('led', col=(0, 0, 0), emis=(7.0, 6.4, 5.4))
    mat('led_off', col=srgb(238, 238, 236))
    mat('shade', col=srgb(246, 244, 240), rough=0.8)
    mat('ceramic', col=srgb(244, 243, 240), rough=0.22, f0=0.04, glossy=True)
    mat('blackm', col=srgb(56, 56, 60), rough=0.4, f0=0.04, glossy=True)
    mat('cord', col=srgb(90, 90, 94), rough=0.6)
    mat('screen', tex=3, col=srgb(40, 40, 44), emis=(0.70, 0.86, 0.98), p=(0.05,))
    mat('keys', tex=10, col=srgb(236, 236, 236), col2=srgb(206, 206, 210), p=(0.019,))
    mat('leaf', col=srgb(70, 118, 64)); mat('leaf2', col=srgb(100, 146, 78))
    for nm, c in COL.items():
        mat('c_' + nm, col=srgb(*c), rough=0.55)
    mat('sole', col=srgb(246, 246, 244), rough=0.5)
    mat('leather', col=srgb(176, 124, 84), rough=0.45, f0=0.04, glossy=True)
    mat('laundry_b', col=srgb(214, 212, 206), rough=0.6)
    mat('paper', col=srgb(246, 245, 242))


# ------------------------------------------------------------------------------------------- shape helpers
def prism_y(poly, y0, y1):
    """Convex polygon [(x, z), ...] extruded y0..y1 (outward winding checked against the centroid)."""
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


def clip_poly(poly, a, b, c):
    """Keep the part of a convex polygon where a*x + b*z <= c."""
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


def under_roof(x0, x1, z0, z1, gap=0.0):
    """Rectangle in (x, z) clipped under both roof lines (minus gap)."""
    poly = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    poly = clip_poly(poly, -K, 1.0, KW - gap)                  # z - K x <= KW - gap
    poly = clip_poly(poly, K, 1.0, KW + K * W - gap)           # z + K x <= KW + K W - gap
    return poly


def slope_slab(side, xa, xb, y0, y1, t=TH, off=0.0):
    """A slab under/along a roof slope between horizontal x positions xa..xb: its lower face sits `off` below the roof
    surface and it is t thick (vertically)."""
    za, zb = zin(xa) - off, zin(xb) - off
    if side == 'w':
        za, zb = KW + K * xa - off, KW + K * xb - off
    else:
        za, zb = KW + K * (W - xa) - off, KW + K * (W - xb) - off
    return prism_y([(xa, za), (xb, zb), (xb, zb + t), (xa, za + t)], y0, y1)


# ------------------------------------------------------------------------------------------- shell
def build_shell():
    r = 'room'
    # floor slab and the bare attic boards (frame 1); the oak floor lands on top in strips
    add(r, box(-EAVE, -0.3, -0.30, W + EAVE, D + 0.7, -0.012), 'subfloor')
    for k in range(6):
        x0, x1 = -0.02 + k * (W + 0.04) / 6, -0.02 + (k + 1) * (W + 0.04) / 6
        add(f'fl{k}', box(x0 + 0.001, 0.0, -0.012, x1 - 0.001, D, 0.0), 'floor')
    add('fl_n', box(NI[0] + 0.001, D, -0.012, NI[1] - 0.001, NI[2], 0.0), 'floor')
    add('ground', box(-25, -25, -3.2, 25, 25, -3.15), 'ground')
    # studio box round the house (never a dark void through odd gaps)
    for b in (box(-6, -6, -3.2, 6, -5.9, 8), box(-6, D + 6, -3.2, 6, D + 6.1, 8), box(-6.1, -6, -3.2, -6, D + 6, 8),
              box(W + 6, -6, -3.2, W + 6.1, D + 6, 8), box(-6, -6, 8, 6, D + 6, 8.1)):
        add('studio', b, 'studio')
    # roof slabs (white plaster underside), split round the skylight on the east slope
    add(r, slope_slab('w', -EAVE, RX, -0.25, D + 0.25), 'slope')
    sx0, sx1, sy0, sy1 = SKY
    for (ya, yb) in ((-0.25, sy0), (sy1, D + 0.25)):
        add(r, slope_slab('e', RX, W + EAVE, ya, yb), 'slope')
    add(r, slope_slab('e', RX, sx0, sy0, sy1), 'slope')
    add(r, slope_slab('e', sx1, W + EAVE, sy0, sy1), 'slope')
    # skylight reveals (perpendicular to the slope) and the frame
    nrm = np.array([K, 0, 1.0]) / math.hypot(K, 1.0)           # east slope's outward normal (x, z)
    for (xa, xb, ya, yb) in ((sx0 - 0.004, sx0, sy0, sy1), (sx1, sx1 + 0.004, sy0, sy1)):
        pass
    for xx in (sx0, sx1):                                      # top and bottom reveals: thin slabs standing on the roof normal
        p0 = np.array([xx, zin(xx)])
        a = p0; b = p0 + np.array([K, 1.0]) / math.hypot(K, 1.0) * 0.20
        d = np.array([-1.0, K]) / math.hypot(K, 1.0) * 0.015 * (1 if xx == sx0 else -1)
        add(r, prism_y([tuple(a), tuple(b), tuple(b + d), tuple(a + d)], sy0, sy1), 'white_in')
    for yy, sg in ((sy0, 1), (sy1, -1)):                       # side reveals
        for xa, xb in ((sx0, sx1),):
            add(r, prism_y([(xa, zin(xa)), (xb, zin(xb)), (xb, zin(xb) + TH + 0.04), (xa, zin(xa) + TH + 0.04)],
                           yy if sg > 0 else yy - 0.015, yy + 0.015 if sg > 0 else yy), 'white_in')
    # skylight frame (white) a little up the reveal, glass bars
    up = np.array([K, 1.0]) / math.hypot(K, 1.0)
    for xx in (sx0 + 0.02, sx1 - 0.06):
        p0 = np.array([xx, zin(xx)]) + up * 0.12
        q = np.array([1.0, -K]) / math.hypot(K, 1.0) * 0.04
        add(r, prism_y([tuple(p0), tuple(p0 + q), tuple(p0 + q + up * 0.05), tuple(p0 + up * 0.05)], sy0 + 0.015, sy1 - 0.015), 'white_cab')
    add('skypanel', prism_y([(sx0 - 0.3, zin(sx0 - 0.3) + 0.9), (sx1 + 0.3, zin(sx1 + 0.3) + 0.9), (sx1 + 0.3, zin(sx1 + 0.3) + 0.92),
                             (sx0 - 0.3, zin(sx0 - 0.3) + 0.92)], sy0 - 0.5, sy1 + 0.5), 'skyp')
    # knee walls (white), with the openings for the built-ins
    wy0, wy1 = WU_Y[0][0], WU_Y[-1][1]
    for b in (box(-0.06, 0.0, 0.0, 0.0, wy0, KW), box(-0.06, wy1, 0.0, 0.0, D, KW), box(-0.06, wy0, WU_Z[3] + 0.002, 0.0, wy1, KW)):
        add(r, b, 'wall')
    ey = [EU_Y[0][0], EU_Y[-1][1], EC_Y[0][0], EC_Y[-1][1]]
    for b in (box(W, 0.0, 0.0, W + 0.06, ey[0], KW), box(W, ey[1], 0.0, W + 0.06, ey[2], KW), box(W, ey[3], 0.0, W + 0.06, D, KW),
              box(W, ey[0], WU_Z[3] + 0.002, W + 0.06, ey[1], KW), box(W, ey[2], 0.0, W + 0.06, ey[3], EC_Z[0] - 0.04)):
        add(r, b, 'wall')
    add(r, box(W, ey[2], EC_Z[1] + 0.002, W + 0.06, ey[3], KW), 'wall')
    # eave linings behind the openings (white, so an empty opening is a pale recess)
    for (ya, yb, xa, side) in ((wy0, wy1, -0.56, 'w'), (ey[0], ey[1], W + 0.56, 'e')):
        x_in, x_out = (-0.06, xa) if side == 'w' else (W + 0.06, xa)
        lo, hi = min(x_in, x_out), max(x_in, x_out)
        add(r, box(lo, ya, -0.012, hi, yb, 0.0), 'lining')
        xe = x_out
        add(r, box(xe - (0.02 if side == 'w' else 0), ya, 0.0, xe + (0 if side == 'w' else 0.02), yb, zin(0) - K * abs(xe - (0 if side == 'w' else W)) + 0.05), 'lining')
        for yy in (ya, yb):
            poly = [(lo, 0.0), (hi, 0.0), (hi, KW - K * (hi if side == 'e' and False else 0) + 0.3), (lo, KW + 0.3)]
            if side == 'w':
                poly = [(lo, 0.0), (hi, 0.0), (hi, KW + K * hi), (lo, KW + K * lo)]
            else:
                poly = [(lo, 0.0), (hi, 0.0), (hi, KW + K * (W - hi)), (lo, KW + K * (W - lo))]
            add(r, prism_y(poly, yy - 0.01 if yy == ya else yy, yy if yy == ya else yy + 0.01), 'lining')
    # east cubby recess lining
    ya, yb = ey[2], ey[3]
    add(r, box(W + 0.06, ya, EC_Z[0] - 0.04, W + EC_D + 0.02, yb, EC_Z[0] - 0.002), 'lining')
    add(r, box(W + EC_D + 0.02, ya, EC_Z[0] - 0.04, W + EC_D + 0.04, yb, EC_Z[1] + 0.01), 'lining')
    # gable walls (south solid, north with the dormer alcove)
    big = lambda x0, x1, z0: under_roof(x0, x1, z0, RZ + 0.01)
    add(r, prism_y(big(-EAVE, W + EAVE, -0.30), -0.22, 0.0), 'wall')
    nx0, nx1, ny, nz = NI
    add(r, prism_y(big(-EAVE, nx0, -0.30), D, D + 0.22), 'wall')
    add(r, prism_y(big(nx1, W + EAVE, -0.30), D, D + 0.22), 'wall')
    add(r, prism_y(big(nx0, nx1, nz), D, D + 0.22), 'wall')
    # the alcove: side walls, ceiling, back wall with the window, sill (marble)
    add(r, box(nx0 - 0.12, D + 0.22, -0.30, nx0, ny + 0.15, nz + 0.12), 'wall')
    add(r, box(nx1, D + 0.22, -0.30, nx1 + 0.12, ny + 0.15, nz + 0.12), 'wall')
    add(r, box(nx0 - 0.002, D, -0.30, nx0, D + 0.22, nz), 'wall') if False else None
    add(r, box(nx0, D + 0.22, nz, nx1, ny + 0.15, nz + 0.12), 'wall')
    for b in (box(nx0, D, nz - 0.0, nx0 + 1e-3, D, nz),):
        pass
    for b in (box(nx0 - 0.001, D + 0.0, -0.3, nx0, D + 0.22, -0.29),):
        pass
    for b in (box(nx0, ny, -0.30, WIN[0], ny + 0.15, nz), box(WIN[1], ny, -0.30, nx1, ny + 0.15, nz),
              box(WIN[0], ny, -0.30, WIN[1], ny + 0.15, WIN[2] - 0.03), box(WIN[0], ny, WIN[3], WIN[1], ny + 0.15, nz)):
        add(r, b, 'wall')
    add(r, box(WIN[0] - 0.03, ny - 0.012, WIN[2] - 0.03, WIN[1] + 0.03, ny + 0.15, WIN[2]), 'marble')
    fy0, fy1 = ny + 0.08, ny + 0.12
    xm = (WIN[0] + WIN[1]) / 2
    for b in (box(WIN[0], fy0, WIN[2], WIN[0] + 0.045, fy1, WIN[3]), box(WIN[1] - 0.045, fy0, WIN[2], WIN[1], fy1, WIN[3]),
              box(WIN[0] + 0.045, fy0, WIN[3] - 0.045, WIN[1] - 0.045, fy1, WIN[3]), box(WIN[0] + 0.045, fy0, WIN[2], WIN[1] - 0.045, fy1, WIN[2] + 0.045),
              box(xm - 0.02, fy0, WIN[2] + 0.045, xm + 0.02, fy1, WIN[3] - 0.045)):
        add(r, b, 'white_cab')
    add('backdrop', box(-10, ny + 4.0, -5, 12, ny + 4.05, 9), 'backdrop')
    # rafters (white-washed): along each slope at RAFT_Y, from the knee-wall top to the ridge; ridge beam
    for yc in RAFT_Y:
        y0, y1 = yc - RAFT_W / 2, yc + RAFT_W / 2
        for side, xa, xb in (('w', 0.0, RX - 0.06), ('e', RX + 0.06, W)):
            add(r, slope_slab(side, xa, xb, y0, y1, t=RAFT_D + 0.002, off=RAFT_D), 'rafter')
    add(r, prism_y([(RX - 0.06, RZ - 0.06 * K - RAFT_D - 0.02), (RX + 0.06, RZ - 0.06 * K - RAFT_D - 0.02),
                    (RX + 0.06, RZ - 0.06 * K + 0.001), (RX, RZ + 0.001), (RX - 0.06, RZ - 0.06 * K + 0.001)], 0.0, D), 'rafter')
    # skirting along the gables
    for b in (box(0.0, 0.0, 0.0, HA[0] - 0.002, 0.012, 0.07), box(BEN[1] + 0.002, 0.0, 0.0, W, 0.012, 0.07)):
        add(r, b, 'white_cab')
    # stair hatch: stairwell walls, stair, lower floor
    hx0, hx1, hy0, hy1 = HA
    add(r, box(hx0 - 0.01, hy0, -2.9, hx0, hy1, -0.012), 'wall') if False else None
    for b in (box(hx0 - 0.12, -0.3, -3.0, hx0, hy1 + 2.0, -0.30), box(hx1, -0.3, -3.0, hx1 + 0.12, hy1 + 2.0, -0.30),
              box(hx0, hy1 + 2.0, -3.0, hx1, hy1 + 2.12, -0.30), box(hx0, -0.3, -3.0, hx1, hy0, -0.30)):
        add(r, b, 'wall')
    add(r, box(hx0 - 0.01, hy0, -0.30, hx0, hy1, -0.012), 'white_in')
    add(r, box(hx1, hy0, -0.30, hx1 + 0.01, hy1, -0.012), 'white_in')
    add(r, box(hx0, hy0 - 0.01, -0.30, hx1, hy0, -0.012), 'white_in')
    add(r, box(hx0, hy1, -0.30, hx1, hy1 + 0.01, -0.07), 'white_in')
    for k in range(13):                                         # treads going down toward the south... and on under the floor
        y1 = hy1 + 0.02 - 0.24 * k + 1.7
        z = -0.20 * (k + 1) + 0.2 * 9 - 2.0
    for k in range(10):
        ya = hy1 - 0.26 * (k + 1)
        zt = -0.012 - 0.20 * (k + 1)
        wood(r, hx0 + 0.005, ya, zt - 0.04, hx1 - 0.005, ya + 0.27, zt, 'oak')
        add(r, box(hx0 + 0.005, ya + 0.26, zt - 0.20 + 0.001, hx1 - 0.005, ya + 0.27, zt - 0.04), 'white_in')
    add(r, box(hx0, -0.3, -3.0, hx1, hy1, -2.9), 'subfloor')
    # guard along the hatch's west side and a short return: slim white balusters under an oak rail (see-through)
    for k in range(9):
        yy = hy0 + 0.06 + k * (hy1 - hy0 - 0.06) / 8
        add('guard', box(hx0 - 0.032, yy - 0.011, 0.0, hx0 - 0.010, yy + 0.011, 0.92), 'white_cab')
    wood('guard', hx0 - 0.045, hy0 + 0.02, 0.92, hx0 + 0.003, hy1 + 0.045, 0.96, 'oak')
    add('guard', box(hx0 - 0.045, hy0 + 0.02, 0.0, hx0 + 0.003, hy0 + 0.06, 0.92), 'white_cab')


# ------------------------------------------------------------------------------------------- soft goods
def pillow(inst, c, size, tilt, m, yaw=0.0):
    """Puffy pillow: size = (width x, thickness y, height z), tilted about x, then turned by yaw about z."""
    c = np.array(c, float)
    hw, t0, hh = size[0] / 2, size[1], size[2] / 2
    n = 18
    us = np.linspace(-1, 1, n)
    for sg in (1, -1):
        V = np.zeros((n, n, 3))
        for i, u in enumerate(us):
            for j, v in enumerate(us):
                th = t0 * 0.5 * max(0.0, (1 - abs(u) ** 3.5) * (1 - abs(v) ** 3.5)) ** 0.55 + 0.004
                corner = 1 - 0.06 * (abs(u) * abs(v)) ** 3
                V[i, j] = (u * hw * corner, sg * th, v * hh * corner)
        add(inst, xform(grid_tris(V), T(*c) @ R('z', yaw) @ R('x', tilt)), m)


def duvet(inst, x0, x1, y0, y1, z_top, z_hem, m, seed, skirts, r=0.045, puff=0.014):
    """A draped duvet over x0..x1, y0..y1 with skirts on the sides listed in `skirts` ('s', 'n', 'w', 'e')."""
    ph_ = np.random.default_rng(seed).uniform(0, 6.283, 6)
    xc, yc, hx, hy = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2

    def wob(x, y):
        return (0.009 * math.sin(x * 9 + ph_[0]) * math.sin(y * 7 + ph_[1]) + 0.005 * math.sin(x * 17 + y * 11 + ph_[2])
                + puff * max(0.0, 1 - ((x - xc) / hx) ** 2) * max(0.0, 1 - ((y - yc) / hy) ** 2))
    nx, ny = max(8, int((x1 - x0) / 0.06)), max(8, int((y1 - y0) / 0.06))
    V = np.zeros((nx, ny, 3))
    for i, x in enumerate(np.linspace(x0, x1, nx)):
        for j, y in enumerate(np.linspace(y0, y1, ny)):
            V[i, j] = (x, y, z_top + wob(x, y))
    add(inst, grid_tris(V), m)
    for side in skirts:
        along = 'x' if side in 'sn' else 'y'
        lo, hi = (x0, x1) if along == 'x' else (y0, y1)
        fixed = {'s': y0, 'n': y1, 'w': x0, 'e': x1}[side]
        sign = -1 if side in 'sw' else 1
        nu, nv = max(6, int(abs(hi - lo) / 0.03)), 10
        V = np.zeros((nu, nv, 3))
        for i, u in enumerate(np.linspace(lo, hi, nu)):
            fold = 0.011 * math.sin(u * 14 + ph_[3]) + 0.005 * math.sin(u * 31 + ph_[4])
            for j in range(nv):
                tt = j / (nv - 1)
                if tt < 0.4:
                    th = (tt / 0.4) * math.pi / 2
                    o, dz = r * math.sin(th), -r * (1 - math.cos(th))
                else:
                    q = (tt - 0.4) / 0.6
                    o, dz = r + fold * q, -r - (z_top - r - z_hem) * q
                w_ = wob(u, fixed) if along == 'x' else wob(fixed, u)
                if along == 'x':
                    V[i, j] = (u, fixed + sign * o, z_top + w_ * (1 - tt) + dz)
                else:
                    V[i, j] = (fixed + sign * o, u, z_top + w_ * (1 - tt) + dz)
        if sign < 0:
            V = V[::-1]
        add(inst, grid_tris(V), m)


def placed(fn, inst, M):
    """Run fn('_tmp') (it builds a prop at the origin into piece '_tmp'), then move those triangles into `inst` by M."""
    fn('_tmp')
    parts = rk.INST.pop('_tmp'); rk.ORDER.remove('_tmp')
    if inst not in rk.INST:
        rk.INST[inst] = []; rk.ORDER.append(inst)
    Rm = M[:3, :3].astype(np.float32); tv = M[:3, 3].astype(np.float32)
    for P, N, mi in parts:
        rk.INST[inst].append(((P @ Rm.T + tv).astype(np.float32), (N @ Rm.T).astype(np.float32), mi))


def shoe(inst, x, y, z, m, yaw=0.0, L=0.25, Wd=0.09, hgt=0.085):
    """A trainer: a white sole plus a rounded upper, toe toward +y before yaw."""
    M = T(x, y, z) @ R('z', math.radians(yaw))
    add(inst, xform(rbox((0, 0, 0.012), (Wd, L, 0.024), 0.01, 3), M), 'sole')
    add(inst, xform(ellipsoid((0, -0.02, 0.024 + hgt * 0.45), (Wd * 0.46, L * 0.42, hgt * 0.55), 12), M), m)
    add(inst, xform(ellipsoid((0, L * 0.30, 0.03), (Wd * 0.42, L * 0.2, 0.03), 10), M), m)


def shoe_pair(inst, x, y, z, m, yaw=0.0, L=0.25, gap=0.055, **kw):
    a = math.radians(yaw)
    for dx in (-gap, gap):
        shoe(inst, x + dx * math.cos(a), y - dx * math.sin(a), z, m, yaw, L, **kw)


def plant(inst, cx, cy, z0, r, h, rng, n=9, pot='ceramic'):
    add(inst, lathe([(0, z0), (r * 0.8, z0), (r, z0 + h), (r * 1.06, z0 + h + 0.006), (0, z0 + h + 0.006)], 20, (cx, cy)), pot)
    for k in range(n):
        a = 2 * math.pi * k / n + rng.uniform(-0.25, 0.25)
        lean = rng.uniform(0.3, 0.8)
        L = rng.uniform(0.07, 0.13) * (r / 0.05)
        c = np.array([cx + math.cos(a) * L * 0.4 * lean, cy + math.sin(a) * L * 0.4 * lean, z0 + h + L * 0.55])
        add(inst, xform(ellipsoid(c, (0.016, 0.016, L * 0.55), 7), about(c, R('z', a) @ R('x', lean * 0.6))), 'leaf' if k % 2 else 'leaf2')


def tee_into(inst, M, x, y, z_rail, col, **kw):
    placed(lambda nm: kp.tee(nm, 0.0, 0.0, z_rail, col, axis='y', **kw), inst, T(x, y, 0.0) @ M)


def handle_x(inst, x, yc, zc, w=0.12, sg=1):
    """A slim oak pull on a front facing +x (sg=1) or -x (sg=-1)."""
    add(inst, box(x if sg > 0 else x - 0.012, yc - w / 2, zc - 0.008, x + 0.012 if sg > 0 else x, yc + w / 2, zc + 0.008), 'oak_y')


PAL = [COL[k] for k in ('coral', 'white', 'blue', 'mustard', 'sage', 'rose', 'navy', 'sand', 'sky', 'teal', 'lilac', 'red', 'green')]


# ------------------------------------------------------------------------------------------- west knee wall built-ins
def build_west_units(rng):
    d0, d1 = WU_D
    z = WU_Z
    for i, ((ya, yb), kind) in enumerate(zip(WU_Y, WU_KIND)):
        u = f'wu{i}'
        # carcass: a stepped box in the eaves (lower part 0.50 deep, upper 0.30)
        for yy0, yy1 in ((ya, ya + 0.016), (yb - 0.016, yb)):
            add(u, prism_y([(-d0, 0.0), (0.0, 0.0), (0.0, z[3] + 0.002), (-d1, z[3] + 0.002), (-d1, z[1] + 0.015), (-d0, z[1] + 0.015)][:4] +
                           [], yy0, yy1), 'white_in') if False else None
            add(u, box(-d0, yy0, 0.0, 0.0, yy1, z[1] + 0.015), 'white_in')
            add(u, box(-d1, yy0, z[1] + 0.015, 0.0, yy1, z[3] + 0.002), 'white_in')
        add(u, box(-d0, ya + 0.016, 0.0, -d0 + 0.016, yb - 0.016, z[1] + 0.015), 'white_in')        # backs
        add(u, box(-d1, ya + 0.016, z[1] + 0.015, -d1 + 0.016, yb - 0.016, z[3]), 'white_in')
        add(u, box(-d0 + 0.016, ya + 0.016, 0.0, -0.02, yb - 0.016, 0.02), 'white_in')               # floor
        add(u, box(-d0 + 0.016, ya + 0.016, z[1] + 0.0, -0.02, yb - 0.016, z[1] + 0.015), 'white_in')  # mid shelf
        add(u, box(-d1 + 0.016, ya + 0.016, z[3] - 0.016, -0.02, yb - 0.016, z[3]), 'white_in')      # top
        cy = (ya + yb) / 2
        if kind == 'cub':
            # open cubbies with an oak lip, packed: baskets and books below, books and a box above
            for zz in (0.0, z[1]):
                wood(u, -0.02, ya + 0.016, zz + (0.02 if zz == 0 else 0.015) - 0.0, -0.002, yb - 0.016, zz + (0.04 if zz == 0 else 0.035), 'oak')
            kp.books(u, -0.26, ya + 0.03, z[1] + 0.035, 9 if i == 0 else 8, rng, along='y', depth=0.22, h=(0.18, 0.30))
            if i == 0:
                kp.boxed(u, (-0.24, cy, 0.04), (0.30, 0.34, 0.30), print_='stripes', palette='pastel', seed=11, yaw=90)
            else:
                kp.folded(u, -0.22, cy, 0.04, (0.30, 0.32, 0.05), [COL['blue'], COL['white'], COL['sand'], COL['sage']], 7, rng, axis='y')
        else:
            # two drawers: oak fronts flush with the knee wall; the drawer boxes are their own pieces
            for lvl, (dz0, dz1, dd) in enumerate(((z[0], z[1] - 0.01, d0 - 0.04), (z[2], z[3] - 0.01, d1 - 0.04))):
                nm = f'wd{i}{"lu"[lvl]}'
                add(nm, box(-0.018, ya + 0.004, dz0, 0.004, yb - 0.004, dz1), 'oak_y')
                handle_x(nm, 0.004, cy, dz1 - 0.06, 0.16)
                add(nm, box(-dd, ya + 0.03, dz0 + 0.02, -0.018, ya + 0.042, dz1 - 0.04), 'white_in')
                add(nm, box(-dd, yb - 0.042, dz0 + 0.02, -0.018, yb - 0.03, dz1 - 0.04), 'white_in')
                add(nm, box(-dd, ya + 0.042, dz0 + 0.02, -dd + 0.012, yb - 0.042, dz1 - 0.04), 'white_in')
                add(nm, box(-dd + 0.012, ya + 0.042, dz0 + 0.02, -0.018, yb - 0.042, dz0 + 0.032), 'white_in')


def drawer_contents(rng):
    """Contents of drawer A (upper, folded tees: lands while it is open) and drawer B (lower, trainers)."""
    ya, yb = WU_Y[2]
    z0 = WU_Z[2] + 0.032
    tees = [[COL['coral'], COL['white']], [COL['blue'], COL['navy']], [COL['mustard'], COL['white']], [COL['sage'], COL['rose']]]
    for k in range(4):
        yy = ya + 0.075 + 0.085 * k
        kp.folded(f'wdA{k}', -0.13, yy, z0, (0.22, 0.078, 0.032), tees[k] + [COL['white'], COL['sky']], 8, rng, axis='y',
                  prints=[None, 'stripes', None] if k % 2 else [None, None, 'dots'])
    ya, yb = WU_Y[3]
    z0 = WU_Z[0] + 0.032
    for k, (m, xx, yy) in enumerate((('c_white', -0.33, ya + 0.11), ('c_navy', -0.33, ya + 0.29))):
        shoe_pair(f'wdB{k}', xx, yy, z0, m, yaw=-90, L=0.24, gap=0.05)
    rolls = [COL[c] for c in ('coral', 'white', 'blue', 'mustard', 'sage', 'navy', 'rose', 'sky', 'teal', 'white', 'red', 'lilac')]
    for k in range(2):                                # two layers of rolled tees in the front half
        for j in range(6):
            col = rolls[(j + 3 * k) % len(rolls)]
            m = kp.fabric_mat(f'ff_cotton_jersey_{col[0]}_{col[1]}_{col[2]}', col)
            yy = ya + 0.055 + j * 0.058
            add(f'wdB{2 + k}', tube([(-0.205, yy, z0 + 0.03 + 0.058 * k), (-0.05, yy, z0 + 0.03 + 0.058 * k)], 0.028, 12), m)


# ------------------------------------------------------------------------------------------- the slope wardrobe
def wr_top(x):
    return zin(x) - WR_GAP


def build_wardrobe(rng):
    y0, y1 = WR_Y
    # fixed build-out: the two end panels (trapezoids following the roof) and a plinth strip
    for ya, yb in ((y0, y0 + 0.018), (y1 - 0.018, y1)):
        add('wr_fix', prism_y([(0.0, 0.0), (WR_X, 0.0), (WR_X, wr_top(WR_X)), (0.0, wr_top(0.0))], ya, yb), 'white_cab')
    add('wr_fix', box(0.002, y0 + 0.018, 0.0, 0.02, y1 - 0.018, wr_top(0.02) - 0.002), 'white_in')
    for k, (ya, yb) in enumerate(WR_PO):
        p = f'wp{k}'
        # front panel (full height, top cut to the roof angle), a frame: bottom, back post, sloped top rail
        add(p, prism_y([(WR_X - 0.02, 0.012), (WR_X, 0.012), (WR_X, wr_top(WR_X) - 0.004), (WR_X - 0.02, wr_top(WR_X - 0.02) - 0.004)], ya + 0.002, yb - 0.002), 'white_cab')
        handle_x(p, WR_X, yb - 0.06 if k == 0 else ya + 0.06, 1.00, 0.30) if False else None
        yh = (ya + yb) / 2 if k == 0 else ya + 0.05
        add(p, box(WR_X, yh - 0.006, 0.86, WR_X + 0.014, yh + 0.006, 1.24), 'oak_z')
        add(p, box(0.03, ya + 0.01, 0.012, WR_X - 0.02, yb - 0.01, 0.05), 'white_in')
        add(p, box(0.03, ya + 0.01, 0.05, 0.05, yb - 0.01, wr_top(0.05) - 0.042), 'oak_z')
        # sloped top rail (follows the roof exactly)
        add(p, prism_y([(0.05, wr_top(0.05) - 0.04), (WR_X - 0.02, wr_top(WR_X - 0.02) - 0.04), (WR_X - 0.02, wr_top(WR_X - 0.02) - 0.004),
                        (0.05, wr_top(0.05) - 0.004)], ya + 0.01, yb - 0.01), 'oak_x')
        # runners on the floor rails
        for yy in (ya + 0.04, yb - 0.04):
            add(p, box(0.06, yy - 0.012, 0.0, WR_X - 0.04, yy + 0.012, 0.012), 'alu')
        if k == 0:
            # hanging rail along x under the top, packed garments (shoulders along y), two levels: long and short
            yc = (ya + yb) / 2
            tops = [COL['coral'], COL['white'], COL['blue'], COL['mustard'], COL['sage'], COL['rose'], COL['navy'], COL['sand'], COL['sky'],
                    COL['teal'], COL['white'], COL['lilac'], COL['red'], COL['blue']]
            prints = [None, 'stripes', None, None, 'dots', None, None, 'stripes', None, None, None, None, None, 'dots']
            i = 0
            for (x0r, x1r, zr, lens) in ((0.46, WR_X - 0.04, 1.40, (0.86, 1.0, 0.78, 0.95, 0.82, 0.92, 0.88)),
                                         (0.07, 0.40, 0.98, (0.52, 0.48, 0.55, 0.50, 0.46, 0.53))):
                assert zr + 0.03 < wr_top(x0r) - 0.04
                add(p, tube([(x0r - 0.02, yc, zr), (x1r, yc, zr)], 0.012, 10), 'alu')
                add(p, box(x0r - 0.03, ya + 0.01, zr + 0.01, x0r - 0.01, yb - 0.01, wr_top(x0r - 0.01) - 0.041), 'oak_z')
                for xx, L in zip(np.linspace(x0r + 0.03, x1r - 0.03, len(lens)), lens):
                    placed(lambda nm, i=i, L=L, zr=zr: kp.tee(nm, 0.0, 0.0, zr, tops[i % 14], axis='y', print_=prints[i % 14], seed=70 + i,
                                                             length=L, width=0.40),
                           f'wpg{min(2, i // 5)}', T(xx, yc, 0.0) @ R('z', math.radians(rng.uniform(-6, 6))))
                    i += 1
            # a shoe shelf under the garments
            add(p, box(0.05, ya + 0.01, 0.30, WR_X - 0.02, yb - 0.01, 0.318), 'white_in')
            for j, mm in enumerate(('c_white', 'leather', 'c_navy', 'c_coral', 'c_sage')):
                if j >= 2:
                    shoe_pair('wpgs', 0.14 + 0.13 * j, (ya + yb) / 2, 0.318, mm, yaw=0, L=0.24, gap=0.05)
            for j, mm in enumerate(('c_blue', 'c_white', 'c_red', 'leather', 'c_grey')):
                shoe_pair('wpgs', 0.14 + 0.13 * j, (ya + yb) / 2, 0.05, mm, yaw=0, L=0.24, gap=0.05)
        else:
            # angled shelves: each shelf runs from the back post to under the sloped top (stepped, longest at the bottom)
            zs = (0.05, 0.40, 0.76, 1.12, 1.46)
            for j, zz in enumerate(zs):
                if j:
                    xs0 = max(0.05, (zz + 0.06 - (KW - WR_GAP)) / K)
                    add(p, box(xs0, ya + 0.01, zz - 0.018, WR_X - 0.02, yb - 0.01, zz), 'white_in')
            cols = [[COL['coral'], COL['white'], COL['sand']], [COL['blue'], COL['navy'], COL['white']], [COL['sage'], COL['rose'], COL['white']],
                    [COL['mustard'], COL['sky'], COL['white']]]
            for j, zz in enumerate(zs[:-1]):
                top_room = zs[j + 1] - 0.018 - zz
                xs = [0.20, 0.47, 0.70] if j < 2 else [0.36, 0.60] if j == 2 else [0.62]
                for q, xx in enumerate(xs):
                    if j == 0 and q == 0:
                        kp.boxed('wpss', (xx, (ya + yb) / 2, zz), (0.24, 0.42, 0.30), print_='check', palette='fresh', seed=90)
                        continue
                    if (j + q) % 3 == 2:
                        shoe_pair('wpss', xx, (ya + yb) / 2 - 0.10, zz, ('c_white', 'c_coral', 'c_navy', 'c_blue')[(j + q) % 4], yaw=0, L=0.22, gap=0.05)
                        shoe_pair('wpss', xx, (ya + yb) / 2 + 0.12, zz, ('c_sage', 'leather', 'c_white', 'c_rose')[(j + q) % 4], yaw=0, L=0.22, gap=0.05)
                    else:
                        kp.folded('wpss', xx, (ya + yb) / 2, zz, (0.22, 0.42, 0.045), cols[(j + q) % 4], min(5, int(top_room / 0.045) - 1), rng, axis='x',
                                  prints=[None, 'stripes', None] if q % 2 else None)


# ------------------------------------------------------------------------------------------- east built-ins
def build_east(rng):
    # cubbies in the knee wall above the mattress (open, 0.22 deep)
    z0, z1 = EC_Z
    fills = ['books', 'basket', 'books2', 'throws']
    for i, (ya, yb) in enumerate(EC_Y):
        c = f'ec{i}'
        add(c, box(W, ya, z0 - 0.02, W + EC_D, ya + 0.016, z1), 'white_in')
        if i == len(EC_Y) - 1:
            add(c, box(W, yb - 0.016, z0 - 0.02, W + EC_D, yb, z1), 'white_in')
        add(c, box(W, ya + 0.016, z0 - 0.02, W + EC_D, yb - (0.016 if i == len(EC_Y) - 1 else 0), z0), 'white_in')
        add(c, box(W, ya + 0.016, z1 - 0.016, W + EC_D - 0.004, yb - (0.016 if i == len(EC_Y) - 1 else 0), z1), 'white_in')
        add(c, box(W + EC_D - 0.016, ya + 0.016, z0, W + EC_D, yb - 0.016, z1 - 0.016), 'white_in')
        wood(c, W - 0.002, ya + 0.016, z0 - 0.02, W + 0.018, yb - (0.016 if i == len(EC_Y) - 1 else 0), z0 + 0.002, 'oak')
        f = fills[i]
        if f == 'books':
            kp.books(f'ecf{i}', W + 0.02, ya + 0.03, z0, 12, rng, along='y', depth=0.18, h=(0.18, 0.30))
        elif f == 'books2':
            e = kp.books(f'ecf{i}', W + 0.02, ya + 0.03, z0, 7, rng, along='y', depth=0.18, h=(0.18, 0.28))
            kp.jar(f'ecf{i}', (W + 0.11, e + 0.10, z0), 0.045, 0.15, 'candy')
        elif f == 'throws':
            kp.folded(f'ecf{i}', W + 0.11, (ya + yb) / 2, z0, (0.18, 0.36, 0.06), [COL['blue'], COL['white'], COL['sand'], COL['sage']], 5, rng, axis='y')
    # two drawer units south of the bed (fronts flush with the knee wall)
    d0, d1 = WU_D
    z = WU_Z
    for i, (ya, yb) in enumerate(EU_Y):
        u = f'eu{i}'
        for yy0, yy1 in ((ya, ya + 0.016), (yb - 0.016, yb)):
            add(u, box(W, yy0, 0.0, W + d0, yy1, z[1] + 0.015), 'white_in')
            add(u, box(W, yy0, z[1] + 0.015, W + d1, yy1, z[3] + 0.002), 'white_in')
        add(u, box(W + d0 - 0.016, ya + 0.016, 0.0, W + d0, yb - 0.016, z[1] + 0.015), 'white_in')
        add(u, box(W + d1 - 0.016, ya + 0.016, z[1] + 0.015, W + d1, yb - 0.016, z[3]), 'white_in')
        add(u, box(W + 0.02, ya + 0.016, z[3] - 0.016, W + d1 - 0.016, yb - 0.016, z[3]), 'white_in')
        cy = (ya + yb) / 2
        for lvl, (dz0, dz1) in enumerate(((z[0], z[1] - 0.01), (z[2], z[3] - 0.01))):
            add(u, box(W - 0.004, ya + 0.004, dz0, W + 0.018, yb - 0.004, dz1), 'oak_y')
            handle_x(u, W - 0.004, cy, dz1 - 0.06, 0.16, sg=-1)


# ------------------------------------------------------------------------------------------- bed and headboard
def build_bed(rng):
    b = 'bbase'
    t = 0.022
    # oak platform base with two drawers on its west face
    wood(b, BX0, BY0, 0.02, BX0 + t, BY1, BZ - 0.035, 'oak') if False else None
    add(b, box(BX0 + 0.004, BY0, 0.0, BX1, BY0 + t, BZ - 0.035), 'oak_x')
    add(b, box(BX0 + 0.004, BY1 - t, 0.0, BX1, BY1, BZ - 0.035), 'oak_x')
    add(b, box(BX1 - t, BY0 + t, 0.0, BX1, BY1 - t, BZ - 0.035), 'oak_y')
    add(b, box(BX0 + 0.004, BY0 + t, 0.0, BX0 + t, BY0 + 0.05, BZ - 0.035), 'oak_y')
    add(b, box(BX0 + 0.004, BY1 - 0.05, 0.0, BX0 + t, BY1 - t, BZ - 0.035), 'oak_y')
    add(b, box(BX0 + 0.004, (BY0 + BY1) / 2 - 0.02, 0.0, BX0 + t, (BY0 + BY1) / 2 + 0.02, BZ - 0.035), 'oak_y')
    add(b, box(BX0 + 0.08, BY0 + t, 0.0, BX1 - t, BY1 - t, 0.012), 'white_in')
    wood(b, BX0, BY0, BZ - 0.035, BX1, BY1, BZ, 'oak')                                   # the platform board
    # drawers (front, sides, back, bottom) and contents: spare duvet, throws, a box
    for k, (ya, yb) in enumerate(((BY0 + 0.05, (BY0 + BY1) / 2 - 0.02), ((BY0 + BY1) / 2 + 0.02, BY1 - 0.05))):
        nm = f'bd{k}'
        add(nm, box(BX0 - 0.004, ya + 0.003, 0.03, BX0 + 0.018, yb - 0.003, BZ - 0.045), 'oak_y')
        add(nm, box(BX0 - 0.016, (ya + yb) / 2 - 0.10, BZ - 0.09, BX0 - 0.004, (ya + yb) / 2 + 0.10, BZ - 0.075), 'oak_y')
        dd = 0.62
        for bb in (box(BX0 + 0.018, ya + 0.02, 0.04, BX0 + dd, ya + 0.032, BZ - 0.07), box(BX0 + 0.018, yb - 0.032, 0.04, BX0 + dd, yb - 0.02, BZ - 0.07),
                   box(BX0 + dd - 0.012, ya + 0.032, 0.04, BX0 + dd, yb - 0.032, BZ - 0.07), box(BX0 + 0.018, ya + 0.032, 0.04, BX0 + dd - 0.012, yb - 0.032, 0.052)):
            add(nm, bb, 'white_in')
        c = f'bdc{k}'
        if k == 0:
            kp.folded(c, BX0 + 0.20, (ya + yb) / 2 - 0.20, 0.052, (0.30, 0.36, 0.05), [COL['white'], COL['blue'], COL['sand']], 4, rng, axis='x', tex='knitted_fleece')
            kp.folded(c, BX0 + 0.20, (ya + yb) / 2 + 0.20, 0.052, (0.30, 0.36, 0.05), [COL['sage'], COL['white'], COL['rose']], 4, rng, axis='x', tex='knitted_fleece')
            kp.boxed(c, (BX0 + 0.47, (ya + yb) / 2, 0.052), (0.20, 0.70, 0.16), print_='stripes', palette='pastel', seed=21, yaw=90)
        else:
            add(c, rbox((BX0 + 0.30, (ya + yb) / 2, 0.052 + 0.075), (0.48, 0.78, 0.15), 0.05, 4), 'pil_white')
            for j in range(3):
                kp.folded(c, BX0 + 0.30, ya + 0.17 + 0.29 * j, 0.20, (0.40, 0.24, 0.035), [COL['navy'], COL['white'], COL['mustard'], COL['blue']], 1, rng, axis='x')
            for j in range(3):
                kp.folded(c, BX0 + 0.30, ya + 0.17 + 0.29 * j, 0.24, (0.38, 0.22, 0.035), [COL['coral'], COL['sky'], COL['white']], 1, rng, axis='x')
    add('bmat', rbox(((BX0 + BX1) / 2, (BY0 + BY1) / 2, BZ + 0.11), (BX1 - BX0 - 0.03, BY1 - BY0 - 0.03, 0.22), 0.05, 5), 'mattress')
    duvet('duv', BX0 - 0.02, BX1 - 0.005, BY0 - 0.02, 2.95, MZ + 0.03, BZ + 0.03, 'duvet', 5, 'sw')
    pillow('pil0', (2.78, 3.24, MZ + 0.17), (0.70, 0.17, 0.36), -0.30, 'pil_white')
    pillow('pil1', (2.70, 3.10, MZ + 0.16), (0.52, 0.14, 0.32), -0.22, 'pil_blue', yaw=0.08)
    pillow('pil2', (3.05, 3.06, MZ + 0.15), (0.38, 0.12, 0.28), -0.20, 'pil_sand', yaw=-0.15)
    duvet('throw', BX0 + 0.02, BX1 - 0.02, BY0 + 0.06, BY0 + 0.50, MZ + 0.075, MZ - 0.12, 'throw', 9, 'w', r=0.03, puff=0.0)
    # headboard cabinet: white carcass, oak top, open shelf facing the bed, two wall lights
    x0, x1, y0, y1, zt = HB
    h = 'hboard'
    add(h, box(x0, y0, 0.0, x0 + 0.018, y1, zt - 0.03), 'white_cab')
    add(h, box(x1 - 0.018, y0, 0.0, x1, y1, zt - 0.03), 'white_cab')
    add(h, box(x0 + 0.018, y1 - 0.018, 0.0, x1 - 0.018, y1, zt - 0.03), 'white_cab')
    add(h, box(x0 + 0.018, y0, 0.0, x1 - 0.018, y0 + 0.018, MZ + 0.10), 'white_cab')     # front below the shelf (behind the pillows)
    add(h, box(x0 + 0.018, y0 + 0.018, MZ + 0.08, x1 - 0.018, y1 - 0.018, MZ + 0.10), 'white_in')
    wood(h, x0 - 0.01, y0 - 0.02, zt - 0.03, x1, y1 + 0.003, zt, 'oak')
    kp.books('hb_books', x0 + 0.04, y0 + 0.02, MZ + 0.10, 10, rng, along='x', depth=0.17, h=(0.15, 0.22))
    for k, xx in enumerate((2.40, 3.20)):
        s = f'sc{k}'
        add(s, box(xx - 0.035, y0 - 0.004, zt + 0.06, xx + 0.035, y0 + 0.004, zt + 0.16), 'brass') if False else None
        add(s, tube([(xx, y0 + 0.05, zt), (xx, y0 + 0.05, zt + 0.22), (xx, y0 - 0.03, zt + 0.30)], 0.007, 8), 'brass')
        add(s, lathe([(0.0, zt + 0.34), (0.012, zt + 0.34), (0.06, zt + 0.25), (0.062, zt + 0.245), (0.0, zt + 0.27)], 24, (xx, y0 - 0.03)), 'shade')
        add(s, lathe([(0.0, zt), (0.04, zt), (0.04, zt + 0.012), (0.0, zt + 0.012)], 18, (xx, y0 + 0.05)), 'brass')
        add(f'sc{k}_on', ellipsoid((xx, y0 - 0.03, zt + 0.27), (0.028, 0.028, 0.024), 10), 'bulb')


# ------------------------------------------------------------------------------------------- dormer desk, shelves
def build_desk(rng):
    nx0, nx1, ny, nz = NI
    d = 'desk'
    # a floating desk across the alcove: oak carcass with one drawer, marble top
    add(d, box(nx0 + 0.004, D + 0.06, DESK_Z - 0.16, nx0 + 0.022, ny - 0.004, DESK_Z - 0.03), 'oak_y')
    add(d, box(nx1 - 0.022, D + 0.06, DESK_Z - 0.16, nx1 - 0.004, ny - 0.004, DESK_Z - 0.03), 'oak_y')
    add(d, box(nx0 + 0.022, D + 0.06, DESK_Z - 0.16, nx1 - 0.022, D + 0.078, DESK_Z - 0.03), 'oak_x')
    add(d, box(nx0 + 0.022, D + 0.078, DESK_Z - 0.16, nx1 - 0.022, ny - 0.004, DESK_Z - 0.145), 'white_in')
    add('desktop', box(nx0 + 0.004, D + 0.04, DESK_Z - 0.03, nx1 - 0.004, ny - 0.004, DESK_Z), 'marble')
    # stepped shelves on the gable, following the slopes either side of the alcove
    for side, (xa, xb) in (('w', (0.06, nx0 - 0.12)), ('e', (nx1 + 0.12, W - 0.06))):
        s = f'sh_{side}'
        zs = (0.36, 0.72, 1.08, 1.44)
        sy0, sy1 = D - 0.26, D - 0.002
        for j, zz in enumerate(zs):
            # shelf length under the roof: the outer end stops where the slope comes down
            if side == 'w':
                xo = max(xa, (zz + 0.30 - KW) / K) if zz + 0.30 > KW else xa
                x_lo, x_hi = xo, xb - 0.019
            else:
                xo = min(xb, W - (zz + 0.30 - KW) / K) if zz + 0.30 > KW else xb
                x_lo, x_hi = xa + 0.019, xo
            wood(s, x_lo, sy0, zz - 0.025, x_hi, sy1, zz, 'oak')
            n = int((x_hi - x_lo - 0.08) / 0.03)
            if j == 3:
                plant(s + 'p', (x_lo + x_hi) / 2 + (0.05 if side == 'w' else -0.05), sy0 + 0.13, zz, 0.05, 0.09, rng, n=9) if False else None
            if n > 3:
                e = kp.books(s, x_lo + 0.03, sy0 + 0.03, zz, n - (4 if j % 2 == 0 else 0), rng, along='x', depth=0.20, h=(0.17, 0.27))
                if j % 2 == 0 and x_hi - e > 0.12:
                    kp.boxed(s, ((e + x_hi) / 2, sy0 + 0.13, zz), (min(0.16, x_hi - e - 0.03), 0.20, 0.14), print_='stripes' if j == 0 else 'dots',
                             palette='pastel', seed=30 + j)
        # the upright against the alcove side
        xu = xb if side == 'w' else xa
        add(s, box(xu - (0.018 if side == 'w' else 0), sy0, 0.0, xu + (0 if side == 'w' else 0.018), sy1, 1.70), 'white_cab')
    # chair (oak frame, dusty-blue seat) at the desk: rest pose pulled in
    c = 'chair'
    cx, cy = CHAIR_AT
    for dx in (-0.19, 0.19):
        for dy in (-0.18, 0.18):
            add(c, tube([(cx + dx * 0.9, cy + dy * 0.9, 0.0), (cx + dx, cy + dy, 0.44)], 0.014, 8), 'oak_z')
    add(c, rbox((cx, cy, 0.46), (0.44, 0.42, 0.04), 0.012, 3), 'oak_x')
    add(c, rbox((cx, cy, 0.495), (0.42, 0.40, 0.035), 0.016, 3), 'blue_fab')
    for dx in (-0.19, 0.19):
        add(c, tube([(cx + dx, cy - 0.18, 0.44), (cx + dx * 1.02, cy - 0.21, 0.86)], 0.013, 8), 'oak_z')
    add(c, xform(rbox((0, 0, 0), (0.42, 0.03, 0.16), 0.012, 3), T(cx, cy - 0.205, 0.78) @ R('x', math.radians(-8))), 'oak_x')
    # laptop and mug that land on the desk
    zt = DESK_Z
    add('laptop', rbox((1.60, 4.42, zt + 0.007), (0.32, 0.23, 0.014), 0.006, 3), 'alu')
    add('laptop', box(1.48, 4.37, zt + 0.0145, 1.72, 4.47, zt + 0.016), 'keys')
    add('laptop', xform(rbox((0, 0, 0.11), (0.32, 0.012, 0.22), 0.006, 3), T(1.60, 4.535, zt + 0.01) @ R('x', math.radians(-14))), 'alu')
    add('laptop', xform(box(-0.15, -0.0075, 0.012, 0.15, -0.0065, 0.21), T(1.60, 4.535, zt + 0.01) @ R('x', math.radians(-14))), 'screen')
    add('mug', lathe([(0, zt), (0.04, zt), (0.042, zt + 0.09), (0.036, zt + 0.09), (0.034, zt + 0.012), (0, zt + 0.012)], 18, (1.95, 4.38)), 'ceramic')
    kp.books('dbooks', 1.08, 4.50, zt, 5, rng, along='x', depth=0.20, h=(0.20, 0.26))


CHAIR_AT = (1.62, 4.05)
CHAIR_OUT = (1.62, 3.62)


# ------------------------------------------------------------------------------------------- the hatch bench
def build_bench(rng):
    x0, x1, y0, y1, zt = BEN
    b = 'bench'
    add(b, box(x0, y0, 0.0, x0 + 0.018, y1, zt - 0.03), 'white_cab')
    add(b, box(x0 + 0.018, y0, 0.0, x1, y0 + 0.018, zt - 0.03), 'white_cab')
    add(b, box(x0 + 0.018, y1 - 0.018, 0.0, x1, y1, zt - 0.03), 'white_cab')
    add(b, box(x0 + 0.018, y0 + 0.018, 0.0, x1, y1 - 0.018, 0.02), 'white_in')
    wood('bench_top', x0 - 0.005, y0, zt - 0.03, x1 + 0.01, y1 + 0.005, zt, 'oak')
    add('bench_top', rbox(((x0 + x1) / 2, (y0 + y1) / 2 + 0.05, zt + 0.03), (0.36, 0.60, 0.06), 0.025, 4), 'blue_fab')
    # the step drawer (front on the east face), packed with trainers
    dr = 'sdr'
    add(dr, box(x1 - 0.004, y0 + 0.02, 0.03, x1 + 0.018, y1 - 0.02, zt - 0.04), 'oak_y')
    add(dr, box(x1 + 0.018, (y0 + y1) / 2 - 0.12, zt - 0.10, x1 + 0.026, (y0 + y1) / 2 + 0.12, zt - 0.085), 'oak_y')
    for bb in (box(x0 + 0.03, y0 + 0.04, 0.04, x1 - 0.004, y0 + 0.052, zt - 0.10), box(x0 + 0.03, y1 - 0.052, 0.04, x1 - 0.004, y1 - 0.04, zt - 0.10),
               box(x0 + 0.03, y0 + 0.052, 0.04, x0 + 0.042, y1 - 0.052, zt - 0.10), box(x0 + 0.042, y0 + 0.052, 0.04, x1 - 0.004, y1 - 0.052, 0.052)):
        add(dr, bb, 'white_in')
    cx = (x0 + x1) / 2 + 0.01
    for j, (pr, pal, yy) in enumerate((('stripes', 'pastel', y0 + 0.17), ('dots', 'fresh', y0 + 0.43), ('check', 'pastel', y0 + 0.69))):
        kp.boxed('sdrc', (cx, yy, 0.052), (0.30, 0.22, 0.13 + 0.02 * (j % 2)), print_=pr, palette=pal, seed=60 + j)
    for j, col in enumerate((COL['blue'], COL['white'], COL['coral'])):
        m = kp.fabric_mat(f'ff_cotton_jersey_{col[0]}_{col[1]}_{col[2]}', col)
        add('sdrc', tube([(cx - 0.12, y1 - 0.14 + 0.0, 0.08 + 0.0), (cx + 0.12, y1 - 0.14, 0.08)], 0.03, 12), m) if j == 0 else None
        add('sdrc', tube([(cx - 0.12, y1 - 0.10 - 0.0, 0.08 + 0.06 * j), (cx + 0.12, y1 - 0.10, 0.08 + 0.06 * j)], 0.028, 12), m)


# ------------------------------------------------------------------------------------------- frame 1 props, rug, lights
MAT0 = (0.20, 1.10, 1.30, 3.20)                  # the sad floor mattress x0, x1, y0, y1


def build_frame1(rng):
    x0, x1, y0, y1 = MAT0
    add('omat', rbox(((x0 + x1) / 2, (y0 + y1) / 2, 0.08), (x1 - x0, y1 - y0, 0.16), 0.04, 4), 'oldmat')
    duvet('oblank', x0 + 0.10, x1 + 0.02, 2.30, y1 - 0.15, 0.20, 0.02, 'c_grey', 33, 'e', r=0.03, puff=0.03)
    pillow('opil', (0.55, y1 - 0.20, 0.24), (0.52, 0.13, 0.30), -1.2, 'pil_white')
    # laundry basket with a heap
    bx, by = 1.30, 2.85
    add('obask', lathe(rprof(0.24, 0.0, 0.30, 0.02, 3), 28, (bx, by)), 'laundry_b') if False else None
    for k, (m, dx, dy, w, d, z) in enumerate((('c_blue', -0.01, -0.02, 0.36, 0.30, 0.02), ('c_coral', 0.03, 0.03, 0.28, 0.24, 0.06),
                                              ('c_white', -0.04, 0.05, 0.20, 0.18, 0.10))):
        duvet('oldry', bx + dx - w / 2, bx + dx + w / 2, by + dy - d / 2, by + dy + d / 2, 0.30 + z, 0.24, m, 20 + k, 'snwe', r=0.02, puff=0.03)
    add('oldry', tube([(bx + 0.10, by - 0.12, 0.33), (bx + 0.14, by - 0.17, 0.30), (bx + 0.15, by - 0.19, 0.12)], 0.03, 10), 'c_sage')
    # a T-shirt and a trainer on the floor
    add('ofloor', xform(rbox((0, 0, 0.012), (0.34, 0.40, 0.022), 0.01, 3), T(1.45, 1.95, 0.0) @ R('z', 0.5)), 'c_navy')
    shoe('ofloor', 1.62, 2.30, 0.0, 'c_white', yaw=60)
    shoe('ofloor', 1.80, 2.10, 0.0, 'c_white', yaw=-20)
    # an unopened moving box beside him
    mat('cardboard', col=srgb(196, 162, 120), rough=0.8)
    add('obox', rbox((1.05, 3.05, 0.17), (0.46, 0.40, 0.34), 0.008, 2), 'cardboard')
    add('obox', box(0.83, 3.04, 0.335, 1.27, 3.06, 0.342), 'paper')
    # the bare bulb on its cord (from the ridge)
    add('obulb', tube([(1.10, 2.20, RZ - 0.06), (1.10, 2.20, 1.92)], 0.004, 6), 'cord')
    add('obulb', lathe([(0, 1.92), (0.014, 1.92), (0.014, 1.88), (0, 1.88)], 12, (1.10, 2.20)), 'blackm')
    add('obulb_on', ellipsoid((1.10, 2.20, 1.84), (0.032, 0.032, 0.042), 12), 'bulb')


def build_rug_pendant():
    add('rug', rbox((1.30, 2.40, 0.006), (1.10, 1.90, 0.012), 0.005, 3), 'rug')
    px, py = PEND
    add('pend', tube([(px, py, RZ - 0.12), (px, py, 2.16)], 0.004, 6), 'cord')
    add('pend', lathe([(0.0, 2.19), (0.012, 2.19), (0.17, 2.05), (0.185, 2.04), (0.18, 2.03), (0.0, 2.06)], 32, (px, py)), 'shade')
    add('pend_on', ellipsoid((px, py, 2.07), (0.05, 0.05, 0.04), 10), 'bulb')


PEND = (1.70, 3.00)


def build_blinds():
    xa, xb = WIN[0] + 0.012, WIN[1] - 0.012
    yb = NI[2] + 0.04
    add('bl_head', rbox(((xa + xb) / 2, yb, WIN[3] - 0.03), (xb - xa, 0.05, 0.045), 0.006, 3), 'slat')
    for i in range(NSL):
        z = BL_TOP - i * (BL_TOP - BL_BOT) / (NSL - 1)
        add(f'bl_s{i}', xform(box(xa + 0.004, -0.016, -0.0015, xb - 0.004, 0.016, 0.0015), T(0, yb, z) @ R('x', math.radians(18))), 'slat')
    add('bl_bot', rbox(((xa + xb) / 2, yb, BL_BOT - 0.025), (xb - xa - 0.006, 0.038, 0.014), 0.005, 3), 'slat')


def build_skyblind():
    """A pleated blind panel in the skylight reveal: closed at the start, it slides up the slope into the head."""
    sx0, sx1, sy0, sy1 = SKY
    up = np.array([K, 1.0]) / math.hypot(K, 1.0)
    dn = np.array([1.0, -K]) / math.hypot(K, 1.0)        # down-slope direction (x, z) on the east slope
    p0 = np.array([sx0, zin(sx0)]) + up * 0.06 + dn * 0.012
    p1 = np.array([sx1, zin(sx1)]) + up * 0.06 - dn * 0.012
    add('skyb', prism_y([tuple(p0), tuple(p1), tuple(p1 + up * 0.012), tuple(p0 + up * 0.012)], sy0 + 0.02, sy1 - 0.02), 'blind_glow')


def build_leds():
    """LED strips on the underside of every rafter (off and on pieces) and along the ridge beam."""
    for i, yc in enumerate(RAFT_Y):
        for side, xa, xb in (('w', 0.08, RX - 0.12), ('e', RX + 0.12, W - 0.08)):
            for nm, m, off in (('led_off', 'led_off', RAFT_D + 0.003), ('led_on', 'led', RAFT_D + 0.0035)):
                add(f'{nm}', slope_slab(side, xa, xb, yc - 0.012, yc + 0.012, t=0.003, off=off), m)
