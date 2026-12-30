# Nail to rivet: report

**Video:** "How a Nail Becomes an Airplane Rivet" (plan V4): a narrated 3D explainer, 42.2 s, 1080x1920, 25 fps.
**Outputs on `claude/video-rivet`:** `out/nail_to_rivet_long.mp4` (voice, music and sound effects),
`out/nail_to_rivet_long_voice_sfx.mp4` (voice and sound effects, no music), `out/nail_to_rivet_still.jpg` (41.4 s),
`rooms/nail_to_rivet/final_metrics.txt`.

## What was built
- **The airliner and hangar.** A white airliner with a dusty-blue fin and cheat line, rounded windows, engines and
  gear stands on a pale concrete apron in front of an open hangar. Blue sky (Poly Haven HDRI) shows through the doors.
- **The factory corner.** An aluminium wire coil on a reel feeds through rollers into a dusty-blue cold-header machine
  with rounded edges. Its cutter, punch and die are satin steel. Beside it are a tray of gold, blue and violet
  anodised rivets and a shelf of coloured bins.
- **The wing workstation.** Two skin sheets over yellow-green zinc-chromate primer ribs and spar, on a jig and
  platform. It has a drill, a rivet gun with a cupped set and a bucking bar, worked by two technicians (shared
  `figure.py`).
- **X-ray cutaways.** The front halves of the sheets, the rivet, the set and the punch fade away. The cut faces show
  as brushed metal: light grey on the rivet, darker grey on the skin and primer green on the inner sheet.
- **The squash.** The rivet tail shortens and swells through 41 stage meshes and the slug's head forms through 9.
  Only one stage is visible per frame, so the preview renderer and Blender show the same thing.
- **Narration.** 10 lines in Kokoro am_michael at speed 1.05. The music and sound effects are made in code; music is
  lowered under explanations and muted for the five hammer hits.
- **No on-screen text** of any kind. The only graphics are arrows, pressure cones and a glowing seam.

## Shot list (seconds)
| # | Time | Shot |
|---|---|---|
| 0 | 0.00-1.75 | Hook: extreme close-up as a shiny rivet spins down and slams into its hole at 0.28 s |
| 1 | 1.75-4.30 | Crane out to the airliner on the apron |
| 2 | 4.30-7.10 | Coil and reel in the factory corner |
| 3 | 7.10-8.40 | Feed: the wire runs through the rollers (x-ray of the machine) |
| 3b | 8.40-9.30 | Snip: the cutter shears a slug |
| 4 | 9.30-12.00 | Die: the punch forms the head (10.40-10.64) and the rivet is ejected |
| 5 | 12.00-13.45 | Ghost nail beside the rivet: nail point against rivet tail |
| 6 | 13.45-15.00 | Rivets pour into the tray of anodised colours |
| 7 | 15.00-16.00 | Wing workstation, low camera |
| 8 | 16.00-18.40 | Drill: two holes, x-ray of the sheets |
| 9 | 18.40-20.20 | The rivet slides into the hole |
| 10 | 20.20-21.40 | Gun, mid shot |
| 10b | 21.40-22.55 | Gun tip close-up |
| 11 | 22.55-24.10 | Bucking bar pressing, side-on between the ribs (people hidden) |
| 12 | 24.10-25.85 | Forces: arrows and pressure cones |
| 13 | 25.85-28.85 | Money shot: five hits squash the tail (26.30-27.74), then the gun snaps off at 28.15 |
| 14 | 28.85-31.10 | Ghost comparison: the rivet resists being pulled up or down |
| 15 | 31.10-33.70 | The clamp: cones push the sheets together |
| 16 | 33.70-36.00 | One piece: the seam merges and the light sweeps |
| 17 | 36.00-38.20 | Rows of rivets glint along the fuselage |
| 18 | 38.20-40.20 | Crane out to the whole airliner |
| 19 | 40.20-42.20 | Drift on the wide shot, ready to loop |

## Final hh_metrics (`out/nail_to_rivet_long.mp4`)
`dmed 6.3 OFF · s10 0.37 OFF · calm 1.8 ok · camera 3.75 ok · fb 0.2 ok · lum 168 ok · sat 0.11 OFF · warm -7.4 OFF · len 42.2 ok`

- No black patches: no frame has more than 1.1% of pixels under 12. That is under the 2% re-render limit, and the
  frame scan found no bad frames.
- The qa sound timings land within ±10 ms of their events, with four exceptions. The gun_off and gr_rew sounds land
  about 0.2-0.3 s before their events. The ln6, rz3 and rz6 ticks land 0.14 s late. The sweep sound lands 0.98 s late,
  at 36.03 instead of 35.05; it is hard to hear under the voice.

## Render time
Blender 5.3 Cycles at 720x1280, 16 samples, adaptive 0.04, bounces 4,2,2, no bevel modifier. 1055 frames took
33,060 s (9 h 11 min), about 31 s a frame: 18-20 s on the exteriors and 30-45 s in the factory and the x-ray shots.
The encode, mix and push took a further 12 min.

## Honest notes
- **Review gates.** Gate 1 (preview) and Gate 2 (Blender look test) each scored 5/10. I fixed their notes but did
  not have them re-scored. The coordinator then asked for 5 more fixes, and all were made before the final:
  1. colour through primer, anodised rivets, bins and sky;
  2. a prettier header machine with feed and snip close-ups;
  3. metal cut faces;
  4. no giant bucker arm;
  5. a spinning-rivet hook by 0.3 s.
- **Saturation is 0.11** against the target of 0.17 and the coordinator's aim of 0.15. Colour shows only in the
  tray, bins, primer and sky; the airliner, hangar and machine are deliberately white and pale grey. Warm is -7.4
  because the palette is cool aluminium and blue. Neither has a cream or orange cast, but both are outside target.
- **Motion is under target** (dmed 6.3, s10 0.37). The explanation beats hold still while the narration talks:
  9.4-10.2 s, 16.4-18.2 s (drilling), 24.2-25.6 s (forces), 29.8-30.8 s and 31.8-33.6 s (clamp). Calm is 1.8 s, right
  at the limit.
- **Some shots are dimmer.** The factory shots (7-14 s, luma 121-155) and the tray at 14 s (121) are dimmer than the
  rest but not dark.
- **The crane-out at 4 s** keeps the airliner fairly small, with the hangar behind it.
- **A shared file changed:** `.gitignore` gained `rooms/*/voice/` so per-line voice clips stay out of git.
- **The animatic** was re-encoded to 3.46 MB. An earlier 7.6 MB version is still in git history.

## Lessons for next time
- The code-preview renderer builds its scene one triangle at a time on one thread each frame (about 1 M triangles a
  second): keep the preview scene near 1 M triangles by using low-detail copies of the distant rivets.
- On a white-on-white scene the code preview misreads fb and motion: calibrate the hook and the slow shots on a few
  Blender frames before trusting the preview metrics.
- For a deformation such as squashing a rivet, show one pre-built stage mesh per frame: it behaves the same in the
  preview and in Blender, with no shape keys.
- Raised arms of `figure.py` people poke through thin panels and read as floating parts: check the hands in a probe
  from every camera that sees them, or hide the people in macro shots.
- A side-on macro through a rib bay needs the camera between the ribs, at a probe-checked x, or a rib fills the frame.
- An explainer with long narrated holds lands dmed at about 6 and s10 at about 0.37: add a slow push or orbit to every
  hold over 0.8 s.
- Frames with x-ray fades and many small metal parts cost 30-45 s each at 16 samples, against about 19 s for
  exteriors: plan the render time from the close-up share.
