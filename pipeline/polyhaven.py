#!/usr/bin/env python3
"""polyhaven: CC0 Poly Haven models and PBR textures for roomkit projects (the realism kit).

Three layers, all in this file:

1. Download (plain Python, no bpy). Assets land in .render/assets/ (never committed) with a cache: a second call costs
   nothing. The API is https://api.polyhaven.com (assets, info, files); files come from dl.polyhaven.org.
       python3 pipeline/polyhaven.py search models plants            # ids in a category (optional search word)
       python3 pipeline/polyhaven.py search textures wood oak
       python3 pipeline/polyhaven.py get texture laminate_floor_02 [1k|2k]
       python3 pipeline/polyhaven.py get model potted_plant_01 [1k]

2. Project side (inside project.build(), after the room's own materials):
       import polyhaven as ph
       ph.texture('floor', 'laminate_floor_02')                 # a roomkit material now renders with that PBR set
       ph.texture('oak_x', 'oak_veneer_01', tile=0.9, rot=90, tint=srgb(214, 184, 146))
       ph.image('pk_a', '/abs/path/print.png', tile=(0.12, 0.12))  # any image (a generated print), box-projected
       ph.shade('skin_a', subsurface=0.25)                      # extra shading on a plain roomkit material
       ph.model('plant1', 'potted_plant_01', at=(x, y, z), yaw=30, height=0.55)   # a piece like any other
       ph.credits('rooms/<slug>')                               # writes rooms/<slug>/CREDITS.md
   `model()` adds a bounding-box proxy as the piece, so the code renderer, probes, previews, hh_metrics and every
   timeline helper (drop, slide, appear, custom ...) work unchanged. Blender swaps the proxy for the real model and
   gives it the proxy's animation. Textures keep the roomkit colour in the preview.
   Real-world scale: every mesh gets box-projected UVs in metres (rest pose), so `tile` is the size in metres of one
   repeat of the texture. The default tile is Poly Haven's own real-world size for that asset.

3. Blender side: pipeline/blender_render.py calls blender_material() and blender_model() (needs bpy).
"""
import json
import math
import os
import sys
import time
import urllib.request

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
ASSETS = os.environ.get('PH_ASSETS', os.path.join(ROOT, '.render', 'assets'))
API = 'https://api.polyhaven.com'
UA = {'User-Agent': 'roomkit-realism-kit/1.0'}

TEXTURES = {}     # roomkit material name -> spec (PBR set or image)
SHADE = {}        # roomkit material name -> extra shading (subsurface, sheen, hair, coat)
MODELS = {}       # piece name -> spec
USED = {}         # asset id -> 'model' | 'texture'


# ------------------------------------------------------------------------------------------- download + cache
def _get(url, path=None, tries=4):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            if path:
                os.makedirs(os.path.dirname(path), exist_ok=True)
                tmp = path + '.part'
                with open(tmp, 'wb') as f:
                    f.write(data)
                os.replace(tmp, path)
            return data
        except Exception as e:                          # network hiccup: back off and retry
            if k == tries - 1:
                raise RuntimeError(f'polyhaven: could not fetch {url}: {e}')
            time.sleep(2 ** k)


def _json(endpoint, cache_name):
    path = os.path.join(ASSETS, '_api', cache_name)
    if os.path.exists(path):
        return json.load(open(path))
    data = json.loads(_get(f'{API}/{endpoint}'))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(data, open(path, 'w'))
    return data


def search(kind='models', category=None, word=None):
    """{id: info} of Poly Haven assets. kind 'models' | 'textures' | 'hdris'; category e.g. 'plants', 'wood', 'fabric'."""
    q = f'assets?t={kind}' + (f'&c={urllib.request.quote(category)}' if category else '')
    d = _json(q, f'assets_{kind}_{category or "all"}.json')
    if word:
        w = word.lower()
        d = {k: v for k, v in d.items() if w in k.lower() or w in v.get('name', '').lower()
             or any(w in t.lower() for t in v.get('tags', []))}
    return d


def info(aid):
    return _json(f'info/{aid}', f'info_{aid}.json')


def files(aid):
    return _json(f'files/{aid}', f'files_{aid}.json')


