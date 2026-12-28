"""A Shipping Container Becomes a Tiny Home (N9): a dusty-blue 20 ft high cube slams onto a lawn and becomes a home. 40 s, kit.

Frame 1: an empty mown lawn under a bright sky; by 0.28 s the container slams down by the lens (deep thud, dust, shake).
A man swings its twin doors open; the long south side folds down into an oak deck and glass sliders run in. The camera
glides inside: oak floor, ceiling lights, then the kitchen run builds and fills (drawers, fridge, overhead cabinet), a
table folds down off the wall over a niche of mugs, the loft deck and the sofa bed under it land (the seat lifts on
bedding), the storage stairs build tread by tread and every tread pulls out packed (the wow), the loft fills, the
shower pod slots in, and the man climbs the stairs and sits on the loft edge, legs dangling. Pull back to a drifting wide.

    ROOM_REST=1 python3 ../../pipeline/run.py project.py <workdir> probe 0.5,1.5,...   # finished home, station start poses
    ROOM_REST=1 ROOM_END=1 ...                                                         # station end poses
Units: metres. x = east along the container, y = north, z = up. Container floor top z = 0, lawn z = -0.30.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'pipeline'))
import roomkit as rk
from roomkit import (srgb, mat, add, box, grid_tris, lathe, rprof, tube, ellipsoid, rbox, T, S, R, about, xform, wood,
                     wood_mats, rect_light, sphere_light, spot_rect)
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
REST_CAM = os.environ.get('ROOM_CAM')
KIT = os.environ.get('NOKIT') != '1'
BLENDER_RUN = 'bpy' in sys.modules               # glass panes and the HDRI sky exist only in Blender

FPS = 25
DUR = 30.0 if REST else 40.0
BPM = 122.0
CAPTIONS = []                                    # no on-screen text

# ------------------------------------------------------------------------------------------- the container
CL, CW = 6.06, 2.44                              # outside length (x) and width (y)
ZB, ZT = -0.30, 2.60                             # bottom (on the lawn) and roof top
IX0, IX1, IY0, IY1 = 0.06, 6.00, 0.05, 2.39      # inside
ZC = 2.48                                        # ceiling (underside)
CP = 0.12                                        # corner post size
PITCH, DEPTH = 0.278, 0.036                      # corrugation
GROUND = ZB
# north wall run (x), from the entry to the back
FR = (0.12, 0.70)                                # fridge
KR = (0.72, 2.10)                                # kitchen base run
KY0 = 1.78                                       # base unit front plane (y)
WT = (0.88, 0.92)                                # worktop z
TB = (2.14, 2.86)                                # table wall cabinet
SX0, SRUN, SRISE = 2.91, 0.26, 0.29              # stairs: first riser x, tread run, rise (4 treads, loft at 5 rises)
SY0, SY1 = 1.60, 2.36                            # stair box front / back (y)
NST = 4
LX0, LY0, LZ = 3.95, 1.05, 1.45                  # loft deck: west edge x, front edge y, deck top z
SOFA = (4.02, 5.88, 1.50, 2.36)                  # sofa bed x0, x1, y0, y1
POD = (5.00, 5.94, 0.16, 1.00, 2.30)             # shower pod x0, x1, y0, y1, top
SUN_AZ, SUN_EL = 232.0, 46.0                     # sun azimuth (deg east of north) and elevation
_sd = np.array([math.sin(math.radians(SUN_AZ)) * math.cos(math.radians(SUN_EL)),
                math.cos(math.radians(SUN_AZ)) * math.cos(math.radians(SUN_EL)), math.sin(math.radians(SUN_EL))])
SUN_DIR = -_sd                                   # direction the sunlight travels
HDRI = 'kloofendal_48d_partly_cloudy_puresky'
EXT_BOOST = float(os.environ.get('CT_EXT', '0.80'))   # extra exposure (EV) for outdoor camera positions (Blender)
I4 = np.eye(4)


# ------------------------------------------------------------------------------------------- materials
def materials():
    mat('lawn', tex=3, col=srgb(118, 160, 84), p=(0.10,))
    mat('sky', col=(0, 0, 0), emis=(0.78, 0.86, 0.98))
    mat('blue_out', col=srgb(156, 178, 214), rough=0.42, f0=0.04, glossy=True)       # dusty blue paint
    mat('blue_dark', col=srgb(140, 160, 192), rough=0.45)
    mat('white_in', col=srgb(246, 246, 245), rough=0.5)
    mat('ceiling', col=srgb(248, 248, 247))
    mat('ply', tex=3, col=srgb(150, 140, 126), p=(0.08,))                            # bare floor before the oak lands
    mat('floor', tex=1, col=srgb(226, 204, 172), col2=srgb(208, 184, 150), rough=0.4, f0=0.04, glossy=True, p=(0.19, 1.5))
    wood_mats('oak', srgb(220, 192, 156), seed=3.0)
    wood_mats('deck', srgb(206, 176, 138), seed=7.0)
    mat('white_cab', col=srgb(244, 244, 242), rough=0.42)
    mat('cab_in', col=srgb(238, 238, 236))
    mat('alu_w', col=srgb(222, 224, 226), rough=0.35, f0=0.04, glossy=True)          # pale window frames, tracks
    mat('steel', col=srgb(206, 208, 212), rough=0.3, metal=1)
    mat('chrome', col=srgb(226, 228, 232), rough=0.12, metal=1)
    mat('brass', col=srgb(214, 186, 132), rough=0.3, metal=1)
    mat('glass', col=srgb(236, 242, 240), rough=0.05)
    mat('frost', col=srgb(234, 238, 240), rough=0.3)
    mat('marble', tex=11, col=srgb(242, 242, 240), col2=srgb(188, 192, 198), rough=0.25, f0=0.04, glossy=True, p=(0.45,))
    mat('tile', tex=12, col=srgb(246, 246, 244), col2=srgb(214, 214, 212), p=(0.15, 0.075, 0.004, 1, 0.5))
    mat('tile_pod', tex=12, col=srgb(238, 240, 240), col2=srgb(206, 208, 208), p=(0.10, 0.10, 0.004, 0, 0.0))
    mat('hob', col=srgb(226, 228, 230), rough=0.15, f0=0.05, glossy=True)
    mat('hob_ring', col=srgb(170, 174, 180), rough=0.3)
    mat('slat', col=srgb(240, 240, 238), rough=0.35, f0=0.04, glossy=True)
    mat('led', col=(0, 0, 0), emis=(7.0, 6.6, 6.0))
    mat('led_off', col=srgb(238, 238, 236))
    mat('bulb', col=(0, 0, 0), emis=(9.0, 8.2, 6.8))
    mat('shade', col=srgb(246, 244, 240), rough=0.8)
    mat('ceramic', col=srgb(246, 245, 242), rough=0.22, f0=0.04, glossy=True)
    mat('ceramic_b', col=srgb(150, 172, 194), rough=0.25, f0=0.04, glossy=True)      # dusty-blue plates
    mat('ceramic_s', col=srgb(196, 214, 196), rough=0.25, f0=0.04, glossy=True)      # sage bowls
    mat('blackm', col=srgb(60, 60, 64), rough=0.4, f0=0.04, glossy=True)
    mat('sofa_fab', tex=6, col=srgb(218, 216, 212))
    mat('cush_b', tex=6, col=srgb(150, 172, 196))
    mat('cush_w', tex=3, col=srgb(246, 246, 244), rough=0.9, p=(0.04,))
    mat('mattress', tex=5, col=srgb(240, 240, 242), p=(0, 0.02))
    mat('duvet', tex=7, col=srgb(248, 248, 247), col2=srgb(168, 188, 206), p=(0, 0.07))      # white + dusty-blue stripes
    mat('throw', tex=5, col=srgb(196, 210, 190), p=(2, 0.015))
    mat('pil_white', tex=3, col=srgb(248, 248, 247), rough=0.9, p=(0.04,))
    mat('towel_w', tex=5, col=srgb(246, 246, 244), p=(0, 0.01))
    mat('dust', col=srgb(226, 222, 214), rough=0.95)
    mat('leaf', col=srgb(70, 118, 64)); mat('leaf2', col=srgb(100, 146, 78))
    mat('cork', tex=3, col=srgb(214, 186, 150), p=(0.03,))
    for nm, c in (('c_red', (214, 92, 80)), ('c_blue', (90, 138, 200)), ('c_yel', (240, 196, 80)), ('c_grn', (110, 170, 120)),
                  ('c_pink', (232, 150, 170)), ('c_wht', (246, 244, 240)), ('c_tan', (196, 150, 108)), ('c_navy', (60, 74, 110)),
                  ('c_teal', (70, 160, 160)), ('c_grey', (150, 152, 158)), ('c_lilac', (176, 160, 210)), ('c_coral', (236, 128, 110))):
        mat(nm, col=srgb(*c), rough=0.55)
    for nm, c in (('g_rose', (236, 170, 170)), ('g_gold', (226, 196, 120)), ('g_mint', (170, 214, 196)), ('g_amber', (230, 160, 90)),
                  ('g_sky', (150, 196, 230))):
        mat(nm, col=srgb(*c), rough=0.12, f0=0.06, glossy=True)
    mat('sole', col=srgb(246, 246, 244), rough=0.5)
    mat('leather', col=srgb(176, 124, 84), rough=0.45, f0=0.04, glossy=True)
    mat('sage_paint', col=srgb(146, 176, 150), rough=0.45)
    mat('egg', col=srgb(244, 232, 214), rough=0.5)
    mat('milk', col=srgb(250, 250, 248), rough=0.3)
    mat('lemon', col=srgb(246, 214, 86), rough=0.45)
    mat('orange', col=srgb(238, 152, 64), rough=0.5)
    mat('tomato', col=srgb(214, 72, 56), rough=0.3, f0=0.04, glossy=True)
    mat('greens', col=srgb(96, 156, 76), rough=0.6)
    mat('wood_board', col=srgb(214, 182, 140), rough=0.6)
    mat('print_art', tex=7, col=srgb(244, 236, 224), col2=srgb(150, 172, 196), p=(1, 0.05))


def kit_looks():
    if ph is None or not KIT:
        return
    ph.texture('floor', 'laminate_floor_02', rot=90, tint=srgb(226, 204, 172), tint_amount=0.75, rough=0.9)
    oak = srgb(220, 192, 156)
    for i, ax in enumerate('xyz'):
        ph.texture(f'oak_{ax}', 'oak_veneer_01', tile=0.45, tint=oak, tint_amount=0.92, grain=i, rough=0.85, normal=0.4)
        ph.texture(f'deck_{ax}', 'oak_veneer_01', tile=0.9, tint=srgb(206, 176, 138), tint_amount=0.9, grain=i, rough=0.9, normal=0.6)
    for m in ('white_in', 'ceiling'):
        ph.texture(m, 'white_plaster_02', tile=1.6, tint=rk.MATS[rk.MATIDX[m]][1:4], detail=0.12, normal=0.25)
    ph.texture('marble', 'marble_01', tile=0.8, tint=srgb(242, 242, 240), tint_amount=0.6, rough=0.6, detail=0.6)
    ph.texture('lawn', 'grass_ground' if not os.environ.get('CT_GRASS') else os.environ['CT_GRASS'], tile=2.2,
               tint=srgb(140, 188, 98), tint_amount=0.55, detail=0.8, rough=0.95)
    for m, tex, tile in (('mattress', 'cotton_jersey', 0.15), ('pil_white', 'rough_linen', 0.2), ('sofa_fab', 'rough_linen', 0.25),
                         ('cush_b', 'rough_linen', 0.22), ('cush_w', 'rough_linen', 0.2), ('throw', 'knitted_fleece', 0.15),
                         ('towel_w', 'knitted_fleece', 0.12)):
        ph.texture(m, tex, tile=tile, tint=rk.MATS[rk.MATIDX[m]][1:4], detail=0.5, normal=0.8)
        ph.shade(m, sheen=0.35)
    ph.shade('duvet', sheen=0.3)
    ph.texture('leather', 'brown_leather', tile=0.3, tint=rk.MATS[rk.MATIDX['leather']][1:4], detail=0.6)
    for nm in ('c_red', 'c_blue', 'c_yel', 'c_grn', 'c_pink', 'c_wht', 'c_tan', 'c_navy', 'c_teal', 'c_grey', 'c_lilac', 'c_coral'):
        ph.texture(nm, 'denim_fabric' if nm in ('c_navy', 'c_blue') else 'cotton_jersey', tile=0.12,
                   tint=rk.MATS[rk.MATIDX[nm]][1:4], detail=0.5, normal=0.6)
    ph.shade('glass', glass=True)


# ------------------------------------------------------------------------------------------- helpers
def oriented(PN, want):
    """Flip a mesh's normals so they point along `want` on average (Blender re-winds triangles to match)."""
    P, N = PN
    if float((N.reshape(-1, 3) @ np.array(want, float)).mean()) < 0:
        N = -N
    return P, N


def corr_profile(u0, u1, phase=0.0):
    """Trapezoid corrugation along u: list of (u, depth 0..DEPTH)."""
    a, b = 0.068 / PITCH, 0.139 / PITCH
    c = 0.207 / PITCH
    pts = []
    k0 = math.floor((u0 - phase) / PITCH)
    for k in range(k0, k0 + int((u1 - u0) / PITCH) + 3):
        base = phase + k * PITCH
        for f, d in ((0.0, 0.0), (a, 0.0), (b, DEPTH), (c, DEPTH)):
            u = base + f * PITCH
            if u0 < u < u1:
                pts.append((u, d))
    prof = [(u0, pts[0][1] if pts else 0.0)] + pts + [(u1, pts[-1][1] if pts else 0.0)]
    return prof


def corr_sheet(inst, along, u0, u1, plane, inward, z0, z1, m_out, m_in, thick=0.004, phase=0.0):
    """A corrugated steel sheet: ribs vertical, profile along `along` ('x' or 'y') from u0 to u1, outer face on the
    plane coordinate `plane` (y for along='x', x for along='y'), ribs pressed `inward` (+1/-1) by DEPTH. Outer face m_out,
    inner face m_in (thick behind it)."""
    prof = corr_profile(u0, u1, phase)
    for off, m, sgn in ((0.0, m_out, -1.0), (thick, m_in, 1.0)):
        V = np.zeros((len(prof), 2, 3))
        for i, (u, d) in enumerate(prof):
            w = plane + inward * (d + off)
            for j, z in enumerate((z0, z1)):
                V[i, j] = (u, w, z) if along == 'x' else (w, u, z)
        want = (0, sgn * inward, 0) if along == 'x' else (sgn * inward, 0, 0)
        add(inst, oriented(grid_tris(V), want), m)


def pane(inst, axis, at, a0, a1, b0, b1, m='glass'):
    """One flat surface (glass: a single transparent bounce). axis = the plane's normal axis ('x' or 'y') at coordinate `at`;
    (a0, a1) along the other horizontal axis, (b0, b1) in z."""
    V = np.zeros((2, 2, 3))
    for i, a in enumerate((a0, a1)):
        for j, b in enumerate((b0, b1)):
            V[i, j] = (at, a, b) if axis == 'x' else (a, at, b)
    add(inst, grid_tris(V), m)


def pillow(inst, c, size, tilt, m, yaw=0.0):
    """Puffy pillow: size = (width x, thickness y, height z), tilted about x, then turned by yaw about z."""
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
        add(inst, xform(grid_tris(V), T(*c) @ R('z', yaw) @ R('x', tilt)), m)


def duvet(inst, x0, x1, y0, y1, z_top, z_hem, m, seed, skirts, r=0.045, puff=0.014):
    """A draped duvet: a wrinkled top over x0..x1, y0..y1 plus skirts on the sides listed in `skirts` ('s', 'n', 'w', 'e')."""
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
    add(inst, oriented(grid_tris(V), (0, 0, 1)), m)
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
        want = (0, sign, 0) if along == 'x' else (sign, 0, 0)
        add(inst, oriented(grid_tris(V), want), m)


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
    M = T(x, y, z) @ R('z', math.radians(yaw))
    add(inst, xform(rbox((0, 0, 0.012), (Wd, L, 0.024), 0.01, 3), M), 'sole')
    add(inst, xform(ellipsoid((0, -0.02, 0.024 + hgt * 0.45), (Wd * 0.46, L * 0.42, hgt * 0.55), 12), M), m)
    add(inst, xform(ellipsoid((0, L * 0.30, 0.03), (Wd * 0.42, L * 0.2, 0.03), 10), M), m)


def shoe_pair(inst, x, y, z, m, yaw=0.0, L=0.25, **kw):
    a = math.radians(yaw)
    for dx in (-0.055, 0.055):
        shoe(inst, x + dx * math.cos(a), y - dx * math.sin(a), z, m, yaw, L, **kw)


