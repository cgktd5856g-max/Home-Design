"""kitprops: realistic props for the realism kit, with no readable text anywhere (the owner's rule).

Every helper adds triangles to a roomkit piece (so the pieces animate like any other) and registers its own materials
the first time: a plain roomkit colour for the code-renderer preview, plus a Blender look through polyhaven.py
(a generated abstract print from textures.make_print, or a Poly Haven fabric texture tinted to the colour).

    import kitprops as kp
    kp.packet('snacks', (x, y, z), (0.16, 0.06, 0.22), print_='confetti', palette='snack', seed=1)   # a crisp packet
    kp.boxed('tea', (x, y, z), (0.10, 0.07, 0.16), print_='stripes', palette='fresh', seed=2)         # boxed goods
    kp.folded('tees', x, y, z, (0.30, 0.26, 0.035), [(222, 104, 84), (60, 120, 190)], 6, rng)          # folded stack
    kp.tee('t1', x, y, z_rail, (124, 92, 158), axis='x', print_='motif')                              # hanging T-shirt
    kp.books('shelf1', x0, y, z, 14, rng, along='y', depth=0.2)                                       # books, no letters
    kp.jar('pasta', (x, y, z), 0.045, 0.16, fill='pasta')                                             # jar with contents
Positions: c = (x, y, z) is the centre of the base (the piece stands on z). yaw in degrees about z.
Poly Haven plants, fruit and kitchen items: polyhaven.model(piece, id, at=..., height=...) (e.g. potted_plant_01,
potted_plant_04, food_apple_01, bananas, croissant, wooden_bowl_01, ceramic_vase_01, wicker_basket_01).
"""
import math

import numpy as np

import roomkit as rk
from roomkit import R, T, about, ellipsoid, lathe, rbox, tube, xform

try:
    import polyhaven as ph
except Exception:                                    # the kit still builds (plain colours) without it
    ph = None

FILLS = {   # jar contents: (print kind, palette, tile m, preview colour)
    'pasta': ('leaves', [(236, 206, 140), (226, 190, 120), (246, 222, 160)], 0.03, (232, 200, 136)),
    'beans': ('dots', [(150, 64, 52), (196, 120, 90)], 0.025, (160, 76, 60)),
    'candy': ('confetti', 'kids', 0.04, (236, 140, 120)),
    'rice': ('melange', [(246, 242, 232), (226, 220, 206)], 0.02, (240, 236, 226)),
    'coffee': ('melange', [(92, 62, 44), (60, 40, 30)], 0.02, (84, 56, 40)),
    'lentils': ('dots', [(214, 120, 70), (236, 150, 90)], 0.02, (220, 128, 76)),
}


def _avg(palette):
    import textures
    pal = textures.PALETTES.get(palette, palette) if isinstance(palette, str) else palette
    a = np.array(pal, float)
    return tuple(int(v) for v in (a[0] * 0.5 + a.mean(0) * 0.5))


def print_mat(name, kind, palette='snack', seed=0, tile=(0.15, 0.15), rough=0.35, sheen=0.0, weave=None):
    """A material showing a generated abstract print (no text). The preview gets the print's average colour."""
    if name in rk.MATIDX:
        return name
    rk.mat(name, col=rk.srgb(*_avg(palette)), rough=rough, f0=0.04)
    if ph is not None:
        import textures
        path = textures.make_print(kind, seed, palette)
        try:
            ph.image(name, path, tile=tile if isinstance(tile, (tuple, list)) else (tile, tile), rough=rough, sheen=sheen,
                     normal_from=weave)
        except Exception as e:
            print(f'kitprops {name}: weave skipped ({e})')
            ph.image(name, path, tile=tile if isinstance(tile, (tuple, list)) else (tile, tile), rough=rough, sheen=sheen)
    return name


def fabric_mat(name, col, tex='cotton_jersey', tile=0.10):
    """A clothing material: colour col (sRGB) with a Poly Haven fabric weave in Blender."""
    if name in rk.MATIDX:
        return name
    rk.mat(name, col=rk.srgb(*col), rough=0.9)
    if ph is not None:
        try:
            ph.texture(name, tex, tile=tile, tint=rk.srgb(*col), rough=1.1, normal=0.9)
            ph.shade(name, sheen=0.4)
        except Exception as e:
            print(f'kitprops {name}: fabric skipped ({e})')
    return name


