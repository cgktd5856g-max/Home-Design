"""The 24 m2 Loft Flat (plan R4, a replica of the reference channel's #5 Short; see PLAN.md).

An empty double-height room becomes a loft flat: a platform slams down, a steel loft frame and deck go in, the
partition with its arched nook and dark-oak glazing flies in while the loft bed makes itself, storage stairs build and
their drawers fill, the nook under the loft becomes an olive sofa whose deep drawers slide out full of printed goods,
a projector screen rolls down over a media cabinet, a stone-top window desk builds, a woman sits at the desk and a man
drops onto the sofa, the cabinet doors pop open, a photo wall goes up and a drifting wide ends it. No on-screen text.

    ROOM_REST=1 python3 ../../pipeline/run.py project.py <workdir> probe 0.5,1.5,...   # finished room, station start poses
    ROOM_REST=1 ROOM_END=1 ...                                                         # station end poses
    ROOM_REST=1 ROOM_OPEN=1 ...                                                        # with every drawer and door open
    python3 ../../pipeline/run.py project.py <workdir> preview                         # code-renderer preview with music
    /root/bpyenv/bin/python ../../pipeline/blender_render.py project.py <outdir> ...   # photo-real frames

Units: metres. x = east, y = north, z = up. Room x 0..W, y 0..D, ceiling H. See PLAN.md "Production layout".
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'pipeline'))
import roomkit as rk
from roomkit import (srgb, mat, add, box, grid_tris, lathe, rprof, tube, ellipsoid, rbox, T, S, R, about, xform,
                     wood_mats, rect_light, sphere_light, spot_rect)
from animkit import Timeline, c01, eoc, eob, smooth
import camkit as ck
import figure as fg
import kitprops as kp
import polyhaven as ph
import textures

REST = os.environ.get('ROOM_REST') == '1'
REST_END = os.environ.get('ROOM_END') == '1'
REST_OPEN = os.environ.get('ROOM_OPEN') == '1'
BLENDER_RUN = 'bpy' in sys.modules
FL_NOGLASS = os.environ.get('FL_NOGLASS') == '1'           # speed tests                     # glass panes exist only in Blender (the preview can't see through)
FPS = 25
I4 = np.eye(4)
CAPTIONS = []                                          # no on-screen text

# ------------------------------------------------------------------------------------------- layout
W, D, H = 3.40, 5.00, 4.60
PY0, PY1 = 2.90, 3.00                                  # partition faces (south, north)
DZ0, DZ1 = 2.08, 2.30                                  # loft deck underside / top (the steel sits inside it)
DX0 = 0.98                                             # deck west edge (over the pier)
LANDY = 4.00                                           # stair landing y LANDY..D, x 0..DX0
SX1, SY0, TR, NR = 0.88, 1.60, 0.30, 9                 # stairs: x 0..SX1, first riser at SY0, tread, risers
RS = DZ1 / NR                                          # rise 0.2556
PIER = (0.88, 0.98)                                    # pier x range (y PY0..LANDY, z 0..LZT)
LZT = 3.55                                             # loft front wall top at the sides; the gable rises above it
APEX = (2.19, 4.10)                                    # gable apex (x, z)
AX0, AX1, AZ1, AR = 0.98, 3.28, 1.95, 0.34             # arched nook opening and its corner radius
LW = (1.35, 3.15, 2.62, 3.42)                          # loft window x0, x1, z0, z1
PLX0, PLY0, PLY1, PLZ = 0.985, 3.12, 4.72, 0.38        # sofa platform
PDX = [(1.015, 1.795), (1.825, 2.605), (2.635, 3.370)] # platform drawer x ranges
PD_OUT = 0.70
WY0, WY1, WZ0, WZ1, WZT = 0.55, 2.55, 0.85, 3.95, 2.42  # east window, transom
DESK = (2.82, 3.38, 0.75, 2.10, 0.75)                  # x0, x1, y0, y1, top
SCR = (0.95, 2.85, 1.05, 2.18)                         # screen x0, x1, z bottom, z top
MC = (0.55, 2.95, 0.28, 0.68, 0.38)                    # media cabinet x0, x1, z0, z1, depth
RUG = (0.95, 2.55, 0.80, 2.55)
SUN_DIR = np.array([-0.72, 0.30, -0.62]) / np.linalg.norm([-0.72, 0.30, -0.62])
CHAIR = (2.42, 1.42)
POUF = (1.05, 1.35)
BASKET = (0.30, 0.55)
WOMAN_SIT = (2.47, 1.42, 90.0)
MAN_SIT = (2.30, 4.12, 180.0)
SEAT_Z = 0.665                                         # sofa seat top


def stair_y(k):
    """Stair block k (1..8): y range and top height."""
    return SY0 + TR * (k - 1), SY0 + TR * k, RS * k


# ------------------------------------------------------------------------------------------- materials
def materials():
    mat('studio', col=srgb(236, 236, 235), rough=0.9)
    mat('ground', col=srgb(236, 236, 234), emis=(0.8, 0.8, 0.8))
    mat('subfloor', tex=3, col=srgb(120, 116, 110), p=(0.10,))
    mat('floor', tex=1, col=srgb(214, 184, 146), col2=srgb(196, 164, 124), rough=0.42, f0=0.04, glossy=True, p=(0.19, 1.5))
    mat('wall', tex=3, col=srgb(243, 243, 241), p=(0.012,))
    mat('ceiling', col=srgb(248, 248, 247))
    mat('white_cab', col=srgb(244, 243, 240), rough=0.42)
    mat('white_in', col=srgb(236, 235, 232))
    wood_mats('oak', srgb(206, 170, 126), seed=3.0)
    wood_mats('walnut', srgb(116, 80, 56), seed=5.0)
    wood_mats('doak', srgb(118, 74, 46), seed=7.0)       # the glazing frames and the gable trim
    mat('steel', col=srgb(70, 72, 76), rough=0.4, f0=0.04)
    mat('winframe', col=srgb(238, 238, 236), rough=0.35)
    mat('blind', col=srgb(244, 243, 240), rough=0.5)
    mat('marble', tex=11, col=srgb(240, 238, 234), col2=srgb(168, 164, 160), rough=0.2, f0=0.04, glossy=True, p=(2.2, 0.06, 3.0, 0.7))
    mat('backdrop', tex=9, emis=(1.6, 1.6, 1.6), p=(1.0, 1.0))
    mat('glass', col=srgb(236, 242, 240), rough=0.05)
    mat('sofa', tex=6, col=srgb(128, 132, 72))
    mat('sofa_d', tex=6, col=srgb(112, 116, 62))
    mat('mattress', tex=5, col=srgb(246, 245, 242), p=(0, 0.02))
    mat('duvet', tex=5, col=srgb(240, 240, 238), p=(0, 0.012))
    mat('throw', tex=5, col=srgb(186, 200, 168), p=(0, 0.01))
    mat('headbd', tex=6, col=srgb(176, 196, 170))
    mat('pil_white', tex=3, col=srgb(246, 245, 242), rough=0.9, p=(0.05,))
    mat('pil_sage', tex=6, col=srgb(170, 188, 160))
    mat('screen', col=srgb(246, 246, 245), rough=0.9)
    mat('screen_img', col=srgb(200, 196, 214), rough=0.9)
    mat('housing', col=srgb(238, 238, 236), rough=0.35)
    mat('led', col=(0, 0, 0), emis=(8.0, 7.4, 6.2))
    mat('led_off', col=srgb(232, 231, 228))
    mat('bulb', col=(0, 0, 0), emis=(9.0, 8.0, 6.4))
    mat('lamp_shade', col=srgb(246, 244, 238), rough=0.6)
    mat('brass', col=srgb(196, 160, 96), rough=0.3, f0=0.5)
    mat('ceramic', col=srgb(243, 242, 238), rough=0.22, f0=0.04, glossy=True)
    mat('blackm', col=srgb(46, 46, 50), rough=0.35, f0=0.04, glossy=True)
    mat('laptop', col=srgb(196, 198, 202), rough=0.3, f0=0.04)
    mat('lscreen', col=(0, 0, 0), emis=(0.45, 0.55, 0.75))
    mat('chair_seat', tex=6, col=srgb(226, 222, 214))
    mat('rug', tex=7, col=srgb(236, 230, 216), col2=srgb(150, 170, 196), rough=0.9, p=(0, 0.18))
    mat('mat_white', col=srgb(246, 245, 242), rough=0.8)
    for nm, c in (('toy_red', (214, 96, 80)), ('toy_yellow', (240, 196, 80)), ('toy_blue', (90, 140, 210)), ('toy_green', (110, 178, 110)),
                  ('toy_white', (244, 242, 238)), ('toy_orange', (236, 146, 80)), ('toy_pink', (236, 150, 170))):
        mat(nm, col=srgb(*c), rough=0.45, f0=0.04, glossy=True)
    for nm, c in (('shoe_white', (244, 244, 240)), ('shoe_tan', (190, 146, 104)), ('shoe_black', (60, 60, 64)),
                  ('shoe_rose', (222, 160, 150)), ('shoe_blue', (110, 140, 190))):
        mat(nm, col=srgb(*c), rough=0.5)
    for nm, c in (('lid_green', (120, 196, 100)), ('lid_purple', (176, 140, 210)), ('lid_blue', (100, 170, 220)),
                  ('lid_pink', (240, 150, 170)), ('lid_yellow', (246, 210, 90)), ('tub', (246, 246, 244))):
        mat(nm, col=srgb(*c), rough=0.35, f0=0.04, glossy=True)
    mat('fig_proxy', col=srgb(200, 200, 200))


# ------------------------------------------------------------------------------------------- geometry helpers
def wood(inst, x0, y0, z0, x1, y1, z1, name='oak'):
    rk.wood(inst, x0, y0, z0, x1, y1, z1, name)


def disc(inst, c, r, z0, z1, m, n=28):
    add(inst, lathe(rprof(r, z0, z1, min(0.004, (z1 - z0) * 0.45), 3), n, c), m)


def prism(poly, y0, y1):
    """A prism from polygon poly [(x, z), ...] (star-shaped from its first vertex), extruded along y from y0 to y1."""
    poly = np.array(poly, float)
    n = len(poly)
    c = poly.mean(0)
    P, N = [], []
    for yy, ny in ((y0, -1.0), (y1, 1.0)):
        for i in range(1, n - 1):
            a, b, d = poly[0], poly[i], poly[i + 1]
            P.append([(a[0], yy, a[1]), (b[0], yy, b[1]), (d[0], yy, d[1])]); N.append([(0, ny, 0)] * 3)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        e = b - a
        L = math.hypot(*e)
        if L < 1e-9:
            continue
        nn = np.array([e[1], -e[0]]) / L
        if np.dot((a + b) / 2 - c, nn) < 0:
            nn = -nn
        nv = (nn[0], 0.0, nn[1])
        q = [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])]
        P += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]; N += [[nv] * 3, [nv] * 3]
    return np.array(P), np.array(N)


def slab(p0, p1, th, y0, y1):
    """A board of thickness th whose bottom edge runs from p0 to p1 in the (x, z) plane, extruded along y."""
    p0, p1 = np.array(p0, float), np.array(p1, float)
    e = p1 - p0
    nrm = np.array([-e[1], e[0]]) / math.hypot(*e) * th
    return prism([tuple(p0), tuple(p1), tuple(p1 + nrm), tuple(p0 + nrm)], y0, y1)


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


def cloth(inst, x0, x1, y0, y1, z_top, z_hem, r, m, seed, sides=('w', 'e', 's'), puff=0.012):
    """Draped fabric: a gently wrinkled top plus rounded edges falling into softly folded skirts."""
    phs = np.random.default_rng(seed).uniform(0, 6.283, 5)
    xc, hw = (x0 + x1) / 2, (x1 - x0) / 2

    def wob(x, y):
        return (0.009 * math.sin(x * 9 + phs[0]) * math.sin(y * 5 + phs[1]) + 0.005 * math.sin(x * 17 + y * 11 + phs[2])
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
            fold = 0.011 * math.sin(u * 14 + phs[3]) + 0.005 * math.sin(u * 31 + phs[4])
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


def shoe(inst, x, y, z, m, ang=0.0, L=0.24, Wd=0.085):
    """A simple shoe: sole + upper, toe toward +y before rotation by ang (radians) about z."""
    M = T(x, y, z) @ R('z', ang)
    add(inst, xform(rbox((0, 0, 0.012), (Wd, L, 0.024), 0.01, 3), M), 'kit_sole')
    add(inst, xform(ellipsoid((0, -0.025, 0.045), (Wd * 0.46, L * 0.40, 0.040), 10), M), m)


def knob(inst, c, axis):
    """A small brass knob on a front facing `axis` ('-y' or '+x')."""
    x, y, z = c
    if axis == '-y':
        add(inst, xform(lathe(rprof(0.012, 0.0, 0.018, 0.005, 3), 16), T(x, y, z) @ R('x', math.pi / 2)), 'brass')
    else:
        add(inst, xform(lathe(rprof(0.012, 0.0, 0.018, 0.005, 3), 16), T(x, y, z) @ R('y', math.pi / 2)), 'brass')


def screen_png():
    """The projected picture: a soft abstract landscape (sky gradient, sun, layered hills). No text, no logos."""
    p = os.path.join(ROOT, '.render', 'assets', 'gen', 'fl_screen_landscape.png')
    if os.path.exists(p):
        return p
    import cv2
    os.makedirs(os.path.dirname(p), exist_ok=True)
    Wp, Hp = 960, 540
    y = np.linspace(0, 1, Hp)[:, None]
    top, bot = np.array([238, 170, 120], float), np.array([250, 222, 186], float)        # BGR: soft blue sky to peach
    img = np.repeat((top * (1 - y) + bot * y)[:, None, :], Wp, 1).reshape(Hp, Wp, 3)
    cv2.circle(img, (640, 250), 70, (196, 232, 255), -1, cv2.LINE_AA)
    xs = np.arange(Wp)
    for k, (col, base, amp, f) in enumerate((((170, 196, 214), 330, 40, 0.008), ((132, 168, 150), 380, 34, 0.011),
                                              ((104, 146, 120), 430, 30, 0.006), ((88, 124, 96), 490, 18, 0.013))):
        h = base + amp * np.sin(xs * f + k * 1.7) + 0.4 * amp * np.sin(xs * f * 2.3 + k)
        for xx in range(Wp):
            img[int(h[xx]):, xx] = col
    img = cv2.GaussianBlur(img.astype(np.uint8), (0, 0), 1.2)
    cv2.imwrite(p, img)
    return p


# ------------------------------------------------------------------------------------------- shell
def build_shell():
    r = 'room'
    add(r, box(-0.3, -0.3, -0.25, W + 0.3, D + 0.3, -0.012), 'subfloor')
    add(r, box(-0.3, -0.3, H, W + 0.3, D + 0.3, H + 0.12), 'ceiling')
    add('ground', box(-25, -25, -0.32, 25, 25, -0.27), 'ground')
    add(r, box(-0.3, -0.3, -0.25, 0, D + 0.3, H), 'wall')                                        # west
    add(r, box(0, -0.3, -0.25, W, 0, H), 'wall')                                                  # south
    add(r, box(0, D, -0.25, W, D + 0.3, H), 'wall')                                               # north
    add(r, box(W, -0.3, -0.25, W + 0.3, WY0, H), 'wall')                                          # east, around the window
    add(r, box(W, WY1, -0.25, W + 0.3, D + 0.3, H), 'wall')
    add(r, box(W, WY0, -0.25, W + 0.3, WY1, WZ0), 'wall')
    add(r, box(W, WY0, WZ1, W + 0.3, WY1, H), 'wall')
    # window: frame in the opening, a stone sill, reveals
    fx0, fx1 = W + 0.10, W + 0.15
    ym = (WY0 + WY1) / 2
    for b in (box(fx0, WY0, WZ0, fx1, WY0 + 0.05, WZ1), box(fx0, WY1 - 0.05, WZ0, fx1, WY1, WZ1),
              box(fx0, WY0 + 0.05, WZ1 - 0.05, fx1, WY1 - 0.05, WZ1), box(fx0, WY0 + 0.05, WZ0, fx1, WY1 - 0.05, WZ0 + 0.05),
              box(fx0, WY0 + 0.05, WZT - 0.025, fx1, WY1 - 0.05, WZT + 0.025),
              box(fx0, ym - 0.022, WZ0 + 0.05, fx1, ym + 0.022, WZT - 0.025)):
        add(r, b, 'winframe')
    add(r, box(W - 0.06, WY0, WZ0, fx0, WY1, WZ0 + 0.025), 'marble')                             # stone sill
    for b in (box(W, WY0, WZ0 + 0.025, fx0, WY0 + 0.008, WZ1), box(W, WY1 - 0.008, WZ0 + 0.025, fx0, WY1, WZ1),
              box(W, WY0 + 0.008, WZ1 - 0.008, fx0, WY1 - 0.008, WZ1)):
        add(r, b, 'white_cab')
    # venetian blinds over the upper pane: the slats cut the morning sun into stripes
    bl = 'blinds'
    add(bl, box(W - 0.075, WY0 + 0.03, WZ1 - 0.07, W - 0.02, WY1 - 0.03, WZ1 - 0.02), 'blind')    # head rail
    z = WZ1 - 0.10
    while z > WZT + 0.06:
        sl = box(-0.018, WY0 + 0.04, -0.0012, 0.018, WY1 - 0.04, 0.0012)
        add(bl, xform(sl, T(W - 0.045, 0, z) @ R('y', math.radians(32))), 'blind')
        z -= 0.048
    add(bl, box(W - 0.065, WY0 + 0.04, z + 0.01, W - 0.025, WY1 - 0.04, z + 0.03), 'blind')       # bottom rail
    for yy in (WY0 + 0.35, WY1 - 0.35):
        add(bl, box(W - 0.047, yy - 0.002, z + 0.02, W - 0.043, yy + 0.002, WZ1 - 0.07), 'blind') # ladder cords
    # skirting
    for b in (box(0, 0, 0, 0.012, SY0, 0.07), box(0, 0, 0, W, 0.012, 0.07), box(W - 0.012, 0.012, 0, W, WY0, 0.07),
              box(W - 0.012, WY1, 0, W, PY0, 0.07)):
        add(r, b, 'white_cab')
    add('backdrop', box(W + 4.0, -6, -5, W + 4.05, 11, 9), 'backdrop')
    add('floor', box(0, 0, -0.012, W, D, 0.0), 'floor')


# ------------------------------------------------------------------------------------------- platform + sofa (the wow)
def build_platform(rng):
    p = 'plat'
    fy = PLY0 + 0.88                                                   # drawer cavities y PLY0..fy
    wood(p, PLX0, PLY0, PLZ - 0.04, W - 0.005, PLY1, PLZ)                # top slab
    wood(p, PLX0, fy, 0.0, W - 0.005, PLY1, PLZ - 0.04)                  # solid back
    wood(p, PLX0, PLY0, 0.0, W - 0.005, fy, 0.03)                        # bottom band
    edges = [PLX0] + [v for a, b in PDX for v in (a, b)] + [W - 0.005]
    for i in range(0, len(edges), 2):
        wood(p, edges[i], PLY0, 0.03, edges[i + 1], fy, PLZ - 0.04)      # stiles between the cavities
    for k, (x0, x1) in enumerate(PDX):
        d, c = f'pd{k}', f'pdc{k}'
        y0, y1 = PLY0 + 0.006, fy - 0.01
        add(d, box(x0 + 0.004, PLY0 + 0.005, 0.034, x1 - 0.004, PLY0 + 0.028, PLZ - 0.044), 'white_cab')   # front (recessed 5 mm)
        add(d, box(x0 + 0.012, PLY0 + 0.028, 0.034, x1 - 0.012, y1, 0.046), 'white_in')                   # bottom
        add(d, box(x0 + 0.012, PLY0 + 0.028, 0.046, x0 + 0.026, y1, 0.30), 'white_in')                    # sides
        add(d, box(x1 - 0.026, PLY0 + 0.028, 0.046, x1 - 0.012, y1, 0.30), 'white_in')
        add(d, box(x0 + 0.026, y1 - 0.014, 0.046, x1 - 0.026, y1, 0.30), 'white_in')                      # back
        knob(d, ((x0 + x1) / 2, PLY0 + 0.005, 0.20), '-y')
        ix0, ix1, iy0, iy1, z0 = x0 + 0.03, x1 - 0.03, PLY0 + 0.035, y1 - 0.018, 0.046
        if k == 0:                                                      # printed cartons lying flat, three rows
            for row in range(2):
                for col in range(4):
                    pal = ['snack', 'fresh', 'berry', 'kids'][(row + col) % 4]
                    kp.boxed(c, (ix0 + 0.095 + col * 0.18, iy0 + 0.10 + row * 0.205, z0), (0.165, 0.19, 0.06),
                             ['geo', 'stripes', 'dots', 'confetti'][(row * 3 + col) % 4], pal, row * 4 + col)
                    kp.boxed(c, (ix0 + 0.095 + col * 0.18, iy0 + 0.10 + row * 0.205, z0 + 0.062), (0.16, 0.185, 0.05),
                             ['waves', 'check', 'geo', 'stripes'][(row + 2 * col) % 4], ['fresh', 'kids', 'snack', 'berry'][(row * 2 + col) % 4], 40 + row * 4 + col)
            towels = [(236, 232, 224), (170, 196, 214), (214, 172, 160), (190, 206, 176)]
            for col in range(4):                                        # folded towels in the back half
                kp.folded(c, ix0 + 0.095 + col * 0.18, iy0 + 0.56, z0, (0.165, 0.36, 0.04), towels[col:] + towels[:col], 4, rng, axis='x')
        elif k == 1:                                                    # rolls in printed wrap + snack packets
            for row in range(2):
                for col in range(6):
                    kp.can(c, (ix0 + 0.06 + col * 0.12, iy0 + 0.065 + row * 0.125, z0), 0.055, 0.11, 'waves',
                           [(246, 246, 244), (70, 120, 200), (200, 220, 240)], 7)
            for row in range(3):
                for col in range(4):
                    kp.boxed(c, (ix0 + 0.09 + col * 0.18, iy0 + 0.33 + row * 0.16, z0), (0.17, 0.15, 0.075),
                             ['confetti', 'geo', 'stripes', 'dots'][(row + col) % 4], ['snack', 'berry', 'fresh', 'kids'][(row + col + 1) % 4], 80 + row * 4 + col)
        else:                                                           # lidded tubs with coloured lids + jars
            lids = ['lid_blue', 'lid_purple', 'lid_green', 'lid_pink', 'lid_yellow', 'lid_blue']
            for row in range(2):
                for col in range(3):
                    cx, cy = ix0 + 0.115 + col * 0.225, iy0 + 0.13 + row * 0.26
                    add(c, rbox((cx, cy, z0 + 0.065), (0.20, 0.24, 0.13), 0.018, 3), 'tub')
                    add(c, rbox((cx, cy, z0 + 0.137), (0.206, 0.246, 0.018), 0.008, 3), lids[(row * 3 + col) % 6])
                    add(c, rbox((cx, cy, z0 + 0.149), (0.08, 0.08, 0.008), 0.004, 3), 'tub')
            for col in range(4):
                kp.jar(c, (ix0 + 0.085 + col * 0.165, iy0 + 0.62, z0), 0.05, 0.17, ['pasta', 'candy', 'lentils', 'beans'][col])
    # the sofa (on the platform's back half)
    sb = 'sofa_base'
    add(sb, rbox(((PLX0 + W) / 2, 4.27, PLZ + 0.07), (W - PLX0 - 0.06, 0.86, 0.14), 0.03, 3), 'sofa_d')
    for k, (x0, x1) in enumerate(((1.03, 2.18), (2.20, 3.35))):
        add(f'seat{k}', rbox(((x0 + x1) / 2, 4.12, PLZ + 0.215), (x1 - x0, 0.62, 0.15), 0.055, 4), 'sofa')
        add(f'seat{k}', tube([(x0 + 0.06, 3.812, PLZ + 0.215), (x1 - 0.06, 3.812, PLZ + 0.215)], 0.008, 6), 'sofa_d')   # piping
        back = rbox((0, 0, 0), (x1 - x0 - 0.02, 0.20, 0.46), 0.07, 4)
        add(f'back{k}', xform(back, T((x0 + x1) / 2, 4.585, PLZ + 0.375) @ R('x', math.radians(-8))), 'sofa')
    # throw pillows: printed (stripes, check, leaves)
    for k, (cx, prt, pal, yaw) in enumerate(((1.25, 'stripes', [(250, 246, 238), (150, 84, 60)], -12.0),
                                             (2.62, 'check', [(244, 238, 226), (196, 150, 110)], 8.0),
                                             (3.05, 'leaves', [(246, 244, 238), (50, 56, 52)], 14.0))):
        m = kp.print_mat(f'fl_pil{k}', prt, pal, k, tile=(0.22, 0.22), rough=0.85, sheen=0.35, weave='rough_linen')
        pillow(f'pil{k}', (cx, 4.37, PLZ + 0.50), (0.44, 0.15, 0.42), math.radians(-14), m, math.radians(yaw))
    # the shelf niche on the north wall above the sofa (dark walnut, lit)
    n = 'niche'
    nx0, nx1, nz0, nz1, ny0 = 1.05, 3.33, 1.05, 2.05, 4.73
    wood(n, nx0, ny0, nz0, nx1, D - 0.02, nz0 + 0.03, 'walnut')
    wood(n, nx0, ny0, nz1 - 0.03, nx1, D - 0.02, nz1, 'walnut')
    wood(n, nx0, ny0, nz0 + 0.03, nx0 + 0.03, D - 0.02, nz1 - 0.03, 'walnut')
    wood(n, nx1 - 0.03, ny0, nz0 + 0.03, nx1, D - 0.02, nz1 - 0.03, 'walnut')
    wood(n, nx0, D - 0.02, nz0, nx1, D - 0.001, nz1, 'walnut')
    bays = []
    xb = [nx0 + 0.03, 1.80, 1.83, 2.55, 2.58, nx1 - 0.03]
    for x in (1.80, 2.55):
        wood(n, x, ny0, nz0 + 0.03, x + 0.03, D - 0.02, nz1 - 0.03, 'walnut')
    for i in range(0, 6, 2):
        bays.append((xb[i], xb[i + 1]))
        wood(n, xb[i], ny0, 1.52, xb[i + 1], D - 0.02, 1.55, 'walnut')
    add('niche_led', box(nx0 + 0.04, ny0 + 0.03, nz1 - 0.036, nx1 - 0.04, ny0 + 0.045, nz1 - 0.031), 'led')
    add('niche_ledoff', box(nx0 + 0.04, ny0 + 0.03, nz1 - 0.036, nx1 - 0.04, ny0 + 0.045, nz1 - 0.031), 'led_off')
    kp.books('nbk0', bays[0][0] + 0.02, ny0 + 0.02, nz0 + 0.03, 14, rng, along='x', depth=0.2, h=(0.20, 0.28))
    kp.books('nbk1', bays[2][0] + 0.25, ny0 + 0.02, nz0 + 0.03, 10, rng, along='x', depth=0.2, h=(0.18, 0.26))
    kp.books('nbk2', bays[1][0] + 0.03, ny0 + 0.02, 1.55, 12, rng, along='x', depth=0.2, h=(0.18, 0.26))
    kp.books('nbk3', bays[2][0] + 0.02, ny0 + 0.02, 1.55, 7, rng, along='x', depth=0.2, h=(0.20, 0.26))
    # small decor in the niche
    ph.model('nvase', 'ceramic_vase_01', at=(2.20, 4.86, nz0 + 0.03), height=0.30, yaw=10)
    kp.boxed('nbox', (bays[2][0] + 0.11, 4.86, nz0 + 0.03), (0.17, 0.18, 0.14), 'check', 'earth', 5)
    add('nframe', box(bays[0][0] + 0.16, 4.95, 1.555, bays[0][0] + 0.46, 4.975, 1.90), 'oak_x')
    m = kp.print_mat('fl_nprint', 'waves', [(236, 228, 210), (150, 176, 196), (204, 150, 120)], 3, tile=(0.3, 0.3), rough=0.8)
    add('nframe', box(bays[0][0] + 0.18, 4.945, 1.575, bays[0][0] + 0.44, 4.95, 1.88), m)
    ph.model('nplant', 'potted_plant_04', at=(bays[2][1] - 0.12, 4.86, 1.55), height=0.26, yaw=40)


# ------------------------------------------------------------------------------------------- steel frame, deck, partition
def build_frame():
    add('post_w', box(0.895, PY0 + 0.015, 0.0, 0.965, PY1 - 0.015, DZ0 + 0.10), 'steel')
    add('post_e', box(3.305, PY0 + 0.015, 0.0, 3.375, PY1 - 0.015, DZ0 + 0.10), 'steel')
    add('beam', box(0.97, PY0 + 0.015, DZ0 + 0.02, 3.30, PY1 - 0.015, DZ1 - 0.03), 'steel')
    for k, x in enumerate((1.55, 2.35, 3.10)):
        add(f'joist{k}', box(x - 0.03, PY1 + 0.005, DZ0 + 0.02, x + 0.03, D - 0.01, DZ1 - 0.03), 'steel')
    edges = [DX0, 1.79, 2.60, W]
    for k in range(3):
        d = f'deck{k}'
        add(d, box(edges[k], PY1, DZ0, edges[k + 1], D, DZ1 - 0.012), 'white_cab')
        add(d, box(edges[k], PY1, DZ1 - 0.012, edges[k + 1], D, DZ1), 'floor')
    add('ldeck', box(0.0, LANDY, DZ0, DX0, D, DZ1 - 0.012), 'white_cab')
    add('ldeck', box(0.0, LANDY, DZ1 - 0.012, DX0, D, DZ1), 'floor')
    wood('tower', 0.0, LANDY, 0.0, DX0, D, DZ0)                                           # cupboard under the landing


def build_partition():
    add('pier', box(PIER[0], PY0, 0.0, PIER[1], LANDY, LZT), 'wall')
    add('part_e', box(AX1, PY0, 0.0, W, PY1, AZ1), 'wall')
    f = 'fascia'
    add(f, box(DX0, PY0, AZ1, W, PY1, DZ1), 'wall')
    for cx, sgn in ((AX0, 1), (AX1, -1)):                                                  # arched corners of the nook opening
        cz = AZ1 - AR
        arc = [(cx + sgn * (AR - AR * math.cos(a)), cz + AR * math.sin(a)) for a in np.linspace(0, math.pi / 2, 10)]
        poly = [(cx, AZ1)] + arc[::-1] if sgn > 0 else [(cx, AZ1)] + arc
        add(f, prism(poly, PY0, PY1), 'wall')
    lf = 'lfront'
    x0, x1, z0, z1 = LW
    add(lf, box(DX0, PY0, DZ1, W, PY1, z0), 'wall')
    add(lf, box(DX0, PY0, z1, W, PY1, LZT), 'wall')
    add(lf, box(DX0, PY0, z0, x0, PY1, z1), 'wall')
    add(lf, box(x1, PY0, z0, W, PY1, z1), 'wall')
    add(lf, prism([(APEX[0], APEX[1]), (DX0, LZT), (W, LZT)], PY0, PY1), 'wall')             # the gable
    # dark-oak gable trim along the sloped top edges (proud of both faces)
    g = 'gable'
    sl = (APEX[1] - LZT) / (APEX[0] - DX0)
    add(g, slab((DX0 - 0.08, LZT - sl * 0.08), (APEX[0], APEX[1]), 0.07, PY0 - 0.035, PY1 + 0.035), 'doak_x')
    add(g, slab((APEX[0], APEX[1]), (W, LZT), 0.07, PY0 - 0.035, PY1 + 0.035), 'doak_x')
    # dark-oak window frame (3 x 2 panes)
    wf, wm = 'lwin', 'lmull'
    fy0, fy1 = PY0 + 0.02, PY1 - 0.02
    m = 'doak_z'
    add(wf, box(x0, fy0, z0, x0 + 0.05, fy1, z1), m)
    add(wf, box(x1 - 0.05, fy0, z0, x1, fy1, z1), m)
    add(wf, box(x0 + 0.05, fy0, z1 - 0.05, x1 - 0.05, fy1, z1), 'doak_x')
    add(wf, box(x0 + 0.05, fy0, z0, x1 - 0.05, fy1, z0 + 0.05), 'doak_x')
    xi0, xi1, zi0, zi1 = x0 + 0.05, x1 - 0.05, z0 + 0.05, z1 - 0.05
    cw = (xi1 - xi0 - 2 * 0.035) / 3
    xm = [xi0 + cw, xi0 + 2 * cw + 0.035]
    zm = (zi0 + zi1) / 2
    for xx in xm:
        add(wm, box(xx, fy0 + 0.005, zi0, xx + 0.035, fy1 - 0.005, zi1), m)
    cells = []
    xs = [xi0, xm[0], xm[0] + 0.035, xm[1], xm[1] + 0.035, xi1]
    for i in range(0, 6, 2):
        add(wm, box(xs[i], fy0 + 0.005, zm - 0.0175, xs[i + 1], fy1 - 0.005, zm + 0.0175), 'doak_x')
        cells += [(xs[i], xs[i + 1], zi0, zm - 0.0175), (xs[i], xs[i + 1], zm + 0.0175, zi1)]
    if BLENDER_RUN and not FL_NOGLASS:
        for k, (a, b, c, d) in enumerate(cells):
            add(f'pane{k}', box(a, 2.9485, c, b, 2.9515, d), 'glass')
    # a slim sill strip under the window (dark oak, the reference's detail)
    add(wf, box(x0 - 0.03, PY0 - 0.03, z0 - 0.025, x1 + 0.03, PY0, z0), 'doak_x')


# ------------------------------------------------------------------------------------------- the loft bed
def build_loft(rng):
    wood('bedbase', 1.30, 3.25, DZ1, 3.10, 4.90, DZ1 + 0.18)
    add('mattress', rbox((2.20, 4.075, DZ1 + 0.28), (1.76, 1.61, 0.20), 0.05, 4), 'mattress')
    cloth('duvet', 1.30, 3.10, 3.20, 4.35, DZ1 + 0.39, DZ1 + 0.20, 0.05, 'duvet', 11, sides=('w', 'e', 's'))
    cloth('throw', 1.32, 3.08, 3.25, 3.62, DZ1 + 0.405, DZ1 + 0.30, 0.04, 'throw', 12, sides=('w', 'e', 's'))
    for k, (cx, m) in enumerate(((1.75, 'pil_white'), (2.65, 'pil_white'), (2.20, 'pil_sage'))):
        y = 4.66 if k < 2 else 4.50
        pillow(f'lpil{k}', (cx, y, DZ1 + 0.52 - (0.04 if k == 2 else 0.0)), (0.62 if k < 2 else 0.46, 0.17, 0.38 if k < 2 else 0.34),
               math.radians(-16), m)
    hb = 'headbd'
    n = 5
    for k in range(n):
        a = 1.36 + k * (1.70 / n)
        b = a + 1.70 / n - 0.012
        r = (b - a) / 2
        poly = [((a + b) / 2, DZ1 + 0.10), (b, DZ1 + 0.10), (b, 3.05)] + \
               [((a + b) / 2 + r * math.cos(t), 3.05 + r * math.sin(t)) for t in np.linspace(0.15, math.pi - 0.15, 9)] + [(a, 3.05), (a, DZ1 + 0.10)]
        add(hb, xform(prism(poly, 0, 0.07), T(0, D - 0.075, 0)), 'headbd')
    # bedside sconce on the north wall (east of the headboard) and a small shelf with books on the west
    add('lsconce', lathe([(0.075, 2.96), (0.055, 3.07), (0.0, 3.07)], 20, (3.25, 4.87)), 'lamp_shade')     # open at the bottom
    add('lsconce', box(3.24, 4.94, 3.06, 3.26, D - 0.001, 3.14), 'brass')
    wood('lshelf', 0.981, 3.40, 2.95, 1.21, 4.20, 2.98)
    kp.books('lbk', 0.99, 3.44, 2.98, 12, rng, along='y', depth=0.2, h=(0.18, 0.25))


# ------------------------------------------------------------------------------------------- storage stairs
DR = {1: (0.03, 0.226), 2: (0.03, 0.48), 3: (0.03, 0.737), 4: (0.03, 0.99)}


def build_stairs(rng):
    for k in range(1, NR):
        y0, y1, zt = stair_y(k)
        s = f'stair{k}'
        if k in DR:
            dz0, dz1 = DR[k]
            cy0, cy1 = y0 + 0.03, y1 - 0.03
            wood(s, 0.0, y0, 0.0, 0.28, y1, zt)                                   # solid back part
            wood(s, 0.28, y0, 0.0, SX1, y1, dz0)                                  # bottom band
            wood(s, 0.28, y0, dz1, SX1, y1, zt)                                   # top band (the tread)
            wood(s, 0.28, y0, dz0, SX1, cy0, dz1)                                 # south band
            wood(s, 0.28, cy1, dz0, SX1, y1, dz1)                                 # north band
            d = f'sdr{k}'
            add(d, box(SX1 - 0.030, cy0 + 0.003, dz0 + 0.003, SX1 - 0.005, cy1 - 0.003, dz1 - 0.003), 'oak_y')   # front, recessed 5 mm
            add(d, box(0.30, cy0 + 0.010, dz0 + 0.004, SX1 - 0.030, cy1 - 0.010, dz0 + 0.016), 'white_in')
            add(d, box(0.30, cy0 + 0.010, dz0 + 0.016, SX1 - 0.030, cy0 + 0.022, dz1 - 0.04), 'white_in')
            add(d, box(0.30, cy1 - 0.022, dz0 + 0.016, SX1 - 0.030, cy1 - 0.010, dz1 - 0.04), 'white_in')
            add(d, box(0.30, cy0 + 0.022, dz0 + 0.016, 0.312, cy1 - 0.022, dz1 - 0.04), 'white_in')
            knob(d, (SX1 - 0.005, (cy0 + cy1) / 2, dz1 - 0.07), '+x')
            c = f'sdc{k}'
            zb = dz0 + 0.016
            ym = (cy0 + cy1) / 2
            if k == 1:
                for j, (x, m) in enumerate(((0.43, 'shoe_white'), (0.66, 'shoe_rose'))):
                    shoe(c, x, ym - 0.05, zb, m, -math.pi / 2)
                    shoe(c, x, ym + 0.05, zb, m, -math.pi / 2)
            elif k == 2:
                for j, (x, m, rr) in enumerate(((0.40, 'toy_red', 0.07), (0.56, 'toy_blue', 0.06), (0.72, 'toy_yellow', 0.065))):
                    add(c, ellipsoid((x, ym, zb + rr), (rr, rr, rr), 14), m)
                for j, (x, m) in enumerate(((0.40, 'toy_green'), (0.58, 'toy_orange'), (0.75, 'toy_pink'))):
                    add(c, rbox((x, ym - 0.03, zb + 0.20), (0.08, 0.08, 0.08), 0.012, 3), m)
                    add(c, rbox((x + 0.02, ym + 0.04, zb + 0.19), (0.07, 0.07, 0.07), 0.012, 3), 'toy_white' if j % 2 else 'toy_blue')
            elif k == 3:
                for lvl in range(2):
                    for j in range(3):
                        kp.boxed(c, (0.40 + j * 0.16, ym, zb + lvl * 0.30), (0.14, 0.20, 0.28 if lvl == 0 else 0.24),
                                 ['stripes', 'geo', 'dots'][(j + lvl) % 3], ['pastel', 'fresh', 'kids'][(j + 2 * lvl) % 3], 120 + lvl * 3 + j)
            else:
                add(d, box(0.312, cy0 + 0.022, 0.50, SX1 - 0.030, cy1 - 0.022, 0.515), 'white_in')        # inner shelf
                cols = [(222, 104, 84), (60, 120, 190), (244, 244, 240), (150, 180, 140), (236, 196, 90), (120, 92, 140)]
                for lvl, z0 in enumerate((zb, 0.515)):
                    for j in range(2):
                        kp.folded(c, 0.45 + j * 0.24, ym, z0, (0.22, 0.20, 0.035), cols[(j + lvl * 2):] + cols[:(j + lvl * 2)], 9 if lvl == 0 else 8,
                                  rng, axis='y', prints=['stripes', None, 'dots', None] if j == 0 else None)
        else:
            wood(s, 0.0, y0, 0.0, SX1, y1, zt)


# ------------------------------------------------------------------------------------------- south wall: media cabinet, screen, projector
def build_south(rng):
    x0, x1, z0, z1, dp = MC
    c = 'mcab'
    add(c, box(x0, 0.0, z0, x1, dp, z0 + 0.025), 'white_cab')
    add(c, box(x0, 0.0, z1 - 0.025, x1, dp, z1), 'white_cab')
    add(c, box(x0, 0.0, z0 + 0.025, x0 + 0.02, dp, z1 - 0.025), 'white_cab')
    add(c, box(x1 - 0.02, 0.0, z0 + 0.025, x1, dp, z1 - 0.025), 'white_cab')
    bw = (x1 - x0 - 0.04) / 3
    for k in (1, 2):
        xx = x0 + 0.02 + k * bw
        add(c, box(xx - 0.01, 0.0, z0 + 0.025, xx + 0.01, dp - 0.02, z1 - 0.025), 'white_in')
    add(c, box(x0 + 0.02, 0.0, z0 + 0.025, x1 - 0.02, 0.012, z1 - 0.025), 'white_in')
    wood(c, x0 - 0.01, -0.0, z1, x1 + 0.01, dp + 0.012, z1 + 0.03)                       # oak top
    for k in range(3):
        a = x0 + 0.02 + k * bw + (0.01 if k else 0.0)
        b = x0 + 0.02 + (k + 1) * bw - (0.01 if k < 2 else 0.0)
        add(f'mdoor{k}', box(a + 0.003, dp - 0.018, z0 + 0.028, b - 0.003, dp - 0.004, z1 - 0.028), 'oak_x')
        add(f'mdoor{k}', box((a + b) / 2 - 0.10, dp - 0.004, z1 - 0.07, (a + b) / 2 + 0.10, dp + 0.004, z1 - 0.058), 'brass')
        mc = f'mcc{k}'
        zb = z0 + 0.025
        if k == 0:
            for j in range(5):
                kp.boxed(mc, (a + 0.08 + j * 0.135, 0.19, zb), (0.12, 0.17, 0.30), ['geo', 'stripes', 'confetti', 'dots', 'waves'][j],
                         ['kids', 'snack', 'fresh', 'berry', 'pastel'][j], 200 + j, yaw=0)
        elif k == 1:
            kp.books(mc, a + 0.04, 0.10, zb, 16, rng, along='x', depth=0.22, h=(0.22, 0.31))
        else:
            for j, m in enumerate(('lid_blue', 'lid_pink', 'lid_green')):
                cx = a + 0.13 + j * 0.25
                add(mc, rbox((cx, 0.19, zb + 0.11), (0.22, 0.28, 0.22), 0.02, 3), 'tub')
                add(mc, rbox((cx, 0.19, zb + 0.225), (0.226, 0.286, 0.02), 0.008, 3), m)
    # projector screen: housing, cloth, bottom bar, the picture
    sx0, sx1, sb, st = SCR
    add('housing', rbox(((sx0 + sx1) / 2, 0.075, st + 0.06), (sx1 - sx0 + 0.16, 0.12, 0.10), 0.03, 4), 'housing')
    add('screen', box(sx0, 0.072, sb, sx1, 0.076, st), 'screen')
    for b in (box(sx0, 0.0762, sb, sx0 + 0.04, 0.0772, st), box(sx1 - 0.04, 0.0762, sb, sx1, 0.0772, st),
              box(sx0 + 0.04, 0.0762, sb, sx1 - 0.04, 0.0772, sb + 0.04), box(sx0 + 0.04, 0.0762, st - 0.05, sx1 - 0.04, 0.0772, st)):
        add('screen', b, 'blackm')                                                       # masking border
    add('sbar', rbox(((sx0 + sx1) / 2, 0.074, sb - 0.012), (sx1 - sx0 + 0.02, 0.022, 0.024), 0.008, 3), 'housing')
    add('scrimg', box(sx0 + 0.05, 0.0765, sb + 0.05, sx1 - 0.05, 0.0775, st - 0.06), 'screen_img')
    # a knitted pouf in front of the screen and a basket with a throw
    rk.mat('pouf', tex=5, col=srgb(204, 120, 92), p=(2, 0.02))
    add('pouf', lathe([(0, 0.0), (0.22, 0.0), (0.25, 0.06), (0.255, 0.20), (0.25, 0.34), (0.22, 0.39), (0.0, 0.40)], 28, POUF), 'pouf')
    rk.mat('basket', tex=5, col=srgb(196, 170, 130), p=(2, 0.012))
    add('basket', lathe([(0, 0.0), (0.16, 0.0), (0.19, 0.30), (0.17, 0.30), (0.145, 0.02), (0, 0.02)], 24, BASKET), 'basket')
    add('bthrow', ellipsoid((BASKET[0], BASKET[1], 0.30), (0.15, 0.13, 0.07), 14), 'throw')
    add('bthrow', xform(rbox((0, 0, 0), (0.16, 0.05, 0.26), 0.02, 3), T(BASKET[0] + 0.12, BASKET[1] - 0.05, 0.20) @ R('y', 0.35)), 'throw')
    # projector on a little shelf on the fascia, facing south
    p = 'proj'
    px = 2.15
    add(p, box(px - 0.13, PY0 - 0.22, 2.02, px + 0.13, PY0 - 0.001, 2.035), 'white_cab')
    add(p, rbox((px, PY0 - 0.12, 2.085), (0.24, 0.20, 0.10), 0.02, 3), 'housing')
    add(p, xform(lathe(rprof(0.032, 0.0, 0.02, 0.006, 3), 20), T(px - 0.05, PY0 - 0.22, 2.09) @ R('x', math.pi / 2)), 'blackm')


# ------------------------------------------------------------------------------------------- window desk, chair, rug, photo wall
def build_desk(rng):
    x0, x1, y0, y1, zt = DESK
    d = 'desk'
    add(d, box(x0, y0, zt - 0.03, x1, y1, zt), 'marble')
    wood(d, x0 + 0.02, y0 + 0.02, 0.0, x1 - 0.03, y0 + 0.05, zt - 0.03)                    # slim leg panel (south)
    py0 = y1 - 0.40                                                                         # pedestal y py0..y1
    wood(d, x0 + 0.02, py0, 0.0, x1 - 0.03, py0 + 0.02, zt - 0.03)
    wood(d, x0 + 0.02, y1 - 0.02, 0.0, x1 - 0.03, y1, zt - 0.03)
    wood(d, x0 + 0.06, py0 + 0.02, 0.0, x1 - 0.03, y1 - 0.02, 0.03)
    wood(d, x0 + 0.06, py0 + 0.02, 0.45, x1 - 0.03, y1 - 0.02, 0.47)
    add(d, box(x1 - 0.05, py0 + 0.02, 0.03, x1 - 0.03, y1 - 0.02, zt - 0.03), 'white_in')
    dd, dc = 'ddr', 'ddc'
    add(dd, box(x0 + 0.025, py0 + 0.025, 0.475, x0 + 0.05, y1 - 0.025, zt - 0.035), 'oak_y')
    add(dd, box(x0 + 0.05, py0 + 0.03, 0.48, x1 - 0.06, y1 - 0.03, 0.49), 'white_in')
    add(dd, box(x0 + 0.05, py0 + 0.03, 0.49, x1 - 0.06, py0 + 0.04, 0.68), 'white_in')
    add(dd, box(x0 + 0.05, y1 - 0.04, 0.49, x1 - 0.06, y1 - 0.03, 0.68), 'white_in')
    add(dd, box(x0 + 0.015, (py0 + y1) / 2 - 0.08, 0.64, x0 + 0.025, (py0 + y1) / 2 + 0.08, 0.652), 'brass')
    for j, (m, xx) in enumerate((('toy_blue', 2.95), ('toy_yellow', 3.05), ('toy_red', 3.15))):
        add(dc, rbox((xx, (py0 + y1) / 2 - 0.05, 0.505), (0.07, 0.20, 0.03), 0.005, 3), m)                   # notebooks
    kp.boxed(dc, (3.18, (py0 + y1) / 2 + 0.08, 0.49), (0.12, 0.10, 0.06), 'dots', 'berry', 7)
    add(dc, tube([(2.92, (py0 + y1) / 2 + 0.09, 0.50), (3.06, (py0 + y1) / 2 + 0.13, 0.50)], 0.005, 6), 'toy_yellow')
    # desk items
    ph.model('dlamp', 'desk_lamp_arm_01', at=(3.22, 1.95, zt), height=0.46, yaw=200)
    ph.model('dplant', 'potted_plant_04', at=(3.22, 0.90, zt), height=0.30, yaw=30)
    l = 'laptop'
    add(l, rbox((3.02, 1.32, zt + 0.008), (0.24, 0.33, 0.014), 0.006, 3), 'laptop')
    lid = xform(rbox((0, 0, 0.11), (0.012, 0.33, 0.22), 0.006, 3), T(3.14, 1.32, zt + 0.014) @ R('y', math.radians(12)))
    add(l, lid, 'laptop')
    add(l, xform(box(-0.0075, -0.15, 0.015, -0.0060, 0.15, 0.205), T(3.14, 1.32, zt + 0.014) @ R('y', math.radians(12))), 'lscreen')
    m = 'mug'
    add(m, lathe([(0, 0), (0.038, 0), (0.040, 0.095), (0.036, 0.095), (0.034, 0.008), (0, 0.008)], 20, (3.20, 1.62)), 'ceramic')
    zz = zt
    for h, mm in ((0.025, 'toy_blue'), (0.03, 'mat_white'), (0.022, 'toy_green')):
        add('dbooks', rbox((3.18, 1.12, zz + h / 2), (0.18, 0.24, h), 0.004, 3), mm)
        zz += h + 0.001
    # chair: upholstered seat, oak legs, a curved back
    ch = 'chair'
    cx, cy = CHAIR
    add(ch, rbox((cx, cy, 0.44), (0.44, 0.44, 0.07), 0.03, 4), 'chair_seat')
    for sx in (-1, 1):
        for sy in (-1, 1):
            add(ch, tube([(cx + sx * 0.17, cy + sy * 0.17, 0.0), (cx + sx * 0.18, cy + sy * 0.18, 0.41)], 0.016, 8), 'oak_z')
    for sy in (-1, 1):
        add(ch, tube([(cx - 0.20, cy + sy * 0.17, 0.41), (cx - 0.22, cy + sy * 0.17, 0.80)], 0.013, 8), 'oak_z')
    add(ch, rbox((cx - 0.215, cy, 0.74), (0.04, 0.42, 0.13), 0.02, 3), 'oak_y')
    # rug: strips that unroll along +x, plus the roll
    x0, x1, y0, y1 = RUG
    m = kp.print_mat('fl_rug', 'stripes', [(236, 230, 216), (176, 190, 158), (214, 170, 148), (160, 180, 204)], 2, tile=(0.8, 0.8), rough=0.95,
                     weave='hessian_230')
    NS = 10
    for i in range(NS):
        a = x0 + (x1 - x0) * i / NS
        b = x0 + (x1 - x0) * (i + 1) / NS
        add(f'rug{i}', box(a, y0, 0.0, b, y1, 0.012), m)
    add('rugroll', tube([(x0, y0, 0.05), (x0, y1, 0.05)], 0.05, 16), m)
    # photo wall on the west wall (abstract prints only)
    frames = [(0.42, 1.25, 0.40, 0.52, 'waves'), (0.92, 1.38, 0.34, 0.42, 'leaves'), (0.40, 1.85, 0.32, 0.40, 'geo'),
              (0.84, 1.88, 0.42, 0.30, 'dots'), (1.36, 1.30, 0.30, 0.38, 'stripes'), (1.34, 1.80, 0.34, 0.44, 'check')]
    pals = [[(236, 226, 206), (150, 176, 198), (210, 150, 120)], [(240, 236, 226), (120, 150, 110), (196, 210, 180)],
            [(232, 222, 204), (196, 120, 90), (90, 120, 160)], [(244, 240, 232), (220, 170, 90), (110, 150, 196)],
            [(236, 232, 220), (160, 120, 150), (230, 190, 170)], [(240, 236, 228), (150, 168, 130), (220, 200, 160)]]
    for k, (yc, zc, w, h, kind) in enumerate(frames):
        f = f'photo{k}'
        y0_, y1_, z0_, z1_ = yc - w / 2, yc + w / 2, zc - h / 2, zc + h / 2
        wood(f, 0.0, y0_, z0_, 0.028, y0_ + 0.022, z1_, 'oak' if k % 2 else 'doak')
        wood(f, 0.0, y1_ - 0.022, z0_, 0.028, y1_, z1_, 'oak' if k % 2 else 'doak')
        wood(f, 0.0, y0_ + 0.022, z0_, 0.028, y1_ - 0.022, z0_ + 0.022, 'oak' if k % 2 else 'doak')
        wood(f, 0.0, y0_ + 0.022, z1_ - 0.022, 0.028, y1_ - 0.022, z1_, 'oak' if k % 2 else 'doak')
        add(f, box(0.0, y0_ + 0.022, z0_ + 0.022, 0.012, y1_ - 0.022, z1_ - 0.022), 'mat_white')
        pm = kp.print_mat(f'fl_photo{k}', kind, pals[k], k + 3, tile=(w * 0.8, h * 0.8), rough=0.7)
        add(f, box(0.012, y0_ + 0.06, z0_ + 0.06, 0.014, y1_ - 0.06, z1_ - 0.06), pm)


# ------------------------------------------------------------------------------------------- people
WOMAN = None
MAN = None


def build_people():
    global WOMAN, MAN
    w = fg.Person('woman', 'woman', look=dict(top=(214, 120, 104), bottom=(236, 234, 228), hair=(124, 86, 58), hair_style='bun'))
    WOMAN = w.build('stand', at=(1.6, 0.5, 60))
    m = fg.Person('man', 'man', look=dict(top=(92, 128, 178), bottom=(196, 176, 140), hair=(46, 36, 30), hair_style='short', print='stripes'))
    MAN = m.build('stand', at=(2.6, 0.8, 0))
    # a fuller short haircut: the kit's 12 mm shell reads as bald at phone size (built on the head piece, rides it)
    P_ = np.concatenate([q[0].reshape(-1, 3) for q in rk.INST['man_head'] if q[2] == rk.MATIDX['man_skin']])
    lo, hi = P_.min(0), P_.max(0)
    c = (lo + hi) / 2
    rad = ((hi[0] - lo[0]) / 2 / 1.07, (hi[1] - lo[1]) / 2 / 1.05, (hi[2] - lo[2]) / 2)
    add('man_head', fg._hair_shell((c[0], c[1] - 0.004, c[2] + 0.006), rad, 52, 118, 1.6, 0.026), 'man_hair')


def build():
    rng = np.random.default_rng(24)
    materials()
    rk.mat('kit_sole', col=srgb(236, 234, 230), rough=0.6)
    build_shell()
    build_frame()
    build_partition()
    build_platform(rng)
    build_loft(rng)
    build_stairs(rng)
    build_south(rng)
    build_desk(rng)
    build_people()
    rk.add('clock', rk.box(-2.0, -2.0, -2.9, -1.99, -1.99, -2.89), 'studio')        # carries t to lights()
    realkit_looks()


def realkit_looks():
    """Poly Haven textures on the room's own materials (Blender only; the preview keeps plain colours)."""
    oak = srgb(206, 170, 126)
    ph.texture('floor', 'laminate_floor_02', rot=90, tint=srgb(214, 184, 146), tint_amount=0.75, rough=0.9)
    for i, ax in enumerate('xyz'):
        ph.texture(f'oak_{ax}', 'oak_veneer_01', tile=0.9, tint=oak, tint_amount=0.85, grain=i, rough=0.85, normal=0.6)
        ph.texture(f'walnut_{ax}', 'oak_veneer_01', tile=0.9, tint=srgb(116, 80, 56), tint_amount=0.9, grain=i, rough=0.8, normal=0.6)
        ph.texture(f'doak_{ax}', 'oak_veneer_01', tile=0.9, tint=srgb(118, 74, 46), tint_amount=0.9, grain=i, rough=0.7, normal=0.5)
    ph.texture('wall', 'white_plaster_02', tile=1.6, tint=rk.MATS[rk.MATIDX['wall']][1:4], detail=0.18, normal=0.35)
    ph.texture('pouf', 'knitted_fleece', tile=0.12, tint=rk.MATS[rk.MATIDX['pouf']][1:4], detail=0.8, normal=1.2)
    ph.texture('basket', 'hessian_230', tile=0.12, tint=rk.MATS[rk.MATIDX['basket']][1:4], detail=0.9, normal=1.3)
    ph.texture('sofa', 'velour_velvet', tile=0.28, tint=rk.MATS[rk.MATIDX['sofa']][1:4], detail=0.6, normal=0.8)
    ph.shade('sofa', sheen=0.5)
    ph.texture('sofa_d', 'velour_velvet', tile=0.28, tint=rk.MATS[rk.MATIDX['sofa_d']][1:4], detail=0.6, normal=0.8)
    ph.shade('sofa_d', sheen=0.5)
    for m, tex, tile in (('duvet', 'rough_linen', 0.22), ('mattress', 'cotton_jersey', 0.15), ('throw', 'knitted_fleece', 0.2),
                         ('pil_white', 'rough_linen', 0.2), ('pil_sage', 'rough_linen', 0.2), ('headbd', 'velour_velvet', 0.28),
                         ('chair_seat', 'rough_linen', 0.25), ('screen', 'cotton_jersey', 0.3)):
        ph.texture(m, tex, tile=tile, tint=rk.MATS[rk.MATIDX[m]][1:4], detail=0.5, normal=0.8)
        ph.shade(m, sheen=0.35)
    ph.image('screen_img', screen_png(), tile=(SCR[1] - SCR[0] - 0.10, SCR[3] - SCR[2] - 0.11),
             centre=((SCR[0] + SCR[1]) / 2, (SCR[2] + SCR[3]) / 2 - 0.005), rough=0.9)
    ph.shade('glass', glass=True)
    ph.credits(HERE)


