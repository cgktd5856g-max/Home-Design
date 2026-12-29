"""They Could Not Cut the Tree Down, So They Built Around It (E1): an explainer told with no words. 40 s, realism kit.

Frame 1: a big old tree alone on a lawn, a man in rear 3/4 looking up at it. By 0.28 s a white floor-slab section slams
down by the lens and stops short of the trunk, leaving a ring of space. Why the gap? An x-ray scan ring sweeps out from
the trunk and peels the lawn away: the roots spread wide just under the grass. A translucent "normal" slab drops onto
them: the roots flash coral, the slab cracks and the tree leans. Rewind. Screw piles twist down BETWEEN the roots, and
the slab settles on the piles, floating clear of the roots, with a ring gap round the trunk. The lawn scans back. The
walls, the big glass and the curved atrium panes land; black rubber collars ring the trunk at the floor and the roof.
A gust: the crown sways and the collars flex. Inside, the living room builds round the tree: an oak floor, a round
bench with packed drawers, a storage wall of packed cubbies and baskets, a sofa and rug, a kitchen run with open
shelves and a pantry. The man walks in, sits on the bench and leans back to look up the trunk. Lights on. A drifting
wide of the house with the crown rising from its middle.

    ROOM_REST=1 python3 ../../pipeline/run.py project.py <workdir> probe 0.5,1.5,...   # finished house, station start poses
    ROOM_REST=1 ROOM_END=1 ...                                                         # station end poses
Units: metres. x = east, y = north, z = up. The trunk stands at (0, 0) on a lawn at z = 0.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'pipeline'))
import roomkit as rk
from roomkit import (srgb, mat, add, box, grid_tris, lathe, rprof, tube, ellipsoid, rbox, T, S, R, about, xform,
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
BLENDER_RUN = 'bpy' in sys.modules

FPS = 25
DUR = 30.0 if REST else 40.0
TEND = 39.6                                      # the finished state (used for the rest probes)
BPM = 120.0
CAPTIONS = []                                    # no on-screen text
I4 = np.eye(4)

# ------------------------------------------------------------------------------------------- layout
HX, HY = 5.5, 3.8                                # house half extents (x -5.5..5.5, y -3.8..3.8)
ZSB, ZSL = 0.20, 0.45                            # slab bottom / top (the slab floats on piles above the lawn)
ZF = 0.48                                        # oak floor top
ZC = 3.18                                        # ceiling underside
ZR = 3.42                                        # roof top
WT = 0.20                                        # wall thickness
RH = 1.32                                        # slab hole radius (the ring gap round the trunk)
RA = 1.62                                        # atrium glass radius
ROC = 1.62                                       # roof opening radius
RB0, RB1, ZBS = 1.70, 2.26, ZF + 0.44            # round bench inner / outer radius, seat top
PIT_R, PIT_Z = 6.8, -0.45                        # the x-ray pit (radius, floor)
NB = 12                                          # bench facets
SUN_AZ, SUN_EL = 225.0, 48.0                     # sun from the south-west (deg east of north, elevation)
_sd = np.array([math.sin(math.radians(SUN_AZ)) * math.cos(math.radians(SUN_EL)),
                math.cos(math.radians(SUN_AZ)) * math.cos(math.radians(SUN_EL)), math.sin(math.radians(SUN_EL))])
SUN_DIR = -_sd
HDRI = 'kloofendal_48d_partly_cloudy_puresky'
TREE_ID = 'island_tree_01'
TREE_XY, TREE_Z = 2.5, 3.6                       # model scale across and up (Blender stretches the model up in world_hook)
TREE_AT = (0.36, -0.26, 0.0)                     # puts the model's trunk over (0, 0)
SWAY_P = np.array([0.0, 0.0, -1.6])              # the sway pivot (below ground, so the collar moves a few cm)
EXT_BOOST = float(os.environ.get('TR_EXT', '0.0'))

ROOT_TH = [22, 67, 112, 157, 202, 247, 292, 337]  # main root bearings (deg from +x, counter-clockwise)
PILES = ([(2.6 * math.cos(math.radians(a)), 2.6 * math.sin(math.radians(a))) for a in (44.5, 89.5, 134.5, 179.5, 224.5, 269.5, 314.5, 359.5)]
         + [(5.1, 3.4), (-5.1, 3.4), (-5.1, -3.4), (5.1, -3.4), (0.0, 3.45), (0.0, -3.45), (5.15, 0.0), (-5.15, 0.0)])


# ------------------------------------------------------------------------------------------- materials
def materials():
    mat('lawn', tex=3, col=srgb(122, 168, 86), p=(0.10,))
    mat('sky', col=(0, 0, 0), emis=(0.80, 0.88, 1.0))
    mat('sand', tex=3, col=srgb(232, 214, 180), p=(0.07,))
    mat('sand_top', tex=3, col=srgb(214, 190, 150), p=(0.08,))
    mat('base', col=srgb(236, 236, 234))
    mat('mark', col=srgb(250, 250, 248), rough=0.8)
    mat('peg', col=srgb(214, 216, 218), rough=0.6)
    mat('pile_paint', col=srgb(146, 176, 150), rough=0.45, f0=0.04, glossy=True)
    mat('root', tex=3, col=srgb(128, 94, 70), rough=0.8, p=(0.10,))
    mat('root_hot', col=srgb(236, 120, 104), rough=0.6, emis=(0.35, 0.10, 0.08))
    mat('bark', tex=3, col=srgb(168, 160, 150), p=(0.12,))
    mat('ghost', col=srgb(244, 246, 248), rough=0.4)
    mat('crack', col=srgb(70, 72, 78), rough=0.6)
    mat('scan', col=(0, 0, 0), emis=(2.2, 3.0, 3.4))
    mat('slab', col=srgb(228, 228, 226), rough=0.7)
    mat('steel', col=srgb(196, 200, 206), rough=0.32, metal=1)
    mat('cap', col=srgb(170, 174, 180), rough=0.4, metal=1)
    mat('render', col=srgb(244, 244, 242), rough=0.7)
    mat('wall_in', col=srgb(247, 247, 246), rough=0.6)
    mat('ceiling', col=srgb(248, 248, 247))
    mat('floor', tex=1, col=srgb(224, 202, 170), col2=srgb(206, 182, 148), rough=0.4, f0=0.04, glossy=True, p=(0.19, 1.5))
    wood_mats('oak', srgb(220, 194, 158), seed=3.0)
    mat('alu', col=srgb(226, 228, 230), rough=0.35, f0=0.04, glossy=True)
    mat('glass', col=srgb(236, 242, 240), rough=0.05)
    mat('rubber', col=srgb(46, 48, 52), rough=0.55, f0=0.03, glossy=True)
    mat('white_cab', col=srgb(244, 244, 242), rough=0.42)
    mat('cab_in', col=srgb(238, 238, 236))
    mat('marble', tex=11, col=srgb(242, 242, 240), col2=srgb(188, 192, 198), rough=0.25, f0=0.04, glossy=True, p=(0.45,))
    mat('chrome', col=srgb(226, 228, 232), rough=0.12, metal=1)
    mat('blackm', col=srgb(60, 60, 64), rough=0.4, f0=0.04, glossy=True)
    mat('sofa_fab', tex=6, col=srgb(222, 220, 216))
    mat('sage', tex=6, col=srgb(150, 176, 152))
    mat('cush_w', tex=3, col=srgb(246, 246, 244), rough=0.9, p=(0.04,))
    mat('rug', tex=7, col=srgb(244, 243, 240), col2=srgb(152, 178, 160), p=(0, 0.16))
    mat('slat', col=srgb(244, 244, 242), rough=0.35, f0=0.04, glossy=True)
    mat('basket', tex=5, col=srgb(206, 176, 132), p=(0, 0.012))
    mat('led', col=(0, 0, 0), emis=(7.0, 6.6, 6.0))
    mat('led_off', col=srgb(238, 238, 236))
    mat('bulb', col=(0, 0, 0), emis=(9.0, 8.2, 6.8))
    mat('shade', col=srgb(246, 244, 240), rough=0.8)
    mat('ceramic', col=srgb(246, 245, 242), rough=0.22, f0=0.04, glossy=True)
    mat('ceramic_b', col=srgb(150, 172, 194), rough=0.25, f0=0.04, glossy=True)
    mat('ceramic_s', col=srgb(196, 214, 196), rough=0.25, f0=0.04, glossy=True)
    mat('dust', col=srgb(226, 222, 214), rough=0.95)
    mat('wisp', col=srgb(246, 248, 250), rough=0.95)
    mat('leaf', col=srgb(78, 124, 66)); mat('leaf2', col=srgb(104, 150, 80))
    for nm, c in (('c_red', (214, 92, 80)), ('c_blue', (90, 138, 200)), ('c_yel', (240, 196, 80)), ('c_grn', (110, 170, 120)),
                  ('c_pink', (232, 150, 170)), ('c_wht', (246, 244, 240)), ('c_tan', (196, 150, 108)), ('c_navy', (60, 74, 110)),
                  ('c_teal', (70, 160, 160)), ('c_grey', (150, 152, 158)), ('c_lilac', (176, 160, 210)), ('c_coral', (236, 128, 110))):
        mat(nm, col=srgb(*c), rough=0.55)
    for nm, c in (('g_rose', (236, 170, 170)), ('g_gold', (226, 196, 120)), ('g_mint', (170, 214, 196)), ('g_amber', (230, 160, 90)),
                  ('g_sky', (150, 196, 230))):
        mat(nm, col=srgb(*c), rough=0.12, f0=0.06, glossy=True)
    mat('lemon', col=srgb(246, 214, 86), rough=0.45)
    mat('orange', col=srgb(238, 152, 64), rough=0.5)
    mat('tomato', col=srgb(214, 72, 56), rough=0.3, f0=0.04, glossy=True)
    mat('wood_board', col=srgb(214, 182, 140), rough=0.6)


COLS = ('c_red', 'c_blue', 'c_yel', 'c_grn', 'c_pink', 'c_wht', 'c_tan', 'c_navy', 'c_teal', 'c_grey', 'c_lilac', 'c_coral')


def kit_looks():
    if ph is None or not KIT:
        return
    ph.texture('floor', 'laminate_floor_02', rot=90, tint=srgb(224, 202, 170), tint_amount=0.75, rough=0.9)
    oak = srgb(220, 194, 158)
    for i, ax in enumerate('xyz'):
        ph.texture(f'oak_{ax}', 'oak_veneer_01', tile=0.45, tint=oak, tint_amount=0.92, grain=i, rough=0.85, normal=0.4)
    for m in ('wall_in', 'ceiling', 'render'):
        ph.texture(m, 'white_plaster_02', tile=1.6, tint=rk.MATS[rk.MATIDX[m]][1:4], detail=0.14, normal=0.25)
    ph.texture('marble', 'marble_01', tile=0.8, tint=srgb(242, 242, 240), tint_amount=0.6, rough=0.6, detail=0.6)
    ph.texture('lawn', 'grass_ground' if not os.environ.get('TR_GRASS') else os.environ['TR_GRASS'], tile=2.2,
               tint=srgb(140, 188, 98), tint_amount=0.55, detail=0.8, rough=0.95)
    ph.texture('slab', 'brushed_concrete', tile=2.5, tint=srgb(228, 228, 226), tint_amount=0.85, detail=0.35)
    ph.texture('sand', 'aerial_sand', tile=3.0, tint=srgb(232, 214, 180), tint_amount=0.85, detail=0.45)
    ph.texture('sand_top', 'aerial_sand', tile=3.0, tint=srgb(214, 190, 150), tint_amount=0.85, detail=0.5)
    ph.texture('root', 'bark_brown_02', tile=0.5, tint=srgb(128, 94, 70), tint_amount=0.7, detail=0.6)
    ph.texture('bark', 'bark_platanus', tile=1.2, tint=srgb(168, 160, 150), tint_amount=0.6, detail=0.7)
    for m, tex, tile in (('sofa_fab', 'rough_linen', 0.25), ('sage', 'rough_linen', 0.22), ('cush_w', 'rough_linen', 0.2)):
        ph.texture(m, tex, tile=tile, tint=rk.MATS[rk.MATIDX[m]][1:4], detail=0.5, normal=0.8)
        ph.shade(m, sheen=0.35)
    ph.texture('rug', 'knitted_fleece', tile=0.15, tint=None, detail=0.4, normal=0.7) if False else None
    ph.texture('basket', 'hessian_230', tile=0.12, tint=rk.MATS[rk.MATIDX['basket']][1:4], detail=0.6, normal=0.9)
    for nm in COLS:
        ph.texture(nm, 'denim_fabric' if nm in ('c_navy', 'c_blue') else 'cotton_jersey', tile=0.12,
                   tint=rk.MATS[rk.MATIDX[nm]][1:4], detail=0.5, normal=0.6)
    ph.shade('glass', glass=True)


# ------------------------------------------------------------------------------------------- geometry helpers
def tris(P, N):
    return np.array(P, float).reshape(-1, 3, 3), np.array(N, float).reshape(-1, 3, 3)


def quad(a, b, c, d, n):
    """Two triangles a-b-c, a-c-d with flat normal n."""
    n = np.array(n, float); n /= (np.linalg.norm(n) + 1e-12)
    return [[a, b, c], [a, c, d]], [[n, n, n], [n, n, n]]


def cat(*PNs):
    P = np.concatenate([q[0] for q in PNs]); N = np.concatenate([q[1] for q in PNs])
    return P, N


def rect_r(th, x0=-HX, x1=HX, y0=-HY, y1=HY):
    """Distance from the origin to the rectangle boundary along bearing th (the origin is inside)."""
    c, s = math.cos(th), math.sin(th)
    out = 1e9
    if c > 1e-9:
        out = min(out, x1 / c)
    if c < -1e-9:
        out = min(out, x0 / c)
    if s > 1e-9:
        out = min(out, y1 / s)
    if s < -1e-9:
        out = min(out, y0 / s)
    return out


def star_ring(a0, a1, rin, rout, z0, z1, n=None, extra=(), caps=True, sides=True, top=True, bottom=True):
    """A flat region between radius rin(th) and rout(th) (functions or numbers), bearings a0..a1 (deg), extruded z0..z1.
    The region must be star-shaped from the origin. extra = bearings (deg) that must be sampled (rectangle corners)."""
    rin_f = rin if callable(rin) else (lambda th, v=rin: v)
    rout_f = rout if callable(rout) else (lambda th, v=rout: v)
    n = n or max(4, int(abs(a1 - a0) / 3))
    ths = sorted(set([a0 + (a1 - a0) * i / n for i in range(n + 1)] + [e for e in extra if a0 < e < a1]))
    ths = [math.radians(a) for a in ths]
    P, N = [], []

    def pt(r, th, z):
        return [r * math.cos(th), r * math.sin(th), z]
    for i in range(len(ths) - 1):
        t0, t1 = ths[i], ths[i + 1]
        ri0, ri1, ro0, ro1 = rin_f(t0), rin_f(t1), rout_f(t0), rout_f(t1)
        if top:
            p, q = quad(pt(ri0, t0, z1), pt(ro0, t0, z1), pt(ro1, t1, z1), pt(ri1, t1, z1), (0, 0, 1)); P += p; N += q
        if bottom:
            p, q = quad(pt(ri0, t0, z0), pt(ri1, t1, z0), pt(ro1, t1, z0), pt(ro0, t0, z0), (0, 0, -1)); P += p; N += q
        if sides:
            a, b = np.array(pt(ro0, t0, 0)), np.array(pt(ro1, t1, 0))
            no = np.cross(b - a, [0, 0, 1.0])
            p, q = quad(pt(ro0, t0, z0), pt(ro1, t1, z0), pt(ro1, t1, z1), pt(ro0, t0, z1), no); P += p; N += q
            a, b = np.array(pt(ri0, t0, 0)), np.array(pt(ri1, t1, 0))
            ni = -np.cross(b - a, [0, 0, 1.0])
            if ri0 > 1e-4 or ri1 > 1e-4:
                p, q = quad(pt(ri0, t0, z0), pt(ri0, t0, z1), pt(ri1, t1, z1), pt(ri1, t1, z0), ni); P += p; N += q
    if caps and abs(a1 - a0) < 359.9:
        for th, sg in ((ths[0], -1), (ths[-1], 1)):
            nn = np.array([-math.sin(th), math.cos(th), 0.0]) * sg
            p, q = quad(pt(rin_f(th), th, z0), pt(rout_f(th), th, z0), pt(rout_f(th), th, z1), pt(rin_f(th), th, z1), nn); P += p; N += q
    return tris(P, N)


CORNERS = [math.degrees(math.atan2(HY, HX)), 180 - math.degrees(math.atan2(HY, HX)), 180 + math.degrees(math.atan2(HY, HX)),
           360 - math.degrees(math.atan2(HY, HX))]
CORNERS = CORNERS + [c - 360 for c in CORNERS]


def prism(pts, z0, z1):
    """A convex polygon (xy list, counter-clockwise) extruded z0..z1."""
    pts = [np.array(p, float) for p in pts]
    P, N = [], []
    c = np.mean(pts, axis=0)
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        P.append([[c[0], c[1], z1], [a[0], a[1], z1], [b[0], b[1], z1]]); N.append([[0, 0, 1]] * 3)
        P.append([[c[0], c[1], z0], [b[0], b[1], z0], [a[0], a[1], z0]]); N.append([[0, 0, -1]] * 3)
        no = np.array([b[1] - a[1], -(b[0] - a[0]), 0.0])
        p, q = quad([a[0], a[1], z0], [b[0], b[1], z0], [b[0], b[1], z1], [a[0], a[1], z1], no); P += p; N += q
    return tris(P, N)


def cyl_surface(r, z0, z1, a0, a1, n=24, c=(0.0, 0.0), inward=False):
    """A single vertical cylindrical surface (glass) of radius r, bearings a0..a1 (deg)."""
    prof = [(r, z1), (r, z0)] if inward else [(r, z0), (r, z1)]
    return lathe(prof, n, c, math.radians(a0), math.radians(a1))


def torus(R_, r, z, n=48, m=10, c=(0.0, 0.0)):
    prof = [(R_ + r * math.cos(2 * math.pi * k / m), z + r * math.sin(2 * math.pi * k / m)) for k in range(m + 1)]
    return lathe(prof, n, c)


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


def card(inst, m):
    V = np.array([[[-0.5, 0.0, -0.5], [-0.5, 0.0, 0.5]], [[0.5, 0.0, -0.5], [0.5, 0.0, 0.5]]])
    add(inst, grid_tris(V), m)


# ------------------------------------------------------------------------------------------- the ground, roots, x-ray
NLID = 10
LID_R = [1.22 + (PIT_R - 1.22) * k / NLID for k in range(NLID + 1)]


def build_ground():
    # lawn outside the pit (star ring from the pit edge out), the pit walls and floor, a pale base far below
    add('room', star_ring(0, 360, PIT_R, 60.0, -0.06, 0.0, n=120, sides=False, bottom=False), 'lawn')
    add('room', cyl_surface(PIT_R, PIT_Z, 0.0, 0, 360, n=140, inward=True), 'sand')
    add('room', star_ring(0, 360, 0.0, PIT_R + 0.02, PIT_Z - 0.05, PIT_Z, n=120, sides=False, bottom=False), 'sand')
    if not BLENDER_RUN:                                                      # the preview's sky (Blender: HDRI)
        for bb in (box(-60, 58, -1, 60, 60, 40), box(-60, -60, -1, 60, -58, 40), box(-60, -60, -1, -58, 60, 40), box(58, -60, -1, 60, 60, 40),
                   box(-60, -60, 38, 60, 60, 40)):
            add('skybox', bb, 'sky')
    # the lid: concentric lawn rings over the pit that the x-ray scan peels away (and later puts back)
    for k in range(NLID):
        r0, r1 = LID_R[k], LID_R[k + 1]
        add(f'lid{k}', star_ring(0, 360, r0, r1, -0.06, 0.0, n=90, sides=False, bottom=False), 'lawn')
        add(f'lid{k}', star_ring(0, 360, r0, r1, PIT_Z + 0.004, -0.06, n=90, top=False), 'sand_top')
    add('scanring', torus(1.0, 0.035, 0.02, n=96, m=8), 'scan')
    w = 0.07                                                               # the house marked out on the lawn, a ring round the tree
    for bb in (box(-HX - w, -HY - w, 0.001, HX + w, -HY, 0.006), box(-HX - w, HY, 0.001, HX + w, HY + w, 0.006),
               box(-HX - w, -HY, 0.001, -HX, HY, 0.006), box(HX, -HY, 0.001, HX + w, HY, 0.006)):
        add('marks', bb, 'mark')
    add('marks', star_ring(0, 360, RH - 0.05, RH + 0.10, 0.001, 0.006, n=90, sides=False, bottom=False), 'mark')
    for (x, y) in ((-HX, -HY), (HX, -HY), (HX, HY), (-HX, HY)):
        add('marks', box(x - 0.03, y - 0.03, 0.0, x + 0.03, y + 0.03, 0.45), 'peg')


def build_roots(rng):
    """Radial roots lying half-buried in the pit floor, plus a few sinkers. Returns the hot (flash) copies too."""
    segs = []
    zf = PIT_Z
    for k, a in enumerate(ROOT_TH):
        th = math.radians(a + rng.uniform(-4, 4))
        L = rng.uniform(5.6, 6.5)
        n = 14
        pts, rr = [], []
        wob = rng.uniform(0, 6.28)
        for i in range(n + 1):
            u = i / n
            r = 1.05 + (L - 1.05) * u
            dth = 0.07 * math.sin(wob + 5.0 * u) * u
            rad = 0.17 * (1 - u) ** 1.3 + 0.03
            z = zf + 0.55 * rad + (0.10 * (1 - u) ** 2)
            pts.append((r * math.cos(th + dth), r * math.sin(th + dth), z)); rr.append(rad)
        segs.append((pts, rr))
        for side in (-1, 1):                                     # two side roots each
            i0 = int(rng.integers(4, 8))
            p0 = np.array(pts[i0]); th2 = th + side * rng.uniform(0.35, 0.55)
            L2 = rng.uniform(1.0, 1.8)
            q, qr = [], []
            for j in range(8):
                u = j / 7
                d = np.array([math.cos(th2), math.sin(th2), 0.0]) * L2 * u
                rad = rr[i0] * 0.6 * (1 - u) + 0.015
                zz = p0[2] * (1 - u) + (zf + 0.55 * rad) * u
                q.append((p0[0] + d[0], p0[1] + d[1], zz)); qr.append(rad)
            segs.append((q, qr))
    P = []
    for pts, rr in segs:
        P.append(tube(pts, rr, n=10, caps=True))
    add('roots', cat(*P), 'root')
    hot = []
    for pts, rr in segs:
        hot.append(tube(pts, [r * 1.10 + 0.006 for r in rr], n=10, caps=True))
    add('roots_hot', cat(*hot), 'root_hot')
    # the trunk's root collar below the lawn line (the model ends at the lawn)
    add('trunkbase', lathe([(0.0, PIT_Z), (1.55, PIT_Z), (1.42, PIT_Z + 0.08), (1.30, PIT_Z + 0.25), (1.24, 0.02), (1.10, 0.10), (0.0, 0.10)], 40), 'bark')


def build_ghost():
    """The wrong way: a normal slab poured over the roots, right up to the trunk (two halves either side of the crack)."""
    rin = 1.00
    add('ghostW', star_ring(84, 276, rin, rect_r, PIT_Z + 0.01, -0.02, n=60, extra=CORNERS), 'ghost')
    add('ghostE', star_ring(-84, 84, rin, rect_r, PIT_Z + 0.01, -0.02, n=60, extra=CORNERS), 'ghost')
    pts = []
    x = 0.12
    for k, y in enumerate(np.linspace(-HY + 0.05, -rin + 0.02, 11)):
        pts.append((x + 0.09 * ((-1) ** k) + 0.03 * math.sin(k * 1.7), y, -0.012))
    add('crack', tube(pts, 0.055, n=6), 'crack')
    pts2 = [(0.10 + 0.08 * ((-1) ** k) + 0.02 * math.sin(k * 2.3), y, -0.012) for k, y in enumerate(np.linspace(rin - 0.02, HY - 0.05, 11))]
    add('crack', tube(pts2, 0.050, n=6), 'crack')


def build_piles():
    for k, (x, y) in enumerate(PILES):
        z_top = ZSB
        add(f'pile{k}', tube([(x, y, z_top - 0.02), (x, y, PIT_Z - 1.6)], 0.085, n=12), 'pile_paint')
        for j in range(3):                                        # the screw: three tilted helix plates near the tip
            zc = PIT_Z - 0.9 - 0.22 * j
            add(f'pile{k}', xform(lathe([(0.0, -0.008), (0.22, -0.008), (0.22, 0.008), (0.0, 0.008)], 18), T(x, y, zc) @ R('x', 0.20) @ R('z', j * 2.1)), 'steel')
        add(f'pile{k}', box(x - 0.19, y - 0.19, z_top - 0.035, x + 0.19, y + 0.19, z_top - 0.002), 'pile_paint')


def build_slab():
    """Four slab quadrants with a round hole (the gap) at the trunk; each rests on the piles."""
    for q in range(4):
        a0, a1 = 90 * q, 90 * (q + 1)
        add(f'slab{q}', star_ring(a0 + 0.15, a1 - 0.15, RH, rect_r, ZSB, ZSL, n=40, extra=CORNERS), 'slab')


# ------------------------------------------------------------------------------------------- the house shell
WIN_W = (-1.5, 1.5, 1.35, 2.75)                  # west window: y0, y1, z0, z1
BAYS = [-HX, -3.3, -1.1, 1.1, 3.3, HX]           # south glass bays (x)


def build_walls():
    x0 = -HX
    # west wall, split round its window (lesson: one skin box renders the opening black)
    add('wallW', box(x0, -HY, ZSL, x0 + WT, WIN_W[0], ZC + 0.03), 'render')
    add('wallW', box(x0, WIN_W[1], ZSL, x0 + WT, HY, ZC + 0.03), 'render')
    add('wallW', box(x0, WIN_W[0], ZSL, x0 + WT, WIN_W[1], WIN_W[2]), 'render')
    add('wallW', box(x0, WIN_W[0], WIN_W[3], x0 + WT, WIN_W[1], ZC + 0.03), 'render')
    add('wallW', box(x0 + 0.06, WIN_W[0], WIN_W[2], x0 + 0.10, WIN_W[1], WIN_W[2] + 0.03), 'alu')
    if BLENDER_RUN:
        add('wallWg', xform(grid_tris(np.array([[[x0 + 0.08, WIN_W[0], WIN_W[2]], [x0 + 0.08, WIN_W[0], WIN_W[3]]],
                                                  [[x0 + 0.08, WIN_W[1], WIN_W[2]], [x0 + 0.08, WIN_W[1], WIN_W[3]]]])), I4), 'glass')
    add('wallN', box(-HX + WT, HY - WT, ZSL, HX - WT, HY, ZC + 0.03), 'render')
    add('wallE', box(HX - WT, -HY, ZSL, HX, HY, ZC + 0.03), 'render')
    # inside skins (white plaster), a few mm in front of the render boxes
    add('wallW', box(x0 + WT, -HY, ZSL, x0 + WT + 0.004, WIN_W[0], ZC), 'wall_in')
    add('wallW', box(x0 + WT, WIN_W[1], ZSL, x0 + WT + 0.004, HY - WT, ZC), 'wall_in')
    add('wallW', box(x0 + WT, WIN_W[0], ZSL, x0 + WT + 0.004, WIN_W[1], WIN_W[2]), 'wall_in')
    add('wallW', box(x0 + WT, WIN_W[0], WIN_W[3], x0 + WT + 0.004, WIN_W[1], ZC), 'wall_in')
    add('wallN', box(-HX + WT + 0.004, HY - WT - 0.004, ZSL, HX - WT - 0.004, HY - WT, ZC), 'wall_in')
    add('wallE', box(HX - WT - 0.004, -HY + 0.02, ZSL, HX - WT, HY - WT - 0.004, ZC), 'wall_in')
    # the blind in the west window (slats cast striped sun on the sofa and rug)
    for k in range(13):
        z = WIN_W[2] + 0.12 + 0.105 * k
        add('blind', xform(box(-0.006, WIN_W[0] + 0.04, -0.035, 0.006, WIN_W[1] - 0.04, 0.035), T(x0 + WT + 0.05, 0, z) @ R('y', 0.55)), 'slat')
    add('blind', box(x0 + WT + 0.02, WIN_W[0] + 0.02, WIN_W[3] - 0.07, x0 + WT + 0.09, WIN_W[1] - 0.02, WIN_W[3] - 0.01), 'slat')


def build_glass():
    """The south glass wall: slim pale frames, single-surface panes; bay 2 (x -1.1..1.1) is a slider."""
    y = -HY
    for k, x in enumerate(BAYS):
        xa = x if k == 0 else (x - 0.035 if k < len(BAYS) - 1 else x - 0.07)
        add('gframe', box(max(-HX, xa), y, ZSL, min(HX, xa + 0.07), y + 0.10, ZC + 0.02), 'alu')
    add('gframe', box(-HX, y, ZC - 0.06, HX, y + 0.10, ZC + 0.02), 'alu')
    add('gframe', box(-HX, y, ZSL, HX, y + 0.10, ZF + 0.02), 'alu')
    add('gstep', box(-1.30, -4.55, 0.003, 1.30, y - 0.002, 0.24), 'slab')
    for k in range(len(BAYS) - 1):
        xa, xb = BAYS[k] + 0.04, BAYS[k + 1] - 0.04
        nm = 'gdoor' if k == 2 else f'gpane{k}'
        if BLENDER_RUN:
            add(nm, grid_tris(np.array([[[xa, y + 0.05, ZF + 0.02], [xa, y + 0.05, ZC - 0.06]], [[xb, y + 0.05, ZF + 0.02], [xb, y + 0.05, ZC - 0.06]]])), 'glass')
        else:
            add(nm, box(xa, y + 0.04, ZF + 0.02, xa + 0.02, y + 0.06, ZF + 0.04), 'alu')
        if k == 2:
            add('gdoor', box(xa, y + 0.035, ZF + 0.02, xa + 0.05, y + 0.07, ZC - 0.06), 'alu')
            add('gdoor', box(xb - 0.05, y + 0.035, ZF + 0.02, xb, y + 0.07, ZC - 0.06), 'alu')


def build_roof():
    """Roof in two halves with the round opening, an oak ceiling under it; a skylight ring and the roof collar."""
    for nm, (a0, a1) in (('roofE', (-90, 90)), ('roofW', (90, 270))):
        add(nm, star_ring(a0 + 0.1, a1 - 0.1, ROC, rect_r, ZC + 0.03, ZR, n=60, extra=CORNERS), 'render')
        add(nm, star_ring(a0 + 0.1, a1 - 0.1, ROC, lambda th: rect_r(th, -HX + WT, HX - WT, -HY + 0.10, HY - WT), ZC, ZC + 0.03, n=60,
                          extra=CORNERS, sides=False), 'oak_x')
        # parapet edge
    add('parapet', box(-HX, -HY, ZR, HX, -HY + 0.12, ZR + 0.10), 'render')
    add('parapet', box(-HX, HY - 0.12, ZR, HX, HY, ZR + 0.10), 'render')
    add('parapet', box(-HX, -HY + 0.12, ZR, -HX + 0.12, HY - 0.12, ZR + 0.10), 'render')
    add('parapet', box(HX - 0.12, -HY + 0.12, ZR, HX, HY - 0.12, ZR + 0.10), 'render')
    add('oculus', lathe([(ROC, ZC), (ROC, ZR + 0.06), (ROC + 0.06, ZR + 0.06), (ROC + 0.06, ZR)], 64), 'alu')


def build_atrium():
    """Six curved glass panes round the trunk with slim mullions, a sill ring, the floor collar rings."""
    for k in range(6):
        a0, a1 = 60 * k + 1.2, 60 * (k + 1) - 1.2
        if BLENDER_RUN:
            add(f'apane{k}', cyl_surface(RA, ZF + 0.06, ZC - 0.02, a0, a1, n=14), 'glass')
        th = math.radians(60 * k)
        add(f'apane{k}', tube([(RA * math.cos(th), RA * math.sin(th), ZF), (RA * math.cos(th), RA * math.sin(th), ZC)], 0.022, n=8), 'alu')
    add('asill', lathe([(RA - 0.05, ZF), (RA + 0.05, ZF), (RA + 0.05, ZF + 0.06), (RA - 0.05, ZF + 0.06)], 64), 'alu')
    add('ahead', lathe([(RA - 0.05, ZC - 0.03), (RA + 0.05, ZC - 0.03), (RA + 0.05, ZC + 0.01), (RA - 0.05, ZC + 0.01)], 64), 'alu')
    # floor collar: an outer clamp ring on the slab edge, a bellows of two soft rings, a skirt that hugs the trunk
    add('fcol0', torus(RH + 0.02, 0.045, ZSL + 0.02, n=64, m=10), 'rubber')
    add('fcol1', torus(RH - 0.10, 0.05, ZSL + 0.04, n=64, m=10), 'rubber')
    add('fcol2', torus(RH - 0.21, 0.05, ZSL + 0.07, n=64, m=10), 'rubber')
    add('fcol3', lathe([(RH - 0.26, ZSL + 0.05), (RH - 0.34, ZSL + 0.16), (RH - 0.44, ZSL + 0.30)], 64), 'rubber')
    # inside the atrium: pale gravel on the slab ring
    add('agrav', star_ring(0, 360, RH + 0.07, RA - 0.05, ZSL, ZSL + 0.02, n=90, sides=False, bottom=False), 'sand')
    # roof collar at the opening: a clamp ring on the opening edge, a bellows ring
    add('rcol0', torus(ROC + 0.03, 0.06, ZR + 0.08, n=64, m=10), 'rubber')
    add('rcol1', torus(ROC - 0.10, 0.055, ZR + 0.10, n=64, m=10), 'rubber')


# ------------------------------------------------------------------------------------------- the room
def build_floor():
    """Oak floor in 8 sectors (land in a cascade round the trunk)."""
    for k in range(8):
        a0, a1 = 45 * k, 45 * (k + 1)
        add(f'oak{k}', star_ring(a0 + 0.1, a1 - 0.1, RA + 0.06, lambda th: rect_r(th, -HX + WT, HX - WT, -HY + 0.10, HY - WT), ZSL + 0.002, ZF,
                                 n=16, extra=CORNERS), 'floor')


BENCH_DR = [(-30, 'blankets'), (-60, 'books'), (-90, 'games'), (-120, 'toys')]   # drawer bearings (deg) and contents


def bench_corner(r, a):
    th = math.radians(a)
    return (r * math.cos(th), r * math.sin(th))


def build_bench(rng):
    """A round oak bench of 12 facets (each its own piece), deep drawers in four of them, sage cushions on top."""
    dr_at = {a for a, _ in BENCH_DR}
    for k in range(NB):
        a0, a1 = -105 + 30 * k, -75 + 30 * k
        am = (a0 + a1) / 2
        nm = f'bench{k}'
        pts = [bench_corner(RB0, a0 + 0.3), bench_corner(RB1, a0 + 0.3), bench_corner(RB1, a1 - 0.3), bench_corner(RB0, a1 - 0.3)]
        if ((am + 360) % 360) in {(a + 360) % 360 for a in dr_at}:
            # carcass with a drawer opening facing out: top, plinth, back, two cheeks
            add(nm, prism(pts, ZBS - 0.05, ZBS - 0.01), 'oak_x')
            add(nm, prism(pts, ZF, ZF + 0.08), 'oak_x')
            pin = [bench_corner(RB0, a0 + 0.3), bench_corner(RB0 + 0.04, a0 + 0.3), bench_corner(RB0 + 0.04, a1 - 0.3), bench_corner(RB0, a1 - 0.3)]
            add(nm, prism(pin, ZF + 0.08, ZBS - 0.05), 'oak_x')
            for aa, sg in ((a0 + 0.3, 1), (a1 - 0.3, -1)):
                c0, c1 = bench_corner(RB0, aa), bench_corner(RB1, aa)
                c2, c3 = bench_corner(RB1, aa + sg * 2.2), bench_corner(RB0, aa + sg * 2.2)
                add(nm, prism([c0, c1, c2, c3] if sg > 0 else [c3, c2, c1, c0], ZF + 0.08, ZBS - 0.05), 'oak_x')
            add(nm, prism([bench_corner(RB0 + 0.04, a0 + 2.5), bench_corner(RB1 - 0.02, a0 + 2.5), bench_corner(RB1 - 0.02, a1 - 2.5),
                           bench_corner(RB0 + 0.04, a1 - 2.5)], ZF + 0.08, ZF + 0.10), 'cab_in')
        else:
            add(nm, prism(pts, ZF, ZBS - 0.01), 'oak_x')
        # seat cushion
        cp = [bench_corner(RB0 + 0.03, a0 + 1.0), bench_corner(RB1 - 0.03, a0 + 1.0), bench_corner(RB1 - 0.03, a1 - 1.0), bench_corner(RB0 + 0.03, a1 - 1.0)]
        add(f'bcush{k}', prism(cp, ZBS - 0.01, ZBS + 0.07), 'sage' if k % 2 else 'cush_w')
    # drawers: a box (local frame: x across, y out, front at y = 0) placed at its bearing
    for i, (a, what) in enumerate(BENCH_DR):
        th = math.radians(a)
        w, d, h = 0.62, 0.42, ZBS - 0.05 - (ZF + 0.10) - 0.03
        M = T(RB1 * math.cos(math.radians(15)) * math.cos(th), RB1 * math.cos(math.radians(15)) * math.sin(th), ZF + 0.11) @ R('z', th - math.pi / 2)
        nm = f'bdr{i}'
        parts = [(box(-w / 2, -d, 0.0, w / 2, -d + 0.015, h), 'oak_x'), (box(-w / 2, -d, 0.0, w / 2, 0.0, 0.012), 'cab_in'),
                 (box(-w / 2, -d, 0.0, -w / 2 + 0.015, 0.0, h), 'oak_x'), (box(w / 2 - 0.015, -d, 0.0, w / 2, 0.0, h), 'oak_x'),
                 (box(-w / 2 - 0.05, -0.002, -0.015, w / 2 + 0.05, 0.022, h + 0.02), 'oak_x'),
                 (box(-0.09, 0.022, h * 0.62, 0.09, 0.034, h * 0.62 + 0.016), 'oak_x')]
        for PN, m in parts:
            add(nm, xform(PN, M), m)
        fill_drawer(nm, what, M, w - 0.05, d - 0.05, h, rng)
    return


def fill_drawer(nm, what, M, w, d, h, rng):
    """Pack a drawer (local frame of M: x across, -y inward, z up from the drawer floor)."""
    def put(PN, m):
        add(nm + 'c', xform(PN, M), m)
    if what == 'blankets':
        x = -w / 2 + 0.01
        for k, m in enumerate(('sage', 'c_wht', 'c_teal', 'cush_w', 'c_lilac')):
            ww = w / 5 - 0.01
            for j in range(4):
                put(rbox((x + ww / 2, -d / 2, 0.02 + 0.055 * j + 0.03), (ww - 0.01, d - 0.04, 0.052), 0.02), m if j % 2 == 0 else ('c_wht' if m != 'c_wht' else 'c_grey'))
            x += ww + 0.01
    elif what == 'books':
        for row in range(3):
            y0 = -0.02 - row * d / 3
            x = -w / 2 + 0.01
            k = 0
            while x < w / 2 - 0.05:
                bw = rng.uniform(0.028, 0.05); bh = rng.uniform(0.17, min(0.24, h - 0.01))
                m = COLS[int(rng.integers(0, len(COLS)))]
                put(box(x, y0 - d / 3 + 0.02, 0.012, x + bw, y0, 0.012 + bh), m)
                x += bw + 0.003; k += 1
    elif what == 'games':
        cols_ = ('c_red', 'c_blue', 'c_yel', 'c_grn', 'c_coral', 'c_navy', 'c_teal', 'c_lilac')
        i = 0
        for gx in range(2):
            for gy in range(2):
                x0_, x1_ = -w / 2 + 0.01 + gx * w / 2, -w / 2 + (gx + 1) * w / 2 - 0.01
                y0_, y1_ = -d + 0.02 + gy * d / 2, -d + (gy + 1) * d / 2 - 0.01
                z = 0.012
                for k in range(3 + (gx + gy) % 2):
                    hh = 0.045 + 0.012 * ((i + k) % 3)
                    if z + hh > h - 0.01:
                        break
                    put(box(x0_ + 0.006 * (k % 2), y0_, z, x1_ - 0.006 * ((k + 1) % 2), y1_, z + hh), cols_[(i + k) % len(cols_)])
                    z += hh + 0.002
                i += 3
    elif what == 'toys':
        for k in range(22):
            r = rng.uniform(0.04, 0.07)
            x = rng.uniform(-w / 2 + r, w / 2 - r); y = rng.uniform(-d + r, -r)
            put(ellipsoid((x, y, 0.012 + r + 0.06 * (k // 8)), (r, r, r), 10), COLS[k % len(COLS)])
        put(box(w / 2 - 0.22, -d + 0.02, 0.012, w / 2 - 0.01, -d + 0.20, 0.20), 'basket')
        for i in range(3):
            put(rbox((w / 2 - 0.115, -d + 0.11, 0.06 + 0.05 * i), (0.17, 0.14, 0.045), 0.02), ('c_pink', 'c_teal', 'c_yel')[i])


SOFA = (-HX + WT + 0.05, -HX + WT + 0.95, -1.35, 1.35)
RUG = (-4.30, -2.30, -1.75, 1.75)


def build_living(rng):
    x0, x1, y0, y1 = SOFA
    add('sofa', box(x0 + 0.02, y0, ZF, x1, y1, ZF + 0.10), 'oak_y')                                     # plinth
    add('sofa', rbox(((x0 + x1) / 2 + 0.05, (y0 + y1) / 2, ZF + 0.26), (x1 - x0 - 0.08, y1 - y0 - 0.06, 0.30), 0.05), 'sofa_fab')
    add('sofa', rbox((x0 + 0.12, (y0 + y1) / 2, ZF + 0.55), (0.22, y1 - y0 - 0.06, 0.62), 0.06), 'sofa_fab')
    for k, (ya, yb) in enumerate(((y0, y0 + 0.2), (y1 - 0.2, y1))):
        add('sofa', rbox((((x0 + x1) / 2) + 0.05, (ya + yb) / 2, ZF + 0.42), (x1 - x0 - 0.06, 0.18, 0.30), 0.05), 'sofa_fab')
    for k in range(3):                                                                                # seat cushions
        yc = y0 + 0.25 + (y1 - y0 - 0.5) * (k + 0.5) / 3
        add(f'scush{k}', rbox((x0 + 0.52, yc, ZF + 0.47), (0.66, (y1 - y0 - 0.5) / 3 - 0.02, 0.14), 0.05), 'sofa_fab')
    for k, (yc, m) in enumerate(((-0.75, 'sage'), (-0.15, 'cush_w'), (0.45, 'sage'), (0.95, 'c_tan'))):
        add(f'spil{k}', xform(rbox((0, 0, 0), (0.14, 0.42, 0.40), 0.07), T(x0 + 0.31, yc, ZF + 0.76) @ R('y', -0.25) @ R('z', 0.1 * (k - 1.5))), m)
    rx0, rx1, ry0, ry1 = RUG
    add('rug', box(rx0, ry0, ZF + 0.001, rx1, ry1, ZF + 0.014), 'rug')
    # a round coffee table on the rug
    add('ctable', lathe(rprof(0.42, ZF + 0.36, ZF + 0.40, 0.015), 32, (-3.35, 0.0)), 'oak_x')
    add('ctable', tube([(-3.35, 0.0, ZF + 0.014), (-3.35, 0.0, ZF + 0.36)], 0.09, n=16), 'oak_z')
    kp.books('cbooks', -3.55, -0.10, ZF + 0.40, 3, rng, along='x', depth=0.16, h=(0.20, 0.24)) if False else None
    add('cbooks', box(-3.62, -0.24, ZF + 0.40, -3.32, 0.0, ZF + 0.43), 'c_navy')
    add('cbooks', box(-3.60, -0.22, ZF + 0.43, -3.36, -0.02, ZF + 0.455), 'c_wht')
    # floor lamp by the sofa
    add('flamp', tube([(-4.95, 1.75, ZF), (-4.95, 1.75, ZF + 1.45)], 0.012, n=8), 'blackm')
    add('flamp', lathe(rprof(0.16, ZF, ZF + 0.025, 0.01), 24, (-4.95, 1.75)), 'blackm')
    add('flamp', lathe([(0.10, ZF + 1.40), (0.20, ZF + 1.62), (0.19, ZF + 1.63), (0.09, ZF + 1.41)], 28, (-4.95, 1.75)), 'shade')
    add('flamp_b', ellipsoid((-4.95, 1.75, ZF + 1.48), (0.04, 0.04, 0.04), 8), 'bulb')


# storage wall on the north side: 12 columns x 5 rows of open cubbies, packed
SW = (-3.90, 2.70)                       # x range
SWD = 0.42                               # depth
SW_ROWS = [ZF + 0.08, ZF + 0.60, ZF + 1.10, ZF + 1.60, ZF + 2.10, ZC - 0.04]
NCOL = 11
BASKETS = [(1, 0), (6, 0)]               # pull-out baskets (column, row)


def build_storage(rng):
    x0, x1 = SW
    y1 = HY - WT - 0.004; y0 = y1 - SWD
    cw = (x1 - x0) / NCOL
    add('swall', box(x0, y0, ZF, x1, y1, ZF + 0.08), 'white_cab')                      # plinth
    add('swall', box(x0, y1 - 0.015, ZF + 0.08, x1, y1, ZC - 0.004), 'cab_in')        # back
    for k in range(NCOL + 1):
        x = x0 + cw * k
        add('swall', box(max(x0, x - 0.012), y0, ZF + 0.08, min(x1, x + 0.012), y1 - 0.016, ZC - 0.004), 'oak_z')
    for j, z in enumerate(SW_ROWS[1:-1]):
        for k in range(NCOL):
            xa = x0 + cw * k + 0.013; xb = x0 + cw * (k + 1) - 0.013
            add('swall', box(xa, y0, z - 0.012, xb, y1 - 0.016, z + 0.012), 'oak_x')
    add('swall', box(x0, y0, ZC - 0.05, x1, y1 - 0.016, ZC - 0.004), 'oak_x')
    # contents, row by row (each cubby's contents is its own piece, so rows can fill in a cascade)
    for j in range(5):
        z0 = SW_ROWS[j] + (0.0 if j == 0 else 0.012); z1 = SW_ROWS[j + 1] - 0.012
        for k in range(NCOL):
            xa = x0 + cw * k + 0.03; xb = x0 + cw * (k + 1) - 0.03
            nm = f'cub{j}_{k}'
            kind = (j * 3 + k * 7) % 5 if j > 0 else 0
            fill_cubby(nm, kind, xa, xb, y0 + 0.02, y1 - 0.03, z0, z1, rng, j, k)


def fill_cubby(nm, kind, xa, xb, ya, yb, z0, z1, rng, j, k):
    w = xb - xa
    if j == 0 or (j == 4 and k % 3 == 1):            # woven baskets (the bottom row pulls out)
        m = 'basket'
        hb = min(0.34, z1 - z0 - 0.06)
        add(nm, box(xa + 0.01, ya, z0, xb - 0.01, yb, z0 + 0.012), m)
        for (a, b, c, d) in ((xa + 0.01, ya, xa + 0.025, yb), (xb - 0.025, ya, xb - 0.01, yb)):
            add(nm, box(a, b, z0, c, d, z0 + hb), m)
        add(nm, box(xa + 0.01, ya, z0, xb - 0.01, ya + 0.015, z0 + hb), m)
        add(nm, box(xa + 0.01, yb - 0.015, z0, xb - 0.01, yb, z0 + hb), m)
        # what's inside: rolled towels / toys peeking out
        for i in range(3):
            c = COLS[(k * 3 + i + j) % len(COLS)]
            add(nm, rbox((xa + w / 2, (ya + yb) / 2, z0 + 0.04 + 0.075 * i), (w - 0.08, yb - ya - 0.05, 0.07), 0.025), c)
        return
    if kind in (0, 3):                                # books (kit: spine bands, page edges)
        n = int((w - 0.02) / 0.034)
        kp.books(nm, xa + 0.005, ya + 0.01, z0, n, rng, along='x', depth=min(0.24, yb - ya - 0.02), h=(0.62 * (z1 - z0), 0.9 * (z1 - z0)))
    elif kind == 1:                                   # folded stacks
        for s in range(2):
            cx = xa + w * (0.27 + 0.48 * s)
            z = z0
            n = int((z1 - z0 - 0.03) / 0.055)
            for i in range(n):
                m = COLS[(i + s * 5 + k + j) % len(COLS)]
                add(nm, rbox((cx, (ya + yb) / 2, z + 0.026), (w * 0.42, yb - ya - 0.03, 0.05), 0.018), m)
                z += 0.054
    elif kind == 2:                                   # storage boxes and a jar row
        add(nm, box(xa + 0.01, ya + 0.02, z0, xb - 0.01, yb, z0 + (z1 - z0) * 0.55), ('c_teal', 'c_coral', 'c_lilac', 'c_yel')[k % 4])
        for i in range(3):
            kp.jar(nm, (xa + w * (0.2 + 0.3 * i), ya + 0.08, z0 + (z1 - z0) * 0.55 + 0.004), r=0.045, h=0.15, fill=('beans', 'rice', 'lentils')[i])
    else:                                             # games and puzzles stacked flat
        z = z0
        for i in range(5):
            hh = rng.uniform(0.04, 0.07)
            if z + hh > z1 - 0.02:
                break
            add(nm, box(xa + 0.01 + 0.01 * (i % 2), ya + 0.02, z, xb - 0.01 - 0.015 * (i % 3), yb - 0.01, z + hh), COLS[(i * 5 + k) % len(COLS)])
            z += hh + 0.002


KX0, KX1 = HX - WT - 0.62, HX - WT - 0.004     # kitchen run depth (x)
KY = (-2.60, 2.20)                             # kitchen run (y)
PAN = (2.30, HY - WT - 0.004)                  # tall pantry (y) in the north-east corner
KDR = [(-2.50, -1.30), (-1.25, -0.05), (1.00, 2.15)]   # drawer stacks (y)


def build_kitchen(rng):
    y0, y1 = KY
    add('kbase', box(KX0 + 0.05, y0, ZF, KX1, y1, ZF + 0.10), 'white_cab')
    add('kbase', box(KX0 + 0.02, y0, ZF + 0.10, KX1, y1, ZF + 0.86), 'white_cab')
    for (ya, yb) in KDR:
        for z in (ZF + 0.36, ZF + 0.61):
            add('kbase', box(KX0 + 0.012, ya, z - 0.004, KX0 + 0.02, yb, z + 0.004), 'cab_in')
    add('ktop', box(KX0 - 0.02, y0 - 0.02, ZF + 0.86, KX1, y1 + 0.02, ZF + 0.90), 'marble')
    add('ksink', box(KX0 + 0.12, 0.10, ZF + 0.80, KX0 + 0.50, 0.78, ZF + 0.902), 'chrome')
    add('ktap', tube([(KX1 - 0.08, 0.44, ZF + 0.90), (KX1 - 0.08, 0.44, ZF + 1.20), (KX1 - 0.25, 0.44, ZF + 1.22), (KX1 - 0.30, 0.44, ZF + 1.12)], 0.014, n=8), 'chrome')
    add('ksplash', box(KX1 - 0.006, y0, ZF + 0.90, KX1, y1, ZF + 1.50), 'marble')
    add('kwork', box(KX0 + 0.10, -0.75, ZF + 0.90, KX0 + 0.42, -0.30, ZF + 0.925), 'wood_board')
    add('kwork', lathe([(0.0, 0), (0.09, 0), (0.15, 0.07), (0.14, 0.07), (0.085, 0.01), (0.0, 0.01)], 24, (KX0 + 0.28, 1.30)) if False else
         xform(lathe([(0.0, 0), (0.09, 0), (0.15, 0.07), (0.14, 0.07), (0.085, 0.01), (0.0, 0.01)], 24), T(KX0 + 0.28, 1.30, ZF + 0.90)), 'ceramic_s')
    for i, (dx, dy, m) in enumerate(((0.0, 0.0, 'lemon'), (0.06, 0.05, 'orange'), (-0.05, 0.05, 'lemon'), (0.03, -0.06, 'orange'), (-0.04, -0.05, 'tomato'))):
        add('kwork', ellipsoid((KX0 + 0.28 + dx, 1.30 + dy, ZF + 0.95 + 0.01 * (i % 2)), (0.035, 0.035, 0.035), 10), m)
    for i in range(3):
        kp.jar('kwork', (KX1 - 0.12, -2.25 + 0.13 * i, ZF + 0.90), r=0.05, h=0.22 - 0.03 * i, fill=('pasta', 'rice', 'coffee')[i])
    for i in range(6):
        add('kwork', xform(lathe([(0.0, 0), (0.12, 0.004), (0.12, 0.014), (0.0, 0.010)], 24), T(KX1 - 0.18, -1.60, ZF + 0.90 + 0.015 * i)), 'ceramic')
    # two open oak shelves (fill with jars, plates, bowls)
    for k, z in enumerate((ZF + 1.55, ZF + 2.00)):
        add(f'kshelf{k}', box(KX1 - 0.30, y0 + 0.2, z, KX1 - 0.004, y1 - 0.2, z + 0.035), 'oak_y')
    add('kled', box(KX1 - 0.28, y0 + 0.25, ZF + 1.545, KX1 - 0.25, y1 - 0.25, ZF + 1.552), 'led_off')
    add('kled_on', box(KX1 - 0.28, y0 + 0.25, ZF + 1.544, KX1 - 0.25, y1 - 0.25, ZF + 1.551), 'led')
    # shelf contents
    yy = y0 + 0.30
    jars = ('pasta', 'beans', 'candy', 'rice', 'coffee', 'lentils')
    for i in range(14):
        kp.jar('ksh0c', (KX1 - 0.15, yy + 0.15 * i + 0.02, ZF + 1.585), r=0.055, h=0.20 - 0.03 * (i % 3), fill=jars[i % len(jars)])
    for i in range(3):
        add('ksh1c', lathe([(0.0, 0), (0.12, 0), (0.12, 0.012), (0.0, 0.012)], 24, (KX1 - 0.16, y0 + 0.45)) if False else
            xform(lathe([(0.0, 0), (0.13, 0.004), (0.13, 0.014), (0.0, 0.010)], 24), T(KX1 - 0.16, y0 + 0.45, ZF + 2.035 + 0.016 * i)), 'ceramic_b')
    for i in range(6):
        add('ksh1c', xform(lathe([(0.0, 0), (0.13, 0.004), (0.13, 0.014), (0.0, 0.010)], 24), T(KX1 - 0.16, y0 + 0.62, ZF + 2.035 + 0.016 * i)), 'ceramic')
    for i in range(4):
        add('ksh1c', lathe([(0.0, 0), (0.07, 0), (0.11, 0.08), (0.10, 0.08), (0.065, 0.008), (0.0, 0.008)], 20, (KX1 - 0.16, y0 + 0.85 + 0.0 * i)) if i == 0 else
            xform(lathe([(0.0, 0), (0.07, 0), (0.11, 0.08), (0.10, 0.08), (0.065, 0.008), (0.0, 0.008)], 20), T(KX1 - 0.16, y0 + 0.85, ZF + 2.035 + 0.035 * i)), 'ceramic_s')
    for i in range(6):
        add('ksh1c', lathe([(0.0, 0), (0.04, 0), (0.042, 0.10), (0.0, 0.10)], 14, (KX1 - 0.14, y0 + 1.25 + 0.12 * i)) if False else
            xform(lathe([(0.0, 0), (0.04, 0), (0.042, 0.10), (0.0, 0.10)], 14), T(KX1 - 0.14, y0 + 1.25 + 0.12 * i, ZF + 2.035)), 'ceramic' if i % 2 else 'ceramic_b')
    for i in range(5):
        kp.jar('ksh1c', (KX1 - 0.15, y0 + 2.20 + 0.28 * i, ZF + 2.035), r=0.05, h=0.18, fill=jars[(i + 2) % len(jars)])
    # drawers (stack 0 and 1, the top drawer of each), open packed
    for i, (ya, yb) in enumerate(KDR[:2]):
        nm = f'kdr{i}'
        z0, z1 = ZF + 0.62, ZF + 0.84
        add(nm, box(KX0 - 0.002, ya + 0.01, z0, KX0 + 0.018, yb - 0.01, z1), 'white_cab')
        add(nm, box(KX0 + 0.018, ya + 0.04, z0 + 0.02, KX0 + 0.52, ya + 0.055, z1 - 0.03), 'cab_in')
        add(nm, box(KX0 + 0.018, yb - 0.055, z0 + 0.02, KX0 + 0.52, yb - 0.04, z1 - 0.03), 'cab_in')
        add(nm, box(KX0 + 0.018, ya + 0.04, z0 + 0.02, KX0 + 0.52, yb - 0.04, z0 + 0.032), 'cab_in')
        add(nm, box(KX0 + 0.50, ya + 0.04, z0 + 0.02, KX0 + 0.52, yb - 0.04, z1 - 0.03), 'cab_in')
        if i == 0:                                        # spices and jars
            for a in range(5):
                for b in range(3):
                    kp.jar(nm + 'c', (KX0 + 0.10 + 0.10 * b, ya + 0.14 + 0.21 * a, z0 + 0.034), r=0.035, h=0.11, fill=jars[(a + b) % len(jars)])
        else:                                             # packets and cartons
            for a in range(4):
                kp.packet(nm + 'c', (KX0 + 0.16, ya + 0.16 + 0.26 * a, z0 + 0.034 + 0.08), size=(0.20, 0.06, 0.16), print_='confetti', palette='snack', seed=a, yaw=90)
            for a in range(4):
                kp.boxed(nm + 'c', (KX0 + 0.38, ya + 0.16 + 0.26 * a, z0 + 0.034 + 0.07), size=(0.12, 0.07, 0.14), seed=a + 3, yaw=90)
    # tall pantry in the corner with a door that opens on packed shelves
    pa, pb = PAN
    add('pantry', box(KX1 - 0.02, pa, ZF, KX1, pb, ZC - 0.004), 'white_cab')                       # back
    add('pantry', box(KX0 + 0.02, pa, ZF, KX1 - 0.02, pa + 0.02, ZC - 0.004), 'white_cab')            # sides
    add('pantry', box(KX0 + 0.02, pb - 0.02, ZF, KX1 - 0.02, pb, ZC - 0.004), 'white_cab')
    add('pantry', box(KX0 + 0.02, pa + 0.02, ZF, KX1 - 0.02, pb - 0.02, ZF + 0.10), 'white_cab')      # plinth
    add('pantry', box(KX0 + 0.02, pa + 0.02, ZC - 0.05, KX1 - 0.02, pb - 0.02, ZC - 0.004), 'white_cab')
    shelves = (ZF + 0.10, ZF + 0.58, ZF + 1.06, ZF + 1.54, ZF + 2.02)
    for z in shelves[1:]:
        add('pantry', box(KX0 + 0.04, pa + 0.02, z - 0.012, KX1 - 0.02, pb - 0.02, z + 0.012), 'cab_in')
    add('pantry', box(KX1 - 0.025, pa + 0.02, ZF + 0.10, KX1 - 0.02, pb - 0.02, ZC - 0.05), 'cab_in')
    k = 0
    for j, z in enumerate(shelves):
        z = z + (0.0 if j == 0 else 0.012)
        for row, xr in enumerate((KX0 + 0.42, KX0 + 0.16)):
            n = 4
            for i in range(n):
                yc = pa + 0.15 + (pb - pa - 0.30) * i / (n - 1) + 0.04 * row
                if (j + row) % 3 == 0:
                    kp.jar('pantryc', (xr, yc, z + 0.002), r=0.05, h=0.19, fill=jars[(i + j + row) % len(jars)])
                elif (j + row) % 3 == 1:
                    kp.packet('pantryc', (xr, yc, z + 0.002 + 0.11), size=(0.15, 0.06, 0.22), print_='confetti' if i % 2 else 'waves',
                              palette='snack', seed=k, yaw=90)
                else:
                    kp.can('pantryc', (xr, yc, z + 0.002), r=0.042, h=0.13, seed=k)
                k += 1
    add('pdoor', box(KX0 - 0.002, pa + 0.004, ZF + 0.004, KX0 + 0.018, pb - 0.004, ZC - 0.01), 'white_cab')
    # pendant over the kitchen run
    add('kpend', tube([(KX0 + 0.10, -0.3, ZC), (KX0 + 0.10, -0.3, ZC - 0.75)], 0.004, n=6), 'blackm')
    add('kpend', lathe([(0.0, ZC - 0.75), (0.16, ZC - 0.92), (0.155, ZC - 0.925), (0.0, ZC - 0.76)], 24, (KX0 + 0.10, -0.3)), 'ceramic')
    for k, (x, y) in enumerate(((-3.2, -1.6), (-3.2, 1.6), (3.0, -1.6), (3.0, 1.6))):
        add('dl_on', lathe([(0.0, ZC - 0.006), (0.09, ZC - 0.006), (0.09, ZC - 0.001), (0.0, ZC - 0.001)], 20, (x, y)), 'led')
    add('kpend_b', ellipsoid((KX0 + 0.10, -0.3, ZC - 0.88), (0.035, 0.035, 0.035), 8), 'bulb')


# ------------------------------------------------------------------------------------------- the tree (preview stand-in)
TRUNK_PATH = [(0.0, 0.0, -0.05), (-0.05, 0.05, 1.0), (-0.12, 0.12, 2.2), (-0.05, 0.18, 3.4)]


def build_tree():
    """The preview's stand-in tree (Blender replaces it with the Poly Haven model)."""
    add('tree', tube(TRUNK_PATH, [1.20, 0.80, 0.72, 0.70], n=20), 'bark')
    limbs = [((-0.05, 0.18, 3.3), (2.2, 1.0, 6.5)), ((-0.05, 0.18, 3.3), (-2.4, 0.6, 7.0)), ((-0.05, 0.18, 3.3), (0.4, -2.3, 6.8)),
             ((-0.05, 0.18, 3.3), (-0.6, 2.2, 7.5)), ((-0.05, 0.18, 3.3), (0.2, 0.3, 9.0))]
    for a, b in limbs:
        add('tree', tube([a, b], [0.45, 0.20], n=10), 'bark')
    rng = np.random.default_rng(4)
    for k in range(16):
        th = rng.uniform(0, 6.28); r = rng.uniform(0.5, 4.2); z = rng.uniform(6.5, 15.5) - 0.25 * r
        add('tree', ellipsoid((r * math.cos(th), r * math.sin(th), z), (rng.uniform(1.6, 2.6), rng.uniform(1.6, 2.6), rng.uniform(1.3, 2.0)), 10),
            'leaf' if k % 2 else 'leaf2')


