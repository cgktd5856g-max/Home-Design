"""What's Hidden Above First Class? (V9): a narrated explainer, about 43 s, realism kit, an aircraft cutaway.

A floating cut block of a generic white wide-body fuselage (no airline, logo, livery, sign or number anywhere):
first class below (8 suites in light wood and white, dusty-blue cushions), and above the cabin ceiling, in the
curved crown under the roof, a hidden crew rest: 6 bunks, lockers, drawers, hooks. A crew door that looks like a
closet opens onto a steep stair that climbs up to it.

Units: metres. x = east, y = north (the nose), z = up; cabin floor z = 0. The fuselage axis is the line x = 0,
z = ZC. The block runs y = 0 (the open section face, toward the camera) to y = LEN (a closed bulkhead).

    ROOM_REST=1 ...   the finished cabin; the camera steps through the stations (start poses; ROOM_END=1 end poses)
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'pipeline'))
import roomkit as rk
from roomkit import (srgb, mat, add, box, lathe, tube, ellipsoid, rbox, T, S, R, about, xform, rect_light, spot_rect,
                     sphere_light)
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
KIT = os.environ.get('NOKIT') != '1'
BLENDER_RUN = 'bpy' in sys.modules

FPS = 25
DUR = 43.0 if not REST else 30.0
BPM = 120.0
CAPTIONS = []                                    # no on-screen text
I4 = np.eye(4)

# ------------------------------------------------------------------------------------------- the fuselage
R_IN, R_SK = 3.0, 3.12                           # inner lining, outer skin
ZC = 1.25                                        # axis height above the cabin floor
LEN = 9.6
FL_B = -0.22                                     # cabin floor slab bottom
HOLD = -1.35                                     # cargo hold floor
CEIL, CROWN = 2.35, 2.50                         # cabin ceiling underside, crown floor top
PART_Y = 6.60                                    # the galley partition (the crew door is in it)
DOOR = (0.15, 0.95, 2.0)                         # crew door x0, x1, height (hinged at x1, swings out toward -y)
CLOS = (-0.95, -0.15)                            # the twin closet door (a real closet)
KEY = (0.035, PART_Y - 0.012, 1.18)              # keypad centre
STAIR_Y0, STAIR_Y1, N_RISE = 6.82, 8.62, 10      # stair: first riser at y0, top at y1 (z = CROWN)
STX = (0.18, 0.88)                               # stair width (x)
HATCH = (0.13, 0.93, 6.70, 8.66)                 # the crown floor opening x0, x1, y0, y1
BUNK_X = (0.95, 2.05)                            # |x| range of the bunks (both sides)
BUNK_Y = [(0.12, 2.17), (2.27, 4.32), (4.42, 6.47)]
PLAT = 2.84                                      # bunk platform top (drawers under it)
MATT = 0.13                                      # mattress thickness
LOCK_Y = (6.62, 9.48)
SUITE_ROWS = [(0.55, 2.65), (3.15, 5.25)]       # y0, y1 per row
SUITE_X = [(-2.48, -1.40), (-0.82, -0.04), (0.04, 0.82), (1.40, 2.48)]
HDRI = 'kloofendal_48d_partly_cloudy_puresky'
PLANE_AT = np.array([0.0, 700.0, 40.0])          # the exterior aircraft (line 2), far from the cut block
PLANE_V = 34.0                                   # its speed along +y during line 2 (m/s)


def zc_of(x, r=R_IN):
    """Height of the lining (or skin) above the axis at x (upper half)."""
    return ZC + math.sqrt(max(0.0, r * r - x * x))


def half_w(z, r=R_IN):
    return math.sqrt(max(0.0, r * r - (z - ZC) ** 2))


def ang_z(z, r=R_IN):
    return math.degrees(math.asin(max(-1.0, min(1.0, (z - ZC) / r))))


# ------------------------------------------------------------------------------------------- mesh helpers
def gtri(V, Nn=None):
    V = np.asarray(V, float)
    if Nn is None:
        du = np.gradient(V, axis=0); dv = np.gradient(V, axis=1)
        Nn = np.cross(du, dv)
        Nn /= (np.linalg.norm(Nn, axis=2, keepdims=True) + 1e-12)
    a, b, c, d = V[:-1, :-1], V[1:, :-1], V[1:, 1:], V[:-1, 1:]
    na, nb, nc, nd = Nn[:-1, :-1], Nn[1:, :-1], Nn[1:, 1:], Nn[:-1, 1:]
    P = np.concatenate([np.stack([a, b, c], 2).reshape(-1, 3, 3), np.stack([a, c, d], 2).reshape(-1, 3, 3)])
    N = np.concatenate([np.stack([na, nb, nc], 2).reshape(-1, 3, 3), np.stack([na, nc, nd], 2).reshape(-1, 3, 3)])
    return P, N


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


def cat(parts):
    return np.concatenate([p[0] for p in parts]), np.concatenate([p[1] for p in parts])


def cyl(r, a0, a1, y0, y1, inward=True, na=None, ny=2, cx=0.0, cz=ZC):
    """A cylinder patch around the y axis line (cx, cz), angles a in degrees from +x toward +z."""
    na = na or max(3, int(abs(a1 - a0) / 3.0) + 1)
    A = np.radians(np.linspace(a0, a1, na))
    Y = np.linspace(y0, y1, ny)
    V = np.zeros((na, ny, 3)); Nn = np.zeros((na, ny, 3))
    for i, a in enumerate(A):
        n = np.array([math.cos(a), 0.0, math.sin(a)])
        for j, y in enumerate(Y):
            V[i, j] = (cx + r * n[0], y, cz + r * n[2])
            Nn[i, j] = -n if inward else n
    P, N = gtri(V, Nn)
    fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    flip = np.einsum('ij,ij->i', fn, N.sum(1)) < 0
    P = P.copy(); P[flip] = P[flip][:, [0, 2, 1]]; N = N.copy(); N[flip] = N[flip][:, [0, 2, 1]]
    return P, N


def ring(y, r0, r1, a0, a1, normal, na=None, cz=ZC):
    """An annulus sector in the plane y."""
    na = na or max(3, int(abs(a1 - a0) / 3.0) + 1)
    A = np.radians(np.linspace(a0, a1, na))
    V = np.zeros((na, 2, 3))
    for i, a in enumerate(A):
        V[i, 0] = (r0 * math.cos(a), y, cz + r0 * math.sin(a))
        V[i, 1] = (r1 * math.cos(a), y, cz + r1 * math.sin(a))
    return oriented(gtri(V), normal)


def seg_face(y, r, zcut, normal, below=True, n=60):
    """The circle segment of radius r below (or above) the chord z = zcut, in the plane y."""
    a = math.degrees(math.asin(max(-1, min(1, (zcut - ZC) / r))))
    if below:
        A = np.radians(np.linspace(180 - a, 360 + a, n))
    else:
        A = np.radians(np.linspace(a, 180 - a, n))
    pts = [(r * math.cos(t), y, ZC + r * math.sin(t)) for t in A]
    c = np.mean(pts, axis=0)
    tris = [[c, pts[i], pts[i + 1]] for i in range(len(pts) - 1)] + [[c, pts[-1], pts[0]]]
    return oriented((np.array(tris, float), None), normal)


def prism(inst, poly, y0, y1, m_faces, m_caps=None, cap0=True, cap1=True):
    """A convex polygon in the xz plane (counter-clockwise seen from -y) extruded from y0 to y1.
    m_faces: one material or a list (one per polygon edge); m_caps: the end faces (default: the first face's)."""
    poly = [np.array(p, float) for p in poly]
    n = len(poly)
    mf = m_faces if isinstance(m_faces, (list, tuple)) else [m_faces] * n
    cen = np.mean(poly, axis=0)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        e = b - a
        nrm = np.array([e[1], 0.0, -e[0]])               # outward for a CCW (x, z) polygon seen from -y
        mid = (a + b) / 2
        if np.dot(nrm, [mid[0] - cen[0], 0, mid[1] - cen[1]]) < 0:
            nrm = -nrm
        add(inst, quad((a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1]), nrm), mf[i])
    mc = m_caps or mf[0]
    for y, nn, on in ((y0, (0, -1, 0), cap0), (y1, (0, 1, 0), cap1)):
        if not on:
            continue
        tris = [[(cen[0], y, cen[1]), (poly[i][0], y, poly[i][1]), (poly[(i + 1) % n][0], y, poly[(i + 1) % n][1])] for i in range(n)]
        add(inst, oriented((np.array(tris, float), None), nn), mc)


def panel_x(inst, x, y0, y1, z0, z1, n, m):
    add(inst, quad((x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1), n), m)


def panel_y(inst, y, x0, x1, z0, z1, n, m):
    add(inst, quad((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1), n), m)


def cloth(inst, x0, x1, y0, y1, z_top, z_hem, r, m, seed, sides=('w', 'e', 's'), puff=0.012, mound=None):
    """Draped fabric: a gently wrinkled top plus rounded edges falling into softly folded skirts.
    mound(x, y) -> extra height (a body under the blanket)."""
    rp = np.random.default_rng(seed).uniform(0, 6.283, 5)
    xc, hw = (x0 + x1) / 2, (x1 - x0) / 2

    def wob(x, y):
        h = (0.008 * math.sin(x * 9 + rp[0]) * math.sin(y * 5 + rp[1]) + 0.004 * math.sin(x * 17 + y * 11 + rp[2])
             + puff * max(0.0, 1 - ((x - xc) / hw) ** 2))
        if mound is not None:
            h += mound(x, y)
        return h
    nx, ny = 30, 34
    V = np.zeros((nx, ny, 3))
    for i, x in enumerate(np.linspace(x0, x1, nx)):
        for j, y in enumerate(np.linspace(y0, y1, ny)):
            V[i, j] = (x, y, z_top + wob(x, y))
    add(inst, gtri(V), m)

    def skirt(along, fixed, sign, lo, hi):
        nu, nv = 28, 9
        V = np.zeros((nu, nv, 3))
        for i, u in enumerate(np.linspace(lo, hi, nu)):
            fold = 0.010 * math.sin(u * 14 + rp[3]) + 0.005 * math.sin(u * 31 + rp[4])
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
        add(inst, gtri(V), m)
    if 'w' in sides:
        skirt('y', x0, -1, y0 - (r * 0.85 if 's' in sides else 0.0), y1)
    if 'e' in sides:
        skirt('y', x1, +1, y0 - (r * 0.85 if 's' in sides else 0.0), y1)
    if 's' in sides:
        skirt('x', y0, -1, x0 - r * 0.85, x1 + r * 0.85)


def pillow(inst, c, size, tilt, m, yaw=0.0):
    """Puffy pillow, thick in the middle and pinched along the seam. size = (width x, thickness y, height z)."""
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
        P, N = gtri(V)
        add(inst, xform((P, N), T(*c) @ R('z', math.radians(yaw)) @ R('x', tilt)), m)


# ------------------------------------------------------------------------------------------- materials
DUSTY = (112, 140, 168)
SAGE, BLUE, CORAL, BUTTER = (134, 170, 128), (112, 148, 190), (230, 134, 110), (240, 204, 112)
BLANKETS = [SAGE, (232, 212, 160), BLUE, (232, 212, 160), (214, 150, 132), (150, 176, 146)]
PILLOWS = [(232, 212, 160), (128, 156, 188), (214, 150, 130), (128, 156, 188), (150, 176, 146), (232, 212, 160)]    # W1 W2 W3 E1 E2 E3
FADE_W_LO = ['skin_wl', 'lin_wl', 'win_wl', 'winf_wl', 'hold_wl']
FADE_W_HI = ['skin_wh', 'lin_wh']


def materials():
    mat('skin', col=srgb(246, 247, 248), rough=0.22, f0=0.06, glossy=True)
    for m in ('skin_wl', 'skin_wh'):
        mat(m, col=srgb(246, 247, 248), rough=0.32, f0=0.05, glossy=True)
    mat('belly', col=srgb(232, 234, 236), rough=0.35, f0=0.05, glossy=True)
    mat('sec_ins', col=srgb(214, 220, 226), rough=0.85)                   # insulation in section
    mat('sec_rib', col=srgb(190, 196, 202), rough=0.5, f0=0.08, glossy=True)
    mat('sec_slab', col=srgb(222, 224, 226), rough=0.8)
    mat('cap', col=srgb(226, 230, 234), rough=0.85)                       # the hook: crown section, capped
    mat('lining', col=srgb(244, 245, 246), rough=0.55)
    for m in ('lin_wl', 'lin_wh'):
        mat(m, col=srgb(244, 245, 246), rough=0.55)
    mat('hold_wl', col=srgb(236, 238, 240), rough=0.7)
    mat('hold', col=srgb(236, 238, 240), rough=0.7)
    mat('ceil', col=srgb(246, 246, 246), rough=0.6)
    mat('cove', col=srgb(250, 250, 250), rough=0.5, emis=(2.0, 1.96, 1.90))
    mat('carpet', col=srgb(168, 182, 198), rough=0.95)
    mat('carpet_c', col=srgb(214, 216, 218), rough=0.95)
    mat('white_p', col=srgb(244, 244, 243), rough=0.45, f0=0.04, glossy=True)   # white panels / cabinet fronts
    mat('oak', col=srgb(214, 184, 146), rough=0.5)
    mat('oak_tread', col=srgb(218, 188, 150), rough=0.5)
    mat('marble', col=srgb(238, 238, 236), rough=0.25, f0=0.05, glossy=True)
    mat('cush', col=srgb(*DUSTY), rough=0.85)                               # seat cushions (the accent)
    mat('cush_lt', col=srgb(214, 220, 226), rough=0.85)
    mat('metal', col=srgb(196, 198, 202), rough=0.3, f0=0.3, glossy=True)
    mat('grey_d', col=srgb(118, 124, 132), rough=0.5)
    mat('win', col=srgb(70, 92, 116), rough=0.08, f0=0.06, glossy=True)    # windows seen from outside
    mat('win_wl', col=srgb(70, 92, 116), rough=0.08, f0=0.06, glossy=True)
    mat('winf', col=srgb(250, 250, 250), rough=0.4, emis=(1.6, 1.8, 2.1))  # windows seen from inside: daylight
    mat('winf_wl', col=srgb(250, 250, 250), rough=0.4, emis=(1.6, 1.8, 2.1))
    mat('frame_w', col=srgb(240, 240, 240), rough=0.4)
    for i in range(8):                                                     # suite screens: soft abstract gradients
        mat(f'scr{i}', col=srgb(200, 220, 240), rough=0.3, emis=(0.9, 1.2, 1.6))
    mat('key', col=srgb(206, 210, 214), rough=0.4, f0=0.05, glossy=True)
    mat('keyb', col=srgb(236, 238, 240), rough=0.3, emis=(0.0, 0.0, 0.0))
    mat('mattress', col=srgb(246, 246, 244), rough=0.9)
    mat('sheet', col=srgb(248, 248, 246), rough=0.9)
    for i, c in enumerate(BLANKETS):
        mat(f'blanket{i}', col=srgb(*c), rough=0.95)
        mat(f'pil{i}', col=srgb(*PILLOWS[i]), rough=0.9)
    mat('pillow', col=srgb(248, 248, 246), rough=0.9)
    mat('curtain', col=srgb(138, 162, 190), rough=0.9)                    # dusty blue
    for i in range(6):
        mat(f'bglow{i}', col=srgb(250, 250, 250), rough=0.5, emis=(0.0, 0.0, 0.0))
    mat('rlight', col=srgb(250, 250, 248), rough=0.4, emis=(0.0, 0.0, 0.0))
    mat('vent', col=srgb(*DUSTY), rough=0.35, f0=0.05, glossy=True)
    mat('net', col=srgb(150, 160, 172), rough=0.9)
    mat('strap', col=srgb(*DUSTY), rough=0.7)
    mat('buckle', col=srgb(200, 204, 208), rough=0.25, f0=0.3, glossy=True)
    mat('breeze', col=srgb(190, 216, 242), rough=0.9, emis=(0.55, 0.75, 1.05))
    mat('bottle', col=srgb(214, 232, 240), rough=0.1, f0=0.05, glossy=True)
    mat('mask', col=srgb(*DUSTY), rough=0.8)
    mat('slipper', col=srgb(244, 242, 238), rough=0.9)
    mat('slipper_s', col=srgb(150, 156, 164), rough=0.8)
    mat('jacket', col=srgb(112, 140, 168), rough=0.85)
    mat('jacket2', col=srgb(196, 200, 204), rough=0.85)
    mat('jacket3', col=srgb(150, 176, 146), rough=0.85)
    mat('bagc', col=srgb(196, 132, 112), rough=0.6)
    mat('bags', col=srgb(146, 166, 138), rough=0.6)
    mat('bagb', col=srgb(118, 144, 174), rough=0.6)
    mat('bagy', col=srgb(214, 196, 158), rough=0.6)
    mat('bagg', col=srgb(140, 150, 162), rough=0.6)
    mat('zip', col=srgb(70, 74, 80), rough=0.5)
    mat('suitcase', col=srgb(168, 176, 186), rough=0.4, f0=0.04, glossy=True)
    mat('stairlit', col=srgb(250, 250, 250), rough=0.5, emis=(1.4, 1.45, 1.5))
    # the exterior
    mat('cloud', col=srgb(250, 251, 252), rough=1.0)
    mat('cloudfl', col=srgb(246, 248, 250), rough=1.0)
    mat('eng', col=srgb(232, 234, 236), rough=0.3, f0=0.06, glossy=True)
    mat('eng_d', col=srgb(70, 74, 80), rough=0.4)
    mat('wing', col=srgb(230, 233, 236), rough=0.35, f0=0.05, glossy=True)
    mat('cockpit', col=srgb(54, 64, 78), rough=0.08, f0=0.08, glossy=True)
    mat('pwin', col=srgb(64, 78, 96), rough=0.1, f0=0.06, glossy=True)
    mat('sky', col=(0, 0, 0), emis=(0.78, 0.86, 0.98))