# ------------------------------------------------------------------------------------------- camera
def P(x, y, z, yaw, pitch, vf=80.0):
    return dict(pos=(x, y, z), yaw=yaw, pitch=pitch, vf=vf)


HOLDS = [  # (t0, t1, (start, end)); t1 = the next t0: hard cuts, except the eased swing into the final wide
    (0.00, 2.65, (P(0.95, 0.35, 0.75, 32.0, 20.0, 94.0), P(1.20, 0.80, 0.85, 22.0, 24.0, 92.0))),      # S1 hook
    (2.65, 5.35, (P(2.25, 1.15, 3.15, -2.0, -20.0, 80.0), P(1.95, 1.55, 3.45, -22.0, -30.0, 80.0))),   # S2 high: the deck slams in
    (5.35, 6.55, (P(3.00, 0.55, 2.40, -22.0, 8.0, 86.0), P(2.80, 0.85, 2.60, -30.0, 6.0, 84.0))),      # S3a the partition flies in (3/4)
    (6.55, 8.85, (P(1.70, 1.00, 3.00, 14.0, 2.0, 80.0), P(2.70, 1.10, 3.05, -14.0, 4.0, 80.0))),       # S3b loft bed, glazing
    (8.85, 10.60, (P(2.45, 1.35, 1.25, -58.0, -8.0, 80.0), P(2.30, 2.30, 1.85, -112.0, -16.0, 80.0))),  # S4a stair blocks
    (10.60, 13.35, (P(2.20, 1.40, 1.70, -58.0, -36.0, 74.0), P(2.05, 2.40, 1.85, -112.0, -38.0, 74.0))),  # S4b stair drawers
    (13.35, 16.15, (P(1.60, 1.20, 0.85, 20.0, 8.0, 80.0), P(2.60, 1.75, 0.80, -16.0, 6.0, 80.0))),     # S5a niche, sofa
    (16.15, 19.55, (P(3.20, 1.65, 1.40, -38.0, -34.0, 80.0), P(3.02, 1.95, 1.30, -48.0, -34.0, 80.0))),  # S5b the drawers (wow), thumbnail angle
    (19.55, 22.85, (P(2.60, 2.45, 0.95, -128.0, 0.0, 80.0), P(2.00, 2.20, 1.05, -170.0, 4.0, 80.0))),   # S6 screen, pouf
    (22.85, 26.45, (P(1.05, 0.95, 1.25, 60.0, -8.0, 80.0), P(1.45, 1.10, 1.30, 90.0, -12.0, 80.0))),   # S7 desk, woman
    (26.45, 29.95, (P(1.00, 0.55, 1.55, 26.0, -10.0, 80.0), P(1.25, 0.95, 1.45, -2.0, -8.0, 80.0))),   # S8 the man, sofa
    (29.95, 31.85, (P(1.75, 1.85, 0.85, 190.0, -12.0, 72.0), P(1.40, 1.70, 0.85, 166.0, -14.0, 72.0))), # S9a cabinet doors
    (31.85, 33.55, (P(1.55, 0.35, 1.60, -60.0, 0.0, 76.0), P(1.35, 0.75, 1.65, -92.0, 0.0, 76.0))),    # S9b photo wall
    (33.85, 36.00, (P(0.75, 0.12, 2.30, 32.0, -6.0, 100.0), P(0.90, 0.35, 2.10, 28.0, -4.0, 98.0))),    # S10 final wide (echoes frame 1)
]
DUR = 36.0
if REST and os.environ.get('FL_TEST'):                # extra probe poses: FL_TEST="x,y,z,yaw,pitch,vf;..."
    for q in os.environ['FL_TEST'].split(';'):
        v = [float(a) for a in q.split(',')]
        HOLDS.append((0, 1, (P(*v), P(*v))))
