"""Why Does This Billboard Have a Chimney? (V19): a narrated explainer, 41.8 s, realism kit, a hidden tiny cabin.

A big roadside billboard (an original abstract picture: a huge soft sun over rolling hills, no letters) stands on one
thick pale-grey steel column by a country road, on a cut block of spring fields. Behind the picture hides a steel box
cabin: a ladder inside the column climbs to a floor hatch; insulated walls clad in light oak planks; a dusty-blue round
wood stove whose flue is the chimney poking out above the billboard; the painted sun is a fine mesh window (solid from
the road, see-through from inside); a fold-down wall bed with shelves and cubbies, bench drawers and a tiny kitchen.

Beats (the voice sets the seconds, see VO):
 1 hook: smoke ring puffs out of the chimney at the lens; fast pull back to the billboard by the road
 2 rewind: empty field; the column drops in, the girder and panel land, the picture unrolls, a car passes
 3 x-ray: the picture fades; the steel box frame builds behind it, then the skins
 4 the column cut open: rungs pop up inside; she climbs; pushes the hatch open into the empty box
 5 money shot (roof off): insulation panels drop in one by one; light oak planks clad the walls and floor
 6 the bench and the stove drop in; the chimney telescopes up above the billboard; she lights the fire
 7 from the road the sun is solid; from inside it is a fine mesh you can see out of; from the road again: solid
 8 the wall bed folds down; books, cubbies, bench drawers
 9 the tiny kitchen: base, stone top, sink, hob, shelves of jars and mugs, a drawer, pegs
10 payoff: the roof-off cabin from above; her with a mug by the stove; the billboard wide with chimney smoke

Units: metres. x = east, y = north, z = up. Ground top z = 0; the picture faces south (-y), the road runs along x.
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
from roomkit import (srgb, mat, add, box, lathe, tube, ellipsoid, rbox, T, S, R, about, xform, rect_light, spot_rect)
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
WORK = os.path.join(HERE, '..', '..', '.render', 'billboard_cabin')

FPS = 25
DUR = 41.8 if not REST else 32.0
BPM = 120.0
CAPTIONS = []                                    # no on-screen text
I4 = np.eye(4)

# ------------------------------------------------------------------------------------------- the site
BX0, BX1, BY0, BY1, BZ = -15.0, 15.0, -14.0, 9.0, -1.6     # the cut block (ground top at 0)
RY0, RY1 = -10.2, -6.6                          # the road
FENCE_Y = -5.4
CX, CY, CR, CRI = 0.0, 1.3, 0.60, 0.56           # the column (outer, inner radius)
COL_TOP = 4.80
PX0, PX1, PZ0, PZ1 = -4.0, 4.0, 4.90, 7.90       # the picture panel with its frame
PF = 0.08                                        # frame strip width
PY0, PY1 = -0.10, -0.04                          # picture board front and back faces
SUN = (-0.55, 6.52, 0.62)                        # the painted sun = the mesh window (x, z, r)
# the steel box behind the picture (outer), its layers and the inner faces
XB0, XB1, YB0, YB1, ZB0, ZB1 = -3.50, 3.50, -0.035, 2.56, 5.00, 7.80
SK = 0.01                                        # skin
LAYER = 0.15                                     # frame and insulation layer (thick insulation)
PLK = 0.022                                      # planks
XI0, XI1 = XB0 + SK + LAYER + PLK, XB1 - SK - LAYER - PLK     # -3.368, 3.368
YI0 = YB0 + LAYER + PLK                          # 0.087 (the front wall has no skin: the picture board is it)
YI1 = YB1 - SK - LAYER - PLK                     # 2.428
FZ = 5.27                                        # floor top
CZ = ZB1 - SK - LAYER - PLK                      # 7.668 ceiling
HATCH = (-0.40, 0.40, 1.05, 1.85)                # floor hatch x0, x1, y0, y1 (hinge on the west edge)
SKY = (-2.00, -1.20, 0.70, 1.50)                 # the skylight (x0, x1, y0, y1)
LAD_Y = 1.78                                     # ladder rungs inside the column (north side of the bore)
RUNG_Z = [0.35 + 0.31 * k for k in range(16)]
STOVE = (0.75, 0.50)
BENCH = (-2.40, 0.30, YI0, 0.56, FZ + 0.44)       # x0, x1, y0, y1, seat top
SUN_AZ, SUN_EL = 150.0, 48.0
_sd = np.array([math.sin(math.radians(SUN_AZ)) * math.cos(math.radians(SUN_EL)),
                math.cos(math.radians(SUN_AZ)) * math.cos(math.radians(SUN_EL)), math.sin(math.radians(SUN_EL))])
SUN_DIR = -_sd                                   # the direction the sunlight travels
HDRI = 'kloofendal_48d_partly_cloudy_puresky'
DUSTY = (110, 138, 166)
SAGE = (134, 170, 138)
BUTTER = (238, 208, 122)
CORAL = (226, 136, 112)
WHITE = (242, 242, 238)
GREEN = (64, 114, 50)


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
    add(name, quad((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), (0, 0, 1 if up else -1)), m)


def card(inst, m, s=1.0):
    add(inst, (np.array([[[-0.5 * s, 0, -0.5 * s], [0.5 * s, 0, -0.5 * s], [0.5 * s, 0, 0.5 * s]],
                         [[-0.5 * s, 0, -0.5 * s], [0.5 * s, 0, 0.5 * s], [-0.5 * s, 0, 0.5 * s]]]),
               np.array([[[0, -1.0, 0]] * 3] * 2)), m)


def holed_face(x0, x1, z0, z1, cx, cz, r, y, n_out, n=72):
    """A y-facing rectangle (x0..x1, z0..z1 at y) with a round hole (cx, cz, r): a quad strip from the circle out to the
    rectangle along rays from the centre (the four corners are rays too)."""
    angs = list(np.linspace(0, 2 * math.pi, n, endpoint=False))
    for (px, pz) in ((x1, z1), (x0, z1), (x0, z0), (x1, z0)):
        angs.append(math.atan2(pz - cz, px - cx) % (2 * math.pi))
    angs = sorted(set(round(a, 9) for a in angs))
    def hit(a):
        dx, dz = math.cos(a), math.sin(a)
        ts = []
        if abs(dx) > 1e-9:
            ts += [(x1 - cx) / dx, (x0 - cx) / dx]
        if abs(dz) > 1e-9:
            ts += [(z1 - cz) / dz, (z0 - cz) / dz]
        t = min(v for v in ts if v > 0)
        return (cx + t * dx, cz + t * dz)
    tris = []
    for a, b in zip(angs, angs[1:] + [angs[0] + 2 * math.pi]):
        p0 = (cx + r * math.cos(a), cz + r * math.sin(a)); p1 = (cx + r * math.cos(b), cz + r * math.sin(b))
        q0, q1 = hit(a), hit(b % (2 * math.pi))
        A, B, C, D = [(p[0], y, p[1]) for p in (p0, p1, q1, q0)]
        tris += [(A, B, C), (A, C, D)]
    return oriented((np.array(tris, float), None), n_out)


def ring_y(cx, cz, r, y0, y1, n_in, n=72):
    """The inside of a round hole through a wall from y0 to y1 (normals pointing to the centre if n_in)."""
    a = np.linspace(0, 2 * math.pi, n + 1)
    tris, nrm = [], []
    for p, q in zip(a, a[1:]):
        A = (cx + r * math.cos(p), y0, cz + r * math.sin(p)); B = (cx + r * math.cos(q), y0, cz + r * math.sin(q))
        C = (B[0], y1, B[2]); D = (A[0], y1, A[2])
        for tri in ((A, B, C), (A, C, D)):
            P = np.array(tri)
            fn = np.cross(P[1] - P[0], P[2] - P[0])
            cen = P.mean(0) - np.array([cx, P.mean(0)[1], cz])
            want = -cen if n_in else cen
            if fn @ want < 0:
                P = P[[0, 2, 1]]
            tris.append(P)
            nn = np.array([-(P.mean(0)[0] - cx), 0, -(P.mean(0)[2] - cz)]) * (1 if n_in else -1)
            nrm.append(np.tile(nn / (np.linalg.norm(nn) + 1e-9), (3, 1)))
    return np.array(tris), np.array(nrm)


def box_hole(name, x0, x1, y0, y1, z0, z1, hole, m):
    """A box (z-slab) with a rectangular hole through it: four boxes around the hole (x0h, x1h, y0h, y1h)."""
    hx0, hx1, hy0, hy1 = hole
    add(name, box(x0, y0, z0, x1, hy0, z1), m)
    add(name, box(x0, hy1, z0, x1, y1, z1), m)
    add(name, box(x0, hy0, z0, hx0, hy1, z1), m)
    add(name, box(hx1, hy0, z0, x1, hy1, z1), m)


def half_tube(name, cx, cy, r, z0, z1, a0, a1, m, inward=False, n=40):
    """A vertical cylinder surface from angle a0 to a1 (0 = +x, counter-clockwise)."""
    a = np.linspace(a0, a1, n + 1)
    tris, nrm = [], []
    for p, q in zip(a, a[1:]):
        A = (cx + r * math.cos(p), cy + r * math.sin(p), z0); B = (cx + r * math.cos(q), cy + r * math.sin(q), z0)
        C = (B[0], B[1], z1); D = (A[0], A[1], z1)
        mid = 0.5 * (p + q)
        nn = np.array([math.cos(mid), math.sin(mid), 0.0]) * (-1 if inward else 1)
        for tri in ((A, B, C), (A, C, D)):
            P = np.array(tri)
            if np.cross(P[1] - P[0], P[2] - P[0]) @ nn < 0:
                P = P[[0, 2, 1]]
            tris.append(P); nrm.append(np.tile(nn, (3, 1)))
    add(name, (np.array(tris), np.array(nrm)), m)


def annulus(name, cx, cy, r0, r1, z, m, up=True, a0=0.0, a1=2 * math.pi, n=40):
    a = np.linspace(a0, a1, n + 1)
    tris = []
    for p, q in zip(a, a[1:]):
        A = (cx + r0 * math.cos(p), cy + r0 * math.sin(p), z); B = (cx + r1 * math.cos(p), cy + r1 * math.sin(p), z)
        C = (cx + r1 * math.cos(q), cy + r1 * math.sin(q), z); D = (cx + r0 * math.cos(q), cy + r0 * math.sin(q), z)
        tris += [(A, B, C), (A, C, D)]
    add(name, oriented((np.array(tris, float), None), (0, 0, 1 if up else -1)), m)


def disc_y(name, cx, cz, r, y, m, n_out, n=72):
    a = np.linspace(0, 2 * math.pi, n + 1)
    tris = [((cx, y, cz), (cx + r * math.cos(p), y, cz + r * math.sin(p)), (cx + r * math.cos(q), y, cz + r * math.sin(q)))
            for p, q in zip(a, a[1:])]
    add(name, oriented((np.array(tris, float), None), n_out), m)


# ------------------------------------------------------------------------------------------- the picture (an image)
def make_picture(path, W=2048, H=768):
    """The billboard's picture: a huge soft butter sun over rolling hills (sage, dusty blue, white). Shapes only."""
    import cv2
    u = (np.arange(W) + 0.5) / W
    v = (np.arange(H) + 0.5) / H
    U, V = np.meshgrid(u, v[::-1])                  # V = 0 at the bottom
    X = PX0 + PF + U * (PX1 - PX0 - 2 * PF)
    Z = PZ0 + PF + V * (PZ1 - PZ0 - 2 * PF)
    top = np.array([128, 182, 232.0]); hor = np.array([226, 238, 246.0])
    g = np.clip((Z - 5.9) / 2.0, 0, 1)[..., None]
    img = hor * (1 - g) + top * g
    d = np.hypot(X - SUN[0], Z - SUN[1])
    halo = np.exp(-np.clip(d - SUN[2], 0, None) / 0.45)[..., None]
    img = img * (1 - 0.55 * halo) + np.array([252, 238, 196.0]) * 0.55 * halo
    sun = np.clip((SUN[2] - d) / 0.012 + 0.5, 0, 1)[..., None]
    img = img * (1 - sun) + np.array([248, 200, 84.0]) * sun
    hills = [(5.78, 0.20, 0.55, 0.9, (112, 148, 196)), (5.50, 0.22, 0.42, 2.3, (120, 176, 124)),
             (5.28, 0.16, 0.60, 4.1, (246, 246, 242)), (5.18, 0.20, 0.36, 5.2, (78, 138, 96))]
    for zb, amp, fr, ph_, col in hills:
        zc = zb + amp * np.sin(fr * X + ph_) + 0.5 * amp * np.sin(2.3 * fr * X + 1.7 * ph_)
        m_ = np.clip((zc - Z) / 0.010 + 0.5, 0, 1)[..., None]
        img = img * (1 - m_) + np.array(col, float) * m_
    img = np.clip(img, 0, 255).astype(np.uint8)
    cv2.imwrite(path, img[..., ::-1])
    return path


# ------------------------------------------------------------------------------------------- materials
def materials():
    mat('grass', tex=3, col=srgb(108, 168, 80), p=(0.10,))
    mat('base', tex=3, col=srgb(122, 176, 92), p=(0.08,))
    mat('field2', tex=3, col=srgb(150, 188, 104), p=(0.08,))
    mat('topsoil', tex=3, col=srgb(196, 176, 146), p=(0.06,))
    mat('subsoil', tex=3, col=srgb(224, 212, 188), p=(0.08,))
    mat('gravel', tex=3, col=srgb(204, 204, 200), p=(0.12,))
    mat('asph_sec', col=srgb(132, 134, 138), rough=0.9)
    mat('road', col=srgb(156, 158, 162), rough=0.85)
    mat('line', col=srgb(246, 246, 242), rough=0.6)
    mat('fence', col=srgb(210, 192, 164), rough=0.85)
    mat('steel', col=srgb(202, 206, 210), rough=0.42, f0=0.06, glossy=True)
    mat('steel_in', col=srgb(214, 218, 222), rough=0.6)
    mat('frame', col=srgb(170, 176, 184), rough=0.45, f0=0.05, glossy=True)
    mat('boxframe', col=srgb(96, 116, 146), rough=0.45, f0=0.05, glossy=True)
    mat('deckm', col=srgb(190, 194, 198), rough=0.7)
    mat('skin', col=srgb(208, 212, 216), rough=0.5)
    mat('skin_in', col=srgb(150, 158, 168), rough=0.6)
    mat('concrete', tex=3, col=srgb(214, 214, 210), p=(0.08,))
    mat('pic', col=srgb(240, 236, 210), rough=0.55)
    mat('sunpic', col=srgb(246, 212, 108), rough=0.55)
    mat('panel_back', col=srgb(224, 226, 228), rough=0.6)
    mat('lamp_head', col=srgb(230, 232, 234), rough=0.4)
    mat('insul', tex=3, col=srgb(238, 238, 234), p=(0.10,), rough=0.95)
    mat('plank_w', col=srgb(236, 226, 208), rough=0.7)
    mat('floor', tex=1, col=srgb(226, 204, 170), col2=srgb(212, 188, 152), p=(0.168, 1.9), rough=0.6)
    mat('ceil', col=srgb(246, 246, 244), rough=0.8)
    mat('white', col=srgb(244, 244, 242), rough=0.55)
    mat('oak', col=srgb(222, 198, 162), rough=0.55)
    mat('oak_d', col=srgb(200, 174, 138), rough=0.6)
    mat('dusty', col=srgb(*DUSTY), rough=0.5)
    mat('dusty_d', col=srgb(92, 118, 146), rough=0.55)
    mat('stove', col=srgb(*DUSTY), rough=0.45, f0=0.04, glossy=True)
    mat('stove_glass', col=srgb(250, 226, 190), rough=0.3, emis=(0.0, 0.0, 0.0))
    mat('stone', tex=11, col=srgb(232, 232, 230), col2=srgb(182, 184, 186), rough=0.3, f0=0.04, glossy=True)
    mat('hearth', col=srgb(212, 212, 210), rough=0.6)
    mat('metal', col=srgb(196, 198, 202), rough=0.25, f0=0.5, glossy=True)
    mat('hob', col=srgb(196, 198, 200), rough=0.35, f0=0.05, glossy=True)
    mat('hob_ring', col=srgb(118, 120, 124), rough=0.4)
    mat('glass', col=srgb(214, 226, 232), rough=0.05, f0=0.06, glossy=True)
    mat('frost', col=srgb(232, 238, 242), rough=0.3)
    mat('blind', col=srgb(248, 248, 246), rough=0.6)
    mat('tree', col=srgb(*GREEN), rough=0.8)
    mat('tree2', col=srgb(78, 128, 60), rough=0.8)
    mat('tree_far', col=srgb(92, 136, 78), rough=0.85)
    mat('bark', col=srgb(118, 96, 76), rough=0.9)
    mat('hill', col=srgb(128, 168, 104), rough=0.9)
    mat('hill_far', col=srgb(150, 182, 160), rough=0.9)
    mat('house', col=srgb(244, 244, 240), rough=0.7)
    mat('roof_h', col=srgb(164, 172, 184), rough=0.6)
    mat('roof_h2', col=srgb(196, 150, 128), rough=0.7)
    mat('car', col=srgb(124, 160, 136), rough=0.3, f0=0.06, glossy=True)
    mat('car_glass', col=srgb(170, 186, 200), rough=0.1, f0=0.08, glossy=True)
    mat('tyre', col=srgb(78, 80, 84), rough=0.8)
    mat('hub', col=srgb(206, 208, 212), rough=0.3)
    mat('sky', col=(0, 0, 0), emis=(0.70, 0.82, 0.98))
    mat('puff', col=srgb(250, 252, 255), rough=0.9, emis=(0.25, 0.27, 0.3))
    mat('cold', col=srgb(200, 236, 252), rough=0.9, emis=(0.55, 0.85, 1.0))
    mat('warm', col=srgb(252, 230, 180), rough=0.9, emis=(1.0, 0.85, 0.55))
    mat('xline', col=srgb(150, 200, 244), rough=0.5, emis=(0.45, 0.72, 1.0))
    mat('ghostbox', col=srgb(196, 222, 246), rough=0.4, emis=(0.25, 0.3, 0.35))
    mat('linen', col=srgb(238, 236, 230), rough=0.9)
    mat('cush', col=srgb(*SAGE), rough=0.9)
    mat('duvet', tex=7, col=srgb(244, 244, 240), col2=srgb(134, 158, 184), p=(0.18, 0.05, 0.0), rough=0.95)
    mat('pillow', col=srgb(244, 242, 236), rough=0.9)
    mat('mattress', col=srgb(246, 246, 244), rough=0.9)
    mat('birch', col=srgb(236, 232, 224), rough=0.8)
    mat('birch_end', col=srgb(222, 194, 150), rough=0.8)
    mat('basket', col=srgb(206, 174, 126), rough=0.95)
    mat('ceramic', col=srgb(246, 246, 244), rough=0.25, f0=0.05, glossy=True)
    mat('sinkm', col=srgb(206, 208, 212), rough=0.25, f0=0.4, glossy=True)
    mat('rug', tex=7, col=srgb(240, 236, 228), col2=srgb(134, 166, 144), p=(0.30, 0.06, 0.0), rough=0.95)
    for nm, c in (('c_sage', SAGE), ('c_blue', DUSTY), ('c_butter', BUTTER), ('c_coral', CORAL), ('c_white', WHITE),
                  ('c_teal', (88, 150, 150)), ('c_grey', (176, 180, 186)), ('c_navy', (74, 90, 122)), ('c_oat', (222, 208, 184)),
                  ('c_mint', (170, 210, 190))):
        mat(nm, col=srgb(*c), rough=0.8)
    for nm, c in (('mug_w', (244, 244, 240)), ('mug_s', SAGE), ('mug_b', DUSTY), ('mug_y', BUTTER), ('mug_c', CORAL)):
        mat(nm, col=srgb(*c), rough=0.25, f0=0.05, glossy=True)


