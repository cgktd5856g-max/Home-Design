"""Geometry for Loft With a Hidden Closet (plan R2). Every piece is built where it finally rests.

Units: metres. x = east, y = north, z = up. Room x 0..W, y 0..PY0 (the partition), closet y PY1..CY1, ceiling H.
See PLAN.md "Production layout" for the numbers.
"""
import math

import numpy as np

import roomkit as rk
from roomkit import srgb, mat, add, box, grid_tris, lathe, rprof, tube, ellipsoid, rbox, T, S, R, about, xform, wood_mats
import figure as fg

W, H = 3.40, 3.00
PY0, PY1 = 3.20, 3.28                    # partition (room face, closet face)
CY1 = 4.70                               # closet back wall
BACK0 = 4.10                             # front of the back storage
DH0, DH1, DHZ = 1.50, 2.28, 2.30         # hidden door opening
HINGE = (DH1, PY1)                       # the leaf swings into the closet about this vertical axis
# loft
LX1 = 1.00                               # deck x 0..LX1
LZ0, LZ1 = 1.67, 1.75                    # deck underside / top
LAND_Y1 = 1.05                           # landing y 0..LAND_Y1, bed beyond
MY0, MY1, MZ1 = 1.15, 3.13, 1.93         # mattress
# stairs (along the south wall, rising west)
SX1, TR, SW_ = 2.42, 0.28, 0.60
RS = LZ1 / 6.0                           # rise
NST = 5
# nook (alcove in the east wall)
NY0, NY1, NX1, NZ1 = 1.30, 2.50, 3.85, 2.70
FLAP_X, FLAP_Z0, FLAP_L = 3.62, 0.745, 0.50   # fold-down desk: closed front plane, hinge height, depth
# window (south wall)
WX0, WX1, WZ0, WZ1 = 2.55, 3.30, 0.90, 2.50

OAK = 'oak'


def stx(k):
    """Stair block k (1..5): x range (west, east) and top height."""
    return SX1 - TR * k, SX1 - TR * (k - 1), RS * k


# ------------------------------------------------------------------------------------------- materials
def materials():
    mat('studio', col=srgb(236, 236, 235), rough=0.9)
    mat('subfloor', tex=3, col=srgb(150, 148, 144), p=(0.05,))
    mat('floor', tex=1, col=srgb(222, 200, 168), col2=srgb(206, 182, 148), rough=0.42, f0=0.04, glossy=True, p=(0.15, 1.4))
    mat('wall', tex=3, col=srgb(244, 244, 242), p=(0.012,))
    mat('wall_cl', tex=3, col=srgb(240, 240, 238), p=(0.012,))
    mat('ceiling', col=srgb(248, 248, 247))
    mat('white_cab', col=srgb(245, 244, 241), rough=0.42)
    mat('white_in', col=srgb(237, 236, 233))
    wood_mats(OAK, srgb(214, 184, 146), seed=3.0)
    mat('steel', col=srgb(118, 118, 122), rough=0.45, f0=0.04)
    mat('rail_m', col=srgb(206, 207, 209), rough=0.3, f0=0.04)
    mat('winframe', col=srgb(238, 238, 236), rough=0.35)
    mat('sill', col=srgb(242, 241, 238), rough=0.25, f0=0.04, glossy=True)
    mat('backdrop', tex=9, emis=(1.9, 1.9, 1.9), p=(1.0, 0.0))
    mat('mattress', tex=5, col=srgb(246, 245, 242), p=(0, 0.02))
    mat('duvet', tex=5, col=srgb(198, 203, 208), p=(0, 0.012))
    mat('throw', tex=5, col=srgb(166, 186, 160), p=(0, 0.01))
    mat('pil_white', tex=3, col=srgb(246, 245, 242), rough=0.9, p=(0.05,))
    mat('pil_grey', tex=6, col=srgb(196, 198, 200))
    mat('pil_blue', tex=6, col=srgb(160, 180, 200))
    mat('pil_terra', tex=6, col=srgb(206, 140, 116))
    mat('teddy', tex=6, col=srgb(206, 188, 166))
    mat('teddy_d', col=srgb(120, 100, 84), rough=0.5)
    mat('ott_top', tex=6, col=srgb(200, 202, 204))
    mat('rug', tex=6, col=srgb(226, 226, 224))
    mat('rug_st', tex=7, col=srgb(176, 196, 210), col2=srgb(238, 236, 230), rough=0.9, p=(0, 0.16))
    mat('ceramic', col=srgb(243, 242, 238), rough=0.22, f0=0.04, glossy=True)
    mat('leaf', col=srgb(70, 116, 64)); mat('leaf2', col=srgb(100, 146, 78))
    mat('bulb', col=(0, 0, 0), emis=(9.0, 8.0, 6.4))
    mat('led', col=(0, 0, 0), emis=(8.0, 7.4, 6.2))
    mat('led_off', col=srgb(232, 231, 228))
    mat('box_linen', tex=3, col=srgb(222, 216, 204), p=(0.05,))
    mat('box_grey', tex=3, col=srgb(196, 198, 200), p=(0.05,))
    mat('peg', tex=12, col=srgb(244, 243, 240), col2=srgb(214, 212, 208), p=(0.05, 0.05, 0.004, 0, 0.0))
    cl = (('cl_white', (244, 244, 242)), ('cl_cream', (236, 230, 216)), ('cl_sage', (160, 180, 150)), ('cl_blue', (150, 174, 204)),
          ('cl_navy', (66, 80, 116)), ('cl_denim', (100, 126, 164)), ('cl_terra', (200, 130, 104)), ('cl_rose', (214, 166, 160)),
          ('cl_grey', (170, 172, 176)), ('cl_camel', (196, 160, 118)), ('cl_mustard', (218, 184, 110)), ('cl_black', (58, 58, 62)),
          ('cl_olive', (138, 144, 104)), ('cl_lilac', (184, 170, 204)), ('cl_red', (192, 92, 84)), ('cl_teal', (96, 150, 150)))
    for nm, c in cl:
        mat(nm, tex=5, col=srgb(*c), p=(2, 0.008))
    for nm, c in (('bk_sage', (156, 176, 148)), ('bk_cream', (234, 224, 204)), ('bk_terra', (198, 124, 96)), ('bk_navy', (64, 78, 112)),
                  ('bk_mustard', (220, 176, 84)), ('bk_rust', (176, 96, 70)), ('bk_white', (242, 240, 236)), ('bk_blue', (130, 160, 196)),
                  ('bk_grey', (176, 178, 180)), ('bk_teal', (90, 140, 140)), ('bk_rose', (206, 150, 150))):
        mat(nm, col=srgb(*c), rough=0.6)
    for nm, c in (('toy_red', (204, 104, 90)), ('toy_yellow', (232, 196, 96)), ('toy_blue', (100, 146, 204)), ('toy_green', (120, 176, 116)),
                  ('toy_white', (242, 240, 236)), ('toy_orange', (228, 150, 90))):
        mat(nm, col=srgb(*c), rough=0.45, f0=0.04, glossy=True)
    for nm, c in (('bin_sage', (172, 192, 160)), ('bin_blue', (150, 176, 206)), ('bin_terra', (206, 152, 128)), ('bin_mustard', (220, 192, 130)),
                  ('bin_grey', (190, 192, 194)), ('bin_cream', (232, 224, 206))):
        mat(nm, tex=6, col=srgb(*c))
    mat('shoe_white', col=srgb(244, 244, 240), rough=0.5)
    mat('shoe_tan', col=srgb(190, 150, 110), rough=0.5)
    mat('shoe_black', col=srgb(60, 60, 64), rough=0.45)
    mat('shoe_rose', col=srgb(214, 160, 150), rough=0.5)
    mat('leather', col=srgb(176, 130, 92), rough=0.45, f0=0.04)
    mat('bag_cream', col=srgb(232, 222, 200), rough=0.55)
    mat('screen_off', col=srgb(40, 42, 46), rough=0.25, f0=0.04, glossy=True)
    mat('lamp_shade', col=srgb(246, 244, 238), rough=0.6)
    mat('lc_rose', col=srgb(198, 130, 122), rough=0.48, f0=0.04)
    fg.materials(['fig_blue'])


