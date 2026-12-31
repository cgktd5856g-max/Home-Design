"""How to Fit 1 Million People in One Building (V5): a narrated explainer, realism kit, outdoors. About 43 s.

A crowd fills a green plain. One ordinary tower pops up, then 200. They slide together and step up into one hollow,
terraced "mountain" 2 km wide: homes on its outer slopes, and inside, under a glass dome, a park and a lake, sky
streets every tenth floor, vertical farms deep in the walls and trains running up the inner walls. The voice
(voice.json, Kokoro) carries the explanation; there is no on-screen text.

Units: metres. The mountain stands on the origin; x = east, y = north, z = up. The x-ray cut is the plane y = 0:
the south (front, y < 0) half fades away and the north half shows its cut face.
    ROOM_REST=1 /root/bpyenv/bin/python ../../pipeline/blender_render.py project.py <out> --test 0.5,1.5,...  # stations
    ROOM_END=1 for the station end poses; ROOM_XRAY=1 shows the cut.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'pipeline'))
import roomkit as rk
from roomkit import (srgb, mat, add, box, grid_tris, lathe, tube, ellipsoid, rbox, T, S, R, about, xform, wood,
                     wood_mats, rect_light, sphere_light, spot_rect)
from animkit import Timeline, c01, eoc, eob, smooth
from camkit import lerp_cam
import figure as fg
try:
    import polyhaven as ph
except Exception:
    ph = None

REST = os.environ.get('ROOM_REST') == '1'
REST_END = os.environ.get('ROOM_END') == '1'
REST_XRAY = os.environ.get('ROOM_XRAY') == '1'
KIT = os.environ.get('NOKIT') != '1'
BLENDER_RUN = 'bpy' in sys.modules

FPS = 25
DUR = 42.6 if not REST else 30.0
WOW_CUT = 11.85                                  # second angle inside the wow shot
BPM = 120.0
CAPTIONS = []                                    # no on-screen text
I4 = np.eye(4)
HDRI = 'kloofendal_48d_partly_cloudy_puresky'
SUN_AZ, SUN_EL = 160.0, 48.0                     # the sun stands in the south-south-east, high: the outer terraces face it
_sa, _se = math.radians(SUN_AZ), math.radians(SUN_EL)
SUN_DIR = (-math.sin(_sa) * math.cos(_se), -math.cos(_sa) * math.cos(_se), -math.sin(_se))   # light travels this way

# ------------------------------------------------------------------------------------------- the mountain
NS, HS = 24, 17.5                                # outer steps (5 floors each) and their height
R0, DS = 1000.0, 530.0 / 24                      # outer base radius, step-back per step (22 m)
NB, HB = 12, 35.0                                # inner bands (10 floors) -> a sky street on every band top
RI0, DI = 300.0, 10.0                            # inner base radius, step-back per band (the sky-street ledge width)
HTOP = NS * HS                                   # 420 m


def Ro(k):
    return R0 - k * DS


def Ri(j):
    return RI0 + j * DI


def outer_r(z):
    return Ro(min(NS - 1, max(0, int(z // HS))))


def inner_r(z):
    return Ri(min(NB - 1, max(0, int(z // HB))))


RIM_I, RIM_O = Ri(NB - 1), Ro(NS - 1)            # the roof ring 410 .. 492
DOME_R, DOME_H = RIM_I + 4.0, 125.0
PARK_Z = 0.5
LAKE = (30.0, 50.0, 150.0, 100.0)                # lake centre x, y and half axes inside the park

# the close-up sets: angles on the ring
TP_TH = math.radians(-90.0)                      # terrace set: due south, on step TP_K's face and the deck below it
TP_K = 4
TP_HALF = 40.0                                   # half length of the set along the ring (m)
SS_TH = math.radians(90.0)                       # sky street: due north, on band SS_J's ledge
SS_J = 3
SS_HALF = 46.0
TR_THS = [math.radians(a) for a in (112.0, 32.0, 152.0, 62.0, 205.0, 335.0)]   # train rails on the inner wall; [0] is the ride
TR_R0 = Ri(0) - 12.0                             # the rail's radius at the park floor; it rises 12 m out every 35 m
FH_C = (-660.0, 230.0, 96.0)                     # the farm hall inside the north-west wall (centre x, y, floor z)


def rail_r(z):
    return TR_R0 + z * DI / HB


def gap(th, half_m, r):
    return (th - half_m / r, th + half_m / r)


# ------------------------------------------------------------------------------------------- materials
SHIRTS = ((214, 92, 80), (90, 138, 200), (240, 196, 80), (110, 170, 120), (232, 150, 170), (246, 244, 240), (60, 74, 110),
          (70, 160, 160), (236, 128, 110), (176, 160, 210), (150, 152, 158), (226, 214, 190))


def materials():
    for sfx in ('', '_f'):                       # every front-half material has an _f twin that fades for the x-ray
        mat('facade' + sfx, col=srgb(242, 243, 243), rough=0.55)
        mat('deck' + sfx, col=srgb(214, 190, 156), rough=0.75)
        mat('planter' + sfx, col=srgb(236, 236, 234), rough=0.7)
        mat('green' + sfx, col=srgb(96, 170, 70), rough=0.9)
        mat('hedge' + sfx, col=srgb(78, 158, 58), rough=0.8)        # the bold planter band on every terrace
        mat('accent' + sfx if sfx else 'accent_rail', col=srgb(92, 122, 160), rough=0.35, f0=0.05, glossy=True)
        mat('ledge' + sfx, col=srgb(228, 226, 222), rough=0.8)
        mat('ifacade' + sfx, col=srgb(244, 244, 243), rough=0.55)
        mat('glass_dome' + sfx, col=srgb(230, 240, 246), rough=0.03)
        mat('rib' + sfx, col=srgb(244, 245, 246), rough=0.35, f0=0.04, glossy=True)
        mat('roof' + sfx, col=srgb(232, 232, 230), rough=0.8)
    mat('cutface', col=srgb(250, 250, 249), rough=0.7)           # the x-ray cut face: a touch brighter than the walls
    mat('cutline', col=srgb(214, 218, 224), rough=0.7)           # floor lines on the cut face
    for j in range(10):
        mat(f'farmglow{j}', tex=7, col=srgb(248, 246, 246), col2=srgb(226, 232, 222), p=(2, 2.2), emis=(0.0, 0.0, 0.0))  # rows light up
    mat('farmcrop', col=srgb(96, 162, 70), rough=0.8)
    mat('hallwall', col=srgb(214, 220, 226), rough=0.6)
    mat('ground', col=srgb(112, 162, 96), rough=0.95)
    mat('ground_far', col=srgb(132, 174, 98), rough=0.95)
    mat('hill', col=srgb(110, 158, 112), rough=0.95)
    mat('river', col=srgb(96, 150, 196), rough=0.04, f0=0.04, glossy=True)
    mat('lake', col=srgb(92, 156, 204), rough=0.03, f0=0.04, glossy=True)
    mat('sand', col=srgb(232, 222, 200), rough=0.9)
    mat('road', col=srgb(178, 180, 182), rough=0.85)
    mat('park', col=srgb(118, 172, 86), rough=0.95)
    mat('path', col=srgb(236, 232, 222), rough=0.85)
    mat('tower', tex=7, col=srgb(244, 244, 244), col2=srgb(168, 190, 210), rough=0.35, f0=0.05, glossy=True, p=(2, 3.5))
    mat('tower_roof', col=srgb(226, 228, 230), rough=0.7)
    mat('white', col=srgb(244, 244, 242), rough=0.5)
    mat('white_in', col=srgb(246, 246, 245), rough=0.55)
    mat('frame', col=srgb(232, 234, 236), rough=0.35, f0=0.04, glossy=True)
    mat('glass', col=srgb(236, 242, 246), rough=0.05)
    mat('glow', col=(0, 0, 0), emis=(2.4, 2.32, 2.2))
    mat('accent', col=srgb(92, 122, 160), rough=0.3, f0=0.06, glossy=True)         # dusty blue: the trains
    mat('accent_dk', col=srgb(84, 104, 132), rough=0.3, f0=0.06, glossy=True)
    mat('train_win', col=srgb(196, 214, 228), rough=0.05, f0=0.08, glossy=True)
    mat('steel_w', col=srgb(222, 224, 228), rough=0.35, f0=0.05, glossy=True)
    mat('leaf', col=srgb(64, 114, 50), rough=0.6); mat('leaf2', col=srgb(88, 140, 60), rough=0.6)
    mat('bark', col=srgb(124, 104, 86), rough=0.9)
    wood_mats('oak', srgb(220, 194, 158), seed=3.0)
    mat('floor', tex=1, col=srgb(226, 204, 172), col2=srgb(210, 186, 152), rough=0.4, f0=0.04, glossy=True, p=(0.19, 1.5))
    mat('stone', col=srgb(236, 234, 230), rough=0.5)
    mat('sofa', tex=6, col=srgb(214, 220, 226))
    mat('rug', tex=7, col=srgb(240, 238, 232), col2=srgb(150, 172, 196), p=(1, 0.11))
    for nm, c in (('aw_blue', (126, 156, 190)), ('aw_sage', (206, 220, 232)), ('aw_terra', (214, 186, 150)), ('aw_yel', (232, 214, 186)),
                  ('aw_pink', (150, 174, 200)), ('aw_teal', (226, 230, 234))):
        mat(nm, col=srgb(*c), rough=0.6)
    mat('court', col=srgb(150, 190, 214), rough=0.8)
    mat('court_line', col=srgb(246, 246, 244), rough=0.7)
    mat('court_g', col=srgb(140, 186, 120), rough=0.85)
    mat('play', col=srgb(238, 196, 96), rough=0.5)
    mat('sign_g', col=srgb(120, 184, 150), rough=0.4, emis=(0.12, 0.2, 0.15))
    mat('shopin', col=srgb(244, 238, 228), emis=(0.55, 0.52, 0.48))
    for j, c in enumerate(SHIRTS):
        mat(f'shirt{j}', col=srgb(*c), rough=0.7)
    mat('skin', col=srgb(214, 172, 140), rough=0.6)
    mat('crowd', col=srgb(180, 150, 150), rough=0.7)            # world_hook colours each capsule person
    mat('crowd_head', col=srgb(206, 166, 136), rough=0.6)
    mat('crowd_legs', col=srgb(70, 78, 96), rough=0.8)
    mat('carpet', col=srgb(150, 130, 130), rough=0.8)
    mat('crowd_hair', col=srgb(52, 40, 32), rough=0.7)
    mat('bush', col=srgb(72, 124, 56), rough=0.7)
    mat('rack', col=srgb(238, 238, 240), rough=0.4, f0=0.04, glossy=True)
    mat('tray', col=srgb(214, 188, 152), rough=0.55)   # light wood trays: a second tone in the farm
    mat('ledpink', col=srgb(250, 230, 244), emis=(0.0, 0.0, 0.0))  # keyed per row in world_hook
    for j in range(6):
        mat(f'led{j}', col=srgb(250, 230, 244), emis=(0.0, 0.0, 0.0))
    mat('hallfloor', col=srgb(214, 216, 218), rough=0.5, f0=0.03, glossy=True)
    mat('railm', col=srgb(214, 218, 224), rough=0.35, f0=0.05, glossy=True)
    mat('proto', col=srgb(128, 128, 128))


def kit_looks():
    if ph is None or not KIT:
        return
    for m in ('ground', 'park', 'green', 'green_f', 'hedge', 'hedge_f', 'court_g', 'hill', 'ground_far'):
        ph.texture(m, 'grass_ground', tile=3.0 if m in ('ground', 'park', 'court_g') else 2.0, tint=rk.MATS[rk.MATIDX[m]][1:4],
                   tint_amount=0.6, detail=0.7, rough=0.95)
    for m in ('deck', 'deck_f'):
        ph.texture(m, 'oak_veneer_01', tile=1.2, tint=rk.MATS[rk.MATIDX[m]][1:4], tint_amount=0.9, detail=0.6, rough=0.9)
    for i, ax in enumerate('xyz'):
        ph.texture(f'oak_{ax}', 'oak_veneer_01', tile=0.6, tint=srgb(220, 194, 158), tint_amount=0.9, grain=i, rough=0.85, normal=0.5)
    ph.texture('floor', 'laminate_floor_02', rot=90, tint=srgb(226, 204, 172), tint_amount=0.75, rough=0.9)
    for m in ('white_in', 'planter', 'planter_f', 'ledge', 'ledge_f', 'roof', 'roof_f', 'white'):
        ph.texture(m, 'white_plaster_02', tile=1.6, tint=rk.MATS[rk.MATIDX[m]][1:4], detail=0.18, normal=0.25)
    ph.texture('stone', 'marble_01', tile=0.8, tint=srgb(236, 234, 230), tint_amount=0.6, rough=0.6, detail=0.5)
    ph.texture('sand', 'aerial_beach_01', tile=12.0, tint=rk.MATS[rk.MATIDX['sand']][1:4], tint_amount=0.8, detail=0.5)
    ph.texture('path', 'concrete_floor_02', tile=2.0, tint=rk.MATS[rk.MATIDX['path']][1:4], tint_amount=0.85, detail=0.4)
    ph.texture('sofa', 'rough_linen', tile=0.25, tint=rk.MATS[rk.MATIDX['sofa']][1:4], detail=0.5, normal=0.8)
    ph.shade('sofa', sheen=0.3)


# ------------------------------------------------------------------------------------------- helpers
def ring_seg(inst, prof, m, a0, a1, n):
    """A lathe segment of profile prof (list of (r, z), ordered so its normal points the right way)."""
    if a1 - a0 < 1e-6:
        return
    add(inst, lathe(prof, n=max(2, n), a0=a0, a1=a1), m)


def ring_halves(inst, prof, m, gaps=(), n_full=256):
    """Add the profile revolved over the back half (0..pi) to inst+'_b' and the front half (pi..2pi) to inst+'_f'
    (material m+'_f'), leaving out the angle ranges in gaps."""
    for half, (h0, h1), mm in (('_b', (0.0, math.pi), m), ('_f', (math.pi, 2 * math.pi), m + '_f')):
        cuts = sorted([(a0 % (2 * math.pi), a1 % (2 * math.pi)) for a0, a1 in gaps])
        lo = h0
        spans = []
        for a0, a1 in cuts:
            if a1 <= h0 or a0 >= h1:
                continue
            spans.append((lo, max(lo, a0))); lo = min(h1, a1)
        spans.append((lo, h1))
        for s0, s1 in spans:
            ring_seg(inst + half, prof, mm, s0, s1, int(n_full * (s1 - s0) / (2 * math.pi)) + 2)


def polar_M(th, r, z=0.0):
    """Local frame on the ring: x along the ring (counter-clockwise), y radially OUTWARD, z up, origin at (th, r, z)."""
    c, s = math.cos(th), math.sin(th)
    M = np.eye(4)
    M[:3, 0] = (-s, c, 0); M[:3, 1] = (c, s, 0); M[:3, 2] = (0, 0, 1); M[:3, 3] = (r * c, r * s, z)
    return M


def pbox(inst, th0, r0, u0, u1, v0, v1, z0, z1, m, seg=3.0):
    """A box in a ring set's local frame (u along the ring, v outward), bent onto the circle: long boxes are split
    into pieces of at most `seg` metres, each placed at its own centre angle (their ends meet on radial lines)."""
    n = max(1, int(math.ceil((u1 - u0) / seg)))
    for q in range(n):
        a, b = u0 + (u1 - u0) * q / n, u0 + (u1 - u0) * (q + 1) / n
        uc = (a + b) / 2
        th = th0 + uc / r0
        # widen the outer side so neighbouring pieces meet without a wedge gap
        P_, N_ = box(a - uc, v0, z0, b - uc, v1, z1)
        P_ = P_.copy()
        P_[..., 0] *= (r0 + P_[..., 1]) / r0
        add(inst, xform((P_, N_), polar_M(th, r0)), m)


def pxf(PN, th0, r0, u, v=0.0, z=0.0, yaw=0.0):
    th = th0 + u / r0
    return xform(PN, polar_M(th, r0 + v, z) @ R('z', math.radians(yaw)))


def ell(c, r, n=9):
    return ellipsoid(c, r, n)


# ------------------------------------------------------------------------------------------- the plain
RIVER = [(-14000, -5200), (-6000, -4300), (-2700, -3400), (-500, -3150), (1300, -2500), (1650, -1300), (1750, 0),
         (2500, 1400), (5000, 2600), (12000, 3600)]


def build_plain(rng):
    add('ground', box(-30000, -30000, -1.0, 30000, 30000, 0.0), 'ground')
    a = np.linspace(0, 2 * math.pi, 120, endpoint=False)
    V = np.zeros((120, 2, 3))
    V[:, 0] = (0.6, -1800.0, 0.05)
    V[:, 1] = np.c_[0.6 + 830.0 * np.cos(a), -1800.0 + 700.0 * np.sin(a), np.full(120, 0.05)]
    add('carpet', grid_tris(V, np.tile((0, 0, 1.0), (120, 2, 1)), closed_u=True), 'carpet')
    # the river: a ribbon along a smooth curve
    pts = np.array(RIVER, float)
    tt = np.linspace(0, 1, 240)
    k = np.linspace(0, 1, len(pts))
    xs, ys = np.interp(tt, k, pts[:, 0]), np.interp(tt, k, pts[:, 1])
    for _ in range(6):                           # smooth the polyline
        xs[1:-1] = (xs[:-2] + 2 * xs[1:-1] + xs[2:]) / 4; ys[1:-1] = (ys[:-2] + 2 * ys[1:-1] + ys[2:]) / 4
    V = np.zeros((len(tt), 2, 3)); Vb = np.zeros((len(tt), 2, 3))
    for i in range(len(tt)):
        j0, j1 = max(0, i - 1), min(len(tt) - 1, i + 1)
        d = np.array([xs[j1] - xs[j0], ys[j1] - ys[j0]]); d /= np.linalg.norm(d)
        nrm = np.array([-d[1], d[0]])
        w = 75.0 + 20 * math.sin(i * 0.21)
        for s, sg in enumerate((-1, 1)):
            V[i, s] = (xs[i] + sg * nrm[0] * w, ys[i] + sg * nrm[1] * w, 0.08)
            Vb[i, s] = (xs[i] + sg * nrm[0] * (w + 14), ys[i] + sg * nrm[1] * (w + 14), 0.04)
    up = np.tile((0, 0, 1.0), (len(tt), 2, 1))
    add('ground', grid_tris(Vb, up), 'sand')
    V[:, :, 2] = 0.12
    add('ground', grid_tris(V, up), 'river')
    # two roads running out from the base
    for a_ in (-32.0, 152.0):
        th_ = math.radians(a_); c_, s_ = math.cos(th_), math.sin(th_)
        V = np.array([[[r_ * c_ - sg * 7 * s_, r_ * s_ + sg * 7 * c_, 0.15] for sg in (-1, 1)] for r_ in np.linspace(R0 + 2, 9000, 40)])
        add('ground', grid_tris(V, np.tile((0, 0, 1.0), (40, 2, 1))), 'road')
    # distant hills
    for q in range(16):
        a = 2 * math.pi * q / 16 + rng.uniform(-0.12, 0.12)
        d = rng.uniform(9000, 14000)
        add('ground', ellipsoid((d * math.sin(a), d * math.cos(a), -200.0), (rng.uniform(1800, 3200), rng.uniform(1800, 3200),
                                                                           rng.uniform(520, 900)), 18), 'hill')


# ------------------------------------------------------------------------------------------- towers
NTW = 200
TW_W, TW_H = 40.0, 165.0
TW0 = (0.0, -1060.0)                             # the first tower, at the crowd's edge


def tower_layout():
    """Start positions (a 15 x 14 grid minus corners, with TW0 first) and end positions on the mountain's ring."""
    st = []
    for i in range(15):
        for j in range(14):
            x = (i - 7) * 150.0
            y = (j - 6.5) * 150.0 - 30.0
            st.append((x, y))
    st = sorted(st, key=lambda p: (p[0] - TW0[0]) ** 2 + (p[1] - TW0[1]) ** 2)
    st = [TW0] + st[1:NTW]
    # end: rings across the wall's footprint, counts by circumference
    radii = [570.0, 640.0, 710.0, 780.0, 850.0, 925.0]
    w = np.array(radii) / sum(radii)
    cnt = np.round(w * NTW).astype(int); cnt[-1] += NTW - cnt.sum()
    en = []
    for r, c in zip(radii, cnt):
        off = 0.5 * (radii.index(r) % 2)
        for q in range(c):
            a = 2 * math.pi * (q + off) / c
            en.append((r * math.cos(a), r * math.sin(a), r))
    sa = np.argsort([math.atan2(p[1], p[0]) for p in st])
    ea = np.argsort([math.atan2(p[1], p[0]) for p in en])
    out = [None] * NTW
    for a, b in zip(sa, ea):
        out[a] = en[b]
    return st, out


