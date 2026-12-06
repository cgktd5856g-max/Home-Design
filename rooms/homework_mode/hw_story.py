"""Homework Mode: motion. Turntable angle, every landing, the teen and the parent, and the props they carry.

timeline(tl, kit, camera) registers every piece's transform on the Timeline (piece -> (4x4, visible)).
All turntable pieces use M = tt(t) @ land(t), with pieces built at a = 0.
"""
import math

import numpy as np

import roomkit as rk
from roomkit import T, S, R, about
from animkit import c01, eoc, eob, smooth
import figure as fg
import hw_geom as G

I4 = np.eye(4)
C3 = (G.C[0], G.C[1], 0.0)


# ------------------------------------------------------------------------------------------- the turntable angle (degrees)
def settle(tau, amp, tau0=0.08, per=0.20):
    return amp * math.exp(-tau / tau0) * math.sin(2 * math.pi * tau / per)


def angle(t):
    if t < 0.02:
        return -135.0
    if t < 0.90:
        return -135.0 * (1 - eoc((t - 0.02) / 0.88))
    if 1.00 <= t < 1.50:
        tau = t - 1.00
        return 5.0 * math.exp(-tau / 0.18) * math.sin(2 * math.pi * tau / 0.32)
    if 7.80 <= t < 8.30:
        return 30.0 * math.sin(math.pi * (t - 7.80) / 0.50)
    if 8.30 <= t < 8.50:
        return settle(t - 8.30, 1.5)
    if t < 17.50:
        return 0.0
    if t < 19.00:
        return 180.0 * smooth((t - 17.50) / 1.50)
    if t < 19.25:
        return 180.0 + settle(t - 19.00, 1.5)
    if t < 29.50:
        return 180.0
    if t < 29.70:
        return 180.0 + 6.0 * smooth((t - 29.50) / 0.20)
    if t < 30.40:
        u = (t - 29.70) / 0.70
        return 186.0 * (1 - u ** 1.8)
    if t < 30.70:
        return settle(t - 30.40, 2.5, 0.08, 0.18)
    if t < 34.00:
        return 0.0
    if t < 35.50:
        return 180.0 * smooth((t - 34.00) / 1.50)
    if t < 35.75:
        return 180.0 + settle(t - 35.50, 1.5)
    return 180.0


def tt(t):
    return about(C3, R('z', math.radians(angle(t))))


def turning(t, dt=0.02):
    return abs(angle(t + dt) - angle(t - dt)) > 0.3


# ------------------------------------------------------------------------------------------- chair track (seat centre x, y)
CHAIR_KEYS = [(16.05, 16.30, 2.16), (17.30, 17.50, 2.80), (19.30, 19.55, 2.16), (29.25, 29.48, 2.80),
              (30.62, 30.80, 2.16), (33.65, 33.90, 2.80), (35.75, 36.00, 2.16)]


def chair_xy(t):
    if t < 8.65:
        u = eoc((t - 8.35) / 0.30)
        return 3.00 + (2.65 - 3.00) * u, 1.30 + (1.90 - 1.30) * u
    x = 2.65
    for t0, t1, xt in CHAIR_KEYS:
        if t < t0:
            break
        x = x + (xt - x) * smooth((t - t0) / (t1 - t0))
    return x, 1.90


# ------------------------------------------------------------------------------------------- drawers
def travel(t, opens):
    """0..1 open fraction for a list of (t_open, t_close, slam)."""
    v = 0.0
    for to, tc, slam in opens:
        if to <= t < tc:
            v = eob(c01((t - to) / 0.12), 1.4)
        elif tc <= t < tc + 0.4:
            sh = 0.08 if slam else 0.15
            k = 1 - smooth((t - tc) / sh)
            tau = t - tc - sh
            v = k + (0.03 * math.exp(-tau / 0.05) * math.sin(2 * math.pi * tau / 0.12) if tau > 0 else 0.0)
    return v


ST_OPENS = [(8.85, 9.30, False)]
DN_OPENS = [(25.20, 25.60, False), (29.05, 29.20, True), (36.00, 36.28, False)]