# ------------------------------------------------------------------------------------------- helpers
def wood(inst, x0, y0, z0, x1, y1, z1):
    rk.wood(inst, x0, y0, z0, x1, y1, z1, OAK)


def disc(inst, c, r, z0, z1, m, n=28):
    add(inst, lathe(rprof(r, z0, z1, min(0.004, (z1 - z0) * 0.45), 3), n, c), m)


def garment(inst, x, y, z_top, length, width, m, thick=0.045):
    """Hanging garment on a rail along x: shoulders across y (seen edge-on from the aisle, like a real closet)."""
    add(inst, tube([(x, y - width * 0.42, z_top - 0.05), (x, y, z_top + 0.004), (x, y + width * 0.42, z_top - 0.05)], 0.003, 6), 'rail_m')
    sh = rbox((x, y, z_top - 0.06 - 0.06), (thick, width, 0.12), 0.02, 3)
    body = rbox((x, y, z_top - 0.10 - (length - 0.1) / 2), (thick * 0.9, width * 0.92, length - 0.1), 0.016, 3)
    add(inst, sh, m); add(inst, body, m)


def stack(inst, cx, cy, z0, size, mats_, n, rng):
    z = z0
    for i in range(n):
        sx, sy, sz = size
        jx, jy = rng.uniform(-0.006, 0.006, 2)
        add(inst, rbox((cx + jx, cy + jy, z + sz / 2), (sx * rng.uniform(0.95, 1.0), sy * rng.uniform(0.95, 1.0), sz), sz * 0.45, 3),
            mats_[i % len(mats_)])
        z += sz * 0.97
    return z


def plant(inst, cx, cy, z0, r, h, rng, n=9, pot='ceramic'):
    add(inst, lathe([(0, z0), (r * 0.8, z0), (r, z0 + h), (r * 1.06, z0 + h + 0.006), (0, z0 + h + 0.006)], 20, (cx, cy)), pot)
    for k in range(n):
        a = 2 * math.pi * k / n + rng.uniform(-0.25, 0.25)
        lean = rng.uniform(0.3, 0.8)
        L = rng.uniform(0.07, 0.13) * (r / 0.05)
        c = np.array([cx + math.cos(a) * L * 0.4 * lean, cy + math.sin(a) * L * 0.4 * lean, z0 + h + L * 0.55])
        add(inst, xform(ellipsoid(c, (0.016, 0.016, L * 0.55), 7), about(c, R('z', a) @ R('x', lean * 0.6))), 'leaf' if k % 2 else 'leaf2')


def cloth(inst, x0, x1, y0, y1, z_top, z_hem, r, m, seed, sides=('w', 'e', 's'), puff=0.012):
    """Draped fabric: a gently wrinkled top plus rounded edges falling into softly folded skirts."""
    ph = np.random.default_rng(seed).uniform(0, 6.283, 5)
    xc, hw = (x0 + x1) / 2, (x1 - x0) / 2

    def wob(x, y):
        return (0.009 * math.sin(x * 9 + ph[0]) * math.sin(y * 5 + ph[1]) + 0.005 * math.sin(x * 17 + y * 11 + ph[2])
                + puff * max(0.0, 1 - ((x - xc) / hw) ** 2))
    nx, ny = 24, 30
    V = np.zeros((nx, ny, 3))
    for i, x in enumerate(np.linspace(x0, x1, nx)):
        for j, y in enumerate(np.linspace(y0, y1, ny)):
            V[i, j] = (x, y, z_top + wob(x, y))
    add(inst, grid_tris(V), m)

    def skirt(along, fixed, sign, lo, hi):
        nu, nv = 26, 9
        V = np.zeros((nu, nv, 3))
        for i, u in enumerate(np.linspace(lo, hi, nu)):
            fold = 0.011 * math.sin(u * 14 + ph[3]) + 0.005 * math.sin(u * 31 + ph[4])
            for j in range(nv):
                tt = j / (nv - 1)
                if tt < 0.4:
                    th = (tt / 0.4) * math.pi / 2
                    o, dz = r * math.sin(th), -r * (1 - math.cos(th))
                else:
                    q = (tt - 0.4) / 0.6
                    o, dz = r + fold * q, -r - (z_top - r - z_hem) * q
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
    """Puffy pillow: thick in the middle, pinched at the seam. size = (width, thickness, height); faces -y before yaw."""
    c = np.array(c, float)
    hw, t0, hh = size[0] / 2, size[1], size[2] / 2
    n = 16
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


def books(inst, x0, x1, y, z, spec, along='y', depth=None):
    """Books standing on a shelf. along='y': they run along y from y, spines facing -x or +x (x0..x1 is the depth).
    along='x': they run along x from x0, depth y..y+depth. spec = [(mat, thickness, height), ...]."""
    if along == 'y':
        for m, th, h in spec:
            add(inst, box(x0, y, z, x1, y + th, z + h), m)
            y += th + 0.003
        return y
    x = x0
    for m, th, h in spec:
        add(inst, box(x, y, z, x + th, y + depth, z + h), m)
        x += th + 0.003
    return x


def book_spec(rng, n, h0=0.20, h1=0.28, pal=None):
    pal = pal or ['bk_sage', 'bk_cream', 'bk_terra', 'bk_navy', 'bk_mustard', 'bk_white', 'bk_blue', 'bk_grey', 'bk_teal', 'bk_rose']
    return [(pal[int(rng.integers(len(pal)))], float(rng.uniform(0.022, 0.04)), float(rng.uniform(h0, h1))) for _ in range(n)]


def shoe(inst, x, y, z, m, ang=0.0, L=0.26, Wd=0.09):
    """A simple shoe: sole + upper, toe toward +y before rotation by ang about z."""
    c = np.array([x, y, z])
    sole = rbox((0, 0, 0.012), (Wd, L, 0.024), 0.01, 3)
    up = ellipsoid((0, -0.03, 0.045), (Wd * 0.46, L * 0.38, 0.042), 10)
    M = T(*c) @ R('z', ang)
    add(inst, xform(sole, M), m); add(inst, xform(up, M), m)


def bin_box(inst, x0, y0, z0, x1, y1, z1, m):
    """A soft storage bin open at the top, with a folded-down rim."""
    t = 0.012
    add(inst, rbox(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), 0.012, 3), m)


