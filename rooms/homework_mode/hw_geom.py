"""Homework Mode: geometry (constants, materials, every piece built at rest, turntable pieces at angle 0).

Units: metres. x = east, y = north, z = up. Main room x 0.61..4.10, y 0..3.80, ceiling 2.60; west alcove x 0..0.61,
y 0.78..3.02; hall south of the door (y -1.30..-0.12). The turntable axis is C = (1.15, 1.90); turntable pieces are built
at a = 0 (study face east, den face west in the alcove) and listed in TT so the timeline can ride them on tt(t).
"""
import math

import numpy as np

import roomkit as rk
from roomkit import (srgb, mat, add, box, grid_tris, lathe, rprof, tube, ellipsoid, rbox, T, S, R, about, xform, wood,
                     wood_mats)
import figure as fg

X0, X1, D, H = 0.61, 4.10, 3.80, 2.60
AL = (0.0, 0.61, 0.78, 3.02)
C = (1.15, 1.90)
R_DISC, R_BAND = 1.10, 1.14
DOOR = (1.55, 2.35, 2.05)
SIDE = (1.26, 1.50, 0.10, 2.05)
WIN = (1.75, 2.95, 0.90, 2.20)
HALL = (0.0, 3.0, -1.30, -0.12)
SUN_DIR = np.array([-0.42, -0.72, -0.56]) / np.linalg.norm([-0.42, -0.72, -0.56])
TT = set()                 # pieces that ride the turntable
CHAIR0 = (2.65, 1.90)      # chair seat centre as built
POUF = (2.48, 1.28)


def tadd(name, PN, m):
    TT.add(name)
    add(name, PN, m)


def L(u, v):
    return C[0] + u, C[1] + v


def lbox(u0, v0, z0, u1, v1, z1):
    return box(C[0] + u0, C[1] + v0, z0, C[0] + u1, C[1] + v1, z1)


def lwood(name, u0, v0, z0, u1, v1, z1, w='oak'):
    TT.add(name)
    wood(name, C[0] + u0, C[1] + v0, z0, C[0] + u1, C[1] + v1, z1, w)


def disc(inst, c, r, z0, z1, m, n=28):
    add(inst, lathe(rprof(r, z0, z1, min(0.004, (z1 - z0) * 0.45), 3), n, c), m)


def garment(inst, x, y, z_top, length, width, m, along='y'):
    """Hanging garment on a rail running along `along`: hanger, rounded shoulders and a softly flared body."""
    c = np.array([x, y, z_top])
    if along == 'y':                     # rail along y: the garment's width runs along x
        Rm = np.eye(4)
    else:
        Rm = R('z', math.pi / 2)
    hook = [(-width * 0.42, 0, -0.05), (0, 0, 0), (width * 0.42, 0, -0.05)]
    add(inst, xform(tube(hook, 0.004, 6), T(*c) @ Rm), 'steel_d')
    add(inst, xform(ellipsoid((0, 0, -0.085), (width * 0.48, 0.045, 0.05), 12), T(*c) @ Rm), m)
    nu, nv = 9, 8
    V = np.zeros((nu, nv, 3))
    for i, u in enumerate(np.linspace(0, 1, nu)):
        zz = -0.09 - u * length
        hw = width * (0.47 + 0.06 * u)
        for j, v in enumerate(np.linspace(0, 2 * math.pi, nv)):
            V[i, j] = (hw * math.cos(v), (0.045 - 0.012 * u) * math.sin(v) + 0.006 * math.sin(6 * u + v), zz)
    P_, N_ = grid_tris(V, closed_v=True)
    add(inst, xform((P_, N_), T(*c) @ Rm), m)
    add(inst, xform(ellipsoid((0, 0, -0.09 - length), (width * 0.53, 0.034, 0.012), 10), T(*c) @ Rm), m)


def stack(inst, cx, cy, z0, size, mats_, n, rng):
    z = z0
    for i in range(n):
        sx, sy, sz = size
        jx, jy = rng.uniform(-0.008, 0.008, 2)
        add(inst, rbox((cx + jx, cy + jy, z + sz / 2), (sx * rng.uniform(0.95, 1.0), sy * rng.uniform(0.95, 1.0), sz), sz * 0.45, 3),
            mats_[i % len(mats_)])
        z += sz * 0.96


def plant(inst, cx, cy, z0, r, h, rng, n=9, pot='terra'):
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
        return (0.008 * math.sin(x * 9 + ph[0]) * math.sin(y * 5 + ph[1]) + 0.004 * math.sin(x * 17 + y * 11 + ph[2])
                + puff * max(0.0, 1 - ((x - xc) / hw) ** 2))
    nx, ny = 34, 30
    V = np.zeros((nx, ny, 3))
    for i, x in enumerate(np.linspace(x0, x1, nx)):
        for j, y in enumerate(np.linspace(y0, y1, ny)):
            V[i, j] = (x, y, z_top + wob(x, y))
    add(inst, grid_tris(V), m)

    def skirt(along, fixed, sign, lo, hi):
        nu, nv = 30, 11
        V = np.zeros((nu, nv, 3))
        for i, u in enumerate(np.linspace(lo, hi, nu)):
            fold = 0.010 * math.sin(u * 14 + ph[3]) + 0.004 * math.sin(u * 31 + ph[4])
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
        skirt('x', y0, -1, x0 - (r * 0.85 if 'w' in sides else 0.0), x1 + r * 0.85)


def pillow(inst, c, size, tilt, m, yaw=0.0):
    """Puffy pillow: thick in the middle, pinched along the seam. size = (width, thickness, height); tilt about x, then yaw."""
    c = np.array(c, float)
    hw, t0, hh = size[0] / 2, size[1], size[2] / 2
    n = 22
    us = np.linspace(-1, 1, n)
    for sg in (1, -1):
        V = np.zeros((n, n, 3))
        for i, u in enumerate(us):
            for j, v in enumerate(us):
                th = t0 * 0.5 * max(0.0, (1 - abs(u) ** 3.5) * (1 - abs(v) ** 3.5)) ** 0.55 + 0.004
                corner = 1 - 0.06 * (abs(u) * abs(v)) ** 3
                V[i, j] = (u * hw * corner, sg * th, v * hh * corner)
        P, N = grid_tris(V)
        M = T(*c) @ R('z', yaw) @ R('x', tilt)
        add(inst, xform((P, N), M), m)


def annulus(r0, r1, z0, z1, c=C, n=96):
    """A flat ring (top, bottom, inner and outer walls)."""
    P, N = [], []
    a = np.linspace(0, 2 * math.pi, n + 1)
    for i in range(n):
        c0, s0, c1, s1 = math.cos(a[i]), math.sin(a[i]), math.cos(a[i + 1]), math.sin(a[i + 1])
        p = lambda r, cc, ss, z: (c[0] + r * cc, c[1] + r * ss, z)
        for z, nz in ((z1, 1), (z0, -1)):
            q = [p(r0, c0, s0, z), p(r1, c0, s0, z), p(r1, c1, s1, z), p(r0, c1, s1, z)]
            if nz < 0:
                q = q[::-1]
            P += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]; N += [[(0, 0, nz)] * 3] * 2
        for r, sg in ((r1, 1), (r0, -1)):
            q = [p(r, c0, s0, z0), p(r, c1, s1, z0), p(r, c1, s1, z1), p(r, c0, s0, z1)]
            if sg < 0:
                q = q[::-1]
            nn0, nn1 = (sg * c0, sg * s0, 0), (sg * c1, sg * s1, 0)
            P += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
            N += [[nn0, nn1, nn1], [nn0, nn1, nn0]] if sg > 0 else [[nn1, nn0, nn0], [nn1, nn0, nn1]]
    return np.array(P, float), np.array(N, float)


def wedge(r, a0, a1, z0, z1, c=C, n=10):
    P, N = [], []
    a = np.linspace(a0, a1, n + 1)
    cz = lambda z: (c[0], c[1], z)
    for i in range(n):
        p0 = (c[0] + r * math.cos(a[i]), c[1] + r * math.sin(a[i]))
        p1 = (c[0] + r * math.cos(a[i + 1]), c[1] + r * math.sin(a[i + 1]))
        P += [[cz(z1), (*p0, z1), (*p1, z1)], [cz(z0), (*p1, z0), (*p0, z0)]]
        N += [[(0, 0, 1)] * 3, [(0, 0, -1)] * 3]
        n0, n1 = (math.cos(a[i]), math.sin(a[i]), 0), (math.cos(a[i + 1]), math.sin(a[i + 1]), 0)
        P += [[(*p0, z0), (*p1, z0), (*p1, z1)], [(*p0, z0), (*p1, z1), (*p0, z1)]]
        N += [[n0, n1, n1], [n0, n1, n0]]
    return np.array(P, float), np.array(N, float)


def slab(xs, ylo, yhi, z0, z1):
    """Prism over {x in xs, ylo(x) <= y <= yhi(x)} sampled at xs (flat-shaded)."""
    P, N = [], []
    for i in range(len(xs) - 1):
        a0, a1 = (xs[i], ylo[i]), (xs[i + 1], ylo[i + 1])
        b0, b1 = (xs[i], yhi[i]), (xs[i + 1], yhi[i + 1])
        P += [[(*a0, z1), (*a1, z1), (*b1, z1)], [(*a0, z1), (*b1, z1), (*b0, z1)]]; N += [[(0, 0, 1)] * 3] * 2
        P += [[(*a0, z0), (*b1, z0), (*a1, z0)], [(*a0, z0), (*b0, z0), (*b1, z0)]]; N += [[(0, 0, -1)] * 3] * 2
        for p, q, sg in ((a0, a1, -1), (b0, b1, 1)):
            dx, dy = q[0] - p[0], q[1] - p[1]
            nn = np.array([-dy, dx]) * sg; nn = nn / (np.linalg.norm(nn) + 1e-12)
            n3 = (nn[0], nn[1], 0)
            quad = [(*p, z0), (*q, z0), (*q, z1), (*p, z1)]
            if sg > 0:
                quad = quad[::-1]
            P += [[quad[0], quad[1], quad[2]], [quad[0], quad[2], quad[3]]]; N += [[n3] * 3] * 2
    for i, sg in ((0, -1), (len(xs) - 1, 1)):
        x = xs[i]
        quad = [(x, ylo[i], z0), (x, yhi[i], z0), (x, yhi[i], z1), (x, ylo[i], z1)]
        if sg < 0:
            quad = quad[::-1]
        P += [[quad[0], quad[1], quad[2]], [quad[0], quad[2], quad[3]]]; N += [[(sg, 0, 0)] * 3] * 2
    return np.array(P, float), np.array(N, float)


