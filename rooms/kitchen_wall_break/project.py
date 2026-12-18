"""Kitchen, the Wall Breaks Open (R1, replica of the reference channel's #1 Short, rebuilt from scratch).
A white plaster wall cracks and falls toward the camera; behind it a warm-white-and-walnut kitchen with a sage tile
splash and a grey/white checker floor. Ten storage zones fill one after another; the wow is a toe-kick step drawer
under the sink run; the island hides a wine rack and a pull-out table. No on-screen text. Long cut only (50.0 s).

    ROOM_REST=1 python3 ../../pipeline/run.py project.py <workdir> probe 0.5,1.5,...   # finished room, stations
    ROOM_ST=FR,PA ROOM_REST=1 ... (ROOM_END=1 for the end poses)                        # chosen stations
    python3 ../../pipeline/run.py project.py <workdir> preview --size 216x384            # code-renderer preview
    /root/bpyenv/bin/python ../../pipeline/blender_render.py project.py <outdir> --size 720x1280 ...

Units: metres. x = east, y = north, z = up. Kitchen x 0..3.60, y 0..4.40, ceiling 2.70.
Front (south) wall y -0.12..0: the wall that breaks. Back (north) wall: fridge column x 0-0.76, pantry 0.76-1.66,
appliance cabinet 1.66-2.42 (tall units, fronts at y 3.758), walnut corner base 2.42-3.60.
East run (fronts at x 3.0, facing west): hob drawers y 3.0-3.8, bottle pull-out 2.8-3.0, sink 1.9-2.8 (step drawer in
the plinth), rack pull-out 1.45-1.9; warm-white uppers above, hood over the hob. Island x 1.15-2.05, y 1.35-2.85:
wine cubbies at the south end, the table slides out of the west side. Window in the west wall.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'pipeline'))
import roomkit as rk
from roomkit import (srgb, mat, add, box, lathe, rprof, tube, ellipsoid, rbox, grid_tris, T, S, R, about, xform,
                     wood_mats, rect_light, spot_rect)
from animkit import Timeline, c01, eoc, eob, smooth
from camkit import hold_camera
import figure as fg

REST = os.environ.get('ROOM_REST') == '1'
W, D, H = 3.60, 4.40, 2.70
FPS = 25
DUR = 50.0
CAPTIONS = []

TY = 3.778          # tall-unit front face (fronts y 3.758..3.778)
EX = 3.000          # east-run front face (fronts x 3.000..3.018)
WZ = 0.92           # worktop top
PLZ = 0.12          # plinth height
I4 = np.eye(4)


# ------------------------------------------------------------------------------------------- materials
def materials():
    mat('screed', tex=3, col=srgb(150, 150, 150), p=(0.08,))
    mat('fl_grey', col=srgb(196, 196, 192), rough=0.35, f0=0.04, glossy=True)
    mat('fl_white', col=srgb(238, 238, 234), rough=0.35, f0=0.04, glossy=True)
    mat('wall', tex=3, col=srgb(244, 244, 242), p=(0.010,))
    mat('wall_ext', tex=3, col=srgb(242, 242, 240), p=(0.018,))
    mat('plaster', tex=3, col=srgb(214, 210, 202), p=(0.30,))
    mat('crack', col=srgb(118, 116, 112))
    mat('ceiling', col=srgb(246, 246, 244))
    mat('studio', col=srgb(236, 236, 236), emis=(0.55, 0.55, 0.56))
    mat('ground', col=srgb(226, 226, 224))
    mat('cab', col=srgb(243, 241, 236), rough=0.36)                  # warm white fronts (never cream)
    mat('cab_in', col=srgb(242, 241, 238))
    wood_mats('wal', srgb(116, 83, 60), seed=4.0)                     # walnut
    mat('wal_in', col=srgb(176, 136, 104), rough=0.5)
    mat('plinth', col=srgb(92, 70, 54))
    mat('tile', tex=12, col=srgb(146, 170, 146), col2=srgb(228, 230, 224), rough=0.16, f0=0.04, glossy=True,
        p=(0.30, 0.075, 0.003, 0, 0.5))
    mat('tile_n', tex=12, col=srgb(146, 170, 146), col2=srgb(228, 230, 224), rough=0.16, f0=0.04, glossy=True,
        p=(0.30, 0.075, 0.003, 1, 0.5))
    mat('worktop', tex=15, col=srgb(238, 238, 236), col2=srgb(196, 196, 198), rough=0.16, f0=0.045, glossy=True,
        p=(700.0, 0.88))
    mat('brass', col=srgb(204, 168, 108), rough=0.28, f0=0.30, glossy=True)
    mat('steel', tex=14, col=srgb(210, 211, 214), rough=0.26, metal=1, p=(1,))
    mat('steel_m', col=srgb(206, 208, 211), rough=0.35, f0=0.06, glossy=True)
    mat('basin', col=srgb(196, 198, 202), rough=0.28, f0=0.07, glossy=True)
    mat('hob', col=srgb(232, 232, 230), rough=0.08, f0=0.05, glossy=True)       # white glass induction hob
    mat('hob_ring', col=srgb(170, 170, 172))
    mat('vent', col=srgb(170, 172, 176))
    mat('grille', col=srgb(222, 222, 222), rough=0.4)
    mat('winframe', col=srgb(240, 240, 238), rough=0.4)
    mat('sill', col=srgb(244, 244, 242), rough=0.2, f0=0.04, glossy=True)
    mat('backdrop', tex=9, emis=(1.45, 1.47, 1.52), p=(1.0, 1.0))
    mat('led_off', col=srgb(232, 231, 228))
    mat('led', col=(0, 0, 0), emis=(7.0, 6.8, 6.3))
    mat('down', col=(0, 0, 0), emis=(9.0, 8.8, 8.3))
    mat('fridge_in', col=srgb(240, 243, 246), rough=0.3, emis=(0.10, 0.105, 0.11))
    mat('glass_sh', col=srgb(226, 234, 236), rough=0.1, f0=0.05, glossy=True)
    mat('mw_win', col=srgb(140, 144, 150), rough=0.08, f0=0.05, glossy=True)
    mat('rattan', tex=5, col=srgb(204, 170, 122), p=(0, 0.018))
    mat('rattan_rim', col=srgb(170, 132, 88), rough=0.7)
    mat('bin_clear', col=srgb(228, 232, 234), rough=0.12, f0=0.05, glossy=True)
    mat('chair_seat', tex=6, col=srgb(150, 172, 150), p=(0.012,))
    mat('lid_wood', tex=2, col=srgb(214, 182, 140), p=(2, 4.0))
    mat('fig_kw', col=srgb(226, 168, 176), rough=0.6, f0=0.04)
    mat('hidden', col=srgb(128, 128, 128))
    for nm, c in (('j_lentil', (204, 116, 80)), ('j_pasta', (232, 200, 112)), ('j_rice', (242, 240, 234)),
                  ('j_oat', (226, 212, 180)), ('j_tea', (110, 150, 96)), ('j_pea', (150, 186, 96)),
                  ('j_pink', (226, 150, 170)), ('j_gold', (226, 186, 90)), ('j_bean', (170, 110, 84)),
                  ('j_red', (206, 70, 60)), ('j_cinn', (176, 112, 70)), ('j_herb', (110, 150, 80)),
                  ('j_pepper', (150, 150, 146)), ('j_salt', (246, 246, 244)), ('j_turm', (236, 180, 50)),
                  ('j_choc', (150, 100, 76)), ('j_berry', (170, 70, 110)), ('j_orange', (236, 150, 60))):
        mat(nm, tex=3, col=srgb(*c), p=(0.25,))
    for nm, c in (('c_mustard', (222, 176, 80)), ('c_sage', (150, 176, 140)), ('c_blush', (232, 182, 178)),
                  ('c_pist', (180, 200, 140)), ('c_butter', (240, 222, 150)), ('c_white', (244, 243, 240)),
                  ('c_grey', (210, 212, 214)), ('c_sky', (160, 196, 230)), ('c_terra', (206, 132, 100)),
                  ('c_cream', (238, 232, 218)), ('c_red', (210, 76, 70)), ('c_navy', (90, 110, 150)), ('c_pink', (232, 176, 186))):
        mat(nm, col=srgb(*c), rough=0.25, f0=0.045, glossy=True)
    for nm, c in (('b_oil', (196, 182, 90)), ('b_vin', (176, 70, 80)), ('b_clear', (216, 226, 222)),
                  ('b_green', (100, 150, 110)), ('b_amber', (200, 140, 70)), ('b_rose', (230, 160, 160)),
                  ('b_white', (210, 214, 160)), ('b_sauce', (206, 80, 60))):
        mat(nm, col=srgb(*c), rough=0.08, f0=0.06, glossy=True)
    mat('w_green', col=srgb(96, 136, 100), rough=0.05, f0=0.08, glossy=True)
    mat('w_amber', col=srgb(196, 128, 62), rough=0.05, f0=0.08, glossy=True)
    mat('foil_gold', col=srgb(220, 186, 110), rough=0.25, f0=0.25, glossy=True)
    mat('foil_red', col=srgb(170, 60, 70), rough=0.3, f0=0.1, glossy=True)
    mat('foil_cream', col=srgb(238, 230, 210), rough=0.3, f0=0.05, glossy=True)
    for nm, c in (('f_apple', (200, 60, 56)), ('f_lemon', (240, 214, 80)), ('f_orange', (240, 150, 50)),
                  ('f_green', (140, 190, 90)), ('f_grape', (150, 90, 140)), ('f_leaf', (96, 150, 84))):
        mat(nm, col=srgb(*c), rough=0.35, f0=0.04, glossy=True)


# ------------------------------------------------------------------------------------------- helpers
def jar(inst, x, y, z, r, h, fill, lid='lid_wood'):
    add(inst, lathe(rprof(r, z, z + h, 0.008, 3), 20, (x, y)), fill)
    add(inst, lathe(rprof(r * 1.04, z + h, z + h + 0.022, 0.006, 3), 20, (x, y)), lid)


def bowl(inst, x, y, z, r, h, m):
    prof = [(0, z), (r * 0.55, z), (r * 0.88, z + h * 0.35), (r, z + h), (r - 0.006, z + h), (r * 0.84, z + h * 0.38),
            (r * 0.5, z + 0.008), (0, z + 0.008)]
    add(inst, lathe(prof, 28, (x, y)), m)


def mug(inst, x, y, z, m, r=0.040, h=0.090, yaw=0.0):
    prof = [(0, z), (r - 0.004, z), (r, z + 0.006), (r, z + h), (r - 0.005, z + h), (r - 0.005, z + 0.012), (0, z + 0.012)]
    add(inst, lathe(prof, 20, (x, y)), m)
    a = math.radians(yaw)
    ux, uy = math.cos(a), math.sin(a)
    pts = [(x + ux * (r - 0.002), y + uy * (r - 0.002), z + h * 0.78), (x + ux * (r + 0.026), y + uy * (r + 0.026), z + h * 0.70),
           (x + ux * (r + 0.026), y + uy * (r + 0.026), z + h * 0.32), (x + ux * (r - 0.002), y + uy * (r - 0.002), z + h * 0.25)]
    add(inst, tube(pts, 0.007, 8), m)


def bottle(inst, x, y, z, r, h, body, cap='foil_gold', axis=None):
    """A bottle standing at (x, y, z); axis='y-' lays it on its side with the neck toward -y (wine cubbies)."""
    prof = [(0, 0), (r, 0), (r, h * 0.62), (r * 0.42, h * 0.74), (r * 0.30, h * 0.80), (r * 0.30, h * 0.93),
            (r * 0.34, h * 0.93), (r * 0.34, h), (0, h)]
    capp = [(0, h * 0.84), (r * 0.36, h * 0.84), (r * 0.36, h * 1.005), (0, h * 1.005)]
    if axis is None:
        add(inst, xform(lathe(prof, 18, (0, 0)), T(x, y, z)), body)
        add(inst, xform(lathe(capp, 14, (0, 0)), T(x, y, z)), cap)
    else:   # lying: base at (x, y, z) (the bottle's axis centre height z), neck toward -y
        M = T(x, y, z) @ R('x', math.pi / 2)
        add(inst, xform(lathe(prof, 18, (0, 0)), M), body)
        add(inst, xform(lathe(capp, 14, (0, 0)), M), cap)


def bin_(inst, x0, x1, y0, y1, z0, h, fill):
    """A clear bin with coloured contents: a clear base, the contents block, a white lid strip."""
    add(inst, rbox(((x0 + x1) / 2, (y0 + y1) / 2, z0 + 0.012), (x1 - x0, y1 - y0, 0.024), 0.008, 3), 'bin_clear')
    add(inst, rbox(((x0 + x1) / 2, (y0 + y1) / 2, z0 + 0.024 + (h - 0.05) / 2), (x1 - x0 - 0.012, y1 - y0 - 0.012, h - 0.05), 0.012, 3), fill)
    add(inst, rbox(((x0 + x1) / 2, (y0 + y1) / 2, z0 + h - 0.013), (x1 - x0, y1 - y0, 0.026), 0.008, 3), 'c_white')


def basket(inst, x0, x1, y0, y1, z0, h):
    add(inst, rbox(((x0 + x1) / 2, (y0 + y1) / 2, z0 + h / 2), (x1 - x0, y1 - y0, h), 0.025, 3), 'rattan')
    add(inst, rbox(((x0 + x1) / 2, y0 + 0.012, z0 + h - 0.02), (x1 - x0 - 0.01, 0.03, 0.035), 0.01, 3), 'rattan_rim')


def carcass(inst, x0, x1, y0, y1, z0, z1, open_face, m='cab_in', t=0.018):
    """Five panels around an open face ('+x', '-x', '-y', '+z'): sides butt between top and bottom, no overlaps."""
    g = 0.0005
    panels = []
    if open_face in ('+x', '-x'):
        bx0, bx1 = (x0, x0 + t) if open_face == '+x' else (x1 - t, x1)
        panels += [box(bx0, y0, z0, bx1, y1, z1)]
        ix0, ix1 = (x0 + t + g, x1) if open_face == '+x' else (x0, x1 - t - g)
        panels += [box(ix0, y0, z0, ix1, y1, z0 + t), box(ix0, y0, z1 - t, ix1, y1, z1)]
        panels += [box(ix0, y0, z0 + t + g, ix1, y0 + t, z1 - t - g), box(ix0, y1 - t, z0 + t + g, ix1, y1, z1 - t - g)]
    elif open_face == '-y':
        panels += [box(x0, y1 - t, z0, x1, y1, z1)]
        panels += [box(x0, y0, z0, x1, y1 - t - g, z0 + t), box(x0, y0, z1 - t, x1, y1 - t - g, z1)]
        panels += [box(x0, y0, z0 + t + g, x0 + t, y1 - t - g, z1 - t - g), box(x1 - t, y0, z0 + t + g, x1, y1 - t - g, z1 - t - g)]
    elif open_face == '+z':
        panels += [box(x0, y0, z0, x1, y1, z0 + t)]
        panels += [box(x0, y0, z0 + t + g, x0 + t, y1, z1), box(x1 - t, y0, z0 + t + g, x1, y1, z1)]
        panels += [box(x0 + t + g, y0, z0 + t + g, x1 - t - g, y0 + t, z1), box(x0 + t + g, y1 - t, z0 + t + g, x1 - t - g, y1, z1)]
    for b in panels:
        add(inst, b, m)


def wal(x0, y0, z0, x1, y1, z1):
    ax = int(np.argmax((x1 - x0, y1 - y0, z1 - z0)))
    return f'wal_{"xyz"[ax]}'


def efront(inst, y0, y1, z0, z1, m=None, handle=True):
    """An east-run front (faces -x at x 3.000) with a slim brass bar near its top."""
    m = m or wal(EX, y0, z0, EX + 0.018, y1, z1)
    add(inst, box(EX, y0 + 0.002, z0 + 0.002, EX + 0.018, y1 - 0.002, z1 - 0.002), m)
    if handle:
        yc = (y0 + y1) / 2
        hw = min(0.16, (y1 - y0) / 2 - 0.04)
        add(inst, box(EX - 0.016, yc - hw, z1 - 0.045, EX - 0.004, yc + hw, z1 - 0.033), 'brass')
        for yy in (yc - hw + 0.01, yc + hw - 0.02):
            add(inst, box(EX - 0.004, yy, z1 - 0.043, EX - 0.0005, yy + 0.01, z1 - 0.035), 'brass')


def nfront(inst, x0, x1, z0, z1, m='cab', handle='v', y=TY):
    """A back-wall front (faces -y, front face at y - 0.020)."""
    add(inst, box(x0 + 0.002, y - 0.020, z0 + 0.002, x1 - 0.002, y, z1 - 0.002), m)
    if handle == 'v':        # vertical bar near the free edge given by the sign of x1 - x0 (left door: bar at right)
        pass
    return inst


def bar_v(inst, x, z0, z1, y=TY - 0.020):
    add(inst, box(x - 0.006, y - 0.014, z0, x + 0.006, y - 0.003, z1), 'brass')
    for zz in (z0 + 0.01, z1 - 0.02):
        add(inst, box(x - 0.005, y - 0.003, zz, x + 0.005, y - 0.0005, zz + 0.01), 'brass')


def bar_h(inst, x0, x1, z, y=TY - 0.020):
    add(inst, box(x0, y - 0.014, z - 0.006, x1, y - 0.003, z + 0.006), 'brass')
    for xx in (x0 + 0.01, x1 - 0.02):
        add(inst, box(xx, y - 0.003, z - 0.005, xx + 0.01, y - 0.0005, z + 0.005), 'brass')


def quad(p0, p1, p2, p3):
    """Two triangles for a planar quad (corners in order), normal from the winding."""
    p = [np.array(v, float) for v in (p0, p1, p2, p3)]
    n = np.cross(p[1] - p[0], p[2] - p[0]); n /= np.linalg.norm(n) + 1e-12
    P = np.array([[p[0], p[1], p[2]], [p[0], p[2], p[3]]])
    N = np.array([[n] * 3] * 2)
    return P, N


def prism_xz(poly, y0, y1):
    """Extrude a polygon in the x-z plane (counter-clockwise seen from -y) between y0 (front) and y1 (back).
    Returns (front+back faces, side faces) as two (P, N) meshes."""
    pts = [np.array(p, float) for p in poly]
    c = np.mean(pts, axis=0)
    F, FN, Sd, SN = [], [], [], []
    for k in range(len(pts)):
        a, b = pts[k], pts[(k + 1) % len(pts)]
        A0, B0 = np.array([a[0], y0, a[1]]), np.array([b[0], y0, b[1]])
        A1, B1 = np.array([a[0], y1, a[1]]), np.array([b[0], y1, b[1]])
        C0, C1 = np.array([c[0], y0, c[1]]), np.array([c[0], y1, c[1]])
        F += [[C0, B0, A0], [C1, A1, B1]]
        FN += [[(0, -1, 0)] * 3, [(0, 1, 0)] * 3]
        e = B0 - A0
        nn = np.cross(e, A1 - A0); nn /= np.linalg.norm(nn) + 1e-12
        mid = (A0 + B0) / 2 - np.array([c[0], (y0 + y1) / 2, c[1]])
        if np.dot(nn, mid) < 0:
            nn = -nn
            Sd += [[A0, B1, B0], [A0, A1, B1]]
        else:
            Sd += [[A0, B0, B1], [A0, B1, A1]]
        SN += [[nn] * 3, [nn] * 3]
    return (np.array(F), np.array(FN, float)), (np.array(Sd), np.array(SN, float))


def strip_xz(a, b, y, w):
    """A thin flat ribbon on the plane y (facing -y) from a to b (x, z points), width w."""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a; d /= np.linalg.norm(d) + 1e-12
    n = np.array([-d[1], d[0]]) * w / 2
    P = [np.array([*(a + n)][:1] + [y] + [(a + n)[1]]), np.array([(b + n)[0], y, (b + n)[1]]),
         np.array([(b - n)[0], y, (b - n)[1]]), np.array([(a - n)[0], y, (a - n)[1]])]
    P[0] = np.array([(a + n)[0], y, (a + n)[1]])
    tri = np.array([[P[0], P[2], P[1]], [P[0], P[3], P[2]]])
    if np.cross(tri[0][1] - tri[0][0], tri[0][2] - tri[0][0])[1] > 0:
        tri = tri[:, ::-1]
    return tri, np.array([[(0, -1, 0)] * 3] * 2, float)


# ------------------------------------------------------------------------------------------- the front wall
def wall_cells():
    """Voronoi plaster chunks over the front wall: small ones where the camera looks, big ones elsewhere.
    Returns (cells, edges): cells are convex polygons [(x, z), ...]; edges are (a, b, cell_i, cell_j) shared borders."""
    from scipy.spatial import Voronoi
    rng = np.random.default_rng(5)
    pts = []

    def far(p, r):
        return all(np.hypot(*(np.array(p) - q)) >= r for q in pts)
    tries = 0
    while len([p for p in pts if 1.60 < p[0] < 3.00 and 0.40 < p[1] < 2.55]) < 34 and tries < 20000:
        p = np.array([1.60 + 1.40 * rng.random(), 0.40 + 2.15 * rng.random()])
        if far(p, 0.17):
            pts.append(p)
        tries += 1
    tries = 0
    while tries < 6000:
        p = np.array([W * rng.random(), H * rng.random()])
        if not (1.60 < p[0] < 3.00 and 0.40 < p[1] < 2.55) and far(p, 0.42):
            pts.append(p)
        tries += 1
    pts = np.array(pts)
    n = len(pts)
    mir = [pts, pts * [-1, 1], pts * [-1, 1] + [2 * W, 0], pts * [1, -1], pts * [1, -1] + [0, 2 * H]]
    vor = Voronoi(np.vstack(mir))
    cells = []
    for i in range(n):
        reg = vor.regions[vor.point_region[i]]
        V = vor.vertices[reg]
        V[:, 0] = np.clip(V[:, 0], 0.0, W); V[:, 1] = np.clip(V[:, 1], 0.0, H)
        c = V.mean(axis=0)
        V = V[np.argsort(np.arctan2(V[:, 1] - c[1], V[:, 0] - c[0]))]
        keep = [V[0]]
        for v in V[1:]:
            if np.hypot(*(v - keep[-1])) > 1e-4:
                keep.append(v)
        cells.append(np.array(keep))
    edges = []
    for (a, b), rv in zip(vor.ridge_points, vor.ridge_vertices):
        if a < n and b < n and -1 not in rv:
            p, q = vor.vertices[rv[0]], vor.vertices[rv[1]]
            edges.append((p, q, a, b))
    return cells, edges


HOLE_C = np.array([2.30, 1.62])


def build_wall():
    cells, edges = wall_cells()
    info = []
    for k, P in enumerate(cells):
        c = P.mean(axis=0)
        Pin = P
        fb, sd = prism_xz([tuple(p) for p in Pin], -0.12, 0.0)
        add(f'slab{k}', fb, 'wall_ext')
        add(f'slab{k}', sd, 'plaster')
        dd = (c - HOLE_C) / np.array([0.46, 0.42])
        info.append(dict(c=c, zmin=float(P[:, 1].min()), poly=P, hole=bool(np.hypot(*dd) < 1.0),
                         d=float(np.hypot(*((c - HOLE_C) / np.array([1.0, 1.2]))))))
    # crack lines: shared borders near the hole that run roughly outward, drawn as jagged ribbons on the front face
    rng = np.random.default_rng(8)
    for p, q, a, b in edges:
        if info[a]['hole'] and info[b]['hole']:
            continue
        mid = (p + q) / 2
        rad = mid - HOLE_C
        d = float(np.hypot(*(rad / np.array([1.0, 1.2]))))
        if d > 0.95:
            continue
        e = q - p
        L = np.hypot(*e)
        cosr = abs(np.dot(e, rad)) / (L * np.hypot(*rad) + 1e-9)
        if cosr < 0.55 and rng.random() > 0.35:
            continue
        g = min(7, int(d / 0.12))
        nseg = max(2, int(L / 0.06))
        nrm = np.array([-e[1], e[0]]) / (L + 1e-9)
        pts = [p + e * (s / nseg) + nrm * ((rng.random() - 0.5) * 0.018 if 0 < s < nseg else 0) for s in range(nseg + 1)]
        for u, v in zip(pts, pts[1:]):
            add(f'crack{g}', strip_xz(u, v, -0.1215, 0.0042), 'crack')
    # debris chunks (fly off the hole rim at the pop and the break)
    rng = np.random.default_rng(9)
    for k in range(12):
        ang = rng.random() * 2 * math.pi
        x, z = HOLE_C + np.array([0.28 * math.cos(ang), 0.32 * math.sin(ang)])
        s = 0.03 + 0.035 * rng.random()
        add(f'deb{k}', rbox((x, -0.10, z), (s, s * 0.8, s * 0.9), s * 0.25, 3), 'plaster')
    return info


# ------------------------------------------------------------------------------------------- shell
def build_shell():
    r = 'room'
    add(r, box(-0.12, -0.12, -0.25, W + 0.12, D + 0.12, -0.012), 'screed')
    xe = [0.0, 0.30, 0.80, 1.30, 1.80, 2.30, 2.80, 3.30, W]
    ye = [0.0, 0.50, 1.00, 1.50, 2.00, 2.50, 3.00, 3.50, 4.00, D]
    for i in range(len(xe) - 1):
        for j in range(len(ye) - 1):
            add('floor', box(xe[i] + 0.0005, ye[j] + 0.0005, -0.012, xe[i + 1] - 0.0005, ye[j + 1] - 0.0005, 0.0),
                'fl_grey' if (i + j) % 2 == 0 else 'fl_white')
    # west wall with the window (y 1.20-2.80, z 0.95-2.25)
    WY0, WY1, WZ0, WZ1 = 1.20, 2.80, 0.95, 2.25
    for b in (box(-0.12, -0.12, -0.012, 0, WY0, H), box(-0.12, WY1, -0.012, 0, D + 0.12, H),
              box(-0.12, WY0, -0.012, 0, WY1, WZ0), box(-0.12, WY0, WZ1, 0, WY1, H)):
        add(r, b, 'wall')
    for b in (box(-0.12, WY0, WZ0 + 0.004, -0.004, WY0 + 0.006, WZ1), box(-0.12, WY1 - 0.006, WZ0 + 0.004, -0.004, WY1, WZ1),
              box(-0.12, WY0 + 0.006, WZ1 - 0.006, -0.004, WY1 - 0.006, WZ1)):
        add(r, b, 'sill')
    fx0, fx1 = -0.11, -0.08
    for b in (box(fx0, WY0, WZ0 + 0.03, fx1, WY0 + 0.05, WZ1), box(fx0, WY1 - 0.05, WZ0 + 0.03, fx1, WY1, WZ1),
              box(fx0, WY0 + 0.05, WZ1 - 0.05, fx1, WY1 - 0.05, WZ1), box(fx0, WY0 + 0.05, WZ0 + 0.03, fx1, WY1 - 0.05, WZ0 + 0.08),
              box(fx0, 1.98, WZ0 + 0.08, fx1, 2.02, WZ1 - 0.05)):
        add(r, b, 'winframe')
    add(r, box(-0.12, WY0 - 0.03, WZ0 - 0.02, 0.04, WY1 + 0.03, WZ0 + 0.03), 'sill')
    add('bd', box(-1.60, -6.0, -3.0, -1.55, 9.0, 7.0), 'backdrop')
    add(r, box(W, -0.12, -0.012, W + 0.12, D + 0.12, H), 'wall')
    add(r, box(-0.12, D, -0.012, W + 0.12, D + 0.12, H), 'wall')
    add('ceil', box(-0.12, -0.12, H, W + 0.12, D + 0.12, H + 0.10), 'ceiling')
    for (x, y) in ((0.9, 1.2), (0.9, 3.0), (2.5, 1.2), (2.5, 3.0), (1.6, 0.4)):
        add('ceil', lathe(rprof(0.055, H - 0.004, H, 0.001, 2), 20, (x, y)), 'led_off')
        add('down', lathe(rprof(0.042, H - 0.0055, H - 0.004, 0.0005, 2), 20, (x, y)), 'down')
    # outside: a pale ground and the white studio box (the hook frames and swings never see a void)
    add('ground', box(-3.0, -4.0, -0.012, 6.6, -0.12, 0.0), 'ground')
    S0 = 'studio'
    add(S0, box(-3.0, -4.0, -0.30, 6.6, 7.5, -0.26), 'studio')
    for b in (box(-3.1, -4.0, -0.30, -3.0, 7.5, 5.0), box(6.6, -4.0, -0.30, 6.7, 7.5, 5.0),
              box(-3.1, -4.1, -0.30, 6.7, -4.0, 5.0), box(-3.1, 7.5, -0.30, 6.7, 7.6, 5.0), box(-3.1, -4.1, 5.0, 6.7, 7.6, 5.1)):
        add(S0, b, 'studio')
    for b in (box(-0.13, -0.13, -0.012, -0.1205, WY0, H + 0.099), box(-0.13, WY1, -0.012, -0.1205, D + 0.13, H + 0.099),
              box(-0.13, WY0, -0.012, -0.1205, WY1, WZ0), box(-0.13, WY0, WZ1, -0.1205, WY1, H + 0.099)):
        add('skin', b, 'wall_ext')
    for b in (box(W + 0.1205, -0.13, -0.012, W + 0.13, D + 0.13, H + 0.099),
              box(-0.13, D + 0.1205, -0.012, W + 0.13, D + 0.13, H + 0.099)):
        add('skin', b, 'wall_ext')
    add('skin', box(-0.13, -0.13, H + 0.0995, W + 0.13, D + 0.13, H + 0.1005), 'wall_ext')
    add('clock', box(-2.0, -3.9, 4.8, -1.99, -3.89, 4.81), 'hidden')


# ------------------------------------------------------------------------------------------- tall units (back wall)
def tall_shell(inst, x0, x1, z0=PLZ, z1=2.62):
    """Side panels, back and plinth of a tall unit (interior panels are added per unit)."""
    add(inst, box(x0, TY, z0, x0 + 0.018, D - 0.002, z1), 'cab_in')
    add(inst, box(x1 - 0.018, TY, z0, x1, D - 0.002, z1), 'cab_in')
    add(inst, box(x0 + 0.0185, D - 0.020, z0, x1 - 0.0185, D - 0.002, z1), 'cab_in')


def build_tall():
    # top filler band over the tall run and the plinths
    add('tall', box(0.0, TY - 0.020, 2.62, 2.42, D - 0.002, H - 0.001), 'cab')
    add('tall', box(0.76, TY + 0.03, 0.0, 2.42, D - 0.002, PLZ), 'cab')
    # ---- fridge column x 0..0.76
    x0, x1 = 0.0, 0.76
    tall_shell('fcol', x0, x1, 0.0)
    add('fcol', box(x0 + 0.0185, TY + 0.03, 0.0, x1 - 0.0185, D - 0.021, 0.004), 'cab_in')
    # plinth grille (slotted, recessed 3 cm)
    add('fcol', box(x0 + 0.0185, TY + 0.030, 0.004, x1 - 0.0185, TY + 0.040, PLZ), 'vent')
    for k in range(9):
        z = 0.016 + 0.0105 * k
        add('fcol', box(x0 + 0.04, TY + 0.020, z, x1 - 0.04, TY + 0.030, z + 0.005), 'grille')
    # fridge cavity (liner), shelves, door racks; the integrated door
    fi = 'fr_in'
    xa, xb = x0 + 0.0185, x1 - 0.0185
    add(fi, box(xa, TY + 0.02, PLZ, xb, D - 0.021, PLZ + 0.018), 'fridge_in')
    add(fi, box(xa, D - 0.04, PLZ + 0.018, xb, D - 0.021, 1.84), 'fridge_in')
    add(fi, box(xa, TY + 0.02, 1.84, xb, D - 0.021, 1.858), 'fridge_in')
    for z in (0.52, 0.90, 1.24, 1.56):
        add(fi, box(xa + 0.002, TY + 0.06, z, xb - 0.002, D - 0.041, z + 0.008), 'glass_sh')
    add(fi, box(xa + 0.01, TY + 0.06, PLZ + 0.018, xb - 0.01, D - 0.05, 0.40), 'glass_sh')
    fd = 'fr_door'
    add(fd, box(x0 + 0.022, TY - 0.020, PLZ + 0.004, x1 - 0.022, TY, 1.852), 'cab')
    bar_v(fd, x1 - 0.06, 0.95, 1.55)
    for z in (0.50, 0.95, 1.40):
        add(fd, box(x0 + 0.06, TY, z, x1 - 0.06, TY + 0.07, z + 0.012), 'fridge_in')
        add(fd, box(x0 + 0.06, TY + 0.06, z + 0.012, x1 - 0.06, TY + 0.07, z + 0.06), 'glass_sh')
    # the vent gap above the fridge: a 4 cm recessed slotted grille (answers the ventilation comment)
    add('fcol', box(x0 + 0.0185, TY + 0.012, 1.856, x1 - 0.0185, TY + 0.02, 1.896), 'vent')
    for k in range(12):
        x = x0 + 0.04 + 0.057 * k
        add('fcol', box(x, TY + 0.004, 1.861, x + 0.030, TY + 0.012, 1.891), 'grille')
    # above-fridge cabinet: bottom, mid shelf, top; the lift-up flap
    add('fcol', box(xa, TY, 1.898, xb, D - 0.021, 1.916), 'cab_in')
    add('fcol', box(xa, TY + 0.02, 2.250, xb, D - 0.021, 2.268), 'cab_in')
    add('fcol', box(xa, TY, 2.602, xb, D - 0.021, 2.62), 'cab_in')
    add('ff_flap', box(x0 + 0.022, TY - 0.020, 1.902, x1 - 0.022, TY, 2.616), 'cab')
    bar_h('ff_flap', 0.24, 0.52, 1.95)
    for k, (bx0, bx1, z) in enumerate(((0.04, 0.37, 1.916), (0.39, 0.72, 1.916), (0.04, 0.37, 2.268), (0.39, 0.72, 2.268))):
        basket(f'fbask{k}', bx0, bx1, TY + 0.06, TY + 0.50, z, 0.27)
    # fridge food (drops in when the door opens)
    # ---- pantry x 0.76..1.66
    px0, px1 = 0.76, 1.66
    tall_shell('pant', px0, px1)
    ia, ib = px0 + 0.0185, px1 - 0.0185
    add('pant', box(ia, TY, PLZ, ib, D - 0.021, PLZ + 0.018), 'cab_in')
    for z in (0.50, 0.88, 1.26, 1.64, 2.02):
        add('pant', box(ia, TY + 0.02, z, ib, D - 0.021, z + 0.018), 'cab_in')
        add('pant', box(ia + 0.03, TY + 0.03, z - 0.0005, ib - 0.03, TY + 0.05, z), 'led_off')
        add('pant_led', box(ia + 0.032, TY + 0.032, z - 0.0018, ib - 0.032, TY + 0.048, z - 0.0006), 'led')
    add('pant', box(ia, TY, 2.602, ib, D - 0.021, 2.62), 'cab_in')
    add('pd_l', box(px0 + 0.002, TY - 0.020, PLZ + 0.002, 1.208, TY, 2.618), 'cab')
    bar_v('pd_l', 1.17, 0.95, 1.65)
    add('pd_r', box(1.212, TY - 0.020, PLZ + 0.002, px1 - 0.002, TY, 2.618), 'cab')
    bar_v('pd_r', 1.25, 0.95, 1.65)
    # ---- appliance cabinet x 1.66..2.42
    ax0, ax1 = 1.66, 2.42
    tall_shell('appc', ax0, ax1)
    ia, ib = ax0 + 0.0185, ax1 - 0.0185
    add('appc', box(ia, TY, PLZ, ib, D - 0.021, PLZ + 0.018), 'cab_in')
    add('appc', box(ia, TY, 0.880, ib, D - 0.021, 0.898), 'cab_in')        # bay bottom
    add('appc', box(ia, TY, 1.420, ib, D - 0.021, 1.438), 'cab_in')        # bay top / flap floor
    add('appc', box(ia, TY, 1.980, ib, D - 0.021, 1.998), 'cab_in')
    add('appc', box(ia, TY, 2.602, ib, D - 0.021, 2.62), 'cab_in')
    add('appc', box(ia, D - 0.0215, 0.898, ib, D - 0.0205, 1.420), 'tile_n')    # sage tiles at the back of the bay
    add('appc', box(ia + 0.03, TY + 0.03, 1.4195, ib - 0.03, TY + 0.05, 1.420), 'led_off')
    add('bay_led', box(ia + 0.032, TY + 0.032, 1.4182, ib - 0.032, TY + 0.048, 1.4194), 'led')
    for k, (z0, z1) in enumerate(((PLZ, 0.50), (0.50, 0.878))):
        d = f'ap_dr{k}'
        add(d, box(ax0 + 0.002, TY - 0.020, z0 + 0.002, ax1 - 0.002, TY, z1 - 0.002), 'cab')
        bar_h(d, 1.90, 2.18, z1 - 0.04)
        add(d, box(ia + 0.01, TY, z0 + 0.02, ib - 0.01, TY + 0.50, z0 + 0.032), 'cab_in')
        for b in (box(ia + 0.01, TY, z0 + 0.032, ia + 0.022, TY + 0.50, z1 - 0.06), box(ib - 0.022, TY, z0 + 0.032, ib - 0.01, TY + 0.50, z1 - 0.06),
                  box(ia + 0.022, TY + 0.488, z0 + 0.032, ib - 0.022, TY + 0.50, z1 - 0.06)):
            add(d, b, 'cab_in')
    add('ap_flap', box(ax0 + 0.002, TY - 0.020, 1.442, ax1 - 0.002, TY, 1.978), 'cab')
    bar_h('ap_flap', 1.90, 2.18, 1.47)
    add('appc', box(ax0 + 0.002, TY - 0.020, 2.002, ax1 - 0.002, TY, 2.618), 'cab')
    bar_h('appc', 1.90, 2.18, 2.04)


# ------------------------------------------------------------------------------------------- base runs
def build_base():
    # ---- back corner base x 2.42..3.60, y 3.80..4.40 (walnut), worktop
    add('corner', box(2.44, 3.83, 0.0, W - 0.002, D - 0.002, PLZ), 'plinth')
    carcass('corner', 2.42, W - 0.002, 3.80, D - 0.002, PLZ, 0.88, '-y', 'wal_in')
    add('corner', box(2.422, 3.780, PLZ + 0.002, 2.998, 3.7995, 0.878), 'wal_z')
    add('corner', box(2.56, 3.764, 0.80, 2.86, 3.776, 0.812), 'brass')
    for xx in (2.57, 2.84):
        add('corner', box(xx, 3.776, 0.802, xx + 0.01, 3.7795, 0.810), 'brass')
    add('worktop', box(2.42, 3.76, 0.88, W, D, WZ), 'worktop')
    add('worktop', box(2.98, 1.43, 0.88, W, 3.76, WZ - 0.0), 'worktop')
    # ---- east run carcasses x 3.02..3.60 (open to -x)
    add('erun', box(3.07, 1.452, 0.0, W - 0.002, 1.90, PLZ), 'plinth')
    add('erun', box(3.07, 2.80, 0.0, W - 0.002, 3.80, PLZ), 'plinth')
    add('erun', box(3.07, 1.90, 0.0, W - 0.002, 1.948, PLZ), 'plinth')
    add('erun', box(3.07, 2.752, 0.0, W - 0.002, 2.80, PLZ), 'plinth')
    add('erun', box(3.50, 1.948, 0.0, W - 0.002, 2.752, PLZ), 'plinth')
    add('erun', box(3.02, 1.948, 0.0, 3.07, 2.752, 0.004), 'plinth')
    for (y0, y1) in ((1.45, 1.90), (1.90, 2.80), (2.80, 3.00), (3.00, 3.80)):
        carcass('erun', 3.02, W - 0.002, y0 + 0.001, y1 - 0.001, PLZ, 0.88, '-x', 'cab_in')
    add('erun', box(2.998, 1.43, 0.0, W, 1.4495, 0.88), 'wal_z')        # end panel
    # sink unit doors (static)
    efront('erun', 1.90, 2.35, PLZ, 0.88)
    efront('erun', 2.35, 2.80, PLZ, 0.88)
    # sink + tap
    wz0 = WZ - 0.04
    for b in (box(2.98, 1.43, 0.88, W, 1.4300, WZ),):
        pass
    # ---- the step drawer (in the sink plinth): front flush with the plinth face, a tread box
    sd = 'step_dr'
    add(sd, box(3.052, 1.952, 0.008, 3.070, 2.748, 0.104), 'wal_x')
    add(sd, box(3.050, 1.952, 0.104, 3.070, 2.748, 0.114), 'brass')
    add(sd, box(3.070, 1.960, 0.006, 3.49, 2.740, 0.024), 'cab_in')
    for b in (box(3.070, 1.960, 0.024, 3.49, 1.972, 0.104), box(3.070, 2.728, 0.024, 3.49, 2.740, 0.104),
              box(3.478, 1.972, 0.024, 3.49, 2.728, 0.104)):
        add(sd, b, 'cab_in')
    add(sd, box(3.070, 1.972, 0.096, 3.478, 2.728, 0.110), 'wal_y')       # the tread (lid of the box)
    for k in range(5):
        y = 2.06 + 0.15 * k
        add(sd, box(3.10, y, 0.110, 3.44, y + 0.05, 0.1115), 'plinth')    # grip strips
    # ---- hob drawers (y 3.00..3.80): pans, lids, spices
    for k, (z0, z1) in enumerate(((PLZ, 0.436), (0.440, 0.676), (0.680, 0.88))):
        d = f'hdr{k}'
        efront(d, 3.00, 3.80, z0, z1)
        dz = (0.036, 0.030, 0.026)[k]
        add(d, box(3.018, 3.03, z0 + 0.02, 3.56, 3.77, z0 + dz), 'cab_in')
        hh = z1 - z0 - 0.05
        for b in (box(3.018, 3.03, z0 + dz, 3.56, 3.042, z0 + hh), box(3.018, 3.758, z0 + dz, 3.56, 3.77, z0 + hh),
                  box(3.548, 3.042, z0 + dz, 3.56, 3.758, z0 + hh)):
            add(d, b, 'cab_in')
    # ---- bottle pull-out (y 2.80..3.00): front, back plate, three tiers with rails
    bp_ = 'bot_po'
    efront(bp_, 2.80, 3.00, PLZ, 0.88)
    add(bp_, box(3.54, 2.83, PLZ + 0.02, 3.556, 2.97, 0.86), 'cab_in')
    for z in (0.16, 0.42, 0.66):
        add(bp_, box(3.018, 2.83, z - 0.015, 3.54, 2.97, z), 'cab_in')
        for yy in (2.83, 2.962):
            add(bp_, box(3.018, yy, z + 0.07, 3.54, yy + 0.008, z + 0.078), 'steel_m')
    # ---- rack pull-out (y 1.45..1.90): two tiers, plate dividers
    rp = 'rack_po'
    efront(rp, 1.45, 1.90, PLZ, 0.88)
    add(rp, box(3.54, 1.48, PLZ + 0.02, 3.556, 1.87, 0.86), 'cab_in')
    for z in (0.17, 0.55):
        add(rp, box(3.018, 1.48, z - 0.015, 3.54, 1.87, z), 'cab_in')
        for yy in (1.48, 1.862):
            add(rp, box(3.018, yy, z + 0.10, 3.54, yy + 0.008, z + 0.108), 'steel_m')
    for k in range(9):
        x = 3.06 + 0.05 * k
        add(rp, box(x, 1.58, 0.17, x + 0.004, 1.77, 0.24), 'steel_m')
    # ---- sink (in the worktop, y 2.05..2.65, x 3.12..3.48): cut-out worktop pieces, basin, tap
    add('sink', box(3.12, 2.05, 0.70, 3.48, 2.65, 0.712), 'basin')
    for b in (box(3.12, 2.05, 0.712, 3.132, 2.65, 0.879), box(3.468, 2.05, 0.712, 3.48, 2.65, 0.879),
              box(3.132, 2.05, 0.712, 3.468, 2.062, 0.879), box(3.132, 2.638, 0.712, 3.468, 2.65, 0.879)):
        add('sink', b, 'basin')
    add('tap', tube([(3.54, 2.35, WZ), (3.54, 2.35, 1.22), (3.50, 2.35, 1.27), (3.40, 2.35, 1.26), (3.36, 2.35, 1.19)], 0.012, 10), 'brass')
    # ---- hob (white glass) and the hood
    add('hob', box(3.08, 3.08, WZ, 3.56, 3.72, WZ + 0.006), 'hob')
    for (x, y, rr) in ((3.20, 3.22, 0.085), (3.42, 3.22, 0.07), (3.20, 3.55, 0.07), (3.42, 3.55, 0.085)):
        add('hob', lathe([(rr - 0.004, WZ + 0.0062), (rr, WZ + 0.0062), (rr, WZ + 0.0066), (rr - 0.004, WZ + 0.0066)], 32, (x, y)), 'hob_ring')
    add('hood', box(3.12, 3.04, 1.58, 3.59, 3.76, 1.76), 'cab')
    add('hood', box(3.32, 3.20, 1.76, 3.59, 3.60, H - 0.001), 'cab')
    add('hood', box(3.15, 3.08, 1.574, 3.56, 3.72, 1.58), 'steel_m')
    add('hood_led', box(3.20, 3.14, 1.5728, 3.50, 3.66, 1.5738), 'led')
    # ---- sage tiles: east wall over the run (between worktop and uppers / hood / ceiling), back-corner wall
    add('tiles', box(W - 0.008, 1.45, WZ, W - 0.0002, 3.00, 1.45), 'tile')
    add('tiles', box(W - 0.008, 3.00, WZ, W - 0.0002, D - 0.0002, H - 0.001), 'tile')
    add('tiles', box(2.42, D - 0.008, WZ, W - 0.0082, D - 0.0002, H - 0.001), 'tile_n')
    # ---- uppers over the sink run x 3.25..3.60, z 1.45..2.35; bulkhead above
    for (y0, y1) in ((1.45, 1.90), (1.90, 2.80), (2.80, 3.00)):
        carcass('uppers', 3.25, W - 0.009, y0 + 0.001, y1 - 0.001, 1.45, 2.35, '-x', 'cab_in')
    add('uppers', box(3.268, 1.9015, 1.8895, 3.5905, 2.7985, 1.9075), 'cab_in')     # U2 shelf
    add('uppers', box(3.23, 1.45, 2.352, W - 0.009, 3.00, H - 0.001), 'cab')
    add('uppers', box(3.23, 1.452, 1.452, 3.248, 1.898, 2.348), 'cab')
    add('uppers', box(3.23, 2.802, 1.452, 3.248, 2.998, 2.348), 'cab')
    add('uppers', box(3.27, 1.47, 1.4495, 3.31, 2.98, 1.45), 'led_off')
    add('ucled', box(3.272, 1.472, 1.4483, 3.308, 2.978, 1.4494), 'led')
    add('ud_s', box(3.23, 1.902, 1.452, 3.248, 2.348, 2.348), 'cab')
    add('ud_s', box(3.218, 2.30, 1.49, 3.228, 2.312, 1.70), 'brass')
    add('ud_n', box(3.23, 2.352, 1.452, 3.248, 2.798, 2.348), 'cab')
    add('ud_n', box(3.218, 2.390, 1.49, 3.228, 2.402, 1.70), 'brass')
    # U2 contents: plates (bottom), bowls (shelf; the wow bowl is a separate piece)
    for k, m in enumerate(('c_white', 'c_white', 'c_sage', 'c_white', 'c_sage')):
        add('u2_items', lathe(rprof(0.12, 1.468 + 0.014 * k, 1.480 + 0.014 * k, 0.004, 2), 26, (3.43, 2.12)), m)
    for k, m in enumerate(('c_blush', 'c_white', 'c_blush')):
        bowl('u2_items', 3.43, 2.12 + 0.0, 1.908 + 0.05 * k, 0.085, 0.06, m)
    for k, m in enumerate(('c_sage', 'c_white')):
        bowl('u2_items', 3.37, 2.58, 1.908 + 0.05 * k, 0.085, 0.06, m)
    bowl('wow_bowl', 3.37, 2.58, 2.008, 0.10, 0.075, 'c_terra')
    # back-corner open walnut shelves (z 1.55, 1.90), x 2.45..3.58
    for k, z in enumerate((1.55, 1.90)):
        add(f'csh{k}', box(2.44, D - 0.23, z - 0.03, W - 0.009, D - 0.009, z), 'wal_x')


def build_island():
    x0, x1, y0, y1 = 1.15, 2.05, 1.35, 2.85
    i = 'island'
    add(i, box(x0 + 0.06, y0 + 0.40, 0.0, x1 - 0.06, y1 - 0.06, PLZ), 'plinth')
    # cubby block (south end, y 1.37..1.72): walnut frame, dividers, back
    cy0, cy1 = y0 + 0.02, 1.72
    add(i, box(x0 + 0.02, cy0, 0.0, x1 - 0.02, cy1, 0.12), 'wal_x')
    add(i, box(x0 + 0.02, cy0, 0.12, x0 + 0.04, cy1, 0.88), 'wal_z')
    add(i, box(x1 - 0.04, cy0, 0.12, x1 - 0.02, cy1, 0.88), 'wal_z')
    add(i, box(x0 + 0.0405, cy0, 0.12, x1 - 0.0405, cy1, 0.138), 'wal_in')
    add(i, box(x0 + 0.0405, cy0, 0.862, x1 - 0.0405, cy1, 0.88), 'wal_in')
    add(i, box(x0 + 0.0405, cy1 - 0.012, 0.1385, x1 - 0.0405, cy1, 0.8615), 'wal_in')
    cw = (x1 - x0 - 0.08) / 4
    for c in range(1, 4):
        xx = x0 + 0.04 + cw * c
        add(i, box(xx - 0.006, cy0 + 0.005, 0.1385, xx + 0.006, cy1 - 0.0125, 0.8615), 'wal_in')
    rh = (0.862 - 0.138) / 3
    for r_ in range(1, 3):
        zz = 0.138 + rh * r_
        for c in range(4):
            xa = x0 + 0.04 + cw * c + (0.0065 if c > 0 else 0.0005)
            xb = x0 + 0.04 + cw * (c + 1) - (0.0065 if c < 3 else 0.0005)
            add(i, box(xa, cy0 + 0.005, zz - 0.006, xb, cy1 - 0.0125, zz + 0.006), 'wal_in')
    # main body (y 1.72..2.83): west panel split by the table slot, east drawer fronts, north end panel
    add(i, box(x0 + 0.02, cy1, PLZ, x0 + 0.04, y1 - 0.02, 0.728), 'wal_y')
    add(i, box(x0 + 0.02, cy1, 0.772, x0 + 0.04, y1 - 0.02, 0.88), 'wal_y')
    add(i, box(x0 + 0.02, cy1, 0.728, x0 + 0.04, 1.80, 0.772), 'wal_y')
    add(i, box(x0 + 0.02, 2.70, 0.728, x0 + 0.04, y1 - 0.02, 0.772), 'wal_y')
    add(i, box(x1 - 0.04, cy1, PLZ, x1 - 0.02, y1 - 0.02, 0.88), 'wal_in')
    for k, (z0, z1) in enumerate(((PLZ, 0.42), (0.42, 0.66), (0.66, 0.88))):
        add(i, box(x1 - 0.02, cy1 + 0.002, z0 + 0.002, x1, y1 - 0.022, z1 - 0.002), 'wal_y')
        add(i, box(x1, 2.15, z1 - 0.045, x1 + 0.012, 2.41, z1 - 0.033), 'brass')
    add(i, box(x0 + 0.04, y1 - 0.04, PLZ, x1 - 0.04, y1 - 0.02, 0.88), 'wal_x')
    add(i, box(x0 + 0.02, y1 - 0.02, 0.0, x1 - 0.02, y1, 0.88), 'wal_x')
    add(i, box(x0 + 0.04, cy1, PLZ, x1 - 0.04, y1 - 0.04, PLZ + 0.018), 'wal_in')
    add('island_top', box(x0, y0, 0.88, x1, y1, WZ), 'worktop')
    # the hidden table: a white top with a walnut edge, stored inside (x 1.18..2.02), slides west by 0.86
    tb = 'table'
    add(tb, box(1.172, 1.80, 0.735, 1.19, 2.70, 0.768), 'wal_y')
    add(tb, box(1.19, 1.80, 0.735, 2.02, 2.70, 0.765), 'c_white')
    for k, y in enumerate((1.86, 2.64)):
        add(f'tleg{k}', tube([(1.22, y, 0.728), (1.22 + 0.72, y, 0.728)], 0.018, 10), 'wal_x')
    # two chairs (walnut frame, sage seat) and the fruit bowl
    for k, cx in enumerate((0.48, 0.92)):
        c = f'chair{k}'
        cy = 1.38
        for (dx, dy) in ((-0.18, -0.18), (0.18, -0.18), (-0.18, 0.18), (0.18, 0.18)):
            add(c, tube([(cx + dx, cy + dy, 0.0), (cx + dx * 0.95, cy + dy * 0.95, 0.44)], 0.014, 8), 'wal_z')
        add(c, rbox((cx, cy, 0.46), (0.42, 0.42, 0.05), 0.02, 3), 'chair_seat')
        for dx in (-0.17, 0.17):
            add(c, tube([(cx + dx, cy - 0.18, 0.44), (cx + dx, cy - 0.21, 0.84)], 0.013, 8), 'wal_z')
        add(c, rbox((cx, cy - 0.215, 0.76), (0.40, 0.03, 0.13), 0.012, 3), 'wal_x')
    bowl('fbowl', 0.70, 2.48, 0.765, 0.13, 0.08, 'c_white')
    fr = [('f_apple', 0.0, 0.0), ('f_lemon', 0.055, 0.035), ('f_orange', -0.05, 0.04), ('f_green', 0.02, -0.06),
          ('f_apple', -0.03, -0.045)]
    for k, (m, dx, dy) in enumerate(fr):
        add(f'fruit{k}', ellipsoid((0.70 + dx, 2.48 + dy, 0.765 + 0.075 + (0.03 if k == 0 else 0)), (0.037, 0.037, 0.035), 10), m)
    # wine bottles for the cubbies (12, lying, neck toward -y)
    bcol = [('w_green', 'foil_gold'), ('b_rose', 'foil_red'), ('w_amber', 'foil_gold'), ('w_green', 'foil_red'),
            ('b_white', 'foil_gold'), ('w_amber', 'foil_red'), ('w_green', 'foil_gold'), ('b_rose', 'foil_gold'),
            ('w_amber', 'foil_gold'), ('w_green', 'foil_red'), ('b_white', 'foil_red'), ('w_green', 'foil_gold')]
    k = 0
    for r_ in range(3):
        for c in range(4):
            xc = x0 + 0.04 + cw * (c + 0.5)
            zc = 0.138 + rh * (r_ + 0.5) - 0.035
            body, cap = bcol[k]
            bottle(f'wine{k}', xc, cy1 - 0.02, zc, 0.036, 0.30, body, cap, axis='y-')
            k += 1
    # two wine glasses for the island top
    for k, (x, y) in enumerate(((1.45, 1.55), (1.62, 1.58))):
        prof = [(0, 0), (0.035, 0), (0.035, 0.004), (0.004, 0.008), (0.004, 0.09), (0.03, 0.11), (0.042, 0.16), (0.038, 0.20),
                (0.036, 0.20), (0.040, 0.16), (0.028, 0.115), (0, 0.10)]
        add(f'glass{k}', xform(lathe(prof, 18, (0, 0)), T(x, y, WZ)), 'glass_sh')


# ------------------------------------------------------------------------------------------- storage contents
def build_contents():
    # pantry: six levels, bottom to top
    lv = [PLZ + 0.018, 0.518, 0.898, 1.278, 1.658, 2.038]
    ia, ib = 0.7785, 1.6415
    PANT = []
    def add_item(name, kind, *a):
        PANT.append(name)
        if kind == 'bin':
            bin_(name, *a)
        elif kind == 'jar':
            jar(name, *a)
        elif kind == 'basket':
            basket(name, *a)
    yb0, yb1 = TY + 0.05, TY + 0.47
    for k, f in enumerate(('j_orange', 'j_oat', 'f_green')):
        add_item(f'pa0_{k}', 'bin', ia + 0.02 + 0.285 * k, ia + 0.27 + 0.285 * k, yb0, yb1, lv[0], 0.30, f)
    for k, f in enumerate(('j_pasta', 'j_rice', 'j_lentil', 'j_oat')):
        add_item(f'pa1_{k}', 'jar', ia + 0.11 + 0.21 * k, 4.00, lv[1], 0.065, 0.27, f)
    for k, f in enumerate(('c_mustard', 'j_berry', 'c_blush')):
        add_item(f'pa2_{k}', 'bin', ia + 0.02 + 0.285 * k, ia + 0.27 + 0.285 * k, yb0, yb1, lv[2], 0.28, f)
    for k, f in enumerate(('j_tea', 'j_pink', 'j_gold', 'j_bean', 'j_pea')):
        add_item(f'pa3_{k}', 'jar', ia + 0.09 + 0.17 * k, 4.00, lv[3], 0.055, 0.24, f)
    for k, f in enumerate(('j_choc', 'c_sky', 'j_herb', 'c_terra')):
        add_item(f'pa4_{k}', 'bin', ia + 0.02 + 0.212 * k, ia + 0.20 + 0.212 * k, yb0, yb1, lv[4], 0.26, f)
    for k in range(3):
        add_item(f'pa5_{k}', 'basket', ia + 0.02 + 0.285 * k, ia + 0.27 + 0.285 * k, yb0, yb1, lv[5], 0.30)
    # fridge food (lands while the door is open)
    FF = []
    def fi(name):
        FF.append(name); return name
    for k in range(2):
        add(fi('ff_milk'), lathe([(0, 0.528), (0.042, 0.528), (0.042, 0.72), (0.02, 0.76), (0, 0.76)], 18, (0.12 + 0.10 * k, 4.05)), 'c_white')
    add(fi('ff_juice'), box(0.36, 3.98, 0.528, 0.44, 4.08, 0.76), 'c_mustard')
    add(fi('ff_juice'), box(0.46, 3.98, 0.528, 0.54, 4.08, 0.74), 'f_orange')
    for k, m in enumerate(('c_pink', 'c_butter', 'c_sky', 'c_pist')):
        add(fi('ff_yog'), lathe(rprof(0.034, 0.908, 0.99, 0.006, 3), 16, (0.10 + 0.075 * k, 3.95)), m)
    add(fi('ff_cheese'), box(0.42, 3.92, 0.908, 0.62, 4.06, 0.96), 'c_butter')
    for k in range(9):
        add(fi('ff_straw'), ellipsoid((0.12 + 0.045 * (k % 5), 3.92 + 0.06 * (k // 5), 1.268), (0.024, 0.024, 0.026), 7), 'f_apple')
    for k in range(10):
        a = k * 2.1
        add(fi('ff_grape'), ellipsoid((0.48 + 0.05 * math.cos(a) * (k % 3) / 2, 3.98 + 0.05 * math.sin(a) * (k % 3) / 2, 1.268 + 0.02 * (k % 4)), (0.018, 0.018, 0.02), 6), 'f_green')
    for k in range(5):
        add(fi('ff_greens'), ellipsoid((0.10 + 0.13 * k, 4.10, 0.24), (0.06, 0.10, 0.07), 8), 'f_leaf')
    for k, m in enumerate(('c_mustard', 'c_sky', 'c_blush', 'c_sage', 'c_terra')):
        add(fi('ff_yog'), rbox((0.10 + 0.13 * k, 4.15, 0.95), (0.11, 0.16, 0.08), 0.015, 3), m)
    for k, m in enumerate(('b_oil', 'b_sauce', 'b_green')):
        bottle(fi('ff_cheese'), 0.12 + 0.07 * k, 4.18, 1.248, 0.028, 0.20, m, 'c_white')
    for k, m in enumerate(('f_apple', 'f_green', 'f_apple', 'f_orange')):
        add(fi('ff_greens'), ellipsoid((0.30 + 0.09 * k, 3.98, 0.47), (0.04, 0.04, 0.04), 9), m)
    for k, m in enumerate(('f_lemon', 'f_orange', 'f_lemon')):
        add(fi('ff_citrus'), ellipsoid((0.20 + 0.09 * k, 3.95, 1.605), (0.04, 0.04, 0.038), 9), m)
    for k, m in enumerate(('b_rose', 'b_white')):
        bottle(fi('ff_door_b'), 0.20 + 0.18 * k, TY + 0.035, 0.512, 0.03, 0.26, m, 'foil_cream')
    # appliances
    mx, my = 2.04, 4.02
    add('micro', rbox((mx, my, 0.898 + 0.15), (0.56, 0.40, 0.30), 0.012, 3), 'c_white')
    add('micro', box(mx - 0.25, my - 0.2025, 0.898 + 0.04, mx + 0.10, my - 0.199, 0.898 + 0.26), 'mw_win')
    add('micro', box(mx + 0.13, my - 0.2025, 0.898 + 0.04, mx + 0.24, my - 0.199, 0.898 + 0.26), 'c_grey')
    add('ricec', lathe([(0, 1.438), (0.12, 1.438), (0.13, 1.47), (0.13, 1.62), (0.11, 1.66), (0, 1.67)], 28, (1.86, 4.04)), 'c_white')
    add('ricec', lathe(rprof(0.10, 1.66, 1.69, 0.01, 3), 24, (1.86, 4.04)), 'c_grey')
    add('kettle', lathe([(0, 1.438), (0.085, 1.438), (0.095, 1.50), (0.08, 1.66), (0.035, 1.69), (0, 1.695)], 26, (2.12, 4.00)), 'c_sage')
    add('kettle', tube([(2.12, 3.91, 1.66), (2.12, 3.89, 1.72), (2.12, 4.10, 1.72), (2.12, 4.08, 1.62)], 0.011, 8), 'c_sage')
    add('toaster', rbox((2.30, 4.02, 1.438 + 0.10), (0.14, 0.28, 0.20), 0.03, 3), 'c_cream')
    for k, (r_, m) in enumerate(((0.15, 'c_white'), (0.125, 'c_sage'), (0.10, 'c_blush'), (0.078, 'c_butter'))):
        bowl(f'mixb{k}', 2.04, TY + 0.25, 0.5 + 0.032 + 0.012 * k, r_, 0.12 - 0.014 * k, m)
    add('blender', lathe([(0, PLZ + 0.032), (0.07, PLZ + 0.032), (0.07, PLZ + 0.12), (0.05, PLZ + 0.14), (0, PLZ + 0.14)], 20, (1.86, 4.02)), 'c_white')
    add('blender', lathe([(0, PLZ + 0.14), (0.055, PLZ + 0.14), (0.07, PLZ + 0.32), (0, PLZ + 0.32)], 20, (1.86, 4.02)), 'glass_sh')
    add('procs', rbox((2.18, 4.02, PLZ + 0.032 + 0.12), (0.20, 0.24, 0.24), 0.04, 3), 'c_sage')
    # hood corner: utensil rail + utensils, pot and pan, shelf jars, plant
    add('urail', tube([(W - 0.025, 3.86, 1.24), (W - 0.025, 4.34, 1.24)], 0.008, 10), 'brass')
    UT = [('wal_z', 'spoon'), ('steel_m', 'ladle'), ('wal_z', 'spat'), ('steel_m', 'whisk'), ('c_sage', 'spat')]
    for k, (m, kind) in enumerate(UT):
        y = 3.92 + 0.10 * k
        u = f'ut{k}'
        add(u, tube([(W - 0.025, y, 1.24), (W - 0.04, y, 1.21)], 0.004, 6), 'brass')
        add(u, tube([(W - 0.04, y, 1.21), (W - 0.04, y, 0.98)], 0.008, 8), m)
        if kind == 'ladle':
            add(u, ellipsoid((W - 0.06, y, 0.97), (0.035, 0.035, 0.022), 8), m)
        elif kind == 'whisk':
            add(u, ellipsoid((W - 0.04, y, 0.96), (0.022, 0.022, 0.05), 8), m)
        else:
            add(u, rbox((W - 0.04, y, 0.95), (0.012, 0.05, 0.07), 0.005, 3), m)
    pot = [(0, WZ + 0.006), (0.13, WZ + 0.006), (0.13, WZ + 0.17), (0.124, WZ + 0.17), (0.124, WZ + 0.014), (0, WZ + 0.014)]
    add('pot', lathe(pot, 28, (3.20, 3.55)), 'c_sage')
    add('pot', lathe(rprof(0.132, WZ + 0.17, WZ + 0.186, 0.005, 3), 28, (3.20, 3.55)), 'c_sage')
    add('pot', lathe(rprof(0.02, WZ + 0.186, WZ + 0.21, 0.006, 3), 12, (3.20, 3.55)), 'wal_z')
    add('pan', lathe([(0, WZ + 0.006), (0.11, WZ + 0.006), (0.12, WZ + 0.06), (0.114, WZ + 0.06), (0.105, WZ + 0.012), (0, WZ + 0.012)], 28, (3.42, 3.22)), 'steel_m')
    add('pan', tube([(3.42, 3.10, WZ + 0.05), (3.42, 2.90, WZ + 0.07)], 0.011, 8), 'wal_y')
    cj = [('j_pasta', 0.20), ('j_lentil', 0.16), ('j_tea', 0.22), ('j_rice', 0.15), ('j_pink', 0.19), ('j_oat', 0.17)]
    for k, (f, h) in enumerate(cj):
        z = 1.55 if k < 3 else 1.90
        x = 2.62 + 0.30 * (k % 3)
        jar(f'cjar{k}', x, D - 0.12, z, 0.05, h, f)
    add('plant', lathe(rprof(0.065, 1.55, 1.68, 0.01, 3), 20, (3.45, D - 0.12)), 'c_terra')
    for k in range(9):
        a = k * 0.7
        add('plant', ellipsoid((3.45 + 0.07 * math.cos(a), D - 0.12 + 0.05 * math.sin(a), 1.72 + 0.03 * (k % 3)), (0.05, 0.03, 0.02), 6), 'f_leaf')
    add('oil', lathe([(0, WZ), (0.03, WZ), (0.03, WZ + 0.18), (0.012, WZ + 0.22), (0.012, WZ + 0.26), (0, WZ + 0.26)], 16, (3.48, 3.88)), 'b_oil')
    add('salt', lathe(rprof(0.035, WZ, WZ + 0.06, 0.008, 3), 18, (3.36, 3.90)), 'wal_z')
    add('crock', lathe(rprof(0.06, WZ, WZ + 0.16, 0.008, 3), 22, (2.62, 4.10)), 'c_cream')
    for k, (dx, dy) in enumerate(((0.0, 0.02), (0.02, -0.02), (-0.02, -0.01))):
        add('crock', tube([(2.62 + dx, 4.10 + dy, WZ + 0.10), (2.62 + 2 * dx, 4.10 + 2 * dy, WZ + 0.32)], 0.008, 8), 'wal_z')
    # hob drawers: pans (bottom), lids (middle), spices (top)
    add('pans', lathe([(0, PLZ + 0.036), (0.13, PLZ + 0.036), (0.135, PLZ + 0.13), (0.129, PLZ + 0.13), (0.124, PLZ + 0.042), (0, PLZ + 0.042)], 28, (3.20, 3.22)), 'steel_m')
    add('pans2', lathe([(0, PLZ + 0.036), (0.13, PLZ + 0.036), (0.13, PLZ + 0.20), (0.124, PLZ + 0.20), (0.124, PLZ + 0.042), (0, PLZ + 0.042)], 28, (3.20, 3.56)), 'c_terra')
    add('pans3', lathe([(0, PLZ + 0.036), (0.10, PLZ + 0.036), (0.10, PLZ + 0.22), (0.095, PLZ + 0.22), (0.095, PLZ + 0.042), (0, PLZ + 0.042)], 24, (3.44, 3.38)), 'c_sage')
    for k in range(4):
        y = 3.16 + 0.15 * k
        lid = xform(lathe([(0, 0), (0.115, 0), (0.11, 0.012), (0.05, 0.025), (0.0, 0.028)], 24, (0, 0)), T(3.30, y, 0.47 + 0.12) @ R('x', math.pi / 2))
        add(f'lid{k}', lid, ('c_sage', 'c_terra', 'c_sky', 'c_blush')[k])
        add(f'lid{k}', xform(lathe(rprof(0.015, 0.025, 0.05, 0.005, 2), 10, (0, 0)), T(3.30, y, 0.59) @ R('x', math.pi / 2)), 'wal_z')
    add('hdr1', box(3.04, 3.08, 0.470, 3.54, 3.082, 0.53), 'wal_x')
    sp = ['j_red', 'j_turm', 'j_herb', 'j_pepper', 'j_cinn', 'j_salt']
    lids = ['wal_z', 'c_white', 'wal_z', 'c_white', 'wal_z', 'c_white']
    for rr in range(3):
        for j in range(6):
            x = 3.10 + 0.15 * rr
            y = 3.10 + 0.12 * j
            jar(f'spice{rr}_{j}', x, y, 0.706, 0.035, 0.10, sp[(j + 2 * rr) % 6], lids[(j + rr) % 6])
    # bottle pull-out: 12 bottles on three tiers
    bc = ['b_oil', 'b_vin', 'b_clear', 'b_sauce', 'b_amber', 'b_oil', 'b_green', 'b_clear', 'b_vin', 'b_amber', 'b_sauce', 'b_oil']
    caps = ['foil_gold', 'c_white', 'c_red', 'c_white', 'foil_gold', 'c_sage']
    for t_, z in enumerate((0.16, 0.42, 0.66)):
        for j in range(4):
            k = 4 * t_ + j
            hgt = (0.22, 0.25, 0.19, 0.23)[(j + t_) % 4]
            bottle(f'bpb{k}', 3.08 + 0.13 * j, 2.90, z, 0.033, hgt, bc[k], caps[k % 6])
    # rack pull-out: plates (standing on edge, in y-z discs facing x), cups on the upper tier
    pcol = ['c_white', 'c_sage', 'c_white', 'c_blush', 'c_white', 'c_sage', 'c_white', 'c_blush']
    for k in range(8):
        x = 3.085 + 0.05 * k
        plate = xform(lathe(rprof(0.115, -0.006, 0.006, 0.004, 2), 28, (0, 0)), T(x, 1.675, 0.17 + 0.118) @ R('y', math.pi / 2))
        add(f'plate{k}', plate, pcol[k])
    for k, m in enumerate(('c_mustard', 'c_white', 'c_sage', 'c_blush')):
        x = 3.10 + 0.11 * k
        for j, y in enumerate((1.58, 1.77)):
            mug(f'cup{k}', x, y, 0.55, m, r=0.038, h=0.085, yaw=90.0)


# ------------------------------------------------------------------------------------------- build
MOM = None
WALL = []


def build():
    rk.reset()
    materials()
    build_shell()
    WALL[:] = build_wall()
    build_tall()
    build_base()
    build_island()
    build_contents()
    global MOM
    MOM = fg.figure('mom', 'adult', pose='stand', at=(2.50, 2.20, 90.0), mat='fig_kw')


# ------------------------------------------------------------------------------------------- camera
def P(x, y, z, yaw, pitch):
    return dict(pos=(x, y, z), yaw=yaw, pitch=pitch)


def hook_pose(t):
    """The opening: a slow push on the wall while it cracks and falls, then through the hole into the kitchen."""
    u = c01((t - 1.45) / 2.45)
    g = smooth(u)
    y = -1.12 + 0.12 * min(t, 3.90) + 0.802 * g
    z = 1.45 + 0.42 * g
    pitch = 1.0 - 13.0 * g
    yaw = 0.0
    # small shakes at the pop (0.28) and the break (0.85)
    for t0, a in ((0.08, 2.6), (0.75, 1.2)):
        if t >= t0:
            tau = t - t0
            pitch += a * math.exp(-tau / 0.12) * math.sin(2 * math.pi * tau / 0.09)
            yaw += 0.5 * a * math.exp(-tau / 0.12) * math.sin(2 * math.pi * tau / 0.11)
    return P(2.30, y, z, yaw, pitch)


ST = dict(
    HOOK=(hook_pose(0.0), hook_pose(3.90)),
    FR=(P(0.95, 2.05, 1.15, -20.0, 16.0), P(0.80, 2.35, 1.20, -16.0, 15.0)),
    PA=(P(1.21, 2.20, 1.42, 0.0, 3.0), P(1.24, 2.55, 1.40, 2.0, 1.0)),
    AP1=(P(2.04, 2.45, 1.38, 0.0, 6.0), P(2.00, 2.80, 1.34, -3.0, 4.0)),
    AP2=(P(2.35, 2.75, 1.25, -18.0, -38.0), P(2.25, 2.95, 1.20, -10.0, -34.0)),
    HC=(P(2.20, 2.40, 1.55, 40.0, -6.0), P(2.40, 2.75, 1.62, 50.0, 4.0)),
    HB=(P(2.05, 3.05, 1.35, 100.0, -40.0), P(2.20, 3.45, 1.30, 96.0, -34.0)),
    SP=(P(2.35, 3.10, 1.60, 95.0, -50.0), P(2.45, 3.50, 1.58, 90.0, -52.0)),
    WOW=(P(2.64, 0.35, 0.80, 0.0, 12.0), P(2.64, 0.85, 0.82, 0.0, 12.0)),
    BT=(P(2.05, 2.10, 1.35, 45.0, -36.0), P(2.10, 2.35, 1.30, 55.0, -36.0)),
    RK=(P(2.05, 0.95, 1.35, 48.0, -35.0), P(2.15, 1.05, 1.30, 54.0, -35.0)),
    WN=(P(1.60, 0.30, 0.95, 0.0, -12.0), P(1.60, 0.55, 0.92, 0.0, -10.0)),
    TB=(P(0.55, 0.50, 1.65, 12.0, -28.0), P(0.60, 0.70, 1.60, 14.0, -26.0)),
    FW=(P(0.25, 0.20, 2.20, 30.0, -20.0), P(0.45, 0.15, 2.22, 26.0, -20.0)),
)


def orbit(st, d, dth, f=1.0, dz=0.0, pan=0.0):
    """Replace a station's end pose: orbit the start pose dth degrees round the point d metres ahead (horizontally),
    dolly to f times the distance and rise dz, keeping that point centred (yaw follows, plus pan degrees; pitch kept)."""
    a = st[0]
    yaw = math.radians(a['yaw'])
    p = np.array(a['pos'], float)
    tgt = p[:2] + d * np.array([math.sin(yaw), math.cos(yaw)])
    v = p[:2] - tgt
    th = math.radians(dth)
    v2 = np.array([v[0] * math.cos(th) - v[1] * math.sin(th), v[0] * math.sin(th) + v[1] * math.cos(th)]) * f
    q = tgt + v2
    yaw2 = math.degrees(math.atan2(-v2[0], -v2[1])) + pan
    return (a, P(q[0], q[1], p[2] + dz, yaw2, a['pitch']))


ST['FR'] = (P(1.00, 1.95, 1.12, -22.0, 17.0), ST['FR'][1])
for _n, _a in (('FR', (2.0, 25, 0.85, 0.15, 8)), ('PA', (1.6, -22, 0.80, 0.0, -8)), ('AP1', (1.4, 30, 0.80, -0.05, -8)),
               ('AP2', (1.1, -30, 0.85, 0.0, 8)), ('HC', (1.6, 35, 0.85, 0.05, -10)), ('HB', (1.2, -32, 0.85, 0.0, 8)),
               ('SP', (0.9, 35, 0.90, 0.0, -8)), ('BT', (1.1, 32, 0.85, 0.0, -8)),
               ('RK', (1.1, 32, 0.85, 0.0, -8)), ('WN', (1.0, -30, 0.80, 0.0, 0)), ('TB', (2.0, 22, 0.85, 0.0, -6))):
    d_, th_, f_, dz_, pan_ = _a
    if _n not in ('WOW', 'FR', 'HC'):
        th_, pan_ = th_ * 1.4, pan_ * 1.5
    ST[_n] = orbit(ST[_n], d_, th_, f_, dz_, pan_)
ST['FR'] = (P(0.45, 2.70, 1.62, 6.0, 24.0), P(0.55, 2.85, 1.00, -6.0, 6.0))
ST['FW'] = (P(0.22, 0.22, 2.30, 37.0, -25.0), P(0.80, 0.10, 2.22, 20.0, -23.0))


ST['FRa'] = (P(0.45, 2.70, 1.62, 6.0, 24.0), P(0.50, 2.80, 1.50, 0.0, 20.0))
ST['FRb'] = (P(0.95, 2.35, 0.98, -24.0, 8.0), P(0.58, 2.85, 1.05, -6.0, 6.0))


def lerp_pose(a, b, u):
    pa, pb = np.array(a['pos']), np.array(b['pos'])
    return P(*(pa + (pb - pa) * u), a['yaw'] + (b['yaw'] - a['yaw']) * u, a['pitch'] + (b['pitch'] - a['pitch']) * u)


def shifted(p, dz=0.0, dpitch=0.0, dyaw=0.0):
    x, y, z = p['pos']
    return P(x, y, z + dz, p['yaw'] + dyaw, p['pitch'] + dpitch)


# every storage zone is two angles: the first half of its glide, then a cut to a higher, tighter look-down
for _n, _s in (('PA', 1), ('AP1', 1), ('AP2', 1), ('HC', -1), ('HB', 1), ('SP', -1), ('BT', 1), ('RK', -1), ('WN', 1)):
    A, E = ST[_n]
    M = lerp_pose(A, E, 0.5)
    ST[_n + 'a'] = (A, M)
    ST[_n + 'b'] = (shifted(M, 0.28, -10.0, 10.0 * _s), shifted(E, 0.14, -6.0, 4.0 * _s))
ST_VFOV = {n: 75.0 for n in ('FR', 'PA', 'AP1', 'AP2', 'HC', 'HB', 'SP', 'BT', 'RK', 'TB', 'FRa', 'FRb', 'PAa', 'AP1a', 'AP2a',
                             'HCa', 'HBa', 'SPa', 'BTa', 'RKa')}
ST_VFOV.update({n: 62.0 for n in ('PAb', 'AP1b', 'AP2b', 'HCb', 'HBb', 'SPb', 'BTb', 'RKb')})
ST_VFOV.update(WNb=70.0)
_H = [(0.00, 3.90, 'HOOK'), (4.15, 8.35, 'FR'), (8.60, 11.70, 'PA'), (11.95, 14.65, 'AP1'), (14.90, 17.45, 'AP2'),
      (17.70, 20.70, 'HC'), (20.95, 24.45, 'HB'), (24.70, 28.20, 'SP'), (28.45, 32.85, 'WOW'), (33.10, 35.90, 'BT'),
      (36.15, 38.75, 'RK'), (39.00, 42.70, 'WN'), (42.95, 47.75, 'TB'), (48.00, 50.00, 'FW')]
HOLDS_T = []
for _t0, _t1, _n in _H:
    if _n == 'FR':
        HOLDS_T += [(4.15, 6.12, 'FRa'), (6.30, 8.35, 'FRb')]
    elif _n + 'a' in ST:
        _tm = (_t0 + _t1) / 2
        HOLDS_T += [(_t0, _tm - 0.09, _n + 'a'), (_tm + 0.09, _t1, _n + 'b')]
    else:
        HOLDS_T.append((_t0, _t1, _n))


def make_camera():
    if os.environ.get('ROOM_ST'):
        names = os.environ['ROOM_ST'].split(',')
        end = os.environ.get('ROOM_END') == '1'
        sts = [(ST[n][1], ST[n][0]) if end else ST[n] for n in names]
        holds = [(k, k + 1, s) for k, s in enumerate(sts)]
        cam = hold_camera(holds, 85.0, rest=True)
        return lambda t: dict(cam(t), vfov=ST_VFOV.get(names[min(len(names) - 1, int(t))], 85.0))
    holds = [(t0, t1, ST[n]) for t0, t1, n in HOLDS_T]
    if REST:
        cam = hold_camera(holds, 85.0, rest=True)
        return lambda t: dict(cam(t), vfov=ST_VFOV.get(HOLDS_T[min(len(HOLDS_T) - 1, int(t))][2], 85.0))
    cam = hold_camera(holds, 85.0, lift=2.0, final_lift=2.0)

    def camera(t):
        if t < 3.90:
            return dict(hook_pose(t), vfov=85.0 - 14.0 * smooth(t / 0.30) * (1 - smooth((t - 0.35) / 1.2)))
        c = cam(t)
        vf = 85.0
        for i, (t0, t1, n) in enumerate(HOLDS_T):
            if t0 <= t < t1:
                vf = ST_VFOV.get(n, 85.0)
            elif i + 1 < len(HOLDS_T) and t1 <= t < HOLDS_T[i + 1][0]:
                a, b = ST_VFOV.get(n, 85.0), ST_VFOV.get(HOLDS_T[i + 1][2], 85.0)
                vf = a + (b - a) * smooth((t - t1) / (HOLDS_T[i + 1][0] - t1))
        return dict(c, vfov=vf)
    return camera


camera = make_camera()


# ------------------------------------------------------------------------------------------- lights
LSKY = (14.0, 14.3, 15.0)
LSOUTH = (3.0, 3.0, 3.0)
LCEIL = (0.90, 0.90, 0.92)
LLOW = (1.5, 1.48, 1.45)
LLED = (25.0, 24.0, 22.0)
LIN = (1.4, 1.4, 1.43)
LFRIDGE = (1.5, 1.52, 1.6)
LDOWN = (40.0, 39.0, 37.0)
DOWNS = ((0.9, 1.2), (0.9, 3.0), (2.5, 1.2), (2.5, 3.0), (1.6, 0.4))
ON = dict(ffcab=[(4.30, 6.14)], fridge=[(6.35, 8.29)], pantry=[(8.70, 11.64)], flap=[(12.50, 14.59)],
          drawers=[(15.0, 17.3), (20.9, 28.2), (33.1, 38.75)])


def inside(t, spans):
    return 1.0 if any(a <= t < b for a, b in spans) else 0.0


def lstate(t):
    if REST:
        return dict(ffcab=0.0, fridge=0.0, pantry=0.0, flap=0.0, drawers=0.0, hood=1.0)
    s = {k: inside(t, v) for k, v in ON.items()}
    s['hood'] = c01((t - 17.95) / 0.12)
    return s


def lights(mats4, vis):
    t = float(mats4['clock'][0, 3]) if 'clock' in mats4 else 0.0
    s = lstate(t)

    def k(L, f):
        return tuple(v * f for v in L)
    Ls = []
    Ls.append(rect_light((-0.10, 1.20, 0.95), (0, 1.60, 0), (0, 0, 1.30), LSKY, always=1))                 # 0 window (+x)
    Ls.append(rect_light((0.30, -2.30, 0.30), (0, 0, 2.2), (3.0, 0, 0), LSOUTH))                           # 1 south fill (+y)
    Ls.append(rect_light((0.40, 0.40, H - 0.02), (0, 3.6, 0), (2.8, 0, 0), LCEIL))                         # 2 ceiling fill (-z)
    Ls.append(rect_light((2.40, 1.50, 0.15), (0, 2.2, 0), (0, 0, 0.70), LLOW))                             # 3 low fill east (+x)
    Ls.append(rect_light((0.10, 3.00, 0.20), (0, 0, 1.00), (2.3, 0, 0), LLOW))                             # 4 low fill north (+y)
    Ls.append(rect_light((1.10, 0.90, 0.15), (0, 0, 0.80), (1.0, 0, 0), tuple(3.6 * v / 1.5 for v in LLOW)))                             # 5 island south (+y)
    Ls.append(rect_light((3.272, 1.472, 1.447), (0, 1.506, 0), (0.036, 0, 0), LLED))                       # 6 under-cabinet LED (-z)
    Ls.append(rect_light((3.20, 3.14, 1.571), (0, 0.52, 0), (0.30, 0, 0), k(LLED, s['hood'])))             # 7 hood light (-z)
    Ls.append(rect_light((0.80, 3.80, 0.20), (0, 0, 2.3), (0.82, 0, 0), k(LIN, s['pantry'])))              # 8 pantry inside (+y)
    Ls.append(rect_light((0.05, 3.80, 1.93), (0, 0, 0.66), (0.66, 0, 0), k(LIN, s['ffcab'])))              # 9 above-fridge (+y)
    Ls.append(rect_light((1.70, 3.82, 1.417), (0, 0.50, 0), (0.68, 0, 0), (5.0, 4.9, 4.7)))                # 10 bay LED (-z)
    Ls.append(rect_light((1.70, 3.80, 1.45), (0, 0, 0.50), (0.68, 0, 0), k(LIN, s['flap'])))               # 11 flap inside (+y)
    Ls.append(rect_light((0.05, 3.80, 0.20), (0, 0, 1.60), (0.66, 0, 0), k(LFRIDGE, s['fridge'])))         # 12 fridge (+y)
    Ls.append(rect_light((2.50, 1.50, 1.60), (0, 2.3, 0), (0.60, 0, 0), k((2.4, 2.4, 2.4), s['drawers'])))  # 13 drawer fill (-z)
    for (x, y) in DOWNS:                                                                                     # 14-18 downlights
        Ls.append(spot_rect((x, y, H - 0.006), (0, 0, -1), 0.06, LDOWN, 3.0))
    return Ls


BLENDER = dict(
    exposure=-0.42,
    persistent=False,
    look='AgX - Medium High Contrast',
    separate=['backdrop', 'studio'],
    fill_lights=[1, 2, 3, 4, 5, 13],
    wood_scale=(55.0, 1.6),
    bake_rect={'backdrop': (-6.0, 9.0, -3.0, 7.0)},
    bake_px={'backdrop': 0.008},
    world=0.05,
)


def music_cfg():
    return {"bpm": 152, "MUSIC": {"drop_at": 2.90, "riser": True,
                                  "chords": [[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62]],
                                  "roots": [45, 41, 43, 40], "pluck_bars": [], "hush": [[29.30, 32.60]]}}


# ------------------------------------------------------------------------------------------- figure poses
KW_POSES = dict(
    kw_tap=dict(hip_r=26, knee_r=4, ankle_r=-10, sh_l=8, sh_r=-8, sh_l_out=6, sh_r_out=6, elbow_l=10, elbow_r=10, spine=-3),
    kw_step=dict(hip_r=34, knee_r=52, ankle_r=10, hip_l=-4, knee_l=6, spine=8, sh_l=20, sh_l_out=8, elbow_l=20, sh_r=-6, sh_r_out=6, elbow_r=16),
    kw_touch=dict(sh_l=120, sh_l_out=8, elbow_l=12, spine=4, neck=-18, sh_r_out=6, elbow_r=10),
    kw_reach=dict(sh_l=140, sh_l_out=12, elbow_l=12, spine=8, neck=-24, ankle_l=-10, ankle_r=-10, sh_r=20, sh_r_out=8, elbow_r=20),
    kw_hold=dict(sh_l=48, sh_l_out=6, elbow_l=70, sh_r=30, sh_r_out=6, elbow_r=60, neck=6),
    kw_carry=dict(sh_l=34, sh_r=34, sh_l_out=10, sh_r_out=10, elbow_l=72, elbow_r=72, neck=8),
    kw_place=dict(sh_l=58, sh_r=58, sh_l_out=8, sh_r_out=8, elbow_l=28, elbow_r=28, spine=24, neck=6, hip_l=8, hip_r=8),
)


# ------------------------------------------------------------------------------------------- walks and actors (from the fridge video)
def walk_with(upper):
    """A walk gait that keeps the arms (and spine) of another pose (carrying the jar)."""
    def g(phase, amount=1.0):
        p = fg.walk_pose(phase, amount)
        p.update(upper)
        return p
    return g


def fr_walk_path(points, t0, t1, fig, end_yaw=None, turn=0.25, face=None, stride=None, gait=fg.walk_pose, ramp=0.3):
    """Walk through points without stopping at them (centripetal Catmull-Rom path, trapezoid speed).
    Returns (pose_fn, at_fn) valid on [t0, t1]."""
    pts = np.array(points, float)
    if stride is None:
        stride = 0.7 * (fig.p['ankle'] + fig.p['shin'] + fig.p['thigh'])
    ext = np.vstack([pts[0] - (pts[1] - pts[0]), pts, pts[-1] + (pts[-1] - pts[-2])])
    samp = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        tt = [0.0]
        for a, b in ((p0, p1), (p1, p2), (p2, p3)):
            tt.append(tt[-1] + max(np.linalg.norm(b - a) ** 0.5, 1e-4))
        for u in np.linspace(tt[1], tt[2], 60, endpoint=False):
            A1 = (tt[1] - u) / (tt[1] - tt[0]) * p0 + (u - tt[0]) / (tt[1] - tt[0]) * p1
            A2 = (tt[2] - u) / (tt[2] - tt[1]) * p1 + (u - tt[1]) / (tt[2] - tt[1]) * p2
            A3 = (tt[3] - u) / (tt[3] - tt[2]) * p2 + (u - tt[2]) / (tt[3] - tt[2]) * p3
            B1 = (tt[2] - u) / (tt[2] - tt[0]) * A1 + (u - tt[0]) / (tt[2] - tt[0]) * A2
            B2 = (tt[3] - u) / (tt[3] - tt[1]) * A2 + (u - tt[1]) / (tt[3] - tt[1]) * A3
            samp.append((tt[2] - u) / (tt[2] - tt[1]) * B1 + (u - tt[1]) / (tt[2] - tt[1]) * B2)
    samp.append(pts[-1])
    samp = np.array(samp)
    seg = np.linalg.norm(np.diff(samp, axis=0), axis=1)
    cum = np.concatenate([[0.0], np.cumsum(seg)])
    L = float(cum[-1])
    Tt = t1 - t0
    r = min(ramp, Tt / 2)
    vmax = L / max(Tt - r, 1e-6)

    def s_of(t):
        tau = c01((t - t0) / Tt) * Tt
        if tau < r:
            return 0.5 * vmax * tau * tau / r
        if tau < Tt - r:
            return 0.5 * vmax * r + vmax * (tau - r)
        return L - 0.5 * vmax * (Tt - tau) ** 2 / r

    def pos(s):
        s = min(max(s, 0.0), L)
        return np.array([np.interp(s, cum, samp[:, 0]), np.interp(s, cum, samp[:, 1])])

    def tangent_yaw(s):
        a, b = pos(s - 0.15), pos(s + 0.15)
        d = b - a
        if np.linalg.norm(d) < 1e-6:
            d = pts[-1] - pts[0]
        return math.degrees(math.atan2(d[0], d[1]))

    def at_fn(t):
        s = s_of(t)
        p = pos(s)
        if face is not None:
            yaw = face
        else:
            yaw = tangent_yaw(s)
            if end_yaw is not None and t > t1 - turn:
                u = smooth((t - (t1 - turn)) / turn)
                dy = (end_yaw - yaw + 180) % 360 - 180
                yaw = yaw + dy * u
        return (float(p[0]), float(p[1]), yaw)

    sign = 1.0
    if face is not None:
        d = pts[-1] - pts[0]
        fwd = np.array([math.sin(math.radians(face)), math.cos(math.radians(face))])
        sign = 1.0 if np.dot(d, fwd) >= 0 else -1.0

    def pose_fn(t):
        s = s_of(t)
        amt = smooth(min(s, L - s) / (0.5 * stride))
        return gait(sign * s / (2 * stride), amt)
    return pose_fn, at_fn


class Actor:
    """A figure's story as ordered segments: pose transitions, gait/pose functions, walks, turns and hidden moves."""

    def __init__(self, fig, at, pose='stand'):
        self.fig = fig
        self.at0, self.pose0 = tuple(at), fg.pose_of(pose)
        self.psegs, self.asegs = [], []
        self.vis = []
        self.floor_fn = None

    def to(self, t0, t1, pose):
        self.psegs.append(('to', t0, t1, fg.pose_of(pose) if not callable(pose) else pose))
        return self

    def fn(self, t0, t1, pose_fn, blend=0.12):
        self.psegs.append(('fn', t0, t1, pose_fn, blend))
        return self

    def walk(self, points, t0, t1, **kw):
        pf, af = fr_walk_path(points, t0, t1, self.fig, **kw)
        self.psegs.append(('fn', t0, t1, pf, 0.12))
        self.asegs.append(('fn', t0, t1, af))
        return self

    def turn(self, t0, t1, yaw):
        self.asegs.append(('turn', t0, t1, yaw))
        return self

    def put(self, t, at):
        self.asegs.append(('put', t, t, tuple(at)))
        return self

    def show(self, t0, t1):
        self.vis.append((t0, t1))
        return self

    def pose(self, t):
        cur = self.pose0
        for sg in sorted(self.psegs, key=lambda s: s[1]):
            kind, t0, t1 = sg[:3]
            if t < t0:
                return cur
            if kind == 'to':
                tgt = sg[3](t) if callable(sg[3]) else sg[3]
                if t < t1:
                    return fg.lerp_pose(cur, tgt, smooth((t - t0) / max(t1 - t0, 1e-6)))
                cur = sg[3](t1) if callable(sg[3]) else tgt
            else:
                f, blend = sg[3], sg[4]
                if t < t1:
                    g = f(t)
                    if t - t0 < blend:
                        return fg.lerp_pose(cur, g, smooth((t - t0) / blend))
                    return g
                cur = f(t1)
        return cur

    def at(self, t):
        x, y, yaw = self.at0
        for sg in sorted(self.asegs, key=lambda s: s[1]):
            kind, t0, t1 = sg[:3]
            if t < t0:
                break
            if kind == 'put':
                x, y, yaw = sg[3]
            elif kind == 'turn':
                dy = (sg[3] - yaw + 180) % 360 - 180
                if t < t1:
                    return (x, y, yaw + dy * smooth((t - t0) / (t1 - t0)))
                yaw = yaw + dy
            else:
                if t < t1:
                    return sg[3](t)
                x, y, yaw = sg[3](t1)
        return (x, y, yaw)

    def visible(self, t):
        return any(a <= t < b for a, b in self.vis)

    def animate(self, tl):
        floor = self.floor_fn if self.floor_fn else 0.0
        self.fig.animate(tl, pose=self.pose, at=self.at, floor=floor, visible=self.visible)

    def hand(self, t, side='r', ahead=0.07):
        fl = self.floor_fn(t) if self.floor_fn else 0.0
        q = self.pose(t)
        Mr = self.fig.root(q, self.at(t), fl)
        Ms = self.fig.fk(q, Mr)
        return (Ms[f'farm_{side}'] @ np.array([0, 0.0, -self.fig.p['fore'] - ahead, 1.0]))[:3]

    def forearm(self, t, side='l', k=0.5):
        fl = self.floor_fn(t) if self.floor_fn else 0.0
        q = self.pose(t)
        Mr = self.fig.root(q, self.at(t), fl)
        Ms = self.fig.fk(q, Mr)
        return Ms[f'farm_{side}'], (Ms[f'farm_{side}'] @ np.array([0, 0.0, -self.fig.p['fore'] * k, 1.0]))[:3]