def _pick(d, res):
    for r in (res, '1k', '2k', '4k'):
        if r in d:
            return d[r]
    raise KeyError(f'no resolution in {list(d)}')


def fetch_texture(aid, res='1k'):
    """Download diffuse, roughness and GL normal maps (jpg). Returns a dict with the paths, the real size in metres
    and the diffuse's mean linear colour (for tinting)."""
    d = os.path.join(ASSETS, 'textures', aid, res)
    meta_p = os.path.join(d, 'meta.json')
    if os.path.exists(meta_p):
        return json.load(open(meta_p))
    fl = files(aid)
    out = {'id': aid, 'res': res}
    for key, names in (('diff', ('Diffuse', 'diff')), ('rough', ('Rough', 'rough')), ('nor', ('nor_gl',)),
                       ('arm', ('arm',))):
        name = next((n for n in names if n in fl), None)
        if name is None:
            continue
        ent = _pick(fl[name], res)
        f = ent.get('jpg') or ent.get('png')
        p = os.path.join(d, os.path.basename(f['url']))
        if not os.path.exists(p):
            _get(f['url'], p)
        out[key] = p
    dims = info(aid).get('dimensions') or [2000, 2000]
    out['size_m'] = [float(dims[0]) / 1000.0, float(dims[1]) / 1000.0]
    try:
        import cv2
        im = cv2.imread(out['diff'])[:, :, ::-1].astype(np.float32) / 255.0
        lin = np.where(im <= 0.04045, im / 12.92, ((im + 0.055) / 1.055) ** 2.4)
        out['mean'] = [float(v) for v in lin.reshape(-1, 3).mean(0)]
    except Exception:
        out['mean'] = [0.5, 0.5, 0.5]
    json.dump(out, open(meta_p, 'w'), indent=1)
    return out


def fetch_model(aid, res='1k'):
    """Download a model as glTF (+ bin + jpg textures). Returns {'gltf': path, 'dims_m': [x, y, z], ...}."""
    d = os.path.join(ASSETS, 'models', aid, res)
    meta_p = os.path.join(d, 'meta.json')
    if os.path.exists(meta_p):
        return json.load(open(meta_p))
    ent = _pick(files(aid)['gltf'], res)['gltf']
    main = os.path.join(d, os.path.basename(ent['url']))
    for rel, inc in ent.get('include', {}).items():
        p = os.path.join(d, rel)
        if not os.path.exists(p):
            _get(inc['url'], p)
    if not os.path.exists(main):
        _get(ent['url'], main)
    dims = info(aid).get('dimensions') or [300, 300, 300]
    out = {'id': aid, 'res': res, 'gltf': main, 'dims_m': [float(v) / 1000.0 for v in dims]}
    json.dump(out, open(meta_p, 'w'), indent=1)
    return out


# ------------------------------------------------------------------------------------------- project side
def texture(mat, aid, tile=None, rot=0.0, tint=None, tint_amount=1.0, res='1k', rough=None, normal=1.0, bright=1.0, detail=1.0,
            grain=None):
    """Render roomkit material `mat` with Poly Haven texture set `aid` in Blender.
    tile: metres per repeat (number or (u, v)); default the asset's real size. rot: degrees, turns the pattern
    (e.g. 90 to run floor boards or grain the other way). tint: linear RGB; the texture's own detail is kept but its
    average colour becomes `tint` (tint_amount 0..1 blends from the photo colour). rough: multiply the roughness map.
    normal: normal-map strength. bright: multiply the colour. detail 0..1: how much of the photo's light and dark
    variation is kept (0.3 for a clean painted wall from a plaster scan). grain = 0, 1 or 2 (x, y, z): the world axis the
    image's vertical direction follows on every face that contains it (wood grain along a board, for rk.wood_mats)."""
    meta = fetch_texture(aid, res)
    if tile is None:
        tile = meta['size_m']
    if not isinstance(tile, (list, tuple)):
        tile = (tile, tile)
    TEXTURES[mat] = dict(kind='pbr', meta=meta, tile=tuple(map(float, tile)), rot=float(rot),
                         tint=None if tint is None else tuple(map(float, tint)), tint_amount=float(tint_amount),
                         rough=rough, normal=float(normal), bright=float(bright), detail=float(detail), grain=grain)
    USED[aid] = 'texture'


