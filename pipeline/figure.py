"""figure: a friendly, faceless stand-in person (adult or child) made from roomkit primitives, posed by joint angles.

Mannequin style: smooth tapered limbs with ball joints, an egg head with no face or hair, mitten hands, one soft
colour. Every body segment is its own piece (<inst>_pelvis, <inst>_torso, <inst>_head, <inst>_uarm_l, ...), so a
pose change is just a set of rigid per-piece transforms: it works with Timeline.custom, the code renderer and Blender.

    import figure as fg
    # build(): the figure is built at rest in the pose and place you give (a static figure needs nothing else)
    mom = fg.figure('mom', 'adult', pose='stand', at=(0.55, 1.95, 115))              # at = (x, y, facing yaw)
    kid = fg.figure('kid', 'child', pose='sit', at=(2.25, 1.55, 90), seat=0.64)       # sitting on a 0.64 m surface
    # timeline(): animate it (each argument is a constant or a function of t)
    mom.animate(tl, pose=fg.track([(20.0, 'stand'), (20.5, 'reach_up'), (21.4, 'reach_up'), (21.9, 'stand')]),
                at=(1.5, 0.95, 180), visible=lambda t: t >= 19.0, pop=19.0)
    pose_fn, at_fn = fg.walk([(10.0, (0.5, 1.0, 90)), (12.0, (2.0, 1.0, 90))], kid)     # walk between points
    kid.animate(tl, pose=pose_fn, at=at_fn)

Placement: `at=(x, y, yaw)` puts the pelvis over (x, y), facing yaw degrees east of north (0 = facing +y, the same
convention as the camera), and drops the figure until its lowest foot touches `floor` (default 0). With `seat=z`
the pelvis/thighs rest on a surface at height z instead. `M=4x4` places the pelvis (hip-joint centre) directly.

Poses are dicts of joint angles in degrees (missing joints are 0, i.e. standing straight, arms hanging):
  spine / neck              bend forward (negative leans back, looks up)
  spine_twist / neck_turn   turn left;  spine_side: lean to the figure's right
  hip_l, hip_r              thigh forward / up       hip_l_out, hip_r_out   leg out to the side
  knee_l, knee_r            bend (shin goes back)    ankle_l, ankle_r       toes up (negative: on tiptoe)
  sh_l, sh_r                arm forward / up (180 = straight up)          sh_l_out, sh_r_out   arm out to the side
  sh_l_rot, sh_r_rot        twist the arm so the bent forearm points up when the arm is out (wave)
  elbow_l, elbow_r          bend the forearm forward / up
Presets in POSES: stand, sit, sit_desk, sit_floor, sit_knees, reach_up, reach_both, step_up, crouch, wave, plus walk_pose(phase).
lerp_pose(a, b, u), mirror(pose) (swap left and right), track(keys) (pose keyframes -> pose(t)), walk(keys, fig),
Figure.sit_pose(seat) (sitting with feet on the floor for any seat height).
"""
import math

import numpy as np

import roomkit as rk
from animkit import c01, smooth
from roomkit import R, S, T, about, ellipsoid, lathe, tube, xform

SEGS = ('pelvis', 'torso', 'head', 'uarm_l', 'farm_l', 'uarm_r', 'farm_r',
        'thigh_l', 'shin_l', 'foot_l', 'thigh_r', 'shin_r', 'foot_r')

# Body proportions (metres). Limb radii are listed from the top joint down (tube taper).
PROPS = {
    'adult': dict(                                   # about 1.68 m
        ankle=0.075, shin=0.42, thigh=0.43, hip=0.088, waist=0.10, chest=0.40, sh=(0.178, 0.343), neck=0.075,
        head=(0.080, 0.094, 0.112), upper=0.29, fore=0.25, girth=1.0, tz=1.0,
        r_hip=0.073, r_thigh=(0.074, 0.073, 0.067, 0.058, 0.050), r_knee=0.049,
        r_shin=(0.049, 0.051, 0.046, 0.039, 0.033), r_ankle=0.031, foot=(0.088, 0.25, 0.068, 0.055),
        r_sh=0.050, r_upper=(0.046, 0.044, 0.041, 0.037, 0.034), r_elbow=0.034,
        r_fore=(0.033, 0.034, 0.031, 0.027, 0.024), r_wrist=0.024, hand=(0.021, 0.042, 0.078), r_neck=0.043),
    'teen': dict(                                    # about 1.58 m (thirteen to fifteen): adult build, 0.94 scale
        ankle=0.071, shin=0.395, thigh=0.405, hip=0.083, waist=0.094, chest=0.376, sh=(0.162, 0.316), neck=0.072,
        head=(0.078, 0.092, 0.109), upper=0.273, fore=0.235, girth=0.88, tz=0.94,
        r_hip=0.065, r_thigh=(0.066, 0.065, 0.060, 0.052, 0.045), r_knee=0.044,
        r_shin=(0.044, 0.046, 0.041, 0.035, 0.030), r_ankle=0.028, foot=(0.082, 0.235, 0.063, 0.051),
        r_sh=0.045, r_upper=(0.041, 0.040, 0.037, 0.033, 0.031), r_elbow=0.031,
        r_fore=(0.030, 0.031, 0.028, 0.024, 0.022), r_wrist=0.022, hand=(0.019, 0.039, 0.073), r_neck=0.039),
    'child': dict(                                   # about 1.15 m (six or seven years old): bigger head, shorter legs
        ankle=0.05, shin=0.27, thigh=0.28, hip=0.062, waist=0.07, chest=0.27, sh=(0.121, 0.230), neck=0.05,
        head=(0.074, 0.086, 0.098), upper=0.19, fore=0.165, girth=0.72, tz=0.675,
        r_hip=0.053, r_thigh=(0.054, 0.053, 0.048, 0.042, 0.037), r_knee=0.036,
        r_shin=(0.036, 0.037, 0.034, 0.029, 0.025), r_ankle=0.024, foot=(0.064, 0.17, 0.05, 0.04),
        r_sh=0.037, r_upper=(0.034, 0.033, 0.031, 0.028, 0.026), r_elbow=0.026,
        r_fore=(0.025, 0.026, 0.024, 0.021, 0.019), r_wrist=0.019, hand=(0.016, 0.031, 0.054), r_neck=0.033),
}