def kit_looks():
    if ph is None or not KIT:
        return
    ph.texture('grass', 'grass_ground', tile=2.2, tint=srgb(118, 178, 86), tint_amount=0.6, detail=0.75, rough=0.95)
    ph.texture('base', 'grass_ground', tile=9.0, tint=srgb(128, 184, 96), tint_amount=0.7, detail=0.5, rough=0.95)
    ph.texture('field2', 'grass_ground', tile=9.0, tint=srgb(156, 194, 108), tint_amount=0.75, detail=0.5, rough=0.95)
    ph.texture('topsoil', 'brown_mud_dry', tile=1.4, tint=srgb(196, 178, 148), tint_amount=0.85, detail=0.55, rough=0.95)
    ph.texture('subsoil', 'excavated_soil_wall', tile=2.4, tint=srgb(226, 214, 190), tint_amount=0.85, detail=0.55, rough=0.95)
    ph.texture('gravel', 'excavated_soil_wall', tile=1.2, tint=srgb(206, 206, 202), tint_amount=0.9, detail=0.6, rough=0.95)
    ph.texture('road', 'clean_asphalt', tile=2.1, tint=srgb(158, 160, 164), tint_amount=0.85, detail=0.55, rough=0.9)
    ph.texture('asph_sec', 'clean_asphalt', tile=1.0, tint=srgb(134, 136, 140), tint_amount=0.9, detail=0.5, rough=0.9)
    ph.texture('fence', 'oak_veneer_01', tile=0.9, tint=srgb(212, 194, 166), tint_amount=0.85, rough=0.9, normal=0.6)
    ph.texture('skin', 'corrugated_iron_02', tile=1.4, tint=srgb(208, 212, 216), tint_amount=0.9, detail=0.5, rough=0.5)
    ph.texture('skin_in', 'corrugated_iron_02', tile=1.4, tint=srgb(150, 158, 168), tint_amount=0.9, detail=0.5, rough=0.6)
    ph.texture('concrete', 'brushed_concrete', tile=2.0, tint=srgb(216, 216, 212), tint_amount=0.9, detail=0.4)
    ph.texture('insul', 'knitted_fleece', tile=0.35, tint=srgb(238, 238, 234), tint_amount=0.9, detail=0.9, normal=1.6)
    ph.texture('plank_w', 'laminate_floor_02', tile=1.6, rot=90, tint=srgb(234, 232, 226), tint_amount=0.9, rough=0.8, detail=0.6)
    ph.texture('floor', 'laminate_floor_02', rot=0, tint=srgb(230, 208, 174), tint_amount=0.82, rough=0.9)
    ph.texture('ceil', 'white_plaster_02', tile=2.0, tint=srgb(246, 246, 244), tint_amount=0.95, detail=0.18)
    ph.texture('oak', 'oak_veneer_01', tile=0.9, tint=srgb(230, 206, 170), tint_amount=0.88, rough=0.85, normal=0.6)
    ph.texture('oak_d', 'oak_veneer_01', tile=0.9, rot=90, tint=srgb(206, 180, 144), tint_amount=0.85, rough=0.85, normal=0.6)
    ph.texture('stone', 'marble_01', tile=1.2, tint=srgb(234, 234, 232), tint_amount=0.9, detail=0.6)
    ph.texture('hearth', 'marble_01', tile=1.0, tint=srgb(214, 214, 212), tint_amount=0.9, detail=0.6)
    ph.texture('bark', 'bark_brown_02', tile=0.8, tint=srgb(124, 100, 80), tint_amount=0.8, detail=0.8)
    ph.texture('hill', 'grass_ground', tile=14.0, tint=srgb(132, 172, 106), tint_amount=0.75, detail=0.4, rough=0.95)
    ph.texture('linen', 'rough_linen', tile=0.3, tint=srgb(238, 236, 230), tint_amount=0.9, detail=0.5)
    ph.texture('cush', 'rough_linen', tile=0.3, tint=srgb(*SAGE), tint_amount=0.9, detail=0.5)
    ph.shade('cush', sheen=0.3)
    ph.texture('pillow', 'rough_linen', tile=0.3, tint=srgb(244, 242, 236), tint_amount=0.9, detail=0.5)
    ph.texture('mattress', 'cotton_jersey', tile=0.2, tint=srgb(246, 246, 244), tint_amount=0.9, detail=0.4)
    ph.image('duvet', textures.make_print('stripes', 5, [(244, 244, 240), (128, 154, 182), (230, 232, 236)]), tile=(0.7, 0.7), rough=0.95,
             normal_from='rough_linen')
    ph.image('rug', textures.make_print('stripes', 9, [(240, 238, 232), (196, 214, 200), (230, 226, 216)]), tile=(0.8, 0.8), rough=0.95)
    ph.texture('basket', 'hessian_230', tile=0.12, tint=srgb(206, 174, 126), tint_amount=0.9, detail=0.9, normal=1.3)
    for nm in ('c_sage', 'c_blue', 'c_butter', 'c_coral', 'c_white', 'c_teal', 'c_grey', 'c_navy', 'c_oat', 'c_mint'):
        ph.texture(nm, 'knitted_fleece', tile=0.15, tint=rk.MATS[rk.MATIDX[nm]][1:4], tint_amount=0.9, detail=0.5)
    os.makedirs(WORK, exist_ok=True)
    ph.image('pic', make_picture(os.path.join(WORK, 'picture.png')), tile=(PX1 - PX0 - 2 * PF, PZ1 - PZ0 - 2 * PF),
             centre=(0.5 * (PX0 + PX1), 0.5 * (PZ0 + PZ1)), rough=0.55)


# ------------------------------------------------------------------------------------------- the block, road, scenery
def build_block():
    # lawn: everything but the road strip
    for (y0, y1) in ((BY0, RY0), (RY1, BY1)):
        rect_z('lawn', BX0, BX1, y0, y1, 0.0, 'grass')
    rect_z('road', BX0, BX1, RY0, RY1, 0.0, 'road')
    for y in (RY0 + 0.20, RY1 - 0.32):
        rect_z('road', BX0, BX1, y, y + 0.12, 0.004, 'line')
    ym = 0.5 * (RY0 + RY1)
    x = BX0 + 0.6
    while x < BX1 - 0.6:
        rect_z('road', x, min(x + 2.0, BX1), ym - 0.06, ym + 0.06, 0.004, 'line')
        x += 4.5
    # section faces: topsoil, subsoil, gravel; under the road: asphalt, gravel base, subsoil
    def face(x0, x1, y, z0, z1, n, m):
        add('ground', quad((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1), n), m)

    def facex(x, y0, y1, z0, z1, n, m):
        add('ground', quad((x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1), n), m)
    soil = ((-0.32, 0.0, 'topsoil'), (-0.95, -0.32, 'subsoil'), (BZ, -0.95, 'gravel'))
    road = ((-0.14, 0.0, 'asph_sec'), (-0.50, -0.14, 'gravel'), (-0.95, -0.50, 'subsoil'), (BZ, -0.95, 'gravel'))
    for z0, z1, m in [(a, b, c) for a, b, c in ((s[0], s[1], s[2]) for s in soil)]:
        face(BX0, BX1, BY0, z0, z1, (0, -1, 0), m)
        face(BX0, BX1, BY1, z0, z1, (0, 1, 0), m)
    for x, n in ((BX0, (-1, 0, 0)), (BX1, (1, 0, 0))):
        for (ya, yb), lay in (((BY0, RY0), soil), ((RY0, RY1), road), ((RY1, BY1), soil)):
            for z0, z1, m in lay:
                facex(x, ya, yb, z0, z1, n, m)
    add('base', quad((-500, -500, BZ - 0.02), (500, -500, BZ - 0.02), (500, 500, BZ - 0.02), (-500, 500, BZ - 0.02), (0, 0, 1)), 'base')
    # a few paler fields on the valley floor
    for (x0, x1, y0, y1) in ((-60, -22, 14, 40), (24, 70, 12, 34), (-70, -30, -50, -24), (30, 80, -60, -26), (-18, 20, 20, 44)):
        rect_z('base', x0, x1, y0, y1, BZ - 0.01, 'field2')
    # the fence along the road (posts and two rails)
    for x in np.arange(BX0 + 0.5, BX1 - 0.3, 2.4):
        add('fence', box(x - 0.045, FENCE_Y - 0.045, 0.0, x + 0.045, FENCE_Y + 0.045, 1.05), 'fence')
    for z in (0.45, 0.88):
        add('fence', box(BX0 + 0.4, FENCE_Y - 0.065, z, BX1 - 0.4, FENCE_Y - 0.045, z + 0.10), 'fence')


def tree(inst, x, y, h, rng, m='tree'):
    add(inst, tube([(x, y, -0.05), (x, y, 0.45 * h)], 0.05 * h ** 0.8, n=7), 'bark')
    for k in range(3):
        a = rng.uniform(0, 2 * math.pi)
        r = 0.30 * h * rng.uniform(0.8, 1.1)
        c = (x + 0.12 * h * math.cos(a) * (k > 0), y + 0.12 * h * math.sin(a) * (k > 0), 0.55 * h + 0.13 * h * k)
        add(inst, ellipsoid(c, (r, r, r * 0.85), 10), m)


def build_scenery():
    rng = np.random.default_rng(3)
    for k, (x, y, h) in enumerate([(-11.5, 4.8, 6.0), (-13.4, 0.2, 4.6), (11.8, 5.4, 6.4), (13.2, -1.8, 4.4), (8.6, 7.6, 4.8),
                                   (-7.5, 7.8, 4.2), (-13.6, -12.6, 3.8), (13.0, -12.4, 4.0)]):
        tree(f'tree{k}', x, y, h, rng, 'tree' if k % 2 == 0 else 'tree2')
    for g in range(3):
        for j in range(18):
            a = rng.uniform(0, 2 * math.pi)
            d = rng.uniform(22.0, 75.0)
            x, y = d * math.cos(a), d * math.sin(a)
            if abs(x) < 20 and -40 < y < -14:               # keep the road view open
                continue
            tree(f'ftree{g}', x, y, rng.uniform(5.0, 9.0), rng, 'tree_far')
    # rolling hills all round, a ring of low mounds
    for k in range(16):
        a = 2 * math.pi * k / 16 + rng.uniform(-0.1, 0.1)
        d = rng.uniform(150, 220)
        h = rng.uniform(18, 38)
        r = rng.uniform(70, 110)
        cx, cy = d * math.cos(a), d * math.sin(a)
        prof = [(0.0, BZ + h)] + [(r * u, BZ - 0.5 + h * (1 - u * u) ** 1.6) for u in np.linspace(0.15, 1.0, 9)]
        add('hills', lathe(prof[::-1] if False else prof, n=28, c=(cx, cy)), 'hill' if k % 3 else 'hill_far')
    # a small white village on the slope north of the road, and a second one to the south-west
    for (vx, vy, n, seed) in ((18.0, 78.0, 14, 5), (-46.0, -96.0, 9, 6)):
        r2 = np.random.default_rng(seed)
        for i in range(n):
            x = vx + r2.uniform(-22, 22); y = vy + r2.uniform(-10, 10)
            w, d, hh = r2.uniform(5, 9), r2.uniform(4.5, 7), r2.uniform(3.5, 5.5)
            zb = BZ
            add('village', box(x - w / 2, y - d / 2, zb, x + w / 2, y + d / 2, zb + hh), 'house')
            rh = 0.45 * d
            P = np.array([[(x - w / 2 - 0.2, y - d / 2 - 0.3, zb + hh), (x + w / 2 + 0.2, y - d / 2 - 0.3, zb + hh), (x + w / 2 + 0.2, y, zb + hh + rh)],
                          [(x - w / 2 - 0.2, y - d / 2 - 0.3, zb + hh), (x + w / 2 + 0.2, y, zb + hh + rh), (x - w / 2 - 0.2, y, zb + hh + rh)],
                          [(x - w / 2 - 0.2, y + d / 2 + 0.3, zb + hh), (x + w / 2 + 0.2, y, zb + hh + rh), (x + w / 2 + 0.2, y + d / 2 + 0.3, zb + hh)],
                          [(x - w / 2 - 0.2, y + d / 2 + 0.3, zb + hh), (x - w / 2 - 0.2, y, zb + hh + rh), (x + w / 2 + 0.2, y, zb + hh + rh)]])
            for tri, nn in zip(P, ((0, -1, 1), (0, -1, 1), (0, 1, 1), (0, 1, 1))):
                add('village', oriented((tri[None], None), nn), 'roof_h' if i % 3 else 'roof_h2')
            for yy, sg in ((y - d / 2, -1), (y + d / 2, 1)):
                pass
            for xx, sg in ((x - w / 2, -1), (x + w / 2, 1)):
                tri = np.array([[(xx, y - d / 2, zb + hh), (xx, y + d / 2, zb + hh), (xx, y, zb + hh + rh)]])
                add('village', oriented((tri, None), (sg, 0, 0)), 'house')


def build_car(inst='car'):
    """A small original hatchback facing +x at the origin (wheels on z = 0)."""
    L, W = 3.9, 1.72
    add(inst, rbox((0, 0, 0.58), (L, W, 0.62), 0.16, 4), 'car')
    add(inst, rbox((-0.25, 0, 1.08), (2.2, W - 0.14, 0.52), 0.18, 4), 'car')
    for sg in (-1, 1):
        add(inst, box(-1.2, sg * (W / 2 - 0.06) - 0.004, 0.90, 0.75, sg * (W / 2 - 0.06) + 0.004, 1.24), 'car_glass')
    add(inst, box(0.82, -W / 2 + 0.16, 0.92, 0.845, W / 2 - 0.16, 1.22), 'car_glass')
    for x in (-1.25, 1.25):
        for sg in (-1, 1):
            y = sg * (W / 2 - 0.02)
            add(inst, tube([(x, y - 0.11, 0.33), (x, y + 0.11, 0.33)], 0.33, n=18), 'tyre')
            add(inst, tube([(x, y + sg * 0.11, 0.33), (x, y + sg * 0.115, 0.33)], 0.20, n=14), 'hub')
    for sg in (-1, 1):
        add(inst, rbox((L / 2 - 0.02, sg * 0.58, 0.66), (0.04, 0.26, 0.10), 0.02, 2), 'line')


# ------------------------------------------------------------------------------------------- the billboard
def build_billboard():
    # the column: back half (stays), front half (hidden in the cutaway), inner faces, cut edges, footing, head plate
    half_tube('col_b', CX, CY, CR, 0.0, COL_TOP, 0.0, math.pi, 'steel')
    half_tube('col_b', CX, CY, CRI, 0.0, COL_TOP, 0.0, math.pi, 'steel_in', inward=True)
    half_tube('col_f', CX, CY, CR, 0.0, COL_TOP, math.pi, 2 * math.pi, 'steel')
    half_tube('col_f', CX, CY, CRI, 0.0, COL_TOP, math.pi, 2 * math.pi, 'steel_in', inward=True)
    annulus('col_f', CX, CY, CRI, CR, COL_TOP, 'steel', a0=math.pi, a1=2 * math.pi)
    annulus('col_b', CX, CY, CRI, CR, COL_TOP, 'steel', a0=0.0, a1=math.pi)
    for sg in (-1, 1):                             # the cut edges (seen only in the cutaway)
        x0 = CX + sg * CRI; x1 = CX + sg * CR
        add('col_b', quad((min(x0, x1), CY, 0.0), (max(x0, x1), CY, 0.0), (max(x0, x1), CY, COL_TOP), (min(x0, x1), CY, COL_TOP), (0, -1, 0)), 'steel')
    annulus('col_b', CX, CY, 0.0, CRI, 0.02, 'concrete')
    add('col_b', box(CX - 0.95, CY - 0.95, -0.02, CX + 0.95, CY + 0.95, 0.06), 'concrete')
    annulus('col_b', CX, CY, CR, 0.78, COL_TOP - 0.05, 'frame', up=False)
    # the head: two girders either side of the bore, and arms forward to the panel
    for y0, y1 in ((0.50, 0.68), (1.92, 2.10)):
        add('girder', box(-3.30, y0, COL_TOP, 3.30, y1, 4.99), 'frame')
    for x in (-2.60, 2.60):
        add('girder', box(x - 0.08, YB0 + 0.002, 4.86, x + 0.08, 0.50, 4.99), 'frame')
    # the panel: the picture board (with the sun hole), its frame, a catwalk and two lamps
    bx0, bx1, bz0, bz1 = PX0 + PF, PX1 - PF, PZ0 + PF, PZ1 - PF
    add('panel', holed_face(bx0, bx1, bz0, bz1, SUN[0], SUN[1], SUN[2], PY0, (0, -1, 0)), 'pic')
    add('panel', holed_face(bx0, bx1, bz0, bz1, SUN[0], SUN[1], SUN[2], PY1, (0, 1, 0)), 'panel_back')
    add('panel', ring_y(SUN[0], SUN[1], SUN[2], PY0, PY1, True), 'panel_back')
    for (a, b, c, d) in ((PX0, bx0, PZ0, PZ1), (bx1, PX1, PZ0, PZ1), (bx0, bx1, PZ0, bz0), (bx0, bx1, bz1, PZ1)):
        add('panel', box(a, PY0 - 0.025, c, b, PY1, d), 'steel')
    add('panel', box(PX0 + 0.3, -0.95, PZ0 - 0.12, PX1 - 0.3, PY0 - 0.025, PZ0 - 0.08), 'frame')      # catwalk deck
    for x in np.linspace(PX0 + 0.4, PX1 - 0.4, 9):
        add('panel', box(x - 0.018, -0.95, PZ0 - 0.08, x + 0.018, -0.914, PZ0 + 0.70), 'frame')
    add('panel', box(PX0 + 0.3, -0.955, PZ0 + 0.66, PX1 - 0.3, -0.905, PZ0 + 0.72), 'frame')
    for x in (-2.2, 2.2):                          # two spot lamps on the catwalk rail, pointing up at the picture
        add('panel', tube([(x, -0.93, PZ0 + 0.72), (x, -0.93, PZ0 + 0.86)], 0.02, n=8), 'frame')
        add('panel', xform(rbox((0, 0, 0), (0.26, 0.20, 0.13), 0.04, 3), T(x, -0.93, PZ0 + 0.92) @ R('x', -0.6)), 'lamp_head')
    # the painted sun: a separate disc in the hole (the mesh window)
    disc_y('sunpic', SUN[0], SUN[1], SUN[2] + 0.002, PY0 + 0.0005, 'sunpic', (0, -1, 0))


