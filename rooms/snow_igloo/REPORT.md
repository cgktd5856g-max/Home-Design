# V14 snow_igloo: How a Pile of Snow Becomes a Warm Little House (REPORT)

## What was built
- A 41.5 s narrated explainer (1080x1920, 25 fps), rendered in Blender Cycles from `rooms/snow_igloo/project.py`.
- The story: the builder packs a snow pad, saws blocks, and raises a spiral dome of 78 blocks, narrowing to a key block on top. He digs a sunken entrance trench, so the cold air sinks and stays out. Then he builds a raised sleeping platform, where the warm air rises and stays in.
- He adds blankets and a rug, pokes a vent, and lights the lantern. He fills three carved wall niches, a duffel and basket, and a stove pit. The video ends on the payoff section and then a wide shot that loops.
- A cutaway section (the east half removed by geometry swap, with a blue cut face and outline) shows the inside through most of the build.
- Outputs:
  - `out/snow_igloo_long.mp4`: voice, music and sound effects.
  - `out/snow_igloo_long_voice_sfx.mp4`: voice and sound effects, no music.
  - `out/snow_igloo_still.jpg`: a still frame.
  - `rooms/snow_igloo/final_metrics.txt`: the final metrics and sound-sync checks.
- Narration: Kokoro `am_michael` at speed 1.1, 10 lines. One line was added to the plan's script: "Shelves carved into the walls hold everything you need."
- Music and sound effects are original, from `pipeline/music.py`. I added one new sound kind there, `ig_rasp` (the saw stroke); no existing name was changed.

## Shot list (start times in seconds; "cut" means the section view)
| # | t | shot |
|---|---|---|
| 0 | 0.00 | Hook: the key block drops to the lens, then pulls back to the finished section (cut) |
| 1 | 1.00 | Wide section (cut) |
| 2 | 2.20 | Close on the cosy interior (cut) |
| 3 | 3.40 | Rewind to bare snow; stomping the pad, low angle |
| 4 | 5.30 | High view of the packed pad; the bricks appear |
| 5 | 7.40 | Sawing blocks |
| 6 | 8.60 | Lifting a block, low angle |
| 7 | 9.90 | Spiral cascade, orbit |
| 8 | 11.80 | North column, section (cut) |
| 9 | 13.80 | Top section, the rings narrowing (cut) |
| 10 | 15.85 | The key block hole, seen from below |
| 11 | 17.55 | Outside: the key block drops in, and the joints shimmer |
| 12 | 19.55 | Digging the entrance trench, 3/4 view |
| 13 | 21.60 | Cold air sinks into the trench (cut) |
| 14 | 23.75 | The sleeping platform slabs land; warm air rises (cut) |
| 15 | 25.45 | Blankets, sleeping bag, pillow and rug |
| 16 | 27.30 | Poking the vent; steam |
| 17 | 29.25 | The lantern lights up |
| 18 | 31.60 | Niche A: flask, mugs, jars, bowls |
| 19 | 32.30 | Niche B: books, gloves, hats |
| 20 | 32.95 | Niche C: food |
| 21 | 33.60 | Duffel and basket |
| 22 | 34.30 | Stove pit, kettle, boots |
| 23 | 35.33 | Payoff from the NE, snow gust (cut) |
| 24 | 37.45 | Inside, 3/4 view from the SE (cut) |
| 25 | 39.45 | Final wide shot, the loop point (cut) |

## Final hh_metrics (out/snow_igloo_long.mp4)
dmed 10.3, s10 0.53, calm 1.0, camera 5.33, fb 0.2, lum 172, sat 0.18, warm 3.2 (OFF, on purpose), len 41.4.
- Every second is at brightness 142 or higher (the lowest is 142, at 16 s).
- Near-still stretches: none.
- Dark frames: 0 (the worst frame is 0.38% dark, under the 0.5% limit).
- The black-frame scan flagged 0 frames.
- QA passed: 1080x1920 h264, 25 fps, AAC audio, 41.5 s; each file is 33 MB.

## Render time
- 720x1280, 16 spp adaptive 0.04, bounces 4,2,2, no bevel; 1,038 frames.
- The render started at 13:42 UTC and finished at 21:54. About 20 s a frame for the first 787 frames.
- The container restarted at frame 787. The render resumed at 18:26 from the frames already on disk, at about 49 s a frame (a slower container).
- Encoding, QA and the push finished at 22:12 UTC. The total is about 8.5 h of wall time.

## Honest notes
- Review gate 1 (preview) scored 5.5, 5.5 and 6 over its three rounds, and review gate 2 (Blender stills) scored 6. All were below the target of 8. Fixes were applied after each round, then the coordinator's seven fixes (beanie and face, a sharp hook, cold and warm air as glow dots, vent steam, cool lantern light, coral limited to about 1 in 5, deeper pines) before the final.
- Warm (red minus blue) is 3.2, well below the 22–57 "hits" band. I kept it cool on purpose: this is a snow house, and a warmer grade (0.07 or more) turned the white snow cream, which breaks the owner's rule.
- The pines and mountains are simple low-poly shapes, and the person is the shared stylised figure.
- The pipeline has no depth of field, so the close shots are sharp all through.
- Some close storage shots (niche C, the duffel) fill the frame with one wall and read a little flat.
- Sound sync: builder events are within about 50 ms. Some cuts carry no sound on purpose (shots 24 and 25 ride the music), and a few soft pops fall between onsets.

## Lessons for next time
- Overlapping alpha or billboard cards need `transparent_bounces` of 16–24, or the overlaps render black. Emission-only cards are safest.
- Sort any strata or height list before you build quads from it; an unsorted list inverts faces and they render black.
- On snow or white interiors, a warm grade above 0.05 reads cream. Stay at 0.03–0.045 and accept a low warm metric.
- Coplanar cut caps where two section solids meet (a tunnel and a dome) render as a black square. End one solid short of the other, or merge the caps.
- A `fg._hair_shell` beanie reads as a hat; a thin lathe band at eye height reads as goggles.
- A container restart kills the render but keeps `.render/`. Autopipe's resumable frame check restarted cleanly from frame 787, so always make the final pipeline resumable.
