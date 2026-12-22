"""Loft With a Hidden Closet (plan R2, a replica of the reference channel's #2 Short; see PLAN.md).

A white room with light oak builds itself: the walk-in closet fills, a partition with a flush hidden door closes it off,
a woman walks up to the plain wall, presses it and vanishes into the closet; a loft bed builds and its lights come on;
the desk under the loft fills; storage stairs fill drawer by drawer and a boy climbs them to the loft; an alcove nook
gets shelves, platform drawers and a fold-down desk; the woman comes back out and sits at the desk. No on-screen text.

    ROOM_REST=1 python3 ../../pipeline/run.py project.py <workdir> probe 0.5,1.5,...      # finished room, stations
    ROOM_REST=1 ROOM_END=1 ...                                                          # stations at their end pose
    python3 ../../pipeline/run.py project.py <workdir> preview                          # code-renderer preview
    /root/bpyenv/bin/python ../../pipeline/blender_render.py project.py <outdir> ...    # photo-real frames

Units: metres. x = east, y = north, z = up. Geometry lives in lc_geo.py; this file holds the figures, the choreography,
the camera, the light slots and the sound.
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
from roomkit import T, S, R, about, rect_light, sphere_light, spot_rect
from animkit import Timeline, c01, eoc, eob, smooth
import camkit as ck
import figure as fg
import lc_geo as G

REST = os.environ.get('ROOM_REST') == '1'
REALKIT = os.environ.get('REALKIT') == '1'           # the realism kit's look (see realkit.py); off = the delivered video
REST_END = os.environ.get('ROOM_END') == '1'
FPS = 25
DUR = (17.0 + (len(os.environ['LC_TEST'].split(';')) if os.environ.get('LC_TEST') else 0)) if REST else 47.6
I4 = np.eye(4)
CAPTIONS = []                                        # no on-screen text


# ------------------------------------------------------------------------------------------- figures
class LcWoman(fg.Figure):
    """The woman: adult mannequin plus a hair bun (up and back on the head), built into the head segment's mesh."""
    def _meshes(self):
        out = super()._meshes(); p = self.p; hx, hy, hz = p['head']
        bun = rk.ellipsoid((0.0, -0.85 * hy, p['neck'] + 1.2 * hz), (0.05, 0.05, 0.05), 12)
        out['head'] = (np.concatenate([out['head'][0], bun[0]]), np.concatenate([out['head'][1], bun[1]]))
        return out


LC = dict(
    lc_press=dict(sh_r=82, sh_r_out=4, elbow_r=12, sh_l_out=6, elbow_l=10, spine=8, neck=4),
    lc_sit_write=dict(fg.POSES['sit_desk'], sh_l=48, sh_r=52, elbow_l=78, elbow_r=72, neck=20, spine=12),
    lc_crawl=dict(hip_l=75, hip_r=75, knee_l=85, knee_r=85, ankle_l=8, ankle_r=8, spine=42, neck=-12,
                  sh_l=35, sh_r=35, elbow_l=30, elbow_r=30),
    lc_boy_sit=dict(fg.POSES['sit_knees']),
    lc_wave=dict(fg.POSES['sit_knees'], sh_r=150, sh_r_out=20, elbow_r=30, neck=-6),
    lc_wave2=dict(fg.POSES['sit_knees'], sh_r=150, sh_r_out=45, elbow_r=50, neck=-6),
)


def lc_trap(t, t0, t1, r=0.12):
    """Time warp: constant speed between t0 + r and t1 - r, eased in and out over r s at the ends only."""
    Tt = t1 - t0; r = min(r, Tt / 2.01); k = Tt / (Tt - r); x = min(max(t - t0, 0.0), Tt)
    if x < r:
        return t0 + k * x * x / (2 * r)
    if x > Tt - r:
        return t1 - k * (Tt - x) ** 2 / (2 * r)
    return t0 + k * (x - r / 2)


def lc_path(t0, t1, pts, gait, stride, r=0.12):
    """Walk through pts [(x, y), ...] at constant speed between t0 and t1. Returns (pose_fn, at_fn); yaw follows travel."""
    P = np.array(pts, float)
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    cum = np.concatenate([[0.0], np.cumsum(seg)])
    ts = t0 + (t1 - t0) * cum / cum[-1]

    def pos(t):
        w = lc_trap(t, t0, t1, r)
        return np.array([np.interp(w, ts, P[:, 0]), np.interp(w, ts, P[:, 1])]), float(np.interp(w, ts, cum))

    def at_fn(t):
        p = pos(t)[0]; d = pos(min(t1, t + 0.08))[0] - pos(max(t0, t - 0.08))[0]
        if np.linalg.norm(d) < 1e-5:
            d = P[-1] - P[-2] if t >= t1 else P[1] - P[0]
        return (float(p[0]), float(p[1]), math.degrees(math.atan2(d[0], d[1])))

    def pose_fn(t):
        d = pos(t)[1]
        return gait(d / (2 * stride), fg.c01(min(d, cum[-1] - d) / (0.5 * stride)))
    return pose_fn, at_fn


def lc_crouch_walk(phase, amount=1.0):
    w, s, q = fg.walk_pose(phase), fg.pose_of('stand'), dict(LC['lc_crawl'])
    for k in ('hip_l', 'hip_r', 'knee_l', 'knee_r', 'ankle_l', 'ankle_r'):
        q[k] = q.get(k, 0.0) + 0.6 * amount * (w.get(k, 0.0) - s.get(k, 0.0))
    return q


def lc_track(keys, ease=smooth, yaw_index=None):
    """keys [(t, value)], value a number, tuple or function of t; eased between keys, held outside."""
    keys = sorted(keys, key=lambda k: k[0])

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


MOM = None
BOY = None
WOMAN_SIT = (2.86, 1.90, 90.0)
BOY_SIT = (0.30, 2.02, 90.0)