def kit_looks():
    if ph is None or not KIT:
        return
    for m in ('lining', 'lin_wl', 'lin_wh', 'ceil', 'hold', 'hold_wl'):
        ph.texture(m, 'white_plaster_02', tile=2.0, tint=srgb(244, 245, 246), tint_amount=0.96, detail=0.12)
    ph.texture('white_p', 'white_plaster_02', tile=2.0, tint=srgb(244, 244, 243), tint_amount=0.97, detail=0.08, rough=0.42)
    ph.texture('carpet', 'rough_linen', tile=0.45, tint=srgb(168, 182, 198), tint_amount=0.9, detail=0.5, rough=0.95)
    ph.texture('carpet_c', 'rough_linen', tile=0.45, tint=srgb(212, 214, 218), tint_amount=0.9, detail=0.5, rough=0.95)
    ph.texture('oak', 'oak_veneer_01', tile=0.9, tint=srgb(214, 184, 146), tint_amount=0.55, grain=1)
    ph.texture('oak_tread', 'oak_veneer_01', tile=0.9, tint=srgb(218, 188, 150), tint_amount=0.55, grain=0)
    ph.texture('marble', 'marble_01', tile=1.2, tint=srgb(240, 240, 238), tint_amount=0.6, detail=0.7, rough=0.22)
    ph.texture('cush', 'rough_linen', tile=0.3, tint=srgb(*DUSTY), tint_amount=0.9, detail=0.5)
    ph.texture('cush_lt', 'rough_linen', tile=0.3, tint=srgb(214, 220, 226), tint_amount=0.9, detail=0.5)
    ph.texture('curtain', 'rough_linen', tile=0.3, tint=srgb(138, 162, 190), tint_amount=0.9, detail=0.5)
    ph.texture('mattress', 'cotton_jersey', tile=0.2, tint=srgb(246, 246, 244), tint_amount=0.95, detail=0.5)
    ph.texture('sheet', 'cotton_jersey', tile=0.2, tint=srgb(248, 248, 246), tint_amount=0.95, detail=0.5)
    ph.texture('pillow', 'cotton_jersey', tile=0.2, tint=srgb(248, 248, 246), tint_amount=0.95, detail=0.5)
    for i, c in enumerate(BLANKETS):
        ph.texture(f'blanket{i}', 'knitted_fleece', tile=0.22, tint=srgb(*c), tint_amount=0.9, detail=0.6)
        ph.texture(f'pil{i}', 'cotton_jersey', tile=0.2, tint=srgb(*PILLOWS[i]), tint_amount=0.95, detail=0.5)
    ph.texture('jacket', 'denim_fabric', tile=0.2, tint=srgb(112, 140, 168), tint_amount=0.9, detail=0.5)
    ph.texture('jacket2', 'rough_linen', tile=0.2, tint=srgb(196, 200, 204), tint_amount=0.9, detail=0.5)
    ph.texture('jacket3', 'knitted_fleece', tile=0.2, tint=srgb(150, 176, 146), tint_amount=0.9, detail=0.5)
    ph.texture('slipper', 'knitted_fleece', tile=0.15, tint=srgb(244, 242, 238), tint_amount=0.9, detail=0.5)
    for m, c in (('bagc', (196, 132, 112)), ('bags', (146, 166, 138)), ('bagb', (118, 144, 174)), ('bagy', (214, 196, 158)), ('bagg', (140, 150, 162))):
        ph.texture(m, 'rough_linen', tile=0.2, tint=srgb(*c), tint_amount=0.9, detail=0.5)
    ph.shade('cush', sheen=0.3); ph.shade('curtain', sheen=0.3)


# ------------------------------------------------------------------------------------------- the shell
def build_shell():
    a_cab0, a_cab1 = ang_z(0.0), ang_z(CEIL)          # cabin lining (east side angles)
    a_cr = ang_z(CROWN)
    a_h0, a_h1 = ang_z(HOLD), ang_z(FL_B)
    a_split = ang_z(0.5 * (CEIL + CROWN), R_SK)
    # outer skin: east half, west lower (cabin + hold), west upper (crown)
    add('skin', cyl(R_SK, -90, 90, 0.0, LEN, inward=False, na=91), 'skin')
    add('skin', cyl(R_SK, 180 - a_split, 270, 0.0, LEN, inward=False, na=60), 'skin_wl')
    add('skin', cyl(R_SK, 90, 180 - a_split, 0.0, LEN, inward=False, na=36), 'skin_wh')
    # lining: cabin, crown, hold (east and west)
    add('lining', cyl(R_IN, a_cab0, a_cab1, 0.0, LEN, na=16), 'lining')
    add('lining', cyl(R_IN, a_cr, 90, 0.0, LEN, na=40), 'lining')
    add('lining', cyl(R_IN, 180 - a_cab1, 180 - a_cab0, 0.0, LEN, na=16), 'lin_wl')
    add('lining', cyl(R_IN, 90, 180 - a_cr, 0.0, LEN, na=40), 'lin_wh')
    add('lining', cyl(R_IN, a_h0, a_h1, 0.0, LEN, na=8), 'hold')
    add('lining', cyl(R_IN, 180 - a_h1, 180 - a_h0, 0.0, LEN, na=8), 'hold_wl')
    # the section faces (y = 0 and y = LEN): insulation ring, rib, skin edge; slab ends; the belly segment
    for y, nn in ((0.0, (0, -1, 0)), (LEN, (0, 1, 0))):
        add('sec', ring(y, R_IN, R_SK - 0.03, 0, 360, nn, na=121), 'sec_ins')
        add('sec', ring(y + (-0.002 if y == 0 else 0.002), 3.02, 3.05, 0, 360, nn, na=121), 'sec_rib')
        add('sec', ring(y, R_SK - 0.03, R_SK, 0, 360, nn, na=121), 'skin')
        add('sec', seg_face(y, R_IN, HOLD - 0.02, nn, below=True), 'sec_slab')
    # floor slab, crown slab (section faces at both ends); the hold floor
    w0, w1 = half_w(FL_B), half_w(0.0)
    prism('floor', [(-w0, FL_B), (w0, FL_B), (w1, 0.0), (-w1, 0.0)], 0.0, LEN, ['hold', 'sec_slab', 'carpet', 'sec_slab'], m_caps='sec_slab')
    c0, c1 = half_w(CEIL), half_w(CROWN)
    hx0, hx1, hy0, hy1 = HATCH
    full = [(-c0, CEIL), (c0, CEIL), (c1, CROWN), (-c1, CROWN)]
    fm = ['ceil', 'sec_slab', 'carpet_c', 'sec_slab']
    prism('cslab', full, 0.0, hy0, fm, m_caps='sec_slab', cap1=True)
    prism('cslab', full, hy1, LEN, fm, m_caps='sec_slab', cap0=True)
    prism('cslab', [(-c0, CEIL), (hx0, CEIL), (hx0, CROWN), (-c1, CROWN)], hy0, hy1, ['ceil', 'white_p', 'carpet_c', 'sec_slab'], m_caps='white_p', cap0=False, cap1=False)
    prism('cslab', [(hx1, CEIL), (c0, CEIL), (c1, CROWN), (hx1, CROWN)], hy0, hy1, ['ceil', 'sec_slab', 'carpet_c', 'white_p'], m_caps='white_p', cap0=False, cap1=False)
    hw = half_w(HOLD)
    add('floor', quad((-hw, 0.0, HOLD), (hw, 0.0, HOLD), (hw, LEN, HOLD), (-hw, LEN, HOLD), (0, 0, 1)), 'hold')
    # cabin ceiling coves (light strips) and a recessed centre panel line
    for sx in (-1, 1):
        x0 = sx * 2.05
        add('cove', box(min(x0, x0 + sx * 0.22), 0.05, CEIL - 0.012, max(x0, x0 + sx * 0.22), PART_Y - 0.05, CEIL - 0.002), 'cove')
    # windows (both sides): outside dark glossy ovals on the skin, inside daylight ovals in the lining
    for sx in (-1, 1):
        for k in range(16):
            y = 0.42 + k * 0.56
            if y > LEN - 0.3:
                break
            zw = 1.18
            xo = sx * (half_w(zw, R_SK) + 0.004)
            xi = sx * (half_w(zw, R_IN) - 0.004)
            mo = 'win' if sx > 0 else 'win_wl'
            mi = 'winf' if sx > 0 else 'winf_wl'
            add('skin', xform(ellipsoid((0, 0, 0), (0.004, 0.13, 0.19), 12), T(xo, y, zw)), mo)
            if y < PART_Y - 0.2:
                add('lining', xform(ellipsoid((0, 0, 0), (0.006, 0.125, 0.18), 12), T(xi, y, zw)), mi)
    # the bulkhead at y = LEN (both levels) and the partition at PART_Y
    A = np.radians(np.linspace(0, 360, 121))
    pts = [(R_IN * math.cos(a), LEN - 0.01, ZC + R_IN * math.sin(a)) for a in A]
    cc = (0.0, LEN - 0.01, ZC)
    add('bulk', oriented((np.array([[cc, pts[i], pts[i + 1]] for i in range(120)], float), None), (0, -1, 0)), 'white_p')


def build_cap():
    """The hook's cap over the crown region of the section face (it wipes away at once)."""
    add('cap', seg_face(-0.006, R_IN + 0.005, CEIL - 0.01, (0, -1, 0), below=False, n=70), 'cap')


# ------------------------------------------------------------------------------------------- first class
SUITES = []                                       # (name, x0, x1, y0, y1, side) side: -1 window W, 0 centre, 1 window E


def build_suites():
    k = 0
    for (y0, y1) in SUITE_ROWS:
        for j, (x0, x1) in enumerate(SUITE_X):
            nm = f'su{k}'
            side = -1 if j == 0 else (1 if j == 3 else 0)
            SUITES.append((nm, x0, x1, y0, y1, side, k))
            suite(nm, x0, x1, y0, y1, side, k, j)
            k += 1


def suite(nm, x0, x1, y0, y1, side, k, j):
    # shell: an aisle-side wall (low, with an opening for the seat), a front console wall with the screen
    aisle_x = x1 if j in (0, 2) else x0          # which edge faces an aisle
    inner_x = x0 if j in (0, 2) else x1
    hwall = 1.08
    t = 0.05
    # aisle wall: oak outside with a white cap, from the front wall back to the seat
    xa0, xa1 = (aisle_x - t, aisle_x) if aisle_x == x1 else (aisle_x, aisle_x + t)
    add(nm, box(xa0, y0 + 0.95, 0.0, xa1, y1, hwall), 'oak')
    add(nm, box(xa0 - 0.008, y0 + 0.95, hwall, xa1 + 0.008, y1, hwall + 0.025), 'white_p')
    # the seat back shell (behind the seat, full width), white with an oak band
    add(nm, rbox(((x0 + x1) / 2, y0 + 0.07, 0.62), (x1 - x0, 0.12, 1.22), 0.03), 'white_p')
    # the seat: cushion, back, headrest (dusty blue)
    sx0, sx1 = (x0 + 0.06, x0 + 0.66) if j in (0, 2) else (x1 - 0.66, x1 - 0.06)
    if j == 1:
        sx0, sx1 = x1 - 0.66, x1 - 0.06
    if j == 2:
        sx0, sx1 = x0 + 0.06, x0 + 0.66
    if side == -1:
        sx0, sx1 = x1 - 0.66, x1 - 0.06
    if side == 1:
        sx0, sx1 = x0 + 0.06, x0 + 0.66
    scx = (sx0 + sx1) / 2
    SEAT_X[nm] = scx
    add(nm, rbox((scx, y0 + 0.50, 0.24), (0.60, 0.62, 0.46), 0.04), 'white_p')               # seat base
    add(nm, rbox((scx, y0 + 0.52, 0.50), (0.56, 0.58, 0.12), 0.05), 'cush')                  # seat cushion
    add(nm, xform(rbox((0, 0, 0), (0.56, 0.12, 0.62), 0.05), T(scx, y0 + 0.21, 0.86) @ R('x', 0.16)), 'cush')   # back
    add(nm, rbox((scx, y0 + 0.17, 1.24), (0.30, 0.09, 0.16), 0.04), 'cush')                  # headrest
    for sg in (-1, 1):                                                                       # armrests
        add(nm, rbox((scx + sg * 0.32, y0 + 0.50, 0.62), (0.06, 0.50, 0.05), 0.02), 'white_p')
    # the side console with a marble top (the window side for window suites, the inner side for centre)
    cx0, cx1 = (sx1 + 0.02, x1 - 0.02) if (scx < (x0 + x1) / 2) else (x0 + 0.02, sx0 - 0.02)
    if cx1 - cx0 > 0.12:
        add(nm, box(cx0, y0 + 0.16, 0.0, cx1, y0 + 1.30, 0.66), 'oak')
        add(nm, box(cx0 - 0.01, y0 + 0.15, 0.66, cx1 + 0.01, y0 + 1.31, 0.69), 'marble')
        CONSOLE[nm] = ((cx0 + cx1) / 2, y0 + 0.75, 0.69)
    # ottoman and front wall with the screen
    add(nm, rbox((scx, y1 - 0.48, 0.20), (0.50, 0.42, 0.40), 0.04), 'white_p')
    add(nm, rbox((scx, y1 - 0.48, 0.43), (0.46, 0.38, 0.07), 0.03), 'cush')
    add(nm, box(x0 + 0.01, y1 - 0.16, 0.0, x1 - 0.01, y1 - 0.06, 1.18), 'white_p')
    add(nm, box(x0 + 0.01, y1 - 0.17, 0.62, x1 - 0.01, y1 - 0.16, 0.66), 'oak')
    add(nm, box(scx - 0.30, y1 - 0.172, 0.74, scx + 0.30, y1 - 0.166, 1.10), f'scr{k}')
    add(nm, box(scx - 0.32, y1 - 0.168, 0.72, scx + 0.32, y1 - 0.161, 1.12), 'grey_d')