def tri_prism(pts, y0, y1):
    """A triangle in the x-z plane extruded along y (sails)."""
    a, b, c = [np.array(p, float) for p in pts]
    P = [[(a[0], y1, a[1]), (b[0], y1, b[1]), (c[0], y1, c[1])], [(a[0], y0, a[1]), (c[0], y0, c[1]), (b[0], y0, b[1])]]
    N = [[(0, 1, 0)] * 3, [(0, -1, 0)] * 3]
    for p, q in ((a, b), (b, c), (c, a)):
        d = q - p; nn = np.array([d[1], -d[0]]); nn /= np.linalg.norm(nn)
        quad = [(p[0], y0, p[1]), (q[0], y0, q[1]), (q[0], y1, q[1]), (p[0], y1, p[1])]
        P += [[quad[0], quad[2], quad[1]], [quad[0], quad[3], quad[2]]]; N += [[(nn[0], 0, nn[1])] * 3] * 2
    return np.array(P, float), np.array(N, float)


# ------------------------------------------------------------------------------------------- materials
STORE = dict(sage=(150, 172, 140), sky=(150, 182, 214), terra=(200, 120, 96), coral=(230, 140, 120), lilac=(176, 160, 200),
             navy=(60, 80, 120), forest=(70, 110, 90), pink=(236, 190, 190), charcoal=(80, 84, 90), cherry=(190, 70, 70),
             rose=(206, 128, 140), white=(240, 240, 236))
AQUA = (134, 178, 172)


def materials():
    mat('subfloor', tex=3, col=srgb(128, 128, 131), p=(0.08,))
    mat('floor', tex=1, col=srgb(214, 184, 146), col2=srgb(196, 164, 126), rough=0.38, f0=0.04, glossy=True, p=(0.18, 1.6))
    mat('wall', tex=3, col=srgb(242, 241, 238), p=(0.02,))
    mat('ceiling', col=srgb(246, 246, 244))
    mat('studio', col=srgb(236, 236, 236), rough=0.9)
    mat('cap', col=srgb(238, 238, 237), emis=(0.80, 0.80, 0.80))
    mat('white_cab', col=srgb(240, 240, 238), rough=0.45)
    mat('white_in', col=srgb(234, 234, 231))
    mat('plinth', col=srgb(212, 210, 205))
    wood_mats('oak', srgb(212, 178, 136), seed=3.0)
    wood_mats('birch', srgb(234, 220, 196), seed=8.0)
    mat('disc_oak', tex=3, col=srgb(224, 200, 166), rough=0.4, f0=0.04, p=(0.06,))
    mat('disc_birch', tex=3, col=srgb(240, 232, 216), rough=0.4, f0=0.04, p=(0.05,))
    mat('ring_led', col=(0, 0, 0), emis=(12.0, 10.6, 9.0))
    mat('ring_hot', col=(0, 0, 0), emis=(14.0, 12.4, 10.6))
    mat('ring_off', col=srgb(214, 215, 216), rough=0.5)
    mat('steel', tex=14, col=srgb(200, 202, 204), rough=0.3, metal=1, p=(2,))
    mat('steel_m', col=srgb(196, 198, 200), rough=0.5)
    mat('steel_d', col=srgb(150, 154, 160), rough=0.4)
    mat('felt', tex=3, col=srgb(205, 205, 200), rough=0.95, p=(0.05,))
    mat('brush', col=srgb(180, 182, 184), rough=0.95)
    mat('frost', tex=7, col=srgb(236, 238, 238), col2=srgb(226, 230, 230), rough=0.3, p=(0, 0.02))
    mat('winframe', col=srgb(238, 238, 236), rough=0.4)
    mat('sill', col=srgb(240, 238, 233), rough=0.25, f0=0.04, glossy=True)
    mat('blind', tex=4, col=srgb(240, 240, 238), emis=(0.05, 0.05, 0.05), p=(0.12,))
    mat('backdrop', tex=9, emis=(1.35, 1.35, 1.35), p=(1.0, 0.0))
    mat('aqua', col=srgb(*AQUA), rough=0.6)
    mat('aqua_k', tex=5, col=srgb(*AQUA), p=(0, 0.012))
    mat('aqua_glow', col=(0, 0, 0), emis=(3.0, 5.2, 4.8))
    mat('ctrl_sky', col=srgb(80, 150, 228), rough=0.4, f0=0.04)
    mat('ctrl_coral', col=srgb(240, 105, 85), rough=0.4, f0=0.04)
    mat('button', col=srgb(242, 242, 240), rough=0.3, f0=0.04, glossy=True)
    mat('linen', tex=3, col=srgb(246, 245, 242), rough=0.9, p=(0.04,))
    mat('mattress', tex=5, col=srgb(246, 245, 241), p=(0, 0.02))
    mat('pil_white', tex=3, col=srgb(246, 244, 240), rough=0.9, p=(0.04,))
    mat('pil_grey', tex=3, col=srgb(214, 214, 212), rough=0.9, p=(0.04,))
    mat('boucle', tex=6, col=srgb(214, 212, 208))
    mat('runner', tex=3, col=srgb(214, 214, 210), rough=0.95, p=(0.04,))
    mat('ceramic', col=srgb(243, 241, 236), rough=0.22, f0=0.04, glossy=True)
    mat('terra_pot', col=srgb(196, 124, 90))
    mat('leaf', col=srgb(66, 112, 60)); mat('leaf2', col=srgb(96, 142, 74))
    mat('led', col=(0, 0, 0), emis=(7.5, 6.9, 5.8))
    mat('led_off', col=srgb(232, 230, 226))
    mat('bulb', col=(0, 0, 0), emis=(9.0, 8.0, 6.6))
    mat('panel_on', col=(0, 0, 0), emis=(6.0, 5.8, 5.3))
    mat('paper', tex=7, col=srgb(246, 246, 243), col2=srgb(214, 216, 220), p=(1, 0.012))
    mat('page', col=srgb(248, 248, 246), rough=0.8)
    mat('record', col=srgb(46, 48, 52), rough=0.25, f0=0.04, glossy=True)
    mat('scr_off', col=srgb(118, 124, 126), rough=0.3, f0=0.04, glossy=True)
    for nm, c in (('scr_sky', (176, 208, 230)), ('scr_hill1', (150, 172, 140)), ('scr_hill2', (128, 156, 124)), ('scr_sun', (232, 150, 140)),
                  ('scr_div', (240, 240, 240))):
        lin = np.array(srgb(*c))
        mat(nm, col=(0, 0, 0), emis=tuple(1.7 * lin))
    mat('fig_parent', col=srgb(150, 148, 146), rough=0.48, f0=0.04)
    for nm, c in STORE.items():
        mat('cl_' + nm, tex=5, col=srgb(*c), p=(2, 0.008))      # knit / cotton
        mat('bk_' + nm, col=srgb(*c), rough=0.6)                 # books, boxes, plastic
    mat('shoe_white', col=srgb(244, 244, 240), rough=0.5)
    mat('trim', col=srgb(232, 232, 230), rough=0.5)
    fg.materials(['fig_blue'])