class Kit:
    def __init__(self, tl):
        self.tl = tl

    def appear(self, name, t_on, t_off=None, base=None):
        def f(t):
            v = t >= t_on and (t_off is None or t < t_off)
            if base is not None:
                M, bv = base(t)
                return M, v and bv
            return I4, v
        self.tl.custom(name, f)
        return f

    def drawer(self, name, t_open, t_close, off, base=None, out=0.20, shut=0.16, t_appear=0.0):
        off = np.array(off, float)
        opens = t_open if isinstance(t_open, (list, tuple)) else [t_open]
        closes = t_close if isinstance(t_close, (list, tuple)) else [t_close]

        def f(t):
            if t < t_appear:
                return I4, False
            B, bv = base(t) if base is not None else (I4, True)
            k = 0.0
            for to, tc in zip(opens, closes):
                if to <= t < tc:
                    k = eob((t - to) / out, 1.2)
                elif tc <= t < tc + shut + 0.4:
                    k = 1 - smooth((t - tc) / shut)
                    tau = t - tc - shut
                    if tau > 0:
                        k = -0.02 * math.exp(-tau / 0.05) * math.sin(2 * math.pi * tau / 0.12)
            return B @ T(*(off * k)), bv
        self.tl.custom(name, f)
        return f

    def hinge(self, name, hinge, axis, ang_fn, base=None, t_appear=0.0):
        hinge = np.array(hinge, float)

        def f(t):
            if t < t_appear:
                return I4, False
            B, bv = base(t) if base is not None else (I4, True)
            return B @ about(hinge, R(axis, math.radians(ang_fn(t)))), bv
        self.tl.custom(name, f)
        return f


