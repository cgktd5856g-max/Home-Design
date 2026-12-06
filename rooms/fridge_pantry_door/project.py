"""The Fridge Is the Pantry Door: a 2.4 x 3.4 m white galley kitchen whose dusty-blue fridge column swings 90 degrees
on a steel post onto a lit 2.4 x 1.6 m walk-in pantry. A parent hides the cookie jar behind it; the kid finds it.
No on-screen text. Long cut only (45.0 s).

    ROOM_REST=1 python3 ../../pipeline/run.py project.py <workdir> probe 0.5,1.5,...   # finished room, stations
    ROOM_ST=S1,S11 ROOM_REST=1 ...                                                     # chosen stations (start poses)
    python3 ../../pipeline/run.py project.py <workdir> preview --size 216x384            # code-renderer preview
    /root/bpyenv/bin/python ../../pipeline/blender_render.py project.py <outdir> --size 720x1280 ...

Units: metres. x = east, y = north, z = up. Kitchen x 0..2.40, y 0..3.40; partition y 3.40..3.48; pantry y 3.48..5.10.
West run (x 0..0.60): pan drawers, hob, spice pull-out, baking drawer, cutter drawers, white oven tower.
East run (x 1.80..2.40): dishwasher, bowls drawer, sink + pull-out under the window, drawers, breakfast garage.
The fridge column fills the partition opening (x 0.805..1.505) and pivots on a steel post at (0.765, 3.515).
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
W, D, H = 2.40, 3.40, 2.60          # kitchen
PY0, PY1 = 3.48, 5.10               # pantry y span
FPS = 25
DUR = 45.0
CAPTIONS = []

FXW, FXE = 0.60, 1.80               # west / east front planes
WZ = 0.92                           # worktop top
POST = (0.765, 3.515)
COL = (0.805, 1.505, 3.40, 4.02, 0.016, 2.316)   # fridge column x0, x1, y0, y1, z0, z1
FY = 3.38                           # column front face (fronts 2 cm proud)
I4 = np.eye(4)


# ------------------------------------------------------------------------------------------- materials
def materials():
    mat('screed', tex=3, col=srgb(172, 172, 170), p=(0.10,))
    mat('floor', tex=1, col=srgb(228, 214, 192), col2=srgb(216, 200, 176), rough=0.4, f0=0.04, glossy=True, p=(0.20, 1.8))
    mat('wall', tex=3, col=srgb(242, 241, 238), p=(0.012,))
    mat('ceiling', col=srgb(246, 246, 244))
    mat('studio', col=srgb(236, 236, 236), emis=(0.55, 0.55, 0.56))
    mat('white_cab', col=srgb(240, 240, 238), rough=0.42)
    mat('white_in', col=srgb(234, 234, 231))
    mat('plinth', col=srgb(210, 209, 206))
    wood_mats('oak', srgb(216, 186, 148), seed=3.0)
    wood_mats('oakl', srgb(226, 202, 168), seed=6.0)
    wood_mats('birch', srgb(238, 232, 220), seed=9.0)
    mat('worktop', tex=15, col=srgb(226, 226, 224), col2=srgb(190, 190, 190), rough=0.18, f0=0.045, glossy=True, p=(600.0, 0.82))
    mat('steel', tex=14, col=srgb(208, 209, 212), rough=0.26, metal=1, p=(1,))
    mat('basin', col=srgb(190, 192, 196), rough=0.28, f0=0.07, glossy=True)
    mat('hob', col=srgb(22, 22, 24), rough=0.06, f0=0.05, glossy=True)
    mat('hob_ring', col=srgb(90, 90, 94))
    mat('ovenglass', col=srgb(70, 72, 76), rough=0.08, f0=0.05, glossy=True)
    mat('enamel', col=srgb(196, 198, 202), rough=0.3)
    mat('grille', col=srgb(212, 214, 217), rough=0.4)
    mat('vent', col=srgb(160, 162, 166))
    mat('steel_pale', col=srgb(206, 208, 211), rough=0.3, f0=0.06, glossy=True)
    mat('seal', col=srgb(150, 150, 152))
    mat('winframe', col=srgb(238, 238, 236), rough=0.4)
    mat('sill', col=srgb(242, 242, 240), rough=0.2, f0=0.04, glossy=True)
    mat('backdrop', tex=9, emis=(1.40, 1.42, 1.48), p=(1.0, 1.0))
    mat('backdrop_dusk', tex=9, emis=(1.05, 1.10, 1.28), p=(1.0, 1.0))
    mat('snow', col=srgb(244, 246, 250), emis=(1.20, 1.23, 1.30))
    mat('snow_sill', col=srgb(248, 249, 252), rough=0.8)
    mat('hall_floor', col=srgb(234, 230, 222))
    mat('led_off', col=srgb(232, 231, 228))
    mat('led', col=(0, 0, 0), emis=(7.0, 6.8, 6.3))
    mat('seam', col=(0, 0, 0), emis=(30.0, 29.0, 27.0))
    mat('panel_on', col=(0, 0, 0), emis=(6.0, 5.85, 5.5))
    mat('fridge_in', col=srgb(244, 246, 248), rough=0.3, emis=(0.25, 0.26, 0.28))
    mat('glass_sh', col=srgb(228, 236, 238), rough=0.1, f0=0.05, glossy=True)
    mat('fr_blue', col=srgb(136, 160, 186), rough=0.32, f0=0.04, glossy=True)
    mat('cran_glaze', col=srgb(176, 62, 66), rough=0.16, f0=0.05, glossy=True)
    mat('cookie', tex=3, col=srgb(230, 196, 130), p=(0.18,))
    mat('dough', tex=3, col=srgb(240, 226, 196), p=(0.10,))
    mat('jar', col=srgb(232, 234, 232), rough=0.1, f0=0.05, glossy=True)
    mat('lid_wood', tex=2, col=srgb(214, 182, 140), p=(2, 4.0))
    for nm, c in (('j_lentil', (204, 116, 80)), ('j_pasta', (232, 200, 112)), ('j_rice', (242, 240, 234)),
                  ('j_oat', (226, 212, 180)), ('j_tea', (110, 140, 96)), ('j_pea', (150, 180, 96)),
                  ('j_pist', (164, 186, 120)), ('j_pink', (226, 150, 170)), ('j_gold', (226, 186, 90)),
                  ('j_pearl', (150, 180, 220)), ('j_bean', (150, 104, 80))):
        mat(nm, tex=3, col=srgb(*c), p=(0.25,))
    for nm, c in (('c_mustard', (222, 176, 80)), ('c_sage', (150, 176, 140)), ('c_blush', (232, 182, 178)),
                  ('c_pist', (180, 200, 140)), ('c_butter', (240, 222, 150)), ('c_white', (244, 243, 240)),
                  ('c_grey', (210, 212, 214)), ('c_pink', (232, 176, 186)), ('c_lemon', (240, 226, 140)),
                  ('c_sky', (160, 196, 230)), ('c_bsage', (160, 184, 160)), ('c_bgrey', (180, 184, 188))):
        mat(nm, col=srgb(*c), rough=0.25, f0=0.045, glossy=True)
    for nm, c in (('sp_yellow', (240, 210, 90)), ('sp_pink', (232, 150, 160)), ('sp_green', (140, 190, 120)),
                  ('sp_blue', (130, 170, 220))):
        mat(nm, tex=3, col=srgb(*c), rough=0.9, p=(0.3,))
    mat('apron_p', tex=3, col=srgb(180, 200, 140), rough=0.9, p=(0.06,))
    mat('apron_k', tex=3, col=srgb(236, 190, 196), rough=0.9, p=(0.06,))
    mat('strawb', col=srgb(220, 70, 70), rough=0.3, f0=0.04, glossy=True)
    mat('grape', col=srgb(156, 196, 104), rough=0.3, f0=0.04, glossy=True)
    mat('milk', col=srgb(246, 246, 244), rough=0.2, f0=0.04, glossy=True)
    mat('cheese', col=srgb(240, 212, 120), rough=0.5)
    mat('greens', tex=3, col=srgb(96, 156, 84), p=(0.3,))
    mat('clem', col=srgb(236, 150, 60), rough=0.4)
    mat('egg', col=srgb(244, 240, 232), rough=0.5)
    mat('punnet', col=srgb(244, 244, 242), rough=0.6)
    mat('fig_fr_grey', col=srgb(146, 144, 142), rough=0.6, f0=0.04)
    mat('fig_fr_berry', col=srgb(146, 178, 138), rough=0.6, f0=0.04)
    mat('hidden', col=srgb(128, 128, 128))


# ------------------------------------------------------------------------------------------- helpers
def disc(inst, c, r, z0, z1, m, n=28):
    add(inst, lathe(rprof(r, z0, z1, min(0.004, (z1 - z0) * 0.45), 3), n, c), m)


def jar(inst, x, y, z, r, h, fill, lid='lid_wood'):
    add(inst, lathe(rprof(r, z, z + h, 0.008, 3), 22, (x, y)), fill)
    add(inst, lathe(rprof(r * 1.03, z + h, z + h + 0.022, 0.006, 3), 22, (x, y)), lid)


def mug(inst, x, y, z, m, r=0.040, h=0.090, yaw=0.0):
    prof = [(0, z), (r - 0.004, z), (r, z + 0.006), (r, z + h), (r - 0.005, z + h), (r - 0.005, z + 0.012), (0, z + 0.012)]
    add(inst, lathe(prof, 22, (x, y)), m)
    a = math.radians(yaw)
    ux, uy = math.cos(a), math.sin(a)
    pts = [(x + ux * (r - 0.002), y + uy * (r - 0.002), z + h * 0.78), (x + ux * (r + 0.026), y + uy * (r + 0.026), z + h * 0.70),
           (x + ux * (r + 0.026), y + uy * (r + 0.026), z + h * 0.32), (x + ux * (r - 0.002), y + uy * (r - 0.002), z + h * 0.25)]
    add(inst, tube(pts, 0.007, 8), m)


def bowl(inst, x, y, z, r, h, m):
    prof = [(0, z), (r * 0.55, z), (r * 0.88, z + h * 0.35), (r, z + h), (r - 0.006, z + h), (r * 0.84, z + h * 0.38),
            (r * 0.5, z + 0.008), (0, z + 0.008)]
    add(inst, lathe(prof, 28, (x, y)), m)


def star_prism(cx, cy, z0, h, ro, ri, n=5, rot=0.0):
    """A star-shaped slab (cookies, the jar knob)."""
    pts = []
    for k in range(2 * n):
        a = rot + math.pi / 2 + math.pi * k / n
        r = ro if k % 2 == 0 else ri
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    P, N = [], []
    c0, c1 = np.array([cx, cy, z0]), np.array([cx, cy, z0 + h])
    m = len(pts)
    for k in range(m):
        a, b = pts[k], pts[(k + 1) % m]
        A0, B0 = np.array([*a, z0]), np.array([*b, z0])
        A1, B1 = np.array([*a, z0 + h]), np.array([*b, z0 + h])
        P += [[c1, A1, B1], [c0, B0, A0]]
        N += [[(0, 0, 1)] * 3, [(0, 0, -1)] * 3]
        e = B0 - A0
        nn = np.array([e[1], -e[0], 0.0]); nn /= np.linalg.norm(nn) + 1e-12
        P += [[A0, B0, B1], [A0, B1, A1]]
        N += [[nn] * 3, [nn] * 3]
    return np.array(P), np.array(N, float)


def outline_ring(inst, pts, z, m, r=0.004):
    """A thin closed steel outline (cookie cutters)."""
    pts = [(*p, z) for p in pts] + [(*pts[0], z)]
    add(inst, tube(pts, r, 6, caps=False), m)


def cutter_shape(kind, cx, cy, s=0.035):
    out = []
    if kind == 'circle':
        out = [(cx + s * math.cos(a), cy + s * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 20, endpoint=False)]
    elif kind == 'star':
        for k in range(10):
            a = math.pi / 2 + math.pi * k / 5
            r = s if k % 2 == 0 else s * 0.45
            out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    elif kind == 'heart':
        for a in np.linspace(0, 2 * math.pi, 24, endpoint=False):
            x = 16 * math.sin(a) ** 3
            y = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
            out.append((cx + s * x / 17, cy + s * y / 17))
    elif kind == 'tree':
        out = [(cx, cy + s), (cx + 0.5 * s, cy + 0.2 * s), (cx + 0.25 * s, cy + 0.2 * s), (cx + 0.7 * s, cy - 0.5 * s),
               (cx + 0.12 * s, cy - 0.5 * s), (cx + 0.12 * s, cy - s), (cx - 0.12 * s, cy - s), (cx - 0.12 * s, cy - 0.5 * s),
               (cx - 0.7 * s, cy - 0.5 * s), (cx - 0.25 * s, cy + 0.2 * s), (cx - 0.5 * s, cy + 0.2 * s)]
    elif kind == 'moon':
        o = [(cx + s * math.cos(a), cy + s * math.sin(a)) for a in np.linspace(-1.9, 1.9, 12)]
        i = [(cx + 0.45 * s + 0.8 * s * math.cos(a), cy + 0.8 * s * math.sin(a)) for a in np.linspace(1.75, -1.75, 10)]
        out = o + i
    else:   # snowflake: a six-point star
        for k in range(12):
            a = math.pi / 2 + math.pi * k / 6
            r = s if k % 2 == 0 else s * 0.55
            out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return out


def carcass(inst, x0, x1, y0, y1, z0, z1, open_face, m='white_in', t=0.018):
    """Five panels around an open face ('+x', '-x', '-y', '+z'): sides butt between top and bottom, no overlaps."""
    g = 0.0005
    panels = []
    if open_face in ('+x', '-x'):
        bx0, bx1 = (x0, x0 + t) if open_face == '+x' else (x1 - t, x1)
        panels += [box(bx0, y0, z0, bx1, y1, z1)]                                  # back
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


def oak(x0, x1, y0, y1, z0, z1, name='oak'):
    ax = int(np.argmax((x1 - x0, y1 - y0, z1 - z0)))
    return f'{name}_{"xyz"[ax]}'


def front(inst, x0, x1, y0, y1, z0, z1, m=None, pull=True, side='w'):
    """A drawer / door front on a west-run (side 'w', face +x) or east-run (side 'e', face -x) unit,
    with a slim brushed-steel edge pull along its top."""
    m = m or oak(x0, x1, y0, y1, z0, z1)
    add(inst, box(x0, y0 + 0.002, z0 + 0.002, x1, y1 - 0.002, z1 - 0.002), m)
    if pull:
        if side == 'w':
            add(inst, box(x1, y0 + 0.05, z1 - 0.020, x1 + 0.007, y1 - 0.05, z1 - 0.008), 'steel')
        else:
            add(inst, box(x0 - 0.007, y0 + 0.05, z1 - 0.020, x0, y1 - 0.05, z1 - 0.008), 'steel')


def cloth_panel(inst, x0, x1, y, z0, z1, m, sag=0.012, nu=10, nv=12, flare=0.03):
    """A hanging apron: a softly rippled panel in the x-z plane at y, a little wider at the hem."""
    V = np.zeros((nu, nv, 3))
    for i in range(nu):
        u = i / (nu - 1)
        for j in range(nv):
            v = j / (nv - 1)                                 # 0 top .. 1 hem
            half = (x1 - x0) / 2 + flare * v
            xc = (x0 + x1) / 2
            V[i, j] = (xc + (u - 0.5) * 2 * half, y - sag * math.sin(math.pi * u) - 0.006 * math.sin(6 * math.pi * u) * v,
                       z1 - (z1 - z0) * v)
    P, N = grid_tris(V)
    P2 = np.concatenate([P, P[:, ::-1]]); N2 = np.concatenate([N, -N[:, ::-1]])
    add(inst, (P2, N2), m)


# ------------------------------------------------------------------------------------------- shell
def build_shell():
    r = 'room'
    add(r, box(-0.12, -0.12, -0.25, W + 0.12, PY1 + 0.12, -0.012), 'screed')
    # west / east walls (east wall has the window y 1.00-2.20, z 1.06-2.20)
    add(r, box(-0.12, -0.12, -0.012, 0, PY1 + 0.12, H), 'wall')
    for b in (box(W, -0.12, -0.012, W + 0.12, 1.00, H), box(W, 2.20, -0.012, W + 0.12, PY1 + 0.12, H),
              box(W, 1.00, -0.012, W + 0.12, 2.20, 1.06), box(W, 1.00, 2.20, W + 0.12, 2.20, H)):
        add(r, b, 'wall')
    # window: reveal, frame, sill
    for b in (box(W + 0.004, 1.00, 1.06, W + 0.12, 1.006, 2.20), box(W + 0.004, 2.194, 1.06, W + 0.12, 2.20, 2.20),
              box(W + 0.004, 1.006, 2.194, W + 0.12, 2.194, 2.20)):
        add(r, b, 'sill')
    fx0, fx1 = W + 0.08, W + 0.11
    for b in (box(fx0, 1.00, 1.06, fx1, 1.045, 2.20), box(fx0, 2.155, 1.06, fx1, 2.20, 2.20), box(fx0, 1.045, 2.155, fx1, 2.155, 2.20),
              box(fx0, 1.045, 1.06, fx1, 2.155, 1.105), box(fx0, 1.58, 1.105, fx1, 1.62, 2.155)):
        add(r, b, 'winframe')
    add(r, box(W + 0.004, 0.97, 1.04, W + 0.12, 2.23, 1.06), 'sill')
    add('snow_sill', rbox((W + 0.30, 1.60, 1.035), (0.26, 1.40, 0.05), 0.02, 3), 'snow_sill')
    add('snow', box(W + 0.5, -4.0, -0.42, 4.6, 8.0, -0.36), 'snow')
    add('bd_day', box(4.70, -7.0, -3.0, 4.75, 10.0, 7.0), 'backdrop')
    add('bd_dusk', box(4.68, -7.0, -3.0, 4.73, 10.0, 7.0), 'backdrop_dusk')
    # south wall with the doorway x 0.82-1.58 (z 0-2.10) and the hallway
    DX0, DX1 = 0.82, 1.58
    for b in (box(0.0, -0.12, -0.012, DX0, 0, H), box(DX1, -0.12, -0.012, W, 0, H), box(DX0, -0.12, 2.10, DX1, 0, H)):
        add(r, b, 'wall')
    for b in (box(DX0 - 0.02, 0.0005, 0, DX0, 0.014, 2.12), box(DX1, 0.0005, 0, DX1 + 0.02, 0.014, 2.12),
              box(DX0 - 0.02, 0.0005, 2.10, DX1 + 0.02, 0.014, 2.12)):
        add(r, b, 'white_cab')
    add(r, box(0.18, -1.60, -0.012, 0.30, -0.12, H), 'wall'); add(r, box(2.20, -1.60, -0.012, 2.32, -0.12, H), 'wall')
    add(r, box(0.18, -1.72, -0.012, 2.32, -1.60, H), 'wall')
    add(r, box(0.30, -1.60, -0.012, 2.20, -0.12, 0.0), 'hall_floor')
    # partition y 3.40-3.48: west part, east part (stepped bevel), lintel
    add(r, box(0, 3.40, 0, 0.80, 3.48, H), 'wall')
    add(r, box(0.80, 3.40, 2.33, 1.51, 3.48, H), 'wall')
    add(r, box(1.510, 3.40, 0, W, 3.44, H), 'wall')
    add(r, box(1.525, 3.4405, 0, W, 3.48, H), 'wall')
    # brush seals: east jamb, west jamb end, lintel underside (5 mm)
    add(r, box(1.5055, 3.402, 0.02, 1.5098, 3.42, 2.31), 'seal')
    add(r, box(0.8002, 3.402, 0.02, 0.8045, 3.42, 2.31), 'seal')
    add(r, box(0.81, 3.402, 2.318, 1.50, 3.42, 2.3298), 'seal')
    # pantry walls (north)
    add(r, box(0.0, PY1, -0.012, W, PY1 + 0.12, H), 'wall')
    # baseboards on free kitchen walls: none needed (runs cover them)
    # ceilings (hidden in the overhead stations)
    add('ceil_k', box(-0.12, -1.72, H, W + 0.12, 3.44, H + 0.10), 'ceiling')
    add('ceil_p', box(-0.12, 3.44, H, W + 0.12, PY1 + 0.12, H + 0.10), 'ceiling')
    add('ceil_k', box(1.16, 0.40, H - 0.006, 1.24, 3.10, H), 'led_off')
    add('ceil_led', box(1.162, 0.402, H - 0.0075, 1.238, 3.098, H - 0.0062), 'led')
    add('ceil_p', box(1.00, 3.90, H - 0.008, 1.80, 4.60, H), 'led_off')
    add('panel_on', box(1.002, 3.902, H - 0.0095, 1.798, 4.598, H - 0.0082), 'panel_on')
    # white studio box around the house (overhead frames never see a void)
    S0 = 'studio'
    add(S0, box(-2.5, -3.0, -0.30, 5.0, 8.0, -0.26), 'studio')
    for b in (box(-2.6, -3.0, -0.30, -2.5, 8.0, 6.0), box(5.0, -3.0, -0.30, 5.1, 8.0, 6.0),
              box(-2.6, -3.1, -0.30, 5.1, -3.0, 6.0), box(-2.6, 8.0, -0.30, 5.1, 8.1, 6.0)):
        add(S0, b, 'studio')
    # pale exterior skin on the outer wall faces (camera-only, like the studio box)
    for b in (box(-0.13, -1.72, -0.30, -0.1205, PY1 + 0.13, H - 0.001), box(W + 0.1205, -1.72, -0.30, W + 0.13, 1.0, H - 0.001),
              box(W + 0.1205, 2.20, -0.30, W + 0.13, PY1 + 0.13, H - 0.001), box(-0.13, PY1 + 0.1205, -0.30, W + 0.13, PY1 + 0.13, H - 0.001),
              box(W + 0.1205, 1.0, -0.30, W + 0.13, 2.20, 1.06), box(W + 0.1205, 1.0, 2.20, W + 0.13, 2.20, H - 0.001)):
        add(S0, b, 'studio')
    # floors: 12 kitchen strips along y (land centre-out), the pantry floor (appears unseen)
    for k in range(12):
        add(f'fl{k}', box(0.2 * k + 0.0005, -0.12, -0.012, 0.2 * k + 0.1995, 3.40, 0.0), 'floor')
    add('floor_p', box(0.0, 3.40, -0.012, W, PY1, 0.0), 'floor')
    # a far, tiny, never-visible piece whose transform carries the time (lights() reads it)
    add('clock', box(-2.0, -2.9, 5.0, -1.99, -2.89, 5.01), 'hidden')


# ------------------------------------------------------------------------------------------- west run
def wbase(inst, y0, y1, fronts):
    """West base unit: plinth (recessed), carcass, oak fronts."""
    add(inst, box(0.02, y0 + 0.002, 0, 0.56, y1 - 0.002, 0.10), 'plinth')
    carcass(inst, 0.0, 0.58, y0 + 0.002, y1 - 0.002, 0.10, 0.88, '+x')
    for z0, z1 in fronts:
        front(inst + '_f', 0.58, FXW, y0, y1, z0, z1, side='w')


def build_west(rng):
    # W1 pan drawers, W2 hob unit, W5 drawers (W5 top drawer is the cutter drawer)
    wbase('w1', 0.0, 0.60, [(0.10, 0.36), (0.36, 0.62), (0.62, 0.88)])
    wbase('w2', 0.60, 1.20, [(0.10, 0.50), (0.50, 0.88)])
    wbase('w5', 2.10, 2.70, [(0.10, 0.38), (0.38, 0.64)])
    # cutter drawer (W5 top): front + tray box, six cutters drop in
    cd = 'cut_dr'
    front(cd, 0.58, FXW, 2.10, 2.70, 0.64, 0.88, side='w')
    add(cd, box(0.06, 2.14, 0.66, 0.58, 2.66, 0.672), 'white_in')
    for b in (box(0.06, 2.14, 0.672, 0.072, 2.66, 0.82), box(0.072, 2.14, 0.672, 0.58, 2.152, 0.82), box(0.072, 2.648, 0.672, 0.58, 2.66, 0.82)):
        add(cd, b, 'white_in')
    for k, kind in enumerate(('star', 'heart', 'tree', 'moon', 'circle', 'snow')):
        x, y = 0.20 + 0.20 * (k // 3), 2.25 + 0.15 * (k % 3)
        outline_ring(f'cutter{k}', cutter_shape(kind, x, y), 0.69, 'steel', 0.0045)
        outline_ring(f'cutter{k}', cutter_shape(kind, x, y), 0.70, 'steel', 0.0045)
    # W3 spice pull-out (y 1.20-1.50): carcass + the pull-out (front, back plate, two tiers, rails), 12 spice jars
    add('w3', box(0.02, 1.202, 0, 0.56, 1.498, 0.10), 'plinth')
    carcass('w3', 0.0, 0.58, 1.202, 1.498, 0.10, 0.88, '+x')
    sp = 'spice_po'
    front(sp, 0.58, FXW, 1.20, 1.50, 0.10, 0.88, side='w')
    add(sp, box(0.06, 1.24, 0.12, 0.075, 1.46, 0.86), 'white_in')
    for z in (0.30, 0.58):
        add(sp, box(0.075, 1.24, z - 0.015, 0.575, 1.46, z), 'white_in')
        for yy in (1.24, 1.448):
            add(sp, box(0.075, yy, z + 0.05, 0.575, yy + 0.012, z + 0.062), 'steel')
    lids = ['c_pink', 'c_butter', 'c_pist', 'c_sky', 'c_mustard', 'c_blush']
    for k, z in enumerate((0.30, 0.58)):
        for j in range(6):
            x = 0.13 + 0.08 * j
            add(f'spice{k}{j}', lathe(rprof(0.026, z, z + 0.095, 0.006, 2), 16, (x, 1.35)), 'jar')
            add(f'spice{k}{j}', lathe(rprof(0.028, z + 0.095, z + 0.12, 0.006, 2), 16, (x, 1.35)), lids[(j + 3 * k) % 6])
    # W4 baking drawer (y 1.50-2.10): a deep drawer of pastel bakeware
    add('w4', box(0.02, 1.502, 0, 0.56, 2.098, 0.10), 'plinth')
    carcass('w4', 0.0, 0.58, 1.502, 2.098, 0.10, 0.88, '+x')
    bk = 'bake_dr'
    front(bk, 0.58, FXW, 1.50, 2.10, 0.10, 0.88, side='w')
    add(bk, box(0.06, 1.54, 0.13, 0.58, 2.06, 0.142), 'white_in')
    for b in (box(0.06, 1.54, 0.142, 0.072, 2.06, 0.60), box(0.072, 1.54, 0.142, 0.58, 1.552, 0.60), box(0.072, 2.048, 0.142, 0.58, 2.06, 0.60)):
        add(bk, b, 'white_in')
    for k, (x, y, r, m) in enumerate(((0.20, 1.68, 0.11, 'c_pink'), (0.20, 1.92, 0.10, 'c_sky'), (0.44, 1.68, 0.095, 'c_lemon'),
                                       (0.44, 1.92, 0.10, 'c_sage'))):
        for n in range(3):
            add('bakeware', lathe([(0, 0.142 + 0.055 * n), (r, 0.142 + 0.055 * n), (r, 0.192 + 0.055 * n), (r - 0.006, 0.192 + 0.055 * n),
                                   (r - 0.006, 0.150 + 0.055 * n), (0, 0.150 + 0.055 * n)], 28, (x, y)), m)
    # stand mixer (lands on the W4 worktop): white body, steel bowl
    mx, my = 0.30, 1.80
    add('mixer', rbox((mx - 0.06, my, WZ + 0.02), (0.30, 0.18, 0.04), 0.015, 3), 'c_white')
    add('mixer', rbox((mx - 0.16, my, WZ + 0.18), (0.10, 0.12, 0.32), 0.04, 3), 'c_white')
    add('mixer', rbox((mx - 0.04, my, WZ + 0.33), (0.30, 0.13, 0.11), 0.05, 3), 'c_white')
    add('mixer', tube([(mx + 0.04, my, WZ + 0.28), (mx + 0.04, my, WZ + 0.20)], 0.008, 8), 'steel')
    add('mixer_bowl', lathe([(0, WZ + 0.04), (0.06, WZ + 0.04), (0.10, WZ + 0.10), (0.105, WZ + 0.19), (0.099, WZ + 0.19),
                             (0.094, WZ + 0.10), (0.056, WZ + 0.048), (0, WZ + 0.048)], 28, (mx + 0.04, my)), 'steel')
    # rolling pin (rolls to a stop on the W5 worktop)
    add('rpin', tube([(0.17, 2.02, WZ + 0.026), (0.17, 2.34, WZ + 0.026)], 0.026, 16), 'oakl_y')
    for y0_, y1_ in ((1.96, 2.02), (2.34, 2.40)):
        add('rpin', tube([(0.17, y0_, WZ + 0.026), (0.17, y1_, WZ + 0.026)], 0.012, 10), 'oakl_y')
    # worktop W1-W5 (y 0-2.70), hob on W2
    add('worktop_w', box(0, 0, WZ - 0.04, 0.62, 2.70, WZ), 'worktop')
    add('hob', box(0.06, 0.64, WZ, 0.54, 1.16, WZ + 0.006), 'hob')
    for (x, y, rr) in ((0.20, 0.78, 0.08), (0.42, 0.78, 0.065), (0.20, 1.02, 0.065), (0.42, 1.02, 0.08)):
        add('hob', lathe([(rr - 0.004, WZ + 0.0062), (rr, WZ + 0.0062), (rr, WZ + 0.0066), (rr - 0.004, WZ + 0.0066)], 32, (x, y)), 'hob_ring')
    # hood and white upper (W1)
    add('hood', box(0, 0.605, 1.60, 0.50, 1.195, 2.40), 'white_cab')
    add('hood', box(0.0, 0.70, 2.40, 0.30, 1.10, H - 0.001), 'white_cab')
    add('hood', box(0.04, 0.64, 1.592, 0.48, 1.16, 1.60), 'steel')
    carcass('up_w1', 0.0, 0.33, 0.003, 0.597, 1.45, 2.30, '+x')
    add('up_w1', box(0.33, 0.004, 1.452, 0.35, 0.596, 2.298), 'white_cab')
    # open pale-oak wall shelves (y 1.20-2.70, z 1.36 / 1.68 / 2.00), 15 jars, LED strips under each
    fills = ['j_lentil', 'j_pist', 'j_rice', 'j_gold', 'j_tea', 'j_oat', 'j_pink', 'j_pasta', 'j_pearl', 'j_pea']
    for k, z in enumerate((1.36, 1.68, 2.00)):
        add(f'wsh{k}', box(0.0, 1.20, z - 0.03, 0.26, 2.70, z), 'oakl_y')
        add(f'wsh{k}', box(0.20, 1.24, z - 0.0305, 0.22, 2.66, z - 0.0300), 'led_off')
        add(f'wled{k}', box(0.202, 1.242, z - 0.0318, 0.218, 2.658, z - 0.0306), 'led')
        for j in range(5):
            y = 1.36 + 0.29 * j + (0.06 if k == 1 else 0.0)
            h = (0.20, 0.16, 0.23, 0.14, 0.18)[(j + k) % 5]
            jar(f'wjar{k}_{j}', 0.12, y, z, 0.050, h, fills[(k * 3 + j) % len(fills)])
    # W6 white tall oven tower (y 2.70-3.40)
    ov = 'oven_tw'
    add(ov, box(0.02, 2.702, 0, 0.56, 3.398, 0.10), 'plinth')
    carcass(ov, 0.0, 0.58, 2.702, 3.398, 0.10, 2.32, '+x', 'white_in')
    front(ov, 0.58, FXW, 2.70, 3.40, 0.10, 0.88, m='white_cab', side='w')
    add(ov, box(0.58, 2.702, 1.50, FXW, 3.398, 1.60), 'white_cab')                          # blank control strip
    add(ov, box(0.02, 2.72, 0.88, 0.58, 3.38, 0.90), 'white_in')
    add(ov, box(0.02, 2.72, 1.50, 0.58, 3.38, 1.62), 'white_in')
    # oven cavity (light enamel), niche above (lit)
    carcass(ov, 0.04, 0.578, 2.74, 3.36, 0.90, 1.50, '+x', 'enamel')
    for z in (1.08, 1.26):
        for yy in (2.76, 3.34):
            add(ov, box(0.06, yy - 0.005, z, 0.57, yy + 0.005, z + 0.01), 'steel')
    add(ov, box(0.02, 2.72, 1.62, 0.04, 3.38, 2.30), 'white_in')
    add(ov, box(0.30, 2.74, 2.295, 0.56, 3.36, 2.299), 'led_off')
    add('niche_led', box(0.31, 2.75, 2.2935, 0.55, 3.35, 2.2948), 'led')
    # niche display: a cake stand and two pastel bowls
    add('niche_items', lathe([(0, 1.62), (0.05, 1.62), (0.02, 1.64), (0.018, 1.75), (0.15, 1.76), (0.15, 1.775), (0, 1.775)], 30, (0.30, 2.92)), 'c_white')
    bowl('niche_items', 0.30, 3.20, 1.62, 0.09, 0.07, 'c_blush')
    bowl('niche_items', 0.30, 3.20, 1.69, 0.07, 0.06, 'c_pist')
    # oven door (bottom-hinged at x 0.60, z 0.90; drops to horizontal) and the tray
    od = 'oven_door'
    add(od, box(0.582, 2.77, 0.902, 0.602, 3.33, 1.498), 'ovenglass')
    add(od, box(0.602, 2.84, 1.42, 0.618, 3.26, 1.44), 'steel')
    add(od, box(0.582, 2.70 + 0.004, 0.902, 0.602, 2.77, 1.498), 'white_cab')
    add(od, box(0.582, 3.33, 0.902, 0.602, 3.40 - 0.004, 1.498), 'white_cab')
    add('oven_tray', box(0.10, 2.80, 1.095, 0.54, 3.30, 1.10), 'steel')
    for b in (box(0.10, 2.80, 1.10, 0.54, 2.808, 1.115), box(0.10, 3.292, 1.10, 0.54, 3.30, 1.115)):
        add('oven_tray', b, 'steel')
    for k in range(7):
        x, y = 0.20 + 0.12 * (k % 3) + (0.06 if k >= 6 else 0), 2.88 + 0.14 * (k // 3) + (0.0 if k < 6 else -0.07)
        if k == 6:
            x, y = 0.26, 3.24
        add(f'ck{k}', star_prism(x, y, 1.10, 0.012, 0.042, 0.020, rot=0.3 * k), 'cookie')
    # oven light (inside, seen through the glass): a small emissive strip
    add('oven_lamp', box(0.10, 2.76, 1.488, 0.50, 2.80, 1.4895), 'led')


# ------------------------------------------------------------------------------------------- east run
def ebase(inst, y0, y1, fronts, carc=True):
    add(inst, box(1.84, y0 + 0.002, 0, 2.38, y1 - 0.002, 0.10), 'plinth')
    if carc:
        carcass(inst, 1.82, 2.40, y0 + 0.002, y1 - 0.002, 0.10, 0.88, '-x')
    for z0, z1 in fronts:
        front(inst + '_f', FXE, 1.82, y0, y1, z0, z1, side='e')


def build_east(rng):
    ebase('e1', 0.0, 0.60, [(0.10, 0.88)])                         # dishwasher
    ebase('e2', 0.60, 1.10, [(0.10, 0.38), (0.62, 0.88)])
    ebase('e3', 1.10, 1.90, [])
    ebase('e4', 1.90, 2.50, [(0.10, 0.36), (0.36, 0.62), (0.62, 0.88)])
    ebase('e5', 2.50, 3.40, [(0.10, 0.50), (0.50, 0.88)])
    # E2 middle drawer: nested pastel bowls
    bd = 'bowl_dr'
    front(bd, FXE, 1.82, 0.60, 1.10, 0.38, 0.62, side='e')
    add(bd, box(1.82, 0.64, 0.40, 2.36, 1.06, 0.412), 'white_in')
    for b in (box(2.348, 0.64, 0.412, 2.36, 1.06, 0.56), box(1.82, 0.64, 0.412, 2.348, 0.652, 0.56), box(1.82, 1.048, 0.412, 2.348, 1.06, 0.56)):
        add(bd, b, 'white_in')
    for k, (r, m) in enumerate(((0.15, 'c_blush'), (0.125, 'c_butter'), (0.10, 'c_pist'), (0.078, 'c_grey'))):
        bowl('bowls', 2.08, 0.85, 0.412 + 0.012 * k, r, 0.10 - 0.012 * k, m)
    # E3 sink unit + under-sink pull-out (bins + sponge caddy)
    sp = 'sink_po'
    front(sp, FXE, 1.82, 1.10, 1.90, 0.10, 0.88, side='e')
    add(sp, box(1.82, 1.14, 0.12, 2.34, 1.86, 0.132), 'white_in')
    for k, (y0, y1, m) in enumerate(((1.15, 1.38, 'c_bsage'), (1.39, 1.62, 'c_bgrey'), (1.63, 1.85, 'c_white'))):
        add(sp, rbox((2.08, (y0 + y1) / 2, 0.33), (0.44, y1 - y0 - 0.01, 0.40), 0.02, 3), m)
    add(sp, box(1.84, 1.20, 0.58, 1.96, 1.80, 0.59), 'steel')
    for k, m in enumerate(('sp_yellow', 'sp_pink', 'sp_green', 'sp_blue')):
        add(sp, rbox((1.90, 1.30 + 0.135 * k, 0.62), (0.09, 0.11, 0.055), 0.012, 3), m)
    # worktop with the sink, tap
    wz0 = WZ - 0.04
    for b in (box(1.78, 0.0, wz0, W, 1.20, WZ), box(1.78, 1.80, wz0, W, 3.40, WZ), box(1.78, 1.20, wz0, 1.88, 1.80, WZ),
              box(2.30, 1.20, wz0, W, 1.80, WZ)):
        add('worktop_e', b, 'worktop')
    for b in (box(1.88, 1.20, 0.70, 2.30, 1.80, 0.71), box(1.88, 1.20, 0.71, 1.892, 1.80, wz0 - 0.001), box(2.288, 1.20, 0.71, 2.30, 1.80, wz0 - 0.001),
              box(1.892, 1.20, 0.71, 2.288, 1.212, wz0 - 0.001), box(1.892, 1.788, 0.71, 2.288, 1.80, wz0 - 0.001)):
        add('sink', b, 'basin')
    add('tap', tube([(2.34, 1.50, WZ), (2.34, 1.50, 1.20), (2.30, 1.50, 1.25), (2.20, 1.50, 1.24), (2.16, 1.50, 1.17)], 0.012, 10), 'steel')
    # fruit bowl and a utensil crock (land in S3)
    bowl('fruitbowl', 2.12, 2.32, WZ, 0.12, 0.07, 'c_white')
    for k, (dx, dy) in enumerate(((0.0, 0.0), (0.05, 0.04), (-0.05, 0.03), (0.02, -0.05))):
        add('fruitbowl', ellipsoid((2.12 + dx, 2.32 + dy, WZ + 0.07 + (0.03 if k == 0 else 0)), (0.036, 0.036, 0.034), 10), 'c_lemon')
    add('crock', lathe(rprof(0.06, WZ, WZ + 0.17, 0.008, 3), 22, (2.26, 2.04)), 'c_sage')
    for k, (dx, dy) in enumerate(((0.0, 0.02), (0.02, -0.02), (-0.02, -0.01))):
        add('crock', tube([(2.26 + dx, 2.04 + dy, WZ + 0.10), (2.26 + 2 * dx, 2.04 + 2 * dy, WZ + 0.34)], 0.008, 8), 'oakl_z')
    # white upper (E, y 0-0.90)
    carcass('up_e', 2.07, W, 0.003, 0.897, 1.45, 2.30, '-x')
    add('up_e', box(2.05, 0.004, 1.452, 2.07, 0.896, 2.298), 'white_cab')
    # breakfast garage on the worktop: carcass, two shelves, mugs, kettle, cocoa tin; the oak flap
    g = 'garage'
    carcass(g, 2.02, W, 2.552, 3.378, WZ + 0.002, 1.52, '-x', 'white_cab')
    for z in (1.20,):
        add(g, box(2.04, 2.571, z - 0.015, 2.382, 3.359, z), 'white_in')
    add(g, box(2.10, 2.60, 1.4995, 2.36, 3.33, 1.501), 'led_off')
    add('garage_led', box(2.11, 2.61, 1.4985, 2.35, 3.32, 1.4993), 'led')
    mugcols = ['c_mustard', 'c_sage', 'c_blush', 'c_pist', 'c_butter', 'c_white']
    for k in range(6):
        y = 2.66 + 0.105 * (k % 3) if k < 3 else 2.66 + 0.105 * (k - 3)
        z = WZ + 0.002 if k < 3 else 1.20
        mug(f'gmug{k}', 2.22, y, z, mugcols[k], yaw=180.0)
    add('kettle', lathe([(0, WZ + 0.002), (0.075, WZ + 0.002), (0.085, WZ + 0.06), (0.07, WZ + 0.20), (0.03, WZ + 0.22), (0, WZ + 0.225)], 26,
                        (2.22, 3.18)), 'c_white')
    add('kettle', tube([(2.22, 3.10, WZ + 0.19), (2.22, 3.08, WZ + 0.25), (2.22, 3.28, WZ + 0.25), (2.22, 3.26, WZ + 0.17)], 0.010, 8), 'c_white')
    add('cocoa', lathe(rprof(0.045, 1.20, 1.33, 0.006, 3), 22, (2.22, 3.22)), 'c_sky')
    add('cocoa', lathe(rprof(0.047, 1.33, 1.345, 0.004, 3), 22, (2.22, 3.22)), 'steel')
    add('garage_flap', box(2.000, 2.555, WZ + 0.004, 2.020, 3.375, 1.518), 'oak_y')
    # open shelf above the garage (4 jars + LED)
    add('eshelf', box(2.12, 2.55, 1.76, W, 3.38, 1.80), 'oakl_y')
    add('eshelf', box(2.18, 2.58, 1.7595, 2.20, 3.35, 1.76), 'led_off')
    add('eled', box(2.182, 2.582, 1.7583, 2.198, 3.348, 1.7593), 'led')
    for j, f in enumerate(('j_pink', 'j_pasta', 'j_pist', 'j_oat')):
        jar(f'ejar{j}', 2.27, 2.66 + 0.20 * j, 1.80, 0.048, (0.18, 0.14, 0.20, 0.16)[j], f)


# ------------------------------------------------------------------------------------------- partition strips
def build_strips():
    # west strip: a mini open shelf of three jars (x 0.61-0.79), lit
    ms = 'minishelf'
    for b in (box(0.61, 3.28, 1.25, 0.79, 3.398, 1.268), box(0.61, 3.28, 2.032, 0.79, 3.398, 2.05),
              box(0.61, 3.28, 1.268, 0.628, 3.398, 2.032), box(0.772, 3.28, 1.268, 0.79, 3.398, 2.032),
              box(0.628, 3.28, 1.64, 0.772, 3.398, 1.655)):
        add(ms, b, 'white_cab')
    add(ms, box(0.64, 3.30, 2.0315, 0.76, 3.38, 2.032), 'led_off')
    add('mini_led', box(0.645, 3.305, 2.0302, 0.755, 3.375, 2.0312), 'led')
    for j, (f, z, h) in enumerate((('j_gold', 1.268, 0.20), ('j_pist', 1.655, 0.16), ('j_pink', 1.655, 0.22))):
        x = 0.70 if j == 0 else (0.665 if j == 1 else 0.735)
        jar(f'mjar{j}', x, 3.335, z, 0.032, h, f)
    # east strip: the push plate (no markings) and an oak peg rail with two aprons
    pl = 'plate'
    add(pl, xform(lathe(rprof(0.04, 0.0, 0.010, 0.003, 3), 32, (0, 0)), T(1.64, 3.40, 1.03) @ R('x', math.pi / 2)), 'steel')
    add('pegrail', box(1.545, 3.375, 1.98, 1.765, 3.3995, 2.02), 'oakl_x')
    for x in (1.60, 1.71):
        add('pegrail', tube([(x, 3.375, 2.00), (x, 3.345, 2.005)], 0.008, 8), 'oakl_x')
    cloth_panel('apron0', 1.565, 1.635, 3.355, 1.45, 1.99, 'apron_p')
    cloth_panel('apron1', 1.675, 1.745, 3.355, 1.47, 1.99, 'apron_k')


# ------------------------------------------------------------------------------------------- the fridge column
def build_column():
    x0, x1, y0, y1, z0, z1 = COL
    c = 'frcol'
    g = 0.0005
    st = 0.053
    # surround: side stiles (full depth), back panel, top header, plinth, middle rail
    zt = z1 - 0.0125
    add(c, box(x0, y0, z0, x0 + st, 3.96, zt), 'white_cab')
    add(c, box(x1 - st, y0, z0, x1, 3.96, zt), 'white_cab')
    add(c, box(x0, 4.00, z0, x1, y1, zt), 'white_cab')                        # back panel (pantry side)
    add(c, box(x0 + st + g, y0, 2.06, x1 - st - g, 3.96, z1 - 0.012), 'white_cab')   # header
    add(c, box(x0 + st + g, y0 + 0.03, z0, x1 - st - g, 3.96, 0.10), 'vent')    # plinth vent
    for k in range(8):
        z = 0.030 + 0.0085 * k
        add(c, box(x0 + st + 0.01, y0 + 0.022, z, x1 - st - 0.01, y0 + 0.03, z + 0.004), 'grille')
    add(c, box(x0 + st + g, y0 + 0.02, 0.82, x1 - st - g, 3.96, 0.84), 'white_cab')    # rail
    add(c, box(x0 + st + g, y0 + 0.02, 0.10, x1 - st - g, 3.96, 0.82), 'white_in')     # freezer body
    # top grille (whole top face), 4 cm service gap behind the fridge body
    add(c, box(x0 + 0.02, y0 + 0.02, z1 - 0.012, x1 - 0.02, y1 - 0.02, z1 - 0.010), 'vent')
    for k in range(14):
        y = y0 + 0.04 + 0.04 * k
        add(c, box(x0 + 0.03, y, z1 - 0.010, x1 - 0.03, y + 0.018, z1), 'grille')
    add(c, box(x0 + 0.02, 3.96, z0, x0 + st, 4.00, zt), 'white_cab')
    add(c, box(x1 - st, 3.96, z0, x1 - 0.02, 4.00, zt), 'white_cab')
    # fridge cavity (cool white liner), glass shelves, the food
    fi = 'fr_in'
    xa, xb = x0 + st + g, x1 - st - g
    add(fi, box(xa, 3.94, 0.84, xb, 3.96, 2.06), 'fridge_in')
    add(fi, box(xa, y0 + 0.02, 0.84, xb, 3.94, 0.858), 'fridge_in')
    add(fi, box(xa, y0 + 0.02, 2.042, xb, 3.94, 2.06), 'fridge_in')
    for z in (1.16, 1.44, 1.72):
        add(fi, box(xa + 0.002, 3.44, z, xb - 0.002, 3.94, z + 0.008), 'glass_sh')
    add(fi, box(xa + 0.01, 3.45, 0.86, xb - 0.01, 3.93, 1.04), 'glass_sh')    # crisper
    for k in range(5):
        add(fi, ellipsoid((0.95 + 0.11 * k, 3.70, 0.95), (0.05, 0.08, 0.06), 8), 'greens')
    # shelf 1 (z 1.168): strawberries punnet + grapes; shelf 2 (1.448): cheese + eggs; shelf 3 (1.728): milk + clementines
    add(fi, box(0.92, 3.52, 1.168, 1.10, 3.70, 1.22), 'punnet')
    for k in range(8):
        add(fi, ellipsoid((0.95 + 0.04 * (k % 4), 3.56 + 0.06 * (k // 4), 1.235), (0.022, 0.022, 0.026), 7), 'strawb')
    for k in range(12):
        a = k * 2.1
        add(fi, ellipsoid((1.28 + 0.05 * math.cos(a) * (k % 3) / 2, 3.62 + 0.05 * math.sin(a) * (k % 3) / 2, 1.19 + 0.02 * (k % 4)),
                          (0.017, 0.017, 0.019), 6), 'grape')
    add(fi, box(0.93, 3.55, 1.448, 1.08, 3.66, 1.50), 'cheese')
    add(fi, box(1.18, 3.50, 1.448, 1.40, 3.62, 1.47), 'punnet')
    for k in range(6):
        add(fi, ellipsoid((1.21 + 0.035 * (k % 6), 3.56, 1.49), (0.016, 0.016, 0.022), 7), 'egg')
    for k in range(2):
        add(fi, lathe([(0, 1.728), (0.045, 1.728), (0.045, 1.90), (0.02, 1.95), (0.02, 1.99), (0, 1.99)], 18, (0.95 + 0.11 * k, 3.64)), 'milk')
    for k in range(3):
        add(fi, ellipsoid((1.22 + 0.075 * k, 3.60, 1.765), (0.036, 0.036, 0.033), 9), 'clem')
    # more colour: yogurt pots, jam jars, a pistachio tub, bottles at the back
    for k, m in enumerate(('c_pink', 'c_lemon', 'c_sky', 'c_pist')):
        add(fi, lathe(rprof(0.032, 1.448, 1.53, 0.006, 3), 16, (0.95 + 0.065 * k, 3.80)), m)
    for k, m in enumerate(('strawb', 'j_gold', 'j_pist')):
        jar(fi, 1.30 + 0.06 * k, 3.80, 1.168, 0.026, 0.09, m)
    for k, m in enumerate(('c_mustard', 'c_blush')):
        add(fi, box(1.20 + 0.11 * k, 3.70, 1.728, 1.29 + 0.11 * k, 3.86, 1.80), m)
    for k, m in enumerate(('grape', 'c_sage', 'c_sky')):
        add(fi, lathe([(0, 1.168), (0.03, 1.168), (0.03, 1.33), (0.012, 1.37), (0, 1.37)], 14, (0.96 + 0.065 * k, 3.86)), m)
    # dusty-blue fronts: freezer drawer (with the only pull), two touch-latch doors
    add('fr_drawer', box(0.858, FY, 0.102, 1.452, y0 - 0.0005, 0.818), 'fr_blue')
    add('fr_drawer', box(1.00, FY - 0.025, 0.74, 1.31, FY - 0.013, 0.78), 'steel')
    for x in (1.02, 1.29):
        add('fr_drawer', box(x - 0.008, FY - 0.013, 0.752, x + 0.008, FY, 0.768), 'steel')
    add('fr_door_w', box(0.858, FY, 0.842, 1.150, y0 - 0.0005, 2.058), 'fr_blue')
    add('fr_door_e', box(1.160, FY, 0.842, 1.452, y0 - 0.0005, 2.058), 'fr_blue')
    # door racks (inside face, seen when the doors open)
    for nm, xa_, xb_ in (('fr_door_w', 0.87, 1.14), ('fr_door_e', 1.17, 1.44)):
        for z in (1.10, 1.50, 1.85):
            add(nm, box(xa_, y0 - 0.0004, z, xb_, y0 + 0.07, z + 0.012), 'fridge_in')
            add(nm, box(xa_, y0 + 0.06, z + 0.012, xb_, y0 + 0.07, z + 0.07), 'glass_sh')
    for k, m in enumerate(('j_pink', 'j_gold', 'c_butter')):
        add('fr_door_w', lathe(rprof(0.03, 1.512, 1.65, 0.006, 3), 16, (0.92 + 0.08 * k, 3.435)), m)
    for k in range(2):
        add('fr_door_e', lathe([(0, 1.112), (0.035, 1.112), (0.035, 1.30), (0.016, 1.34), (0, 1.34)], 16, (1.25 + 0.09 * k, 3.435)), 'milk')
    # castor under the free end (rides the column)
    add(c, xform(lathe(rprof(0.03, -0.03, 0.03, 0.01, 3), 20, (0, 0)), T(1.365, 3.915, 0.03 - 0.014) @ R('x', math.pi / 2) @ S(1, 1, 0.5)), 'vent')
    add(c, box(1.345, 3.895, 0.03, 1.385, 3.935, z0 + 0.002), 'steel')
    # post (hollow steel), plates, hinge collars + arms, motor box
    px, py = POST
    add('post', tube([(px, py, 0.0), (px, py, H)], 0.03, 16), 'steel_pale')
    add('post', lathe(rprof(0.07, 0.0, 0.006, 0.002, 2), 24, (px, py)), 'steel_pale')
    add('post', lathe(rprof(0.07, H - 0.006, H, 0.002, 2), 24, (px, py)), 'steel_pale')
    for za in (0.20, 2.05):
        add('collars', lathe(rprof(0.042, za, za + 0.10, 0.006, 2), 20, (px, py)), 'steel_pale')
        add('collars', box(px + 0.035, py - 0.02, za + 0.03, x0 + 0.0005, py + 0.02, za + 0.07), 'steel_pale')
    add('post', box(px - 0.08, py - 0.08, H - 0.056, px + 0.08, py + 0.08, H - 0.006), 'steel_pale')
    # floor track: a flush steel arc r 0.721 about the post (30-128 deg from the closed castor)
    a0 = math.atan2(3.915 - py, 1.365 - px)
    pts = []
    for a in np.linspace(math.radians(-2), math.radians(128), 40):
        pts.append((px + 0.721 * math.cos(a0 + a), py + 0.721 * math.sin(a0 + a)))
    P, N = [], []
    for (ax_, ay_), (bx_, by_) in zip(pts, pts[1:]):
        for (qa, qb) in ((-0.02, 0.02),):
            pass
    V = np.zeros((len(pts), 2, 3))
    for i, (qx, qy) in enumerate(pts):
        d = np.array([qx - px, qy - py]); d /= np.linalg.norm(d)
        V[i, 0] = (qx - 0.02 * d[0], qy - 0.02 * d[1], 0.0006)
        V[i, 1] = (qx + 0.02 * d[0], qy + 0.02 * d[1], 0.0006)
    Nn = np.zeros_like(V); Nn[..., 2] = 1.0
    add('track', grid_tris(V, Nn), 'c_grey')
    # the seam light strip on the jamb notch (pantry side), keyed on the column angle
    add('jamb_led', box(1.5155, 3.4425, 0.10, 1.5245, 3.4775, 2.20), 'seam')


# ------------------------------------------------------------------------------------------- pantry
TB = (1.48, 1.94)                # treat bay x
TS_PIV, TS_L = (4.97, 1.30), 0.40
CJ = (1.71, 4.97, 1.71)          # cookie-jar base on the treat shelf (up)


def build_pantry(rng):
    nu = 'north_unit'
    yb0, yb1 = 4.84, PY1 - 0.002
    add(nu, box(0.0, 4.86, 0.0, W, PY1 - 0.003, 0.10), 'plinth')
    add(nu, box(0.0, PY1 - 0.022, 0.10, W, yb1, 2.40), 'birch_x')                 # back
    for x in (0.0005, 0.24 - 0.018, 0.86, 1.48 - 0.018, 1.94, W - 0.0185):
        add(nu, box(x, yb0, 0.10, x + 0.018, PY1 - 0.0225, 0.58), 'birch_z')       # uprights (between the boards)
        add(nu, box(x, yb0, 0.62, x + 0.018, PY1 - 0.0225, 2.382), 'birch_z')
    add(nu, box(0.0, yb0, 2.382, W, PY1 - 0.0225, 2.40), 'birch_x')
    # bottom tier: 5 tilt-out bins (x 0.24-1.94) between plain panels
    add(nu, box(0.018, yb0, 0.10, 0.226, yb0 + 0.02, 0.58), 'oak_z')
    add(nu, box(1.958, yb0, 0.10, W - 0.018, yb0 + 0.02, 0.58), 'oak_z')
    add(nu, box(0.0, yb0, 0.58, W, PY1 - 0.0225, 0.60), 'birch_x')
    bins = ['j_oat', 'j_lentil', 'j_pasta', 'j_rice', 'j_pist']
    for k in range(5):
        bx0 = 0.244 + 0.34 * k
        bx1 = bx0 + 0.334
        b = f'bin{k}'
        add(b, box(bx0, 4.82, 0.105, bx1, 4.84, 0.565), 'oak_z')
        add(b, box(bx0 + 0.01, 4.84, 0.105, bx1 - 0.01, 5.02, 0.12), 'birch_x')
        for xx in (bx0 + 0.01, bx1 - 0.022):
            add(b, box(xx, 4.84, 0.12, xx + 0.012, 5.02, 0.50), 'birch_y')
        add(b, box(bx0 + 0.01, 5.008, 0.12, bx1 - 0.01, 5.02, 0.50), 'birch_x')
        add(b, box(bx0 + 0.022, 4.845, 0.12, bx1 - 0.022, 5.008, 0.47), bins[k])
        add(b, box(bx0 + 0.12, 4.815, 0.50, bx1 - 0.12, 4.82, 0.52), 'steel')
    # shelves (z 0.98, 1.34, 1.70, 2.06; the treat bay has none between 1.45 and 2.04)
    fills = ['j_lentil', 'j_pasta', 'j_rice', 'j_oat', 'j_tea', 'j_pea', 'j_pist', 'j_pink', 'j_gold', 'j_pearl', 'j_bean']
    bays = [(0.018, 0.226), (0.244, 0.86), (0.878, 1.462), (1.48, 1.94), (1.958, W - 0.018)]
    n = 0
    for k, z in enumerate((0.98, 1.34, 1.70, 2.06)):
        for bi, (xa, xb) in enumerate(bays):
            if bi == 3 and z == 1.70:
                continue
            add(nu, box(xa + 0.0005, yb0 + 0.01, z - 0.02, xb - 0.0005, PY1 - 0.0225, z), 'birch_x')
            add(nu, box(xa + 0.02, yb0 + 0.03, z - 0.0205, xb - 0.02, yb0 + 0.05, z - 0.0200), 'led_off')
            add(f'pled{k}', box(xa + 0.022, yb0 + 0.032, z - 0.0218, xb - 0.022, yb0 + 0.048, z - 0.0206), 'led')
            if bi == 3:
                continue
            xs = np.arange(xa + 0.07, xb - 0.05, 0.125)
            for x in xs:
                h = (0.20, 0.16, 0.24, 0.14, 0.18)[n % 5]
                if z == 2.06:
                    h = min(h, 0.18)
                jar(f'pjar{k}', float(x), 4.97, z, 0.050, h, fills[(n * 3) % len(fills)])
                n += 1
    add(nu, box(0.0005, yb0 + 0.01, 0.62 - 0.02, W - 0.0005, PY1 - 0.0225, 0.62), 'birch_x')
    add('pled_bins', box(0.04, yb0 + 0.032, 0.5982, W - 0.04, yb0 + 0.048, 0.5994), 'led')
    # bay-top downlight (the jar spot)
    add(nu, lathe(rprof(0.035, 2.034, 2.04, 0.002, 2), 18, (1.71, 4.90)), 'steel')
    add('jar_spot', lathe(rprof(0.025, 2.0325, 2.034, 0.0006, 2), 18, (1.71, 4.90)), 'led')
    # the treat shelf (up): birch board, front oak rail, the cord + toggle, two pairs of arms
    ts = 'treat_shelf'
    sy, sz = TS_PIV[0], TS_PIV[1] + TS_L
    add(ts, box(TB[0] + 0.01, sy - 0.11, sz - 0.022, TB[1] - 0.01, sy + 0.11, sz), 'birch_x')
    add(ts, box(TB[0] + 0.01, sy - 0.125, sz - 0.03, TB[1] - 0.01, sy - 0.11, sz + 0.03), 'oak_x')
    add(ts, tube([(1.72, sy - 0.118, sz - 0.03), (1.72, sy - 0.118, 1.18)], 0.003, 6), 'c_white')
    add(ts, ellipsoid((1.72, sy - 0.118, 1.16), (0.013, 0.013, 0.022), 8), 'oak_z')
    for x in (TB[0] + 0.025, TB[1] - 0.025):
        for dy in (-0.05, 0.05):
            add(f'tarm{0 if dy < 0 else 1}', box(x - 0.006, sy + dy - 0.008, TS_PIV[1], x + 0.006, sy + dy + 0.008, sz - 0.022), 'steel')
    # cookie jar (cranberry) + oak lid with a star knob; it starts on the W5 worktop
    jx, jy = 0.48, 2.40
    cj = 'cjar'
    add(cj, lathe([(0, WZ), (0.07, WZ), (0.085, WZ + 0.04), (0.088, WZ + 0.12), (0.072, WZ + 0.16), (0.072, WZ + 0.172),
                   (0.064, WZ + 0.172), (0.064, WZ + 0.15), (0, WZ + 0.15)], 28, (jx, jy)), 'cran_glaze')
    add('cjar_lid', lathe(rprof(0.078, WZ + 0.170, WZ + 0.19, 0.006, 3), 28, (jx, jy)), 'lid_wood')
    add('cjar_lid', star_prism(jx, jy, WZ + 0.19, 0.022, 0.032, 0.015), 'lid_wood')
    for nm in ('ck_r', 'ck_l'):
        add(nm, star_prism(jx, jy, WZ + 0.30, 0.012, 0.042, 0.020), 'cookie')
    # east counter (x 2.00-2.40, y 3.48-4.84): carcass, quartz top, drawers A and B, cocoa station, shelves above
    ec = 'counter'
    add(ec, box(2.04, 3.482, 0.0, W - 0.002, 4.838, 0.10), 'plinth')
    carcass(ec, 2.02, W - 0.002, 3.482, 4.838, 0.10, 0.88, '-x', 'birch_x')
    add(ec, box(2.00, PY0 + 0.0005, 0.88, W, 4.84, 0.92), 'worktop')
    for nm, ya, yb in (('cdrawA', 3.55, 4.00), ('cdrawB', 4.10, 4.55)):
        add(nm, box(2.00, ya + 0.002, 0.12, 2.02, yb - 0.002, 0.86), 'birch_y')
        add(nm, box(2.00 - 0.006, ya + 0.12, 0.82, 2.00, yb - 0.12, 0.834), 'steel')
        add(nm, box(2.02, ya + 0.02, 0.14, 2.36, yb - 0.02, 0.152), 'birch_x')
        for b in (box(2.348, ya + 0.02, 0.152, 2.36, yb - 0.02, 0.70), box(2.02, ya + 0.02, 0.152, 2.348, ya + 0.032, 0.70),
                  box(2.02, yb - 0.032, 0.152, 2.348, yb - 0.02, 0.70)):
            add(nm, b, 'birch_x')
    for k, (dx, dy, m) in enumerate(((2.10, 3.66, 'c_pink'), (2.10, 3.88, 'c_lemon'), (2.26, 3.66, 'c_sage'), (2.26, 3.88, 'c_sky'))):
        add('tins', lathe(rprof(0.07, 0.152, 0.36, 0.008, 3), 24, (dx, dy)), m)
        add('tins', lathe(rprof(0.072, 0.36, 0.38, 0.006, 3), 24, (dx, dy)), 'c_white')
    for k, (dx, dy, h) in enumerate(((2.12, 4.22, 0.36), (2.12, 4.43, 0.30), (2.27, 4.22, 0.30), (2.27, 4.43, 0.36))):
        add('canisters', lathe(rprof(0.075, 0.152, 0.152 + h, 0.008, 3), 24, (dx, dy)), 'c_white')
        add('canisters', lathe(rprof(0.078, 0.152 + h, 0.172 + h, 0.006, 3), 24, (dx, dy)), 'lid_wood')
    # cocoa station on the counter
    add('cocoa_st', lathe([(0, 0.92), (0.06, 0.92), (0.065, 1.08), (0.05, 1.12), (0, 1.12)], 22, (2.24, 3.70)), 'c_white')
    for k, m in enumerate(('c_mustard', 'c_blush', 'c_pist')):
        mug('cocoa_st', 2.24, 3.86 + 0.10 * k, 0.92, m, yaw=180.0)
    add('cocoa_st', lathe(rprof(0.05, 0.92, 1.06, 0.006, 3), 22, (2.22, 4.24)), 'c_pink')
    # wall shelves above the counter (x 2.20-2.40)
    sf = ['j_pink', 'j_pasta', 'j_pist', 'j_gold', 'j_pearl', 'j_lentil', 'j_rice', 'j_oat']
    for k, z in enumerate((1.40, 1.64, 1.88, 2.12)):
        add('pshelf', box(2.20, 3.60, z - 0.02, W, 4.80, z), 'birch_y')
        for j in range(5):
            jar('pshelf', 2.30, 3.70 + 0.24 * j, z, 0.045, (0.16, 0.12, 0.18, 0.14, 0.15)[(j + k) % 5], sf[(j + 3 * k) % len(sf)])
    add('pshelf', box(2.25, 3.62, 2.0995, 2.27, 4.78, 2.10), 'led_off')
    add('pshelf_led', box(2.252, 3.622, 2.0983, 2.268, 4.778, 2.0993), 'led')
    # inner push plate on a stile at the north unit's east end
    add('inplate', box(2.17, 4.825, 0.94, 2.25, 4.84, 1.20), 'birch_x')
    add('inplate', xform(lathe(rprof(0.03, 0.0, 0.008, 0.002, 3), 28, (0, 0)), T(2.22, 4.825, 1.06) @ R('x', math.pi / 2)), 'steel')
    # tray rack on the west wall (x 0-0.22, y 4.40-4.84)
    tr = 'tray_rack'
    carcass(tr, 0.0, 0.22, 4.40, 4.84, 0.0, 1.20, '+x', 'birch_x')
    for k, (m, th) in enumerate((('steel', 0.01), ('c_pink', 0.015), ('steel', 0.01), ('c_sky', 0.015), ('c_lemon', 0.015))):
        y = 4.45 + 0.07 * k
        add(tr, box(0.03, y, 0.02, 0.21, y + th, 1.02 - 0.04 * (k % 2)), m)
    add(tr, tube([(0.12, 4.43, 1.21), (0.12, 4.81, 1.21)], 0.025, 12), 'oakl_y')


# ------------------------------------------------------------------------------------------- build
PAR = PARB = KID = None


def build():
    rk.reset()
    materials()
    rng = np.random.default_rng(11)
    build_shell()
    build_west(rng)
    build_east(rng)
    build_strips()
    build_column()
    build_pantry(rng)
    global PAR, PARB, KID
    PAR = fg.figure('par', 'adult', pose='stand', at=(1.20, -0.40, 0.0), mat='fig_fr_grey')
    PARB = fg.figure('parb', 'adult', pose='stand', at=(1.20, -0.40, 0.0), mat='fig_fr_grey')
    KID = fg.figure('kid', 'child', pose='stand', at=(1.20, 0.05, 0.0), mat='fig_fr_berry')


# ------------------------------------------------------------------------------------------- camera
def P(x, y, z, yaw, pitch):
    return dict(pos=(x, y, z), yaw=yaw, pitch=pitch)


F1 = P(1.25, 1.05, 1.58, -1.95, -8.70)               # frame-1 pose (S17 ends here exactly)
ST = dict(
    S1=(F1, P(1.240, 1.350, 1.530, -1.95, -8.70)),
    S2=(P(1.60, 1.95, 1.45, -119.1, -28.0), P(1.60, 2.70, 1.50, -113.2, 1.9)),
    S3=(P(0.80, 1.20, 1.55, 52.8, -7.8), P(0.85, 1.75, 1.55, 43.9, -7.9)),
    S4=(P(1.60, 1.40, 1.20, -56.3, -9.8), P(1.60, 1.85, 1.25, -53.1, -9.5)),
    S5=(P(1.95, 3.28, 2.30, -125.1, -41.4), P(1.85, 3.10, 2.05, -118.4, -38.9)),
    S6=(P(1.10, 3.22, 2.05, 178.0, -18.0), P(1.04, 3.10, 1.95, 175.0, -16.0)),
    S7=(P(1.90, 2.62, 1.85, -46.9, -35.1), P(1.89, 2.68, 1.83, -43.7, -35.1)),
    S8=(P(0.72, 2.00, 1.40, 24.2, -14.6), P(1.15, 2.78, 1.18, 30.0, -8.0)),
    S9=(P(0.85, 2.60, 1.40, 151.6, -17.2), P(0.85, 2.30, 1.35, 145.4, -21.7)),
    S10=(P(0.80, 2.05, 1.45, 17.8, -9.6), P(0.78, 2.15, 1.50, 30.0, -11.0)),
    S11=(P(1.00, 1.95, 1.70, 7.0, -13.0), P(1.03, 2.25, 1.66, 7.0, -12.0)),
    S6a=(P(1.25, 0.98, 1.28, 165.0, -12.0), P(1.30, 0.72, 1.22, 166.0, -13.0)),
    S12=(P(2.75, 3.60, 4.55, -74.1, -62.9), P(2.53, 3.00, 4.65, -54.3, -62.7)),
    S13=(P(0.95, 2.35, 1.62, 17.7, -6.2), P(1.18, 3.05, 1.58, 17.7, -8.0)),
    S14=(P(2.15, 3.50, 3.70, -43.6, -64.9), P(1.75, 3.50, 3.80, -35.5, -68.0)),
    S15=(P(2.16, 3.86, 1.50, -82.0, -14.0), P(2.16, 4.16, 1.42, -96.0, -12.0)),
    S16=(P(1.25, 2.05, 1.52, 3.5, -10.8), P(1.25, 1.45, 1.58, 2.8, -9.8)),
    S17=(P(1.263, 0.658, 1.645, -1.95, -8.70), F1),
)


def _amp(st, k):
    """Stretch a station's glide by k (same start pose, k times the move)."""
    a, b = st
    return (a, dict(pos=tuple(np.array(a['pos']) + k * (np.array(b['pos']) - np.array(a['pos']))),
                    yaw=a['yaw'] + k * (b['yaw'] - a['yaw']), pitch=a['pitch'] + k * (b['pitch'] - a['pitch'])))