def build():
    rng = np.random.default_rng(23)
    if REALKIT:
        import realkit
        realkit.patch_geo(G)
    G.build_all(rng)
    rk.add('clock', rk.box(-2.0, -2.0, -2.9, -1.99, -1.99, -2.89), 'studio')        # carries t to lights()
    # items on the open desk flap (built at the open position)
    rk.add('ndesk_c', rk.box(3.30, 1.78, 0.77, 3.52, 2.08, 0.785), 'bk_teal')
    rk.add('ndesk_c', rk.box(3.32, 1.80, 0.785, 3.50, 2.06, 0.79), 'bk_white')
    rk.add('ndesk_c', rk.tube([(3.36, 2.14, 0.776), (3.50, 2.22, 0.776)], 0.004, 6), 'toy_yellow')
    global MOM, BOY
    if REALKIT:
        realkit.looks(G)
        MOM, BOY = realkit.people()
        return
    MOM = LcWoman('mom', 'adult', mat='lc_rose').build('stand', at=(2.0, 2.5, 0))
    rk.mat('lc_boyblue', col=rk.srgb(112, 146, 190), rough=0.48, f0=0.04)
    BOY = fg.Figure('boy', 'child', mat='lc_boyblue').build('stand', at=(2.6, 1.0, 0))


# ------------------------------------------------------------------------------------------- camera
def P(x, y, z, yaw, pitch, vf=80.0):
    return dict(pos=(x, y, z), yaw=yaw, pitch=pitch, vf=vf)


F1 = P(1.95, 2.15, 1.30, -14.0, 4.0, 84.0)
HOLDS = [  # (t0, t1, (start, end))
    (0.00, 2.70, (F1, P(1.75, 2.70, 1.32, 6.0, 2.0, 80.0))),                                       # S1 closet hook
    (2.95, 5.25, (P(1.05, 2.55, 1.45, -24.0, -2.0, 80.0), P(2.55, 2.60, 1.50, 16.0, -2.0, 80.0))),  # S2 slide east
    (5.50, 8.20, (P(2.10, 2.95, 1.75, -4.0, -55.0, 80.0), P(2.60, 3.10, 1.70, 12.0, -58.0, 80.0))),  # S3 drawers, ottoman
    (8.40, 9.30, (P(1.85, 1.45, 1.40, 2.0, 2.0, 82.0), P(1.95, 1.05, 1.40, 0.0, 2.0, 82.0))),       # S4 wall builds
    (9.30, 11.95, (P(1.20, 0.55, 1.50, 26.0, -3.0, 82.0), P(1.50, 1.25, 1.45, 12.0, -2.0, 80.0))),  # S5 she vanishes
    (12.15, 14.70, (P(3.15, 0.40, 1.35, -58.0, 10.0, 90.0), P(3.00, 0.80, 1.45, -74.0, 8.0, 88.0))),  # S6 loft frame
    (14.90, 17.70, (P(1.65, 0.95, 2.88, -46.0, -38.0, 80.0), P(1.55, 1.30, 2.88, -62.0, -34.0, 80.0))),  # S7 bed, crane down to the lights
    (17.95, 20.45, (P(2.05, 2.45, 1.05, -88.0, -6.0, 80.0), P(1.80, 2.30, 1.00, -110.0, -8.0, 80.0))),  # S8 desk
    (20.65, 23.05, (P(2.25, 2.55, 1.30, -128.0, -10.0, 80.0), P(2.35, 2.25, 1.40, -158.0, -12.0, 80.0))),  # S9 bookcase, stairs
    (23.25, 25.00, (P(3.25, 1.05, 1.50, -128.0, -40.0, 80.0), P(3.20, 1.10, 1.65, -112.0, -40.0, 80.0))),  # S10a stairs low
    (25.15, 26.65, (P(2.80, 1.00, 1.60, -128.0, -42.0, 74.0), P(2.70, 0.95, 1.70, -118.0, -44.0, 72.0))),  # S10b close on drawer 3
    (26.80, 28.55, (P(3.12, 1.15, 2.30, -118.0, -45.0, 80.0), P(3.05, 1.12, 2.50, -100.0, -45.0, 80.0))),  # S10c stairs high
    (28.75, 32.75, (P(3.25, 1.95, 1.20, -152.0, -2.0, 78.0), P(2.15, 1.65, 2.55, -88.0, -22.0, 78.0))),  # S11 the boy climbs
    (32.95, 35.65, (P(2.05, 1.95, 1.20, 80.0, -22.0, 80.0), P(2.35, 1.85, 1.60, 100.0, -6.0, 80.0))),      # S12 nook shelves
    (35.85, 38.40, (P(2.55, 1.30, 0.95, 62.0, -34.0, 72.0), P(2.65, 1.60, 0.90, 92.0, -36.0, 72.0))),     # S13 platform drawers
    (38.60, 41.85, (P(2.55, 1.10, 1.00, 50.0, -6.0, 80.0), P(2.70, 1.30, 0.95, 72.0, -4.0, 80.0))),     # S14 fold-down desk
    (42.05, 45.45, (P(1.15, 0.72, 1.85, 20.0, -14.0, 86.0), P(1.30, 0.85, 1.75, 56.0, -12.0, 86.0))),     # S15 she comes back
    (45.65, 47.60, (P(3.35, 0.10, 2.40, -46.0, -20.0, 100.0), P(3.12, 0.40, 2.10, -28.0, -13.0, 98.0))),  # S16 final wide
]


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
        c = base(t); c = dict(c); c['vfov'] = vfov(t); return c
    return camera


if REST and os.environ.get('LC_TEST'):                # extra probe poses: LC_TEST="x,y,z,yaw,pitch,vf;..."
    for q in os.environ['LC_TEST'].split(';'):
        v = [float(a) for a in q.split(',')]
        HOLDS.append((0, 1, (P(*v), P(*v))))
camera = hold_camera_v(HOLDS, rest=REST)