def open_close(t, to, tc, a, out=0.22, shut=0.16, k=1.1):
    if t < to:
        return 0.0
    if t < tc:
        return a * eob((t - to) / out, k)
    u = (t - tc) / shut
    if u < 1:
        return a * (1 - u * u)
    tau = t - tc - shut
    return -math.copysign(1.5, a) * math.exp(-tau / 0.05) * abs(math.sin(math.pi * tau / 0.08)) if tau < 0.3 else 0.0


def rides(base, t_on=0.0, t_off=None):
    return lambda t: (base(t)[0], base(t)[1] and t >= t_on and (t_off is None or t < t_off))


def hop_path(a, b, u, arc):
    u = c01(u)
    return a + (b - a) * smooth(u) + np.array([0, 0, arc * 4 * u * (1 - u)])


def bounce(tau, amp=0.012):
    return amp * math.exp(-tau / 0.06) * abs(math.sin(math.pi * tau / 0.10)) if tau > 0 else 0.0




# ------------------------------------------------------------------------------------------- the wall
def slab_plan():
    """Per-slab fall start time and motion parameters (deterministic)."""
    rng = np.random.default_rng(21)
    out = []
    near = sorted([k for k, s in enumerate(WALL) if not s['hole']], key=lambda k: WALL[k]['d'])
    pop = set(near[:5])
    dmax = max(s['d'] for s in WALL)
    for k, s in enumerate(WALL):
        r1, r2, r3, r4 = rng.random(4)
        if s['hole']:
            t0 = -1.0
        elif k in pop:
            t0 = 0.08
        else:
            t0 = (0.72 + 0.95 * s['d'] if s['d'] < 1.0 else 1.67 + 0.6 * (s['d'] - 1.0) / max(dmax - 1.0, 0.1)) + 0.10 * (r4 - 0.5)
        fast = k in pop
        out.append(dict(t0=t0, v=(1.3 if fast else 0.25) + 0.55 * r1, w0=(3.0 if fast else 0.8) + 1.4 * r2, spin=(r3 - 0.5) * 1.6,
                        piv=np.array([s['c'][0], -0.12, s['zmin']]), c3=np.array([s['c'][0], -0.06, s['c'][1]])))
    return out