if REST:
    DUR = float(len(HOLDS))


def hold_camera_v(holds, lift=2.0, final_lift=3.0, rest=False):
    """camkit.hold_camera plus a per-pose vfov that glides in a hold and follows the swing's ease."""
    if rest:
        def cam_rest(t):
            i = min(len(holds) - 1, int(t))
            c = dict(holds[i][2][1 if REST_END else 0]); c['vfov'] = c.pop('vf')
            return c
        return cam_rest
    base = ck.hold_camera([h[:3] for h in holds], vfov=80.0, lift=lift, final_lift=final_lift, rest=False)

    def vfov(t):
        for i, (t0, t1, st) in enumerate(holds):
            v0, v1 = st[0]['vf'], st[1]['vf']
            if t < t1 or i == len(holds) - 1:
                return v0 + (v1 - v0) * min(1.0, max(0.0, (t - t0) / (t1 - t0)))
            n0 = holds[i + 1][0]
            if t < n0:
                u = (t - t1) / (n0 - t1)
                w = 1 - (1 - u) ** 3 if i + 1 == len(holds) - 1 else smooth(u)
                return v1 + (holds[i + 1][2][0]['vf'] - v1) * w
        return holds[-1][2][1]['vf']

    def camera(t):
        c = dict(base(t)); c['vfov'] = vfov(t); return c
    return camera


