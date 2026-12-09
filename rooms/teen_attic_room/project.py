"""The Teenager's Hidden Attic Room (plan L2, see PLAN.md): a 16.8 m² white attic under a 45-degree roof builds around a
teenager in heather lilac. One knee-wall bay of drawers swings 90 degrees into the room onto a bright den in the eaves.
Her little brother searches three drawers while she freezes 50 cm away behind the same panel. No on-screen text.

    ROOM_REST=1 python3 ../../pipeline/run.py project.py <workdir> probe 0.5,1.5,...,18.5      # finished room, stations
    ROOM_REST=1 ROOM_END=1 ...                                                                 # stations at their end pose
    python3 ../../pipeline/run.py project.py <workdir> preview                                 # code-renderer preview
    /root/bpyenv/bin/python ../../pipeline/blender_render.py project.py <outdir> ...           # photo-real frames

Units: metres. x = east, y = north, z = up. Geometry lives in attic_geo.py; this file holds the figures, the
choreography, the camera, the light slots and the sound.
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
import attic_geo as G

REST = os.environ.get('ROOM_REST') == '1'
REST_END = os.environ.get('ROOM_END') == '1'
FPS = 25
DUR = 19.0 if REST else 46.0
SQ = G.SQ
I4 = np.eye(4)
CAPTIONS = []                                        # no on-screen text


# ------------------------------------------------------------------------------------------- figures
class AttTeen(fg.Figure):
    """The teen plus a bun (up and back on the head), built into the head segment's mesh."""
    def _meshes(self):
        out = super()._meshes(); p = self.p; hx, hy, hz = p['head']
        bun = rk.ellipsoid((0.0, -0.8 * hy, p['neck'] + 1.15 * hz), (0.045, 0.045, 0.045), 12)
        out['head'] = (np.concatenate([out['head'][0], bun[0]]), np.concatenate([out['head'][1], bun[1]]))
        return out


ATT_DEN_SIT = dict(hip_l=140, hip_r=140, knee_l=120, knee_r=120, ankle_l=-20, ankle_r=-20, spine=8, neck=10,
                   spine_side=-18, sh_l=62, sh_r=62, sh_l_out=10, sh_r_out=10, elbow_l=34, elbow_r=34)
ATT_PEEK = dict(hip_l=12, hip_r=12, knee_l=140, knee_r=140, ankle_l=-45, ankle_r=-45, spine=65, neck=-30,
                sh_l=115, sh_r=105, sh_l_out=12, sh_r_out=12, elbow_l=70, elbow_r=80)
ATT = dict(
    att_den_sit=ATT_DEN_SIT,
    att_hide=dict(hip_l=140, hip_r=140, knee_l=120, knee_r=120, ankle_l=-20, ankle_r=-20, spine=-2, neck=0,
                  spine_side=-24, sh_l=60, sh_l_out=20, elbow_l=130, sh_r=70, sh_r_out=40, elbow_r=130),
    att_gasp=dict(ATT_DEN_SIT, sh_r=70, sh_r_out=40, elbow_r=130),
    att_listen=dict(spine_side=26, spine=4, neck=4, hip_l_out=8, sh_l_out=14, elbow_l=20, sh_r=60, sh_r_out=15,
                    elbow_r=115),
    att_press=dict(sh_r=80, sh_r_out=4, elbow_r=10, sh_l_out=6, elbow_l=10, spine=14, neck=4),
    att_duck=dict(hip_l=75, hip_r=75, knee_l=85, knee_r=85, ankle_l=8, ankle_r=8, spine=42, neck=-12,
                  sh_l=35, sh_r=35, elbow_l=30, elbow_r=30),
    att_peek=ATT_PEEK,
    att_peek_far=dict(ATT_PEEK, spine=85, neck=-50),
    att_pull_low=dict(fg.POSES['crouch'], sh_l=70, sh_r=70, sh_l_out=6, sh_r_out=6, elbow_l=15, elbow_r=15),
    att_pull_mid=dict(sh_r=55, sh_r_out=8, elbow_r=15, sh_l=20, elbow_l=20, spine=18, neck=14,
                      hip_l=8, hip_r=8, knee_l=10, knee_r=10),
    att_peer=dict(spine=32, neck=28, sh_l=35, sh_r=35, elbow_l=40, elbow_r=40, hip_l=12, hip_r=12),
    att_flinch=dict(spine=-12, neck=-15, sh_l=40, sh_r=40, sh_l_out=25, sh_r_out=25, elbow_l=70, elbow_r=70),
    att_shrug=dict(sh_l=25, sh_r=25, sh_l_out=38, sh_r_out=38, elbow_l=75, elbow_r=75, spine=-4, neck=-8),
    att_sketch=dict(fg.POSES['sit_desk'], sh_l=55, sh_r=60, elbow_l=95, elbow_r=90, neck=22),
    att_phones=dict(ATT_DEN_SIT, sh_l=130, sh_r=130, sh_l_out=35, sh_r_out=35, elbow_l=110, elbow_r=110),
    att_climb_out=dict(sh_l=60, sh_r=60, sh_l_out=10, sh_r_out=10, elbow_l=30, elbow_r=30, spine=20, neck=-10),
)


def att_trap(t, t0, t1, r=0.12):
    """Time warp: constant speed between t0 + r and t1 - r, eased in and out over r s at the ends only."""
    Tt = t1 - t0; r = min(r, Tt / 2.01); k = Tt / (Tt - r); x = min(max(t - t0, 0.0), Tt)
    if x < r:
        return t0 + k * x * x / (2 * r)
    if x > Tt - r:
        return t1 - k * (Tt - x) ** 2 / (2 * r)
    return t0 + k * (x - r / 2)


def att_path(t0, t1, pts, gait, stride, r=0.12):
    """Walk through pts [(x, y), ...] at constant speed (key times by length) between t0 and t1.
    Returns (pose_fn, at_fn); yaw follows the travel direction; legs cycle with distance."""
    P = np.array(pts, float)
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    cum = np.concatenate([[0.0], np.cumsum(seg)])
    ts = t0 + (t1 - t0) * cum / cum[-1]

    def pos(t):
        w = att_trap(t, t0, t1, r)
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


def att_run_pose(phase, amount=1.0):
    a = 2 * math.pi * phase; p = {'spine': 14.0, 'neck': -6.0, 'spine_twist': 6.0 * math.sin(a)}
    for side, aa in (('r', a), ('l', a + math.pi)):
        s = math.sin(aa); hip = 38 * s; knee = 12 + 83 * max(0.0, math.cos(aa + 0.5)) ** 1.2
        p[f'hip_{side}'], p[f'knee_{side}'] = hip, knee
        p[f'ankle_{side}'] = fg._gait_foot(math.degrees(aa) - 90) - (hip - knee)
        p[f'sh_{side}'], p[f'sh_{side}_out'], p[f'elbow_{side}'] = -40 * s, 8.0, 85.0
    return fg.lerp_pose('stand', p, fg.c01(amount))


def att_jog_pose(phase, amount=1.0):
    return att_run_pose(phase, 0.6 * amount)


def att_crouch_walk(phase, amount=1.0):
    w, s, q = fg.walk_pose(phase), fg.pose_of('stand'), dict(ATT['att_duck'])
    for k in ('hip_l', 'hip_r', 'knee_l', 'knee_r', 'ankle_l', 'ankle_r'):
        q[k] = q.get(k, 0.0) + 0.6 * amount * (w.get(k, 0.0) - s.get(k, 0.0))
    return q


def att_climb(t0, period, arms=True):
    """Climbing: alternate step_up and its mirror every `period` s, arms reaching for the floor edge."""
    a, b = fg.pose_of('step_up'), fg.mirror('step_up')

    def f(t):
        u = 0.5 - 0.5 * math.cos(math.pi * (t - t0) / period)
        q = fg.lerp_pose(a, b, u)
        if arms:
            for k, v in ATT['att_climb_out'].items():
                if k.startswith('sh') or k.startswith('elbow'):
                    q[k] = v + (8 * math.sin(math.pi * (t - t0) / period) * (1 if k.endswith('_l') else -1) if k.startswith('sh_') and not k.endswith('out') else 0)
        return q
    return f