SEAT_X, CONSOLE = {}, {}


# ------------------------------------------------------------------------------------------- partition, door, closet, keypad
def build_partition():
    y = PART_Y
    t = 0.05
    zs_ = np.linspace(CEIL - 0.002, 0.0, 9)
    west = [(CLOS[0], 0.0), (CLOS[0], CEIL - 0.002)] + [(-half_w(z) + 0.01, z) for z in zs_]
    east = [(DOOR[1], CEIL - 0.002), (DOOR[1], 0.0)] + [(half_w(z) - 0.01, z) for z in zs_[::-1]]
    prism('part', west[::-1], y, y + t, 'oak')
    prism('part', east, y, y + t, 'oak')
    add('part', box(CLOS[1], y, 0.0, DOOR[0], y + t, CEIL - 0.002), 'oak')
    segs = [(-half_w(0.05) + 0.01, CLOS[0]), (CLOS[1], DOOR[0]), (DOOR[1], half_w(0.05) - 0.01)]
    for (a, b) in ((CLOS[0], CLOS[1]), (DOOR[0], DOOR[1])):
        add('part', box(a, y, DOOR[2], b, y + t, CEIL - 0.002), 'oak')
    # oak base band along the partition (ties it to the suites)
    for (a, b) in segs:
        add('part', box(a, y - 0.012, 0.0, b, y, 0.10), 'oak')
    # the crew door (hinged at x1) and the closet door (hinged at x0, opens out); identical plain white faces
    add('door', box(DOOR[0] + 0.006, y - 0.035, 0.008, DOOR[1] - 0.006, y + 0.012, DOOR[2] - 0.006), 'white_p')
    add('door', tube([(DOOR[0] + 0.07, y - 0.035, 1.02), (DOOR[0] + 0.07, y - 0.07, 1.02), (DOOR[0] + 0.17, y - 0.07, 1.02)], 0.011, 10), 'metal')
    add('cldoor', box(CLOS[0] + 0.006, y - 0.035, 0.008, CLOS[1] - 0.006, y + 0.012, DOOR[2] - 0.006), 'white_p')
    add('cldoor', tube([(CLOS[1] - 0.07, y - 0.035, 1.02), (CLOS[1] - 0.07, y - 0.07, 1.02), (CLOS[1] - 0.17, y - 0.07, 1.02)], 0.011, 10), 'metal')
    # the closet behind its door: shallow, packed with blankets and pillows
    cy0, cy1 = y + t, y + 0.42
    add('closet', box(CLOS[0], cy0, 0.0, CLOS[1], cy1, 0.02), 'white_p')
    add('closet', box(CLOS[0], cy1, 0.0, CLOS[1], cy1 + 0.02, DOOR[2]), 'white_p')
    add('closet', box(CLOS[0] - 0.02, cy0, 0.0, CLOS[0], cy1 + 0.02, DOOR[2]), 'white_p')
    add('closet', box(CLOS[1], cy0, 0.0, CLOS[1] + 0.02, cy1 + 0.02, DOOR[2]), 'white_p')
    rng = np.random.default_rng(4)
    for zs in (0.40, 0.90, 1.40):
        add('closet', box(CLOS[0], cy0, zs - 0.02, CLOS[1], cy1, zs), 'white_p')
    cols = [SAGE, (244, 242, 238), CORAL, BLUE, BUTTER, (236, 236, 232)]
    for q, zs in enumerate((0.02, 0.40, 0.90, 1.40)):
        for xi in range(2):
            cx = CLOS[0] + 0.21 + xi * 0.39
            kp.folded('closet', cx, (cy0 + cy1) / 2, zs, (0.34, 0.30, 0.07), cols[(q * 2 + xi) % 6:] + cols[:(q * 2 + xi) % 6], 5 if zs > 0.1 else 4, rng)
    # keypad: a small grey plate with 3 x 3 blank round buttons (keyb glows when pressed)
    kx, ky, kz = KEY
    add('keypad', rbox((kx, ky - 0.006, kz), (0.075, 0.012, 0.11), 0.006), 'key')
    for r in range(3):
        for c in range(3):
            add('keypad', xform(lathe([(0.0, 0.0), (0.009, 0.0), (0.009, 0.004), (0.0, 0.005)], 12), T(kx - 0.022 + c * 0.022, ky - 0.012, kz + 0.03 - r * 0.026) @ R('x', math.pi / 2)), 'keyb')


def build_stair():
    """The steep stair behind the crew door: light-wood treads, white stringers, a handrail each side."""
    rise = CROWN / N_RISE
    run = (STAIR_Y1 - STAIR_Y0) / (N_RISE - 1)
    x0, x1 = STX
    for i in range(N_RISE - 1):
        y = STAIR_Y0 + i * run
        z = (i + 1) * rise
        add('stair', box(x0 + 0.03, y - 0.02, z - 0.035, x1 - 0.03, y + run + 0.01, z), 'oak_tread')
    # stringers (sloped white boards): a prism in the yz plane on each side
    for xs in (x0, x1 - 0.03):
        P = []
        a = (STAIR_Y0 - 0.05, 0.0); b = (STAIR_Y0 + 0.12, 0.0); c = (STAIR_Y1 + 0.08, CROWN); d = (STAIR_Y1 - 0.12, CROWN)
        for (p, q, nn) in ((a, b, (0, 0, -1)), (b, c, (0, 1, -0.5)), (c, d, (0, 0, 1)), (d, a, (0, -1, 0.5))):
            add('stair', quad((xs, p[0], p[1]), (xs + 0.03, p[0], p[1]), (xs + 0.03, q[0], q[1]), (xs, q[0], q[1]), nn), 'white_p')
        add('stair', quad((xs, a[0], a[1]), (xs, b[0], b[1]), (xs, c[0], c[1]), (xs, d[0], d[1]), (-1, 0, 0)), 'white_p')
        add('stair', quad((xs + 0.03, a[0], a[1]), (xs + 0.03, b[0], b[1]), (xs + 0.03, c[0], c[1]), (xs + 0.03, d[0], d[1]), (1, 0, 0)), 'white_p')
    for xs in (x0 - 0.02, x1 + 0.02):
        add('stair', tube([(xs, STAIR_Y0 - 0.05, 0.95), (xs, STAIR_Y1 + 0.10, CROWN + 0.95), (xs, STAIR_Y1 + 0.55, CROWN + 0.95)], 0.017, 10), 'metal')
        add('stair', tube([(xs, STAIR_Y0 - 0.05, 0.0), (xs, STAIR_Y0 - 0.05, 0.95)], 0.014, 8), 'metal')
    # the stair room: an east wall (tall), a light panel over it; the crown hatch rail
    add('stairrm', box(DOOR[1], PART_Y + 0.05, 0.0, DOOR[1] + 0.04, LEN - 0.01, CEIL - 0.002), 'white_p')
    hx0, hx1, hy0, hy1 = HATCH
    for b in ((hx0 - 0.03, hy0 - 0.03, CROWN, hx0, hy1, CROWN + 0.98), (hx0 - 0.03, hy0 - 0.03, CROWN, hx1, hy0, CROWN + 0.98)):
        pass
    pass


def build_galley():
    # west: a low counter along the bulkhead with cart bays and a worktop (stone); east: tall white units
    xw = -half_w(0.5) + 0.05
    add('galley', box(xw, LEN - 0.62, 0.0, CLOS[0] - 0.1, LEN - 0.02, 0.92), 'white_p')
    add('galley', box(xw - 0.01, LEN - 0.64, 0.92, CLOS[0] - 0.09, LEN - 0.01, 0.96), 'marble')
    for k in range(3):
        x = xw + 0.15 + k * 0.42
        add('galley', box(x, LEN - 0.645, 0.08, x + 0.36, LEN - 0.62, 0.86), 'frame_w')
        add('galley', box(x + 0.14, LEN - 0.66, 0.70, x + 0.22, LEN - 0.645, 0.73), 'metal')
    xe = half_w(0.5) - 0.05
    add('galley', box(DOOR[1] + 0.04, LEN - 0.62, 0.0, xe, LEN - 0.02, CEIL - 0.002), 'white_p')
    add('galley', box(DOOR[1] + 0.04, PART_Y + 0.05, 0.0, xe, PART_Y + 0.65, CEIL - 0.002), 'white_p')


# ------------------------------------------------------------------------------------------- the crown
BUNKS = []                                        # dict per bunk


def build_crown():
    for side in (-1, 1):
        xa, xb = BUNK_X
        for k, (y0, y1) in enumerate(BUNK_Y):
            i = k + (0 if side < 0 else 3)
            nm = f'bk{i}'
            xi, xo = side * xa, side * xb                # inner (aisle) and outer x
            x0, x1 = min(xi, xo), max(xi, xo)
            b = dict(i=i, side=side, x0=x0, x1=x1, y0=y0, y1=y1, xi=xi, xo=xo, nm=nm)
            BUNKS.append(b)
            # platform: a white box with a drawer opening facing the aisle (the drawer is its own piece)
            add(nm, box(x0, y0, CROWN, x1, y1, PLAT - 0.02), 'white_p')
            add(nm, box(x0, y0, PLAT - 0.02, x1, y1, PLAT), 'oak')
            # the mattress (its own piece for the tour drop)
            add(f'mt{i}', rbox(((x0 + x1) / 2, (y0 + y1) / 2, PLAT + MATT / 2), (x1 - x0 - 0.04, y1 - y0 - 0.04, MATT), 0.04), 'mattress')
            # divider at the head (north) end, following the ceiling curve, and the drawer front
            yh = y1
            zt = zc_of(max(abs(x0), abs(x1)) * 0 + abs(xi)) - 0.01
            # the divider: a vertical panel from the platform up to the lining, between xi and xo
            xs = np.linspace(x0, x1, 12)
            V = np.zeros((len(xs), 2, 3))
            for a, x in enumerate(xs):
                V[a, 0] = (x, yh, PLAT); V[a, 1] = (x, yh, zc_of(x) - 0.01)
            add(nm, oriented(gtri(V), (0, -1, 0)), 'white_p')
            V2 = V.copy(); V2[:, :, 1] = yh + 0.10
            add(nm, oriented(gtri(V2), (0, 1, 0)), 'white_p')
            add(nm, quad((xi, yh, PLAT), (xi, yh + 0.10, PLAT), (xi, yh + 0.10, zc_of(xi) - 0.01), (xi, yh, zc_of(xi) - 0.01),
                         (side * -1, 0, 0)), 'white_p')
            # drawer
            dy0, dy1 = y0 + 0.45, y1 - 0.45
            dx0, dx1 = (xi - 0.012, xi + 0.55) if side > 0 else (xi - 0.55, xi + 0.012)
            add(f'dr{i}', box(dx0, dy0, CROWN + 0.04, dx1, dy1, CROWN + 0.06), 'white_p')
            for (a_, b_) in ((dx0, dx0 + 0.018), (dx1 - 0.018, dx1)):
                add(f'dr{i}', box(a_, dy0, CROWN + 0.06, b_, dy1, PLAT - 0.06), 'white_p')
            add(f'dr{i}', box(dx0 + 0.018, dy0, CROWN + 0.06, dx1 - 0.018, dy0 + 0.018, PLAT - 0.06), 'white_p')
            add(f'dr{i}', box(dx0 + 0.018, dy1 - 0.018, CROWN + 0.06, dx1 - 0.018, dy1, PLAT - 0.06), 'white_p')
            hx_ = (dx0 - 0.02, dx0) if side > 0 else (dx1, dx1 + 0.02)
            add(f'dr{i}', box(hx_[0], (dy0 + dy1) / 2 - 0.14, PLAT - 0.15, hx_[1], (dy0 + dy1) / 2 + 0.14, PLAT - 0.13), 'metal')
            b['drawer'] = (dx0, dx1, dy0, dy1)
            # the reading light on the divider (south face), the vent on the lining above the head, the net pocket
            lx = xi + side * 0.22
            add(f'rl{i}', tube([(lx, yh - 0.005, PLAT + 0.42), (lx, yh - 0.07, PLAT + 0.42)], 0.018, 12), 'metal')
            add(f'rl{i}', xform(lathe([(0.0, 0.0), (0.03, 0.0), (0.036, 0.05), (0.0, 0.05)], 16), T(lx, yh - 0.07, PLAT + 0.40) @ R('x', -2.2)), 'strap')
            add(f'rlg{i}', xform(ellipsoid((0, 0, 0), (0.028, 0.028, 0.006), 12), T(lx, yh - 0.098, PLAT + 0.37) @ R('x', -0.65)), 'rlight')
            b['rl'] = (lx, yh - 0.10, PLAT + 0.37)
            vx = side * 1.42
            vz = zc_of(vx) - 0.035
            add(f'vb{i}', xform(lathe([(0.0, 0.0), (0.05, 0.0), (0.05, 0.02), (0.0, 0.02)], 18), T(vx, yh - 0.40, vz)), 'vent')
            add(f'vn{i}', xform(lathe([(0.0, -0.035), (0.03, -0.03), (0.037, -0.01), (0.03, 0.01), (0.0, 0.012)], 18), T(vx, yh - 0.40, vz - 0.02)), 'vent')
            b['vent'] = (vx, yh - 0.40, vz - 0.04)
            # net pocket on the divider (outer side) with a bottle and an eye mask
            px = xo - side * 0.30
            add(f'np{i}', box(px - 0.16, yh - 0.015, PLAT + 0.12, px + 0.16, yh - 0.005, PLAT + 0.34), 'net')
            add(f'np{i}', box(px - 0.165, yh - 0.02, PLAT + 0.33, px + 0.165, yh - 0.004, PLAT + 0.345), DUSTYM)
            b['np'] = (px, yh - 0.03, PLAT + 0.12)
            # the cubby: a small box on the platform at the outer head corner with a flap
            cx = xo - side * 0.14
            add(nm, box(min(cx - side * 0.12, cx + side * 0.12) - 0.0, yh - 0.36, PLAT, max(cx - side * 0.12, cx + side * 0.12), yh - 0.005, PLAT + 0.22), 'white_p')
            add(f'cf{i}', box(min(cx, cx - side * 0.12 * 0) - 0.12, yh - 0.372, PLAT + 0.015, max(cx, cx) + 0.12, yh - 0.362, PLAT + 0.205), 'oak')
            b['cubby'] = (cx, yh - 0.37, PLAT + 0.015)
            # the curtain along the aisle side (pleated), a rail
            cxp = xi - side * 0.02
            rail_z = min(3.95, zc_of(cxp) - 0.10)
            add(nm, tube([(cxp, y0 + 0.02, rail_z + 0.02), (cxp, y1 - 0.02, rail_z + 0.02)], 0.009, 8), 'metal')
            nyc, nzc = 40, 2
            V = np.zeros((nyc, nzc, 3)); Nn = np.zeros((nyc, nzc, 3))
            for a, yy in enumerate(np.linspace(y0 + 0.03, y1 - 0.03, nyc)):
                off = 0.022 * math.sin((yy - y0) * 2 * math.pi / 0.13)
                for c2, zz in enumerate((PLAT + 0.02, rail_z)):
                    V[a, c2] = (cxp + off, yy, zz)
                    Nn[a, c2] = (-side, 0, 0)
            add(f'cu{i}', gtri(V, Nn), 'curtain')
            b['rail'] = rail_z
            # the glow strip under the curve (a soft light line along the bunk)
            gx = xo - side * 0.08
            gz = zc_of(abs(gx)) - 0.03
            add(f'bg{i}', box(min(gx, gx - side * 0.05), y0 + 0.08, gz - 0.012, max(gx, gx - side * 0.05), y1 - 0.08, gz), f'bglow{i}')
            b['glow'] = (gx - side * 0.05, (y0 + y1) / 2, gz - 0.02)
            # pillow and blanket (their own pieces: they drop on in the money shot)
            pillow(f'pw{i}', ((x0 + x1) / 2, y1 - 0.30, PLAT + MATT + 0.06), (0.56, 0.13, 0.36), math.pi / 2 - 0.15, f'pil{i}')
            if i not in (0, 3):
                cloth(f'bl{i}', x0 + 0.03, x1 - 0.03, y0 + 0.08, y1 - 0.62, PLAT + MATT + 0.02, PLAT + 0.04, 0.03, f'blanket{i}', i,
                      sides=('w', 'e', 's'))
    # the lockers (both sides, north end) with doors facing the aisle; the landing hooks on the bulkhead
    for side in (-1, 1):
        xi, xo = side * BUNK_X[0], side * BUNK_X[1]
        x0, x1 = min(xi, xo), max(xi, xo)
        for k in range(3):
            y0 = LOCK_Y[0] + 0.04 + k * 0.94
            y1 = y0 + 0.90
            if side > 0 and y1 > HATCH[3] + 0.02 and False:
                continue
            nm = f'lk{k + (0 if side < 0 else 3)}'
            # body (open toward the aisle), two shelves; the door is its own piece
            add('lockers', box(x0, y0, CROWN, x1, y0 + 0.02, 3.45), 'white_p')
            add('lockers', box(x0, y1 - 0.02, CROWN, x1, y1, 3.45), 'white_p')
            add('lockers', box(x0, y0, CROWN, x1, y1, CROWN + 0.02), 'white_p')
            add('lockers', box(x0, y0, 3.43, x1, y1, 3.45), 'white_p')
            add('lockers', box(x0, y0, 2.97, x1, y1, 2.99), 'white_p')
            xb = xo - side * 0.02
            add('lockers', box(min(xb, xo), y0, CROWN, max(xb, xo), y1, 3.45), 'white_p')
            fx = xi + side * 0.004
            add(nm, box(min(fx, fx - side * 0.025), y0 + 0.005, CROWN + 0.03, max(fx, fx - side * 0.025), y1 - 0.005, 3.44), 'white_p')
            add(nm, box(min(fx, fx - side * 0.04) - 0.0, y0 + 0.06, 3.24, max(fx, fx - side * 0.04), y0 + 0.08, 3.40), 'metal')
            LOCKERS.append(dict(nm=nm, side=side, x0=x0, x1=x1, y0=y0, y1=y1, xi=xi))
    # hooks with jackets on the bulkhead (west of the hatch), slippers under them
    for k, x in enumerate(JK_X):
        add('hooks', tube([(x, LEN - 0.012, 3.55), (x, LEN - 0.07, 3.55), (x, LEN - 0.08, 3.58)], 0.008, 8), 'metal')