# ------------------------------------------------------------------------------------------- lights (fixed slots)
SUN_DIR = np.array([-0.25, 0.75, -0.60]) / np.linalg.norm([-0.25, 0.75, -0.60])
LSKY = (10.0, 10.5, 11.4)
LSUN = (60000.0, 56000.0, 49000.0)
LCEIL = (1.6, 1.6, 1.62)
LCLOS = (3.2, 3.2, 3.25)
LFRONT = (1.4, 1.4, 1.42)
LCLED = (26.0, 25.0, 23.0)
LCFILL = (1.5, 1.5, 1.52)
LLED = (110.0, 96.0, 74.0)
LSCON = (520.0, 430.0, 320.0)
LLAMP = (120.0, 104.0, 80.0)
LNLED = (40.0, 37.0, 31.0)
LNFILL = (4.0, 4.0, 4.05)
LUNDER = (1.2, 1.2, 1.22)
LSTAIR = (1.4, 1.4, 1.42)
LHB = (110.0, 96.0, 76.0)
T_ON = 17.00
T_DLAMP = 19.70
T_NLED = 40.30


def lights(mats4, vis):
    t = float(mats4['clock'][0, 3]) if 'clock' in mats4 else 0.0
    off = (0.0, 0.0, 0.0)
    k = lambda L, f: tuple(v * f for v in L)
    on = lambda tt, ramp=0.08: (smooth((t - tt) / ramp) if not REST else 1.0)
    part = 1.0 if REST else smooth((t - 8.40) / 0.5)          # the partition is in: the closet fill from the room fades
    Ls = []
    Ls.append(rect_light((G.WX0, -0.16, G.WZ0), (0, 0, G.WZ1 - G.WZ0), (G.WX1 - G.WX0, 0, 0), LSKY, always=1))   # 0 sky (+y)
    sc = np.array([(G.WX0 + G.WX1) / 2, -0.05, (G.WZ0 + G.WZ1) / 2]) - SUN_DIR * 3.0
    Ls.append(spot_rect(tuple(sc), tuple(SUN_DIR), 0.06, LSUN, 0.0))                                           # 1 sun
    Ls.append(rect_light((0.30, 0.30, G.H - 0.01), (0, 2.6, 0), (2.8, 0, 0), LCEIL))                           # 2 room ceiling (-z)
    Ls.append(rect_light((0.30, 3.40, G.H - 0.01), (0, 0.65, 0), (2.8, 0, 0), LCLOS))                          # 3 closet ceiling (-z)
    Ls.append(rect_light((0.20, 0.03, 0.30), (0, 0, 2.4), (3.0, 0, 0), LFRONT))                                # 4 front fill (+y)
    Ls.append(rect_light((0.05, 4.13, 2.235), (0, 0.03, 0), (3.30, 0, 0), LCLED))                              # 5 closet LED (-z)
    Ls.append(rect_light((0.40, 2.70, 0.20), (0, 0, 2.4), (2.6, 0, 0), k(LCFILL, 1.0 - 0.8 * part)))          # 6 closet fill (+y)
    Ls.append(rect_light((0.70, 1.48, G.LZ0 - 0.008), (0, 1.62, 0), (0.02, 0, 0), k(LLED, on(T_ON))))          # 7 loft LED (-z)
    Ls.append(sphere_light((0.13, 2.95, 2.515), 0.02, k(LSCON, on(T_ON))))                                     # 8 sconce
    Ls.append(sphere_light((0.34, 1.73, 1.075), 0.02, k(LLAMP, on(T_DLAMP))))                                  # 9 desk lamp
    Ls.append(rect_light((3.66, 1.45, 1.236), (0, 0.90, 0), (0.02, 0, 0), k(LNLED, on(T_NLED))))               # 10 nook LED (-z)
    Ls.append(rect_light((3.45, 1.35, G.NZ1 - 0.01), (0, 1.10, 0), (0.35, 0, 0), LNFILL))                      # 11 nook fill (-z)
    Ls.append(rect_light((0.10, 0.70, G.LZ0 - 0.01), (0, 2.40, 0), (0.80, 0, 0), LUNDER))                      # 12 under-loft fill (-z)
    Ls.append(rect_light((1.00, 1.40, 0.10), (1.6, 0, 0), (0, 0, 1.5), LSTAIR))                     # 13 stairs fill (-y)
    Ls.append(rect_light((0.06, G.PY0 - 0.06, 2.43), (0, 0.03, 0), (0.86, 0, 0), k(LHB, on(T_ON + 0.1))))      # 14 headboard LED (-z)
    return Ls


BLENDER = dict(
    exposure=-0.30,
    shutter=0.3,
    persistent=False,
    look='AgX - Medium High Contrast',
    separate=['backdrop'],
    fill_lights=[2, 4, 6, 11, 12, 13],
    wood_scale=(55.0, 1.6),
    bake_rect={'backdrop': (-4.0, 8.0, -3.0, 7.0)},
    bake_px={'backdrop': 0.008, 'floor': 0.0015},
)
if REALKIT:
    BLENDER.update(geo_bevel=0.004, geo_bevel_skip=('mom_', 'boy_', 'room', 'floor'), transparent_bounces=4)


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


def door_angle(t):
    """The hidden door, degrees open (into the closet)."""
    def settle(tau, amp):
        return amp * math.exp(-tau / 0.06) * abs(math.sin(math.pi * tau / 0.12)) if tau > 0 else 0.0
    if t < 10.35:
        return 0.0
    if t < 10.95:
        return 108.0 * eob((t - 10.35) / 0.60, 0.6)
    if t < 11.35:
        return 108.0
    if t < 11.70:
        u = (t - 11.35) / 0.35
        return 108.0 * (1 - u * u)
    if t < 41.92:
        return settle(t - 11.70, 2.0)
    if t < 42.32:
        return 80.0 * eoc((t - 41.92) / 0.40)
    if t < 43.40:
        return 80.0
    if t < 43.75:
        u = (t - 43.40) / 0.35
        return 80.0 * (1 - u * u)
    return settle(t - 43.75, 1.5)


def M_door(t):
    return about((G.HINGE[0], G.HINGE[1], 0.0), R('z', -math.radians(door_angle(t))))