def att_track(keys, ease=smooth, yaw_index=None):
    """keys [(t, value)], value a number, tuple or function of t; eased between keys, held outside.
    yaw_index: index in a tuple value that is an angle in degrees (blended the short way round)."""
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


def att_overlay(base, acts):
    """acts [(t0, t1, pose_or_fn, blend)]: overlay poses on base(t), blended in and out over `blend` s."""
    def f(t):
        p = base(t)
        for (t0, t1, q, bl) in acts:
            if t0 - bl <= t <= t1 + bl:
                w = smooth(c01((t - (t0 - bl)) / bl)) if t < t0 else (1 - smooth(c01((t - t1) / bl)) if t > t1 else 1.0)
                qq = q(t) if callable(q) else q
                p = fg.lerp_pose(p, qq, w)
        return p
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

    def seg(self, t, s):
        return self.state(t)[2][s]

    def animate(self, tl):
        self.fig.animate(tl, pose=lambda t: self.state(t)[0], M=lambda t: self.state(t)[1], visible=self.visible)


TEEN = None
KID = None
ITEMS = []


def build():
    rng = np.random.default_rng(17)
    global TEEN, KID, ITEMS
    ITEMS = G.build_all(rng)
    rk.add('clock', rk.box(-2.0, -2.0, -2.9, -1.99, -1.99, -2.89), 'studio')        # carries t to lights()
    TEEN = AttTeen('teen', 'teen', mat='fig_lilac').build('stand', at=(3.0, 2.0, 180))
    rk.mat('att_peach', col=rk.srgb(226, 176, 150), rough=0.48, f0=0.04)
    KID = fg.Figure('kid', 'child', mat='att_peach').build('stand', at=(4.0, 2.0, 180))


# ------------------------------------------------------------------------------------------- camera
def P(x, y, z, yaw, pitch):
    return dict(pos=(x, y, z), yaw=yaw, pitch=pitch)


F1 = P(3.95, 3.85, 0.38, 201.0, 12.0)
S12_LOCK = P(1.611, -3.20, 1.00, 0, 0)
S14_JOIN = P(3.25, 2.30, 1.10, 356, -8)
HOLDS = [  # (t0, t1, (start, end), (vfov0, vfov1))
    (0.00, 3.00, (F1, P(3.80, 3.40, 1.30, 220, 0)), (80, 74)),                                # S1
    (3.00, 5.90, (P(2.85, 3.60, 1.80, 272, -36), P(2.80, 2.70, 1.72, 266, -36)), (72, 72)),   # S2
    (6.20, 8.80, (P(3.90, 2.70, 1.75, 195, -30), P(4.40, 1.75, 1.80, 194, -38)), (74, 68)),   # S3
    (9.10, 11.70, (P(3.55, 2.25, 1.85, 128, -34), P(4.05, 1.60, 1.80, 106, -36)), (68, 64)),  # S4
    (12.00, 14.60, (P(3.30, 1.75, 0.85, 58, -14), P(3.55, 2.40, 1.75, 85, -40)), (70, 66)),   # S5
    (14.90, 17.50, (P(3.30, 0.90, 1.20, 2, 4), P(3.00, 1.25, 1.30, 352, 6)), (72, 72)),       # S6
    (17.80, 20.25, (P(4.45, 0.25, 1.85, 312, -25), P(4.30, 0.35, 1.78, 322, -23)), (78, 78)),  # S7
    (20.25, 23.00, (P(3.10, 1.70, 2.78, 220, -52), P(2.80, 2.15, 2.55, 200, -54)), (66, 66)), # S8
    (23.00, 24.70, (P(1.70, -2.80, 1.25, 0, -4), P(1.45, -2.00, 0.95, 2, -2)), (62, 58)),     # S9 section
    (24.70, 27.35, (P(2.75, 2.35, 0.95, 48, -6), P(3.05, 2.10, 0.95, 76, -8)), (70, 70)),     # S10
    (27.65, 29.05, (P(3.00, 2.80, 1.40, 110, -15), P(3.30, 2.55, 1.30, 136, -13)), (70, 70)), # S11
    (29.05, 30.75, (P(2.10, -4.30, 1.15, 354, -2), S12_LOCK), (48, 40)),                      # S12a section
    (30.75, 32.35, (S12_LOCK, P(1.611, -2.90, 1.00, 0, 0)), (40, 38)),                        # S12b section, lock
    (32.35, 33.65, (P(3.75, 1.15, 0.95, 256, -10), P(3.50, 1.45, 1.00, 266, -10)), (66, 66)), # S13
    (33.95, 35.40, (P(3.10, 0.85, 1.65, 0, -16), S14_JOIN), (74, 74)),                        # S14a
    (35.40, 37.10, (S14_JOIN, P(3.00, 2.85, 1.85, 338, 30)), (74, 76)),                       # S14b
    (37.10, 39.90, (P(0.55, -1.85, 0.88, 19, 2), P(1.15, -0.95, 0.62, 0, 6)), (64, 60)),      # S15 section
    (39.90, 42.40, (P(3.30, 2.45, 1.20, 221, -8), P(3.05, 2.15, 1.10, 225, -8)), (62, 62)),   # S16
    (42.70, 46.00, (P(4.30, 1.70, 1.50, 262, -12), F1), (72, 80)),                             # S17
]
SECTION = [(23.00, 24.70), (29.05, 32.35), (37.10, 39.90)]
SECTION_ST = {8, 11, 12, 16}


def in_section(t):
    if REST:
        return min(len(HOLDS) - 1, int(t)) in SECTION_ST
    return any(a <= t < b for a, b in SECTION)


def hold_camera_v(holds, lift=2.0, final_lift=4.0, rest=False):
    """camkit.hold_camera plus a per-station vfov that glides in a hold and follows the swing's ease."""
    if rest:
        def cam_rest(t):
            i = min(len(holds) - 1, int(t))
            c = dict(holds[i][2][1 if REST_END else 0]); c['vfov'] = holds[i][3][1 if REST_END else 0]
            return c
        return cam_rest
    base = ck.hold_camera([h[:3] for h in holds], vfov=70.0, lift=lift, final_lift=final_lift, rest=False)

    def vfov(t):
        for i, (t0, t1, st, (v0, v1)) in enumerate(holds):
            if t < t1 or i == len(holds) - 1:
                return v0 + (v1 - v0) * min(1.0, max(0.0, (t - t0) / (t1 - t0)))
            n0 = holds[i + 1][0]
            if t < n0:
                u = (t - t1) / (n0 - t1)
                w = 1 - (1 - u) ** 3 if i + 1 == len(holds) - 1 else smooth(u)
                return v1 + (holds[i + 1][3][0] - v1) * w
        return holds[-1][3][1]

    def camera(t):
        c = base(t); c['vfov'] = vfov(t); return c
    return camera


camera = hold_camera_v(HOLDS, rest=REST)


# ------------------------------------------------------------------------------------------- lights (fixed slots)
SUN_DIR = np.array([0.15, 0.80, -0.58]) / np.linalg.norm([0.15, 0.80, -0.58])
LSKY = (11.0, 11.6, 12.6)
LSUN = (70000.0, 66000.0, 59000.0)
LROOF = (9.0, 9.6, 10.6)
LDEN = (46.0, 46.0, 46.0)
LDENFILL = (3.0, 3.1, 3.3)
LKEY = (5.0, 5.0, 5.1)
LFILL = (1.9, 1.86, 1.80)
LSHAFT = (2.6, 2.6, 2.7)
LLED = (22.0, 22.0, 21.0)
LCOLL = (18.0, 18.0, 17.0)
LLAMP = (150.0, 140.0, 124.0)
LNICHE = (110.0, 103.0, 91.0)
LEAST = (4.0, 4.0, 4.1)
T_LED = dict(p=36.50, ridge=36.625, hb=36.75, desk=36.875, niche=37.00)
ROW_T = [35.50 + 0.125 * k for k in range(8)]