if not REST:                                          # 0.2 s whip swings between shots (they measure as motion; cuts don't)
    HOLDS = [(t0, (t1 - 0.2 if i + 1 < len(HOLDS) and abs(HOLDS[i + 1][0] - t1) < 1e-6 else t1), st)
             for i, (t0, t1, st) in enumerate(HOLDS)]
camera = hold_camera_v(HOLDS, rest=REST)


# ------------------------------------------------------------------------------------------- lights (fixed slots)
LSKY = (9.0, 9.5, 10.4)
LSUN = (60000.0, 56000.0, 49000.0)
LCEIL = (1.4, 1.4, 1.42)
LFRONT = (1.3, 1.3, 1.32)
LNOOK = (4.4, 4.4, 4.48)
LNLED = (60.0, 52.0, 40.0)
LLOFT = (2.6, 2.6, 2.62)
LSCON = (300.0, 250.0, 190.0)
LSTAIR = (1.2, 1.2, 1.22)
LLAMP = (120.0, 104.0, 80.0)
LPROJ = (900.0, 900.0, 920.0)
LWEST = (1.0, 1.0, 1.02)
LDRAW = (2.4, 2.4, 2.42)
LMC = (2.0, 2.0, 2.02)
LSDR = (2.0, 2.0, 2.02)
SUN_FAR, SUN_GAIN = 40.0, 3.5
T_NLED = 13.90
T_LAMP = 23.95
T_PROJ = 21.05
T_SCON = 7.10