def flap_angle(t):
    """The fold-down desk, degrees down from closed (90 = open, horizontal)."""
    if REST:
        return 90.0
    if t < 38.75:
        return 0.0
    if t < 38.85:
        return -2.0 * smooth((t - 38.75) / 0.10)                # the push-latch: a 2-degree press in
    if t < 40.05:
        return -2.0 + 92.0 * smoother((t - 38.85) / 1.20)
    tau = t - 40.05
    return 90.0 - 3.0 * math.exp(-tau / 0.07) * abs(math.sin(math.pi * tau / 0.14))


def M_flap(t):
    return about((G.FLAP_X, 0.0, G.FLAP_Z0), R('y', -math.radians(flap_angle(t))))


# ------------------------------------------------------------------------------------------- timeline
def hop_ride(tl, name, off, t_hop, h):
    """Contents already in a drawer: ride it, and hop once (up h, back down) as it reaches the open position."""
    def f(t):
        z = 0.0
        if t_hop <= t < t_hop + 0.32:
            u = (t - t_hop) / 0.32
            z = h * math.sin(math.pi * u) * (1 - 0.4 * u)
        return T(*off(t)) @ T(0, 0, z), True
    tl.custom(name, f)


def ev_add(tl, t, name, kind, strength=0.5, **kw):
    e = dict(t=round(t, 3), name=name, strength=strength, kind=kind); e.update(kw)
    tl.events.append(e)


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
    for nm in ('part_w', 'part_e', 'part_top', 'hdoor'):
        tl.custom(nm, lambda t: (I4, int(t) > 2 and int(t) < len(HOLDS) - (len(os.environ.get('LC_TEST', '').split(';')) if os.environ.get('LC_TEST') else 0) or int(t) >= 17))
    for nm in ('led_strip', 'hb_led_off'):
        tl.custom(nm, hide)
    tl.custom('nflap', lambda t: (M_flap(t), True))
    tl.custom('nled_off', hide)
    sit_w = Actor(MOM, lambda t: dict(LC['lc_sit_write']), lambda t: WOMAN_SIT, floor=0.0, seat=0.47, w=1.0)
    sit_w.animate(tl)
    sit_b = Actor(BOY, lambda t: dict(LC['lc_boy_sit']), lambda t: BOY_SIT, floor=G.MZ1, seat=G.MZ1 + 0.04, w=1.0)
    sit_b.animate(tl)