# preview pass 1: the quiet stations glide further (motion was 6.5 against 7.5)
for _n, _k in (('S4', 1.4), ('S5', 1.8), ('S9', 2.0), ('S14', 1.6),
               ('S16', 1.4)):
    ST[_n] = _amp(ST[_n], _k)
ST['S3'] = (ST['S3'][0], P(0.95, 2.05, 1.50, 38.0, -8.0))
# S1 and S17 push in along the same line at 0.22 m/s (was 0.11), so the loop seam is still one move
_d = np.array([-0.08, 2.35, -0.36]); _d /= np.linalg.norm(_d)
_p1 = np.array(F1['pos'])
ST['S1'] = (F1, P(*(_p1 + _d * 0.22 * 2.80), -1.95, -8.70))
ST['S17'] = (P(*(_p1 - _d * 0.22 * 3.72), -1.95, -8.70), F1)
ST_VFOV = dict(S6=60.0, S12=64.0, S14=66.0)
HOLDS_T = [(0.00, 2.80, 'S1'), (3.10, 5.96, 'S2'), (5.96, 8.80, 'S3'), (9.10, 11.70, 'S4'), (12.05, 14.64, 'S5'),
           (14.96, 15.70, 'S6a'), (15.70, 17.32, 'S6'), (17.32, 18.20, 'S7'), (18.20, 19.92, 'S8'), (19.92, 23.00, 'S9'), (23.00, 27.10, 'S10'),
           (27.30, 29.32, 'S11'), (29.32, 30.60, 'S12'), (30.60, 33.20, 'S13'), (33.20, 35.68, 'S14'), (35.68, 38.20, 'S15'),
           (38.20, 40.88, 'S16'), (41.28, 45.00, 'S17')]