def st_drawer(t):
    return tt(t) @ T(0.25 * travel(t, ST_OPENS), 0, 0)


def dn_drawer(t):
    return tt(t) @ T(-0.14 * travel(t, DN_OPENS), 0, 0)


# ------------------------------------------------------------------------------------------- poses
def both(**kw):
    out = {}
    for k, v in kw.items():
        out[f'{k[:2]}_l{k[2:]}' if k.startswith('sh') else f'{k}_l'] = v
        out[f'{k[:2]}_r{k[2:]}' if k.startswith('sh') else f'{k}_r'] = v
    return out


def mk(base=None, **kw):
    p = dict(base or {})
    p.update(kw)
    return p


HW = {}


def define_poses(teen, par):
    sh = lambda a, o, r_, e: {'sh_l': a, 'sh_r': a, 'sh_l_out': o, 'sh_r_out': o, 'sh_l_rot': r_, 'sh_r_rot': r_, 'elbow_l': e, 'elbow_r': e}
    play_up = mk(sh(22, -12, -16, 115), spine=14, neck=12)
    HW['hw_play'] = teen.sit_pose(0.46, base=play_up)
    legs = {k: v for k, v in HW['hw_play'].items() if k.startswith(('hip', 'knee', 'ankle'))}
    HW['hw_press'] = mk(HW['hw_play'], sh_r=-1, sh_r_out=52, sh_r_rot=0, elbow_r=107)
    HW['hw_slump'] = mk(legs, **sh(20, 25, 0, 140), spine=38, neck=40)
    HW['hw_read'] = mk(legs, **sh(64, 17, 0, 116), spine=2, neck=4)
    HW['hw_alert'] = mk(legs, **sh(30, 40, 0, 60), spine=-12, neck=-4, spine_twist=20, neck_turn=70)
    HW['hw_yay'] = mk(legs, **sh(158, 36, 0, 18), spine=-8, neck=-14)
    HW['hw_tuck'] = mk(sh(18, 14, 0, 62), hip_l=84, hip_r=84, knee_l=128, knee_r=128, ankle_l=-45, ankle_r=-45, spine=-8, neck=4)
    HW['hw_rest'] = mk(legs, **sh(30, 6, 0, 70), spine=8, neck=8)         # hands resting at the desk edge, no controller
    carry = mk(sh(-3, -2, 0, 91), spine=-3, neck=6)
    HW['hw_carry'] = carry
    HW['hw_lean'] = mk(carry, spine_side=15, spine=6, neck_turn=12)
    HW['hw_holdup'] = mk(carry, sh_l=76, sh_l_out=-10, elbow_l=64, neck=-4, sh_r=-3, sh_r_out=-29, sh_r_rot=3, elbow_r=84)
    pp = mk(sh(21, -16, -16, 110), spine=14, neck=12)
    HW['hw_play_p'] = par.sit_pose(0.42, base=pp)
    plegs = {k: v for k, v in HW['hw_play_p'].items() if k.startswith(('hip', 'knee', 'ankle'))}
    HW['hw_yay_p'] = mk(plegs, **sh(158, 36, 0, 18), spine=-8, neck=-14)
    HW['hw_drop_p'] = mk(HW['hw_play_p'], spine=26, neck=40)
    HW['p_watch'] = mk(fg.pose_of('stand'), sh_l=25, elbow_l=80, neck=8)
    HW['p_walk_up'] = mk(HW['hw_holdup'], sh_l=25, sh_l_out=6, elbow_l=80, neck=2)