# ------------------------------------------------------------------------------------------- shell and floor
def build_shell():
    r = 'room'
    # studio box around the set (white void for swings and the overhead)
    for b in (box(-2.2, -3.4, -0.32, 6.3, 9.2, -0.30), box(-2.2, -3.4, 8.0, 6.3, 9.2, 8.02), box(-2.22, -3.4, -0.3, -2.2, 9.2, 8.0),
              box(6.3, -3.4, -0.3, 6.32, 9.2, 8.0), box(-2.2, -3.42, -0.3, 6.3, -3.4, 8.0), box(-2.2, 9.2, -0.3, 6.3, 9.22, 8.0)):
        add('studio', b, 'studio')
    # subfloor (main room + alcove + hall), seen only before the planks land
    add(r, box(-0.2, -0.12, -0.20, X1 + 0.2, D + 0.2, -0.012), 'subfloor')
    # walls (to the ceiling line; the ceiling slab and the overhead cap sit above)
    add(r, box(X1, -0.12, -0.2, X1 + 0.2, D + 0.2, H), 'wall')                                   # east
    add(r, box(-0.2, -0.12, -0.2, 0.0, D + 0.2, H), 'wall')                                      # alcove back (west)
    add(r, box(0.0, -0.12, -0.2, X0, AL[2], H), 'wall'); add(r, box(0.0, AL[3], -0.2, X0, D + 0.2, H), 'wall')   # behind the built-ins
    wx0, wx1, wz0, wz1 = WIN
    add(r, box(-0.2, D, -0.2, wx0, D + 0.2, H), 'wall'); add(r, box(wx1, D, -0.2, X1 + 0.2, D + 0.2, H), 'wall')
    add(r, box(wx0, D, -0.2, wx1, D + 0.2, wz0), 'wall'); add(r, box(wx0, D, wz1, wx1, D + 0.2, H), 'wall')
    for b in (box(wx0, D, wz0, wx0 + 0.006, D + 0.2, wz1), box(wx1 - 0.006, D, wz0, wx1, D + 0.2, wz1), box(wx0, D, wz1 - 0.006, wx1, D + 0.2, wz1)):
        add(r, b, 'winframe')
    wood(r, wx0 - 0.03, D - 0.04, wz0 - 0.04, wx1 + 0.03, D + 0.095, wz0 + 0.003, 'oak')          # oak sill
    fy0, fy1 = D + 0.10, D + 0.13
    xm = (wx0 + wx1) / 2
    for b in (box(wx0 + 0.007, fy0, wz0 + 0.004, wx0 + 0.04, fy1, wz1 - 0.04), box(wx1 - 0.04, fy0, wz0 + 0.004, wx1 - 0.007, fy1, wz1 - 0.04),
              box(wx0 + 0.007, fy0, wz1 - 0.04, wx1 - 0.007, fy1, wz1 - 0.007), box(wx0 + 0.04, fy0, wz0 + 0.004, wx1 - 0.04, fy1, wz0 + 0.04),
              box(xm - 0.018, fy0, wz0 + 0.04, xm + 0.018, fy1, wz1 - 0.04)):
        add(r, b, 'winframe')
    add('bd_day', box(-2.1, D + 3.2, -0.3, 6.2, D + 3.25, 7.9), 'backdrop')
    # south wall (y -0.12..0): sidelight, door opening
    dx0, dx1, dh = DOOR
    sx0, sx1, sz0, sz1 = SIDE
    add(r, box(-0.2, -0.12, -0.2, sx0 - 0.03, 0, H), 'wall')
    add(r, box(sx1 + 0.03, -0.12, -0.2, dx0 - 0.02, 0, H), 'wall')
    add(r, box(sx0 - 0.03, -0.12, -0.2, sx1 + 0.03, 0, sz0 - 0.03), 'wall'); add(r, box(sx0 - 0.03, -0.12, sz1 + 0.03, dx0, 0, H), 'wall')
    add(r, box(dx0 - 0.02, -0.12, dh + 0.02, dx1 + 0.02, 0, H), 'wall')
    add(r, box(dx1 + 0.02, -0.12, -0.2, X1 + 0.2, 0, H), 'wall')
    for b in (box(sx0 - 0.03, -0.10, sz0 - 0.03, sx0, -0.02, sz1 + 0.03), box(sx1, -0.10, sz0 - 0.03, sx1 + 0.03, -0.02, sz1 + 0.03),
              box(sx0, -0.10, sz0 - 0.03, sx1, -0.02, sz0), box(sx0, -0.10, sz1, sx1, -0.02, sz1 + 0.03)):
        add(r, b, 'white_cab')
    add('sidelight', box(sx0, -0.065, sz0, sx1, -0.055, sz1), 'frost')
    # door leaf (hinged on the east jamb at (2.35, 0)), with steel levers on both sides of the free edge
    add('door_leaf', box(dx0 + 0.004, -0.04, 0.01, dx1 - 0.004, 0.0, dh - 0.004), 'white_cab')
    for y0, y1, yy in ((0.0, 0.05, 0.05), (-0.09, -0.04, -0.09)):
        add('door_leaf', tube([(dx0 + 0.07, y0 if yy > 0 else y1, 1.02), (dx0 + 0.07, yy, 1.02), (dx0 + 0.19, yy, 1.02)], 0.009, 10), 'steel')
    # the clock: an invisible speck whose transform carries t (the lights read it)
    add('_t', (np.array([[[0, 0, -5.0], [0.001, 0, -5.0], [0, 0.001, -5.0]]]), np.array([[[0, 0, 1.0]] * 3])), 'wall')
    # door lining (white) and architrave strips on the room side
    for b in (box(dx0 - 0.02, -0.12, 0, dx0, 0.012, dh + 0.02), box(dx1, -0.12, 0, dx1 + 0.02, 0.012, dh + 0.02),
              box(dx0 - 0.02, -0.12, dh, dx1 + 0.02, 0.012, dh + 0.02)):
        add(r, b, 'white_cab')
    # baseboards
    for b in (box(X0, D - 0.012, 0, X1, D, 0.07), box(X1 - 0.012, 0, 0, X1, D, 0.07), box(dx1 + 0.02, 0.0, 0, X1, 0.012, 0.07),
              box(0.0, AL[2], 0, 0.012, AL[3], 0.07)):
        add(r, b, 'white_cab')
    # ceiling (hidden for the overhead) and the cutaway cap (shown only for the overhead)
    add('ceiling', box(-0.2, -1.5, H, X1 + 0.2, D + 0.2, H + 0.1), 'ceiling')
    cap = 'over_cap'
    for b in (box(-2.1, -3.3, 2.605, 6.2, -1.30, 2.615), box(-2.1, D, 2.605, 6.2, 9.1, 2.615), box(-2.1, -1.30, 2.605, 0.0, D, 2.615),
              box(X1, -1.30, 2.605, 6.2, D, 2.615), box(0.0, -0.12, 2.605, X0, AL[2], 2.615), box(0.0, AL[3], 2.605, X0, D, 2.615),
              box(HALL[1], -1.30, 2.605, X1, -0.12, 2.615), box(0.0, -0.12, 2.605, X1, 0.0, 2.615)):
        add(cap, b, 'cap')
    # ceiling panel + cove (light fittings, hidden with the ceiling in the overhead)
    add('ceiling_panel', box(2.80, 2.10, H - 0.012, 3.40, 2.70, H), 'trim')
    add('panel_lit', box(2.82, 2.12, H - 0.0135, 3.38, 2.68, H - 0.012), 'panel_on')
    add('cove', box(X1 - 0.08, 0.40, H - 0.08, X1, 3.60, H - 0.06), 'white_cab')
    add('cove_lit', box(X1 - 0.075, 0.42, H - 0.0615, X1 - 0.01, 3.58, H - 0.0605), 'led')
    # hall
    hx0, hx1, hy0, hy1 = HALL
    add('hall', box(hx0 - 0.2, hy0 - 0.2, -0.2, hx1 + 0.2, hy1, -0.012), 'subfloor')
    add('hall', box(hx0, hy0, -0.012, hx1, hy1, 0.0), 'floor')
    add('hall', box(hx0 - 0.2, hy0, -0.2, hx0, hy1, H), 'wall')
    add('hall', box(hx1, hy0, -0.2, hx1 + 0.2, hy1, H), 'wall')
    add('hall', box(hx0 - 0.2, hy0 - 0.2, -0.2, hx1 + 0.2, hy0, H), 'wall')
    for b in (box(hx0, hy0, 0, hx1, hy0 + 0.012, 0.07), box(hx0, hy0, 0, hx0 + 0.012, hy1, 0.07), box(hx1 - 0.012, hy0, 0, hx1, hy1, 0.07)):
        add('hall', b, 'white_cab')
    add('hall', box(0.20, -0.75, 0.0005, 2.80, -0.15, 0.005), 'runner')
    wood('hall', 0.0, -1.20, 0.74, 0.26, -0.80, 0.78, 'oak')
    for y in (-1.17, -0.83):
        for x in (0.03, 0.23):
            add('hall', box(x - 0.015, y - 0.015, 0, x + 0.015, y + 0.015, 0.74), 'oak_z')
    rng = np.random.default_rng(3)
    plant('hall', 0.13, -1.00, 0.78, 0.055, 0.10, rng, 9, pot='ceramic')
    # abstract print on the west end wall (sage, sky and coral circles and bands)
    for b in (box(0.0, -0.95, 1.15, 0.02, -0.45, 1.75),):
        add('hall', b, 'oak_z')
    add('hall', box(0.02, -0.93, 1.17, 0.025, -0.47, 1.73), 'page')
    add('hall', box(0.025, -0.92, 1.22, 0.028, -0.48, 1.32), 'bk_sky')
    add('hall', xform(lathe(rprof(0.10, 0, 0.003, 0.001, 2), 28, (0, 0)), T(0.025, -0.78, 1.52) @ R('y', math.pi / 2)), 'bk_coral')
    add('hall', xform(lathe(rprof(0.07, 0, 0.003, 0.001, 2), 28, (0, 0)), T(0.026, -0.60, 1.42) @ R('y', math.pi / 2)), 'bk_sage')
    add('hall', box(0.025, -0.70, 1.60, 0.028, -0.50, 1.66), 'bk_sage')


def build_floor():
    """Oak planks in 0.18 m north-south strips; strips that cross the turntable band are split, their ends following
    the circle r = R_BAND around C. Piece names plank_<k> (south part or whole strip) and plank_<k>n (north part)."""
    xs = np.arange(0.0, X1 + 1e-6, 0.18)
    xs = np.append(xs[xs < X1 - 0.02], X1)
    for k in range(len(xs) - 1):
        a, b = xs[k], xs[k + 1]
        y0, y1 = (AL[2], AL[3]) if b <= X0 + 1e-6 else ((0.0, D) if a >= X0 - 1e-6 else (AL[2], D))
        if a < X0 < b:
            y0 = AL[2]
        sx = np.linspace(a, b, 6)
        dx = sx - C[0]
        h = np.sqrt(np.maximum(0.0, R_BAND ** 2 - dx ** 2))
        if np.all(np.abs(dx) >= R_BAND):
            add(f'plank_{k}', slab(sx, np.full(6, y0), np.full(6, y1), -0.012, 0.0), 'floor')
            continue
        lo, hi = C[1] - h, C[1] + h
        add(f'plank_{k}', slab(sx, np.full(6, y0), np.minimum(lo, y1), -0.012, 0.0), 'floor')
        add(f'plank_{k}n', slab(sx, np.maximum(hi, y0), np.full(6, y1), -0.012, 0.0), 'floor')


