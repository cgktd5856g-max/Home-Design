"""The Sad Attic Nook Becomes a Dream Bedroom (N7): a young man sits hunched on a mattress on the floor of a bare
sloped attic; the attic builds into a bedroom around him. 40 s, realism kit, no on-screen text.

Frame 1: bare white attic, a floor mattress under the west slope, the man hunched on it, a laundry basket, a bare bulb.
By 0.22 s the oak bed base slams down by the lens. He springs up, the mattress and basket whip away, the oak floor lands.
Then the knee walls fill (five units west, drawers fill), the east cubbies and drawers, the bed under the skylight, the
dormer desk with stepped shelves and a venetian blind, and the wow: two slope-topped pull-out wardrobes slide out of
the west eaves (he pulls them). Then the step drawer by the stair hatch, he walks, sits at the desk, the rafter LEDs come
on, he flops back on the bed. A drifting wide down the attic.

    ROOM_REST=1 python3 ../../pipeline/run.py project.py <workdir> probe 0.5,1.5,...   # finished room, station start poses
    ROOM_REST=1 ROOM_END=1 ...                                                         # station end poses
Units: metres. x = east, y = north, z = up. See geo.py and PLAN.md.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'pipeline'))
sys.path.insert(0, HERE)
import roomkit as rk
from roomkit import srgb, add, box, T, S, R, about, rect_light, sphere_light, spot_rect
from animkit import Timeline, c01, eoc, eob, smooth
from camkit import lerp_cam
import figure as fg
import kitprops as kp
try:
    import polyhaven as ph
except Exception:
    ph = None
import geo as G
from geo import W, D, KW, RZ, RX, K, zin

REST = os.environ.get('ROOM_REST') == '1'
REST_END = os.environ.get('ROOM_END') == '1'
REST_CAM = os.environ.get('ROOM_CAM')
KIT = os.environ.get('NOKIT') != '1'

FPS = 25
DUR = 30.0 if REST else 40.0
BPM = 122.0
CAPTIONS = []                                    # no on-screen text
I4 = np.eye(4)
SUN_SKY = np.array([-0.55, 0.10, -0.83]); SUN_SKY /= np.linalg.norm(SUN_SKY)     # through the skylight onto the bed
SUN_WIN = np.array([0.18, -0.70, -0.69]); SUN_WIN /= np.linalg.norm(SUN_WIN)     # through the dormer window


def kit_looks():
    if ph is None or not KIT:
        return
    ph.texture('floor', 'laminate_floor_02', rot=90, tint=srgb(226, 204, 172), tint_amount=0.75, rough=0.9)
    oak = srgb(220, 192, 156)
    for i, ax in enumerate('xyz'):
        ph.texture(f'oak_{ax}', 'oak_veneer_01', tile=0.45, tint=oak, tint_amount=0.92, grain=i, rough=0.85, normal=0.4)
    for m in ('wall', 'slope'):
        ph.texture(m, 'white_plaster_02', tile=1.6, tint=rk.MATS[rk.MATIDX[m]][1:4], detail=0.18, normal=0.3)
    ph.texture('marble', 'marble_01', tile=0.8, tint=srgb(242, 242, 240), tint_amount=0.6, rough=0.6, detail=0.6)
    for m, tex, tile in (('mattress', 'cotton_jersey', 0.15), ('oldmat', 'cotton_jersey', 0.15), ('pil_white', 'rough_linen', 0.2),
                         ('pil_blue', 'rough_linen', 0.2), ('pil_sand', 'rough_linen', 0.2), ('blue_fab', 'rough_linen', 0.22),
                         ('throw', 'knitted_fleece', 0.15)):
        ph.texture(m, tex, tile=tile, tint=rk.MATS[rk.MATIDX[m]][1:4], detail=0.5, normal=0.8)
        ph.shade(m, sheen=0.35)
    for m in ('duvet', 'rug'):
        ph.shade(m, sheen=0.3)
    ph.texture('leather', 'brown_leather', tile=0.3, tint=rk.MATS[rk.MATIDX['leather']][1:4], detail=0.6)
    for nm in G.COL:
        ph.texture('c_' + nm, 'denim_fabric' if nm in ('navy', 'blue', 'dblue') else 'cotton_jersey', tile=0.12,
                   tint=rk.MATS[rk.MATIDX['c_' + nm]][1:4], detail=0.5, normal=0.6)


# ------------------------------------------------------------------------------------------- build
MAN = None
LOOK = dict(skin=(226, 186, 160), top=(206, 112, 96), bottom=(70, 86, 118), shoes=(244, 244, 242), sole=(250, 250, 250),
            hair=(58, 40, 30), hair_style='short', sleeves='long', print=None, fabric=True)


def build():
    global MAN
    G.materials()
    rng = np.random.default_rng(7)
    G.build_shell()
    G.build_west_units(rng)
    G.drawer_contents(rng)
    G.build_wardrobe(rng)
    G.build_east(rng)
    G.build_bed(rng)
    G.build_desk(rng)
    G.build_bench(rng)
    G.build_frame1(rng)
    G.build_rug_pendant()
    G.build_blinds()
    G.build_skyblind()
    G.build_leds()
    add('_t', (np.array([[[0, 0, -5.0], [0.001, 0, -5.0], [0, 0.001, -5.0]]]), np.array([[[0, 0, 1.0]] * 3])), 'wall')
    MAN = fg.Person('m', 'man', look=LOOK).build('stand', at=M0)
    if ph is not None and KIT:
        kit_looks()
        ph.model('dplant', 'potted_plant_04', at=(2.20, 4.62, G.DESK_Z), height=0.34, yaw=200, proxy_mat='leaf2')
        ph.model('dlamp', 'desk_lamp_arm_01', at=(1.22, 4.60, G.DESK_Z), height=0.42, yaw=150, proxy_mat='c_white')
        ph.model('obask', 'wicker_basket_01', at=(1.30, 2.85, 0.0), size=0.46, yaw=20, proxy_mat='c_sand')
        ph.model('hvase', 'ceramic_vase_01', at=(2.36, 3.51, G.HB[4]), height=0.20, yaw=10, proxy_mat='ceramic')
        ph.model('ecbask', 'wicker_basket_02', at=(W + 0.11, (G.EC_Y[1][0] + G.EC_Y[1][1]) / 2, G.EC_Z[0]), size=0.30, yaw=90, proxy_mat='c_sand')
        ph.model('apple', 'food_apple_01', at=(1.92, 4.50, G.DESK_Z), height=0.075, proxy_mat='c_red')
        ph.credits(HERE)
    else:
        G.plant('dplant', 2.20, 4.62, G.DESK_Z, 0.06, 0.10, rng, n=10)
        add('dlamp', box(1.18, 4.56, G.DESK_Z, 1.26, 4.64, G.DESK_Z + 0.42), 'c_white')
        add('obask', box(1.10, 2.65, 0.0, 1.50, 3.05, 0.30), 'c_sand')
        add('hvase', box(2.30, 3.45, G.HB[4], 2.42, 3.57, G.HB[4] + 0.2), 'ceramic')
        add('ecbask', box(W + 0.02, G.EC_Y[1][0] + 0.04, G.EC_Z[0], W + 0.2, G.EC_Y[1][1] - 0.04, G.EC_Z[0] + 0.2), 'c_sand')
        add('apple', box(1.88, 4.46, G.DESK_Z, 1.96, 4.54, G.DESK_Z + 0.075), 'c_red')


# ------------------------------------------------------------------------------------------- camera
def P(x, y, z, yaw, pitch, vf=84.0):
    return dict(pos=(x, y, z), yaw=yaw, pitch=pitch, vf=vf)


def look(x, y, z, tx, ty, tz, vf=84.0):
    dx, dy, dz = tx - x, ty - y, tz - z
    return P(x, y, z, math.degrees(math.atan2(dx, dy)), math.degrees(math.atan2(dz, math.hypot(dx, dy))), vf)


# (t0, t1, (start, end), cut_in)
ST = [
    (0.00, 1.70, (look(2.45, 1.05, 1.15, 0.90, 2.45, 0.50, 80), look(2.60, 0.95, 1.32, 0.95, 2.45, 0.70, 78)), False),   # 0 hook
    (1.90, 4.30, (look(1.85, 1.25, 1.45, 0.10, 0.70, 0.55, 78), look(1.75, 1.75, 1.40, 0.10, 2.30, 0.55, 74)), False),   # 1 west units
    (4.50, 6.90, (look(1.05, 0.95, 1.75, -0.10, 1.45, 0.40, 70), look(0.95, 1.90, 1.60, -0.10, 1.55, 0.35, 66)), False),  # 2 drawers A, B
    (7.10, 7.95, (look(1.95, 2.75, 1.05, 3.40, 2.55, 0.80, 72), look(2.00, 2.25, 1.05, 3.40, 2.25, 0.80, 68)), False),   # 3a east cubbies
    (8.10, 8.85, (look(1.75, 2.05, 1.55, 3.10, 0.55, 0.45, 80), look(1.85, 1.80, 1.50, 3.10, 0.50, 0.45, 76)), False),   # 3b east drawers, bench
    (9.00, 11.40, (look(0.95, 0.85, 1.55, 2.80, 2.20, 0.55, 80), look(1.25, 1.25, 1.45, 2.80, 3.10, 0.55, 74)), False),  # 4 bed
    (11.60, 12.70, (look(1.25, 1.55, 0.85, 2.80, 2.40, 0.85, 80), look(1.35, 1.80, 1.00, 2.70, 2.40, 1.25, 80)), False), # 5a skylight, rug
    (12.90, 14.25, (look(1.05, 1.55, 1.35, 2.25, 2.40, 0.15, 78), look(1.15, 1.85, 1.30, 2.25, 2.45, 0.15, 74)), False), # 5b bed drawers
    (14.45, 17.10, (look(2.05, 2.00, 1.45, 1.70, 4.40, 0.95, 82), look(1.95, 2.50, 1.42, 1.70, 4.40, 0.95, 78)), False), # 6 dormer desk
    (17.30, 19.40, (look(2.10, 3.35, 1.70, 1.40, 4.55, 0.85, 72), look(1.75, 3.50, 1.60, 2.00, 4.55, 0.85, 68)), False), # 7 blind, laptop
    (19.60, 21.60, (look(1.60, 0.60, 1.55, 0.40, 3.00, 1.00, 80), look(1.65, 0.95, 1.52, 0.40, 3.00, 1.00, 76)), False), # 8 wardrobe arrives
    (21.75, 25.30, (look(1.15, 1.00, 1.55, 1.30, 2.75, 1.10, 84), look(1.30, 1.20, 1.50, 1.45, 2.80, 1.05, 80)), False), # 9 wow (side-on)
    (25.45, 27.25, (look(1.00, 1.90, 1.50, 1.15, 3.30, 1.00, 78), look(1.15, 2.05, 1.45, 1.20, 3.30, 0.95, 72)), False), # 10 pull-out 2 (side-on)
    (27.40, 28.70, (look(2.55, 1.55, 1.05, 2.75, 0.55, 0.25, 76), look(2.62, 1.45, 1.00, 2.80, 0.55, 0.25, 72)), True),  # 11 step drawer
    (28.90, 31.90, (look(2.70, 1.00, 1.55, 1.60, 3.80, 0.90, 80), look(2.60, 1.40, 1.50, 1.60, 3.90, 0.90, 76)), False), # 12 he walks, sits
    (32.10, 33.80, (look(1.75, 1.20, 1.45, 1.65, 3.90, 1.55, 84), look(1.75, 1.60, 1.55, 1.65, 3.90, 1.75, 80)), False), # 13 LEDs on
    (34.00, 36.00, (look(0.85, 0.55, 1.65, 2.55, 2.40, 0.75, 84), look(1.00, 0.85, 1.55, 2.55, 2.50, 0.70, 80)), False), # 14 flop on the bed
    (36.20, DUR, (look(1.80, 0.25, 1.95, 2.05, 3.70, 0.90, 88), look(1.70, 0.75, 1.80, 2.05, 3.70, 0.90, 82)), False),   # 15 final wide
]


def _pose(a, b, s):
    c = lerp_cam(a, b, s, lift=0.0)
    c['vfov'] = a['vf'] + (b['vf'] - a['vf']) * s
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
            else:
                s = 0.55 * u + 0.45 * (1 - (1 - u) ** 3)
            return _pose(a, b, s)
        n0, _, (na, nb), cut = ST[i + 1]
        if t < n0:
            if cut:
                return _pose(a, b, 1.0 + (t - t1) / (t1 - t0))
            u = smooth((t - t1) / (n0 - t1))
            A, Bc = _pose(a, b, 1.0), _pose(na, nb, 0.0)
            c = lerp_cam(A, Bc, u, lift=2.0)
            c['vfov'] = A['vfov'] + (Bc['vfov'] - A['vfov']) * u
            return c
    return _pose(*ST[-1][2], 1.0)


# ------------------------------------------------------------------------------------------- lights (fixed slots)
LSKY = (11.5, 12.4, 13.8)
LSUN = (240000.0, 205000.0, 150000.0)
LFILL = (1.9, 1.88, 1.84)
LBOX = (7.5, 7.3, 7.0)
LLAMP = (70.0, 60.0, 44.0)


def kk(L, f):
    return tuple(v * f for v in L)


def ramp(t, on, off=1e9, r=0.08):
    return c01((t - on) / r) * (1 - c01((t - off) / r))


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


def light_state(t):
    """Scalar levels for the timed lights (1 in the rest probes)."""
    if REST:
        return dict(sky=1.0, win=1.0, led=0.0, bulb=0.0, pend=0.0, sc=0.0, wo=1.0, bd=1.0, dr=1.0, sd=1.0)
    return dict(sky=SKYB_STATE(t), win=1.0, led=ramp(t, LED_T, 1e9, 0.12), bulb=1.0 if t < BULB_OFF else 0.0,
                pend=ramp(t, LED_T + 0.25, 1e9, 0.1), sc=ramp(t, SC_T, 1e9, 0.08),
                wo=max(ramp(t, WOW_T[0] - 0.3, WOW_CLOSE[1] + 0.3, 0.4), ramp(t, FINAL_OPEN[0], 1e9, 0.5)), bd=ramp(t, BD_T[0], BD_T[3], 0.3),
                dr=max(ramp(t, DRA_T[0], DRA_T[3] + 0.1, 0.3), ramp(t, DRB_T[0], DRB_T[3] + 0.1, 0.3)), sd=ramp(t, SDR_T[0] - 0.3, SDR_T[3] + 0.2, 0.3))


def lights(mats4, vis):
    t = mats4['_t'][0, 3] if '_t' in mats4 else (0.0 if not REST else -1.0)
    L = light_state(t)
    sx0, sx1, sy0, sy1 = G.SKY
    nrm = np.array([-K, 0.0, -1.0]) / math.hypot(K, 1.0)                               # into the room through the skylight
    sc = np.array([(sx0 + sx1) / 2, (sy0 + sy1) / 2, zin((sx0 + sx1) / 2) + 0.17])
    Ls = []
    Ls.append(facing(tuple(sc), tuple(nrm), (sx1 - sx0) * 1.25, sy1 - sy0 - 0.03, kk(LSKY, 0.25 + 0.75 * L['sky']), always=1))   # 0 skylight sky
    Ls.append(spot_rect(tuple(sc - SUN_SKY * 3.0), tuple(SUN_SKY), 0.07, kk(LSUN, L['sky']), 0.0))                              # 1 skylight sun
    wx0, wx1, wz0, wz1 = G.WIN
    ny = G.NI[2]
    Ls.append(rect_light((wx0, ny + 0.14, wz0), (wx1 - wx0, 0, 0), (0, 0, wz1 - wz0), LSKY, always=1))                          # 2 window sky (-y)
    wc = np.array([(wx0 + wx1) / 2, ny + 0.10, (wz0 + wz1) / 2 + 0.1]) - SUN_WIN * 3.0
    Ls.append(spot_rect(tuple(wc), tuple(SUN_WIN), 0.07, LSUN, 0.0))                                                            # 3 window sun
    Ls.append(rect_light((0.15, 0.02, 0.25), (0, 0, 1.15), (3.1, 0, 0), LFILL))                                                 # 4 south gable fill (+y)
    Ls.append(rect_light((RX - 0.25, 0.2, RZ - 0.14), (0, 3.8, 0), (0.5, 0, 0), kk(LFILL, 0.8)))                               # 5 ridge fill (down)
    Ls.append(facing((0.55, 2.10, 0.12), (-0.45, 0.0, 0.89), 0.6, 3.6, kk(LFILL, 1.1)))                                       # 6 west low slope (up-west)
    Ls.append(facing((W - 0.55, 2.10, 0.12), (0.45, 0.0, 0.89), 0.6, 3.6, kk(LFILL, 1.1)))                                    # 7 east low slope (up-east)
    Ls.append(rect_light((1.10, 0.30, 0.10), (0, 0, 1.0), (0, 3.6, 0), kk(LFILL, 0.85)))                                       # 8 toward the west knee wall (-x)
    Ls.append(rect_light((W - 1.25, 3.90, 0.10), (0, 0, 1.0), (0, -3.6, 0), kk(LFILL, 0.65)))                                  # 9 toward the east knee wall (+x)
    Ls.append(rect_light((1.85, 2.30, 0.15), (0, 1.40, 0), (0, 0, 1.7), kk(LFILL, 1.8 * L['wo'])))                             # 10 into the pull-outs (-x)
    Ls.append(rect_light((1.35, 3.20, 0.05), (0, -1.6, 0), (0, 0, 0.45), kk(LFILL, 2.2 * L['bd'])))                            # 11 into the bed drawers (+x)
    Ls.append(facing((1.70, 0.58, -0.55), (0, 0.3, 1.0), 0.7, 0.8, kk(LFILL, 1.2)))                                           # 12 stairwell fill (up)
    Ls.append(rect_light((G.NI[0] + 0.05, 3.70, 0.20), (G.NI[1] - G.NI[0] - 0.1, 0, 0), (0, 0, 1.6), kk(LFILL, 0.9)))         # 13 alcove fill (+y)
    for k, sg in enumerate((-1, 1)):                                                                                           # 14, 15 rafter LED glow
        x = RX + sg * 0.9
        Ls.append(facing((x, 2.1, zin(x) - 0.12), (-sg * 0.45, 0, -0.89), 0.4, 3.8, kk(LBOX, 0.5 * L['led'])))
    Ls.append(sphere_light((1.10, 2.20, 1.84), 0.03, kk(LLAMP, 0.35 * L['bulb'])))                                           # 16 bare bulb
    Ls.append(sphere_light((G.PEND[0], G.PEND[1], 2.07), 0.03, kk(LLAMP, 0.8 * L['pend'])))                                 # 17 pendant
    for k, xx in enumerate((2.40, 3.20)):                                                                                      # 18, 19 sconces
        Ls.append(sphere_light((xx, G.HB[2] - 0.03, G.HB[4] + 0.27), 0.02, kk(LLAMP, 0.45 * L['sc'])))
    Ls.append(facing((0.75, 1.65, 1.55), (-0.55, 0, -0.84), 0.8, 1.2, kk(LFILL, 2.4 * L['dr'])))                              # 20 into the west drawers
    Ls.append(rect_light((0.08, 2.46, 1.22), (0, 1.10, 0), (0.62, 0, 0), kk(LFILL, 1.6 * L['wo'])))                            # 21 inside the wardrobe build-out (down)
    Ls.append(rect_light((2.20, 0.15, 1.45), (0, 1.0, 0), (0.80, 0, 0), kk(LFILL, 2.2 * L['sd'])))                              # 22 over the bench and step drawer (down)
    return Ls


BLENDER = dict(
    exposure=-1.10,
    persistent=False,
    look='AgX - Medium High Contrast',
    separate=['backdrop', 'skypanel'],
    fill_lights=[4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 20, 21, 22],
    wood_scale=(55.0, 1.6),
    bake_rect={'backdrop': (-3.0, 7.0, -2.0, 6.0)},
    bake_px={'backdrop': 0.006, 'floor': 0.0015},
    shutter=0.22,
    geo_bevel=0.004,
    geo_bevel_skip=('m_', 'room', 'fl', 'ground', 'studio', 'backdrop', 'skypanel', 'skyb', 'duv', 'pil', 'throw', 'bmat', 'omat', 'oblank',
                    'opil', 'oldry', 'ofloor', 'wpg', 'wps', 'wdA', 'wdB', 'bdc', 'ecf', 'sdrc', 'hb_books', 'sh_', 'dbooks', 'wu', 'eu', 'ec',
                    'led', 'rug', 'bl_', 'obulb', 'pend', 'sc'),
    transparent_bounces=2,
)


# ------------------------------------------------------------------------------------------- beat sheet (seconds)
BASE_T = 0.24                                    # hook: the bed base slams down by the lens
WHIP_T = (0.08, 0.30)                            # mattress, blanket, pillow whip away (-y) from under him
DROP_T = (0.24, 0.34)                            # he drops onto the floor (still hunched)
UP_T = (0.60, 1.10)                              # he springs up
WHIP2_T = (0.16, 0.38)                           # basket, laundry, floor clothes
FL_T = [0.96 + 0.09 * k for k in range(6)]       # oak floor strips land, west to east
WU_T = [2.00 + 0.30 * k for k in range(5)]       # west units slide into the knee wall
DRA_T = (4.70, 5.00, 6.05, 6.30)                 # drawer A (upper, tees): out, out, in, in
DRB_T = (5.25, 5.55, 6.25, 6.50)                 # drawer B (lower, trainers)
EC_T = [7.22 + 0.17 * k for k in range(4)]
EU_T = (8.10, 8.30)
BEN_T = (8.46, 8.62)
HB_T = 9.22
MAT_T, DUV_T = 9.52, 9.86
PIL_T = (10.16, 10.29, 10.42)
THROW_T = 10.62
SC_T = 10.95                                     # the sconces land (lit)
RUG_T = 11.78
SKYB_T = (11.95, 12.55)                          # the skylight blind slides up: sun on the bed
BD_T = (12.90, 13.30, 13.95, 14.25)              # bed drawers
PEND_T = 13.45
BULB_OFF = 13.62
DESK_T, TOP_T = 14.66, 14.90
CHAIR_T = (15.05, 15.40)
SH_T = (15.60, 15.80)
DLAMP_T, DPLANT_T, DBOOK_T = 16.05, 16.25, 16.42
BL_T = (17.40, 17.50, 18.00)                     # blind: head lands, slats run down, bottom lands
LAP_T = 18.50
WRF_T, WP_T = 19.86, (20.26, 20.56)              # wardrobe build-out, the two pull-outs arrive (closed)
GRAB_T = 21.80
WOW_T = (22.00, 23.30)                           # pull-out 1 slides out (he pulls)
WOW_SHUT0 = (24.20, 24.80)                       # he pushes pull-out 1 back in
WOW2_T = (25.40, 26.35)                          # pull-out 2 slides out on its own (touch latch)
WOW_CLOSE = (26.85, 27.20)                       # pull-out 2 glides shut
SDR_T = (27.50, 27.80, 28.40, 28.62)             # the step drawer
LED_T = 32.60
FINAL_T = 36.2
FINAL_OPEN = (36.55, 37.55)                      # both pull-outs slide out together in the final wide (the loop ends on the wow)
TAP_T = 25.10                                    # he taps pull-out 2's touch latch


def SKYB_STATE(t):
    return 0.12 + 0.88 * smooth(c01((t - SKYB_T[0]) / (SKYB_T[1] - SKYB_T[0])))


def travel(t, o0, o1, c0, c1, dist, back=0.6):
    """Pull-out travel 0..dist: eased out (o0..o1), hold with a tiny settle, eased back (c0..c1) with a settle."""
    if t < o0:
        return 0.0
    if t < o1:
        u = (t - o0) / (o1 - o0)
        return dist * eob(u, back)
    if t < c0:
        tau = t - o1
        return dist + 0.005 * math.exp(-tau / 0.07) * math.sin(2 * math.pi * tau / 0.14)
    if t < c1:
        u = (t - c0) / (c1 - c0)
        return dist * (1 - u * u)
    tau = t - c1
    return -0.004 * math.exp(-tau / 0.05) * abs(math.sin(math.pi * tau / 0.10))


def wow_travel(t):
    """Pull-out 1: a long, eased, weighty slide (1.3 s) with a small settle, then a soft close."""
    o0, o1 = WOW_T
    c0, c1 = WOW_SHUT0
    d = G.WR_OUT
    if t < o0:
        return 0.0
    if t < o1:
        u = (t - o0) / (o1 - o0)
        return d * (0.5 - 0.5 * math.cos(math.pi * u)) ** 0.9
    if t < c0:
        tau = t - o1
        return d + 0.006 * math.exp(-tau / 0.08) * math.sin(2 * math.pi * tau / 0.16)
    if t < c1:
        u = (t - c0) / (c1 - c0)
        return d * (1 - smooth(u))
    if t >= FINAL_OPEN[0]:
        return d * smooth(c01((t - FINAL_OPEN[0]) / (FINAL_OPEN[1] - FINAL_OPEN[0])))
    tau = t - c1
    return -0.004 * math.exp(-tau / 0.05) * abs(math.sin(math.pi * tau / 0.10))


def blind_z(i, t):
    """Slat i (from the top): stacked on the bottom rail until the rail passes its final height."""
    zf = G.BL_TOP - i * (G.BL_TOP - G.BL_BOT) / (G.NSL - 1)
    h0, l0, l1 = BL_T
    stack0 = G.BL_TOP + 0.015
    if REST:
        return 0.0
    if t < l0:
        zr = stack0 - G.NSL * 0.004
    elif t < l1:
        u = (t - l0) / (l1 - l0)
        zr = (stack0 - G.NSL * 0.004) + (G.BL_BOT - (stack0 - G.NSL * 0.004)) * (u ** 1.1)
    else:
        zr = G.BL_BOT
    z = max(zf, zr + (G.NSL - 1 - i) * 0.004)
    return z - zf


def timeline():
    tl = Timeline(rk, FPS)
    tl.custom('_t', lambda t: (T(t, 0, 0), False))
    ev = tl.ev
    drop, fly, slide, from_camera = tl.drop, tl.fly, tl.slide, tl.from_camera
    if REST:
        MAN.animate(tl, visible=os.environ.get('ROOM_M') == '1')
        for nm in ('omat', 'oblank', 'opil', 'obox', 'obask', 'oldry', 'ofloor', 'obulb', 'obulb_on', 'skyb', 'led_on', 'pend_on', 'sc0_on', 'sc1_on'):
            tl.custom(nm, lambda t: (I4, False))
        if os.environ.get('ROOM_OPEN') == '1':        # the pull-outs and drawers open (probe the wow)
            for k in range(2):
                M = T(G.WR_OUT, 0, 0)
                for nm in [f'wp{k}'] + ([f'wpg{i}' for i in range(3)] + ['wpgs'] if k == 0 else ['wpss']):
                    tl.custom(nm, lambda t, M=M: (M, True))
            for nm in ('sdr', 'sdrc'):
                tl.custom(nm, lambda t: (T(0.40, 0, 0), True))
            for k in range(2):
                for nm in (f'bd{k}', f'bdc{k}'):
                    tl.custom(nm, lambda t: (T(-0.42, 0, 0), True))
        return tl

    def appear(name, t_on, t_off=None):
        tl.custom(name, lambda t: (I4, t >= t_on and (t_off is None or t < t_off)))

    def ride(name, base, rider=lambda t: I4):
        tl.custom(name, lambda t: (base(t)[0] @ rider(t), base(t)[1]))

    def whip(name, t0, t1, off, kind='swish', strength=0.45):
        off = np.array(off, float)

        def f(t):
            if t < t0:
                return I4, True
            u = c01((t - t0) / (t1 - t0))
            return T(*(off * u * u)), u < 1
        if kind:
            ev(t0 + 0.04, name + '_whip', strength, kind)
        return tl.custom(name, f)

    # ================= 0-1.7 hook
    base = drop('bbase', BASE_T - 0.20, BASE_T, 0.62, 0.035, 1.0, 'deep')
    for nm in ('bd0', 'bd1', 'bdc0', 'bdc1'):
        pass
    whip('omat', *WHIP_T, (0, -2.6, 0.0))
    for nm in ('oblank', 'opil'):
        whip(nm, *WHIP_T, (0, -2.6, 0.0), kind=None)
    whip('obask', *WHIP2_T, (0, -2.2, 0.0), kind='swish', strength=0.35)
    whip('oldry', *WHIP2_T, (0, -2.2, 0.0), kind=None)
    whip('obox', WHIP2_T[0] + 0.02, WHIP2_T[1] + 0.02, (0, -2.6, 0.0), kind='swish', strength=0.3)
    whip('ofloor', WHIP2_T[0] + 0.04, WHIP2_T[1] + 0.04, (0, -2.6, 0.0), kind=None)
    for k, tk in enumerate(FL_T):
        drop(f'fl{k}', tk - 0.12, tk, 0.10, 0.02, 0.5 if k in (0, 5) else 0.35, 'clack' if k % 2 == 0 else 'tick')
    drop('fl_n', FL_T[-1] + 0.02, FL_T[-1] + 0.14, 0.10, 0.02, 0.3, 'tick')
    appear('obulb', 0.0, BULB_OFF)
    appear('obulb_on', 0.0, BULB_OFF)
    ev(BULB_OFF - 0.02, 'bulb_off', 0.35, 'pip')

    # ================= 1.9-4.3 west knee-wall units slide in (-x)
    wu = {}
    for i, tk in enumerate(G.WU_Y and WU_T):
        wu[i] = slide(f'wu{i}', tk - 0.26, tk, (0.62, 0, 0), 0.5, 0.65, 'thud' if i % 2 == 0 else 'clunk')
    # drawers ride their unit; A and B pull out
    for i, kind in enumerate(G.WU_KIND):
        if not kind.startswith('drw'):
            continue
        for lvl in 'lu':
            nm = f'wd{i}{lvl}'
            if kind == 'drwA' and lvl == 'u':
                f = lambda t, i=i: (T(travel(t, *DRA_T, 0.24), 0, 0) @ wu[i](t)[0], wu[i](t)[1])
            elif kind == 'drwB' and lvl == 'l':
                f = lambda t, i=i: (T(travel(t, *DRB_T, 0.40), 0, 0) @ wu[i](t)[0], wu[i](t)[1])
            else:
                f = lambda t, i=i: wu[i](t)
            tl.custom(nm, f)
    drA, drB = tl.anims['wd2u'], tl.anims['wd3l']
    for k in range(4):
        t1 = DRA_T[1] + 0.10 + 0.08 * k
        d0 = drop(f'wdA{k}', t1 - 0.12, t1, 0.18, 0.03, 0.35, 'tick' if k % 2 else 'pip')
        tl.custom(f'wdA{k}', lambda t, d0=d0: (drA(t)[0] @ d0(t)[0], d0(t)[1]))
    for k in range(4):
        t1 = DRB_T[1] + 0.10 + 0.07 * k
        d0 = drop(f'wdB{k}', t1 - 0.12, t1, 0.18, 0.04, 0.35, 'tick' if k % 2 else 'boing' if k == 3 else 'pip')
        tl.custom(f'wdB{k}', lambda t, d0=d0: (drB(t)[0] @ d0(t)[0], d0(t)[1]))
    for nm, T_ in (('A', DRA_T), ('B', DRB_T)):
        ev(T_[0] + 0.02, f'dr{nm}_open', 0.45, 'swish')
        ev(T_[3], f'dr{nm}_shut', 0.7, 'thud')

    # ================= 7.1-8.8 east: drawer units, cubbies, the hatch bench
    for i, tk in enumerate(EU_T):
        slide(f'eu{i}', tk - 0.24, tk, (-0.62, 0, 0), 0.5, 0.6, 'clunk' if i else 'thud')
    for i, tk in enumerate(EC_T):
        e = slide(f'ec{i}', tk - 0.22, tk, (-0.45, 0, 0), 0.5, 0.45, 'clack')
        if f'ecf{i}' in rk.INST:
            d0 = drop(f'ecf{i}', tk + 0.06, tk + 0.18, 0.16, 0.03, 0.3, 'riffle' if i % 2 == 0 else 'tick')
            tl.custom(f'ecf{i}', lambda t, d0=d0, e=e: (e(t)[0] @ d0(t)[0], d0(t)[1] and e(t)[1]))
        if i == 1:
            d0 = drop('ecbask', tk + 0.06, tk + 0.18, 0.16, 0.04, 0.3, 'bwomp')
    ben = drop('bench', BEN_T[0] - 0.18, BEN_T[0], 0.45, 0.03, 0.7, 'thud')
    drop('bench_top', BEN_T[1] - 0.12, BEN_T[1], 0.22, 0.04, 0.45, 'bwomp')
    sdr = lambda t: (T(travel(t, *SDR_T, 0.40), 0, 0) @ ben(t)[0], ben(t)[1])
    tl.custom('sdr', sdr)
    ride('sdrc', sdr)
    ev(SDR_T[0] + 0.02, 'sdr_click', 0.5, 'click')
    ev(SDR_T[1], 'sdr_out', 0.6, 'zip'); tl.events[-1]['len'] = SDR_T[1] - SDR_T[0]
    ev(SDR_T[1] + 0.12, 'sdr_boing', 0.4, 'boing')
    ev(SDR_T[3], 'sdr_shut', 0.7, 'thud')

    # ================= 9.0-11.4 the bed
    hb = slide('hboard', HB_T - 0.26, HB_T, (-0.85, 0, 0), 0.5, 0.75, 'thud')
    ride('hb_books', hb)
    drop('hvase', HB_T + 0.22, HB_T + 0.34, 0.20, 0.05, 0.3, 'clink')
    drop('bmat', MAT_T - 0.16, MAT_T, 0.40, 0.06, 0.70, 'bwomp')
    drop('duv', DUV_T - 0.15, DUV_T, 0.32, 0.03, 0.55, 'swish', tilt=0.15)
    for k, tk in enumerate(PIL_T):
        drop(f'pil{k}', tk - 0.14, tk, 0.26, 0.10, 0.40, 'boing' if k == 2 else 'tick')
    drop('throw', THROW_T - 0.14, THROW_T, 0.24, 0.04, 0.4, 'swish', tilt=0.2)
    for k in range(2):
        tk = SC_T - 0.16 + 0.16 * k
        f0 = drop(f'sc{k}', tk - 0.14, tk, 0.18, 0.05, 0.35, 'tink')
        tl.custom(f'sc{k}_on', lambda t, tk=tk: (I4, t >= tk + 0.02))
    ev(SC_T + 0.05, 'sc_on', 0.5, 'chime')
    # bed drawers ride the base and pull out (-x)
    for k in range(2):
        o = (BD_T[0] + 0.08 * k, BD_T[1] + 0.08 * k, BD_T[2] + 0.06 * k, BD_T[3] + 0.06 * k)
        f = lambda t, o=o: (T(-travel(t, *o, 0.42), 0, 0) @ base(t)[0], base(t)[1])
        tl.custom(f'bd{k}', f)
        ride(f'bdc{k}', f)
    ev(BD_T[0] + 0.02, 'bd_open', 0.5, 'swish')
    ev(BD_T[1] + 0.10, 'bd_wow', 0.4, 'chime2')
    ev(BD_T[3] + 0.06, 'bd_shut', 0.75, 'thud')

    # ================= 11.6-14.2 rug, skylight blind, pendant
    def rug(t):
        if t < RUG_T - 0.30:
            return I4, False
        u = eoc(c01((t - (RUG_T - 0.30)) / 0.30))
        s = 0.02 + 0.98 * u
        return about((1.30, 3.35, 0.0), S(1.0, s, 1.0)), True
    tl.custom('rug', rug)
    ev(RUG_T, 'rug', 0.55, 'swish')
    sx0, sx1 = G.SKY[0], G.SKY[1]
    upv = np.array([-1.0, 0.0, K]) / math.hypot(K, 1.0)          # up the east slope (toward the ridge)
    L_up = (sx1 - sx0) * math.hypot(K, 1.0) + 0.02

    def skyb(t):
        u = smooth(c01((t - SKYB_T[0]) / (SKYB_T[1] - SKYB_T[0])))
        return T(*(upv * L_up * 0.97 * u)), u < 0.995
    tl.custom('skyb', skyb)
    ev(SKYB_T[0] + 0.03, 'skyb_click', 0.45, 'click')
    ev(SKYB_T[0] + 0.08, 'skyb_run', 0.5, 'zip'); tl.events[-1]['len'] = SKYB_T[1] - SKYB_T[0]
    ev(SKYB_T[1] + 0.05, 'skyb_sun', 0.55, 'chime2')
    slide('pend', PEND_T - 0.26, PEND_T, (0, 0, 0.30), 0.9, 0.5, 'tink')
    appear('pend_on', LED_T + 0.25)

    # ================= 14.4-19.4 the dormer desk, shelves, blind
    desk = slide('desk', DESK_T - 0.26, DESK_T, (0, -0.95, 0), 0.5, 0.75, 'thud')
    drop('desktop', TOP_T - 0.12, TOP_T, 0.16, 0.03, 0.55, 'clack')
    co = np.array(G.CHAIR_OUT) - np.array(G.CHAIR_AT)
    sit_out = (30.95, 31.25)

    def chair(t):
        if t < CHAIR_T[0]:
            return I4, False
        if t < CHAIR_T[1]:
            u = eoc(c01((t - CHAIR_T[0]) / (CHAIR_T[1] - CHAIR_T[0])))
            return T(-0.9 * (1 - u), -1.2 * (1 - u), 0), True
        if t < sit_out[0]:
            return I4, True
        if t < sit_out[1]:
            u = smooth(c01((t - sit_out[0]) / (sit_out[1] - sit_out[0])))
            return T(0, co[1] * 0.55 * u, 0), True
        u = smooth(c01((t - 31.85) / 0.40))
        return T(0, co[1] * 0.55 * (1 - u) + co[1] * 0.25 * u, 0), True
    tl.custom('chair', chair)
    ev(CHAIR_T[1], 'chair_roll', 0.5, 'roll')
    ev(sit_out[1], 'chair_out', 0.3, 'scrape'); tl.events[-1]['len'] = 0.3
    for k, (nm, tk) in enumerate((('sh_w', SH_T[0]), ('sh_e', SH_T[1]))):
        slide(nm, tk - 0.24, tk, (0, -0.55, 0), 0.5, 0.6, 'thud' if k == 0 else 'clunk')
    ev(SH_T[1] + 0.12, 'sh_books', 0.45, 'riffle')
    drop('dlamp', DLAMP_T - 0.12, DLAMP_T, 0.20, 0.04, 0.4, 'tink')
    drop('dplant', DPLANT_T - 0.12, DPLANT_T, 0.20, 0.06, 0.35, 'pip')
    drop('dbooks', DBOOK_T - 0.12, DBOOK_T, 0.18, 0.04, 0.35, 'riffle')
    h0, l0, l1 = BL_T
    from_camera('bl_head', h0 - 0.16, h0, (1.85, 3.30, 1.70), 0.25, 0.5, 'clunk')
    blh = tl.anims['bl_head']
    for i in range(G.NSL):
        tl.custom(f'bl_s{i}', lambda t, i=i: ((blh(t)[0] if t < h0 else I4) @ T(0, 0, blind_z(i, t)), blh(t)[1]))

    def bot(t):
        z0 = (G.BL_TOP + 0.015 - G.NSL * 0.004)
        if t < l0:
            return (blh(t)[0] if t < h0 else I4) @ T(0, 0, z0 - G.BL_BOT), blh(t)[1]
        u = c01((t - l0) / (l1 - l0))
        z = z0 + (G.BL_BOT - z0) * (u ** 1.1)
        tau = t - l1
        if tau > 0:
            z = G.BL_BOT + 0.006 * math.exp(-tau / 0.06) * abs(math.sin(math.pi * tau / 0.10))
        return T(0, 0, z - G.BL_BOT), True
    tl.custom('bl_bot', bot)
    ev(l0 + 0.02, 'bl_ratchet', 0.5, 'ratchet')
    ev(l0 + 0.08, 'bl_run', 0.4, 'creak'); tl.events[-1]['dur'] = l1 - l0 - 0.05
    ev(l1, 'bl_land', 0.55, 'click')
    ev(l1 + 0.15, 'bl_sun', 0.45, 'chime2')
    drop('laptop', LAP_T - 0.12, LAP_T, 0.20, 0.03, 0.4, 'tick')
    drop('mug', LAP_T + 0.16, LAP_T + 0.28, 0.18, 0.06, 0.35, 'clink')
    drop('apple', LAP_T + 0.32, LAP_T + 0.44, 0.18, 0.14, 0.35, 'boing')

    # ================= 19.6-27.0 the slope wardrobe (the wow)
    slide('wr_fix', WRF_T - 0.26, WRF_T, (0.62, 0, 0), 0.5, 0.75, 'thud')
    for k in range(2):
        tk = WP_T[k]
        s0 = slide(f'wp{k}', tk - 0.24, tk, (0.60, 0, 0), 0.4, 0.7, 'clunk')
        if k == 0:
            f = lambda t, s0=s0: (T(wow_travel(t), 0, 0) @ s0(t)[0], s0(t)[1])
            names = [f'wpg{i}' for i in range(3)] + ['wpgs']
        else:
            f = lambda t, s0=s0: (T(travel(t, WOW2_T[0], WOW2_T[1], WOW_CLOSE[0], WOW_CLOSE[1], G.WR_OUT, back=0.3)
                                    + G.WR_OUT * smooth(c01((t - FINAL_OPEN[0] - 0.12) / (FINAL_OPEN[1] - FINAL_OPEN[0]))), 0, 0) @ s0(t)[0], s0(t)[1])
            names = ['wpss']
        tl.custom(f'wp{k}', f)
        for nm in names:
            ride(nm, f)
    ev(GRAB_T + 0.05, 'grab', 0.4, 'click')
    ev(WOW_T[0] + 0.05, 'wow_run', 0.65, 'creak'); tl.events[-1]['dur'] = WOW_T[1] - WOW_T[0] - 0.1
    ev(WOW_T[1], 'wow_stop', 0.7, 'clunk')
    ev(WOW_T[1] + 0.15, 'wow_chime', 0.55, 'chime2')
    ev(WOW2_T[0] + 0.02, 'wow2_click', 0.45, 'click')
    ev(WOW2_T[1], 'wow2_run', 0.6, 'zip'); tl.events[-1]['len'] = WOW2_T[1] - WOW2_T[0]
    ev(WOW2_T[1] + 0.12, 'wow2_boing', 0.4, 'boing')
    ev(WOW_SHUT0[1], 'wow1_shut', 0.8, 'thud')
    ev(WOW_CLOSE[1], 'wow2_shut', 0.8, 'deep')
    ev(TAP_T, 'tap', 0.4, 'click')
    ev(FINAL_OPEN[0] + 0.05, 'fin_open', 0.5, 'zip'); tl.events[-1]['len'] = FINAL_OPEN[1] - FINAL_OPEN[0]
    ev(FINAL_OPEN[1] + 0.12, 'fin_stop', 0.6, 'clunk')

    # ================= 32.6 lights: rafter LEDs, the pendant
    tl.custom('led_off', lambda t: (I4, t < LED_T))
    tl.custom('led_on', lambda t: (I4, t >= LED_T))
    ev(LED_T, 'leds', 0.6, 'chime')
    ev(LED_T + 0.25, 'pend_on', 0.45, 'chime2')

    people(tl)
    ev(FINAL_T + 0.1, 'final', 0.45, 'chime2')
    return tl


# ------------------------------------------------------------------------------------------- the young man
M0 = (0.66, 2.20, 70.0)                          # frame 1: sitting hunched on the floor mattress, facing east-south-east
M_UP = (1.08, 2.24, 20.0)                        # standing, stepped off the mattress
M_W = (1.48, 2.95, -96.0)                         # watching the west knee wall
M_E = (1.15, 3.35, 120.0)                         # watching the east side and the bed
BED_SIT = (2.75, 1.56, 180.0)                     # on the bed foot, facing south
BED_STAND = (2.75, 1.20, 180.0)
M_DESK = (1.06, 3.78, 30.0)                       # watching the desk build
M_PULL0 = (G.WR_X + 0.40, 2.715, -90.0)          # at pull-out 1's front, facing it, hand on the handle
M_PULL1 = (G.WR_X + 0.40 + G.WR_OUT, 2.715, -90.0)
M_N = (2.02, 2.20, -45.0)                          # south-east of the pull-outs, watching pull-out 2
DESK_STAND = (1.62, 3.40, 0.0)
DESK_SIT = (1.62, 3.72, 0.0)
FLOP_SIT = (2.40, 2.45, -90.0)
_W = {}


def _walk(name, keys):
    if name not in _W:
        _W[name] = fg.walk(keys, MAN)
    return _W[name]


WALK1 = [(1.55, M_UP), (2.05, (1.40, 2.60, None)), (2.45, M_W)]
WALK2 = [(6.70, M_W), (7.30, M_E)]
WALK3 = [(11.10, M_E), (11.55, (2.05, 1.25, None)), (11.95, BED_STAND)]
SITB_T = (12.00, 12.40)
UPB_T = (14.05, 14.45)
WALK4 = [(15.60, (M_E[0], M_E[1], 20.0)), (16.00, (1.18, 3.50, None)), (16.40, M_DESK)]
WALK5 = [(20.65, M_DESK), (21.05, (1.35, 3.40, None)), (21.55, M_PULL0)]
WALK6 = [(25.40, M_PULL0), (25.95, M_N)]
WALK7 = [(28.80, M_N), (29.50, (1.85, 3.05, None)), (30.40, DESK_STAND)]
SIT_T = (30.85, 31.30)
UP_T2 = (33.75, 34.10)
WALK8 = [(34.10, DESK_STAND), (34.45, (1.95, 3.00, None)), (34.80, (2.05, 2.50, None)), (35.05, (2.10, 2.45, 90.0))]
FLOP_T = (35.55, 35.90, 36.30)                    # sits on the bed edge, falls back, lands


def idle_pose(t, base=None, amt=1.0):
    q = dict(base or fg.POSES['stand'])
    q['hip_l'] = q.get('hip_l', 0) + 3 + 2 * math.sin(2 * math.pi * 0.35 * t)
    q['knee_l'] = q.get('knee_l', 0) + 7 + 3 * math.sin(2 * math.pi * 0.35 * t)
    q['spine_side'] = q.get('spine_side', 0) + 2.5 * math.sin(2 * math.pi * 0.35 * t)
    q.setdefault('elbow_l', 26); q.setdefault('elbow_r', 22)
    q['sh_l'] = q.get('sh_l', 8); q['sh_r'] = q.get('sh_r', 6)
    q['sh_l_out'] = max(q.get('sh_l_out', 0), 7); q['sh_r_out'] = max(q.get('sh_r_out', 0), 6)
    q['neck_turn'] = q.get('neck_turn', 0) + 12 * math.sin(2 * math.pi * 0.12 * t) * amt
    return q


SAD = dict(fg.POSES['sit_knees'], spine=30, neck=26, sh_l=58, sh_r=56, elbow_l=40, elbow_r=44, sh_l_out=12, sh_r_out=12)
SURPRISE = dict(fg.POSES['stand'], sh_l=34, sh_r=38, sh_l_out=12, sh_r_out=12, elbow_l=104, elbow_r=98, spine=-6, neck=-18, knee_l=10, knee_r=6)
WATCH = dict(fg.POSES['stand'], elbow_l=26, elbow_r=30, sh_r=10, neck=2, knee_l=8, hip_l=4, sh_l_out=7, sh_r_out=6)
PULL = dict(fg.POSES['stand'], sh_r=52, sh_r_out=4, elbow_r=12, sh_l=4, sh_l_out=3, elbow_l=16, spine=6, neck=6, spine_twist=-8, knee_l=10, hip_l=6)
TAP = dict(fg.POSES['stand'], sh_r=58, sh_r_out=2, elbow_r=14, spine_twist=24, neck_turn=20, sh_l=4, sh_l_out=3, elbow_l=16, spine=6, knee_l=8, hip_l=5)
LOOKUP = dict(fg.POSES['stand'], neck=-26, spine=-4, sh_l=8, sh_r=8, elbow_l=26, elbow_r=24, sh_l_out=8, sh_r_out=8)


def blend_root(qa, at_a, qb, at_b, e, seat_a=None, seat_b=None, q=None):
    """Root for a pose q (the blend of qa and qb) between two places: feet never sink below the floor and the thighs
    never sink below the seat, so the figure neither floats nor passes through the bed."""
    q = q if q is not None else fg.lerp_pose(qa, qb, e)
    ya, yb = at_a[2], at_b[2]
    d = (yb - ya + 180) % 360 - 180
    at = (at_a[0] + (at_b[0] - at_a[0]) * e, at_a[1] + (at_b[1] - at_a[1]) * e, ya + d * e)
    Mf = MAN.root(q, at)
    seat = seat_b if seat_b is not None else seat_a
    if seat is None:
        return Mf
    Ms = MAN.root(q, at, seat=seat)
    return Mf if Mf[2, 3] >= Ms[2, 3] else Ms


def sit_watch(t, seat, turn=0.0):
    q = dict(MAN.sit_pose(seat))
    q['sh_l'] = 26; q['sh_r'] = 30; q['elbow_l'] = 40; q['elbow_r'] = 44; q['sh_l_out'] = 10; q['sh_r_out'] = 10
    q['spine'] = q.get('spine', 0) + 6 + 2 * math.sin(2 * math.pi * 0.3 * t)
    q['neck_turn'] = turn + 6 * math.sin(2 * math.pi * 0.15 * t)
    q['neck'] = q.get('neck', 0) - 4
    return q


def track_val(keys, t):
    for (ta, a), (tb, b) in zip(keys, keys[1:]):
        if t < tb:
            return a + (b - a) * smooth(c01((t - ta) / (tb - ta)))
    return keys[-1][1]


def man_state(t):
    m = MAN
    seat0 = 0.16 + 0.04
    if t < DROP_T[0]:
        q = dict(SAD); q['neck'] = 26 + 2 * math.sin(2 * math.pi * 0.4 * t)
        return q, m.root(q, M0, seat=seat0)
    if t < UP_T[0]:                               # the mattress is gone: he drops onto the floor, a small bounce
        u = c01((t - DROP_T[0]) / (DROP_T[1] - DROP_T[0]))
        tau = t - DROP_T[1]
        z = seat0 - 0.012 + (0.04 - seat0) * u * u if u < 1 else 0.028 + 0.025 * math.exp(-tau / 0.06) * abs(math.sin(math.pi * tau / 0.12))
        q = dict(SAD); q['neck'] = 26 - 30 * smooth(c01((t - 0.36) / 0.18)); q['spine'] = 30 - 16 * smooth(c01((t - 0.36) / 0.18))
        q['sh_l_out'] = 12 + 14 * smooth(c01((t - 0.34) / 0.15)); q['sh_r_out'] = 12 + 14 * smooth(c01((t - 0.34) / 0.15))
        return q, m.root(q, M0, seat=z)
    if t < UP_T[1]:
        e = smooth(c01((t - UP_T[0]) / (UP_T[1] - UP_T[0])))
        q0 = dict(SAD); q0['neck'] = -4; q0['spine'] = 14; q0['sh_l_out'] = 26; q0['sh_r_out'] = 26
        push = dict(fg.POSES['crouch'], spine=42, neck=-10, sh_l=48, sh_r=50, elbow_l=30, elbow_r=30, sh_l_out=14, sh_r_out=14)
        q = fg.lerp_pose(q0, push, smooth(c01(e / 0.45))) if e < 0.45 else fg.lerp_pose(push, SURPRISE, smooth((e - 0.45) / 0.55))
        at = tuple(a + (b - a) * e for a, b in zip(M0, (M_UP[0], M_UP[1], M0[2] + ((M_UP[2] - M0[2] + 180) % 360 - 180))))
        return q, m.root(q, at)
    if t < WALK1[0][0]:
        q = idle_pose(t, SURPRISE, 0.0)
        q['neck_turn'] = track_val([(0.8, 0.0), (1.05, -35.0), (1.35, 20.0), (1.55, 0.0)], t)
        return q, m.root(q, M_UP)
    if t < WALK1[-1][0]:
        pf, af = _walk('w1', WALK1)
        q = fg.lerp_pose(pf(t), SURPRISE, 0.35 * (1 - c01((t - WALK1[0][0]) / 0.6)))
        return q, m.root(q, af(t))
    if t < WALK2[0][0]:
        q = idle_pose(t, WATCH)
        q['neck_turn'] = track_val([(2.5, 18.0), (3.6, -12.0), (4.6, 30.0), (6.6, 22.0)], t)
        q['neck'] = 10 if 4.6 < t < 6.6 else 4
        return q, m.root(q, M_W)
    if t < WALK2[-1][0]:
        pf, af = _walk('w2', WALK2)
        return pf(t), m.root(pf(t), af(t))
    if t < WALK4[0][0]:
        q = idle_pose(t, WATCH)
        q['neck_turn'] = track_val([(7.6, -10.0), (8.4, 20.0), (9.2, 30.0), (10.8, 10.0), (11.9, 0.0), (12.9, -10.0), (14.5, 20.0)], t)
        lu = smooth(c01((t - 11.9) / 0.3)) * (1 - smooth(c01((t - 12.8) / 0.3)))
        q['neck'] = q.get('neck', 0) - 28 * lu                # he looks up as the skylight opens
        q['spine'] = q.get('spine', 0) - 6 * lu
        yw = M_E[2] + (20.0 - M_E[2]) * smooth(c01((t - 14.0) / 0.5))
        return q, m.root(q, (M_E[0], M_E[1], yw))
    if t < WALK4[-1][0]:
        pf, af = _walk('w4', WALK4)
        return pf(t), m.root(pf(t), af(t))
    if t < WALK5[0][0]:
        q = idle_pose(t, WATCH)
        q['neck_turn'] = track_val([(16.4, -10.0), (17.4, 8.0), (18.4, 15.0), (19.4, -20.0)], t)
        return q, m.root(q, M_DESK)
    if t < WALK5[-1][0]:
        pf, af = _walk('w5', WALK5)
        return pf(t), m.root(pf(t), af(t))
    if t < GRAB_T:
        q = idle_pose(t, WATCH, 0.3)
        return q, m.root(q, M_PULL0)
    if t < WOW_T[1] + 0.25:
        e = smooth(c01((t - GRAB_T) / 0.2))
        q = fg.lerp_pose(WATCH, PULL, e)
        u = wow_travel(t) / G.WR_OUT
        if WOW_T[0] < t < WOW_T[1]:                   # he steps back with it: a slow backwards walk
            ph_ = -0.55 * u
            wq = fg.walk_pose(ph_, 0.55)
            for k in ('hip_l', 'hip_r', 'knee_l', 'knee_r', 'ankle_l', 'ankle_r'):
                q[k] = wq[k]
        at = tuple(a + (b - a) * u for a, b in zip(M_PULL0, M_PULL1))
        q['neck_turn'] = -12 * smooth(c01((t - 22.9) / 0.3))
        return q, m.root(q, at)
    if t < WOW_SHUT0[0] - 0.15:
        q = dict(PULL); q['neck_turn'] = -12 + 10 * math.sin(2 * math.pi * 0.4 * (t - 23.3))
        return q, m.root(q, M_PULL1)
    if t < WOW_SHUT0[1] + 0.05:                   # he pushes it back: a slow forward walk with his hand on it
        q = dict(PULL)
        u = 1 - wow_travel(t) / G.WR_OUT
        if WOW_SHUT0[0] < t < WOW_SHUT0[1]:
            wq = fg.walk_pose(0.55 * u, 0.55)
            for k in ('hip_l', 'hip_r', 'knee_l', 'knee_r', 'ankle_l', 'ankle_r'):
                q[k] = wq[k]
        at = tuple(b + (a - b) * u for a, b in zip(M_PULL0, M_PULL1))
        return q, m.root(q, at)
    if t < WALK6[0][0]:                           # he turns and taps pull-out 2 with his right hand
        e = smooth(c01((t - (TAP_T - 0.25)) / 0.25)) * (1 - smooth(c01((t - (TAP_T + 0.1)) / 0.2)))
        q = fg.lerp_pose(PULL, TAP, e)
        return q, m.root(q, M_PULL0)
    if t < WALK6[-1][0]:
        pf, af = _walk('w6', WALK6)
        q = fg.lerp_pose(PULL, pf(t), smooth(c01((t - WALK6[0][0]) / 0.25)))
        return q, m.root(q, af(t))
    if t < WALK7[0][0]:
        q = idle_pose(t, WATCH)
        q['neck_turn'] = track_val([(25.8, 10.0), (26.6, 0.0), (27.3, -30.0), (29.6, -20.0)], t)
        return q, m.root(q, M_N)
    if t < WALK7[-1][0]:
        pf, af = _walk('w7', WALK7)
        return pf(t), m.root(pf(t), af(t))
    dq = desk_pose(t)
    if t < SIT_T[0]:
        q = idle_pose(t)
        q['neck_turn'] = track_val([(28.8, 0.0), (29.4, 40.0), (30.4, 35.0), (31.0, 0.0)], t)
        return q, m.root(q, DESK_STAND)
    if t < SIT_T[1]:
        e = smooth(c01((t - SIT_T[0]) / (SIT_T[1] - SIT_T[0])))
        q = fg.lerp_pose('stand', dq, e)
        return q, blend_root('stand', DESK_STAND, dq, DESK_SIT, e, seat_b=0.51)
    if t < UP_T2[0]:
        return dq, m.root(dq, DESK_SIT, seat=0.51)
    if t < UP_T2[1]:
        e = smooth(c01((t - UP_T2[0]) / (UP_T2[1] - UP_T2[0])))
        q = fg.lerp_pose(dq, 'stand', e)
        return q, blend_root(dq, DESK_SIT, 'stand', DESK_STAND, e, seat_a=0.51)
    if t < WALK8[-1][0]:
        pf, af = _walk('w8', WALK8)
        return pf(t), m.root(pf(t), af(t))
    seat = G.MZ + 0.02
    sq = sit_watch(t, seat)
    fq = flop_pose(t)
    if t < FLOP_T[0]:
        e = smooth(c01((t - WALK8[-1][0]) / (FLOP_T[0] - WALK8[-1][0])))
        q = fg.lerp_pose('stand', sq, e)
        return q, blend_root('stand', WALK8[-1][1], sq, FLOP_SIT, e, seat_b=seat)
    e = c01((t - FLOP_T[0]) / (FLOP_T[1] - FLOP_T[0]))
    e = e * e
    q = fg.lerp_pose(sq, fq, e)
    at = (FLOP_SIT[0] + 0.12 * e, FLOP_SIT[1], FLOP_SIT[2])
    M = m.root(q, at, seat=seat)
    tau = t - FLOP_T[1]
    if tau > 0:                                       # a small bounce on the mattress
        M = T(0, 0, 0.025 * math.exp(-tau / 0.12) * abs(math.sin(math.pi * tau / 0.18))) @ M
    return q, M


def flop_pose(t):
    q = dict(MAN.sit_pose(G.MZ + 0.02))
    q['spine'] = -84; q['neck'] = -6
    q['sh_l'] = -4; q['sh_r'] = 2; q['sh_l_out'] = 30; q['sh_r_out'] = 36; q['elbow_l'] = 36; q['elbow_r'] = 40
    q['spine'] = -84 + 1.5 * math.sin(2 * math.pi * 0.25 * t)
    q['knee_l'] = q.get('knee_l', 80) - 10; q['knee_r'] = q.get('knee_r', 80) + 4
    q['neck_turn'] = 20 * smooth(c01((t - 36.4) / 0.6))
    return q


def desk_pose(t):
    q = dict(fg.POSES['sit_desk'])
    w = math.sin(2 * math.pi * t * 2.6)
    q['elbow_r'] = 62 + 7 * w
    q['elbow_l'] = 60 - 6 * w
    q['neck'] = 16 + 3 * math.sin(2 * math.pi * t * 0.5)
    tr = smooth(c01((t - (LED_T - 0.1)) / 0.35)) * (1 - smooth(c01((t - (LED_T + 0.9)) / 0.30)))
    q['neck'] = q['neck'] * (1 - tr) - 22 * tr               # he looks up as the rafters light
    q['neck_turn'] = 38 * tr
    q['spine_twist'] = 10 * tr
    q['spine'] = q.get('spine', 0) * (1 - tr) - 4 * tr
    return q


def people(tl):
    cache = {}

    def st(t):
        if t not in cache:
            if len(cache) > 64:
                cache.clear()
            cache[t] = man_state(t)
        return cache[t]
    MAN.animate(tl, pose=lambda t: st(t)[0], M=lambda t: st(t)[1], visible=True)
    tl.ev(DROP_T[1], 'm_drop', 0.55, 'bwomp')
    tl.ev(DROP_T[1] + 0.10, 'm_drop2', 0.4, 'boing')
    tl.ev(SIT_T[1], 'm_sit2', 0.3, 'tick')
    tl.ev(FLOP_T[0], 'm_sit3', 0.3, 'tick')
    tl.ev(FLOP_T[1], 'm_flop', 0.6, 'bwomp')
    tl.ev(FLOP_T[1] + 0.12, 'm_flop2', 0.4, 'boing')


def music_cfg():
    return dict(bpm=BPM, MUSIC=dict(drop_at=0, chords=[[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62]],
                                    roots=[45, 41, 43, 40], pluck_bars=[0, 1], riser=False))


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(out, exist_ok=True)
    build()
    rk.write_scene(os.path.join(out, 'scene.bin'))
    timeline().export(DUR, camera, lights, out, subframes=int(os.environ.get('ROOM_SUB', '3')))
    json.dump(music_cfg(), open(os.path.join(out, 'music.json'), 'w'))