# ------------------------------------------------------------------------------------------- actors
class Actor:
    """Keyed states: (t, dict(pose=<dict|fn>, at=<(x, y, yaw)|fn>, seat=<z|None>)). Between keys the pose, place and
    height blend with a smoothstep; equal neighbouring keys hold. mods(t, q) adds small moves (bobs, leans)."""

    def __init__(self, fig, keys, visible, mods=None):
        self.fig, self.keys, self.visible, self.mods = fig, sorted(keys, key=lambda k: k[0]), visible, mods
        self.cache = {}

    @staticmethod
    def _v(x, t):
        return x(t) if callable(x) else x

    def _root(self, q, at, seat):
        return self.fig.root(q, at, 0.0, seat)

    def state(self, t):
        if t in self.cache:
            return self.cache[t]
        ks = self.keys
        if t <= ks[0][0]:
            i, u = 0, 0.0
            a = b = ks[0][1]
        elif t >= ks[-1][0]:
            a = b = ks[-1][1]; u = 0.0
        else:
            for i in range(len(ks) - 1):
                if t < ks[i + 1][0]:
                    break
            a, b = ks[i][1], ks[i + 1][1]
            u = smooth((t - ks[i][0]) / (ks[i + 1][0] - ks[i][0]))
        qa, qb = fg.pose_of(self._v(a['pose'], t)), fg.pose_of(self._v(b['pose'], t))
        q = fg.lerp_pose(qa, qb, u) if a is not b else qa
        if self.mods:
            q = self.mods(t, q)
        ata, atb = self._v(a['at'], t), self._v(b['at'], t)
        dyaw = (atb[2] - ata[2] + 180) % 360 - 180
        at = (ata[0] + (atb[0] - ata[0]) * u, ata[1] + (atb[1] - ata[1]) * u, ata[2] + dyaw * u)
        sa, sb = a.get('seat'), b.get('seat')
        za = self._root(q, at, sa)[2, 3]
        zb = za if (sb == sa) else self._root(q, at, sb)[2, 3]
        M = self._root(q, at, sa)
        M[2, 3] = za + (zb - za) * u
        vis = bool(self._v(self.visible, t))
        if len(self.cache) > 256:
            self.cache.clear()
        self.cache[t] = (q, M, vis)
        return self.cache[t]

    def seg(self, t, s):
        q, M, _ = self.state(t)
        return self.fig.fk(q, M)[s]

    def register(self, tl):
        self.fig.animate(tl, pose=lambda t: self.state(t)[0], M=lambda t: self.state(t)[1], visible=lambda t: self.state(t)[2])


def path_walk(pts, t0, t1, fig, upper=None, yaw_end=None, stride=None):
    """Walk along a polyline from t0 to t1 at an eased speed. Legs from walk_pose; upper = pose whose spine/arms/neck
    replace the walk's (carrying). Returns (pose_fn, at_fn)."""
    pts = [np.array(p, float) for p in pts]
    seg = [float(np.linalg.norm(pts[i + 1] - pts[i])) for i in range(len(pts) - 1)]
    cum = np.concatenate([[0.0], np.cumsum(seg)])
    Ltot = cum[-1]
    stride = stride or 0.7 * (fig.p['ankle'] + fig.p['shin'] + fig.p['thigh'])

    def prog(t):
        u = c01((t - t0) / (t1 - t0))
        return Ltot * (0.5 - 0.5 * math.cos(math.pi * u)) * 0.35 + Ltot * u * 0.65   # mostly constant speed, soft ends

    def where(d):
        i = int(np.clip(np.searchsorted(cum, d, side='right') - 1, 0, len(seg) - 1))
        f = (d - cum[i]) / max(seg[i], 1e-9)
        p = pts[i] + (pts[i + 1] - pts[i]) * c01(f)
        return p, i

    def heading(d):
        a, _ = where(max(0.0, d - 0.18)); b, _ = where(min(Ltot, d + 0.18))
        v = b - a
        return math.degrees(math.atan2(v[0], v[1]))

    def at_fn(t):
        d = prog(t)
        p, _ = where(d)
        y = heading(d)
        if yaw_end is not None:
            k = smooth((d - (Ltot - 0.25)) / 0.25)
            dy = (yaw_end - y + 180) % 360 - 180
            y = y + dy * k
        return (float(p[0]), float(p[1]), y)

    def pose_fn(t):
        d = prog(t)
        amt = smooth(min(d, Ltot - d) / (0.5 * stride))
        q = fg.walk_pose(d / (2 * stride), amt)
        if upper is not None:
            up = fg.pose_of(upper(t) if callable(upper) else upper)
            for k in list(q):
                if k.startswith(('sh_', 'elbow', 'neck')) or k == 'spine_side':
                    q.pop(k)
            for k, v in up.items():
                if k.startswith(('sh_', 'elbow', 'neck')) or k == 'spine_side':
                    q[k] = v
            q['spine'] = q.get('spine', 0) + up.get('spine', 0) - 4
        return q
    return pose_fn, at_fn