LOCKERS = []
JK_X = (-0.86, -0.62, -0.38, -0.14, 0.08)
DUSTYM = 'strap'


def build_jackets():
    for k, x in enumerate(JK_X):
        nm = f'jk{k}'
        m = ('jacket', 'jacket2', 'jacket3', 'bagc', 'jacket')[k]
        # a jacket on a hook: a soft slab with shoulders and sleeves, hanging flat against the bulkhead
        zt = 3.52
        nzz, nu = 12, 10
        for sg in (1, -1):
            V = np.zeros((nu, nzz, 3))
            for i, u in enumerate(np.linspace(-1, 1, nu)):
                for j, v in enumerate(np.linspace(0, 1, nzz)):
                    hw = 0.10 + 0.02 * v
                    th = 0.03 * (1 - abs(u) ** 4) ** 0.5 + 0.003
                    V[i, j] = (x + u * hw, LEN - 0.10 + sg * th + 0.01 * math.sin(u * 4 + v * 3 + k), zt - v * 0.62)
            add(nm, gtri(V), m)
        add(nm, ellipsoid((x, LEN - 0.10, zt), (0.09, 0.035, 0.04), 12), m)
        for sg in (-1, 1):
            add(nm, xform(rbox((0, 0, 0), (0.05, 0.05, 0.46), 0.02), T(x + sg * 0.115, LEN - 0.11, zt - 0.27) @ R('y', sg * 0.06)), m)
    for k, x in enumerate((-0.70, -0.30)):
        nm = f'sl{k}'
        for sg in (-1, 1):
            c = (x + sg * 0.07, LEN - 0.32, CROWN + 0.03)
            add(nm, rbox(c, (0.10, 0.26, 0.035), 0.016), 'slipper_s')
            add(nm, xform(ellipsoid((0, 0, 0), (0.05, 0.08, 0.035), 12), T(c[0], c[1] + 0.05, c[2] + 0.025)), 'slipper')


def bag(nm, c, size, m, wheels=False, along='y'):
    cx, cy, cz = c
    w, d, h = size
    add(nm, rbox(c, size, 0.022), m)
    add(nm, box(cx - w / 2 - 0.002, cy - d / 2 + 0.01, cz + h * 0.18, cx + w / 2 + 0.002, cy + d / 2 - 0.01, cz + h * 0.18 + 0.008), 'zip')
    if along == 'y':
        add(nm, tube([(cx, cy - d * 0.22, cz + h / 2), (cx, cy - d * 0.18, cz + h / 2 + 0.035), (cx, cy + d * 0.18, cz + h / 2 + 0.035),
                      (cx, cy + d * 0.22, cz + h / 2)], 0.008, 6, caps=False), 'zip')
    else:
        add(nm, tube([(cx - w * 0.22, cy, cz + h / 2), (cx - w * 0.18, cy, cz + h / 2 + 0.035), (cx + w * 0.18, cy, cz + h / 2 + 0.035),
                      (cx + w * 0.22, cy, cz + h / 2)], 0.008, 6, caps=False), 'zip')
    if wheels:
        for sx in (-1, 1):
            add(nm, ellipsoid((cx + sx * (w / 2 - 0.04), cy - d / 2 + 0.05, cz - h / 2 - 0.012), (0.02, 0.02, 0.02), 8), 'eng_d')


def build_locker_fill():
    rng = np.random.default_rng(11)
    bagm = ['bagc', 'bags', 'bagb', 'bagy', 'bagg']
    for q, L in enumerate(LOCKERS):
        nm = f'lf{q}'
        x0, x1, y0, y1 = L['x0'], L['x1'], L['y0'], L['y1']
        # lower shelf: a soft bag and a pouch row; upper shelf: pouches
        cxl = (x0 + x1) / 2
        bag(nm, (cxl, y0 + 0.24, CROWN + 0.04 + 0.19), (x1 - x0 - 0.16, 0.36, 0.38), bagm[q % 5], wheels=True)
        bag(nm, (cxl, y0 + 0.58, CROWN + 0.04 + 0.15), (x1 - x0 - 0.26, 0.26, 0.30), bagm[(q + 2) % 5])
        bag(nm, (cxl - L['side'] * 0.05, y1 - 0.15, CROWN + 0.04 + 0.19), (x1 - x0 - 0.30, 0.20, 0.38), bagm[(q + 3) % 5])
        for k in range(4):
            yy = y0 + 0.14 + k * 0.205
            hh = float(rng.uniform(0.17, 0.26))
            bag(nm, (cxl - L['side'] * 0.08, yy, 2.99 + hh / 2), (0.34, 0.16, hh), bagm[(q + k + 1) % 5], along='x')