def drawer_box(inst, facing, f, a0, a1, z0, z1, depth, front='white_cab', inner='white_in'):
    """Drawer: front in plane f facing `facing` ('-y', '+x', '-x', '+y'), spanning a0..a1 along the front, z0..z1."""
    L = a1 - a0
    parts = [(box(-L / 2 + 0.002, 0, z0, L / 2 - 0.002, 0.018, z1), front),
             (box(-L / 2 + 0.018, 0.018, z0 + 0.012, L / 2 - 0.018, depth - 0.012, z0 + 0.024), inner),
             (box(-L / 2 + 0.018, 0.018, z0 + 0.024, -L / 2 + 0.030, depth - 0.012, z1 - 0.03), inner),
             (box(L / 2 - 0.030, 0.018, z0 + 0.024, L / 2 - 0.018, depth - 0.012, z1 - 0.03), inner),
             (box(-L / 2 + 0.030, depth - 0.024, z0 + 0.024, L / 2 - 0.030, depth - 0.012, z1 - 0.03), inner)]
    ang, c = {'-y': (0.0, ((a0 + a1) / 2, f, 0)), '+y': (math.pi, ((a0 + a1) / 2, f, 0)),
              '+x': (math.pi / 2, (f, (a0 + a1) / 2, 0)), '-x': (-math.pi / 2, (f, (a0 + a1) / 2, 0))}[facing]
    M = T(*c) @ R('z', ang)
    for pn, m in parts:
        add(inst, xform(pn, M), m)


# ------------------------------------------------------------------------------------------- shell
def build_shell():
    r = 'room'
    add(r, box(-0.3, -0.3, -0.3, NX1 + 0.3, CY1 + 0.3, -0.012), 'subfloor')
    add('floor', box(0.0, 0.0, -0.012, W, CY1, 0.0), 'floor')
    add('floor', box(W, NY0, -0.012, NX1, NY1, 0.0), 'floor')
    add(r, box(-0.3, -0.3, H, NX1 + 0.3, CY1 + 0.3, H + 0.12), 'ceiling')
    add(r, box(-0.25, -0.3, -0.3, 0.0, CY1 + 0.3, H + 0.12), 'wall')                     # west
    add(r, box(-0.3, CY1, -0.3, NX1 + 0.3, CY1 + 0.25, H + 0.12), 'wall_cl')             # closet back
    # east wall with the nook alcove
    add(r, box(W, -0.3, -0.3, W + 0.25, NY0, H + 0.12), 'wall')
    add(r, box(W, NY1, -0.3, W + 0.25, CY1, H + 0.12), 'wall')
    add(r, box(W, NY0, NZ1, W + 0.25, NY1, H + 0.12), 'wall')
    add(r, box(W + 0.25, NY0 - 0.2, -0.3, NX1 + 0.25, NY0, H + 0.12), 'wall')           # alcove south side
    add(r, box(W + 0.25, NY1, -0.3, NX1 + 0.25, NY1 + 0.2, H + 0.12), 'wall')           # alcove north side
    add(r, box(NX1, NY0, -0.3, NX1 + 0.25, NY1, H + 0.12), 'wall')                     # alcove back
    add(r, box(W + 0.25, NY0, NZ1, NX1, NY1, H + 0.12), 'wall')                        # alcove head
    # south wall with the window
    add(r, box(-0.3, -0.25, -0.3, WX0, 0.0, H + 0.12), 'wall')
    add(r, box(WX1, -0.25, -0.3, W + 0.3, 0.0, H + 0.12), 'wall')
    add(r, box(WX0, -0.25, -0.3, WX1, 0.0, WZ0), 'wall')
    add(r, box(WX0, -0.25, WZ1, WX1, 0.0, H + 0.12), 'wall')
    for b in (box(WX0, -0.25, WZ0, WX0 + 0.006, 0.0, WZ1), box(WX1 - 0.006, -0.25, WZ0, WX1, 0.0, WZ1),
              box(WX0 + 0.006, -0.25, WZ1 - 0.006, WX1 - 0.006, 0.0, WZ1)):
        add(r, b, 'sill')
    add(r, box(WX0 - 0.03, -0.25, WZ0 - 0.02, WX1 + 0.03, 0.035, WZ0), 'sill')
    xm = (WX0 + WX1) / 2
    for b in (box(WX0 + 0.006, -0.14, WZ0, WX0 + 0.046, -0.11, WZ1 - 0.006), box(WX1 - 0.046, -0.14, WZ0, WX1 - 0.006, -0.11, WZ1 - 0.006),
              box(WX0 + 0.046, -0.14, WZ1 - 0.046, WX1 - 0.046, -0.11, WZ1 - 0.006), box(WX0 + 0.046, -0.14, WZ0, WX1 - 0.046, -0.11, WZ0 + 0.04),
              box(WX0 + 0.046, -0.14, 1.70, WX1 - 0.046, -0.11, 1.736)):
        add(r, b, 'winframe')
    add('backdrop', box(-4.0, -4.05, -3.0, 8.0, -4.0, 7.0), 'backdrop')
    # the white studio box around the set (no black void in odd angles)
    for b in (box(-6, -6, -4, 10, 10, -3.6), box(-6, -6, 8, 10, 10, 8.4), box(-6.4, -6, -4, -6, 10, 8.4), box(10, -6, -4, 10.4, 10, 8.4),
              box(-6, 10, -4, 10, 10.4, 8.4)):
        add('studio', b, 'studio')
    # skirting on the east wall
    add(r, box(W - 0.012, 0.0, 0.0, W, NY0, 0.07), 'white_cab')
    add(r, box(W - 0.012, NY1, 0.0, W, PY0, 0.07), 'white_cab')
    # closet: ceiling light panel and the LED rail under the top shelf
    add(r, box(1.10, 3.70, H - 0.006, 2.30, 3.90, H - 0.001), 'led')


def build_partition():
    """The partition and the hidden door, as separate pieces (they build in at 8.4-9.3 s)."""
    add('part_w', box(0.0, PY0, 0.0, DH0, PY1, H), 'wall')
    add('part_w', box(LX1 + 0.002, PY0 - 0.012, 0.0, DH0, PY0, 0.07), 'white_cab')
    add('part_e', box(DH1, PY0, 0.0, W, PY1, H), 'wall')
    add('part_e', box(DH1, PY0 - 0.012, 0.0, W - 0.012, PY0, 0.07), 'white_cab')
    add('part_top', box(DH0, PY0, DHZ, DH1, PY1, H), 'wall')
    g = 0.003
    add('hdoor', box(DH0 + g, PY0, g, DH1 - g, PY1, DHZ - g), 'wall')
    add('hdoor', box(DH0 + g, PY0 - 0.012, g, DH1 - g, PY0, 0.07), 'white_cab')
    add('hdoor', box(DH0 + 0.05, PY1, 0.95, DH0 + 0.07, PY1 + 0.02, 1.15), 'rail_m')       # closet-side pull


# ------------------------------------------------------------------------------------------- closet
CL_UP = [0.92, 1.84, 2.56]               # uprights (x0 of each 2 cm board)
CL_BAYS = dict(A=(0.0, 0.92), B=(0.94, 1.84), C=(1.86, 2.56), D=(2.58, W))


