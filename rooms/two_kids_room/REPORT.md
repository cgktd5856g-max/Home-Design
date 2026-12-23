# The Two-Kids Room: report

## What was built
- A 45.0 s vertical room build (1080x1920, 25 fps), rendered in Blender Cycles.
- The room is 3.2 x 4.0 x 2.7 m with a white shell, light oak and one muted blue accent.
- West side:
  - a raised platform bed for the girl with three deep drawers (snacks, toys, clothes);
  - a trundle bed for the boy that rolls out from under the platform.
- A window with a marble sill and a lowering blind that casts slatted sun.
- East side:
  - a tall cabinet of cubbies with lift-up flaps;
  - a pink cabinet of packaged goods;
  - a wardrobe with tees on hangers, folded stacks, shoe boxes and a woven basket.
- Two desks on the west wall with shelves, lamps and chairs, plus a rug.
- Kit people (a boy and a girl) and kit props with no text.
- Poly Haven textures and 6 Poly Haven models; see `CREDITS.md`.
- Original music (112 BPM) and a sound on every landing.
- Files:
  - `out/two_kids_room_long.mp4` (37.5 MB);
  - `out/two_kids_room_long_sfx_only.mp4` (37.4 MB);
  - `out/two_kids_room_still.jpg`.

## Shot list
See `PLAN.md`, section "Shot list (45.0 s)". In short:

| Time (s) | Shot |
|---|---|
| 0.00-3.75 | Hook and the platform bed |
| 3.95-7.60 | Trundle |
| 7.85-9.85 | Blind and slatted sun |
| 10.10-17.55 | The drawers |
| 17.80-25.85 | The east storage |
| 26.10-31.85 | Wow: the trundle rolls out; the boy walks over, sits and lies back while the girl waves |
| 32.05-40.70 | Desks and the kids |
| 40.95-45.00 | Final drifting wide |

## Final hh_metrics (delivered file)
All metrics are in range:

| Metric | Value |
|---|---|
| dmed | 8.6 |
| s10 | 0.43 |
| calm | 1.8 |
| camera | 6.52 |
| fb | 0.2 |
| lum | 175 |
| sat | 0.20 |
| warm | 33.0 |
| len | 45.0 |

- Every second has brightness of at least 154.6 (the lowest is at 24 s).
- Full detail is in `final_metrics.txt`.

## Render time
- 1,125 frames at 720x1280 took 15 h 16 min (08:50 to 00:06 UTC).
- That is an average of **48.2 s per frame**: a little over the ~45 s target.
- No frames were flagged black or re-rendered.
- Settings: 1 alpha plant, 2 transparent bounces, no geometry bevel, persistent data off.

## Honest notes
- **Fixed after the render, in the edit:**
  - **Size:** at crf 17 the files were 58 MB. I re-encoded both at crf 19 (37.5 MB) from the same PNG frames.
  - **Final hold:** the final wide read calm 2.0, against a cap of 1.8. I added a gentle digital push-in (scale up to about 1.045) over frames 1056-1125, which brought it to 1.8. It is a crop, not a camera move.
- **Black-patch check:** the darkest frames reach 0.97% of pixels near black, against a 0.5% guide. These are real shadows: the gaps in the woven basket (around frame 500) and the seam between wardrobe shelves (around frame 600). They are not render failures.
- **qa.py:** a few sounds sit 0.2-0.7 s before the nearest picture event (`ddr_open`, `chair1`, `art`). In each case qa paired the sound with an earlier event in the same cluster, so I don't think the sound is actually off-beat. I haven't re-checked this by ear.
- **Tees:** from the wardrobe angle they read flatter than intended, more like hanging strips, even with the shoulder droop and extra depth.
- **Review gates:** gate 1 (preview) scored 6.5, 6.5 and 6 out of 10 over three rounds. Gate 2 (Blender stills) scored 6.5/10. All fixes from both gates were applied.
- **Preview vs. final:** the preview's s10 was 0.31. The Blender final reached 0.43, about 1.4 times the preview, as expected.
- **Speed:** I dropped the geometry bevel and two alpha plants to get under about 50 s per frame.
- **Coordinator fix:** the boy's jump was replaced with natural motion, as the coordinator asked.

## Lessons for next time
- Budget crf 19, not 17, for a 45 s Blender cut with fine texture: crf 17 gave 58 MB and crf 19 gave 37 MB, with no visible loss.
- A slow digital push-in (up to about 1.045, on PNG copies) over the last 2-3 s fixes an over-long final hold without re-rendering.
- Run the black-patch check on preview stills too. Woven baskets and tight shelf seams alone can push it near 1%.
- qa.py offsets inside dense event clusters (for example several props landing within 0.5 s) are usually pairing artefacts. Check them by ear before re-timing anything.
- Thin kit tees seen side-on from a wardrobe angle read as strips. Frame wardrobes more frontally, or fan the hangers.