DUST = [(-5.3, -3.9, 1.3), (-3.6, -3.9, 1.1), (-1.8, -3.9, 1.2), (-5.6, -2.2, 1.0), (-5.6, -0.6, 1.0)]
NWISP = 9


def build_fx():
    for k in range(len(DUST)):
        card(f'dust{k}', 'dust')
    for k in range(NWISP):
        card(f'wisp{k}', 'wisp')


MAN = None
LOOK = dict(skin=(214, 170, 140), top=(150, 172, 196), bottom=(70, 82, 104), shoes=(244, 244, 242), sole=(250, 250, 250),
            hair=(58, 44, 34), hair_style='short', sleeves='long', print=None, fabric=True)


def build():
    global MAN
    materials()
    rng = np.random.default_rng(11)
    build_ground()
    build_roots(rng)
    build_ghost()
    build_piles()
    build_slab()
    build_walls()
    build_glass()
    build_roof()
    build_atrium()
    build_floor()
    build_bench(rng)
    build_living(rng)
    build_storage(rng)
    build_kitchen(rng)
    build_tree()
    build_fx()
    add('_t', (np.array([[[0, 0, -5.0], [0.001, 0, -5.0], [0, 0.001, -5.0]]]), np.array([[[0, 0, 1.0]] * 3])), 'wall_in')
    MAN = fg.Person('m', 'man', look=LOOK).build('stand', at=(-4.0, -4.35, 32.0))
    tr_hair(MAN)
    if ph is not None and KIT:
        kit_looks()
        ph.model('tree', TREE_ID, at=TREE_AT, height=TREE_XY * 5.0274, mode='replace')
        ph.model('fplant', 'potted_plant_04', at=(-4.85, -3.15, ZF), height=1.05, yaw=30, proxy_mat='leaf2')
        ph.model('kplant', 'potted_plant_01', at=(KX0 + 0.25, 1.75, ZF + 0.90), height=0.36, yaw=40, proxy_mat='leaf2')
        ph.model('kbowl', 'wooden_bowl_01', at=(KX0 + 0.30, -1.55, ZF + 0.90), size=0.30, proxy_mat='wood_board')
        ph.model('kfruit', 'food_apple_01', at=(KX0 + 0.31, -1.55, ZF + 0.93), height=0.08, proxy_mat='c_red')
        ph.model('cvase', 'ceramic_vase_01', at=(-3.20, 0.12, ZF + 0.40), height=0.30, yaw=10, proxy_mat='ceramic')
        ph.model('sbasket', 'wicker_basket_01', at=(-4.10, -1.55, ZF + 0.014), size=0.42, yaw=20, proxy_mat='basket')
        ph.credits(HERE)