# Pelvis and torso outlines for the adult, (half width, height); depth is a fraction of the width. Children scale them.
PELVIS = [(0.0, -0.100), (0.07, -0.096), (0.115, -0.080), (0.148, -0.050), (0.163, -0.010), (0.162, 0.040),
          (0.150, 0.085), (0.138, 0.120), (0.10, 0.150), (0.0, 0.160)]
TORSO = [(0.0, -0.06), (0.10, -0.055), (0.130, -0.03), (0.135, 0.02), (0.142, 0.08), (0.158, 0.15), (0.172, 0.22),
         (0.175, 0.28), (0.165, 0.33), (0.140, 0.37), (0.095, 0.395), (0.0, 0.41)]
DEPTH_PELVIS, DEPTH_TORSO = 0.70, 0.64

# Soft, clean colours (sRGB) with a satin finish. figure() registers the material it needs the first time.
COLOURS = {
    'fig_adult': (214, 216, 220),       # light cool grey: reads against warm white walls and oak
    'fig_child': (238, 214, 196),       # soft peach
    'fig_sage': (186, 200, 182),
    'fig_blue': (190, 204, 222),
    'fig_white': (240, 238, 234),
}


def materials(names=None, rough=0.48):
    """Register figure materials (all of COLOURS by default). Safe to call more than once."""
    for nm in (names or COLOURS):
        if nm not in rk.MATIDX:
            rk.mat(nm, col=rk.srgb(*COLOURS[nm]), rough=rough, f0=0.04)


# ------------------------------------------------------------------------------------------- poses
POSES = {
    'stand': dict(sh_l_out=5, sh_r_out=5, elbow_l=8, elbow_r=8),
    'sit': dict(hip_l=88, hip_r=88, knee_l=88, knee_r=88, spine=6, neck=8, sh_l=22, sh_r=22, sh_l_out=6, sh_r_out=6,
                elbow_l=46, elbow_r=46),
    'sit_desk': dict(hip_l=86, hip_r=86, knee_l=80, knee_r=80, ankle_l=-6, ankle_r=-6, spine=10, neck=12,
                     sh_l=42, sh_r=42, sh_l_out=8, sh_r_out=8, elbow_l=58, elbow_r=58),
    'reach_up': dict(sh_r=168, sh_r_out=6, elbow_r=10, sh_l=24, sh_l_out=10, elbow_l=22, spine=-5, neck=-24,
                     ankle_l=-16, ankle_r=-16, hip_l=2, hip_r=2),
    'reach_both': dict(sh_r=165, sh_l=165, sh_r_out=10, sh_l_out=10, elbow_r=14, elbow_l=14, spine=-6, neck=-26,
                       ankle_l=-16, ankle_r=-16),
    'step_up': dict(hip_r=58, knee_r=78, ankle_r=20, hip_l=-8, knee_l=6, ankle_l=6, spine=12, neck=4,
                    sh_l=28, sh_l_out=6, elbow_l=28, sh_r=-14, sh_r_out=6, elbow_r=18),
    'crouch': dict(hip_l=105, hip_r=105, knee_l=125, knee_r=125, ankle_l=22, ankle_r=22, spine=22, neck=10,
                   sh_l=40, sh_r=40, elbow_l=30, elbow_r=30, hip_l_out=10, hip_r_out=10),
    'wave': dict(sh_r=20, sh_r_out=78, sh_r_rot=85, elbow_r=105, sh_l_out=5, elbow_l=10, neck_turn=0),
    # on the floor or a cushion: seat=<surface height>. sit_floor: legs straight out, hands in the lap (feet rest on
    # the same surface). sit_knees: knees drawn up, forearms on the knees (give it seat = surface + 0.04).
    'sit_floor': dict(hip_l=90, hip_r=90, knee_l=4, knee_r=4, ankle_l=-30, ankle_r=-30, spine=8, neck=10,
                      sh_l=30, sh_r=30, sh_l_out=8, sh_r_out=8, elbow_l=40, elbow_r=40),
    'sit_knees': dict(hip_l=140, hip_r=140, knee_l=120, knee_r=120, ankle_l=-20, ankle_r=-20, spine=14, neck=6,
                      sh_l=62, sh_r=62, sh_l_out=10, sh_r_out=10, elbow_l=34, elbow_r=34),
}


def pose_of(p):
    return dict(POSES[p]) if isinstance(p, str) else dict(p)


def lerp_pose(a, b, u):
    """Blend two poses (names or dicts) joint by joint; u = 0 gives a, 1 gives b."""
    a, b = pose_of(a), pose_of(b)
    return {k: a.get(k, 0.0) + (b.get(k, 0.0) - a.get(k, 0.0)) * u for k in set(a) | set(b)}


def mirror(p):
    """Swap left and right (e.g. reach with the left arm)."""
    out = {}
    for k, v in pose_of(p).items():
        if k in ('spine_twist', 'spine_side', 'neck_turn'):
            out[k] = -v
        elif '_l' in k:
            out[k.replace('_l', '_r', 1)] = v
        elif '_r' in k:
            out[k.replace('_r', '_l', 1)] = v
        else:
            out[k] = v
    return out


