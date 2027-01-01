# V12 "Why Does This House Sit on Wheels?": report

## What was built
The video is a 42.4 s narrated explainer (1080x1920, 25 fps). It is about a round, single-storey house on a concrete
ring foundation. The house rolls on 16 steel wheels round a ring rail. A dusty-blue motor turns a pinion against a
fixed ring gear, so the house turns slowly to follow the sun:
- the bedroom faces the sunrise;
- the solar panels face the sun at noon;
- the living room faces the sunset.

After the daily turn, the roof flies off and the curved storage fills:
- a wardrobe with 9 drawers;
- book shelves;
- baskets in the study cubbies;
- window-seat lids over blankets;
- a curved kitchen with drawers and shelves.

It ends with a tap on a blank wall switch, a half turn against a fixed tree, and a wide that loops back to the wheel in
the hook.

- **Scene:** `project.py` holds 224 pieces and 120 materials. It uses the realism kit: Poly Haven plants, trees, a
  vase, fruit and textures (see `CREDITS.md`), plus the kit books, jars, folded clothes and tees, and the `wm`
  woman.
- **Narration:** the Kokoro voice (am_michael, speed 1.1, gap 0.22, chain "pro", hook gain 1.5). It runs 12 lines
  (`voice.json`) and ends at 40.24 s.
- **Sound:** original music (bpm 120, with a 0.25 s mute before the payoff line) and sound effects synced to every
  landing.
- **Shared code:** no shared pipeline file was changed. Everything new is in `project.py`, `bright.py` and
  `encode.py`.

## Outputs (pushed)
- `out/rotating_house_long.mp4`: voice, music and sound effects, 42 MB.
- `out/rotating_house_long_voice_sfx.mp4`: voice and sound effects, no music, 41 MB.
- `out/rotating_house_still.jpg`: a still at 28.6 s, the dollhouse shot with the roof off.
- `rooms/rotating_house/final_metrics.txt`: hh_metrics, per-second brightness and qa.

## Shot list
The full table with times, shots, actions and sounds is in `PLAN.md`, under "As built → Shot list" (26 shots).

| # | Time (s) | Shot |
|---|---|---|
| 0 | 0.00-2.43 | hook: wheel on the rail, pull back to the turning house |
| 1 | 2.43-4.02 | high orbit over the round roof |
| 2 | 4.02-6.27 | exploded view: the house lifts, 16 wheels pop in, the house settles |
| 3 | 6.27-8.10 | low along the rail |
| 4 | 8.10-9.87 | the concrete ring foundation and rail clips |
| 5 | 9.87-11.85 | motor and pinion on the ring gear |
| 6 | 11.85-13.75 | wide with chevrons travelling on the lawn |
| 7 | 13.75-15.35 | sunrise |
| 8 | 15.35-16.96 | she sits up in bed |
| 9 | 16.96-18.45 | noon |
| 10 | 18.45-20.47 | panel glint |
| 11 | 20.47-22.05 | sunset |
| 12 | 22.05-23.86 | sofa |
| 13 | 23.86-26.30 | top-down: a whole day's turn |
| 14 | 26.30-27.72 | sunflowers |
| 15 | 27.72-29.30 | roof off (dollhouse) |
| 16 | 29.30-30.90 | wardrobe |
| 17 | 30.90-32.02 | books |
| 18 | 32.02-32.92 | baskets |
| 19 | 32.92-33.90 | window seat |
| 20 | 33.90-35.62 | kitchen drawers |
| 21 | 35.62-37.32 | kitchen shelves |
| 22 | 37.32-38.62 | she taps the wall switch |
| 23 | 38.62-39.70 | half turn past the tree |
| 24 | 39.70-40.45 | low at the wheels |
| 25 | 40.45-42.40 | final wide, looping to the hook |

## Final hh_metrics (out/rotating_house_long.mp4): all OK

