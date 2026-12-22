# Realism kit: report

Branch `claude/video-realkit`. The kit lives in `pipeline/polyhaven.py`, `pipeline/kitprops.py`, the new kinds in
`pipeline/figure.py`, the prints in `pipeline/textures.py`, and four small hooks in `pipeline/blender_render.py`. How
to use it: HANDOFF.md, "Realism kit" (end of section 6).

## What is in it
- **Poly Haven (CC0).** Search, download and cache models (glTF, 1k) and texture sets (diffuse, roughness, GL normal)
  into `.render/assets/`. `ph.texture` puts a PBR set on any roomkit material at real-world scale (box UVs in metres,
  wood grain per axis, tint, detail). `ph.model` places a model as a new piece with a bounding-box proxy for the
  preview, or rides or replaces an existing piece, and animates with it in Blender. `ph.credits` writes `CREDITS.md`.
- **People.** `woman`, `man`, `boy`, `girl`: human proportions, a sculpted hair shell (long, bun, pony, short), skin,
  separate top, trousers, shoes and soles, fabric weave or an abstract print on the clothes. Same segments and pose
  API, so the loft's timelines ran unchanged. The old kinds are unchanged.
- **Props with no text.** Snack packets, cartons, cans, glass jars with contents, folded stacks with fold rolls,
  hanging T-shirts, books with banded spines; 10 seamless print kinds made of shapes only.
- **Geometric bevel** (`BLENDER['geo_bevel']`): rounded edges on box pieces, with almost no render cost.

## Look test (rooms/loft_hidden_closet, `REALKIT=1`)
- `rooms/realism_kit/before_after.jpg`: 5.1 s (filled closet), 32.6 s (the loft with the boy), 45.3 s (the
  woman at the fold-down desk); old frame on the left, kit frame on the right, 540x960.
- What changed: a laminate floor; oak veneer grain on every oak part; plaster walls; linen, jersey, denim, fleece,
  hessian and leather textures; printed tees in the folded stacks; a printed check storage box; banded book spines;
  three Poly Haven plants; an apple; a jar of sweets; a printed carton; the woman (dark long hair, purple top) and the
  boy (striped tee). The layout, timeline, camera and lights are the same.
- Without `REALKIT=1` the build is identical to before (checked: 204 pieces, 87 materials, 100,932 triangles, the
  same as HEAD). The preview and probes also work with `REALKIT=1` (proxies and plain colours).
- Assets used: `rooms/loft_hidden_closet/CREDITS.md` (the loft) and `rooms/realism_kit/CREDITS.md` (the demo).

## Speed (720x1280, 16 samples, adaptive 0.04, bounces 4,2,2, --nobevel)
- The kit costs about 6% more per frame. In a paired run of the same frames, 1130-1133, one right after the other,
  the original room took 47.9 s a frame and the kit 50.7 s.
- The host was slow during this session. This same original room rendered at 28-30 s a frame in its December final.
  Expect about 30-32 s a frame on a quiet machine, which is under the 45 s target. I did not observe that number
  directly.
- Skin subsurface scattering cost 14 s a frame, so it is off; skin uses a soft sheen instead. The plants' alpha
  leaves cost about 9 s a frame before `transparent_bounces=4`.

## Review (a fresh reviewer each round, shown only before_after.jpg and the 6 reference descriptions)
- **Round 1:** old 3/10, kit 4.5/10. Its gaps, in order:
  1. pillow-like folded clothes with no prints and no hanging tees;
  2. flat light with no window;
  3. mannequin faces;
  4. plain bins and boxes;
  5. flat white walls, no stone.
- **Fixed after round 1:** crisper, flatter folds with sag; printed tees in the stacks; a printed check box; a
  stronger hessian weave; more plaster texture.
- **Round 2:** old 3/10, kit 4.5/10. Its gaps, in order:
  1. faces and bodies still read as mannequins;
  2. the folds are still too soft;
  3. the light is flat;
  4. more printed products are needed;
  5. no stone.
- **Not done, on purpose:**
  - a window with blinds and stone surfaces would change the room's layout, which the brief said to keep;
  - faces stay featureless, as the brief allows.
  - Both are the next steps for a new room built with the kit.

## Lessons for next time
- Skin subsurface (`Subsurface Weight` 0.18) added 14 s a frame at 720x1280 for two small figures: use sheen 0.25 instead.
- Poly Haven plants with alpha leaves add about 9 s a frame: set `BLENDER['transparent_bounces'] = 4` and keep to 2-3 plants in shot.
- Install `opencv-python-headless` into `/root/bpyenv` as well, or the kit's prints fail inside Blender.
- Render timings on this host swing ±5 s between runs: compare old and new on the same frames back to back with `--frames a:b`.
- Refractive glass jars render black with bounces 4,2,2: `ph.shade(mat, glass=True)` mixes a transparent BSDF instead, so the contents stay lit.
- Poly Haven `stretch_poplin` and `wool_boucle` are printed or plaid: for plain cloth use `cotton_jersey`, `rough_linen` or `denim_fabric`, with `detail` about 0.5.
- At 16 samples the denoiser smooths fine weave away: textures read only on surfaces within about 1.5 m of the camera, so put colour and pattern in prints, not weave.
- Both blind reviewers scored the kit 4.5/10 against 3/10 for the old renders; the next big gains are a window with blinds that casts slatted sun and a stone surface, so plan them into the next room's layout.