def bump(t, t0, dur):
    """0 -> 1 -> 0 over [t0, t0 + dur]."""
    u = (t - t0) / dur
    return math.sin(math.pi * u) ** 2 if 0 <= u <= 1 else 0.0


def env(t, t0, rise, hold, fall):
    if t < t0 or t > t0 + rise + hold + fall:
        return 0.0
    if t < t0 + rise:
        return smooth((t - t0) / rise)
    if t < t0 + rise + hold:
        return 1.0
    return 1 - smooth((t - t0 - rise - hold) / fall)


PLAY_T = [(25.80, 28.50), (36.25, 37.45), (38.30, 40.45), (41.30, 43.95), (44.75, 45.2)]
LEANS = [26.30, 39.50, 42.50]
JERKS = [26.80, 40.00, 43.00]


def teen_mods(t, q):
    q = dict(q)
    for a, b in PLAY_T:
        if a <= t < b:
            k = round(t * 2) / 2
            q['neck'] = q.get('neck', 0) + 6 * bump(t, k - 0.06, 0.14)
    for tl_ in LEANS:
        q['spine'] = q.get('spine', 0) + 10 * env(t, tl_, 0.15, 0.25, 0.15)
    for tj in JERKS:
        q['spine'] = q.get('spine', 0) - 8 * env(t, tj, 0.10, 0.10, 0.20)
    if 24.55 <= t < 24.85:
        q['neck'] = q.get('neck', 0) + 14 * bump(t, 24.55, 0.30)
    if 31.50 <= t < 31.70:                                  # page-turn flick
        q['elbow_r'] = q.get('elbow_r', 0) + 12 * bump(t, 31.50, 0.20)
    return q


def par_mods(t, q):
    q = dict(q)
    for a, b in PLAY_T[2:]:
        if a <= t < b:
            k = math.floor(t * 2) / 2 + 0.25
            q['neck'] = q.get('neck', 0) + 6 * bump(t, k - 0.06, 0.14)
    for tl_ in LEANS[1:]:
        q['spine'] = q.get('spine', 0) + 10 * env(t, tl_, 0.15, 0.25, 0.15)
    for tj in JERKS[1:]:
        q['spine'] = q.get('spine', 0) - 8 * env(t, tj, 0.10, 0.10, 0.20)
    if 32.35 <= t < 32.55:                                  # waggle the controller on the eighth notes
        q['sh_l_rot'] = q.get('sh_l_rot', 0) + 14 * math.sin(2 * math.pi * (t - 32.35) / 0.40)
        q['elbow_l'] = q.get('elbow_l', 0) + 4 * math.sin(2 * math.pi * (t - 32.35) / 0.40)
    return q