def tr_hair(fig):
    """A fuller short cut for the man (the kit's 'short' shell reads as a cap from behind)."""
    p = fig.p
    hx, hy, hz = p['head']
    zc = p['neck'] + 0.6 * hz
    c = np.array((0, 0.010 * p['girth'], zc + 0.012 * hz)); r = np.array((hx, hy, hz * 0.94))
    parts = [fg._hair_shell(tuple(c), tuple(r), 50, 104, 1.6, 0.022)]
    back = np.array([0.0, -1.0, 0.0])
    for th, phs, size in ((14, (-40, 0, 40), 1.0), (30, (-70, -35, 0, 35, 70), 1.0), (46, (-100, -60, 60, 100, 150, -150, 180), 0.9),
                          (64, (-120, 120, 160, -160, 180), 0.75), (76, (-100, 100), 0.6)):
        for k, ph_ in enumerate(phs):
            a, b_ = math.radians(th + 4 * ((k * 7) % 3 - 1)), math.radians(ph_)
            d = np.array([math.sin(a) * math.sin(b_), math.sin(a) * math.cos(b_), math.cos(a)])
            n = d / r; n /= np.linalg.norm(n)
            pos = c + d * r + n * 0.020 * size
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
def P(x, y, z, yaw, pitch, vf=72.0):
    return dict(pos=(x, y, z), yaw=yaw, pitch=pitch, vf=vf)