def day(t):
    return 1.0 - 0.12 * smooth((t - 35.40) / 0.80)


def roof_light(side, y0, y1, u0, u1, Lr):
    x, z = G.uw(u0, 0.31)
    c, eu, ev = np.array([x, y0, z]), np.array([0, y1 - y0, 0]), (u1 - u0) * np.array([SQ, 0, SQ])
    if side == 'e':
        c = np.array([G.XE - x, G.L - y0, z]); eu = -eu; ev = np.array([-ev[0], 0, ev[2]])
    return rect_light(tuple(c), tuple(eu), tuple(ev), Lr, always=1)


def lights(mats4, vis):
    t = float(mats4['clock'][0, 3]) if 'clock' in mats4 else 0.0
    sec = not vis.get('south_skin', 1)
    off = (0.0, 0.0, 0.0)
    dy = day(t) if not REST else 1.0
    k = lambda L, f: tuple(v * f for v in L)
    Ls = []
    Ls.append(rect_light((3.25, -0.16, 0.90), (0, 0, 1.50), (0.90, 0, 0), k(LSKY, dy), always=1))           # 0 south sky (+y)
    sun = spot_rect((3.52, -0.96, 2.35), tuple(SUN_DIR), 0.06, off if sec else k(LSUN, dy), 0.0)
    sun[17] = 1
    Ls.append(sun)                                                                                           # 1 sun
    for side in ('w', 'e'):                                                                                  # 2-5 roof windows
        for (y0, y1) in G.WIN_W:
            Ls.append(roof_light(side, y0, y1, *G.U_WIN, k(LROOF, dy)))
    Ls.append(roof_light('w', G.DEN_WIN[0], G.DEN_WIN[1], G.DEN_WIN[2], G.DEN_WIN[3], k(LROOF, dy)))        # 6 den window
    x, z = G.uw(0.45, -0.013)
    Ls.append(rect_light((x, 0.12, z), (0, 1.0, 0), tuple(0.60 * np.array([SQ, 0, SQ])), LDEN))             # 7 den panel
    Ls.append(rect_light((1.44, 0.10, 1.30), (0, 0, 0.10), (0, 1.95, 0), LDENFILL))                           # 8 den fill (-x)
    Ls.append(rect_light((-0.5, -4.0, 0.2), (0, 0, 2.6), (4.5, 0, 0), LKEY if sec else off))                  # 9 studio key
    Ls.append(rect_light((3.35, 4.29, 1.15), (1.20, 0, 0), (0, 0, 1.05), LFILL))                              # 10 room fill (-y)
    Ls.append(rect_light((3.40, 3.20, -1.20), (0.60, 0, 0), (0, 1.0, 0), LSHAFT))                             # 11 shaft (+z)
    on = lambda tt, ramp=0.06: smooth((t - tt) / ramp) if not REST else 0.0
    for side in ('w', 'e'):                                                                                  # 12-15 purlin LEDs
        for (u0, u1) in ((2.75, 2.87), (4.68, 4.80)):
            x, z = G.uw(u0 + 0.02, -0.143)
            c, eu, ev = np.array([x, 0.10, z]), np.array([0, 4.10, 0]), (u1 - u0 - 0.04) * np.array([SQ, 0, SQ])
            if side == 'e':
                c = np.array([G.XE - x, G.L - 0.10, z]); eu = -eu; ev = np.array([-ev[0], 0, ev[2]])
            Ls.append(rect_light(tuple(c), tuple(eu), tuple(ev), k(LLED, on(T_LED['p']))))
    Ls.append(rect_light((3.665, 0.10, 3.475), (0, 4.10, 0), (0.07, 0, 0), k(LLED, on(T_LED['ridge']))))      # 16 ridge
    Ls.append(sphere_light((2.99, 0.255, 1.155), 0.02, k(LLAMP, on(T_LED['desk']))))                          # 17 desk lamp
    Ls.append(sphere_light((5.10, 4.20, 1.29), 0.02, k(LLAMP, on(T_LED['hb']))))                              # 18 headboard
    r1 = sum(on(ROW_T[j]) for j in range(4)) / 4; r2 = sum(on(ROW_T[j]) for j in range(4, 8)) / 4
    Ls.append(rect_light((1.82, 4.05, 0.628), (0, 0.22, 0), (1.44, 0, 0), k(LCOLL, r1)))                      # 19 rows 1-4 (-z)
    Ls.append(rect_light((2.42, 4.05, 2.028), (0, 0.22, 0), (0.84, 0, 0), k(LCOLL, r2)))                      # 20 rows 5-8 (-z)
    Ls.append(sphere_light((5.725, 1.46, 1.09), 0.02, k(LNICHE, on(T_LED['niche']))))                         # 21 niche lamp
    Ls.append(rect_light((4.75, 0.10, 1.70), (0, 1.55, 0), (0.85, 0, 0), LEAST))                              # 22 east eaves fill (-z)
    return Ls


SKY_MATS = [f'sky{k}' for k in range(6)] + ['skyline', 'skyp']
BLENDER = dict(
    exposure=-0.85,
    shutter=0.3,
    persistent=False,
    look='AgX - Medium High Contrast',
    separate=SKY_MATS,
    fill_lights=[8, 9, 10, 11, 22],
    wood_scale=(55.0, 1.6),
)


# ------------------------------------------------------------------------------------------- motion helpers
def smoother(u):
    u = c01(u)
    return u * u * u * (u * (6 * u - 15) + 10)


def w1_angle(t):
    """W1's swing in degrees (positive = open, clockwise seen from above)."""
    def settle(tau, amp):
        return amp * math.exp(-tau / 0.05) * math.sin(math.pi * tau / 0.10) if tau > 0 else 0.0
    if t < 0.40:
        return 0.0
    if t < 0.52:
        return 25.0 * eoc((t - 0.40) / 0.12)
    if t < 0.72:
        return 25.0 + 0.8 * math.sin(2 * math.pi * (t - 0.52) / 0.2)
    if t < 0.82:
        u = (t - 0.72) / 0.10
        return 25.0 * (1 - u * u)
    if t < 20.88:
        return -abs(settle(t - 0.82, 1.2))
    if t < 20.98:
        return -0.46 * smooth((t - 20.88) / 0.10)
    if t < 21.15:
        return -0.46
    if t < 22.45:
        u = (t - 21.15) / 1.30
        return -0.46 + 91.96 * smoother(u)
    if t < 22.60:
        return 91.5 - 1.5 * smooth((t - 22.45) / 0.15)
    if t < 23.05:
        return 90.0
    if t < 23.75:
        return 90.0 * (1 - smoother((t - 23.05) / 0.70))
    if t < 40.10:
        return -abs(settle(t - 23.75, 0.8))
    if t < 40.50:
        return 40.0 * eoc((t - 40.10) / 0.40)
    if t < 41.65:
        return 40.0
    if t < 42.05:
        u = (t - 41.65) / 0.40
        return 40.0 * (1 - smoother(u))
    if t < 45.20:
        return -abs(settle(t - 42.05, 0.8))
    if t < 45.30:
        return 8.0 * eoc((t - 45.20) / 0.10)
    if t < 45.45:
        u = (t - 45.30) / 0.15
        return 8.0 * (1 - u * u)
    return -abs(settle(t - 45.45, 0.6))


def M_w1(t):
    return about((G.W1_HINGE[0], G.W1_HINGE[1], 0.0), R('z', -math.radians(w1_angle(t))))