def build_closet(rng):
    for x in CL_UP:
        add('cl_carc', box(x, BACK0, 0.0, x + 0.02, CY1, 2.25), 'oak_z')
    add('cl_carc', box(0.0, BACK0, 2.25, W, CY1, 2.27), 'oak_x')
    add('cl_carc', box(0.0, BACK0 + 0.03, 2.245, W, BACK0 + 0.05, 2.25), 'led_off')
    # bay C: drawer tower (carcass + 4 drawers)
    x0, x1 = CL_BAYS['C']
    T_ = 'cl_tower'
    add(T_, box(x0 + 0.003, BACK0 + 0.02, 0.0, x0 + 0.02, CY1, 1.0), 'oak_z')
    add(T_, box(x1 - 0.02, BACK0 + 0.02, 0.0, x1 - 0.003, CY1, 1.0), 'oak_z')
    add(T_, box(x0 + 0.02, BACK0 + 0.02, 0.98, x1 - 0.02, CY1, 1.0), 'oak_x')
    add(T_, box(x0 + 0.02, CY1 - 0.02, 0.0, x1 - 0.02, CY1 - 0.003, 0.98), 'white_in')
    add(T_, box(x0 + 0.02, BACK0 + 0.04, 0.0, x1 - 0.02, CY1 - 0.02, 0.05), 'white_in')
    for k in range(4):
        z0 = 0.05 + 0.2325 * k
        drawer_box(f'cl_dr{k}', '-y', BACK0 + 0.02, x0 + 0.022, x1 - 0.022, z0 + 0.004, z0 + 0.2285, 0.52)
    # drawer contents
    cx, w = (x0 + x1) / 2, x1 - x0 - 0.08
    yc = BACK0 + 0.30
    # 0: socks rolls
    for i in range(5):
        for j in range(3):
            c = (x0 + 0.08 + i * 0.125, BACK0 + 0.14 + j * 0.14, 0.05 + 0.004 + 0.024 + 0.035)
            add('cl_drc0', ellipsoid(c, (0.05, 0.05, 0.035), 8), ['cl_red', 'cl_mustard', 'cl_teal', 'cl_blue', 'cl_terra'][(i + j) % 5])
    # 1: folded tees
    for i in range(3):
        stack('cl_drc1', x0 + 0.13 + i * 0.22, yc, 0.05 + 0.2325 + 0.03, (0.19, 0.30, 0.035), [['cl_terra', 'cl_blue', 'cl_mustard'][i], ['cl_teal', 'cl_red', 'cl_navy'][i], 'cl_white'], 5, rng)
    # 2: jeans
    for i in range(3):
        stack('cl_drc2', x0 + 0.13 + i * 0.22, yc, 0.05 + 2 * 0.2325 + 0.03, (0.19, 0.32, 0.04), ['cl_denim', 'cl_navy', 'cl_black'][i:] + ['cl_denim'], 3, rng)
    # 3: accessories tray: belts and sunglasses-like ovals
    for i in range(4):
        for j in range(3):
            c = np.array([x0 + 0.10 + i * 0.16, BACK0 + 0.16 + j * 0.15, 0.05 + 3 * 0.2325 + 0.04])
            add('cl_drc3', lathe(rprof(0.065, c[2] - 0.02, c[2] + 0.02, 0.012, 3), 18, (c[0], c[1])),
                ['leather', 'cl_terra', 'cl_teal', 'cl_mustard', 'cl_navy', 'cl_red'][(i + 2 * j) % 6])
    # rails
    for nm, (xa, xb), z in (('cl_railA1', CL_BAYS['A'], 2.05), ('cl_railA2', CL_BAYS['A'], 1.10), ('cl_railB', CL_BAYS['B'], 2.05)):
        add(nm, tube([(xa + 0.004, 4.40, z), (xb - 0.004, 4.40, z)], 0.012, 12, caps=True), 'rail_m')
    # garments
    palA1 = ['cl_white', 'cl_blue', 'cl_sage', 'cl_cream', 'cl_terra', 'cl_denim', 'cl_rose', 'cl_grey']
    palA2 = ['cl_navy', 'cl_camel', 'cl_grey', 'cl_olive', 'cl_denim', 'cl_black', 'cl_cream', 'cl_teal']
    palB = ['cl_camel', 'cl_rose', 'cl_navy', 'cl_lilac', 'cl_cream', 'cl_sage', 'cl_red']
    for k in range(8):
        garment(f'gA1_{k}', 0.08 + 0.108 * k, 4.40, 2.05, 0.80 + 0.05 * rng.uniform(-1, 1), 0.44, palA1[k])
        garment(f'gA2_{k}', 0.08 + 0.108 * k, 4.40, 1.10, 0.70 + 0.06 * rng.uniform(-1, 1), 0.42, palA2[k])
    for k in range(7):
        garment(f'gB_{k}', 1.01 + 0.125 * k, 4.40, 2.05, 1.30 + 0.12 * rng.uniform(-1, 1), 0.46, palB[k], thick=0.06)
    # bay B floor: two baskets
    for k in range(2):
        bin_box(f'cl_bskB{k}', 1.00 + 0.43 * k, 4.18, 0.0, 1.39 + 0.43 * k, 4.62, 0.30, ['bin_cream', 'bin_sage'][k])
    # bay C shelves + folded stacks
    for k, z in enumerate((1.40, 1.82)):
        add(f'cl_shC{k}', box(x0 + 0.003, BACK0 + 0.01, z - 0.022, x1 - 0.003, CY1 - 0.003, z), 'oak_x')
        for i in range(2):
            stack(f'cl_stC{k}{i}', x0 + 0.18 + i * 0.34, 4.38, z, (0.30, 0.36, 0.045),
                  [['cl_cream', 'cl_sage', 'cl_white'], ['cl_blue', 'cl_navy', 'cl_grey'], ['cl_terra', 'cl_cream', 'cl_rose'],
                   ['cl_grey', 'cl_white', 'cl_lilac']][2 * k + i], 5 + (i + k) % 2, rng)
    # bay D: ottoman housing, shelves, stacks, bags
    x0, x1 = CL_BAYS['D']
    add('cl_shD0', box(x0 + 0.003, BACK0 + 0.01, 0.47, x1 - 0.003, CY1 - 0.003, 0.49), 'oak_x')
    add('cl_shD0', box(x0 + 0.003, CY1 - 0.02, 0.0, x1 - 0.003, CY1 - 0.003, 0.47), 'white_in')
    for k, z in enumerate((0.95, 1.40, 1.85)):
        add(f'cl_shD{k + 1}', box(x0 + 0.003, BACK0 + 0.01, z - 0.022, x1 - 0.003, CY1 - 0.003, z), 'oak_x')
    for i in range(2):
        stack(f'cl_stD1{i}', x0 + 0.20 + i * 0.40, 4.38, 0.95, (0.32, 0.36, 0.05), [['cl_mustard', 'cl_cream'], ['cl_teal', 'cl_grey']][i], 5, rng)
        stack(f'cl_stD2{i}', x0 + 0.20 + i * 0.40, 4.38, 1.40, (0.32, 0.36, 0.05), [['cl_white', 'cl_blue'], ['cl_rose', 'cl_cream']][i], 5, rng)
    # handbags on the top D shelf
    for i, (m, wd) in enumerate((('leather', 0.28), ('bag_cream', 0.24), ('cl_sage', 0.22))):
        cxx = x0 + 0.17 + i * 0.26
        add(f'cl_bag{i}', rbox((cxx, 4.36, 1.85 + 0.11), (wd, 0.13, 0.22), 0.03, 3), m)
        add(f'cl_bag{i}', tube([(cxx - wd * 0.3, 4.36, 2.06), (cxx, 4.36, 2.15), (cxx + wd * 0.3, 4.36, 2.06)], 0.008, 6), m)
    # the pull-out ottoman (slides -y), with shoe boxes inside
    O = 'cl_ott'
    add(O, box(x0 + 0.012, BACK0 + 0.005, 0.02, x1 - 0.012, BACK0 + 0.025, 0.40), 'white_cab')
    add('cl_ott_lid', rbox(((x0 + x1) / 2, BACK0 + 0.27, 0.43), (x1 - x0 - 0.03, 0.56, 0.07), 0.03, 3), 'ott_top')
    add(O, box(x0 + 0.03, BACK0 + 0.025, 0.02, x1 - 0.03, CY1 - 0.04, 0.035), 'white_in')
    add(O, box(x0 + 0.012, BACK0 + 0.025, 0.035, x0 + 0.03, CY1 - 0.04, 0.38), 'white_in')
    add(O, box(x1 - 0.03, BACK0 + 0.025, 0.035, x1 - 0.012, CY1 - 0.04, 0.38), 'white_in')
    add(O, box(x0 + 0.03, CY1 - 0.058, 0.035, x1 - 0.03, CY1 - 0.04, 0.38), 'white_in')
    for i in range(3):
        for j in range(2):
            add('cl_ottc', rbox((x0 + 0.15 + i * 0.25, BACK0 + 0.16 + j * 0.27, 0.035 + 0.07), (0.22, 0.24, 0.14), 0.01, 3),
                ['box_linen', 'bin_terra', 'box_grey', 'bin_sage', 'box_linen', 'bin_blue'][i + 3 * j])
    # top shelf boxes
    tb = ['box_linen', 'bin_sage', 'box_grey', 'box_linen', 'bin_blue', 'box_linen', 'bin_terra']
    for k in range(7):
        xc = 0.26 + k * 0.48
        add(f'cl_tbox{k}', rbox((xc, 4.40, 2.27 + 0.14), (0.42, 0.50, 0.28), 0.015, 3), tb[k])
    # west end: shoe shelves (face east)
    add('cl_shoesh', box(0.0, 3.36, 0.0, 0.34, 3.38, 1.95), 'white_cab')
    add('cl_shoesh', box(0.0, 4.06, 0.0, 0.34, 4.08, 1.95), 'white_cab')
    for k, z in enumerate((0.12, 0.52, 0.92, 1.32, 1.72)):
        add('cl_shoesh', box(0.0, 3.38, z - 0.02, 0.33, 4.06, z), 'oak_y')
    shoe_m = [['shoe_white', 'shoe_tan', 'shoe_black'], ['shoe_rose', 'shoe_white', 'shoe_tan'], ['shoe_black', 'shoe_rose', 'shoe_white'],
              ['shoe_tan', 'shoe_black', 'shoe_rose'], ['shoe_white', 'shoe_tan', 'shoe_white']]
    for k, z in enumerate((0.12, 0.52, 0.92, 1.32, 1.72)):
        for j in range(3):
            yy = 3.48 + j * 0.22
            for s in (-1, 1):
                shoe(f'cl_shoes{k}', 0.17, yy + s * 0.05, z, shoe_m[k][j], ang=-math.pi / 2, L=0.25, Wd=0.085)
    # east end: hooks with a hat and two bags
    for k, y in enumerate((3.55, 3.80, 4.00)):
        add('cl_hooks', tube([(W - 0.002, y, 1.75), (W - 0.06, y, 1.75), (W - 0.07, y, 1.79)], 0.008, 8), 'oak_x')
    add('cl_hat', lathe([(0, 1.56), (0.17, 1.56), (0.17, 1.575), (0.09, 1.58), (0.085, 1.68), (0, 1.69)], 24, (W - 0.12, 3.55)), 'cl_camel')
    add('cl_bagE', rbox((W - 0.10, 3.80, 1.48), (0.12, 0.30, 0.32), 0.04, 3), 'cl_terra')
    add('cl_bagE', tube([(W - 0.07, 3.70, 1.64), (W - 0.07, 3.80, 1.76), (W - 0.07, 3.90, 1.64)], 0.008, 6), 'cl_terra')
    add('cl_robe', rbox((W - 0.08, 4.00, 1.18), (0.08, 0.38, 1.10), 0.03, 3), 'cl_white')
    # a round rug in the aisle
    add('cl_rug', lathe(rprof(0.55, 0.0, 0.012, 0.005, 3), 40, (1.40, 3.70)), 'rug')