def look(x, y, z, tx, ty, tz, vf=72.0):
    dx, dy, dz = tx - x, ty - y, tz - z
    return P(x, y, z, math.degrees(math.atan2(dx, dy)), math.degrees(math.atan2(dz, math.hypot(dx, dy))), vf)


# (t0, t1, (start, end))
ST = [
    (0.00, 1.10, (look(-8.1, -6.9, 1.55, -1.2, 0.0, 4.0, 76), look(-7.6, -6.3, 1.55, -1.2, 0.0, 3.7, 72))),       # 0 hook
    (1.25, 2.45, (look(6.2, -6.6, 3.3, -0.3, 0.4, -0.6, 66), look(5.6, -6.0, 3.3, -0.3, 0.4, -0.6, 64))),        # 1 x-ray scan
    (2.60, 4.70, (look(7.4, -7.6, 3.4, 0.0, 0.2, 0.6, 68), look(6.2, -6.4, 3.2, 0.0, 0.2, 0.5, 64))),        # 2 the wrong way (push-in)
    (4.85, 7.40, (look(6.9, -6.4, 5.0, 0.9, -0.7, -0.45, 62), look(5.6, -7.4, 5.0, 0.5, -0.9, -0.45, 60))),      # 3 piles between roots (high)
    (7.55, 9.35, (look(-4.2, -8.6, 1.30, 0.0, -1.2, -0.05, 64), look(-3.0, -8.9, 1.15, 0.0, -1.2, 0.0, 62))),   # 4 the slab floats on the piles
    (9.50, 11.40, (look(10.6, -11.2, 2.9, 0.0, 0.4, 1.7, 62), look(9.7, -10.3, 2.8, 0.0, 0.4, 1.7, 60))),       # 5 walls and glass
    (11.55, 13.40, (look(2.8, -2.9, 2.55, 0.0, 0.0, 1.2, 72), look(2.3, -2.7, 2.35, 0.0, 0.0, 0.9, 70))),       # 6 atrium panes + floor collar
    (13.55, 15.20, (look(7.2, -7.4, 7.6, 0.0, 0.0, 3.0, 64), look(6.4, -6.6, 7.0, 0.0, 0.0, 3.2, 62))),         # 7 roof + roof collar
    (15.35, 16.70, (look(6.5, -9.0, 4.2, 0.0, 0.0, 7.0, 70), look(5.6, -8.4, 4.4, 0.0, 0.0, 7.5, 70))),       # 8 the gust: crown and roof
    (16.85, 19.00, (look(2.45, -1.55, 1.50, 0.25, -0.35, 0.62, 74), look(1.55, -2.45, 1.38, 0.10, -0.50, 0.72, 70))),   # 9 inside: trunk, floor collar, roof ring
    (19.15, 21.40, (look(-1.1, 2.95, 2.05, -4.2, -0.7, 0.5, 74), look(-1.7, 2.85, 1.95, -4.3, -0.3, 0.5, 72))),  # 10 floor, rug, sofa
    (21.55, 24.00, (look(4.4, -1.2, 2.75, 0.0, 0.0, 0.6, 72), look(2.5, -3.5, 2.65, 0.0, 0.0, 0.6, 70))),      # 11 the round bench (orbit)
    (24.15, 26.80, (look(1.6, -3.55, 2.35, 0.3, -1.95, 0.45, 70), look(-0.9, -3.60, 2.30, -0.4, -1.95, 0.45, 68))), # 12 bench drawers
    (26.95, 29.20, (look(-2.7, 1.55, 1.65, -1.2, 3.6, 1.45, 76), look(-0.4, 2.35, 1.60, 0.6, 3.6, 1.45, 74))),  # 13 storage wall
    (29.35, 31.30, (look(3.3, -2.3, 1.80, 5.2, -1.6, 1.60, 68), look(3.4, -0.9, 1.75, 5.2, -0.5, 1.55, 66))),     # 14 kitchen + pantry
    (31.45, 35.90, (look(-3.9, -3.55, 1.65, 0.0, -1.4, 1.2, 70), look(-4.3, -3.65, 1.55, 0.0, -1.4, 1.65, 66))),  # 15 he sits, lights on
    (36.05, DUR, (look(6.4, -14.0, 3.2, 0.3, 0.0, 3.6, 68), look(2.0, -12.6, 7.0, -0.1, 0.0, 4.4, 68))),        # 16 final wide (crane up)
]
LAND = 0.28
CUT_AFTER = {9, 10, 13}                                  # hard cut after these stations (the swing would pass through the trunk)
PANDEG = 12.0