def build_timeline(tl):
    ev = tl.ev

    def appear(name, t_on, t_off=None):
        tl.custom(name, lambda t: (I4, t >= t_on and (t_off is None or t < t_off)))

    def ride(name, parent, t_on=-1.0):
        tl.custom(name, lambda t: (parent(t)[0], t >= t_on and parent(t)[1]))

    # ================= S1 (0.00-2.70): the closet carcass fills
    tow = tl.drop('cl_tower', -0.06, 0.20, 1.4, 0.04, 1.0, 'none'); ev_add(tl, 0.20, 'tower', 'deep', 1.0)
    for nm, t1, s_ in (('cl_railA1', 0.06, 'tink'), ('cl_railA2', 0.40, 'tink'), ('cl_railB', 0.55, 'tink')):
        tl.fly(nm, t1 - 0.10, t1, (0, -0.5, 0.05), 0.04, 0.5, s_)
    for k in range(8):
        t1 = 0.10 + 0.035 * k
        tl.drop(f'gA1_{k}', t1 - 0.16, t1, 0.35, 0.03, 0.0, 'none'); ev_add(tl, t1, f'gA1_{k}', 'pluck_step', 0.45, note=k)
    for k in range(8):
        t1 = 0.45 + 0.045 * k
        tl.drop(f'gA2_{k}', t1 - 0.14, t1, 0.35, 0.03, 0.0, 'none'); ev_add(tl, t1, f'gA2_{k}', 'pluck_step', 0.4, note=k + 3)
    for k in range(7):
        t1 = 0.62 + 0.06 * k
        tl.drop(f'gB_{k}', t1 - 0.14, t1, 0.35, 0.03, 0.0, 'none'); ev_add(tl, t1, f'gB_{k}', 'pluck_step', 0.45, note=k + 5)
    ev(0.16, 'hang_swish', 0.4, 'swish')
    for k, nm in enumerate(('cl_shC0', 'cl_shC1', 'cl_shD0', 'cl_shD1', 'cl_shD2', 'cl_shD3')):
        t1 = 0.78 + 0.065 * k
        tl.fly(nm, t1 - 0.14, t1, (0, -0.6, 0.0), 0.03, 0.45, 'clack')
    for k, nm in enumerate(('cl_stC00', 'cl_stC01', 'cl_stC10', 'cl_stC11')):
        t1 = 1.25 + 0.08 * k
        tl.drop(nm, t1 - 0.14, t1, 0.30, 0.04, 0.0, 'none'); ev_add(tl, t1, nm, 'pluck_step', 0.45, note=k + 2)
    tl.drop('cl_bskB0', 1.60, 1.74, 0.4, 0.05, 0.5, 'thud')
    tl.drop('cl_bskB1', 1.70, 1.84, 0.4, 0.05, 0.5, 'thud')
    tl.drop('cl_rug', 1.85, 2.00, 0.3, 0.03, 0.3, 'swish')
    for k in range(7):
        t1 = 2.05 + 0.065 * k
        tl.drop(f'cl_tbox{k}', t1 - 0.14, t1, 0.40, 0.04, 0.45, 'thud')

    # ================= S2 (2.95-5.25): shoes, stacks, bags, top boxes, the east end
    tl.drop('cl_shoesh', 2.85, 3.02, 0.6, 0.03, 0.6, 'thud')
    for k in range(5):
        t1 = 3.12 + 0.08 * k
        tl.fly(f'cl_shoes{k}', t1 - 0.14, t1, (0.3, 0, 0.06), 0.04, 0.0, 'none'); ev_add(tl, t1, f'shoes{k}', 'clack', 0.5)
    for k, nm in enumerate(('cl_stD10', 'cl_stD11', 'cl_stD20', 'cl_stD21')):
        t1 = 3.62 + 0.09 * k
        tl.drop(nm, t1 - 0.14, t1, 0.30, 0.04, 0.0, 'none'); ev_add(tl, t1, nm, 'pluck_step', 0.45, note=k + 6)
    for k in range(3):
        t1 = 4.28 + 0.08 * k
        tl.drop(f'cl_bag{k}', t1 - 0.14, t1, 0.30, 0.05, 0.4, 'tick')
    for nm, t1, s in (('cl_hooks', 4.70, 'tink'), ('cl_hat', 4.85, 'boing'), ('cl_bagE', 4.95, 'tick'), ('cl_robe', 5.05, 'swish')):
        tl.drop(nm, t1 - 0.14, t1, 0.30, 0.04, 0.4, s)

    # ================= S3 (5.50-8.20): drawers out full, ottoman
    def drawer_rider(name, off_fn, base=None):
        if base is None:
            tl.custom(name, lambda t: (T(*off_fn(t)), True))
        else:
            tl.custom(name, lambda t: (T(*off_fn(t)) @ base(t)[0], base(t)[1]))

    dr_times = [(5.55, 5.80, 6.55, 6.70), (5.85, 6.10, 6.85, 7.00), (6.15, 6.40, 7.15, 7.30), (6.45, 6.70, 7.40, 7.55)]
    for k, (a, b, c, d) in enumerate(dr_times):
        off = (lambda t, a=a, b=b, c=c, d=d: slide_mv(t, a, b, c, d, (0, -0.40, 0), ease_out=lambda u: eob(u, 1.1)))
        base = lambda t, tow=tow: (tow(t)[0] if t < 0.6 else I4, tow(t)[1])
        drawer_rider(f'cl_dr{k}', off, base)
        hop_ride(tl, f'cl_drc{k}', off, b, 0.06)
        ev(b, f'cl_dr{k}_out', 0.35, 'swish'); ev(d, f'cl_dr{k}_in', 0.6, 'thud')
        ev_add(tl, b + 0.12, f'cl_drc{k}', 'pluck_step', 0.5, note=4 + 2 * k)
    ott = lambda t: slide_mv(t, 7.00, 7.35, 7.80, 7.98, (0, -0.45, 0), ease_out=lambda u: eob(u, 0.9))
    tl.custom('cl_ott', lambda t: (T(*ott(t)), True))
    tl.drop('cl_ottc', 7.30, 7.48, 0.25, 0.05, 0.0, 'none', parent=lambda t: (T(*ott(t)), True))
    ev_add(tl, 7.35, 'ott_roll', 'roll', 0.5); ev(7.48, 'ottc', 0.45, 'clack'); ev(7.98, 'ott_in', 0.8, 'thud')
    ev(7.55, 'ottc2', 0.35, 'clack')

    # ================= S4 (8.40-9.30): the partition and the hidden door
    tl.drop('part_w', 8.38, 8.58, 3.2, 0.015, 0.0, 'none'); ev_add(tl, 8.58, 'part_w', 'deep', 1.0)
    tl.drop('part_e', 8.52, 8.72, 3.2, 0.015, 0.9, 'thud')
    tl.drop('part_top', 8.66, 8.82, 2.0, 0.02, 0.6, 'thud')
    tl.drop('hdoor', 8.80, 9.00, 2.4, 0.0, 0.0, 'none')
    hd_drop = tl.anims['hdoor']
    tl.custom('hdoor', lambda t: (hd_drop(t)[0] @ M_door(t) if t < 9.2 else M_door(t), hd_drop(t)[1]))
    ev_add(tl, 9.00, 'hdoor', 'click', 0.8)
    tl.drop('rug', 9.05, 9.22, 0.35, 0.02, 0.4, 'swish')

    # ================= S5 (9.30-12.00): she walks up, presses, the wall swings open, she is gone
    ev(10.28, 'press', 0.7, 'click')
    ev_add(tl, 10.38, 'door_creak', 'creak', 0.4, dur=0.45)
    ev(10.95, 'door_open', 0.4, 'swish')
    ev(11.30, 'vanish_whoosh', 0.6, 'swish')
    ev(11.70, 'door_shut', 0.8, 'thud'); ev_add(tl, 11.72, 'door_latch', 'click', 0.7)
    ev_add(tl, 11.82, 'gone', 'bwomp', 0.6)

    # ================= S6 (12.25-14.70): the loft frame
    for k in range(3):
        t1 = 12.20 + 0.10 * k
        tl.drop(f'post{k}', t1 - 0.18, t1, 2.4, 0.02, 0.6, 'clank' if k else 'thud')
    tl.fly('beam', 12.62, 12.82, (0, -1.5, 0), 0.0, 0.6, 'clank')
    for k in range(3):
        t1 = 13.00 + 0.15 * k
        tl.fly(f'deck{k}', t1 - 0.20, t1, (1.3, 0, 0.35), 0.12, 0.8, 'thud')
    tl.fly('rail_bed', 13.48, 13.66, (0.6, 0, 0.1), 0.04, 0.5, 'clack')
    tl.fly('rail_land', 13.62, 13.80, (0.6, 0, 0.1), 0.04, 0.5, 'clack')
    tl.drop('rail_bar', 13.80, 13.95, 0.4, 0.02, 0.5, 'tink')
    tl.drop('headboard', 14.02, 14.22, 0.7, 0.03, 0.7, 'thud')
    tl.fly('sconce', 14.30, 14.45, (0.4, 0, 0), 0.03, 0.4, 'tick')
    ride('sconce_on', tl.anims['sconce'], T_ON)
    tl.drop('led_strip', 14.50, 14.62, 0.2, 0.02, 0.3, 'tick')
    ride('led_on', tl.anims['led_strip'], T_ON)
    ride('hb_led', tl.anims['headboard'], T_ON + 0.1)
    hbo = tl.anims['headboard']
    tl.custom('hb_led_off', lambda t: (hbo(t)[0], hbo(t)[1] and t < T_ON + 0.1))
    led_off = tl.anims['led_strip']
    tl.custom('led_strip', lambda t: (led_off(t)[0], led_off(t)[1] and t < T_ON))

    # ================= S7 (14.90-17.70): bed, teddy, lights on
    tl.drop('mattress', 14.96, 15.16, 0.8, 0.04, 0.9, 'thud')
    tl.drop('duvet', 15.30, 15.45, 0.5, 0.03, 0.4, 'swish')
    tl.drop('throw', 15.52, 15.65, 0.4, 0.03, 0.3, 'swish')
    tl.drop('pillow0', 15.70, 15.84, 0.4, 0.06, 0.5, 'thud')
    tl.drop('pillow1', 15.86, 16.00, 0.4, 0.06, 0.4, 'thud')
    tl.drop('pillow2', 15.98, 16.10, 0.4, 0.06, 0.4, 'thud')
    tl.fly('bshelf', 15.95, 16.10, (0.4, 0, 0.05), 0.03, 0.4, 'clack')
    tl.fly('bshelf_bk', 16.40, 16.55, (0.4, 0, 0.05), 0.03, 0.0, 'none'); ev_add(tl, 16.55, 'bshelf_bk', 'riffle', 0.4)
    tl.drop('teddy', 16.18, 16.38, 0.7, 0.18, 0.0, 'none'); ev_add(tl, 16.38, 'teddy', 'boing', 0.7)
    ev(T_ON, 'lights_on', 0.7, 'chime'); ev_add(tl, T_ON + 0.12, 'lights2', 'pluck_step', 0.5, note=10)

    # ================= S8 (17.95-20.45): the desk under the loft
    tl.drop('desk', 18.00, 18.18, 0.7, 0.03, 0.9, 'thud')
    ped = tl.slide('ped', 18.18, 18.38, (0.9, 0, 0), 0.8, 0.7, 'thud')
    for k, (a, b, c, d) in enumerate(((18.45, 18.65, 19.35, 19.50), (18.62, 18.82, 19.50, 19.65))):
        off = (lambda t, a=a, b=b, c=c, d=d: slide_mv(t, a, b, c, d, (0.38, 0, 0), ease_out=lambda u: eob(u, 1.1)))
        tl.custom(f'ped_d{k}', lambda t, off=off: (T(*off(t)) @ ped(t)[0], ped(t)[1]))
        tl.drop(f'ped_c{k}', b - 0.02, b + 0.14, 0.25, 0.05, 0.0, 'none', parent=lambda t, off=off: (T(*off(t)), True))
        ev(b, f'ped_d{k}_out', 0.35, 'swish'); ev(d, f'ped_d{k}_in', 0.6, 'thud')
        ev_add(tl, b + 0.14, f'ped_c{k}', 'pluck_step', 0.45, note=5 + k)
    tl.fly('dsh0', 18.72, 18.86, (0.5, 0, 0.05), 0.03, 0.45, 'clack')
    tl.fly('dsh1', 18.82, 18.96, (0.5, 0, 0.05), 0.03, 0.45, 'clack')
    tl.fly('dbk0', 19.00, 19.14, (0.4, 0, 0.05), 0.04, 0.0, 'none'); ev_add(tl, 19.14, 'dbk0', 'riffle', 0.4)
    tl.fly('dbk1', 19.12, 19.26, (0.4, 0, 0.05), 0.04, 0.0, 'none'); ev_add(tl, 19.26, 'dbk1', 'riffle', 0.4)
    tl.drop('dbox0', 19.24, 19.36, 0.3, 0.04, 0.4, 'tick')
    tl.drop('dbox1', 19.34, 19.46, 0.3, 0.04, 0.4, 'tick')
    tl.drop('dplant', 19.42, 19.54, 0.3, 0.05, 0.35, 'tick')
    tl.drop('dlamp', 19.48, 19.62, 0.4, 0.04, 0.4, 'tick')
    ride('dlamp_on', tl.anims['dlamp'], T_DLAMP); ev_add(tl, T_DLAMP, 'dlamp_on', 'pluck_step', 0.5, note=9)
    tl.drop('laptop', 19.78, 19.90, 0.3, 0.03, 0.5, 'clack')
    tl.drop('mug', 19.88, 20.00, 0.3, 0.05, 0.3, 'clink')
    tl.drop('pens', 19.96, 20.08, 0.3, 0.05, 0.3, 'tink')
    tl.drop('notes', 20.04, 20.16, 0.3, 0.03, 0.3, 'tick')
    tl.slide('chair', 20.05, 20.32, (0.9, 0.2, 0), 0.8, 0.0, 'none'); ev_add(tl, 20.32, 'chair', 'roll', 0.5)

    # ================= S9 (20.65-23.05): the bookcase under the landing; the stair blocks
    tl.drop('bcase', 20.70, 20.88, 1.0, 0.02, 0.9, 'thud')
    for k in range(4):
        t1 = 20.98 + 0.11 * k
        tl.fly(f'bc_bin{k}', t1 - 0.15, t1, (0, 0.45, 0.05), 0.05, 0.0, 'none'); ev_add(tl, t1, f'bc_bin{k}', 'pluck_step', 0.45, note=k)
    tl.fly('bc_bk0', 21.40, 21.55, (0, 0.40, 0.05), 0.04, 0.0, 'none'); ev_add(tl, 21.55, 'bc_bk0', 'riffle', 0.4)
    tl.fly('bc_bk1', 21.55, 21.70, (0, 0.40, 0.05), 0.04, 0.0, 'none'); ev_add(tl, 21.70, 'bc_bk1', 'riffle', 0.4)
    tl.drop('bc_toys', 21.72, 21.88, 0.35, 0.15, 0.0, 'none'); ev_add(tl, 21.88, 'bc_toys', 'boing', 0.4)
    tl.drop('bc_plant', 21.86, 21.98, 0.3, 0.05, 0.35, 'tick')
    stair_fn = {}
    for k in range(1, G.NST + 1):
        t1 = 22.15 + 0.15 * (k - 1)
        stair_fn[k] = tl.fly(f'stair{k}', t1 - 0.20, t1, (0, 1.2, 0.0), 0.10, 0.0, 'none')
        ev_add(tl, t1, f'stair{k}', 'thud', 0.55 + 0.08 * k)
        ev_add(tl, t1 + 0.02, f'stair{k}_n', 'pluck_step', 0.4, note=2 * k - 1)

    # ================= S10 (23.25-28.55): five riser drawers out, fill, close: a rising run
    for k in range(1, G.NST + 1):
        a = 23.45 + 0.95 * (k - 1)
        b, c, d = a + 0.25, a + 0.75, a + 0.92
        off = (lambda t, a=a, b=b, c=c, d=d: slide_mv(t, a, b, c, d, (0.40, 0, 0), ease_out=lambda u: eob(u, 1.1)))
        sf = stair_fn[k]
        tl.custom(f'sdr{k}', lambda t, off=off, sf=sf: (T(*off(t)) @ sf(t)[0], sf(t)[1]))
        hop_ride(tl, f'sdrc{k}', off, b, 0.07)
        ev(b, f'sdr{k}_out', 0.35, 'swish'); ev(d, f'sdr{k}_in', 0.6, 'thud')
        ev_add(tl, b + 0.16, f'sdrc{k}', 'pluck_step', 0.55, note=3 + 2 * k)
    ev_add(tl, 23.70 + 0.95, 'ball_boing', 'boing', 0.4)

    # ================= S11 (28.75-32.75): the boy
    boy_timeline(tl)

    # ================= S12 (32.95-35.65): the nook
    tl.drop('nplat', 32.85, 33.03, 0.6, 0.02, 0.8, 'thud')
    for k in range(2):
        ride(f'npd{k}', tl.anims['nplat'])
    cab = tl.drop('ncab', 33.00, 33.18, 0.7, 0.02, 0.8, 'thud')
    for nm in ('npeg', 'ncab_c', 'nled_off'):
        ride(nm, cab)
    for k in range(3):
        t1 = 33.30 + 0.10 * k
        tl.fly(f'nsh{k}', t1 - 0.15, t1, (-0.6, 0, 0.05), 0.03, 0.45, 'clack')
    tl.fly('nbk0', 33.92, 34.08, (-0.4, 0, 0.05), 0.04, 0.0, 'none'); ev_add(tl, 34.08, 'nbk0', 'riffle', 0.45)
    tl.fly('nbk1', 34.10, 34.26, (-0.4, 0, 0.05), 0.04, 0.0, 'none'); ev_add(tl, 34.26, 'nbk1', 'riffle', 0.45)
    tl.drop('nbox0', 34.30, 34.44, 0.3, 0.04, 0.4, 'tick')
    tl.drop('nplant', 34.42, 34.56, 0.3, 0.05, 0.35, 'tick')
    tl.drop('nbox1', 34.56, 34.70, 0.3, 0.04, 0.45, 'thud')
    tl.drop('nvase', 34.70, 34.84, 0.3, 0.05, 0.4, 'clink')

    # ================= S13 (35.85-38.65): the platform drawers
    plat = tl.anims['nplat']
    for k, (a, b, c, d) in enumerate(((36.05, 36.35, 37.55, 37.72), (36.45, 36.75, 37.85, 38.02))):
        off = (lambda t, a=a, b=b, c=c, d=d: slide_mv(t, a, b, c, d, (-0.38, 0, 0), ease_out=lambda u: eob(u, 1.1)))
        tl.custom(f'npd{k}', lambda t, off=off: (T(*off(t)) @ plat(t)[0], plat(t)[1]))
        tl.drop(f'npdc{k}', b - 0.02, b + 0.16, 0.30, 0.05, 0.0, 'none', parent=lambda t, off=off: (T(*off(t)), True))
        ev(b, f'npd{k}_out', 0.4, 'swish'); ev(d, f'npd{k}_in', 0.7, 'thud')
        ev_add(tl, b + 0.16, f'npdc{k}', 'pluck_step', 0.5, note=5 + 2 * k)
    tl.drop('nstool', 41.05, 41.25, 0.6, 0.10, 0.6, 'thud'); ev_add(tl, 41.28, 'stool_boing', 'boing', 0.35)

    # ================= S14 (38.85-41.85): the fold-down desk (the wow)
    cabf = tl.anims['ncab']
    tl.custom('nflap', lambda t: (M_flap(t) @ cabf(t)[0] if t < 34.0 else M_flap(t), cabf(t)[1]))
    ev(38.80, 'flap_press', 0.6, 'click')
    ev_add(tl, 38.86, 'flap_creak', 'creak', 0.45, dur=1.15)
    ev(40.05, 'flap_down', 0.9, 'thud'); ev_add(tl, 40.07, 'flap_clunk', 'clunk', 0.5)
    ev(T_NLED, 'nled', 0.6, 'chime2')
    nled_off = tl.anims['nled_off']
    tl.custom('nled_off', lambda t: (nled_off(t)[0], nled_off(t)[1] and t < T_NLED))
    appear('nled_on', T_NLED)
    tl.drop('ndesk_c', 40.55, 40.70, 0.30, 0.04, 0.4, 'tick')
    ev_add(tl, 40.85, 'pencil', 'pip', 0.4)

    # ================= S15-S16 (42.05-47.60): she comes back out and sits at the new desk
    mom_timeline(tl)
    ev(41.92, 'door_open2', 0.5, 'click'); ev(42.32, 'door_open2s', 0.35, 'swish')
    ev(43.75, 'door_shut2', 0.6, 'thud'); ev_add(tl, 43.77, 'door_latch2', 'click', 0.6)
    ev(46.10, 'final', 0.5, 'chime2')