# ------------------------------------------------------------------------------------------- loft
POSTS_Y = [(0.0, 0.05), (LAND_Y1 - 0.025, LAND_Y1 + 0.025), (PY0 - 0.05, PY0)]


def build_loft(rng):
    for k, (y0, y1) in enumerate(POSTS_Y):
        add(f'post{k}', box(LX1 - 0.05, y0, 0.0, LX1, y1, 2.20), 'steel')
    add('beam', box(LX1 - 0.05, 0.05, LZ0 - 0.08, LX1, LAND_Y1 - 0.025, LZ0), 'steel')
    add('beam', box(LX1 - 0.05, LAND_Y1 + 0.025, LZ0 - 0.08, LX1, PY0 - 0.05, LZ0), 'steel')
    for k, (y0, y1) in enumerate(((0.0, LAND_Y1), (LAND_Y1, 2.12), (2.12, PY0))):
        add(f'deck{k}', box(0.0, y0 + 0.002, LZ0, LX1 - 0.052, y1 - 0.002, LZ1), 'oak_y')
    # guard rails: an oak panel along the bed, a short one at the landing, a steel top bar
    wood('rail_bed', LX1 - 0.045, LAND_Y1 + 0.027, LZ1, LX1 - 0.005, PY0 - 0.052, 2.15)
    wood('rail_land', LX1 - 0.045, SW_ + 0.004, LZ1, LX1 - 0.005, LAND_Y1 - 0.027, 2.15)
    add('rail_land', box(LX1 - 0.05, SW_ - 0.05, LZ1, LX1, SW_ + 0.004, 2.20), 'steel')
    add('rail_bar', box(LX1 - 0.052, SW_ - 0.05, 2.15, LX1 + 0.002, PY0 - 0.052, 2.19), 'steel')
    # headboard against the partition
    wood('headboard', 0.03, PY0 - 0.05, LZ1, LX1 - 0.06, PY0 - 0.012, 2.42)
    add('hb_led_off', box(0.06, PY0 - 0.045, 2.42, LX1 - 0.09, PY0 - 0.017, 2.426), 'led_off')
    add('hb_led', box(0.06, PY0 - 0.046, 2.4205, LX1 - 0.09, PY0 - 0.016, 2.4275), 'led')
    add('mattress', rbox(((0.04 + LX1 - 0.06) / 2, (MY0 + MY1) / 2, (LZ1 + MZ1) / 2), (LX1 - 0.10, MY1 - MY0, MZ1 - LZ1), 0.035, 5), 'mattress')
    cloth('duvet', 0.07, LX1 - 0.09, MY0 + 0.02, 2.65, MZ1 + 0.035, LZ1 + 0.06, 0.03, 'duvet', 5, sides=('e', 's'))
    cloth('throw', 0.06, LX1 - 0.08, MY0 + 0.08, 1.55, MZ1 + 0.05, MZ1 - 0.08, 0.02, 'throw', 9, sides=('e',), puff=0.01)
    pillow('pillow0', (0.49, 2.88, MZ1 + 0.12), (0.62, 0.15, 0.36), -0.55, 'pil_white')
    pillow('pillow1', (0.46, 2.74, MZ1 + 0.11), (0.48, 0.13, 0.30), -0.45, 'pil_blue')
    build_teddy()
    pillow('pillow2', (0.30, 2.60, MZ1 + 0.10), (0.36, 0.12, 0.30), -0.35, 'pil_terra', yaw=0.5)
    # a small book shelf above the bed (west wall)
    wood('bshelf', 0.0, 1.55, 2.38, 0.20, 2.45, 2.40)
    books('bshelf_bk', 0.02, 0.18, 1.60, 2.40, book_spec(np.random.default_rng(5), 14, 0.17, 0.23))
    # wall light above the bed (west wall)
    add('sconce', lathe([(0.0, 0.0), (0.045, 0.0), (0.045, 0.012), (0.0, 0.012)], 20, (0, 0)), 'white_cab')
    add('sconce', tube([(0.006, 2.95, 2.62), (0.10, 2.95, 2.62), (0.13, 2.95, 2.58)], 0.007, 8), 'white_cab')
    add('sconce', lathe([(0.0, 2.50), (0.055, 2.50), (0.04, 2.60), (0.0, 2.60)], 20, (0.13, 2.95)), 'lamp_shade')
    add('sconce_on', ellipsoid((0.13, 2.95, 2.515), (0.035, 0.035, 0.012), 10), 'bulb')
    # LED strip under the deck (lights the desk)
    add('led_strip', box(0.70, 1.48, LZ0 - 0.006, 0.72, 3.10, LZ0 - 0.001), 'led_off')
    add('led_on', box(0.70, 1.48, LZ0 - 0.007, 0.72, 3.10, LZ0 - 0.0015), 'led')