def image(mat, path, tile=(0.2, 0.2), rot=0.0, rough=None, sheen=0.0, normal_from=None, bump=0.0, centre=None):
    """Render roomkit material `mat` with any image (e.g. a generated print from textures.py), box-projected.
    tile = metres per repeat. bump > 0 adds a bump from the image's brightness (woven or embossed look).
    normal_from = a Poly Haven texture id whose normal map adds a fabric weave under the print. centre = (u, v) in metres:
    put the image's centre there (UV u, v = the two world axes in the face's plane: (y, z) on x-facing faces, (x, z) on
    y-facing faces, (x, y) on z-facing ones), e.g. to centre one motif on a T-shirt."""
    TEXTURES[mat] = dict(kind='image', path=os.path.abspath(path), tile=tuple(map(float, tile)), rot=float(rot), rough=rough,
                         sheen=float(sheen), bump=float(bump), centre=centre,
                         weave=fetch_texture(normal_from) if normal_from else None)
    if normal_from:
        USED[normal_from] = 'texture'


def shade(mat, subsurface=0.0, sheen=0.0, hair=False, coat=0.0, rough=None, glass=False):
    """Extra shading for a plain roomkit material in Blender: skin (subsurface), cloth (sheen), sculpted hair
    (strand bump + sheen), clear coat, clear glass."""
    SHADE[mat] = dict(subsurface=subsurface, sheen=sheen, hair=hair, coat=coat, rough=rough, glass=glass)


def model(piece, aid, at=(0.0, 0.0, 0.0), yaw=0.0, height=None, size=None, res='1k', proxy_mat='ph_proxy', tilt=0.0,
          mode='new'):
    """Place Poly Haven model `aid` on roomkit piece `piece`, standing with its base centre at `at` = (x, y, z),
    turned `yaw` degrees (counter-clockwise from above). Scale: height = target height in metres, or size = target
    largest dimension; default the real size. Blender renders the model with the piece's animation.
    mode 'new': the piece is new; a bounding-box proxy stands in for it in roomkit (preview, probes, metrics).
    mode 'ride': the piece already exists (a shelf, a desk item); the model rides along, no proxy.
    mode 'replace': the piece already exists (e.g. a procedural plant); Blender drops its own triangles and renders
    the model instead, while the preview keeps the old geometry. Returns the model's (lo, hi) bounds."""
    import roomkit as rk
    assert mode in ('new', 'ride', 'replace')
    meta = fetch_model(aid, res)
    dx, dy, dz = meta['dims_m']                       # Poly Haven lists width, depth, height in mm
    s = 1.0
    if height:
        s = height / dz
    elif size:
        s = size / max(dx, dy, dz)
    hx, hy, h = dx * s / 2, dy * s / 2, dz * s
    a = math.radians(yaw)
    ca, sa = abs(math.cos(a)), abs(math.sin(a))
    ex, ey = hx * ca + hy * sa, hx * sa + hy * ca
    x, y, z = at
    if mode == 'new':
        if proxy_mat not in rk.MATIDX:
            rk.mat(proxy_mat, col=rk.srgb(150, 165, 140), rough=0.7)
        rk.add(piece, rk.box(x - ex, y - ey, z, x + ex, y + ey, z + h), proxy_mat)
    else:
        assert piece in rk.INST, f'polyhaven.model: piece {piece!r} must exist for mode {mode!r}'
    MODELS.setdefault(piece, []).append(dict(id=aid, meta=meta, at=tuple(map(float, at)), yaw=float(yaw), scale=float(s),
                                             tilt=float(tilt), proxy_mat=proxy_mat, mode=mode))
    USED[aid] = 'model'
    return (x - ex, y - ey, z), (x + ex, y + ey, z + h)


def drop_mats(piece):
    """Blender: material names whose triangles are dropped from `piece` (proxies), or True to drop everything."""
    specs = MODELS.get(piece, [])
    if any(sp['mode'] == 'replace' for sp in specs):
        return True
    return [sp['proxy_mat'] for sp in specs if sp['mode'] == 'new']