def ramp(t, on, off=1e9, r=0.08):
    return c01((t - on) / r) * (1 - c01((t - off) / r))


def lights(mats4, vis):
    t = float(mats4['clock'][0, 3]) if 'clock' in mats4 else 0.0
    k = lambda L, f: tuple(v * f for v in L)
    on = (lambda t_, tt, off=1e9, r=0.08: 1.0) if REST else ramp
    Ls = []
    Ls.append(rect_light((W + 0.12, WY0, WZ0), (0, 0, WZ1 - WZ0), (0, WY1 - WY0, 0), LSKY, always=1))           # 0 sky (-x)
    dsun = SUN_FAR if BLENDER_RUN else 3.0                  # Blender: far away, so the rays through the blinds run parallel
    sc = np.array([W + 0.12, (WY0 + WY1) / 2, (WZ0 + WZ1) / 2]) - SUN_DIR * dsun
    Ls.append(spot_rect(tuple(sc), tuple(SUN_DIR), 0.06 * dsun / 3.0, k(LSUN, SUN_GAIN if BLENDER_RUN else 1.0), 0.0))  # 1 sun (area grows with distance: same power per m2)
    Ls.append(rect_light((0.20, 0.20, H - 0.01), (0, 2.6, 0), (3.0, 0, 0), LCEIL))                             # 2 ceiling fill (-z)
    Ls.append(rect_light((0.20, 0.03, 0.30), (0, 0, 2.2), (3.0, 0, 0), LFRONT))                                # 3 front fill (+y)
    Ls.append(rect_light((1.05, PY1 + 0.05, DZ0 - 0.01), (0, 1.60, 0), (2.30, 0, 0), LNOOK))                   # 4 nook fill (-z)
    Ls.append(rect_light((1.09, 4.79, 2.012), (0, 0.04, 0), (2.20, 0, 0), k(LNLED, on(t, T_NLED))))           # 5 niche LED (-z)
    Ls.append(rect_light((1.10, 3.10, H - 0.01), (0, 1.80, 0), (2.20, 0, 0), LLOFT))                           # 6 loft ceiling (-z)
    Ls.append(sphere_light((3.25, 4.86, 3.02), 0.02, k(LSCON, on(t, T_SCON))))                                 # 7 loft sconce
    Ls.append(rect_light((2.40, 1.50, 0.20), (0, 0, 1.8), (0, 1.6, 0), LSTAIR))                                # 8 stair fill (-x)
    Ls.append(sphere_light((3.05, 1.80, 1.12), 0.02, k(LLAMP, on(t, T_LAMP))))                                 # 9 desk lamp
    pc = np.array([2.10, PY0 - 0.23, 2.09])
    aim = np.array([(SCR[0] + SCR[1]) / 2, 0.08, (SCR[2] + SCR[3]) / 2]) - pc
    Ls.append(spot_rect(tuple(pc), tuple(aim), 0.04, k(LPROJ, on(t, T_PROJ, 1e9, 0.4)), 40.0))                  # 10 projector
    Ls.append(rect_light((0.06, 0.20, 0.40), (0, 1.35, 0), (0, 0, 2.0), LWEST))                                 # 11 west fill (+x)
    Ls.append(rect_light((1.00, 1.30, 0.30), (0, 0, 0.6), (2.35, 0, 0), k(LDRAW, on(t, 16.2, 19.4, 0.3))))      # 12 drawer fill (+y)
    Ls.append(rect_light((MC[0] + 0.05, 0.04, MC[3] - 0.03), (0, MC[4] - 0.08, 0), (MC[1] - MC[0] - 0.1, 0, 0),
                         k(LMC, on(t, 30.2, 31.6, 0.15))))                                                       # 13 media cabinet (-z)
    Ls.append(rect_light((0.95, 1.60, 1.60), (0, 1.2, 0), (0.6, 0, 0), k(LSDR, on(t, 10.9, 13.2, 0.2))))        # 14 stair drawers (-z)
    return Ls