FRAME = []                                        # (piece, t_land)


def build_box():
    """The steel box: frame members (line 3), skins, floor deck, insulation (line 5), planks and floor boards."""
    L = LAYER
    x0o, x1o = XB0 + SK, XB1 - SK                  # inside the skins
    y1o = YB1 - SK
    zf0, zf1 = ZB0, ZB0 + L                        # floor beam layer
    zr0, zr1 = ZB1 - SK - L, ZB1 - SK              # roof beam layer
    # floor beams (front, back, ends), two joists
    members = [('fb_front', box(x0o, YB0, zf0, x1o, YB0 + L, zf1)), ('fb_back', box(x0o, y1o - L, zf0, x1o, y1o, zf1)),
               ('fb_w', box(x0o, YB0 + L, zf0, x0o + L, y1o - L, zf1)), ('fb_e', box(x1o - L, YB0 + L, zf0, x1o, y1o - L, zf1)),
               ('fb_j0', box(-1.30, YB0 + L, zf0, -1.20, y1o - L, zf1)), ('fb_j1', box(1.20, YB0 + L, zf0, 1.30, y1o - L, zf1))]
    posts = [('fp0', (x0o, YB0)), ('fp1', (x1o - L, YB0)), ('fp2', (x0o, y1o - L)), ('fp3', (x1o - L, y1o - L)),
             ('fp4', (-1.30, y1o - L)), ('fp5', (1.20, y1o - L))]
    for nm, (x, y) in posts:
        members.append((nm, box(x, y, zf1, x + L, y + L, zr0)))
    members += [('fr_fb', [box(x0o, YB0, zr0, x1o, YB0 + L, zr1), box(x0o, y1o - L, zr0, x1o, y1o, zr1)]),
                ('fr_we', [box(x0o, YB0 + L, zr0, x0o + L, y1o - L, zr1), box(x1o - L, YB0 + L, zr0, x1o, y1o - L, zr1)])]
    for nm, g in members:
        for b in (g if isinstance(g, list) else [g]):
            add(nm, b, 'frame' if nm.startswith('fr_') else 'boxframe')
    FRAME.extend(nm for nm, _ in members)
    # the floor deck (with the hatch hole)
    box_hole('deck', x0o + L, x1o - L, YB0 + L, y1o - L, zf1, FZ - PLK, HATCH, 'deckm')
    # skins: back, west, east, roof (with the skylight hole), bottom
    add('sk_back', box(XB0, YB1 - SK, ZB0, XB1, YB1, ZB1 - SK), 'skin')
    add('sk_back', box(XB0 + SK, YB1 - SK - 0.001, zf1, XB1 - SK, YB1 - SK - 0.0005, zr0), 'skin_in')
    add('sk_w', box(XB0, YB0, ZB0, XB0 + SK, YB1 - SK, ZB1 - SK), 'skin')
    add('sk_e', box(XB1 - SK, YB0, ZB0, XB1, YB1 - SK, ZB1 - SK), 'skin')
    box_hole('sk_roof', XB0, XB1, YB0, YB1, ZB1 - SK, ZB1, SKY, 'skin')
    add('sk_bot', box(XB0 + SK, YB0, ZB0 - 0.012, XB1 - SK, YB1 - SK, ZB0 - 0.002), 'skin')
    # insulation: back wall (between the posts), ends, front (round hole), roof (hole)
    bx = [x0o + L, -1.30, -0.05, 1.20, x1o - L]    # back-wall bays (posts at -1.30 and 1.20)
    bays = [(x0o + L, -2.35), (-2.35, -1.30), (-1.20, 0.0), (0.0, 1.20), (1.30, 2.35), (2.35, x1o - L)]
    for k, (a, b) in enumerate(bays):
        add(f'ins_b{k}', box(a + 0.003, y1o - L, zf1 + 0.003, b - 0.003, y1o - 0.001, zr0 - 0.003), 'insul')
    ym = 0.5 * (YB0 + y1o)
    for side, x in (('w', x0o), ('e', x1o - L)):
        for k, (a, b) in enumerate(((YB0 + L, ym), (ym, y1o - L))):
            add(f'ins_{side}{k}', box(x + 0.001, a + 0.003, zf1 + 0.003, x + L - 0.001, b - 0.003, zr0 - 0.003), 'insul')
    add('ins_f', holed_face(x0o + L, x1o - L, zf1, zr0, SUN[0], SUN[1], SUN[2], YB0 + L, (0, 1, 0)), 'insul')
    add('ins_f', ring_y(SUN[0], SUN[1], SUN[2], PY1, YB0 + L, True), 'white')
    box_hole('ins_r', x0o + L, x1o - L, YB0 + L, y1o - L, zr0 + 0.003, zr1 - 0.003, SKY, 'insul')
    # planks: back wall rows (slide in), ends, front (round hole + the reveal), ceiling, floor boards
    nrow = 10
    hz = (CZ - FZ) / nrow
    for k in range(nrow):
        z0 = FZ + k * hz
        add(f'pl_b{k}', box(XI0, YI1, z0 + 0.0015, XI1, YI1 + PLK, z0 + hz - 0.0015), 'plank_w')
    for side, (xa, xb) in (('w', (XI0 - PLK, XI0)), ('e', (XI1, XI1 + PLK))):
        for k in range(nrow):
            z0 = FZ + k * hz
            add(f'pl_{side}', box(xa, YI0, z0 + 0.0015, xb, YI1, z0 + hz - 0.0015), 'plank_w')
    add('pl_f', holed_face(XI0, XI1, FZ, CZ, SUN[0], SUN[1], SUN[2], YI0, (0, 1, 0)), 'plank_w')
    add('pl_f', ring_y(SUN[0], SUN[1], SUN[2], PY1, YI0, True), 'white')
    box_hole('pl_c', XI0, XI1, YI0, YI1, CZ, CZ + PLK, SKY, 'ceil')
    nb = 14
    wb = (YI1 - YI0) / nb
    for k in range(nb):
        y0, y1 = YI0 + k * wb + 0.0015, YI0 + (k + 1) * wb - 0.0015
        if y1 > HATCH[2] and y0 < HATCH[3]:
            add(f'fl{k}', box(XI0, y0, FZ - PLK, HATCH[0] - 0.004, y1, FZ), 'floor')
            add(f'fl{k}', box(HATCH[1] + 0.004, y0, FZ - PLK, XI1, y1, FZ), 'floor')
        else:
            add(f'fl{k}', box(XI0, y0, FZ - PLK, XI1, y1, FZ), 'floor')
    # the hatch leaf (boards on top, hinged on the west edge) and its steel ring
    hx0, hx1, hy0, hy1 = HATCH
    add('hatch', box(hx0 + 0.006, hy0 + 0.006, FZ - PLK - 0.05, hx1 - 0.006, hy1 - 0.006, FZ - PLK), 'frame')
    for j in range(5):
        a = hy0 + 0.006 + j * (hy1 - hy0 - 0.012) / 5
        add('hatch', box(hx0 + 0.006, a + 0.0015, FZ - PLK, hx1 - 0.006, a + (hy1 - hy0 - 0.012) / 5 - 0.0015, FZ - 0.001), 'floor')
    add('hatch', box(hx1 - 0.16, 0.5 * (hy0 + hy1) - 0.05, FZ - 0.001, hx1 - 0.10, 0.5 * (hy0 + hy1) + 0.05, FZ + 0.006), 'metal')
    # the skylight: a frame, glass and a slatted blind (part of the roof)
    sx0, sx1, sy0, sy1 = SKY
    add('skyl', box(sx0, sy0, CZ - 0.02, sx0 + 0.04, sy1, ZB1 + 0.06), 'white')
    add('skyl', box(sx1 - 0.04, sy0, CZ - 0.02, sx1, sy1, ZB1 + 0.06), 'white')
    add('skyl', box(sx0 + 0.04, sy0, CZ - 0.02, sx1 - 0.04, sy0 + 0.04, ZB1 + 0.06), 'white')
    add('skyl', box(sx0 + 0.04, sy1 - 0.04, CZ - 0.02, sx1 - 0.04, sy1, ZB1 + 0.06), 'white')
    add('skyglass', quad((sx0 + 0.04, sy0 + 0.04, ZB1 + 0.05), (sx1 - 0.04, sy0 + 0.04, ZB1 + 0.05), (sx1 - 0.04, sy1 - 0.04, ZB1 + 0.05),
                         (sx0 + 0.04, sy1 - 0.04, ZB1 + 0.05), (0, 0, 1)), 'frost')
    for y in np.arange(sy0 + 0.08, sy1 - 0.05, 0.07):
        P, N = box(sx0 + 0.05, -0.028, -0.0025, sx1 - 0.05, 0.028, 0.0025)
        add('skyl', xform((P, N), T(0, y, CZ + 0.05) @ R('x', math.radians(-38))), 'blind')
    # the roof cutaway outline (shown with the roof off)
    zc = zr1 + 0.004                               # the roof-off cut face: white wall tops in place of the roof beams
    add('xo_roof', box(x0o, y1o - L, zr0, x1o, y1o, zc), 'white')
    add('xo_roof', box(x0o, YB0, zr0, x1o, YB0 + L, zc), 'white')
    add('xo_roof', box(x0o, YB0 + L + 0.002, zr0, x0o + L, y1o - L - 0.002, zc), 'white')
    add('xo_roof', box(x1o - L, YB0 + L + 0.002, zr0, x1o, y1o - L - 0.002, zc), 'white')
    zo = zc + 0.02
    for P in ([(XB0, YB0, zo), (XB1, YB0, zo)], [(XB1, YB0, zo), (XB1, YB1, zo)], [(XB1, YB1, zo), (XB0, YB1, zo)], [(XB0, YB1, zo), (XB0, YB0, zo)]):
        add('xo_roof_l', tube(P, 0.022, n=8), 'xline')
    # the picture's x-ray outline and the column's cut outline
    yo = PY0 - 0.03
    for P in ([(PX0, yo, PZ0), (PX1, yo, PZ0)], [(PX1, yo, PZ0), (PX1, yo, PZ1)], [(PX1, yo, PZ1), (PX0, yo, PZ1)], [(PX0, yo, PZ1), (PX0, yo, PZ0)]):
        add('xo_pic', tube(P, 0.03, n=8), 'xline')
    for sg in (-1, 1):
        add('xo_col', tube([(CX + sg * (CR + 0.01), CY - 0.01, 0.05), (CX + sg * (CR + 0.01), CY - 0.01, COL_TOP)], 0.022, n=8), 'xline')
    a = np.linspace(math.pi, 2 * math.pi, 25)
    for z in (0.05, COL_TOP):
        add('xo_col', tube([(CX + (CR + 0.01) * math.cos(p), CY + (CR + 0.01) * math.sin(p), z) for p in a], 0.02, n=8, caps=False), 'xline')
    # the ladder inside the column: two rails (pop first) and the rungs
    for sg in (-1, 1):
        add('lad_rail', tube([(sg * 0.23, LAD_Y + 0.02, 0.12), (sg * 0.23, LAD_Y + 0.02, FZ - 0.05)], 0.022, n=8), 'steel')
        for z in (1.0, 2.6, 4.2):
            add('lad_rail', box(sg * 0.23 - 0.015, LAD_Y + 0.02, z - 0.02, sg * 0.23 + 0.015, CY + CRI - 0.005, z + 0.02), 'steel')
    for k, z in enumerate(RUNG_Z):
        add(f'rung{k}', tube([(-0.23, LAD_Y, z), (0.23, LAD_Y, z)], 0.016, n=8), 'steel')


# ------------------------------------------------------------------------------------------- the interior
STORE = []                                        # (piece, kind, index)


def pillow(inst, c, size, m):
    add(inst, rbox(c, size, min(size) * 0.45, 4), m)