def credits(room_dir, extra=None):
    """Write <room_dir>/CREDITS.md listing every Poly Haven asset used (all CC0)."""
    lines = ['# Credits', '', 'Every asset below is from Poly Haven (https://polyhaven.com) under CC0 (public domain).', '',
             '| Asset id | Type | Authors | Link |', '|---|---|---|---|']
    for aid, kind in sorted(USED.items()):
        try:
            au = ', '.join(info(aid).get('authors', {}).keys())
        except Exception:
            au = ''
        lines.append(f'| {aid} | {kind} | {au} | https://polyhaven.com/a/{aid} |')
    if extra:
        lines += ['', extra]
    os.makedirs(room_dir, exist_ok=True)
    open(os.path.join(room_dir, 'CREDITS.md'), 'w').write('\n'.join(lines) + '\n')


def reset():
    TEXTURES.clear(); SHADE.clear(); MODELS.clear(); USED.clear()


# ------------------------------------------------------------------------------------------- Blender side
def box_uv(me, V, faces, grain=None):
    """Box-projected UVs in metres (rest pose) on mesh `me` (bpy), from vertex array V and triangle list faces.
    x-facing faces get (y, z), y-facing (x, z), z-facing (x, y). grain = per-face axis (or -1): on faces whose plane
    contains that axis, v follows it."""
    P = V[faces]                                       # (n, 3, 3)
    n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    ax = np.argmax(np.abs(n), axis=1)
    UV = {0: (1, 2), 1: (0, 2), 2: (0, 1)}
    uu = np.array([UV[a][0] for a in range(3)])[ax]
    vv = np.array([UV[a][1] for a in range(3)])[ax]
    if grain is not None:
        g = np.asarray(grain)
        sel = (g >= 0) & (g != ax)
        vv = np.where(sel, g, vv)
        uu = np.where(sel, 3 - ax - g, uu)
    idx = np.arange(len(faces))
    uvs = np.zeros((len(faces), 3, 2))
    for k in range(3):
        uvs[:, k, 0] = P[idx, k, uu]
        uvs[:, k, 1] = P[idx, k, vv]
    uvl = me.uv_layers.new(name='UVMap')
    uvl.data.foreach_set('uv', uvs.reshape(-1).astype(np.float32))


def _set(node, names, value):
    for nm in ([names] if isinstance(names, str) else names):
        if nm in node.inputs:
            node.inputs[nm].default_value = value
            return True
    return False


def _img(path, noncolor=False):
    import bpy
    im = bpy.data.images.load(path, check_existing=True)
    if noncolor:
        try:
            im.colorspace_settings.name = 'Non-Color'
        except Exception:
            pass
    return im