def lid_angle(t):
    """Hatch lid angle in degrees (open = up)."""
    if t < 14.95:
        return 0.0
    if t < 15.15:
        return 88.0 * eob((t - 14.95) / 0.20, 0.6)
    if t < 17.00:
        return 88.0
    if t < 17.25:
        u = (t - 17.00) / 0.25
        return 88.0 * (1 - u * u)
    for (tb, a) in ((19.375, 12.0), (19.75, 25.0)):
        if tb - 0.08 <= t < tb + 0.15:
            if t < tb:
                return a * eoc((t - tb + 0.08) / 0.08)
            return a * (1 - smooth((t - tb) / 0.15))
    if t < 24.15:
        return 0.0
    if t < 24.45:
        return 88.0 * eob((t - 24.15) / 0.30, 0.5)
    if t < 35.15:
        return 88.0
    if t < 35.35:
        u = (t - 35.15) / 0.20
        return 88.0 * (1 - u * u)
    return 0.0


def M_lid(t):
    return about((0.0, 4.25, 0.0), R('x', -math.radians(lid_angle(t))))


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


# ------------------------------------------------------------------------------------------- timeline
def timeline():
    tl = Timeline(rk, FPS)
    tl.custom('clock', lambda t: (T(t, 0, 0), False))
    hidden = lambda t: (I4, False)
    on_pieces = (['ridge_led', 'dlamp_on', 'hb_lamp_on', 'niche_on'] + [f'purlin{j}{s}_led' for j in (1, 2) for s in 'we']
                 + [f'shelf{k}_led' for k in range(8)])
    sky_pieces = [f'skyp{i}' for i in range(5)] + ['backdrop_n']
    if REST:
        for nm in on_pieces + list(TEEN.pieces) + list(KID.pieces):
            tl.custom(nm, hidden)
        tl.custom('south_skin', lambda t: (I4, not in_section(t)))
        for nm in sky_pieces:
            tl.custom(nm, lambda t: (I4, not in_section(t)))
        tl.custom('w1_hairline', lambda t: (I4, True))
        return tl
    build_timeline(tl, on_pieces, sky_pieces)
    return tl


def ev_add(tl, t, name, kind, strength=0.5, **kw):
    e = dict(t=round(t, 3), name=name, strength=strength, kind=kind); e.update(kw)
    tl.events.append(e)


