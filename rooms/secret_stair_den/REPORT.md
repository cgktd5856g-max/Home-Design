# The Secret Room Under the Stairs (secret_stair_den): report

## Deliverables
These files are in `out/` and are 40.0 s long at 720x1280, 25 fps.
- `secret_stair_den_long.mp4` (36.2 MB) is the music and sound cut.
- `secret_stair_den_long_sfx_only.mp4` (36.2 MB) has the sound effects only.
- `secret_stair_den_still.jpg` is the still at 39.2 s.

## What was built
The room is a white hallway, 3.4 x 5.2 x 5.0 m, with an oak stair and a white-panel closure underneath it.
- **Hall:** the stair builds step by step. Storage then fills:
  - two riser drawers of shoes;
  - a pull-out with five pairs of boots and an umbrella;
  - a shoe bench with six pairs and a sage cushion;
  - pegs with three coats.
- **Window:** a marble-sill window seat with a lifting lid. Its blinds come down and cast slatted sun.
- **Coming home:** Mum comes in the front door and hangs her coat. The boy follows her in, checks the panel and pushes it, and a hidden door opens.
- **Den:** the closure sinks away and LED strips light the den. Then everything lands:
  - a desk with a drawer of packets;
  - a monitor showing an abstract landscape;
  - posters;
  - a tall unit of games and boxes;
  - a sage mini fridge with 32 cans;
  - fairy lights;
  - a sage beanbag that the boy sinks into, a stool, snacks and cushions.
- **Ending:** a cut-away section shows both sides. Mum looks around the hall and shrugs. The boy gives a small wave from the den. The video ends on a wide shot that loops.
- **Realism kit:** Poly Haven textures on every major surface, plus five Poly Haven models (see `CREDITS.md`). The people are the kit's people, and the storage is filled with kit props.

## Shot list (40.0 s)
| Time (s) | Shot |
|---|---|
| 0.0-3.2 | Hook: the boy faces the bare under-stair wall, then the stair builds (2 angles) |
| 3.4-6.3 | Steps, landing, rail and art (2 angles) |
| 6.5-9.4 | Riser drawers and the pull-out fill (2 angles) |
| 9.6-12.4 | Bench, shoes, coats, blinds and the window seat (2 angles) |
| 12.6-15.2 | Front door: Mum and the boy come home, and things land on the bench |
| 15.4-19.2 | The boy checks the panel, pushes it, the hidden door opens, the duck (2 angles) |
| 19.4-31.2 | Den reveal: the closure sinks, the LEDs come on, and the den fills (7 angles) |
| 31.2-36.8 | Section: Mum looks around, shrugs and leaves; the boy waves (4 angles) |
| 36.8-40.0 | Wide shot that loops |

## Final metrics (Blender cut, `final_metrics.txt`)
- **Pacing:** dmed 8.3, s10 0.37 (OFF; target 0.39), calm 1.0, camera 6.2, fb 0.2.
- **Colour:** lum 170, sat 0.19, warm 28.7, len 40.0.
- **Brightness:** at least 145 every second; the lowest is 145.4 at 14 s.
- **Black patches:** no frame has more than 0.5% black; the largest share is 0.35%.
- **Sound sync:** every landing sound is within ±140 ms of its motion, and most are within ±10 ms.

The render took 11.0 h (05:28-16:27 UTC) at about 39.5 s a frame, at 720x1280 with 16 samples. The scan for black frames flagged none.

## Honest notes
- **s10 is just below target (0.37 against 0.39).** The slow stretch is the section at 30-35 s, which runs at 4-6 against about 8-12 elsewhere. That calm is meant: it lets Mum's look-around read.
- **No preview after the coordinator's fixes.** The fixes were checked only with probe stills. The coordinator said to start the final, so the Blender cut is the first full-motion check of them. The metrics above are from that cut.
- **Review scores:** gate 1 reached 7.5/10 after 3 rounds. Gate 2 (Blender stills) scored 6/10, and its fixes went in before the final.
- **Faces:** the kit people have no faces, so the story is told with body and head motion. The "shh" gesture never read and was cut.
- **Final frame check:** a contact sheet of the final cut shows no black gaps and a lit hall in the section shots. There is no on-screen text.

## Lessons for next time
- On this room, motion in the Blender cut measured about 1.35x the preview's motion. Aim the preview's dmed at about 6 to land at about 8 in the final.
- Splitting each camera station into two angles about 0.2 s apart lifted s10 more than any change to the animation did.
- LED strips set into a soffit sit edge-on and don't read. A cove strip on the wall facing the camera, with its own light, does.
- Faceless kit figures can't do a "shh" or any close-up face gesture. Use head turns, hand-on-hip and shrugs at mid-distance in 3/4 view.
- A solid box fridge hides its contents. Build it as hollow walls with shelves so the cans show when the door swings.
- Keep REST probe durations at or under DUR, or the probe clamps and returns identical frames.
- A section-mode scene needs its own den-fill boost, or it dips below 140 in the last seconds.
- A background waiter dies at its 2-hour limit. On a 10-11 h render, expect about 5 re-arms.
