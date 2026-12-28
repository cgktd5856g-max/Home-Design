# REPORT: A Shipping Container Becomes a Tiny Home (N9, `container_home`)

## Delivered (branch `claude/video-container`, commit e03065a)
- `out/container_home_long.mp4`: 40.0 s, 1080x1920, original music and sfx (36.4 MB, crf 19).
- `out/container_home_long_sfx_only.mp4`: the same cut with sound effects only (36.3 MB).
- `out/container_home_still.jpg`: the final wide shot at 39.2 s.
- `rooms/container_home/final_metrics.txt`: the hh_metrics output, per-second brightness and sync table.

## What was built
A pale-blue 20 ft shipping container on a lawn opens and becomes a white-and-light-wood tiny home with a dusty-blue accent.

- **The shell opens.** The end doors swing open with their lock rods. The long side folds down into a deck on three legs. A glass track lands, and four sliding panes fly in and open.
- **The fit-out flies in.**
  - Floor sections and ceiling lights.
  - A tall fridge.
  - A kitchen base with a marble worktop, sink, hob and tiles.
  - An overhead cabinet with a lift-up flap.
  - A fold-out table cabinet with a stool.
  - Storage stairs with four pull-out drawers.
  - A sleeping loft with a mattress, pillows and a lamp.
  - A lift-up storage sofa.
  - A shower/WC pod with a door.
- **Storage reveals (11).**
  - Three kitchen drawers.
  - The fridge.
  - The overhead flap.
  - The table flap.
  - The sofa seat.
  - Four stair drawers, filled with kit props (boxed goods, jars, cans, folded textiles, books) and a Poly Haven wicker basket.
  - The pod.
- **A man appears twice.** He walks in and opens the doors at the start. At the end he walks in, pulls out a stair drawer, climbs the stairs and sits on the loft edge. Both times he is in 3/4 or rear view at mid-distance.
- **Realism kit.**
  - Poly Haven HDRI sky (kloofendal partly cloudy), shrubs, potted plants, a bowl and an apple.
  - Corrugated walls.
  - Soft dust cards in the sunbeam.
  - Credits are in `CREDITS.md`.
- **Lighting.** The lights come on in the final third, and the video ends on a wide shot that loops back to the closed container.

## Shot list (camera stations)

| # | Time (s) | Shot |
|---|---|---|
| 0 | 0.0-1.15 | Hook: the closed container on the lawn, and the man walks in. |
| 1 | 1.3-2.55 | The end doors swing open. |
| 2 | 2.7-5.25 | The side folds down into a deck, the legs land, the glass track and sliders arrive and open. |
| 3 | 5.45-7.0 | Glide in. The floor sections and ceiling lights land. |
| 4 | 7.2-9.8 | Kitchen: the fridge, base, worktop and overhead cabinet arrive. |
| 5 | 10.0-12.6 | The kitchen drawers open one at a time. |
| 6 | 12.8-14.6 | The fridge door and overhead flap open. |
| 7 | 14.8-17.2 | The table cabinet arrives, its flap folds out, and the stool arrives. |
| 8a/8b | 17.4-21.0 | The loft and sofa arrive, and the sofa seat lifts to show storage. |
| 9 | 21.2-24.4 | Wow shot: the stair treads land and the stair drawers cascade open. |
| 10 | 24.6-27.2 | Wow 2: the drawers close in sequence. |
| 11 | 27.4-30.0 | The loft mattress, pillows and lamp. |
| 12 | 30.2-32.2 | The pod arrives and its door opens. |
| 13 | 32.4-36.3 | The man walks in, pulls out a stair drawer, climbs, and sits on the loft edge (in profile, hands on the edge). |
| 14 | 36.5-38.4 | Pull back. |
| 15 | 38.4-40.0 | Final wide shot through the open glass side, which loops. |

## Final hh_metrics (all pass)

| Metric | Final | Target |
|---|---|---|
| dmed | 9.2 | 7.5+ |
| s10 | 0.45 | 0.39+ |
| calm | 1.0 s | 1.8 s or less |
| camera | 6.36 | 1.8+ |
| fb | 0.2 s | 0.4 s or less |
| lum | 167 | 138-178 |
| sat | 0.20 | 0.17-0.38 |
| warm | 23.9 | 22-57 |
| len | 40.0 s | 34-46 |

- **Brightness per second.** The darkest second is 152 (at 0 s and 19 s), the brightest is 186, and no second is under 140.
- **Grade.** `1.35, 0.02, 1.05` (the first gamma step already met the brightness targets).
- **Sync.** Every sound event is within ±10 ms of its frame.

## Render
- **Settings.** Blender Cycles at 720x1280, 16 spp, adaptive 0.04, bounces 4,2,2, no bevel, upscaled to 1080x1920.
- **Time.** 1,000 frames at an average of 42.6 s a frame. From start to push it took 12 h 03 m (03:22 to 15:25 UTC, 28 Dec).
- **Restarts and scans.** Blender didn't need a restart, and the black-frame scan flagged 0 frames.
- **File size.** Both cuts came out at about 53.6 MB and were re-encoded at crf 19 to fit under 50 MB.

## Review gates
- **Gate 1 (preview):** 7/10 in each of 3 rounds, which is the cap. The fixes after each round are listed in `PLAN.md`.
- **Gate 2 (Blender look test):** 6/10, with its fixes applied.
- **Coordinator check:** fixes applied, then cleared for the final:
  - the loft-edge sit is now in profile with hands on the edge;
  - the walk-in at 32.5 s is no longer cropped;
  - the door shot was kept.

## Honest notes
- The review gates never reached 8/10. The reviewers' last notes were about how the people read and how dense the drawer contents look. Most were fixed, but the people are still the kit's simple figures.
- In 59 frames, mostly the opening doors shot, up to 1.8% of the image is very dark. That is the shadowed base rail under the container, part of the design, not a render fault.
- The man is hidden from 5.4 s to 32.45 s. When he was in the fridge and table shots he blocked them or got too close to the camera.
- The final render was not reviewed frame by frame. I checked the metrics, the black-patch scan, frame 42 and the final still.
- `pipeline/blender_render.py` gained one opt-in hook, `P.world_hook(bpy, sc, world)`. It doesn't run unless a project defines it, so other projects are unaffected. The coordinator approved it.

## Lessons for next time
- A Blender low-res preview (216x384, 10 spp, adaptive 0.06) takes about 3.3 s a frame, 55 minutes for 40 s of video. It predicts the final far better than the code renderer: use it for gate 1.
- A slow pan in every station (PAN·sign·(s-0.5), at 0.3x on the wow shot) raised dmed from 6.3 to 8.5 with no other change.
- Glass made from box panes renders black once panes overlap. Use single-surface panes and set `transparent_bounces` to 8 or more when glass and alpha cards overlap.
- Volume dust is about 7x slower and darkens the frame. Use 8 camera-facing soft alpha cards instead.
- `world_hook` is the place to load an HDRI sky and to keyframe `view_settings.exposure` per frame, which brightens the outdoor shots without blowing out the interior.
- Pillows and other props on a lifting lid must ride the lid's transform after it lands, or they float.
- Drawers next to each other must open one at a time, or they hide each other.
- The kit's 'short' hair reads as a helmet. Add a crown shell and a few swept tufts.
- Keep the kit man out of tight shots. At mid-distance in 3/4 view he reads well, but close up he blocks the furniture.
- Expect interior frames to cost about 2x the outdoor ones (from 30 s to 45-60 s a frame at 720x1280 16 spp), and budget 12 h for 40 s.