def plain_mat(name, col, rough=0.5, **shade):
    if name not in rk.MATIDX:
        rk.mat(name, col=rk.srgb(*col), rough=rough, f0=0.04)
        if ph is not None and shade:
            ph.shade(name, **shade)
    return name


def _place(PN, c, yaw):
    return xform(PN, T(*c) @ R('z', math.radians(yaw)))


# ------------------------------------------------------------------------------------------- packaging
def packet(inst, c, size=(0.16, 0.06, 0.22), print_='confetti', palette='snack', seed=0, yaw=0.0, mat=None):
    """A sealed snack packet: a pillowy bag (fat in the middle, thin at the sealed ends) with crimped seals at the top
    and bottom. size = (width, thickness, height); the wide faces face +-y before yaw."""
    w, d, h = size
    m = mat or print_mat(f'pk_{print_}_{palette if isinstance(palette, str) else "c"}_{seed}', print_, palette, seed, tile=(w * 1.02, h * 1.02))
    n = 14
    us, vs = np.linspace(-1, 1, n), np.linspace(-1, 1, n + 4)
    for sg in (1, -1):
        V = np.zeros((n, len(vs), 3))
        for i, u in enumerate(us):
            for j, v in enumerate(vs):
                th = d * 0.5 * max(0.0, (1 - abs(u) ** 4) * (1 - abs(v) ** 2.2)) ** 0.6 + 0.0015
                V[i, j] = (u * w / 2 * (1 - 0.04 * abs(v) ** 6), sg * th, h * 0.06 + (v + 1) / 2 * h * 0.88)
        rk.add(inst, _place(rk.grid_tris(V), c, yaw), m)
    for z0 in (0.0, h * 0.94):                       # crimped seals
        rk.add(inst, _place(rk.box(-w / 2, -0.002, z0, w / 2, 0.002, z0 + h * 0.06), c, yaw), m)


def boxed(inst, c, size=(0.10, 0.07, 0.16), print_='stripes', palette='fresh', seed=0, yaw=0.0, mat=None):
    """Boxed goods (tea, cereal, a gift box): a crisp carton with a printed abstract design."""
    w, d, h = size
    m = mat or print_mat(f'bx_{print_}_{palette if isinstance(palette, str) else "c"}_{seed}', print_, palette, seed,
                         tile=(max(w, d) * 1.0, h * 1.0), rough=0.45)
    rk.add(inst, _place(rbox((0, 0, h / 2), (w, d, h), 0.003, 3), c, yaw), m)


def can(inst, c, r=0.033, h=0.12, print_='waves', palette='berry', seed=0):
    """A tin can with a printed band and metal ends."""
    m = print_mat(f'cn_{print_}_{palette if isinstance(palette, str) else "c"}_{seed}', print_, palette, seed, tile=(2 * math.pi * r / 2, h), rough=0.3)
    mt = plain_mat('kit_tin', (200, 202, 206), rough=0.25, coat=0.3)
    rk.add(inst, lathe([(0, c[2] + h * 0.06), (r, c[2] + h * 0.06), (r, c[2] + h * 0.94), (0, c[2] + h * 0.94)], 28, c[:2]), m)
    rk.add(inst, lathe([(0, c[2]), (r * 0.96, c[2]), (r, c[2] + h * 0.06), (r * 0.9, c[2] + h * 0.06)], 28, c[:2]), mt)
    rk.add(inst, lathe([(r * 0.9, c[2] + h * 0.94), (r, c[2] + h * 0.94), (r * 0.96, c[2] + h), (0, c[2] + h)], 28, c[:2]), mt)