def _pose(a, b, s):
    c = lerp_cam(a, b, s, lift=0.0)
    c['vfov'] = a['vf'] + (b['vf'] - a['vf']) * s
    return c


def shake(c, t):
    for t0, amp in ((LAND, 0.035), (11.92 if False else -9, 0.0)):
        tau = t - t0
        if 0 < tau < 0.6:
            k = math.exp(-tau / 0.11)
            p = np.array(c['pos']) + amp * k * np.array([math.sin(2 * math.pi * 17 * tau), 0.4 * math.cos(2 * math.pi * 13 * tau),
                                                         math.sin(2 * math.pi * 23 * tau + 0.6)])
            c = dict(c); c['pos'] = tuple(p); c['pitch'] = c['pitch'] + 0.9 * k * math.sin(2 * math.pi * 19 * tau)
    return c


def pan_of(i):
    if i == 0 or i == len(ST) - 1:
        return 0.0
    return PANDEG * (0.5 if i in (9, 12) else 1.0) * (1 if i % 2 else -1)


def camera(t):
    if REST and REST_CAM:
        q = [float(v) for v in REST_CAM.split(';')[min(int(t), REST_CAM.count(';'))].split(',')]
        c = look(*q[:6], q[6] if len(q) > 6 else 72); c['vfov'] = c.pop('vf')
        return c
    if REST:
        st = ST[min(len(ST) - 1, int(t))][2]
        c = dict(st[1] if REST_END else st[0])
        c['vfov'] = c.pop('vf')
        return c
    for i, (t0, t1, (a, b)) in enumerate(ST):
        if t < t1 or i == len(ST) - 1:
            u = c01((t - t0) / (t1 - t0))
            if i == len(ST) - 1:
                s = 0.25 * u + 0.75 * (1 - (1 - u) ** 2) * 0.0 + 0.75 * u
            else:
                s = 0.55 * u + 0.45 * (1 - (1 - u) ** 3)
            c = _pose(a, b, s)
            c['yaw'] += pan_of(i) * (s - 0.5)
            return shake(c, t)
        n0 = ST[i + 1][0]
        if t < n0 and i in CUT_AFTER:
            c = _pose(*ST[i + 1][2], 0.0); c['yaw'] -= pan_of(i + 1) * 0.5
            return c
        if t < n0:
            na, nb = ST[i + 1][2]
            u = smooth((t - t1) / (n0 - t1))
            A, Bc = _pose(a, b, 1.0), _pose(na, nb, 0.0)
            A['yaw'] += pan_of(i) * 0.5
            Bc['yaw'] -= pan_of(i + 1) * 0.5
            c = lerp_cam(A, Bc, u, lift=1.5)
            c['vfov'] = A['vfov'] + (Bc['vfov'] - A['vfov']) * u
            return c
    return _pose(*ST[-1][2], 1.0)


# ------------------------------------------------------------------------------------------- beat sheet (seconds)
SLAB_T = (0.06, LAND)                            # the hook slab (SW quadrant) drops and slams
SLAB_LIFT = (1.02, 1.32)                         # it lifts aside for the x-ray
SCAN_T = (1.45, 2.05)                            # the x-ray ring sweeps out, the lawn peels away
GHOST_T = (2.70, 2.98)                           # the ghost slab drops onto the roots
HOT_T = (3.00, 3.75)                             # the roots flash
CRACK_T = 3.18
TILT_T = (3.22, 3.70)
REW_T = (3.95, 4.50)                             # rewind
PILE_T0, PILE_DT, PILE_LEN = 4.95, 0.13, 0.40    # piles drill in one by one
SLABS_T = (7.70, 7.92, 8.14, 8.36)               # the four quadrants settle on the piles (q0 E-N, q1 N-W, q2 W-S (hook), q3 S-E)
REFILL_T = (8.70, 9.20)                          # the lawn scans back under the floating slab
WALL_T = dict(wallW=9.62, wallN=9.86, wallE=10.10)
GLASS_T = 10.38                                  # frames, then panes
APANE_T = [11.68 + 0.16 * k for k in range(6)]
FCOL_T = [12.68, 12.84, 13.00, 13.16]
ROOF_T = (13.72, 13.98)
RCOL_T = (14.40, 14.60)
GUST_T = (15.35, 19.00)
OAK_T = [19.02 + 0.10 * k for k in range(8)]
RUG_T = 19.95
SOFA_T = 20.30
SCUSH_T = 20.55
SPIL_T = 20.72
CT_T = 20.85
BENCH_T = [21.75 + 0.11 * k for k in range(NB)]
BCUSH_T = [23.12 + 0.05 * k for k in range(NB)]
BDR_T = [(24.30, 24.62, 26.25, 26.50), (24.70, 25.02, 26.33, 26.58), (25.10, 25.42, 26.41, 26.66), (25.50, 25.82, 26.49, 26.74)]
SWALL_T = 27.05
CUB_T = [27.35 + 0.22 * j for j in range(5)]
BASK_T = [(28.40, 28.70, 29.00, 29.25), (28.55, 28.85, 29.10, 29.35)]
KBASE_T, KTOP_T, KSINK_T = 29.45, 29.66, 29.80
KSHELF_T = (29.92, 30.10)
KSH_T = (30.20, 30.42)
KDR_T = [(30.55, 30.80, 31.20, 31.40), (30.80, 31.05, 31.35, 31.55)]
PAN_T = (29.95, 30.30, 31.00, 31.30)             # pantry door opens / closes
DOOR_T = (31.55, 31.95)                          # the glass slider opens
WALK_T = [(31.70, (0.20, -6.40, 0.0)), (33.10, (0.10, -3.20, 0.0)), (33.95, (-0.95, -2.03, -30.0))]
SIT_T = (33.95, 34.70)
LEAN_T = (34.90, 35.50)
LIGHTS_T = 34.60
FINAL_T = 36.05