def build_turntable_base():
    for k in range(8):
        tadd('tt_disc', wedge(R_DISC, k * math.pi / 4, (k + 1) * math.pi / 4, -0.012, 0.0), 'disc_oak' if k % 2 == 0 else 'disc_birch')
    add('ring_led', annulus(R_DISC + 0.001, R_BAND - 0.001, -0.0125, -0.0005), 'ring_led')
    add('ring_hot', annulus(R_DISC + 0.001, R_BAND - 0.001, -0.0125, -0.0005), 'ring_hot')
    add('ring_off', annulus(R_DISC + 0.001, R_BAND - 0.001, -0.0125, -0.0005), 'ring_off')


def book_row(inst, u_face, v0, v1, z, mats_, rng, gap=0.30, files=0, add_fn=tadd, sign=1):
    """Books standing on a shelf, spines facing the room along +u (sign=1, study) or -u (sign=-1, den).
    The colours run as a gradient through mats_. Returns nothing; adds to inst."""
    v = v0
    n_est = int((v1 - v0) / 0.03)
    k = 0
    while v < v1 - 0.03:
        th = rng.uniform(0.022, 0.036)
        h = min(gap - 0.03, rng.uniform(0.19, 0.25))
        d = rng.uniform(0.16, 0.20)
        m = mats_[min(len(mats_) - 1, int(len(mats_) * k / max(1, n_est)))]
        uf = u_face
        u0, u1 = (uf - d, uf) if sign > 0 else (uf, uf + d)
        add_fn(inst, lbox(u0 if sign > 0 else -u1, v, z, u1 if sign > 0 else -u0, v + th, z + h) if False else
               lbox(min(u0, u1) * 1.0, v, z, max(u0, u1), v + th, z + h), m)
        v += th + 0.003
        k += 1