def build_interior():
    rng = np.random.default_rng(7)
    x0, x1, y0, y1, zs = BENCH
    # --- the window bench: carcass, two drawers (west), a cupboard front (east), a sage cushion
    add('bench', box(x0, y0, FZ, x1, y1, FZ + 0.05), 'white')                           # plinth
    add('bench', box(x0, y0, zs - 0.04, x1 + 0.02, y1 + 0.02, zs), 'oak')               # seat board
    for xx in (x0, -1.62, -0.87, x1 - 0.02):
        add('bench', box(xx, y0, FZ + 0.05, xx + 0.02, y1, zs - 0.04), 'white')
    add('bench', box(-0.85, y1 - 0.02, FZ + 0.06, x1 - 0.03, y1 - 0.001, zs - 0.05), 'oak')         # cupboard front
    add('bench', box(x0 + 0.02, y0, FZ + 0.05, x1 - 0.02, y0 + 0.02, zs - 0.04), 'white')          # back
    add('cushion', rbox((0.5 * (x0 + x1) + 0.01, 0.5 * (y0 + y1) + 0.01, zs + 0.035), (x1 - x0 - 0.02, y1 - y0 - 0.02, 0.07), 0.03, 4), 'cush')
    for k, (xa, xb) in enumerate(((x0 + 0.03, -1.63), (-1.60, -0.88))):
        nm = f'bdr{k}'
        add(nm, box(xa, y1 - 0.02, FZ + 0.07, xb, y1, zs - 0.06), 'oak')                  # front
        add(nm, box(xa + 0.03, y0 + 0.05, FZ + 0.07, xb - 0.03, y1 - 0.02, FZ + 0.085), 'white')
        for xx in (xa + 0.03, xb - 0.045):
            add(nm, box(xx, y0 + 0.05, FZ + 0.085, xx + 0.015, y1 - 0.02, FZ + 0.27), 'white')
        add(nm, box(xa + 0.03, y0 + 0.05, FZ + 0.085, xb - 0.03, y0 + 0.065, FZ + 0.27), 'white')
        add(nm, box(0.5 * (xa + xb) - 0.10, y1, zs - 0.14, 0.5 * (xa + xb) + 0.10, y1 + 0.018, zs - 0.11), 'oak_d')   # pull
        if kp is not None:
            if k == 0:
                for j in range(3):
                    kp.folded(nm, xa + 0.15 + 0.20 * j, 0.5 * (y0 + y1) + 0.02, FZ + 0.09, (0.17, 0.30, 0.05),
                              [[SAGE, WHITE, DUSTY, BUTTER], [BUTTER, (222, 208, 184), SAGE, WHITE], [DUSTY, WHITE, CORAL, SAGE]][j], 3, rng, axis='x',
                              prints=[None, 'stripes', None] if j != 1 else ['dots', None, None])
            else:
                for j, (pr, pal) in enumerate((('confetti', 'snack'), ('waves', 'fresh'), ('geo', 'pastel'))):
                    kp.packet(nm, (xa + 0.16 + 0.21 * j, 0.5 * (y0 + y1) + 0.03, FZ + 0.09), (0.16, 0.06, 0.16), pr, pal, 10 + j, yaw=0)
        STORE.append((nm, 'bdrawer', k))
    # --- the stove: a round dusty-blue body on a stone hearth, a glass door to the north-west, the flue
    sx, sy = STOVE
    add('hearth', box(sx - 0.34, sy - 0.36, FZ, sx + 0.34, sy + 0.34, FZ + 0.035), 'hearth')
    z0 = FZ + 0.15
    add('stove', lathe([(0.0, z0), (0.17, z0), (0.205, z0 + 0.04), (0.205, FZ + 0.66), (0.19, FZ + 0.69), (0.0, FZ + 0.69)], n=32, c=(sx, sy)), 'stove')
    add('stove', lathe([(0.0, FZ + 0.69), (0.235, FZ + 0.69), (0.24, FZ + 0.72), (0.0, FZ + 0.72)], n=32, c=(sx, sy)), 'dusty_d')   # top plate
    add('stove', lathe([(0.0, z0 - 0.02), (0.215, z0 - 0.02), (0.22, z0 + 0.015), (0.0, z0 + 0.015)], n=32, c=(sx, sy)), 'dusty_d')  # base ring
    for a in (0.5, 2.6, 4.7):
        add('stove', tube([(sx + 0.15 * math.cos(a), sy + 0.15 * math.sin(a), z0 - 0.02), (sx + 0.19 * math.cos(a), sy + 0.19 * math.sin(a), FZ + 0.035)],
                          0.018, n=6), 'dusty_d')
    dn = np.array([0.0, 1.0, 0.0])                 # the door faces north, into the room
    dc = np.array([sx, sy, FZ + 0.43]) + dn * 0.204
    Mdoor = T(*dc) @ R('z', math.atan2(dn[1], dn[0]) - math.pi / 2)
    add('stove', xform(box(-0.125, -0.004, -0.15, 0.125, 0.016, 0.15), Mdoor), 'dusty_d')
    add('stove_glass', xform(box(-0.095, 0.016, -0.115, 0.095, 0.020, 0.115), Mdoor), 'stove_glass')
    add('stove', xform(tube([(0.11, 0.03, 0.05), (0.11, 0.06, 0.05), (0.11, 0.06, -0.05)], 0.009, n=6), Mdoor), 'metal')
    add('flue_in', tube([(sx, sy, FZ + 0.70), (sx, sy, CZ + 0.02)], 0.065, n=16), 'dusty_d')
    # outside: a collar on the roof and three telescoping stainless sections, then the cap
    add('chim_col', tube([(sx, sy, ZB1 - 0.02), (sx, sy, ZB1 + 0.05)], 0.11, n=16), 'metal')
    for k, (z0, z1, r) in enumerate(((ZB1, 8.30, 0.072), (8.25, 8.70, 0.068), (8.65, 9.10, 0.064))):
        add(f'chim{k}', tube([(sx, sy, z0), (sx, sy, z1)], r, n=16), 'metal')
    add('chim_cap', lathe([(0.0, 9.24), (0.16, 9.16), (0.17, 9.15), (0.065, 9.15)], n=20, c=(sx, sy)), 'metal')
    for a in (0.0, 2.1, 4.2):
        add('chim_cap', tube([(sx + 0.06 * math.cos(a), sy + 0.06 * math.sin(a), 9.08), (sx + 0.12 * math.cos(a), sy + 0.12 * math.sin(a), 9.16)], 0.008, n=5), 'metal')
    # logs in a basket by the stove
    for k in range(5):
        a = k * 1.3
        x = 1.32 + 0.07 * math.cos(a); y = 0.36 + 0.05 * math.sin(a)
        z = FZ + 0.12 + 0.07 * (k // 3)
        add('logs', tube([(x - 0.17, y, z), (x + 0.17, y, z)], 0.045, n=10), 'birch')
    STORE.append(('logs', 'logs', 0))
    # a striped rug in front of the bench
    add('rug', box(-2.30, 0.66, FZ, 0.20, 1.40, FZ + 0.010), 'rug')


BED = dict(x0=-3.26, x1=-1.42, yw=YI1, d=0.40, h=0.98, w=0.92)   # the wall bed: cabinet along the north wall (side-tilt)


def build_bedwall():
    """The bed wall (one piece, lands whole): the bed cabinet, the side bookcase, the overhead cubbies, a peg rail; the bed
    (dusty-blue frame + mattress) is its own piece that folds down about a hinge along x."""
    rng = np.random.default_rng(21)
    x0, x1, yw, d, h = BED['x0'], BED['x1'], BED['yw'], BED['d'], BED['h']
    yf = yw - d
    add('bedwall', box(x0 - 0.03, yw - d - 0.02, FZ, x0, yw, FZ + h + 0.02), 'white')
    add('bedwall', box(x1, yw - d - 0.02, FZ, x1 + 0.03, yw, FZ + h + 0.02), 'white')
    add('bedwall', box(x0 - 0.03, yw - d - 0.02, FZ + h + 0.02, x1 + 0.03, yw, FZ + h + 0.05), 'oak')   # ledge on top
    add('bedwall', box(x0, yw - 0.02, FZ, x1, yw - 0.001, FZ + h + 0.02), 'white')                     # back panel
    # the side bookcase (x1+0.03 .. -0.98), full height to the cubbies
    bx0, bx1 = x1 + 0.03, -0.98
    zt = CZ - 0.02
    add('bedwall', box(bx1, yw - 0.34, FZ, bx1 + 0.025, yw, zt), 'white')
    add('bedwall', box(bx0, yw - 0.34, FZ, bx1, yw - 0.32 + 0.0, FZ + 0.06), 'white')
    shelves = [FZ + 0.06 + k * 0.40 for k in range(6)]
    for z in shelves[1:]:
        add('bedwall', box(bx0, yw - 0.32, z - 0.02, bx1, yw - 0.001, z), 'oak')
    add('bedwall', box(bx0, yw - 0.02, FZ, bx1, yw - 0.001, zt), 'white')
    # overhead cubbies above the bed (2 rows x 4), z from the ledge + 0.10 to the ceiling
    cz0, cz1 = FZ + h + 0.14, CZ - 0.01
    add('bedwall', box(x0 - 0.03, yw - 0.36, cz0 - 0.025, bx0, yw, cz0), 'oak')
    add('bedwall', box(x0 - 0.03, yw - 0.36, 0.5 * (cz0 + cz1) - 0.012, bx0, yw, 0.5 * (cz0 + cz1) + 0.012), 'oak')
    add('bedwall', box(x0 - 0.03, yw - 0.36, cz1 - 0.02, bx0, yw, cz1), 'oak')
    xs = np.linspace(x0 - 0.03, bx0, 5)
    zm = 0.5 * (cz0 + cz1)
    for x in xs:                                   # dividers butt the middle shelf (no overlap: no black seams)
        xa, xb = (x - 0.012 if x > xs[0] else x), (x + 0.012 if x < xs[-1] else x + 0.0)
        add('bedwall', box(xa, yw - 0.36, cz0, xb, yw - 0.001, zm - 0.012), 'white')
        add('bedwall', box(xa, yw - 0.36, zm + 0.012, xb, yw - 0.001, cz1 - 0.02), 'white')
    add('bedwall', box(x0 - 0.03, yw - 0.02, cz0, bx0, yw - 0.001, cz1), 'white')
    # a peg rail on the north wall over the hatch
    add('pegs', box(-0.90, yw - 0.025, 6.62, 0.95, yw - 0.001, 6.72), 'oak')
    for x in (-0.60, -0.10, 0.40, 0.80):
        add('pegs', tube([(x, yw - 0.02, 6.67), (x, yw - 0.10, 6.69)], 0.016, n=8), 'oak_d')
    # the bed (built DOWN: lying on the floor, frame underneath in dusty blue, the headboard side at x0)
    bz = FZ + 0.30
    yS = yw - 0.03 - BED['w']                                                                    # the bed's south edge (down)
    add('bed', box(x0 + 0.01, yS, FZ + 0.05, x1 - 0.01, yw - 0.03, bz), 'dusty')                  # frame (the visible face when up)
    add('bed', box(x0 + 0.03, yS + 0.02, bz, x1 - 0.03, yw - 0.05, bz + 0.18), 'mattress')
    for xa in (x0 + 0.06, x1 - 0.12):                                                            # fold-out legs at the foot
        add('bed', box(xa, yS + 0.01, FZ, xa + 0.06, yS + 0.07, FZ + 0.05), 'dusty_d')
    # bedding (pops in once the bed is down): a striped duvet with its skirt, a butter throw, pillows
    ym = 0.5 * (yS + 0.02 + yw - 0.05)
    add('duvet', rbox((0.5 * (x0 + x1) + 0.18, ym, bz + 0.21), (x1 - x0 - 0.40, BED['w'] - 0.02, 0.07), 0.03, 4), 'duvet')
    add('duvet', rbox((0.5 * (x0 + x1) + 0.18, yS - 0.005, bz + 0.09), (x1 - x0 - 0.40, 0.035, 0.24), 0.015, 3), 'duvet')
    add('duvet', rbox((x1 - 0.36, ym, bz + 0.255), (0.38, BED['w'] + 0.0, 0.045), 0.02, 3), 'c_butter')
    pillow('pillow0', (x0 + 0.24, yS + 0.24, bz + 0.27), (0.34, 0.42, 0.14), 'pillow')
    pillow('pillow1', (x0 + 0.24, yS + 0.68, bz + 0.27), (0.34, 0.42, 0.14), 'pillow')
    pillow('pillow2', (x0 + 0.44, ym, bz + 0.30), (0.10, 0.34, 0.24), 'c_sage')
    STORE.extend([('duvet', 'bedding', 0), ('pillow0', 'bedding', 1), ('pillow1', 'bedding', 2), ('pillow2', 'bedding', 3)])
    # books: the side bookcase rows, one piece per row
    pal = [(156, 176, 148), (234, 224, 204), (64, 78, 112), (220, 176, 84), (242, 240, 236), (130, 160, 196), (176, 178, 180),
           (90, 140, 140), (206, 150, 150), (120, 92, 140), (196, 132, 104)]
    for k in range(5):
        nm = f'bk{k}'
        z = shelves[k] + (0.0 if k == 0 else 0.0)
        if kp is not None:
            if k == 2:
                kp.folded(nm, 0.5 * (bx0 + bx1), yw - 0.17, z + 0.002, (0.36, 0.26, 0.055), [DUSTY, WHITE, SAGE, BUTTER, (222, 208, 184)], 5, rng, axis='x')
            else:
                kp.books(nm, bx0 + 0.02, yw - 0.30, z + 0.002, 11 if k != 4 else 7, rng, along='x', depth=0.24, h=(0.20, 0.31), pal=pal)
        else:
            add(nm, box(bx0 + 0.02, yw - 0.28, z, bx1 - 0.02, yw - 0.04, z + 0.26), 'c_sage')
        STORE.append((nm, 'books', k))
    # the cubby contents: baskets, folded blankets, books, boxes
    cw = xs[1] - xs[0]
    rows = [cz0 + 0.002, 0.5 * (cz0 + cz1) + 0.014]
    kinds = ['basket', 'blanket', 'books', 'basket', 'blanket', 'boxes', 'basket', 'books']
    bcol = ['c_sage', 'c_white', None, 'c_blue', 'c_butter', None, 'c_white', None]
    for i in range(8):
        r, c = divmod(i, 4)
        nm = f'cb{i}'
        cx = 0.5 * (xs[c] + xs[c + 1])
        z = rows[r]
        kd = kinds[(i * 3) % 8] if r else kinds[i]
        if kd == 'basket':
            add(nm, rbox((cx, yw - 0.18, z + 0.13), (cw - 0.08, 0.30, 0.26), 0.03, 4), 'basket')
            add(nm, rbox((cx, yw - 0.20, z + 0.255), (cw - 0.14, 0.24, 0.05), 0.02, 3), ['c_sage', 'c_blue', 'c_butter', 'c_white'][i % 4])
        elif kd == 'blanket' and kp is not None:
            cols = [[DUSTY, WHITE, SAGE, BUTTER], [SAGE, BUTTER, WHITE, DUSTY], [WHITE, DUSTY, (222, 208, 184), SAGE]][i % 3]
            kp.folded(nm, cx, yw - 0.17, z, (cw - 0.08, 0.28, 0.07), cols, 4, rng, axis='x',
                      prints=['stripes', None, None, 'check'] if i % 2 else [None, 'dots', None, None])
        elif kd == 'boxes' and kp is not None:
            for j, (pr, pl) in enumerate((('geo', 'pastel'), ('dots', 'fresh'), ('stripes', 'pastel'))):
                kp.boxed(nm, (cx, yw - 0.17, z + 0.075 * j), (cw - 0.10, 0.28, 0.07), pr, pl, 20 + j + 3 * i)
        elif kp is not None:
            kp.books(nm, cx - cw / 2 + 0.02, yw - 0.32, z, 14, rng, along='x', depth=0.26, h=(0.20, 0.25), pal=pal)
        else:
            add(nm, box(cx - 0.2, yw - 0.3, z, cx + 0.2, yw - 0.05, z + 0.2), 'c_sage')
        STORE.append((nm, 'cubby', i))
    # on the bed ledge: a lantern and a small stack of books (pop with the bedding)
    if kp is not None:
        kp.books('ledge', x1 - 0.42, yw - 0.32, FZ + h + 0.05, 4, rng, along='x', depth=0.22, h=(0.16, 0.22), pal=pal)
    STORE.append(('ledge', 'bedding', 4))
    # hanging on the pegs: a jacket, a bag, a knit hat
    if kp is not None:
        kp.tee('jacket', -0.60, yw - 0.07, 6.70, (110, 138, 166), axis='x', length=0.78, width=0.50, print_='check', seed=3)
    else:
        add('jacket', rbox((-0.60, yw - 0.07, 6.30), (0.46, 0.06, 0.74), 0.04), 'c_blue')
    add('bag', rbox((-0.10, yw - 0.09, 6.32), (0.34, 0.12, 0.40), 0.05, 4), 'c_butter')
    add('bag', tube([(-0.22, yw - 0.09, 6.50), (-0.10, yw - 0.09, 6.70), (0.02, yw - 0.09, 6.50)], 0.012, n=6), 'c_oat')
    add('hat', lathe([(0.0, 6.46), (0.10, 6.46), (0.105, 6.51), (0.09, 6.58), (0.05, 6.63), (0.0, 6.645)], n=16, c=(0.40, yw - 0.12)), 'c_sage')
    add('hat', ellipsoid((0.40, yw - 0.12, 6.675), (0.04, 0.04, 0.04), 8), 'c_white')
    STORE.extend([('jacket', 'pegs', 0), ('bag', 'pegs', 1), ('hat', 'pegs', 2)])


KIT_X0, KIT_X1, KIT_Y0 = 1.05, XI1 - 0.005, YI1 - 0.60   # the kitchenette along the north wall, east end


def mug(inst, x, y, z, m, yaw=0.0, r=0.042, h=0.09):
    add(inst, lathe([(0.0, z), (r * 0.92, z), (r, z + 0.008), (r, z + h), (r * 0.9, z + h), (r * 0.9, z + 0.012), (0.0, z + 0.012)], n=20, c=(x, y)), m)
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    pts = [(x + (r + 0.002) * ca, y + (r + 0.002) * sa, z + 0.07), (x + (r + 0.03) * ca, y + (r + 0.03) * sa, z + 0.065),
           (x + (r + 0.03) * ca, y + (r + 0.03) * sa, z + 0.03), (x + (r + 0.002) * ca, y + (r + 0.002) * sa, z + 0.025)]
    add(inst, tube(pts, 0.007, n=6), m)


def build_kitchen():
    rng = np.random.default_rng(31)
    x0, x1, y0, yw = KIT_X0, KIT_X1, KIT_Y0, YI1
    zt = FZ + 0.88
    add('kbase', box(x0, y0 + 0.05, FZ, x1, yw, FZ + 0.08), 'white')                         # plinth
    add('kbase', box(x0, y0 + 0.02, FZ + 0.08, x0 + 0.02, yw, zt), 'white')
    add('kbase', box(x0, yw - 0.02, FZ + 0.08, x1, yw - 0.001, zt), 'white')
    add('kbase', box(x0 + 0.02, y0 + 0.02, zt - 0.02, x1, yw - 0.02, zt), 'white')
    add('kbase', box(x0 + 0.02, y0, FZ + 0.09, 2.18, y0 + 0.02, FZ + 0.42), 'oak')           # cupboard doors (low)
    add('kbase', box(2.22, y0, FZ + 0.09, x1, y0 + 0.02, FZ + 0.42), 'oak')
    add('kbase', box(2.22, y0, FZ + 0.46, x1, y0 + 0.02, zt - 0.03), 'oak')                 # the east drawer front (fixed)
    for xa in (1.56, 2.66):
        add('kbase', box(xa, y0 - 0.018, FZ + 0.36, xa + 0.2, y0, FZ + 0.385), 'oak_d')
    add('kbase', box(2.70, y0 - 0.018, zt - 0.12, 2.90, y0, zt - 0.095), 'oak_d')
    # the drawer (west, slides out full of pans and packets)
    nm = 'kdr'
    add(nm, box(x0 + 0.02, y0, FZ + 0.46, 2.18, y0 + 0.02, zt - 0.03), 'oak')
    add(nm, box(1.50, y0 - 0.018, zt - 0.12, 1.70, y0, zt - 0.095), 'oak_d')
    add(nm, box(x0 + 0.05, y0 + 0.02, FZ + 0.47, 2.15, yw - 0.06, FZ + 0.485), 'white')
    for xx in (x0 + 0.05, 2.135):
        add(nm, box(xx, y0 + 0.02, FZ + 0.485, xx + 0.015, yw - 0.06, FZ + 0.70), 'white')
    add(nm, box(x0 + 0.05, yw - 0.075, FZ + 0.485, 2.15, yw - 0.06, FZ + 0.70), 'white')
    for j, (xx, yy) in enumerate(((1.28, y0 + 0.22), (1.62, y0 + 0.24))):
        add(nm, lathe([(0.0, FZ + 0.49), (0.11, FZ + 0.49), (0.115, FZ + 0.60), (0.105, FZ + 0.60), (0.10, FZ + 0.50), (0.0, FZ + 0.50)], n=24, c=(xx, yy)),
            'c_blue' if j == 0 else 'c_white')
    if kp is not None:
        for j, (pr, pal) in enumerate((('dots', 'snack'), ('stripes', 'fresh'))):
            kp.packet(nm, (1.92, y0 + 0.15 + 0.17 * j, FZ + 0.49), (0.18, 0.06, 0.16), pr, pal, 40 + j, yaw=0)
    STORE.append((nm, 'kdrawer', 0))
    # the stone worktop, the sink, the tap, the hob
    add('ktop', box(x0 - 0.01, y0 - 0.025, zt, x1, yw - 0.001, zt + 0.035), 'stone')
    add('ktop', box(x0 - 0.01, yw - 0.02, zt + 0.035, x1, yw - 0.002, zt + 0.12), 'stone')        # upstand
    sxc = 1.55
    add('sink', box(sxc - 0.21, y0 + 0.10, zt + 0.035, sxc + 0.21, y0 + 0.48, zt + 0.040), 'sinkm')
    add('sink', box(sxc - 0.18, y0 + 0.13, zt + 0.040, sxc + 0.18, y0 + 0.45, zt + 0.043), 'c_grey')
    add('tap', tube([(sxc, yw - 0.06, zt + 0.035), (sxc, yw - 0.06, zt + 0.32), (sxc, yw - 0.16, zt + 0.36), (sxc, yw - 0.26, zt + 0.30)], 0.014, n=10), 'metal')
    add('tap', tube([(sxc + 0.07, yw - 0.06, zt + 0.035), (sxc + 0.07, yw - 0.06, zt + 0.10), (sxc + 0.07, yw - 0.12, zt + 0.10)], 0.01, n=8), 'metal')
    hxc = 2.62
    add('hob', box(hxc - 0.28, y0 + 0.07, zt + 0.035, hxc + 0.28, y0 + 0.51, zt + 0.045), 'hob')
    for dx in (-0.13, 0.13):
        for rr in (0.095, 0.06):
            annulus('hob', hxc + dx, y0 + 0.29, rr - 0.008, rr, zt + 0.0465, 'hob_ring')
    # open shelves above: jars, mugs, boxes and packets
    shz = [6.62, 7.00, 7.38]
    for k, z in enumerate(shz):
        add(f'ksh{k}', box(x0, yw - 0.26, z - 0.028, x1, yw - 0.001, z), 'oak')
    fills = ['pasta', 'beans', 'lentils', 'rice', 'coffee', 'candy', 'pasta', 'lentils', 'beans', 'rice']
    for j in range(10):
        nm = f'kj{j}'
        x = x0 + 0.12 + 0.225 * j
        if kp is not None:
            kp.jar(nm, (x, yw - 0.13, shz[0]), 0.062, (0.24, 0.18, 0.21, 0.16)[j % 4], fills[j])
        else:
            add(nm, lathe([(0, shz[0]), (0.06, shz[0]), (0.06, shz[0] + 0.2), (0, shz[0] + 0.2)], n=14, c=(x, yw - 0.13)), 'glass')
        STORE.append((nm, 'jar', j))
    mugs = ['mug_w', 'mug_s', 'mug_b', 'mug_y', 'mug_w', 'mug_s', 'mug_c', 'mug_b']
    for j in range(8):
        nm = f'km{j}'
        x = x0 + 0.10 + 0.17 * j
        mug(nm, x, yw - 0.10, shz[1], mugs[j], yaw=-60, r=0.046, h=0.10)
        if j % 2 == 0:
            mug(nm, x, yw - 0.10, shz[1] + 0.104, mugs[(j + 3) % 8], yaw=-40, r=0.046, h=0.10)
        STORE.append((nm, 'mug', j))
    for j in range(3):                               # stacks of plates and bowls at the shelf's east end
        nm = f'kpl{j}'
        cx = x0 + 1.55 + 0.26 * j
        for q in range(5 if j != 1 else 3):
            z = shz[1] + 0.022 * q
            add(nm, lathe([(0.0, z), (0.10, z), (0.115, z + 0.018), (0.108, z + 0.02), (0.0, z + 0.005)], n=24, c=(cx, yw - 0.13)),
                ['ceramic', 'mug_s', 'ceramic'][j] if q % 2 == 0 else 'ceramic')
        STORE.append((nm, 'mug', 8 + j))
    for j in range(8):
        nm = f'kp{j}'
        x = x0 + 0.14 + 0.28 * j
        if kp is not None:
            if j % 2:
                kp.packet(nm, (x, yw - 0.13, shz[2]), (0.18, 0.07, 0.24), ['confetti', 'waves', 'geo', 'dots'][j % 4], ['snack', 'fresh', 'berry', 'fresh'][j % 4], 60 + j)
            else:
                kp.boxed(nm, (x, yw - 0.13, shz[2]), (0.17, 0.11, (0.26, 0.22, 0.28, 0.24)[j % 4]), ['stripes', 'dots', 'geo', 'check'][j % 4],
                         ['fresh', 'pastel', 'fresh', 'pastel'][j % 4], 70 + j)
        else:
            add(nm, box(x - 0.08, yw - 0.2, shz[2], x + 0.08, yw - 0.06, shz[2] + 0.2), 'c_butter')
        STORE.append((nm, 'pack', j))
    # plates stacked on the worktop corner and a chopping board
    add('plates', lathe([(0.0, zt + 0.035), (0.12, zt + 0.035), (0.125, zt + 0.10), (0.0, zt + 0.10)], n=24, c=(3.05, yw - 0.20)), 'ceramic')
    add('plates', box(1.90, yw - 0.04, zt + 0.04, 2.24, yw - 0.02, zt + 0.32), 'oak')
    STORE.append(('plates', 'kitem', 0))


# ------------------------------------------------------------------------------------------- fx pieces
N_PUFF = 52
N_COLD = 40
N_WARM = 22
N_RING = 24


def build_fx():
    for k in range(N_PUFF):
        if BLENDER_RUN:
            card(f'puf{k}', 'puff', 1.0)
        else:
            add(f'puf{k}', ellipsoid((0, 0, 0), (0.5, 0.05, 0.5), 8), 'puff')
    for k in range(N_COLD):
        if BLENDER_RUN:
            card(f'cold{k}', 'cold', 1.0)
        else:
            add(f'cold{k}', ellipsoid((0, 0, 0), (0.03, 0.03, 0.03), 5), 'cold')
    for k in range(N_WARM):
        if BLENDER_RUN:
            card(f'warm{k}', 'warm', 1.0)
        else:
            add(f'warm{k}', ellipsoid((0, 0, 0), (0.02, 0.02, 0.02), 5), 'warm')
    r = SUN[2] + 0.05
    for k in range(N_RING):                         # the sun's outline, drawn segment by segment
        a0 = math.pi / 2 - 2 * math.pi * k / N_RING
        a = np.linspace(a0, a0 - 2 * math.pi / N_RING - 0.02, 5)
        add(f'ring{k}', tube([(SUN[0] + r * math.cos(p), PY0 - 0.035, SUN[1] + r * math.sin(p)) for p in a], 0.026, n=8, caps=True), 'xline')
    # the roller that unrolls the picture
    add('roller', tube([(0.0, PY0 - 0.08, PZ0 - 0.02), (0.0, PY0 - 0.08, PZ1 + 0.02)], 0.07, n=14), 'steel')
    add('roller', tube([(0.0, PY0 - 0.08, PZ1 + 0.02), (0.0, PY0 - 0.08, PZ1 + 0.06)], 0.03, n=8), 'frame')
    build_car('car')


LOOK = dict(skin=(226, 186, 158), top=(84, 132, 124), bottom=(118, 138, 168), shoes=(240, 240, 236), sole=(200, 196, 190),
            hair=(104, 70, 48), hair_style='pony', sleeves='long')
SHE = None


def build():
    global SHE
    materials()
    build_block()
    build_scenery()
    build_billboard()
    build_box()
    build_interior()
    build_bedwall()
    build_kitchen()
    build_fx()
    add('mug', lathe([(0.0, 0.0), (0.040, 0.0), (0.043, 0.008), (0.043, 0.092), (0.038, 0.092), (0.038, 0.012), (0.0, 0.012)], n=20), 'mug_y')
    add('mug', tube([(0.044, 0, 0.07), (0.072, 0, 0.065), (0.072, 0, 0.03), (0.044, 0, 0.025)], 0.007, n=6), 'mug_y')
    if not BLENDER_RUN:
        for bb in (box(-600, 800, -40, 600, 802, 400), box(-600, -802, -40, 600, -800, 400), box(-802, -800, -40, -800, 800, 400),
                   box(800, -800, -40, 802, 800, 400), box(-800, -800, 398, 800, 800, 400)):
            add('skybox', bb, 'sky')
    add('_t', (np.array([[[0, 0, -60.0], [0.001, 0, -60.0], [0, 0.001, -60.0]]]), np.array([[[0, 0, 1.0]] * 3])), 'base')
    SHE = fg.Person('she', 'woman', look=LOOK).build('stand', at=(0.15, 1.2, 0.0), floor=FZ)
    if ph is not None and KIT:
        kit_looks()
        ph.model('plant0', 'potted_plant_04', at=(3.10, YI1 - 0.40, FZ + 0.915), height=0.42, yaw=20, proxy_mat='tree')
        ph.model('kettle', 'vintage_electric_kettle', at=(2.98, YI1 - 0.34, FZ + 0.915), height=0.24, yaw=-30, proxy_mat='c_white')
        ph.model('bowl', 'wooden_bowl_01', at=(2.05, YI1 - 0.36, FZ + 0.915), height=0.08, yaw=0, proxy_mat='oak')
        for k, (x, y) in enumerate(((2.02, YI1 - 0.38), (2.09, YI1 - 0.34), (2.05, YI1 - 0.41))):
            ph.model(f'apple{k}', 'food_apple_01', at=(x, y, FZ + 0.945), height=0.07, yaw=40 * k, proxy_mat='c_coral')
        ph.model('logbask', 'wicker_basket_01', at=(1.32, 0.36, FZ), height=0.14, size=None, yaw=0, proxy_mat='basket')
        ph.model('lantern', 'Lantern_01', at=(-2.05, YI1 - 0.22, FZ + BED['h'] + 0.05), height=0.26, yaw=15, proxy_mat='metal')
        ph.model('vase', 'ceramic_vase_01', at=(-2.22, YI0 + 0.18, BENCH[4] + 0.07), height=0.20, yaw=0, proxy_mat='c_white')
        ph.credits(HERE)


# ------------------------------------------------------------------------------------------- beat sheet (seconds)
VO = [(0.08, 2.47), (2.69, 5.63), (5.85, 8.78), (9.00, 12.62), (12.84, 16.53), (16.75, 19.06), (19.28, 23.29),
      (23.51, 27.95), (28.16, 32.26), (32.48, 36.00), (36.49, 39.69)]
REW = 2.60                                        # rewind to the empty field
COL_LAND = 3.12
GIRDER_LAND = 3.78
PANEL_LAND = 4.08
WIPE = (4.48, 5.10)
CAR_PASSES = [(1.35, 2.45, -7.55, 1), (5.02, 5.90, -7.55, -1), (24.42, 25.12, -9.25, 1), (25.55, 26.45, -7.55, -1), (26.95, 27.85, -7.55, 1),
              (39.9, 41.8, -9.25, 1)]           # (t0, t1, lane y, direction)
XRAY1 = (5.92, 6.18)
FRAME_T0, FRAME_DT = 6.28, 0.095
SKIN_T = dict(sk_back=7.72, sk_bot=7.72, sk_w=7.92, sk_e=8.12, sk_roof=8.36)
RUNG_T0, RUNG_DT = 9.18, 0.05
CLIMB = (9.85, 11.80)                            # she climbs rungs 4..10 (her head reaches the hatch)
HATCH_OPEN = (11.92, 12.26)
EMERGE = (12.28, 12.84)
INS_T = [13.02 + 0.27 * k for k in range(6)] + [15.62, 15.90, 15.05, 15.33]
INS_OTHER = 16.05                                 # front and roof insulation (not in view)
PLB_T0, PLB_DT = 16.92, 0.11                      # back-wall plank rows
FLOOR_T0, FLOOR_DT = 18.05, 0.05
PL_END_T = dict(pl_w=18.82, pl_e=18.98, pl_f=19.10, pl_c=17.0)
BENCH_T, CUSHION_T, HEARTH_T, STOVE_T, LOGS_T = 19.46, 19.66, 19.74, 19.92, 20.24
CHIM = (20.78, 21.20)                             # the three sections telescope up
CAP_T = 21.34
FIRE = 22.10                                      # click; the glow ramps up over 0.45 s
RING_T = (23.78, 24.46)
BEDWALL_T = 28.26
BED_FOLD = (28.95, 29.72)
BEDDING_T = 29.76
BOOK_T0 = 28.40
CUBBY_T0 = 28.32
BDR_T = (31.02, 31.28)
KBASE_T, KTOP_T, SINK_T, TAP_T, HOB_T = 32.52, 32.62, 33.20, 33.30, 33.40
KSH_T = [32.68, 32.73, 32.78]
JAR_T0, MUG_T0, PACK_T0 = 32.84, 33.08, 33.40
KDR_T = 35.02
PEG_T = 35.42
PAYOFF = 36.49


def cutaway(t):
    """The roof is off (with its pale-blue outline)."""
    if REST:
        return station(t) in CUT_SHOTS
    return shot_of(t) in CUT_SHOTS


def xray_pic(t):
    """0..1: how far the picture has faded (1 = 25 % left), in line 3."""
    if REST:
        return 0.0
    if XRAY1[0] <= t < 9.0:
        return smooth(c01((t - XRAY1[0]) / (XRAY1[1] - XRAY1[0])))
    return 0.0


def col_cut(t):
    if REST:
        return station(t) in COLCUT_SHOTS
    return shot_of(t) in COLCUT_SHOTS


def wipe_x(t):
    """The unrolled edge of the picture (x); beyond it the bare panel shows."""
    if REST or t < REW:
        return PX1 + 1.0
    if t < WIPE[0]:
        return PX0 - 0.2
    return PX0 - 0.2 + (PX1 - PX0 + 0.4) * smooth(c01((t - WIPE[0]) / (WIPE[1] - WIPE[0])))


def fire(t):
    """0..1: the stove's fire (the hook shows it lit)."""
    if REST or t < REW:
        return 1.0
    return smooth(c01((t - FIRE - 0.05) / 0.45))


def sun_glow(t):
    """The warm glow seeping through the mesh (the hook and the end)."""
    if t < REW:
        return 1.0
    if t >= 39.75 or REST:
        return 1.0
    return 0.0


# ------------------------------------------------------------------------------------------- camera
def P_(x, y, z, yaw, pitch, vf=60.0):
    return dict(pos=(x, y, z), yaw=yaw, pitch=pitch, vf=vf)


def look(x, y, z, tx, ty, tz, vf=60.0):
    dx, dy, dz = tx - x, ty - y, tz - z
    return P_(x, y, z, math.degrees(math.atan2(dx, dy)), math.degrees(math.atan2(dz, math.hypot(dx, dy))), vf)


CH = (STOVE[0], STOVE[1], 9.24)                   # the chimney top
ST = [
    (0.00, 1.35, (look(3.00, -8.00, 7.60, 0.20, 0.2, 8.10, 60), look(5.0, -20.5, 3.6, 0.2, 0.2, 6.1, 48))),   # 0 hook: smoke ring at the lens, pull back
    (1.35, 2.60, (look(-9.0, -9.5, 1.0, 0.0, 0.5, 5.5, 56), look(-7.5, -10.0, 1.2, 0.0, 0.5, 5.6, 56))),   # 1 low by the road, a car zips past
    (2.60, 3.55, (look(2.6, -13.2, 1.55, 0.0, 1.0, 3.2, 62), look(1.9, -12.4, 1.75, 0.0, 1.0, 3.6, 62))),           # 2 rewind: empty field, the column drops in
    (3.55, 4.35, (look(-3.4, -9.6, 3.0, 0.0, 0.2, 5.5, 56), look(-2.7, -9.1, 3.4, 0.0, 0.2, 5.8, 56))),             # 3 the girder and the panel land
    (4.35, 5.85, (look(1.6, -14.6, 1.0, 0.0, 0.0, 4.9, 58), look(1.0, -12.6, 1.2, 0.0, 0.0, 5.0, 58))),   # 4 the picture unrolls; a car passes
    (5.85, 7.55, (look(-8.2, -8.6, 9.2, 0.0, 1.2, 6.0, 50), look(-5.2, -10.4, 8.2, 0.0, 1.2, 6.2, 50))),            # 5 x-ray: the box frame builds
    (7.55, 9.00, (look(6.0, -6.6, 9.4, 0.4, 1.3, 6.3, 50), look(5.0, -7.4, 8.8, 0.4, 1.3, 6.3, 50))),               # 6 the skins go on
    (9.00, 9.75, (look(1.7, -3.2, 0.9, 0.0, 1.5, 1.7, 56), look(1.5, -3.0, 3.9, 0.0, 1.5, 4.0, 56))),   # 7 the column cut open: rungs pop up
    (9.75, 11.80, (look(-1.30, -1.45, 2.40, 0.0, 1.4, 2.70, 58), look(-1.20, -1.35, 4.30, 0.0, 1.4, 4.50, 58))),   # 8 she climbs
    (11.80, 12.84, (look(-1.55, 0.30, 7.25, 0.05, 1.40, 5.55, 64), look(-1.40, 0.38, 7.15, 0.05, 1.40, 5.65, 64))),  # 9 the hatch opens, she comes up
    (12.84, 14.90, (look(2.6, -1.0, 10.3, -0.6, 2.0, 6.0, 60), look(2.1, -1.1, 10.1, -0.6, 2.0, 6.0, 60))),   # 10 money shot: insulation (back wall)
    (14.90, 16.75, (look(-2.9, 0.55, 6.6, 2.5, 1.6, 6.5, 68), look(-2.7, 0.70, 6.75, 2.5, 1.5, 6.6, 68))),   # 11 insulation: the end walls, cold bouncing off
    (16.75, 17.95, (look(-2.90, 0.60, 6.35, 1.2, 2.43, 6.3, 70), look(-2.75, 0.70, 6.45, 1.4, 2.43, 6.35, 70))),   # 12 inside: oak rows slide in
    (17.95, 19.28, (look(2.9, 0.45, 6.9, -1.0, 1.6, 5.3, 66), look(2.7, 0.60, 6.85, -1.2, 1.6, 5.3, 66))),   # 13 floor boards and end walls, from above
    (19.28, 20.55, (look(-1.90, 2.05, 6.80, 0.6, 0.45, 5.55, 64), look(-1.75, 1.95, 6.70, 0.7, 0.45, 5.60, 64))),   # 14 the bench and the stove drop in
    (20.55, 21.85, (look(2.4, -2.4, 7.9, 0.75, 0.5, 8.8, 48), look(2.1, -2.1, 8.05, 0.75, 0.5, 8.9, 48))),   # 15 outside: the chimney telescopes up
    (21.85, 23.51, (look(1.55, 1.85, 6.45, 0.75, 0.55, 5.72, 56), look(1.45, 1.70, 6.38, 0.75, 0.55, 5.72, 56))),   # 16 she lights the fire
    (23.51, 25.00, (look(-1.8, -9.5, 3.0, -0.55, -0.1, 6.5, 40), look(-1.3, -7.8, 3.6, -0.55, -0.1, 6.5, 38))),   # 17 from the road: the sun outline
    (25.00, 26.62, (look(0.75, 1.55, 6.55, -0.6, 0.0, 6.45, 58), look(0.50, 1.35, 6.50, -0.6, 0.0, 6.45, 58))),      # 18 inside: you can see out
    (26.62, 28.16, (look(5.5, -12.5, 1.1, -0.3, 0.0, 5.8, 52), look(4.5, -12.0, 1.3, -0.3, 0.0, 5.9, 52))),   # 19 from the road: nobody sees in
    (28.16, 29.90, (look(1.40, 0.90, 6.30, -2.4, 1.85, 5.9, 58), look(1.25, 1.00, 6.25, -2.4, 1.85, 5.9, 58))),   # 20 the bed folds down
    (29.90, 30.90, (look(-0.60, 0.85, 6.30, -2.2, 2.3, 7.05, 60), look(-0.75, 0.95, 6.25, -2.2, 2.3, 7.10, 60))),   # 21 books
    (30.90, 31.55, (look(-0.55, 1.95, 6.95, -1.3, 0.6, 5.35, 60), look(-0.70, 1.85, 6.90, -1.3, 0.6, 5.35, 60))),   # 22 the cubbies
    (31.55, 32.48, (look(-3.00, 1.55, 6.65, -1.6, 0.6, 5.35, 58), look(-2.85, 1.45, 6.60, -1.6, 0.6, 5.35, 58))),   # 23 the bench drawers
    (32.48, 33.60, (look(1.55, 0.35, 6.70, 2.3, 2.2, 6.0, 64), look(1.45, 0.40, 6.62, 2.4, 2.2, 6.0, 64))),   # 24 the kitchen lands
    (33.60, 34.90, (look(0.90, 0.50, 6.90, 2.4, 2.43, 6.6, 62), look(1.00, 0.60, 6.95, 2.4, 2.43, 6.6, 62))),   # 25 jars and mugs
    (34.90, 36.49, (look(3.10, 1.80, 7.40, -2.5, 1.0, 5.8, 74), look(2.90, 1.70, 7.35, -2.5, 1.0, 5.8, 74))),   # 26 the whole room; a drawer; the pegs
    (36.49, 38.05, (look(-5.6, 0.2, 9.4, 0.3, 1.3, 6.0, 54), look(-5.1, 1.2, 9.3, 0.3, 1.3, 6.0, 54))),   # 27 payoff: the cabin from above
    (38.05, 39.75, (look(1.35, 1.25, 6.65, -0.7, 0.0, 6.30, 56), look(1.25, 1.15, 6.60, -0.7, 0.0, 6.30, 56))),   # 28 her with a mug by the stove
    (39.75, DUR, (look(-6.0, -11.5, 5.0, 0.3, 0.4, 6.8, 50), look(-3.0, -13.0, 5.6, 0.3, 0.4, 6.8, 50))),   # 29 final wide: smoke from the chimney
]
CUT_SHOTS = (10, 11, 27)
COLCUT_SHOTS = (7, 8)
INSIDE_SHOTS = (9, 11, 12, 13, 14, 16, 18, 20, 21, 22, 23, 24, 25, 26, 28)
PAN = 12.0
SHAKES = []


def station(t):
    return min(len(ST) - 1, int(t))


def _pose(a, b, s):
    c = lerp_cam(a, b, s, lift=0.0)
    c['vfov'] = a['vf'] + (b['vf'] - a['vf']) * s
    return c


def shake(c, t):
    for t0, amp in SHAKES:
        tau = t - t0
        if 0 < tau < 0.45:
            k = amp * math.exp(-tau / 0.09)
            p = np.array(c['pos']) + 0.03 * k * np.array([math.sin(2 * math.pi * 17 * tau), 0.4 * math.cos(2 * math.pi * 13 * tau),
                                                            math.sin(2 * math.pi * 23 * tau + 0.6)])
            c = dict(c); c['pos'] = tuple(p); c['pitch'] = c['pitch'] + 0.7 * k * math.sin(2 * math.pi * 19 * tau)
    return c


def pan_of(i):
    if i in (0, 29):
        return 0.0
    return PAN * (1 if i % 2 else -1)


def shot_of(t):
    for i, (t0, t1, _) in enumerate(ST):
        if t < t1:
            return i
    return len(ST) - 1


AMP = 2.0                                          # each shot travels this many times its (start, end) span
AMP_SHOT = {7: 1.15, 8: 1.2, 12: 2.6}                       # the column shots: keep inside the bore and above ground
ORBIT = {27: 16.0}    # roof-off views orbit the box (degrees over the shot)
ORBIT_C = (0.0, 1.3)


def camera(t):
    if REST:
        st = ST[station(t)][2]
        c = dict(st[1] if REST_END else st[0])
        c['vfov'] = c.pop('vf')
        return c
    i = shot_of(t)
    t0, t1, (a, b) = ST[i]
    u = c01((t - t0) / (t1 - t0))
    if i == 0:
        s = 1 - (1 - u) ** 3.2
        c = _pose(a, b, s)
    else:
        if i == len(ST) - 1:
            s = 0.7 * u + 0.3 * math.sin(math.pi * u / 2)
        else:
            s = 0.85 * u + 0.15 * (1 - (1 - u) ** 2)
        k = AMP_SHOT.get(i, AMP)
        a2 = dict(a); b2 = dict(b)
        mid = {q: 0.5 * (np.array(a[q] if q == 'pos' else [a[q]]) + np.array(b[q] if q == 'pos' else [b[q]])) for q in ('pos', 'yaw', 'pitch')}
        for q in ('pos', 'yaw', 'pitch'):
            va = np.array(a[q] if q == 'pos' else [a[q]], float); vb = np.array(b[q] if q == 'pos' else [b[q]], float)
            na = mid[q] + (va - mid[q]) * k; nb = mid[q] + (vb - mid[q]) * k
            a2[q] = tuple(na) if q == 'pos' else float(na[0]); b2[q] = tuple(nb) if q == 'pos' else float(nb[0])
        c = _pose(a2, b2, s)
        if i in ORBIT:
            ang = math.radians(ORBIT[i] * (s - 0.5))
            px, py, pz = c['pos']
            dx, dy = px - ORBIT_C[0], py - ORBIT_C[1]
            c['pos'] = (ORBIT_C[0] + dx * math.cos(ang) - dy * math.sin(ang), ORBIT_C[1] + dx * math.sin(ang) + dy * math.cos(ang), pz)
            c['yaw'] -= math.degrees(ang)
        else:
            c['yaw'] += pan_of(i) * (s - 0.5)
    return shake(c, t)


def inside(t):
    if REST:
        return station(t) in INSIDE_SHOTS
    return shot_of(t) in INSIDE_SHOTS


# ------------------------------------------------------------------------------------------- lights (fixed slots)
LSKY = (2.4, 2.6, 3.0)
LSUN = (26000.0, 25000.0, 23000.0)
LFILL = (2.0, 1.90, 1.72)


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


FILL_IN = 1.0                                     # interior fill scale (tuned on look tests)


def lights(mats4, vis):
    t = tl_t(mats4)
    pv = 0.0 if BLENDER_RUN else 1.0
    ins = 1.0 if inside(t) else 0.0
    cut = 1.0 if cutaway(t) else 0.0
    box_on = 1.0 if (REST or t < REW or t >= SKIN_T['sk_roof']) else 0.0
    Ls = []
    Ls.append(rect_light((-800.0, -800.0, 390.0), (0.0, 1600.0, 0.0), (1600.0, 0.0, 0.0), kk(LSKY, pv), always=1))     # 0 sky (preview)
    sc = np.array([0.0, 0.0, 6.0]) - SUN_DIR * 80.0
    Ls.append(spot_rect(tuple(sc), tuple(SUN_DIR), 1.6, kk(LSUN, pv), 0.0))                                        # 1 sun (preview)
    Ls.append(facing((0.0, 1.30, CZ - 0.06), (0, 0, -1), 5.6, 1.6, kk(LFILL, 2.6 * ins * FILL_IN)))               # 2 ceiling fill
    Ls.append(facing((0.0, 0.35, CZ - 0.25), (0, 1, -0.55), 5.8, 0.9, kk(LFILL, 2.2 * ins * FILL_IN)))            # 3 onto the north wall
    Ls.append(facing((0.0, 2.05, CZ - 0.25), (0, -1, -0.6), 5.8, 0.9, kk(LFILL, 1.6 * ins * FILL_IN)))            # 4 onto the bench wall
    ext = 0.0 if inside(t) else 1.0
    Ls.append(facing((0.0, -18.0, 7.0), (0, 1, -0.12), 14.0, 6.0, kk(LFILL, 0.55 * ext)))                          # 5 soft fill on the picture
    Ls.append(facing((STOVE[0], STOVE[1] + 0.50, FZ + 0.45), (0.0, 1.0, 0.15), 0.18, 0.2, kk((5.0, 3.9, 2.8), fire(t) * (1.0 if ins or REST else 0.0))))  # 6 the fire
    cc = 1.0 if col_cut(t) else 0.0
    Ls.append(facing((0.0, CY - 0.30, 2.6), (0, 1, 0.05), 0.7, 4.6, kk(LFILL, 1.5 * cc)))                          # 7 inside the column
    Ls.append(facing((0.0, 1.00, 8.7), (0, 0.35, -1), 6.4, 2.6, kk(LFILL, 1.6 * cut)))                                # 8 the roof-off box from above
    Ls.append(facing((0.0, 1.30, CZ - 0.10), (0, 0, -1), 4.0, 1.4, kk((3.0, 2.7, 2.3), 1.0 if shot_of(t) == 9 else 0.0)))  # 9 the empty box (hatch shot)
    return Ls


BLENDER = dict(
    exposure=-0.35,
    persistent=False,
    look='AgX - Medium High Contrast',
    separate=[],
    glass=[],
    translucent={'blind': 0.3, 'frost': 0.7},
    fill_lights=[2, 3, 4, 5, 6, 7, 8, 9],
    bake_px={},
    shutter=0.25,
    geo_bevel=0.004,
    geo_bevel_skip=('lawn', 'road', 'ground', 'base', 'fence', 'tree', 'ftree', 'hills', 'village', 'car', 'col_', 'girder', 'panel',
                    'sunpic', 'fb_', 'fp', 'fr_', 'deck', 'sk_', 'ins_', 'pl_', 'fl', 'skyl', 'skyglass', 'xo_', 'lad_', 'rung', 'puf',
                    'cold', 'warm', 'ring', 'roller', 'she', 'skybox', '_t', 'plant', 'kettle', 'bowl', 'apple', 'logbask', 'lantern',
                    'vase', 'stove', 'flue', 'chim', 'logs', 'duvet', 'pillow', 'cushion', 'jacket', 'bag', 'hat', 'mug', 'km', 'kj',
                    'kp', 'bk', 'cb', 'ledge', 'plates', 'tap', 'sink', 'hob', 'rug', 'bed', 'bdr', 'kdr'),
    transparent_bounces=4,
    sun=dict(strength=4.2, color=(1.0, 0.955, 0.89), dir=tuple(SUN_DIR), angle=1.2),
)


# ------------------------------------------------------------------------------------------- motion helpers
def land_z(t, t1, dur, h, bounce=0.04):
    """Drop from h over dur, landing at t1 with a small crisp settle (no rubbery bounce)."""
    if t < t1:
        u = c01((t - (t1 - dur)) / dur)
        return h * (1 - u * u)
    tau = t - t1
    return bounce * h * math.exp(-tau / 0.05) * abs(math.sin(math.pi * tau / 0.10))


def settle_s(t, t1, amp=0.03):
    tau = t - t1
    if tau < 0:
        return 1.0
    return 1 + amp * math.exp(-tau / 0.07) * math.sin(2 * math.pi * tau / 0.15)


def billboard(t, c, g, squash=1.0):
    cp = np.array(camera(t)['pos'])
    d = cp - c; d /= np.linalg.norm(d) + 1e-9
    yaw = math.atan2(d[0], -d[1])
    pitch = math.atan2(d[2], math.hypot(d[0], d[1]))
    return T(*c) @ R('z', yaw) @ R('x', pitch) @ S(g, g, g * squash)


def ramp(t, a, b):
    return smooth(c01((t - a) / (b - a)))


def done(t):
    """The finished state: the hook (the payoff teased) and the rest probes."""
    return REST or t < REW


def dropper(t1, dur, h, bounce=0.035, pre=0.0):
    """A piece that drops in from h above (out of frame) and lands at t1."""
    def f(t):
        if done(t):
            return I4, True
        if t < t1 - dur - pre:
            return I4, False
        return T(0, 0, land_z(t, t1, dur, h, bounce)), True
    return f


def slider(t1, dur, off, bounce=0.02):
    """A piece that slides in from off (a vector) and stops at t1 with a small settle."""
    off = np.array(off, float)
    def f(t):
        if done(t):
            return I4, True
        if t < t1 - dur:
            return I4, False
        if t < t1:
            u = c01((t - (t1 - dur)) / dur)
            k = (1 - u) ** 2
        else:
            tau = t - t1
            k = -bounce * math.exp(-tau / 0.05) * math.sin(math.pi * min(1.0, tau / 0.10))
        return T(*(off * k)), True
    return f


def popper(t1, cb, dur=0.16):
    """A piece that pops in (scales up from its base centre cb) at t1, with a small settle."""
    def f(t):
        if done(t):
            return I4, True
        if t < t1:
            return I4, False
        tau = t - t1
        s = 0.45 + 0.55 * eob(c01(tau / dur), 1.6) if tau < dur else settle_s(t, t1 + dur, 0.025)
        return about(cb, S(s, s, s)), True
    return f


def base_c(nm):
    lo, hi = rk.bounds(nm)
    return (0.5 * (lo[0] + hi[0]), 0.5 * (lo[1] + hi[1]), lo[2])


# the bed's fold: a hinge along x (see build_bedwall); -90 degrees = up in the cabinet
BED_HINGE = (BED['yw'] - 0.249, FZ + 0.239)


def bed_angle(t):
    if done(t):
        return 0.0
    if t < BED_FOLD[0]:
        return -90.0
    u = c01((t - BED_FOLD[0]) / (BED_FOLD[1] - BED_FOLD[0]))
    e = u * u * (3 - 2 * u) if u < 1 else 1.0
    e = 0.35 * u + 0.65 * (u ** 2.2)              # starts gently, speeds up as it falls, lands hard
    if t > BED_FOLD[1]:
        tau = t - BED_FOLD[1]
        return -2.0 * math.exp(-tau / 0.05) * abs(math.sin(math.pi * tau / 0.09))
    return -90.0 * (1 - e)


def bed_M(t):
    yh, zh = BED_HINGE
    return about((0.0, yh, zh), R('x', math.radians(bed_angle(t))))


def hatch_angle(t):
    """The hatch leaf (degrees, about the west-edge hinge; 105 = open, leaning west)."""
    if done(t):
        return 0.0
    if HATCH_OPEN[0] <= t < 12.84:
        return 105.0 * eob(c01((t - HATCH_OPEN[0]) / (HATCH_OPEN[1] - HATCH_OPEN[0])), 1.1)
    return 0.0


# ------------------------------------------------------------------------------------------- the person
def idle(t, turn=0.0):
    w = math.sin(2 * math.pi * 0.35 * t)
    q = dict(fg.POSES['stand'])
    q.update(sh_l=6, sh_r=8, sh_l_out=7, sh_r_out=7, elbow_l=16, elbow_r=18, spine=3 + 1.0 * w, neck=4, neck_turn=turn + 4 * w)
    q['hip_l'] = 3; q['knee_l'] = 5
    return q


def climb_pose(u, k):
    """One rung (u 0..1): the lifting foot goes up a rung; the hand on that side moves up to the next rung."""
    lead = 'r' if k % 2 == 0 else 'l'
    trail = 'l' if lead == 'r' else 'r'
    s = math.sin(math.pi * c01(u * 1.1))
    q = dict(fg.POSES['stand'])
    q[f'hip_{lead}'] = 40 + 30 * s; q[f'knee_{lead}'] = 62 + 30 * s; q[f'ankle_{lead}'] = 10
    q[f'hip_{trail}'] = 12; q[f'knee_{trail}'] = 14 + 10 * (1 - s); q[f'ankle_{trail}'] = -6
    q['spine'] = 10; q['neck'] = -12
    q[f'sh_{lead}'] = 132 + 16 * s; q[f'elbow_{lead}'] = 40 - 12 * s
    q[f'sh_{trail}'] = 120; q[f'elbow_{trail}'] = 48
    q['sh_l_out'] = 12; q['sh_r_out'] = 12
    return q


def push_up_pose(t):
    """At the top of the ladder: the right hand pushes the hatch up (touching it), the left hand on a rung."""
    u = c01((t - (HATCH_OPEN[0] - 0.20)) / 0.45)
    q = climb_pose(0.0, 1)
    q.update(sh_r=150 + 18 * smooth(u), sh_r_out=10, elbow_r=40 - 28 * smooth(u), neck=-22, spine=6)
    return q


def crouch_light(t):
    """Crouched at the stove door; the right hand reaches to the door (strike at FIRE), then draws back a little."""
    q = dict(fg.POSES['crouch'])
    g = ramp(t, FIRE - 0.45, FIRE - 0.05) * (1 - 0.35 * ramp(t, FIRE + 0.35, FIRE + 0.8))
    q.update(sh_l=40 + 24 * g, sh_l_out=6, elbow_l=34 - 14 * g, sh_r=30, sh_r_out=14, elbow_r=60, spine=26, neck=14 + 6 * g,
             neck_turn=8)
    return q


def sit_side(t, mugpose=False):
    """Sitting sideways on the window bench, knees drawn up, facing west; the head turns to the window."""
    q = dict(fg.POSES['sit_knees'])
    w = math.sin(2 * math.pi * 0.3 * t)
    q.update(hip_l=118, hip_r=108, knee_l=96, knee_r=84, ankle_l=-14, ankle_r=-12, spine=8 + 1.0 * w, neck=6,
             neck_turn=36 + 3 * w)
    if mugpose:
        q.update(sh_r=40, sh_r_out=2, elbow_r=46, sh_l=38, sh_l_out=2, elbow_l=48, neck=10, neck_turn=30 + 3 * w)
    else:
        q.update(sh_r=36, sh_r_out=8, elbow_r=62, sh_l=34, sh_l_out=8, elbow_l=64)
    return q


SIT_AT = (0.02, 0.33, 270.0)                      # on the bench's east end, facing west, her back to the stove
SIT_SEAT = BENCH[4] + 0.11
STAND_AT = (0.60, 1.20, 60.0)                      # in the box while the walls go in, looking north
WATCH_AT = (0.90, 1.55, 200.0)                    # watching the bench and the stove land
CROUCH_AT = (0.52, 1.00, 165.0)
_WALKS = {}


def she_state(t):
    """(pose, M, visible) of her."""
    w = SHE
    if done(t):
        q = sit_side(t, True)
        return q, w.root(q, SIT_AT, seat=SIT_SEAT), True
    if t < CLIMB[0]:
        q = climb_pose(0.0, 0)
        return q, w.root(q, (0.0, LAD_Y - 0.40, 0.0), floor=RUNG_Z[4]), False
    if t < CLIMB[1]:                                             # rungs 4 .. 10, a step every 0.27 s
        n = 6
        u_all = (t - CLIMB[0]) / (CLIMB[1] - CLIMB[0]) * n
        k = min(n - 1, int(u_all)); u = u_all - k
        q = climb_pose(u, k)
        z0, z1 = RUNG_Z[4 + k], RUNG_Z[5 + k]
        z = z0 + (z1 - z0) * smooth(c01((u - 0.2) / 0.7))
        return q, w.root(q, (0.0, LAD_Y - 0.40, 0.0), floor=z), True
    if t < EMERGE[0]:                                            # at the top: pushes the hatch up
        q = push_up_pose(t)
        return q, w.root(q, (0.0, LAD_Y - 0.40, 0.0), floor=RUNG_Z[10]), True
    if t < 12.84:                                                # up through the hatch: two more rungs, hands on the floor
        u = c01((t - EMERGE[0]) / (12.84 - EMERGE[0]))
        k = 0 if u < 0.5 else 1
        q = climb_pose((u * 2) % 1.0, k)
        q.update(sh_r=34, sh_l=34, sh_r_out=26, sh_l_out=26, elbow_r=24, elbow_l=24, spine=18, neck=6, neck_turn=-10)
        z = RUNG_Z[10] + (RUNG_Z[12] - RUNG_Z[10]) * smooth(u)
        return q, w.root(q, (0.0, LAD_Y - 0.40, 0.0), floor=z), True
    if 16.75 <= t < 19.28:                                      # out of the plank shots
        q = idle(t)
        return q, w.root(q, STAND_AT, floor=FZ), False
    if t < 19.28:                                               # standing in the box as the walls go in
        turn = 18 * math.sin(2 * math.pi * 0.12 * (t - 12.84))
        q = idle(t, turn)
        return q, w.root(q, STAND_AT, floor=FZ), True
    if t < 21.85:                                               # watching the bench and the stove land
        q = idle(t, -8)
        return q, w.root(q, WATCH_AT, floor=FZ), True
    if t < 23.51:                                               # lighting the fire
        q = crouch_light(t)
        return q, w.root(q, CROUCH_AT, floor=FZ), True
    mugp = t >= PAYOFF
    q = sit_side(t, mugp)
    return q, w.root(q, SIT_AT, seat=SIT_SEAT), True


def people(tl):
    cache = {}

    def sw(t):
        if t not in cache:
            if len(cache) > 64:
                cache.clear()
            cache[t] = she_state(t)
        return cache[t]
    SHE.animate(tl, pose=lambda t: sw(t)[0], M=lambda t: sw(t)[1], visible=lambda t: sw(t)[2])

    def mug_fn(t):
        q, M, vis = sw(t)
        if not (done(t) or t >= PAYOFF) or not vis:
            return I4, False
        Ms = SHE.fk(q, M)
        p = SHE.p
        hr = (Ms['farm_r'] @ np.array([0.0, 0.0, -p['fore'] - 0.03, 1.0]))[:3]
        hl = (Ms['farm_l'] @ np.array([0.0, 0.0, -p['fore'] - 0.03, 1.0]))[:3]
        h = 0.5 * (hr + hl)
        if not (done(t) or t >= PAYOFF):
            return I4, False
        return T(h[0], h[1], h[2] - 0.055) @ R('z', math.radians(200.0)), True
    tl.custom('mug', mug_fn)


def music_cfg():
    M = dict(drop_at=0, chords=[[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62]],
             roots=[45, 41, 43, 40], pluck_bars=[0, 1], riser=False)          # music.py's whole default dict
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

    # ================= the billboard: column, girder, panel, the picture's roller
    tl.custom('col_b', dropper(COL_LAND, 0.30, 9.0, 0.02))
    tl.custom('col_f', lambda t: (dropper(COL_LAND, 0.30, 9.0, 0.02)(t)[0], dropper(COL_LAND, 0.30, 9.0, 0.02)(t)[1] and not col_cut(t)))
    evd(COL_LAND, 'col_thud', 1.0, 'thud', f0=48)
    evd(COL_LAND + 0.02, 'col_deep', 0.7, 'deep')
    SHAKES.append((COL_LAND, 0.55))
    PUFF_EVENTS.append((COL_LAND, (0.0, CY - 0.9, 0.15), (0.0, -1.2, 0.35), 0.75, 7, 0.9))
    tl.custom('girder', dropper(GIRDER_LAND, 0.26, 2.4))
    evd(GIRDER_LAND, 'girder', 0.8, 'clunk', f0=52)
    tl.custom('panel', dropper(PANEL_LAND, 0.28, 2.6))
    tl.custom('sunpic', dropper(PANEL_LAND, 0.28, 2.6))
    evd(PANEL_LAND, 'panel', 0.9, 'clunk', f0=44)
    SHAKES.append((PANEL_LAND, 0.35))

    def roller(t):
        if done(t) or not (WIPE[0] - 0.05 <= t < WIPE[1] + 0.12):
            return I4, False
        x = wipe_x(t)
        return T(x, 0, 0), True
    tl.custom('roller', roller)
    evd(WIPE[0] + 0.02, 'wipe', 0.8, 'swish')
    evd(WIPE[0] + 0.30, 'wipe2', 0.5, 'swish')
    evd(WIPE[1], 'wipe_pop', 0.5, 'pop', f0=520)
    # ================= the box frame (line 3), skins, deck
    for k, nm in enumerate(FRAME):
        t1 = FRAME_T0 + FRAME_DT * k
        if os.environ.get('BB_DBG') and nm.startswith(os.environ['BB_DBG']):
            tl.custom(nm, lambda t: (I4, False))
        elif nm.startswith('fr_'):
            tl.custom(nm, lambda t, f=dropper(t1, 0.18, 1.3, 0.03): (f(t)[0], f(t)[1] and not cutaway(t)))
        else:
            tl.custom(nm, dropper(t1, 0.18, 1.3, 0.03))
        evd(t1, f'{nm}_clunk', 0.55, 'clunk', f0=44 + 5 * k)
    tl.custom('deck', dropper(FRAME_T0 + FRAME_DT * 6 - 0.02, 0.18, 1.0))
    for nm, t1 in SKIN_T.items():
        if nm == 'sk_roof':
            tl.custom(nm, lambda t, f=dropper(t1, 0.22, 1.6): (f(t)[0], f(t)[1] and not cutaway(t)))
        else:
            tl.custom(nm, slider(t1, 0.22, (0, 1.4, 0) if nm in ('sk_back', 'sk_bot') else ((-1.4, 0, 0) if nm == 'sk_w' else (1.4, 0, 0))))
        if nm != 'sk_bot':
            evd(t1, f'{nm}_clack', 0.6, 'clank')
    evd(SKIN_T['sk_roof'] + 0.03, 'box_hit', 0.55, 'hit')
    # the picture's x-ray outline
    tl.custom('xo_pic', lambda t: (I4, xray_pic(t) > 0.3))
    evd(XRAY1[0] + 0.02, 'xray_in', 0.55, 'swish')
    # ================= the column cutaway, the ladder, the hatch
    tl.custom('xo_col', lambda t: (I4, col_cut(t)))
    tl.custom('lad_rail', lambda t: (I4, done(t) or t >= RUNG_T0 - 0.12))
    for k in range(len(RUNG_Z)):
        t1 = RUNG_T0 + RUNG_DT * k
        tl.custom(f'rung{k}', popper(t1, (0.0, LAD_Y, RUNG_Z[k] - 0.02), 0.10))
        evd(t1, f'rung{k}_tink', 0.45, 'pluck_step', note=k)
    evd(RUNG_T0 - 0.12, 'rails', 0.45, 'tink')
    tl.custom('hatch', lambda t: (about((HATCH[0], 0.0, FZ), R('y', -math.radians(hatch_angle(t)))), done(t) or t >= FRAME_T0 + FRAME_DT * 6))
    evd(HATCH_OPEN[0] + 0.02, 'hatch_click', 0.5, 'click')
    evd(HATCH_OPEN[1], 'hatch_open', 0.7, 'clunk', f0=60)
    evd(EMERGE[0] + 0.25, 'hatch_ding', 0.35, 'ding', note=79)
    # ================= insulation (the money shot), planks, floor boards, roof layers
    ins = [f'ins_b{k}' for k in range(6)] + ['ins_w0', 'ins_w1', 'ins_e0', 'ins_e1']
    for k, nm in enumerate(ins):
        t1 = INS_T[k]
        tl.custom(nm, dropper(t1, 0.42, 1.9, 0.02))
        evd(t1, f'{nm}_thud', 0.6 + 0.03 * k, 'thud', f0=58 + 7 * k)
        evd(t1 + 0.01, f'{nm}_pop', 0.35, 'pop', f0=240 + 30 * k)
        PUFF_EVENTS.append((t1, tuple(0.5 * (np.array(rk.bounds(nm)[0]) + np.array(rk.bounds(nm)[1])) * np.array([1, 1, 0]) + np.array([0, 0, 7.5])),
                            (0.0, -0.2, 0.25), 0.22, 1, 0.5))
    evd(12.84, 'money_hit', 0.6, 'hit')
    evd(12.80, 'money_riser', 0.5, 'riser', len=1.2)
    tl.custom('ins_f', lambda t: (I4, done(t) or t >= INS_OTHER))
    tl.custom('ins_r', lambda t: (I4, (done(t) or t >= INS_OTHER) and not cutaway(t)))
    for k in range(10):
        t1 = PLB_T0 + PLB_DT * k
        tl.custom(f'pl_b{k}', slider(t1, 0.20, (3.2, 0, 0), 0.01))
        evd(t1, f'plb{k}', 0.45, 'clack' if k % 2 else 'swish', f0=900 + 40 * k)
    for k in range(14):
        t1 = FLOOR_T0 + FLOOR_DT * k
        tl.custom(f'fl{k}', dropper(t1, 0.16, 0.9, 0.02))
        if k % 2 == 0:
            evd(t1, f'fl{k}', 0.4, 'clack', f0=800 + 30 * k)
    for nm, t1 in PL_END_T.items():
        if nm == 'pl_c':
            tl.custom(nm, lambda t: (I4, (done(t) or t >= PL_END_T['pl_c']) and not cutaway(t)))
        else:
            tl.custom(nm, slider(t1, 0.22, (0, 0, 1.6) if nm == 'pl_f' else ((0.0, -1.8, 0.0)), 0.01))
            evd(t1, f'{nm}_swish', 0.5, 'swish')
    tl.custom('skyl', lambda t: (I4, (done(t) or t >= SKIN_T['sk_roof']) and not cutaway(t)))
    tl.custom('skyglass', lambda t: (I4, (done(t) or t >= SKIN_T['sk_roof']) and not cutaway(t)))
    tl.custom('xo_roof', lambda t: (I4, cutaway(t) and (REST or t > 20.0)))
    tl.custom('xo_roof_l', lambda t: (I4, cutaway(t)))
    # ================= the bench, the stove, the chimney, the fire
    tl.custom('bench', dropper(BENCH_T, 0.24, 1.2))
    evd(BENCH_T, 'bench', 0.7, 'thud', f0=70)
    tl.custom('cushion', dropper(CUSHION_T, 0.18, 0.6))
    evd(CUSHION_T, 'cushion', 0.45, 'pop', f0=300)
    for k in range(2):
        nm = f'bdr{k}'

        def bdr(t, k=k):
            f = dropper(BENCH_T, 0.24, 1.2)(t)
            if not f[1]:
                return f
            ta = BDR_T[k]
            if done(t) or t < ta or t >= 32.48:
                return f
            u = c01((t - ta) / 0.26)
            return T(0, 0.36 * eob(u, 1.15), 0) @ f[0], True
        tl.custom(nm, bdr)
        evd(BDR_T[k] + 0.24, f'bdr{k}_clunk', 0.6, 'clunk', f0=70 + 10 * k)
        evd(BDR_T[k] + 0.28, f'bdr{k}_pop', 0.45, 'pop', f0=420 + 60 * k)
    tl.custom('rug', dropper(BENCH_T - 0.10, 0.18, 0.5))
    tl.custom('vase', popper(CUSHION_T + 0.10, base_c('vase')) if 'vase' in rk.INST else (lambda t: (I4, True)))
    tl.custom('hearth', dropper(HEARTH_T, 0.16, 0.5))
    evd(HEARTH_T, 'hearth', 0.45, 'clack')
    for nm in ('stove', 'stove_glass', 'flue_in'):
        tl.custom(nm, dropper(STOVE_T, 0.24, 1.3))
    evd(STOVE_T, 'stove', 0.9, 'clunk', f0=50)
    evd(STOVE_T + 0.02, 'stove_thud', 0.6, 'thud', f0=62)
    tl.custom('logbask', popper(LOGS_T, base_c('logbask')) if 'logbask' in rk.INST else (lambda t: (I4, True)))
    tl.custom('logs', popper(LOGS_T + 0.08, (1.32, 0.36, FZ)))
    evd(LOGS_T, 'logs', 0.5, 'pop', f0=360)
    evd(LOGS_T + 0.10, 'logs2', 0.4, 'clack')
    tl.custom('chim_col', lambda t: (I4, done(t) or t >= STOVE_T))
    secs = [(ZB1, 8.30), (8.25, 8.70), (8.65, 9.10)]
    for k in range(3):
        def ch(t, k=k):
            if done(t):
                return I4, True
            if t < CHIM[0]:
                return I4, False
            # each section starts hidden in the roof and slides up to its place, one after another
            a = CHIM[0] + k * (CHIM[1] - CHIM[0]) / 3
            u = c01((t - a) / ((CHIM[1] - CHIM[0]) / 3 + 0.06))
            dz = -(secs[k][1] - ZB1 + 0.02) * (1 - eob(u, 1.2))
            return T(0, 0, dz), u > 0.0
        tl.custom(f'chim{k}', ch)
        evd(CHIM[0] + k * (CHIM[1] - CHIM[0]) / 3 + 0.12, f'chim{k}', 0.45, 'tink', f0=600 + 120 * k)
    evd(CHIM[0], 'chim_swish', 0.7, 'swish')
    tl.custom('chim_cap', dropper(CAP_T, 0.16, 0.8))
    evd(CAP_T, 'cap', 0.55, 'clank')
    PUFF_EVENTS.append((CAP_T + 0.12, (CH[0], CH[1], CH[2] + 0.1), (0.15, 0.1, 0.9), 0.30, 3, 1.1))
    evd(CAP_T + 0.14, 'cap_puff', 0.4, 'pop', f0=180)
    evd(FIRE, 'fire_click', 0.6, 'click')
    evd(FIRE + 0.08, 'crackle', 0.55, 'bb_crackle', dur=1.3)
    evd(FIRE + 0.32, 'fire_ding', 0.55, 'ding', note=84)
    # ================= the sun outline (the mesh), the cars
    for k in range(N_RING):
        t1 = RING_T[0] + (RING_T[1] - RING_T[0]) * k / N_RING
        tl.custom(f'ring{k}', lambda t, t1=t1: (I4, (not done(t)) and t1 <= t < 25.0))
    evd(RING_T[0], 'ring_swish', 0.45, 'swish')
    evd(RING_T[1] - 0.05, 'ring_ding', 0.65, 'ding', note=88)

    def car(t):
        for (a, b, y, d) in CAR_PASSES:
            if a <= t < b:
                u = (t - a) / (b - a)
                x = -d * 26.0 + d * 52.0 * u
                return T(x, y, 0.0) @ R('z', 0.0 if d > 0 else math.pi), True
        return I4, False
    tl.custom('car', car)
    for (a, b, y, d) in CAR_PASSES:
        evd(0.5 * (a + b), f'car{a:.0f}', 0.55 if y > -8 else 0.45, 'bb_car', dur=min(1.4, b - a))
    # ================= the bed wall, the bed, books, cubbies, the pegs
    tl.custom('bedwall', dropper(BEDWALL_T, 0.26, 1.1))
    tl.custom('pegs', dropper(BEDWALL_T, 0.26, 1.1))
    evd(BEDWALL_T, 'bedwall', 0.85, 'thud', f0=56)

    def bed(t):
        f = dropper(BEDWALL_T, 0.26, 1.1)(t)
        return f[0] @ bed_M(t), f[1]
    tl.custom('bed', bed)
    evd(BED_FOLD[0] + 0.05, 'bed_creak', 0.45, 'creak', dur=0.8)
    evd(BED_FOLD[0] + 0.30, 'bed_swish', 0.6, 'swish')
    evd(BED_FOLD[1], 'bed_thud', 0.9, 'thud', f0=60)
    SHAKES.append((BED_FOLD[1], 0.3))
    for nm, kind, i in STORE:
        if kind in ('bdrawer', 'kdrawer'):
            continue
        cb = base_c(nm)
        t1 = dict(bedding=BEDDING_T + 0.03 * i, books=BOOK_T0 + 0.09 * i, cubby=CUBBY_T0 + 0.03 * i, pegs=PEG_T + 0.10 * i,
                  jar=JAR_T0 + 0.03 * i, mug=MUG_T0 + 0.03 * i, pack=PACK_T0 + 0.035 * i, kitem=PACK_T0 + 0.30, logs=LOGS_T + 0.08)[kind]
        if kind == 'logs':
            continue
        tl.custom(nm, popper(t1, cb))
        f0 = dict(bedding=300, books=380, cubby=340, pegs=420, jar=460, mug=520, pack=400, kitem=360)[kind]
        step = dict(bedding=40, books=45, cubby=30, pegs=50, jar=35, mug=35, pack=35, kitem=0)[kind]
        evd(t1, f'{nm}_pop', 0.5, 'pop', f0=f0 + step * i)
        if kind == 'books':
            evd(t1 + 0.03, f'{nm}_riffle', 0.35, 'riffle')
    # lantern on the bed ledge pops with the bedding
    if 'lantern' in rk.INST:
        tl.custom('lantern', popper(BEDDING_T + 0.35, base_c('lantern')))
    # ================= the kitchen
    tl.custom('kbase', dropper(KBASE_T, 0.24, 1.2))
    evd(KBASE_T, 'kbase', 0.8, 'thud', f0=64)
    tl.custom('ktop', dropper(KTOP_T, 0.18, 0.7))
    evd(KTOP_T, 'ktop', 0.55, 'clack')
    tl.custom('sink', dropper(SINK_T, 0.15, 0.5))
    evd(SINK_T, 'sink', 0.5, 'tink', f0=900)
    tl.custom('tap', popper(TAP_T, (1.55, YI1 - 0.06, FZ + 0.915)))
    evd(TAP_T, 'tap', 0.45, 'tink', f0=1200)
    tl.custom('hob', dropper(HOB_T, 0.15, 0.5))
    evd(HOB_T, 'hob', 0.5, 'clack')
    evd(HOB_T + 0.12, 'hob_ding', 0.4, 'ding', note=91)
    for k in range(3):
        tl.custom(f'ksh{k}', slider(KSH_T[k], 0.18, (0, -0.9, 0)))
        evd(KSH_T[k], f'ksh{k}', 0.45, 'clack', f0=900 + 120 * k)

    def kdr(t):
        f = dropper(KBASE_T, 0.24, 1.2)(t)
        if done(t) or t < KDR_T or t >= 36.49 or not f[1]:
            return f
        u = c01((t - KDR_T) / 0.28)
        back = c01((t - 36.1) / 0.3)
        return T(0, -0.40 * eob(u, 1.15) * (1 - back), 0) @ f[0], True
    tl.custom('kdr', kdr)
    evd(KDR_T + 0.26, 'kdr_clunk', 0.6, 'clunk', f0=72)
    evd(KDR_T + 0.30, 'kdr_pop', 0.45, 'pop', f0=480)
    for nm, t1 in (('plant0', PACK_T0 + 0.42), ('kettle', PACK_T0 + 0.36), ('bowl', PACK_T0 + 0.46)):
        if nm in rk.INST:
            tl.custom(nm, popper(t1, base_c(nm)))
    for k in range(3):
        if f'apple{k}' in rk.INST:
            tl.custom(f'apple{k}', popper(PACK_T0 + 0.50 + 0.04 * k, base_c(f'apple{k}')))
    # ================= particles: cold (outside, bouncing off the insulation), warm (from the stove), puffs
    rng = np.random.default_rng(12)
    cold = []
    for k in range(N_COLD):
        side = k % 3                                    # 0: behind the box, 1: west, 2: east
        t0 = 13.0 + rng.uniform(0, 3.2)
        if side == 0:
            p0 = np.array([rng.uniform(-3.2, 3.2), YB1 + rng.uniform(1.6, 3.2), rng.uniform(5.3, 7.6)]); v = np.array([rng.uniform(-0.2, 0.2), -1.0, 0.0])
        else:
            sg = -1 if side == 1 else 1
            p0 = np.array([sg * (XB1 + rng.uniform(1.4, 2.8)), rng.uniform(0.2, 2.4), rng.uniform(5.3, 7.6)]); v = np.array([-sg * 1.0, rng.uniform(-0.2, 0.2), 0.0])
        v = v * rng.uniform(1.1, 1.7)
        cold.append((t0, p0, v, side))

    def cold_fn(k):
        t0, p0, v, side = cold[k]
        def f(t):
            if not (t0 <= t < t0 + 2.2) or not (12.84 <= t < 16.75):
                return I4, False
            tau = t - t0
            p = p0 + v * tau
            # bounce off the wall planes (just outside the skins)
            if side == 0 and p[1] < YB1 + 0.06:
                p[1] = 2 * (YB1 + 0.06) - p[1]
            if side == 1 and p[0] > XB0 - 0.06:
                p[0] = 2 * (XB0 - 0.06) - p[0]
            if side == 2 and p[0] < XB1 + 0.06:
                p[0] = 2 * (XB1 + 0.06) - p[0]
            p[2] += 0.08 * math.sin(3 * tau + k)
            fade = min(1.0, tau / 0.2, (2.2 - tau) / 0.3)
            if BLENDER_RUN:
                return billboard(t, p, 0.13 * fade), True
            return T(*p) @ S(fade, fade, fade), True
        return f
    for k in range(N_COLD):
        tl.custom(f'cold{k}', cold_fn(k))
    warm = [(rng.uniform(0, 1.4), rng.uniform(-0.35, 0.35), rng.uniform(-0.35, 0.35), rng.uniform(0.2, 0.55)) for _ in range(N_WARM)]

    def warm_fn(k):
        ph0, dx, dy, vz = warm[k]
        def f(t):
            on = (FIRE + 0.25 <= t < 23.51) or (PAYOFF <= t < 39.75)
            if not on:
                return I4, False
            tau = ((t - ph0) % 1.4)
            p = np.array([STOVE[0] - 0.25 + dx * tau, STOVE[1] + 0.25 + dy * tau, FZ + 0.55 + vz * tau * 1.4])
            g = 0.022 * min(1.0, tau / 0.2, (1.4 - tau) / 0.3)
            if BLENDER_RUN:
                return billboard(t, p, max(g, 0.001)), g > 0.002
            return T(*p) @ S(g / 0.02, g / 0.02, g / 0.02), g > 0.002
        return f
    for k in range(N_WARM):
        tl.custom(f'warm{k}', warm_fn(k))
    # chimney smoke: the hook ring (cards on an expanding ring flying at the lens) and soft wisps (hook, end)
    cam0 = np.array(ST[0][2][0]['pos'])
    ring_dir = cam0 - np.array(CH); ring_dir /= np.linalg.norm(ring_dir)
    ex = np.cross(ring_dir, [0, 0, 1.0]); ex /= np.linalg.norm(ex); ez = np.cross(ex, ring_dir)
    NR = 22
    for j in range(NR):
        a = 2 * math.pi * j / NR
        PUFF_EVENTS.append(('ring', a, ex, ez, ring_dir, NR))
    for t0 in list(np.arange(0.35, REW, 0.55)) + list(np.arange(CAP_T + 0.8, 23.5, 0.8)) + list(np.arange(39.75, DUR, 0.5)):
        PUFF_EVENTS.append((float(t0), (CH[0], CH[1], CH[2] + 0.05), (0.35, 0.2, 1.1), 0.34, 1, 1.6))
    rngp = np.random.default_rng(5)
    slots, ring_slots = [], []
    for e in PUFF_EVENTS:
        if e[0] == 'ring':
            ring_slots.append(e)
            continue
        (t0, c, d, sz, n, life) = e
        for j in range(n):
            slots.append((t0 + 0.03 * j, np.array(c) + rngp.uniform(-0.3, 0.3, 3) * np.array([1, 0.4, 0.3]) * sz,
                          np.array(d) * rngp.uniform(0.7, 1.3) + rngp.uniform(-0.2, 0.2, 3), sz * rngp.uniform(0.7, 1.3), life))
    slots.sort(key=lambda s: s[0])
    nfree = N_PUFF - NR
    per = [[] for _ in range(nfree)]
    for i, s in enumerate(slots):
        per[i % nfree].append(s)

    def puff_fn(k):
        def f(t):
            for (t0, c, d, sz, life) in per[k]:
                if t0 <= t < t0 + life:
                    u = (t - t0) / life
                    p = c + d * (1 - (1 - u) ** 2)
                    g = sz * (0.5 + 1.1 * u) * (1 - smooth(c01((u - 0.55) / 0.45)))
                    if g < 0.03:
                        return I4, False
                    if BLENDER_RUN:
                        return billboard(t, p, g), True
                    return T(*p) @ S(g, g, g), True
            return I4, False
        return f
    for k in range(nfree):
        tl.custom(f'puf{k}', puff_fn(k))

    def ring_fn(e):
        _, a, ex_, ez_, dr, nr = e
        def f(t):
            if t >= 1.35:
                return I4, False
            u = c01((t + 0.35) / 1.5)                  # frame 0 is already mid-puff
            rad = 0.14 + 0.70 * (1 - (1 - u) ** 2)
            c = np.array(CH) + np.array([0, 0, 0.12]) + dr * (2.2 * (1 - (1 - u) ** 2)) + np.array([0, 0, 0.3 * u])
            p = c + rad * (math.cos(a) * ex_ + math.sin(a) * ez_)
            g = (0.30 + 0.34 * u) * (1 - smooth(c01((u - 0.72) / 0.28)))
            if g < 0.02:
                return I4, False
            if BLENDER_RUN:
                return billboard(t, p, g), True
            return T(*p) @ S(g, g, g), True
        return f
    for j, e in enumerate(ring_slots):
        tl.custom(f'puf{nfree + j}', ring_fn(e))
    # ================= sounds: hook, rewind, cuts, payoff
    ev(0.05, 'hook_hit', 1.0, 'hit')
    evd(0.06, 'hook_pop', 0.7, 'pop', f0=160)
    evd(0.12, 'hook_swish', 0.55, 'swish')
    SHAKES.append((0.05, 0.45))
    evd(REW - 0.02, 'rewind', 0.7, 'tr_rewind', dur=0.5)
    evd(1.30, 'hook_riser', 0.4, 'riser', len=1.1)
    ev(PAYOFF, 'payoff_hit', 1.0, 'hit')
    evd(PAYOFF + 0.06, 'payoff_swish', 0.5, 'swish')
    evd(39.80, 'final_chime', 0.45, 'chime2')
    for i, (t0, t1, st) in enumerate(ST):
        if i > 0 and i != 2 and i != len(ST) - 1 and abs(t0 - PAYOFF) > 0.05:
            evd(t0, f'cut{i}', 0.5, 'cut', len=0.22)
    evd(ST[-1][0], 'cut_end', 0.35, 'cut', len=0.3)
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


def _card_shader(m, col, emis, k_alpha=0.75, noise=4.0):
    nt, N, L = _nodes(m)
    N.clear()
    o = N.new('ShaderNodeOutputMaterial'); tr = N.new('ShaderNodeBsdfTransparent')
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
    L.new(tr.outputs['BSDF'], mx.inputs[1]); L.new(df.outputs['BSDF'], mx.inputs[2])
    L.new(mx.outputs['Shader'], o.inputs['Surface'])


def _dot_shader(m, col, emis):
    """Small bright emissive dots (cold and warm particles): a soft round card."""
    _card_shader(m, col, emis, 1.1, noise=0.5)


def _glass_shader(m):
    nt, N, L = _nodes(m)
    N.clear()
    o = N.new('ShaderNodeOutputMaterial')
    tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (0.93, 0.96, 0.97, 1.0)
    gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.03
    fr = N.new('ShaderNodeFresnel'); fr.inputs['IOR'].default_value = 1.5
    mx = N.new('ShaderNodeMixShader')
    L.new(fr.outputs['Fac'], mx.inputs['Fac']); L.new(tr.outputs['BSDF'], mx.inputs[1]); L.new(gl.outputs['BSDF'], mx.inputs[2])
    L.new(mx.outputs['Shader'], o.inputs['Surface'])


def _no_bounce(m):
    """Grass looks green to the camera but bounces neutral light, so the white walls stay white."""
    nt, N, L, out, src = _surface(m)
    if src is None:
        return
    lp = N.new('ShaderNodeLightPath')
    gr = N.new('ShaderNodeBsdfDiffuse'); gr.inputs['Color'].default_value = (0.42, 0.44, 0.44, 1)
    mx = N.new('ShaderNodeMixShader')
    L.new(lp.outputs['Is Camera Ray'], mx.inputs['Fac']); L.new(gr.outputs['BSDF'], mx.inputs[1]); L.new(src, mx.inputs[2])
    L.new(mx.outputs['Shader'], out.inputs['Surface'])


def _pic_vector(N, L):
    """Object coordinates (the panel's rest pose) mapped to the picture image's UV."""
    tc = N.new('ShaderNodeTexCoord')
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs['Vector'])
    bx0, bx1, bz0, bz1 = PX0 + PF, PX1 - PF, PZ0 + PF, PZ1 - PF
    mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY_ADD'; mu.inputs[1].default_value = 1.0 / (bx1 - bx0); mu.inputs[2].default_value = -bx0 / (bx1 - bx0)
    mv = N.new('ShaderNodeMath'); mv.operation = 'MULTIPLY_ADD'; mv.inputs[1].default_value = 1.0 / (bz1 - bz0); mv.inputs[2].default_value = -bz0 / (bz1 - bz0)
    L.new(sep.outputs['X'], mu.inputs[0]); L.new(sep.outputs['Z'], mv.inputs[0])
    cmb = N.new('ShaderNodeCombineXYZ'); L.new(mu.outputs[0], cmb.inputs['X']); L.new(mv.outputs[0], cmb.inputs['Y'])
    return cmb.outputs['Vector'], sep.outputs['X']