BLENDER = dict(
    exposure=-1.50,
    shutter=0.3,
    persistent=False,
    look='AgX - Medium High Contrast',
    separate=['backdrop', 'ground'],
    fill_lights=[2, 3, 4, 6, 8, 11, 12, 13, 14],
    wood_scale=(55.0, 1.6),
    bake_rect={'backdrop': (-6.0, 11.0, -5.0, 9.0)},
    bake_px={'backdrop': 0.010, 'floor': 0.0015},
    geo_bevel=0.004,
    geo_bevel_skip=('woman_', 'man_', 'room', 'floor', 'ground', 'backdrop', 'pane'),
    transparent_bounces=4,
)

if os.environ.get('FL_NOBEVEL') == '1':                # speed tests
    BLENDER.pop('geo_bevel')

# ------------------------------------------------------------------------------------------- motion helpers
def smoother(u):
    u = c01(u)
    return u * u * u * (u * (6 * u - 15) + 10)


def slide_mv(t, t0, t1, t2, t3, off, ease_out=eoc, ease_in=smooth):
    """Offset of a drawer: out over t0..t1, held, back in over t2..t3 (with a small settle)."""
    off = np.array(off, float)
    if t < t0:
        return np.zeros(3)
    if t < t1:
        return off * ease_out((t - t0) / (t1 - t0))
    if t < t2:
        return off
    if t < t3:
        return off * (1 - ease_in((t - t2) / (t3 - t2)))
    tau = t - t3
    return off / (np.linalg.norm(off) + 1e-9) * 0.004 * math.exp(-tau / 0.05) * math.sin(2 * math.pi * tau / 0.12)


def fl_trap(t, t0, t1, r=0.12):
    """Time warp: constant speed between t0 + r and t1 - r, eased in and out over r s at the ends only."""
    Tt = t1 - t0; r = min(r, Tt / 2.01); kk = Tt / (Tt - r); x = min(max(t - t0, 0.0), Tt)
    if x < r:
        return t0 + kk * x * x / (2 * r)
    if x > Tt - r:
        return t1 - kk * (Tt - x) ** 2 / (2 * r)
    return t0 + kk * (x - r / 2)


def fl_path(t0, t1, pts, gait, stride, r=0.12):
    """Walk through pts [(x, y), ...] at constant speed between t0 and t1. Returns (pose_fn, at_fn); yaw follows travel."""
    Pp = np.array(pts, float)
    seg = np.linalg.norm(np.diff(Pp, axis=0), axis=1)
    cum = np.concatenate([[0.0], np.cumsum(seg)])
    ts = t0 + (t1 - t0) * cum / cum[-1]

    def pos(t):
        w = fl_trap(t, t0, t1, r)
        return np.array([np.interp(w, ts, Pp[:, 0]), np.interp(w, ts, Pp[:, 1])]), float(np.interp(w, ts, cum))

    def at_fn(t):
        p = pos(t)[0]; d = pos(min(t1, t + 0.08))[0] - pos(max(t0, t - 0.08))[0]
        if np.linalg.norm(d) < 1e-5:
            d = Pp[-1] - Pp[-2] if t >= t1 else Pp[1] - Pp[0]
        return (float(p[0]), float(p[1]), math.degrees(math.atan2(d[0], d[1])))

    def pose_fn(t):
        d = pos(t)[1]
        return gait(d / (2 * stride), fg.c01(min(d, cum[-1] - d) / (0.5 * stride)))
    return pose_fn, at_fn


def fl_track(keys, ease=smooth, yaw_index=None):
    """keys [(t, value)], value a number, tuple or function of t; eased between keys, held outside."""
    keys = sorted(keys, key=lambda kk: kk[0])

    def val(i, t):
        v = keys[i][1]
        return v(t) if callable(v) else v

    def f(t):
        if t <= keys[0][0]:
            return val(0, t)
        for i in range(len(keys) - 1):
            ta, tb = keys[i][0], keys[i + 1][0]
            if t < tb:
                a, b = val(i, t), val(i + 1, t)
                u = ease((t - ta) / (tb - ta)) if tb > ta else 1.0
                if isinstance(a, tuple):
                    out = []
                    for j, (x, y) in enumerate(zip(a, b)):
                        if j == yaw_index:
                            out.append(x + ((y - x + 180) % 360 - 180) * u)
                        else:
                            out.append(x + (y - x) * u)
                    return tuple(out)
                return a + (b - a) * u
        return val(len(keys) - 1, t)
    return f