def blender_material(m, name, base_col, base_rough):
    """Rebuild bpy material `m` for TEXTURES[name] (PBR set or image). Returns True if handled."""
    spec = TEXTURES.get(name)
    if spec is None:
        return False
    N, L = m.node_tree.nodes, m.node_tree.links
    for nd in list(N):
        N.remove(nd)
    out = N.new('ShaderNodeOutputMaterial')
    bsdf = N.new('ShaderNodeBsdfPrincipled')
    L.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    uv = N.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'
    mp = N.new('ShaderNodeMapping')
    tu, tv = spec['tile']
    mp.inputs['Scale'].default_value = (1.0 / tu, 1.0 / tv, 1.0)
    mp.inputs['Rotation'].default_value = (0.0, 0.0, math.radians(spec['rot']))
    if spec.get('centre') is not None:
        mp.inputs['Location'].default_value = (0.5 - spec['centre'][0] / tu, 0.5 - spec['centre'][1] / tv, 0.0)
    L.new(uv.outputs['UV'], mp.inputs['Vector'])
    vec = mp.outputs['Vector']

    def tex(path, noncolor=False):
        t = N.new('ShaderNodeTexImage'); t.image = _img(path, noncolor); t.interpolation = 'Linear'
        L.new(vec, t.inputs['Vector'])
        return t

    _set(bsdf, ['Specular IOR Level', 'Specular'], 0.4)
    if spec['kind'] == 'pbr':
        meta = spec['meta']
        dt = tex(meta['diff'])
        col = dt.outputs['Color']
        if spec.get('detail', 1.0) < 1.0:              # flatten the photo's variation toward its average colour
            mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'
            mx.inputs['Factor'].default_value = 1.0 - spec['detail']
            L.new(col, mx.inputs[6]); mx.inputs[7].default_value = (*meta['mean'], 1.0)
            col = mx.outputs[2]
        if spec['tint'] is not None:                   # keep the photo's detail, move its average to the tint
            mean = np.array(meta['mean'], float)
            k = np.array(spec['tint'], float) / np.maximum(mean, 1e-3)
            k = 1.0 + (k - 1.0) * spec['tint_amount']
            mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'
            mul.inputs['Factor'].default_value = 1.0
            L.new(col, mul.inputs[6]); mul.inputs[7].default_value = (*np.minimum(k, 20.0), 1.0)
            col = mul.outputs[2]
        if spec['bright'] != 1.0:
            mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'
            mul.inputs['Factor'].default_value = 1.0
            L.new(col, mul.inputs[6]); mul.inputs[7].default_value = (spec['bright'],) * 3 + (1.0,)
            col = mul.outputs[2]
        L.new(col, bsdf.inputs['Base Color'])
        if 'rough' in meta:
            rt = tex(meta['rough'], True)
            if spec['rough'] is not None:
                mm = N.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = spec['rough']
                mm.use_clamp = True
                L.new(rt.outputs['Color'], mm.inputs[0]); L.new(mm.outputs[0], bsdf.inputs['Roughness'])
            else:
                L.new(rt.outputs['Color'], bsdf.inputs['Roughness'])
        if 'nor' in meta and spec['normal'] > 0:
            nt = tex(meta['nor'], True)
            nm = N.new('ShaderNodeNormalMap'); nm.uv_map = 'UVMap'; _set(nm, 'Strength', spec['normal'])
            L.new(nt.outputs['Color'], nm.inputs['Color']); L.new(nm.outputs['Normal'], bsdf.inputs['Normal'])
    else:
        it = tex(spec['path'])
        L.new(it.outputs['Color'], bsdf.inputs['Base Color'])
        _set(bsdf, 'Roughness', spec['rough'] if spec['rough'] is not None else base_rough)
        if spec['sheen'] > 0:
            _set(bsdf, ['Sheen Weight', 'Sheen'], spec['sheen'])
        if spec.get('weave'):
            w = spec['weave']
            mp2 = N.new('ShaderNodeMapping')
            sx, sy = w['size_m']
            mp2.inputs['Scale'].default_value = (1.0 / sx, 1.0 / sy, 1.0)
            L.new(uv.outputs['UV'], mp2.inputs['Vector'])
            nt = N.new('ShaderNodeTexImage'); nt.image = _img(w['nor'], True)
            L.new(mp2.outputs['Vector'], nt.inputs['Vector'])
            nm = N.new('ShaderNodeNormalMap'); nm.uv_map = 'UVMap'; _set(nm, 'Strength', 0.8)
            L.new(nt.outputs['Color'], nm.inputs['Color']); L.new(nm.outputs['Normal'], bsdf.inputs['Normal'])
        elif spec['bump'] > 0:
            bp = N.new('ShaderNodeBump'); _set(bp, 'Strength', spec['bump']); _set(bp, 'Distance', 0.001)
            L.new(it.outputs['Color'], bp.inputs['Height']); L.new(bp.outputs['Normal'], bsdf.inputs['Normal'])
    return True


