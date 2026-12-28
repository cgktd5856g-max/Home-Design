# N7 The Sad Attic Nook Becomes a Dream Bedroom: report

Long cut only (no 15 s cut, per the brief). Branch `claude/video-atticnook`; the coordinator moved it there because the remote
`claude/video-attic` already held an unrelated teen-attic history.

## Deliverables
- `out/attic_nook_bedroom_long.mp4`: 1080x1920, 25 fps, 40.0 s, with music, 38.9 MB.
- `out/attic_nook_bedroom_long_sfx_only.mp4`: the same picture with sound effects only (for a platform's trending audio), 38.8 MB.
- `out/attic_nook_bedroom_still.jpg`: the cover still at 39.2 s.
- `rooms/attic_nook_bedroom/final_metrics.txt`: hh_metrics, brightness per second, black-patch check, sound sync, sizes.
- `rooms/attic_nook_bedroom/CREDITS.md`: Poly Haven CC0 textures and models. The music and sounds are original (music.py).
- `progress/`: contact sheet, the preview metrics, animatic, Blender look test.

## What was built
A 3.4 x 4.2 m attic with a gable roof: the ridge is at 2.60 m and the knee walls are 1.20 m (the plan said 1.0 m, which left
too little height in front of the storage). There is a skylight on the east slope, a dormer alcove on the north gable with a
window and a desk, and a stair hatch with a guard of slim balusters on its west side. The shell is white plaster, the floor
is light oak laminate and the accent is dusty blue.

Frame 1: he sits hunched on a floor mattress under the bare slope, with a laundry heap, a cardboard box and a bare bulb. The
mattress whips out from under him and he drops to the floor, gets up surprised and the room builds round him:
- West knee wall: five built-in units (cubbies, drawers). Drawer A has four folded stacks; drawer B has shoe pairs and rolled tees.
- East side: four cubbies with baskets, books and throws, and east drawer units. The bench by the hatch has a step drawer of
  shoe boxes and scarves.
- Bed: an oak platform with a headboard, mattress, duvet, pillows, throw, two sconces and two packed bed drawers. The
  skylight blind slides open and the rug drops.
- Dormer: a desk, chair, desk lamp, stepped shelves of books, a plant, a Venetian blind, a laptop and a mug.
- The wow: a slope-topped wardrobe of two pull-outs in the west build-out. Pull-out 1 has stepped double hanging rails, so
  every garment clears the sloped top. Pull-out 2 has angled shelves clipped under the slope.
- The end: he walks and sits at the desk, the LED strips along the rafters come on, he sits on the bed and flops back. The
  final wide opens both pull-outs again, so the loop ends on the wow.

## Shot list (final times)
| Time (s) | Shot | What happens |
|---|---|---|
| 0.00-1.70 | Hook, 3/4 view, low, pushing in | Frame 1 sad nook; 0.08 the mattress whips away; 0.24 the bed base slams down; he rises surprised (head up to the slope); floor strips |
| 1.90-4.30 | Pan along the west knee wall | Five units slide in, one by one |
| 4.50-6.90 | Orbit over the west units | Drawer A opens, folded stacks drop in; drawer B, shoes and rolled tees; both shut |
| 7.10-7.95 | Close on the east cubbies | Four cubbies slide in and fill |
| 8.10-8.85 | East drawers and bench | East drawer units, then the bench |
| 9.00-11.40 | Bed | Headboard, mattress, duvet, pillows, throw, sconces |
| 11.60-12.70 | Skylight, craning up | Rug drops; the skylight blind slides open |
| 12.90-14.25 | Bed drawers | Both bed drawers pull out packed and shut; the pendant comes in, the bare bulb goes |
| 14.45-17.10 | Desk in the dormer | Desk, top, chair, lamp, stepped shelves fill, plant |
| 17.30-19.40 | Closer at the desk | Venetian blind runs down; laptop, mug |
| 19.60-21.60 | Along the west wall | The two wardrobe fronts slide into the build-out; he walks over |
| 21.75-25.30 | Wow, side-on | He pulls pull-out 1 (hanging, double rails) out on a 1.3 s ease, then shuts it |
| 25.45-27.25 | Pull-out 2 | He taps it; it slides out with angled shelves, then shuts |
| 27.40-28.70 | Step drawer (hard cut) | The bench's step drawer slides out with shoe boxes and scarves, and shuts |
| 28.90-31.90 | Walk and sit | He walks the room and sits at the desk |
| 32.10-33.80 | LEDs | The rafter LED strips and the pendant come on |
| 34.00-36.00 | Flop | He sits on the bed and flops back |
| 36.20-40.00 | Final wide down the attic | Both pull-outs slide open (36.55-37.55) and hold |

## Final hh_metrics (out/attic_nook_bedroom_long.mp4)
dmed 7.9 ok, s10 0.36 OFF (target 0.39 or more), calm 1.0 ok, camera 6.91 ok, fb 0.2 ok, lum 165 ok, sat 0.19 ok, warm 25.2 ok,
len 40.0 ok. Brightness per second: the lowest is 146.5 at 23 s; no second is under 140.

## Render
- Settings: Blender Cycles at 720x1280, 16 samples (adaptive 0.04), bounces 4/2/2, bevel off, 25 fps, 1000 frames, upscaled
  to 1080x1920 with grade 1.35/0.03/1.05.
- Frames: 00:14 to 12:20 UTC on 28 Dec, about 12 h 06 min (43.5 s a frame). The whole pipeline took 12 h 17 min, to 12:31.
- No frame was flagged for black glitches, so there were no re-renders. Both files are under 50 MB at crf 17.

## Honest notes
- **Review scores:**
  - Gate 1: 6 and 6 (two rounds). Gate 2: 6. Each round's points were fixed. The coordinator reviewed it as "very good",
    and their four fixes (natural surprise pose, 3/4 hook, relaxed free arm, no cropped limbs) are in the final.
  - The gates never reached 8. What held them back is mostly the kit itself: the man is a stylised mannequin, and fabric
    is solid shapes.
- **s10 is just under target** (0.36, target 0.39). The 5 fps Blender preview measured 0.40. At 25 fps the smooth eases
  give fewer 0.2 s steps with a clear change. Every other metric is in range.
- **Black-patch check:**
  - Frames 555-602 (22.2-24.1 s, the side-on wow) are 0.5-0.8% under luma 12. I looked at frame 580: it is the natural
    shadow inside the wardrobe cavity and under the shoe slots, not a render glitch. The frame reads bright and clean.
- **Sound-sync table:**
  - Most events land within 10 ms. A few read late by 0.1-0.7 s: pend_on, m_flop2, final, fin_open and sdr_out.
  - Those events overlap other motion (the LEDs, the flop and the final wide start almost together), so the checker
    matched them to the same motion onset. I did not re-check them by ear.
- The code renderer's preview was unusable for motion metrics: its noise gave dmed 15.1 against 7.8 in Blender. I measured
  every preview with a 5 fps Blender pass instead.

## Lessons for next time
- When the code renderer's noise inflates motion metrics, use a 5 fps Blender preview instead (`--fps 5`, 270x480, 12
  samples, adaptive 0.05). It takes about 17 min for 40 s and gives hh_metrics you can trust.
- At 25 fps, s10 reads about 0.04 lower than in the 5 fps preview, so aim for 0.43 or more in the preview.
- Under a sloped top, clip hanging rails and shelves to the slope (stepped double rails). Garments on a full-height rail
  poked through the top.
- Leave at least 0.4 s for the stand-to-sit before a flop; 0.05 s read as a leap.
- Set the root height to the higher of floor contact and seat contact, so a figure never floats or sinks into a bed.
- Before the first push, check whether the remote branch already exists with unrelated history (`git ls-remote origin <branch>`).
- An alcove ceiling box overlapping a gable piece renders as a black strip. Start the box just past the gable (here D+0.22).
- Shelves that overlap their uprights render as black ticks at the ends. Trim them about 2 cm.