class Actor:
    """A figure driven by pose(t), at(t) = (x, y, yaw), floor(t), seat(t), w(t) (0 standing on floor .. 1 seated)."""
    def __init__(self, fig, pose, at, floor=0.0, seat=0.5, w=0.0, visible=True):
        self.fig, self.pose, self.at, self.floor, self.seat, self.w, self.visible = fig, pose, at, floor, seat, w, visible
        self.cache = {}

    def v(self, x, t):
        return x(t) if callable(x) else x

    def state(self, t):
        if t in self.cache:
            return self.cache[t]
        q = self.pose(t); a = self.at(t); fl = self.v(self.floor, t); w = self.v(self.w, t)
        Mf = self.fig.root(q, a, fl)
        if w > 1e-4:
            Ms = self.fig.root(q, a, fl, self.v(self.seat, t))
            Mf = Mf.copy(); Mf[2, 3] = (1 - w) * Mf[2, 3] + w * Ms[2, 3]
        out = (q, Mf, self.fig.fk(q, Mf))
        if len(self.cache) > 200:
            self.cache.clear()
        self.cache[t] = out
        return out

    def animate(self, tl):
        self.fig.animate(tl, pose=lambda t: self.state(t)[0], M=lambda t: self.state(t)[1], visible=self.visible)


FLP = dict(
    fl_type=dict(fg.POSES['sit_desk'], sh_l=50, sh_r=54, elbow_l=80, elbow_r=76, neck=12, spine=10, neck_turn=22),
    fl_lounge=dict(fg.POSES['sit'], spine=-14, neck=-6, sh_r=-22, sh_r_out=40, elbow_r=110, sh_l=32, sh_l_out=6, elbow_l=78,
                   hip_l_out=6, hip_r_out=8),
)


# ------------------------------------------------------------------------------------------- timeline
def ev_add(tl, t, name, kind, strength=0.5, **kw):
    e = dict(t=round(t, 3), name=name, strength=strength, kind=kind); e.update(kw)
    tl.events.append(e)


def mdoor_angle(k, t):
    """Media cabinet door k, degrees open (hinged on its west edge, swinging out into the room)."""
    if REST:
        return 100.0 if REST_OPEN else 0.0
    a = 30.25 + 0.14 * k
    c = 31.20 + 0.14 * k
    if t < a:
        return 0.0
    if t < a + 0.32:
        return 100.0 * eob((t - a) / 0.32, 0.8)
    if t < c:
        return 100.0
    if t < c + 0.28:
        u = (t - c) / 0.28
        return 100.0 * (1 - u * u)
    tau = t - c - 0.28
    return 2.0 * math.exp(-tau / 0.06) * abs(math.sin(math.pi * tau / 0.12))


def M_mdoor(k, t):
    x0 = MC[0] + 0.02 + k * (MC[1] - MC[0] - 0.04) / 3 + (0.01 if k else 0.0) + 0.003
    return about((x0, MC[4] - 0.004, 0.0), R('z', math.radians(mdoor_angle(k, t))))


def screen_s(t):
    if REST:
        return 1.0
    if t < 20.30:
        return 0.02
    if t < 20.75:
        return 0.02 + 0.98 * smoother((t - 20.30) / 0.45)
    tau = t - 20.75
    return 1.0 - 0.012 * math.exp(-tau / 0.08) * abs(math.sin(math.pi * tau / 0.16))


def timeline():
    tl = Timeline(rk, FPS)
    tl.custom('clock', lambda t: (T(t, 0, 0), False))
    if REST:
        rest_timeline(tl)
        return tl
    build_timeline(tl)
    return tl


def rest_timeline(tl):
    hide = lambda t: (I4, False)
    for nm in ('post_w', 'post_e', 'beam', 'joist0', 'joist1', 'joist2', 'niche_ledoff', 'rugroll'):
        tl.custom(nm, hide)
    for k in range(3):
        tl.custom(f'mdoor{k}', lambda t, k=k: (M_mdoor(k, t), True))
        off = np.array((0, -PD_OUT, 0)) if REST_OPEN else np.zeros(3)
        tl.custom(f'pd{k}', lambda t, off=off: (T(*off), True))
        tl.custom(f'pdc{k}', lambda t, off=off: (T(*off), True))
    for k in DR:
        off = np.array((0.55, 0, 0)) if REST_OPEN else np.zeros(3)
        tl.custom(f'sdr{k}', lambda t, off=off: (T(*off), True))
        tl.custom(f'sdc{k}', lambda t, off=off: (T(*off), True))
    Actor(WOMAN, lambda t: dict(FLP['fl_type']), lambda t: WOMAN_SIT, floor=0.0, seat=0.475, w=1.0).animate(tl)
    Actor(MAN, lambda t: dict(FLP['fl_lounge']), lambda t: MAN_SIT, floor=PLZ, seat=SEAT_Z, w=1.0).animate(tl)