def build_teddy():
    """A plain generic teddy (no character), sitting on the pillows, facing east."""
    c = np.array([0.55, 2.45, MZ1 + 0.03])
    P = lambda dx, dy, dz: c + np.array([dx, dy, dz])
    m = 'teddy'
    add('teddy', ellipsoid(P(0, 0, 0.11), (0.09, 0.08, 0.11), 12), m)
    add('teddy', ellipsoid(P(0.01, 0, 0.27), (0.075, 0.075, 0.07), 12), m)
    for s in (-1, 1):
        add('teddy', ellipsoid(P(-0.005, s * 0.055, 0.33), (0.02, 0.03, 0.03), 8), m)
        add('teddy', ellipsoid(P(0.05, s * 0.09, 0.14), (0.035, 0.03, 0.07), 8), m)
        add('teddy', ellipsoid(P(0.08, s * 0.05, 0.03), (0.07, 0.035, 0.035), 8), m)
    add('teddy', ellipsoid(P(0.07, 0, 0.255), (0.03, 0.035, 0.025), 8), 'pil_white')
    add('teddy', ellipsoid(P(0.098, 0, 0.262), (0.009, 0.012, 0.008), 6), 'teddy_d')


# ------------------------------------------------------------------------------------------- under the loft
def build_under(rng):
    # desk along the west wall, pedestal at the north end
    wood('desk', 0.0, 1.45, 0.72, 0.62, PY0 - 0.08, 0.75)
    add('desk', box(0.02, 1.45, 0.0, 0.60, 1.49, 0.72), 'white_cab')
    x1 = 0.60
    add('ped', box(0.02, 2.70, 0.0, x1, 2.72, 0.72), 'white_cab')
    add('ped', box(0.02, PY0 - 0.10, 0.0, x1, PY0 - 0.08, 0.72), 'white_cab')
    add('ped', box(0.02, 2.72, 0.0, 0.04, PY0 - 0.10, 0.72), 'white_in')
    add('ped', box(0.04, 2.72, 0.0, x1, PY0 - 0.10, 0.04), 'white_in')
    for k in range(2):
        z0 = 0.05 + 0.33 * k
        drawer_box(f'ped_d{k}', '+x', x1, 2.722, PY0 - 0.102, z0, z0 + 0.32, 0.50)
    stack('ped_c0', 0.30, 2.95, 0.05 + 0.024, (0.40, 0.30, 0.04), ['bk_white', 'bk_cream', 'bk_sage'], 4, rng)
    for i in range(4):
        add('ped_c1', box(0.12 + i * 0.11, 2.78, 0.38 + 0.024, 0.20 + i * 0.11, 3.05, 0.38 + 0.024 + 0.24), ['bin_sage', 'bin_blue', 'bin_terra', 'bin_mustard'][i])
    # wall shelves above the desk
    for k, z in enumerate((1.06, 1.38)):
        wood(f'dsh{k}', 0.0, 1.45, z - 0.022, 0.24, PY0 - 0.08, z)
    sp = book_spec(rng, 12, 0.18, 0.24)
    books('dbk0', 0.02, 0.21, 1.50, 1.06, sp)
    sp = book_spec(rng, 9, 0.16, 0.22)
    books('dbk1', 0.02, 0.21, 2.55, 1.38, sp)
    add('dbox0', rbox((0.12, 2.25, 1.06 + 0.09), (0.20, 0.28, 0.18), 0.012, 3), 'bin_sage')
    add('dbox0', rbox((0.12, 2.56, 1.06 + 0.09), (0.20, 0.28, 0.18), 0.012, 3), 'box_linen')
    add('dbox1', rbox((0.12, 1.65, 1.38 + 0.08), (0.20, 0.30, 0.16), 0.012, 3), 'bin_blue')
    add('dbox1', rbox((0.12, 1.98, 1.38 + 0.08), (0.20, 0.30, 0.16), 0.012, 3), 'bin_terra')
    plant('dplant', 0.12, 2.92, 1.06, 0.05, 0.09, rng)
    # on the desk: lamp, laptop, mug, pen pot, notebook
    L = 'dlamp'
    disc(L, (0.20, 1.62), 0.065, 0.75, 0.765, 'white_cab')
    add(L, tube([(0.20, 1.62, 0.76), (0.22, 1.66, 1.05), (0.32, 1.72, 1.12)], 0.008, 8), 'white_cab')
    add(L, lathe([(0.0, 1.06), (0.06, 1.06), (0.045, 1.15), (0.0, 1.15)], 20, (0.34, 1.73)), 'lamp_shade')
    add('dlamp_on', ellipsoid((0.34, 1.73, 1.07), (0.03, 0.03, 0.01), 8), 'bulb')
    add('laptop', box(0.16, 2.10, 0.75, 0.46, 2.52, 0.765), 'rail_m')
    add('laptop', xform(box(-0.15, -0.21, 0, -0.14, 0.21, 0.28), T(0.17, 2.31, 0.765) @ R('y', -0.25)), 'rail_m')
    add('mug', lathe([(0.0, 0.75), (0.04, 0.75), (0.042, 0.85), (0.0, 0.85)], 18, (0.45, 2.70)), 'ceramic')
    add('pens', lathe([(0.0, 0.75), (0.035, 0.75), (0.035, 0.86), (0.0, 0.86)], 16, (0.12, 2.02)), 'bin_sage')
    for i in range(4):
        add('pens', tube([(0.12 + 0.01 * math.cos(i), 2.02 + 0.01 * math.sin(i), 0.80), (0.12 + 0.03 * math.cos(i), 2.02 + 0.03 * math.sin(i), 0.94)],
                         0.004, 6), ['toy_red', 'toy_blue', 'toy_yellow', 'toy_green'][i])
    stack('notes', 0.40, 1.85, 0.75, (0.20, 0.26, 0.018), ['bk_terra', 'bk_cream', 'bk_teal'], 3, rng)
    # chair
    C = 'chair'
    cx, cy = 0.92, 2.25
    for dx in (-0.18, 0.18):
        for dy in (-0.18, 0.18):
            add(C, tube([(cx + dx * 0.9, cy + dy * 0.9, 0.0), (cx + dx * 0.8, cy + dy * 0.8, 0.44)], 0.014, 8), 'oak_z')
    add(C, rbox((cx, cy, 0.455), (0.40, 0.40, 0.03), 0.01, 3), 'oak_x')
    add(C, rbox((cx + 0.19, cy, 0.74), (0.025, 0.38, 0.20), 0.01, 3), 'oak_y')
    for dy in (-0.16, 0.16):
        add(C, tube([(cx + 0.17, cy + dy, 0.47), (cx + 0.19, cy + dy, 0.66)], 0.012, 8), 'oak_z')
    # bookcase under the landing (faces north), y 0.62..1.00
    Bc = 'bcase'
    y0, y1 = SW_ + 0.02, 1.00
    add(Bc, box(0.0, y0, 0.0, 0.02, y1, LZ0 - 0.005), 'white_cab')
    add(Bc, box(LX1 - 0.07, y0, 0.0, LX1 - 0.052, y1, LZ0 - 0.005), 'white_cab')
    add(Bc, box(0.02, y0, 0.0, LX1 - 0.07, y0 + 0.018, LZ0 - 0.005), 'white_in')
    add(Bc, box(0.45, y0 + 0.018, 0.0, 0.47, y1, LZ0 - 0.005), 'white_cab')
    for z in (0.0, 0.40, 0.80, 1.22):
        add(Bc, box(0.02, y0 + 0.018, z, LX1 - 0.07, y1, z + 0.02), 'white_cab')
    # bins and books in it
    bins = [('bin_terra', 0, 0.02), ('bin_sage', 1, 0.02), ('bin_blue', 0, 0.42), ('bin_mustard', 1, 0.42)]
    for k, (m, col, z) in enumerate(bins):
        xa = 0.04 if col == 0 else 0.49
        bin_box(f'bc_bin{k}', xa, y0 + 0.04, z, xa + 0.39, y1 - 0.01, z + 0.33, m)
    sp = book_spec(rng, 10, 0.24, 0.32)
    books('bc_bk0', 0.04, 0.0, y0 + 0.05, 0.82, sp, along='x', depth=0.30)
    sp = book_spec(rng, 9, 0.22, 0.30)
    books('bc_bk1', 0.49, 0.0, y0 + 0.05, 0.82, sp, along='x', depth=0.30)
    for i, m in enumerate(('toy_red', 'toy_yellow', 'toy_blue')):
        add('bc_toys', rbox((0.10 + 0.12 * i, y0 + 0.20, 1.24 + 0.05), (0.09, 0.09, 0.09), 0.02, 3), m)
    add('bc_toys', ellipsoid((0.62, y0 + 0.20, 1.24 + 0.08), (0.08, 0.08, 0.08), 12), 'toy_green')
    plant('bc_plant', 0.82, y0 + 0.20, 1.24, 0.05, 0.10, rng)