TW_ST, TW_EN = tower_layout()


def mountain_h(r):
    if r <= RIM_O:
        return HTOP
    return max(HS, HTOP - (r - RIM_O) / DS * HS)


def build_towers():
    for i in range(NTW):
        x, y = TW_ST[i]
        h = 0.0
        hw = TW_W / 2
        add(f'tw{i}', box(x - hw, y - hw, 0.0, x + hw, y + hw, TW_H - 2.0), 'tower')
        add(f'tw{i}', box(x - hw + 1.2, y - hw + 1.2, TW_H - 2.0, x + hw - 1.2, y + hw - 1.2, TW_H), 'tower_roof')
        add(f'tw{i}', box(x - 6, y - 6, TW_H, x + 6, y + 6, TW_H + 4.5), 'tower_roof')


# ------------------------------------------------------------------------------------------- the mountain
SLOPE_RAILS = (25.0, 85.0, 145.0, 205.0, 250.0, 315.0)   # degrees: dusty-blue lines up the outer slope


def build_mountain():
    tp_gap = gap(TP_TH, TP_HALF, Ro(TP_K))
    ss_gap = gap(SS_TH, SS_HALF, Ri(SS_J + 1))
    for k in range(NS):
        z0, z1 = k * HS, (k + 1) * HS
        r_o = Ro(k)
        r_next = Ro(k + 1) if k < NS - 1 else RIM_I
        # the face (outward), then the deck at z1 from the next face out to this one, with a planter ring at its edge
        face = [(r_o, z0), (r_o, z1 - 0.01)]
        ring_halves(f'or{k}', face, 'facade', gaps=[tp_gap] if k == TP_K else [])
        if k < NS - 1:
            g_ = [tp_gap] if k == TP_K - 1 else []
            # lathe normal = (dz, -dr): profiles running inward face up
            ring_halves(f'or{k}', [(r_next + WALK, z1), (r_next + 0.02, z1)], 'deck', gaps=g_)
            ring_halves(f'or{k}', [(r_o - 3.2, z1 + 0.06), (r_next + WALK, z1 + 0.06)], 'green', gaps=g_)
            ring_halves(f'or{k}', [(r_o - 3.2, z1 + 2.2), (r_o - 3.2, z1)], 'hedge', gaps=g_)        # hedge: inner side
            ring_halves(f'or{k}', [(r_o + 0.3, z1 + 2.2), (r_o - 3.2, z1 + 2.2)], 'hedge', gaps=g_)  # top
            ring_halves(f'or{k}', [(r_o + 0.3, z1 - 0.6), (r_o + 0.3, z1 + 2.2)], 'hedge', gaps=g_)  # outer side, spilling over
        # dusty-blue rail lines running up the slope
        for a_ in SLOPE_RAILS:
            th_ = math.radians(a_); w_ = 3.0 / r_o; half_ = '_b' if th_ % (2 * math.pi) < math.pi else '_f'
            mm_ = 'accent_rail' if half_ == '_b' else 'accent_f'
            ring_seg(f'or{k}{half_}', [(r_o + 0.45, z0), (r_o + 0.45, z1 - 0.6)], mm_, th_ - w_, th_ + w_, 2)
            if k < NS - 1:
                ring_seg(f'or{k}{half_}', [(r_o - 3.3, z1 + 0.14), (r_next + 0.3, z1 + 0.14)], mm_, th_ - w_ * 1.05, th_ + w_ * 1.05, 2)
    for j in range(NB):
        z0, z1 = j * HB, (j + 1) * HB
        r_i = Ri(j)
        ring_halves(f'ib{j}', [(r_i, z1 - 0.01), (r_i, z0)], 'ifacade', gaps=[ss_gap] if j == SS_J + 1 else [])
        if j < NB - 1:
            ring_halves(f'ib{j}', [(Ri(j + 1) - 0.02, z1), (r_i + 0.02, z1)], 'ledge', gaps=[ss_gap] if j == SS_J else [])
            g_ = [ss_gap] if j == SS_J else []
            ring_halves(f'ib{j}', [(r_i + 1.2, z1 + 1.1), (r_i, z1 + 1.1)], 'planter', gaps=g_)
            ring_halves(f'ib{j}', [(r_i, z1 + 1.1), (r_i, z1)], 'planter', gaps=g_)
            ring_halves(f'ib{j}', [(r_i + 1.2, z1), (r_i + 1.2, z1 + 1.1)], 'planter', gaps=g_)
    # the roof ring and the dome
    ring_halves('rim', [(RIM_O - 0.02, HTOP), (RIM_I + 0.02, HTOP)], 'roof')
    ring_halves('rim', [(RIM_O - 6.0, HTOP + 1.2), (RIM_I + 6.0, HTOP + 1.2)], 'green')
    prof = []
    for q in range(25):
        a = math.pi / 2 * q / 24
        prof.append((DOME_R * math.cos(a) + 0.01, HTOP + DOME_H * math.sin(a)))
    ring_halves('dome', prof, 'glass_dome', n_full=192)
    for q in range(24):                          # meridian ribs
        a = 2 * math.pi * q / 24
        pts = [((DOME_R + 0.6) * math.cos(b) * math.cos(a), (DOME_R + 0.6) * math.cos(b) * math.sin(a),
                HTOP + (DOME_H + 0.6) * math.sin(b)) for b in np.linspace(0, math.pi / 2 * 0.96, 18)]
        nm = 'dome_b' if 0 < a < math.pi else 'dome_f'
        add(nm, tube(pts, 1.1, n=6), 'rib' if nm == 'dome_b' else 'rib_f')
    for b in (0.25, 0.5, 0.72):                  # latitude ribs
        rr, zz = (DOME_R + 0.6) * math.cos(b * math.pi / 2), HTOP + (DOME_H + 0.6) * math.sin(b * math.pi / 2)
        ring_halves('dome', [(rr - 0.9, zz - 0.9), (rr + 0.9, zz - 0.9), (rr + 0.9, zz + 0.9), (rr - 0.9, zz + 0.9)][::-1], 'rib', n_full=192)
    # the cut face (only the back half has one): rectangles between the inner wall and the stepped outer face
    for side in (-1, 1):
        for j in range(NB):
            for kk in (2 * j, 2 * j + 1):
                z0, z1 = kk * HS, (kk + 1) * HS
                a, b = sorted((side * Ri(j), side * Ro(kk)))
                V = np.array([[[a, 0.0, z0], [a, 0.0, z1]], [[b, 0.0, z0], [b, 0.0, z1]]])
                add(f'cap{j}', grid_tris(V, np.full(V.shape, (0, -1.0, 0))), 'cutface')
                for fz in np.arange(z0 + 3.5, z1 - 0.1, 3.5):           # floor lines, 4 cm proud of the face
                    add(f'cap{j}', box(a + 1.0, -0.05, fz - 0.12, b - 1.0, -0.02, fz + 0.12), 'cutline')
                if kk % 2 == 1:                                          # a heavier slab at every sky-street level
                    add(f'cap{j}', box(a + 0.5, -0.07, z1 - 0.9, b - 0.5, -0.02, z1 - 0.02), 'cutline')
    # vertical farms on the cut face: a glowing hall in each band, deep in the wall
    for j in range(10):
        z0 = j * HB + 6.0
        z1 = z0 + 22.0
        for side in (-1, 1):
            r_in = Ri(j) + 60.0
            r_out = outer_r(z1) - 70.0
            if r_out - r_in < 40:
                continue
            a, b = sorted((side * r_in, side * r_out))
            add(f'farm{j}', box(a, -0.30, z0, b, -0.12, z1), f'farmglow{j}')
            for q in range(int((b - a) // 9)):    # rack lines across the glow
                xq = a + 4.5 + 9 * q
                add(f'farm{j}', box(xq - 0.6, -0.36, z0, xq + 0.6, -0.30, z1), 'farmcrop')
    # the park and the lake
    prof = [(RI0 - 0.05, PARK_Z), (0.0, PARK_Z)]
    add('park', lathe(prof, n=160), 'park')
    lx, ly, ax, ay = LAKE
    a = np.linspace(0, 2 * math.pi, 96, endpoint=False)
    wob = 1 + 0.06 * np.sin(3 * a) + 0.04 * np.cos(5 * a + 1)
    for (s, z, m) in ((1.10, PARK_Z + 0.03, 'sand'), (1.0, PARK_Z + 0.06, 'lake')):
        V = np.zeros((96, 2, 3))
        V[:, 0] = np.c_[np.full(96, lx), np.full(96, ly), np.full(96, z)]
        V[:, 1] = np.c_[lx + ax * s * wob * np.cos(a), ly + ay * s * wob * np.sin(a), np.full(96, z)]
        add('park', grid_tris(V, np.tile((0, 0, 1.0), (96, 2, 1)), closed_u=True), m)
    for rr in (150.0, 300.0, 380.0):             # paths: rings and spokes
        add('park', lathe([(rr + 2.0, PARK_Z + 0.04), (rr - 2.0, PARK_Z + 0.04)], n=160), 'path')
    for q in range(8):
        aq = 2 * math.pi * q / 8 + 0.2
        for s0, s1 in ((150.0, 300.0), (300.0, 398.0)):
            p0, p1 = np.array([math.cos(aq), math.sin(aq)]) * s0, np.array([math.cos(aq), math.sin(aq)]) * s1
            d = (p1 - p0) / np.linalg.norm(p1 - p0); nrm = np.array([-d[1], d[0]]) * 1.8
            V = np.array([[[*(p0 - nrm), PARK_Z + 0.04], [*(p0 + nrm), PARK_Z + 0.04]], [[*(p1 - nrm), PARK_Z + 0.04], [*(p1 + nrm), PARK_Z + 0.04]]])
            add('park', grid_tris(V, np.tile((0, 0, 1.0), (2, 2, 1))), 'path')


# ------------------------------------------------------------------------------------------- the terrace set (line 4)
WALK = 5.0                                       # the wooden walk along the homes on every terrace
TP_R = Ro(TP_K)                                  # its face radius
TP_Z = TP_K * HS                                 # the deck (top of step TP_K - 1) and the set's floor
TP_DECK_R = Ro(TP_K - 1)
HOME_W = 8.0
FLR = 3.5
BAL = 1.9                                        # balcony depth on the upper floors
HERO_U = 0.0                                     # the family's home (centre of the set, ground floor)
DOOR_W = 2.4


def build_terrace_set(rng):
    th, r0 = TP_TH, TP_R
    I = 'tp'
    n_home = int(2 * TP_HALF // HOME_W)
    u_lo = -n_home * HOME_W / 2
    # deck (the terrace of the step below), planter and glass rail
    pbox(I, th, r0, -TP_HALF, TP_HALF, 0.0, WALK, TP_Z - 0.3, TP_Z, 'deck')
    pbox(I, th, r0, -TP_HALF, TP_HALF, WALK, TP_DECK_R - r0 - 3.2, TP_Z - 0.3, TP_Z + 0.06, 'green')
    pbox(I, th, r0, -TP_HALF, TP_HALF, WALK - 0.25, WALK, TP_Z, TP_Z + 0.12, 'stone')
    pbox(I, th, r0, -TP_HALF, TP_HALF, TP_DECK_R - r0 - 3.2, TP_DECK_R - r0, TP_Z - 0.3, TP_Z + 1.1, 'planter')
    pbox(I, th, r0, -TP_HALF, TP_HALF, TP_DECK_R - r0 - 2.95, TP_DECK_R - r0 - 0.25, TP_Z + 1.1, TP_Z + 1.14, 'green')
    for q in range(int(2 * TP_HALF / 2.2)):       # shrubs in the planter
        u = -TP_HALF + 1.1 + q * 2.2 + rng.uniform(-0.4, 0.4)
        add(I, pxf(ell((0, 0, 0), (0.9, 0.8, 0.75 + rng.uniform(0, 0.35))), th, r0, u, TP_DECK_R - r0 - 1.6, TP_Z + 1.3),
            'leaf' if q % 2 else 'leaf2')
    for u in np.arange(-TP_HALF + 4, TP_HALF - 2, 9.0):   # small trees in the planter
        add(I, pxf(tube([(0, 0, 0), (0, 0, 2.6)], 0.07, n=6), th, r0, u, TP_DECK_R - r0 - 1.5, TP_Z + 1.1), 'bark')
        add(I, pxf(ell((0, 0, 0), (1.3, 1.3, 1.5), 11), th, r0, u, TP_DECK_R - r0 - 1.5, TP_Z + 3.9), 'leaf2')
    # the five floors of homes in the face: slabs, piers, glazing, balconies on floors 1..4, interiors behind
    for f in range(5):
        z0 = TP_Z + f * FLR
        zf = z0 + (0.02 if f == 0 else 0.32)     # the floor: the ground floor is level with the terrace
        if f == 0:
            pbox(I, th, r0, -TP_HALF, TP_HALF, -0.4, 0.0, z0 - 0.3, z0 + 0.02, 'stone')
        else:
            pbox(I, th, r0, -TP_HALF, TP_HALF, -0.4, BAL, z0 - 0.02, z0 + 0.32, 'white')
        for hh in range(n_home + 1):
            u = u_lo + hh * HOME_W
            pbox(I, th, r0, u - 0.22, u + 0.22, -0.4, 0.0 + (BAL if f > 0 else 0.0), zf, z0 + FLR - 0.02, 'white')
        for hh in range(n_home):
            ua, ub = u_lo + hh * HOME_W + 0.22, u_lo + (hh + 1) * HOME_W - 0.22
            hero = (f == 0 and abs((ua + ub) / 2 - HERO_U) < 1.0)
            # glazing: a frame and panes 0.3 m behind the face line (the sliding door of the hero home is its own piece)
            pbox(I, th, r0, ua, ub, -0.35, -0.30, zf, zf + 0.1, 'frame')
            pbox(I, th, r0, ua, ub, -0.35, -0.30, z0 + FLR - 0.2, z0 + FLR - 0.12, 'frame')
            npn = 3
            for q in range(npn):
                pa, pb_ = ua + q * (ub - ua) / npn, ua + (q + 1) * (ub - ua) / npn
                pbox(I, th, r0, pa - 0.04, pa + 0.04, -0.36, -0.29, zf + 0.1, z0 + FLR - 0.2, 'frame')
                if hero and q == 1:
                    continue
                add(I, pxf(grid_tris(np.array([[[pa - (pa + pb_) / 2 + 0.04, 0, zf - z0 + 0.1], [pa - (pa + pb_) / 2 + 0.04, 0, FLR - 0.2]],
                                               [[pb_ - (pa + pb_) / 2 - 0.04, 0, zf - z0 + 0.1], [pb_ - (pa + pb_) / 2 - 0.04, 0, FLR - 0.2]]])),
                           th, r0, (pa + pb_) / 2, -0.33, z0), 'glass')
            # interior: a shallow room with a back wall, ceiling glow, a curtain and furniture shapes
            dep = 6.0 if hero else 4.5
            pbox(I, th, r0, ua, ub, -dep - 0.2, -dep, zf, z0 + FLR - 0.02, 'white_in')
            pbox(I, th, r0, ua, ub, -dep, -0.36, zf - 0.02, zf, 'floor')
            pbox(I, th, r0, ua, ub, -dep, -0.36, z0 + FLR - 0.06, z0 + FLR - 0.02, 'white_in')
            pbox(I, th, r0, ua + 0.5, ub - 0.5, -dep + 1.5, -dep + 1.6, z0 + FLR - 0.12, z0 + FLR - 0.07, 'glow')
            c = int(rng.integers(0, 6))
            if hero:
                pbox(I, th, r0, ua + 0.6, ua + 3.0, -dep + 0.2, -dep + 1.1, zf, z0 + 0.78, 'sofa')
                pbox(I, th, r0, ua + 0.6, ua + 3.0, -dep + 0.2, -dep + 0.45, z0 + 0.78, z0 + 1.2, 'sofa')
                pbox(I, th, r0, ua + 0.8, ub - 0.8, -dep + 1.4, -1.0, zf, z0 + 0.335, 'rug')
                pbox(I, th, r0, ub - 2.2, ub - 0.5, -dep + 0.2, -dep + 0.6, zf, z0 + 2.2, 'oak_z')
            else:
                pbox(I, th, r0, ua + 0.5, ua + 2.6, -dep + 0.3, -dep + 1.1, zf, z0 + 0.8, 'sofa' if c % 2 else 'oak_x')
                pbox(I, th, r0, ub - 1.8, ub - 0.4, -dep + 0.2, -dep + 0.55, zf, z0 + 1.9 + 0.2 * c, 'oak_z')
                if c in (1, 4):
                    pbox(I, th, r0, ua + 0.3, ua + 1.4, -0.7, -0.5, z0 + 0.42, z0 + FLR - 0.25, ('aw_blue', 'aw_sage')[c % 2])
            # balcony furniture on the upper floors: a glass rail, a planter box, a chair or a plant
            if f > 0:
                add(I, pxf(grid_tris(np.array([[[ua - (ua + ub) / 2, 0, 0.32], [ua - (ua + ub) / 2, 0, 1.30]],
                                               [[ub - (ua + ub) / 2, 0, 0.32], [ub - (ua + ub) / 2, 0, 1.30]]])),
                           th, r0, (ua + ub) / 2, BAL - 0.08, z0), 'glass')
                pbox(I, th, r0, ua, ub, BAL - 0.12, BAL - 0.02, z0 + 1.26, z0 + 1.32, 'oak_x')
                pbox(I, th, r0, ua + 0.2, ua + 2.4, BAL - 0.6, BAL - 0.15, z0 + 0.32, z0 + 0.75, 'planter')
                for q in range(4):
                    add(I, pxf(ell((0, 0, 0), (0.32, 0.26, 0.3), 7), th, r0, ua + 0.5 + q * 0.55, BAL - 0.38, z0 + 0.85), 'leaf2' if q % 2 else 'leaf')
                if c in (0, 3, 5):
                    pbox(I, th, r0, ub - 1.6, ub - 1.0, 0.4, 1.0, z0 + 0.32, z0 + 0.75, 'oak_x')
    # the step's own deck above (a planter edge along the top of the face)
    zt = TP_Z + 5 * FLR
    pbox(I, th, r0, -TP_HALF, TP_HALF, -0.4, BAL, zt - 0.02, zt + 0.3, 'white')
    # the hero home's sliding door (a piece of its own) and terrace furniture
    ua, ub = HERO_U - HOME_W / 2 + 0.22, HERO_U + HOME_W / 2 - 0.22
    pa, pb_ = ua + (ub - ua) / 3, ua + 2 * (ub - ua) / 3
    add('tp_door', pxf(grid_tris(np.array([[[pa - (pa + pb_) / 2 + 0.04, 0, 0.42], [pa - (pa + pb_) / 2 + 0.04, 0, FLR - 0.2]],
                                           [[pb_ - (pa + pb_) / 2 - 0.04, 0, 0.42], [pb_ - (pa + pb_) / 2 - 0.04, 0, FLR - 0.2]]])),
                       th, r0, (pa + pb_) / 2, -0.22, TP_Z), 'glass')
    add('tp_door', pxf(box(-1.1, -0.03, 0.42, 1.1, 0.03, 0.46), th, r0, (pa + pb_) / 2, -0.22, TP_Z), 'frame')
    for u, v in ((5.5, 4.0), (-6.0, 6.0)):       # a table and chairs, a lounger
        pbox(I, th, r0, u - 0.6, u + 0.6, v - 0.6, v + 0.6, TP_Z + 0.70, TP_Z + 0.75, 'oak_x')
        add(I, pxf(tube([(0, 0, 0), (0, 0, 0.7)], 0.05, n=8), th, r0, u, v, TP_Z), 'frame')
        for du in (-1.0, 1.0):
            pbox(I, th, r0, u + du - 0.25, u + du + 0.25, v - 0.25, v + 0.25, TP_Z + 0.42, TP_Z + 0.46, 'oak_x')
            pbox(I, th, r0, u + du * 1.22 - 0.03, u + du * 1.22 + 0.03, v - 0.25, v + 0.25, TP_Z + 0.46, TP_Z + 0.9, 'oak_x')
    pbox(I, th, r0, -14.0, -9.5, 1.0, 4.0, TP_Z, TP_Z + 0.02, 'rug')


# ------------------------------------------------------------------------------------------- the sky street (line 6)
SS_R = Ri(SS_J)                                  # the ledge's edge over the void
SS_RB = Ri(SS_J + 1)                             # the back wall (shop fronts)
SS_Z = (SS_J + 1) * HB                           # the street level
SHOPS = [(-40.0, -30.0, 'aw_blue'), (-30.0, -21.0, 'aw_terra'), (-21.0, -13.0, 'aw_sage'), (-13.0, -5.0, 'aw_yel'),
         (14.0, 22.0, 'aw_pink'), (22.0, 31.0, 'aw_teal'), (31.0, 40.0, 'aw_terra')]
SCHOOL = (-4.0, 13.0)                            # the school yard (u range) in front of the school
CLINIC = (31.0, 40.0)


def build_street_set(rng):
    th, rb = SS_TH, SS_RB
    I = 'ss'
    # inward-facing frame: polar_M's y is outward, so "into the void" is -y. Local v < 0 is toward the axis.
    # the ledge floor from the edge (SS_R) to the back wall (SS_RB): v from SS_R - rb (about -12) to 0
    v_edge = SS_R - rb
    pbox(I, th, rb, -SS_HALF, SS_HALF, v_edge, 0.0, SS_Z - 0.4, SS_Z, 'path')
    pbox(I, th, rb, -SS_HALF, SS_HALF, v_edge, v_edge + 1.2, SS_Z, SS_Z + 1.1, 'planter')
    pbox(I, th, rb, -SS_HALF, SS_HALF, v_edge + 0.1, v_edge + 1.1, SS_Z + 1.1, SS_Z + 1.14, 'green')
    for u in np.arange(-SS_HALF + 3, SS_HALF, 9.0):
        add(I, pxf(tube([(0, 0, 0), (0, 0, 3.0)], 0.09, n=6), th, rb, u, v_edge + 0.6, SS_Z + 1.1), 'bark')
        add(I, pxf(ell((0, 0, 0), (1.0, 1.0, 1.25), 11), th, rb, u + rng.uniform(-0.3, 0.3), v_edge + 0.6, SS_Z + 4.0), 'leaf2' if int(u) % 2 else 'leaf')
    # the back wall: a lathe segment with shops at its foot, homes above (the facade material)
    a0, a1 = gap(th, SS_HALF, rb)
    ring_seg(I, [(rb, (SS_J + 2) * HB - 0.01), (rb, SS_Z + 5.0)], 'ifacade', a0, a1, 24)
    ring_seg(I, [(rb + 4.0, SS_Z + 5.0), (rb + 4.0, SS_Z)], 'white_in', a0, a1, 24)        # shop backs (4 m deep)
    ring_seg(I, [(rb, SS_Z + 5.0), (rb + 4.0, SS_Z + 5.0)], 'white_in', a0, a1, 24)        # shop ceilings (facing down)
    pbox(I, th, rb, -SS_HALF, SS_HALF, 0.0, 4.0, SS_Z - 0.4, SS_Z, 'path')                   # shop floors
    for u0, u1, am in SHOPS:
        uc = (u0 + u1) / 2
        pbox(I, th, rb, u0, u0 + 0.4, 0.0, 4.0, SS_Z, SS_Z + 5.0, 'white')                  # party walls
        pbox(I, th, rb, u0 + 0.6, u1 - 0.6, 3.0, 3.6, SS_Z, SS_Z + 4.2, 'shopin')          # lit shop back
        for q in range(3):                                                                  # shelves and goods
            pbox(I, th, rb, u0 + 0.8, u1 - 0.8, 2.4, 3.0, SS_Z + 0.9 + q * 1.0, SS_Z + 0.95 + q * 1.0, 'white')
            for w in range(int((u1 - u0 - 1.6) // 0.6)):
                cm = ('aw_blue', 'aw_terra', 'aw_sage', 'aw_yel', 'aw_pink', 'aw_teal')[(w + q + int(u0)) % 6]
                pbox(I, th, rb, u0 + 0.9 + w * 0.6, u0 + 1.3 + w * 0.6, 2.5, 2.9, SS_Z + 0.95 + q * 1.0, SS_Z + 1.3 + q * 1.0 + 0.1 * (w % 3), cm)
        if (u0, u1) == CLINIC:
            pbox(I, th, rb, uc - 0.9, uc + 0.9, -0.12, -0.02, SS_Z + 4.0, SS_Z + 4.8, 'sign_g')   # a plain rounded sign (no cross)
        add(I, pxf(grid_tris(np.array([[[u0 + 0.5 - uc, 0, 0.0], [u0 + 0.5 - uc, 0, 3.6]], [[u1 - 0.5 - uc, 0, 0.0], [u1 - 0.5 - uc, 0, 3.6]]])),
                   th, rb, uc, 0.05, SS_Z), 'glass')
        pbox(I, th, rb, u0 + 0.4, u1, -0.05, 0.1, SS_Z + 3.6, SS_Z + 3.8, 'frame')
        # the awning: its own piece so it can pop in
        add(f'aw{SHOPS.index((u0, u1, am))}', pxf(xform(box(u0 + 0.5 - uc, -2.2, -0.08, u1 - 0.5 - uc, 0.0, 0.0), R('x', math.radians(-14))),
                                                   th, rb, uc, 0.0, SS_Z + 4.15), am)
    for u0_, u1_ in ((-SS_HALF, -40.0), (40.0, SS_HALF)):     # closed fronts at the ends of the shop row
        pbox(I, th, rb, u0_, u1_, -0.02, 0.0, SS_Z, SS_Z + 5.0, 'white')
    # the school yard: a blue court with lines, a low fence, a yellow play frame
    s0, s1 = SCHOOL
    pbox(I, th, rb, s0, s1, v_edge + 1.4, -0.4, SS_Z, SS_Z + 0.03, 'court')
    for uu in (s0 + 2.0, (s0 + s1) / 2, s1 - 2.0):
        pbox(I, th, rb, uu - 0.06, uu + 0.06, v_edge + 1.8, -0.8, SS_Z + 0.03, SS_Z + 0.04, 'court_line')
    pbox(I, th, rb, s0, s1, v_edge + 1.4, v_edge + 1.48, SS_Z, SS_Z + 1.0, 'aw_teal')
    for q in range(3):
        add('ss_play', pxf(tube([(-1.2, 0, 0), (-1.2, 0, 2.2), (1.2, 0, 2.2), (1.2, 0, 0)], 0.08, n=8), th, rb, s0 + 4 + q * 1.4, -3.5, SS_Z), 'play')
    pbox(I, th, rb, s0, s1, -0.02, 0.0, SS_Z, SS_Z + 4.6, 'white')
    ring_seg(I, [(rb - 0.01, SS_Z + 5.0), (rb - 0.01, SS_Z + 0.0)], 'glass', *gap(th + s0 / rb + (s1 - s0) / 2 / rb, (s1 - s0) / 2 - 0.6, rb), 6)
    # glass rail along the edge
    ring_seg(I, [(SS_R + 0.15, SS_Z + 2.2), (SS_R + 0.15, SS_Z + 1.1)], 'glass', a0, a1, 24)


# ------------------------------------------------------------------------------------------- the farm hall (line 7)
FH_L, FH_W, FH_HT = 48.0, 20.0, 9.0
FH_ROWS = 6


def build_farm_hall(rng):
    cx, cy, z0 = FH_C
    I = 'fh'
    x0, x1, y0, y1 = cx - FH_L / 2, cx + FH_L / 2, cy - FH_W / 2, cy + FH_W / 2
    add(I, box(x0 - 0.3, y0 - 0.3, z0 - 0.3, x1 + 0.3, y1 + 0.3, z0), 'hallfloor')
    add(I, box(x0 - 0.3, y0 - 0.3, z0 + FH_HT, x1 + 0.3, y1 + 0.3, z0 + FH_HT + 0.3), 'white_in')
    add(I, box(x0 - 0.3, y0 - 0.3, z0, x0, y1 + 0.3, z0 + FH_HT), 'hallwall')
    add(I, box(x1, y0 - 0.3, z0, x1 + 0.3, y1 + 0.3, z0 + FH_HT), 'hallwall')
    add(I, box(x0, y1, z0, x1, y1 + 0.3, z0 + FH_HT), 'hallwall')
    add(I, box(x0, y0 - 0.3, z0, x1, y0, z0 + FH_HT), 'hallwall')

    # racks: rows along x, four trays high, crops in every tray; each row's LED strips glow (keyed per row)
    for rr in range(FH_ROWS):
        yr = y0 + 2.2 + rr * (FH_W - 4.4) / (FH_ROWS - 1)
        nm = f'fhrow{rr}'
        for xq in np.arange(x0 + 3.0, x1 - 2.9, 3.0):
            add(nm, box(xq - 0.05, yr - 0.62, z0, xq + 0.05, yr - 0.52, z0 + 6.2), 'rack')
            add(nm, box(xq - 0.05, yr + 0.52, z0, xq + 0.05, yr + 0.62, z0 + 6.2), 'rack')
        for tz in range(4):
            zt = z0 + 0.6 + tz * 1.45
            add(nm, box(x0 + 3.0, yr - 0.6, zt, x1 - 3.0, yr + 0.6, zt + 0.08), 'tray')
            add(nm, box(x0 + 3.0, yr - 0.4, zt + 1.2, x1 - 3.0, yr + 0.4, zt + 1.24), f'led{rr}')
            for xq in np.arange(x0 + 3.3, x1 - 3.2, 0.44):
                add(nm, ell((xq + rng.uniform(-0.08, 0.08), yr + rng.uniform(-0.3, 0.3), zt + 0.14), (0.2, 0.2, 0.12 + rng.uniform(0, 0.07)), 7),
                    'farmcrop' if (int(xq * 3) % 3) else 'leaf2')


# ------------------------------------------------------------------------------------------- trains (line 8)
CAP_L, CAP_W, CAP_D = 14.5, 4.4, 3.6


def rail_pt(th, z, dv=0.0):
    r = rail_r(z) + dv
    return (r * math.cos(th), r * math.sin(th), z)


def build_trains():
    for q, th in enumerate(TR_THS):
        half = 'b' if 0 < th % (2 * math.pi) < math.pi else 'f'
        for side in (-1, 1):
            pts = []
            for z in np.linspace(PARK_Z, HTOP + 2, 13):
                r = rail_r(z)
                a = th + side * 1.6 / r
                pts.append((r * math.cos(a), r * math.sin(a), z))
            add(f'rail{q}', tube(pts, 0.35, n=6), 'railm' if half == 'b' else 'railm')
        for j in range(NB):                       # brackets to each band face
            z = j * HB + HB - 3.0
            r = rail_r(z)
            add(f'rail{q}', xform(box(-1.9, 0.0, -0.4, 1.9, inner_r(z) - r, 0.4), polar_M(th, r, z)), 'railm')
        # the train: two rounded cars along the rail (local: x across, y outward toward the wall, z up the rail)
        for car in range(2):
            z0c = car * 7.4
            add(f'cap_{q}', rbox((0, 0, z0c + 3.5), (CAP_W, CAP_D, 7.0), 0.9, n=5), 'accent')
            add(f'cap_{q}', rbox((0, -0.35, z0c + 3.9), (CAP_W - 0.5, CAP_D - 0.2, 4.2), 0.5, n=5), 'train_win')
            add(f'cap_{q}', box(-CAP_W / 2 + 0.1, -CAP_D / 2 - 0.06, z0c + 1.15, CAP_W / 2 - 0.1, -CAP_D / 2 + 0.3, z0c + 1.45), 'white')
            add(f'cap_{q}', box(-CAP_W / 2 + 0.1, -CAP_D / 2 - 0.06, z0c + 6.35, CAP_W / 2 - 0.1, -CAP_D / 2 + 0.3, z0c + 6.55), 'white')
        add(f'cap_{q}', box(-0.8, -0.5, 14.35, 0.8, 0.5, 14.5), 'glow')
        add(f'cap_{q}', box(-0.6, -0.4, 7.0, 0.6, 0.4, 7.4), 'accent_dk')
    add('station', xform(box(-12, -14.0, -0.5, 12, 0.0, 0.1), polar_M(TR_THS[0], rail_r(0.5), PARK_Z)), 'path')
    add('station', xform(box(-12, -14.0, 0.1, 12, -13.4, 1.1), polar_M(TR_THS[0], rail_r(0.5), PARK_Z)), 'glass')


def capsule_mesh():
    """A rounded dusty-blue capsule, CAP_L long along +z, centred on the rail line (local x across, y toward the wall)."""
    prof = []
    for q in range(9):
        a = math.pi / 2 * q / 8
        prof.append((CAP_W / 2 * math.sin(a) + 1e-3, CAP_L - CAP_W / 2 + CAP_W / 2 * math.cos(a) - CAP_L / 2))
    prof = [(CAP_W / 2 * math.cos(math.pi / 2 * q / 8) + 1e-3, -CAP_L / 2 + CAP_W / 2 - CAP_W / 2 * math.sin(math.pi / 2 * q / 8))
            for q in range(8, -1, -1)] + [(CAP_W / 2, CAP_L / 2 - CAP_W / 2)] + prof[::-1][1:]
    prof = sorted(set(prof), key=lambda p: p[1])
    P, N = lathe(prof, n=24)
    # squash to CAP_D deep and stand it on z = 0 (the foot)
    P = P * np.array([1.0, CAP_D / CAP_W, 1.0]); N = N * np.array([1.0, CAP_W / CAP_D, 1.0])
    N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-12
    P[..., 2] += CAP_L / 2
    return P, N


# ------------------------------------------------------------------------------------------- people
LOOKS = [dict(top=(110, 140, 178), bottom=(232, 228, 220), hair=(70, 52, 40), hair_style='long'),
         dict(top=(236, 236, 232), bottom=(70, 84, 110), hair=(44, 36, 30), hair_style='short'),
         dict(top=(214, 120, 104), bottom=(60, 66, 80), hair=(150, 110, 70), hair_style='pony'),
         dict(top=(150, 182, 150), bottom=(214, 204, 186), hair=(30, 26, 24), hair_style='short'),
         dict(top=(238, 206, 120), bottom=(84, 96, 122), hair=(96, 66, 44), hair_style='bun'),
         dict(top=(176, 160, 210), bottom=(232, 228, 220), hair=(60, 44, 34), hair_style='long'),
         dict(top=(126, 156, 190), bottom=(110, 100, 92), hair=(36, 30, 26), hair_style='short'),
         dict(top=(232, 150, 170), bottom=(70, 84, 110), hair=(120, 84, 56), hair_style='pony')]
KINDS = ['woman', 'man', 'woman', 'man', 'woman', 'girl', 'man', 'boy']
HOOK_P = []                                      # (fig, keys) people walking past the hook camera
FAM = []
STREET_P = []
KIDS = []


def build_people():
    # the hook: people walking north on the plain around the camera path (camera x ~ 0, y from -1580)
    r2 = np.random.default_rng(3)
    hp = [(-1.6, -1586.0, 6.0), (2.9, -1584.6, -10.0), (-0.9, -1580.5, -4.0)]   # close to the lens at frame 0 (rear 3/4)
    while len(hp) < 30:
        y = r2.uniform(-1586.0, -1572.0)
        x = r2.uniform(-(0.6 * (y + 1592) + 2.5), 0.6 * (y + 1592) + 2.5)
        if math.hypot(x - 0.6, y + 1588) > 10.5:
            continue
        if abs(x - 0.6) < 1.6 and y < -1576:                     # keep the camera's corridor clear
            continue
        if any(math.hypot(x - a, y - b) < 1.3 for a, b, _ in hp):
            continue
        yaw = r2.uniform(-25, 25) + (180.0 if r2.random() < 0.25 else 0.0)
        hp.append((x, y, yaw))
    hp.append((-1.6, -1588.4, 90.0))                             # a crosser right in front of the lens at frame 0
    for q, (x, y, yaw) in enumerate(hp):
        lk = dict(LOOKS[q % 8]); lk['top'] = SHIRTS[(q * 5) % len(SHIRTS)]
        f = fg.Person(f'hp{q}', KINDS[q % 8], look=dict(lk, fabric=True)).build('stand', at=(x, y, yaw), floor=0.0)
        HOOK_P.append((f, (x, y, yaw)))
    # the family on the terrace (ground floor of the hero home)
    th, r0 = TP_TH, TP_R
    for q, (kind, lk) in enumerate((('man', LOOKS[1]), ('woman', LOOKS[0]), ('girl', LOOKS[7]))):
        f = fg.Person(f'fam{q}', kind, look=dict(lk, fabric=True)).build('stand', at=(0, 0, 0), floor=TP_Z)
        FAM.append(f)
    for q in range(4):                           # kids on the school court
        f = fg.Person(f'kid{q}', ('boy', 'girl')[q % 2], look=dict(LOOKS[(q + 5) % 8], top=SHIRTS[(q * 3 + 1) % len(SHIRTS)], fabric=True)).build('stand', at=(0, 0, 0), floor=SS_Z + 0.03)
        KIDS.append(f)
    # the sky street: walkers
    for q in range(7):
        f = fg.Person(f'sp{q}', KINDS[(q + 3) % 8], look=dict(LOOKS[(q + 2) % 8], fabric=True)).build('stand', at=(0, 0, 0), floor=SS_Z)
        STREET_P.append(f)


def terrace_xy(u, v):
    """World (x, y) and the 'outward' yaw for a point of the terrace set."""
    th = TP_TH + u / TP_R
    r = TP_R + v
    return r * math.cos(th), r * math.sin(th), math.degrees(math.atan2(math.cos(th), math.sin(th)))


def street_xy(u, v):
    th = SS_TH + u / SS_RB
    r = SS_RB + v
    return r * math.cos(th), r * math.sin(th), th


# ------------------------------------------------------------------------------------------- build
def build():
    materials()
    rng = np.random.default_rng(11)
    build_plain(rng)
    build_towers()
    build_mountain()
    build_terrace_set(rng)
    build_street_set(rng)
    build_farm_hall(rng)
    build_trains()
    # instancing prototypes (world_hook instances them by the thousand): a capsule person, a bush, a park tree
    for sx in (-0.09, 0.09):
        add('proto_person', tube([(sx, 0, 0.02), (sx, 0, 0.86)], [0.075, 0.085], n=6), 'crowd_legs')
    add('proto_person', tube([(0, 0, 0.84), (0, 0, 1.40)], [0.16, 0.19, 0.2, 0.17], n=8), 'crowd')
    for sx in (-0.23, 0.23):
        add('proto_person', tube([(sx, 0, 1.38), (sx * 1.1, 0.02, 0.86)], [0.055, 0.045], n=5), 'crowd')
    add('proto_person', ellipsoid((0, 0, 1.56), (0.095, 0.11, 0.125), 8), 'crowd_head')
    add('proto_person', ellipsoid((0, 0.015, 1.61), (0.1, 0.115, 0.1), 8), 'crowd_hair')
    add('proto_bush', ellipsoid((0, 0, 1.0), (2.0, 2.0, 1.6), 9), 'bush')
    add('proto_bush', ellipsoid((0.9, 0.4, 1.5), (1.4, 1.4, 1.3), 8), 'leaf2')
    add('proto_tree', tube([(0, 0, 0), (0, 0, 5)], 0.35, n=6), 'bark')
    add('proto_tree', ellipsoid((0, 0, 8.0), (4.5, 4.5, 5.0), 11), 'leaf')
    add('proto_tree', ellipsoid((1.8, 1.0, 9.5), (3.0, 3.0, 3.2), 9), 'leaf2')
    add('_t', (np.array([[[0, 0, -50.0], [0.001, 0, -50.0], [0, 0.001, -50.0]]]), np.array([[[0, 0, 1.0]] * 3])), 'white_in')
    build_people()
    if ph is not None and KIT:
        kit_looks()
        tx, ty, _ = terrace_xy(-11.0, 7.0)
        ph.model('tp_plant', 'potted_plant_04', at=(tx, ty, TP_Z), height=1.1, yaw=30, proxy_mat='leaf2')
        tx, ty, _ = terrace_xy(5.5, 4.0)
        ph.model('tp_fruit', 'food_apple_01', at=(tx, ty, TP_Z + 0.75), height=0.09, proxy_mat='aw_terra')
        tx, ty, _ = terrace_xy(-2.6, -4.6)
        ph.model('tp_plant2', 'potted_plant_01', at=(tx, ty, TP_Z + 0.32), height=1.3, yaw=10, proxy_mat='leaf2')
        sx, sy, _ = street_xy(-17.0, -5.5)
        ph.model('ss_plant', 'potted_plant_02', at=(sx, sy, SS_Z), height=1.2, yaw=0, proxy_mat='leaf2')
        ph.USED[HDRI] = 'hdri'
        ph.credits(HERE)


# ------------------------------------------------------------------------------------------- camera
def P(x, y, z, yaw, pitch, vf=60.0):
    return dict(pos=(x, y, z), yaw=yaw, pitch=pitch, vf=vf)


def look(x, y, z, tx, ty, tz, vf=60.0):
    dx, dy, dz = tx - x, ty - y, tz - z
    return P(x, y, z, math.degrees(math.atan2(dx, dy)), math.degrees(math.atan2(dz, math.hypot(dx, dy))), vf)


def tlook(u, v, z, tu, tv, tz, vf=60.0):
    """look() in the terrace set's (u, v) frame."""
    x, y, _ = terrace_xy(u, v); tx, ty, _ = terrace_xy(tu, tv)
    return look(x, y, z, tx, ty, tz, vf)


def slook(u, v, z, tu, tv, tz, vf=60.0):
    x, y, _ = street_xy(u, v); tx, ty, _ = street_xy(tu, tv)
    return look(x, y, z, tx, ty, tz, vf)


# voice (voice_timing.json): L1 0.08  L2 3.95  L3 9.03  L4 14.42  L5 19.48  L6 24.05  L7 29.11  L8 33.90  L9 37.63
L = [0.08, 3.95, 9.03, 14.42, 19.48, 24.05, 29.11, 33.90, 37.63]
FCX, FCY, FCZ = FH_C
ST = [
    # 0 hook: low over the crowd, rising and moving, then a swoop up and back (still low enough to read heads)
    (0.00, 3.93, (look(0.6, -1591.0, 3.0, 0.0, -1560.0, 0.4, 64), look(40.0, -1760.0, 55.0, 0.0, -1080.0, 20.0, 60))),
    # 1 the single tower rises among the crowd
    (3.95, 6.25, (look(-150.0, -1270.0, 14.0, 0.0, -1060.0, 80.0, 58), look(140.0, -1240.0, 40.0, 0.0, -1060.0, 95.0, 58))),
    # 2 two hundred towers pop up: higher, looking down so the grid reads
    (6.25, 9.03, (look(380.0, -2500.0, 640.0, 0.0, -300.0, 40.0, 56), look(120.0, -2050.0, 540.0, 0.0, -150.0, 40.0, 56))),
    # 3 THE WOW, one continuous high three-quarter orbit: towers slide, step up, terraces swallow them, the dome lands
    (9.03, 14.42, None),
    # 4 the terrace: behind the family as they step out, looking out over the planters to the plain
    (14.42, 16.95, (tlook(4.0, 9.0, TP_Z + 1.8, -1.0, 0.0, TP_Z + 1.9, 58), tlook(6.5, 11.0, TP_Z + 3.2, -1.5, 0.5, TP_Z + 2.2, 58))),
    # 5 outside in the sun: arc out and pull back, the balconies face the camera, the ring curves away
    (16.95, 19.48, (tlook(-30.0, 60.0, TP_Z + 14.0, 0.0, 0.0, TP_Z + 8.0, 54), tlook(-90.0, 300.0, TP_Z + 110.0, 0.0, 0.0, TP_Z + 45.0, 54))),
    # 6 the x-ray: the front half fades; push in to the cut face and the hollow
    (19.48, 21.70, (look(-1600.0, -2350.0, 1450.0, -150.0, 80.0, 90.0, 50), look(-1200.0, -1650.0, 1050.0, -150.0, 120.0, 90.0, 50))),
    # 7 money shot: inside over the lake, under the glass roof (slow crane with a lateral slide)
    (21.70, 24.05, (look(-120.0, -160.0, 60.0, 60.0, 240.0, 140.0, 70), look(40.0, -120.0, 95.0, 120.0, 300.0, 220.0, 70))),
    # 8 the sky street: tracking along the shops at eye height
    (24.05, 26.45, (slook(-46.0, -6.5, SS_Z + 2.3, -20.0, -3.2, SS_Z + 1.5, 60), slook(-31.0, -6.8, SS_Z + 2.6, -5.0, -3.0, SS_Z + 1.4, 60))),
    # 9 the school yard: kids on the court
    (26.45, 27.70, (slook(-3.0, -6.0, SS_Z + 7.5, 5.0, -4.5, SS_Z + 0.2, 60), slook(1.5, -6.2, SS_Z + 7.0, 9.0, -4.2, SS_Z + 0.2, 60))),
    # 10 the clinic: its plain green sign, people passing
    (27.70, 29.11, (slook(25.5, -6.8, SS_Z + 2.4, 36.0, -0.5, SS_Z + 3.4, 58), slook(28.5, -6.4, SS_Z + 2.3, 37.0, -0.5, SS_Z + 3.6, 58))),
    # 11 inside a farm hall: the racks light up in a wave down the aisle
    (29.11, 31.40, (look(FCX - 22.8, FCY - 3.12, FCZ + 2.7, FCX + 6.0, FCY - 2.6, FCZ + 1.7, 64), look(FCX - 17.0, FCY - 3.12, FCZ + 3.1, FCX + 12.0, FCY - 2.4, FCZ + 1.5, 64))),
    # 12 a lateral dolly across the ends of the rows
    (31.40, 33.90, (look(FCX - 23.2, FCY - 5.0, FCZ + 3.4, FCX + 10.0, FCY - 3.0, FCZ + 1.4, 60), look(FCX - 23.2, FCY + 3.5, FCZ + 3.2, FCX + 10.0, FCY + 5.0, FCZ + 1.4, 60))),
    # 13 the train waits at the park station
    (33.90, 35.25, None),
    # 14 riding up the wall beside the train
    (35.25, 37.63, None),
    # 15 out through the glass roof to the final wide, orbiting to the end
    (37.63, DUR, (look(-20.0, -120.0, 300.0, 40.0, 220.0, 170.0, 66), look(1000.0, -2900.0, 1250.0, 0.0, 0.0, 60.0, 60))),
]
SHAKES = ((0.12, 0.8), (4.25, 1.0), (10.70, 1.4), (13.35, 1.0), (19.62, 0.8), (37.70, 0.8))
PAN = 16.0
RIDE = (35.30, 37.62)                            # the capsule's climb
TR_WAIT = (33.90, 35.30)


def cap_z(t):
    if t < RIDE[0]:
        return PARK_Z + 0.2
    u = c01((t - RIDE[0]) / (RIDE[1] - RIDE[0]))
    s = u * u * (3 - 2 * u) * 0.35 + 0.65 * (u ** 1.6)
    return PARK_Z + 0.2 + s * (HTOP - 40.0)


def cap_M(z, th=None):
    th = TR_THS[0] if th is None else th
    r = rail_r(z) - 2.6
    tilt = math.atan2(DI, HB)                    # the rail leans back toward the wall
    return polar_M(th, r, z) @ R('x', -tilt)


def _pose(a, b, s):
    c = lerp_cam(a, b, s, lift=0.0)
    c['vfov'] = a['vf'] + (b['vf'] - a['vf']) * s
    return c


def shake(c, t):
    for t0, amp in SHAKES:
        tau = t - t0
        if 0 < tau < 0.5:
            k = amp * math.exp(-tau / 0.10)
            sc_ = max(0.05, min(6.0, np.linalg.norm(np.array(c['pos'])) * 0.0))
            c = dict(c); c['pitch'] = c['pitch'] + 0.5 * k * math.sin(2 * math.pi * 19 * tau)
            c['yaw'] = c['yaw'] + 0.3 * k * math.sin(2 * math.pi * 13 * tau + 0.7)
    return c


def wow_cam(t):
    """A high three-quarter orbit around the site, then (from WOW_CUT) a closer low angle as the top rings and dome land."""
    if t < WOW_CUT:
        u = c01((t - ST[3][0]) / (WOW_CUT - ST[3][0]))
        az = math.radians(-118.0 + 48.0 * u)
        d = 3100.0 - 700.0 * u
        z = 720.0 - 120.0 * u
        return look(d * math.cos(az), d * math.sin(az), z, 0.0, 0.0, 60.0 + 80.0 * u, 58)
    u = c01((t - WOW_CUT) / (ST[3][1] - WOW_CUT))
    az = math.radians(-60.0 + 45.0 * u)
    d = 2300.0 - 350.0 * u
    return look(d * math.cos(az), d * math.sin(az), 260.0 + 120.0 * u, 0.0, 0.0, 300.0 + 60.0 * u, 60)


def train_cam(t):
    th = TR_THS[0]
    if t < TR_WAIT[1]:
        u = c01((t - TR_WAIT[0]) / (TR_WAIT[1] - TR_WAIT[0]))
        # from the park: 3/4 view of the capsule at the station, the wall rising behind it
        x, y, _ = street_xy(0, 0)
        p = np.array(polar_M(th, rail_r(0.5) - 30.0 + 5.0 * u, 0.0) @ np.array([-12.0 + 3.0 * u, 0.0, 0.0, 1.0]))[:3]
        tgt = np.array(polar_M(th, rail_r(0.5) - 2.6, 0.0) @ np.array([0.0, 0.0, 0.0, 1.0]))[:3]
        return look(p[0], p[1], 2.2 + 1.5 * u, tgt[0], tgt[1], 12.0 + 4.0 * u, 62)
    z = cap_z(t)
    u = c01((t - RIDE[0]) / (RIDE[1] - RIDE[0]))
    r = rail_r(z)
    p = np.array(polar_M(th, r - 11.0, z) @ np.array([6.0, 0.0, -10.0, 1.0]))[:3]
    p[2] = max(p[2], PARK_Z + 2.0)
    zt = z + 34.0
    tgt = np.array(polar_M(th, rail_r(zt) - 3.0, zt) @ np.array([0.0, 0.0, 0.0, 1.0]))[:3]
    return look(p[0], p[1], p[2], tgt[0], tgt[1], tgt[2], 64)


HOOK_SKIM = 1.2


def hook_cam(t):
    a = ST[0][2][0]
    if t < HOOK_SKIM:
        c = dict(a); c['pos'] = (a['pos'][0], a['pos'][1] + 7.0 * t, a['pos'][2] + 2.2 * t)
        c['pitch'] = a['pitch'] - 9.0 * t / HOOK_SKIM
        c['yaw'] = a['yaw'] - 10.0 + 18.0 * t / HOOK_SKIM
        c['vfov'] = c.pop('vf'); return c
    a2 = dict(a); a2['pos'] = (a['pos'][0], a['pos'][1] + 7.0 * HOOK_SKIM, a['pos'][2] + 2.2 * HOOK_SKIM); a2['yaw'] = a['yaw'] + 8.0; a2['pitch'] = a['pitch'] - 9.0
    u = c01((t - HOOK_SKIM) / (ST[0][1] - HOOK_SKIM))
    s = 0.6 * smooth(min(1.0, u / 0.9)) + 0.4 * u
    s = s * s * 0.25 + s * 0.75 if u < 0.15 else s
    return _pose(a2, ST[0][2][1], s)


def final_cam(t):
    a, b = ST[-1][2]
    t0 = ST[-1][0]
    up = dict(a); up['pos'] = (a['pos'][0], a['pos'][1] - 40.0, HTOP + DOME_H + 70.0); up['pitch'] = -24.0; up['yaw'] = 8.0
    if t < t0 + 1.25:                            # straight up through the glass, tilting down to the lake
        u = smooth(c01((t - t0) / 1.25))
        u = 0.25 * u + 0.75 * (1 - (1 - c01((t - t0) / 1.25)) ** 2)
        return _pose(a, up, u)
    u = c01((t - t0 - 1.25) / (DUR - t0 - 1.25))
    s = 0.45 * (1 - (1 - min(1.0, u / 0.35)) ** 2) + 0.55 * u   # keeps pulling back to the last frame
    c = _pose(up, b, s)
    ang = math.radians(80.0 * u)                 # a steady orbit around the mountain, all the way to the end
    x, y, z = c['pos']
    c['pos'] = (x * math.cos(ang) - y * math.sin(ang), x * math.sin(ang) + y * math.cos(ang), z)
    c['yaw'] = c['yaw'] - math.degrees(ang)
    return c


def camera(t):
    if REST:
        i = min(len(ST) - 1, int(t))
        st = ST[i][2]
        if st is None and i == 3:
            c = wow_cam(9.1 if not REST_END else 14.4)
        elif st is None:
            c = train_cam(TR_WAIT[0] + 0.3 if i == 13 else (RIDE[0] + 0.9 if not REST_END else RIDE[1] - 0.2))
        else:
            c = dict(st[1] if REST_END else st[0])
        c['vfov'] = c.pop('vf')
        return c
    for i, (t0, t1, poses) in enumerate(ST):
        if t < t1 or i == len(ST) - 1:
            u = c01((t - t0) / (t1 - t0))
            if poses is None and i == 3:
                c = wow_cam(t)
                c['vfov'] = c.pop('vf')
                return shake(c, t)
            if poses is None:
                c = train_cam(t)
                c['vfov'] = c.pop('vf')
                return shake(c, t)
            a, b = poses
            if i == len(ST) - 1:                         # rise out through the dome, pull back, then a slow drift
                c = final_cam(t)
                return shake(c, t)
            elif i == 0:                                 # the hook: skim forward between the walkers, then swoop up and back
                c = hook_cam(t)
                return shake(c, t)
            elif i == 7:                                 # the money shot: slow and smooth
                s = smooth(u)
            else:
                s = 0.55 * u + 0.45 * (1 - (1 - u) ** 3)
            c = _pose(a, b, s)
            c['yaw'] += (PAN if i % 2 else -PAN) * (s - 0.5) * (0 if i in (0, 4, 7, 12, 15) else 1)
            return shake(c, t)
    return _pose(*ST[-1][2], 1.0)


CUTS = sorted([s[0] for s in ST[1:]] + [WOW_CUT])


# ------------------------------------------------------------------------------------------- beat sheet (seconds)
TW0_T = 4.15                                     # the first tower pops up ("a normal skyscraper")
TWS_T = (6.45, 8.10)                             # the rest pop up in a wave from the first ("two hundred of them")
SLIDE_T = (9.25, 10.70)                          # towers slide together and step up ("build a mountain")
RING_T = (10.75, 13.10)                          # the outer terraces stack bottom to top
DOME_T = 13.35                                   # the dome lands
TW_HIDE = 13.0                                   # the towers are fully covered
CROWD_HIDE = 3.95                                # the far crowd carpet reads as a pink smudge in the wide shots
DOOR_T = (13.30, 13.70)                          # the sliding door opens
XRAY_T = (19.62, 19.97)                          # the front half fades
XRAY_BACK = (36.2, 36.9)                         # ... and comes back while the camera rides the back wall
AW_T = [24.35 + 0.28 * q for q in range(len(SHOPS))]
FARM_T = [29.2 + 0.07 * j for j in range(10)]
ROW_T = [29.30 + 0.26 * r for r in range(FH_ROWS)]
DING_T = 23.10                                   # "...and a glass roof"


def tower_state(i, t):
    """(4x4, visible) for tower i."""
    t_pop = TW0_T if i == 0 else TWS_T[0] + (TWS_T[1] - TWS_T[0]) * (i - 1) / (NTW - 2)
    if t < t_pop or t >= TW_HIDE:
        return I4, False
    x0, y0 = TW_ST[i]
    x1, y1, r1 = TW_EN[i]
    h1 = mountain_h(r1) + 6.0
    tau = t - t_pop
    sz = 1.0
    if tau < 0.30:                               # rise out of the ground with a slight overshoot
        sz = eob(tau / 0.30, 1.6)
    elif tau < 0.55:
        sz = 1.0 + 0.02 * math.sin((tau - 0.30) / 0.25 * math.pi) * math.exp(-(tau - 0.3) * 6)
    # the slide: staggered slightly by distance so the merge ripples inward
    d0 = math.hypot(x0, y0)
    lag = 0.25 * (1 - min(1.0, d0 / 1400.0))
    u = smooth(c01((t - SLIDE_T[0] - lag) / (SLIDE_T[1] - SLIDE_T[0] - 0.25)))
    x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
    h = (TW_H + (h1 - TW_H) * u) / TW_H * sz
    M = T(x, y, 0) @ S(1.0 + 0.35 * u, 1.0 + 0.35 * u, max(h, 1e-3)) @ T(-x0, -y0, 0)
    # sink into the terraces as they land over it
    k_cover = int(min(NS - 1, max(0, (h1 - 6) // HS)))
    t_cov = ring_t(k_cover) + 0.2
    if t > t_cov:
        s2 = 1.0 - smooth(c01((t - t_cov) / 0.4))
        M = T(x, y, 0) @ S(1.35, 1.35, max(h * s2, 1e-3)) @ T(-x0, -y0, 0)
    return M, True


def ring_t(k):
    return RING_T[0] + (RING_T[1] - RING_T[0]) * k / (NS - 1)


def band_t(j):
    return ring_t(min(NS - 1, 2 * j + 1))


def land_M(t, t1, h, dur=0.22):
    """Drop from h above, land at t1 with a small settle."""
    if t >= t1:
        tau = t - t1
        return T(0, 0, -h * 0.012 * math.exp(-tau / 0.06) * math.sin(tau / 0.12 * math.pi)) if tau < 0.3 else I4
    u = c01((t - (t1 - dur)) / dur)
    return T(0, 0, h * (1 - u * u))


def pop_s(t, t0, dur=0.26, pivot=(0, 0, 0)):
    tau = t - t0
    if tau < 0:
        return about(pivot, S(1e-3, 1e-3, 1e-3)), False
    s = eob(min(1.0, tau / dur), 1.8)
    return about(pivot, S(s, s, s)), True


def timeline():
    tl = Timeline(rk, fps=FPS)
    if REST:
        rest_poses(tl)
        return tl

    def E(t, kind, strength=0.6, **kw):
        e = dict(t=round(t, 3), name=kind, strength=strength, kind=kind); e.update(kw)
        tl.events.append(e)

    # the hook
    E(0.05, 'hit', 0.9)
    tl.custom('_t', lambda t: (T(t, 0, 0), True))
    # towers
    for i in range(NTW):
        tl.custom(f'tw{i}', lambda t, i=i: tower_state(i, t))
    E(TW0_T + 0.28, 'pop', 0.8, f0=300); E(TW0_T + 0.30, 'thud', 0.8)
    for q in range(28):                          # a cascade of pops across the wave
        tq = TWS_T[0] + (TWS_T[1] - TWS_T[0]) * q / 27 + 0.25
        E(tq, 'pop', 0.45 + 0.2 * (q % 3 == 0), f0=260 + 14 * (q % 9))
    E(SLIDE_T[1], 'riser', 0.0, len=1.35)        # the riser ends on the merge's hit
    E(SLIDE_T[0] + 0.1, 'scrape', 0.6, len=1.3)
    E(SLIDE_T[1] + 0.02, 'hit', 1.0)
    # the terraces: outer rings and inner bands drop on bottom to top, then the rim and dome
    for k in range(NS):
        for half in ('_b', '_f'):
            tl.custom(f'or{k}{half}', lambda t, k=k: (land_M(t, ring_t(k), 80.0), t >= ring_t(k) - 0.22))
        if k % 2 == 0:
            E(ring_t(k), 'thud', 0.55 + 0.02 * k)
    for j in range(NB):
        for half in ('_b', '_f'):
            tl.custom(f'ib{j}{half}', lambda t, j=j: (land_M(t, band_t(j), 80.0), t >= band_t(j) - 0.22))
        tl.custom(f'cap{j}', lambda t, j=j: (land_M(t, band_t(j), 80.0), t >= band_t(j) - 0.22))
    for half in ('_b', '_f'):
        tl.custom(f'rim{half}', lambda t: (land_M(t, ring_t(NS - 1) + 0.12, 60.0), t >= ring_t(NS - 1) - 0.1))
        tl.custom(f'dome{half}', lambda t: (land_M(t, DOME_T, 220.0, 0.35), t >= DOME_T - 0.35))
    E(DOME_T, 'deep', 0.9)
    E(DOME_T + 0.05, 'ding', 0.5, note=81)
    tl.custom('park', lambda t: (I4, t >= ring_t(0)))
    for j in range(10):
        tl.custom(f'farm{j}', lambda t, j=j: (I4, t >= band_t(j)))
    # the terrace set: there from the landing of its step; gone at the x-ray
    for nm in ('tp', 'tp_door', 'tp_plant', 'tp_fruit', 'tp_plant2'):
        if nm == 'tp_door':
            continue
        tl.custom(nm, lambda t: (land_M(t, ring_t(TP_K), 150.0), ring_t(TP_K) - 0.22 <= t and xray_alpha(t) > 0.5))

    def door(t):
        u = smooth(c01((t - DOOR_T[0]) / (DOOR_T[1] - DOOR_T[0])))
        th = TP_TH
        d = np.array([-math.sin(th), math.cos(th), 0.0]) * (-(HOME_W - 0.44) / 3 * 0.95 * u)
        return land_M(t, ring_t(TP_K), 150.0) @ T(*d), ring_t(TP_K) - 0.22 <= t and xray_alpha(t) > 0.5
    tl.custom('tp_door', door)
    # static sets (sky street, station, rails, farm hall) would float in the sky before the mountain stands
    for nm in rk.ORDER:
        if nm not in tl.anims and nm.split('_')[0].rstrip('0123456789') in ('rail', 'ss', 'station', 'fh', 'fhrow'):
            tl.custom(nm, lambda t: (I4, REST or t >= RING_T[1]))
    E(14.55, 'swish', 0.45)
    # x-ray
    E(XRAY_T[0] + 0.05, 'hit', 0.8)
    E(XRAY_T[0] + 0.3, 'ding', 0.4, note=79)
    E(DING_T, 'ding', 0.55, note=84)
    # sky street awnings pop in
    for q in range(len(SHOPS)):
        tl.custom(f'aw{q}', lambda t, q=q: pop_s(t, AW_T[q], pivot=street_pivot(q)))
        E(AW_T[q] + 0.18, 'pop', 0.55, f0=330 + 30 * q)
    tl.custom('ss_play', lambda t: pop_s(t, 26.75, pivot=(*street_xy((SCHOOL[0] + SCHOOL[1]) / 2 - 2.0, -3.5)[:2], SS_Z)))
    E(26.93, 'boing', 0.4)
    # farms: the cut-face halls light row by row; the hall's racks row by row
    for j in range(10):
        E(FARM_T[j] + 0.02, 'pip', 0.45)
    for r in range(FH_ROWS):
        E(ROW_T[r], 'tink', 0.45)
    # trains
    for q in range(len(TR_THS)):
        tl.custom(f'cap_{q}', lambda t, q=q: train_state(q, t))
    tl.custom('carpet', lambda t: (I4, t < CROWD_HIDE or t >= L[8] + 1.0))
    E(RIDE[0], 'cut', 0.7, len=0.45)
    E(RIDE[0] + 0.05, 'hum', 0.5, dur=2.0)
    # payoff
    E(L[8], 'hit', 1.0)
    for c in CUTS:
        if c not in (L[8],):
            E(c, 'cut', 0.5, len=0.32)
    people(tl)
    duck_under_voice(tl)
    return tl


def street_pivot(q):
    u0, u1, _ = SHOPS[q]
    x, y, _ = street_xy((u0 + u1) / 2, 0.0)
    return (x, y, SS_Z + 4.15)


def train_state(q, t):
    if q == 0:
        z = cap_z(t)
        return cap_M(z), t >= 30.0
    # the other capsules: slow loops up and down their rails, all the time after the mountain is built
    ph_ = q * 0.37
    z = PARK_Z + 0.2 + (HTOP - 40) * (0.5 + 0.5 * math.sin(2 * math.pi * (t / 26.0 + ph_)))
    return cap_M(z, TR_THS[q]), t >= DOME_T


def duck_under_voice(tl):
    vt = os.path.join(HERE, 'voice_timing.json')
    if not os.path.exists(vt):
        return
    lines = [(v['t0'], v['t1']) for v in json.load(open(vt))]
    for e in tl.events:
        if e['t'] < 0.5 or e['kind'] in ('hit', 'cut', 'riser', 'ding'):
            continue
        if any(a - 0.05 <= e['t'] <= b + 0.05 for a, b in lines):
            if e['kind'] == 'deep':
                e['kind'] = 'thud'
            e['strength'] = round(e['strength'] * 0.65, 3)


def rest_poses(tl):
    for i in range(NTW):
        tl.custom(f'tw{i}', lambda t: (I4, False))
    tl.custom('tp_door', lambda t: (I4, True))
    for q in range(len(TR_THS)):
        tl.custom(f'cap_{q}', lambda t, q=q: (cap_M(60.0 + 50 * q, TR_THS[q]), True))
    for nm in ('tp', 'tp_door', 'tp_plant', 'tp_fruit', 'tp_plant2'):
        tl.custom(nm, lambda t: (I4, not REST_XRAY))
    tl.custom('carpet', lambda t: (I4, False))
    people(tl, rest=True)


# ------------------------------------------------------------------------------------------- people motion
_W = {}


def idle(t, ph_=0.0):
    q = dict(fg.POSES['stand'])
    w = math.sin(2 * math.pi * 0.3 * t + ph_)
    q['hip_l'] = 3 + 2 * w; q['knee_l'] = 6 + 3 * w; q['spine_side'] = 1.5 * w
    q['sh_l'] = 8; q['sh_r'] = 10; q['sh_l_out'] = 7; q['sh_r_out'] = 7; q['elbow_l'] = 22; q['elbow_r'] = 18
    q['neck_turn'] = 14 * math.sin(2 * math.pi * 0.08 * t + ph_)
    return q


def relax_arms(q, t, ph_=0.0):
    q = dict(q)
    q['sh_l_out'] = max(q.get('sh_l_out', 0), 7); q['sh_r_out'] = max(q.get('sh_r_out', 0), 7)
    q['elbow_l'] = max(q.get('elbow_l', 0), 16); q['elbow_r'] = max(q.get('elbow_r', 0), 16)
    q['neck_turn'] = q.get('neck_turn', 0) + 10 * math.sin(2 * math.pi * 0.12 * t + ph_)
    return q


def walker(fig, keys, ph_=0.0):
    if fig.inst not in _W:
        _W[fig.inst] = fg.walk(keys, fig)
    pf, af = _W[fig.inst]
    return (lambda t: relax_arms(pf(t), t, ph_)), af


def people(tl, rest=False):
    # the hook walkers: a slow walk north, all through the hook; hidden after it
    for q, (f, (x, y, yaw)) in enumerate(HOOK_P):
        if rest:
            f.animate(tl, visible=False)
            continue
        dx = 5.6 * math.sin(math.radians(yaw))
        dy = 5.6 * math.cos(math.radians(yaw))
        if yaw == 90.0:                          # the crosser walks briskly across the camera's path, ahead of it
            pf, af = walker(f, [(-0.5, (x - 0.6, y, yaw)), (1.6, (x + 3.6, y + 0.3, yaw))], ph_=q)
        else:
            pf, af = walker(f, [(-0.6 - 0.11 * q, (x - dx * 0.1, y - dy * 0.1, yaw)), (4.2, (x + dx, y + dy, yaw))], ph_=q)
        f.animate(tl, pose=pf, at=af, floor=0.0, visible=lambda t: t < 3.95)
    # the family: out through the sliding door onto the terrace
    for q, f in enumerate(FAM):
        if rest:
            f.animate(tl, visible=False)
            continue
        u0 = HERO_U - 0.3 + 0.5 * q
        keys = [(13.7 + 0.22 * q, (u0, -3.4 + 0.2 * q)), (16.3 + 0.2 * q, (u0 - 0.9 * q + 0.4, 3.6 + 1.0 * q)), (19.0, (u0 - 0.9 * q + 0.4, 4.0 + 1.0 * q))]
        wk = []
        for (tk, (u, v)) in keys:
            x, y, yo = terrace_xy(u, v)
            wk.append((tk, (x, y, yo + (-12 + 18 * q))))
        pf, af = walker(f, wk, ph_=q * 1.3)
        f.animate(tl, pose=pf, at=af, floor=TP_Z + 0.32 if False else TP_Z, visible=lambda t: 14.42 <= t < XRAY_T[0])
    # kids running across the court and back
    for q, f in enumerate(KIDS):
        if rest:
            f.animate(tl, visible=False)
            continue
        ua, ub = SCHOOL[0] + 2.0 + 2.5 * q, SCHOOL[0] + 11.5 - 1.5 * q
        v = -7.2 + 1.6 * q
        pts = [street_xy(ua, v), street_xy(ub, v - 0.8), street_xy(ua + 1.0, v + 0.6)]
        keys = [(26.3 + 0.1 * q, (pts[0][0], pts[0][1], None)), (27.45 + 0.05 * q, (pts[1][0], pts[1][1], None)), (28.6, (pts[2][0], pts[2][1], None))]
        pf, af = walker(f, keys, ph_=q * 1.7)
        f.animate(tl, pose=pf, at=af, floor=SS_Z + 0.03, visible=lambda t: 26.2 <= t < 29.2)
    # the sky street walkers
    for q, f in enumerate(STREET_P):
        if rest:
            f.animate(tl, visible=False)
            continue
        sg = 1 if q % 2 == 0 else -1
        u0 = -36.0 + q * 10.0
        v = (-9.6, -3.8, -2.4)[q % 3]
        ka, kb = (u0, v), (u0 + sg * 11.0, v)
        xa, ya, tha = street_xy(*ka); xb, yb, thb = street_xy(*kb)
        pf, af = walker(f, [(23.6, (xa, ya, None)), (29.2, (xb, yb, None))], ph_=q * 0.9)
        f.animate(tl, pose=pf, at=af, floor=SS_Z, visible=lambda t: 23.8 <= t < 29.2)


# ------------------------------------------------------------------------------------------- lights (fixed slots)
def lights(mats4, vis):
    t = mats4['_t'][0, 3] if '_t' in mats4 else 0.0
    Ls = []
    cx, cy, z0 = FH_C
    on = 1.0 if REST else (1.0 if 28.9 < t < 34.0 else 0.0)
    Ls.append(rect_light((cx - FH_L / 2 + 1, cy - FH_W / 2 + 1, z0 + FH_HT - 0.3), (0, FH_W - 2, 0), (FH_L - 2, 0, 0), (0.45 * on, 0.45 * on, 0.45 * on)))   # 0 hall fill
    on = 1.0 if REST else (1.0 if 23.8 < t < 29.2 else 0.0)
    x, y, th = street_xy(0.0, -9.0)
    Ls.append(rect_light((x - 50.0, y - 10.0, SS_Z + 14.0), (0, 14.0, 0), (100.0, 0, 0), (1.1 * on, 1.1 * on, 1.08 * on)))   # 1 street fill (down)
    on = 1.0 if REST else (1.0 if 14.3 < t < 19.6 else 0.0)
    x, y, _ = terrace_xy(0.0, -3.5)
    Ls.append(rect_light((x - 3.5, y - 0.8, TP_Z + 3.3), (0, 1.6, 0), (7.0, 0, 0), (3.0 * on, 2.9 * on, 2.7 * on)))       # 2 hero home fill
    on = 1.0 if REST else (1.0 if 21.6 < t < 37.7 else 0.0)
    Ls.append(rect_light((-380.0, -380.0, 300.0), (0, 760.0, 0), (760.0, 0, 0), (0.18 * on, 0.18 * on, 0.18 * on)))          # 3 hollow fill
    return Ls


BLENDER = dict(
    exposure=-0.55,
    persistent=False,
    look='AgX - Medium High Contrast',
    separate=[],
    glass=[],
    translucent={},
    fill_lights=[0, 1, 2, 3],
    wood_scale=(55.0, 1.6),
    bake_px={'floor': 0.0015},
    shutter=0.35,
    geo_bevel=0.004,
    geo_bevel_skip=('kid', 'carpet', 'or', 'ib', 'rim', 'dome', 'cap', 'farm', 'park', 'ground', 'tw', 'proto', 'hp', 'fam', 'sp', 'rail', 'cap_',
                    'station', 'fh', 'ss', 'aw', 'tp_plant', 'tp_fruit', 'ss_plant'),
    transparent_bounces=8,
    mp_cuts=None,                                 # filled in below from the station list
    sun=dict(strength=4.4, color=(1.0, 0.95, 0.88), dir=tuple(SUN_DIR), angle=1.5),
)

BLENDER['mp_cuts'] = list(CUTS)
FRONT_MATS = ('hedge_f', 'accent_f', 'facade_f', 'deck_f', 'planter_f', 'green_f', 'ledge_f', 'ifacade_f', 'glass_dome_f', 'rib_f', 'roof_f')
FPS_R = FPS


def xray_alpha(t):
    if REST:
        return 0.0 if REST_XRAY else 1.0
    a = 1.0 - smooth(c01((t - XRAY_T[0]) / (XRAY_T[1] - XRAY_T[0])))
    return max(a, smooth(c01((t - XRAY_BACK[0]) / (XRAY_BACK[1] - XRAY_BACK[0]))))


def _wrap_alpha(m, fac_fn, nfr, name):
    nt = m.node_tree
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    lk = out.inputs['Surface'].links
    if not lk:
        return
    src = lk[0].from_socket
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(tr.outputs['BSDF'], mx.inputs[1]); nt.links.new(src, mx.inputs[2])
    nt.links.new(mx.outputs['Shader'], out.inputs['Surface'])
    last = None
    for f in range(nfr):
        v = round(float(fac_fn(f / FPS_R)), 4)
        if v != last or f == nfr - 1:
            mx.inputs['Fac'].default_value = v
            mx.inputs['Fac'].keyframe_insert('default_value', frame=f + 1)
        last = v


def _key_emission(m, fn, nfr, strength=1.0, col=(1.0, 0.86, 0.95)):
    """Make material m glow with fn(t) (0..1), keyed per frame where it changes."""
    nt = m.node_tree
    bs = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bs is None:
        return
    for nm in ('Emission Color', 'Emission'):
        if nm in bs.inputs:
            bs.inputs[nm].default_value = (*col, 1.0)
            break
    last = None
    for f in range(nfr):
        v = round(float(fn(f / FPS_R)) * strength, 4)
        if v != last or f == nfr - 1:
            bs.inputs['Emission Strength'].default_value = v
            bs.inputs['Emission Strength'].keyframe_insert('default_value', frame=f + 1)
        last = v


EXP_KEYS = [(35.25, 38.4, 0.45), (29.11, 33.9, 0.15)]                                    # (t0, t1, extra EV) per shot, set from the Blender look test


def ring_points(rng, radii_z, spacing, jitter, th_skip=()):
    """Points around rings: radii_z = [(r, z), ...]; returns back-half and front-half arrays."""
    pb, pf = [], []
    for r, z in radii_z:
        n = int(2 * math.pi * r / spacing)
        a = np.linspace(0, 2 * math.pi, n, endpoint=False) + rng.uniform(0, 2 * math.pi / n)
        a = a + rng.uniform(-jitter, jitter, n) / r
        for aa in a:
            if any(lo < (aa % (2 * math.pi)) < hi for lo, hi in th_skip):
                continue
            p = (r * math.cos(aa), r * math.sin(aa), z)
            (pb if math.sin(aa) > 0 else pf).append(p)
    return np.array(pb), np.array(pf)


def _instancer(bpy, name, pts, proto, sc, vel=None, cid=None, scale=None, yaw=None, t_vis=None, nfr=0):
    """A points object whose Geometry Nodes put a linked copy of proto on every point (optionally moving with vel)."""
    me = bpy.data.meshes.new(name + '_pts')
    me.from_pydata([tuple(p) for p in pts], [], [])
    def attr(nm, data, kind='FLOAT'):
        a = me.attributes.new(nm, kind, 'POINT')
        if kind == 'FLOAT':
            a.data.foreach_set('value', np.asarray(data, np.float32).ravel())
        else:
            a.data.foreach_set('vector', np.asarray(data, np.float32).ravel())
    n = len(pts)
    attr('vel', vel if vel is not None else np.zeros((n, 3)), 'FLOAT_VECTOR')
    attr('cid', cid if cid is not None else np.zeros(n))
    attr('scl', scale if scale is not None else np.ones(n))
    attr('yaw', yaw if yaw is not None else np.zeros(n))
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    ng = bpy.data.node_groups.new(name + '_gn', 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N, Lk = ng.nodes, ng.links
    gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
    na_v = N.new('GeometryNodeInputNamedAttribute'); na_v.data_type = 'FLOAT_VECTOR'; na_v.inputs['Name'].default_value = 'vel'
    na_s = N.new('GeometryNodeInputNamedAttribute'); na_s.data_type = 'FLOAT'; na_s.inputs['Name'].default_value = 'scl'
    na_y = N.new('GeometryNodeInputNamedAttribute'); na_y.data_type = 'FLOAT'; na_y.inputs['Name'].default_value = 'yaw'
    tm = N.new('GeometryNodeInputSceneTime')
    vm = N.new('ShaderNodeVectorMath'); vm.operation = 'SCALE'
    Lk.new(na_v.outputs['Attribute'], vm.inputs[0]); Lk.new(tm.outputs['Seconds'], vm.inputs['Scale'])
    sp = N.new('GeometryNodeSetPosition')
    Lk.new(gi.outputs[0], sp.inputs['Geometry']); Lk.new(vm.outputs['Vector'], sp.inputs['Offset'])
    oi = N.new('GeometryNodeObjectInfo'); oi.inputs['Object'].default_value = proto
    try:
        oi.transform_space = 'ORIGINAL'
    except Exception:
        pass
    iop = N.new('GeometryNodeInstanceOnPoints')
    cxyz = N.new('ShaderNodeCombineXYZ')
    Lk.new(na_y.outputs['Attribute'], cxyz.inputs['Z'])
    Lk.new(sp.outputs['Geometry'], iop.inputs['Points']); Lk.new(oi.outputs['Geometry'], iop.inputs['Instance'])
    Lk.new(na_s.outputs['Attribute'], iop.inputs['Scale']); Lk.new(cxyz.outputs['Vector'], iop.inputs['Rotation'])
    Lk.new(iop.outputs['Instances'], go.inputs[0])
    md = ob.modifiers.new('inst', 'NODES'); md.node_group = ng
    if t_vis is not None:
        for f in range(nfr):
            v = bool(t_vis(f / FPS_R))
            if f == 0 or v != prev:
                ob.hide_render = not v
                ob.keyframe_insert('hide_render', frame=f + 1)
            prev = v
    return ob


def world_hook(bpy, sc, world):
    """Blender only: HDRI sky, the crowd, bushes and park trees by instancing, glass, the x-ray fade, farms, exposure."""
    global FPS_R
    FPS_R = sc.render.fps
    nfr = sc.frame_end
    rng = np.random.default_rng(5)
    if sc.camera is not None:
        sc.camera.data.clip_end = 60000.0
        sc.camera.data.clip_start = 0.05
    if ph is not None:
        path = os.path.join(ph.ASSETS, 'hdri', f'{HDRI}_1k.hdr')
        if not os.path.exists(path):
            url = ph._pick(ph.files(HDRI)['hdri'], '1k')['hdr']['url']
            ph._get(url, path)
        img = bpy.data.images.load(path)
        px = np.array(img.pixels[:], np.float32).reshape(img.size[1], img.size[0], 4)[..., :3].sum(-1)
        iy, ix = np.unravel_index(int(px.argmax()), px.shape)
        u = (ix + 0.5) / img.size[0]
        sun_az_img = 180.0 - (u - 0.5) * 360.0
        rot = math.radians(sun_az_img - (90.0 - SUN_AZ))
        nt = world.node_tree
        bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
        env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = img
        mp = nt.nodes.new('ShaderNodeMapping'); tc = nt.nodes.new('ShaderNodeTexCoord')
        mp.inputs['Rotation'].default_value = (0.0, 0.0, rot)
        nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
        nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
        nt.links.new(env.outputs['Color'], bg.inputs['Color'])
        bg.inputs['Strength'].default_value = float(os.environ.get('MP_HDRI', '1.2'))
    # prototypes: hide them (instancing still uses their geometry)
    protos = {}
    for nm in ('proto_person', 'proto_bush', 'proto_tree'):
        o = bpy.data.objects.get(nm)
        if o is not None:
            o.hide_render = True
            o.matrix_world = __import__('mathutils').Matrix.Identity(4)
            o.animation_data_clear()
            protos[nm] = o
    # the crowd: about 400,000 capsule people on the plain south of the site, walking slowly
    if 'proto_person' in protos:
        pts, vel, cid, scl, yaw = [], [], [], [], []
        def zone(x0, x1, y0, y1, dens):
            n = int((x1 - x0) * (y1 - y0) * dens)
            P_ = np.c_[rng.uniform(x0, x1, n), rng.uniform(y0, y1, n), np.zeros(n)]
            return P_
        C = zone(-900, 900, -2500, -1078, 0.75)
        dx, dy = C[:, 0] / 820.0, (C[:, 1] + 1800.0) / 690.0
        edge = np.clip((1.0 - np.hypot(dx, dy)) / 0.25, 0, 1)                          # soft edge of the crowd
        dh = np.hypot(C[:, 0] - 0.6, C[:, 1] + 1580.0)
        dens = (0.14 + 0.32 * np.exp(-(dh / 330.0) ** 2) + 0.3 * np.exp(-(dh / 120.0) ** 2)) * edge * np.clip((C[:, 1] + 1078.0) / -25.0, 0, 1)
        Pn = C[rng.random(len(C)) < dens / 0.75]
        d_cam = np.hypot(Pn[:, 0] - 0.6, Pn[:, 1] + 1588.0)
        corr = (np.abs(Pn[:, 0] - 0.6) < 1.8) & (Pn[:, 1] > -1598.0) & (Pn[:, 1] < -1578.0)
        Pn = Pn[(d_cam > 6.5) & ~corr]                                    # the kit people fill the first metres
        # clear the first tower's footprint
        Pn = Pn[~((np.abs(Pn[:, 0] - TW0[0]) < 40) & (np.abs(Pn[:, 1] - TW0[1]) < 40))]
        n = len(Pn)
        ang = rng.uniform(-0.6, 0.6, n) + np.where(rng.random(n) < 0.3, math.pi, 0.0)
        sp_ = rng.uniform(0.6, 1.3, n)
        vel = np.c_[np.sin(ang) * sp_, np.cos(ang) * sp_, np.zeros(n)]
        cid = rng.integers(0, len(SHIRTS), n).astype(float)
        scl = rng.uniform(0.92, 1.12, n)
        yaw = -ang
        scl = scl * 1.0
        ob = _instancer(bpy, 'crowd', Pn, protos['proto_person'], sc, vel=vel, cid=cid, scale=scl, yaw=yaw,
                        t_vis=(lambda t: t < CROWD_HIDE or t >= L[8] + 1.0) if not REST else (lambda t: False), nfr=nfr)
        print(f'world_hook: crowd of {n} people', flush=True)
        m = bpy.data.materials.get('crowd')
        if m is not None:                         # shirt colour per person from the instancer's 'cid'
            nt = m.node_tree
            bs = next(n_ for n_ in nt.nodes if n_.type == 'BSDF_PRINCIPLED')
            at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_type = 'INSTANCER'; at.attribute_name = 'cid'
            dv = nt.nodes.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[1].default_value = float(len(SHIRTS))
            cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.interpolation = 'CONSTANT'
            els = cr.color_ramp.elements
            while len(els) < len(SHIRTS):
                els.new(0.5)
            for q, c in enumerate(SHIRTS):
                els[q].position = q / len(SHIRTS)
                els[q].color = (*[(v / 255.0) ** 2.2 for v in c], 1.0)
            nt.links.new(at.outputs['Fac'], dv.inputs[0]); nt.links.new(dv.outputs[0], cr.inputs['Fac'])
            nt.links.new(cr.outputs['Color'], bs.inputs['Base Color'])
    m = bpy.data.materials.get('carpet')
    if m is not None:
        carpet_shader(m)
    for nm in ('ground',):                       # fields: a large-scale tint over the grass
        m = bpy.data.materials.get(nm)
        if m is None:
            continue
        nt = m.node_tree
        bs = next(n_ for n_ in nt.nodes if n_.type == 'BSDF_PRINCIPLED')
        lk_ = bs.inputs['Base Color'].links
        src = lk_[0].from_socket if lk_ else None
        geo = nt.nodes.new('ShaderNodeNewGeometry')
        nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.0016; nz.inputs['Detail'].default_value = 3.0
        nt.links.new(geo.outputs['Position'], nz.inputs['Vector'])
        cr = nt.nodes.new('ShaderNodeValToRGB')
        cr.color_ramp.elements[0].position = 0.3; cr.color_ramp.elements[0].color = (0.92, 0.95, 0.88, 1)
        cr.color_ramp.elements[1].position = 0.7; cr.color_ramp.elements[1].color = (1.04, 1.03, 0.97, 1)
        nt.links.new(nz.outputs['Fac'], cr.inputs['Fac'])
        mu = nt.nodes.new('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs['Factor'].default_value = 1.0
        if src is not None:
            nt.links.new(src, mu.inputs['A'])
        else:
            mu.inputs['A'].default_value = bs.inputs['Base Color'].default_value
        nt.links.new(cr.outputs['Color'], mu.inputs['B'])
        nt.links.new(mu.outputs['Result'], bs.inputs['Base Color'])
    # bushes on every terrace planter ring and sky-street planter; trees in the park and on the roof ring
    if 'proto_bush' in protos:
        rz = [(Ro(k) - 1.6, (k + 1) * HS + 1.1) for k in range(NS - 1)] + [(Ri(j) + 0.6, (j + 1) * HB + 1.1) for j in range(NB - 1)]
        skip = [tuple(v % (2 * math.pi) for v in gap(TP_TH, TP_HALF + 4, Ro(TP_K))), tuple(v % (2 * math.pi) for v in gap(SS_TH, SS_HALF + 4, Ri(SS_J)))]
        pb, pf = ring_points(rng, rz, 4.2, 1.5, th_skip=skip)
        rzt = [(Ro(k + 1) + WALK + 7.0 + 4.0 * (k % 2), (k + 1) * HS + 0.06) for k in range(NS - 1)]
        tb, tf = ring_points(rng, rzt, 13.0, 4.0, th_skip=skip)
        for nm, pts, half, pr, sc0 in (('bush_b', pb, '_b', 'proto_bush', (0.75, 1.25)), ('bush_f', pf, '_f', 'proto_bush', (0.75, 1.25)),
                                       ('ltree_b', tb, '_b', 'proto_tree', (0.42, 0.62)), ('ltree_f', tf, '_f', 'proto_tree', (0.42, 0.62))):
            ob = _instancer(bpy, nm, pts, protos[pr], sc, scale=rng.uniform(*sc0, len(pts)), yaw=rng.uniform(0, 6.3, len(pts)))
            for k in range(NS):                   # appear with the rings: simplest is to show after the last ring lands
                pass
            vis = (lambda t: t >= RING_T[1] - 0.05) if half == '_b' else (lambda t: t >= RING_T[1] - 0.05 and xray_alpha(t) > 0.5)
            if not REST:
                prev = None
                for f in range(nfr):
                    v = bool(vis(f / FPS_R))
                    if f == 0 or v != prev:
                        ob.hide_render = not v
                        ob.keyframe_insert('hide_render', frame=f + 1)
                    prev = v
            elif REST_XRAY and half == '_f':
                ob.hide_render = True
    if 'proto_person' in protos:
        rz = [(Ro(k + 1) + 2.4, (k + 1) * HS) for k in range(NS - 1)] + [(Ri(j) + 4.5, (j + 1) * HB) for j in range(NB - 1)]
        skip = [tuple(v % (2 * math.pi) for v in gap(TP_TH, TP_HALF + 4, Ro(TP_K))), tuple(v % (2 * math.pi) for v in gap(SS_TH, SS_HALF + 4, Ri(SS_J)))]
        pb, pf = ring_points(rng, rz, 6.0, 2.5, th_skip=skip)
        prz = [(rq + d, PARK_Z + 0.04) for rq in (150.0, 300.0) for d in (-1.0, 1.0)]
        qb, qf = ring_points(rng, prz, 5.0, 1.5)
        for nm, pts, half in (('folk_b', np.concatenate([pb, qb]), '_b'), ('folk_f', np.concatenate([pf, qf]), '_f')):
            n_ = len(pts)
            ob = _instancer(bpy, nm, pts, protos['proto_person'], sc, cid=rng.integers(0, len(SHIRTS), n_).astype(float),
                            scale=rng.uniform(0.95, 1.1, n_), yaw=rng.uniform(0, 6.3, n_))
            vis = (lambda t: t >= RING_T[1]) if half == '_b' else (lambda t: t >= RING_T[1] and xray_alpha(t) > 0.5)
            if not REST:
                prev = None
                for f in range(nfr):
                    v = bool(vis(f / FPS_R))
                    if f == 0 or v != prev:
                        ob.hide_render = not v; ob.keyframe_insert('hide_render', frame=f + 1)
                    prev = v
            elif REST_XRAY and half == '_f':
                ob.hide_render = True
        print(f'world_hook: {len(pb) + len(pf) + len(qb) + len(qf)} people on the terraces, streets and paths', flush=True)
    if 'proto_tree' in protos:
        cl = []
        rv = np.array(RIVER, float)
        rvx = np.interp(np.linspace(0, 1, 600), np.linspace(0, 1, len(rv)), rv[:, 0]); rvy = np.interp(np.linspace(0, 1, 600), np.linspace(0, 1, len(rv)), rv[:, 1])
        for q in range(60):                       # tree clusters on the plain, away from the site, crowd, river and roads
            while True:
                d = rng.uniform(1250, 4500); a = rng.uniform(0, 2 * math.pi)
                cx_, cy_ = d * math.cos(a), d * math.sin(a)
                far_rd = all(abs((math.degrees(a) - a_ + 180) % 360 - 180) > 6 for a_ in (-32.0, 152.0))
                if (math.hypot((cx_ - 0.6) / 1150.0, (cy_ + 1800.0) / 1000.0) > 1.0 and np.min(np.hypot(rvx - cx_, rvy - cy_)) > 220 and far_rd):
                    break
            m_ = int(rng.uniform(30, 80))
            rr_ = np.sqrt(rng.uniform(0, 1, m_)) * rng.uniform(50, 130)
            aa_ = rng.uniform(0, 2 * math.pi, m_)
            cl.append(np.c_[cx_ + rr_ * np.cos(aa_), cy_ + rr_ * np.sin(aa_), np.zeros(m_)])
        cl = np.concatenate(cl)
        if len(cl):
            _instancer(bpy, 'forest', cl, protos['proto_tree'], sc, scale=rng.uniform(2.0, 3.2, len(cl)), yaw=rng.uniform(0, 6.3, len(cl)))
        print(f'world_hook: {len(cl)} trees on the plain', flush=True)
        n = 900
        rr = np.sqrt(rng.uniform(0.0, 1.0, n)) * (RI0 - 14)
        aa = rng.uniform(0, 2 * math.pi, n)
        P_ = np.c_[rr * np.cos(aa), rr * np.sin(aa), np.full(n, PARK_Z)]
        lx, ly, ax, ay = LAKE
        inl = ((P_[:, 0] - lx) / (ax * 1.22)) ** 2 + ((P_[:, 1] - ly) / (ay * 1.22)) ** 2 < 1.0
        onp = np.zeros(n, bool)
        for rq in (150.0, 300.0, 380.0):
            onp |= np.abs(np.hypot(P_[:, 0], P_[:, 1]) - rq) < 6.0
        for th in TR_THS:
            sx, sy = rail_r(0.5) * math.cos(th), rail_r(0.5) * math.sin(th)
            onp |= np.hypot(P_[:, 0] - sx, P_[:, 1] - sy) < 55.0
        P_ = P_[~inl & ~onp]
        ob = _instancer(bpy, 'park_trees', P_, protos['proto_tree'], sc, scale=rng.uniform(0.8, 1.4, len(P_)), yaw=rng.uniform(0, 6.3, len(P_)))
        if not REST:
            prev = None
            for f in range(nfr):
                v = (f / FPS_R) >= ring_t(0)
                if f == 0 or v != prev:
                    ob.hide_render = not v; ob.keyframe_insert('hide_render', frame=f + 1)
                prev = v
        rz = [((RIM_I + RIM_O) / 2 + d, HTOP + 1.2) for d in (-18.0, 0.0, 18.0)]
        pb, pf = ring_points(rng, rz, 16.0, 5.0)
        for nm, pts, half in (('rimtrees_b', pb, '_b'), ('rimtrees_f', pf, '_f')):
            ob = _instancer(bpy, nm, pts, protos['proto_tree'], sc, scale=rng.uniform(0.7, 1.1, len(pts)), yaw=rng.uniform(0, 6.3, len(pts)))
            vis = (lambda t: t >= RING_T[1]) if half == '_b' else (lambda t: t >= RING_T[1] and xray_alpha(t) > 0.5)
            if not REST:
                prev = None
                for f in range(nfr):
                    v = bool(vis(f / FPS_R))
                    if f == 0 or v != prev:
                        ob.hide_render = not v; ob.keyframe_insert('hide_render', frame=f + 1)
                    prev = v
            elif REST_XRAY and half == '_f':
                ob.hide_render = True
    # glass: a thin Fresnel mix of transparent and glossy (the dome and the panes)
    for gname in ('glass', 'glass_dome', 'glass_dome_f'):
        glm = bpy.data.materials.get(gname)
        if glm is None:
            continue
        gn, gl = glm.node_tree.nodes, glm.node_tree.links
        gn.clear()
        o = gn.new('ShaderNodeOutputMaterial'); tr = gn.new('ShaderNodeBsdfTransparent')
        if gname != 'glass':
            tr.inputs['Color'].default_value = (0.93, 0.97, 1.0, 1.0)
        gs = gn.new('ShaderNodeBsdfGlossy'); gs.inputs['Roughness'].default_value = 0.03
        fr = gn.new('ShaderNodeFresnel'); fr.inputs['IOR'].default_value = 1.5
        mx = gn.new('ShaderNodeMixShader')
        gl.new(fr.outputs['Fac'], mx.inputs['Fac']); gl.new(tr.outputs['BSDF'], mx.inputs[1]); gl.new(gs.outputs['BSDF'], mx.inputs[2])
        if gname != 'glass':
            lp = gn.new('ShaderNodeLightPath'); m2 = gn.new('ShaderNodeMixShader')
            gl.new(lp.outputs['Is Camera Ray'], m2.inputs['Fac']); gl.new(tr.outputs['BSDF'], m2.inputs[1]); gl.new(mx.outputs['Shader'], m2.inputs[2])
            gl.new(m2.outputs['Shader'], o.inputs['Surface'])
        else:
            gl.new(mx.outputs['Shader'], o.inputs['Surface'])
    # facades: floors, glazing and piers from the world position (the terraces read as rows of homes at any distance)
    for fname in ('facade', 'facade_f', 'ifacade', 'ifacade_f'):
        m = bpy.data.materials.get(fname)
        if m is not None:
            facade_shader(m)
    # the x-ray: the front half fades out, then back in
    if not REST or REST_XRAY:
        for nm in FRONT_MATS:
            m = bpy.data.materials.get(nm)
            if m is not None:
                _wrap_alpha(m, xray_alpha, nfr, nm)
    # farms: the cut-face halls and the hall's LED rows light up in turn
    for j in range(10):
        m = bpy.data.materials.get(f'farmglow{j}')
        if m is not None:
            _key_emission(m, (lambda t, j=j: 1.0 if REST else smooth(c01((t - FARM_T[j]) / 0.18))), nfr, 1.6, col=(0.96, 0.92, 1.0))
    for r in range(FH_ROWS):
        m = bpy.data.materials.get(f'led{r}')
        if m is not None:
            _key_emission(m, (lambda t, r=r: 1.0 if REST else smooth(c01((t - ROW_T[r]) / 0.12))), nfr, 1.8, col=(0.97, 0.95, 1.0))
    base_ev = BLENDER['exposure']
    if not REST:
        for f in range(nfr):
            t = f / FPS_R
            ev_ = 0.0
            for (a0, a1, v) in EXP_KEYS:
                ev_ += v * c01((t - a0 + 0.12) / 0.12) * c01((a1 + 0.12 - t) / 0.12)
            sc.view_settings.exposure = base_ev + ev_
            sc.keyframe_insert(data_path='view_settings.exposure', frame=f + 1)


def carpet_shader(m):
    """Far crowd: cells of shirt colours with dark heads, soft at the crowd's edge, clear near the hook camera."""
    nt = m.node_tree
    N, Lk = nt.nodes, nt.links
    out = next(n for n in N if n.type == 'OUTPUT_MATERIAL')
    bs = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    geo = N.new('ShaderNodeNewGeometry')
    vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 1.6
    Lk.new(geo.outputs['Position'], vo.inputs['Vector'])
    sep_c = N.new('ShaderNodeSeparateColor'); Lk.new(vo.outputs['Color'], sep_c.inputs[0])
    cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.interpolation = 'CONSTANT'
    els = cr.color_ramp.elements
    while len(els) < len(SHIRTS):
        els.new(0.5)
    for q, c in enumerate(SHIRTS):
        els[q].position = q / len(SHIRTS); els[q].color = (*[(v / 255.0) ** 2.2 for v in c], 1.0)
    Lk.new(sep_c.outputs[0], cr.inputs['Fac'])
    hd = N.new('ShaderNodeMath'); hd.operation = 'LESS_THAN'; hd.inputs[1].default_value = 0.16
    Lk.new(vo.outputs['Distance'], hd.inputs[0])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    Lk.new(hd.outputs[0], mx.inputs['Factor']); Lk.new(cr.outputs['Color'], mx.inputs['A'])
    mx.inputs['B'].default_value = (0.05, 0.035, 0.03, 1.0)
    dk = N.new('ShaderNodeMix'); dk.data_type = 'RGBA'; dk.inputs['Factor'].default_value = 0.12
    Lk.new(mx.outputs['Result'], dk.inputs['A']); dk.inputs['B'].default_value = (0.08, 0.07, 0.07, 1.0)
    Lk.new(dk.outputs['Result'], bs.inputs['Base Color'])
    # alpha: inside the ellipse with a soft edge, and only beyond about 70 m from the hook camera
    sep = N.new('ShaderNodeSeparateXYZ'); Lk.new(geo.outputs['Position'], sep.inputs[0])
    def mathn(op, a, b=None, v=None):
        n_ = N.new('ShaderNodeMath'); n_.operation = op
        if isinstance(a, float): n_.inputs[0].default_value = a
        else: Lk.new(a, n_.inputs[0])
        if b is not None:
            if isinstance(b, float): n_.inputs[1].default_value = b
            else: Lk.new(b, n_.inputs[1])
        return n_.outputs[0]
    ex = mathn('DIVIDE', mathn('SUBTRACT', sep.outputs['X'], 0.6), 820.0)
    ey = mathn('DIVIDE', mathn('ADD', sep.outputs['Y'], 1800.0), 690.0)
    rr = mathn('SQRT', mathn('ADD', mathn('MULTIPLY', ex, ex), mathn('MULTIPLY', ey, ey)))
    edge = mathn('MINIMUM', mathn('MAXIMUM', mathn('DIVIDE', mathn('SUBTRACT', 1.0, rr), 0.22), 0.0), 1.0)
    cd = N.new('ShaderNodeCameraData')
    near = mathn('MINIMUM', mathn('MAXIMUM', mathn('DIVIDE', mathn('SUBTRACT', cd.outputs['View Distance'], 110.0), 140.0), 0.0), 1.0)
    north = mathn('MINIMUM', mathn('MAXIMUM', mathn('DIVIDE', mathn('ADD', sep.outputs['Y'], 1080.0), -40.0), 0.0), 1.0)
    al = mathn('MULTIPLY', mathn('MULTIPLY', edge, near), north)
    tr = N.new('ShaderNodeBsdfTransparent'); ms = N.new('ShaderNodeMixShader')
    Lk.new(al, ms.inputs['Fac']); Lk.new(tr.outputs['BSDF'], ms.inputs[1]); Lk.new(bs.outputs['BSDF'], ms.inputs[2])
    Lk.new(ms.outputs['Shader'], out.inputs['Surface'])


def facade_shader(m):
    """Rows of homes: a white slab edge every 3.5 m, pale glazing between white piers every 8 m, mullions,
    and a soft per-home variation (some curtains or blinds pale blue, sage or sand)."""
    nt = m.node_tree
    N, Lk = nt.nodes, nt.links
    bs = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    geo = N.new('ShaderNodeNewGeometry')
    sep = N.new('ShaderNodeSeparateXYZ'); Lk.new(geo.outputs['Position'], sep.inputs[0])
    # arc length along the ring: atan2(y, x) * r
    at2 = N.new('ShaderNodeMath'); at2.operation = 'ARCTAN2'
    Lk.new(sep.outputs['Y'], at2.inputs[0]); Lk.new(sep.outputs['X'], at2.inputs[1])
    ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'
    cx = N.new('ShaderNodeCombineXYZ'); Lk.new(sep.outputs['X'], cx.inputs['X']); Lk.new(sep.outputs['Y'], cx.inputs['Y'])
    Lk.new(cx.outputs['Vector'], ln.inputs[0])
    arc = N.new('ShaderNodeMath'); arc.operation = 'MULTIPLY'
    Lk.new(at2.outputs[0], arc.inputs[0]); Lk.new(ln.outputs['Value'], arc.inputs[1])

    def fract_of(src, period):
        d = N.new('ShaderNodeMath'); d.operation = 'DIVIDE'; d.inputs[1].default_value = period
        Lk.new(src, d.inputs[0])
        fr = N.new('ShaderNodeMath'); fr.operation = 'FRACT'; Lk.new(d.outputs[0], fr.inputs[0])
        fl = N.new('ShaderNodeMath'); fl.operation = 'FLOOR'; Lk.new(d.outputs[0], fl.inputs[0])
        return fr.outputs[0], fl.outputs[0]

    fz, iz = fract_of(sep.outputs['Z'], 3.5)
    fa, ia = fract_of(arc.outputs[0], 8.0)
    fm, _ = fract_of(arc.outputs[0], 8.0 / 3.0)

    def band(src, lo, hi):
        a = N.new('ShaderNodeMath'); a.operation = 'GREATER_THAN'; a.inputs[1].default_value = lo; Lk.new(src, a.inputs[0])
        b = N.new('ShaderNodeMath'); b.operation = 'LESS_THAN'; b.inputs[1].default_value = hi; Lk.new(src, b.inputs[0])
        c = N.new('ShaderNodeMath'); c.operation = 'MULTIPLY'; Lk.new(a.outputs[0], c.inputs[0]); Lk.new(b.outputs[0], c.inputs[1])
        return c.outputs[0]

    glz_z = band(fz, 0.13, 0.86)                 # glazing height within the floor
    glz_a = band(fa, 0.04, 0.96)                 # between piers
    mul = band(fm, 0.02, 0.98)
    g1 = N.new('ShaderNodeMath'); g1.operation = 'MULTIPLY'; Lk.new(glz_z, g1.inputs[0]); Lk.new(glz_a, g1.inputs[1])
    g2 = N.new('ShaderNodeMath'); g2.operation = 'MULTIPLY'; Lk.new(g1.outputs[0], g2.inputs[0]); Lk.new(mul, g2.inputs[1])
    # per-home random tint behind the glass
    cmb = N.new('ShaderNodeCombineXYZ'); Lk.new(ia, cmb.inputs['X']); Lk.new(iz, cmb.inputs['Y'])
    wn = N.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '3D'; Lk.new(cmb.outputs['Vector'], wn.inputs['Vector'])
    cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.interpolation = 'CONSTANT'
    els = cr.color_ramp.elements
    cols = [(0.40, 0.52, 0.64), (0.46, 0.57, 0.68), (0.42, 0.54, 0.66), (0.50, 0.60, 0.70), (0.44, 0.56, 0.70), (0.52, 0.62, 0.72)]
    while len(els) < len(cols):
        els.new(0.5)
    for q, c in enumerate(cols):
        els[q].position = q / len(cols); els[q].color = (*c, 1.0)
    Lk.new(wn.outputs['Value'], cr.inputs['Fac'])
    mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    Lk.new(g2.outputs[0], mix.inputs['Factor'])
    mix.inputs['A'].default_value = (0.90, 0.905, 0.91, 1.0)
    Lk.new(cr.outputs['Color'], mix.inputs['B'])
    Lk.new(mix.outputs['Result'], bs.inputs['Base Color'])
    rmix = N.new('ShaderNodeMath'); rmix.operation = 'MULTIPLY_ADD'
    Lk.new(g2.outputs[0], rmix.inputs[0]); rmix.inputs[1].default_value = -0.49; rmix.inputs[2].default_value = 0.55
    Lk.new(rmix.outputs[0], bs.inputs['Roughness'])
    for nm in ('Specular IOR Level', 'Specular'):
        if nm in bs.inputs:
            sm = N.new('ShaderNodeMath'); sm.operation = 'MULTIPLY_ADD'
            Lk.new(g2.outputs[0], sm.inputs[0]); sm.inputs[1].default_value = 0.8; sm.inputs[2].default_value = 0.4
            Lk.new(sm.outputs[0], bs.inputs[nm])
            break


def music_cfg():
    M = dict(drop_at=0, chords=[[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62]],
             roots=[45, 41, 43, 40], pluck_bars='all', riser=False, mute=[[L[8] - 0.25, L[8]]])
    return dict(bpm=BPM, MUSIC=M)


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(out, exist_ok=True)
    build()
    rk.write_scene(os.path.join(out, 'scene.bin'))
    timeline().export(DUR, camera, lights, out, subframes=int(os.environ.get('ROOM_SUB', '1')))
    json.dump(music_cfg(), open(os.path.join(out, 'music.json'), 'w'))
