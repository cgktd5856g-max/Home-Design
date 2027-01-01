# V11 Snow-door cabin: report

**"Why Does This Cabin Have a Door Three Metres Up the Wall?"** is a 41.0 s narrated explainer at 1080x1920 and 25 fps, rendered in Blender Cycles.

## Outputs (the final render was committed in b5ec808; both cuts were re-encoded afterwards with the 23 s lift)
- `out/snow_door_cabin_long.mp4`: voice, music and sound effects (35 MB).
- `out/snow_door_cabin_long_voice_sfx.mp4`: voice and sound effects, with no music (35 MB).
- `out/snow_door_cabin_still.jpg`: the still at 39.5 s.
- `rooms/snow_door_cabin/final_metrics.txt`: the full metrics, brightness and QA output.

## What was built
- **The cabin:** an A-frame cabin with a white shell, light oak and one dusty-blue accent, on a mountain site with an HDRI sky, pines and peaks.
- **Inside:** a ground floor with a stove, sofa, rug and glazed south gable. A ladder at x = -0.95 climbs to a loft with three packed drawers and cubbies, and the high door opens from the loft.
- **Storage:** nine kinds pop in as the camera reaches them:
  - coloured fabric bins and jackets;
  - boots and hats;
  - five pairs of skis and a sled;
  - knee-height bins;
  - drawers of printed folded clothes;
  - cubbies with jars, games and folded throws.

  The log store is static.
- **Snow and x-ray:** a cut block with 6 snow layers, which land one by one during the storm. An x-ray cutaway keeps the snow opaque except for a clear pocket with a blue outline, onto the buried front door.
- **The man:** one figure who opens the door, pushes, climbs, steps out and walks away. His footprints stay in the snow, with a crunch on every step (new sound `sd_crunch` in `pipeline/music.py`; no existing sound type changed).
- **Voice:** Kokoro `am_michael` reads 9 lines, ending at 38.95 s. The music mutes for 0.25 s before the payoff.

## Shot list (the camera table `ST` in `project.py`; a hard cut with a whoosh into every shot)
| # | Time (s) | Shot |
|---|---|---|
| 0 | 0.00-1.10 | Hook: outside and low, in x-ray; the high door bursts open at the lens |
| 1 | 1.10-2.05 | Behind him as he walks out on the snow |
| 2 | 2.05-3.52 | Pull back: the cabin buried, the snow layers in section |
| 3 | 3.52-4.45 | Rewind to summer: the door opens onto air |
| 3b | 4.45-5.25 | He looks out, 3 m up |
| 4 | 5.25-6.05 | A ghost stair appears and fails |
| 5 | 6.05-7.05 | A ghost balcony appears and fails |
| 6 | 7.05-8.80 | Low, looking up at the open door; he shrugs |
| 7 | 8.80-11.15 | Crane up and out over the valley |
| 8 | 11.15-12.30 | Winter comes |
| 8b | 12.30-13.40 | Snow on the roof and the pines |
| 9 | 13.40-15.30 | Storm, the whole block from the south-east: layers 1-3 |
| 10 | 15.30-17.80 | Storm from the south-west: layers 4-5 reach the sill |
| 11 | 17.80-19.55 | X-ray: the buried front door |
| 12 | 19.55-20.15 | Inside: he pushes the door |
| 13 | 20.15-21.55 | X-ray: it won't move |
| 14 | 21.55-22.85 | The whole room: glass gable, stove, sofa |
| 14b | 22.85-23.35 | He climbs; the packed south wall pops in |
| 15 | 23.35-23.95 | Boots and hats pop in |
| 15b | 23.95-24.55 | Skis and the sled |
| 16 | 24.55-26.35 | The loft drawers slide out |
| 17 | 26.35-28.70 | Cubbies pop in; he opens the high door |
| 18 | 28.70-30.59 | His boots at the sill, level with the snow |
| 19 | 30.59-32.00 | Payoff in x-ray: the buried door below, he steps out above |
| 20 | 32.00-34.45 | He walks away; the camera pulls back |
| 21 | 34.45-36.20 | East side: he walks on, leaving footprints |
| 22 | 36.20-41.00 | Final orbit of the cut block |

## Final hh_metrics (long cut)
| Metric | Result | Target |
|---|---|---|
| dmed | 11.3 | 7.5 or more |
| s10 | 0.55 | 0.39 or more |
| calm | 0.6 | 1.8 or less |
| camera | 9.46 | 1.8 or more |
| fb | 0.2 | 0.4 or less |
| lum | 171 | 138-178 |
| sat | 0.19 | 0.17-0.38 |
| **warm** | **10.3 (misses)** | 22-57 |
| len | 41.0 | 34-46 |

- **Lowest second:** 146 at 23 s (the brief's target is 140; the coordinator asked for 145). It was 137 before an encode-only fix: a gamma lift of 1.18 over 21.5-24.0 s, ramped in and out over 0.4 s (`--window` in `encode.py`). Both cuts were re-encoded; there was no re-render.
- **Dark frames:** 1 frame has more than 0.5 % of pixels below luma 12 (0.62 %). The pipeline flagged 0 black frames.

## Render time
- **Final:** 1,025 frames from 02:54 to 09:27 UTC, 6 h 33 min (about 23 s a frame, up to about 29 s in the interior shots). The encode, checks and push finished at 09:38.
- **Before the final:** a Blender preview at 216x384, 8 samples and 10 fps took about 14 min a pass. Look-test stills at 540x960 took 12-17 s each.

## Honest notes
- **Reviews:** gate 1 scored 4.5, 6 and 6 out of 10 and stopped at its 3-round limit. Gate 2 scored 6. The coordinator's five fixes were applied; the one not done is below.
- **warm misses on purpose.** A warm sun and grade gave the snow and walls a cream cast, which the owner's rules forbid, so the look is kept neutral.
- **Footprint trail (checked in the 1080 final):** it is clear behind him at 32.5 s and 34 s. In the east-side shot (34.45-36.20 s) he is framed close, so the trail behind him is out of frame until the final orbit shows it again.
- **Two cuts have no sound found near them.** The QA sound-match found no sound within 0.5 s of cut10 (12.30 s) or cut22 (28.70 s). Both cuts are under narration, and I haven't checked them by ear.
- **No folded blankets on a loft bed.** The coordinator asked for them, but this design has no loft bed (the loft holds drawers and cubbies).
- **The logs are static.** The log store is off camera in every reveal shot, so it doesn't pop in.
- **Shared code:** `pipeline/music.py` gained one new sound type, `sd_crunch`. Nothing else shared changed.

## Lessons for next time
- Check the narration length before you build: the first script ran 32.8 s, and lengthening the lines afterwards moved every beat.
- In Cycles, any two coplanar or overlapping boxes (door frames on walls, a plinth on the gable, cubby dividers) render as black seams. Offset them by 3-5 mm or butt them, never overlap them.
- A see-through x-ray (snow at about 13 % opacity) reads as fog or glass. An opaque block with one clear pocket and a coloured outline reads at once.
- A Blender low-res preview (216x384, 8 spp, 10 fps, about 14 min) gives hh_metrics close enough to the final to tune on: dmed was 11.1 in the preview and 11.3 in the final, lum 172 and 170.
- Start the `sd_` walk effects (footprints, crunch per step) from the walk keyframes, so sound and prints stay in step when the timing changes.