MOM_ACTOR = None
BOY_ACTOR = None


def mom_timeline(tl):
    global MOM_ACTOR
    fig = MOM
    w1_pose, w1_at = lc_path(9.30, 10.12, [(2.75, 2.35), (2.35, 2.70), (1.95, 2.86)], fg.walk_pose, 0.66, r=0.10)
    w2_pose, w2_at = lc_path(10.65, 11.30, [(1.95, 2.86), (1.86, 3.40), (1.55, 3.72), (1.30, 3.86)], fg.walk_pose, 0.66, r=0.12)
    w3_pose, w3_at = lc_path(42.20, 44.10, [(1.30, 3.86), (1.70, 3.55), (1.90, 3.10), (2.10, 2.60), (2.50, 2.10), (2.62, 1.92)],
                             fg.walk_pose, 0.66, r=0.12)
    sit = dict(LC['lc_sit_write'])
    write = lambda t: dict(sit, elbow_r=72 + 10 * math.sin(2 * math.pi * 3.0 * (t - 44.9)) * (44.9 <= t <= 45.8))
    pose = fg.track([
        (9.30, w1_pose), (10.12, w1_pose), (10.18, LC['lc_press']), (10.34, LC['lc_press']), (10.55, 'stand'), (10.65, w2_pose),
        (11.30, w2_pose), (11.40, 'stand'),
        (42.10, 'stand'), (42.20, w3_pose), (44.10, w3_pose), (44.20, 'stand'), (44.30, 'stand'), (44.65, sit), (44.90, write),
        (47.60, write)])
    at = lc_track([
        (9.30, w1_at), (10.12, w1_at), (10.12, (1.95, 2.86, 0.0)), (10.65, (1.95, 2.86, 0.0)), (10.65, w2_at), (11.30, w2_at),
        (11.40, (1.30, 3.86, 290.0)), (42.15, (1.30, 3.86, 130.0)), (42.20, w3_at), (44.10, w3_at), (44.25, (2.62, 1.92, 90.0)),
        (44.65, WOMAN_SIT), (47.60, WOMAN_SIT)], yaw_index=2)
    w = lc_track([(44.30, 0.0), (44.65, 1.0)])
    MOM_ACTOR = Actor(fig, pose, at, floor=0.0, seat=0.47, w=w, visible=lambda t: (9.25 <= t < 11.80) or t >= 41.92)
    MOM_ACTOR.animate(tl)
    for k in range(3):
        tl.ev(9.55 + 0.25 * k, f'step{k}', 0.15, 'tick')
    tl.ev(44.65, 'sit', 0.4, 'thud')