def track(keys, ease=smooth):
    """keys = [(t, pose), ...] -> pose(t): held before the first and after the last key, eased between keys.
    A pose may also be a function of t (e.g. a walk cycle), which lets a walk blend into a standing pose."""
    keys = sorted(keys, key=lambda k: k[0])

    def at(i, t):
        p = keys[i][1]
        return p(t) if callable(p) else p

    def f(t):
        if t <= keys[0][0]:
            return pose_of(at(0, t))
        for i in range(len(keys) - 1):
            t0, t1 = keys[i][0], keys[i + 1][0]
            if t < t1:
                return lerp_pose(at(i, t), at(i + 1, t), ease((t - t0) / (t1 - t0)) if t1 > t0 else 1.0)
        return pose_of(at(len(keys) - 1, t))
    return f


def _gait_foot(g):
    """Foot pitch (deg, toes up) over the gait cycle, g in degrees: 0 heel strike, 180 toe-off."""
    ks = [(0, 12), (25, 0), (115, 0), (180, -30), (250, -4), (330, 8), (360, 12)]
    g %= 360
    for (a0, v0), (a1, v1) in zip(ks, ks[1:]):
        if g <= a1:
            u = (g - a0) / (a1 - a0)
            return v0 + (v1 - v0) * (0.5 - 0.5 * math.cos(math.pi * u))
    return ks[-1][1]


def walk_pose(phase, amount=1.0):
    """Walking pose at phase (cycles; one cycle = two steps). amount 0..1 blends from standing to a full stride."""
    a = 2 * math.pi * phase
    p = {}
    for side, sg in (('r', 1.0), ('l', -1.0)):
        aa = a if sg > 0 else a + math.pi
        s = math.sin(aa)
        hip = 24 * s
        knee = 5 + 55 * max(0.0, math.cos(aa + 0.5)) ** 1.3
        g = math.degrees(aa) - 90                       # 0 at heel strike (thigh furthest forward)
        p[f'hip_{side}'] = hip
        p[f'knee_{side}'] = knee
        p[f'ankle_{side}'] = _gait_foot(g) - (hip - knee)
        p[f'sh_{side}'] = -20 * s                       # the arm swings against its leg
        p[f'sh_{side}_out'] = 6
        p[f'elbow_{side}'] = 14 + 12 * max(0.0, -s)
    p['spine'] = 4
    p['spine_twist'] = 4 * math.sin(a)
    return lerp_pose('stand', p, c01(amount))


def walk(keys, fig=None, stride=None, ease=smooth, settle='stand'):
    """Walk through keys = [(t, (x, y, yaw)), ...] (yaw None: face the way it walks). Returns (pose_fn, at_fn)
    for Figure.animate. With the default ease the figure starts and stops at every key. The legs cycle with the distance
    covered (stride = one step, default 0.7 x leg length) and the stride opens over the first half step and closes over
    the last, so the feet come together as it stops. Where it stands still it holds the `settle` pose."""
    keys = sorted(keys, key=lambda k: k[0])
    if stride is None:
        stride = 0.7 * (fig.p['ankle'] + fig.p['shin'] + fig.p['thigh']) if fig is not None else 0.62
    pts = [np.array(k[1][:2], float) for k in keys]
    seg_len = [float(np.linalg.norm(pts[i + 1] - pts[i])) for i in range(len(keys) - 1)]
    cum = np.concatenate([[0.0], np.cumsum(seg_len)])

    def heading(i):
        d = pts[i + 1] - pts[i]
        return math.degrees(math.atan2(d[0], d[1]))

    yaws = []
    for i, k in enumerate(keys):
        y = k[1][2] if len(k[1]) > 2 else None
        if y is None:
            y = heading(min(i, len(keys) - 2)) if len(keys) > 1 else 0.0
        yaws.append(y)

    def where(t):
        if t <= keys[0][0]:
            return 0, 0.0, 0.0
        for i in range(len(keys) - 1):
            t0, t1 = keys[i][0], keys[i + 1][0]
            if t < t1:
                u = (t - t0) / (t1 - t0)
                h = 1e-3
                du = (ease(min(1.0, u + h)) - ease(max(0.0, u - h))) / (min(1.0, u + h) - max(0.0, u - h))
                return i, ease(u), seg_len[i] * du / (t1 - t0)
        return len(keys) - 2, 1.0, 0.0

    def at_fn(t):
        i, e, _ = where(t)
        if len(keys) == 1:
            return (*pts[0], yaws[0])
        p = pts[i] + (pts[i + 1] - pts[i]) * e
        dy = (yaws[i + 1] - yaws[i] + 180) % 360 - 180
        return (float(p[0]), float(p[1]), yaws[i] + dy * e)

    def pose_fn(t):
        i, e, _ = where(t)
        if len(keys) == 1:
            return pose_of(settle)
        d = cum[i] + seg_len[i] * e
        amt = smooth(min(e, 1 - e) * seg_len[i] / (0.5 * stride))
        return lerp_pose(settle, walk_pose(d / (2 * stride)), amt)
    return pose_fn, at_fn