def make_camera():
    if os.environ.get('ROOM_ST'):
        names = os.environ['ROOM_ST'].split(',')
        end = os.environ.get('ROOM_END') == '1'
        sts = [(ST[n][1], ST[n][0]) if end else ST[n] for n in names]
        holds = [(k, k + 1, s) for k, s in enumerate(sts)]
        cam = hold_camera(holds, 85.0, rest=True)
        return lambda t: dict(cam(t), vfov=ST_VFOV.get(names[min(len(names) - 1, int(t))], 85.0))
    if REST:
        holds = [(t0, t1, ST[n]) for t0, t1, n in HOLDS_T]
        cam = hold_camera(holds, 85.0, rest=True)
        return lambda t: dict(cam(t), vfov=ST_VFOV.get(HOLDS_T[min(len(HOLDS_T) - 1, int(t))][2], 85.0))
    holds = [(t0, t1, ST[n]) for t0, t1, n in HOLDS_T]
    cam = hold_camera(holds, 85.0, lift=2.0, final_lift=0.0)

    def camera(t):
        c = cam(t)
        vf = 85.0
        for t0, t1, n in HOLDS_T:
            if t0 <= t < t1 and n in ST_VFOV:
                vf = ST_VFOV[n]
        return dict(c, vfov=vf)
    return camera