def plant(inst, cx, cy, z0, r, h, rng, n=9, pot='ceramic'):
    add(inst, lathe([(0, z0), (r * 0.8, z0), (r, z0 + h), (r * 1.06, z0 + h + 0.006), (0, z0 + h + 0.006)], 20, (cx, cy)), pot)
    for k in range(n):
        a = 2 * math.pi * k / n + rng.uniform(-0.25, 0.25)
        lean = rng.uniform(0.3, 0.8)
        L = rng.uniform(0.07, 0.13) * (r / 0.05)
        c = np.array([cx + math.cos(a) * L * 0.4 * lean, cy + math.sin(a) * L * 0.4 * lean, z0 + h + L * 0.55])
        add(inst, xform(ellipsoid(c, (0.016, 0.016, L * 0.55), 7), about(c, R('z', a) @ R('x', lean * 0.6))), 'leaf' if k % 2 else 'leaf2')


def bottle(inst, x, y, z, r, h, m, cap='chrome'):
    add(inst, lathe([(0, z), (r, z), (r, z + h * 0.8), (r * 0.45, z + h * 0.86), (0, z + h * 0.86)], 14, (x, y)), m)
    add(inst, lathe([(0, z + h * 0.86), (r * 0.42, z + h * 0.86), (r * 0.42, z + h), (0, z + h)], 10, (x, y)), cap)


def mug(inst, x, y, z, m='ceramic', r=0.04, h=0.09, yaw=0.0):
    add(inst, lathe([(0, z), (r, z), (r * 1.04, z + h), (r * 0.9, z + h), (r * 0.86, z + 0.012), (0, z + 0.012)], 18, (x, y)), m)
    a = math.radians(yaw)
    hx, hy = x + math.cos(a) * r * 1.05, y + math.sin(a) * r * 1.05
    pts = [(hx + math.cos(a) * 0.028 * math.sin(s), hy + math.sin(a) * 0.028 * math.sin(s), z + h * 0.5 + 0.03 * math.cos(s))
           for s in np.linspace(0, math.pi, 7)]
    add(inst, tube(pts, 0.006, 6), m)


def plates(inst, x, y, z, r, n, m, gap=0.016):
    for i in range(n):
        zz = z + i * gap
        add(inst, lathe([(0, zz), (r * 0.6, zz), (r * 0.72, zz + 0.004), (r, zz + 0.012), (r * 0.97, zz + 0.014), (r * 0.7, zz + 0.007),
                         (0, zz + 0.007)], 26, (x, y)), m)


def bowl(inst, x, y, z, r, m):
    add(inst, lathe([(0, z), (r * 0.5, z), (r * 0.85, z + r * 0.35), (r, z + r * 0.65), (r * 0.94, z + r * 0.66), (r * 0.8, z + r * 0.36),
                     (r * 0.45, z + 0.008), (0, z + 0.008)], 24, (x, y)), m)


def towel_roll(inst, x, y, z, r, L, m, axis='y'):
    a = np.array([0, L / 2, 0]) if axis == 'y' else np.array([L / 2, 0, 0])
    c = np.array([x, y, z + r])
    add(inst, tube([tuple(c - a), tuple(c + a)], r, 16), m)


def facing(center, normal, w, h, L, always=0):
    """Rectangle light of size w x h centred at `center`, shining along `normal`."""
    n = np.array(normal, float); n /= np.linalg.norm(n)
    ref = np.array([0, 0, 1.0]) if abs(n[2]) < 0.9 else np.array([0, 1.0, 0])
    u = np.cross(ref, n); u /= np.linalg.norm(u); v = np.cross(n, u)
    eu, ev = u * w, v * h
    if np.dot(np.cross(eu, ev), n) < 0:
        eu, ev = ev, eu
    c = np.array(center, float) - eu / 2 - ev / 2
    return rect_light(tuple(c), tuple(eu), tuple(ev), L, always=always)


# ------------------------------------------------------------------------------------------- the container shell
HZ = -0.07                                       # fold-down side: hinge height (y = 0); deck top lands at about z 0
DOOR_S = (CP, 1.22)                              # door leaves (y)
DOOR_N = (1.22, CW - CP)
WIN = (1.75, 2.00, 0.21)                         # round window in the back wall: y, z, radius
FLOOR_X = (IX0, 1.25, 2.45, 3.65, 4.85, IX1)     # oak floor sections


def build_shell():
    b = 'cbody'
    # floor frame (the south edge is cut back so the fold-down side clears it) and bare plywood
    add(b, box(0, 0, ZB, CL, CW, -0.08), 'blue_out')
    add(b, box(0, 0.08, -0.08, CL, CW, -0.03), 'blue_out')
    add(b, box(IX0, 0.08, -0.03, IX1, IY1, -0.013), 'ply')
    # corner posts and rails
    for x0, x1 in ((0, CP), (CL - CP, CL)):
        for y0, y1 in ((0, CP), (CW - CP, CW)):
            add(b, box(x0, y0, ZB, x1, y1, ZT), 'blue_out')
    add(b, box(CP, 0, 2.40, CL - CP, CP, ZT), 'blue_out')                 # south top rail (over the fold-down side)
    add(b, box(CP, CW - CP, 2.40, CL - CP, CW, ZT), 'blue_out')           # north top rail
    add(b, box(CP, CP, 2.48, CL - CP, CW - CP, ZT), 'blue_out')           # roof
    for k in range(int((CL - 2 * CP) / 0.30)):                            # roof ribs
        x = CP + 0.15 + 0.30 * k
        add(b, box(x - 0.05, CP + 0.02, ZT, x + 0.05, CW - CP - 0.02, ZT + 0.012), 'blue_out')
    add(b, box(IX0, CP, 2.462, IX1, CW - CP, 2.476), 'ceiling')           # white lined ceiling
    for y0, y1 in ((IY0, CP), (CW - CP, IY1)):                            # white under the top rails
        add(b, box(IX0, y0, 2.392, IX1, y1, 2.398), 'white_in')
    add(b, box(0, CP, 2.40, CP, CW - CP, ZT), 'blue_out')                 # door header
    add(b, box(0, CP, ZB, CP, CW - CP, -0.20), 'blue_out')                # door sill
    add(b, box(CL - CP, CP, 2.40, CL, CW - CP, ZT), 'blue_out')           # back header
    # north wall: corrugated, dusty blue outside, white inside
    corr_sheet(b, 'x', CP, CL - CP, CW, -1, -0.03, 2.40, 'blue_out', 'white_in')
    # back wall (east) with a square hole for the round window; a flat white lining with a round hole inside it
    wy, wz, wr = WIN
    hy0, hy1, hz0, hz1 = wy - 0.26, wy + 0.26, wz - 0.26, wz + 0.26
    for (y0, y1, z0, z1) in ((CP, hy0, -0.03, 2.40), (hy1, CW - CP, -0.03, 2.40), (hy0, hy1, -0.03, hz0), (hy0, hy1, hz1, 2.40)):
        corr_sheet(b, 'y', y0, y1, CL, -1, z0, z1, 'blue_out', 'white_in', phase=CP)
    lx = IX1                                                              # lining face (x)
    for (y0, y1, z0, z1) in ((CP, hy0, -0.013, 2.392), (hy1, CW - CP, -0.013, 2.392), (hy0, hy1, -0.013, hz0), (hy0, hy1, hz1, 2.392)):
        add(b, box(lx, y0, z0, lx + 0.016, y1, z1), 'white_in')
    n, m_ = 48, 4
    V = np.zeros((n + 1, m_, 3))
    for i in range(n + 1):
        a = 2 * math.pi * i / n
        d = np.array([math.cos(a), math.sin(a)])
        s = 0.26 / max(abs(d[0]), abs(d[1]))
        for j in range(m_):
            q = j / (m_ - 1)
            r_ = wr + (s - wr) * q
            V[i, j] = (lx, wy + d[0] * r_, wz + d[1] * r_)
    add(b, oriented(grid_tris(V), (-1, 0, 0)), 'white_in')
    for (y0, y1, z0, z1) in ((hy0, hy0 + 0.004, hz0, hz1), (hy1 - 0.004, hy1, hz0, hz1), (hy0, hy1, hz0, hz0 + 0.004), (hy0, hy1, hz1 - 0.004, hz1)):
        add(b, box(lx + 0.016, y0, z0, CL - 0.004, y1, z1), 'white_in')   # the square tunnel behind the round hole
    ring = [(lx - 0.012, wy + (wr + 0.012) * math.cos(a), wz + (wr + 0.012) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 49)]
    add('win', tube(ring, 0.022, 10, caps=False), 'oak_x')
    if BLENDER_RUN:
        disc = lathe([(0, 0.0), (wr + 0.01, 0.0)], 40, (0.0, 0.0))
        add('win', xform(disc, T(lx + 0.03, wy, wz) @ R('y', math.pi / 2)), 'glass')


def build_doors():
    """The twin container doors (west end) with lock rods; ribs vertical, profile along y."""
    for nm, (y0, y1) in (('dS', DOOR_S), ('dN', DOOR_N)):
        corr_sheet(nm, 'y', y0 + 0.05, y1 - 0.05, 0.0, 1, -0.15, 2.35, 'blue_out', 'white_in', phase=y0)
        for bb in (box(0.0, y0 + 0.003, -0.20, 0.05, y0 + 0.05, 2.40), box(0.0, y1 - 0.05, -0.20, 0.05, y1 - 0.003, 2.40),
                   box(0.0, y0 + 0.05, -0.20, 0.05, y1 - 0.05, -0.15), box(0.0, y0 + 0.05, 2.35, 0.05, y1 - 0.05, 2.40)):
            add(nm, bb, 'blue_out')
        for yy in (y0 + 0.30, y1 - 0.32):
            add(nm, tube([(-0.035, yy, -0.18), (-0.035, yy, 2.38)], 0.014, 10), 'steel')
            for zz in (0.25, 2.05):
                add(nm, box(-0.05, yy - 0.03, zz - 0.04, -0.005, yy + 0.03, zz + 0.04), 'steel')
            add(nm, tube([(-0.035, yy, 1.05), (-0.09, yy, 1.05), (-0.09, yy + (0.20 if nm == 'dS' else -0.20), 1.02)], 0.011, 8), 'steel')
        for zz in (0.15, 1.10, 2.15):                                      # hinge blocks on the outer edge
            ye = y0 + 0.02 if nm == 'dS' else y1 - 0.02
            add(nm, box(-0.03, ye - 0.025, zz - 0.06, 0.0, ye + 0.025, zz + 0.06), 'steel')


def build_entry():
    """Glazed entry just inside the doors: frame, glass door, a sidelight with a slatted blind; white panel by the fridge."""
    e = 'entry'
    x0, x1 = 0.085, 0.125
    add(e, box(x0, IY0, -0.013, x1, IY0 + 0.04, 2.392), 'alu_w')
    add(e, box(x0, 0.72, -0.013, x1, 0.76, 2.10), 'alu_w')                 # mullion
    add(e, box(x0, 1.68, -0.013, x1, 1.72, 2.392), 'alu_w')
    add(e, box(x0, IY0 + 0.04, 2.06, x1, 1.68, 2.10), 'alu_w')             # head
    add(e, box(x0 + 0.01, IY0 + 0.04, 2.10, x1 - 0.01, 1.68, 2.392), 'white_cab')   # transom panel
    add(e, box(x0, IY0 + 0.04, -0.013, x1, 1.68, 0.02), 'alu_w')           # threshold
    add(e, box(x0 + 0.005, 1.72, -0.013, x1, IY1, 2.392), 'white_cab')     # panel behind the fridge
    add(e, tube([(x1 + 0.03, 1.58, 1.02), (x1 + 0.03, 1.58, 1.16)], 0.010, 8), 'chrome')    # door pull
    add(e, box(x1, 1.57, 1.02, x1 + 0.03, 1.59, 1.03), 'chrome'); add(e, box(x1, 1.57, 1.15, x1 + 0.03, 1.59, 1.16), 'chrome')
    if BLENDER_RUN:
        pane(e, 'x', 0.105, IY0 + 0.04, 0.72, 0.02, 2.06)
        pane(e, 'x', 0.105, 0.76, 1.68, 0.02, 2.06)
    # the slatted blind on the sidelight (inside), slats tilted to let striped sun through
    for i in range(30):
        z = 2.00 - i * (1.85 / 29)
        add('blind', xform(box(-0.014, IY0 + 0.05, -0.0015, 0.014, 0.71, 0.0015), T(0.16, 0, z) @ R('y', math.radians(-24))), 'slat')
    add('blind', box(0.14, IY0 + 0.045, 2.02, 0.18, 0.715, 2.05), 'slat')
    add('blind', box(0.145, IY0 + 0.05, 0.12, 0.175, 0.71, 0.135), 'slat')


def build_side():
    """The long south wall, hinged at the floor: corrugated blue outside, oak decking inside; it folds out into the deck."""
    s = 'side'
    xa, xb = CP + 0.003, CL - CP - 0.003
    corr_sheet(s, 'x', xa, xb, 0.0, 1, HZ, 2.395, 'blue_out', 'blue_dark', phase=CP)
    nb = 8
    zs = np.linspace(HZ + 0.005, 2.39, nb + 1)
    for k in range(nb):
        add(s, box(xa + 0.04, 0.044, zs[k] + 0.004, xb - 0.04, 0.072, zs[k + 1] - 0.004), 'deck_x')
    for x0, x1 in ((xa, xa + 0.04), (xb - 0.04, xb)):
        add(s, box(x0, 0.0, HZ, x1, 0.072, 2.395), 'blue_out')
    add(s, box(xa + 0.04, 0.0, 2.37, xb - 0.04, 0.044, 2.395), 'blue_out')
    add(s, box(xa + 0.04, 0.0, HZ, xb - 0.04, 0.044, HZ + 0.02), 'blue_out')
    # deck legs (rest = deck down): posts from the lawn to the deck underside at its outer edge
    for k, x in enumerate((0.55, CL / 2, CL - 0.55)):
        add(f'leg{k}', box(x - 0.04, -2.36, ZB, x + 0.04, -2.28, HZ - 0.005), 'blue_dark')
        add(f'leg{k}', box(x - 0.07, -2.39, ZB, x + 0.07, -2.25, ZB + 0.02), 'blue_dark')


def build_glass():
    add('gtrk', box(CP, 0.092, -0.013, CL - CP, 0.192, 0.016), 'alu_w')
    add('gtrk', box(CP, 0.092, 2.366, CL - CP, 0.192, 2.392), 'alu_w')
    xs = ((0.13, 1.62), (1.58, 3.07), (3.03, 4.51), (4.47, 5.93))
    for k, (x0, x1) in enumerate(xs):
        y0, y1 = ((0.105, 0.135), (0.152, 0.182))[k % 2]
        g = f'gp{k}'
        fw = 0.045
        for bb in (box(x0, y0, 0.018, x0 + fw, y1, 2.362), box(x1 - fw, y0, 0.018, x1, y1, 2.362),
                   box(x0 + fw, y0, 0.018, x1 - fw, y1, 0.018 + fw), box(x0 + fw, y0, 2.362 - fw, x1 - fw, y1, 2.362)):
            add(g, bb, 'alu_w')
        add(g, box(x1 - fw - 0.012 if k % 2 else x0 + fw + 0.004, y0 - 0.012, 0.95, (x1 - fw - 0.004) if k % 2 else x0 + fw + 0.012, y0, 1.25), 'alu_w')
        if BLENDER_RUN:
            pane(g, 'y', (y0 + y1) / 2, x0 + fw, x1 - fw, 0.018 + fw, 2.362 - fw)


def build_floor_lights():
    for k in range(5):
        add(f'fl{k}', box(FLOOR_X[k] + (0.0 if k == 0 else 0.002), 0.08, -0.012, FLOOR_X[k + 1], IY1, 0.0), 'floor')
    for k, x in enumerate((1.05, 2.45, 3.45)):
        add(f'cl{k}', box(x - 0.40, 1.08, 2.444, x + 0.40, 1.22, 2.462), 'alu_w')
        add(f'cl{k}_on', box(x - 0.38, 1.095, 2.4425, x + 0.38, 1.205, 2.4440), 'led')
        add(f'cl{k}_off', box(x - 0.38, 1.095, 2.4428, x + 0.38, 1.205, 2.4440), 'led_off')


# ------------------------------------------------------------------------------------------- kitchen
FR_HINGE = (FR[0], 1.72)
KD = ((0.09, 0.37), (0.38, 0.66), (0.67, 0.865))  # drawer z: pans (bottom), plates, cutlery (top)
KD_X = (1.327, 2.093)
OC = (1.92, 2.38, 2.02)                          # overhead cabinet z0, z1, front plane y
TFL_H = (2.215, 0.745)                           # table flap hinge (y, z): flap stands up when closed