def slab_fn(p):
    def f(t):
        if p['t0'] < 0 or t >= 3.6:
            return I4, False
        if t < p['t0']:
            return I4, True
        tau = t - p['t0']
        if tau > 1.4:
            return I4, False
        th = min(1.7, p['w0'] * tau + 2.2 * tau * tau)
        dz = -0.5 * 9.8 * max(tau - 0.10, 0.0) ** 2
        M = T(0, -p['v'] * tau, dz) @ about(p['piv'], R('x', th) @ R('y', p['spin'] * tau))
        c = (M @ np.array([*p['c3'], 1.0]))[:3]
        cp = np.array(camera(t)['pos'])
        if np.linalg.norm(c - cp) < 0.38 or c[2] < -0.6:
            return I4, False
        return M, True
    return f


# ------------------------------------------------------------------------------------------- helpers for the story
def rest_timeline():
    tl = Timeline(rk, FPS)
    hide = lambda t: (I4, False)
    tl.custom('clock', lambda t: (T(t, 0, 0), False))
    for nm in rk.ORDER:
        if nm.startswith(('slab', 'crack', 'deb')) or nm.startswith('mom_'):
            tl.custom(nm, hide)
    for nm in ('pant_led',):
        tl.custom(nm, hide)
    tl.custom('table', lambda t: (T(-0.80, 0, 0), True))
    for k, y in enumerate((1.86, 2.64)):
        tl.custom(f'tleg{k}', lambda t, y=y: (T(-0.80, 0, 0) @ about((1.22, y, 0.728), R('y', math.pi / 2)), True))
    return tl