camera = make_camera()


# ------------------------------------------------------------------------------------------- light state over time
LSKY = (11.0, 11.5, 12.4)
LDOOR = (3.0, 2.98, 2.94)
LSOUTH = (5.0, 4.92, 4.80)
LTOP = (0.55, 0.55, 0.56)
LLED = (28.0, 27.0, 25.2)
LPANEL = (24.0, 24.4, 26.0)
LPFILL = (1.4, 1.38, 1.34)
LSEAM = (160.0, 155.0, 145.0)
LSEAM_END = 2.2        # the end twitches throw a bolder wedge
LFRIDGE = (36.0, 37.0, 40.0)
LSPOT = (60.0, 58.0, 54.0)
LDOLL = (1.0, 1.0, 1.0)
OVERHEAD = [(29.32, 30.60), (33.20, 35.68)]


def ramp(t, t0, dt=0.15):
    return c01((t - t0) / dt)


def col_ang_rest():
    return float(os.environ.get('ROOM_COL', '0'))


def lstate(t):
    """Multipliers per light slot (0 off .. 1 on) and the dusk factor at time t."""
    if REST:
        lit = os.environ.get('ROOM_LIT', '1') == '1'
        on = 1.0 if lit else 0.0
        pan = 1.0 if col_ang_rest() > 5 or lit else 0.0
        return dict(dusk=0.0, k_led=on, plinth=on, mini=on, niche=on, garage=0.0, fridge=0.0, oven=0.0, panel=pan, pfill=pan,
                    seam=1.0 if col_ang_rest() > 0.5 else 0.0, pled=[pan] * 4, spot=pan, eled=pan,
                    doll=1.0 if os.environ.get('ROOM_NOCEIL') == '1' else 0.0, kshelf=on)
    s = {}
    s['dusk'] = smooth((t - 39.40) / 0.40)
    s['k_led'] = ramp(t, 41.77)
    s['plinth'] = ramp(t, 41.32)
    s['mini'] = ramp(t, 41.57)
    s['niche'] = ramp(t, 41.62)
    s['kshelf'] = ramp(t, 41.42)
    s['garage'] = 1.0 if 7.16 <= t < 8.21 else 0.0
    s['fridge'] = 1.0 if 23.84 <= t < 25.07 else 0.0
    s['oven'] = 1.0 if 10.90 <= t < 13.80 else 0.0
    s['panel'] = 1.0 if t < 0.28 else smooth((t - 27.52) / 0.28)
    s['pfill'] = smooth((t - 27.52) / 0.28)
    s['seam'] = 1.0 if col_ang(t) > 0.5 else 0.0
    s['pled'] = [ramp(t, tt, 0.12) for tt in (27.66, 27.80, 27.94, 28.08)]
    s['spot'] = ramp(t, 28.36, 0.1)
    s['eled'] = ramp(t, 28.22, 0.1)
    s['doll'] = 1.0 if any(a <= t < b for a, b in OVERHEAD) else 0.0
    return s