def build_fill_props():
    # the bunk storage: drawer contents (folded blankets), the net pocket contents, the cubby contents, the strap
    rng = np.random.default_rng(3)
    for b in BUNKS:
        i = b['i']
        dx0, dx1, dy0, dy1 = b['drawer']
        for q_, yo in enumerate((-0.30, 0.08)):
            kp.folded(f'dr{i}', (dx0 + dx1) / 2, (dy0 + dy1) / 2 + yo, CROWN + 0.06, (0.42, 0.34, 0.055),
                      [BLANKETS[(i + q_) % 6], (244, 242, 238), BLANKETS[(i + 2 + q_) % 6]], 4, rng, axis='y')
        add(f'dr{i}', rbox(((dx0 + dx1) / 2 - 0.08, (dy0 + dy1) / 2 + 0.40, CROWN + 0.08), (0.10, 0.22, 0.035), 0.016), 'slipper_s')
        add(f'dr{i}', rbox(((dx0 + dx1) / 2 + 0.08, (dy0 + dy1) / 2 + 0.40, CROWN + 0.08), (0.10, 0.22, 0.035), 0.016), 'slipper_s')
        px, py, pz = b['np']
        add(f'nf{i}', xform(lathe([(0, 0), (0.032, 0), (0.032, 0.18), (0.014, 0.21), (0.014, 0.23), (0, 0.23)], 16), T(px - 0.08, py, pz + 0.02)), 'bottle')
        add(f'nf{i}', rbox((px + 0.06, py - 0.005, pz + 0.12), (0.16, 0.02, 0.07), 0.02), 'mask')
        cx, cy, cz = b['cubby']
        pm = ('bagc', 'bags', 'bagy', 'bagb', 'bagc', 'bagy')[i]
        add(f'np{i}', rbox((px - 0.07, py - 0.006, pz + 0.14), (0.13, 0.03, 0.12), 0.015), pm)          # a pouch in the net
        add(f'cf{i}', rbox((cx, cy + 0.19, PLAT + 0.26), (0.16, 0.12, 0.08), 0.02), ('bagb', 'bagy', 'bags', 'bagc', 'bagb', 'bags')[i])  # a jumper on the cubby
    # the strap for E1 (bunk 3), buckled across the blanket at chest height
    b = BUNKS[3]
    zs = PLAT + MATT + 0.02
    ys = 0.5 * (b['y0'] + b['y1']) + 0.28
    pts = [(b['x0'] - 0.01, ys, PLAT - 0.01), (b['x0'] - 0.01, ys, zs + 0.06)]
    mnd = body_mound(b, b['y1'] - 0.30)
    for x in np.linspace(b['x0'] + 0.05, b['x1'] - 0.05, 13):
        pts.append((x, ys, zs + 0.012 + mnd(x, ys) + 0.006))
    pts += [(b['x1'] + 0.01, ys, zs + 0.06), (b['x1'] + 0.01, ys, PLAT - 0.01)]
    for a, c in zip(pts[:-1], pts[1:]):
        pass
    add('strap', tube(pts, 0.012, 6, caps=False), 'strap')
    mid = pts[len(pts) // 2]
    add('strap', rbox((mid[0], mid[1], mid[2] + 0.012), (0.07, 0.06, 0.016), 0.006), 'buckle')


# ------------------------------------------------------------------------------------------- the hold: bags in section
def build_hold():
    rng = np.random.default_rng(9)
    mats_ = ['suitcase', 'bagc', 'bagb', 'bags', 'bagy', 'bagg', 'suitcase']
    xs = np.arange(-1.35, 1.36, 0.45)
    for yb in (0.10, 1.10, 2.10):
        for x in xs:
            z = HOLD
            for lv in range(2):
                h = float(rng.uniform(0.34, 0.46))
                w = float(rng.uniform(0.38, 0.43))
                if z + h > FL_B - 0.05 or abs(x) + w / 2 > half_w(z + h) - 0.05:
                    break
                bag('hold_bags', (x, yb + 0.45, z + h / 2), (w, float(rng.uniform(0.6, 0.85)), h), mats_[int(rng.integers(len(mats_)))],
                    wheels=(lv == 0))
                z += h + 0.01


# ------------------------------------------------------------------------------------------- the exterior aircraft
def build_plane():
    """A generic white wide-body: a lathe fuselage, swept wings, two engines, a fin. No text, no livery."""
    nm = 'plane'
    c = PLANE_AT
    Lf, Rf = 62.0, 3.1
    prof = [(0.0, 0.0), (1.2, 0.7), (2.1, 1.8), (2.7, 3.2), (3.0, 5.0), (Rf, 8.0), (Rf, 44.0), (2.9, 50.0), (2.2, 55.0),
            (1.2, 59.5), (0.35, Lf - 0.4), (0.0, Lf)]
    P, N = lathe([(r, z) for r, z in prof], 40)
    M = T(c[0], c[1] + Lf / 2, c[2]) @ R('x', math.pi / 2)        # profile z (nose 0 -> tail Lf) runs toward -y
    add(nm, xform((P, N), M), 'skin')
    # cockpit windows and a window row (no text)
    for sx in (-1, 1):
        for k in range(46):
            y = c[1] + Lf / 2 - 9.0 - k * 0.78
            add(nm, xform(ellipsoid((0, 0, 0), (0.03, 0.15, 0.22), 8), T(c[0] + sx * (Rf - 0.02), y, c[2] + 0.55)), 'pwin')
        add(nm, xform(ellipsoid((0, 0, 0), (0.6, 0.55, 0.32), 12), T(c[0] + sx * 1.05, c[1] + Lf / 2 - 2.6, c[2] + 1.15)), 'cockpit')

    def slab(pts, z, th, m):
        pts = [np.array(p, float) for p in pts]
        tris = []
        for zz, nn in ((z + th / 2, (0, 0, 1)), (z - th / 2, (0, 0, -1))):
            tris = [[(*pts[0], zz), (*pts[i], zz), (*pts[i + 1], zz)] for i in range(1, len(pts) - 1)]
            add(nm, oriented((np.array(tris, float), None), nn), m)
        cen = np.mean(pts, axis=0)
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            e = b - a; n3 = np.array([e[1], -e[0], 0.0])
            if np.dot(n3[:2], (a + b) / 2 - cen) < 0:
                n3 = -n3
            add(nm, quad((*a, z - th / 2), (*b, z - th / 2), (*b, z + th / 2), (*a, z + th / 2), n3), m)
    yw = c[1] + Lf / 2 - 27.0                    # wing root leading edge
    for sx in (-1, 1):
        root = [(c[0] + sx * 2.6, yw), (c[0] + sx * 2.6, yw - 9.5)]
        tip = [(c[0] + sx * 30.0, yw - 18.5), (c[0] + sx * 30.0, yw - 16.6)]
        slab([root[0], root[1], tip[0], tip[1]] if sx > 0 else [root[1], root[0], tip[1], tip[0]], c[2] - 1.4, 0.55, 'wing')
        # winglet
        add(nm, quad((c[0] + sx * 30.0, yw - 18.5, c[2] - 1.2), (c[0] + sx * 30.0, yw - 16.6, c[2] - 1.2),
                     (c[0] + sx * 30.6, yw - 17.9, c[2] + 1.6), (c[0] + sx * 30.6, yw - 18.9, c[2] + 1.6), (sx, 0, 0.1)), 'wing')
        # engine nacelle under the wing
        ex, ey, ez = c[0] + sx * 9.6, yw - 4.0, c[2] - 3.2
        Pn, Nn = lathe([(1.45, 0.0), (1.65, 0.6), (1.7, 2.5), (1.55, 5.2), (1.0, 6.4), (0.55, 7.2), (0.0, 7.4)], 30)
        add(nm, xform((Pn, Nn), T(ex, ey + 1.8, ez) @ R('x', math.pi / 2)), 'eng')
        Pi, Ni = lathe([(0.0, 0.25), (1.35, 0.25), (1.38, 0.0)], 30)
        add(nm, xform((Pi, Ni), T(ex, ey + 1.8, ez) @ R('x', math.pi / 2)), 'eng_d')
        add(nm, box(ex - 0.2, ey - 3.0, ez + 1.2, ex + 0.2, ey + 0.8, c[2] - 1.6), 'wing')
        # horizontal stabiliser
        ys = c[1] - Lf / 2 + 9.0
        slab([(c[0] + sx * 1.2, ys), (c[0] + sx * 1.2, ys - 6.0), (c[0] + sx * 10.5, ys - 9.6), (c[0] + sx * 10.5, ys - 7.6)]
             if sx > 0 else [(c[0] + sx * 1.2, ys - 6.0), (c[0] + sx * 1.2, ys), (c[0] + sx * 10.5, ys - 7.6), (c[0] + sx * 10.5, ys - 9.6)],
             c[2] + 0.9, 0.32, 'wing')
    # the fin (a thin slab in the yz plane)
    ys = c[1] - Lf / 2 + 11.0
    pts = [(ys, c[2] + 2.0), (ys - 9.0, c[2] + 2.0), (ys - 12.6, c[2] + 13.0), (ys - 9.4, c[2] + 13.0)]
    for xx, nn in ((c[0] + 0.25, (1, 0, 0)), (c[0] - 0.25, (-1, 0, 0))):
        add(nm, quad((xx, pts[0][0], pts[0][1]), (xx, pts[1][0], pts[1][1]), (xx, pts[2][0], pts[2][1]), (xx, pts[3][0], pts[3][1]), nn), 'skin')
    fc = np.mean(np.array(pts), axis=0)
    for a, b in zip(pts, pts[1:] + pts[:1]):
        e = np.array(b) - np.array(a)
        n2 = np.array([e[1], -e[0]])
        if np.dot(n2, (np.array(a) + np.array(b)) / 2 - fc) < 0:
            n2 = -n2
        add(nm, quad((c[0] - 0.25, a[0], a[1]), (c[0] + 0.25, a[0], a[1]), (c[0] + 0.25, b[0], b[1]), (c[0] - 0.25, b[0], b[1]), (0, n2[0], n2[1])), 'skin')


def build_clouds():
    """Cumulus clusters around the exterior aircraft's path and under the cut block, plus a far cloud floor."""
    rng = np.random.default_rng(21)
    k = 0
    add('cloudfl', quad((-2500, -2500, -70), (2500, -2500, -70), (2500, 3500, -70), (-2500, 3500, -70), (0, 0, 1)), 'cloudfl')


# ------------------------------------------------------------------------------------------- people
ATT_LOOK = dict(skin=(226, 186, 160), top=(84, 98, 124), bottom=(70, 74, 84), shoes=(52, 54, 60), sole=(40, 40, 44),
                hair=(70, 50, 38), hair_style='bun', sleeves='long')
SLP_LOOK = dict(skin=(198, 150, 118), top=(236, 236, 234), bottom=(84, 98, 124), shoes=(60, 60, 64), sole=(40, 40, 44),
                hair=(40, 34, 30), hair_style='short', sleeves='long')
PAX_LOOKS = [
    ('woman', dict(skin=(236, 200, 176), top=(*SAGE,), bottom=(230, 228, 222), hair=(140, 98, 64), hair_style='long', sleeves='long')),
    ('man', dict(skin=(214, 172, 140), top=(236, 236, 232), bottom=(88, 96, 112), hair=(54, 44, 36), hair_style='short', sleeves='long')),
    ('woman', dict(skin=(176, 128, 98), top=(*CORAL,), bottom=(70, 74, 84), hair=(30, 26, 24), hair_style='pony', sleeves='short')),
    ('man', dict(skin=(232, 196, 170), top=(*BLUE,), bottom=(220, 214, 200), hair=(170, 130, 86), hair_style='short', sleeves='long')),
    ('man', dict(skin=(200, 156, 126), top=(208, 210, 214), bottom=(64, 70, 84), hair=(48, 40, 34), hair_style='short', sleeves='long')),
    ('woman', dict(skin=(232, 198, 172), top=(*BUTTER,), bottom=(236, 234, 228), hair=(92, 64, 46), hair_style='bun', sleeves='long')),
    ('woman', dict(skin=(214, 170, 140), top=(184, 200, 214), bottom=(90, 92, 98), hair=(60, 46, 38), hair_style='long', sleeves='short')),
    ('man', dict(skin=(180, 132, 104), top=(150, 168, 142), bottom=(220, 218, 210), hair=(34, 30, 28), hair_style='short', sleeves='short')),
]
PAX = []
ATT = SLP = None


def build_people():
    global ATT, SLP
    for k, (nm, x0, x1, y0, y1, side, kk) in enumerate(SUITES):
        kind, look = PAX_LOOKS[k]
        f = fg.Person(f'px{k}', kind, look=look)
        f.build(f.sit_pose(0.52), at=(SEAT_X[nm], y0 + 0.62, 0.0), seat=0.53)
        PAX.append(f)
    ATT = fg.Person('att', 'woman', look=ATT_LOOK).build('stand', at=(1.12, 2.0, 0.0))
    SLP = fg.Person('slp', 'man', look=SLP_LOOK).build('stand', at=(-1.5, 1.2, 0.0))


def lying_M(fig, b, z_extra=0.0):
    """Pelvis matrix for a figure lying on its back in bunk b, head to the north (the pillow)."""
    x = 0.5 * (b['x0'] + b['x1'])
    y = b['y1'] - 1.10
    z = PLAT + MATT + 0.07 + z_extra
    return T(x, y, z) @ R('z', math.pi) @ R('x', math.pi / 2 - 0.20)


LIE = dict(hip_l=4, hip_r=2, knee_l=8, knee_r=4, sh_l=8, sh_r=8, sh_l_out=8, sh_r_out=8, elbow_l=20, elbow_r=20, neck=-6, neck_turn=18)


def body_mound(b, y_head):
    """Height of the body under the blanket (shoulders at y_head - 0.30, feet at y_head - 1.62)."""
    xc = 0.5 * (b['x0'] + b['x1'])

    def f(x, y):
        u = (y_head - 0.20 - y)
        if u < -0.10 or u > 1.42:
            return 0.0
        w = 0.32 if u < 0.55 else (0.26 - 0.08 * (u - 0.55))
        h = (0.13 if u < 0.5 else 0.10 - 0.04 * (u - 0.5)) * min(1.0, (u + 0.05) / 0.10)
        feet = 0.05 * math.exp(-((u - 1.32) / 0.07) ** 2)
        d = abs(x - xc) / max(0.08, w)
        return max(0.0, (h + feet) * (1 - d * d)) if d < 1 else 0.0
    return f


def build_sleeper_blankets():
    for i, who in ((0, 'slp'), (3, 'att')):
        b = BUNKS[i]
        cloth(f'bl{i}', b['x0'] + 0.03, b['x1'] - 0.03, b['y0'] + 0.08, b['y1'] - 0.47, PLAT + MATT + 0.02, PLAT + 0.04, 0.03,
              f'blanket{i}', i, sides=('w', 'e', 's'), puff=0.006, mound=body_mound(b, b['y1'] - 0.30))
        cloth(f'bf{i}', b['x0'] + 0.03, b['x1'] - 0.03, b['y0'] + 0.08, b['y1'] - 0.62, PLAT + MATT + 0.02, PLAT + 0.04, 0.03,
              f'blanket{i}', i + 10, sides=('w', 'e', 's'))


# ------------------------------------------------------------------------------------------- build
def build():
    materials()
    build_shell()
    build_cap()
    build_suites()
    build_partition()
    build_stair()
    build_galley()
    build_crown()
    build_jackets()
    build_locker_fill()
    build_fill_props()
    build_sleeper_blankets()
    vx, vy, vz = BUNKS[3]['vent']
    for k in range(10):
        add(f'bz{k}', xform(ellipsoid((0, 0, 0), (0.011, 0.011, 0.075), 8), T(vx, vy, vz) @ R('x', 0.5)), 'breeze')
    build_hold()
    build_plane()
    build_clouds()
    add('_t', (np.array([[[0, 0, -60.0], [0.001, 0, -60.0], [0, 0.001, -60.0]]]), np.array([[[0, 0, 1.0]] * 3])), 'hold')
    build_people()
    if ph is not None and KIT:
        kit_looks()
        props = [('pr0', 'croissant', CONSOLE.get('su1'), 0.10, 30), ('pr1', 'food_apple_01', CONSOLE.get('su2'), 0.08, 0),
                 ('pr2', 'ceramic_vase_03', CONSOLE.get('su5'), 0.13, 0), ('pr3', 'croissant', CONSOLE.get('su6'), 0.10, 200),
                 ('pr4', 'potted_plant_04', (-1.7, LEN - 0.33, 0.96), 0.30, 20), ('pr5', 'jug_01', (-1.1, LEN - 0.33, 0.96), 0.22, 40)]
        for nm, aid, at, h, yaw in props:
            if at is None:
                continue
            ph.model(nm, aid, at=at, height=h, yaw=yaw, proxy_mat='white_p')
        ph.credits(HERE)


# ------------------------------------------------------------------------------------------- the beat sheet (seconds)
VO = [(0.08, 1.87), (2.09, 5.97), (6.20, 9.31), (9.53, 11.88), (12.10, 15.72), (15.94, 19.66), (19.88, 23.61),
      (23.83, 28.05), (28.27, 32.65), (32.87, 35.04), (35.51, 39.33), (39.55, 41.04)]
CAP_T = (0.06, 0.46)                              # the crown cap wipes away (x, west to east)
PAX_POP = [6.32 + 0.11 * k for k in range(8)]     # passengers pop in, row by row
DOOR_T = dict(keys=(12.42, 12.58, 12.74, 12.90), click=13.25, open0=13.66, open1=14.32)
CLOSET_T = (10.80, 11.10, 11.55, 11.80)           # closet door: open start, open end, close start, closed
XRAY_LO = (15.94, 16.16)                          # the west lower skin wipes (south to north)
XRAY_HI = (17.98, 18.55)
CLIMB = (15.94, 19.70)
GLOW_T = [20.15, 20.75, 21.35, 22.95, 22.35, 21.95]     # the bunks light up one by one (the money shot)
BLK_T = [g + 0.22 for g in GLOW_T]      # blankets drop on
LOCK_T = (23.95, 24.25, 24.95, 25.20)             # lockers: open, fill, close
DRW_T = (25.40, 25.75, 26.35, 26.62)              # drawers: out, hold, back
HOOK_T = [26.85 + 0.15 * k for k in range(5)]     # jackets pop on hooks
SLIP_T = (27.55, 27.75)
MATT_T = 28.62                                    # the tour: the mattress lands
CURT_T = (29.18, 29.62, 29.95, 30.32)             # curtain: closes, opens
RL_T = 30.72                                      # reading light on
VENT_T = (31.30, 31.70)
NET_T = (31.92, 32.06)
CUB_T = (32.20, 32.42)
DING_T = 32.50
STRAP_T = (33.45, 33.95)                          # the strap swings over and buckles
PAYOFF = 35.51
FINAL_T = 39.55


def evd(tl, t, name, strength, kind, **kw):
    tl.ev(t, name, strength, kind)
    tl.events[-1].update(kw)


# ------------------------------------------------------------------------------------------- camera
def P_(x, y, z, yaw, pitch, vf=60.0):
    return dict(pos=(x, y, z), yaw=yaw, pitch=pitch, vf=vf)


def look(x, y, z, tx, ty, tz, vf=60.0):
    dx, dy, dz = tx - x, ty - y, tz - z
    return P_(x, y, z, math.degrees(math.atan2(dx, dy)), math.degrees(math.atan2(dz, math.hypot(dx, dy))), vf)


PL = lambda t: PLANE_AT + np.array([0.0, PLANE_V * (t - 2.09), 0.0])

# (t0, t1, (start, end))  every station is a hard cut
ST = [
    (0.00, 1.20, (look(0.42, 2.55, 3.28, 1.50, 3.35, 2.98, 62), look(0.20, -9.0, 2.20, 0.0, 2.0, 1.75, 52))),          # 0 hook: at the bunk, then rocket back
    (1.20, 2.09, (look(0.20, -9.0, 2.20, 0.0, 2.0, 1.75, 52), look(0.05, -7.9, 2.35, -0.2, 2.0, 1.95, 52))),          # 0b the cutaway wide drifts
    (2.09, 4.02, (look(-72.0, 792.0, 24.0, 0.0, 704.0, 40.0, 40), look(-60.0, 782.0, 27.0, 0.0, 706.0, 40.0, 38))),        # 1 exterior: front 3/4, below
    (4.02, 6.20, (look(-190.0, 620.0, 95.0, 0.0, 700.0, 38.0, 42), look(-170.0, 646.0, 86.0, 0.0, 704.0, 38.0, 40))),      # 2 exterior: high above, the shadow circles
    (6.20, 7.78, (look(1.10, -0.70, 1.55, 1.05, 4.0, 1.10, 60), look(1.10, 0.10, 1.52, 1.0, 4.6, 1.05, 60))),             # 3 aisle: pops
    (7.78, 9.53, (look(2.15, 6.40, 1.95, 0.3, 2.6, 0.95, 56), look(2.05, 6.20, 1.80, 0.1, 2.4, 0.95, 56))),               # 4 the glance
    (9.53, 10.78, (look(-1.95, 5.45, 1.75, 0.30, 6.6, 1.10, 60), look(-1.60, 5.70, 1.65, 0.30, 6.6, 1.10, 60))),          # 5 the door wall
    (10.78, 12.10, (look(-0.30, 4.95, 1.45, -0.55, 6.9, 0.95, 58), look(-0.25, 5.20, 1.40, -0.55, 6.9, 0.95, 58))),       # 6 the closet
    (12.10, 13.62, (look(0.95, 5.55, 1.60, -0.10, 6.5, 1.15, 52), look(0.80, 5.75, 1.52, -0.10, 6.5, 1.17, 52))),        # 7 keypad
    (13.62, 15.94, (look(0.30, 4.85, 1.35, 0.55, 8.5, 1.80, 56), look(0.42, 5.40, 1.30, 0.55, 8.6, 1.95, 56))),         # 8 the door opens
    (15.94, 17.95, (look(-8.2, 6.2, 1.30, 0.4, 7.2, 1.30, 50), look(-7.4, 8.4, 1.75, 0.4, 7.7, 1.45, 50))),                # 9 side x-ray, low
    (17.95, 19.88, (look(-7.4, 8.4, 2.1, 0.4, 7.6, 2.0, 50), look(-6.6, 2.6, 4.5, 0.0, 4.8, 3.05, 52))),                 # 10 crane up: the crown
    (19.88, 21.80, (look(0.40, 0.55, 3.12, -1.50, 1.75, 2.98, 60), look(0.40, 3.75, 3.12, -1.50, 4.95, 2.98, 60))),      # 11 money shot: the tunnel
    (21.80, 23.83, (look(-0.40, 4.20, 3.12, 1.50, 5.40, 2.98, 60), look(-0.40, 1.00, 3.12, 1.50, 2.20, 2.98, 60))),           # 12 the west row
    (23.83, 25.32, (look(0.62, 6.55, 3.15, -1.4, 8.2, 2.95, 60), look(0.60, 7.05, 3.10, -1.4, 8.5, 2.95, 60))),           # 13 lockers
    (25.32, 26.75, (look(0.60, 0.85, 3.60, -0.9, 2.9, 2.55, 58), look(0.60, 1.35, 3.55, -0.9, 3.4, 2.55, 58))),           # 14 drawers
    (26.75, 28.27, (look(-0.30, 7.45, 3.02, -0.40, LEN, 3.15, 60), look(-0.30, 7.95, 3.00, -0.40, LEN, 3.12, 60))),         # 15 hooks and slippers
    (28.27, 29.15, (look(-0.70, 0.55, 3.65, 1.45, 1.30, 2.95, 58), look(-0.55, 0.95, 3.50, 1.45, 1.45, 2.95, 58))),      # the tour: the mattress
    (29.15, 30.50, (look(-0.80, 2.45, 3.55, 1.30, 0.90, 3.00, 64), look(-0.65, 1.95, 3.45, 1.30, 0.90, 3.00, 64))),       # the curtain
    (30.50, 31.25, (look(0.62, 1.40, 3.38, 1.17, 2.07, 3.22, 50), look(0.76, 1.62, 3.30, 1.17, 2.07, 3.24, 50))),         # the reading light
    (31.25, 32.00, (look(0.30, 0.95, 3.40, 1.45, 1.95, 3.40, 60), look(0.42, 1.12, 3.38, 1.45, 1.95, 3.40, 60))),         # the vent
    (32.00, 32.87, (look(0.85, 1.05, 3.38, 1.80, 2.15, 3.05, 52), look(1.00, 1.35, 3.32, 1.80, 2.15, 3.05, 52))),         # net pocket, cubby
    (32.87, 34.10, (look(-0.65, 0.35, 3.80, 1.50, 1.30, 3.00, 54), look(-0.50, 0.70, 3.70, 1.50, 1.40, 3.00, 54))),         # the strap, from the foot
    (34.10, 35.51, (look(-0.20, 2.60, 3.55, 1.50, 1.20, 3.05, 56), look(0.05, 2.35, 3.45, 1.50, 1.20, 3.05, 56))),       # asleep
    (35.51, 37.45, (look(1.25, -2.0, 3.60, 1.55, 1.40, 2.10, 54), look(1.20, -2.9, 3.70, 1.50, 1.40, 2.10, 54))),           # 19 payoff: the split section
    (37.45, 39.55, (look(0.40, -6.4, 3.4, 0.2, 2.0, 1.6, 50), look(0.10, -7.6, 3.6, 0.1, 2.0, 1.55, 50))),               # 20 payoff wider
    (39.55, DUR, (look(-11.0, -6.0, 4.0, 0.0, 3.4, 1.4, 50), look(-2.0, -13.2, 6.0, 0.0, 3.8, 1.3, 50))),                  # 21 final orbit
]
PAN = 11.0
CUTS = [s[0] for s in ST[1:] if s[0] != 1.20]


def _pose(a, b, s):
    c = lerp_cam(a, b, s, lift=0.0)
    c['vfov'] = a['vf'] + (b['vf'] - a['vf']) * s
    return c


def pan_of(i):
    if i in (0, 1, len(ST) - 1) or 2.0 < ST[i][0] < 6.0:
        return 0.0
    return PAN * (1 if i % 2 else -1)


def camera(t):
    if REST:
        st = ST[min(len(ST) - 1, int(t))][2]
        c = dict(st[1] if REST_END else st[0])
        c['vfov'] = c.pop('vf')
        return c
    for i, (t0, t1, (a, b)) in enumerate(ST):
        if t < t1 or i == len(ST) - 1:
            u = c01((t - t0) / (t1 - t0))
            if i == 0:
                s = 0.03 * u / 0.12 if u < 0.12 else 0.03 + 0.97 * (smooth((u - 0.12) / 0.88) ** 0.75)   # a beat on the landing, then rocket back
            elif i == len(ST) - 1:
                s = 0.6 * u + 0.4 * math.sin(math.pi * u / 2)
            elif ST[i][0] in (19.88, 21.80):
                s = u                                      # the money shot: an even glide
            else:
                s = 0.55 * u + 0.45 * (1 - (1 - u) ** 3)
            c = _pose(a, b, s)
            c['yaw'] += pan_of(i) * (s - 0.5)
            if 2.0 < t0 < 6.0:                             # ride along with the flying aircraft
                d = PL(t) - PLANE_AT
                c = dict(c); c['pos'] = tuple(np.array(c['pos']) + d)
            return c
    return _pose(*ST[-1][2], 1.0)


# ------------------------------------------------------------------------------------------- lights (fixed slots)
LFILL = (1.95, 1.92, 1.86)
LCOOL = (1.98, 1.95, 1.90)
LWARMW = (2.0, 1.97, 1.90)                       # warm white (the reading light): not orange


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


def glow_level(i, t):
    if REST:
        return 1.0
    if t < 2.09:
        return 1.0
    if t < 18.0:
        return 0.0
    if t < 19.88:                                   # the hidden room glows as the crown is revealed
        return 0.7 * smooth(c01((t - 18.0) / 0.5))
    return 0.15 + 0.85 * smooth(c01((t - GLOW_T[i]) / 0.10))


def rl_level(t):
    if REST:
        return 1.0
    if t < 2.09:
        return 0.0
    return 1.0 if t >= RL_T else 0.0


def lights(mats4, vis):
    t = mats4['_t'][0, 3] if '_t' in mats4 else 0.0
    Ls = []
    Ls.append(facing((0.0, -6.5, 1.8), (0, 1, 0.05), 7.0, 5.0, kk(LFILL, 0.9)))                    # 0 section fill (south)
    Ls.append(facing((0.0, 3.3, CEIL - 0.03), (0, 0, -1), 3.4, 6.2, kk(LCOOL, 1.15)))             # 1 cabin ceiling
    for sx in (-1, 1):                                                                              # 2, 3 cabin coves
        Ls.append(facing((sx * 2.05, 3.3, CEIL - 0.05), (-sx * 0.6, 0, -1), 0.4, 6.2, kk(LCOOL, 1.6)))
    dim = 0.45 if 19.88 <= t < 23.83 else 1.0       # the tunnel dims while the bunks light up
    Ls.append(facing((0.0, 3.6, zc_of(0.0) - 0.06), (0, 0, -1), 0.9, 8.6, kk(LCOOL, 1.4 * dim)))  # 4 crown aisle
    for b in BUNKS:                                                                                 # 5..10 bunk glows
        gx, gy, gz = b['glow']
        Ls.append(facing((gx, gy, gz), (-b['side'] * 0.5, 0, -1), 0.35, 1.7, kk(LCOOL, 4.2 * glow_level(b['i'], t))))
    b = BUNKS[3]
    lx, ly, lz = b['rl']
    Ls.append(spot_rect((lx, ly - 0.02, lz - 0.01), (0.0, -0.55, -1.0), 0.06, kk(LWARMW, 16.0 * rl_level(t)), 2.0))   # 11 reading light
    Ls.append(facing((0.55, 7.7, CEIL - 0.03), (0, 0, -1), 0.6, 1.6, kk(LCOOL, 4.0)))             # 12 stair room
    Ls.append(facing((0.0, 8.4, zc_of(0.0) - 0.08), (0, -0.2, -1), 1.6, 1.6, kk(LCOOL, 1.2)))     # 13 crown landing
    Ls.append(facing((-8.0, 5.0, 3.0), (1, 0, -0.1), 6.0, 5.0, kk(LFILL, 0.6)))                   # 14 west fill (x-ray side)
    Ls.append(facing((0.0, 5.6, 1.6), (0, -1, 0), 4.0, 2.0, kk(LFILL, 0.45)))                     # 15 cabin fill toward the cut
    Ls.append(facing((0.2, 8.0, 3.05), (-1, 0, 0.1), 0.6, 2.6, kk(LFILL, 3.2)))                    # 16 into the west lockers
    Ls.append(facing((-0.55, 6.2, 1.2), (0, 1, 0.1), 0.9, 1.8, kk(LFILL, 2.2)))                    # 17 into the closet and onto the door wall
    return Ls


BLENDER = dict(
    exposure=-0.80,
    persistent=False,
    look='AgX - Medium High Contrast',
    separate=[],
    glass=[],
    translucent={'curtain': 0.35},
    fill_lights=[0, 1, 2, 3, 4, 12, 13, 14, 15, 16, 17],
    bake_px={},
    shutter=0.25,
    geo_bevel=0.004,
    geo_bevel_skip=('skin', 'lining', 'sec', 'floor', 'cslab', 'cap', 'cove', 'bulk', 'px', 'att', 'slp', 'pr', 'plane', 'cl',
                    'cloudfl', '_t', 'bl', 'bf', 'pw', 'cu', 'jk', 'sl', 'strap', 'hold_bags', 'nf', 'lf', 'closet', 'dr', 'mt', 'bz'),
    transparent_bounces=16,
    mp_cuts=CUTS,
)


# ------------------------------------------------------------------------------------------- motion helpers
def land_M(t, t1, dur, off, piv, bounce=0.03):
    """Arrives from off (a vector) with an ease-in, lands at t1 with a small settle; hidden before t1 - dur."""
    if t < t1 - dur:
        return None
    off = np.array(off, float)
    if t < t1:
        u = c01((t - (t1 - dur)) / dur)
        return T(*(off * (1 - u) ** 2))
    tau = t - t1
    k = bounce * math.exp(-tau / 0.06) * math.sin(math.pi * tau / 0.10) if tau < 0.4 else 0.0
    return about(piv, S(1.0, 1.0, 1.0 - k)) if k else I4


def pop_M(t, t0, piv, dur=0.16):
    if t < t0:
        return None
    u = c01((t - t0) / dur)
    s = eob(u, 2.2) if u < 1 else 1.0
    s = max(0.02, s)
    return about(piv, S(s, s, s))


def orI(M):
    return I4 if M is None else M


def ramp(t, a, b):
    return smooth(c01((t - a) / max(1e-6, b - a)))


# ------------------------------------------------------------------------------------------- timeline
def bunk_c(b):
    return np.array([0.5 * (b['x0'] + b['x1']), 0.5 * (b['y0'] + b['y1']), PLAT + MATT])


def timeline():
    tl = Timeline(rk, FPS)
    tl.custom('_t', lambda t: (T(t, 0, 0), False))
    if REST:
        rest_poses(tl)
        return tl
    E = lambda t, name, s, kind, **kw: evd(tl, t, name, s, kind, **kw)

    # ---------------- visibility windows of whole groups
    plane_on = lambda t: 2.09 <= t < 6.20
    block_on = lambda t: not plane_on(t)
    for nm in rk.ORDER:
        if nm == 'plane':
            tl.custom(nm, lambda t: (T(*(PL(t) - PLANE_AT)), plane_on(t)))
        elif nm.startswith('cl') and nm[2:].isdigit():
            k = int(nm[2:])
            if k < 6:
                tl.custom(nm, lambda t: (I4, plane_on(t)))
    cap_piv = np.array([R_IN, 0.0, 3.2])
    tl.custom('cap', lambda t: (I4, False))

    # ---------------- hook (0-2.09): passengers and the sleeper present (a flash-forward), bunks glowing
    E(0.05, 'hook_hit', 1.0, 'hit')
    E(0.14, 'hook_blanket', 0.8, 'thud')
    E(0.20, 'hook_pop', 0.45, 'pop', f0=520)
    E(1.05, 'hook_pull', 0.7, 'cut', len=0.75)
    E(1.22, 'reveal_ding', 0.35, 'ding', note=79)
    for c in CUTS:
        E(c - 0.02, f'cut{c:.2f}', 0.55, 'cut', len=0.35)

    # ---------------- exterior (2.09-6.20)
    E(2.20, 'jet', 0.6, 'hum', dur=3.8)

    # ---------------- passengers pop in (line 3)
    pax_vis = []
    for k, f in enumerate(PAX):
        t0 = PAX_POP[k]
        E(t0 + 0.06, f'pax{k}', 0.45, 'pop', f0=300 + 40 * k)
    # ---------------- closet door (line 4)
    cx0 = CLOS[0]
    cpiv = np.array([cx0, PART_Y - 0.035, 0.0])

    def closet_M(t):
        a0, a1, a2, a3 = CLOSET_T
        if t < a0 or t > a3 + 0.3:
            return I4, True
        if t < a1:
            u = eoc((t - a0) / (a1 - a0))
        elif t < a2:
            u = 1.0
        elif t < a3:
            u = 1 - (smooth((t - a2) / (a3 - a2)))
        else:
            tau = t - a3
            return about(cpiv, R('z', math.radians(-1.2 * math.exp(-tau / 0.05) * math.sin(tau * 40)))), True
        return about(cpiv, R('z', math.radians(-100 * u))), True
    tl.custom('cldoor', closet_M)
    E(CLOSET_T[0] + 0.05, 'closet_open', 0.5, 'swish')
    E(CLOSET_T[1], 'closet_pop', 0.4, 'pop', f0=420)
    E(CLOSET_T[3], 'closet_shut', 0.6, 'clack')

    # ---------------- keypad, the crew door, the stair
    for q, tk in enumerate(DOOR_T['keys']):
        E(tk, f'key{q}', 0.5, 'bip')
    E(DOOR_T['click'], 'unlock', 0.7, 'click')
    dpiv = np.array([DOOR[1], PART_Y - 0.035, 0.0])

    def door_M(t):
        o0, o1 = DOOR_T['open0'], DOOR_T['open1']
        if t < o0:
            return I4, True
        if t > 30.0:
            return I4, True
        u = eoc(c01((t - o0) / (o1 - o0)))
        k = 0.0
        if t > o1:
            tau = t - o1
            k = 2.0 * math.exp(-tau / 0.08) * math.sin(tau * 30)
        return about(dpiv, R('z', math.radians(98 * u + k))), True
    tl.custom('door', door_M)
    E(DOOR_T['open0'] + 0.08, 'door_open', 0.7, 'swish')
    E(DOOR_T['open1'], 'door_stop', 0.5, 'clunk')
    E(DOOR_T['open1'] + 0.15, 'stair_reveal', 0.4, 'ding', note=76)

    # ---------------- the x-ray (Blender wipes the west skin; here: sounds)
    E(XRAY_LO[0], 'xray_lo', 0.7, 'swish')
    E(XRAY_HI[0] - 0.05, 'xray_riser', 0.6, 'riser', len=1.6)
    E(XRAY_HI[0], 'xray_hi', 0.6, 'swish')
    E(19.90, 'crown_hit', 0.9, 'hit')
    E(19.95, 'crown_ding', 0.45, 'ding', note=81)

    # ---------------- money shot: glows, blankets, pillows (bunks 0 and 3: blankets come with their sleepers later)
    for b in BUNKS:
        i = b['i']
        E(GLOW_T[i] + 0.02, f'glow{i}', 0.5, 'pop', f0=380 + 60 * i)
        piv = bunk_c(b)

        def blk(t, i=i, piv=piv):
            if t < 2.09:
                if i == 4:                                  # the hook: the blanket drops on at the lens
                    M = land_M(t, 0.14, 0.34, (0.0, -0.10, 0.75), piv)
                    return orI(M), M is not None
                return I4, i not in (0, 3)
            M = land_M(t, BLK_T[i], 0.36, (0.0, 0.0, 0.55), piv)
            if M is None:
                return I4, False
            return M, True
        if i not in (0, 3):
            tl.custom(f'bl{i}', blk)
            E(BLK_T[i], f'blk{i}', 0.45, 'swish')
        else:
            def bf(t, i=i, piv=piv):
                if t < BLK_T[i] - 0.36:
                    return I4, False
                if t >= 32.87:
                    return I4, False
                M = land_M(t, BLK_T[i], 0.36, (0.0, 0.0, 0.55), piv)
                return (M if M is not None else I4), M is not None
            tl.custom(f'bf{i}', bf)
            E(BLK_T[i], f'blk{i}', 0.45, 'swish')
            tl.custom(f'bl{i}', lambda t, i=i: (I4, (t < 2.09) or (t >= 32.87)))
        ppiv = np.array([piv[0], b['y1'] - 0.3, PLAT + MATT + 0.06])
        def pwf(t, i=i, ppiv=ppiv):
            if t < 2.09:
                return I4, True
            return orI(pop_M(t, BLK_T[i] + 0.12, ppiv)), t >= BLK_T[i] + 0.12
        tl.custom(f'pw{i}', pwf)
        E(BLK_T[i] + 0.14, f'pw{i}', 0.3, 'pop', f0=600 + 50 * i)

    # ---------------- lockers: doors flip open (hinged at the top along the aisle edge), bags pop in, they close
    for q, L in enumerate(LOCKERS):
        side = L['side']
        piv = np.array([L['xi'], 0.0, 3.44])
        d0 = 0.05 * q

        def lk(t, piv=piv, side=side, d0=d0):
            a0, a1, a2, a3 = (v + d0 for v in LOCK_T)
            if t < a0 or t > 35.4:
                return I4, True
            if t < a1:
                u = eoc((t - a0) / (a1 - a0))
            else:
                u = 1.0
            return about(piv, R('y', side * math.radians(80 * u))), True
        if side < 0:
            tl.custom(L['nm'], lk)
        fp = np.array([0.5 * (L['x0'] + L['x1']), 0.5 * (L['y0'] + L['y1']), 2.9])
        tl.custom(f'lf{q}', lambda t, fp=fp, q=q: ((I4 if t < 2.09 else orI(pop_M(t, LOCK_T[1] + 0.06 * q, fp, 0.18))),
                                                  t < 2.09 or t >= LOCK_T[1] + 0.06 * q))
        if q < 3:
            E(LOCK_T[1] + 0.06 * q + 0.04, f'lf{q}', 0.4, 'pop', f0=480 + 70 * q)
    E(LOCK_T[0] + 0.05, 'lock_open', 0.55, 'swish')
    E(LOCK_T[1] + 0.02, 'lock_stop', 0.5, 'clack')

    # ---------------- drawers slide out and back (all six, staggered)
    for b in BUNKS:
        i = b['i']; side = b['side']
        d0 = 0.06 * (i % 3)

        def dr(t, side=side, d0=d0):
            a0, a1, a2, a3 = (v + d0 for v in DRW_T)
            if t < a0 or t > a3 + 0.3:
                return I4, True
            if t < a1:
                u = eoc((t - a0) / (a1 - a0))
            elif t < a2:
                u = 1.0
            elif t < a3:
                u = 1 - smooth((t - a2) / (a3 - a2))
            else:
                return I4, True
            return T(-side * 0.42 * u, 0, 0), True
        tl.custom(f'dr{i}', dr)
    E(DRW_T[0] + 0.05, 'drawer_out', 0.6, 'zip')
    E(DRW_T[3] + 0.12, 'drawer_in', 0.6, 'clunk')

    # ---------------- jackets on hooks, slippers
    for k in range(5):
        piv = np.array([JK_X[k], LEN - 0.1, 3.55])
        tl.custom(f'jk{k}', lambda t, k=k, piv=piv: ((I4 if t < 2.09 else orI(pop_M(t, HOOK_T[k], piv, 0.2))), t < 2.09 or t >= HOOK_T[k]))
        E(HOOK_T[k] + 0.05, f'jk{k}', 0.45, 'pop', f0=440 + 80 * k)
    for k in range(2):
        piv = np.array([(-0.70, -0.30)[k], LEN - 0.32, CROWN])
        tl.custom(f'sl{k}', lambda t, k=k, piv=piv: ((I4 if t < 2.09 else orI(land_M(t, SLIP_T[k], 0.25, (0, 0, 0.5), piv))),
                                                     t < 2.09 or t >= SLIP_T[k] - 0.25))
        E(SLIP_T[k], f'sl{k}', 0.35, 'pip')

    # ---------------- the tour of E1 (bunk 3)
    b = BUNKS[3]
    piv = bunk_c(b)
    def mt3(t):
        if t < 28.27:
            return I4, True
        M = land_M(t, MATT_T, 0.32, (0, 0, 0.5), piv)
        return orI(M), M is not None
    tl.custom('mt3', mt3)
    E(MATT_T, 'mattress', 0.7, 'thud')
    rail_piv = np.array([b['xi'], b['y1'] - 0.03, 0.0])

    def curtain(i, b):
        piv = np.array([b['xi'], b['y0'] + 0.03, 0.0])

        def f(t):
            s_open = 0.14                                   # bunched at the head end
            if REST:
                return about(piv, S(1, s_open, 1)), True
            if t < 2.09:
                s = s_open
            elif i == 3 and t >= 28.27:
                a0, a1, a2, a3 = CURT_T
                if t < a0:
                    s = s_open
                elif t < a1:
                    s = s_open + (1 - s_open) * smooth((t - a0) / (a1 - a0))
                elif t < a2:
                    s = 1.0
                elif t < a3:
                    s = 1 - (1 - s_open) * smooth((t - a2) / (a3 - a2))
                else:
                    s = s_open
            else:
                s = s_open
            return about(piv, S(1, s, 1)), True
        return f
    for bb in BUNKS:
        tl.custom(f'cu{bb["i"]}', curtain(bb['i'], bb))
    E(CURT_T[0] + 0.05, 'curtain_shut', 0.5, 'swish')
    E(CURT_T[2] + 0.05, 'curtain_open', 0.5, 'swish')
    E(RL_T, 'reading_light', 0.7, 'click')
    vp = np.array(b['vent'])
    tl.custom('vn3', lambda t: (about(vp + np.array([0, 0, 0.02]), R('z', 2.4 * ramp(t, *VENT_T))) @ about(vp, R('x', 0.35 * ramp(t, *VENT_T))), True))
    E(VENT_T[0] + 0.05, 'vent_twist', 0.5, 'ratchet')
    E(VENT_T[0] + 0.15, 'breeze', 0.45, 'swish')
    vpos = np.array(b['vent'])
    for k in range(10):
        def bz(t, k=k):
            t0 = VENT_T[0] + 0.08 * k
            u = (t - t0) / 0.9
            if u < 0 or u > 1:
                return I4, False
            ang = 2.4 * k
            d = np.array([0.08 * math.cos(ang) * u, 0.32 * u * u + 0.04 * math.sin(ang) * u, -0.70 * u + 0.18 * u * u])
            sc_ = 1.0 - 0.6 * u
            return T(*d) @ about(vpos, S(sc_, sc_, sc_)), True
        tl.custom(f'bz{k}', bz)
    npp = np.array(b['np'])
    tl.custom('nf3', lambda t: ((I4 if (t < 2.09) else orI(pop_M(t, NET_T[0], npp, 0.2))), t < 2.09 or t >= NET_T[0]))
    E(NET_T[0] + 0.05, 'net_fill', 0.4, 'pop', f0=700)
    cpv = np.array(b['cubby'])

    def cub(t):
        if t < CUB_T[0] - 0.4 or t > CUB_T[1] + 0.2:
            return I4, True
        u = ramp(t, CUB_T[0] - 0.40, CUB_T[0] - 0.15) - ramp(t, CUB_T[0], CUB_T[1])
        return about(cpv, R('x', math.radians(-95 * u))), True
    tl.custom('cf3', cub)
    E(CUB_T[1], 'cubby', 0.6, 'clack')
    E(DING_T, 'tour_ding', 0.55, 'ding', note=84)
    # the strap swings over and buckles (from the east side, over the sleeper)
    spv = np.array([b['x0'] - 0.01, 0.5 * (b['y0'] + b['y1']) + 0.28, PLAT + MATT])
    tl.custom('strap', lambda t: (about(spv, R('y', math.radians(-90 * (1 - eoc(ramp(t, *STRAP_T)))))), t >= STRAP_T[0]))
    E(STRAP_T[0] + 0.1, 'strap_swish', 0.4, 'swish')
    E(STRAP_T[1], 'strap_click', 0.8, 'click')
    E(STRAP_T[1] + 0.06, 'strap_tink', 0.4, 'tink')

    # ---------------- payoff and final
    E(PAYOFF, 'payoff_hit', 1.0, 'hit')
    E(PAYOFF + 0.25, 'payoff_ding', 0.4, 'ding', note=79)
    E(FINAL_T + 0.05, 'final_hit', 0.5, 'deep')

    # ---------------- the breeze particles from the vent (cards drifting down), hidden otherwise
    people(tl)
    for q in range(8):
        pass
    return tl


def rest_poses(tl):
    for f in PAX:
        f.animate(tl)
    ATT.animate(tl, visible=False)
    SLP.animate(tl, M=lying_M(SLP, BUNKS[0]), pose=LIE)
    hide_limbs(tl, 'slp', lambda t: True)
    tl.custom('bl0', lambda t: (I4, True)); tl.custom('bf0', lambda t: (I4, False))
    tl.custom('bl3', lambda t: (I4, False)); tl.custom('bf3', lambda t: (I4, True))
    tl.custom('strap', lambda t: (I4, False))
    tl.custom('plane', lambda t: (I4, False))
    for k in range(6):
        tl.custom(f'cl{k}', lambda t: (I4, False))
    for bb in BUNKS:
        piv = np.array([bb['xi'], bb['y0'] + 0.03, 0.0])
        tl.custom(f'cu{bb["i"]}', lambda t, piv=piv: (about(piv, S(1, 0.14, 1)), True))


# ------------------------------------------------------------------------------------------- people motion
def stand_idle(t, look_=0.0):
    p = dict(fg.POSES['stand'])
    p['elbow_l'] = 22; p['elbow_r'] = 22; p['sh_l_out'] = 7; p['sh_r_out'] = 7
    p['neck_turn'] = look_
    p['sh_l'] = 4 + 2 * math.sin(t * 1.3); p['sh_r'] = 4 + 2 * math.sin(t * 1.1 + 1)
    return p


ATT_WALK1 = [(6.20, (1.12, 1.05, 0.0)), (8.10, (1.12, 4.25, 0.0))]           # up the aisle, then stops
ATT_WALK2 = [(9.55, (1.12, 4.90, 0.0)), (11.40, (0.05, 5.95, -20.0)), (12.0, (-0.22, 6.12, 0.0))]


def att_state(t):
    """(pose, M, visible) for the attendant."""
    if t < 6.20:
        return 'stand', None, False
    if t < 9.53:                                       # line 3: walks the aisle, stops, glances at the full suites
        pf, af = WALK1
        x, y, yaw = af(t)
        p = pf(t)
        if t > 8.15:
            p = fg.lerp_pose(p, stand_idle(t, 0.0), 1.0)
            p['neck_turn'] = 38 * ramp(t, 8.2, 8.6) - 30 * ramp(t, 8.9, 9.3)
            p['spine_twist'] = 10 * ramp(t, 8.2, 8.6) - 8 * ramp(t, 8.9, 9.3)
        return p, ATT.root(p, (x, y, yaw)), True
    if t < 12.10:                                      # walks to the door
        pf, af = WALK2
        x, y, yaw = af(t)
        p = pf(t)
        if t > 10.6 and t < 11.4:
            p = dict(p); p['neck_turn'] = -25 * math.sin(math.pi * c01((t - 10.6) / 0.8))
        return p, ATT.root(p, (x, y, yaw)), True
    if t < 15.94:                                      # taps the keypad (the right hand touches it), steps back
        p = stand_idle(t, 0.0)
        reach = ramp(t, 12.15, 12.38) * (1 - ramp(t, 13.05, 13.35))
        tap = 4.0 * math.sin(max(0.0, t - 12.38) * 2 * math.pi / 0.16) if 12.38 < t < 12.98 else 0.0
        p['sh_r'] = 4 + (58 + tap) * reach; p['elbow_r'] = 8 + 38 * reach; p['sh_r_out'] = 5 - 12 * reach
        p['neck'] = 10 * reach
        x = -0.22 - 0.12 * ramp(t, 13.3, 13.7)
        return p, ATT.root(p, (x, 6.12 - 0.08 * ramp(t, 13.3, 13.7), 0.0)), True
    if t < 19.88:                                      # climbs the stair (a real stair climb, hands on the rails)
        return climb_state(t)
    if t < 23.83:                                      # money shot: the bunks alone (she is already through)
        return 'stand', None, False
    if t < 32.87:
        return 'stand', None, False
    # lying in E1 under the blanket
    return LIE, lying_M(ATT, BUNKS[3]), True


WALK1 = WALK2 = WALK3 = None


def climb_state(t):
    rise = CROWN / N_RISE
    run = (STAIR_Y1 - STAIR_Y0) / (N_RISE - 1)
    t0, t1 = 16.05, 19.55
    u = c01((t - t0) / (t1 - t0))
    steps = u * (N_RISE + 0.6)
    k = int(steps); ph_ = steps - k
    z = rise * min(N_RISE, k + smooth(c01(ph_ / 0.7)))
    y = STAIR_Y0 - 0.25 + run * min(N_RISE - 0.2, k + smooth(c01(ph_ / 0.7))) * 0.98
    side = 'r' if k % 2 == 0 else 'l'
    o = 'l' if side == 'r' else 'r'
    lift = math.sin(math.pi * c01(ph_ / 0.85))
    p = dict(spine=18, neck=-8)
    p[f'hip_{side}'] = 30 + 45 * lift; p[f'knee_{side}'] = 35 + 60 * lift; p[f'ankle_{side}'] = 10
    p[f'hip_{o}'] = 18 - 10 * lift; p[f'knee_{o}'] = 22 - 12 * lift; p[f'ankle_{o}'] = 8
    for s_, sg in (('l', -1), ('r', 1)):                 # hands on the rails, forward and slightly out
        p[f'sh_{s_}'] = 52 + 10 * (lift if s_ == o else -lift)
        p[f'sh_{s_}_out'] = 14
        p[f'elbow_{s_}'] = 30
    x = 0.5 * (STX[0] + STX[1])
    pf = p
    M = T(0, 0, z) @ ATT.root(pf, (x, y, 0.0), floor=0.0)
    return pf, M, True


def slp_state(t):
    if t < 2.09:
        return LIE, lying_M(SLP, BUNKS[0]), True
    if t >= 32.87:
        return LIE, lying_M(SLP, BUNKS[0]), True
    return LIE, lying_M(SLP, BUNKS[0]), False


def people(tl):
    global WALK1, WALK2
    WALK1 = fg.walk(ATT_WALK1, ATT)
    WALK2 = fg.walk(ATT_WALK2, ATT)
    global WALK3
    WALK3 = fg.walk([(19.88, (-0.12, 4.55, 180.0)), (23.83, (-0.12, 1.30, 180.0))], ATT)
    for k, f in enumerate(PAX):
        t0 = PAX_POP[k]
        # visible in the hook (the flash-forward), hidden from 2.09 until they pop in
        f.animate(tl, visible=lambda t, t0=t0: (t < 2.09) or (t >= t0))
        # pop scale on the pelvis-level: Figure.animate's pop works from the feet; we use our own scale via M
    cache = {}

    def st(t):
        if t not in cache:
            if len(cache) > 64:
                cache.clear()
            cache[t] = att_state(t)
        return cache[t]
    ATT.animate(tl, pose=lambda t: st(t)[0], M=lambda t: st(t)[1] if st(t)[1] is not None else ATT.build_root,
                visible=lambda t: st(t)[2])
    SLP.animate(tl, pose=LIE, M=lambda t: slp_state(t)[1], visible=lambda t: slp_state(t)[2])
    hide_limbs(tl, 'att', lambda t: t >= 32.87)
    hide_limbs(tl, 'slp', lambda t: True)


LIMBS = ('uarm_l', 'farm_l', 'uarm_r', 'farm_r', 'thigh_l', 'shin_l', 'foot_l', 'thigh_r', 'shin_r', 'foot_r', 'pelvis', 'torso')


def hide_limbs(tl, inst, when):
    for sg in LIMBS:
        nm = f'{inst}_{sg}'
        f0 = tl.anims[nm]
        tl.anims[nm] = (lambda t, f0=f0: (f0(t)[0], bool(f0(t)[1]) and not when(t)))
    # passengers' heads turn a little while they watch (alive, not frozen)


def music_cfg():
    M = dict(drop_at=0, chords=[[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62]],
             roots=[45, 41, 43, 40], pluck_bars='all', riser=False, mute=[[PAYOFF - 0.25, PAYOFF]])
    return dict(bpm=BPM, MUSIC=M)


# ------------------------------------------------------------------------------------------- Blender shading (world_hook)
def _nodes(m):
    nt = m.node_tree
    return nt, nt.nodes, nt.links


def _key(sock, fn, nfr, fps, eps=1e-4):
    """Key fn per frame, wherever it changes, holding steady stretches exactly (no drift between sparse keys)."""
    v = [float(fn(f / fps)) for f in range(nfr)]
    for f in range(nfr):
        if f in (0, nfr - 1) or abs(v[f] - v[f - 1]) > eps or abs(v[f] - v[f + 1]) > eps:
            sock.default_value = v[f]
            sock.keyframe_insert('default_value', frame=f + 1)


def _wipe(m, axis, edge_fn, soft, nfr, fps, sign=1.0):
    """Material m becomes transparent where sign * (position[axis] - edge(t)) < 0 (a soft wipe)."""
    nt, N, L = _nodes(m)
    out = next(n for n in N if n.type == 'OUTPUT_MATERIAL')
    lk = out.inputs['Surface'].links
    if not lk:
        return
    src = lk[0].from_socket
    geo = N.new('ShaderNodeNewGeometry')
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'], sep.inputs[0])
    val = N.new('ShaderNodeValue')
    sub = N.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'
    L.new(sep.outputs['XYZ'.index(axis)], sub.inputs[0]); L.new(val.outputs[0], sub.inputs[1])
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = sign / soft; mul.use_clamp = True
    L.new(sub.outputs[0], mul.inputs[0])
    tr = N.new('ShaderNodeBsdfTransparent')
    mx = N.new('ShaderNodeMixShader')
    L.new(mul.outputs[0], mx.inputs['Fac']); L.new(tr.outputs['BSDF'], mx.inputs[1]); L.new(src, mx.inputs[2])
    L.new(mx.outputs['Shader'], out.inputs['Surface'])
    _key(val.outputs[0], edge_fn, nfr, fps)


def _emis(m, fn, nfr, fps, strength, col):
    nt, N, L = _nodes(m)
    bs = next((n for n in N if n.type == 'BSDF_PRINCIPLED'), None)
    if bs is None:
        return
    bs.inputs['Emission Color'].default_value = (*col, 1.0)
    _key(bs.inputs['Emission Strength'], lambda t: strength * fn(t), nfr, fps)


def _screen(m, k):
    """Suite screen: a soft abstract gradient (no images, no text)."""
    nt, N, L = _nodes(m)
    bs = next((n for n in N if n.type == 'BSDF_PRINCIPLED'), None)
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sep.inputs[0])
    ramp_ = N.new('ShaderNodeValToRGB')
    cols = [((0.55, 0.72, 0.92), (0.80, 0.88, 0.96)), ((0.62, 0.80, 0.78), (0.90, 0.92, 0.86)), ((0.70, 0.72, 0.92), (0.95, 0.86, 0.84))][k % 3]
    ramp_.color_ramp.elements[0].color = (*cols[0], 1); ramp_.color_ramp.elements[1].color = (*cols[1], 1)
    L.new(sep.outputs['Z' if k % 2 else 'X'], ramp_.inputs['Fac'])
    L.new(ramp_.outputs['Color'], bs.inputs['Emission Color']); L.new(ramp_.outputs['Color'], bs.inputs['Base Color'])
    bs.inputs['Emission Strength'].default_value = 1.6