def build_timeline(tl):
    ev = tl.ev

    def appear(name, t_on, t_off=None):
        tl.custom(name, lambda t: (I4, t >= t_on and (t_off is None or t < t_off)))

    def ride(name, parent, t_on=-1.0, t_off=1e9):
        tl.custom(name, lambda t: (parent(t)[0], t >= t_on and t < t_off and parent(t)[1]))

    def hide_at(name, fn, t_off):
        tl.custom(name, lambda t: (fn(t)[0], fn(t)[1] and t < t_off))

    # ================= S1 (0.00-2.55): the hook. The platform slams down close; steel posts and beam
    plat = tl.drop('plat', 0.04, 0.28, 2.4, 0.05, 0.0, 'none'); ev_add(tl, 0.28, 'plat', 'deep', 1.0)
    ev_add(tl, 0.32, 'plat_boing', 'boing', 0.35)
    for k in range(3):
        ride(f'pd{k}', plat); ride(f'pdc{k}', plat)
    pw = tl.drop('post_w', 0.62, 0.86, 2.6, 0.02, 0.7, 'clank')
    pe = tl.drop('post_e', 0.92, 1.16, 2.6, 0.02, 0.7, 'clank')
    bm = tl.drop('beam', 1.30, 1.52, 1.4, 0.02, 0.9, 'clank'); ev_add(tl, 1.53, 'beam_t', 'thud', 0.7)
    js = [tl.drop(f'joist{k}', 1.70 + 0.16 * k, 1.88 + 0.16 * k, 1.2, 0.02, 0.5, 'tink') for k in range(3)]

    # ================= S2 (2.75-5.25): the loft deck slams in, the landing
    for k in range(3):
        t1 = 3.05 + 0.32 * k
        tl.drop(f'deck{k}', t1 - 0.22, t1, 1.0, 0.03, 0.9, 'thud')
    for k in range(3):
        hide_at(f'joist{k}', js[k], 3.05 + 0.32 * min(2, k + 0))
    T_FASCIA = 6.00
    hide_at('beam', bm, T_FASCIA)
    tl.drop('tower', 4.00, 4.22, 0.9, 0.02, 0.8, 'thud')
    tl.drop('ldeck', 4.40, 4.62, 0.9, 0.03, 0.9, 'thud'); ev_add(tl, 4.65, 'ldeck_b', 'bwomp', 0.35)

    # ================= S3 (5.45-8.65): the partition flies in; the loft bed makes itself; the glazing slots in
    tl.fly('pier', 5.45, 5.70, (0, -1.4, 0.1), 0.05, 0.0, 'none'); ev_add(tl, 5.70, 'pier', 'deep', 0.9)
    tl.fly('part_e', 5.62, 5.84, (0, -1.4, 0.1), 0.05, 0.8, 'thud')
    hide_at('post_w', pw, 5.70); hide_at('post_e', pe, 5.84)
    tl.fly('fascia', 5.78, T_FASCIA, (0, -1.4, 0.1), 0.05, 0.9, 'thud')
    tl.fly('lfront', 6.00, 6.24, (0, -1.6, 0.1), 0.05, 0.0, 'none'); ev_add(tl, 6.24, 'lfront', 'deep', 1.0)
    tl.drop('headbd', 6.62, 6.80, 0.8, 0.03, 0.7, 'thud')
    tl.drop('bedbase', 6.78, 6.95, 0.7, 0.03, 0.8, 'thud')
    tl.drop('mattress', 6.97, 7.14, 0.7, 0.04, 0.8, 'thud')
    tl.drop('duvet', 7.18, 7.32, 0.5, 0.03, 0.4, 'swish')
    tl.drop('throw', 7.30, 7.42, 0.4, 0.03, 0.3, 'swish')
    tl.drop('lpil0', 7.38, 7.50, 0.4, 0.06, 0.45, 'thud')
    tl.drop('lpil1', 7.46, 7.58, 0.4, 0.06, 0.4, 'thud')
    tl.drop('lpil2', 7.54, 7.68, 0.4, 0.10, 0.0, 'none'); ev_add(tl, 7.68, 'lpil2', 'boing', 0.5)
    tl.fly('lsconce', 6.92, 7.05, (-0.3, 0, 0), 0.03, 0.35, 'tick')
    ev_add(tl, T_SCON, 'sconce_on', 'pip', 0.45)
    tl.fly('lshelf', 7.10, 7.22, (0.4, 0, 0), 0.03, 0.35, 'clack')
    tl.fly('lbk', 7.40, 7.52, (0.4, 0, 0.05), 0.03, 0.0, 'none'); ev_add(tl, 7.52, 'lbk', 'riffle', 0.4)
    tl.fly('lwin', 7.72, 7.90, (0, -0.9, 0.05), 0.04, 0.7, 'clack')
    tl.fly('lmull', 7.94, 8.08, (0, -0.7, 0.05), 0.03, 0.6, 'clack')
    for k in range(6):
        t1 = 8.14 + 0.05 * k
        if BLENDER_RUN and not FL_NOGLASS:
            tl.fly(f'pane{k}', t1 - 0.12, t1, (0, -0.5, 0), 0.02, 0.0, 'none')
        ev_add(tl, t1, f'pane{k}', 'tink', 0.35)
    tl.drop('gable', 8.44, 8.62, 0.7, 0.03, 0.0, 'none'); ev_add(tl, 8.62, 'gable', 'clunk', 0.7)

    # ================= S4a (8.85-10.65): nine stair blocks, a rising run
    for k in range(1, NR):
        t1 = 9.00 + 0.17 * (k - 1)
        sf = tl.drop(f'stair{k}', t1 - 0.18, t1, 0.55, 0.03, 0.0, 'none')
        ev_add(tl, t1, f'stair{k}', 'thud', 0.5 + 0.05 * k)
        ev_add(tl, t1 + 0.02, f'stair{k}_n', 'pluck_step', 0.4, note=k)
        if k in DR:
            ride(f'sdr{k}', sf); ride(f'sdc{k}', sf)

    # ================= S4b (10.85-13.25): four stair drawers out, fill, close
    for i, k in enumerate((1, 2, 3, 4)):
        a = 10.72 + 0.40 * i
        b, c, d = a + 0.24, 11.95 + 0.28 * i, 12.12 + 0.28 * i
        off = (lambda t, a=a, b=b, c=c, d=d: slide_mv(t, a, b, c, d, (0.55, 0, 0), ease_out=lambda u: eob(u, 1.1)))
        tl.custom(f'sdr{k}', lambda t, off=off: (T(*off(t)), True))
        tl.drop(f'sdc{k}', b - 0.02, b + 0.15, 0.30, 0.06, 0.0, 'none', parent=lambda t, off=off: (T(*off(t)), True))
        ev(b, f'sdr{k}_out', 0.35, 'swish'); ev(d, f'sdr{k}_in', 0.6, 'thud')
        ev_add(tl, b + 0.15, f'sdc{k}', 'pluck_step', 0.5, note=3 + 2 * i)
    ev_add(tl, 11.55, 'ball_boing', 'boing', 0.45)

    # ================= S5a (13.45-16.05): the shelf niche fills and lights; the olive sofa lands
    tl.fly('niche', 13.45, 13.66, (0, -0.8, 0.05), 0.03, 0.8, 'thud')
    nlo = tl.fly('niche_ledoff', 13.45, 13.66, (0, -0.8, 0.05), 0.03, 0.0, 'none')
    hide_at('niche_ledoff', nlo, T_NLED)
    appear('niche_led', T_NLED)
    for j, nm in enumerate(('nbk0', 'nbk1', 'nbk2', 'nbk3')):
        t1 = 13.80 + 0.12 * j
        tl.fly(nm, t1 - 0.14, t1, (0, -0.4, 0.05), 0.03, 0.0, 'none'); ev_add(tl, t1, nm, 'riffle', 0.4)
    tl.drop('nvase', 14.05, 14.34, 0.3, 0.05, 0.4, 'clink')
    tl.drop('nbox', 14.28, 14.40, 0.3, 0.04, 0.35, 'tick')
    tl.fly('nframe', 14.32, 14.44, (0, -0.3, 0.05), 0.03, 0.3, 'tick')
    tl.drop('nplant', 14.38, 14.50, 0.3, 0.05, 0.35, 'tick')
    ev(T_NLED, 'nled', 0.6, 'chime2')
    tl.drop('sofa_base', 14.62, 14.86, 0.9, 0.04, 0.0, 'none'); ev_add(tl, 14.86, 'sofa', 'deep', 0.9)
    tl.drop('seat0', 14.98, 15.14, 0.6, 0.07, 0.7, 'thud')
    tl.drop('seat1', 15.10, 15.26, 0.6, 0.07, 0.7, 'thud')
    tl.drop('back0', 15.30, 15.46, 0.6, 0.06, 0.6, 'thud')
    tl.drop('back1', 15.42, 15.58, 0.6, 0.06, 0.6, 'thud')
    for j in range(3):
        t1 = 15.66 + 0.14 * j
        tl.drop(f'pil{j}', t1 - 0.16, t1, 0.5, 0.14, 0.0, 'none'); ev_add(tl, t1, f'pil{j}', 'boing', 0.4 + 0.08 * j)

    # ================= S5b (16.25-19.45): the wow. Three deep drawers slide out one after another, full; then shut
    for k in range(3):
        a = 16.30 + 0.45 * k
        b, c, d = a + 0.42, 18.85 + 0.16 * k, 19.05 + 0.16 * k
        off = (lambda t, a=a, b=b, c=c, d=d: slide_mv(t, a, b, c, d, (0, -PD_OUT, 0), ease_out=lambda u: eob(u, 0.9)))
        tl.custom(f'pd{k}', lambda t, off=off: (T(*off(t)) @ plat(t)[0], plat(t)[1]))

        def cont(t, off=off, b=b):
            z = 0.0
            if b - 0.06 <= t < b + 0.26:
                u = (t - b + 0.06) / 0.32
                z = 0.05 * math.sin(math.pi * u) * (1 - 0.4 * u)
            return T(*off(t)) @ T(0, 0, z) @ plat(t)[0], plat(t)[1]
        tl.custom(f'pdc{k}', cont)
        ev_add(tl, a + 0.05, f'pd{k}_roll', 'roll', 0.45)
        ev(b, f'pd{k}_out', 0.5, 'thud')
        ev_add(tl, b + 0.10, f'pdc{k}', 'pluck_step', 0.6, note=5 + 2 * k)
        ev(d, f'pd{k}_in', 0.75, 'thud')
    ev_add(tl, 17.75, 'wow_chime', 'chime2', 0.5)

    # ================= S6 (19.65-22.75): the media cabinet, the screen rolls down, the projector, the picture
    mc = tl.fly('mcab', 19.75, 19.96, (0, 0.9, 0.08), 0.03, 0.9, 'thud')
    for k in range(3):
        tl.custom(f'mdoor{k}', lambda t, k=k: (mc(t)[0] @ M_mdoor(k, t) if t < 20.2 else M_mdoor(k, t), mc(t)[1]))
        ride(f'mcc{k}', mc)
    tl.fly('housing', 20.08, 20.26, (0, 0.6, 0.05), 0.03, 0.6, 'clack')
    hs = tl.anims['housing']
    st = SCR[3]

    def scr(t):
        s = screen_s(t)
        return about((0, 0, st), S(1, 1, s)), t >= 20.26
    tl.custom('screen', scr)
    tl.custom('sbar', lambda t: (T(0, 0, -(1 - screen_s(t)) * (SCR[3] - SCR[2])) @ (hs(t)[0] if t < 20.3 else I4), t >= 20.26 and hs(t)[1]))
    ev_add(tl, 20.30, 'screen_hum', 'hum', 0.5, dur=0.45)
    ev(20.75, 'screen_down', 0.5, 'clunk')
    tl.fly('proj', 20.82, 20.96, (0, 0.5, 0.05), 0.03, 0.4, 'tick')
    tl.drop('pouf', 20.10, 20.30, 0.9, 0.12, 0.0, 'none'); ev_add(tl, 20.30, 'pouf', 'boing', 0.6); ev(20.32, 'pouf_t', 0.5, 'thud')
    tl.drop('basket', 21.40, 21.56, 0.6, 0.06, 0.5, 'thud')
    tl.drop('bthrow', 21.62, 21.76, 0.4, 0.04, 0.0, 'none'); ev_add(tl, 21.76, 'bthrow', 'swish', 0.4)
    appear('scrimg', T_PROJ)
    ev(T_PROJ, 'picture', 0.6, 'chime2')

    # ================= S7 (22.95-26.35): the window desk; the rug unrolls; the woman walks in and sits
    dk = tl.drop('desk', 23.02, 23.22, 0.8, 0.02, 0.9, 'thud')
    ddr = lambda t: slide_mv(t, 23.40, 23.62, 24.05, 24.20, (-0.30, 0, 0), ease_out=lambda u: eob(u, 1.1))
    tl.custom('ddr', lambda t: (T(*ddr(t)) @ dk(t)[0], dk(t)[1]))
    tl.drop('ddc', 23.60, 23.74, 0.25, 0.05, 0.0, 'none', parent=lambda t: (T(*ddr(t)) @ dk(t)[0], dk(t)[1]))
    ev(23.62, 'ddr_out', 0.35, 'swish'); ev(24.20, 'ddr_in', 0.6, 'thud'); ev_add(tl, 23.74, 'ddc', 'pluck_step', 0.5, note=6)
    tl.drop('dlamp', 23.70, 23.84, 0.35, 0.04, 0.4, 'tick')
    ev_add(tl, T_LAMP, 'lamp_on', 'pip', 0.5)
    tl.drop('dplant', 23.84, 23.98, 0.3, 0.05, 0.35, 'tick')
    tl.drop('laptop', 24.28, 24.40, 0.3, 0.03, 0.5, 'clack')
    tl.drop('mug', 24.38, 24.50, 0.3, 0.05, 0.3, 'clink')
    tl.drop('dbooks', 24.46, 24.58, 0.3, 0.03, 0.0, 'none'); ev_add(tl, 24.58, 'dbooks', 'riffle', 0.35)
    tl.slide('chair', 24.40, 24.70, (-0.9, -0.3, 0), 0.8, 0.0, 'none'); ev_add(tl, 24.70, 'chair', 'roll', 0.5)
    # the rug unrolls along +x
    x0, x1, y0, y1 = RUG
    NS = 10
    ru0, ru1 = 24.05, 24.75

    def roll_x(t):
        return x0 + (x1 - x0) * smooth(c01((t - ru0) / (ru1 - ru0)))
    for i in range(NS):
        a = x0 + (x1 - x0) * i / NS
        tl.custom(f'rug{i}', lambda t, a=a: (I4, roll_x(t) > a + 0.005 or t >= ru1))

    def rroll(t):
        if t < ru0 - 0.05 or t >= ru1:
            return I4, False
        u = c01((t - ru0) / (ru1 - ru0))
        r = 0.05 * (1 - 0.75 * u)
        M = T(roll_x(t) - x0, 0, r - 0.05) @ about((x0, 0, 0.05), S(r / 0.05, 1, r / 0.05))
        return M, True
    tl.custom('rugroll', rroll)
    ev_add(tl, ru1, 'rug', 'swish', 0.5)
    woman_timeline(tl)

    # ================= S8 (26.55-29.85): the man walks to the sofa, steps up and drops onto it
    man_timeline(tl)

    # ================= S9 (30.05-33.65): the cabinet doors pop open full and shut; the photo wall
    for k in range(3):
        ev_add(tl, 30.25 + 0.14 * k, f'mdoor{k}_pop', 'click', 0.5)
        ev(30.57 + 0.14 * k, f'mdoor{k}_open', 0.35, 'swish')
        ev(31.48 + 0.14 * k, f'mdoor{k}_shut', 0.6, 'thud')
        ev_add(tl, 30.62 + 0.14 * k, f'mcc{k}_n', 'pluck_step', 0.5, note=6 + 2 * k)
    for k in range(6):
        t1 = 32.05 + 0.15 * k
        tl.fly(f'photo{k}', t1 - 0.14, t1, (0.6, 0, 0.04), 0.03, 0.0, 'none')
        ev_add(tl, t1, f'photo{k}', 'tick', 0.55)
        ev_add(tl, t1 + 0.02, f'photo{k}_n', 'pluck_step', 0.4, note=4 + k)

    # ================= S10 (33.85-36.00): the final drifting wide
    ev_add(tl, 34.10, 'final', 'chime2', 0.5)


WOMAN_ACTOR = None
MAN_ACTOR = None


def woman_timeline(tl):
    global WOMAN_ACTOR
    fig = WOMAN
    w_pose, w_at = fl_path(24.85, 25.75, [(2.70, 0.15), (2.48, 0.70), (2.45, 1.02)], fg.walk_pose, 0.64, r=0.12)
    typ = dict(FLP['fl_type'])
    write = lambda t: dict(typ, elbow_r=76 + 8 * math.sin(2 * math.pi * 3.0 * (t - 26.4)) * (26.4 <= t <= 33.0),
                           elbow_l=80 + 8 * math.sin(2 * math.pi * 3.0 * (t - 26.5)) * (26.4 <= t <= 33.0))
    pose = fg.track([(24.85, w_pose), (25.75, w_pose), (25.85, 'stand'), (25.95, 'stand'), (26.30, typ), (26.40, write), (DUR, write)])
    at = fl_track([(24.85, w_at), (25.75, w_at), (25.95, (2.45, 1.05, 90.0)), (26.30, WOMAN_SIT), (DUR, WOMAN_SIT)], yaw_index=2)
    w = fl_track([(25.95, 0.0), (26.30, 1.0)])
    WOMAN_ACTOR = Actor(fig, pose, at, floor=0.0, seat=0.475, w=w, visible=lambda t: t >= 24.85)
    WOMAN_ACTOR.animate(tl)
    for k in range(3):
        tl.ev(25.05 + 0.24 * k, f'wstep{k}', 0.15, 'tick')
    tl.ev(26.30, 'wsit', 0.4, 'thud')


def man_timeline(tl):
    global MAN_ACTOR
    fig = MAN
    pts = [(2.05, 0.20), (1.92, 1.05), (1.95, 2.30), (2.25, 3.30), (2.30, 3.62)]
    m_pose, m_at = fl_path(26.60, 28.15, pts, fg.walk_pose, 0.70, r=0.12)
    lounge = dict(FLP['fl_lounge'])
    sit = dict(fg.POSES['sit'])
    pose = fg.track([(26.60, m_pose), (28.15, m_pose), (28.25, 'stand'), (28.45, 'stand'), (28.80, sit), (29.05, sit), (29.45, lounge), (DUR, lounge)])
    at = fl_track([(26.60, m_at), (28.15, m_at), (28.20, (2.30, 3.62, 0.0)), (28.45, (2.30, 3.70, 180.0)), (28.80, MAN_SIT), (DUR, MAN_SIT)],
                  yaw_index=2)

    def floor(t):
        x, y, _ = at(t)
        return PLZ * smooth(c01((y - (PLY0 - 0.15)) / 0.30))
    w = fl_track([(28.45, 0.0), (28.80, 1.0)])
    MAN_ACTOR = Actor(fig, pose, at, floor=floor, seat=SEAT_Z, w=w, visible=lambda t: t >= 26.60)
    MAN_ACTOR.animate(tl)
    for k in range(5):
        tl.ev(26.85 + 0.27 * k, f'mstep{k}', 0.15, 'tick')
    tl.ev(27.75, 'mstep_up', 0.3, 'clack')
    ev_add(tl, 28.80, 'msit', 'boing', 0.7)
    tl.ev(28.82, 'msit_t', 0.5, 'thud')


def music_cfg():
    return dict(bpm=122, MUSIC=dict(drop_at=0, chords=[[53, 57, 60, 64], [50, 53, 57, 62], [55, 58, 62, 65], [48, 52, 55, 60]],
                                    roots=[41, 38, 43, 36], pluck_bars=[0, 1], riser=False))


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(out, exist_ok=True)
    build()
    rk.write_scene(os.path.join(out, 'scene.bin'))
    timeline().export(DUR, camera, lights, out)
    json.dump(music_cfg(), open(os.path.join(out, 'music.json'), 'w'))