| Metric | Value | Target |
|---|---|---|
| dmed | 10.9 | 7.5 or more |
| s10 | 0.54 | 0.39 or more |
| calm | 1.6 | 1.8 or less |
| camera | 8.29 | 1.8 or more |
| fb | 0.2 | 0.4 or less |
| lum | 161 | 138-178 |
| sat | 0.25 | 0.17-0.38 |
| warm | 26.1 | 22-57 |
| len | 42.4 | 34-46 |

- **Brightness:** the lowest second is 140 (at 7 s), so every second is at 140 or more. No near-still stretch is
  longer than 0.8 s.
- **Dark frames:** the black-frame scan flagged 0 frames. 33 frames have more than 0.5% of pixels at luma below 12 (my
  own scan with a looser count finds about 100, the worst at 1.37%). I checked these frames: the dark pixels are
  contact shadows, in the gap under the platform (the hook and the 10 s and 27 s wheel shots), inside the open kitchen
  drawers (35 s) and behind the wheels in the final wide. None is a render fault.
- **Sound sync:** all wheel, pinion and storage sounds land within 10 ms. Cut offsets are larger because cuts carry no
  sound of their own.

## Render time
- **Render:** the final ran at 720x1280, 16 samples, adaptive 0.04, bounces 4,2,2, no bevel, upscaled in the encode.
- **Time:** 1,060 frames took about 13 h of CPU, averaging about 44 s a frame. The range was about 40 s a frame in the
  exteriors to about 69 s a frame in the kitchen and ending.
- **Timeline:** it started at 10:10 UTC and the last frame finished at 23:11 UTC. A container restart stopped it at
  frame 193, and it resumed from the frames on disk. The encode, qa and push were done at 23:25 UTC.
- **Earlier work:** the preview passes took about 25 min each at 270x480, 8 spp and 5 fps.

## Honest notes
- **Review gates below 8:**
  - Gate 1 scored 5.5, 6 and 5.5 over its 3 rounds.
  - Gate 2 scored 6.
  - The coordinator's review listed 6 fixes.

  All fixes were applied. I did not re-run a reviewer on the final, so I don't know its score.
- **No preview after the last changes:** the coordinator fixes were checked in stills only (about 10 frames), not in
  a fresh preview. The final metrics above are the first full-length check of those changes.
- **Narration:** the plan's 9 lines ran about 30 s, so 3 short lines were added (the rail, and two for the storage
  tour) to reach the long-cut length.
- **Look:**
  - The house reads as a clean 3D illustration more than a photograph. The sunflowers and the chevrons are stylised.
  - The encode lifts gamma on 324 frames (at most 1.117) to keep every second at 140 or more.
  - The lifted seconds are those near 7 s, 14 s, 21 s and 31 s.
- **Kitchen drawers:** the k1 drawers stay shut, to keep the shelf shot readable.
- **The 15 s cut** was not made; the brief asked only for the long cut.

## Lessons for next time
- Transparent bounces 8 cost about 40% more time a frame than 4, with no visible gain in glass. Use 4 for the final.
- The hook fb can be judged on the first 8 final frames: render them first, and check the f1→f6 change (10 or more)
  before the whole 13 h run.
- Shots with a camera riding a turning house need the camera pose converted from the house frame to the world frame
  every frame (pos rotated, yaw minus theta). Build that helper before any station is written.
- A per-station exposure table (EXPO_ST) and per-station fills were the fastest fix for dim seconds. Fixed global
  lights can't brighten both the interiors and the exteriors.
- Clamp the HDRI (min 2.5 per channel) when a keyed SUN lamp moves: its baked sun otherwise fights the moving one.
- Interior shots looking at the glass need always-on room glow lights, or the rooms go dark from outside.
- Kitchen and storage close-ups render about 1.5 times slower than exteriors. Budget the final by shot, not by the
  first 100 frames.
- When the brief counts black pixels (luma below 12), contact shadows under a raised platform count too. Add a fill
  under it early, not after the preview.