def _picture_shader(m, img, nfr, fps, sun=False):
    """The picture (and the sun disc): the print, unrolled by a wipe, faded by the x-ray. The sun disc also glows warm
    from outside at the start and the end, and from inside it is a fine see-through mesh (a dot screen)."""
    nt, N, L = _nodes(m); N.clear()
    o = N.new('ShaderNodeOutputMaterial')
    vec, xs = _pic_vector(N, L)
    it = N.new('ShaderNodeTexImage'); it.image = img; it.extension = 'EXTEND'
    L.new(vec, it.inputs['Vector'])
    pr = N.new('ShaderNodeBsdfPrincipled'); pr.inputs['Roughness'].default_value = 0.55
    L.new(it.outputs['Color'], pr.inputs['Base Color'])
    bare = N.new('ShaderNodeBsdfPrincipled'); bare.inputs['Base Color'].default_value = (0.78, 0.80, 0.82, 1); bare.inputs['Roughness'].default_value = 0.6
    wv = N.new('ShaderNodeValue'); _key_series(wv.outputs[0], wipe_x, nfr, fps)
    lt = N.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; L.new(xs, lt.inputs[0]); L.new(wv.outputs[0], lt.inputs[1])
    mw = N.new('ShaderNodeMixShader'); L.new(lt.outputs[0], mw.inputs['Fac']); L.new(bare.outputs['BSDF'], mw.inputs[1]); L.new(pr.outputs['BSDF'], mw.inputs[2])
    surf = mw.outputs['Shader']
    if sun:
        gv = N.new('ShaderNodeValue'); _key_series(gv.outputs[0], sun_glow, nfr, fps)
        em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (1.0, 0.82, 0.45, 1)
        gm = N.new('ShaderNodeMath'); gm.operation = 'MULTIPLY'; gm.inputs[1].default_value = 0.9; L.new(gv.outputs[0], gm.inputs[0])
        L.new(gm.outputs[0], em.inputs['Strength'])
        ad = N.new('ShaderNodeAddShader'); L.new(surf, ad.inputs[0]); L.new(em.outputs['Emission'], ad.inputs[1])
        outside = ad.outputs['Shader']
        # inside: a dot screen, mostly see-through
        tc = N.new('ShaderNodeTexCoord')
        sc_ = N.new('ShaderNodeMapping'); sc_.inputs['Scale'].default_value = (1 / 0.006, 1 / 0.006, 1 / 0.006)
        L.new(tc.outputs['Object'], sc_.inputs['Vector'])
        sep = N.new('ShaderNodeSeparateXYZ'); L.new(sc_.outputs['Vector'], sep.inputs['Vector'])
        fx = N.new('ShaderNodeMath'); fx.operation = 'FRACT'; L.new(sep.outputs['X'], fx.inputs[0])
        fz = N.new('ShaderNodeMath'); fz.operation = 'FRACT'; L.new(sep.outputs['Z'], fz.inputs[0])
        cmb = N.new('ShaderNodeCombineXYZ'); L.new(fx.outputs[0], cmb.inputs['X']); L.new(fz.outputs[0], cmb.inputs['Y'])
        cen = N.new('ShaderNodeVectorMath'); cen.operation = 'SUBTRACT'; cen.inputs[1].default_value = (0.5, 0.5, 0.0)
        L.new(cmb.outputs['Vector'], cen.inputs[0])
        ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L.new(cen.outputs['Vector'], ln.inputs[0])
        dot = N.new('ShaderNodeMath'); dot.operation = 'LESS_THAN'; dot.inputs[1].default_value = 0.30; L.new(ln.outputs['Value'], dot.inputs[0])
        dk = N.new('ShaderNodeBsdfDiffuse'); dk.inputs['Color'].default_value = (0.10, 0.11, 0.12, 1)
        trn = N.new('ShaderNodeBsdfTransparent')
        mk = N.new('ShaderNodeMath'); mk.operation = 'MULTIPLY_ADD'; mk.inputs[1].default_value = 0.50; mk.inputs[2].default_value = 0.08
        L.new(dot.outputs[0], mk.inputs[0])                  # 0.10 grey veil between the dots, 0.85 on a dot
        screen = N.new('ShaderNodeMixShader'); L.new(mk.outputs[0], screen.inputs['Fac']); L.new(trn.outputs['BSDF'], screen.inputs[1]); L.new(dk.outputs['BSDF'], screen.inputs[2])
        geo = N.new('ShaderNodeNewGeometry'); lp = N.new('ShaderNodeLightPath')
        side = N.new('ShaderNodeMixShader'); L.new(geo.outputs['Backfacing'], side.inputs['Fac']); L.new(outside, side.inputs[1]); L.new(screen.outputs['Shader'], side.inputs[2])
        # light (non-camera rays) passes through the mesh: mostly transparent
        lit = N.new('ShaderNodeMixShader'); lit.inputs['Fac'].default_value = 0.35
        L.new(N.new('ShaderNodeBsdfTransparent').outputs['BSDF'], lit.inputs[1]); L.new(surf, lit.inputs[2])
        cam = N.new('ShaderNodeMixShader'); L.new(lp.outputs['Is Camera Ray'], cam.inputs['Fac']); L.new(lit.outputs['Shader'], cam.inputs[1]); L.new(side.outputs['Shader'], cam.inputs[2])
        surf = cam.outputs['Shader']
    xv = N.new('ShaderNodeValue'); _key_series(xv.outputs[0], lambda t: 0.86 * xray_pic(t), nfr, fps)
    tr = N.new('ShaderNodeBsdfTransparent')
    mx = N.new('ShaderNodeMixShader'); L.new(xv.outputs[0], mx.inputs['Fac']); L.new(surf, mx.inputs[1]); L.new(tr.outputs['BSDF'], mx.inputs[2])
    L.new(mx.outputs['Shader'], o.inputs['Surface'])