def boy_timeline(tl):
    global BOY_ACTOR
    fig = BOY
    wk_pose, wk_at = lc_path(28.75, 29.75, [(2.95, 0.95), (2.80, 0.62), (2.64, 0.32)], fg.walk_pose, 0.45, r=0.10)
    # climbing: tread centres and heights
    steps = [(29.75, 2.64, 0.0)] + [(29.75 + 0.30 * k, G.SX1 + G.TR / 2 - G.TR * k, G.RS * k) for k in range(1, 6)] + [(31.55, 0.78, G.LZ1)]
    su, sm = fg.pose_of('step_up'), fg.mirror('step_up')
    for q in (su, sm):
        q['sh_l'], q['sh_r'] = 30, 30

    def climb_i(t):
        for i in range(len(steps) - 1):
            if t < steps[i + 1][0]:
                return i, (t - steps[i][0]) / (steps[i + 1][0] - steps[i][0])
        return len(steps) - 2, 1.0

    def climb_pose(t):
        i, u = climb_i(t)
        lift = su if i % 2 == 0 else sm
        return fg.lerp_pose('stand', lift, math.sin(math.pi * c01(u)))

    def climb_at(t):
        i, u = climb_i(t)
        x = steps[i][1] + (steps[i + 1][1] - steps[i][1]) * smooth(u)
        return (x, 0.32, 270.0)

    def climb_floor(t):
        i, u = climb_i(t)
        return steps[i][2] + (steps[i + 1][2] - steps[i][2]) * smooth((u - 0.25) / 0.5)
    cr_pose, cr_at = lc_path(31.60, 32.40, [(0.78, 0.32), (0.55, 0.90), (0.45, 1.60), (BOY_SIT[0] + 0.02, BOY_SIT[1])], lc_crouch_walk, 0.32, r=0.1)
    cr_floor = lambda t: G.LZ1 + (G.MZ1 - G.LZ1) * smooth((cr_at(t)[1] - 1.05) / 0.25)
    sitp = dict(LC['lc_boy_sit'])
    pose = fg.track([
        (28.75, wk_pose), (29.75, wk_pose), (29.75, climb_pose), (31.55, climb_pose), (31.60, LC['lc_crawl']), (31.62, cr_pose),
        (32.40, cr_pose), (32.75, sitp), (45.70, sitp), (45.95, LC['lc_wave']), (46.25, LC['lc_wave2']), (46.55, LC['lc_wave']), (46.85, LC['lc_wave2']), (47.15, sitp)])
    at = lc_track([(28.75, wk_at), (29.75, wk_at), (29.75, climb_at), (31.55, climb_at), (31.60, cr_at), (32.40, cr_at),
                   (32.75, BOY_SIT)], yaw_index=2)
    floor = lc_track([(29.75, 0.0), (29.75, climb_floor), (31.55, climb_floor), (31.60, cr_floor), (32.40, cr_floor), (32.41, G.MZ1)])
    w = lc_track([(32.40, 0.0), (32.75, 1.0)])
    BOY_ACTOR = Actor(fig, pose, at, floor=floor, seat=G.MZ1 + 0.04, w=w, visible=lambda t: t >= 28.75)
    BOY_ACTOR.animate(tl)
    for k in range(1, 6):
        tl.ev(steps[k][0], f'boy_step{k}', 0.3, 'clack')
    tl.ev(31.55, 'boy_land', 0.35, 'thud')
    ev_add(tl, 32.75, 'boy_sit', 'boing', 0.5)


def music_cfg():
    return dict(bpm=120, MUSIC=dict(drop_at=0, chords=[[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62]],
                                    roots=[45, 41, 43, 40], pluck_bars=[0, 1], riser=False, hush=[[10.20, 11.90]]))


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(out, exist_ok=True)
    build()
    rk.write_scene(os.path.join(out, 'scene.bin'))
    timeline().export(DUR, camera, lights, out)
    json.dump(music_cfg(), open(os.path.join(out, 'music.json'), 'w'))
