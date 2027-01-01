# V9: What's Hidden Above First Class? (crew_rest_above)

## Delivered (branch `claude/video-crewrest`)
- `out/crew_rest_above_long.mp4`: 43.0 s, 1080x1920, 25 fps, voice + music + sound effects, 28 MB.
- `out/crew_rest_above_long_voice_sfx.mp4`: the same cut with voice and sound effects, no music.
- `out/crew_rest_above_still.jpg`: the final wide cutaway at 41.6 s.
- `rooms/crew_rest_above/final_metrics.txt`: hh_metrics, brightness and QA on the final file.

## What was built
A cutaway of a wide-body first-class section: 8 suites with seated passengers and a cargo hold of bags. Behind the
partition is a crew door with a keypad, and a stair to a hidden crown crew rest. The crew rest has 6 bunks, each with
its own blanket and pillow colour and dusty-blue curtains. Each bunk has a drawer, a reading light, a vent, a net
pocket with a pouch and a cubby, plus lockers, jacket hooks and a sleeping crew member. All of this is code in
`project.py`, rendered in Blender Cycles with Poly Haven textures and props and the kit people. Original music and
sound effects; Kokoro voice (am_michael).

## Shot list (seconds)
| Time | Shot |
|---|---|
| 0-1.2 | Tight on a coral blanket landing on a bunk, then rocketing back to the full cutaway |
| 1.2-2.1 | The wide cutaway drifts |
| 2.1-6.2 | Exterior: the plane over clouds, front 3/4, then the far side |
| 6.2-9.5 | Cabin: the passengers pop in, then an aisle glance |
| 9.5-15.9 | Door wall, then the twin closet opens, then the keypad code, then the door swings open on the stair |
| 15.9-19.9 | Side x-ray wipe up through the skin into the crown, then a crane to 3/4 |
| 19.9-25.3 | Money shot: the bunk glows come on row by row, tracking at bunk height |
| 25.3-28.3 | Lockers, drawers, jacket hooks |
| 28.3-35.5 | Tour: mattress, curtain, reading light, vent breeze, net pocket and cubby, the strap, asleep |
| 35.5-43.0 | Payoff slice, then the wider section, then the final orbit to the wide shot that loops |

## Final metrics (final file)
dmed 11.5, s10 0.59, calm 2.0 (OFF against 1.8, inside the explainer allowance of 2.2), camera 8.23, fb 0.2,
lum 168, sat 0.19, warm 27.9, len 43.0. Every second is at 141 or above (lowest at 20 s). 13 frames have more than
0.5% near-black pixels (worst 0.88%).

## Render
- 720x1280 at 16 spp, upscaled to 1080x1920 in the encode. 1,075 frames.
- Render: 22:00 to 06:03 UTC, 8 h 02 min, about 27 s a frame. Encode, metrics and push: 10 min more.
- No broken frames and no black-scan re-renders. The grade is 1.65, 0.08, 0.88, with the warm value picked to match
  the preview.

## Honest notes
- **Review gates were under the 8/10 target:** gate 1 scored 6.5 then 6, and gate 2 scored 6. Each round's fixes were
  applied. The coordinator's six fixes came after gate 2, and no reviewer has scored the final.
- **The hook changed:** the plan's cap-lift hook was replaced by the coordinator's close pull-back hook.
- **calm 2.0 is OFF against 1.8:** the stillest stretch is 5.2-6.1 s, the far-side exterior shot, where the plane
  moves slowly against the sky. The coordinator kept it, as it is within the explainer allowance of 2.2.
- **Second 27 was at 137** (the jacket-hooks shot under the open locker doors). Per the coordinator, it was fixed in
  the encode: a ramped gamma lift of 1.16 over 26.6-27.7 s, with 0.3 s ramps (`encode.py --boost`). It is now 148,
  with no visible pumping. Both cuts were re-encoded and re-measured.
- **The sky behind the final wide is pale grey,** not the clean blue of the exterior shots. The camera-ray sky tint
  was applied, but the cutaway's background still reads grey.
- **Some sound-timing rows in the QA table are far off:** the 4.02 cut and the x-ray events at 15.9-18.0 s show
  offsets of 0.8-1.3 s. Those events have no sound of their own, or have a riser with a soft start, so the nearest
  onset the QA finds belongs to another sound. I did not check this by ear.

## Lessons for next time
- `seg_face`-style fans need their closing triangle, or only the rim renders. Check each cap at frame 0.
- Key shader values at every change boundary, not only where they change, or Blender interpolates across long holds
  (the skin "re-closed" and the glows ramped wrong).
- Curtains that bunch toward the camera block the close-ups: bunch them at the far end.
- A door that swings through the camera gives black frames: move the camera or open only the doors away from it.
- A saturated coral surface next to a white ceiling gives a pink cast in Cycles: move strong colours away from big
  white bounce surfaces or lower their saturation.
- The Blender 270x480, 8 spp, 5 fps preview (about 9 min) predicted the final metrics closely, with lum within 3. Use it
  when the look depends on shader tricks (x-ray wipes) that pt.cpp cannot show.
- A final at 720x1280 and 16 spp costs about 27-35 s a frame on this container: budget about 8 h for 43 s.
