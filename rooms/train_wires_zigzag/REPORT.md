# REPORT: Why Do Train Wires Zigzag? (V17, train_wires_zigzag)

## What was built
A narrated 3D explainer, 40.8 s at 1080x1920 and 25 fps, rendered in Blender Cycles from `rooms/train_wires_zigzag/project.py`.

**The scene.** A floating cut block of countryside (48 x 132 m) carries a two-track electric railway:
- pale-grey masts every 12 m with cantilevers, the messenger wire, droppers and the contact wire, which staggers
  +-0.55 m (about 2x real) at alternate masts;
- a tension mast at the north end with a pulley and a stack of seven concrete weights;
- a white three-car train with a dusty-blue stripe, windows printed with soft passenger silhouettes and a working
  single-arm pantograph with a carbon strip;
- green patchwork fields below, a ring of hills, a white village on a plateau, smooth low trees, a path and fence with
  a mother and son, and a worker at the weights.

**The story.** The hook rides beside the pantograph as it sweeps past the lens with a spark, then pulls up over the
glowing zigzag. It rewinds, the train stops and the pantograph rises, then the carbon strip is outlined. A cool-tinted
what-if shows the wire snapping straight, one gold spot rubbing, a notch cutting in four steps until the wire catches,
and the pantograph wrenched off as the windows blink out. The money shot cascades the masts in along the line while
a pale-blue zigzag draws itself against a dashed centre line. The contact point sweeps the strip and an even-wear band
grows. An overhead "stagger" shot follows, then the weights drop in summer heat and rise in winter cold. The payoff
is the family at the fence as the train glides by, ending on a drifting wide with the zigzag glowing.

**Voice and sound.** Kokoro am_michael, speed 1.1, gap 0.22, pro chain, 11 lines; the voice ends at 38.76 s. Two lines
were added to the plan's nine (see PLAN.md). The music is original from `music.py` (120 bpm, plucks on every bar, a
0.25 s mute before the payoff). Project-only sounds (zap, rail clack, rasp, twang, hiss, power-down) are made in
`project.tw_sounds` and mixed in by `project.tw_mix`. No shared pipeline file was changed.

**Outputs** (on `claude/video-trainwires`):
- `out/train_wires_zigzag_long.mp4` (voice + music + sfx, 36 MB);
- `out/train_wires_zigzag_long_voice_sfx.mp4` (voice + sfx, 36 MB);
- `out/train_wires_zigzag_still.jpg` (39.5 s).

## Shot list
See PLAN.md "Session build notes" for the full table. The key times, in seconds:

| Time | Shot |
|---|---|
| 0.00-0.45 | hook: riding beside the pantograph, a spark star, masts whipping by |
| 0.45-2.48 | fast pull up and back, the glowing zigzag from 1.2 s; rewind 2.16 |
| 2.54-6.52 | the train slides in and stops; the pantograph rises to the wire |
| 6.58-10.45 | the carbon strip: outline, the wire sliding across |
| 10.51-18.82 | what-if (cool tint): the snap with a zigzag ghost, gold spot, notch in 4 steps, crack, catch, power lost, rewind |
| 18.87-22.62 | money shot: one continuous west-oblique glide, 11 masts cascade, the zigzag draws itself |
| 22.78-27.25 | the contact point sweeps; the wear band grows; crane out to the running train |
| 27.31-29.36 | "the stagger": overhead, riding with the train, the zigzag glowing |
| 29.41-33.84 | weights: close crane, then summer sag and drop, winter rise |
| 34.15-40.80 | payoff behind the mother and son; high chase; final wide |

## Final hh_metrics (`out/train_wires_zigzag_long.mp4`)
| Metric | Value | Target | Result |
|---|---|---|---|
| dmed | 9.8 | 7.5 or more | ok |
| s10 | 0.47 | 0.39 or more | ok |
| calm | 0.8 | 1.8 or less | ok |
| camera | 8.68 | 1.8 or more | ok |
| fb | 0.2 | 0.4 or less | ok |
| lum | 169 | 138-178 | ok |
| sat | 0.24 | 0.17-0.38 | ok |
| warm | 5.4 | 22-57 | OFF (kept cool on purpose) |
| len | 40.8 | 34-46 | ok |

- Every second is at brightness 149 or more (the dimmest is 9 s, the grazing strip close-up).
- Black patches: 0 frames over 0.5% (the worst is 0.18%). The glitch scan flagged 0 frames, so none were re-rendered.
- Full details are in `final_metrics.txt`.

## Render time
- 1,020 frames at 720x1280, 16 spp, adaptive 0.04, bounces 4,2,2, no bevel, persistent data off: about 24 s a frame.
- About 6.7 h of rendering, spread over 9.6 h of wall time, because the container slept during a usage-limit stop at
  frame 315 and autopipe resumed from the frames on disk.
- The encode lifted 24 frames (gamma up to 1.006) and tinted 265 (the what-if, summer and winter).

## Honest notes
- **Gate scores.** Gate 1 (pacing, preview) scored 6, 7 and 7.5 over the 3 rounds. Gate 2 (look, Blender stills) scored
  5: "a tidy CG diorama". I fixed its cheap items (smooth trees, black verge seams, thinner satin wires, a glow shader
  on the zigzag, a graphite strip texture, a paler sky). I did not rebuild the people, the bogie detail or add depth
  of field, and no reviewer re-scored the final. The coordinator's four fixes (spark star, blur, the notch close-up
  with the window blink, a subtle summer tint) went in before the final.
- **Warmth is OFF on purpose.** The blue sky fills many frames; a stronger warm grade would tint the white train cream.
- **Simplified engineering.** The messenger wire follows the contact wire's stagger, and the steady arms are drawn
  across the track rather than along it, so "each pole pulls the wire" reads. The stagger is about 2x real.
- **Sync.** qa.py lists the cut whooshes and long creaks as up to 0.5 s off. They are long sounds placed on purpose;
  the landings (thud, clunk, tink, ding) sit within about 10 ms.
- **Near-still steps** at 16.2-16.4 s (the cut-through notch before the catch) and 33.2-34.0 s (the winter hold into the
  mute) stay under the 1.8 s calm limit.

## Lessons for next time
- The single biggest readability gain in a wire or line explainer was an emissive trace over the thin geometry plus a
  dashed reference line: thin real wires vanish at phone size.
- For a portrait close-up of something wide (a 1.6 m strip), shoot it diagonally from a 3/4 angle behind the part; a
  top-down with image-up along the part works but fills with passing structure.
- A flat ground grid that overlaps a separate verge strip by a few cells renders black seam lines in Cycles. Cut the
  grid one full cell clear of the strip (V17: |x| > 7.55 against a strip to 7.5).
- A 10 fps preview shows about 2.5x the motion blur of the 25 fps final at the same shutter. Don't over-fix blur the
  reviewer sees in a low-fps preview.
- A camera placed on a wire's line meets the droppers: keep the lens at least 1 m off any wire in y-aligned shots.
- Build the "what-if" tint in the encode from a project `tint(t)` function: exact frame keys, no render cost, and the
  preview shows it too.
- A 2 h background waiter dies at its limit. Loop waiters of about 100 min and re-arm them, or a usage-limit stop
  plus a sleeping container loses hours (V17 lost 4.7 h at frame 315).