def ramp(t, on, off=1e9, r=0.08):
    return c01((t - on) / r) * (1 - c01((t - off) / r))


def drawer_u(t, o0, o1, c0, c1):
    """0 closed .. 1 open: out between o0..o1 (ease out), back between c0..c1."""
    if t < o0:
        return 0.0
    if t < o1:
        return eoc((t - o0) / (o1 - o0))
    if t < c0:
        return 1.0
    return 1.0 - smooth((t - c0) / (c1 - c0))


def gust(t):
    """Wind envelope 0..1 (two gusts in the sway demo)."""
    a = 0.0
    for (g0, g1) in ((15.40, 17.20), (16.90, 18.95), (36.2, 40.6)):
        if g0 < t < g1:
            u = (t - g0) / (g1 - g0)
            a = max(a, (math.sin(math.pi * u) ** 1.5) * (0.45 if g0 > 30 else 1.0))
    return a


def tree_M(t):
    """The tree: a lean when the ghost slab cracks (then rewinds) and the wind sway."""
    ax = 0.0; ay = 0.0
    lean = 0.0
    if TILT_T[0] < t < REW_T[1]:
        if t < TILT_T[1]:
            lean = eoc((t - TILT_T[0]) / (TILT_T[1] - TILT_T[0]))
        elif t < REW_T[0]:
            lean = 1.0
        else:
            lean = 1.0 - smooth((t - REW_T[0]) / (REW_T[1] - REW_T[0]))
    g = gust(t)
    sw = g * (math.sin(2 * math.pi * 0.9 * (t - 15.5)) * 0.8 + 0.35)
    a_sw = math.radians(3.3 * sw)                # sway east-west (across the screen seen from the south)
    a_ln = math.radians(7.5 * lean)              # the lean, toward the north-east (sideways seen from the south-east)
    q = math.radians(45.0)
    return about(tuple(SWAY_P), R('y', a_sw) @ R('z', q) @ R('y', a_ln) @ R('z', -q))


def ring_follow(t, z, frac):
    """Translation that moves a ring at height z by frac of the trunk's motion there."""
    M = tree_M(t)
    p = np.array([0.0, 0.0, z, 1.0])
    d = (M @ p)[:3] - p[:3]
    return T(*(frac * d))


# ------------------------------------------------------------------------------------------- lights (fixed slots)
LSKY = (2.4, 2.6, 3.0)
LSUN = (26000.0, 25000.0, 23000.0)
LFILL = (1.9, 1.88, 1.85)
LBOX = (7.5, 7.3, 7.0)


def kk(L, f):
    return tuple(v * f for v in L)


def lights(mats4, vis):
    t = mats4['_t'][0, 3] if '_t' in mats4 else (TEND if REST else 0.0)
    if REST:
        t = TEND
    pv = 0.0 if BLENDER_RUN else 1.0
    Ls = []
    Ls.append(rect_light((-20.0, -20.0, 30.0), (0.0, 40.0, 0.0), (40.0, 0.0, 0.0), kk(LSKY, pv), always=1))               # 0 sky (down)
    sc = np.array([0.0, -1.0, 1.5]) - SUN_DIR * 40.0
    Ls.append(spot_rect(tuple(sc), tuple(SUN_DIR), 0.7, kk(LSUN, pv), 0.0))                                           # 1 sun
    inside = ramp(t, ROOF_T[0] - 0.3, r=0.4)
    Ls.append(facing((0.0, -HY + 0.30, 1.9), (0, 1, -0.15), 10.0, 2.3, kk(LFILL, 1.25 * inside)))                     # 2 fill in from the glass
    Ls.append(facing((-1.0, HY - 0.9, ZC - 0.15), (0, -0.6, -1), 7.0, 1.0, kk(LFILL, 0.9 * inside)))                  # 3 fill from the north
    on = ramp(t, LIGHTS_T, r=0.25)
    for k, (x, y) in enumerate(((-3.2, -1.6), (-3.2, 1.6), (3.0, -1.6), (3.0, 1.6))):
        Ls.append(rect_light((x - 0.08, y - 0.08, ZC - 0.004), (0.16, 0, 0), (0, 0.16, 0), kk(LBOX, 2.2 * on)))    # 4-7 downlights
    Ls.append(rect_light((KX1 - 0.28, KY[0] + 0.25, ZF + 1.543), (0.03, 0, 0), (0, KY[1] - KY[0] - 0.5, 0), kk(LBOX, 2.6 * on)))   # 8 shelf strip
    Ls.append(sphere_light((-4.95, 1.75, ZF + 1.48), 0.03, kk((60.0, 52.0, 40.0), on)))                               # 9 floor lamp
    Ls.append(sphere_light((KX0 + 0.10, -0.3, ZC - 0.88), 0.03, kk((60.0, 52.0, 40.0), on)))                          # 10 pendant
    bd = max(ramp(t, BDR_T[0][0] - 0.2, BDR_T[-1][3] + 0.1, 0.2), 0.0)
    Ls.append(facing((0.4, -3.30, 1.45), (0, 1, -0.9), 2.4, 1.0, kk(LFILL, 1.6 * bd)))                               # 11 into the bench drawers
    sw_ = ramp(t, SWALL_T - 0.3, CUB_T[-1] + 1.2, 0.3)
    Ls.append(facing((-0.6, 1.2, 2.6), (0, 1, -0.45), 7.0, 1.4, kk(LFILL, 2.2 * sw_)))                                # 12 onto the storage wall
    fc = ramp(t, FCOL_T[0] - 0.4, GUST_T[1] + 0.2, 0.3)
    Ls.append(facing((0.9, -2.0, 1.8), (-0.3, 0.6, -1), 1.2, 0.8, kk(LFILL, 1.4 * fc)))                              # 13 on the floor collar
    xr = ramp(t, SCAN_T[0] - 0.2, REFILL_T[1] + 0.3, 0.3)
    Ls.append(facing((3.5, -5.0, 2.8), (-0.55, 0.65, -0.55), 4.0, 2.0, kk(LFILL, 1.2 * xr)))                          # 14 into the pit
    kf = ramp(t, KBASE_T - 0.4, KDR_T[-1][3] + 0.3, 0.3)
    us = ramp(t, SLABS_T[0] - 0.5, REFILL_T[1] + 0.2, 0.3)
    Ls.append(facing((-0.6, -6.2, -0.05), (0, 1, 0.08), 5.0, 0.5, kk(LFILL, 1.6 * us)))                               # 15 under the slab
    Ls.append(facing((3.6, -0.3, 2.6), (1, 0.1, -0.45), 1.4, 4.2, kk(LFILL, 1.8 * kf)))                               # 16 onto the kitchen
    for k in range(4):                                                                                                # 17-20 inside the atrium
        th = math.radians(45 + 90 * k)
        Ls.append(facing((1.30 * math.cos(th), 1.30 * math.sin(th), ZC - 0.25), (-math.cos(th), -math.sin(th), -1.1), 0.5, 0.25,
                         kk(LFILL, 2.6 * inside)))
    return Ls


BLENDER = dict(
    exposure=-0.25,
    persistent=False,
    look='AgX - Medium High Contrast',
    separate=[],
    glass=[],
    translucent={},
    fill_lights=[2, 3, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20],
    wood_scale=(55.0, 1.6),
    bake_px={'floor': 0.0015},
    shutter=0.35,
    geo_bevel=0.004,
    geo_bevel_skip=('room', 'skybox', 'tree', 'roots', 'trunkbase', 'lid', 'scanring', 'ghost', 'crack', 'pile', 'm_', 'dust', 'wisp',
                    'apane', 'asill', 'ahead', 'fcol', 'rcol', 'agrav', 'oculus', 'gdoor', 'gpane', 'wallWg', 'blind', 'bcush', 'bdr', 'cub',
                    'kp', 'ksh', 'pantryc', 'kdr', 'scush', 'spil', 'sofa', 'fplant', 'kplant', 'kbowl', 'kfruit', 'cvase', 'sbasket',
                    'ctable', 'flamp', 'kpend', 'ktap', 'kled', 'cbooks', 'slab', 'oak'),
    transparent_bounces=8,
)


EXP_KEYS = [(0.0, 1.20, 0.20), (15.35, 16.70, 0.70), (29.35, 31.30, -0.22), (24.15, 26.80, -0.12), (36.05, 37.6, 0.30), (16.85, 19.0, 0.62), (21.55, 24.0, 0.78), (11.55, 13.4, 0.45), (31.45, 33.6, 0.30), (37.6, 40.5, 0.50)]


def world_hook(bpy, sc, world):
    """Blender only: the HDRI sky, the tree stretched up and pruned over the roof, the ghost and fx shaders."""
    from mathutils import Matrix
    if ph is None:
        return
    path = os.path.join(ph.ASSETS, 'hdri', f'{HDRI}_1k.hdr')
    if not os.path.exists(path):
        url = ph._pick(ph.files(HDRI)['hdri'], '1k')['hdr']['url']
        ph._get(url, path)
    img = bpy.data.images.load(path)
    px = np.array(img.pixels[:], np.float32).reshape(img.size[1], img.size[0], 4)[..., :3].sum(-1)
    iy, ix = np.unravel_index(int(px.argmax()), px.shape)
    u = (ix + 0.5) / img.size[0]
    sun_az_img = 180.0 - (u - 0.5) * 360.0
    want = 90.0 - SUN_AZ
    rot = math.radians(sun_az_img - want)
    nt = world.node_tree
    bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
    env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = img
    mp = nt.nodes.new('ShaderNodeMapping'); tc = nt.nodes.new('ShaderNodeTexCoord')
    mp.inputs['Rotation'].default_value = (0.0, 0.0, rot)
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
    nt.links.new(env.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = float(os.environ.get('TR_HDRI', '1.5'))

    # the tree: stretch the model up about the lawn (so its crown clears the roof) and prune what still hangs below it
    sz = TREE_Z / TREE_XY
    S_ = Matrix.Diagonal((1.0, 1.0, sz, 1.0))
    cut_z = ZR + 0.35
    n_del = 0
    for o in bpy.data.objects:
        if o.type != 'MESH' or TREE_ID not in o.name and not any(TREE_ID in (m.name if m else '') for m in o.data.materials):
            continue
        me = o.data
        me.transform(S_)
        V = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3)
        mi = np.zeros(len(me.polygons), int); me.polygons.foreach_get('material_index', mi)
        fs = np.zeros(len(me.polygons) * 0 + 0)
        import bmesh
        bm = bmesh.new(); bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        kill = []
        for f in bm.faces:
            mname = me.materials[f.material_index].name if f.material_index < len(me.materials) else ''
            zs = [v.co.z for v in f.verts]; xs = [v.co.x for v in f.verts]; ys = [v.co.y for v in f.verts]
            zmin = min(zs)
            inside = (min(xs) < HX + 0.8 and max(xs) > -HX - 0.8 and min(ys) < HY + 0.8 and max(ys) > -HY - 0.8)
            if not inside or zmin > cut_z:
                continue
            if mname.endswith('_leaves') or mname.endswith('_branches'):
                kill.append(f)
            else:
                r = max(math.hypot(x, y) for x, y in zip(xs, ys))
                if r > ROC - 0.12 and zmin > ZSB - 0.2:
                    kill.append(f)
        n_del = len(kill)
        bmesh.ops.delete(bm, geom=kill, context='FACES')
        bm.to_mesh(me); bm.free(); me.update()
        for m in me.materials:                       # paler bark, a touch greener leaves
            if m is None or not m.use_nodes:
                continue
            bs = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
            if bs is None:
                continue
            if not (m.name.endswith('_leaves')):
                lk = bs.inputs['Base Color'].links
                if lk:
                    src = lk[0].from_socket
                    hsv = m.node_tree.nodes.new('ShaderNodeHueSaturation')
                    hsv.inputs['Value'].default_value = float(os.environ.get('TR_BARK', '2.3'))
                    hsv.inputs['Saturation'].default_value = 0.8
                    m.node_tree.links.new(src, hsv.inputs['Color'])
                    m.node_tree.links.new(hsv.outputs['Color'], bs.inputs['Base Color'])
    print(f'world_hook: tree stretched x{sz:.2f}, {n_del} faces pruned under z {cut_z:.2f}', flush=True)

    def alpha_card(mname, col, emis, alpha, stretch=(1.0, 1.0)):
        dm = bpy.data.materials.get(mname)
        if dm is None:
            return
        dn, dl = dm.node_tree.nodes, dm.node_tree.links
        dn.clear()
        o = dn.new('ShaderNodeOutputMaterial'); tr = dn.new('ShaderNodeBsdfTransparent')
        df = dn.new('ShaderNodeBsdfPrincipled')
        df.inputs['Base Color'].default_value = (*col, 1.0); df.inputs['Roughness'].default_value = 1.0
        df.inputs['Emission Color'].default_value = (*col, 1.0); df.inputs['Emission Strength'].default_value = emis
        tc = dn.new('ShaderNodeTexCoord')
        mpn = dn.new('ShaderNodeMapping'); mpn.inputs['Scale'].default_value = (stretch[0], 1.0, stretch[1])
        dl.new(tc.outputs['Object'], mpn.inputs['Vector'])
        ln = dn.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'
        mr = dn.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 0.5
        mr.inputs['To Min'].default_value = 1.0; mr.inputs['To Max'].default_value = 0.0
        pw = dn.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.0
        nz = dn.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 4.0; nz.inputs['Detail'].default_value = 4.0
        m1 = dn.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'
        m2 = dn.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; m2.inputs[1].default_value = alpha
        mc = dn.new('ShaderNodeMath'); mc.operation = 'MINIMUM'; mc.inputs[1].default_value = 0.85
        mx = dn.new('ShaderNodeMixShader')
        dl.new(mpn.outputs['Vector'], ln.inputs[0]); dl.new(ln.outputs['Value'], mr.inputs['Value'])
        dl.new(mr.outputs['Result'], pw.inputs[0]); dl.new(tc.outputs['Object'], nz.inputs['Vector'])
        dl.new(pw.outputs['Value'], m1.inputs[0]); dl.new(nz.outputs['Fac'], m1.inputs[1])
        dl.new(m1.outputs['Value'], m2.inputs[0]); dl.new(m2.outputs['Value'], mc.inputs[0])
        dl.new(mc.outputs['Value'], mx.inputs['Fac'])
        dl.new(tr.outputs['BSDF'], mx.inputs[1]); dl.new(df.outputs['BSDF'], mx.inputs[2])
        dl.new(mx.outputs['Shader'], o.inputs['Surface'])
    alpha_card('dust', (0.86, 0.83, 0.78), 0.25, 0.55)
    alpha_card('wisp', (0.95, 0.97, 1.0), 0.9, 1.3, stretch=(1.0, 1.0))
    glm = bpy.data.materials.get('glass')
    if glm is not None:
        gn, gl = glm.node_tree.nodes, glm.node_tree.links
        gn.clear()
        o = gn.new('ShaderNodeOutputMaterial'); tr = gn.new('ShaderNodeBsdfTransparent')
        gs = gn.new('ShaderNodeBsdfGlossy'); gs.inputs['Roughness'].default_value = 0.03
        fr = gn.new('ShaderNodeFresnel'); fr.inputs['IOR'].default_value = 1.5
        mx = gn.new('ShaderNodeMixShader')
        gl.new(fr.outputs['Fac'], mx.inputs['Fac']); gl.new(tr.outputs['BSDF'], mx.inputs[1]); gl.new(gs.outputs['BSDF'], mx.inputs[2])
        gl.new(mx.outputs['Shader'], o.inputs['Surface'])
    gm = bpy.data.materials.get('ghost')              # the ghost slab: pale, see-through
    if gm is not None:
        gn, gl = gm.node_tree.nodes, gm.node_tree.links
        out = next(n for n in gn if n.type == 'OUTPUT_MATERIAL')
        bs = next(n for n in gn if n.type == 'BSDF_PRINCIPLED')
        bs.inputs['Emission Color'].default_value = (0.92, 0.95, 1.0, 1.0); bs.inputs['Emission Strength'].default_value = 0.35
        tr = gn.new('ShaderNodeBsdfTransparent'); mx = gn.new('ShaderNodeMixShader')
        mx.inputs['Fac'].default_value = 0.42
        gl.new(tr.outputs['BSDF'], mx.inputs[1]); gl.new(bs.outputs['BSDF'], mx.inputs[2])
        gl.new(mx.outputs['Shader'], out.inputs['Surface'])
    base = BLENDER['exposure']
    for f in range(int(round(DUR * FPS))):              # per-shot exposure (EV) from the graded Blender stills
        tt = f / FPS
        ev_ = 0.0
        for (a0, a1, v) in EXP_KEYS:
            ev_ += v * c01((tt - a0 + 0.15) / 0.15) * c01((a1 + 0.15 - tt) / 0.15)
        sc.view_settings.exposure = base + ev_
        sc.keyframe_insert(data_path='view_settings.exposure', frame=f + 1)
    if EXT_BOOST:
        for f in range(int(round(DUR * FPS))):
            c = camera(f / FPS)
            x, y = c['pos'][0], c['pos'][1]
            ext = 1.0 if (abs(x) > HX or abs(y) > HY or c['pos'][2] > ZR) else 0.0
            sc.view_settings.exposure = base + EXT_BOOST * ext
            sc.keyframe_insert(data_path='view_settings.exposure', frame=f + 1)
    print(f'world_hook: {HDRI}, rotation {math.degrees(rot):.1f} deg', flush=True)