def make_teen(teen):
    P = HW
    seat = 0.467
    at_chair = lambda t: (chair_xy(t)[0], 1.90, -90.0)
    walk_pose, walk_at = path_walk([(1.90, -0.40), (1.90, 0.95), (2.42, 1.90)], 14.30, 15.75, teen)
    W = dict(pose=walk_pose, at=walk_at, seat=None)

    def ch(p):
        return dict(pose=P[p] if isinstance(p, str) else p, at=at_chair, seat=seat)
    keys = [(0.0, W), (14.30, W), (15.75, W),
            (15.85, dict(pose='stand', at=(2.42, 1.90, -90.0), seat=None)),
            (16.05, ch('hw_rest')), (16.35, ch('hw_rest')), (16.55, ch('hw_slump')), (16.95, ch('hw_slump')),
            (17.10, ch('hw_press')), (17.30, ch('hw_press')), (17.50, ch('hw_tuck')), (19.30, ch('hw_tuck')),
            (19.55, ch('hw_rest')), (19.80, ch('hw_yay')), (20.20, ch('hw_yay')), (20.40, ch('hw_rest')),
            (25.25, ch('hw_rest')), (25.45, ch('hw_play')), (28.55, ch('hw_play')), (28.67, ch('hw_alert')), (29.07, ch('hw_alert')),
            (29.20, ch('hw_press')), (29.25, ch('hw_press')), (29.48, ch('hw_tuck')), (30.62, ch('hw_tuck')),
            (30.80, ch('hw_read')), (32.30, ch('hw_read')), (32.35, ch('hw_rest')), (32.55, ch(mk(P['hw_yay'], neck_turn=60))),
            (32.85, ch(mk(P['hw_yay'], neck_turn=60))), (33.05, ch('hw_rest')), (33.40, ch('hw_rest')), (33.55, ch('hw_press')),
            (33.65, ch('hw_press')), (33.90, ch('hw_tuck')), (35.75, ch('hw_tuck')), (36.00, ch('hw_rest')), (36.22, ch('hw_play')),
            (37.50, ch('hw_play')), (37.70, ch('hw_yay')), (38.10, ch('hw_yay')), (38.30, ch('hw_play')),
            (40.50, ch('hw_play')), (40.70, ch('hw_yay')), (41.10, ch('hw_yay')), (41.30, ch('hw_play')),
            (44.00, ch('hw_play')), (44.20, ch('hw_yay')), (44.50, ch('hw_yay')), (44.75, ch('hw_play'))]
    return Actor(teen, keys, lambda t: t >= 14.30, teen_mods)


def make_parent(par):
    P = HW
    hall_pose, hall_at = path_walk([(0.35, -0.45), (1.55, -0.45), (2.02, -0.50)], 27.50, 28.80, par, upper=P['hw_carry'], stride=0.45)
    in_pose, in_at = path_walk([(2.02, -0.25), (1.95, 0.55), (3.05, 1.55)], 32.55, 33.75, par, upper=lambda t: toss_upper(t))
    w_pose, w_at = path_walk([(3.05, 1.55), (2.15, 1.28)], 36.10, 36.80, par, upper=P['p_watch'], yaw_end=-90.0)
    HALL = dict(pose=hall_pose, at=hall_at, seat=None)
    IN = dict(pose=in_pose, at=in_at, seat=None)
    WK = dict(pose=w_pose, at=w_at, seat=None)
    st = lambda p, at: dict(pose=P[p] if isinstance(p, str) else p, at=at, seat=None)
    sit = lambda p: dict(pose=P[p], at=(2.48, 1.28, -90.0), seat=0.427)
    keys = [(0.0, HALL), (27.50, HALL), (28.80, HALL), (28.95, st('hw_carry', (2.02, -0.50, 0.0))), (31.05, st('hw_carry', (2.02, -0.50, 0.0))),
            (31.25, st('hw_carry', (2.02, -0.25, 0.0))), (31.45, st('hw_lean', (2.02, -0.25, 0.0))), (31.70, st('hw_lean', (2.02, -0.25, 0.0))),
            (31.95, st('hw_holdup', (2.02, -0.25, 0.0))), (32.55, st('hw_holdup', (2.02, -0.25, 0.0))),
            (32.56, IN), (33.75, IN), (33.90, st('p_watch', (3.05, 1.55, -75.0))), (36.10, st('p_watch', (3.05, 1.55, -75.0))),
            (36.12, WK), (36.95, WK), (37.20, sit('hw_play_p')), (37.50, sit('hw_play_p')), (37.70, sit('hw_yay_p')),
            (38.10, sit('hw_yay_p')), (38.30, sit('hw_play_p')), (40.50, sit('hw_play_p')), (40.70, sit('hw_drop_p')),
            (41.10, sit('hw_drop_p')), (41.30, sit('hw_play_p')), (44.00, sit('hw_play_p')), (44.20, sit('hw_yay_p')),
            (44.50, sit('hw_yay_p')), (44.75, sit('hw_play_p'))]
    return Actor(par, keys, lambda t: t >= 27.50, par_mods)