def timeline():
    if REST:
        return rest_timeline()
    return story_timeline()


ACT = {}


def story_timeline():
    tl = Timeline(rk, FPS)
    kit = Kit(tl)

    def ev(t, name, s=0.5, kind='tick', **kw):
        tl.events.append(dict(t=round(t, 3), name=name, strength=s, kind=kind, **kw))

    def drop(name, t1, h=0.25, s=0.4, kind='tick', parent=None, dt=0.12, bounce_=0.05):
        return tl.drop(name, t1 - dt, t1, h, bounce_, s, kind, parent=parent)

    def fly(name, t1, off, s=0.4, kind='tick', dt=0.16, arc=0.05, parent=None):
        piv = tl.cen[name]
        off = np.array(off, float)
        t0 = t1 - dt

        def f(t):
            if t < t0:
                return I4, False
            u = (t - t0) / dt
            B, bv = parent(t) if parent is not None else (I4, True)
            if u < 1:
                o = (1 - eoc(u)) * off + np.array([0, 0, arc * math.sin(math.pi * u)])
                sc = 0.6 + 0.4 * smooth(u / 0.3)
            else:
                o = np.zeros(3); sc = tl.settle(t - t1, 0.015)
            return B @ T(*o) @ about(piv, S(sc, sc, sc)), bv
        tl.custom(name, f)
        if kind != 'none':
            ev(t1, name, s, kind)
        return f

    def note(t, n, s=0.4):
        ev(t, f'n{t:.2f}', s, 'pluck_step', note=n)

    tl.custom('clock', lambda t: (T(t, 0, 0), False))

    # ================= HOOK (0-3.9): cracks, the pop, the wall falls toward the camera
    plan = slab_plan()
    for k, p in enumerate(plan):
        tl.custom(f'slab{k}', slab_fn(p))
    for g in range(8):
        tg = 0.0 + 0.012 * g
        tl.custom(f'crack{g}', lambda t, tg=tg, g=g: (I4, (tg <= t or g == 0) and t < 0.80))
    rng = np.random.default_rng(3)
    for k in range(12):
        t0 = 0.08 if k < 6 else 0.80 + 0.05 * (k - 6)
        ref = tl.cen[f'deb{k}']
        v = np.array([(ref[0] - HOLE_C[0]) * 2.0 + (rng.random() - 0.5) * 0.6, -0.8 - 1.2 * rng.random(), 0.6 + 0.8 * rng.random()])
        spin = rng.random() * 8

        def deb(t, t0=t0, v=v, ref=ref, spin=spin):
            if t < t0 or t > t0 + 1.0:
                return I4, t < t0 and False
            tau = t - t0
            o = v * tau + np.array([0, 0, -0.5 * 9.8 * tau * tau])
            return T(*o) @ about(ref, R('x', spin * tau) @ R('z', spin * 0.7 * tau)), True
        tl.custom(f'deb{k}', deb)
    ev(0.0, 'crack0', 0.6, 'kw_crack'); ev(0.08, 'crack_pop', 1.0, 'kw_crack')
    ev(0.08, 'pop_deep', 0.8, 'deep')
    for t_ in (0.24, 0.33, 0.45, 0.58):
        ev(t_, f'deb{t_}', 0.35, 'tick')
    ev(0.85, 'break', 0.9, 'kw_crack'); ev(2.70, 'rumble', 0.7, 'rumble', len=1.9)
    falls = sorted([p['t0'] for p in plan if p['t0'] > 0.5])
    last = -1
    for t0 in falls:
        if t0 + 0.42 - last >= 0.16 and t0 < 2.4:
            ev(t0 + 0.42, f'slab{t0:.2f}', 0.45, 'thud'); last = t0 + 0.42
    ev(3.00, 'reveal', 0.6, 'chime')

    # ================= FR (4.15-8.35): above-fridge flap, baskets; the fridge fills
    kit.hinge('ff_flap', (0, TY - 0.020, 2.616), 'x', lambda t: -open_close(t, 4.30, 6.00, 100.0, out=0.22, shut=0.14))
    ev(4.30, 'ffflap_up', 0.5, 'swish'); ev(6.14, 'ffflap_dn', 0.7, 'thud')
    for k, t1 in enumerate((4.62, 4.94, 5.26, 5.58)):
        fly(f'fbask{k}', t1, (0.0, -0.75, 0.10 + 0.05 * k), 0.45, 'thud', dt=0.22, arc=0.10)
        note(t1, k + 2)
    fd = kit.hinge('fr_door', (0.022, TY - 0.020, 0), 'z', lambda t: -open_close(t, 6.35, 8.15, 100.0, out=0.24, shut=0.14))
    ev(6.35, 'fr_open', 0.5, 'swish'); ev(6.40, 'fr_bip', 0.4, 'bip'); ev(8.29, 'fr_shut', 0.8, 'fr_latch')
    FFN = ['ff_greens', 'ff_milk', 'ff_juice', 'ff_yog', 'ff_cheese', 'ff_straw', 'ff_grape', 'ff_citrus']
    for k, nm in enumerate(FFN):
        t1 = 6.70 + 0.16 * k
        fly(nm, t1, (0.10, -0.55, 0.12), 0.35, 'clink' if k % 2 else 'tick', dt=0.16, arc=0.08)
        note(t1, k % 8, 0.3)
    drop('ff_door_b', 7.55, 0.20, 0.4, 'clink', parent=fd)

    # ================= PA (8.6-11.7): the pantry doors open, it fills bottom to top
    pang = lambda t: open_close(t, 8.70, 11.50, 105.0, out=0.24, shut=0.14)
    kit.hinge('pd_l', (0.762, TY - 0.020, 0), 'z', lambda t: -pang(t))
    kit.hinge('pd_r', (1.658, TY - 0.020, 0), 'z', lambda t: pang(t))
    kit.appear('pant_led', 8.70, 11.64)
    ev(8.70, 'pant_open', 0.6, 'swish'); ev(8.75, 'pant_led', 0.4, 'bip'); ev(11.64, 'pant_shut', 0.8, 'thud')
    counts = [3, 4, 3, 5, 4, 3]
    n = 0
    for L, c in enumerate(counts):
        for k in range(c):
            t1 = 9.00 + 0.40 * L + 0.07 * k
            nm = f'pa{L}_{k}'
            fly(nm, t1, (0.0, -0.55, 0.10), 0.35, 'tick' if k else 'thud', dt=0.16, arc=0.06)
            if k == 0:
                note(t1, L + 1, 0.45)
            n += 1

    # ================= AP1 (11.95-14.65): microwave in the bay, flap up, rice cooker, kettle, toaster
    fly('micro', 12.15, (0.0, -0.70, 0.18), 0.8, 'clunk', dt=0.24, arc=0.10)
    kit.hinge('ap_flap', (0, TY - 0.020, 1.978), 'x', lambda t: -open_close(t, 12.50, 14.45, 100.0, out=0.22, shut=0.14))
    ev(12.50, 'apflap_up', 0.5, 'swish'); ev(14.59, 'apflap_dn', 0.7, 'thud')
    fly('ricec', 13.15, (0.0, -0.65, 0.20), 0.5, 'thud', dt=0.20, arc=0.10)
    fly('kettle', 13.40, (0.0, -0.65, 0.20), 0.5, 'clink', dt=0.20, arc=0.10)
    fly('toaster', 13.62, (0.0, -0.65, 0.20), 0.45, 'clack', dt=0.20, arc=0.10)
    note(13.15, 4); note(13.40, 5); note(13.62, 7)
    # ================= AP2 (14.9-17.45): the appliance drawers
    d1 = kit.drawer('ap_dr1', 15.05, 15.95, (0, -0.42, 0), out=0.22, shut=0.16)
    ev(15.05, 'apd1_out', 0.5, 'zip', len=0.2); ev(16.11, 'apd1_in', 0.6, 'thud')
    for k in range(4):
        drop(f'mixb{k}', 15.35 + 0.09 * k, 0.28, 0.4, 'clink', parent=d1)
        note(15.35 + 0.09 * k, 3 + k, 0.35)
    d0 = kit.drawer('ap_dr0', 16.20, 17.30, (0, -0.42, 0), out=0.22, shut=0.16)
    ev(16.20, 'apd0_out', 0.5, 'zip', len=0.2); ev(17.44, 'apd0_in', 0.6, 'thud')
    drop('blender', 16.52, 0.30, 0.5, 'clunk', parent=d0); drop('procs', 16.72, 0.30, 0.5, 'thud', parent=d0)

    # ================= HC (17.7-20.7): hood light, utensil rail, pot and pan, corner shelves
    kit.appear('hood_led', 17.95)
    ev(17.95, 'hood_on', 0.5, 'bip'); ev(17.98, 'hood_hum', 0.3, 'hum', dur=0.5)
    drop('urail', 18.30, 0.20, 0.45, 'tink')
    for k in range(5):
        t1 = 18.55 + 0.12 * k
        fly(f'ut{k}', t1, (-0.30, 0.0, 0.10), 0.35, 'tink', dt=0.16, arc=0.05)
        note(t1, k + 2, 0.35)
    drop('pot', 19.30, 0.30, 0.7, 'clank'); drop('pan', 19.55, 0.25, 0.6, 'clank')
    drop('oil', 19.75, 0.22, 0.4, 'clink'); drop('salt', 19.85, 0.20, 0.35, 'tick'); drop('crock', 19.95, 0.22, 0.45, 'clack')
    for k in range(6):
        t1 = 20.05 + 0.07 * k
        drop(f'cjar{k}', t1, 0.22, 0.35, 'pluck_step', dt=0.12)
        tl.events[-1]['note'] = k + 3
    drop('plant', 20.50, 0.25, 0.4, 'thud')

    # ================= HB (20.95-24.45): pan drawer, lid drawer
    h0 = kit.drawer('hdr0', [21.15, 27.10], [22.35, 27.75], (-0.45, 0, 0), out=0.22, shut=0.16)
    ev(21.15, 'hdr0_out', 0.5, 'zip', len=0.2); ev(22.51, 'hdr0_in', 0.7, 'thud')
    for k, nm in enumerate(('pans', 'pans2', 'pans3')):
        drop(nm, 21.45 + 0.20 * k, 0.32, 0.6, 'clank', parent=h0)
        note(21.45 + 0.20 * k, k + 1)
    h1 = kit.drawer('hdr1', [22.60, 27.18], [24.20, 27.83], (-0.45, 0, 0), out=0.22, shut=0.16)
    ev(22.60, 'hdr1_out', 0.5, 'zip', len=0.2); ev(24.34, 'hdr1_in', 0.7, 'thud')
    for k in range(4):
        drop(f'lid{k}', 22.90 + 0.12 * k, 0.28, 0.45, 'clink', parent=h1)
        note(22.90 + 0.12 * k, 5 + k, 0.35)
    # ================= SP (24.7-28.2): the spice drawer fills; all three pop open together and shut
    h2 = kit.drawer('hdr2', [24.90, 27.26], [26.60, 27.91], (-0.45, 0, 0), out=0.22, shut=0.16)
    ev(24.90, 'hdr2_out', 0.5, 'zip', len=0.2); ev(26.76, 'hdr2_in', 0.7, 'thud')
    n = 0
    for rr in range(3):
        for j in range(6):
            t1 = 25.20 + 0.048 * n
            drop(f'spice{rr}_{j}', t1, 0.22, 0.3, 'tink' if n % 2 else 'none', parent=h2, dt=0.10)
            if n % 2 == 0:
                tl.events[-1]['kind'] = 'pluck_step'; tl.events[-1]['note'] = n // 2
            else:
                pass
            n += 1
    tl.events = [e for e in tl.events if e['kind'] != 'none']
    for k, t_ in enumerate((27.10, 27.18, 27.26)):
        ev(t_, f'pop{k}', 0.45, 'zip', len=0.12)
    ev(27.70, 'trio_in', 0.5, 'ratchet'); ev(28.07, 'trio_thud', 0.6, 'thud')

    # ================= WOW (28.45-32.85): tap, the step drawer slides out, step up, open, take a bowl, down, shut
    STEP_H = 0.112
    sd = kit.drawer('step_dr', 29.32, 32.32, (-0.34, 0, 0), out=0.30, shut=0.18)
    ev(29.28, 'tap', 0.6, 'click'); ev(29.36, 'step_boing', 0.7, 'boing'); ev(29.62, 'step_out', 0.5, 'zip', len=0.25)
    ev(30.42, 'step_on', 0.45, 'thud'); ev(30.42, 'step_note', 0.5, 'pluck', note=76)
    udn = lambda t: open_close(t, 30.50, 31.52, 100.0, out=0.28, shut=0.16)
    kit.hinge('ud_n', (3.23, 2.798, 0), 'z', lambda t: -udn(t))
    ev(30.45, 'touch', 0.5, 'click'); ev(30.52, 'door_open', 0.5, 'swish'); ev(31.68, 'door_shut', 0.6, 'thud')
    ev(31.12, 'bowl_take', 0.5, 'clink'); ev(31.12, 'bowl_note', 0.5, 'pluck', note=81)
    ev(32.10, 'step_off', 0.4, 'thud'); ev(32.28, 'tap2', 0.5, 'click'); ev(32.50, 'step_in', 0.7, 'thud')
    ev(32.52, 'step_bwomp', 0.5, 'bwomp')
    mom = Actor(MOM, (2.55, 3.45, 180.0))
    KP = KW_POSES
    hold_arms = {k_: v for k_, v in KP['kw_hold'].items() if k_.startswith(('sh_', 'elbow_'))}
    carry_arms = {k_: v for k_, v in KP['kw_carry'].items() if k_.startswith(('sh_', 'elbow_'))}
    mom.walk([(2.55, 3.45), (2.52, 2.80), (2.50, 2.20)], 28.40, 29.10, end_yaw=90)
    mom.to(29.14, 29.26, KP['kw_tap']).to(29.32, 29.46, 'stand')
    mom.walk([(2.50, 2.20), (2.80, 2.20)], 30.04, 30.42, face=90, ramp=0.15)
    mom.to(30.44, 30.52, KP['kw_touch']).to(30.56, 30.66, 'stand')
    mom.to(30.78, 31.08, KP['kw_reach']).to(31.15, 31.40, KP['kw_hold'])
    mom.walk([(2.80, 2.20), (2.50, 2.20)], 31.72, 32.12, face=90, ramp=0.15, gait=walk_with(hold_arms))
    mom.to(32.16, 32.28, dict(KP['kw_tap'], **hold_arms)).to(32.34, 32.46, KP['kw_hold'])
    mom.turn(32.50, 32.80, 200)
    mom.floor_fn = lambda t: STEP_H * (smooth((t - 30.12) / 0.24) - smooth((t - 31.80) / 0.26))
    # the table scene
    mom.put(40.0, (0.62, 3.45, 180.0))
    mom.to(44.40, 44.45, KP['kw_carry'])
    mom.walk([(0.62, 3.45), (0.70, 2.98)], 44.50, 45.25, end_yaw=180, gait=walk_with(carry_arms))
    mom.to(45.35, 45.70, KP['kw_place']).to(45.85, 46.15, 'stand')
    mom.turn(46.60, 46.90, 0)
    mom.walk([(0.70, 2.98), (0.64, 3.45)], 46.90, 47.70)
    mom.show(28.45, 32.85).show(44.45, 47.75)
    mom.animate(tl)
    ACT['mom'] = mom
    BREF = np.array([3.37, 2.58, 2.008])

    def wow_bowl(t):
        if t >= 32.85:
            return I4, False
        if t < 31.10:
            return I4, True
        h = mom.hand(t, 'l', 0.0)
        return T(*(h + np.array([0, 0, -0.045]) - BREF)), True
    tl.custom('wow_bowl', wow_bowl)

    # ================= BT (33.1-35.9): the narrow bottle pull-out
    bpf = kit.drawer('bot_po', 33.25, 35.65, (-0.45, 0, 0), out=0.24, shut=0.16)
    ev(33.25, 'bot_out', 0.5, 'zip', len=0.2); ev(35.79, 'bot_in', 0.7, 'thud')
    for k in range(12):
        t1 = 33.55 + 0.11 * k
        drop(f'bpb{k}', t1, 0.25, 0.35, 'clink' if k % 2 else 'tink', parent=bpf)
        if k % 2 == 0:
            note(t1, k // 2 + 1, 0.35)

    # ================= RK (36.15-38.75): the rack pull-out beside the sink
    rpf = kit.drawer('rack_po', 36.30, 38.50, (-0.45, 0, 0), out=0.24, shut=0.16)
    ev(36.30, 'rack_out', 0.5, 'zip', len=0.2); ev(38.64, 'rack_in', 0.7, 'thud')
    for k in range(8):
        t1 = 36.60 + 0.12 * k
        drop(f'plate{k}', t1, 0.28, 0.4, 'clink', parent=rpf, dt=0.12)
        if k % 2 == 0:
            note(t1, k // 2 + 2, 0.3)
    for k in range(4):
        drop(f'cup{k}', 37.62 + 0.12 * k, 0.25, 0.4, 'clink', parent=rpf)

    # ================= WN (39.0-42.7): the wine cubbies fill
    for k in range(12):
        t1 = 39.30 + 0.13 * k
        fly(f'wine{k}', t1, (0.0, -0.45, 0.0), 0.4, 'clink', dt=0.18, arc=0.02)
        note(t1, k, 0.45)
    ev(40.95, 'wine_done', 0.5, 'chime2')
    drop('glass0', 41.15, 0.25, 0.4, 'clink'); drop('glass1', 41.35, 0.25, 0.4, 'clink')

    # ================= TB (42.95-47.75): the hidden table, legs, chairs, the fruit bowl
    def table(t):
        u = c01((t - 43.20) / 0.55)
        return T(-0.80 * eob(u, 0.6) if u < 1 else -0.80, 0, 0), True
    tl.custom('table', table)
    ev(43.75, 'table_out', 0.5, 'scrape', len=0.55); ev(43.78, 'table_stop', 0.6, 'clunk')
    for k, y in enumerate((1.86, 2.64)):
        def leg(t, y=y):
            a = (math.pi / 2) * eob(c01((t - 43.85) / 0.22), 0.6)
            return table(t)[0] @ about((1.22, y, 0.728), R('y', a)), t >= 43.20
        tl.custom(f'tleg{k}', leg)
    ev(44.07, 'legs', 0.6, 'ratchet')
    fly('chair0', 44.35, (0.0, -0.6, 0.35), 0.7, 'thud', dt=0.24, arc=0.12)
    fly('chair1', 44.60, (0.0, -0.6, 0.35), 0.7, 'thud', dt=0.24, arc=0.12)
    note(44.35, 3); note(44.60, 5)
    FREF = np.array([0.70, 2.48, 0.765])

    def fbowl(t):
        if t < 44.45:
            return I4, False
        if t < 45.70:
            h = 0.5 * (mom.hand(t, 'l', 0.0) + mom.hand(t, 'r', 0.0))
            return T(*(h + np.array([0, 0, -0.05]) - FREF)), True
        return I4, True
    tl.custom('fbowl', fbowl)
    ev(45.70, 'fbowl', 0.5, 'clink')
    for k in range(5):
        drop(f'fruit{k}', 45.95 + 0.10 * k, 0.30, 0.4, 'pip')
        note(45.95 + 0.10 * k, 5 + k, 0.4)
    ev(47.10, 'tb_chime', 0.5, 'chime2')
    return tl


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(out, exist_ok=True)
    build()
    rk.write_scene(os.path.join(out, 'scene.bin'))
    json.dump(music_cfg(), open(os.path.join(out, 'music.json'), 'w'))
    dur = (len(os.environ['ROOM_ST'].split(',')) if os.environ.get('ROOM_ST') else len(HOLDS_T)) if REST else DUR
    timeline().export(dur, camera, lights, out)
