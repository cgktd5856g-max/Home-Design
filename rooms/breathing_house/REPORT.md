# V8 "How Does This House Breathe Through Its Garden?": report

## What was built
A 39.2 s narrated explainer at 720x1280 (25 fps), made in code only and rendered in Blender Cycles on the CPU. The
frame is a dollhouse cross-section at y=0 that cuts open the house, the lawn and the ground.

- **House:** a white shell with light wood, a dusty-blue sofa as the single accent, and a packed 8x5 cubby of fabric
  boxes, books, jars, baskets and plants that gives the colour. There is also a striped rug, a curtain, a glass slider
  and a vent on the east wall.
- **Earth tube:** the trench is dug, a half-pipe is laid about 2 m down along a filleted path, then backfilled. The
  pipe runs from a mushroom intake post on the lawn, past a white in-line fan, to the vent. Air bits run warm coral at
  the intake and cool blue at the house. In winter the colours swap.
- **Explainer beats:**
  - a hot room, with haze and a woman fanning herself with a book;
  - the door opens and bugs come in;
  - a ghost AC unit with a spinning meter;
  - the trench build;
  - an x-ray soil diagram: a warm band at the surface, a cool band deep down and white layer lines;
  - the money shot along the pipe, with heat soaking out into the soil;
  - a fan close-up;
  - the payoff room with cool air and bugs stuck at the glass;
  - snow, the winter section and a wide shot that loops.
- **Sound:** Kokoro narration (9 lines), original music from `music.py` (muted just before the payoff) and event sounds
  from the timeline.

Outputs on this branch:
- `out/breathing_house_long.mp4` (voice + music + effects, 42 MB);
- `out/breathing_house_long_voice_sfx.mp4` (voice + effects, 42 MB);
- `out/breathing_house_still.jpg`;
- `rooms/breathing_house/final_metrics.txt`.

## Shot list (times in seconds)
| Time | Shot | Narration |
|---|---|---|
| 0.00-0.80 | Fast eased push in on the intake post | "How does this house... breathe through its garden?" (0.08-2.88) |
| 0.80-2.06 | Intake close-up in coral, then along the pipe | |
| 2.06-3.02 | Cool puff from the vent | |
| 3.02-5.05 | Hot room: haze, the woman fanning with a book | "In summer, the room bakes. Open the door, and the bugs fly in." (3.10-6.89) |
| 5.05-7.10 | Door opens, bugs fly in, door shuts | |
| 7.10-10.55 | Ghost AC, fan and electricity meter | "Air conditioning works, but it's loud, and it eats electricity." (7.11-10.85) |
| 11.12-15.62 | Lids fly out, trench dug, pipe sections land, intake post, backfill | "So instead, you bury a long pipe under the lawn, about two metres down." (11.07-15.48) |
| 15.62-19.55 | X-ray soil diagram: oblique wide, then two low orbits | "Down there, the ground stays cool all year round, like a cellar." (15.70-19.41) |
| 19.55-22.60 | Money shot: tracking along the pipe as coral turns blue and heat soaks out | "A small fan pulls outside air through the pipe, and the earth soaks up the heat." (19.63-24.14) |
| 22.60-24.40 | Fan close-up from above | |
| 24.40-29.14 | Payoff: a clear, cool room, her reading, bugs at the glass | "Cool, fresh air comes out inside. No bugs, and almost no noise." (24.61-28.90) |
| 29.14-31.20 | Snow falls on the wide shot | "In winter, it works backwards. The ground warms the freezing air." (29.12-33.07) |
| 31.20-33.20 | Winter section: blue in, coral out at the house | |
| 33.20-35.30 | Crane back to summer | "That's a house that breathes through its garden. Would you build one?" (33.29-36.89) |
| 35.30-39.20 | Wide shot and a final drift that loops to the opening | |

## Final hh_metrics (from `final_metrics.txt`)
`dmed 10.0 ok, s10 0.5 ok, calm 0.4 ok, camera 9.52 ok, fb 0.2 ok, lum 169 ok, sat 0.21 ok, warm 24.8 ok, len 39.2 ok`

(After the fb fix: the first full render measured fb 0.8 OFF, so frames 0-20 were re-rendered with a wider start pose and
a sharper ease-out, about 25 min including the re-encode.)

- Every second is at brightness 145 or more (the lowest is 145, at 4 s).
- 6 frames have small black patches over 0.5% of the frame; the worst is 1.30%.
- The black-frame scan flagged no frames.
- The event sounds sit within about 250 ms of their marks. The one exception is the last cut marker (cut28), where the
  measured cut is 1.36 s early because the drift is too gentle to register as a cut. That is expected.

## Render time
- The final took about 8 h 40 min of wall time for 980 frames: from 15:13 UTC on Dec 31 to 23:54, plus about 11 min
  to encode and push.
- The container restarted once, after frame 296. autopipe resumed from the frames on disk, so none were re-rendered.
- The average was about 47 s a frame. The first frames took about 24 s; the room and particle shots were slower.

## Honest notes
- **fb fixed after the final.** The first full render measured fb 0.8, against 0.2 in a low-res 25 fps test before the
  coordinator's fixes. Low-sample noise inflated that test's score: at final settings, frames 0->5 differed by 11.1 per
  pixel on the raw PNGs and scored 8.5 once encoded. I widened the start pose (vf 72 to 80, from further out and higher)
  and the ease-out (power 3 to 4). The first step then rose to 23.7 on the raw frames, and the final measures fb 0.2.
  The new frame 0 shows the whole house and pipe system.
- **Review gates.** Gate 1 scored 5, 6 and 6, so it reached its 3-round cap below the 8 target. The fixes from the
  last round were applied and checked in stills, not re-scored. Gate 2 scored 6.5; its fixes were applied, and then
  the coordinator's five fixes.
- The woman is a generic `figure.py` person with no real facial detail. She is kept at mid-distance or a 3/4 view.
- The lawn beat where she stands outside was dropped at the coordinator's request.
- The winter sky is still the summer HDRI. Only the lawn, the flakes and the colour swap carry winter.
- The x-ray is a temperature tint with a rising wipe, not see-through soil, which read as water underground.
- The depth-of-field request could not be met, because the pipeline has no depth of field. Sharpness came from the
  shorter shutter instead.

## Lessons for next time
- Measure fb at final samples and size (render frames 1 and 6, then diff them at 45x80), not at 270x480 with 8 spp:
  noise at low samples doubled the score, so a 0.2 pass became a 0.8 fail in the final. Re-rendering only the hook
  frames and re-encoding fixes it in about 25 min.
- The warmth held this time: the final measured warm 24.9 against 27.5 in the preview, about 2.6 cooler, with the
  same grade of 1.25,0.08,1.0. V7's loss of about 10 points is not universal, so check the encode rather than
  pre-warming.
- Keying a shader value only at its change points makes Blender interpolate across jumps (the air turned pink).
  Key the frame before each change too, or drive the colour from a keyed object property read by an Attribute node.
- A round alpha-masked card needs its card size at 1 and its scale set by the billboard; a small card clips the mask
  into squares.
- Boxes that overlap along a face render as black corner squares in Cycles. Butt them instead.
- Container restarts kill the waiter but leave the frames. Relaunching autopipe with setsid resumes from disk, so
  check `ls final/frames | wc -l` before assuming work is lost.