# ------------------------------------------------------------------------------------------- the figure
class Figure:
    def __init__(self, inst, kind='adult', mat=None):
        assert kind in PROPS, f'kind must be one of {list(PROPS)}'
        self.inst, self.kind, self.p = inst, kind, PROPS[kind]
        self.mat = mat or ('fig_child' if kind == 'child' else 'fig_adult')
        if self.mat not in rk.MATIDX:
            assert self.mat in COLOURS, f'material {self.mat!r} is not registered: add it with rk.mat() or use one of {list(COLOURS)}'
            materials([self.mat])
        self.local = self._meshes()
        self.vtx = {s: np.unique(np.round(P.reshape(-1, 3), 6), axis=0) for s, (P, _) in self.local.items()}
        # what rests on a seat: the pelvis and the upper 40% of each thigh (the knees may reach past the seat edge)
        self.seat_vtx = {s: v[v[:, 2] >= -0.4 * self.p['thigh']] if s.startswith('thigh') else v for s, v in self.vtx.items()}
        self.bind = self.bind_inv = None
        self.build_pose, self.build_root = 'stand', np.eye(4)

    @property
    def pieces(self):
        return [f'{self.inst}_{s}' for s in SEGS]

    # -- geometry of each segment in its own frame (joint at the origin, limbs hanging along -z)
    def _meshes(self):
        p = self.p
        g, tz = p['girth'], p['tz']

        def cat(*parts):
            return np.concatenate([q[0] for q in parts]), np.concatenate([q[1] for q in parts])

        def ball(c, r, n=10):
            return ellipsoid(c, (r, r, r), n)

        def limb(L, radii):
            return tube([(0, 0, -L * k / (len(radii) - 1)) for k in range(len(radii))], list(radii), 14)

        out = {}
        out['pelvis'] = xform(lathe([(r * g, z * tz) for r, z in PELVIS], 32), S(1, DEPTH_PELVIS, 1))
        out['torso'] = xform(lathe([(r * g, z * tz) for r, z in TORSO], 32), S(1, DEPTH_TORSO, 1))
        hx, hy, hz = p['head']
        out['head'] = cat(tube([(0, 0, -0.03 * tz), (0, 0, p['neck'] + 0.03)], p['r_neck'], 14),
                          ellipsoid((0, 0.012 * g, p['neck'] + 0.6 * hz), (hx, hy, hz), 16))
        hw, hd, hl = p['hand']
        for side, sg in (('l', -1.0), ('r', 1.0)):
            out[f'uarm_{side}'] = cat(ball((0, 0, 0), p['r_sh']), limb(p['upper'], p['r_upper']),
                                      ball((0, 0, -p['upper']), p['r_elbow']))
            hand = ellipsoid((0, 0.004, -p['fore'] - hl * 0.92), (hw, hd, hl), 10)
            thumb_c = np.array([-sg * hw * 0.45, hd * 0.85, -p['fore'] - hl * 0.55])
            thumb = xform(ellipsoid(thumb_c, (hw * 0.6, hw * 0.6, hl * 0.42), 8), about(thumb_c, R('x', 0.45)))
            out[f'farm_{side}'] = cat(limb(p['fore'], p['r_fore']), ball((0, 0, -p['fore']), p['r_wrist']), hand, thumb)
            out[f'thigh_{side}'] = cat(ball((0, 0, 0), p['r_hip']), limb(p['thigh'], p['r_thigh']),
                                       ball((0, 0, -p['thigh']), p['r_knee']))
            out[f'shin_{side}'] = cat(limb(p['shin'], p['r_shin']), ball((0, 0, -p['shin']), p['r_ankle']))
            fw, fl, fh, heel = p['foot']                  # a low sole plus an instep that rises to the ankle
            sh_ = fh * 0.6
            sole = rk.rbox((0, fl / 2 - heel, -p['ankle'] + sh_ / 2), (fw, fl, sh_), sh_ * 0.48, 5)
            z0, z1 = -p['ankle'] + sh_ * 0.3, -p['ankle'] * 0.25      # inside the sole .. just under the ankle joint
            instep = ellipsoid((0, fl * 0.12, (z0 + z1) / 2), (fw * 0.46, fl * 0.36, (z1 - z0) / 2), 12)
            out[f'foot_{side}'] = cat(sole, instep)
        return out

    # -- forward kinematics: pose + pelvis transform -> 4x4 per segment
    def fk(self, pose, M):
        p, q = self.p, pose_of(pose)
        a = lambda k: math.radians(q.get(k, 0.0))
        out = {'pelvis': M}
        Mt = M @ T(0, 0, p['waist']) @ R('z', a('spine_twist')) @ R('y', a('spine_side')) @ R('x', -a('spine'))
        out['torso'] = Mt
        out['head'] = Mt @ T(0, 0, p['chest']) @ R('z', a('neck_turn')) @ R('x', -a('neck'))
        sx, sz = p['sh']
        for side, sg in (('l', -1.0), ('r', 1.0)):
            Mu = (Mt @ T(sg * sx, 0, sz) @ R('y', -sg * a(f'sh_{side}_out')) @ R('x', a(f'sh_{side}'))
                  @ R('z', -sg * a(f'sh_{side}_rot')))
            out[f'uarm_{side}'] = Mu
            out[f'farm_{side}'] = Mu @ T(0, 0, -p['upper']) @ R('x', a(f'elbow_{side}'))
            Mh = M @ T(sg * p['hip'], 0, 0) @ R('y', -sg * a(f'hip_{side}_out')) @ R('x', a(f'hip_{side}'))
            out[f'thigh_{side}'] = Mh
            Ms = Mh @ T(0, 0, -p['thigh']) @ R('x', -a(f'knee_{side}'))
            out[f'shin_{side}'] = Ms
            out[f'foot_{side}'] = Ms @ T(0, 0, -p['shin']) @ R('x', a(f'ankle_{side}'))
        return out

    def _minz(self, segs, Ms, vtx=None):
        vtx = vtx or self.vtx
        return min(float((vtx[s] @ Ms[s][2, :3]).min() + Ms[s][2, 3]) for s in segs)

    def root(self, pose, at, floor=0.0, seat=None):
        """Pelvis transform for at = (x, y, yaw): lowest foot on `floor`, or seated on a surface at height `seat`."""
        x, y, yaw = at
        M0 = T(x, y, 0.0) @ R('z', -math.radians(yaw))
        Ms = self.fk(pose, M0)
        if seat is not None:
            z = seat - self._minz(('pelvis', 'thigh_l', 'thigh_r'), Ms, self.seat_vtx)
        else:
            z = (floor or 0.0) - self._minz(('foot_l', 'foot_r', 'shin_l', 'shin_r'), Ms)
        return T(0, 0, z) @ M0

    def sit_pose(self, seat, floor=0.0, base='sit'):
        """A sitting pose for a seat at height `seat`: feet flat on the floor with upright shins when the legs reach,
        otherwise thighs level and the feet dangling (a child on a bed)."""
        p = self.p
        q = pose_of(base)
        knee_h = p['shin'] + p['ankle']
        lift = -self._minz(('pelvis', 'thigh_l', 'thigh_r'), self.fk(q, np.eye(4)), self.seat_vtx)   # hip joint above seat
        sd = (seat + lift - floor - knee_h) / p['thigh']
        if sd > math.sin(math.radians(40)):
            hip, knee = 86.0, 76.0
        else:
            hip = 90.0 - math.degrees(math.asin(max(-0.6, sd)))
            knee = hip
        for s in 'lr':
            q[f'hip_{s}'], q[f'knee_{s}'], q[f'ankle_{s}'] = hip, knee, 0.0
        return q

    # -- build and animate
    def build(self, pose='stand', M=None, at=None, floor=0.0, seat=None):
        """Add the segment pieces at rest in this pose and place (at = (x, y, yaw), or M = pelvis 4x4)."""
        if M is None:
            M = self.root(pose, at or (0.0, 0.0, 0.0), floor, seat)
        self.build_pose, self.build_root = pose_of(pose), M
        self.build_at, self.build_floor, self.build_seat = at, floor, seat
        self.bind = self.fk(pose, M)
        self.bind_inv = {s: np.linalg.inv(m) for s, m in self.bind.items()}
        for s in SEGS:
            rk.add(f'{self.inst}_{s}', xform(self.local[s], self.bind[s]), self.mat)
        return self

    def transforms(self, pose, M):
        """Per-piece transforms (relative to the built rest pose) for this pose and pelvis transform."""
        Ms = self.fk(pose, M)
        return {f'{self.inst}_{s}': Ms[s] @ self.bind_inv[s] for s in SEGS}

    def animate(self, tl, pose=None, at=None, M=None, floor=None, seat=None, visible=True, pop=None, sound=0.35):
        """Register Timeline.custom functions for every segment. pose / at / M / floor / seat / visible are constants or
        functions of t (defaults: what build() used). pop = time the figure pops in (scales up from its feet, with a
        landing sound of strength `sound`); before that it is hidden."""
        val = lambda v, t: v(t) if callable(v) else v
        pose = self.build_pose if pose is None else pose
        if M is None and at is None:
            at = self.build_at
            if at is None:
                M = self.build_root
        floor = self.build_floor if floor is None else floor
        seat = self.build_seat if (seat is None and at is self.build_at) else seat
        cache = {}

        def state(t):
            if t in cache:
                return cache[t]
            vis = bool(val(visible, t)) and (pop is None or t >= pop)
            q = val(pose, t)
            Mr = val(M, t) if M is not None else self.root(q, val(at, t), val(floor, t), val(seat, t))
            rel = self.transforms(q, Mr)
            if pop is not None and t >= pop:
                tau = t - pop
                s = 0.55 + 0.45 * smooth(tau / 0.2) if tau < 0.2 else tl.settle(tau - 0.2, 0.02)
                Pv = about((Mr[0, 3], Mr[1, 3], val(floor, t) or 0.0), S(s, s, s))
                rel = {k: Pv @ m for k, m in rel.items()}
            if len(cache) > 64:
                cache.clear()
            cache[t] = (rel, vis)
            return cache[t]

        for name in self.pieces:
            tl.custom(name, lambda t, name=name: (state(t)[0][name], state(t)[1]))
        if pop is not None:
            tl.ev(pop + 0.2, self.inst, sound, 'tick')
        return self