def _fade_mat(m, alpha_fn, nfr, fps):
    nt, N, L, out, src = _surface(m)
    if src is None:
        return
    val = N.new('ShaderNodeValue'); _key_series(val.outputs[0], alpha_fn, nfr, fps)
    tr = N.new('ShaderNodeBsdfTransparent')
    mx = N.new('ShaderNodeMixShader')
    L.new(val.outputs[0], mx.inputs['Fac']); L.new(src, mx.inputs[1]); L.new(tr.outputs['BSDF'], mx.inputs[2])
    L.new(mx.outputs['Shader'], out.inputs['Surface'])


def _stove_glass(m, nfr, fps):
    """The stove window: dark glass until the fire catches, then soft flames (warm white to pale gold)."""
    nt, N, L = _nodes(m); N.clear()
    o = N.new('ShaderNodeOutputMaterial')
    tc = N.new('ShaderNodeTexCoord')
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (14.0, 14.0, 7.0)
    L.new(tc.outputs['Object'], mp.inputs['Vector'])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.0; nz.inputs['Detail'].default_value = 3.0
    L.new(mp.outputs['Vector'], nz.inputs['Vector'])
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs['Vector'])
    hz = N.new('ShaderNodeMapRange'); hz.inputs['From Min'].default_value = FZ + 0.30; hz.inputs['From Max'].default_value = FZ + 0.56
    hz.inputs['To Min'].default_value = 1.0; hz.inputs['To Max'].default_value = 0.0
    L.new(sep.outputs['Z'], hz.inputs['Value'])
    fl = N.new('ShaderNodeMath'); fl.operation = 'MULTIPLY'; L.new(nz.outputs['Fac'], fl.inputs[0]); L.new(hz.outputs['Result'], fl.inputs[1])
    ramp_ = N.new('ShaderNodeValToRGB')
    ramp_.color_ramp.elements[0].position = 0.15; ramp_.color_ramp.elements[0].color = (0.10, 0.07, 0.05, 1)
    ramp_.color_ramp.elements[1].position = 0.70; ramp_.color_ramp.elements[1].color = (1.0, 0.70, 0.36, 1)
    L.new(fl.outputs[0], ramp_.inputs['Fac'])
    em = N.new('ShaderNodeEmission'); L.new(ramp_.outputs['Color'], em.inputs['Color'])
    v = N.new('ShaderNodeValue'); _key_series(v.outputs[0], lambda t: 0.05 + 1.5 * fire(t), nfr, fps)
    L.new(v.outputs[0], em.inputs['Strength'])
    gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.1; gl.inputs['Color'].default_value = (0.5, 0.5, 0.52, 1)
    ad = N.new('ShaderNodeAddShader'); L.new(em.outputs['Emission'], ad.inputs[0]); L.new(gl.outputs['BSDF'], ad.inputs[1])
    L.new(ad.outputs['Shader'], o.inputs['Surface'])