def build_turntable():
    rng = np.random.default_rng(11)
    # ---- partition (the wall): white, oak top cap, oak slats on the study face
    tadd('tt_core', lbox(-0.06, -1.04, 0.0, 0.06, 1.04, 2.18), 'white_cab')
    lwood('tt_core', -0.06, -1.04, 2.18, 0.06, 1.04, 2.20)
    n = 18
    pitch = (2.0 - 0.08) / (n - 1)
    for i in range(n):
        v = -1.0 + i * pitch
        lwood('tt_core', 0.060, v, 0.74, 0.075, v + 0.08, 2.18, 'oak')
    # ---- study face (u > 0)
    lwood('st_desk', 0.06, -0.75, 0.71, 0.68, 0.75, 0.74)
    for v in (-0.55, 0.55):
        tadd('st_desk', lbox(0.075, v - 0.01, 0.62, 0.40, v + 0.01, 0.709), 'steel_m')
    # stationery drawer (rides the desk underside, slides +u)
    tadd('st_drawer', lbox(0.10, -0.70, 0.665, 0.64, -0.30, 0.672), 'white_in')
    for b in (lbox(0.10, -0.70, 0.672, 0.64, -0.69, 0.705), lbox(0.10, -0.31, 0.672, 0.64, -0.30, 0.705), lbox(0.10, -0.70, 0.672, 0.11, -0.30, 0.705)):
        tadd('st_drawer', b, 'white_in')
    lwood('st_drawer', 0.64, -0.705, 0.662, 0.66, -0.295, 0.706)
    tadd('st_drawer', lbox(0.66, -0.53, 0.676, 0.668, -0.47, 0.684), 'steel')
    for k, (m, v) in enumerate((('bk_sky', -0.62), ('bk_coral', -0.585), ('bk_sage', -0.55))):
        tadd('st_pens', xform(tube([(0, 0, 0), (0.26, 0, 0)], 0.006, 8), T(*L(0.25, v), 0.680) @ T(0, 0, 0)), m)
    tadd('st_pens', lbox(0.30, -0.50, 0.672, 0.38, -0.42, 0.690), 'bk_pink')
    tadd('st_pens', lbox(0.42, -0.50, 0.672, 0.50, -0.42, 0.692), 'bk_lilac')
    # shelves x3 and their books
    tops = (1.225, 1.565, 1.905)
    for k, z in enumerate(tops):
        lwood(f'st_shelf{k + 1}', 0.075, -0.95, z - 0.025, 0.31, 0.95, z)
    grads = {1: ['bk_coral', 'bk_coral', 'bk_pink', 'bk_terra', 'bk_terra'],
             2: ['bk_sky', 'bk_sky', 'bk_white', 'bk_navy', 'bk_navy'],
             3: ['bk_sage', 'bk_sage', 'bk_white', 'bk_lilac', 'bk_lilac']}
    for k, z in enumerate(tops):
        s = k + 1
        v0, v1 = (-0.92, 0.62) if s != 3 else (-0.40, 0.92)
        if s == 1:
            v0, v1 = (-0.30, 0.92)
        book_row(f'st_books{s}', 0.30, v0, v1, z, grads[s], rng, gap=0.34)
    # magazine files on shelf 3 (v -0.92..-0.55)
    for i, m in enumerate(('bk_sage', 'bk_white', 'bk_lilac')):
        v = -0.92 + i * 0.115
        tadd('st_books3', lbox(0.08, v, 1.905, 0.30, v + 0.10, 2.15), m)
    # shelf 1 west end: two plain boxes; shelf 2 east end: a small plant
    tadd('st_books1', rbox((L(0.19, -0.75)[0], L(0.19, -0.75)[1], 1.225 + 0.07), (0.20, 0.28, 0.14), 0.01, 3), 'bk_white')
    tadd('st_books1', rbox((L(0.19, -0.48)[0], L(0.19, -0.48)[1], 1.225 + 0.06), (0.20, 0.20, 0.12), 0.01, 3), 'bk_sky')
    rng2 = np.random.default_rng(5)
    plant('st_books2', *L(0.19, 0.80), 1.565, 0.05, 0.08, rng2, 8, pot='ceramic')
    TT.add('st_books2')
    # pinboard with colour cards
    tadd('st_pinboard', lbox(0.075, -0.70, 0.82, 0.085, -0.10, 1.15), 'felt')
    for k, (m, v, z, w, h) in enumerate((('bk_sky', -0.66, 0.95, 0.12, 0.09), ('bk_pink', -0.50, 1.02, 0.10, 0.10), ('bk_sage', -0.36, 0.88, 0.14, 0.08),
                                         ('page', -0.22, 0.98, 0.09, 0.12))):
        tadd('st_cards' if k < 2 else 'st_cards2', lbox(0.085, v, z, 0.088, v + w, z + h), m)
    # desk lamp (white base, oak arm, white head) at u 0.25, v -0.55
    lu, lv = 0.25, -0.55
    x, y = L(lu, lv)
    tadd('st_lamp', lathe(rprof(0.055, 0.74, 0.755, 0.005, 3), 24, (x, y)), 'white_cab')
    tadd('st_lamp', tube([(x, y, 0.75), (x + 0.02, y, 1.08), (x + 0.16, y + 0.03, 1.14)], 0.008, 8), 'oak_z')
    TT.add('st_lamp')
    tadd('st_lamp', lathe([(0.012, 1.18), (0.030, 1.17), (0.055, 1.12), (0.060, 1.10)], 24, (x + 0.18, y + 0.03)), 'white_cab')
    tadd('st_lamp_on', ellipsoid((x + 0.18, y + 0.03, 1.115), (0.018, 0.018, 0.016), 8), 'bulb')
    LAMP_HEAD[:] = [x + 0.18, y + 0.03, 1.105]
    plant('st_plant', *L(0.16, 0.62), 0.74, 0.045, 0.075, rng2, 8, pot='ceramic')
    TT.add('st_plant')
    # pen pot
    px, py = L(0.18, 0.40)
    tadd('st_penpot', lathe([(0, 0.74), (0.032, 0.74), (0.034, 0.84), (0.030, 0.84), (0.028, 0.75), (0, 0.75)], 20, (px, py)), 'ceramic')
    for k, (m, dx, dy) in enumerate((('bk_sky', 0.01, 0.0), ('bk_coral', -0.01, 0.01), ('bk_sage', 0.0, -0.012))):
        tadd('st_penpot', tube([(px + dx, py + dy, 0.75), (px + dx * 2, py + dy * 2, 0.90)], 0.004, 6), m)
    # homework book: left half (static) and right half (flaps on the spine at v = 0); built open, pages up
    bu0, bu1 = 0.36, 0.60
    tadd('hw_bk_a', lbox(bu0, -0.17, 0.740, bu1, 0.0, 0.743), 'bk_coral')
    tadd('hw_bk_a', lbox(bu0 + 0.005, -0.165, 0.743, bu1 - 0.005, -0.002, 0.752), 'paper')
    tadd('hw_bk_b', lbox(bu0, 0.0, 0.740, bu1, 0.17, 0.743), 'bk_coral')
    tadd('hw_bk_b', lbox(bu0 + 0.005, 0.002, 0.743, bu1 - 0.005, 0.165, 0.752), 'paper')
    # study button
    for nm, u, v in (('st_btn', 0.62, 0.30), ('dn_btn', -0.62, -0.30)):
        bx, by = L(u, v)
        tadd(nm, lathe(rprof(0.052, 0.740, 0.758, 0.004, 3), 28, (bx, by)), 'button')
        tadd(nm + '_cap', lathe(rprof(0.038, 0.756, 0.767, 0.003, 3), 24, (bx, by)), 'aqua')
        tadd(nm + '_glow', lathe(rprof(0.038, 0.752, 0.762, 0.003, 3), 24, (bx, by)), 'aqua_glow')
    # ---- den face (u < 0)
    lwood('dn_desk', -0.68, -0.75, 0.71, -0.06, 0.75, 0.74)
    for v in (-0.55, 0.55):
        tadd('dn_desk', lbox(-0.40, v - 0.01, 0.71 - 0.09, -0.075, v + 0.01, 0.709), 'steel_m')
    # controller drawer (u -0.66..-0.10, v 0.20..0.60, z 0.62..0.70), slides -u
    tadd('dn_drawer', lbox(-0.64, 0.21, 0.622, -0.10, 0.59, 0.628), 'white_in')
    for b in (lbox(-0.64, 0.20, 0.628, -0.10, 0.21, 0.695), lbox(-0.64, 0.59, 0.628, -0.10, 0.60, 0.695), lbox(-0.11, 0.21, 0.628, -0.10, 0.59, 0.695)):
        tadd('dn_drawer', b, 'white_in')
    lwood('dn_drawer', -0.66, 0.195, 0.616, -0.64, 0.605, 0.704)
    tadd('dn_drawer', rbox((L(-0.668, 0.40)[0], L(-0.668, 0.40)[1], 0.672), (0.012, 0.07, 0.014), 0.005, 3), 'aqua')
    tadd('dn_panel', lbox(-0.068, -0.65, 0.92, -0.0605, 0.65, 1.72), 'aqua')
    # screen: white bezel body + face states
    tadd('dn_screen', lbox(-0.100, -0.55, 1.02, -0.0705, 0.55, 1.64), 'white_cab')
    tadd('dn_screen', lbox(-0.090, -0.06, 0.90, -0.075, 0.06, 1.02), 'white_cab')
    tadd('dn_screen_off', lbox(-0.103, -0.53, 1.04, -0.1005, 0.53, 1.62), 'scr_off')
    screen_pic('dn_screen_pic', -0.53, 0.53)
    screen_pic('dn_screen_split', -0.53, -0.01)
    screen_pic('dn_screen_split', 0.01, 0.53)
    tadd('dn_screen_split', lbox(-0.1032, -0.01, 1.04, -0.1005, 0.01, 1.62), 'scr_div')
    # pegboards x2 with hooks
    for sg in (-1, 1):
        v0, v1 = sorted((sg * 0.67, sg * 0.95))
        tadd('dn_peg', lbox(-0.072, v0, 0.80, -0.0605, v1, 1.72), 'white_cab')
        for k in range(4):
            vv = (v0 + v1) / 2 + (-0.06 if k % 2 else 0.06)
            zz = 0.95 + 0.20 * k
            x, y = L(-0.072, vv)
            tadd('dn_hooks', tube([(x, y, zz), (x - 0.05, y, zz), (x - 0.055, y, zz + 0.02)], 0.003, 6), 'steel_m')
    # cubby block: 2 rows x 6 columns (u -0.30..-0.06, v -0.95..0.95, z 1.76..2.18)
    cz = (1.76, 1.965, 2.18)
    for z0, z1 in ((1.76, 1.778), (1.956, 1.974), (2.171, 2.189)):
        lwood('dn_cubby', -0.30, -0.95, z0, -0.0755, 0.95, z1)
    for i in range(7):
        v = -0.95 + i * (1.90 / 6)
        va, vb = (v, v + 0.018) if i == 0 else ((v - 0.018, v) if i == 6 else (v - 0.009, v + 0.009))
        for z0, z1 in ((1.778, 1.956), (1.974, 2.171)):
            lwood('dn_cubby', -0.30, va, z0, -0.0755, vb, z1)
    tadd('dn_cubby', lbox(-0.075, -0.95, 1.76, -0.0605, 0.95, 2.189), 'white_in')
    tadd('dn_led6', lbox(-0.29, -0.93, 1.7545, -0.27, 0.93, 1.7595), 'led')
    tadd('dn_led7', lbox(-0.29, -0.93, 1.956, -0.27, 0.93, 1.9605), 'led')
    # game cases in the lower row (blank, six colours)
    cols = ['bk_sage', 'bk_sky', 'bk_coral', 'bk_lilac', 'bk_navy', 'bk_terra', 'bk_white', 'bk_pink']
    for c in range(6):
        v0 = -0.95 + c * (1.90 / 6) + 0.02
        v = v0
        k = 0
        while v < v0 + 1.90 / 6 - 0.07:
            th = 0.016
            tadd('dn_cases', lbox(-0.27, v, 1.787, -0.10, v + th, 1.787 + 0.165), cols[(c * 2 + k) % len(cols)])
            v += th + 0.004
            k += 1
            if k == 6:
                v += 0.03
    # figurines (12, original, eyeless): built in the upper cubbies, two per cubby
    designs = ['snail', 'whale', 'cat', 'robot', 'boat', 'balloon']
    fcol = ['bk_sage', 'bk_sky', 'bk_coral', 'bk_lilac', 'bk_white', 'bk_rose']
    for i in range(12):
        c = i // 2
        vc = -0.95 + (c + 0.5) * (1.90 / 6) + (-0.065 if i % 2 == 0 else 0.065)
        figurine(f'dn_fig_{i + 1:02d}', designs[(c + (i % 2) * 3) % 6], *L(-0.19, vc), 1.974, fcol[(c * 2 + i % 2 * 3 + 1) % 6])
    # record crate on the desk (u -0.57..-0.23, v -0.75..-0.45), 14 abstract sleeves
    for b in (lbox(-0.57, -0.75, 0.74, -0.23, -0.735, 1.00), lbox(-0.57, -0.465, 0.74, -0.23, -0.45, 1.00),
              lbox(-0.57, -0.735, 0.74, -0.555, -0.465, 1.00), lbox(-0.245, -0.735, 0.74, -0.23, -0.465, 1.00),
              lbox(-0.555, -0.735, 0.74, -0.245, -0.465, 0.752)):
        tadd('dn_crate', b, 'oak_z')
    sl = ['bk_coral', 'bk_sky', 'bk_sage', 'bk_lilac', 'bk_navy', 'bk_pink', 'bk_terra']
    for k in range(14):
        u = -0.545 + k * 0.021
        tilt = 0.10 * math.sin(k * 1.7)
        tadd('dn_crate', xform(box(-0.004, -0.13, 0.0, 0.004, 0.13, 0.26), T(*L(u, -0.60), 0.755) @ R('y', tilt)), sl[k % 7])
        if k % 3 == 0:
            tadd('dn_crate', xform(lathe(rprof(0.05, 0, 0.002, 0.0008, 2), 20, (0, 0)), T(*L(u - 0.0045, -0.60), 0.88) @ R('y', -math.pi / 2 + tilt)),
                 sl[(k + 3) % 7])
    # record player (u -0.40, v 0.48): white box, oak lid (hinged at the -u... far edge u -0.22), platter, record, arm
    pu, pv = -0.40, 0.48
    tadd('dn_player', lbox(pu - 0.18, pv - 0.15, 0.74, pu + 0.18, pv + 0.15, 0.84), 'white_cab')
    x, y = L(pu - 0.03, pv)
    tadd('dn_player', lathe(rprof(0.125, 0.84, 0.848, 0.003, 2), 32, (x, y)), 'steel_m')
    tadd('dn_record', lathe(rprof(0.120, 0.848, 0.851, 0.001, 2), 36, (x, y)), 'record')
    tadd('dn_record', lathe(rprof(0.045, 0.851, 0.852, 0.0005, 2), 24, (x, y)), 'bk_coral')
    tadd('dn_record', box(x + 0.02, y - 0.004, 0.8515, x + 0.04, y + 0.004, 0.8522), 'bk_white')
    PLATTER[:] = [x, y]
    ax, ay = L(pu + 0.13, pv + 0.11)
    tadd('dn_arm', tube([(ax, ay, 0.85), (ax, ay, 0.87), (ax - 0.05, ay - 0.16, 0.87)], 0.004, 6), 'steel')
    ARM_PIV[:] = [ax, ay]
    tadd('dn_lid', lbox(pu - 0.18, pv - 0.15, 0.95, pu + 0.18, pv + 0.15, 0.962), 'oak_x')
    for b in (lbox(pu - 0.18, pv - 0.15, 0.85, pu + 0.18, pv - 0.145, 0.95), lbox(pu - 0.18, pv + 0.145, 0.85, pu + 0.18, pv + 0.15, 0.95),
              lbox(pu - 0.18, pv - 0.145, 0.85, pu - 0.175, pv + 0.145, 0.95), lbox(pu + 0.175, pv - 0.145, 0.85, pu + 0.18, pv + 0.145, 0.95)):
        tadd('dn_lid', b, 'oak_z')
    LID_HINGE[:] = [*L(pu + 0.18, 0.0), 0.85]
    # headphone stand + headphones (rose)
    sx_, sy_ = L(-0.32, -0.38)
    tadd('dn_stand', lathe(rprof(0.05, 0.74, 0.752, 0.004, 3), 24, (sx_, sy_)), 'oak_z')
    tadd('dn_stand', tube([(sx_, sy_, 0.75), (sx_, sy_, 0.92)], 0.008, 8), 'oak_z')
    tadd('dn_stand', tube([(sx_, sy_ - 0.05, 0.92), (sx_, sy_ + 0.05, 0.92)], 0.008, 8), 'oak_z')
    headphones('dn_phones', sx_, sy_, 0.92)
    # pegboard items, cubby-top plants
    x, y = L(-0.10, -0.81)
    tadd('dn_peg_coil', xform(lathe(rprof(0.055, -0.012, 0.012, 0.010, 3), 28, (0, 0)), T(x, y, 1.22) @ R('y', math.pi / 2)), 'bk_charcoal')
    tadd('dn_peg_tray', lbox(-0.13, 0.70, 1.33, -0.075, 0.92, 1.38), 'white_cab')
    for k, m in enumerate(('bk_sky', 'bk_coral', 'bk_sage', 'bk_lilac', 'bk_rose')):
        tadd('dn_peg_pens', lbox(-0.12, 0.72 + k * 0.04, 1.38, -0.09, 0.735 + k * 0.04, 1.47), m)
    rng3 = np.random.default_rng(21)
    plant('dn_peg_plant', *L(-0.12, 0.80), 1.53, 0.04, 0.06, rng3, 7, pot='ceramic')
    TT.add('dn_peg_plant')
    plant('dn_trail', *L(-0.18, -0.70), 2.189, 0.05, 0.07, rng3, 10, pot='ceramic')
    TT.add('dn_trail')
    for k in range(4):                                   # trailing strands: small leaves along drooping curves
        x0, y0 = L(-0.24, -0.76 + 0.04 * k)
        n_leaf = 7 + k
        for j in range(n_leaf):
            s = j / (n_leaf - 1)
            p = (x0 - 0.07 * math.sin(s * 1.6), y0 + 0.02 * math.sin(s * 5 + k), 2.25 - (0.05 + 0.13 * k) * s ** 1.3 - 0.06 * s)
            a = rng3.uniform(0, 6.28)
            tadd('dn_trail', xform(ellipsoid((0, 0, 0), (0.016, 0.011, 0.004), 6), T(*p) @ R('z', a) @ R('x', 0.9)), 'leaf2' if (j + k) % 2 else 'leaf')