def figure(inst, kind='adult', pose='stand', M=None, at=None, floor=0.0, seat=None, mat=None):
    """Build a stand-in person as pieces <inst>_<segment>, at rest in `pose`. Returns the Figure (call .animate later).
    kind 'adult' (about 1.68 m), 'teen' (about 1.58 m) or 'child' (about 1.15 m); mat defaults to fig_adult / fig_child (see COLOURS)."""
    return Figure(inst, kind, mat).build(pose, M=M, at=at, floor=floor, seat=seat)


# ------------------------------------------------------------------------------------------- people (realism kit)
# Kinds 'woman', 'man', 'boy' and 'girl' read as people in a render, not mannequins: human proportions, a sculpted
# head with hair (long, bun, pony or short), skin, and clothes as separate materials (top, trousers, shoes) with a
# fabric texture in Blender. Same segments, poses, walk and sit API as the mannequins, so existing timelines just work.
#     mom = fg.figure('mom', 'woman', pose='stand', at=(2.0, 2.5, 0))
#     kid = fg.figure('kid', 'boy', at=(1.0, 1.0, 90), look=dict(top=(226, 92, 72), print='motif'))
# look keys (sRGB 0..255): skin, top, bottom, shoes, sole, hair, hair_style ('long' | 'bun' | 'pony' | 'short'),
# sleeves ('short' | 'long'), print (a textures.PRINT_KINDS name for an all-over print on the top, or None),
# fabric (True: Poly Haven cotton and denim textures on the clothes in Blender).
def _scaled(base, k, kg=None, head=1.0, **over):
    """A PROPS entry scaled from `base`: lengths by k, radii by kg (default k), the head by head."""
    kg = k if kg is None else kg
    out = {}
    for key, v in PROPS[base].items():
        if key in ('girth', 'tz'):
            out[key] = v * (kg if key == 'girth' else k)
        elif key == 'head':
            out[key] = tuple(x * head for x in v)
        elif key.startswith('r_') or key == 'hand' or key == 'foot':
            out[key] = tuple(x * kg for x in v) if isinstance(v, tuple) else v * kg
        elif key == 'sh':
            out[key] = (v[0] * kg, v[1] * k)
        else:
            out[key] = v * k
    out.update(over)
    return out