def lights(mats4, vis):
    t = float(mats4['clock'][0, 3]) if 'clock' in mats4 else 0.0
    s = lstate(t)

    def k(L, f):
        return tuple(v * f for v in L)
    dk = s['dusk']
    sky = tuple(v * (1 + ((0.86, 0.87, 0.92)[i] - 1) * dk) for i, v in enumerate(LSKY))
    Ls = []
    Ls.append(rect_light((W + 0.115, 1.0, 1.06), (0, 0, 1.14), (0, 1.2, 0), sky, always=1))                 # 0 sky (-x)
    Ls.append(rect_light((0.82, -0.9, 0.1), (0, 0, 2.0), (0.76, 0, 0), LDOOR, always=1))                     # 1 hall fill (+y)
    Ls.append(rect_light((0.40, -0.05, 2.14), (0, 0, 0.40), (1.60, 0, 0), LSOUTH))                           # 2 south fill (+y)
    Ls.append(rect_light((0.6, 0.3, H - 0.02), (0, 2.9, 0), (1.2, 0, 0), LTOP))                              # 3 ceiling bounce
    Ls.append(rect_light((1.16, 0.40, H - 0.012), (0, 2.70, 0), (0.08, 0, 0), k(LLED, s['k_led'])))         # 4 ceiling line LED
    Ls.append(rect_light((0.56, 0.05, 0.095), (0, 3.30, 0), (0.04, 0, 0), k(LLED, s['plinth'])))            # 5 west plinth
    Ls.append(rect_light((1.80, 0.05, 0.095), (0, 3.30, 0), (0.04, 0, 0), k(LLED, s['plinth'])))            # 6 east plinth
    Ls.append(rect_light((0.645, 3.305, 2.028), (0, 0.07, 0), (0.11, 0, 0), k(LLED, s['mini'])))            # 7 mini shelf
    Ls.append(rect_light((0.31, 2.75, 2.29), (0, 0.60, 0), (0.24, 0, 0), k(LLED, s['niche'])))              # 8 oven niche
    Ls.append(rect_light((2.11, 2.61, 1.495), (0, 0.71, 0), (0.24, 0, 0), k((30.0, 29.0, 27.0), s['garage'])))   # 9 garage
    Mc = col_matrix(t) if not REST else about((*POST, 0), R('z', math.radians(col_ang_rest())))
    c0 = (Mc @ np.array([0.93, 3.46, 2.035, 1.0]))[:3]
    eu = (Mc[:3, :3] @ np.array([0, 0.44, 0]))
    ev = (Mc[:3, :3] @ np.array([0.44, 0, 0]))
    Ls.append(rect_light(tuple(c0), tuple(eu), tuple(ev), k(LFRIDGE, s['fridge'])))                         # 10 fridge
    Ls.append(rect_light((0.10, 2.80, 1.48), (0, 0.50, 0), (0.40, 0, 0), k((30.0, 28.5, 27.0), s['oven'])))  # 11 oven
    Ls.append(rect_light((1.00, 3.90, H - 0.012), (0, 0.70, 0), (0.80, 0, 0), k((30.0, 33.0, 38.0) if t < 0.28 else LPANEL, s['panel'] * (1.4 if t < 0.28 else 1.0))))      # 12 pantry panel
    Ls.append(rect_light((0.2, 3.6, 2.40), (0, 1.4, 0), (2.0, 0, 0), k(LPFILL, s['pfill'])))                # 13 pantry fill
    Ls.append(rect_light((1.468, 3.432, 0.12), (0.03, -0.01, 0), (0, 0, 2.0), k(LSEAM, s['seam'] * (LSEAM_END if t > 41.0 else 1.0))))         # 14 seam spill (in the crack)
    for i, z in enumerate((0.60, 0.98, 1.34, 2.06)):                                                         # 15-18 pantry shelves
        Ls.append(rect_light((0.04, 4.87, z - 0.024), (0, 0.03, 0), (2.32, 0, 0), k(LLED, s['pled'][i])))
    Ls.append(spot_rect((1.71, 4.86, 2.025), (0, 0.11, -0.23), 0.05, k(LSPOT, s['spot']), 6.0))              # 19 jar spot
    Ls.append(rect_light((2.25, 3.62, 2.096), (0, 1.16, 0), (0.02, 0, 0), k(LLED, s['eled'])))              # 20 pantry east shelf
    Ls.append(rect_light((-0.3, -0.3, 3.2), (0, 5.5, 0), (3.0, 0, 0), k(LDOLL, s['doll'])))                 # 21 dollhouse fill
    Ls.append(rect_light((0.20, 1.24, 1.648), (0, 1.42, 0), (0.02, 0, 0), k(LLED, s['kshelf'])))            # 22 kitchen shelves
    return Ls


