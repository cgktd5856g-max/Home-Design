# How Do You Build a Bridge Pillar Underwater? (V3): report

## What was built
A 41.0 s narrated vertical explainer (1080x1920, 25 fps), rendered in Blender Cycles from `project.py`. A Kokoro voiceover (`voice.json`, am_michael) carries the explanation. There is no on-screen text.

The scene is a bright blue-green river between green banks. Half a bridge reaches from the west bank and ends in mid-air.

The story:
- **The hook:** a dusty-blue sheet pile slams into the river by the lens at 0.28 s.
- **The wrong way (x-ray 1):** the river in front of a vertical cut fades away, leaving a pale, clear water section over silt, gravel and bedrock. A ghost hopper pours concrete into the moving water. It clouds away downstream in coral, then rewinds.
- **The ring:** 14 double sheet piles slam in one by one, each with a splash and a clang, and a waler ring lands on top.
- **The pump-out:** a pontoon pump drains the ring in 2 s, seen from the rim. The level sinks down the walls while the river flows outside, then the camera cranes up to the dry hole in mid-river.
- **The foundation (x-ray 2):**
  - an excavator digs the silt out while two workers stand by;
  - six piles drive through the gravel deep into the rock;
  - a rebar cage lowers in on the crane line;
  - a tremie pours the cap and column layer by layer.
- **The finish:** the column rises above the water and the pier head lands. The sheet piles lift out one by one, and the river rushes back in with foam. The barge and pontoon leave, and the deck segment slides across and lands on the new pier. It ends on a drifting wide.

Shot list with times: see `PLAN.md`, "Session build notes".

## Process and reviews
- **Voice first:** the voice ends at 38.35 s, and every beat is timed to its line.
- **Previews:** four low-res Blender previews (216x384, 10 fps) with the voice mix, each measured with hh_metrics.
- **Gate 1 (preview review):** round 1 scored 6, round 2 scored 5.5, with fixes after each:
  - the hook moved higher, and the old pier moved onto the shore so the deck clearly ends over open water;
  - a rim-level pump-out, dry by the words "dry hole";
  - x-ray fades kept away from the camera;
  - a hopper and a bigger coral cloud for the ghost;
  - a closer deck landing.
- **Gate 2 (look review):** 6. Fixes:
  - smoother pale bedrock;
  - a thinner, darker rebar cage;
  - closed waler ends, which removed a black square;
  - a muted excavator.
- **Coordinator check:** approved, with three fixes, all applied before the final:
  - textured grey concrete with formwork joints and bevels;
  - warmer light on surfaces only (diffuse rays from the sky), so the sky and the water reflections stay white-blue, plus a warm grade of 0.07;
  - a camera bump on every pile and pour layer.

## Final hh_metrics
Measured on `out/bridge_pillar_underwater_long.mp4`. The full output is in `final_metrics.txt`.
- motion 7.7 (ok, target 7.5 or more);
- **clear changes 0.35 (OFF, target 0.39)**;
- longest still 0.8 s (ok);
- camera 5.26 (ok);
- first movement 0.2 s (ok);
- brightness 157 (ok);
- saturation 0.28 (ok);
- **warmth -6.6 (OFF, room band 22-57)**: up from -23 in the preview; the sky stays white-blue, with no cream cast;
- length 41.0 s (ok).

Other checks:
- every second is 143 or brighter (the darkest is at 10 s);
- no near-still stretch of 0.8 s or longer;
- no frame has more than 0.5% of its pixels under luma 12 (the worst is 0.09%);
- no frames were flagged and none needed a re-render;
- 159 of 1,025 frames got a slight lift (the largest gamma was 1.036);
- both cuts are 39 MB, 1080x1920, H.264 at 25 fps with AAC audio;
- the qa landing offsets are within 0.1 s except during the sheet pull (31.4-33.2 s), which is covered by one continuous rush sound, and a few dig and ghost beats.

## Render
720x1280, 16 samples, adaptive 0.04, bounces 4,2,2, `--nobevel`. 1,025 frames at an average of 31.7 s each: the render ran from 00:34 to 09:37 UTC on 30 Dec (9 h 3 min), and the encodes and push finished at 09:51. The run is resumable through `autopipe.sh`.

## Honest notes
- **Warmth:** this is a blue river scene, so the room-video warmth band (22-57) doesn't fit it. The fix warms only the light on surfaces, so the sky doesn't turn cream.
- **What the reviewers still flagged:**
  - the excavator is simple;
  - the sheet profile is a rounded trapezoid, not a sharp Larssen profile;
  - the x-ray strata are flat bands.
- **Workers:** they are kit people at mid-distance (hi-vis, white helmets) and appear only briefly.
- **Shared code:** five new sounds were added to `pipeline/music.py` (`bp_splash`, `bp_clang`, `bp_pour`, `bp_drain`, `bp_rush`). No existing name changed.

## Lessons for next time
- A Blender preview at 216x384 and 10 fps (about 4 s a frame, 28 min for 41 s) replaces the code-renderer preview for a transparent-water explainer, and hh_metrics reads it directly.
- In an x-ray cut, a camera that starts below the waterline while the cut is still fading in renders a dark frame (19.4 s measured 35). Fade the cut while the camera is above water, and hard-cut into the low station.
- To warm a cold outdoor scene without a cream sky, multiply the HDRI by a warm tint only for diffuse rays (Light Path, Is Diffuse Ray). A grade warm of 0.12 turned the sky yellow.
- A backfill surface coplanar with a pile cap top renders as a dark disc under transparent water. Keep the cap 6 cm below the bed.
- A lathe segment with open ends (the half waler ring) shows a black square at the x-ray cut. Cap the ends.