def jar(inst, c, r=0.045, h=0.16, fill='pasta', level=0.8, lid=(236, 236, 232)):
    """A clear glass jar with contents (FILLS: pasta, beans, candy, rice, coffee, lentils) and a lid."""
    kind, pal, tile, pc = FILLS[fill]
    fm = print_mat(f'jf_{fill}', kind, pal, 3, tile=tile, rough=0.6)
    gm = plain_mat('kit_glass', (238, 242, 240), rough=0.05, glass=True)
    lm = plain_mat(f'kit_lid_{lid[0]}_{lid[1]}_{lid[2]}', lid, rough=0.35)
    x, y, z = c
    rk.add(inst, lathe([(0, z + 0.004), (r * 0.9, z + 0.004), (r * 0.9, z + h * level)] + [(r * 0.9 * math.cos(a), z + h * level + 0.004 * math.sin(a)) for a in np.linspace(0, math.pi / 2, 4)], 26, (x, y)), fm)
    rk.add(inst, lathe([(0, z), (r * 0.94, z), (r, z + 0.01), (r, z + h * 0.9), (r * 0.86, z + h * 0.95), (r * 0.86, z + h * 0.96)], 30, (x, y)), gm)
    rk.add(inst, lathe(rk.rprof(r * 0.9, z + h * 0.95, z + h * 1.03, 0.004, 3), 30, (x, y)), lm)


# ------------------------------------------------------------------------------------------- clothes
def folded(inst, cx, cy, z0, size, cols, n, rng, axis='x', tex='cotton_jersey', prints=None):
    """A stack of folded clothes: each layer has a rounded fold roll on its front edge (toward -y for axis='x',
    toward -x for axis='y'). cols = list of sRGB colours; prints = optional list of print kinds (None = plain weave).
    Returns the top height."""
    sx, sy, sz = size
    z = z0
    for i in range(n):
        col = tuple(cols[i % len(cols)])
        pr = prints[i % len(prints)] if prints else None
        if pr:
            m = print_mat(f'fp_{pr}_{col[0]}_{col[1]}_{col[2]}', pr, [col, (250, 250, 248), (60, 120, 190), (250, 205, 90)], i,
                          tile=0.12, rough=0.85, sheen=0.4, weave='cotton_jersey')
        else:
            m = fabric_mat(f'ff_{tex}_{col[0]}_{col[1]}_{col[2]}', col, tex)
        jx, jy = rng.uniform(-0.006, 0.006, 2)
        kx, ky = rng.uniform(0.95, 1.0), rng.uniform(0.95, 1.0)
        c = (cx + jx, cy + jy, z + sz / 2)
        rk.add(inst, rbox(c, (sx * kx, sy * ky, sz * 0.92), sz * 0.42, 3), m)
        if axis == 'x':                              # the fold: a soft roll along the front edge
            yf = c[1] - sy * ky / 2 + sz * 0.42
            rk.add(inst, tube([(c[0] - sx * kx / 2 + 0.01, yf, c[2]), (c[0] + sx * kx / 2 - 0.01, yf, c[2])], sz * 0.5, 12), m)
        else:
            xf = c[0] - sx * kx / 2 + sz * 0.42
            rk.add(inst, tube([(xf, c[1] - sy * ky / 2 + 0.01, c[2]), (xf, c[1] + sy * ky / 2 - 0.01, c[2])], sz * 0.5, 12), m)
        z += sz * 0.96
    return z