LAMP_HEAD, PLATTER, ARM_PIV, LID_HINGE = [], [], [], []


def screen_pic(inst, v0, v1):
    """An original picture: sky field, two sage hill bands and a rose sun (separate emissive shapes, no text)."""
    z0, z1 = 1.04, 1.62
    u = -0.1015
    tadd(inst, lbox(u, v0, z0, -0.1005, v1, z1), 'scr_sky')
    w = v1 - v0
    vs = np.linspace(v0, v1, 9)
    for name, base, amp, ph, du in (('scr_hill1', 0.30, 0.10, 0.4, 0.0005), ('scr_hill2', 0.17, 0.08, 2.2, 0.0010)):
        top = z0 + base + amp * np.sin(np.linspace(0, math.pi, 9) * 1.4 + ph)
        P, N = [], []
        for i in range(8):
            a, b = vs[i], vs[i + 1]
            q = [(C[0] + u - du, C[1] + a, z0), (C[0] + u - du, C[1] + b, z0), (C[0] + u - du, C[1] + b, top[i + 1]), (C[0] + u - du, C[1] + a, top[i])]
            P += [[q[0], q[2], q[1]], [q[0], q[3], q[2]]]; N += [[(-1, 0, 0)] * 3] * 2
        tadd(inst, (np.array(P), np.array(N)), name)
    sx, sy = L(u - 0.0015, v0 + 0.70 * w)
    tadd(inst, xform(lathe(rprof(0.075 * w / 1.06 + 0.02, 0, 0.001, 0.0004, 2), 28, (0, 0)), T(sx, sy, z0 + 0.43) @ R('y', -math.pi / 2)), 'scr_sun')


def headphones(inst, x, y, z):
    """Rose over-ear headphones hanging on a stand top at (x, y, z): band across y, cups at y +-0.085."""
    band = [(x, y + 0.085 * math.cos(a), z + 0.012 + 0.085 * math.sin(a) * 0.0 + 0.02 * math.sin(a)) for a in np.linspace(0, math.pi, 9)]
    pts = [(x, y + 0.09 * math.cos(a), z - 0.06 + 0.09 * math.sin(a)) for a in np.linspace(0.05, math.pi - 0.05, 11)]
    tadd(inst, tube(pts, 0.0125, 8), 'bk_rose')
    for sg in (-1, 1):
        c = (x, y + sg * 0.09, z - 0.10)
        tadd(inst, xform(lathe(rprof(0.05, -0.02, 0.02, 0.012, 3), 24, (0, 0)), T(*c) @ R('x', math.pi / 2)), 'bk_rose')
    PHONES_C[:] = [x, y, z - 0.06]


PHONES_C = []


def figurine(inst, kind, x, y, z, m):
    """Small original eyeless figurines (about 0.08-0.12 m), facing -x (out of the den cubbies at a = 0)."""
    TT.add(inst)
    if kind == 'snail':
        add(inst, rbox((x, y, z + 0.012), (0.03, 0.10, 0.024), 0.011, 3), m)
        add(inst, ellipsoid((x, y + 0.012, z + 0.050), (0.022, 0.034, 0.034), 12), m)
        add(inst, tube([(x, y - 0.045, z + 0.02), (x, y - 0.05, z + 0.05)], 0.004, 6), m)
    elif kind == 'whale':
        add(inst, ellipsoid((x, y, z + 0.035), (0.030, 0.055, 0.034), 12), m)
        add(inst, xform(ellipsoid((0, 0, 0), (0.008, 0.022, 0.010), 8), T(x, y + 0.062, z + 0.045) @ R('x', 0.6) @ R('y', 0.5)), m)
        add(inst, xform(ellipsoid((0, 0, 0), (0.008, 0.022, 0.010), 8), T(x, y + 0.062, z + 0.045) @ R('x', 0.6) @ R('y', -0.5)), m)
    elif kind == 'cat':
        add(inst, rbox((x, y, z + 0.030), (0.045, 0.075, 0.060), 0.020, 5), m)
        for sg in (-1, 1):
            add(inst, tube([(x - 0.004, y - 0.025 + sg * 0.012, z + 0.058), (x - 0.004, y - 0.025 + sg * 0.016, z + 0.078)], [0.010, 0.002], 6), m)
        add(inst, tube([(x, y + 0.035, z + 0.008), (x - 0.02, y + 0.03, z + 0.006), (x - 0.03, y, z + 0.006)], 0.006, 6), m)
    elif kind == 'robot':
        add(inst, rbox((x, y, z + 0.020), (0.040, 0.050, 0.040), 0.006, 3), m)
        add(inst, rbox((x, y, z + 0.060), (0.046, 0.050, 0.040), 0.006, 3), m)
        add(inst, tube([(x, y, z + 0.08), (x, y, z + 0.10)], 0.002, 6), 'steel_m')
        add(inst, ellipsoid((x, y, z + 0.103), (0.008, 0.008, 0.008), 8), 'bk_coral' if m != 'bk_coral' else 'bk_sky')
    elif kind == 'boat':
        add(inst, rbox((x, y, z + 0.012), (0.030, 0.090, 0.024), 0.010, 3), m)
        add(inst, tube([(x, y, z + 0.02), (x, y, z + 0.115)], 0.002, 6), 'oak_z')
        add(inst, xform(tri_prism([(0, 0.03), (0, 0.112), (0.0, 0.03)], -0.001, 0.001), np.eye(4)), 'page') if False else None
        P, N = tri_prism([(-0.040, 0.030), (0.0, 0.110), (0.0, 0.030)], -0.0015, 0.0015)
        add(inst, xform((P, N), T(x, y, z) @ R('z', math.pi / 2)), 'page')
    elif kind == 'balloon':
        add(inst, ellipsoid((x, y, z + 0.075), (0.032, 0.032, 0.036), 12), m)
        add(inst, rbox((x, y, z + 0.010), (0.022, 0.022, 0.020), 0.004, 3), 'oak_z')
        for sg in (-1, 1):
            add(inst, tube([(x, y + sg * 0.009, z + 0.02), (x, y + sg * 0.024, z + 0.05)], 0.0012, 4), 'steel_m')


# ------------------------------------------------------------------------------------------- built-ins (fronts at x 1.21)
def carcass(inst, x0, x1, y0, y1, h, notch_side=None):
    """White unit open to the east, with an oak top cap; plinth notched 5 cm on the disc side."""
    t = 0.018
    py0, py1 = y0, y1
    if notch_side == 'n':
        py1 = y1 - 0.05
    if notch_side == 's':
        py0 = y0 + 0.05
    add(inst, box(x0 + 0.02, py0, 0.0, x1 - 0.03, py1, 0.07), 'plinth')
    add(inst, box(x0, y0, 0.07, x1, y0 + t, h - 0.02), 'white_cab'); add(inst, box(x0, y1 - t, 0.07, x1, y1, h - 0.02), 'white_cab')
    if notch_side == 'n':
        add(inst, box(x0, y1 - t, 0.0, x1 - 0.03, y1 - t + 0.001, 0.0), 'white_cab')
    add(inst, box(x0, y0 + t, 0.07, x0 + t, y1 - t, h - 0.02), 'white_in')
    add(inst, box(x0 + t, y0 + t, 0.07, x1, y1 - t, 0.088), 'white_in')
    wood(inst, x0, y0, h - 0.02, x1, y1, h, 'oak')