# ------------------------------------------------------------------------------------------- the timeline
def timeline():
    tl = Timeline(rk, FPS)
    tl.custom('_t', lambda t: (T(t, 0, 0), False))
    ev = tl.ev

    def C(name, fn):
        if REST:
            tl.custom(name, lambda t: fn(TEND))
        else:
            tl.custom(name, fn)

    def appear(name, t_on, t_off=None):
        C(name, lambda t: (I4, t >= t_on and (t_off is None or t < t_off)))

    def drop(name, t0, t1, h, kind='tick', strength=0.5, parent=None):
        f = tl.drop(name, t0, t1, h, 0.05, strength, kind, parent=parent)
        if REST:
            tl.custom(name, lambda t: f(TEND))
        return f

    def slide(name, t0, t1, off, kind='thud', strength=0.6, back=1.0):
        f = tl.slide(name, t0, t1, off, back, strength, kind)
        if REST:
            tl.custom(name, lambda t: f(TEND))
        return f

    def hide_until(name, t_on, fn=None):
        if fn is None:
            C(name, lambda t: (I4, t >= t_on))
        else:
            C(name, lambda t: (fn(t)[0], t >= t_on and fn(t)[1]))

    # ================= the tree, the ground, the x-ray
    C('tree', lambda t: (tree_M(t), True))
    C('trunkbase', lambda t: (tree_M(t), True))
    for k in range(NLID):
        def lid(t, k=k):
            off = SCAN_T[0] + (SCAN_T[1] - SCAN_T[0]) * (k + 0.5) / NLID
            back = REFILL_T[0] + (REFILL_T[1] - REFILL_T[0]) * (k + 0.5) / NLID
            return I4, not (off <= t < back)
        C(f'lid{k}', lid)

    def scanring(t):
        for (a, b) in (SCAN_T, REFILL_T):
            if a - 0.04 <= t <= b + 0.04:
                u = c01((t - a) / (b - a))
                r = RH + (PIT_R - RH) * u
                return T(0, 0, 0) @ S(r, r, 1.0), True
        return I4, False
    C('scanring', scanring)
    ev(SCAN_T[0], 'scan', 0.55, 'swish'); ev(SCAN_T[0] + 0.05, 'scan_hum', 0.5, 'hum'); tl.events[-1]['dur'] = SCAN_T[1] - SCAN_T[0] + 0.1
    ev(SCAN_T[1], 'scan_end', 0.5, 'chime2')
    ev(REFILL_T[0], 'refill', 0.45, 'swish'); ev(REFILL_T[1], 'refill_end', 0.4, 'chime2')
    appear('roots', SCAN_T[0] - 0.05)
    C('marks', lambda t: (I4, t < SCAN_T[0] + 0.12))

    # ghost: drop, crack, tilt, rewind
    def ghost_u(t):
        if t < GHOST_T[0] or t > REW_T[1] + 0.02:
            return None
        if t < GHOST_T[1]:
            return 1 - (1 - (t - GHOST_T[0]) / (GHOST_T[1] - GHOST_T[0])) ** 2        # falling (accelerating)
        if t < REW_T[0]:
            return 1.0
        return 1.0 - smooth((t - REW_T[0]) / (REW_T[1] - REW_T[0]))

    def lean_u(t):
        if t < TILT_T[0] or t > REW_T[1]:
            return 0.0
        if t < TILT_T[1]:
            return eoc((t - TILT_T[0]) / (TILT_T[1] - TILT_T[0]))
        if t < REW_T[0]:
            return 1.0
        return 1.0 - smooth((t - REW_T[0]) / (REW_T[1] - REW_T[0]))

    def ghost(side):
        def f(t):
            u = ghost_u(t)
            if u is None:
                return I4, False
            z = 1.6 * (1 - u)
            if t > REW_T[0] and u < 0.25:
                return I4, False
            a = math.radians(6.0) * lean_u(t) * side
            M = T(0, 0, z) @ about((0.12, 0.0, -0.02), R('y', -a))
            return M, True
        return f
    C('ghostW', ghost(1)); C('ghostE', ghost(-1))
    def crack(t):
        u = ghost_u(t)
        if u is None or t < CRACK_T:
            return I4, False
        if t > REW_T[0]:
            return I4, False
        return T(0, 0, 1.6 * (1 - u)), True
    C('crack', crack)
    ev(GHOST_T[0] - 0.25, 'ghost_whoosh', 0.4, 'swish')
    ev(GHOST_T[1], 'ghost_land', 1.0, 'deep'); ev(GHOST_T[1] + 0.01, 'ghost_land2', 0.7, 'thud')
    ev(CRACK_T, 'crack', 0.9, 'kw_crack')
    ev(TILT_T[0] + 0.05, 'lean', 0.5, 'creak'); tl.events[-1]['dur'] = TILT_T[1] - TILT_T[0]
    ev(TILT_T[0] + 0.30, 'lean_bonk', 0.4, 'bonk')
    ev(REW_T[0], 'rewind', 0.7, 'tr_rewind'); tl.events[-1]['dur'] = REW_T[1] - REW_T[0]

    def hot(t):
        if not (HOT_T[0] <= t <= HOT_T[1]):
            return I4, False
        u = (t - HOT_T[0]) / (HOT_T[1] - HOT_T[0])
        return I4, (u > 0.55) or (int(u * 9) % 2 == 0)
    C('roots_hot', hot)
    ev(HOT_T[0], 'hot1', 0.35, 'bip'); ev(HOT_T[0] + 0.17, 'hot2', 0.35, 'bip'); ev(HOT_T[0] + 0.34, 'hot3', 0.4, 'bip')

    # piles: each drills down spinning, between the roots
    for k, (x, y) in enumerate(PILES):
        t0 = PILE_T0 + PILE_DT * k
        t1 = t0 + PILE_LEN

        def pile(t, x=x, y=y, t0=t0, t1=t1):
            if t < t0:
                return I4, False
            u = c01((t - t0) / (t1 - t0))
            z = 2.2 * (1 - eoc(u))
            spin = 4 * math.pi * (1 - eoc(u))
            return T(0, 0, z) @ about((x, y, 0), R('z', spin)), True
        C(f'pile{k}', pile)
        ev(t0 + 0.08, f'pile{k}_drill', 0.5, 'tr_drill'); tl.events[-1]['dur'] = PILE_LEN - 0.08
        ev(t1, f'pile{k}', 0.5 + 0.02 * (k % 3), 'clunk')

    # the slab: the hook quadrant (q2, south-west) slams at 0.28 s, lifts aside for the x-ray, settles again with the rest
    lift_dir = np.array([-1.0, -1.0, 0.0]) / math.sqrt(2)

    def slab_hook(t):
        if t < SLAB_T[0]:
            return I4, False
        if t < SLAB_T[1]:
            u = (t - SLAB_T[0]) / (SLAB_T[1] - SLAB_T[0])
            return T(0, 0, 2.3 * (1 - u * u)), True
        if t < SLAB_LIFT[0]:
            tau = t - SLAB_T[1]
            return T(0, 0, 0.04 * math.exp(-tau / 0.06) * abs(math.sin(math.pi * tau / 0.1))), True
        if t < SLABS_T[2] - 0.45:
            u = smooth((t - SLAB_LIFT[0]) / (SLAB_LIFT[1] - SLAB_LIFT[0]))
            return T(*(lift_dir * 9.0 * u + np.array([0, 0, 6.0 * u]))), True
        u = c01((t - (SLABS_T[2] - 0.45)) / 0.45)
        e = 1 - (1 - u) ** 2
        if u >= 1:
            tau = t - SLABS_T[2]
            return T(0, 0, 0.03 * math.exp(-tau / 0.06) * abs(math.sin(math.pi * tau / 0.1))), True
        return T(*(lift_dir * 9.0 * (1 - smooth(u)) + np.array([0, 0, 6.0 * (1 - e)]))), True
    C('slab2', slab_hook)
    ev(LAND, 'hook_slam', 1.0, 'deep'); ev(LAND + 0.01, 'hook_slam2', 0.8, 'thud'); ev(LAND + 0.03, 'hook_slam3', 0.5, 'clank')
    ev(SLAB_LIFT[0] + 0.1, 'slab_lift', 0.45, 'swish')
    for q in (0, 1, 3):
        drop(f'slab{q}', SLABS_T[q] - 0.40, SLABS_T[q], 1.8, 'thud', 0.85)
    ev(SLABS_T[2], 'slab2_land', 0.85, 'thud')
    ev(SLABS_T[3] + 0.05, 'slabs_done', 0.4, 'chime2')
    for k in range(len(DUST)):
        x, y, sz = DUST[k]

        def dust(t, x=x, y=y, sz=sz, k=k):
            tau = t - LAND - 0.02 * (k % 3)
            if tau < 0 or tau > 1.2:
                return I4, False
            g = sz * (0.45 + 1.1 * eoc(tau / 0.8)) * (1 - 0.85 * smooth((tau - 0.5) / 0.7))
            c = np.array([x, y, 0.25]) + np.array([-0.4, -0.4, 0.0]) * 0.65 * eoc(tau / 1.0) + np.array([0, 0, 0.30 * eoc(tau / 1.0)])
            cp = np.array(camera(t)['pos'])
            d = cp - c; d[2] = 0.0; d /= np.linalg.norm(d) + 1e-9
            yaw = math.atan2(d[0], -d[1])
            return T(*c) @ R('z', yaw) @ S(g, g, g * 0.7), True
        tl.custom(f'dust{k}', dust if not REST else (lambda t: (I4, False)))

    # ================= the shell
    for nm, t1 in WALL_T.items():
        off = {'wallW': (-3.0, 0, 0), 'wallN': (0, 3.0, 0), 'wallE': (3.0, 0, 0)}[nm]
        slide(nm, t1 - 0.30, t1, off, 'thud', 0.8)
    appear('gstep', WALL_T['wallW'])
    slide('wallWg', WALL_T['wallW'] + 0.10, WALL_T['wallW'] + 0.30, (-0.8, 0, 0), 'tick', 0.4)
    drop('blind', WALL_T['wallW'] + 0.22, WALL_T['wallW'] + 0.40, 0.4, 'zip', 0.4)
    slide('gframe', GLASS_T - 0.25, GLASS_T, (0, -2.5, 0), 'clank', 0.7)
    for k in range(len(BAYS) - 1):
        nm = 'gdoor' if k == 2 else f'gpane{k}'
        t1 = GLASS_T + 0.20 + 0.12 * k
        g = tl.slide(nm, t1 - 0.22, t1, (0, -1.4, 0), 0.6, 0.45, 'click')
        if nm == 'gdoor':
            def gdoor(t, g=g):
                M, v = g(TEND if REST else t)
                u = smooth(c01(((TEND if REST else t) - DOOR_T[0]) / (DOOR_T[1] - DOOR_T[0])))
                return T(-2.1 * u, 0.08 * min(1.0, u * 4), 0) @ M, v
            tl.custom('gdoor', gdoor)
        elif REST:
            tl.custom(nm, lambda t, g=g: g(TEND))
    ev(DOOR_T[0] + 0.02, 'door_open', 0.45, 'zip'); tl.events[-1]['len'] = DOOR_T[1] - DOOR_T[0]
    # atrium panes slide down one by one (no roof yet), the sill and head rings first
    drop('asill', APANE_T[0] - 0.30, APANE_T[0] - 0.12, 0.6, 'tick', 0.4)
    drop('ahead', APANE_T[0] - 0.24, APANE_T[0] - 0.04, 1.5, 'tick', 0.4)
    drop('agrav', APANE_T[0] - 0.36, APANE_T[0] - 0.18, 0.3, 'tick', 0.3)
    for k in range(6):
        f = tl.slide(f'apane{k}', APANE_T[k] - 0.22, APANE_T[k], (0, 0, 2.6), 0.7, 0.5, 'click')
        if REST:
            tl.custom(f'apane{k}', lambda t, f=f: f(TEND))
        ev(APANE_T[k] + 0.01, f'apane{k}_t', 0.3, 'tink')
    # floor collar: clamp ring, bellows, skirt (the inner pieces ride the trunk's sway)
    for k in range(4):
        frac = (0.0, 0.33, 0.66, 1.0)[k]
        z = ZSL + 0.05

        def col(t, k=k, frac=frac, z=z):
            t1 = FCOL_T[k]
            if t < t1 - 0.22:
                return I4, False
            u = c01((t - (t1 - 0.22)) / 0.22)
            s = 0.6 + 0.4 * eob(u, 1.6)
            Mr = about((0, 0, z), S(s, s, 1.0)) @ T(0, 0, 0.5 * (1 - eoc(u)))
            if k in (1, 2):                        # the bellows squash as the trunk pushes over
                dx = abs(float(tree_M(t)[0, 2]) * (z - SWAY_P[2]))
                q = min(1.0, dx / 0.10)
                Mr = about((0, 0, z), S(1.0 + 0.06 * q, 1.0, 1.0 - 0.45 * q)) @ Mr
            return ring_follow(t, z, frac) @ Mr, True
        C(f'fcol{k}', col)
        ev(FCOL_T[k], f'fcol{k}_t', 0.5, 'bwomp' if k == 3 else 'boing' if k == 1 else 'clunk')
    # the roof halves slide in from east and west, the opening's collar rings
    slide('roofE', ROOF_T[0] - 0.32, ROOF_T[0], (6.5, 0, 0.0), 'deep', 1.0)
    slide('roofW', ROOF_T[1] - 0.32, ROOF_T[1], (-6.5, 0, 0.0), 'deep', 1.0)
    drop('parapet', ROOF_T[1] + 0.10, ROOF_T[1] + 0.28, 0.6, 'clack', 0.5)
    drop('oculus', ROOF_T[1] + 0.20, ROOF_T[1] + 0.36, 0.8, 'tink', 0.5)
    for k in range(2):
        frac = (0.0, 0.6)[k]

        def rcol(t, k=k, frac=frac):
            t1 = RCOL_T[k]
            if t < t1 - 0.22:
                return I4, False
            u = c01((t - (t1 - 0.22)) / 0.22)
            s = 0.6 + 0.4 * eob(u, 1.6)
            return ring_follow(t, ZR, frac) @ about((0, 0, ZR), S(s, s, 1.0)) @ T(0, 0, 0.6 * (1 - eoc(u))), True
        C(f'rcol{k}', rcol)
        ev(RCOL_T[k], f'rcol{k}_t', 0.5, 'bwomp' if k else 'clunk')
    # the gust: soft wisps streak across in front of the tree
    rngw = np.random.default_rng(5)
    WP = [(rngw.uniform(-6, 6), rngw.uniform(-9, -4), rngw.uniform(1.0, 8.0), rngw.uniform(0, 1.6)) for _ in range(NWISP)]
    for k, (x0, y0, z0, dt0) in enumerate(WP):
        def wisp(t, x0=x0, y0=y0, z0=z0, dt0=dt0, k=k):
            tt = t - GUST_T[0] - dt0
            per = 1.7
            if tt < 0 or t > 17.05:
                return I4, False
            ph_ = (tt % per) / per
            x = -9.0 + 18.0 * ph_ + 0.6 * x0 * 0.1
            z = z0 + 0.5 * math.sin(2 * math.pi * ph_ + k)
            cp = np.array(camera(t)['pos'])
            c = np.array([x, y0 if t < 17.1 else -1.6 - 0.25 * (k % 3), z if t < 17.1 else ZSL + 0.4 + 0.25 * (k % 4)])
            d = cp - c; d[2] = 0; d /= np.linalg.norm(d) + 1e-9
            yaw = math.atan2(d[0], -d[1])
            a = math.sin(math.pi * ph_)
            g = 1.0 if t < 17.1 else 0.35
            return T(*c) @ R('z', yaw) @ S(2.2 * g * (0.4 + a), 1.0, 0.18 * g * (0.4 + a)), a > 0.08
        tl.custom(f'wisp{k}', wisp if not REST else (lambda t: (I4, False)))
    ev(GUST_T[0] + 0.2, 'gust1', 0.6, 'tr_wind'); tl.events[-1]['dur'] = 1.8
    ev(17.2, 'gust2', 0.55, 'tr_wind'); tl.events[-1]['dur'] = 1.7
    ev(16.2, 'rustle', 0.3, 'creak'); tl.events[-1]['dur'] = 0.9
    for k in range(5):
        ev(17.05 + 0.555 * k, f'flex{k}', 0.35, 'boing')

    # ================= the room
    for k in range(8):
        kk_ = (3, 4, 2, 5, 1, 6, 0, 7).index(k)
        drop(f'oak{k}', OAK_T[kk_] - 0.18, OAK_T[kk_], 0.5, 'clack', 0.5)
    f = tl.custom('rug', lambda t: (about((RUG[0], 0, ZF), S(max(0.02, eoc(c01((t - (RUG_T - 0.30)) / 0.30))), 1, 1)), t >= RUG_T - 0.30))
    if REST:
        tl.custom('rug', lambda t: (I4, True))
    ev(RUG_T, 'rug', 0.5, 'swish')
    slide('sofa', SOFA_T - 0.30, SOFA_T, (0, 2.0, 0), 'thud', 0.8)
    for k in range(3):
        drop(f'scush{k}', SCUSH_T + 0.06 * k - 0.16, SCUSH_T + 0.06 * k, 0.5, 'pip', 0.4)
    for k in range(4):
        drop(f'spil{k}', SPIL_T + 0.07 * k - 0.16, SPIL_T + 0.07 * k, 0.5, 'pip', 0.35)
    drop('ctable', CT_T - 0.2, CT_T, 0.8, 'thud', 0.5)
    drop('cbooks', CT_T + 0.12, CT_T + 0.26, 0.4, 'tick', 0.3)
    drop('cvase', CT_T + 0.20, CT_T + 0.34, 0.4, 'clink', 0.4)
    drop('sbasket', CT_T + 0.30, CT_T + 0.46, 0.5, 'tick', 0.4)
    drop('fplant', CT_T + 0.40, CT_T + 0.58, 0.6, 'pip', 0.4)
    drop('flamp', CT_T + 0.48, CT_T + 0.66, 0.7, 'tick', 0.4)
    appear('flamp_b', CT_T + 0.66)
    # bench: facets land in a cascade round the trunk, then the cushions
    for k in range(NB):
        drop(f'bench{k}', BENCH_T[k] - 0.18, BENCH_T[k], 0.7, 'clack', 0.55)
        drop(f'bcush{k}', BCUSH_T[k] - 0.14, BCUSH_T[k], 0.35, 'pip', 0.3)
    # bench drawers pull out radially (packed), then close
    for i, (a, what) in enumerate(BENCH_DR):
        th = math.radians(a)
        dvec = np.array([math.cos(th), math.sin(th), 0.0])
        o0, o1, c0, c1 = BDR_T[i]
        bt = BENCH_T[[k for k in range(NB) if abs(((-90 + 30 * k) - a + 540) % 360 - 180) < 1][0]]

        def drw(t, dvec=dvec, o0=o0, o1=o1, c0=c0, c1=c1, bt=bt):
            u = drawer_u(t, o0, o1, c0, c1)
            z = 0.7 * (1 - c01((t - (bt - 0.18)) / 0.18) ** 2) if t < bt else 0.0
            return T(*(dvec * 0.40 * u)) @ T(0, 0, z), t >= bt - 0.18
        C(f'bdr{i}', drw); C(f'bdr{i}c', drw)
        ev(o0 + 0.02, f'bdr{i}_o', 0.5, 'zip'); tl.events[-1]['len'] = o1 - o0
        ev(c1, f'bdr{i}_c', 0.5, 'clack')
    # storage wall: the carcass slides back from the room, rows of contents fill bottom to top, two baskets pull out
    slide('swall', SWALL_T - 0.30, SWALL_T, (0, -2.2, 0), 'thud', 0.85)
    for j in range(5):
        for k in range(NCOL):
            nm = f'cub{j}_{k}'
            tk = CUB_T[j] + 0.035 * k
            bk = [b for b, (cc, rr) in enumerate(BASKETS) if cc == k and rr == j]
            if bk:
                b = bk[0]
                o0, o1, c0, c1 = BASK_T[b]

                def bask(t, tk=tk, o0=o0, o1=o1, c0=c0, c1=c1):
                    u = drawer_u(t, o0, o1, c0, c1)
                    z = 0.35 * (1 - c01((t - (tk - 0.14)) / 0.14) ** 2) if t < tk else 0.0
                    return T(0, -0.38 * u, z), t >= tk - 0.14
                C(nm, bask)
                ev(o0 + 0.02, f'bask{b}_o', 0.45, 'scrape'); tl.events[-1]['len'] = o1 - o0
                ev(c1, f'bask{b}_c', 0.4, 'tick')
            else:
                drop(nm, tk - 0.14, tk, 0.35, 'pip' if k % 2 else 'none', 0.35)
        ev(CUB_T[j] + 0.18, f'cubrow{j}', 0.35, 'riffle')
    # kitchen
    slide('kbase', KBASE_T - 0.30, KBASE_T, (0, 0, 1.2), 'thud', 0.8)
    for i in range(2):
        C(f'kdr{i}', lambda t, i=i: (T(-0.42 * drawer_u(t, *KDR_T[i]), 0, 0) @ (slide_hidden(t, KBASE_T, (0, 0, 1.2))), t >= KBASE_T - 0.30))
        C(f'kdr{i}c', lambda t, i=i: (T(-0.42 * drawer_u(t, *KDR_T[i]), 0, 0) @ (slide_hidden(t, KBASE_T, (0, 0, 1.2))), t >= KBASE_T - 0.30))
        ev(KDR_T[i][0] + 0.02, f'kdr{i}_o', 0.45, 'zip'); tl.events[-1]['len'] = KDR_T[i][1] - KDR_T[i][0]
        ev(KDR_T[i][3], f'kdr{i}_c', 0.45, 'clack')
    drop('ktop', KTOP_T - 0.2, KTOP_T, 0.7, 'thud', 0.7)
    drop('kwork', KSINK_T + 0.30, KSINK_T + 0.46, 0.35, 'clink', 0.45)
    drop('ksink', KSINK_T - 0.14, KSINK_T, 0.4, 'tink', 0.5)
    drop('ktap', KSINK_T + 0.04, KSINK_T + 0.16, 0.4, 'tink', 0.4)
    drop('ksplash', KTOP_T - 0.05, KTOP_T + 0.10, 0.6, 'clack', 0.4)
    drop('kbowl', KSINK_T + 0.10, KSINK_T + 0.24, 0.4, 'clink', 0.35)
    drop('kfruit', KSINK_T + 0.20, KSINK_T + 0.36, 0.5, 'pip', 0.35)
    drop('kplant', KSINK_T + 0.26, KSINK_T + 0.42, 0.4, 'pip', 0.35)
    for k in range(2):
        drop(f'kshelf{k}', KSHELF_T[k] - 0.16, KSHELF_T[k], 0.4, 'clack', 0.5)
    drop('ksh0c', KSH_T[0] - 0.16, KSH_T[0], 0.35, 'clink', 0.5)
    drop('ksh1c', KSH_T[1] - 0.16, KSH_T[1], 0.35, 'clink', 0.5)
    appear('kled', KSHELF_T[0], LIGHTS_T); appear('kled_on', LIGHTS_T)
    drop('kpend', KSH_T[1] + 0.05, KSH_T[1] + 0.25, 0.6, 'tick', 0.4)
    appear('kpend_b', KSH_T[1] + 0.25)
    slide('pantry', PAN_T[0] - 0.42, PAN_T[0] - 0.12, (-2.4, 0, 0), 'thud', 0.7)
    hide_until('pantryc', PAN_T[0] - 0.12)
    ph0 = (KX0, PAN[0] + 0.004)

    def pdoor(t):
        u = drawer_u(t, *PAN_T)
        Ms = slide_hidden(t, PAN_T[0] - 0.12, (-2.4, 0, 0), 0.30)
        return Ms @ about((ph0[0], ph0[1], 0), R('z', math.radians(100 * u))), t >= PAN_T[0] - 0.42
    C('pdoor', pdoor)
    ev(PAN_T[0] + 0.02, 'pdoor_o', 0.45, 'creak'); tl.events[-1]['dur'] = 0.4
    ev(PAN_T[3], 'pdoor_c', 0.55, 'fr_latch')
    # lights on
    ev(LIGHTS_T, 'lights', 0.6, 'chime')
    appear('dl_on', LIGHTS_T)
    people(tl)
    return tl