def world_hook(bpy, sc, world):
    """Blender only: HDRI sky, glass, the picture (wipe, x-ray, the mesh sun), soft cards, per-frame exposure."""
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
        mp.inputs['Rotation'].default_value = (0.0, 0.0, math.radians(float(os.environ.get('BB_HDRI_ROT', '0'))))
        nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
        nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
        lp = nt.nodes.new('ShaderNodeLightPath')
        sky = nt.nodes.new('ShaderNodeMix'); sky.data_type = 'RGBA'; sky.blend_type = 'MULTIPLY'
        sky.inputs['Factor'].default_value = 1.0; sky.inputs[7].default_value = (0.80, 0.86, 0.97, 1.0)
        nt.links.new(env.outputs['Color'], sky.inputs[6])
        cam = nt.nodes.new('ShaderNodeMix'); cam.data_type = 'RGBA'
        nt.links.new(lp.outputs['Is Camera Ray'], cam.inputs['Factor'])
        nt.links.new(env.outputs['Color'], cam.inputs[6]); nt.links.new(sky.outputs[2], cam.inputs[7])
        pale = nt.nodes.new('ShaderNodeMix'); pale.data_type = 'RGBA'; pale.inputs['Factor'].default_value = 0.0
        pale.inputs[7].default_value = (1.35, 1.42, 1.50, 1.0); nt.links.new(cam.outputs[2], pale.inputs[6])
        nt.links.new(pale.outputs[2], bg.inputs['Color'])
        bg.inputs['Strength'].default_value = float(os.environ.get('BB_HDRI', '1.2'))
        print(f'world_hook: {HDRI}', flush=True)
    for nm in ('glass', 'car_glass'):
        m = bpy.data.materials.get(nm)
        if m is not None and nm == 'glass':
            _glass_shader(m)
    for nm in ('grass', 'base', 'field2', 'hill'):
        m = bpy.data.materials.get(nm)
        if m is not None:
            _no_bounce(m)
    pic = os.path.join(WORK, 'picture.png')
    if os.path.exists(pic):
        im = bpy.data.images.load(pic, check_existing=True)
        for nm, sun in (('pic', False), ('sunpic', True)):
            m = bpy.data.materials.get(nm)
            if m is not None:
                _picture_shader(m, im, nfr, fps, sun)
    m = bpy.data.materials.get('panel_back')
    if m is not None:
        _fade_mat(m, lambda t: 0.90 * xray_pic(t), nfr, fps)
    m = bpy.data.materials.get('stove_glass')
    if m is not None:
        _stove_glass(m, nfr, fps)
    m = bpy.data.materials.get('puff')
    if m is not None:
        _card_shader(m, (0.97, 0.98, 1.0), 0.40, 0.62, noise=5.0)
    m = bpy.data.materials.get('cold')
    if m is not None:
        _dot_shader(m, (0.72, 0.92, 1.0), 2.2)
    m = bpy.data.materials.get('warm')
    if m is not None:
        _dot_shader(m, (1.0, 0.82, 0.45), 3.0)
    base = BLENDER['exposure']
    tb = sc.cycles
    for f in range(nfr):
        t = f / fps
        sc.view_settings.exposure = base + exposure_extra(t)
        sc.view_settings.keyframe_insert(data_path='exposure', frame=f + 1)
        try:
            tb.transparent_max_bounces = 16 if (xray_pic(t) > 0.01 or shot_of(t) in (17, 18, 19)) else 6
            tb.keyframe_insert(data_path='transparent_max_bounces', frame=f + 1)
        except Exception:
            pass


SHOT_EXPO = {10: -0.30, 27: -0.15, 9: 0.15}                                    # shot index -> extra exposure (tuned on look tests)
INSIDE_EXPO = -0.40                               # interior shots


def exposure_extra(t):
    i = station(t) if REST else shot_of(t)
    e = SHOT_EXPO.get(i, 0.0)
    if i in INSIDE_SHOTS:
        e += INSIDE_EXPO
    return e


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(out, exist_ok=True)
    build()
    rk.write_scene(os.path.join(out, 'scene.bin'))
    timeline().export(DUR, camera, lights, out, subframes=int(os.environ.get('ROOM_SUB', '1')))
    json.dump(music_cfg(), open(os.path.join(out, 'music.json'), 'w'))