def blender_shade(m, name):
    """Add SHADE[name] extras to the Principled BSDF of bpy material `m`."""
    sp = SHADE.get(name)
    if not sp:
        return
    N, L = m.node_tree.nodes, m.node_tree.links
    bsdf = next((n for n in N if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf is None:
        return
    if sp['subsurface'] > 0:
        _set(bsdf, ['Subsurface Weight', 'Subsurface'], sp['subsurface'])
        _set(bsdf, 'Subsurface Radius', (0.9, 0.45, 0.25))
        _set(bsdf, 'Subsurface Scale', 0.012)
    if sp['sheen'] > 0:
        _set(bsdf, ['Sheen Weight', 'Sheen'], sp['sheen'])
    if sp['coat'] > 0:
        _set(bsdf, ['Coat Weight', 'Clearcoat'], sp['coat'])
    if sp['rough'] is not None:
        _set(bsdf, 'Roughness', sp['rough'])
    if sp.get('glass'):                               # thin clear glass: mostly transparent (shadow rays pass, so
        out = next(n for n in N if n.type == 'OUTPUT_MATERIAL')   # contents stay lit) plus a glossy reflection
        _set(bsdf, 'Roughness', 0.04); _set(bsdf, 'Base Color', (0.9, 0.93, 0.92, 1.0)); _set(bsdf, 'Metallic', 0.0)
        _set(bsdf, ['Specular IOR Level', 'Specular'], 0.8)
        tr = N.new('ShaderNodeBsdfTransparent')
        mx = N.new('ShaderNodeMixShader'); mx.inputs['Fac'].default_value = 0.12
        L.new(tr.outputs['BSDF'], mx.inputs[1]); L.new(bsdf.outputs['BSDF'], mx.inputs[2])
        L.new(mx.outputs['Shader'], out.inputs['Surface'])
    if sp['hair']:                                     # sculpted hair: fine strands running down the head, soft sheen
        tc = N.new('ShaderNodeTexCoord')
        mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (420.0, 420.0, 18.0)
        L.new(tc.outputs['Object'], mp.inputs['Vector'])
        nz = N.new('ShaderNodeTexNoise'); _set(nz, 'Scale', 1.0); _set(nz, 'Detail', 4.0)
        L.new(mp.outputs['Vector'], nz.inputs['Vector'])
        bp = N.new('ShaderNodeBump'); _set(bp, 'Strength', 0.35); _set(bp, 'Distance', 0.002)
        L.new(nz.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], bsdf.inputs['Normal'])
        _set(bsdf, ['Sheen Weight', 'Sheen'], 0.6)
        _set(bsdf, ['Specular IOR Level', 'Specular'], 0.55)


def blender_model(spec, coll):
    """Import the model in `spec` into collection `coll`, placed at its rest pose in world space (vertices
    transformed, objects at identity). Returns the list of new mesh objects."""
    import bpy
    from mathutils import Matrix
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=spec['meta']['gltf'])
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == 'MESH']
    bpy.context.view_layer.update()
    # glTF is imported Y-up -> Blender Z-up already; find the model's bounds in world space
    pts = []
    for o in meshes:
        Mw = np.array(o.matrix_world)
        V = np.array([v.co for v in o.data.vertices])
        if len(V):
            pts.append(V @ Mw[:3, :3].T + Mw[:3, 3])
    allp = np.concatenate(pts)
    lo, hi = allp.min(0), allp.max(0)
    c = np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]])
    s = spec['scale']
    real_h = spec['meta']['dims_m'][2]
    if hi[2] - lo[2] > 1e-6 and abs((hi[2] - lo[2]) - real_h) / real_h > 0.1:
        s = s * real_h / (hi[2] - lo[2])               # model units differ from the listed size: trust the listing
    x, y, z = spec['at']
    place = (Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(spec['yaw']), 4, 'Z')
             @ Matrix.Rotation(math.radians(spec.get('tilt', 0.0)), 4, 'X')
             @ Matrix.Scale(s, 4) @ Matrix.Translation(tuple(-c)))
    for o in meshes:
        o.data = o.data.copy()
        o.data.transform(place @ o.matrix_world)
        o.parent = None
        o.matrix_world = Matrix.Identity(4)
        for cl in list(o.users_collection):
            cl.objects.unlink(o)
        coll.objects.link(o)
        o.rotation_mode = 'QUATERNION'
    for o in new:
        if o.type != 'MESH':
            bpy.data.objects.remove(o)
    return meshes


# ------------------------------------------------------------------------------------------- CLI
if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] not in ('search', 'get'):
        print(__doc__); sys.exit(0)
    if a[0] == 'search':
        kind = a[1] if len(a) > 1 else 'models'
        cat = a[2] if len(a) > 2 else None
        word = a[3] if len(a) > 3 else None
        for k, v in sorted(search(kind, cat, word).items()):
            dims = v.get('dimensions')
            print(f'{k:34s} {v.get("name", "")[:40]:40s} {[round(d / 1000, 2) for d in dims] if dims else ""}')
    else:
        what, aid = a[1], a[2]
        res = a[3] if len(a) > 3 else '1k'
        print(json.dumps(fetch_texture(aid, res) if what == 'texture' else fetch_model(aid, res), indent=1))