BLENDER = dict(
    exposure=-0.30,
    persistent=False,
    look='AgX - Medium High Contrast',
    separate=['backdrop', 'backdrop_dusk', 'snow', 'studio'],
    fill_lights=[1, 2, 3, 13, 21],
    wood_scale=(55.0, 1.6),
    bake_rect={'backdrop': (-7.0, 10.0, -3.0, 7.0), 'backdrop_dusk': (-7.0, 10.0, -3.0, 7.0)},
    bake_px={'backdrop': 0.008, 'backdrop_dusk': 0.008, 'floor': 0.0015},
    world=0.05,
)


# ------------------------------------------------------------------------------------------- column motion
AJ = 13.0       # the ajar angle (the clue)


def col_ang(t):
    """Fridge column angle (degrees, anticlockwise about the post)."""
    def seg(t, t0, t1, a0, a1, ease):
        return a0 + (a1 - a0) * ease(c01((t - t0) / (t1 - t0)))
    ein = lambda u: u ** 3
    if t < 1.95:
        return 0.0
    if t < 2.30:
        return seg(t, 1.95, 2.15, 0, 15, lambda u: eob(u, 1.2))
    if t < 2.45:
        return seg(t, 2.30, 2.45, 15, 0, ein)
    if t < 17.50:
        return 0.0
    if t < 18.28:
        return seg(t, 17.50, 17.90, 0, 30, eoc)
    if t < 25.12:
        return seg(t, 18.28, 18.73, 30, AJ, lambda u: eob(u, 0.8))
    if t < 25.42:
        return AJ + 15 * math.sin(math.pi * (t - 25.12) / 0.30)
    if t < 26.56:
        return AJ
    if t < 27.52:
        return seg(t, 26.56, 26.72, AJ, 0, ein)
    if t < 28.92:
        return seg(t, 27.52, 28.92, 0, 91.5, smooth)
    if t < 39.62:
        return seg(t, 28.92, 29.12, 91.5, 90.0, smooth)
    if t < 42.30:
        return seg(t, 39.62, 40.42, 90, 0, smooth)
    for t0, a in ((42.30, 16), (43.20, 20), (44.05, 25)):
        if t0 <= t < t0 + 0.42:
            u = (t - t0) / 0.40
            return a * math.sin(math.pi * c01(u)) ** 0.7
    return 0.0


def col_fly(t):
    """The hook: the column flies in from 1.10 m in front of its slot (0.04-0.28)."""
    if t < 0.04:
        return None
    u = c01((t - 0.04) / 0.24)
    off = np.array([0.0, -1.40, 0.06]) * (1 - u * u)
    if u >= 1:
        tau = t - 0.28
        off = np.array([0.0, 0.0, 0.006 * math.exp(-tau / 0.06) * abs(math.sin(math.pi * tau / 0.10))])
    return off


def col_matrix(t):
    off = col_fly(t)
    if off is None:
        off = np.zeros(3)
    return T(*off) @ about((*POST, 0.0), R('z', math.radians(col_ang(t))))


COL_PIECES = ['frcol', 'fr_in', 'fr_drawer', 'fr_door_w', 'fr_door_e']
LED_PIECES = ['ceil_led', 'wled0', 'wled1', 'wled2', 'eled', 'mini_led', 'niche_led', 'pled0', 'pled1', 'pled2', 'pled3',
              'pled_bins', 'jar_spot', 'pshelf_led', 'panel_on', 'garage_led', 'oven_lamp', 'jamb_led']


def rest_timeline():
    tl = Timeline(rk, FPS)
    hide = lambda t: (I4, False)
    tl.custom('clock', lambda t: (T(t, 0, 0), False))
    a = col_ang_rest()
    Mc = about((*POST, 0.0), R('z', math.radians(a)))
    for nm in COL_PIECES:
        tl.custom(nm, lambda t: (Mc, True))
    lit = os.environ.get('ROOM_LIT', '1') == '1'
    for nm in LED_PIECES:
        on = lit and nm not in ('garage_led', 'oven_lamp', 'jamb_led')
        if nm == 'jamb_led':
            on = a > 0.5
        if nm == 'panel_on':
            on = lit or a > 5
        tl.custom(nm, (lambda t: (I4, True)) if on else hide)
    if os.environ.get('ROOM_NOCEIL') == '1':
        for nm in ('ceil_k', 'ceil_p', 'ceil_led', 'panel_on'):
            tl.custom(nm, hide)
    for nm in ['bd_dusk', 'ck_r', 'ck_l'] + [f'ck{k}' for k in range(7)] + PAR.pieces + PARB.pieces + KID.pieces:
        tl.custom(nm, hide)
    return tl


def timeline():
    if REST:
        return rest_timeline()
    return story_timeline()


def music_cfg():
    return {"bpm": 120, "MUSIC": {"drop_at": 2.0, "riser": True,
                                  "chords": [[53, 57, 60, 64], [50, 53, 57, 60], [55, 59, 62, 65], [48, 52, 55, 60]],
                                  "roots": [41, 38, 43, 36], "pluck_bars": [13, 14], "hush": [[17.3, 19.9], [36.0, 37.4]]}}


# ------------------------------------------------------------------------------------------- figures: poses and walks
FR_POSES = dict(
    fr_carry=dict(sh_l=38, sh_l_out=10, elbow_l=88, sh_l_rot=-25, sh_r=10, elbow_r=10, sh_r_out=5),
    fr_press=dict(sh_r=62, sh_r_out=4, elbow_r=8, spine=6, neck=4, sh_l_out=5, elbow_l=8),
    fr_hands_hips=dict(sh_l=-30, sh_r=-30, sh_l_out=50, sh_r_out=50, sh_l_rot=-70, sh_r_rot=-70, elbow_l=110, elbow_r=110,
                       spine=-5, neck=8),
    fr_take=dict(sh_r=10, elbow_r=55, spine=8, neck=16, sh_l_out=5, elbow_l=8),
    fr_peek=dict(spine_side=-30, spine=4, neck=-4, sh_l=12, sh_l_out=10, elbow_l=20, sh_r=30, sh_r_out=6, elbow_r=60, hip_l_out=8),
    fr_shrug=dict(sh_l=28, sh_r=28, sh_l_out=34, sh_r_out=34, sh_l_rot=40, sh_r_rot=40, elbow_l=82, elbow_r=82, neck=10, spine=-2),
    fr_push=dict(sh_l=110, sh_r=110, elbow_l=30, elbow_r=30, spine=20, sh_l_out=10, sh_r_out=10, neck=-4, hip_l=7.5, hip_r=7.5),
    fr_lean=dict(spine=28, neck=-12, hip_l=18, hip_r=18, knee_l=8, knee_r=8, sh_l=46, sh_r=56, elbow_l=30, elbow_r=26),
    fr_startle=dict(sh_l=60, sh_r=60, sh_l_out=50, sh_r_out=50, sh_l_rot=30, sh_r_rot=30, elbow_l=70, elbow_r=70, spine=-10,
                    neck=-14, hip_l=10, hip_r=10, knee_l=16, knee_r=16),
    fr_press_kid=dict(sh_r=130, elbow_r=20, spine=30, sh_r_out=5, neck=-6, hip_l=9, hip_r=9, sh_l_out=5, elbow_l=8),
    fr_tug=dict(sh_r=120, elbow_r=10, neck=-20, sh_l_out=5, elbow_l=8),
    fr_bite=dict(sh_r=58, sh_r_out=14, sh_r_rot=-20, elbow_r=132, neck=6, sh_l=10, elbow_l=14),
    fr_hide_back=dict(sh_l=-60, sh_l_out=5, sh_l_rot=-30, elbow_l=70, sh_r=10, elbow_r=10),
    fr_offer=dict(sh_l=80, sh_l_out=6, elbow_l=18, spine=4, neck=-14, sh_r=8, elbow_r=12),
    fr_lean_back=dict(fg.POSES['stand'], spine=-6, neck=-10),
)


def fr_shoo(t):
    p = dict(FR_POSES['fr_carry'], sh_r=20, sh_r_out=78, sh_r_rot=85)
    p['elbow_r'] = 80 + 30 * math.sin(2 * math.pi * 2.5 * (t - 15.50))
    return p


def fr_wave(t):
    p = dict(fg.POSES['wave'])
    p['elbow_r'] = 90 + 15 * math.sin(2 * math.pi * 2.0 * (t - 39.20))
    return p


def fr_sneak(phase, amount=1.0):
    p = fg.walk_pose(phase, 0.6 * amount)
    q = dict(spine=12, neck=-6, sh_l=30, sh_r=30, elbow_l=70, elbow_r=70, ankle_l=-14, ankle_r=-14)
    return fg.lerp_pose(p, dict(p, **q), c01(amount))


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