def build_timeline(tl, on_pieces, sky_pieces):
    ev = tl.ev
    cen = tl.cen

    def appear(name, t_on, t_off=None):
        tl.custom(name, lambda t: (I4, t >= t_on and (t_off is None or t < t_off)))

    def follow(name, fn, t_on=-1.0, t_off=None):
        tl.custom(name, lambda t: (fn(t), t >= t_on and (t_off is None or t < t_off)))

    # ---- section toggles (only on hard cuts)
    tl.custom('south_skin', lambda t: (I4, not in_section(t)))
    for nm in sky_pieces:
        tl.custom(nm, lambda t: (I4, not in_section(t)))

    # ---- S1: planks, ridge, purlins, the twitch, books, rug
    for i in range(1, 7):
        land = 0.20 + 0.25 * (i - 1)
        tl.drop(f'planks{i}', land - 0.20, land, 0.5, 0.04, 0.9 if i == 1 else 0.55, 'thud' if i == 1 else 'clack')

    def slide_y(name_list, t0, t1, dist):
        def f(t):
            if t < t0:
                return I4, False
            u = (t - t0) / (t1 - t0)
            if u < 1:
                return T(0, dist * (1 - eoc(u)), 0), True
            tau = t - t1
            return T(0, -0.012 * math.exp(-tau / 0.06) * math.sin(math.pi * tau / 0.12), 0), True
        for nm in name_list:
            tl.custom(nm, f)
    slide_y(['ridge', 'ridge_led_off'], 0.30, 1.00, 3.5)
    ev_add(tl, 1.00, 'ridge_scrape', 'scrape', 0.6, len=0.7); ev(1.00, 'ridge', 0.8, 'clunk')
    for k, (nm, tland) in enumerate((('purlin2w', 1.125), ('purlin2e', 1.25), ('purlin1w', 1.375), ('purlin1e', 1.50))):
        slide_y([nm, nm + '_led_off'], tland - 0.35, tland, 3.0)
        ev(tland, nm, 0.5, 'tick')
    ev(0.40, 'w1_twitch', 0.25, 'swish')
    ev_add(tl, 0.81, 'w1_latch', 'att_latch', 0.8)

    # W1 group: the bay, its drawer d2 (socks), the coiled sock, the headphones (until 37.75)
    tl.custom('w1_car', lambda t: (M_w1(t), True))
    d2off = lambda t: slide_mv(t, 30.00, 30.20, 30.62, 30.75, (0.22, 0, 0))
    tl.custom('w1_d2', lambda t: (M_w1(t) @ T(*d2off(t)), True))
    tl.custom('w1_socks', lambda t: (M_w1(t) @ T(*d2off(t)), True))

    def sock(t):
        z = 0.0
        if 30.30 <= t < 30.75:
            if t < 30.42:
                z = 0.40 * eob((t - 30.30) / 0.12, 1.2)
            elif t < 30.52:
                z = 0.40 + 0.03 * math.sin(2 * math.pi * (t - 30.42) / 0.1)
            else:
                z = 0.40 * (1 - smooth((t - 30.52) / 0.18))
        sc = 1.0 + 1.4 * z                                   # the coil stretches as it springs
        piv = (1.65, 0.59, 0.437)
        return M_w1(t) @ T(*d2off(t)) @ T(0, 0, z * 0.55) @ about(piv, S(1, 1, sc)), True
    tl.custom('w1_sock', sock)
    tl.custom('w1_hairline', lambda t: (I4, abs(w1_angle(t)) < 0.5))

    # W2 books fly in cubby by cubby
    for k in range(9):
        tland = 2.05 + k * 0.0875
        tl.fly(f'w2bk{k}', tland - 0.16, tland, (0.55, 0, 0.06), 0.05, 0.35, 'none')
        ev_add(tl, tland, f'w2bk{k}', 'pluck_step', 0.5, note=k)
    ev_add(tl, 2.25, 'w2_riffle', 'riffle', 0.4)
    for k in range(4):
        tl.drop(f'rug{k}', 1.50 + 0.09 * k, 1.66 + 0.09 * k, 0.55, 0.03, 0.45, 'thud' if k == 0 else 'tick')
    ev(1.66, 'rug_swish', 0.3, 'swish')

    # ---- S2: W4 and W3 drawers
    def drawer(name, t0, t1, t2, t3, contents=(), fills=(), dist=0.22, sound=True):
        off = lambda t: slide_mv(t, t0, t1, t2, t3, (dist, 0, 0), ease_out=lambda u: eob(u, 1.2))
        tl.custom(name, lambda t: (T(*off(t)), True))
        if sound:
            ev(t1, name + '_out', 0.35, 'swish'); ev(t3, name + '_in', 0.6, 'thud')
        return off
    o = drawer('w4_d2', 3.02, 3.25, 5.45, 5.60)
    for i in range(8):
        tland = 3.20 + i * (0.375 / 7)
        tl.drop(f'tee{i}', tland - 0.14, tland, 0.35, 0.05, 0.3, 'none', parent=lambda t, o=o: (T(*o(t)), True))
        ev_add(tl, tland, f'tee{i}', 'pluck_step', 0.4, note=i)
    o = drawer('w4_d3', 3.40, 3.62, 5.55, 5.70)
    for i in range(5):
        tland = 3.66 + i * 0.05
        tl.drop(f'jeans{i}', tland - 0.14, tland, 0.35, 0.05, 0.4, 'tick', parent=lambda t, o=o: (T(*o(t)), True))
    o1 = drawer('w3_d1', 4.40, 4.60, 5.65, 5.80)
    tl.drop('w3_c1', 4.62, 4.85, 0.35, 0.04, 0.4, 'tink', parent=lambda t: (T(*o1(t)), True))
    ev(4.72, 'mk2', 0.3, 'tink'); ev(4.79, 'mk3', 0.3, 'tink')
    o2 = drawer('w3_d2', 4.70, 4.95, 5.65, 5.80, sound=False)
    ev(4.95, 'w3_d2_out', 0.35, 'swish')
    tl.drop('w3_c2', 4.87, 5.10, 0.35, 0.04, 0.5, 'clack', parent=lambda t: (T(*o2(t)), True))
    ev(4.98, 'g2', 0.4, 'clack'); ev(5.04, 'g3', 0.4, 'clack')
    o3 = drawer('w3_d3', 5.00, 5.25, 5.75, 5.90)
    tl.drop('w3_c3', 5.12, 5.35, 0.35, 0.06, 0.4, 'pip', parent=lambda t: (T(*o3(t)), True))
    ev(5.20, 'y2', 0.3, 'pip'); ev(5.28, 'y3', 0.3, 'pip')

    # ---- S3: desk
    tl.drop('desk', 6.30, 6.50, 0.8, 0.03, 1.0, 'none'); ev_add(tl, 6.50, 'desk', 'deep', 1.0)
    tl.slide('pedestal', 6.55, 6.75, (0, 0.8, 0), 1.0, 0.7, 'thud')
    for nm in ('ped_d1', 'ped_d2'):
        pass
    tl.drop('stool', 6.82, 7.00, 0.6, 0.05, 0.7, 'thud')
    tl.drop('dlamp', 6.97, 7.125, 0.4, 0.04, 0.4, 'tick')
    tl.fly('pegboard', 6.95, 7.20, (0, 0.6, 0), 0.04, 0.4, 'tick')
    for k in range(4):
        tl.fly(f'peg{k}', 7.25 + 0.063 * k - 0.14, 7.25 + 0.063 * k, (0, 0.4, 0.05), 0.03, 0.3, 'tink')
    tl.drop('laptop', 7.33, 7.50, 0.35, 0.04, 0.5, 'clack')
    tl.drop('dplant', 7.47, 7.625, 0.35, 0.05, 0.35, 'tick')
    tl.drop('sketch', 7.55, 7.70, 0.3, 0.04, 0.3, 'tick')
    tl.fly('peg_cards', 7.30, 7.44, (0, 0.4, 0.05), 0.03, 0.3, 'tink')
    tl.drop('pen_pot', 7.70, 7.82, 0.3, 0.05, 0.35, 'tink')
    tl.drop('desk_bk', 7.82, 7.95, 0.35, 0.04, 0.45, 'clack')
    pd1 = lambda t: slide_mv(t, 7.60, 7.85, 8.35, 8.50, (0, 0.38, 0), ease_out=lambda u: eob(u, 1.2))
    pd2 = lambda t: slide_mv(t, 8.00, 8.25, 8.475, 8.625, (0, 0.38, 0), ease_out=lambda u: eob(u, 1.2))
    for nm, o, tin in (('ped_d1', pd1, 6.75), ('ped_d2', pd2, 6.75)):
        tl.custom(nm, lambda t, o=o, nm=nm: ((T(*o(t)) @ tl.anims['pedestal'](t)[0]) if t < 6.75 + 0.3 else T(*o(t)), t >= 6.55))
    ev(7.85, 'ped_d1_out', 0.35, 'swish'); ev(8.25, 'ped_d2_out', 0.35, 'swish')
    ev(8.50, 'ped_d1_in', 0.6, 'thud'); ev(8.625, 'ped_d2_in', 0.6, 'thud')
    tl.drop('ped_c1', 7.87, 8.05, 0.3, 0.04, 0.0, 'none', parent=lambda t: (T(*pd1(t)), True))
    ev_add(tl, 7.92, 'pc0', 'pluck_step', 0.4, note=0); ev_add(tl, 8.05, 'pc1', 'pluck_step', 0.4, note=1)
    tl.drop('ped_c2', 8.10, 8.30, 0.3, 0.04, 0.0, 'none', parent=lambda t: (T(*pd2(t)), True))
    ev_add(tl, 8.18, 'pc2', 'pluck_step', 0.4, note=2); ev_add(tl, 8.30, 'pc3', 'pluck_step', 0.4, note=3)

    # ---- S4: E1 pull-out wardrobe, E2 eaves drawer, niche
    e1o = lambda t: slide_mv(t, 9.02, 9.62, 11.30, 11.50, (-0.85, 0, 0), ease_out=lambda u: eob(u, 0.8))
    tl.custom('e1', lambda t: (T(*e1o(t)), True))
    ev(9.62, 'e1_roll', 0.5, 'roll'); ev(9.62, 'e1_out', 0.6, 'clunk'); ev(11.50, 'e1_in', 0.7, 'thud')
    for i in range(5):
        tland = 9.625 + 0.125 * i
        tl.drop(f'e1_g{i}', tland - 0.15, tland, 0.35, 0.05, 0.3, 'swish', parent=lambda t: (T(*e1o(t)), True))
    tl.drop('e1_st', 10.10, 10.25, 0.3, 0.04, 0.3, 'tick', parent=lambda t: (T(*e1o(t)), True))
    tl.drop('e1_sh', 9.95, 10.12, 0.3, 0.04, 0.3, 'tick', parent=lambda t: (T(*e1o(t)), True))
    e2o = lambda t: (slide_mv(t, 10.05, 10.50, 11.45, 11.625, (-0.78, 0, 0), ease_out=lambda u: eob(u, 0.8))
                     + slide_mv(t, 27.84, 28.05, 28.15, 28.30, (-0.78, 0, 0), ease_out=lambda u: eob(u, 1.3)))
    tl.custom('e2', lambda t: (T(*e2o(t)), True))
    ev(10.50, 'e2_roll', 0.5, 'roll'); ev(10.50, 'e2_out', 0.6, 'clunk'); ev(11.625, 'e2_in', 0.6, 'thud')
    for i in range(9):
        tland = 10.50 + 0.0625 * i
        tl.drop(f'sw{i}', tland - 0.13, tland, 0.35, 0.05, 0.0, 'none', parent=lambda t: (T(*e2o(t)), True))
        ev_add(tl, tland, f'sw{i}', 'pluck_step', 0.4, note=i)
    for k, (nm, tl_) in enumerate((('niche_pl', 10.85), ('niche_sp', 10.975), ('niche_lamp', 11.10))):
        tl.drop(nm, tl_ - 0.14, tl_, 0.3, 0.04, 0.3, 'tink')

    # ---- S5: bed, drawers A and B, headboard and E3 cubbies
    tl.drop('headboard', 12.00, 12.15, 0.6, 0.03, 0.6, 'thud')
    tl.drop('bed', 12.08, 12.25, 0.7, 0.03, 1.0, 'none'); ev_add(tl, 12.25, 'bed', 'deep', 1.0)
    tl.drop('mattress', 12.36, 12.50, 0.5, 0.05, 0.7, 'thud')
    tl.drop('duvet', 12.62, 12.75, 0.4, 0.04, 0.3, 'swish')
    tl.drop('throw', 12.75, 12.875, 0.4, 0.04, 0.3, 'swish')
    tl.drop('pillows', 12.86, 13.00, 0.4, 0.06, 0.5, 'thud')
    tl.drop('hb_lamp', 12.98, 13.125, 0.4, 0.05, 0.5, 'thud')
    Ao = lambda t: (slide_mv(t, 13.20, 13.70, 14.20, 14.375, (-0.50, 0, 0))
                    + slide_mv(t, 26.10, 26.50, 26.80, 26.95, (-0.50, 0, 0), ease_out=smooth))
    Bo = lambda t: slide_mv(t, 13.40, 13.85, 14.33, 14.50, (-0.40, 0, 0))
    tl.custom('bedA', lambda t: (T(*Ao(t)), t >= 12.08)); tl.custom('bedB', lambda t: (T(*Bo(t)), t >= 12.08))
    ev(13.70, 'bedA_out', 0.35, 'swish'); ev(13.85, 'bedB_out', 0.35, 'swish')
    ev(14.375, 'bedA_in', 0.6, 'thud'); ev(14.50, 'bedB_in', 0.6, 'thud')
    tl.drop('bedA_c', 13.50, 13.70, 0.35, 0.05, 0.0, 'none', parent=lambda t: (T(*Ao(t)), True))
    ev_add(tl, 13.58, 'a0', 'pluck_step', 0.4, note=0); ev_add(tl, 13.70, 'a1', 'pluck_step', 0.4, note=1)
    tl.drop('bedB_c', 13.68, 13.85, 0.35, 0.05, 0.0, 'none', parent=lambda t: (T(*Bo(t)), True))
    ev(13.78, 'b0', 0.4, 'clack'); ev(13.85, 'b1', 0.4, 'clack')
    fills = ['hb_c', 'e3_c0', 'e3_c1', 'e3_c2', 'e3_c3', 'e3_c4']
    for k, nm in enumerate(fills):
        tland = 13.875 + k * 0.10
        tl.fly(nm, tland - 0.15, tland, (-0.35, 0, 0.08) if nm != 'hb_c' else (0, -0.35, 0.08), 0.04, 0.0, 'none')
        ev_add(tl, tland, nm, 'pluck_step', 0.4, note=4 + k)

    # ---- S6: hatch opens, the box flies up, collection wall, she climbs up, the box unpacks
    tl.custom('lid', lambda t: (M_lid(t), True))
    ev_add(tl, 14.95, 'lid_creak', 'creak', 0.4, dur=0.2); ev(15.15, 'lid_open', 0.35, 'tick')
    ev(17.25, 'lid_shut', 0.7, 'thud')

    def tbox(t):
        if t < 15.05:
            return I4, False
        if t < 15.25:
            u = (t - 15.05) / 0.20
            s0, s1 = np.array([0.85, -0.45, -0.70]), np.array([0.0, -0.61, 0.0])
            p = s0 + (s1 - s0) * eoc(u) + np.array([0, 0, 0.55 * math.sin(math.pi * u)])
            return T(*p), True
        if t < 17.25:
            tau = t - 15.25
            return T(0, -0.61, 0.02 * math.exp(-tau / 0.06) * abs(math.sin(math.pi * tau / 0.12))), True
        if t < 17.40:
            return T(0, -0.61 * (1 - smooth((t - 17.25) / 0.15)), 0), True
        return I4, True
    tl.custom('tbox', tbox)
    ev(15.25, 'tbox', 0.9, 'thud'); ev(17.40, 'tbox_slot', 0.3, 'swish')
    tl.drop('coll', 14.55, 14.70, 0.5, 0.03, 0.5, 'thud')
    for k in range(8):
        tland = 14.80 + 0.0625 * k
        f = tl.slide(f'shelf{k}', tland - 0.14, tland, (0, -0.45, 0), 1.0, 0.35, 'clack')
        tl.custom(f'shelf{k}_led_off', lambda t, f=f: f(t))
    tl.drop('coll_bk', 15.30, 15.45, 0.3, 0.04, 0.3, 'tick')
    box_c = np.array([2.85, 3.55, 0.22])
    for k, nm in enumerate(ITEMS):
        tland = 16.625 + 0.125 * (k // 2) + 0.05 * (k % 2)
        lo, hi = rk.bounds(nm); c = (lo + hi) / 2

        def fly_item(t, t0=tland - 0.32, t1=tland, c=c):
            if t < t0:
                return I4, False
            u = (t - t0) / (t1 - t0)
            if u < 1:
                p = box_c + (c - box_c) * eoc(u) + np.array([0, 0, 0.35 * math.sin(math.pi * u)])
                s = 0.6 + 0.4 * smooth(u / 0.4)
                return T(*(p - c)) @ about(c, S(s, s, s)), True
            return about(c, S(*(3 * [tl.settle(t - t1, 0.02)]))), True
        tl.custom(nm, fly_item)
        if k % 2 == 0:
            ev_add(tl, tland, nm, 'pluck_step', 0.45, note=k // 2)

    # ---- lights on (35.50-37.00)
    for k in range(8):
        appear(f'shelf{k}_led', ROW_T[k])
        ev_add(tl, ROW_T[k], f'row{k}', 'chime' if k == 0 else 'pluck_step', 0.5, note=k + 2)
        tl.custom(f'shelf{k}_led_off', (lambda t, f=tl.anims[f'shelf{k}_led_off'], tt=ROW_T[k]: (f(t)[0], f(t)[1] and t < tt)))
    for nm in [f'purlin{j}{s}_led' for j in (1, 2) for s in 'we']:
        appear(nm, T_LED['p'])
        prev = tl.anims[nm + '_off']
        tl.custom(nm + '_off', lambda t, prev=prev: (prev(t)[0], prev(t)[1] and t < T_LED['p']))
    ev(T_LED['p'], 'purlins_on', 0.6, 'chime2')
    appear('ridge_led', T_LED['ridge'])
    prev_r = tl.anims['ridge_led_off']
    tl.custom('ridge_led_off', lambda t: (prev_r(t)[0], prev_r(t)[1] and t < T_LED['ridge']))
    ev_add(tl, T_LED['ridge'], 'ridge_on', 'pluck_step', 0.5, note=10)
    appear('hb_lamp_on', T_LED['hb']); ev_add(tl, T_LED['hb'], 'hb_on', 'pluck_step', 0.45, note=11)
    dl = tl.anims['dlamp']
    tl.custom('dlamp_on', lambda t: (I4, t >= T_LED['desk']))
    ev_add(tl, T_LED['desk'], 'desk_on', 'pluck_step', 0.45, note=12)
    tl.custom('niche_on', lambda t: (I4, t >= T_LED['niche']))
    ev_add(tl, T_LED['niche'], 'niche_on', 'pluck_step', 0.45, note=13)
    ev(35.50, 'lights_chime', 0.6, 'chime')

    # ---- figures
    teen_timeline(tl)
    kid_timeline(tl)

    # ---- the den: crate, packs, headphones, sketchbook
    crate_a = lambda t: 0.0 if t < 38.25 else 90.0 * eob(c01((t - 38.25) / 0.18), 1.2)
    tl.custom('crate_lid', lambda t: (about((0.0, 0.15, 0.40), R('x', math.radians(crate_a(t)))), True))
    ev(38.25, 'crate', 0.5, 'click')
    for i in range(3):
        tp = 38.375 + 0.125 * i

        def pack(t, i=i, tp=tp):
            if t < tp:
                return I4, True
            z = 0.10 * eob(c01((t - tp) / 0.12), 1.3)
            if i == 1 and t >= 38.60:                    # this one arcs into her lap
                c = np.array([0.79, 0.25, 0.345])
                end = TEEN_ACTOR.seg(t, 'pelvis') @ T(0.0, 0.20, 0.06) @ R('z', math.pi / 2) @ T(*(-c))
                u = c01((t - 38.60) / 0.15)
                if u >= 1:
                    return end, True
                p0 = c + np.array([0, 0, 0.10]); p1 = (end @ np.r_[c, 1])[:3]
                p = p0 + (p1 - p0) * eoc(u) + np.array([0, 0, 0.14 * math.sin(math.pi * u)])
                M = (end if u > 0.5 else I4).copy()
                cur = (M @ np.r_[c, 1])[:3]
                return T(*(p - cur)) @ M, True
            return T(0, 0, z), True
        tl.custom(f'pack{i}', pack)
        ev_add(tl, tp, f'pack{i}', 'pluck_step', 0.4, note=2 + i)
    ev(38.75, 'pack_lap', 0.4, 'pip')

    phones_c = np.array([1.405, 0.35, 1.09])

    def phones(t):
        if t < 37.75:
            return M_w1(t), True
        head = TEEN_ACTOR.seg(t, 'head')
        hz = TEEN.p['head'][2]
        on_head = head @ T(0, 0.004, TEEN.p['neck'] + 0.6 * hz + 0.012) @ R('z', math.pi / 2) @ T(*(-phones_c))
        if t < 38.00:
            u = smooth((t - 37.75) / 0.25)
            A = M_w1(t)
            p = A[:3, 3] * 0 + (1 - u) * (A @ np.r_[phones_c, 1])[:3] + u * (on_head @ np.r_[phones_c, 1])[:3]
            p = p + np.array([0, 0, 0.15 * math.sin(math.pi * u)])
            M = on_head.copy() if u > 0.5 else A.copy()
            cur = (M @ np.r_[phones_c, 1])[:3]
            return T(*(p - cur)) @ M, True
        return on_head, True
    tl.custom('phones', phones)
    ev(37.75, 'phones_off', 0.3, 'tick'); ev(38.00, 'phones_on', 0.5, 'click')

    sk_c = np.array([3.55, 0.45, 0.756])

    def sketch(t):
        if t < 18.45:
            return tl.anims['sketch_drop'](t)
        if t < 22.95:
            hand = TEEN_ACTOR.seg(t, 'farm_l')
            p = TEEN.p
            L = hand @ T(0.0, 0.02, -p['fore'] - 0.06) @ R('x', -math.pi / 2) @ R('z', 0.0)
            if 18.45 <= t < 20.0:
                # held up at the chest with both hands: midway between the hands, facing her
                hl, hr = TEEN_ACTOR.seg(t, 'farm_l'), TEEN_ACTOR.seg(t, 'farm_r')
                pl = (hl @ np.r_[0, 0, -p['fore'] - 0.05, 1])[:3]; pr = (hr @ np.r_[0, 0, -p['fore'] - 0.05, 1])[:3]
                torso = TEEN_ACTOR.seg(t, 'torso')
                L = T(*((pl + pr) / 2)) @ np.block([[torso[:3, :3], np.zeros((3, 1))], [np.zeros((1, 3)), np.ones((1, 1))]]) @ R('x', -1.1)
            return L @ T(*(-sk_c)), True
        if t < 39.90:
            lap = TEEN_ACTOR.seg(t, 'pelvis') @ T(0.0, 0.26, 0.10) @ R('x', 0.25)
            return lap @ T(*(-sk_c)), True
        return T(*(np.array([1.20, 1.20, 0.336]) - sk_c)), True
    tl.anims['sketch_drop'] = tl.anims['sketch']
    tl.custom('sketch', sketch)
    ev_add(tl, 18.50, 'riffle1', 'riffle', 0.35); ev_add(tl, 24.00, 'riffle2', 'riffle', 0.35)
    ev_add(tl, 39.00, 'riffle3', 'riffle', 0.35)

    # ---- the swing and its sounds; the peek; the final twitch
    ev(21.00, 'press_click', 0.6, 'click')
    ev_add(tl, 21.15, 'swing_hum', 'hum', 0.6, dur=1.3); ev_add(tl, 21.15, 'swing_creak', 'creak', 0.5, dur=1.3)
    ev(22.50, 'swing_stop', 0.4, 'clunk')
    ev_add(tl, 23.66, 'w1_latch2', 'att_latch', 0.8)
    ev_add(tl, 24.15, 'lid_creak2', 'creak', 0.4, dur=0.3); ev(24.45, 'lid_open2', 0.6, 'thud')
    ev_add(tl, 40.00, 'w1_latch3', 'att_latch', 0.6); ev_add(tl, 40.10, 'peek_creak', 'creak', 0.4, dur=0.4)
    ev_add(tl, 41.91, 'w1_latch4', 'att_latch', 0.8)
    ev_add(tl, 45.36, 'w1_latch5', 'att_latch', 0.3)
    ev(35.35, 'lid_shut2', 0.7, 'thud')


TEEN_ACTOR = None
KID_ACTOR = None


def teen_timeline(tl):
    global TEEN_ACTOR
    fig = TEEN
    # climbing (15.25-16.05): feet depth d from 1.58 to 0
    d = lambda t: 1.58 * (1 - eoc(c01((t - 15.25) / 0.80)))
    climb = att_climb(15.25, 0.20)
    walk_pose, walk_at = att_path(16.05, 17.95, [(3.70, 3.37), (3.70, 2.95), (3.95, 1.10), (3.85, 0.75), (3.55, 0.75)],
                                  fg.walk_pose, 0.61)
    # desk: sit 18.10-18.40, sketch, swivel 19.45-19.60, jump up 19.80-20.05
    strokes = lambda t: dict(ATT['att_sketch'], elbow_r=90 + 12 * math.sin(2 * math.pi * 3 * (t - 18.55)) * (18.55 <= t <= 19.30))
    swivel = lambda t: dict(strokes(t), spine_twist=40 * smooth((t - 19.45) / 0.15), neck=-5)
    w2_pose, w2_at = att_path(20.05, 20.80, [(3.15, 0.85), (2.431, 1.275)], fg.walk_pose, 0.61)
    cw_pose, cw_at = att_path(21.65, 22.60, [(2.60, 1.65), (2.30, 1.30), (2.02, 0.86), (1.50, 0.76)], att_crouch_walk, 0.45)
    sit_den = dict(ATT['att_den_sit'])
    sketch_den = lambda t: dict(sit_den, elbow_r=34 + 18 * math.sin(2 * math.pi * 3 * t), sh_r=62 + 6 * math.sin(2 * math.pi * 3 * t + 1))
    freeze = dict(sit_den, spine=0, neck=-4)
    lean_back = dict(sit_den, spine=-6)
    pose = fg.track([
        (15.25, climb), (16.05, climb), (16.14, walk_pose), (17.95, walk_pose), (18.10, 'stand'),
        (18.40, 'sit_desk'), (18.50, strokes), (19.45, strokes), (19.60, swivel), (19.80, swivel),
        (20.05, 'stand'), (20.10, w2_pose), (20.80, w2_pose), (20.95, ATT['att_press']), (21.05, ATT['att_press']),
        (21.15, 'stand'), (21.35, 'stand'), (21.65, ATT['att_duck']), (21.70, cw_pose), (22.55, cw_pose),
        (22.60, ATT['att_duck']), (22.95, sit_den), (23.99, sit_den), (24.20, sketch_den), (24.45, sketch_den), (24.60, freeze),
        (29.05, freeze), (29.20, sketch_den), (29.50, sketch_den), (29.60, freeze), (30.30, freeze),
        (30.42, ATT['att_gasp']), (30.85, ATT['att_gasp']), (31.05, ATT['att_hide']), (37.15, ATT['att_hide']),
        (37.45, sit_den), (37.55, sit_den), (37.80, ATT['att_phones']), (38.00, ATT['att_phones']), (38.25, sit_den),
        (39.00, lean_back), (39.90, lean_back), (40.40, dict(ATT['att_peek'], spine=20)), (40.45, dict(ATT['att_peek'], spine=20)),
        (40.75, ATT['att_peek']), (41.05, ATT['att_peek']), (41.35, ATT['att_peek_far']), (41.65, sit_den)])
    climb_at = lambda t: (3.70, 3.37 + 0.27 * d(t), 180.0)
    at = att_track([
        (15.25, climb_at), (16.05, climb_at), (16.05, walk_at), (17.95, walk_at), (18.10, (3.55, 0.75, 180.0)),
        (18.40, (3.55, 1.05, 180.0)), (19.45, (3.55, 1.05, 180.0)), (19.60, (3.55, 1.05, 115.0)), (19.80, (3.55, 1.05, 115.0)),
        (20.05, (3.15, 0.85, 300.0)), (20.05, w2_at), (20.80, w2_at), (20.85, (2.431, 1.275, 232.0)), (21.05, (2.431, 1.275, 232.0)),
        (21.35, (2.60, 1.65, 232.0)), (21.65, (2.60, 1.65, 225.0)), (21.65, cw_at), (22.60, cw_at),
        (22.95, (1.142, 0.72, 180.0)), (30.85, (1.142, 0.72, 180.0)), (31.05, (1.096, 0.72, 180.0)), (37.15, (1.096, 0.72, 180.0)),
        (37.45, (1.142, 0.72, 180.0)), (39.90, (1.142, 0.72, 180.0)), (40.40, (1.26, 0.82, 90.0)), (41.05, (1.26, 0.82, 90.0)),
        (41.35, (1.30, 0.82, 90.0)), (41.65, (1.142, 0.72, 180.0))], yaw_index=2)
    floor = att_track([(15.25, lambda t: -d(t)), (16.05, lambda t: -d(t)), (16.06, 0.0), (22.60, 0.0), (22.95, 0.33),
                       (39.90, 0.33), (40.40, 0.33), (41.35, 0.33)])
    w = att_track([(18.10, 0.0), (18.40, 1.0), (19.80, 1.0), (20.05, 0.0), (22.60, 0.0), (22.95, 1.0), (39.90, 1.0),
                   (40.40, 0.0), (41.35, 0.0), (41.65, 1.0)])
    seat = att_track([(18.0, 0.46), (21.0, 0.46), (22.0, 0.37)])
    TEEN_ACTOR = Actor(fig, pose, at, floor=floor, seat=seat, w=w, visible=lambda t: t >= 15.25)
    TEEN_ACTOR.animate(tl)
    for (t0, nm, k, s) in ((16.20, 'teen_step', 'thud', 0.3), (18.40, 'teen_sit', 'thud', 0.3), (19.50, 'swivel', 'swish', 0.3),
                           (20.05, 'jump', 'tick', 0.3), (22.95, 'den_sit', 'thud', 0.25), (29.50, 'freeze', 'tick', 0.2),
                           (30.30, 'gasp', 'tick', 0.25)):
        tl.ev(t0, nm, s, k)
    for tt in (15.45, 15.65, 15.85):
        tl.ev(tt, 'rung', 0.3, 'tick')


def kid_timeline(tl):
    global KID_ACTOR
    fig = KID
    d = lambda t: 1.15 * (1 - eoc(c01((t - 24.70) / 0.45)))
    climb = att_climb(24.70, 0.12)
    climb_at = lambda t: (3.70, 3.37 + 0.27 * d(t), 180.0)
    out_pose, out_at = att_path(25.15, 25.40, [(3.70, 3.37), (3.85, 2.90)], fg.walk_pose, 0.42)
    w1_pose, w1_at = att_path(25.72, 25.97, [(3.85, 2.90), (4.20, 2.72)], fg.walk_pose, 0.42)
    run1_pose, run1_at = att_path(26.95, 27.75, [(3.78, 2.72), (4.40, 1.95), (5.30, 1.90)], att_run_pose, 0.63)
    run2_pose, run2_at = att_path(28.40, 29.95, [(5.30, 1.90), (3.40, 1.55), (2.20, 0.72)], att_run_pose, 0.63)
    jog_pose, jog_at = att_path(32.80, 34.50, [(2.03, 0.70), (2.60, 1.20), (3.70, 2.95)], att_jog_pose, 0.50)
    turn = dict(fg.pose_of('stand'), spine_twist=30)
    tap = dict(sh_r=80, sh_r_out=6, elbow_r=10, spine=10)
    pushA = dict(ATT['att_pull_low'], sh_l=85, sh_r=85, spine=34)
    hop = dict(fg.POSES['crouch'])
    pose = fg.track([
        (24.70, climb), (25.15, climb), (25.20, out_pose), (25.40, out_pose), (25.40, 'stand'), (25.65, turn), (25.72, turn),
        (25.76, w1_pose), (25.97, w1_pose), (26.10, ATT['att_pull_low']), (26.50, ATT['att_pull_low']), (26.65, ATT['att_peer']),
        (26.80, ATT['att_peer']), (26.92, pushA), (26.95, pushA), (27.02, run1_pose), (27.70, run1_pose), (27.75, 'stand'),
        (27.78, tap), (27.84, 'stand'), (28.05, ATT['att_peer']), (28.20, ATT['att_peer']), (28.30, 'stand'), (28.40, 'stand'),
        (28.47, run2_pose), (29.90, run2_pose), (30.00, ATT['att_pull_mid']), (30.20, ATT['att_pull_mid']),
        (30.30, ATT['att_flinch']), (30.50, ATT['att_flinch']), (30.62, ATT['att_pull_mid']), (30.75, 'stand'),
        (30.85, 'stand'), (31.05, ATT['att_listen']), (32.25, ATT['att_listen']), (32.35, 'stand'), (32.45, 'stand'),
        (32.60, ATT['att_shrug']), (32.75, 'stand'), (32.85, jog_pose), (34.45, jog_pose), (34.50, 'stand'), (34.75, 'stand'),
        (34.85, hop)])
    at = att_track([
        (24.70, climb_at), (25.15, climb_at), (25.15, out_at), (25.40, out_at), (25.65, (3.85, 2.90, 240.0)), (25.72, (3.85, 2.90, 240.0)),
        (25.72, w1_at), (25.97, w1_at), (26.05, (4.20, 2.72, 90.0)), (26.10, (4.20, 2.72, 90.0)), (26.50, (3.78, 2.72, 90.0)),
        (26.95, (3.78, 2.72, 90.0)), (26.95, run1_at), (27.75, run1_at), (27.75, (5.30, 1.90, 120.0)), (28.05, (5.30, 1.90, 120.0)),
        (28.10, (5.30, 1.90, 160.0)), (28.25, (5.30, 1.90, 160.0)), (28.40, (5.30, 1.90, 250.0)), (28.40, run2_at), (29.95, run2_at),
        (30.00, (2.20, 0.72, 270.0)), (30.75, (2.20, 0.72, 270.0)), (30.95, (2.03, 0.70, 180.0)), (32.80, (2.03, 0.70, 180.0)),
        (32.80, jog_at), (34.50, jog_at), (34.75, (3.70, 2.95, 0.0)), (35.10, (3.70, 3.70, 0.0))], yaw_index=2)
    floor = att_track([(24.70, lambda t: -d(t)), (25.15, lambda t: -d(t)), (25.16, 0.0), (34.75, 0.0)])
    hop_floor = lambda t: floor(t) if t < 34.75 else -1.2 * c01((t - 34.75) / 0.35) ** 2
    KID_ACTOR = Actor(fig, pose, at, floor=hop_floor, visible=lambda t: 24.70 <= t < 35.10)
    KID_ACTOR.animate(tl)
    for tt in (24.80, 24.95, 25.10):
        tl.ev(tt, 'krung', 0.3, 'tick')
    for (t0, nm, k, s) in ((25.40, 'kid_out', 'thud', 0.3), (26.10, 'pullA', 'swish', 0.4), (26.95, 'pushA', 'thud', 0.6),
                           (27.78, 'tapE2', 'tick', 0.5), (27.84, 'e2_roll2', 'roll', 0.5), (28.05, 'e2_out2', 'clunk', 0.6),
                           (28.30, 'e2_in2', 'thud', 0.6), (28.45, 'run', 'swish', 0.35), (30.00, 'yank', 'swish', 0.5),
                           (30.65, 'sockdown', 'pip', 0.4), (30.75, 'd2_shut', 'thud', 0.35), (32.50, 'shrug', 'bwomp', 0.6),
                           (35.10, 'hop', 'thud', 0.3)):
        tl.ev(t0, nm, s, k)
    ev_add(tl, 30.30, 'sock', 'boing', 0.6)
    ev_add(tl, 31.50, 'beat1', 'deep', 0.25); ev_add(tl, 32.00, 'beat2', 'deep', 0.25)
    tl.ev(19.375, 'bump1', 0.5, 'bonk'); tl.ev(19.75, 'bump2', 0.8, 'bonk')


def music_cfg():
    return dict(bpm=120, MUSIC=dict(drop_at=0, hush=[[30.95, 32.30]],
                                    chords=[[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62]],
                                    roots=[45, 41, 43, 40], pluck_bars=[0, 1], riser=False))


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(out, exist_ok=True)
    build()
    rk.write_scene(os.path.join(out, 'scene.bin'))
    timeline().export(DUR, camera, lights, out)
    json.dump(music_cfg(), open(os.path.join(out, 'music.json'), 'w'))