def toss_upper(t):
    q = dict(HW['p_walk_up'])
    if 33.00 <= t < 33.40:
        q['sh_r'] = q.get('sh_r', 0) + 30 * bump(t, 33.00, 0.40) + 20 * env(t, 33.00, 0.10, 0.0, 0.3)
    if t >= 33.10:                                           # the right hand is empty after the toss
        k = smooth((t - 33.10) / 0.3)
        q['sh_r_out'] = q['sh_r_out'] * (1 - k) + 5 * k
        q['elbow_r'] = q['elbow_r'] * (1 - k) + 14 * k
        q['sh_r'] = q['sh_r'] * (1 - k)
    return q


# ------------------------------------------------------------------------------------------- props
def rot_blend(A, B, u):
    """Blend two 4x4 rigid transforms (translation linear, rotation via SVD re-orthonormalisation)."""
    M = A * (1 - u) + B * u
    U, _, Vt = np.linalg.svd(M[:3, :3])
    Rm = U @ Vt
    if np.linalg.det(Rm) < 0:
        U[:, -1] *= -1; Rm = U @ Vt
    out = np.eye(4); out[:3, :3] = Rm; out[:3, 3] = M[:3, 3]
    return out


def hop(Wa, Wb, t, t0, t1, height=0.25):
    u = c01((t - t0) / (t1 - t0))
    M = rot_blend(Wa, Wb, smooth(u))
    M[:3, 3] = Wa[:3, 3] * (1 - u) + Wb[:3, 3] * u
    M[2, 3] += height * math.sin(math.pi * u)
    return M


def hand_mid(fig, q, M):
    Ms = fig.fk(q, M)
    p = fig.p
    hl = p['hand'][2]
    pts = [Ms[f'farm_{s}'] @ np.array([0, 0.004, -p['fore'] - hl * 0.6, 1.0]) for s in 'lr']
    return (pts[0][:3] + pts[1][:3]) / 2, [x[:3] for x in pts]


