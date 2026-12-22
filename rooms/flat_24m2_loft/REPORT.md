# The 24 m² Loft Flat (R4): report

## What was built
A 3.40 x 5.00 m flat with a 4.60 m ceiling, built from the empty room up:
- a steel loft frame with a bed behind an arched partition, a dark-oak glazed window and a gable;
- a stair of nine steps whose blocks hold four drawers (shoes, toys, boxes, folded clothes);
- a raised living platform with three deep drawers (the wow beat), an olive sofa and a lit walnut niche;
- a media cabinet with a pull-down projector screen, plus a stone-top window desk, a rug, a photo wall of six abstract prints, and two kit people (she types, he lounges).

Everything is lit by a slatted sun through the east window. The realism kit (Poly Haven textures and models, kit props and kit people) is used with `geo_bevel` 0.004. There is no text anywhere, and the music and sounds are original.

Files:
- `out/flat_24m2_loft_long.mp4` (43.0 MB)
- `out/flat_24m2_loft_long_sfx_only.mp4` (42.9 MB)
- `out/flat_24m2_loft_still.jpg`
- `PLAN.md` (the full shot list)
- `CREDITS.md`
- `final_metrics.txt`

## Shot list (36.0 s, 25 fps)
| # | Time | What happens |
|---|---|---|
| S1 | 0.00-2.45 | empty tall room with sun slats; platform slams down at 0.28 s; posts, beam, joists |
| S2 | 2.65-5.15 | loft deck panels, cupboard under the landing, landing deck |
| S3a | 5.35-6.35 | partition: pier, jamb, arched fascia, loft front with gable |
| S3b | 6.55-8.65 | loft bed builds through the opening; window frame, glass, gable trim |
| S4a | 8.85-10.40 | stair blocks drop in |
| S4b | 10.60-13.15 | four stair drawers open, fill and close |
| S5a | 13.35-15.95 | walnut niche with LED; sofa, cushions, pillows |
| S5b | 16.15-19.35 | wow: three platform drawers open packed, are held, and shut |
| S6 | 19.55-22.65 | media cabinet, pouf, screen rolls down, projector and picture on, basket |
| S7 | 22.85-26.25 | desk, lamp, laptop, chair, rug unrolls; the woman walks in and sits |
| S8 | 26.45-29.75 | the man walks to the sofa and drops onto it |
| S9a | 29.95-31.65 | cabinet doors pop open and shut |
| S9b | 31.85-33.55 | six prints land 0.15 s apart, each with a tick |
| S10 | 33.85-36.00 | final wide drift and chime, echoing frame 1 |

## Final hh_metrics (long cut, as delivered)
- dmed 8.1 (ok)
- s10 0.37 (OFF; target 0.39)
- calm 0.4 (ok)
- camera 5.2 (ok)
- fb 2.4 (OFF; target 0.4)
- lum 171, sat 0.24, warm 39.9 (all ok)
- len 36.0 (ok)

Every second is at 146 or above.

## Render
- 900 frames at 720x1280 in Blender Cycles: 16 samples, adaptive 0.04, about 50 s a frame.
- Rendered from 08:35 to 21:18 UTC, about 12.7 h on the CPU. No money spent.
- Encoded at 1080x1920, crf 17, grade 1.35, 0.02, 0.92.

## Honest notes
- **Review gates:** gate 1 scored 5/10, then 6/10. Gate 2 scored 6/10: bright, clean and colourful from storage, but the people and some props read toy-like. The kit people are faceless.
- **Brightness fix:** second 30 came out at 132 (the low cabinet close-up is mostly wood floor and green, so its luma is low). I lifted 29.4-32.2 s with a ramped gamma (up to 1.16) in a re-encode, which brought it to 146. That is one extra crf-17 generation on those files.
- **fb 2.4 (OFF):** the metric reads the first clear movement at 2.4 s, although the platform lands at 0.28 s. That landing is a slow wide push in a big bright frame, so the metric doesn't count it as a clear change; a Blender test of the earlier hook had read 0.2.
- **s10 0.37 (OFF, but above the coordinator's 0.35 flag line):** motion is 8.1, above 7.5.
- **Black-patch check:** flagged one frame (368, 14.7 s). I looked at it: it is the shadowed niche cavity as the sofa flies in, not a render glitch.
- **QA:** the photo-wall sounds sit up to 0.28 s from the measured landing on the second print. The others match within 0.15 s.

## Lessons for next time
- A Blender area or spot "sun" placed far away must keep its radiance and grow its area with distance, or it dims as 1/d² and vanishes.
- On this room, 0.2 s whip swings between holds measured more motion (5.8) than hard cuts (5.4).
- The code preview's fb and per-window motion read 1.2-1.75x lower than Blender, so judge the hook on a Blender test of the first 3 s.
- Low close-ups of wood floor and green read under 140 luma even when they look bright; check the per-second luma on the probe stills of every close-up before the final.
- At 720x1280 with 16 samples this room costs about 50 s a frame; turning off glass, bevel or ground made no difference, so budget about 13 h.