def tee(inst, x, y, z_rail, col, axis='x', print_=None, seed=0, length=0.62, width=0.46, hanger=(232, 224, 210), facing=1):
    """A T-shirt on a hanger, flat and facing the room (shoulders along `axis`), hanging from a rail at z_rail.
    print_ = a print kind for the shirt (e.g. 'motif', 'stripes', 'dots'), or None for plain jersey."""
    col = tuple(col)
    zt = z_rail - 0.05
    if print_:
        nm = f'tp_{print_}_{col[0]}_{col[1]}_{col[2]}_{seed}_{x:.2f}_{y:.2f}'
        if nm not in rk.MATIDX:
            rk.mat(nm, col=rk.srgb(*col), rough=0.85)
            if ph is not None:
                import textures
                path = textures.make_print(print_, seed, [col, (250, 250, 248), (60, 120, 190), (250, 205, 90)])
                ctr = ((y if axis == 'y' else x), zt - length * 0.38)
                kw = dict(tile=(width * 0.95, width * 0.95), rough=0.85, sheen=0.4, centre=ctr if print_ == 'motif' else None)
                try:
                    ph.image(nm, path, normal_from='cotton_jersey', **kw)
                except Exception:
                    ph.image(nm, path, **kw)
        m = nm
    else:
        m = fabric_mat(f'ff_cotton_jersey_{col[0]}_{col[1]}_{col[2]}', col)
    hm = plain_mat(f'kit_hanger_{hanger[0]}', hanger, rough=0.4)
    yaw = 0.0 if axis == 'x' else 90.0
    P = []
    # body: a soft slab, a little fuller at the chest, falling straight to the hem
    nz, nu = 14, 12
    for sg in (1, -1):
        V = np.zeros((nu, nz, 3))
        for i, u in enumerate(np.linspace(-1, 1, nu)):
            for j, v in enumerate(np.linspace(0, 1, nz)):
                hw = width * (0.39 + 0.02 * math.sin(math.pi * v))
                th = 0.022 * (1 - abs(u) ** 4) ** 0.5 * (0.7 + 0.3 * math.sin(math.pi * min(1, v * 1.6))) + 0.002
                V[i, j] = (u * hw, sg * th + 0.004 * math.sin(u * 5 + v * 3 + seed), zt - 0.02 - v * (length - 0.02))
        P.append((rk.grid_tris(V), m))
    P.append((rbox((0, 0, zt - 0.02 - length), (width * 0.80, 0.008, 0.012), 0.004, 3), m))                 # hem
    for sg in (-1, 1):                                                                                      # sleeves
        sc = np.array([sg * width * 0.43, 0, zt - 0.075])
        P.append((xform(rbox(sc, (width * 0.24, 0.03, 0.17), 0.012, 3), about(sc, R('y', sg * -0.6))), m))
    P.append((ellipsoid((0, 0, zt - 0.02), (width * 0.39, 0.024, 0.035), 14), m))                           # shoulders
    P.append((tube([(-width * 0.40, 0, zt - 0.03), (0, 0, zt + 0.012), (width * 0.40, 0, zt - 0.03)], 0.006, 8), hm))
    P.append((tube([(0, 0, zt + 0.012), (0, 0, z_rail + 0.012), (0.012, 0, z_rail + 0.02)], 0.003, 6), plain_mat('kit_chrome', (200, 202, 206), rough=0.2, coat=0.5)))
    for PN, mm in P:
        rk.add(inst, _place(PN, (x, y, 0.0), yaw), mm)
    return m


# ------------------------------------------------------------------------------------------- books
BOOK_PAL = [(156, 176, 148), (234, 224, 204), (198, 124, 96), (64, 78, 112), (220, 176, 84), (242, 240, 236),
            (130, 160, 196), (176, 178, 180), (90, 140, 140), (206, 150, 150), (120, 92, 140), (182, 74, 64)]


def book_mats(pal=None):
    """One cloth-bound cover material per colour, each with one or two plain bands on the spine (no letters)."""
    out = []
    for k, col in enumerate(pal or BOOK_PAL):
        band = (250, 246, 236) if sum(col) < 450 else (60, 62, 70)
        out.append(print_mat(f'bk_spine_{col[0]}_{col[1]}_{col[2]}', 'spine', [col, band], k, tile=(0.3, 0.27), rough=0.7))
    return out


def books(inst, x0, y, z, n, rng, along='y', depth=0.19, h=(0.18, 0.27), pal=None, lean_last=True):
    """n books standing on a shelf, spines facing the room. along='y': they run along +y from y, spines facing -x at x0
    (depth runs +x). along='x': they run along +x from x0, spines facing -y at y (depth runs +y). Returns the end
    coordinate. Paper edges show on top in cream."""
    ms = book_mats(pal)
    page = plain_mat('kit_pages', (240, 234, 218), rough=0.8)
    pos = y if along == 'y' else x0
    for i in range(n):
        m = ms[int(rng.integers(len(ms)))]
        th, hh = float(rng.uniform(0.018, 0.042)), float(rng.uniform(*h))
        dd = depth * float(rng.uniform(0.85, 1.0))
        if along == 'y':
            rk.add(inst, rk.box(x0, pos, z, x0 + dd, pos + th, z + hh), m)
            rk.add(inst, rk.box(x0 + 0.004, pos + 0.002, z + hh + 0.0004, x0 + dd - 0.002, pos + th - 0.002, z + hh + 0.0012), page)
        else:
            rk.add(inst, rk.box(pos, y, z, pos + th, y + dd, z + hh), m)
            rk.add(inst, rk.box(pos + 0.002, y + 0.004, z + hh + 0.0004, pos + th - 0.002, y + dd - 0.002, z + hh + 0.0012), page)
        pos += th + 0.002
    return pos