def build_builtins(rng):
    x0, x1 = X0, 1.21
    # ---- south unit (y 0..0.78)
    carcass('south_unit', x0, x1, 0.0, 0.78, 2.20, 'n')
    t = 0.018
    for z in (0.90, 1.00, 1.575):
        add('south_unit', box(x0 + t, t, z - 0.009, x1, 0.78 - t, z + 0.009), 'white_in')
    add('south_unit', box(x0 + t, t, 2.162, x1, 0.78 - t, 2.18), 'white_in')
    for k in (1, 2):
        y = k * 0.78 / 3
        for z0, z1 in ((1.009, 1.566), (1.584, 2.162)):
            add('south_unit', box(x0 + t, y - 0.009, z0, x1, y + 0.009, z1), 'white_in')
    add('south_unit', box(x1 - 0.002, t, 0.909, x1, 0.78 - t, 0.991), 'white_cab')
    # cubby contents: 4 lidded boxes, coral ball, navy blanket
    cells = [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1)]
    for k, (cy, cr) in enumerate(cells):
        yc = (cy + 0.5) * 0.78 / 3
        zb = 1.009 if cr == 0 else 1.584
        if k < 4:
            m = ['bk_sage', 'bk_sky', 'bk_terra', 'bk_lilac'][k]
            add(f'su_box_{k + 1}', rbox((1.00, yc, zb + 0.15), (0.36, 0.215, 0.30), 0.02, 3), 'cl_' + m[3:])
            add(f'su_box_{k + 1}', rbox((1.00, yc, zb + 0.305), (0.37, 0.222, 0.02), 0.008, 3), 'cl_' + m[3:])
            add(f'su_box_{k + 1}', box(1.185, yc - 0.03, zb + 0.20, 1.19, yc + 0.03, zb + 0.22), 'oak_y')
    add('su_ball', ellipsoid((1.02, (1 + 0.5) * 0.78 / 3, 1.584 + 0.10), (0.10, 0.10, 0.10), 16), 'bk_coral')
    stack('su_blanket', 0.98, (2 + 0.5) * 0.78 / 3, 1.584, (0.36, 0.21, 0.07), ['cl_navy', 'cl_navy', 'cl_sky'], 3, rng)
    # laundry pull-out (front y 0.05..0.73, z 0.08..0.90), slides 0.45 east
    add('su_laundry', box(x1 - 0.02, 0.05, 0.10, x1, 0.73, 0.88), 'white_cab')
    wood('su_laundry', x1, 0.33, 0.80, x1 + 0.018, 0.45, 0.825, 'oak')
    add('su_laundry', box(0.72, 0.07, 0.10, x1 - 0.02, 0.71, 0.115), 'white_in')
    for b in (box(0.72, 0.07, 0.115, 0.735, 0.71, 0.40), box(0.735, 0.07, 0.115, x1 - 0.02, 0.085, 0.30), box(0.735, 0.695, 0.115, x1 - 0.02, 0.71, 0.30)):
        add('su_laundry', b, 'white_in')
    add('su_hamper', rbox((0.97, 0.39, 0.40), (0.40, 0.52, 0.56), 0.06, 5), 'cl_pink')
    add('su_hoodie', rbox((0.97, 0.36, 0.71), (0.34, 0.42, 0.08), 0.035, 5), 'cl_sage')
    # ---- wardrobe (y 3.02..3.80)
    carcass('wardrobe', x0, x1, 3.02, 3.80, 2.20, 's')
    add('wardrobe', box(x0 + t, 3.405, 0.088, x1 - 0.002, 3.415, 2.18), 'white_in')
    add('wardrobe', box(x0 + t, 3.02 + t, 2.162, x1, 3.80 - t, 2.18), 'white_in')
    for z in (0.50, 0.95, 1.40):
        add('wardrobe', box(x0 + t, 3.415, z - 0.009, x1 - 0.002, 3.80 - t, z + 0.009), 'white_in')
    # pull-out rail (south half) + 6 garments, slides 0.35 east
    add('wr_rail', box(0.66, 3.20, 1.80, 1.19, 3.24, 1.82), 'steel_m')
    add('wr_rail', box(0.66, 3.03, 1.82, 1.19, 3.41, 1.84), 'white_in')
    gm = ['cl_white', 'cl_forest', 'cl_navy', 'cl_sky', 'cl_coral', 'cl_sage']
    for k, m in enumerate(gm):
        garment('wr_garments', 0.73 + k * 0.085, 3.22, 1.80, rng.uniform(0.62, 0.80), 0.34, m, along='x')
    # sweater stacks + shoe boxes (north half)
    for k, (z, ms) in enumerate(((0.509, ['cl_lilac', 'cl_lilac', 'cl_white']), (0.959, ['cl_terra', 'cl_terra', 'cl_sky']),
                                 (1.409, ['cl_charcoal', 'cl_charcoal', 'cl_white']))):
        stack(f'wr_sweaters{k}', 0.95, 3.61, z, (0.36, 0.30, 0.06), ms, 4, rng)
    add('wr_shoes', rbox((0.92, 3.52, 0.088 + 0.07), (0.32, 0.16, 0.14), 0.006, 3), 'bk_cherry')
    add('wr_shoes', rbox((0.92, 3.70, 0.088 + 0.07), (0.32, 0.16, 0.14), 0.006, 3), 'bk_sky')
    add('wr_shoes', rbox((0.92, 3.61, 0.088 + 0.21), (0.32, 0.30, 0.14), 0.006, 3), 'bk_white')
    # doors (0.39 wide, hinged at y 3.03 (south) and 3.79 (north), opening east)
    add('wr_door_s', box(x1, 3.03, 0.075, x1 + 0.02, 3.41, 2.17), 'white_cab')
    wood('wr_door_s', x1 + 0.02, 3.36, 0.95, x1 + 0.035, 3.39, 1.35, 'oak')
    add('wr_door_n', box(x1, 3.414, 0.075, x1 + 0.02, 3.79, 2.17), 'white_cab')
    wood('wr_door_n', x1 + 0.02, 3.434, 0.95, x1 + 0.035, 3.464, 1.35, 'oak')
    # brush strips (grey felt) on the built-ins' inner sides, above the band
    add('south_unit', box(1.09, 0.78, 0.01, x1, 0.82, 2.20), 'brush')
    add('wardrobe', box(1.09, 2.98, 0.01, x1, 3.02, 2.20), 'brush')