class Props:
    def __init__(self, teen_actor, par_actor):
        self.ta, self.pa = teen_actor, par_actor
        teen, par = teen_actor.fig, par_actor.fig
        # reference grips (segment-relative placements)
        q = HW['hw_play']; M = teen.root(q, (2.16, 1.90, -90.0), 0.0, 0.467)
        mid, _ = hand_mid(teen, q, M)
        W = T(*(mid + np.array([0.0, 0, 0.012]))) @ R('z', math.pi / 2) @ R('x', 0.35)
        self.ct_rel = np.linalg.inv(teen.fk(q, M)['farm_r']) @ W
        # teen's controller in the den drawer pocket (local u -0.52, v 0.40, z 0.642), riding the drawer
        self.ct_pocket = T(*G.L(-0.50, 0.40), 0.643) @ R('z', math.pi / 2)
        # book held up (hw_read)
        q = HW['hw_read']; M = teen.root(q, (2.16, 1.90, -90.0), 0.0, 0.467)
        mid, _ = hand_mid(teen, q, M)
        W = T(mid[0] - 0.01, 1.90, mid[2] + 0.075) @ R('z', math.radians(55)) @ R('y', math.pi / 2)
        self.bk_rel = np.linalg.inv(teen.fk(q, M)['farm_r']) @ W
        self.B0 = T(*G.L(0.48, 0.0), 0.740)
        # headphones on the head
        p = teen.p
        self.hp_rel = T(0, 0.012 * p['girth'], p['neck'] + 0.6 * p['head'][2] + 0.036) @ R('z', math.pi / 2)
        self.hp0 = T(*G.PHONES_C)
        # laundry on the parent's hands (hw_carry): centre 0.30 ahead, bottom just under the palms
        q = HW['hw_carry']; M = par.root(q, (2.02, -0.50, 0.0), 0.0, None)
        mid, _ = hand_mid(par, q, M)
        W = T(mid[0], mid[1] + 0.05, mid[2] - 0.035)
        self.ls_rel = np.linalg.inv(par.fk(q, M)['farm_r']) @ W
        # parent's controller inside the stack: one corner poking out of the stack's west side
        self.cp_in_stack = T(0.13, 0.02, 0.095) @ R('z', -0.5)
        # parent's controller in the left hand (hw_holdup) and in both hands seated (hw_play_p)
        q = HW['hw_holdup']; M = par.root(q, (2.02, -0.25, 0.0), 0.0, None)
        Ms = par.fk(q, M)
        hl = par.p['hand'][2]
        hp = Ms['farm_l'] @ np.array([0, 0.004, -par.p['fore'] - hl * 0.7, 1.0])
        W = T(*hp[:3]) @ T(0, 0.03, 0.0) @ R('x', 1.1)
        self.cp_hand = np.linalg.inv(Ms['farm_l']) @ W
        q = HW['hw_play_p']; M = par.root(q, (2.48, 1.28, -90.0), 0.0, 0.427)
        mid, _ = hand_mid(par, q, M)
        W = T(*(mid + np.array([0.0, 0, 0.012]))) @ R('z', math.pi / 2) @ R('x', 0.35)
        self.cp_seat = np.linalg.inv(par.fk(q, M)['farm_r']) @ W
        self.STACK_DESK = T(*G.L(0.51, -0.48), 0.740) @ R('z', 0.15)
        self.BOOK_DESK2 = T(*G.L(0.42, 0.05), 0.740) @ R('z', -0.25)

    # world placement of each prop's own frame
    def ctrl_teen(self, t):
        ta = self.ta
        hands = lambda t: ta.seg(t, 'farm_r') @ self.ct_rel
        drawer = lambda t: dn_drawer(t) @ self.ct_pocket
        if t < 25.25:
            return drawer(t)
        if t < 25.45:
            return hop(drawer(t), hands(t), t, 25.25, 25.45, 0.25)
        if t < 29.08:
            return hands(t)
        if t < 29.18:
            return hop(hands(t), drawer(t), t, 29.08, 29.18, 0.02)
        if t < 36.02:
            return drawer(t)
        if t < 36.22:
            return hop(drawer(t), hands(t), t, 36.02, 36.22, 0.25)
        return hands(t)

    def laundry(self, t):
        hands = lambda t: self.pa.seg(t, 'farm_r') @ self.ls_rel
        desk = lambda t: tt(t) @ self.STACK_DESK
        if t < 33.00:
            return hands(t)
        if t < 33.25:
            return hop(hands(t), desk(t), t, 33.00, 33.25, 0.20)
        return desk(t)

    def ctrl_par(self, t):
        pa = self.pa
        stack = lambda t: self.laundry(t) @ self.cp_in_stack
        hand = lambda t: pa.seg(t, 'farm_l') @ self.cp_hand
        seat = lambda t: pa.seg(t, 'farm_r') @ self.cp_seat
        if t < 31.75:
            return stack(t)
        if t < 31.95:
            return hop(stack(t), hand(t), t, 31.75, 31.95, 0.06)
        if t < 36.95:
            return hand(t)
        if t < 37.20:
            return rot_blend(hand(t), seat(t), smooth((t - 36.95) / 0.25))
        return seat(t)

    def book(self, t):
        """Book base frame (B0 at rest on the study desk at a = 0)."""
        held = lambda t: self.ta.seg(t, 'farm_r') @ self.bk_rel
        if t < 30.80:
            return tt(t) @ self.B0
        if t < 31.00:
            return hop(tt(t) @ self.B0, held(t), t, 30.80, 31.00, 0.05)
        if t < 32.30:
            return held(t)
        if t < 32.50:
            return hop(held(t), tt(t) @ self.BOOK_DESK2, t, 32.30, 32.50, 0.04)
        return tt(t) @ self.BOOK_DESK2

    def flap(self, t):
        """Right half of the book: pi = closed onto the left half; 0 = open flat."""
        if t < 16.32:
            return math.pi
        a = math.pi * (1 - eoc((t - 16.32) / 0.22))
        if 31.50 <= t < 31.75:
            a += math.radians(-35) * bump(t, 31.50, 0.25)
        return a

    def phones(self, t):
        stand = lambda t: tt(t) @ self.hp0
        head = lambda t: self.ta.seg(t, 'head') @ self.hp_rel
        if t < 25.55:
            return stand(t)
        if t < 25.80:
            return hop(stand(t), head(t), t, 25.55, 25.80, 0.30)
        return head(t)