PROPS['woman'] = _scaled('adult', 0.985, 0.92, head=0.97, sh=(0.160, 0.336))           # about 1.65 m
PROPS['man'] = _scaled('adult', 1.06, 1.07, head=1.0)                                  # about 1.78 m
PROPS['boy'] = _scaled('child', 1.06, 1.0, head=0.97)                                  # about 1.21 m (seven or eight)
PROPS['girl'] = _scaled('child', 1.05, 0.96, head=0.97)                                # about 1.20 m

PERSON_KINDS = ('woman', 'man', 'boy', 'girl')
LOOKS = {
    'woman': dict(skin=(234, 196, 172), top=(124, 92, 158), bottom=(232, 230, 226), shoes=(240, 240, 238), sole=(250, 250, 250),
                  hair=(40, 30, 26), hair_style='long', sleeves='long', print=None, fabric=True),
    'man': dict(skin=(214, 170, 140), top=(70, 92, 128), bottom=(198, 182, 156), shoes=(242, 242, 240), sole=(250, 250, 250),
                hair=(44, 34, 28), hair_style='short', sleeves='short', print=None, fabric=True),
    'boy': dict(skin=(236, 200, 176), top=(222, 104, 84), bottom=(62, 78, 116), shoes=(240, 242, 246), sole=(250, 250, 250),
                hair=(86, 60, 42), hair_style='short', sleeves='short', print='stripes', fabric=True),
    'girl': dict(skin=(232, 192, 166), top=(250, 206, 96), bottom=(110, 136, 176), shoes=(236, 150, 160), sole=(250, 250, 250),
                 hair=(70, 46, 32), hair_style='pony', sleeves='short', print='dots', fabric=True),
}
ROLES = ('skin', 'top', 'bottom', 'shoes', 'sole', 'hair')
# the people's torso: squarer shoulders that cover the shoulder joints (the mannequin's TORSO stays as it was)
TORSO_PERSON = [(0.0, -0.06), (0.10, -0.055), (0.130, -0.03), (0.135, 0.02), (0.142, 0.08), (0.158, 0.15), (0.176, 0.22),
                (0.192, 0.28), (0.198, 0.315), (0.186, 0.348), (0.150, 0.375), (0.095, 0.398), (0.0, 0.41)]


def _hair_shell(c, rad, front, back, p, thick, n_az=44, n_pol=18):
    """Sculpted hair: a shell over the skull ellipsoid (centre c, radii rad) from the crown down to a hairline at polar
    angle `front` degrees over the forehead and `back` at the nape (sides in between, shaped by p), `thick` metres of
    volume on top, thinning to the hairline so it sits on the skin there."""
    c, rad = np.array(c, float), np.array(rad, float)
    V = np.zeros((n_az, n_pol, 3)); Nn = np.zeros_like(V)
    for i in range(n_az):
        ph = 2 * math.pi * i / n_az                       # 0 = front (+y)
        tmax = math.radians(back + (front - back) * ((1 + math.cos(ph)) / 2) ** p)
        for j in range(n_pol):
            u = j / (n_pol - 1)
            th = tmax * u
            d = np.array([math.sin(th) * math.sin(ph), math.sin(th) * math.cos(ph), math.cos(th)])
            t = thick * (1 - u ** 3) + 0.0012
            q = d * rad
            nn = d / rad; nn /= np.linalg.norm(nn)
            V[i, j] = c + q + nn * t; Nn[i, j] = nn
    V = V[:, ::-1]; Nn = Nn[:, ::-1]
    return rk.grid_tris(V, Nn, closed_u=True)