def _cloud_floor(m, nfr, fps):
    nt, N, L = _nodes(m)
    bs = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping')
    L.new(tc.outputs['Object'], mp.inputs['Vector'])
    mp.inputs['Scale'].default_value = (0.018, 0.018, 0.018)
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.6; nz.inputs['Detail'].default_value = 8.0
    nz.inputs['Roughness'].default_value = 0.62
    L.new(mp.outputs['Vector'], nz.inputs['Vector'])
    cr = N.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].position = 0.38; cr.color_ramp.elements[0].color = (0.50, 0.62, 0.80, 1)
    cr.color_ramp.elements[1].position = 0.62; cr.color_ramp.elements[1].color = (0.97, 0.98, 1.0, 1)
    L.new(nz.outputs['Fac'], cr.inputs['Fac']); L.new(cr.outputs['Color'], bs.inputs['Base Color'])
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.6
    L.new(nz.outputs['Fac'], bump.inputs['Height']); L.new(bump.outputs['Normal'], bs.inputs['Normal'])
    bs.inputs['Roughness'].default_value = 1.0


def world_hook(bpy, sc, world):
    """Blender only: HDRI sky (rotating during the flight shots: the sun arcs), x-ray wipes, glows, screens, exposure."""
    fps = sc.render.fps
    nfr = sc.frame_end
    if sc.camera is not None:
        sc.camera.data.clip_end = 6000.0
    rot_node = None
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
        nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
        nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
        # camera rays see a slightly bluer sky; surfaces get the neutral light
        lp = nt.nodes.new('ShaderNodeLightPath')
        sky = nt.nodes.new('ShaderNodeMix'); sky.data_type = 'RGBA'; sky.blend_type = 'MULTIPLY'
        sky.inputs['Factor'].default_value = 1.0; sky.inputs[7].default_value = (0.92, 0.95, 1.0, 1.0)
        nt.links.new(env.outputs['Color'], sky.inputs[6])
        cam = nt.nodes.new('ShaderNodeMix'); cam.data_type = 'RGBA'
        nt.links.new(lp.outputs['Is Camera Ray'], cam.inputs['Factor'])
        nt.links.new(env.outputs['Color'], cam.inputs[6]); nt.links.new(sky.outputs[2], cam.inputs[7])
        geo = nt.nodes.new('ShaderNodeTexCoord'); sepz = nt.nodes.new('ShaderNodeSeparateXYZ')
        nt.links.new(geo.outputs['Generated'], sepz.inputs[0])
        grad = nt.nodes.new('ShaderNodeValToRGB')
        grad.color_ramp.elements[0].position = 0.0; grad.color_ramp.elements[0].color = (0.78, 0.87, 0.98, 1)
        grad.color_ramp.elements[1].position = 0.6; grad.color_ramp.elements[1].color = (0.36, 0.56, 0.88, 1)
        nt.links.new(sepz.outputs['Z'], grad.inputs['Fac'])
        clean = nt.nodes.new('ShaderNodeMix'); clean.data_type = 'RGBA'; clean.inputs['Factor'].default_value = 0.65
        nt.links.new(cam.outputs[2], clean.inputs[6]); nt.links.new(grad.outputs['Color'], clean.inputs[7])
        both = nt.nodes.new('ShaderNodeMix'); both.data_type = 'RGBA'
        nt.links.new(lp.outputs['Is Camera Ray'], both.inputs['Factor'])
        nt.links.new(cam.outputs[2], both.inputs[6]); nt.links.new(clean.outputs[2], both.inputs[7])
        nt.links.new(both.outputs[2], bg.inputs['Color'])
        bg.inputs['Strength'].default_value = float(os.environ.get('CR_HDRI', '1.3'))
        rot_node = mp
        # the sun arcs across the sky during the flight (line 2): rotate the sky about z
        for f in range(nfr):
            t = f / fps
            r = math.radians(40.0 + (60.0 * ramp(t, 2.09, 4.02) + 110.0 * ramp(t, 4.02, 6.2) if 2.09 <= t < 6.2 else 0.0))
            mp.inputs['Rotation'].default_value = (0.0, 0.0, r)
            mp.inputs['Rotation'].keyframe_insert('default_value', frame=f + 1)
    # x-ray wipes

    def lo_edge(t):
        if REST:
            return 20.0 if os.environ.get('ROOM_XRAY') == '1' else -20.0
        if t < XRAY_LO[0]:
            return -20.0
        if t < FINAL_T - 0.01 and t >= 19.87:
            return -20.0
        if t >= FINAL_T - 0.01:
            return 20.0
        return -0.6 + (LEN + 1.2) * ramp(t, *XRAY_LO)

    def hi_edge(t):
        if REST:
            return 20.0 if os.environ.get('ROOM_XRAY') == '1' else -20.0
        if t < XRAY_HI[0]:
            return -20.0
        if t < FINAL_T - 0.01 and t >= 19.87:
            return -20.0
        if t >= FINAL_T - 0.01:
            return 20.0
        return -0.6 + (LEN + 1.2) * ramp(t, *XRAY_HI)
    # a material is see-through where y < edge (the wipe runs south to north)
    for nm in FADE_W_LO:
        m = bpy.data.materials.get(nm)
        if m is not None:
            _wipe(m, 'Y', lo_edge, 0.5, nfr, fps, sign=1.0)
    for nm in FADE_W_HI:
        m = bpy.data.materials.get(nm)
        if m is not None:
            _wipe(m, 'Y', hi_edge, 0.5, nfr, fps, sign=1.0)
    # bunk glow strips, the reading light, the keypad
    for i in range(6):
        m = bpy.data.materials.get(f'bglow{i}')
        if m is not None:
            _emis(m, lambda t, i=i: glow_level(i, t), nfr, fps, 7.0, (1.0, 0.98, 0.95))
    m = bpy.data.materials.get('rlight')
    if m is not None:
        _emis(m, rl_level, nfr, fps, 22.0, (1.0, 0.97, 0.92))
    m = bpy.data.materials.get('keyb')
    if m is not None:
        _emis(m, lambda t: 0.0 if REST else (0.4 + 0.8 * max([math.exp(-max(0, t - tk) / 0.12) * (t >= tk) for tk in DOOR_T['keys']] + [0.0])
                                            if 11.0 < t < 16 else 0.4), nfr, fps, 1.2, (0.85, 0.95, 1.0))
    for k in range(8):
        m = bpy.data.materials.get(f'scr{k}')
        if m is not None:
            _screen(m, k)
    m = bpy.data.materials.get('cloudfl')
    if m is not None:
        _cloud_floor(m, nfr, fps)
    base = BLENDER['exposure']
    for f in range(nfr):
        t = f / fps
        sc.view_settings.exposure = base + exposure_extra(t)
        sc.keyframe_insert(data_path='view_settings.exposure', frame=f + 1)


EXPO = [(15.94, 19.88, 0.22), (26.75, 28.27, 0.40), (10.78, 12.10, 0.30), (13.62, 15.94, 0.35), (23.83, 25.32, 0.30), (6.20, 9.53, 0.12)]                                         # (t0, t1, extra EV) per shot, tuned on look tests


def exposure_extra(t):
    if REST:
        return 0.0
    for a, b, v in EXPO:
        if a <= t < b:
            return v
    return 0.0


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(out, exist_ok=True)
    build()
    rk.write_scene(os.path.join(out, 'scene.bin'))
    timeline().export(DUR, camera, lights, out, subframes=int(os.environ.get('ROOM_SUB', '1')))
    json.dump(music_cfg(), open(os.path.join(out, 'music.json'), 'w'))