def slide_hidden(t, t1, off=(-2.6, 0, 0), dur=0.30):
    """The offset a piece has while it slides in (ending at t1)."""
    if REST or t >= t1:
        return I4
    u = c01((t - (t1 - dur)) / dur)
    return T(*(np.array(off) * (1 - eob(u, 1.0))))


# ------------------------------------------------------------------------------------------- the man
SIT_AT = (-0.95, -2.03, 150.0)                   # bench seat, facing out (south-south-east)
LOOKUP = dict(fg.POSES['stand'], neck=-26, spine=-4, sh_l_out=6, sh_r_out=6, elbow_l=10, elbow_r=12)


def man_state(t):
    w = MAN
    if not REST and t < 15.0:                    # he watches the build from the lawn (hidden once the walls are up)
        q = fg.lerp_pose(LOOKUP, dict(LOOKUP, neck=-30, neck_turn=-6), smooth(c01(t / 1.2)))
        return q, w.root(q, (-4.0, -4.35, 32.0)), t < 9.6
    if not REST and t < WALK_T[0][0]:
        return 'stand', w.root('stand', WALK_T[0][1]), False
    if not REST and t < WALK_T[-1][0]:
        pf, af = _walk()
        a = af(t)
        fz = ZF * smooth(c01((a[1] + 3.95) / 0.25)) if a[1] > -4.2 else 0.24 * smooth(c01((a[1] + 4.75) / 0.25))
        return pf(t), w.root(pf(t), a, floor=fz), True
    seat = ZBS + 0.05
    sq = w.sit_pose(seat, floor=ZF)
    lean = dict(sq, spine=-10, neck=-18, neck_turn=14, sh_l=-22, sh_r=-22, sh_l_out=12, sh_r_out=12, elbow_l=10, elbow_r=10)
    if not REST and t < SIT_T[1]:
        u = smooth(c01((t - SIT_T[0]) / (SIT_T[1] - SIT_T[0])))
        q = fg.lerp_pose('stand', sq, u)
        x0, y0, yw0 = WALK_T[-1][1]
        Ms = w.root('stand', (x0, y0, yw0), floor=ZF)
        yaw = yw0 + ((SIT_AT[2] - yw0 + 180) % 360 - 180) * u
        Mt = w.root(sq, (SIT_AT[0], SIT_AT[1], yaw), seat=seat)
        M = Mt.copy(); M[:3, 3] = Ms[:3, 3] + (Mt[:3, 3] - Ms[:3, 3]) * u
        return q, M, True
    u = 1.0 if REST else smooth(c01((t - LEAN_T[0]) / (LEAN_T[1] - LEAN_T[0])))
    q = fg.lerp_pose(sq, lean, u)
    return q, w.root(q, SIT_AT, seat=seat), True


_W = {}


def _walk():
    if 'w' not in _W:
        keys = [(tt, (x, y, yw)) for tt, (x, y, yw) in WALK_T]
        _W['w'] = fg.walk(keys, MAN)
    return _W['w']


def people(tl):
    cache = {}

    def st(t):
        if t not in cache:
            if len(cache) > 64:
                cache.clear()
            cache[t] = man_state(t)
        return cache[t]
    floor = lambda t: 0.0 if t < 15.0 else (ZF if t > 32.9 else 0.0 if t < 32.6 else ZF)
    MAN.animate(tl, pose=lambda t: st(t)[0], M=lambda t: st(t)[1], visible=lambda t: st(t)[2])
    for k in range(5):
        tl.ev(31.95 + 0.30 * k, f'm_step{k}', 0.16, 'pip')
    tl.ev(SIT_T[1], 'm_sit', 0.45, 'boing')


def music_cfg():
    return dict(bpm=BPM, MUSIC=dict(drop_at=0, chords=[[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62]],
                                    roots=[45, 41, 43, 40], pluck_bars=[0, 1, 8, 9], riser=False,
                                    hush=[[2.95, 4.55]], mute=[[REW_T[0] - 0.05, REW_T[1] + 0.05]]))


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(out, exist_ok=True)
    build()
    rk.write_scene(os.path.join(out, 'scene.bin'))
    timeline().export(DUR, camera, lights, out, subframes=int(os.environ.get('ROOM_SUB', '3')))
    json.dump(music_cfg(), open(os.path.join(out, 'music.json'), 'w'))
