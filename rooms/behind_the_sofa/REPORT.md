# Ten Minutes Behind the Sofa (short): report

## What was built
- **Room:** a 5 x 5.2 m living room with a white shell, light wood and a sage sofa (the one muted accent). Along the back wall is a 10-column storage wall with filled bins.
- **The idea:** the sofa's backrest folds down, which opens a glowing reading nook behind the sofa (about 4000 K LED strips under the shelves and along the daybed). Behind the sofa there is also a daybed and shelves.
- **Story:** the sofa drops in at frame 1. A parent walks in with a toast and climbs over the folded backrest into the nook. Two kids follow:
  - one peeks and opens the lift-top coffee table;
  - one sits, tosses plush toys on the beat, and lifts the storage seat.
- **Ending:** everything goes back, and the camera drifts into the exact frame-1 pose.
- **Outputs:**
  - `out/behind_the_sofa_short.mp4`: 19.0 s, 720x1280, 25 fps, 20.3 MB;
  - `out/behind_the_sofa_short_sfx_only.mp4`;
  - `out/behind_the_sofa_still.jpg`;
  - `rooms/behind_the_sofa/final_metrics.txt`.
- **Rules:** no on-screen text; music and sounds are original, from `pipeline/music.py`.

## Shot list (camera holds, s)
| Time | Shot |
|---|---|
| 0.00-2.10 | S1 front wide: the sofa drops in at frame 1 (first move 0.2 s) |
| 2.35-4.25 | S2 glide right along the sofa as the pieces land |
| 4.55-6.20 | S3 the storage wall fills |
| 6.50-8.40 | S4 side angle on the coffee table and rug |
| 8.65-10.60 | S5 the parent with toast, the plane toss, the walk to the sofa |
| 10.85-12.55 | S6 high push: the backrest folds (11.25-12.50) and the nook lights up (11.85-12.15). This is the wow, at about 62% of the runtime |
| 12.75-14.30 | S6b close side shot of the climb, about 1.3 m high (the parent fills more than 1/3 of the frame) |
| 14.60-16.10 | S7 the cut-away held about 1.5 s with a slow push-in, backrest at a third of the width; plush tosses every 0.5 s |
| 16.40-17.40 | S8 the lids open (coffee table and seat) |
| 17.65-19.00 | S9 reset (pillows, spilled toys, bin), then a drift into the frame-1 pose |

## Final hh_metrics (encoded file)
All targets met:

| Metric | Result | Target |
|---|---|---|
| dmed | 10.6 | ≥7.5 |
| s10 | 0.55 | ≥0.39 |
| calm | 1.4 | ≤1.8 |
| camera | 6.54 | ≥1.8 |
| fb | 0.2 | ≤0.4 |
| lum | 167 | 138-178 |
| sat | 0.19 | 0.17-0.38 |
| warm | 22.6 | 22-57 |

The `len` check is marked OFF only because its target is for the long cut; this is the short cut.

## Per-second brightness
169 157 158 165 164 159 159 161 158 159 156 **142** 183 181 185 190 173 167 167. The minimum is 142, at second 11 (the moment the room dims as the nook light comes on); every second is ≥140.

## Render
- **Blender:** Cycles 720x1280, 16 samples, adaptive 0.04, run as a detached `autopipe.sh`.
- **First run:** started 07:19 UTC and died at frame 223/475 when the usage limit stopped the session.
- **Second run:** restarted 13:31 UTC; all frames were done by 15:30 UTC. About 33 s per frame, and about 4.3 h of render time in total.
- **After the render:** the dark-frame scan, music, encode, metrics and push ran from 15:30 to 15:41 UTC.

## Honest notes
- **Dark frames:** frames 143/145/146 stayed "dark" after 2 re-renders, and the encoded-file check flags small black patches on frames 139-155 (5.6-6.2 s). I viewed 5.8 s: it is the deep shadow in the gap at the base of the cube storage unit (bottom-right corner), not a render fault. The brightness that second is 158.
- **qa.py timing:** most sounds land within 10 ms of their events. A few are further off:
  - 'sit' is 276 ms early;
  - 'ct_open' is 143 ms late;
  - the unspill run is off by -187 to +182 ms, because the sounds snap to the frames where the toys actually land.
- **Gate scores:** the critic gate ended at 6 and review gate 1 at 6 (all rounds used, so both stayed below the target of 8). The coordinator's five fixes were then applied, and the final metrics pass all targets.
- **Plan check:** `plan_check.txt` predates the last camera-station changes (S6/S6b/S7). The figure, door and lid clearances did not change, but the camera-distance table for those shots was not re-run.
- **PLAN.md:** it does not yet describe the coordinator fixes (glow strips, closer climb, off-centre cut-away, toss beats, colour, exposure -0.95). The code is the record.
- **Wrong start time:** I told the coordinator the final render started at 07:58. The actual start was 07:19.
- **Sat and warm:** both sit at the low ends of their ranges (0.19 and 22.6). The look is clean and bright with no cream cast, but there is little headroom.

## Lessons for next time
- A slower frame-1 drop pushed the first move (fb) to 1.6 s. Keep the hook drop to 0.3 s or less from frame 1, and check frames 1-40 in Blender.
- The code renderer's saturation and brightness don't match Blender's (washed out, and motion about 1.6x lower). Choose the grade from Blender stills: here exposure -0.95 with grade 1.8,0.035.
- A background waiter dies at its 2 h limit, and a usage stop kills the worker. Give autopipe resume-from-disk and re-arm the waiter at every wake.
- Splicing PLAN.md sections with edits once deleted the shot list. Edit one section at a time and diff before committing.
- The black-patch check flags deep shadows in open storage gaps. View the flagged frame before re-rendering.
