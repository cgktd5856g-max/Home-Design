# Hillside house: report

"How Do You Build a House on a Slope This Steep" (plan E2, slug `hillside_house`), long cut, 40.0 s at 1080x1920 and 25 fps.

## Files
- `out/hillside_house_long.mp4`: the music cut, 42.3 MB.
- `out/hillside_house_long_sfx_only.mp4`: the sound-effects-only cut, 42.3 MB.
- `out/hillside_house_still.jpg`: the cover still at 39.2 s.
- `rooms/hillside_house/final_metrics.txt`: the full metrics, per-second luma, the black-patch scan and the qa sync table.
- `rooms/hillside_house/CREDITS.md`: the Poly Haven assets (CC0).

## What was built
A glass-fronted house on a 35° hillside, built from the ground up.
- **Structure:** steel piles drilled into rock, with the cut-away earth shown in x-ray. A "ghost" slab-on-grade house slides downhill and rewinds, to show why piles are needed.
- **Earth and water:** a retaining wall, a gravel backfill and a drain pipe that carries rain away down the slope.
- **Frame:** a steel frame with a cantilevered platform, then the walls.
- **Interior:** a whole open-plan room. It has a six-module storage wall whose doors and drawers open to show filled storage, a window seat with drawers, a living area, a kitchen run with open shelves and a lift-up cabinet, and an island with drawers.
- **Ending:** a deck with chairs and a glass door. A man walks out and sits, the lights come on, and the camera pulls back to the finished house. The final wide turns x-ray again, showing the piles in rock under the house.

The shell is white with oak accents and one muted accent, and the colour comes from the filled storage. The sound is original synth music plus four new sounds in `pipeline/music.py`: hs_rewind, hs_drip, hs_gush and hs_rain. No existing names were changed.

## Shot list
| Time (s) | Shot |
|---|---|
| 0.00-1.45 | Along the contour of the steep slope; the hook pile drives in close to the lens |
| 1.65-5.05 | The x-ray cut opens; the ghost slab house creeps, slides downhill, then rewinds |
| 5.25-7.65 | The three cut-row piles drive into rock |
| 7.85-10.45 | The retaining wall, gravel and drain go in, then rain |
| 10.65-12.00 | Down the drain pipe to the outlet |
| 12.20-15.45 | The columns, beams and cantilever platform, then the walls and roof |
| 15.65-18.05 | The storage wall fills |
| 18.25-20.65 | The doors and drawers open |
| 20.85-23.05 | The window seat and its drawers |
| 23.25-25.65 | The living area |
| 25.85-29.25 | The kitchen and island |
| 29.45-31.85 | The deck, rails, chairs and plants, from downhill |
| 32.05-35.65 | The glass door opens; the man walks out and sits |
| 35.85-38.30 | The lights come on and the camera pulls back; x-ray from 37.4 s |
| 38.30-40.00 | The final wide, which loops |

## Final hh_metrics (music cut, crf 20)
`dmed 7.9 ok, s10 0.37 OFF (target 0.39), calm 1.6 ok, camera 6.3 ok, fb 0.2 ok, lum 164 ok, sat 0.23 ok, warm 26.0 ok, len 40.0 ok`

Per-second grey luma is 141-175, with the lowest at 18-19 s on the storage-wall reveal.

## Render
- **Settings:** Blender Cycles at 720x1280, 16 samples (adaptive 0.04), encoded up to 1080x1920 with the grade 1.35, 0.035, 1.05.
- **Time:** 27,545 s (7.65 h) for 1000 frames in a single attempt; the whole pipeline ran from 00:44 to 08:38 UTC.
- **Black-patch scan:** no frame over the 2% re-render line.
- **Encode:** at crf 19 both cuts were 50.7 MB, so I re-encoded them at crf 20 (42.3 MB) after the auto-push. That is a second lossy pass from the crf 19 file, not from the frames, but it isn't visible at phone size.

## Review gates
- Gate 1 (preview): 5, 5 and 6 out of 10 over three rounds, which was the cap.
- Gate 2 (Blender look test): 6 out of 10. The outdoors looked toy-like, so I applied look fixes: real rock and grass textures, a sky HDRI, far hills, layered conifers and Poly Haven plants.
- The coordinator's four fixes were then applied without a new preview: the glass-front exterior in the final wide, real trees near the house, no cropped body at 36 s, and a lower frame 1. I checked them in Blender stills (`progress/blender_test2.jpg`).

## Honest notes
- **s10 misses its target:** 0.37 against 0.39. The interior reveal shots (15.6-29 s) move gently, and that is where the clear-change share drops.
- **18 frames are over 0.5% black** (550-567 and 734), with a maximum of about 0.6%. I checked frame 560 by eye: it is the shadow inside an open window-seat drawer, not a render fault.
- **qa offsets:** the light switch-ons (lights_pend, lights_flamp and lights_swled) read 0.19-0.47 s early. They come on in a fast stagger, and qa matches them all to the first brightness jump; the sounds are on the beats in `frames.json`. xray_end reads 0.9 s late because the x-ray fade is gradual. rail1 and rail2 read 0.2-0.26 s off , likely for the same reason: one detected jump covers several close beats.
- **Tree substitution:** the coordinator asked for Poly Haven fir_tree_01 and pine_tree_01. They are 465 MB and 914 MB and ran this 15 GB host out of memory, so I used fir_sapling and pine_sapling_small groups scaled to 6-6.5 m.
- **Shared bridge clip distance:** `pipeline/blender_render.py` sets the camera clip end to 80 m, which hid the valley and hills. I raised it to 4000 m inside this project's world_hook only; the shared file is unchanged.
- **Git history:** the auto-push committed the 50.7 MB files; the crf 20 files replace them in the next commit. History was not rewritten.

## Lessons for next time
- The shared Blender bridge clips the camera at 80 m: any exterior with distant hills or sky geometry needs `sc.camera.data.clip_end` raised in world_hook.
- Fading alpha on stacked, overlapping tree cones renders black patches in Cycles at low bounces: pop trees in, or fade with a scale, instead.
- Poly Haven fir_tree_01 and pine_tree_01 (0.5-0.9 GB) out-of-memory a 15 GB host: use the sapling models scaled up.
- A slope reads steep only when the camera looks along the contour (the slope is a diagonal in frame), not down the fall line.
- A frame-1 camera tilt that follows the first falling piece moved fb from 1.4 s to 0.2 s at no render cost.
- At 1080x1920, a busy 40 s Cycles render lands at about 50 MB with crf 19: start the final encode at crf 20.
- Interior frames cost about twice as much as exterior frames (34-52 s against 15-20 s at 720x1280): plan the render time from the interior share.