def build_fridge(rng):
    x0, x1 = FR
    f = 'fr'
    add(f, box(x0, 1.755, 0.0, x0 + 0.02, 2.36, 2.02), 'white_cab')
    add(f, box(x1 - 0.02, 1.755, 0.0, x1, 2.36, 2.02), 'white_cab')
    add(f, box(x0 + 0.02, 2.34, 0.0, x1 - 0.02, 2.36, 2.02), 'cab_in')
    add(f, box(x0 + 0.02, 1.755, 0.0, x1 - 0.02, 2.34, 0.08), 'cab_in')
    add(f, box(x0 + 0.02, 1.755, 2.00, x1 - 0.02, 2.34, 2.02), 'cab_in')
    add(f, box(x0, 1.74, 2.024, x1, 2.36, 2.39), 'white_cab')               # cabinet over the fridge
    add(f, box(x0 + 0.25, 1.736, 2.10, x1 - 0.25, 1.740, 2.30), 'oak_z')
    for z in (0.46, 0.86, 1.26, 1.66):
        add(f, box(x0 + 0.02, 1.86, z - 0.008, x1 - 0.02, 2.34, z), 'cab_in')
    add(f, rbox(((x0 + x1) / 2, 2.08, 0.25), (x1 - x0 - 0.06, 0.46, 0.30), 0.02, 3), 'frost')   # crisper drawer
    c = 'frc'
    # contents, packed: crisper greens and fruit, a shelf of jars, cartons and bottles, eggs, cans
    for i in range(6):
        add(c, ellipsoid((x0 + 0.10 + 0.08 * (i % 5), 1.95 + 0.06 * (i % 2), 0.42), (0.045, 0.045, 0.04), 10), ('lemon', 'orange', 'tomato', 'greens', 'lemon', 'tomato')[i])
    for i, fill in enumerate(('beans', 'pasta', 'lentils')):
        kp.jar(c, (x0 + 0.13 + 0.15 * i, 2.12, 0.46), 0.05, 0.17, fill)
    kp.boxed(c, (x0 + 0.13, 2.18, 0.86), (0.09, 0.09, 0.24), print_='stripes', palette='pastel', seed=11)
    kp.boxed(c, (x0 + 0.24, 2.20, 0.86), (0.09, 0.09, 0.24), print_='dots', palette='fresh', seed=12)
    for i in range(3):
        bottle(c, x0 + 0.36 + 0.07 * i, 2.16, 0.86, 0.032, 0.27, ('g_mint', 'g_amber', 'g_sky')[i])
    for i in range(6):
        add(c, ellipsoid((x0 + 0.12 + 0.045 * (i % 3), 1.92 + 0.05 * (i // 3), 1.29), (0.020, 0.020, 0.028), 8), 'egg')
    add(c, box(x0 + 0.09, 1.89, 1.26, x0 + 0.24, 2.00, 1.275), 'c_wht')
    for i in range(3):
        kp.can(c, (x0 + 0.33 + 0.075 * i, 2.10, 1.26), 0.034, 0.12, print_=('waves', 'dots', 'stripes')[i], palette=('berry', 'fresh', 'snack')[i], seed=20 + i)
    kp.boxed(c, (x0 + 0.17, 2.14, 1.66), (0.20, 0.16, 0.10), print_='check', palette='fresh', seed=14)
    add(c, lathe([(0, 1.66), (0.09, 1.66), (0.10, 1.72), (0.095, 1.74), (0, 1.74)], 24, (x0 + 0.42, 2.10)), 'ceramic_s')
    add(c, ellipsoid((x0 + 0.42, 2.10, 1.75), (0.07, 0.07, 0.03), 12), 'tomato')
    # the door with its racks (built closed)
    d = 'frd'
    add(d, box(x0 + 0.004, 1.72, 0.02, x1 - 0.004, 1.752, 2.00), 'white_cab')
    add(d, box(x1 - 0.06, 1.704, 0.85, x1 - 0.04, 1.72, 1.55), 'oak_z')
    for z in (0.30, 0.74, 1.18, 1.58):
        add(d, box(x0 + 0.05, 1.752, z, x1 - 0.05, 1.845, z + 0.012), 'cab_in')
        add(d, box(x0 + 0.05, 1.835, z, x1 - 0.05, 1.845, z + 0.07), 'frost')
    for i in range(5):
        bottle(d, x0 + 0.10 + 0.09 * i, 1.80, 0.312, 0.030, 0.25, ('milk', 'g_amber', 'milk', 'g_mint', 'g_rose')[i], cap='c_blue')
        bottle(d, x0 + 0.10 + 0.09 * i, 1.80, 0.752, 0.025, 0.16, ('g_rose', 'c_red', 'g_gold', 'c_grn', 'g_sky')[i], cap='chrome')
    for i in range(4):
        kp.jar(d, (x0 + 0.11 + 0.11 * i, 1.80, 1.192), 0.033, 0.11, ('candy', 'coffee', 'lentils', 'pasta')[i])
        add(d, rbox((x0 + 0.11 + 0.11 * i, 1.80, 1.63), (0.08, 0.06, 0.08), 0.01, 3), ('lemon', 'c_wht', 'c_pink', 'c_yel')[i])


def build_kitchen(rng):
    x0, x1 = KR
    k = 'kb'
    add(k, box(x0, KY0, 0.08, x0 + 0.018, 2.36, 0.88), 'white_cab')
    add(k, box(x1 - 0.018, KY0, 0.08, x1, 2.36, 0.88), 'white_cab')
    add(k, box(x0 + 0.018, 2.342, 0.08, x1 - 0.018, 2.36, 0.88), 'cab_in')
    add(k, box(x0 + 0.018, KY0, 0.08, x1 - 0.018, 2.342, 0.095), 'cab_in')
    add(k, box(1.316, KY0, 0.095, 1.326, 2.342, 0.88), 'cab_in')
    for (za, zb) in ((0.372, 0.378), (0.662, 0.668)):
        add(k, box(1.326, KY0, za, x1 - 0.018, 2.342, zb), 'cab_in')
    add(k, box(x0 + 0.02, 1.84, 0.0, x1 - 0.02, 2.34, 0.08), 'white_cab')   # recessed plinth
    for (a, b_) in ((0.725, 1.018), (1.022, 1.313)):                        # sink cupboard doors (oak)
        add('kbd', box(a, 1.755, 0.10, b_, 1.778, 0.865), 'oak_z')
        hx = b_ - 0.04 if a < 1.0 else a + 0.04
        add('kbd', box(hx - 0.006, 1.745, 0.70, hx + 0.006, 1.755, 0.84), 'steel')
    # the three drawers (fronts at y 1.755..1.778, bodies inside)
    for i, (za, zb) in enumerate(KD):
        d = f'kd{i}'
        add(d, box(KD_X[0], 1.755, za, KD_X[1], 1.778, zb), 'oak_x')
        add(d, box(1.62, 1.745, zb - 0.05, 1.80, 1.755, zb - 0.038), 'steel')
        add(d, box(1.345, 1.778, za + 0.01, 2.075, 2.32, za + 0.025), 'cab_in')
        for bb in (box(1.345, 1.778, za + 0.025, 1.36, 2.32, zb - 0.03), box(2.06, 1.778, za + 0.025, 2.075, 2.32, zb - 0.03),
                   box(1.36, 2.305, za + 0.025, 2.06, 2.32, zb - 0.03)):
            add(d, bb, 'cab_in')
    # pans and lids (bottom), plates and bowls (middle), cutlery tray (top)
    c0, z0 = 'kdc0', KD[0][0] + 0.025
    for i, (x, y, r) in enumerate(((1.52, 1.98, 0.11), (1.82, 1.98, 0.10), (1.52, 2.20, 0.09), (1.84, 2.20, 0.085))):
        add(c0, lathe([(0, z0), (r, z0), (r, z0 + 0.10 - 0.02 * (i % 2)), (r * 0.94, z0 + 0.10 - 0.02 * (i % 2)), (r * 0.94, z0 + 0.008), (0, z0 + 0.008)], 28, (x, y)),
            'steel' if i % 2 == 0 else 'blue_out')
        if i < 2:
            add(c0, lathe([(0, z0 + 0.105), (r * 0.95, z0 + 0.105), (r * 0.95, z0 + 0.112), (0.015, z0 + 0.13), (0, z0 + 0.13)], 24, (x, y)), 'chrome')
    add(c0, lathe([(0, z0), (0.10, z0), (0.13, z0 + 0.07), (0.125, z0 + 0.075), (0, z0 + 0.012)], 24, (1.68, 2.09)), 'c_coral')
    add(c0, tube([(1.40, 1.86, z0 + 0.03), (1.60, 1.86, z0 + 0.03)], 0.012, 6), 'wood_board')
    c1, z1 = 'kdc1', KD[1][0] + 0.025
    plates(c1, 1.50, 2.00, z1, 0.12, 9, 'ceramic')
    plates(c1, 1.50, 2.20, z1, 0.10, 9, 'ceramic_b')
    plates(c1, 1.50, 1.88, z1, 0.08, 6, 'ceramic_s')
    for j in range(4):
        bowl(c1, 1.94, 2.27 - 0.0 * j, z1 + 0.035 * j, 0.055, 'ceramic_b')
    for i, (x, y) in enumerate(((1.80, 1.95), (1.94, 1.95), (1.80, 2.12), (1.94, 2.12))):
        for j in range(3):
            bowl(c1, x, y, z1 + 0.035 * j, 0.06, 'ceramic_s' if i % 2 else 'ceramic')
    kp.boxed(c1, (1.88, 2.25, z1), (0.30, 0.08, 0.14), print_='geo', palette='pastel', seed=31)
    c2, z2 = 'kdc2', KD[2][0] + 0.025
    add(c2, box(1.37, 1.80, z2, 2.05, 2.30, z2 + 0.012), 'oak_x')                    # cutlery tray
    for j in range(5):
        add(c2, box(1.37 + 0.135 * (j + 1) - 0.004, 1.80, z2 + 0.012, 1.37 + 0.135 * (j + 1) + 0.004, 2.30, z2 + 0.06), 'oak_x')
    for j in range(5):
        xc = 1.37 + 0.135 * j + 0.0675
        for q in range(4):
            xx = xc - 0.036 + 0.024 * q
            add(c2, tube([(xx, 1.86, z2 + 0.022), (xx, 2.24, z2 + 0.022)], 0.006 if j % 2 else 0.009, 6), ('chrome', 'chrome', 'wood_board', 'chrome', 'c_coral')[j])
    # worktop (stone) around the sink, basin, tap, hob, backsplash tiles
    w = 'kwt'
    za, zb = WT
    for bb in (box(0.70, 1.74, za, 0.86, 2.38, zb), box(1.24, 1.74, za, 2.12, 2.38, zb), box(0.86, 1.74, za, 1.24, 1.90, zb),
               box(0.86, 2.24, za, 1.24, 2.38, zb)):
        add(w, bb, 'marble')
    s = 'ksink'
    add(s, box(0.865, 1.905, 0.70, 1.235, 2.235, 0.712), 'steel')
    for bb in (box(0.865, 1.905, 0.712, 0.875, 2.235, 0.88), box(1.225, 1.905, 0.712, 1.235, 2.235, 0.88),
               box(0.875, 1.905, 0.712, 1.225, 1.915, 0.88), box(0.875, 2.225, 0.712, 1.225, 2.235, 0.88)):
        add(s, bb, 'steel')
    add('ktap', lathe([(0, zb), (0.025, zb), (0.022, zb + 0.03), (0, zb + 0.03)], 16, (1.05, 2.31)), 'chrome')
    pts = [(1.05, 2.31 - 0.10 * (1 - math.cos(a)), zb + 0.24 + 0.10 * math.sin(a)) for a in np.linspace(0, math.pi, 9)] + [(1.05, 2.11, zb + 0.18)]
    add('ktap', tube(pts, 0.011, 8), 'chrome')
    add('ktap', tube([(1.05, 2.31, zb + 0.02), (1.05, 2.31, zb + 0.24)], 0.011, 8), 'chrome')
    add('ktap', tube([(1.09, 2.31, zb + 0.13), (1.14, 2.31, zb + 0.16)], 0.006, 6), 'chrome')
    add('khob', rbox((1.74, 2.07, zb + 0.004), (0.52, 0.44, 0.008), 0.003, 3), 'hob')
    for (x, y, r) in ((1.62, 2.18, 0.08), (1.86, 2.18, 0.07), (1.62, 1.96, 0.065), (1.86, 1.96, 0.085)):
        ring = [(x + r * math.cos(a), y + r * math.sin(a), zb + 0.0085) for a in np.linspace(0, 2 * math.pi, 33)]
        add('khob', tube(ring, 0.0025, 5, caps=False), 'hob_ring')
    add('ksp', box(0.70, 2.355, zb, 2.12, 2.38, 1.27), 'tile')
    # open shelves with a light strip, then their contents
    for nm, z in (('ks1', 1.28), ('ks2', 1.60)):
        wood(nm, x0 + 0.02, 2.13, z, x1 - 0.02, 2.355, z + 0.03, 'oak')
        for xb in (x0 + 0.12, x1 - 0.12):
            add(nm, box(xb - 0.008, 2.25, z - 0.08, xb + 0.008, 2.355, z), 'steel')
    add('kled', box(x0 + 0.06, 2.14, 1.2775, x1 - 0.06, 2.16, 1.2795), 'led_off')
    add('kled_on', box(x0 + 0.06, 2.14, 1.2770, x1 - 0.06, 2.16, 1.2780), 'led')
    c = 'ksc1'
    z = 1.31
    plates(c, 0.88, 2.24, z, 0.11, 8, 'ceramic_b')
    plates(c, 1.12, 2.24, z, 0.11, 8, 'ceramic')
    for j in range(3):
        bowl(c, 1.36, 2.24, z + 0.035 * j, 0.075, 'ceramic_s')
    for j, mm in enumerate(('ceramic', 'ceramic_b', 'ceramic_s', 'ceramic')):
        mug(c, 1.56 + 0.10 * j, 2.22, z, mm, yaw=-90)
    for j in range(3):
        add(c, lathe([(0, z), (0.030, z), (0.034, z + 0.12), (0.031, z + 0.12), (0.027, z + 0.008), (0, z + 0.008)], 16, (1.97, 2.18 + 0.065 * j)),
            'glass' if BLENDER_RUN else 'ceramic')
    c = 'ksc2'
    z = 1.63
    for j, fill in enumerate(('pasta', 'rice', 'beans', 'lentils', 'coffee', 'candy')):
        kp.jar(c, (0.84 + 0.105 * j, 2.24, z), 0.045, 0.17 - 0.02 * (j % 2), fill)
    add(c, box(1.52, 2.30, z, 1.80, 2.32, z + 0.30), 'wood_board')                    # cutting boards leaning at the back
    add(c, xform(box(-0.12, -0.01, 0, 0.12, 0.01, 0.26), T(1.70, 2.28, z) @ R('x', 0.12)), 'wood_board')
    kp.boxed(c, (1.62, 2.20, z), (0.12, 0.08, 0.16), print_='stripes', palette='fresh', seed=41)
    # overhead cabinet with its lift-up flap; contents (packets, tins, cartons)
    o = 'koc'
    za, zb, fy = OC
    add(o, box(x0, fy, za, x0 + 0.018, 2.36, zb), 'white_cab')
    add(o, box(x1 - 0.018, fy, za, x1, 2.36, zb), 'white_cab')
    add(o, box(x0 + 0.018, 2.342, za, x1 - 0.018, 2.36, zb), 'cab_in')
    add(o, box(x0 + 0.018, fy, za, x1 - 0.018, 2.342, za + 0.018), 'cab_in')
    add(o, box(x0 + 0.018, fy, zb - 0.018, x1 - 0.018, 2.342, zb), 'cab_in')
    add(o, box(x0 + 0.018, fy + 0.02, 2.145, x1 - 0.018, 2.342, 2.16), 'cab_in')
    add('kof', box(x0 + 0.004, fy - 0.022, za + 0.004, x1 - 0.004, fy - 0.002, zb - 0.004), 'white_cab')
    add('kof', box(x0 + 0.30, fy - 0.03, za + 0.006, x1 - 0.30, fy - 0.022, za + 0.022), 'oak_x')
    c = 'kocc'
    zz = za + 0.018
    for j in range(5):
        kp.packet(c, (0.82 + 0.12 * j, 2.16, zz), (0.10, 0.05, 0.17), print_=('confetti', 'waves', 'dots', 'geo', 'confetti')[j],
                  palette=('snack', 'berry', 'fresh', 'kids', 'snack')[j], seed=50 + j)
    for j in range(5):
        kp.can(c, (1.48 + 0.07 * j, 2.12 + 0.10 * (j % 2), zz), 0.032, 0.11, print_=('waves', 'dots', 'stripes', 'waves', 'geo')[j],
               palette=('berry', 'fresh', 'snack', 'kids', 'pastel')[j], seed=60 + j)
    zz = 2.16
    for j in range(4):
        kp.boxed(c, (0.84 + 0.17 * j, 2.20, zz), (0.14, 0.10, 0.19 - 0.03 * (j % 2)), print_=('stripes', 'check', 'geo', 'dots')[j],
                 palette=('fresh', 'pastel', 'earth', 'kids')[j], seed=70 + j)
    for j in range(3):
        kp.jar(c, (1.56 + 0.12 * j, 2.18, zz), 0.045, 0.15, ('candy', 'lentils', 'pasta')[j])


def build_table(rng):
    x0, x1 = TB
    c = 'tcab'
    add(c, box(x0, 2.22, 0.78, x0 + 0.018, 2.36, 1.58), 'white_cab')
    add(c, box(x1 - 0.018, 2.22, 0.78, x1, 2.36, 1.58), 'white_cab')
    add(c, box(x0 + 0.018, 2.342, 0.78, x1 - 0.018, 2.36, 1.58), 'white_in')
    add(c, box(x0 + 0.018, 2.22, 0.78, x1 - 0.018, 2.342, 0.798), 'white_cab')
    add(c, box(x0 + 0.018, 2.22, 1.562, x1 - 0.018, 2.342, 1.58), 'white_cab')
    for z in (1.04, 1.30):
        add(c, box(x0 + 0.018, 2.24, z - 0.015, x1 - 0.018, 2.342, z), 'oak_x')
    add('tled', box(x0 + 0.05, 2.24, 1.5605, x1 - 0.05, 2.26, 1.562), 'led_off')
    add('tled_on', box(x0 + 0.05, 2.24, 1.5600, x1 - 0.05, 2.26, 1.561), 'led')
    n = 'tnc'
    for j, mm in enumerate(('ceramic_b', 'ceramic', 'ceramic_s', 'ceramic_b', 'ceramic')):     # mugs
        mug(n, x0 + 0.08 + 0.13 * j, 2.29, 0.798, mm, r=0.036, h=0.085, yaw=-90)
    for j in range(7):                                                                         # spice jars
        kp.jar(n, (x0 + 0.07 + 0.095 * j, 2.29, 1.04), 0.028, 0.10, ('lentils', 'coffee', 'beans', 'rice', 'pasta', 'candy', 'lentils')[j])
    kp.jar(n, (x0 + 0.10, 2.285, 1.30), 0.045, 0.16, 'coffee')
    kp.boxed(n, (x0 + 0.24, 2.29, 1.30), (0.11, 0.07, 0.15), print_='stripes', palette='earth', seed=81)
    add(n, box(x0 + 0.36, 2.335, 1.33, x0 + 0.56, 2.342, 1.52), 'oak_y')                      # small framed print
    add(n, box(x0 + 0.375, 2.332, 1.345, x0 + 0.545, 2.335, 1.505), 'print_art')
    add(n, ellipsoid((x0 + 0.62, 2.30, 1.33), (0.03, 0.03, 0.03), 8), 'lemon')
    # the flap (built closed, standing up in front of the cabinet), its leg (built deployed), the stool
    hy, hz = TFL_H
    add('tfl', box(x0 + 0.02, hy - 0.03, hz, x1 - 0.02, hy, hz + 0.555), 'oak_z')
    add('tfl', box((x0 + x1) / 2 - 0.08, hy - 0.036, hz + 0.50, (x0 + x1) / 2 + 0.08, hy - 0.03, hz + 0.53), 'steel')
    add('tleg', box((x0 + x1) / 2 - 0.03, 1.70, 0.0, (x0 + x1) / 2 + 0.03, 1.74, hz - 0.03), 'oak_z')
    s = 'tstool'
    sx, sy = STOOL_AT
    add(s, lathe(rprof(0.16, 0.44, 0.475, 0.012, 3), 28, (sx, sy)), 'oak_z')
    for a in range(4):
        aa = a * math.pi / 2 + math.pi / 4
        add(s, tube([(sx + 0.13 * math.cos(aa), sy + 0.13 * math.sin(aa), 0.0), (sx + 0.09 * math.cos(aa), sy + 0.09 * math.sin(aa), 0.44)], 0.014, 8), 'oak_z')
    add(s, lathe([(0.105, 0.18), (0.115, 0.18), (0.115, 0.19), (0.105, 0.19)], 24, (sx, sy)), 'oak_z')
    mug('tmug', 2.34, 1.80, hz, 'ceramic_b', yaw=0)


STOOL_AT = (2.50, 1.28)


# ------------------------------------------------------------------------------------------- the storage stairs
def step_x(k):
    return SX0 + SRUN * k, SX0 + SRUN * (k + 1)


def build_stairs(rng):
    for k in range(NST):
        xa, xb = step_x(k)
        xa += 0.0015; xb -= 0.0015
        zt = SRISE * (k + 1)
        c = f'sc{k}'
        add(c, box(xa, SY0, 0.0, xa + 0.018, SY1, zt - 0.03), 'white_cab')
        add(c, box(xb - 0.018, SY0, 0.0, xb, SY1, zt - 0.03), 'white_cab')
        add(c, box(xa + 0.018, SY1 - 0.018, 0.0, xb - 0.018, SY1, zt - 0.03), 'cab_in')
        add(c, box(xa + 0.018, SY0, 0.0, xb - 0.018, SY1 - 0.018, 0.018), 'cab_in')
        wood(c, xa, SY0 - 0.025, zt - 0.03, xb, SY1, zt, 'oak')
        # the pull-out (front at y SY0 - 0.02 .. SY0): open on its west side above a low lip, shelves every 0.29
        d = f'sd{k}'
        ia, ib = xa + 0.022, xb - 0.022
        add(d, box(ia - 0.002, SY0 - 0.02, 0.022, ib + 0.002, SY0, zt - 0.036), 'oak_x')
        add(d, box((ia + ib) / 2 - 0.05, SY0 - 0.028, zt - 0.10, (ia + ib) / 2 + 0.05, SY0 - 0.02, zt - 0.088), 'brass')
        add(d, box(ia, SY0, 0.022, ib, SY1 - 0.03, 0.036), 'cab_in')
        add(d, box(ia, SY1 - 0.045, 0.036, ib, SY1 - 0.03, zt - 0.04), 'cab_in')
        add(d, box(ib - 0.012, SY0, 0.036, ib, SY1 - 0.045, zt - 0.04), 'cab_in')
        add(d, box(ia, SY0, 0.036, ia + 0.012, SY1 - 0.045, 0.08), 'cab_in')
        for j in range(1, k + 1):
            zs = SRISE * j
            add(d, box(ia + 0.012, SY0, zs - 0.012, ib - 0.012, SY1 - 0.045, zs), 'cab_in')
            add(d, box(ia, SY0, zs, ia + 0.012, SY1 - 0.045, zs + 0.035), 'cab_in')
    # contents (one level per 0.29; levels j = 0..k of pull-out k)
    zl = lambda j: (0.036 if j == 0 else SRISE * j)
    cx = lambda k: (step_x(k)[0] + step_x(k)[1]) / 2
    c = 'sdc0'                                                                   # sneakers, toes to the back
    for j, (m, y) in enumerate((('c_wht', 1.76), ('c_coral', 2.02), ('c_navy', 2.26))):
        shoe_pair(c, cx(0), y, zl(0), m, yaw=0, L=0.24, Wd=0.085)
    c = 'sdc1'                                                                   # boots, then a printed tool box and tape rolls
    kp.boxed(c, (cx(1), 1.80, zl(0)), (0.19, 0.30, 0.12), print_='geo', palette='pastel', seed=93)
    kp.boxed(c, (cx(1), 1.80, zl(0) + 0.12), (0.19, 0.30, 0.12), print_='dots', palette='earth', seed=94)
    kp.boxed(c, (cx(1), 2.10, zl(0)), (0.19, 0.30, 0.20), print_='check', palette='earth', seed=91)
    kp.boxed(c, (cx(1), 1.82, zl(1)), (0.19, 0.30, 0.16), print_='stripes', palette='kids', seed=92)
    for q in range(3):
        add(c, lathe([(0.02, zl(1)), (0.045, zl(1)), (0.045, zl(1) + 0.05), (0.02, zl(1) + 0.05)], 18, (cx(1), 2.08 + 0.10 * q)),
            ('c_yel', 'c_blue', 'c_red')[q])
    c = 'sdc2'                                                                   # jeans, printed tees, knits
    cols = [[(60, 74, 110), (90, 120, 170), (70, 90, 130)], [(236, 128, 110), (246, 244, 240), (150, 172, 196), (240, 196, 80)],
            [(196, 210, 190), (230, 214, 190), (176, 160, 210)]]
    for j in range(3):
        for q, y in enumerate((1.80, 2.10)):
            kp.folded(c, cx(2), y, zl(j), (0.19, 0.26, 0.045), cols[j][q:] + cols[j][:q], 4, rng, axis='y',
                      prints=([None, 'stripes', None] if j == 1 else None))
    c = 'sdc3'                                                                   # board games, books, a basket, hats and a bag
    for q in range(4):
        kp.boxed(c, (cx(3), 1.86, zl(0) + 0.045 * q), (0.20, 0.30, 0.045), print_=('geo', 'confetti', 'dots', 'stripes')[q],
                 palette=('kids', 'snack', 'fresh', 'berry')[q], seed=95 + q)
    kp.boxed(c, (cx(3), 2.16, zl(0)), (0.19, 0.24, 0.20), print_='check', palette='pastel', seed=99)
    kp.books(c, step_x(3)[0] + 0.035, 1.66, zl(1), 11, rng, along='y', depth=0.17, h=(0.17, 0.24))
    kp.books(c, step_x(3)[0] + 0.035, 2.00, zl(1), 7, rng, along='y', depth=0.17, h=(0.15, 0.22))
    add(c, rbox((cx(3), 1.86, zl(2) + 0.09), (0.19, 0.28, 0.18), 0.02, 3), 'c_tan')                 # basket (Poly Haven in Blender)
    kp.folded(c, cx(3), 2.16, zl(2), (0.19, 0.24, 0.05), [(236, 170, 170), (150, 172, 196), (240, 214, 140)], 4, rng, axis='y')
    add(c, lathe([(0, zl(3)), (0.09, zl(3)), (0.09, zl(3) + 0.012), (0.055, zl(3) + 0.02), (0.05, zl(3) + 0.10), (0, zl(3) + 0.11)], 24, (cx(3), 1.82)), 'c_tan')
    add(c, rbox((cx(3), 2.14, zl(3) + 0.09), (0.16, 0.20, 0.18), 0.05, 3), 'c_coral')
    kp.folded(c, cx(3), 1.82, zl(3) + 0.11, (0.17, 0.20, 0.04), [(150, 172, 196), (240, 196, 80), (110, 170, 120)], 3, rng, axis='y')
    kp.boxed(c, (cx(3), 1.62 + 0.06, zl(3)), (0.17, 0.10, 0.16), print_='dots', palette='kids', seed=97)
    add(c, tube([(cx(3), 2.07, zl(3) + 0.17), (cx(3), 2.10, zl(3) + 0.25), (cx(3), 2.18, zl(3) + 0.25), (cx(3), 2.21, zl(3) + 0.17)], 0.008, 6), 'leather')
    # handrail on the north wall
    add('srail', tube([(SX0 + 0.05, 2.32, 0.92), (LX0 + 0.10, 2.32, 0.92 + (LX0 + 0.05 - SX0) * SRISE / SRUN)], 0.018, 10), 'oak_x')
    for xx in (SX0 + 0.15, LX0 - 0.05):
        zz = 0.92 + (xx - SX0 - 0.05) * SRISE / SRUN
        add('srail', tube([(xx, 2.32, zz), (xx, 2.37, zz)], 0.008, 6), 'steel')


# ------------------------------------------------------------------------------------------- loft, sofa bed, shower pod
def build_loft(rng):
    l = 'loft'
    wood(l, LX0, LY0, LZ - 0.05, IX1 - 0.003, IY1 - 0.004, LZ, 'oak')
    add(l, box(LX0, LY0, 0.0, LX0 + 0.05, LY0 + 0.05, LZ - 0.05), 'white_cab')           # corner post
    add(l, box(LX0 + 0.05, LY0 - 0.012, LZ - 0.13, IX1 - 0.003, LY0, LZ), 'oak_x')           # front fascia
    add('uled', box(LX0 + 0.10, LY0 + 0.06, LZ - 0.056, IX1 - 0.12, LY0 + 0.085, LZ - 0.0505), 'led_off')
    add('uled_on', box(LX0 + 0.10, LY0 + 0.06, LZ - 0.057, IX1 - 0.12, LY0 + 0.085, LZ - 0.0515), 'led')
    r = 'lrail'
    for x in (4.42, 5.16, 5.90):
        add(r, box(x - 0.02, LY0 + 0.005, LZ, x + 0.02, LY0 + 0.045, LZ + 0.30), 'oak_z')
    add(r, box(4.38, LY0, LZ + 0.30, 5.94, LY0 + 0.05, LZ + 0.33), 'oak_x')
    # loft contents
    add('lmat', rbox((4.99, 1.745, LZ + 0.09), (1.92, 1.23, 0.18), 0.05, 5), 'mattress')
    duvet('lduv', 4.04, 5.55, 1.11, 2.37, LZ + 0.205, LZ + 0.07, 'duvet', 5, 'sw')
    pillow('lpil0', (5.80, 1.46, LZ + 0.30), (0.56, 0.15, 0.36), -0.30, 'pil_white', yaw=-math.pi / 2)
    pillow('lpil1', (5.80, 2.04, LZ + 0.30), (0.56, 0.15, 0.36), -0.30, 'pil_white', yaw=-math.pi / 2)
    pillow('lpil2', (5.66, 1.75, LZ + 0.27), (0.44, 0.13, 0.30), -0.22, 'cush_b', yaw=-math.pi / 2)
    duvet('lthr', 4.06, 4.45, 1.11, 2.37, LZ + 0.24, LZ + 0.10, 'throw', 9, 'w', r=0.03, puff=0.0)
    # reading light on the north wall over the pillows, and a book ledge
    a = 'lamp'
    add(a, box(5.48, 2.36, 1.98, 5.56, 2.38, 2.06), 'brass')
    add(a, tube([(5.52, 2.36, 2.02), (5.52, 2.24, 2.06)], 0.008, 8), 'brass')
    add(a, lathe([(0.0, 2.10), (0.016, 2.10), (0.07, 2.00), (0.075, 1.99), (0.0, 2.02)], 24, (5.52, 2.21)), 'shade')
    add('lamp_on', ellipsoid((5.52, 2.21, 2.025), (0.03, 0.03, 0.022), 10), 'bulb')
    wood('ledge', 4.15, 2.26, 1.84, 5.25, 2.385, 1.865, 'oak')
    kp.books('lbooks', 4.20, 2.27, 1.865, 16, rng, along='x', depth=0.10, h=(0.15, 0.21))
    plant('lbooks', 5.10, 2.32, 1.865, 0.045, 0.08, rng, n=9)


def build_sofa(rng):
    x0, x1, y0, y1 = SOFA
    s = 'sofa'
    add(s, box(x0, y0, 0.06, x0 + 0.10, y1, 0.60), 'sofa_fab')                 # arms
    add(s, box(x1 - 0.10, y0, 0.06, x1, y1, 0.60), 'sofa_fab')
    add(s, box(x0 + 0.10, y0, 0.06, x1 - 0.10, y0 + 0.025, 0.40), 'sofa_fab')  # front of the base
    add(s, box(x0 + 0.10, y1 - 0.10, 0.06, x1 - 0.10, y1 - 0.075, 0.42), 'sofa_fab')
    add(s, box(x0 + 0.10, y0 + 0.025, 0.06, x1 - 0.10, y1 - 0.10, 0.08), 'cab_in')
    add(s, box(x0 + 0.10, y1 - 0.075, 0.06, x1 - 0.10, y1, 0.48), 'sofa_fab')
    for (x, y) in ((x0 + 0.05, y0 + 0.05), (x1 - 0.05, y0 + 0.05), (x0 + 0.05, y1 - 0.05), (x1 - 0.05, y1 - 0.05)):
        add(s, lathe([(0, 0), (0.025, 0), (0.02, 0.06), (0, 0.06)], 14, (x, y)), 'oak_z')
    # the lifting seat: a board and two seat cushions (hinged at its back edge)
    t = 'sseat'
    add(t, box(x0 + 0.105, y0 + 0.002, 0.40, x1 - 0.105, y1 - 0.105, 0.42), 'oak_y')
    xm = (x0 + x1) / 2
    for a, b_ in ((x0 + 0.11, xm - 0.005), (xm + 0.005, x1 - 0.11)):
        add(t, rbox(((a + b_) / 2, (y0 + y1 - 0.10) / 2, 0.49), (b_ - a, y1 - y0 - 0.11, 0.14), 0.05, 5), 'sofa_fab')
    for a, b_ in ((x0 + 0.11, xm - 0.005), (xm + 0.005, x1 - 0.11)):
        add('sback', xform(rbox((0, 0, 0), (b_ - a, 0.16, 0.40), 0.06, 5), T((a + b_) / 2, y1 - 0.12, 0.78) @ R('x', 0.16)), 'cush_b')
    pillow('spil', (x0 + 0.34, y1 - 0.26, 0.70), (0.42, 0.13, 0.38), 0.20, 'cush_w', yaw=0.15)
    pillow('spil', (x1 - 0.36, y1 - 0.26, 0.70), (0.42, 0.13, 0.38), 0.20, 'throw', yaw=-0.12)
    # inside the base: a striped duvet roll, pillows, folded blankets, a printed box
    c = 'sinn'
    zf = 0.08
    add(c, tube([(x0 + 0.16, y0 + 0.20, zf + 0.13), (x0 + 0.86, y0 + 0.20, zf + 0.13)], 0.13, 20), 'duvet')
    for k in range(2):
        add(c, rbox((x0 + 0.40 + 0.40 * k, y0 + 0.54, zf + 0.09), (0.38, 0.26, 0.17), 0.06, 5), 'pil_white')
    kp.folded(c, x0 + 1.10, y0 + 0.28, zf, (0.36, 0.30, 0.06), [(196, 210, 190), (246, 244, 240), (150, 172, 196)], 5, rng, axis='x', tex='knitted_fleece')
    kp.folded(c, x0 + 1.48, y0 + 0.28, zf, (0.36, 0.30, 0.06), [(236, 170, 170), (230, 214, 190), (246, 244, 240)], 5, rng, axis='x', tex='knitted_fleece')
    kp.boxed(c, (x0 + 1.30, y0 + 0.58, zf), (0.66, 0.20, 0.22), print_='stripes', palette='pastel', seed=101)
    add(c, tube([(x0 + 0.16, y0 + 0.20, zf + 0.30), (x0 + 0.86, y0 + 0.20, zf + 0.30)], 0.06, 16), 'throw')
    for k in range(2):
        add(c, rbox((x0 + 0.40 + 0.40 * k, y0 + 0.54, zf + 0.24), (0.36, 0.24, 0.13), 0.05, 5), ('cush_b', 'c_coral')[k])
    kp.folded(c, x0 + 1.10, y0 + 0.28, zf + 0.29, (0.34, 0.28, 0.05), [(150, 172, 196), (240, 214, 140)], 2, rng, axis='x', tex='knitted_fleece')
    kp.folded(c, x0 + 1.48, y0 + 0.28, zf + 0.29, (0.34, 0.28, 0.05), [(110, 170, 120), (236, 128, 110)], 2, rng, axis='x', tex='knitted_fleece')


def build_pod(rng):
    x0, x1, y0, y1, zt = POD
    p = 'pod'
    for bb in (box(x0, y0, 0.0, x0 + 0.04, 0.28, zt), box(x0, 0.92, 0.0, x0 + 0.04, y1, zt), box(x0, 0.28, 2.05, x0 + 0.04, 0.92, zt),
               box(x0 + 0.04, y1 - 0.04, 0.0, x1, y1, zt), box(x0 + 0.04, y0, 0.0, x1, y0 + 0.04, zt), box(x0, y0, zt, x1, y1, zt + 0.04)):
        add(p, bb, 'white_cab')
    for bb in (box(x0 + 0.04, y1 - 0.045, 0.06, x1 - 0.02, y1 - 0.04, zt - 0.002), box(x0 + 0.04, y0 + 0.04, 0.06, x1 - 0.02, y0 + 0.045, zt - 0.002)):
        add(p, bb, 'tile_pod')
    add(p, box(x1 - 0.025, y0 + 0.045, 0.06, x1 - 0.02, y1 - 0.045, zt - 0.002), 'tile_pod')
    add(p, box(x0 + 0.04, y0 + 0.04, 0.0, x1 - 0.02, y1 - 0.04, 0.06), 'ceramic')
    add(p, lathe([(0, 0.0605), (0.035, 0.0605), (0.035, 0.062), (0, 0.062)], 16, ((x0 + x1) / 2, (y0 + y1) / 2)), 'chrome')
    add(p, tube([(x1 - 0.03, (y0 + y1) / 2, 2.15), (x1 - 0.30, (y0 + y1) / 2, 2.15)], 0.012, 8), 'chrome')
    add(p, lathe([(0, 2.13), (0.12, 2.13), (0.12, 2.15), (0, 2.15)], 28, (x1 - 0.30, (y0 + y1) / 2)), 'chrome')
    add(p, tube([(x1 - 0.03, 0.80, 0.95), (x1 - 0.03, 0.80, 1.55)], 0.010, 8), 'chrome')
    n = 'pnic'                                                     # niche shelves on the back (east) wall: towels and bottles
    for z in (1.08, 1.42):
        add(n, box(x1 - 0.14, y0 + 0.16, z - 0.012, x1 - 0.025, y0 + 0.62, z), 'oak_y')
    for q, m in enumerate(('c_coral', 'c_teal', 'c_yel', 'cush_b')):
        towel_roll(n, x1 - 0.085, y0 + 0.21 + 0.13 * q, 1.08, 0.05, 0.10, m, axis='x')
    for q in range(5):
        bottle(n, x1 - 0.08, y0 + 0.20 + 0.10 * q, 1.42, 0.026, 0.16 - 0.03 * (q % 2), ('g_mint', 'c_coral', 'g_sky', 'g_rose', 'c_yel')[q])
    for q, m in enumerate(('c_pink', 'g_sky', 'c_grn', 'c_coral')):
        towel_roll(n, x1 - 0.085, y0 + 0.21 + 0.13 * q, 1.18, 0.05, 0.10, m, axis='x')
    for z in (1.70,):
        add(n, box(x1 - 0.14, y0 + 0.16, z - 0.012, x1 - 0.025, y0 + 0.62, z), 'oak_y')
    for q in range(6):
        bottle(n, x1 - 0.08, y0 + 0.19 + 0.085 * q, 1.70, 0.022, 0.13 - 0.02 * (q % 2), ('c_teal', 'g_amber', 'c_pink', 'g_mint', 'c_blue', 'g_rose')[q])
    d = 'pdoor'
    add(d, box(x0 - 0.016, 0.285, 0.02, x0 - 0.002, 0.915, 2.04), 'frost')
    add(d, box(x0 - 0.018, 0.282, 0.02, x0, 0.29, 2.04), 'alu_w')
    add(d, box(x0 - 0.018, 0.91, 0.02, x0, 0.918, 2.04), 'alu_w')
    add(d, tube([(x0 - 0.04, 0.86, 0.90), (x0 - 0.04, 0.86, 1.30)], 0.010, 8), 'chrome')


# ------------------------------------------------------------------------------------------- dust, lawn, build
DUST = [(0.40 + 1.30 * k, -0.30, 1.35 if k % 2 else 1.15) for k in range(5)] + [(-0.30, 0.45 + 0.75 * k, 1.15) for k in range(3)]


def build_outdoors():
    add('room', box(-60, -60, ZB - 0.06, 60, 60, ZB), 'lawn')
    if not BLENDER_RUN:                                                      # the code renderer's sky (Blender: HDRI)
        for bb in (box(-60, 58, ZB, 60, 60, 40), box(-60, -60, ZB, 60, -58, 40), box(-60, -60, ZB, -58, 60, 40), box(58, -60, ZB, 60, 60, 40),
                   box(-60, -60, 38, 60, 60, 40)):
            add('skybox', bb, 'sky')
    if BLENDER_RUN:                                                          # landing dust: soft camera-facing cards
        for k in range(len(DUST)):
            V = np.array([[[-0.5, 0.0, -0.5], [-0.5, 0.0, 0.5]], [[0.5, 0.0, -0.5], [0.5, 0.0, 0.5]]])
            add(f'dust{k}', grid_tris(V), 'dust')


MAN = None
LOOK = dict(skin=(214, 170, 140), top=(190, 112, 90), bottom=(70, 86, 116), shoes=(244, 244, 242), sole=(250, 250, 250),
            hair=(58, 44, 34), hair_style='short', sleeves='short', print=None, fabric=True)


def build():
    global MAN
    materials()
    rng = np.random.default_rng(9)
    build_outdoors()
    build_shell()
    build_doors()
    build_entry()
    build_side()
    build_glass()
    build_floor_lights()
    build_fridge(rng)
    build_kitchen(rng)
    build_table(rng)
    build_stairs(rng)
    build_loft(rng)
    build_sofa(rng)
    build_pod(rng)
    add('_t', (np.array([[[0, 0, -5.0], [0.001, 0, -5.0], [0, 0.001, -5.0]]]), np.array([[[0, 0, 1.0]] * 3])), 'white_in')
    MAN = fg.Person('m', 'man', look=LOOK).build('stand', at=(-1.0, 1.21, 90.0))
    ct_hair(MAN)
    if ph is not None and KIT:
        kit_looks()
        ph.model('shrub0', 'shrub_02', at=(-2.6, 3.6, ZB), height=1.1, yaw=30, proxy_mat='leaf2')
        ph.model('shrub1', 'shrub_04', at=(7.4, 3.2, ZB), height=1.0, yaw=200, proxy_mat='leaf2')
        ph.model('kplant', 'potted_plant_01', at=(1.97, 2.25, 1.63), height=0.30, yaw=40, proxy_mat='leaf2')
        ph.model('dplant', 'potted_plant_04', at=(5.55, -1.85, 0.002), height=0.85, yaw=120, proxy_mat='leaf2')
        ph.model('tbowl', 'wooden_bowl_01', at=(2.34, 2.02, TFL_H[1]), size=0.24, proxy_mat='wood_board')
        ph.model('tfruit', 'food_apple_01', at=(2.36, 2.02, TFL_H[1] + 0.03), height=0.075, proxy_mat='c_red')
        ph.model('sdc3', 'wicker_basket_01', at=((step_x(3)[0] + step_x(3)[1]) / 2, 1.86, SRISE * 2), size=0.24, yaw=90, mode='ride',
                 proxy_mat='c_tan')
        ph.credits(HERE)
    else:
        plant('kplant', 1.97, 2.25, 1.63, 0.05, 0.09, rng, n=9)
        plant('dplant', 5.55, -1.85, 0.002, 0.14, 0.30, rng, n=12)
        add('tbowl', lathe([(0, TFL_H[1]), (0.06, TFL_H[1]), (0.12, TFL_H[1] + 0.07), (0, TFL_H[1] + 0.02)], 20, (2.34, 2.02)), 'wood_board')
        add('tfruit', ellipsoid((2.36, 2.02, TFL_H[1] + 0.07), (0.037, 0.037, 0.037), 10), 'c_red')


def ct_hair(fig):
    """A fuller short cut for the man (the kit's 'short' shell reads as a cap from behind): a thicker crown, swept tufts on
    top and at the sides, tapering at the nape. Added to his head piece in its bind pose."""
    p = fig.p
    g, tz = p['girth'], p['tz']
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
            n = d / r; n /= np.linalg.norm(n)
            pos = c + d * r + n * (0.020 * size)
            td = back - np.dot(back, n) * n
            if np.linalg.norm(td) < 1e-3:
                td = np.array([0, 0, -1.0]) - np.dot([0, 0, -1.0], n) * n
            td /= np.linalg.norm(td)
            xd = np.cross(td, n)
            M = np.eye(4); M[:3, 0] = xd; M[:3, 1] = td; M[:3, 2] = n; M[:3, 3] = pos
            parts.append(xform(ellipsoid((0, 0, 0), (0.030 * size, 0.050 * size, 0.014 * size), 10), M @ R('z', 0.25 * ((k % 3) - 1))))
    for PN in parts:
        add(f'{fig.inst}_head', xform(PN, fig.bind['head']), fig.mats['hair'])


# ------------------------------------------------------------------------------------------- camera
def P(x, y, z, yaw, pitch, vf=84.0):
    return dict(pos=(x, y, z), yaw=yaw, pitch=pitch, vf=vf)


def look(x, y, z, tx, ty, tz, vf=84.0):
    dx, dy, dz = tx - x, ty - y, tz - z
    return P(x, y, z, math.degrees(math.atan2(dx, dy)), math.degrees(math.atan2(dz, math.hypot(dx, dy))), vf)


# (t0, t1, (start, end), cut_in)
ST = [
    (0.00, 1.15, (look(-2.30, -2.15, 0.50, 1.80, 1.20, 1.25, 82), look(-2.05, -1.90, 0.56, 1.80, 1.20, 1.20, 78)), False),  # 0 hook
    (1.30, 2.55, (look(-3.70, -0.25, 1.65, 0.00, 1.30, 1.05, 72), look(-3.40, 0.40, 1.60, 0.00, 1.30, 1.05, 68)), False),   # 1 doors
    (2.70, 5.25, (look(-1.70, -4.70, 1.75, 3.10, 0.70, 0.85, 80), look(-1.05, -4.05, 1.62, 3.10, 0.70, 0.90, 76)), False),  # 2 the side folds
    (5.45, 7.00, (look(2.30, -1.90, 1.25, 3.20, 1.60, 0.95, 82), look(2.25, 0.30, 1.10, 3.80, 1.60, 1.30, 86)), False),    # 3 glide in, low
    (7.20, 9.80, (look(2.55, 0.32, 1.50, 1.00, 2.20, 1.05, 82), look(2.22, 0.62, 1.42, 0.95, 2.20, 1.05, 78)), False),    # 4 kitchen builds
    (10.00, 12.60, (look(2.02, 0.50, 1.50, 1.70, 1.80, 0.36, 76), look(1.90, 0.62, 1.44, 1.70, 1.85, 0.34, 72)), False),   # 5 drawers
    (12.80, 14.60, (look(1.40, 0.12, 1.55, 0.60, 1.95, 1.12, 82), look(1.30, 0.28, 1.50, 0.60, 1.95, 1.15, 78)), False),   # 6 fridge, overhead
    (14.80, 17.20, (look(2.92, 0.45, 1.32, 2.45, 2.20, 0.98, 78), look(2.72, 0.80, 1.24, 2.45, 2.20, 1.00, 70)), False),   # 7 table
    (17.40, 19.10, (look(2.70, 0.50, 1.25, 4.90, 1.85, 0.85, 82), look(2.95, 0.60, 1.20, 4.90, 1.85, 0.80, 78)), False),   # 8a loft + sofa
    (19.30, 21.00, (look(4.25, 0.48, 1.28, 4.95, 1.95, 0.30, 76), look(4.30, 0.62, 1.24, 4.95, 1.95, 0.32, 72)), False),   # 8b seat lifts
    (21.20, 24.40, (look(2.36, 0.48, 0.98, 3.42, 1.72, 0.66, 78), look(2.50, 0.62, 1.02, 3.42, 1.72, 0.66, 74)), False),   # 9 wow: stairs
    (24.60, 27.20, (look(2.52, 0.62, 1.98, 3.50, 1.40, 0.70, 74), look(2.72, 0.74, 1.86, 3.50, 1.40, 0.70, 70)), False),   # 10 wow: drawers
    (27.40, 30.00, (look(3.20, 0.45, 2.18, 5.00, 1.75, 1.45, 80), look(3.45, 0.55, 2.12, 5.00, 1.75, 1.45, 76)), False),   # 11 the loft fills
    (30.20, 32.20, (look(3.62, 0.54, 1.48, 5.60, 0.60, 1.22, 66), look(3.88, 0.52, 1.44, 5.60, 0.60, 1.22, 60)), False),   # 12 shower pod
    (32.40, 36.30, (look(1.72, 0.18, 1.62, 3.55, 1.60, 1.20, 80), look(3.52, 0.12, 1.55, 3.95, 1.45, 1.55, 84)), False),   # 13 he climbs; ends on his left side
    (36.50, 38.40, (look(2.75, 0.32, 1.58, 3.85, 1.55, 1.25, 80), look(2.55, -3.00, 1.90, 3.05, 1.20, 1.05, 80)), False),  # 14 pull back
    (38.40, DUR, (look(0.30, -3.30, 1.70, 3.20, 1.20, 1.15, 80), look(1.05, -2.95, 1.52, 3.20, 1.20, 1.15, 78)), False),   # 15 final wide
]
LAND = 0.28
PAN = 14.0                                       # degrees of pan across each shot


def _pose(a, b, s):
    c = lerp_cam(a, b, s, lift=0.0)
    c['vfov'] = a['vf'] + (b['vf'] - a['vf']) * s
    return c


def shake(c, t):
    tau = t - LAND
    if tau <= 0 or tau > 0.6:
        return c
    k = math.exp(-tau / 0.11)
    p = np.array(c['pos']) + 0.035 * k * np.array([math.sin(2 * math.pi * 17 * tau), 0.4 * math.cos(2 * math.pi * 13 * tau),
                                                     math.sin(2 * math.pi * 23 * tau + 0.6)])
    c = dict(c); c['pos'] = tuple(p); c['pitch'] = c['pitch'] + 0.9 * k * math.sin(2 * math.pi * 19 * tau)
    return c


def camera(t):
    if REST and REST_CAM:
        q = [float(v) for v in REST_CAM.split(';')[min(int(t), REST_CAM.count(';'))].split(',')]
        c = look(*q[:6], q[6] if len(q) > 6 else 84); c['vfov'] = c.pop('vf')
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
            elif i == 14:
                s = smooth(u)
            else:
                s = 0.55 * u + 0.45 * (1 - (1 - u) ** 3)
            c = _pose(a, b, s)
            if 0 < i < len(ST) - 1:                  # a pan inside every shot (pans lift the motion more than glides)
                c['yaw'] += PAN * (0.3 if i == 9 else 1.0) * (1 if i % 2 else -1) * (s - 0.5)
            return shake(c, t)
        n0, _, (na, nb), cut = ST[i + 1]
        if t < n0:
            if cut:
                return _pose(a, b, 1.0 + (t - t1) / (t1 - t0))
            u = smooth((t - t1) / (n0 - t1))
            A, Bc = _pose(a, b, 1.0), _pose(na, nb, 0.0)
            if 0 < i < len(ST) - 1:
                A['yaw'] += PAN * (0.3 if i == 9 else 1.0) * (1 if i % 2 else -1) * 0.5
            if 0 < i + 1 < len(ST) - 1:
                Bc['yaw'] -= PAN * (0.3 if i + 1 == 9 else 1.0) * (1 if (i + 1) % 2 else -1) * 0.5
            c = lerp_cam(A, Bc, u, lift=2.0)
            c['vfov'] = A['vfov'] + (Bc['vfov'] - A['vfov']) * u
            return c
    return _pose(*ST[-1][2], 1.0)


# ------------------------------------------------------------------------------------------- beat sheet (seconds)
WALK0 = [(0.65, (-1.95, -0.15, 45.0)), (1.55, (-0.55, 1.21, 90.0))]
DOOR_T = (1.72, 2.05, 2.40)                      # pull starts, he lets go, the doors hit their stops
FOLD_T = (2.92, 3.85)
LEG_T = (3.64, 3.90)
GTRK_T = 4.10
GP_T = (4.64, 4.50, 4.36, 4.22)                  # sliders 0..3 start (each 0.30 s)
GOPEN_T = (5.50, 5.90)
FL_T = (6.70, 6.50, 6.30, 6.10, 5.90)            # oak floor sections 0..4 land
CL_T = (6.75, 6.88, 7.01)
FR_T, KB_T = 7.42, 7.66
WT_T, SINK_T, TAP_T, HOB_T, SP_T = 7.82, 7.96, 8.08, 8.20, 8.32
KS_T = (8.44, 8.56)
KLED_T = 8.66
KSC_T = (8.78, 8.92)
KPL_T = 9.04
KOC_T = 9.28
KD_T = ((10.35, 10.60, 10.92, 11.12), (10.82, 11.07, 11.39, 11.59), (11.29, 11.54, 11.78, 11.96))   # out0, out1, in0, in1
FRD_T = (13.00, 13.40, 14.25, 14.50)
KOF_T = (13.55, 13.90, 14.10, 14.36)
TCAB_T = 15.08
TFL_T = (15.35, 15.75)
TLEG_T = (15.72, 15.96)
STOOL_T = (16.00, 16.30)
TBOWL_T, TFRUIT_T, TMUG_T = 16.38, 16.46, 16.58
STOOL_TUCK = (21.00, 21.30)
LOFT_T, LRAIL_T = 17.85, 18.02
SOFA_T = 18.40
SBACK_T = (18.52, 18.60)
SPIL_T = 18.72
ULED_T = 18.86
SEAT_T = (19.35, 19.70, 20.62, 20.86)
STEP_T = (21.42, 21.64, 21.86, 22.08)
SRAIL_T = 22.26
SD_T = [[(22.30, 22.55, 23.40, 23.60), (24.65, 24.90, 26.78, 26.98), (33.08, 33.33, 33.70, 33.90)], [(22.75, 23.00, 23.85, 24.05), (24.80, 25.05, 26.58, 26.78)],
        [(23.20, 23.45, 26.38, 26.58)], [(23.65, 23.90, 26.18, 26.38)]]
SD_DIST = 0.55
LMAT_T, LDUV_T, LPIL_T, LTHR_T = 27.62, 27.95, (28.15, 28.28, 28.42), 28.60
LAMP_T, LAMPON_T, WIN_T, LEDGE_T, LBOOK_T = 28.80, 29.00, 29.20, 29.40, 29.55
POD_T = (30.35, 30.70)
PDOOR_T = (31.00, 31.40, 31.85, 32.10)
FINAL_T = 38.4


# ------------------------------------------------------------------------------------------- lights (fixed slots)
LSKY = (2.4, 2.6, 3.0)
LSUN = (26000.0, 25000.0, 23000.0)
LFILL = (1.9, 1.88, 1.85)
LBOX = (7.5, 7.3, 7.0)


def kk(L, f):
    return tuple(v * f for v in L)


def ramp(t, on, off=1e9, r=0.08):
    return c01((t - on) / r) * (1 - c01((t - off) / r))


def lights(mats4, vis):
    t = mats4['_t'][0, 3] if '_t' in mats4 else (0.0 if not REST else -1.0)
    R_ = 1.0 if REST else 0.0
    pv = 0.0 if BLENDER_RUN else 1.0                 # preview-only sky and sun (Blender: the HDRI)
    Ls = []
    Ls.append(rect_light((-14.0, -14.0, 12.0), (0.0, 30.0, 0.0), (30.0, 0.0, 0.0), kk(LSKY, pv), always=1))                       # 0 sky (down)
    sc = np.array([3.0, 1.2, 1.2]) - SUN_DIR * 30.0
    Ls.append(spot_rect(tuple(sc), tuple(SUN_DIR), 0.5, kk(LSUN, pv), 0.0))                                        # 1 sun
    fo = max(R_, 0.45 * ramp(t, DOOR_T[0] + 0.1, r=0.3), ramp(t, FOLD_T[1] - 0.2, r=0.5))
    Ls.append(facing((3.0, 0.32, 1.25), (0, 1, 0), 5.6, 2.1, kk(LFILL, 0.75 * fo)))                                 # 2 fill from the opening
    for k, x in enumerate((1.05, 2.45, 3.45)):
        on = max(R_, ramp(t, CL_T[k], r=0.05))
        Ls.append(rect_light((x - 0.38, 1.095, 2.440), (0.76, 0, 0), (0, 0.11, 0), kk(LBOX, 1.6 * on)))            # 3-5 ceiling lights (down)
    on = max(R_, ramp(t, KLED_T, r=0.05))
    Ls.append(rect_light((KR[0] + 0.06, 2.14, 1.276), (KR[1] - KR[0] - 0.12, 0, 0), (0, 0.02, 0), kk(LBOX, 2.2 * on)))   # 6 under-shelf strip
    fr = max(R_, ramp(t, FRD_T[0] + 0.05, FRD_T[2] + 0.1, 0.15))
    Ls.append(facing((0.41, 1.95, 1.90), (0, 0.3, -1), 0.40, 0.30, kk(LBOX, 3.4 * fr)))                           # 7 fridge light
    ko = max(R_, ramp(t, KOF_T[0] + 0.05, KOF_T[2] + 0.1, 0.15))
    Ls.append(facing((1.40, 1.30, 1.70), (0, 1, 0.6), 1.3, 0.4, kk(LFILL, 2.2 * ko)))                              # 8 into the overhead cabinet
    tn = max(R_, ramp(t, TFL_T[0] + 0.25, r=0.06))
    Ls.append(rect_light((TB[0] + 0.05, 2.24, 1.559), (TB[1] - TB[0] - 0.10, 0, 0), (0, 0.02, 0), kk(LBOX, 1.6 * tn)))    # 9 table niche strip
    ul = max(R_, ramp(t, ULED_T, r=0.05))
    Ls.append(rect_light((LX0 + 0.10, LY0 + 0.06, LZ - 0.058), (IX1 - 0.12 - LX0 - 0.10, 0, 0), (0, 0.025, 0), kk(LBOX, 2.4 * ul)))   # 10 under-loft strip
    sd = max(R_, ramp(t, STEP_T[0], r=0.4))
    Ls.append(facing((3.35, 0.55, 0.95), (0, 1, -0.25), 1.6, 1.4, kk(LFILL, 1.2 * sd)))                            # 11 toward the stairs
    lf = max(R_, ramp(t, LMAT_T - 0.4, r=0.3))
    Ls.append(rect_light((4.10, 1.20, 2.45), (0, 1.1, 0), (1.8, 0, 0), kk(LFILL, 1.1 * lf)))                         # 12 loft fill (down)
    lo = max(R_, ramp(t, LAMPON_T, r=0.05))
    Ls.append(sphere_light((5.52, 2.21, 2.025), 0.02, kk((60.0, 52.0, 40.0), lo)))                                 # 13 reading light
    po = max(R_, ramp(t, PDOOR_T[0] + 0.05, PDOOR_T[2] + 0.1, 0.15))
    Ls.append(rect_light((5.10, 0.30, 2.28), (0, 0.6, 0), (0.7, 0, 0), kk(LBOX, 1.0 * po)))                         # 14 pod light (down)
    Ls.append(facing((-3.5, 1.0, 0.6), (1, -0.15, -0.05), 3.5, 2.0, kk(LFILL, 1.4 * pv + 1.2 * (1 - pv))))       # 15 west end fill (low)
    so = max(R_, ramp(t, SEAT_T[0] + 0.1, SEAT_T[2] + 0.1, 0.15))
    Ls.append(facing((4.95, 1.10, 1.30), (0, 0.5, -1), 1.4, 0.4, kk(LFILL, 2.4 * so)))                              # 16 into the sofa base
    return Ls


BLENDER = dict(
    exposure=-0.6,
    persistent=False,
    look='AgX - Medium High Contrast',
    separate=[],
    glass=[],
    translucent={'frost': 0.6},
    fill_lights=[2, 7, 8, 11, 12, 14, 15, 16],
    wood_scale=(55.0, 1.6),
    bake_px={'floor': 0.0015},
    shutter=0.35,
    geo_bevel=0.004,
    geo_bevel_skip=('room', 'skybox', 'cbody', 'side', 'dS', 'dN', 'fl', 'm_', 'duv', 'lduv', 'lthr', 'lpil', 'spil', 'lmat', 'sinn',
                    'sdc', 'kdc', 'ksc', 'kocc', 'frc', 'frd', 'tnc', 'pnic', 'dust', 'lbooks', 'blind', 'gp', 'gtrk', 'sseat', 'sback',
                    'tmug', 'kplant', 'dplant', 'shrub', 'tbowl', 'tfruit', 'ktap', 'win', 'lamp', 'srail'),
    transparent_bounces=8,
)


def world_hook(bpy, sc, world):
    """Blender only: the Poly Haven sky (HDRI) as the world, turned so its sun comes from SUN_AZ."""
    if ph is None:
        return
    path = os.path.join(ph.ASSETS, 'hdri', f'{HDRI}_1k.hdr')
    if not os.path.exists(path):
        url = ph._pick(ph.files(HDRI)['hdri'], '1k')['hdr']['url']
        ph._get(url, path)
    img = bpy.data.images.load(path)
    px = np.array(img.pixels[:], np.float32).reshape(img.size[1], img.size[0], 4)[..., :3].sum(-1)
    iy, ix = np.unravel_index(int(px.argmax()), px.shape)
    u = (ix + 0.5) / img.size[0]                    # Blender equirect: u = atan2(d.y, -d.x) / 2pi + 0.5
    sun_az_img = 180.0 - (u - 0.5) * 360.0          # azimuth (deg from +x, counter-clockwise) of the image's sun
    want = 90.0 - SUN_AZ                            # SUN_AZ is clockwise from +y (north)
    rot = math.radians(sun_az_img - want)           # the mapping turns the lookup vector: world az = image az - rot
    nt = world.node_tree
    bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
    env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = img
    mp = nt.nodes.new('ShaderNodeMapping'); tc = nt.nodes.new('ShaderNodeTexCoord')
    mp.inputs['Rotation'].default_value = (0.0, 0.0, rot)
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
    nt.links.new(env.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = float(os.environ.get('CT_HDRI', '1.5'))
    dm = bpy.data.materials.get('dust')                # the landing dust: soft cards with a radial alpha falloff
    if dm is not None:
        dn, dl = dm.node_tree.nodes, dm.node_tree.links
        dn.clear()
        o = dn.new('ShaderNodeOutputMaterial'); tr = dn.new('ShaderNodeBsdfTransparent')
        df = dn.new('ShaderNodeBsdfPrincipled')
        df.inputs['Base Color'].default_value = (0.86, 0.83, 0.78, 1.0); df.inputs['Roughness'].default_value = 1.0
        df.inputs['Emission Color'].default_value = (0.90, 0.88, 0.84, 1.0); df.inputs['Emission Strength'].default_value = 0.35
        tc = dn.new('ShaderNodeTexCoord')
        ln = dn.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'
        mr = dn.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 0.5
        mr.inputs['To Min'].default_value = 1.0; mr.inputs['To Max'].default_value = 0.0
        pw = dn.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.0
        nz = dn.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 4.0; nz.inputs['Detail'].default_value = 4.0
        m1 = dn.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'
        m2 = dn.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; m2.inputs[1].default_value = float(os.environ.get('CT_DUST', '0.55'))
        mc = dn.new('ShaderNodeMath'); mc.operation = 'MINIMUM'; mc.inputs[1].default_value = 0.85
        mx = dn.new('ShaderNodeMixShader')
        dl.new(tc.outputs['Object'], ln.inputs[0]); dl.new(ln.outputs['Value'], mr.inputs['Value'])
        dl.new(mr.outputs['Result'], pw.inputs[0]); dl.new(tc.outputs['Object'], nz.inputs['Vector'])
        dl.new(pw.outputs['Value'], m1.inputs[0]); dl.new(nz.outputs['Fac'], m1.inputs[1])
        dl.new(m1.outputs['Value'], m2.inputs[0]); dl.new(m2.outputs['Value'], mc.inputs[0])
        dl.new(mc.outputs['Value'], mx.inputs['Fac'])
        dl.new(tr.outputs['BSDF'], mx.inputs[1]); dl.new(df.outputs['BSDF'], mx.inputs[2])
        dl.new(mx.outputs['Shader'], o.inputs['Surface'])
    base = BLENDER['exposure']                         # outdoor shots get a brighter exposure (keyed per frame)
    for f in range(int(round(DUR * FPS))):
        c = camera(f / FPS)
        x, y = c['pos'][0], c['pos'][1]
        ext = max(c01((-0.1 - y) / 0.9), c01((-0.1 - x) / 0.9))
        sc.view_settings.exposure = base + EXT_BOOST * ext * (0.55 if f / FPS > 34 else 1.0)
        sc.keyframe_insert(data_path='view_settings.exposure', frame=f + 1)
    print(f'world_hook: {HDRI}, image sun at px ({ix}, {iy}), rotation {math.degrees(rot):.1f} deg', flush=True)


# ------------------------------------------------------------------------------------------- motion helpers
def door_angle(t, o, c, deg, out=0.40, shut=0.24, ease=0.8):
    """Swing angle (radians, >= 0): opens over `out` from o (eased with a small overshoot), shuts over `shut` from c."""
    a = 0.0
    if t >= o:
        a = math.radians(deg) * eob(c01((t - o) / out), ease)
    if t >= c:
        u = c01((t - c) / shut)
        a = math.radians(deg) * (1 - u * u)
        tau = t - c - shut
        if tau > 0:
            a = -math.radians(1.2) * math.exp(-tau / 0.05) * abs(math.sin(math.pi * tau / 0.09))
    return a


def travel(t, o0, o1, c0, c1, dist):
    """Pull-out travel 0..dist: eased out (o0..o1), hold with a tiny settle, eased back (c0..c1) with a settle."""
    if t < o0:
        return 0.0
    if t < o1:
        return dist * eob((t - o0) / (o1 - o0), 0.6)
    if t < c0:
        tau = t - o1
        return dist + 0.005 * math.exp(-tau / 0.07) * math.sin(2 * math.pi * tau / 0.14)
    if t < c1:
        u = (t - c0) / (c1 - c0)
        return dist * (1 - u * u)
    tau = t - c1
    return -0.004 * math.exp(-tau / 0.05) * abs(math.sin(math.pi * tau / 0.10))


def travel_multi(t, cycles, dist):
    for cyc in reversed(cycles):
        if t >= cyc[0]:
            return travel(t, *cyc, dist)
    return 0.0


def body_z(t):
    t0 = LAND - 0.22
    if t < LAND:
        u = c01((t - t0) / (LAND - t0))
        return 3.4 * (1 - u * u)
    tau = t - LAND
    return 0.03 * math.exp(-tau / 0.06) * abs(math.sin(math.pi * tau / 0.10))


def cdoor_angle(t):
    p0, p1, p2 = DOOR_T
    if t < p0:
        return 0.0
    if t < p1:
        return math.radians(35) * smooth((t - p0) / (p1 - p0))
    if t < p2:
        u = (t - p1) / (p2 - p1)
        return math.radians(35 + 75 * (0.35 * u + 0.65 * u * u))
    tau = t - p2
    return math.radians(110 - 5 * math.exp(-tau / 0.12) * abs(math.sin(math.pi * tau / 0.20)))


def fold_angle(t):
    a0, a1 = FOLD_T
    if t < a0:
        return 0.0
    if t < a1:
        u = (t - a0) / (a1 - a0)
        return math.radians(90) * (0.12 * u + 0.88 * u ** 2.2)
    tau = t - a1
    return math.radians(90 - 2.2 * math.exp(-tau / 0.07) * abs(math.sin(math.pi * tau / 0.12)))


def side_M(t):
    return about((0.0, 0.0, HZ), R('x', fold_angle(t)))


SIDE_OPEN_INV = np.linalg.inv(about((0.0, 0.0, HZ), R('x', math.radians(90))))


# ------------------------------------------------------------------------------------------- timeline
def timeline():
    tl = Timeline(rk, FPS)
    tl.custom('_t', lambda t: (T(t, 0, 0), False))
    ev = tl.ev
    drop, slide, from_camera = tl.drop, tl.slide, tl.from_camera

    def appear(name, t_on, t_off=None):
        tl.custom(name, lambda t: (I4, t >= t_on and (t_off is None or t < t_off)))

    def ride(name, base, rider=None):
        if rider is None:
            tl.custom(name, lambda t: base(t))
        else:
            tl.custom(name, lambda t: (base(t)[0] @ rider(t), base(t)[1]))

    if REST:
        rest_poses(tl)
        return tl
    cam_pos = lambda t: np.array(camera(t)['pos'])

    # ================= 0-1.3 hook: the container slams down
    body = lambda t: (T(0, 0, body_z(t)), t >= LAND - 0.22)
    tl.custom('cbody', body)
    ev(LAND, 'land', 1.0, 'deep'); ev(LAND + 0.01, 'land2', 0.9, 'clank'); ev(LAND + 0.03, 'land3', 0.8, 'thud')
    for nm in ('entry', 'blind', 'cl0', 'cl1', 'cl2', 'cl0_off', 'cl1_off', 'cl2_off'):
        ride(nm, body)
    for k in range(3):
        tl.custom(f'cl{k}_off', lambda t, k=k: (I4, body(t)[1] and t < CL_T[k]))
        appear(f'cl{k}_on', CL_T[k])
        ev(CL_T[k], f'cl{k}', 0.5, 'chime' if k < 2 else 'chime2')
    for k in range(len(DUST) if BLENDER_RUN else 0):
        x, y, sz = DUST[k]
        out = np.array([0.0, -1.0, 0.0]) if y < 0 else np.array([-1.0, 0.0, 0.0])

        def dust(t, x=x, y=y, sz=sz, out=out, k=k):
            tau = t - LAND - 0.02 * (k % 3)
            if tau < 0 or tau > 1.3:
                return I4, False
            g = sz * (0.45 + 1.1 * eoc(tau / 0.8)) * (1 - 0.85 * smooth((tau - 0.55) / 0.75))
            c = np.array([x, y, ZB + 0.22]) + out * 0.65 * eoc(tau / 1.0) + np.array([0, 0, 0.30 * eoc(tau / 1.0)])
            cp = np.array(camera(t)['pos'])
            d = cp - c; d[2] = 0.0; d /= np.linalg.norm(d) + 1e-9
            yaw = math.atan2(d[0], -d[1])                    # turn the card's -y normal toward the camera
            return T(*c) @ R('z', yaw) @ S(g, g, g * 0.7), True
        tl.custom(f'dust{k}', dust)
    ev(LAND + 0.05, 'dust', 0.5, 'swish')

    # ================= 1.5-3.3 the twin doors
    def cdoor(sign, hy):
        return lambda t: (body(t)[0] @ about((0.0, hy, 0.0), R('z', sign * cdoor_angle(t))), body(t)[1])
    tl.custom('dS', cdoor(1, CP)); tl.custom('dN', cdoor(-1, CW - CP))
    ev(DOOR_T[0] - 0.12, 'unlatch', 0.55, 'clank'); ev(DOOR_T[0] - 0.02, 'unlatch2', 0.5, 'click')
    ev(DOOR_T[0] + 0.10, 'creak', 0.45, 'creak'); tl.events[-1]['dur'] = DOOR_T[2] - DOOR_T[0]
    ev(DOOR_T[2], 'doors_stop', 0.8, 'clank'); ev(DOOR_T[2] + 0.02, 'doors_stop2', 0.6, 'thud')

    # ================= 3.5-6.1 the side folds down into a deck; glass sliders run in
    tl.custom('side', lambda t: (side_M(t), body(t)[1]))
    ev(FOLD_T[0] + 0.02, 'fold_click', 0.6, 'clank')
    ev(FOLD_T[1] - 0.05, 'fold_whoosh', 0.5, 'swish')
    ev(FOLD_T[1], 'fold_land', 1.0, 'deep'); ev(FOLD_T[1] + 0.02, 'fold_land2', 0.8, 'clunk')
    for k, x in enumerate((0.55, CL / 2, CL - 0.55)):
        hinge = (x, -2.32, HZ - 0.005)

        def leg(t, hinge=hinge, k=k):
            u = smooth(c01((t - LEG_T[0] - 0.04 * k) / (LEG_T[1] - LEG_T[0])))
            a = math.radians(90) * (1 - u)
            return side_M(t) @ SIDE_OPEN_INV @ about(hinge, R('x', a)), t >= FOLD_T[1] - 0.18
        tl.custom(f'leg{k}', leg)
        ev(LEG_T[1] + 0.04 * k, f'leg{k}', 0.45, 'clack')
    drop('dplant', 4.92, 5.06, 0.30, 0.05, 0.4, 'pip')
    slide('gtrk', GTRK_T - 0.25, GTRK_T, (6.4, 0, 0), 0.5, 0.45, 'zip')
    for k in range(4):
        off = (6.0, 4.5, 3.0, 1.6)[k]
        g0 = slide(f'gp{k}', GP_T[k], GP_T[k] + 0.30, (off, 0, 0), 0.4, 0.5, 'click')
        ev(GP_T[k] + 0.02, f'gp{k}_zip', 0.4, 'zip'); tl.events[-1]['len'] = 0.28
        if k == 1:
            def gp1(t, g0=g0):
                M, v = g0(t)
                return T(-1.44 * smooth(c01((t - GOPEN_T[0]) / (GOPEN_T[1] - GOPEN_T[0]))), 0, 0) @ M, v
            tl.custom('gp1', gp1)
    ev(GOPEN_T[0] + 0.02, 'gopen', 0.45, 'zip'); tl.events[-1]['len'] = GOPEN_T[1] - GOPEN_T[0]
    ev(GOPEN_T[1], 'gopen_stop', 0.45, 'click')

    # ================= 6.3-8.2 inside: oak floor, ceiling lights
    for k in range(5):
        drop(f'fl{k}', FL_T[k] - 0.18, FL_T[k], 0.60, 0.03, 0.7, 'clack')

    # ================= 8.4-10.6 the kitchen run builds and fills
    fr = slide('fr', FR_T - 0.22, FR_T, (0, -0.85, 0), 0.6, 0.85, 'thud')
    ride('frc', fr)
    frd = lambda t: (fr(t)[0] @ about((FR_HINGE[0], FR_HINGE[1], 0.0), R('z', -door_angle(t, FRD_T[0], FRD_T[2], 92, out=FRD_T[1] - FRD_T[0], shut=0.25))), fr(t)[1])
    tl.custom('frd', frd)
    kb = slide('kb', KB_T - 0.22, KB_T, (0, -0.75, 0), 0.6, 0.85, 'thud')
    ride('kbd', kb)
    for i in range(3):
        o0, o1, c0, c1 = KD_T[i]
        kd = (lambda t, o0=o0, o1=o1, c0=c0, c1=c1: (T(0, -travel(t, o0, o1, c0, c1, 0.42), 0) @ kb(t)[0], kb(t)[1]))
        tl.custom(f'kd{i}', kd)
        ride(f'kdc{i}', kd)
        ev(o0 + 0.02, f'kd{i}_click', 0.45, 'click')
        ev(o1, f'kd{i}_out', 0.55, 'zip'); tl.events[-1]['len'] = o1 - o0
        ev(c1, f'kd{i}_shut', 0.7, 'thud')
    ev(KD_T[2][1] + 0.12, 'kd_wow', 0.45, 'chime2')
    drop('kwt', WT_T - 0.16, WT_T, 0.40, 0.02, 0.9, 'thud')
    drop('ksink', SINK_T - 0.12, SINK_T, 0.25, 0.04, 0.5, 'clank')
    drop('ktap', TAP_T - 0.12, TAP_T, 0.25, 0.05, 0.4, 'tink')
    drop('khob', HOB_T - 0.12, HOB_T, 0.25, 0.03, 0.5, 'clack')
    drop('ksp', SP_T - 0.12, SP_T, 0.30, 0.02, 0.5, 'clack')
    from_camera('ks1', KS_T[0] - 0.16, KS_T[0], cam_pos(KS_T[0]), 0.30, 0.5, 'clack')
    from_camera('ks2', KS_T[1] - 0.16, KS_T[1], cam_pos(KS_T[1]), 0.30, 0.5, 'clack')
    ride('kled', tl.anims['ks1'], lambda t: I4)
    tl.custom('kled', lambda t: (tl.anims['ks1'](t)[0], tl.anims['ks1'](t)[1] and t < KLED_T))
    appear('kled_on', KLED_T); ev(KLED_T, 'kled', 0.45, 'chime')
    drop('ksc1', KSC_T[0] - 0.14, KSC_T[0], 0.22, 0.04, 0.5, 'clink')
    drop('ksc2', KSC_T[1] - 0.14, KSC_T[1], 0.22, 0.04, 0.45, 'tick')
    ev(KSC_T[1] + 0.06, 'ksc2b', 0.35, 'clink')
    drop('kplant', KPL_T - 0.12, KPL_T, 0.20, 0.06, 0.35, 'pip')
    koc = slide('koc', KOC_T - 0.20, KOC_T, (0, -0.6, 0), 0.6, 0.7, 'thud')
    ride('kocc', koc)
    ox, oy, oz = 0.0, OC[2], OC[1]
    tl.custom('kof', lambda t: (koc(t)[0] @ about((ox, oy, oz), R('x', -door_angle(t, KOF_T[0], KOF_T[2], 95, out=KOF_T[1] - KOF_T[0], shut=0.26, ease=0.5))), koc(t)[1]))
    ev(KOF_T[0] + 0.04, 'kof_open', 0.45, 'swish'); ev(KOF_T[1], 'kof_up', 0.45, 'boing'); ev(KOF_T[3], 'kof_shut', 0.6, 'clack')
    ev(FRD_T[0] + 0.03, 'frd_open', 0.45, 'swish'); ev(FRD_T[1] + 0.05, 'frd_wow', 0.5, 'chime2'); ev(FRD_T[3], 'frd_shut', 0.75, 'thud')

    # ================= 14.8-17.2 the fold-down table
    tc = slide('tcab', TCAB_T - 0.20, TCAB_T, (0, -0.6, 0), 0.6, 0.7, 'thud')
    for nm in ('tled', 'tnc'):
        ride(nm, tc)
    tl.custom('tled', lambda t: (tc(t)[0], tc(t)[1] and t < TFL_T[0] + 0.25))
    appear('tled_on', TFL_T[0] + 0.25)

    def tfl_a(t):
        if t < TFL_T[0]:
            return 0.0
        u = c01((t - TFL_T[0]) / (TFL_T[1] - TFL_T[0]))
        a = 90.0 * u * u
        if t > TFL_T[1]:
            tau = t - TFL_T[1]
            a = 90.0 - 2.0 * math.exp(-tau / 0.06) * abs(math.sin(math.pi * tau / 0.11))
        return math.radians(a)
    hy, hz = TFL_H
    tfl = lambda t: (tc(t)[0] @ about((0, hy, hz), R('x', tfl_a(t))), tc(t)[1])
    tl.custom('tfl', tfl)
    TFL_OPEN_INV = np.linalg.inv(about((0, hy, hz), R('x', math.radians(90))))
    lh = ((TB[0] + TB[1]) / 2, 1.72, hz - 0.03)

    def tleg(t):
        u = smooth(c01((t - TLEG_T[0]) / (TLEG_T[1] - TLEG_T[0])))
        return tfl(t)[0] @ TFL_OPEN_INV @ about(lh, R('x', math.radians(90) * (1 - u))), tfl(t)[1] and t >= TFL_T[0] + 0.1
    tl.custom('tleg', tleg)
    ev(TFL_T[0] + 0.03, 'tfl_click', 0.45, 'click'); ev(TFL_T[1], 'tfl_down', 0.75, 'clack'); ev(TFL_T[1] + 0.10, 'tfl_wow', 0.45, 'chime2')
    ev(TLEG_T[1], 'tleg', 0.5, 'clack')
    st0 = slide('tstool', STOOL_T[0], STOOL_T[1], (1.0, 0, 0), 0.5, 0.5, 'roll')
    tl.custom('tstool', lambda t: (T(0, 0.34 * smooth(c01((t - STOOL_TUCK[0]) / (STOOL_TUCK[1] - STOOL_TUCK[0]))), 0) @ st0(t)[0], st0(t)[1]))
    ev(STOOL_TUCK[1], 'stool_tuck', 0.3, 'roll')
    drop('tbowl', TBOWL_T - 0.12, TBOWL_T, 0.22, 0.04, 0.4, 'tick')
    drop('tfruit', TFRUIT_T - 0.12, TFRUIT_T, 0.22, 0.12, 0.35, 'boing')
    drop('tmug', TMUG_T - 0.12, TMUG_T, 0.20, 0.05, 0.35, 'clink')

    # ================= 17.4-21.0 loft deck, sofa bed (the seat lifts on bedding)
    lf = drop('loft', LOFT_T - 0.24, LOFT_T, 0.85, 0.02, 1.0, 'deep')
    for nm in ('uled', 'uled_on', 'lrail'):
        pass
    tl.custom('uled', lambda t: (lf(t)[0], lf(t)[1] and t < ULED_T))
    appear('uled_on', ULED_T); ev(ULED_T, 'uled', 0.45, 'chime')
    drop('lrail', LRAIL_T - 0.14, LRAIL_T, 0.30, 0.03, 0.5, 'clack')
    sf = slide('sofa', SOFA_T - 0.24, SOFA_T, (0, -0.9, 0), 0.6, 0.85, 'thud')
    ride('sinn', sf)
    x0, x1, y0, y1 = SOFA
    hinge = (0.0, y1 - 0.10, 0.42)

    def seat_a(t):
        a0, a1, c0, c1 = SEAT_T
        full = math.radians(58)
        if t < a0:
            return 0.0
        if t < a1:
            u = (t - a0) / (a1 - a0)
            return full * (0.5 - 0.5 * math.cos(math.pi * u))
        if t < c0:
            tau = t - a1
            return full + math.radians(0.8) * math.exp(-tau / 0.08) * math.sin(2 * math.pi * tau / 0.18)
        if t < c1:
            u = (t - c0) / (c1 - c0)
            return full * (1 - u ** 1.6)
        return 0.0
    tl.custom('sseat', lambda t: (sf(t)[0] @ about(hinge, R('x', -seat_a(t))), sf(t)[1]))
    drop('sback', SBACK_T[0] - 0.14, SBACK_T[0], 0.25, 0.05, 0.5, 'bwomp')
    sp0 = drop('spil', SPIL_T - 0.13, SPIL_T, 0.25, 0.10, 0.4, 'boing')
    tl.custom('spil', lambda t: ((tl.anims['sseat'](t)[0] @ sp0(t)[0]) if t > SPIL_T + 0.3 else sp0(t)[0], sp0(t)[1]))
    ev(SEAT_T[0] + 0.03, 'seat_click', 0.45, 'click')
    ev(SEAT_T[0] + 0.08, 'seat_hiss', 0.6, 'bs_hiss'); tl.events[-1]['dur'] = SEAT_T[1] - SEAT_T[0]
    ev(SEAT_T[1] + 0.12, 'seat_wow', 0.45, 'chime2')
    ev(SEAT_T[3], 'seat_shut', 0.9, 'deep')

    # ================= 21.2-27.2 the wow: storage stairs, every tread a packed pull-out
    for k in range(NST):
        sc = drop(f'sc{k}', STEP_T[k] - 0.16, STEP_T[k], 0.40, 0.03, 0.75, 'thud')
        ev(STEP_T[k] + 0.01, f'step{k}', 0.55, 'pluck_step'); tl.events[-1]['note'] = k
        sd = (lambda t, k=k, sc=sc: (T(0, -travel_multi(t, SD_T[k], SD_DIST), 0) @ sc(t)[0], sc(t)[1]))
        tl.custom(f'sd{k}', sd)
        ride(f'sdc{k}', sd)
        for j, cyc in enumerate(SD_T[k]):
            ev(cyc[0] + 0.02, f'sd{k}_{j}_click', 0.4, 'click')
            ev(cyc[1], f'sd{k}_{j}_out', 0.55, 'zip'); tl.events[-1]['len'] = cyc[1] - cyc[0]
            if j == 0:
                ev(cyc[1] + 0.04, f'sd{k}_note', 0.5, 'pluck_step'); tl.events[-1]['note'] = 4 + k
            ev(cyc[3], f'sd{k}_{j}_shut', 0.7, 'thud' if k % 2 == 0 else 'clack')
    ev(SD_T[3][0][1] + 0.12, 'sd_wow', 0.5, 'chime2')
    ev(SD_T[1][1][1] + 0.10, 'sd_wow2', 0.45, 'boing')
    from_camera('srail', SRAIL_T - 0.16, SRAIL_T, cam_pos(SRAIL_T), 0.25, 0.4, 'tink')

    # ================= 27.4-30.0 the loft fills
    drop('lmat', LMAT_T - 0.16, LMAT_T, 0.40, 0.06, 0.7, 'bwomp')
    drop('lduv', LDUV_T - 0.15, LDUV_T, 0.30, 0.03, 0.5, 'swish', tilt=0.15)
    for k in range(3):
        drop(f'lpil{k}', LPIL_T[k] - 0.13, LPIL_T[k], 0.26, 0.10, 0.4, 'boing' if k == 2 else 'tick')
    drop('lthr', LTHR_T - 0.14, LTHR_T, 0.25, 0.03, 0.4, 'swish', tilt=0.2)
    from_camera('lamp', LAMP_T - 0.16, LAMP_T, cam_pos(LAMP_T), 0.30, 0.45, 'tink')
    appear('lamp_on', LAMPON_T); ev(LAMPON_T, 'lamp_on', 0.5, 'chime')
    from_camera('win', WIN_T - 0.18, WIN_T, cam_pos(WIN_T), 0.35, 0.6, 'clunk')
    from_camera('ledge', LEDGE_T - 0.14, LEDGE_T, cam_pos(LEDGE_T), 0.25, 0.45, 'clack')
    drop('lbooks', LBOOK_T - 0.13, LBOOK_T, 0.18, 0.03, 0.4, 'riffle')

    # ================= 30.2-32.2 the shower pod slots in; its frosted door opens on the towel niche
    pod = slide('pod', POD_T[0], POD_T[1], (-0.35, 0, 0), 0.5, 0.9, 'thud')
    ev(POD_T[1] - 0.02, 'pod_scrape', 0.4, 'scrape'); tl.events[-1]['len'] = POD_T[1] - POD_T[0]
    ride('pnic', pod)
    pdx, pdy = POD[0] - 0.009, 0.285
    tl.custom('pdoor', lambda t: (pod(t)[0] @ about((pdx, pdy, 0.0), R('z', door_angle(t, PDOOR_T[0], PDOOR_T[2], 95, out=PDOOR_T[1] - PDOOR_T[0], shut=0.25))), pod(t)[1]))
    ev(PDOOR_T[0] + 0.03, 'pd_open', 0.45, 'swish'); ev(PDOOR_T[1] + 0.05, 'pd_wow', 0.5, 'chime2'); ev(PDOOR_T[3], 'pd_shut', 0.7, 'thud')

    people(tl)
    ev(FINAL_T + 0.15, 'final', 0.45, 'chime2')
    return tl


def rest_poses(tl):
    """ROOM_REST: the finished home (doors open, side down, slider 1 open, the man on the loft edge if ROOM_M=1)."""
    tl.custom('dS', lambda t: (about((0.0, CP, 0.0), R('z', math.radians(110))), True))
    tl.custom('dN', lambda t: (about((0.0, CW - CP, 0.0), R('z', -math.radians(110))), True))
    tl.custom('side', lambda t: (about((0.0, 0.0, HZ), R('x', math.radians(90))), True))
    tl.custom('gp1', lambda t: (T(-1.44, 0, 0), True))
    for k in range(3):
        tl.custom(f'cl{k}_off', lambda t: (I4, False))
    for nm in ('kled', 'tled', 'uled'):
        tl.custom(nm, lambda t: (I4, False))
    for k in range(len(DUST) if BLENDER_RUN else 0):
        tl.custom(f'dust{k}', lambda t: (I4, False))
    tl.custom('tstool', lambda t: (T(0, 0.34, 0), True))
    if os.environ.get('ROOM_M') == '1':
        q = sit_edge(30.0)
        MAN.animate(tl, pose=q, M=MAN.root(q, LOFT_SIT, seat=LZ), visible=True)
    else:
        MAN.animate(tl, visible=False)
    if os.environ.get('ROOM_OPEN') == '1':                          # every storage reveal open, for probe stills
        tl.custom('frd', lambda t: (about((FR_HINGE[0], FR_HINGE[1], 0.0), R('z', -math.radians(92))), True))
        tl.custom('kof', lambda t: (about((0.0, OC[2], OC[1]), R('x', -math.radians(95))), True))
        for i in range(3):
            tl.custom(f'kd{i}', lambda t: (T(0, -0.42, 0), True)); tl.custom(f'kdc{i}', lambda t: (T(0, -0.42, 0), True))
        for k in range(NST):
            tl.custom(f'sd{k}', lambda t: (T(0, -SD_DIST, 0), True)); tl.custom(f'sdc{k}', lambda t: (T(0, -SD_DIST, 0), True))
        tl.custom('sseat', lambda t: (about((0.0, SOFA[3] - 0.10, 0.42), R('x', -math.radians(58))), True))
        tl.custom('pdoor', lambda t: (about((POD[0] - 0.009, 0.285, 0.0), R('z', math.radians(95))), True))


# ------------------------------------------------------------------------------------------- the man
DOOR_AT = (-0.55, 1.21, 90.0)
BACK_AT = (-1.00, 1.21, 90.0)
FRIDGE_AT = (1.62, 1.30, -20.0)
TABLE_AT = (1.92, 1.12, 30.0)
STOOL_SIT = (STOOL_AT[0], STOOL_AT[1] - 0.02, 0.0)
LOFT_SIT = (4.08, 1.40, -90.0)
TREAD = [((step_x(k)[0] + step_x(k)[1]) / 2, 1.98, SRISE * (k + 1)) for k in range(NST)]
WALK_F = [(14.55, FRIDGE_AT), (14.85, (1.30, 1.10, None)), (15.20, TABLE_AT)]
WALK_S = [(16.32, TABLE_AT), (16.62, (2.50, 0.92, 0.0))]
SIT_T = (16.66, 17.06)
UP_T = (20.70, 20.95)
WALK_C = [(32.45, (2.15, 1.45, 120.0)), (32.98, (3.04, 0.80, 0.0))]
WALK_C2 = [(33.92, (3.04, 0.80, 0.0)), (34.36, (2.70, 1.98, 90.0))]
CLIMB_T = [(34.38, 34.68), (34.68, 34.98), (34.98, 35.28), (35.28, 35.58)]
SITL_T = (35.62, 36.42)
_W = {}


def _walk(name, keys):
    if name not in _W:
        _W[name] = fg.walk(keys, MAN)
    return _W[name]


def idle_pose(t, base=None):
    q = dict(base or fg.POSES['stand'])
    q['hip_l'] = q.get('hip_l', 0) + 3 + 2 * math.sin(2 * math.pi * 0.35 * t)
    q['knee_l'] = q.get('knee_l', 0) + 7 + 3 * math.sin(2 * math.pi * 0.35 * t)
    q['spine_side'] = q.get('spine_side', 0) + 2.0 * math.sin(2 * math.pi * 0.35 * t)
    q['elbow_l'] = 24; q['elbow_r'] = 20; q['sh_l'] = 8; q['sh_r'] = 6; q['sh_l_out'] = 7; q['sh_r_out'] = 6
    q['neck_turn'] = 10 * math.sin(2 * math.pi * 0.12 * t)
    return q


REACH2 = dict(fg.POSES['stand'], sh_l=62, sh_r=62, sh_l_out=14, sh_r_out=14, elbow_l=22, elbow_r=22, spine=8, neck=2, knee_l=6, hip_l=4)
PULL = dict(fg.POSES['stand'], sh_l=58, sh_r=58, sh_l_out=40, sh_r_out=40, elbow_l=28, elbow_r=28, spine=-6, neck=-2, knee_l=10, knee_r=4, hip_l=6)
REACH_R = dict(fg.POSES['stand'], sh_r=58, sh_r_out=10, elbow_r=26, spine=6, neck=4, sh_l=8, elbow_l=20, knee_l=8, hip_l=4)
REACH_UP = dict(fg.POSES['stand'], sh_r=150, sh_r_out=12, elbow_r=24, sh_l=10, elbow_l=22, spine=-4, neck=-22, knee_l=6, hip_l=3)
PULL_LOW = dict(fg.POSES['stand'], sh_l=48, sh_r=48, sh_l_out=10, sh_r_out=10, elbow_l=30, elbow_r=30, spine=34, neck=8, hip_l=30, hip_r=30, knee_l=34, knee_r=34)
PUSH_LOW = dict(fg.POSES['stand'], sh_l=62, sh_r=62, sh_l_out=10, sh_r_out=10, elbow_l=14, elbow_r=14, spine=36, neck=8, hip_l=32, hip_r=32, knee_l=36, knee_r=36)
LOOK_IN = dict(fg.POSES['stand'], sh_r=26, sh_r_out=8, elbow_r=40, sh_l=10, elbow_l=26, spine=10, neck=12, knee_l=8, hip_l=4)


def sit_stool(t):
    q = dict(fg.POSES['sit_desk'])
    q['sh_l'] = 40; q['sh_r'] = 44; q['elbow_l'] = 62; q['elbow_r'] = 70; q['sh_l_out'] = 8; q['sh_r_out'] = 6
    q['spine'] = 12 + 2 * math.sin(2 * math.pi * 0.3 * t)
    q['neck'] = 10
    q['neck_turn'] = 14 * math.sin(2 * math.pi * 0.11 * t)
    return q


def climb_pose(u, k):
    """One stair step (u 0..1): the leading leg lifts, then both are on the tread; hunched under the ceiling higher up."""
    lead = 'r' if k % 2 == 0 else 'l'
    trail = 'l' if lead == 'r' else 'r'
    q = dict(fg.POSES['stand'])
    s = math.sin(math.pi * c01(u * 1.15))
    q[f'hip_{lead}'] = 62 * s; q[f'knee_{lead}'] = 84 * s; q[f'ankle_{lead}'] = 16 * s
    q[f'hip_{trail}'] = -6 * s; q[f'knee_{trail}'] = 10 * s + 16 * c01((u - 0.5) * 2) * (1 - c01((u - 0.85) / 0.15))
    hunch = 0.0 if k < 1 else min(1.0, (k - 0.5 + u) / 1.5)
    q['spine'] = 8 + 26 * hunch; q['neck'] = 4 + 6 * hunch
    for sd_ in 'lr':                                    # knees bend under the low ceiling
        q[f'knee_{sd_}'] = q.get(f'knee_{sd_}', 0) + 28 * hunch; q[f'hip_{sd_}'] = q.get(f'hip_{sd_}', 0) + 22 * hunch
    q['sh_l'] = 40 + 20 * hunch; q['sh_l_out'] = 18; q['elbow_l'] = 30         # left hand toward the handrail (north wall)
    q['sh_r'] = 22 + 30 * hunch; q['sh_r_out'] = 8; q['elbow_r'] = 34
    return q


def sit_edge(t):
    q = dict(MAN.sit_pose(LZ))
    w = math.sin(2 * math.pi * 0.55 * t)
    q['knee_l'] = q.get('knee_l', 90) - 8 + 9 * w; q['knee_r'] = q.get('knee_r', 90) - 4 - 9 * w   # legs swing gently
    q['sh_l'] = -14; q['sh_r'] = -10; q['sh_l_out'] = 22; q['sh_r_out'] = 20; q['elbow_l'] = 20; q['elbow_r'] = 22   # hands on the deck edge, elbows soft
    q['spine'] = 10; q['neck'] = 6
    q['neck_turn'] = -28 + 10 * math.sin(2 * math.pi * 0.10 * t)        # a slight turn toward the glass side
    return q


def man_state(t):
    w = MAN
    if t < WALK0[-1][0]:
        pf, af = _walk('w0', WALK0)
        return pf(t), w.root(pf(t), af(t)), WALK0[0][0] <= t
    if t < DOOR_T[0]:
        e = smooth(c01((t - WALK0[-1][0]) / 0.20))
        q = fg.lerp_pose('stand', REACH2, e)
        return q, w.root(q, DOOR_AT), True
    if t < DOOR_T[1] + 0.25:
        u = c01((t - DOOR_T[0]) / (DOOR_T[1] + 0.25 - DOOR_T[0]))
        e = smooth(u)
        q = fg.lerp_pose(REACH2, PULL, smooth(c01(u * 2)))
        qw = fg.walk_pose(-u * 1.6, 0.7)
        for k in ('hip_l', 'hip_r', 'knee_l', 'knee_r', 'ankle_l', 'ankle_r'):
            q[k] = qw.get(k, 0.0)
        at = (DOOR_AT[0] + (BACK_AT[0] - DOOR_AT[0]) * e, DOOR_AT[1], 90.0)
        if u > 0.75:
            q = fg.lerp_pose(q, idle_pose(t), smooth((u - 0.75) / 0.25))
        return q, w.root(q, at), True
    if t < 5.40:
        q = idle_pose(t)
        g = smooth(c01((t - 2.7) / 0.4)) * (1 - smooth(c01((t - 4.6) / 0.4)))
        q['neck_turn'] = -38 * g + q['neck_turn'] * (1 - g)            # he watches the side fold down
        q['spine_twist'] = -10 * g
        return q, w.root(q, BACK_AT), True
    if t < 12.70:
        return 'stand', w.root('stand', BACK_AT), False
    if t < WALK_F[0][0]:                                               # at the fridge
        keys = [(12.70, idle_pose(12.70)), (13.30, idle_pose(13.30)), (13.46, REACH_UP), (13.66, REACH_UP), (13.92, LOOK_IN),
                (14.30, idle_pose(14.30)), (14.54, idle_pose(14.54))]
        q = fg.track(keys)(t)
        return q, w.root(q, FRIDGE_AT), False
    if t < WALK_F[-1][0]:
        pf, af = _walk('wf', WALK_F)
        return pf(t), w.root(pf(t), af(t)), False
    if t < WALK_C[0][0]:
        return 'stand', w.root('stand', WALK_C[0][1]), False
    if t < WALK_C[-1][0]:
        pf, af = _walk('wc', WALK_C)
        return pf(t), w.root(pf(t), af(t)), True
    if t < WALK_C2[0][0]:                                             # he pulls out the first tread (shoes) and pushes it back
        keys = [(32.98, idle_pose(32.98)), (33.06, PULL_LOW), (33.40, PULL_LOW), (33.62, PUSH_LOW), (33.86, PUSH_LOW), (33.92, idle_pose(33.92))]
        q = fg.track(keys)(t)
        return q, w.root(q, WALK_C[-1][1]), True
    if t < WALK_C2[-1][0]:
        pf, af = _walk('wc2', WALK_C2)
        return pf(t), w.root(pf(t), af(t)), True
    if t < CLIMB_T[-1][1]:
        for k, (a, b) in enumerate(CLIMB_T):
            if t < b:
                u = c01((t - a) / (b - a))
                q = climb_pose(u, k)
                x0, y0, z0 = (WALK_C[-1][1][0], 1.98, 0.0) if k == 0 else TREAD[k - 1]
                x1, y1, z1 = TREAD[k]
                e = smooth(u)
                lift = 0.06 * math.sin(math.pi * u)
                at = (x0 + (x1 - x0) * e, y0, 90.0)
                return q, w.root(q, at, floor=z0 + (z1 - z0) * smooth(c01(u * 1.3)) + lift), True
    sq = sit_edge(t)
    if t < SITL_T[1]:
        u = c01((t - SITL_T[0]) / (SITL_T[1] - SITL_T[0]))
        e = smooth(u)
        qs = climb_pose(1.0, 3)
        q = fg.lerp_pose(qs, sq, e)
        yaw = 90.0 + 180.0 * e                                      # turns right round (via south) to face west
        x1, y1, z1 = TREAD[-1]
        Ms = w.root(qs, (x1, y1, 90.0), floor=z1)
        Mt = w.root(sq, (LOFT_SIT[0], LOFT_SIT[1], yaw), seat=LZ)
        M = Mt.copy(); M[:3, 3] = Ms[:3, 3] + (Mt[:3, 3] - Ms[:3, 3]) * e
        M[2, 3] += 0.05 * math.sin(math.pi * u)
        return q, M, True
    return sq, w.root(sq, LOFT_SIT, seat=LZ), True


def people(tl):
    cache = {}

    def st(t):
        if t not in cache:
            if len(cache) > 64:
                cache.clear()
            cache[t] = man_state(t)
        return cache[t]
    MAN.animate(tl, pose=lambda t: st(t)[0], M=lambda t: st(t)[1], visible=lambda t: st(t)[2])
    for k in range(4):
        tl.ev(0.85 + 0.20 * k, f'm_step{k}', 0.16, 'pip')
    for k, (a, b) in enumerate(CLIMB_T):
        tl.ev(b - 0.05, f'm_tread{k}', 0.3, 'pluck_step'); tl.events[-1]['note'] = 2 + k
    tl.ev(SITL_T[1], 'm_sit2', 0.45, 'boing')


def music_cfg():
    return dict(bpm=BPM, MUSIC=dict(drop_at=0, chords=[[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62]],
                                    roots=[45, 41, 43, 40], pluck_bars=[0, 1], riser=False, hush=[[2.75, 3.85]]))


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(out, exist_ok=True)
    build()
    rk.write_scene(os.path.join(out, 'scene.bin'))
    timeline().export(DUR, camera, lights, out, subframes=int(os.environ.get('ROOM_SUB', '3')))
    json.dump(music_cfg(), open(os.path.join(out, 'music.json'), 'w'))