# ------------------------------------------------------------------------------------------- the bed side, bench, chair
def build_bed(rng):
    bx0, bx1, by0, by1 = 3.15, X1, 1.70, D
    add('bed', box(bx0 + 0.55, by0, 0.0, bx1, by1, 0.42), 'white_cab')
    add('bed', box(bx0 + 0.02, by0, 0.0, bx0 + 0.55, by0 + 0.06, 0.40), 'white_cab')
    for y0, y1 in ((2.38, 2.45), (3.03, 3.10)):
        add('bed', box(bx0 + 0.02, y0, 0.0, bx0 + 0.55, y1, 0.40), 'white_cab')
    add('bed', box(bx0 + 0.02, 3.68, 0.0, bx0 + 0.55, by1, 0.40), 'white_cab')
    add('bed', box(bx0 + 0.04, by0, 0.0, bx0 + 0.55, by1, 0.04), 'plinth')
    wood('bed', bx0, by0, 0.40, bx1, by1, 0.44, 'oak')
    for k, (y0, y1) in enumerate(((1.80, 2.38), (2.45, 3.03), (3.10, 3.68))):
        nm = f'bed_dr{k + 1}'
        wood(nm, bx0, y0, 0.06, bx0 + 0.02, y1, 0.40, 'oak')
        add(nm, box(bx0 + 0.02, y0 + 0.02, 0.07, bx0 + 0.55, y1 - 0.02, 0.08), 'white_in')
        for b in (box(bx0 + 0.02, y0 + 0.02, 0.08, bx0 + 0.55, y0 + 0.035, 0.30), box(bx0 + 0.02, y1 - 0.035, 0.08, bx0 + 0.55, y1 - 0.02, 0.30),
                  box(bx0 + 0.535, y0 + 0.035, 0.08, bx0 + 0.55, y1 - 0.035, 0.30)):
            add(nm, b, 'white_in')
        add(nm, box(bx0 - 0.004, (y0 + y1) / 2 - 0.08, 0.33, bx0, (y0 + y1) / 2 + 0.08, 0.345), 'steel_m')
        yc = (y0 + y1) / 2
        if k == 0:
            for j, m in enumerate(('cl_sage', 'cl_sky', 'cl_coral', 'cl_sage', 'cl_sky', 'cl_coral')):
                add('bed_rolls1', xform(tube([(0, -0.10, 0), (0, 0.10, 0)], 0.055, 12), T(bx0 + 0.12 + (j % 3) * 0.13, yc - 0.12 + (j // 3) * 0.24, 0.14)), m)
        elif k == 1:
            stack('bed_rolls2', bx0 + 0.18, yc - 0.12, 0.08, (0.26, 0.22, 0.06), ['cl_lilac', 'cl_lilac', 'cl_white'], 3, rng)
            stack('bed_rolls2', bx0 + 0.38, yc + 0.10, 0.08, (0.26, 0.22, 0.06), ['cl_terra', 'cl_terra', 'cl_pink'], 3, rng)
        else:
            stack('bed_rolls3', bx0 + 0.27, yc, 0.08, (0.44, 0.48, 0.07), ['cl_navy', 'cl_pink', 'cl_navy'], 3, rng)
    add('mattress', rbox(((3.18 + 4.08) / 2, (1.75 + 3.78) / 2, 0.53), (0.90, 2.03, 0.18), 0.04, 5), 'mattress')
    cloth('duvet', 3.17, 4.09, 1.74, 3.20, 0.64, 0.47, 0.035, 'linen', 4, sides=('w', 's'), puff=0.014)
    pillow('pillow_1', (3.62, 3.55, 0.70), (0.62, 0.14, 0.36), -1.15, 'pil_white')
    pillow('pillow_2', (3.62, 3.42, 0.69), (0.58, 0.12, 0.33), -1.25, 'pil_grey')
    cloth('throw', 3.15, 4.09, 1.82, 2.18, 0.665, 0.30, 0.03, 'aqua_k', 9, sides=('w',), puff=0.004)
    # floating shelf over the bed + LED strip + items
    wood('bed_shelf', 3.88, 2.05, 1.30, X1, 3.35, 1.34, 'oak')
    add('bed_shelf_led', box(3.95, 2.08, 1.296, 3.97, 3.32, 1.2995), 'led')
    for k, m in enumerate(('bk_sky', 'bk_coral', 'bk_sage', 'bk_sky', 'bk_coral')):
        add('bs_comics', box(3.92, 2.12 + k * 0.035, 1.34, 4.08, 2.145 + k * 0.035, 1.34 + 0.20 + 0.01 * (k % 2)), m)
    plant('bs_plant', 3.99, 2.62, 1.34, 0.045, 0.07, rng, 8, pot='ceramic')
    add('bs_speaker', rbox((3.99, 2.92, 1.40), (0.11, 0.11, 0.12), 0.012, 3), 'white_cab')
    add('bs_speaker', xform(lathe(rprof(0.035, 0, 0.002, 0.001, 2), 20, (0, 0)), T(3.934, 2.92, 1.40) @ R('y', -math.pi / 2)), 'trim')
    add('bs_mug', lathe([(0, 1.34), (0.034, 1.34), (0.038, 1.43), (0.034, 1.43), (0.031, 1.352), (0, 1.352)], 22, (3.99, 3.20)), 'bk_coral')
    # reading wall light (white, oak arm)
    add('reading_light', box(4.07, 3.40, 1.10, X1, 3.50, 1.30), 'white_cab')
    add('reading_light', tube([(4.07, 3.45, 1.22), (3.98, 3.45, 1.26), (3.94, 3.45, 1.22)], 0.007, 8), 'oak_z')
    add('reading_light', lathe([(0.01, 1.255), (0.028, 1.245), (0.045, 1.19)], 20, (3.94, 3.45)), 'white_cab')
    add('reading_on', ellipsoid((3.94, 3.45, 1.205), (0.016, 0.016, 0.014), 8), 'bulb')
    # door bench (x 2.80..4.10, y 0..0.40) with four shoe cubbies + trainers; coat batten
    add('bench', box(2.80, 0.0, 0.0, X1, 0.012, 0.42), 'white_cab')
    add('bench', box(2.80, 0.0, 0.0, X1, 0.40, 0.02), 'white_in')
    for k in range(5):
        x = 2.80 + k * (X1 - 2.80) / 4
        x0_, x1_ = (x, x + 0.018) if k == 0 else ((x - 0.018, x) if k == 4 else (x - 0.009, x + 0.009))
        add('bench', box(x0_, 0.012, 0.02, x1_, 0.40, 0.42), 'white_cab')
    wood('bench', 2.80, 0.0, 0.42, X1, 0.40, 0.45, 'oak')
    for k, (a, b) in enumerate((('shoe_white', 'bk_sky'), ('shoe_white', 'bk_coral'), ('bk_charcoal', 'bk_white'), ('bk_sage', 'shoe_white'))):
        xc = 2.80 + (k + 0.5) * (X1 - 2.80) / 4
        for dx in (-0.055, 0.055):
            add('bench_shoes', rbox((xc + dx, 0.22, 0.065), (0.09, 0.26, 0.07), 0.03, 5), a)
            add('bench_shoes', rbox((xc + dx, 0.22, 0.026), (0.095, 0.27, 0.014), 0.006, 3), b)
    wood('batten', 2.95, 0.0, 1.56, 3.95, 0.022, 1.64, 'oak')
    for x in (3.10, 3.40, 3.65, 3.85):
        add('batten', xform(lathe(rprof(0.014, 0, 0.07, 0.006, 3), 16, (0, 0)), T(x, 0.022, 1.60) @ R('x', -math.pi / 2)), 'oak_z')
    add('pegs_items', rbox((3.10, 0.08, 1.24), (0.40, 0.08, 0.62), 0.04, 5), 'cl_sage')
    add('pegs_items', ellipsoid((3.10, 0.10, 1.56), (0.13, 0.05, 0.07), 10), 'cl_sage')
    add('pegs_items', rbox((3.40, 0.06, 1.36), (0.30, 0.05, 0.36), 0.012, 3), 'cl_coral')
    add('pegs_items', tube([(3.31, 0.06, 1.54), (3.40, 0.05, 1.63), (3.49, 0.06, 1.54)], 0.008, 6), 'cl_coral')
    add('pegs_items', ellipsoid((3.65, 0.10, 1.57), (0.10, 0.09, 0.05), 12), 'cl_sky')
    add('pegs_items', xform(ellipsoid((0, 0, 0), (0.06, 0.05, 0.008), 10), T(3.65, 0.17, 1.55)), 'cl_sky')
    # blind (half down), sill items
    wx0, wx1, wz0, wz1 = WIN
    add('blind', tube([(wx0 - 0.03, D - 0.05, wz1 + 0.07), (wx1 + 0.03, D - 0.05, wz1 + 0.07)], 0.03, 14), 'white_cab')
    add('blind', box(wx0 - 0.01, D - 0.082, 1.32, wx1 + 0.01, D - 0.076, wz1 + 0.07), 'blind')
    wood('blind', wx0 - 0.01, D - 0.088, 1.305, wx1 + 0.01, D - 0.07, 1.325, 'oak')
    plant('sill_plant', 2.10, 3.72, 0.90, 0.055, 0.09, rng, 10, pot='terra_pot')
    add('sill_jar', lathe([(0, 0.90), (0.035, 0.90), (0.037, 1.00), (0.032, 1.00), (0.030, 0.91), (0, 0.91)], 20, (2.65, 3.72)), 'ceramic')
    for k, m in enumerate(('bk_sky', 'bk_coral', 'bk_sage', 'bk_lilac')):
        add('sill_jar', tube([(2.65 + 0.012 * math.cos(k * 1.6), 3.72 + 0.012 * math.sin(k * 1.6), 0.91), (2.65 + 0.025 * math.cos(k * 1.6), 3.72 + 0.025 * math.sin(k * 1.6), 1.08)], 0.004, 6), m)


def build_furniture():
    # chair (built parked, seat centre CHAIR0, facing west: the back shell on the east side)
    cx, cy = CHAIR0
    add('chair', lathe(rprof(0.28, 0.0, 0.045, 0.012, 3), 36, (cx, cy)), 'white_cab')
    add('chair', tube([(cx, cy, 0.04), (cx, cy, 0.42)], 0.03, 12), 'white_cab')
    add('chair', lathe(rprof(0.23, 0.42, 0.455, 0.010, 3), 36, (cx, cy)), 'white_cab')
    add('chair', lathe(rprof(0.205, 0.450, 0.467, 0.008, 3), 36, (cx, cy)), 'aqua')
    shell = []
    for z in np.linspace(0.50, 0.86, 7):
        a = np.linspace(-1.05, 1.05, 13)
        shell.append([(cx + 0.21 * math.cos(q) + 0.02 * (z - 0.5), cy + 0.21 * math.sin(q), z) for q in a])
    V = np.array(shell).transpose(1, 0, 2)
    P_, N_ = grid_tris(V)
    add('chair', (np.concatenate([P_, P_[:, ::-1]]), np.concatenate([N_, -N_[:, ::-1]])), 'oak_z')
    add('chair', tube([(cx + 0.19, cy, 0.455), (cx + 0.21, cy, 0.52)], 0.015, 8), 'white_cab')
    # pouf (built at its final spot)
    px, py = POUF
    add('pouf', lathe(rprof(0.21, 0.012, 0.427, 0.07, 5), 36, (px, py)), 'boucle')
    add('pouf', lathe(rprof(0.15, 0.0, 0.014, 0.005, 2), 24, (px, py)), 'plinth')


# ------------------------------------------------------------------------------------------- props (built at the origin, placed by REF)
REF = {}                   # prop name -> 4x4 placing its origin-built geometry at its build pose


def controller(m):
    """Plain controller about 0.20 m wide, lying flat, centred at the origin, the grips toward -y: two sticks, four dots."""
    P, N = [], []
    for part in (rbox((0, 0, 0), (0.15, 0.065, 0.028), 0.012, 5),
                 xform(ellipsoid((0, 0, 0), (0.032, 0.05, 0.018), 10), T(-0.068, -0.025, -0.002) @ R('z', 0.35)),
                 xform(ellipsoid((0, 0, 0), (0.032, 0.05, 0.018), 10), T(0.068, -0.025, -0.002) @ R('z', -0.35))):
        P.append(part[0]); N.append(part[1])
    body = (np.concatenate(P), np.concatenate(N))
    sticks = [lathe(rprof(0.011, 0.012, 0.022, 0.004, 2), 16, (x, y)) for x, y in ((-0.03, -0.01), (0.03, -0.01))]
    dots = [lathe(rprof(0.0055, 0.012, 0.016, 0.002, 2), 12, (0.05 + dx, 0.012 + dy)) for dx, dy in ((0.0, 0.012), (0.0, -0.012), (0.012, 0), (-0.012, 0))]
    return body, sticks, dots


def add_prop(name, parts, M):
    REF[name] = M
    for PN, m in parts:
        add(name, xform(PN, M), m)


def laundry_parts():
    """Folded laundry stack 0.30 x 0.26 x 0.18 (sage, coral, sky, lilac), centred at the origin, bottom at z 0."""
    parts = []
    z = 0.0
    for k, m in enumerate(('cl_sage', 'cl_coral', 'cl_white', 'cl_sky', 'cl_lilac')):
        h = 0.036
        parts.append((rbox((0.004 * (-1) ** k, 0.003 * k, z + h / 2), (0.30 - 0.01 * (k % 2), 0.26, h), h * 0.45, 3), m))
        z += h * 0.98
    return parts


def build():
    TT.clear(); REF.clear()
    materials()
    rng = np.random.default_rng(9)
    build_shell()
    build_floor()
    build_turntable_base()
    build_turntable()
    build_builtins(rng)
    build_bed(rng)
    build_furniture()
    global TEEN, PARENT
    TEEN = fg.figure('teen', 'teen', pose='stand', at=(1.90, -0.40, 0), mat='fig_blue')
    PARENT = fg.figure('par', 'adult', pose='stand', at=(0.35, -0.45, 90), mat='fig_parent')
    body, sticks, dots = controller(None)
    add_prop('ctrl_teen', [(body, 'ctrl_coral')] + [(s, 'trim') for s in sticks] + [(d, 'trim') for d in dots], T(0.6, -2.0, 0.5))
    add_prop('ctrl_par', [(xform(body, S(1.35, 1.35, 1.35)), 'ctrl_sky')] + [(xform(s, S(1.35, 1.35, 1.35)), 'trim') for s in sticks] + [(xform(d, S(1.35, 1.35, 1.35)), 'trim') for d in dots], T(1.0, -2.0, 0.5))
    add_prop('laundry', laundry_parts(), T(1.6, -2.0, 0.5))


TEEN = PARENT = None