class Person(Figure):
    """A person (kind in PERSON_KINDS): same segments and API as Figure, several materials per segment."""
    def __init__(self, inst, kind='woman', look=None):
        assert kind in PERSON_KINDS, f'kind must be one of {PERSON_KINDS}'
        self.look = dict(LOOKS[kind], **(look or {}))
        self.mats = {r: f'{inst}_{r}' for r in ROLES}
        for r in ROLES:
            if self.mats[r] not in rk.MATIDX:
                rough = dict(skin=0.5, hair=0.42, sole=0.6, shoes=0.45).get(r, 0.85)
                rk.mat(self.mats[r], col=rk.srgb(*self.look[r]), rough=rough, f0=0.04 if r in ('skin', 'hair', 'shoes') else 0.0)
        self._kit(inst)
        super().__init__(inst, kind, mat=self.mats['skin'])

    def _kit(self, inst):
        """Blender-only shading: skin subsurface, hair strands, fabric weave on the clothes (skipped offline)."""
        try:
            import polyhaven as ph
        except Exception:
            return
        ph.shade(self.mats['skin'], sheen=0.25, rough=0.5)       # subsurface cost 14 s a frame at 720x1280
        ph.shade(self.mats['hair'], hair=True, rough=0.38)
        ph.shade(self.mats['shoes'], sheen=0.2)
        if not self.look.get('fabric', True):
            return
        lin = lambda c: rk.srgb(*c)
        try:
            pr = self.look.get('print')
            if pr:
                import textures
                path = textures.make_print(pr, seed=sum(map(ord, inst)) % 97, palette=[tuple(self.look['top']), (250, 250, 248), (60, 120, 190), (255, 205, 90)])
                ph.image(self.mats['top'], path, tile=(0.16, 0.16), sheen=0.4, normal_from='cotton_jersey', rough=0.85)
            else:
                ph.texture(self.mats['top'], 'cotton_jersey', tile=0.10, tint=lin(self.look['top']), rough=1.1, normal=0.9, detail=0.5)
            b = self.look['bottom']
            ph.texture(self.mats['bottom'], 'denim_fabric' if (b[2] > b[0] + 15 and max(b) < 200) else 'cotton_jersey',
                       tile=0.12, tint=lin(self.look['bottom']), normal=0.9, detail=0.45)
        except Exception as e:                       # offline: plain colours (the preview never needs the textures)
            print(f'figure {inst}: fabric textures skipped ({e})')

    def _meshes(self):
        p, lk = self.p, self.look
        g, tz = p['girth'], p['tz']
        woman = self.kind in ('woman', 'girl')
        parts = {s: [] for s in SEGS}

        def put(seg, role, PN):
            parts[seg].append((PN, role))

        def ball(c, r, n=12):
            return ellipsoid(c, (r, r, r), n)

        def limb(z0, L, radii, n=18):
            k = len(radii) - 1
            return tube([(0, 0, z0 - L * i / k) for i in range(k + 1)], list(radii), n)

        # pelvis + torso: trousers and top, a soft hem where the top overlaps the waistband
        pel = [(r * g * (1.04 if woman else 1.0), z * tz) for r, z in PELVIS]
        put('pelvis', 'bottom', xform(lathe(pel, 36), S(1, DEPTH_PELVIS, 1)))
        tor = [(r * g * (0.97 if woman else 1.05 if self.kind == 'man' else 1.0), z * tz) for r, z in TORSO_PERSON]
        put('torso', 'top', xform(lathe(tor, 36), S(1, DEPTH_TORSO, 1)))
        sx_, sz_ = p['sh']
        for sx in (-1, 1):                           # shoulder yokes: cover the top of each arm where it meets the torso
            put('torso', 'top', ellipsoid((sx * sx_ * 0.96, -0.004, sz_ - 0.036), (0.060 * g, 0.054 * g, 0.050 * g), 14))
        hem_r = PELVIS[-2][0] * g * 1.08
        put('torso', 'top', xform(lathe([(hem_r * 0.92, -0.075 * tz), (hem_r * 1.03, -0.06 * tz), (hem_r * 1.02, 0.0), (hem_r * 0.9, 0.02 * tz)], 36),
                                  S(1, DEPTH_TORSO * 1.12, 1)))
        if self.kind == 'woman':
            put('torso', 'top', ellipsoid((0, 0.058 * g, 0.235 * tz), (0.105 * g, 0.045 * g, 0.055 * tz), 14))   # soft bust line

        # head: neck, skull, nose and ears in skin; hair as sculpted shells
        hx, hy, hz = p['head']
        zc = p['neck'] + 0.6 * hz
        put('head', 'skin', tube([(0, 0, -0.03 * tz), (0, 0.004, p['neck'] + 0.03)], p['r_neck'] * (1.22 if woman else 1.38), 16))
        put('head', 'skin', ellipsoid((0, 0.010 * g, zc + 0.012 * hz), (hx, hy, hz * 0.94), 20))
        put('head', 'skin', xform(ellipsoid((0, 0.010 * g + hy * 0.93, zc - 0.16 * hz), (hx * 0.085, hy * 0.11, hz * 0.15), 10),
                                  about((0, 0.010 * g + hy * 0.93, zc - 0.16 * hz), R('x', -0.35))))        # nose
        for sx in (-1, 1):
            put('head', 'skin', ellipsoid((sx * hx * 0.97, -0.004, zc - 0.05 * hz), (hx * 0.10, hy * 0.17, hz * 0.24), 10))
        style = lk.get('hair_style', 'short')
        sk_c, sk_r = (0, 0.010 * g, zc + 0.012 * hz), (hx, hy, hz * 0.94)
        if style == 'short':
            put('head', 'hair', _hair_shell(sk_c, sk_r, 48, 112, 1.5, 0.012))
        else:
            put('head', 'hair', _hair_shell(sk_c, sk_r, 42, 128, 1.1, 0.013))
        if style == 'long':                          # side curtains over the ears, and the length down the back
            for sx in (-1, 1):
                put('head', 'hair', ellipsoid((sx * hx * 0.86, -hy * 0.22, zc - 0.40 * hz), (hx * 0.26, hy * 0.62, hz * 0.85), 14))
            for zf, w, d in ((-0.25, 1.0, 0.62), (-0.75, 1.03, 0.52), (-1.25, 1.0, 0.42)):
                put('head', 'hair', ellipsoid((0, -hy * 0.42, zc + zf * hz), (hx * w, hy * d, hz * 0.62), 16))
            put('head', 'hair', ellipsoid((0, -hy * 0.48, zc - 1.65 * hz), (hx * 0.92, hy * 0.32, hz * 0.42), 14))
        elif style == 'bun':
            put('head', 'hair', ellipsoid((0, -0.80 * hy, zc + 0.95 * hz), (hx * 0.52, hy * 0.48, hz * 0.42), 14))
        elif style == 'pony':
            put('head', 'hair', ellipsoid((0, -0.95 * hy, zc + 0.35 * hz), (hx * 0.32, hy * 0.30, hz * 0.30), 12))
            put('head', 'hair', tube([(0, -1.05 * hy, zc + 0.3 * hz), (0, -1.18 * hy, zc - 0.3 * hz), (0, -1.12 * hy, zc - 1.0 * hz)],
                                     [hx * 0.28, hx * 0.30, hx * 0.12], 14))

        hw, hd, hl = p['hand']
        long_sl = lk.get('sleeves', 'short') == 'long'
        for side, sg in (('l', -1.0), ('r', 1.0)):
            U, Fo = p['upper'], p['fore']
            ru, rf = p['r_upper'], p['r_fore']
            put(f'uarm_{side}', 'top', ball((0, -0.004, -0.022), p['r_sh'] * 0.8, 14))
            if long_sl:
                put(f'uarm_{side}', 'top', limb(-0.022, U - 0.022, [r * 1.18 for r in ru]))
                put(f'uarm_{side}', 'top', ball((0, 0, -U), p['r_elbow'] * 1.18))
                put(f'farm_{side}', 'top', limb(0, Fo * 0.9, [r * 1.2 for r in rf]))
                put(f'farm_{side}', 'top', tube([(0, 0, -Fo * 0.86), (0, 0, -Fo * 0.93)], rf[-1] * 1.32, 18))    # cuff
                put(f'farm_{side}', 'skin', limb(-Fo * 0.8, Fo * 0.2, [rf[-2], rf[-1]]))
            else:
                put(f'uarm_{side}', 'top', limb(-0.022, U * 0.5 - 0.022, [ru[0] * 1.14, ru[1] * 1.2, ru[2] * 1.26]))   # short sleeve
                put(f'uarm_{side}', 'skin', limb(-U * 0.4, U * 0.6, ru[2:]))
                put(f'uarm_{side}', 'skin', ball((0, 0, -U), p['r_elbow']))
                put(f'farm_{side}', 'skin', limb(0, Fo, rf))
            put(f'farm_{side}', 'skin', ball((0, 0, -Fo), p['r_wrist']))
            put(f'farm_{side}', 'skin', ellipsoid((0, 0.004, -Fo - hl * 0.92), (hw, hd, hl), 12))
            tc = np.array([-sg * hw * 0.45, hd * 0.85, -Fo - hl * 0.55])
            put(f'farm_{side}', 'skin', xform(ellipsoid(tc, (hw * 0.6, hw * 0.6, hl * 0.42), 8), about(tc, R('x', 0.45))))
            # legs: trousers over thigh and shin, a slightly flared hem, shoes
            Th, Sh = p['thigh'], p['shin']
            put(f'thigh_{side}', 'bottom', ball((0, 0, 0), p['r_hip'] * 1.08, 14))
            put(f'thigh_{side}', 'bottom', limb(0, Th, [r * 1.1 for r in p['r_thigh']]))
            put(f'thigh_{side}', 'bottom', ball((0, 0, -Th), p['r_knee'] * 1.12))
            rs = list(p['r_shin'])
            put(f'shin_{side}', 'bottom', limb(0, Sh * 0.97, [rs[0] * 1.12, rs[1] * 1.12, rs[2] * 1.1, rs[3] * 1.12, rs[3] * 1.22]))
            put(f'shin_{side}', 'skin', ball((0, 0, -Sh), p['r_ankle']))
            fw, fl, fh, heel = p['foot']
            sh_ = fh * 0.38
            put(f'foot_{side}', 'sole', rk.rbox((0, fl / 2 - heel, -p['ankle'] + sh_ / 2), (fw * 1.04, fl * 1.02, sh_), sh_ * 0.45, 5))
            z0, z1 = -p['ankle'] + sh_ * 0.7, -p['ankle'] * 0.15
            put(f'foot_{side}', 'shoes', ellipsoid((0, fl * 0.13, (z0 + z1) / 2), (fw * 0.5, fl * 0.47, (z1 - z0) / 2 + 0.004), 14))
        self.parts = parts
        return {s: (np.concatenate([q[0][0] for q in parts[s]]), np.concatenate([q[0][1] for q in parts[s]])) for s in SEGS}

    def build(self, pose='stand', M=None, at=None, floor=0.0, seat=None):
        if M is None:
            M = self.root(pose, at or (0.0, 0.0, 0.0), floor, seat)
        self.build_pose, self.build_root = pose_of(pose), M
        self.build_at, self.build_floor, self.build_seat = at, floor, seat
        self.bind = self.fk(pose, M)
        self.bind_inv = {s: np.linalg.inv(m) for s, m in self.bind.items()}
        for s in SEGS:
            for PN, role in self.parts[s]:
                rk.add(f'{self.inst}_{s}', xform(PN, self.bind[s]), self.mats[role])
        return self


def person(inst, kind='woman', pose='stand', M=None, at=None, floor=0.0, seat=None, look=None):
    """Build a person (kind in PERSON_KINDS) as pieces <inst>_<segment>. Same API as figure(); look = see LOOKS."""
    return Person(inst, kind, look).build(pose, M=M, at=at, floor=floor, seat=seat)


_figure_mannequin = figure


def figure(inst, kind='adult', pose='stand', M=None, at=None, floor=0.0, seat=None, mat=None, look=None):
    """Build a stand-in person as pieces <inst>_<segment>, at rest in `pose`. Returns the Figure (call .animate later).
    Mannequins: kind 'adult' (about 1.68 m), 'teen' (about 1.58 m) or 'child' (about 1.15 m); mat defaults to fig_adult /
    fig_child (see COLOURS). People (realism kit): kind 'woman', 'man', 'boy' or 'girl', styled with look (see LOOKS)."""
    if kind in PERSON_KINDS:
        return person(inst, kind, pose, M=M, at=at, floor=floor, seat=seat, look=look)
    return _figure_mannequin(inst, kind, pose, M=M, at=at, floor=floor, seat=seat, mat=mat)