# ------------------------------------------------------------------------------------------- timeline helpers
def door_ang(t):
    if t < 23.82:
        return 0.0
    if t < 24.95:
        return 88.0 * eoc((t - 23.82) / 0.26)
    if t < 25.07:
        u = (t - 24.95) / 0.12
        return 88.0 * (1 - u ** 3)
    return 0.0


def shelf_ang(t):
    if t < 31.74:
        return 0.0
    if t < 35.22:
        return 125.0 * smooth((t - 31.74) / 0.58)
    return 125.0 * (1 - eoc((t - 35.22) / 0.40))


def shelf_M(t):
    th = math.radians(shelf_ang(t))
    return T(0, -TS_L * math.sin(th), TS_L * (math.cos(th) - 1))


def bin_ang(k, t):
    to, tc = 33.60 + 0.08 * k, 34.80 + 0.08 * (4 - k)
    if t < to:
        return 0.0
    if t < tc:
        return 22.0 * eob((t - to) / 0.20, 1.0)
    return 22.0 * (1 - smooth((t - tc) / 0.18))


def in_overhead(t):
    return any(a <= t < b for a, b in OVERHEAD)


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


# ------------------------------------------------------------------------------------------- the story (45 s)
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

    tl.custom('clock', lambda t: (T(t, 0, 0), False))
    # ================= S1 (0-2.8): the hook, floor, carcasses, worktops, the twitch
    def colf(t):
        return col_matrix(t), col_fly(t) is not None
    for nm in ('frcol', 'fr_in', 'fr_drawer', 'collars'):
        tl.custom(nm, colf)
    tl.custom('fr_door_w', lambda t: (col_matrix(t) @ about((0.858, FY, 0), R('z', -math.radians(door_ang(t)))), t >= 0.04))
    tl.custom('fr_door_e', lambda t: (col_matrix(t) @ about((1.452, FY, 0), R('z', math.radians(door_ang(t)))), t >= 0.04))
    tl.custom('jamb_led', lambda t: (I4, t >= 0.04 and col_ang(t) > 0.5))
    ev(0.28, 'slam_deep', 1.0, 'deep'); ev(0.28, 'slam_clunk', 0.9, 'clunk')
    tl.custom('panel_on', lambda t: (I4, (t < 0.28 or t >= 27.52) and not in_overhead(t)))
    for nm in ('ceil_k', 'ceil_p'):
        tl.custom(nm, lambda t: (I4, not in_overhead(t)))
    tl.custom('ceil_led', lambda t: (I4, t >= 41.77 and not in_overhead(t)))
    order = [5, 6, 4, 7, 3, 8, 2, 9, 1, 10, 0, 11]
    for n, k in enumerate(order):
        t1 = 0.36 + 0.06 * (n // 2)
        drop(f'fl{k}', t1, 0.30, 0.35, 'tick' if n % 2 == 0 else 'none', dt=0.12, bounce_=0.04)
        if n % 2:
            tl.events.pop()
    tl.custom("floor_p", lambda t: (I4, True))
    # carcasses slide out of the side walls, south to north, both runs together
    W_UNITS = [('w1', ['w1_f']), ('w2', ['w2_f']), ('w3', []), ('w4', []), ('w5', ['w5_f'])]
    E_UNITS = [('e1', ['e1_f']), ('e2', ['e2_f']), ('e3', []), ('e4', ['e4_f']), ('e5', ['e5_f'])]
    SL = {}
    for k in range(5):
        t1 = 0.86 + 0.05 * k
        last = k == 4
        for (nm, kids), off in ((W_UNITS[k], (-0.62, 0, 0)), (E_UNITS[k], (0.62, 0, 0))):
            SL[nm] = tl.slide(nm, t1 - 0.16, t1, off, 0.8, 0.8 if last else 0.3, 'thud' if last else 'tick')
            for c_ in kids:
                tl.custom(c_, rides(SL[nm]))
        if not last:
            tl.events.pop()
    sOV = tl.slide('oven_tw', 1.10, 1.26, (-0.62, 0, 0), 0.8, 0.85, 'thud')
    tl.custom('niche_items', rides(sOV))
    kit.appear('niche_led', 41.62, None, sOV)
    drop('worktop_w', 1.50, 0.25, 0.7, 'clack'); drop('worktop_e', 1.66, 0.25, 0.7, 'clack')
    drop('plate', 1.72, 0.20, 0.4, 'tick'); fly('minishelf', 1.72, (0, -0.35, 0.05), 0.3, 'none'); drop('pegrail', 1.74, 0.20, 0.3, 'none')
    kit.appear('mini_led', 41.57)
    ev(1.95, 'twitch', 0.7, 'creak', dur=0.35); ev(2.50, 'latch1', 0.8, 'fr_latch')
    for j, t1 in enumerate((2.60, 2.67, 2.74)):
        drop(f'mjar{j}', t1, 0.25, 0.4, 'tink')
        ev(t1, f'mjar_n{j}', 0.5, 'pluck_step', note=j)
    sUE = tl.slide('up_e', 2.84, 2.98, (0.40, 0, 0), 0.8, 0.4, 'tick')
    # ================= S2 (3.1-5.96): hob, hood, upper, spice pull-out, wall shelves and jars
    drop('hob', 3.15, 0.20, 0.6, 'clack')
    tl.slide('hood', 3.30, 3.48, (-0.50, 0, 0), 0.8, 0.5, 'thud')
    tl.slide('up_w1', 3.55, 3.70, (-0.40, 0, 0), 0.8, 0.5, 'thud')
    fSP = kit.drawer('spice_po', 3.85, 4.48, (0.40, 0, 0), base=SL['w3'], out=0.20, shut=0.16)
    ev(3.85, 'spice_out', 0.5, 'zip', len=0.2); ev(4.64, 'spice_in', 0.6, 'thud')
    n = 0
    for k in range(2):
        for j in range(6):
            drop(f'spice{k}{j}', 4.10 + 0.025 * n, 0.20, 0.3, 'tink', parent=fSP, dt=0.10)
            n += 1
    for k in range(3):
        tl.slide(f'wsh{k}', 4.58 + 0.06 * k, 4.70 + 0.06 * k, (-0.26, 0, 0), 0.9, 0.5, 'clack')
        kit.appear(f'wled{k}', 41.42 + 0.05 * k)
    wj = sorted([(1.36 + 0.29 * j + (0.06 if k == 1 else 0.0), k, j) for k in range(3) for j in range(5)])
    for n, (y, k, j) in enumerate(wj):
        t1 = 4.90 + 0.06 * n
        drop(f'wjar{k}_{j}', t1, 0.22, 0.4, 'pluck_step', dt=0.12)
        tl.events[-1]['note'] = n % 10
    # ================= S3 (5.96-8.8): sink, tap, garage and its mugs, open shelf, aprons
    drop('sink', 6.01, 0.30, 0.6, 'thud'); drop('tap', 6.13, 0.20, 0.4, 'tink')
    drop('snow_sill', 6.26, 0.20, 0.3, 'tick')
    gF = drop('garage', 6.41, 0.30, 0.7, 'thud')
    drop('fruitbowl', 6.80, 0.28, 0.45, 'clink'); drop('crock', 6.96, 0.28, 0.45, 'clack')
    sES = tl.slide('eshelf', 6.47, 6.59, (0.28, 0, 0), 0.9, 0.5, 'clack')
    kit.appear('eled', 41.69, None, sES)
    kit.hinge('garage_flap', (2.01, 0, 1.52), 'y', lambda t: open_close(t, 7.16, 8.06, 100.0, out=0.25, shut=0.15), base=gF)
    ev(7.30, 'flap_up', 0.5, 'swish'); ev(8.21, 'flap_dn', 0.7, 'thud')
    kit.appear('garage_led', 7.16, 8.21, gF)
    for k in range(6):
        t1 = 7.46 + 0.08 * k
        fly(f'gmug{k}', t1, (-0.45, 0, 0.12), 0.35, 'clink', dt=0.16, arc=0.10)
        ev(t1, f'gmug_n{k}', 0.4, 'pluck_step', note=k)
    fly('kettle', 7.91, (-0.45, 0, 0.12), 0.4, 'clink', dt=0.16, arc=0.10)
    fly('cocoa', 7.98, (-0.45, 0, 0.12), 0.4, 'tink', dt=0.16, arc=0.10)
    fly('apron0', 8.26, (0, -0.35, 0.10), 0.4, 'swish', dt=0.18); fly('apron1', 8.36, (0, -0.35, 0.10), 0.4, 'swish', dt=0.18)
    for j in range(4):
        drop(f'ejar{j}', 8.43 + 0.045 * j, 0.20, 0.35, 'tink', parent=sES)
    # ================= S4 (9.1-11.7): baking drawer, mixer, cutter drawer, oven, rolling pin, the cookie jar
    fBK = kit.drawer('bake_dr', 9.15, 9.62, (0.40, 0, 0), base=SL['w4'], out=0.20, shut=0.15)
    ev(9.15, 'bake_out', 0.5, 'zip', len=0.2); ev(9.77, 'bake_in', 0.6, 'thud')
    drop('bakeware', 9.40, 0.22, 0.4, 'clink', parent=fBK)
    drop('mixer', 9.66, 0.30, 0.8, 'clunk'); drop('mixer_bowl', 9.80, 0.25, 0.5, 'clink')
    fCD = kit.drawer('cut_dr', 9.95, 10.75, (0.40, 0, 0), base=SL['w5'], out=0.20, shut=0.15)
    ev(9.95, 'cut_out', 0.5, 'zip', len=0.15); ev(10.90, 'cut_in', 0.5, 'thud')
    for k in range(6):
        t1 = 10.20 + 0.08 * k
        drop(f'cutter{k}', t1, 0.25, 0.35, 'pluck_step', parent=fCD, dt=0.12)
        tl.events[-1]['note'] = k
    oven_ang = lambda t: open_close(t, 10.90, 11.20, 90.0, out=0.16, shut=0.10, k=0.4) + open_close(t, 12.40, 13.70, 90.0, out=0.22, shut=0.10, k=0.4)
    kit.hinge('oven_door', (0.60, 0, 0.90), 'y', oven_ang, base=sOV)
    ev(10.90, 'oven_light', 0.5, 'bip'); ev(11.30, 'oven_shut1', 0.5, 'thud')
    kit.appear('oven_lamp', 10.90, 13.80, sOV)

    def tray(t):
        if t < 11.05:
            return I4, False
        if t < 11.20:
            return T(0.55 * (1 - eoc((t - 11.05) / 0.15)), 0, 0), True
        x = 0.0
        if 12.65 <= t < 13.68:
            x = 0.28 * eob((t - 12.65) / 0.18, 0.8)
        elif 13.68 <= t < 13.80:
            x = 0.28 * (1 - smooth((t - 13.68) / 0.10))
        return T(x, 0, 0), True
    tl.custom('oven_tray', tray)
    ev(11.20, 'tray_in', 0.35, 'zip', len=0.12); ev(12.65, 'tray_out', 0.4, 'zip', len=0.15); ev(13.80, 'oven_shut2', 0.6, 'thud')
    ev(12.40, 'oven_creak', 0.4, 'creak', dur=0.2); ev(12.42, 'oven_bip', 0.4, 'bip')

    def rpin(t):
        if t < 10.95:
            return I4, False
        u = c01((t - 10.95) / 0.30)
        dx = 0.42 * (1 - eoc(u))
        ang = dx / 0.026
        c = np.array([0.17, 2.18, WZ + 0.026])
        return T(dx, 0, 0) @ about(c, R('y', ang)), True
    tl.custom('rpin', rpin)
    ev(11.25, 'rpin', 0.5, 'roll')
    JREF = np.array([0.48, 2.40, WZ])
    ev(11.35, 'jar_land', 0.6, 'clink'); ev(11.35, 'jar_note', 0.7, 'pluck', note=79)
    ev(11.47, 'lid_land', 0.4, 'tick')

    # ================= figures
    par = Actor(PAR, (1.20, -0.40, 0.0))
    CARRY = FR_POSES['fr_carry']
    carry_gait = walk_with({k: v for k, v in CARRY.items() if k.startswith(('sh_', 'elbow_'))})
    par.walk([(1.20, -0.40), (1.15, 1.20), (0.95, 2.00)], 10.10, 12.30, end_yaw=-60)
    par.turn(13.90, 14.10, -90).to(14.20, 14.35, CARRY)
    par.turn(15.25, 15.45, 180).fn(15.50, 16.10, fr_shoo).to(16.10, 16.22, CARRY)
    par.walk([(0.95, 2.00), (1.445, 2.83)], 16.45, 17.25, end_yaw=0, gait=carry_gait)
    par.to(17.36, 17.46, dict(CARRY, sh_r=62, sh_r_out=4, elbow_r=8, spine=6, neck=4)).to(17.50, 17.60, CARRY)
    par.walk([(1.445, 2.83), (1.45, 3.02)], 17.95, 18.20, gait=carry_gait, end_yaw=0, turn=0.1)
    par.show(10.10, 18.20)
    ev(17.44, 'press1', 0.6, 'click'); ev(17.50, 'hum1', 0.5, 'hum', dur=0.4); ev(17.50, 'crack', 0.6, 'creak', dur=0.35)
    parb = Actor(PARB, (1.445, 2.83, 0.0), FR_POSES['fr_press'])
    parb.to(18.24, 18.36, 'stand').turn(18.30, 18.50, 187)
    parb.walk([(1.445, 2.83), (1.30, 1.60)], 18.50, 19.20)
    parb.put(25.0, (1.20, -0.40, 0.0))
    parb.walk([(1.20, -0.40), (1.22, 2.60), (1.25, 3.40), (1.347, 3.657)], 33.20, 36.40, end_yaw=-8)
    parb.to(36.44, 36.66, FR_POSES['fr_hands_hips']).to(37.10, 37.25, FR_POSES['fr_take'])
    parb.to(37.50, 37.60, FR_POSES['fr_bite']).to(37.62, 37.80, 'stand')
    parb.walk([(1.347, 3.657), (1.55, 4.10), (1.68, 4.58)], 38.30, 39.30, end_yaw=45)
    parb.to(39.34, 39.46, FR_POSES['fr_press']).to(39.56, 39.75, 'stand')
    parb.show(18.20, 19.92).show(33.20, 40.90)
    ev(18.28, 'hum2', 0.5, 'hum', dur=0.45); ev(18.73, 'half_latch', 0.6, 'pip')
    ev(36.44, 'bwomp2', 0.6, 'bwomp'); ev(37.55, 'crunch3', 0.6, 'fr_crunch'); ev(39.46, 'press_in', 0.6, 'click')
    ev(39.62, 'hum_shut', 0.5, 'hum', dur=0.8); ev(40.52, 'latch_shut', 0.8, 'fr_latch')

    kid = Actor(KID, (1.72, -0.22, 0.0))
    kid.to(15.00, 15.30, FR_POSES['fr_peek']).to(15.95, 16.10, 'stand')
    kid.walk([(1.72, -0.22), (1.90, -0.30)], 15.95, 16.25, face=0)
    kid.put(18.00, (1.20, 0.05, 0.0))
    kid.walk([(1.20, 0.05), (1.05, 1.05)], 19.96, 20.86, end_yaw=90, gait=fr_sneak)
    kid.to(21.10, 21.20, FR_POSES['fr_shrug']).to(21.30, 21.42, 'stand')
    kid.walk([(1.05, 1.05), (0.95, 1.45)], 21.62, 21.88, face=90)
    kid.to(22.00, 22.12, 'crouch').to(22.20, 22.32, 'stand')
    kid.to(22.38, 22.45, FR_POSES['fr_shrug']).to(22.52, 22.62, 'stand')
    kid.walk([(0.95, 1.45), (1.30, 2.30), (1.155, 2.98)], 22.66, 23.66, end_yaw=0, stride=0.55)
    kid.to(23.72, 23.84, FR_POSES['fr_push']).to(23.90, 24.10, 'stand')
    kid.to(24.12, 24.30, FR_POSES['fr_lean']).to(24.72, 24.86, 'stand').to(24.88, 24.98, FR_POSES['fr_push'])
    kid.to(25.18, 25.28, FR_POSES['fr_startle'])
    kid.walk([(1.155, 2.98), (1.17, 2.88)], 25.20, 25.38, face=0, ramp=0.05)
    kid.to(25.42, 25.56, 'stand')
    kid.walk([(1.17, 2.88), (1.55, 2.91)], 25.72, 26.06, face=0)
    kid.to(26.10, 26.22, FR_POSES['fr_press_kid']).to(26.28, 26.40, 'stand')
    kid.to(26.72, 26.90, FR_POSES['fr_lean_back'])
    kid.walk([(1.55, 2.91), (1.22, 3.30), (1.25, 3.62), (1.52, 4.10), (1.60, 4.50)], 29.15, 30.62, end_yaw=0)
    kid.to(30.66, 30.90, 'reach_up').to(31.10, 31.30, 'stand')
    kid.to(31.50, 31.62, FR_POSES['fr_tug']).to(31.62, 31.77, dict(FR_POSES['fr_tug'], sh_r=70))
    kid.walk([(1.60, 4.50), (1.71, 4.20)], 31.78, 32.08, face=0, ramp=0.1)
    kid.to(32.10, 32.25, 'stand')
    kid.to(32.50, 32.66, FR_POSES['fr_push'])
    HOLD2 = dict(sh_l=40, sh_r=40, elbow_l=60, elbow_r=60, sh_l_out=12, sh_r_out=12)
    kid.to(32.70, 32.84, HOLD2)
    kid.walk([(1.71, 4.20), (1.30, 4.40)], 32.96, 33.36, end_yaw=150, gait=walk_with(HOLD2))
    kid.to(33.36, 33.48, dict(FR_POSES['fr_bite'], sh_l=40, elbow_l=60, sh_l_out=12)).to(33.56, 33.72, HOLD2)
    kid.to(34.49, 34.61, dict(FR_POSES['fr_bite'], sh_l=40, elbow_l=60, sh_l_out=12)).to(34.70, 34.86, dict(HOLD2, sh_r=8, elbow_r=10, sh_r_out=5))
    kid.turn(35.80, 36.00, 172)
    kid.to(36.00, 36.16, FR_POSES['fr_hide_back']).to(37.00, 37.20, FR_POSES['fr_offer']).to(37.32, 37.50, 'stand')
    kid.walk([(1.30, 4.40), (1.34, 4.71)], 38.24, 38.84, face=185)
    kid.fn(39.20, 40.20, fr_wave, blend=0.15).to(40.20, 40.40, 'stand')
    kid.show(14.96, 16.30).show(19.92, 40.90)
    kid.floor_fn = lambda t: 0.05 * math.sin(math.pi * c01((t - 25.22) / 0.14))
    ev(15.05, 'peek', 0.5, 'pip'); ev(15.60, 'flap1', 0.2, 'tick'); ev(16.00, 'flap2', 0.2, 'tick'); ev(15.95, 'bwomp1', 0.6, 'bwomp')
    ev(19.96, 'sneak', 0.4, 'pip')
    ev(21.20, 'shrug1', 0.5, 'pip'); ev(22.45, 'shrug2', 0.5, 'pip')
    ev(23.80, 'touch', 0.5, 'click'); ev(23.84, 'fr_light', 0.4, 'bip'); ev(23.84, 'doors_open', 0.4, 'swish')
    ev(25.07, 'doors_slam', 0.6, 'thud'); ev(25.12, 'rock', 0.6, 'creak', dur=0.3); ev(25.20, 'jump', 0.6, 'boing')
    ev(26.20, 'press_kid', 0.6, 'click'); ev(26.72, 'latch2', 0.9, 'fr_latch')
    ev(30.70, 'reach', 0.4, 'pip'); ev(31.62, 'tug', 0.5, 'click'); ev(31.74, 'shelf_dn', 0.4, 'swish')
    ev(32.32, 'shelf_dn_c', 0.5, 'clunk'); ev(32.66, 'lid_off', 0.4, 'clink'); ev(32.84, 'cookies', 0.4, 'tick')
    ev(33.42, 'crunch1', 0.6, 'fr_crunch'); ev(34.55, 'crunch2', 0.6, 'fr_crunch')
    ev(35.85, 'turn', 0.4, 'pip'); ev(36.08, 'hide', 0.15, 'swish'); ev(37.10, 'offer', 0.4, 'pip'); ev(37.32, 'take', 0.4, 'pip')
    for a in (par, parb, kid):
        a.animate(tl)
    ACT.update(par=par, parb=parb, kid=kid)

    # ================= the cookie jar, lid, cookies
    def jar(t):
        if t < 11.20:
            return I4, False
        if t < 11.35:
            u = (t - 11.20) / 0.15
            return T(0, 0, 0.35 * (1 - u * u)), True
        if t < 14.20:
            return T(0, 0, bounce(t - 11.35)), True
        if t < 18.20:
            Mf, p = par.forearm(min(t, 14.35), 'l', 0.55)
            tgt = p + np.array([0, 0, -0.10])
            if t < 14.35:
                return T(*hop_path(JREF, tgt, (t - 14.20) / 0.15, 0.10) - JREF), True
            Mf, p = par.forearm(t, 'l', 0.55)
            yaw = math.radians(par.at(t)[2])
            return T(*(p + np.array([0, 0, -0.10]) - JREF)) @ about(JREF, R('z', -yaw)), True
        if t < 26.72:
            return I4, False
        return shelf_M(t) @ T(*(np.array(CJ) - JREF)), True
    tl.custom('cjar', jar)
    LREF = JREF + np.array([0, 0, 0.17])
    beside0 = np.array([0.40, 2.62, WZ])

    def lid(t):
        if t < 11.35:
            return I4, False
        if t < 11.47:
            u = (t - 11.35) / 0.12
            return T(*(beside0 - LREF + np.array([0, 0, 0.25 * (1 - u * u)]))), True
        if t < 13.46:
            return T(*(beside0 - LREF + np.array([0, 0, bounce(t - 11.47)]))), True
        Mj, vj = jar(t)
        if t < 13.58:
            on = (Mj @ np.array([*LREF, 1.0]))[:3]
            return T(*(hop_path(beside0, on, (t - 13.46) / 0.12, 0.12) - LREF)), True
        if 32.50 <= t < 35.10:
            off = (shelf_M(t) @ np.array([1.56, 4.97, 1.70, 1.0]))[:3]
            if t < 32.66:
                on = (shelf_M(t) @ np.array([*(np.array(CJ) + [0, 0, 0.17]), 1.0]))[:3]
                return T(*(hop_path(on, off, (t - 32.50) / 0.16, 0.10) - LREF)), True
            return T(*(off - LREF)), True
        if 35.10 <= t < 35.22:
            off = (shelf_M(t) @ np.array([1.56, 4.97, 1.70, 1.0]))[:3]
            on = (Mj @ np.array([*LREF, 1.0]))[:3]
            return T(*(hop_path(off, on, (t - 35.10) / 0.12, 0.10) - LREF)), True
        return Mj, vj
    tl.custom('cjar_lid', lid)
    ev(13.58, 'lid_on', 0.4, 'clink'); ev(14.28, 'jar_up', 0.4, 'clink'); ev(35.22, 'lid_back', 0.4, 'clink')
    mouth = JREF + np.array([0, 0, 0.17])
    for k in range(7):
        ref = tl.cen[f'ck{k}']
        th = 12.90 + 0.085 * k

        def ck(t, ref=ref, th=th):
            if t < 11.05 or t >= th + 0.14:
                return I4, False
            Mt, _ = tray(t)
            if t < th:
                return Mt, True
            a = (tray(th)[0] @ np.array([*ref, 1.0]))[:3]
            p = hop_path(a, mouth + np.array([0, 0, 0.02]), (t - th) / 0.14, 0.16)
            return T(*(p - ref)), True
        tl.custom(f'ck{k}', ck)
        ev(th + 0.14, f'ck_n{k}', 0.45, 'pluck_step', note=k)
    CKREF = np.array([0.48, 2.40, WZ + 0.306])

    def cookie(side):
        def f(t):
            if t < 32.70:
                return I4, False
            jm = (shelf_M(t) @ np.array([*(np.array(CJ) + [0, 0, 0.17]), 1.0]))[:3]
            if t < 32.84:
                h = kid.hand(32.84, side)
                return T(*(hop_path(jm, h, (t - 32.70) / 0.14, 0.10) - CKREF)), True
            if side == 'l' and t >= 37.32:
                h = parb.hand(t, 'r')
                sc = 0.6 if t >= 37.55 else 1.0
                return T(*(h - CKREF)) @ about(CKREF, S(sc, sc, sc)), t < 40.90
            h = kid.hand(t, side)
            sc = 1.0
            if side == 'r':
                if t >= 34.55:
                    return I4, False
                if t >= 33.42:
                    sc = 0.6
            yaw = math.radians(kid.at(t)[2])
            return T(*(h - CKREF)) @ about(CKREF, R('z', -yaw) @ R('x', math.pi / 2) @ S(sc, sc, sc)), t < 40.90
        return f
    tl.custom('ck_r', cookie('r')); tl.custom('ck_l', cookie('l'))

    # ================= the pantry (appears unseen at 3.0) and its storage
    for nm in ('north_unit', 'counter', 'pshelf', 'inplate', 'tray_rack', 'cocoa_st', 'pjar0', 'pjar1', 'pjar2', 'pjar3'):
        kit.appear(nm, 0.0)
    for k in range(5):
        kit.hinge(f'bin{k}', (0, 4.84, 0.10), 'x', lambda t, k=k: bin_ang(k, t), t_appear=0.0)
        ev(33.80 + 0.08 * k, f'bin_o{k}', 0.35, 'tick'); ev(33.80 + 0.08 * k, f'bin_n{k}', 0.4, 'pluck_step', note=9 - k)
        ev(34.98 + 0.08 * (4 - k), f'bin_c{k}', 0.35, 'tick')
    fA = kit.drawer('cdrawA', 34.12, 35.05, (-0.36, 0, 0), out=0.20, shut=0.15, t_appear=0.0)
    fB = kit.drawer('cdrawB', 34.26, 34.95, (-0.36, 0, 0), out=0.20, shut=0.15, t_appear=0.0)
    tl.custom('tins', rides(fA)); tl.custom("canisters", rides(fB))
    ev(34.12, 'cdA', 0.4, 'zip', len=0.15); ev(34.26, 'cdB', 0.4, 'zip', len=0.15)
    ev(35.10, 'cdB_in', 0.4, 'thud'); ev(35.20, 'cdA_in', 0.4, 'thud')
    tl.custom('treat_shelf', lambda t: (shelf_M(t), True))
    for i, dy in enumerate((-0.05, 0.05)):
        pv = (0, TS_PIV[0] + dy, TS_PIV[1])
        tl.custom(f'tarm{i}', lambda t, pv=pv: (about(pv, R("x", math.radians(shelf_ang(t)))), True))
    ev(35.22, 'shelf_up', 0.4, 'swish'); ev(35.62, 'shelf_up_c', 0.5, 'clunk')
    kit.appear('pled_bins', 27.66); kit.appear('pled0', 27.80); kit.appear('pled1', 27.94); kit.appear('pled2', 28.01)
    kit.appear('pled3', 28.08); kit.appear('pshelf_led', 28.22); kit.appear('jar_spot', 28.36)
    # ================= the wow and the rest of the sounds
    ev(27.52, 'hum_wow', 0.6, 'hum', dur=1.4); ev(28.90, 'roll_wow', 0.6, 'roll')
    for i, tt in enumerate((27.66, 27.80, 27.94, 28.08)):
        ev(tt, f'led_n{i}', 0.5, 'pluck_step', note=5 + i)
    ev(28.22, 'led_n4', 0.5, 'pluck_step', note=9); ev(28.36, 'spot', 0.6, 'chime')
    ev(28.92, 'wow_clunk', 0.9, 'clunk'); ev(28.92, 'wow_deep', 0.7, 'deep')
    # bowls drawer and under-sink pull-out (search 1 and 2)
    fBD = kit.drawer('bowl_dr', 20.92, 21.70, (-0.45, 0, 0), base=SL['e2'], out=0.20, shut=0.14)
    tl.custom('bowls', rides(fBD))
    ev(20.92, 'bowls_out', 0.5, 'zip', len=0.2); ev(21.84, 'bowls_in', 0.6, 'thud')
    kit.drawer('sink_po', 21.92, 22.78, (-0.45, 0, 0), base=SL['e3'], out=0.22, shut=0.14)
    ev(21.92, 'sink_out', 0.5, 'scrape', len=0.25); ev(22.92, 'sink_in', 0.6, 'thud')
    # ================= S16-S17: dusk, the lights ripple on, the twitches
    kit.appear('bd_day', 0.0, 39.60); kit.appear('bd_dusk', 39.60)
    ev(41.32, 'lights_on', 0.8, 'chime')
    for i in range(6):
        ev(41.32 + 0.09 * i, f'ripple{i}', 0.4, 'pluck_step', note=i)
    ev(41.77, 'ceiling_on', 0.6, 'chime2')
    for t0, g in ((42.30, 0.3), (43.20, 0.3), (44.05, 0.3)):
        ev(t0, f'tw{t0}', g, 'creak', dur=0.3); ev(t0 + 0.12, f'cr{t0}', 0.35, 'fr_crunch', muffle=True)
    ev(44.50, 'latch_soft', 0.3, 'fr_latch')
    return tl


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(out, exist_ok=True)
    build()
    rk.write_scene(os.path.join(out, 'scene.bin'))
    json.dump(music_cfg(), open(os.path.join(out, 'music.json'), 'w'))
    dur = (len(os.environ['ROOM_ST'].split(',')) if os.environ.get('ROOM_ST') else len(HOLDS_T)) if REST else DUR
    timeline().export(dur, camera, lights, out)