# ------------------------------------------------------------------------------------------- storage stairs
def build_stairs(rng):
    for k in range(1, NST + 1):
        xa, xb, zt = stx(k)
        nm = f'stair{k}'
        wood(nm, xa, 0.0, zt - 0.03, xb, SW_, zt)                                     # tread
        add(nm, box(xa, 0.0, 0.0, xb, 0.03, zt - 0.03), 'oak_x')                      # south side
        add(nm, box(xa, SW_ - 0.03, 0.0, xb, SW_, zt - 0.03), 'oak_x')                # north side
        zc = max(0.0, RS * (k - 2))                                                   # solid core under the cavities
        if zc > 0:
            add(nm, box(xa, 0.03, 0.0, xb, SW_ - 0.03, zc - 0.03), 'white_in')
        if k >= 2:
            add(nm, box(xa, 0.03, RS * (k - 1) - 0.03, xb, SW_ - 0.03, RS * (k - 1)), 'white_in')   # divider
            add(nm, box(xa, 0.03, zc, xa + 0.012, SW_ - 0.03, RS * (k - 1) - 0.03), 'white_in')      # back of drawer k-1
        if k == NST:                                                                  # drawer 5 runs back under the landing
            add(nm, box(xa - 0.27, 0.03, RS * (k - 1) - 0.03, xa, SW_ - 0.03, RS * (k - 1)), 'white_in')
            add(nm, box(xa - 0.27, 0.0, RS * (k - 1), xa, 0.03, zt), 'white_in')
            add(nm, box(xa - 0.27, SW_ - 0.03, RS * (k - 1), xa, SW_, zt), 'white_in')
            add(nm, box(xa - 0.282, 0.03, RS * (k - 1), xa - 0.27, SW_ - 0.03, zt - 0.03), 'white_in')
            add(nm, box(xa - 0.27, 0.03, zt - 0.03, xa, SW_ - 0.03, zt), 'white_in')
            add(nm, box(LX1 - 0.25, 0.0, zt + 0.002, xb, SW_, LZ0 - 0.004), 'white_in')      # closes the gap under the landing
        # the drawer (riser front faces +x)
        z0, z1 = RS * (k - 1) + 0.006, zt - 0.036
        drawer_box(f'sdr{k}', '+x', xb, 0.034, SW_ - 0.034, z0, z1, 0.52)
    # contents: 1 shoes, 2 balls and toys, 3 folded tees, 4 games and books, 5 blankets
    xb = stx(1)[1]; z = 0.006 + 0.024
    for j, m in enumerate(('shoe_white', 'toy_blue', 'shoe_tan')):
        for s in (-1, 1):
            shoe('sdrc1', xb - 0.14 - 0.16 * (j % 2) + s * 0.0, 0.14 + 0.16 * j + s * 0.045, z, m, ang=-math.pi / 2, L=0.20, Wd=0.07)
    xb = stx(2)[1]; z = RS + 0.006 + 0.024
    for j, (m, r) in enumerate((('toy_red', 0.07), ('toy_yellow', 0.06), ('toy_green', 0.075), ('toy_blue', 0.055))):
        add('sdrc2', ellipsoid((xb - 0.10 - 0.18 * (j % 2), 0.16 + 0.24 * (j // 2) + 0.04 * (j % 2), z + r), (r, r, r), 12), m)
    xb = stx(3)[1]; z = 2 * RS + 0.006 + 0.024
    for j in range(2):
        stack('sdrc3', xb - 0.16 - 0.24 * j, 0.30, z, (0.20, 0.44, 0.032), [['cl_terra', 'cl_mustard', 'cl_teal'], ['cl_red', 'cl_blue', 'cl_mustard']][j], 6, rng)
    xb = stx(4)[1]; z = 3 * RS + 0.006 + 0.024
    for j, m in enumerate(('bin_mustard', 'bin_blue', 'bin_terra')):
        add('sdrc4', rbox((xb - 0.14 - 0.0, 0.12 + 0.17 * j, z + 0.03 + 0.04 * (j % 2)), (0.20, 0.15, 0.06 + 0.08 * (j % 2)), 0.008, 3), m)
    xb = stx(5)[1]; z = 4 * RS + 0.006 + 0.024
    for j in range(2):
        stack('sdrc5', xb - 0.16 - 0.24 * j, 0.30, z, (0.22, 0.46, 0.05), [['cl_teal', 'cl_red'], ['cl_mustard', 'cl_blue']][j], 5, rng)


# ------------------------------------------------------------------------------------------- nook
def build_nook(rng):
    # wall cabinet whose front is the fold-down desk flap; shelves above; platform drawers below
    cz0, cz1 = FLAP_Z0, FLAP_Z0 + FLAP_L
    yA, yB = NY0 + 0.15, NY1 - 0.15
    C = 'ncab'
    add(C, box(FLAP_X + 0.025, yA - 0.02, cz0 - 0.022, NX1, yA, cz1 + 0.02), 'white_cab')
    add(C, box(FLAP_X + 0.025, yB, cz0 - 0.022, NX1, yB + 0.02, cz1 + 0.02), 'white_cab')
    add(C, box(FLAP_X + 0.025, yA, cz0 - 0.022, NX1, yB, cz0), 'white_cab')
    add(C, box(FLAP_X + 0.025, yA, cz1, NX1, yB, cz1 + 0.02), 'white_cab')
    add('npeg', box(NX1 - 0.012, yA, cz0, NX1 - 0.002, yB, cz1), 'peg')
    # the flap (closed: vertical at FLAP_X..FLAP_X+0.025)
    add('nflap', box(FLAP_X + 0.004, yA + 0.003, cz0 + 0.003, FLAP_X + 0.025, yB - 0.003, cz1 - 0.003), 'oak_y')
    add('nflap', box(FLAP_X, yA + 0.003, cz0 + 0.003, FLAP_X + 0.004, yB - 0.003, cz1 - 0.003), 'white_cab')
    # inside the cabinet: notebooks, a cup of pens, a small lamp, a photo-free frame (plain colour)
    for i, m in enumerate(('bk_terra', 'bk_teal', 'bk_cream')):
        add('ncab_c', box(NX1 - 0.16, yA + 0.05 + i * 0.03, cz0, NX1 - 0.02, yA + 0.075 + i * 0.03, cz0 + 0.24), m)
    add('ncab_c', lathe([(0.0, cz0), (0.035, cz0), (0.035, cz0 + 0.10), (0.0, cz0 + 0.10)], 16, (NX1 - 0.08, yA + 0.30)), 'bin_mustard')
    for i in range(3):
        add('ncab_c', tube([(NX1 - 0.08, yA + 0.30 + 0.01 * (i - 1), cz0 + 0.05), (NX1 - 0.09 + 0.012 * i, yA + 0.30 + 0.02 * (i - 1), cz0 + 0.17)],
                           0.004, 6), ['toy_red', 'toy_blue', 'toy_green'][i])
    add('ncab_c', box(NX1 - 0.03, yA + 0.45, cz0 + 0.12, NX1 - 0.014, yA + 0.65, cz0 + 0.38), 'bin_sage')
    plant('ncab_c', NX1 - 0.09, yB - 0.10, cz0, 0.045, 0.08, rng)
    add('nled_off', box(FLAP_X + 0.04, yA, cz1 - 0.006, FLAP_X + 0.06, yB, cz1 - 0.001), 'led_off')
    add('nled_on', box(FLAP_X + 0.04, yA, cz1 - 0.007, FLAP_X + 0.06, yB, cz1 - 0.0015), 'led')
    # shelves above
    for k, z in enumerate((1.50, 1.90, 2.30)):
        wood(f'nsh{k}', 3.53, NY0 + 0.002, z - 0.025, NX1, NY1 - 0.002, z)
    sp = book_spec(rng, 14, 0.20, 0.27)
    books('nbk0', 3.56, 3.82, NY0 + 0.04, 1.50, sp[:8])
    books('nbk0', 3.56, 3.82, NY0 + 0.80, 1.50, sp[8:12])
    sp = book_spec(rng, 12, 0.18, 0.26)
    books('nbk1', 3.56, 3.82, NY0 + 0.32, 1.90, sp)
    add('nbox0', rbox((3.70, NY0 + 0.58, 1.50 + 0.09), (0.26, 0.26, 0.18), 0.012, 3), 'bin_blue')
    plant('nplant', 3.70, NY0 + 0.16, 1.90, 0.055, 0.11, rng)
    add('nbox1', rbox((3.70, NY0 + 0.25, 2.30 + 0.10), (0.26, 0.34, 0.20), 0.012, 3), 'box_linen')
    add('nbox1', rbox((3.70, NY0 + 0.62, 2.30 + 0.10), (0.26, 0.34, 0.20), 0.012, 3), 'bin_terra')
    add('nvase', lathe([(0.0, 2.30), (0.05, 2.30), (0.06, 2.40), (0.03, 2.52), (0.0, 2.52)], 18, (3.70, NY1 - 0.18)), 'ceramic')
    # platform drawers (two, facing -x)
    P = 'nplat'
    add(P, box(3.44, NY0 + 0.002, 0.0, NX1, NY0 + 0.02, 0.30), 'white_cab')
    add(P, box(3.44, NY1 - 0.02, 0.0, NX1, NY1 - 0.002, 0.30), 'white_cab')
    add(P, box(3.44, NY0 + 0.02, 0.28, NX1, NY1 - 0.02, 0.30), 'oak_y')
    add(P, box(3.46, (NY0 + NY1) / 2 - 0.01, 0.0, NX1, (NY0 + NY1) / 2 + 0.01, 0.28), 'white_cab')
    add(P, box(NX1 - 0.015, NY0 + 0.02, 0.0, NX1 - 0.003, NY1 - 0.02, 0.28), 'white_in')
    ym = (NY0 + NY1) / 2
    for k, (a0, a1) in enumerate(((NY0 + 0.022, ym - 0.012), (ym + 0.012, NY1 - 0.022))):
        drawer_box(f'npd{k}', '-x', 3.44, a0, a1, 0.01, 0.272, 0.38)
    # contents: craft supplies and blankets
    for i in range(2):
        stack('npdc0', 3.62, NY0 + 0.16 + i * 0.27, 0.01 + 0.024, (0.30, 0.22, 0.045), [['cl_mustard', 'cl_terra'], ['cl_teal', 'cl_blue']][i], 4, rng)
    for i, m in enumerate(('bin_terra', 'bin_sage', 'bin_blue')):
        add('npdc1', rbox((3.62, ym + 0.12 + 0.16 * i, 0.034 + 0.05), (0.30, 0.13, 0.10), 0.008, 3), m)
    # stool
    S_ = 'nstool'
    sx, sy = 2.88, 1.90
    for a in (0.6, 2.2, 3.8, 5.4):
        add(S_, tube([(sx + 0.15 * math.cos(a), sy + 0.15 * math.sin(a), 0.0), (sx + 0.11 * math.cos(a), sy + 0.11 * math.sin(a), 0.44)], 0.013, 8), 'oak_z')
    disc(S_, (sx, sy), 0.17, 0.44, 0.47, 'oak_x')
    # a rug in the room
    add('rug', rbox((2.35, 1.75, 0.006), (1.30, 1.70, 0.012), 0.005, 3), 'rug_st')


def build_all(rng):
    materials()
    build_shell()
    build_partition()
    build_closet(rng)
    build_loft(rng)
    build_under(rng)
    build_stairs(rng)
    build_nook(rng)
