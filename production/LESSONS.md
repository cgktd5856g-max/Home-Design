# Lessons learned

Read this before starting work. It holds the concrete things we learned the hard way, so the next video goes faster and
looks better.

**How to add a lesson**
- Add one concrete line, with a number, a file or the fix, not a general tip.
- Put it under the right heading, with its date.
- Render sessions write theirs in their `REPORT.md` under "Lessons for next time". The coordinator copies them here
  when it merges the branch.

---

## Usage limits and coordination

- **One usage limit for everything.** The account's 5-hour limit is shared by every session and every agent. Two
  build sessions plus 8 workflow agents used it up in about 80 minutes (23 Nov, 05:50 UTC). Keep at most about 3
  sessions in the build-and-review stage at once. Blender rendering itself uses almost none of it.
- **Nothing restarts by itself after a limit stop.** Sessions and scheduled check-ins stay stalled until someone
  sends them a message (23 Nov: stalled from 05:50 to 13:31 although the limit reset at 08:40). After a reset, message
  every session.
- **There is also a 7-day limit.** `get_session` shows `rate_limit_info`. Status `allowed_warning` means it is
  close; check it before starting a new wave.
- **The weekly limit can stop everything overnight** (23-24 Nov). Ten sessions working in parallel went silent from
  about 23:50 to 15:15 UTC the next day, 15 hours with no pushes, then all resumed at once. Ten parallel sessions burn
  the weekly limit fast. Run at most 5 at once, and plan post dates with a day of slack.
- **The weekly limit stopped all three December renders for 32 hours** (6 Dec about 19:00 to 9 Dec 03:30 UTC; the limit itself reset 7 Dec 22:00). Check-ins scheduled during the stop fired into a blocked session and were lost, so nothing restarted after the reset. Before a long render wave, check `rate_limit_info` and schedule one spare check-in 24 h and one 48 h ahead, so one lands after any reset. The render frames survived in the containers (916 of 1,125 and all 1,125), so a resume costs only the missing frames.
- **Each waiter wake-up costs about $4 at list price in a long session** (the 1-hour cache has expired, so about 500,000 tokens are cached again). Three sessions on a 10-hour render spend about $60 just waking up. Put the encode and push inside `autopipe.sh` so delivery never waits on Claude, and keep the build chat short before the final render.
- **Three fresh sessions starting at once tripped the 5-hour limit in 40 minutes** (13 Dec, 16:31 to 17:10; each read the big files and ran 2 subagents in parallel). Nothing restarted until the coordinator nudged them 12 hours later. Start sessions about an hour apart, one subagent at a time each, and put the most urgent video first.
- **Workflows run only 2 agents at a time on this 4-core machine** (the cap is CPUs minus 2, per workflow). For a big
  fan-out, run several workflows side by side: 4 batches of 3 ideas ran 8 agents at once.
- **A stopped workflow resumes from cache.** `resumeFromRunId` with the same script and args reuses every finished
  agent call, even after a usage-limit failure.
- **Shared pipeline files get conflicts.** Sessions add sound kinds to `pipeline/music.py` (bonk, clack, clunk, pip
  and more) on their own branches. When merging, keep both sides' additions and test every event kind (23 Nov: 3
  merges, 20 kinds, all fine).
- **Name clashes keep happening in shared files** (25-26 Nov: `boing` twice, `pluck` with two meanings). When merging,
  keep the existing name's meaning and give the newcomer a new name (`pluck_step`); test every sound kind after.
- **Shared settings must keep one meaning** (24 Nov). Two sessions gave the grade's third value opposite meanings, and
  two defined different `clack` sounds. The shared code keeps: grade gamma above 1 brightens the mid-tones (below 1
  darkens); `clack` is the single wooden tile clack, `ratchet` the three-knock lock-out, `clink` plates and cups. Before
  adding a parameter or sound to a shared file, check that the name isn't already taken.
- **Skipping the preview pass costs quality on long cuts** (26 Nov). Under the no-polish rule, two long cuts rendered
  without a tuned preview (Three of Us, Not One Handle) and each missed 3 pacing targets, with 2.6-6 s of near-still
  camera on plain white panels or closed doors. Keep the cheap low-res preview plus hh_metrics step even in lean mode:
  it costs minutes, and a weak 44 s render costs 9 hours.
- **Keep Claude out of the render loop** (25 Nov). Once a render starts, Claude should cost almost nothing. Put the
  whole tail in one detached shell script, `.render/<slug>/autopipe.sh`: restart Blender if it dies, scan and
  re-render bad frames, encode both versions, run hh_metrics, git push. Claude starts it, arms one background waiter
  (2 h maximum, re-armed with no other work) and ends its turn. Each wake-up re-reads the whole chat history, so long
  sessions get expensive: keep wake-ups to 1-2 tool calls, and don't polish after the final render has started.
- **Talking to sessions.** `send_message` to a child session works, and children reply with `send_message` to
  `@parent`. Send short pointers to files in the repo instead of long pasted text.
- **Decide the concept before a session starts.** Switching mid-build made the two-kids session rebuild its whole
  room.

## Rendering

- **Blender speed:** at 720x1280, 16 samples, adaptive 0.04, bounces 4,2,2 and `--nobevel` (4 cores):
  - 18-33 s a frame when Blender has the machine to itself;
  - 45-60 s a frame when a preview shares the CPU.
  - A 15 s cut (375 frames) takes about 2-3.5 hours. With the gliding camera every frame is new, so no frames are
    copied.
- **Never end your turn while a render runs.** An idle session's container goes to sleep and kills detached
  processes. Three sessions lost renders this way on 23 Nov.
  - Keep a background waiter: Bash with `run_in_background`, an until-loop that exits when the render finishes or its
    process disappears.
  - Each time it fires, check the frame count, restart the render if it died (finished frames are skipped) and re-arm
    the waiter.
- **Don't run a preview next to a final render.** It makes the render 2-3 times slower.
- **Check every final frame before encoding.** In one long run, 62 frames came out with a black floor (advent, 23 Nov),
  and a fresh process did not reproduce it.
  - Compute each frame's mean brightness, flag the outliers, and re-render those frames in fresh processes.
- **Root cause of the black-floor frames: Cycles "persistent data" in long sequential runs** (advent, 24 Nov). A long
  run produced 135 bad frames in 218; fresh renders are clean. Set `BLENDER['persistent'] = False` in the project for
  any long render (`pipeline/blender_render.py` reads it; the default stays on), and still scan every frame.
- **Detect black-frame glitches automatically** (advent, 23 Nov). After every render, flag frames where pixels under 12
  cover more than 2% of the frame. Re-render those with a slightly different sample count, which changes the sampling
  pattern; a plain re-render can repeat the glitch.
- **Coplanar faces render as black squares in Cycles** (a drawer front flush with a block, overlapping window-frame
  boxes) but look fine in the code renderer. Leave a gap or recess of a few millimetres.
- **Code-renderer previews cost about 3 times more with the gliding camera,** because every frame moves. Preview at
  216x384.
- **Per-frame lens.** `pipeline/blender_render.py` keyframes the lens when the field of view changes per frame. Two
  sessions added this on 23 Nov, so check for a conflict when merging their branches.

## Making it look right (the hits' range)

- **The hook.** The first big landing must be in frame by 0.3 s. Most first previews missed this: the advent video's
  first movement was at 1.6 s. Slam something big down close to the camera, like a bed dropped from 3 m or a loft deck.
- **Measure the hook on a graded preview** (advent, 23 Nov). The raw code-renderer preview is washed out and hides
  motion, and floor planks on a pale subfloor barely register. Grade the preview to the final look before reading
  `fb`.
- **Overhead and cut-away shots.** The room must fill the frame. Surround it with a pale ground (about 236 grey),
  never a dark or noisy void.
- **One muted accent.** Reviewers read strong yellow, mustard and ochre duvets as "mustard" or "cream". A white duvet
  with one grey-blue or sage accent works. The colour should come from filled storage: clothes, books, toys.
- **Ceilings.** Nothing can drop onto a tall unit under a 2.7 m ceiling. Slide it in whole from the aisle.
- **Pieces land whole.** Nothing grows or morphs, because that reads as AI.
- **Check the plan's numbers before modelling** (bed on the ceiling, 23 Nov). A pedestal drawer would have opened into
  the wardrobe, which cost a layout change after two review rounds. Probe every camera station at its start AND end
  pose: a pose inside a carcass, or 0.4 m from a post, looks fine in the plan's numbers.
- **Tilted openings.** A camera tilted down for frame 1 loses a rising object off the top of the frame. Set the
  opening pitch from that object's height.
- **Seated figures.** `figure.sit_pose` puts the pelvis at `at`; for a bed edge, place `at` 0.1 m inside the mattress.
- **A low "first movement" score isn't always a dead opening** (Dinner long cut, 26 Nov). hh_metrics reported 3.0 s,
  but plates were falling and the floor sliding in from frame 1; the landings were just gentle (change 6-9 per 0.2 s,
  under its threshold of 10). Look at the first 3 s before re-rendering: make the first landing bigger and closer if it
  really is soft.
- **Make the hook register.** `hh_metrics` counts the first movement only when the mean change on its 45x80 grid tops
  10, so planks close in brightness to the subfloor never count. Make the subfloor clearly darker and land the planks
  big and early.
- **The grade depends on the room.** The default `--grade 1.35,0.03` left a neutral-white room at brightness 138, the
  edge of the band; a gamma of 1.18 fixed it. Measure after grading.
- **Overlapping boxes render black dots or seams in Cycles** (three of us, 23 Nov): frame members and rails laid over
  posts. Build members that butt, never overlap.
- **Put a white studio box around the set from the start.** Hidden walls leave a black void in swings and odd angles.
- **Choose each station by which way the moving fronts face.** Drawers facing south need a camera from the south;
  decide this before modelling.
- **Hanging garments seen end-on read as one slab.** To read as "sparse", hang a few short garments parallel to the
  front.
- **A small, very bright light hidden from most points speckles the code renderer** (a north-window sun under a deck).
  Mark it always-sampled.
- **Moving furniture.**
  - Draw the swing arc in a top view at the swing time before modelling.
  - Keep stand-in figures out of moving arcs.
  - Mirrored meshes (negative scale) flip their triangles: re-wind them.
- **Dead time.** A close station where closed doors fill the frame for 0.5 s reads as dead time. Pull back or cut away.
- **Check brightness over time, not just the average** (tape line, 23 Nov). The mean was 151 (in range), but the dusk
  ending sat at 99-124 against 193 at frame 1, so the lights-on read grey and the loop jumped in brightness. Keep
  every second at 140 or above: daylight at 85% or more, with lamps adding warmth on top.
- **The wow needs time and the right angle.** A 0.6 s swing seen side-on reads as "turning in place". Give the big move
  1.2-1.5 s with an ease, from the angle that shows the whole arc (for a pivot, near-overhead).
- **The grade.** `--grade 1.35,0.03` usually brings brightness and saturation into range. Always measure after it.
- The older lessons in `HANDOFF.md` section 8 still apply: lift-up beds seen from the side, black renders from
  winding, window views in `separate`.

- **Grade from Blender stills, not the preview** (sofa, 14 Dec): the code renderer's preview is washed out and shows about 1.6x less motion than Blender. The sofa needed exposure -0.95 with grade 1.8,0.035, chosen from Blender stills.
- **Keep the hook drop to 0.3 s or less from frame 1** (sofa, 14 Dec): a slower drop pushed the first move to 1.6 s. Check frames 1-40 in Blender.

- **Map preview colour to Blender with a per-channel quadratic fit** to 4-5 Blender test stills (tree stair, 14 Dec, `calib.npy`) before grading; the graded preview then stands in reliably.
- **Blender motion runs 1.3-1.4x the preview's** (tree stair: s10 0.35 in the preview, 0.77 final). Don't over-fix a borderline preview s10.
- **Too bright (lum over 178) is fixed without a re-render**: `curves=all='0/0 0.08/0.08 0.5/0.465 0.85/0.82 1/0.975',eq=saturation=1.07`, crf 17, audio copied. The curve keeps shadows put, so the black-patch check doesn't trip (plain `eq=gamma=0.93` did). Tree stair: 184 → 174, saturation 0.17 → 0.20.
- **Spiral stairs read best from the south-west at about 2.2 m**; from the east or south the treads fan at the lens. Find framings with a pinhole projection search over camera positions (child, tree and loft in frame) before probe stills.

- **An all-white bathroom needs a light-oak floor and striped accent mats** to reach saturation 0.17 or more (bathroom, 14 Dec): white tile alone sat at about 0.05. In that white room the code preview read about 30 brighter than Blender, so judge brightness from a Blender look test.
- **Where a turning piece blocks the camera path, cut hard instead of swinging** (bathroom, 14 Dec): every camera swing through the tower clipped it.
- **Keep sound landings at least 0.3 s from a hard cut** (bathroom, 14 Dec): a landing inside a shot of 1 s or less gets swallowed by the cut.
- **Knit texture 5 needs `p=(axis, period)`** (bathroom, 14 Dec): a single value divides by zero and fills the frame with yellow-green garbage.

- **A panel that drops through the ceiling exposes the unlit void above it** (loft replica, 18 Dec): drop it from in front of the wall, or keep a back plate behind it, and probe the landing frames in Blender, not only in the preview.
- **Replicas of the reference's hits** (18 Dec): a beat-by-beat plan from `research/report.md` section 5, with the reference's palette and order, gave the loft our best long-cut metrics (motion 10.2, clear 0.51). White tall units in the kitchen replica kept motion low (6.1 in preview): open doors within 0.3 s and fill fast.

- **White tall units keep motion low** (kitchen replica, 18 Dec): use tighter lenses on storage zones, two angles per zone (the second higher and tighter, looking down) and 0.18 s swings between them. Clear changes rose 0.17 → 0.28 in preview, and 7.3 motion / 0.35 clear in Blender.
- **An exterior skin box renders window openings black** (kitchen replica): split it around each window. **The Voronoi wall-break needs scipy in `/root/bpyenv`**: install it there before the Blender test.

- **Hide the ceiling at least 0.2 s before a rising camera reaches ceiling height** (bedroom replica, 18 Dec); otherwise motion blur shows its dark top as a flash. A wall clip at the frame edge still slipped through at 33.04 s: the coordinator replaced that one frame with `freezeframes=first=826:last=826:replace=827` (filter_complex with split) at crf 17, audio copied.
- **A pale piece landing on a pale floor doesn't count as the first movement** (bedroom replica): make the hook object contrast with the floor, or tilt the camera with it. Check a fill light's direction with one probe still before trusting it.
- **Bedding in a white room needs pattern** (bedroom replica): a blue-and-white striped duvet and coloured stand-ins lifted the bedroom from preview gates of 6 and 5.5 to final motion 11.7, clear 0.60 and saturation 0.21.

## Process and reviews

- **`hh_metrics.py` targets are a direction, not a gate.** Only 9 of 29 hits pass every one. Aim to miss at most one.
- **Tune on the preview.** Measure the low-res preview with `hh_metrics.py` before any Blender time, where changes are
  cheap. After the final grade, brightness usually drops about 10.
- **Independent reviewers score previews harshly.** Typical scores are 5.5-6.5 (8.5 once). Cap it at 3 rounds and move
  on; the measured numbers matter more.
- **How ideas are made.** The pipeline of 8 lenses, a merge, 5 judges, then develop, attack and revise produced strong,
  varied plans, and the attacks caught real geometry errors (the wardrobe arc, drops through the ceiling).
  - `research/top10_ideas.md` holds the final plans; `production/plans/*.md` are drafts.

- **Calibrate the preview against Blender on two windows before trusting low motion numbers.** The code renderer flattens contrast in white rooms: the teen attic's preview read motion 5.7-5.9, but the same seconds in Blender at 270x480 measured 1.2x (white wardrobe shot) and 2.1x (figures moving). bed_on_the_ceiling went the other way (preview 12.1, final long 9.9), so measure each room's ratio; don't assume it.
- **A white room needs a big colour surface on the floor.** A muted striped rug that drops at about 1.5 s raised saturation and gave every wide shot colour and visible change; without it, half the contact sheet was white planes.
- **Plans: have an independent critic score every plan before building.** The three December plans scored 5-6/10 on first draft (pantry revealed before the wow, a 5 px clue, a bribe hidden behind a back), and each fix cost minutes on paper instead of hours after a render.
- **A flat or beige frame on a hard cut in the code preview is not a bug.** The preview renderer averages sub-frames across the cut; check one Blender still at that frame before changing anything (the fridge video's 23.0 s frame was clean in Blender).

- **A white shell takes the grade's warmth first.** With a white or pale-grey shell use a warm value of about 0.02 and let oak and storage carry the warmth; 0.04 tinted the attic's walls beige (warmth 46.8). If a final is already encoded, `colorchannelmixer=rr=0.965:bb=1.045` in ffmpeg cools the walls without a re-render (attic: warmth 46.8 to 33.5, brightness 179 to 176, saturation 0.26 to 0.21).
- **Run long previews detached** (`setsid nohup`): `run.py preview` on a 46 s gliding cut takes about 1 s a record (3,450 records), and a background tool call dies at 30 minutes.
- **A camera outside the studio box renders a blank grey frame.** Clamp section (cut-away) cameras inside it (attic: y > -4.4).
- **Re-check first movement after any frame-1 camera change.** Restoring a frame-1 pose silently moved the attic's first clear movement from 0.2 s to 3.0 s; a darker subfloor (112) brought it back.
- **Check rail height against a sloped ceiling before modelling a wardrobe under it** (attic: z = 7.40 - x).

- **Probe every doorway from both sides in Blender before the final render.** A door lining overlapping the wall box, a wall behind built-ins overlapping the south wall, and a translucent sidelight all rendered black from the hall in Homework Mode; the final scan caught them only after 10 hours of rendering.
- **Pans move the motion number; orbits barely do.** A 23°/s pan measured 13, a 10°/s orbit around the subject 6.5 (Homework Mode).
- **Brushed metal (`metal=1`) on a floor ring reads as a dark seam in Cycles.** Use matte pale grey.
- **A `until grep -q DONE log` waiter passes at once if the previous run's log still says DONE.** Delete the log first.
- **The coordinator's black-patch check:** in any frame, the share of pixels with luma under 12 must stay under 0.5%. Run it on the encoded file before delivery; it caught 6 frames the session's scan missed (a doorway glimpse at the frame edge).

- **Overlapping or coplanar boxes give black edge lines in Cycles** (all three December videos hit it). Trim wall corners, uprights and stiles so no two boxes share a volume.
- **A light behind a jamb is hidden from a head-on camera.** Put a seam light inside the crack itself.
- **Keep every camera out of the figures' walk paths.** A figure within 0.6 m of the lens fills the frame black.
- **A dark appliance face (oven glass, a black hob) can pull a whole shot under brightness 140.** Check per-second brightness on stations with one before the final. After the fact, a per-frame gamma lift limited to the dim seconds (smoothed, aimed at a frame mean of about 147) fixes it without a re-render; keep it off the seconds before a lights-on or reveal beat.
- **Make every final render resumable from existing frames.** The fridge final survived three container restarts and usage stops because it resumed from the frames on disk.

- **Edit PLAN.md one section at a time** (sofa, 14 Dec): splicing several sections in one edit once deleted the shot list. Diff before committing.
- **Measure per-second brightness as grey luma** (the same as hh_metrics), not the RGB mean, which reads about 6 lower in green or blue shots. A deep shadow in open storage can trip the black-patch check: look at the flagged frame before re-rendering.
- Realism kit (Poly Haven textures, people with hair and clothes, printed props) costs about 46-50 s a frame at 720x1280 on a slow host: budget 12-17 h per 36-46 s video and stagger the starts.
- A coordinator check against the reference thumbnail (fetch i.ytimg.com/vi/<id>/hqdefault.jpg) caught the most "silly" moments: straight T-pose arms, a mid-air horizontal jump, helmet-like hair from behind, empty storage bays. Ask for natural poses and packed storage before the final render.
- At crf 17, a 46 s 1080x1920 kit render came out at 63 MB. Re-encode the video once at crf 19 (about 41 MB) and copy each audio track in.
- Kit renders slow down as the scene fills: N3 went from 43 s to 57 s a frame late in the render (15.9 h for 1,000 frames, not 12). Budget 16 h for a 40 s kit video.
- The kit's mitten hands have no wrist, so "palms flat on a wall" or any hand-contact hook can't read. Build hooks around the body or objects landing, not hands.
- Faceless kit heads in frontal close-ups read as mannequins. Keep people at mid-distance in 3/4 or rear views. Covering the face, crossing arms over the head and T-pose arms all read "silly".
- fb (first movement) fails if the opening move is a small push. Land something big, close to the lens, in the first 0.3 s.
- Containers restarted 1-2 times during every final render on 27 Dec. The renders survived because autopipe resumes from the frames on disk and a coordinator nudge re-armed the waiters. Always make the final render resumable.
- geo_bevel can turn the inside of a joined mesh of butting boxes pure black (N5 wardrobe cubbies). Run the black-patch scan on the Blender look-test stills too, and look at every cabinet from a low angle.

- An overhead shot down into a blind corner loses about 15 luma. Give it its own fill light or more exposure from the start (N8 carousel, 136).
- Seated "enjoy the room" beats default to a frontal, faceless mid-shot. Plan that camera at 3/4 from the start.

- Coordinators: before naming a new video branch in a brief, run `git ls-remote origin <branch>`. claude/video-attic already held an older video, so N7 had to move to claude/video-atticnook.
- At 25 fps, s10 reads about 0.04 lower than in a 5 fps Blender preview, so aim for 0.43 or more in the preview.

- Outdoor scenes: the project defines `world_hook(bpy, scene, world)` (an opt-in in blender_render.py) to load an HDRI sky and keyframe exposure per frame, which keeps the exterior and interior both bright (N9).
- Glass built from overlapping box panes renders black. Use single-surface panes and set transparent_bounces to 8 or more. Volume dust is about 7x slower, so use soft alpha cards instead.
- A slow pan in every station (PAN·sign·(s-0.5)) lifted dmed from 6.3 to 8.5 on its own (N9).

- Explainers without words work. Use x-ray ground, a translucent wrong-way ghost that fails (a soft coral flash, a crack) and rewinds, then the right way piece by piece; an overhead view reads better than a section for "piles between the roots" (E1).
- Thin curved glass: use a Fresnel mix of Transparent and Glossy (roughness 0.03). A single refracting surface fogs whatever is behind it.
- Put a ramped-gamma brightness lift for dim seconds into the encode script from the start, so a dim second never needs a re-render. Use crf 23 for grainy 720p upscales (34 MB for 40 s).

- Exteriors with distant hills: blender_render.py clips the camera at 80 m, so raise `clip_end` in world_hook. Poly Haven fir_tree_01 and pine_tree_01 (0.5-0.9 GB) run out of memory on a 15 GB host, so use scaled-up saplings.
- A slope reads steep only when the camera looks along the contour, so the slope is a diagonal in frame. Check that the exterior of a home matches its dream interior: a full glass front, not a shed (E2 coordinator fix).
- Two sessions adding sfx to pipeline/music.py conflict only in the docstring. Merge both lists.

- Voiced explainers: narrated holds drag dmed to about 6. Give every hold over 0.8 s a slow push or orbit, and cut on the line breaks. (V4)
- A white factory and hangar reads colourless (sat 0.11), even with primer and anodised rivets: put one big coloured surface in every wide shot (primer-green ribs filling the frame, a coloured floor zone). (V4)
- For a squash or deformation, swap one pre-built stage mesh per frame instead of using shape keys: it matches between the preview and Blender. (V4)
- Hide the `figure.py` people in macro shots: their raised arms poke through thin panels. (V4)
- Frames with x-ray fades and many small metal parts cost 30-45 s each, against about 19 s for exteriors: plan the render time from the share of close-ups. (V4)

- For a transparent-water explainer, use a Blender preview at 216x384 and 10 fps (about 28 min for 41 s) instead of the code preview: hh_metrics reads it directly. (V3)
- To warm a cold outdoor scene without a cream sky, tint the HDRI warm for diffuse rays only (Light Path, Is Diffuse Ray). A grade warm of 0.12 turns the sky yellow. (V3)
- In an x-ray cut, fade the cut in while the camera is above the water, then hard-cut to the low station. A camera below the waterline during the fade renders a dark frame. (V3)
- Under transparent water, a surface coplanar with another renders as a dark disc, and an open-ended lathe segment shows a black square at the x-ray cut. Offset surfaces by 6 cm and cap the ends. (V3)

- A Blender final runs about 0.08 lower on s10 than the code preview: aim the preview at 0.47 or more. (V15)
- A global "curves darken" at lum over 178 can push the darkest second under 140: re-check the min second after it, and fix locally with a ramped `eq=gamma='<expr in t>':eval=frame` pass on the mp4 (about a minute per cut, no re-render). (V15)
- Overlapping folded stacks inside drawers, and coplanar overlapping boards, render as black bars: use one fill helper that never overlaps. (V15)
- Full-height walls cut by a top-down camera render as black slabs: hide them and cap the cut at the section height. (V15)

- The shared 5-hour account limit is real: 4 sessions building plus 2 rendering hit it at 03:33 on 2 Jan and stalled 3 sessions for about 50 min. Count strictly: at most 2 sessions building at once, plus any number idling on renders. Waiters must re-arm before the 2 h background limit (loop them at 100 min or less), or the session goes idle mid-render. (coordinator, V17-V20)

- Interior rooms seen through glass need always-on room glow lights, or they read dark grey from outside. (V12)
- Use a per-shot exposure table and per-shot fills: they fix dim seconds fastest, because one fixed light rig can't brighten both the interiors and the exteriors. (V12)
- A camera riding a turning object needs its pose converted from the object's frame to the world frame on every frame: build that helper before writing any shots. (V12)
- transparent_bounces 8 cost about 40% more per frame than 4 with no visible gain in plain glass: use 4 unless alpha cards or x-ray fades stack (then 16-32). (V12)

- An empty HDRI horizon reads as a white void: put a ring of low-poly peaks and hills at 5-6x the block size from the first build. (V13)
- Outdoors, judge framing from Blender stills at 216x384 and 8 spp: the code renderer washes out outdoor scenes. (V13)
- Low-poly pine tiers leave near-black slivers underneath: check for luma under 12 on the low-res preview, and plan a curves toe lift (0 to 0.058) in the encode rather than re-rendering. (V13)
- Aim x-ray cameras from high overhead: a camera aimed below a terrain surface makes the x-ray pocket read as a dark pit. (V13)

- A thin band at eye height on a figure reads as goggles, and a coral face reads as a mask: use natural skin and a plain beanie shell. (V14)
- Particles read as dirt or mould unless they are small, bright and emissive (pale-cyan cold dots, pale-gold warm dots, white steam wisps). (V14)
- Coplanar cut caps where two section solids meet render as a black square: end one solid short of the other, or merge the caps. Sort strata lists before building quads, or the faces invert and render black. (V14)
- Make the final render pipeline resumable: a container restart killed V14's render at frame 787, and the resumable frame check restarted it cleanly. (V14)

- Packed storage with coral or red as the main item colour reads as an orange wall: keep coral at most 1 item in 5, and let sage, dusty blue, butter, white and wood carry the rest. (V10)
- A camera diving down a shaft through backfill gives a 100% black frame: cut the shaft out of every fill layer, not only the lawn. (V10)
- A packed interior renders 1.5-2x slower than the outdoor shots: estimate the total render time from a probe of the packed room, not from the opening frames. (V10)
- Kit props' material names depend on print, palette and seed: give each palette its own seed range (seed + 1000 x index), or props with different palettes share one material. (V10)

- A see-through x-ray at about 13% opacity reads as fog or glass. An opaque block with one clear pocket and a coloured outline reads at once. (V11)
- Check the narration length before building anything: a 32.8 s first script, lengthened later, moved every beat. (V11)
- Snow video: hold warm near 10 on purpose (a warmer grade reads cream on snow), keep the snow at about 225-240 luma, and give the interior wide a ramped gamma lift (about 1.18), because warm wood interiors dip under 140 next to bright snow. (V11)
- Drive footprints and per-step crunch sounds from the walk keyframes, so they stay in sync when the timing changes. (V11)

- A saturated coral surface next to a big white ceiling gives a pink cast in Cycles: keep strong colours away from large white bounce surfaces, or lower their saturation. (V9)
- A door that swings through the camera gives black frames: move the camera, or open only the doors facing away from it. Curtains that bunch towards the camera block close-ups: bunch them at the far end. (V9)
- A short dim second can be fixed in the encode alone (a ramped gamma of about 1.16 over 1 s) in minutes, with no re-render. (V9)
- A hidden-room explainer with a floating cutaway section (the crown bunks, then the cabin, then the cargo) makes a strong, loopable signature image for the final wide. (V9)

- Measure fb at the final samples and size (render frames 1 and 6 and diff them at 45x80), not on a 270x480, 8 spp preview: noise at low samples doubled the score, so a 0.2 pass became a 0.8 fail. Re-rendering only the hook frames and re-encoding fixes it in about 25 min. (V8)
- Keying a shader colour only at its change points makes Blender interpolate across the jump (the air turned pink mid-shot): key the frame before each change too, or drive the colour from a keyed object property. (V8)
- A "teaser then rewind" hook (the payoff in the first 2 s, then back to the problem) plus a translucent "wrong way" ghost (the AC box shaking and fading) explained the idea without any words on screen. (V8)

- X-ray fades through shelves full of books render black at transparent_bounces 4: set 32 for any room with x-ray fades (it costs about 2x on those frames only). Render one mid-fade frame in the Blender look test, not just the fully on and off states. (V6)
- autopipe's black-frame re-render reuses the same settings, so it can't fix a deterministic failure. Read final_metrics.txt (min second, dark frames) before calling the render done. (V6)
- A wasted closet floor in a bright accent (pink) reads as a second accent and a warm cast: keep the "before" spaces pale grey or bare light oak. (V6)

- Gate every static piece (rails, stations, farm rows) on the moment its parent lands, or it floats in the sky from frame 0. Hide a dense far crowd once the camera leaves crowd level: it reads as a pink smudge. (V5)
- A megastructure seen from far away reads as a featureless mound. Stripe it with bold, continuous colour bands (a green planter band, blue-grey glass, a white slab per tier), and give the plain a river, tree clusters and roads. (V5)
- Emissive "grow light" pink reads as a magenta cast on a phone: use near-white emission with a faint cool tint. Make greenery a deep, rough green (about 64,114,50, roughness 0.6 or more); pale greens read as toy plastic. (V5)
- Distant wides score as calm even while the camera orbits: cut to a second angle or a closer pose instead of a faster orbit, and trim dead hold off the end. (V5)

- In a voiced build explainer, make sure every person ends in a safe, readable pose: a kid left standing on the pool floor under water reads as drowning. After a splash, float them at the surface in a coloured ring, which also adds a colour pop. (V7)
- Excavated soil renders orange-terracotta and fills 0-12 s of a dig video: desaturate it about 25% towards sandy beige-brown, and check that the HDRI shows a blue sky behind the house in the wides. (V7)
- fb can pass on a 5 fps preview and fail on the 25 fps final: give the hook one big move that fills the frame within 0.2 s, and measure fb on a 25 fps test of the first 2 s. (V7)
- The final render measured warm about 10 points cooler than the 270x480 Blender preview: run hh_metrics on the first finished frames, or plan a re-grade. (V7)

- world_hook must key its per-frame values from `sc.render.fps` and `sc.frame_end`, not a fixed 25 fps: otherwise a 5 fps preview shows the wrong ghosts and the wrong exposure. (V1)
- Instanced Poly Haven trees: the linked children ignore the parent's `hide_render`, so hide an instance by scaling it to 0.001. (V1)
- For glass and trees outdoors, a 270x480, 8 spp, 5 fps Blender preview (about 15 min) matched the final to within about 1 dmed, so it beats pt.cpp as a stand-in. (V1)
- A busy 45 s exterior at crf 20 comes out at about 51 MB: let autopipe fall back to crf 21. (V1)
- A coordinator pace pass at READY FOR FINAL lifted dmed from 6.6 to 7.7. It added a fast swoop hook, ghosts drifting in, cars rolling in one by one with a sound each, and a half-speed money shot. Ask for it on every voiced explainer. (V1)

## Results so far

Fill in the views after posting (7 days).

| Video | 15 s metrics (motion / longest still / camera / first move / brightness / saturation / warmth) | Reviewer | Posted | Views after 7 days |
|---|---|---|---|---|
| #2 Same Bed, Better Room | 8.8 / 1.2 s / 7.17 / 0.2 s / 173 / 0.19 / 30.2: all in range | 6.5 | | |
| #4 The Advent Stair | 7.7 / 0.4 s / 5.22 / 0.2 s / 164 / 0.27 / 44: all in range (65 glitched frames re-rendered) | 6-6.5 | | |
| #5 The Bed on the Ceiling | 12.7 / 0.4 s / 10.88 / 0.2 s / 150 / 0.25 / 36.3: all in range | 6 | | |
| #3 Three of Us in 3 × 2 m | 8.6 / 0.6 s / 5.72 / 0.6 s / 142 / 0.30 / 42.5: misses clear-change share (0.36) and first move (0.6 s) | – | | |
| #1 Tape Line, Turning Wall (v1) | 9.3 / 0.4 s / 6.31 / 0.4 s / 151 / 0.24 / 34.4: all in range; dusk too dark, v2 ordered | 8.5 / 7.5 | | |
| #8 Dinner for Eight | 10.3 / 0.6 s / 8.51 / 0.6 s / 154 / 0.23 / 36.0: misses first move (0.6 s) | – | | |
| #10 Kitchen Behind the Wall | 10.1 / 0.4 s / 7.14 / 0.2 s / 154 / 0.27 / 42.4: all in range | – | | |
| #7 Not One Handle in Sight | 11.6 / 1.0 s / 8.29 / 0.2 s / 173 / 0.23 / 37.3: all in range | – | | |
| #9 Count the Beds | 9.7 / 0.2 s / 6.77 / 0.2 s / 167 / 0.22 / 32.1: all in range | – | | |
| #6 Pull One Book | 11.4 / 0.0 s / 7.63 / 0.2 s / 176 / 0.24 / 44.8: all in range | – | | |
| #1 Tape Line v2 (posting version) | 10.5 / 0.4 s / 7.07 / 0.4 s / 163 / 0.22 / 33.9: all in range; one second at 131 | – | | |
| L2 Teen Attic Room (long, 46 s) | 9.8 / 1.2 s / 8.4 / 0.6 s / 176 / 0.21 / 33.5 after the cooling re-encode: misses first move (0.6 s); every second 146 or brighter; render 9 h 40 min | – | | |
| L3 Homework Mode (long, 45 s) | 9.8 / 0.8 s / 8.17 / 0.2 s / 168 / 0.22 / 36.0: all in range; every second 151 or brighter; black strips fixed in 51 frames after the final | – | | |
| L1 Fridge Is the Pantry Door (long, 45 s) | 7.5 / 0.8 s / 8.04 / 0.2 s / 166 / 0.22 / 24.7 after the brightness lift: misses the clear-change share (0.37); every second 143 or brighter | – | | |
| S2 Behind the Sofa (short, 19.0 s) | 10.6 / 1.4 s / 6.54 / 0.2 s / 167 / 0.19 / 22.6: all in range (longest still 1.4 s is over the 1.2 s short target); every second 143 or brighter (grey luma) | – | | |
| S1 The Tree Is the Stairs (short, 18.4 s) | 12.5 / 0.6 s / 9.36 / 0.4 s / 174 / 0.20 / 27.4 after the curves darken (was 184): all in range; every second 152 or brighter | – | | |
| S3 Bathroom, Three Zones (short, 18.0 s) | 9.7 / 0.0 s / 9.44 / 0.2 s / 160 / 0.20 / 30.2: all in range; every second 144 or brighter; render 3 h 41 min | – | | |
| R2 Loft With a Hidden Closet (replica of the reference's #2, 47.6 s) | 10.2 / 1.0 s / 7.03 / 0.2 s / 171 / 0.20 / 33.5: all in range; every second 143 or brighter (grey luma) | 6.5 / 7 | | |
| R1 Kitchen, the Wall Breaks Open (replica of the reference's #1, 50.0 s) | 7.3 / 1.2 s / 5.31 / 0.2 s / 179 / 0.17 / 24.2: just misses motion (7.3) and clear-change share (0.35), the reference itself measured 7.6 / 0.39; every second 140 or brighter; 0 black frames | 6 / 6 | | |
| R3 Bedroom With the Blue Door (replica of the reference's #3, 40.0 s) | 11.7 / 0.4 s / 8.24 / 0.2 s / 173 / 0.21 / 25.6: all in range; every second 140 or brighter; one glitched frame replaced | 6 / 5.5 before the fix round | | |
| R4 The 24 m² Loft Flat (replica of the reference's #5, 36.0 s, realism kit) | 8.1 / 0.4 s / 5.2 / 2.4 s / 171 / 0.24 / 39.9: misses only fb (a small drawer unit lands at 0.2 s; the steel frame at 1-2 s); every second 139 or brighter | 6 / 6 | | |
| R6 The Two-Kids Room (replica of "Genius Two-Kids Room", 45.0 s, realism kit) | 8.6 / 1.8 s / 6.52 / 0.2 s / 175 / 0.20 / 33.0: all in range; every second 151 or brighter; 48 s a frame | 6.5 / 6.5 | | |
| R5 The 8 m² Kids' Room (replica of the reference's #4, 46.0 s, realism kit) | 7.4 / 1.0 s / 5.73 / 0.2 s / 173 / 0.25 / 37.4: just misses motion (7.4) and clear changes (0.34); every second 143 or brighter; re-encoded at crf 19 (63 to 41 MB) | 6 / 6 | | |
| N2 The Secret Room Under the Stairs (original, 23 Dec trend, 40.0 s, realism kit) | 8.3 / 1.0 s / 6.2 / 0.2 s / 170 / 0.19 / 28.7: misses only s10 (0.37); every second 144 or brighter; 35 s a frame | 7.5 / 6 | | |
| N1 Four Kids, One Bedroom (original, 23 Dec trend, 40.0 s, realism kit) | 9.3 / 1.8 s / 8.06 / 0.2 s / 162 / 0.25 / 38.4: all in range; 21-22 s at 125-131 (desk before the lamps come on); 49.7 s a frame | 5 / 6.5 | | |
| N3 The Narrowest Bedroom (original, 23 Dec trend, 40.0 s, realism kit) | 7.1 / 1.6 s / 4.99 / 2.0 s / 173 / 0.16 / 21.7: misses motion, fb, saturation and warmth (just); every second 145 or brighter; 15.9 h render | 6 / 6.5 | | |
| N6 The 3 × 3 m Bedroom Full of Surprises (original, 26 Dec trend, 40.0 s, realism kit) | 8.6 / 1.6 s / 7.37 / 0.2 s / 178 / 0.19 / 31.0: all in range; every second 160 or brighter; about 30 s a frame | 7.5 / 6 | | |
| N4 The Twins Got Two Rooms Out of One (original, 26 Dec trend, 38.0 s, realism kit) | 8.4 / 0.6 s / 7.77 / 1.0 s / 170 / 0.20 / 33.0: misses only fb; every second 142 or brighter; 9.3 h render | 6 / 6 | | |
| N5 The Secret Gaming Room Under the Bed (original, 26 Dec trend, 40.0 s, realism kit) | 7.0 / 2.0 s / 5.47 / 0.2 s / 174 / 0.19 / 26.2: misses motion (7.0), clear changes (0.37) and calm (2.0); every second 142 or brighter by its measure | 5.5 / 6 | | |
| N8 Only 1.6 m Wide, But Look at This Kitchen (original, 27 Dec trend, 40.0 s, realism kit) | 8.2 / 2.4 s / 8.24 / 0.8 s / 161 / 0.23 / 36.1: misses calm and fb; s10 0.41; second 15 (overhead carousel) at 136, every other second 144 or brighter; 10.1 h render | 7 / 6 | | |
| N7 The Sad Attic Nook Becomes a Dream Bedroom (original, 27 Dec trend, 40.0 s, realism kit) | 7.9 / 1.0 s / 6.91 / 0.2 s / 165 / 0.19 / 25.2: misses only clear changes (0.36); every second 145 or brighter; 12.1 h render | 6 / 6 | | |
| N9 A Shipping Container Becomes a Tiny Home (original, 27 Dec trend, 40.0 s, realism kit, first outdoor video) | 9.2 / 1.0 s / 6.36 / 0.2 s / 167 / 0.20 / 23.9: all in range; s10 0.45; every second 151 or brighter; 12.1 h render | 7 / 6 | | |
| E1 They Couldn't Cut the Tree Down, So They Built Around It (explainer without words, 28 Dec trend, 40.0 s, realism kit, outdoors) | 11.6 / 0.4 s / 6.67 / 0.2 s / 160 / 0.21 / 26.3: all in range; s10 0.59; every second 140 or brighter; about 7.5 h render | 6.5 / 6 | | |
| E2 How Do You Build a House on a Slope This Steep? (explainer without words, 28 Dec trend, 40.0 s, realism kit, outdoors) | 7.9 / 1.6 s / 6.3 / 0.2 s / 164 / 0.23 / 26.0: misses only clear changes (0.37); every second 141 or brighter; 7.65 h render | 6 / 6 | | |
| V17 Why Do Train Wires Zigzag? (voiced explainer, 5.1M-view replica, 40.8 s, Kokoro voice, pro chain, a countryside railway) | 9.8 / 0.8 s / 8.68 / 0.2 s / 169 / 0.24 / 5.4: misses warm (kept cool on purpose); every second 149 or brighter, 0 dark frames; render restarted after the usage-limit stall | 7.5 / 5 | | |
| V15 How a Painting Becomes a Secret Door (voiced explainer, 16M-view format replica, 40.0 s, Kokoro voice, pro chain, a whole attic room) | 8.0 / 0.8 s / 7.42 / 0.2 s / 171 / 0.18 / 28.9: s10 0.34 misses (final 0.08 under the preview); every second 145 or brighter after an encode lift; 14 h 13 min render | 6.5 / 6.5 | | |
| V12 Why Is This House Sitting on Wheels? (voiced explainer, fast-rising replica, 42.4 s, Kokoro voice, pro chain, a whole round house) | 10.9 / 1.6 s / 8.29 / 0.2 s / 161 / 0.25 / 26.1: all pass; every second 140 or brighter; contact shadows under the house reach 1.35% dark pixels in the hook | 5.5 / 6 | | |
| V13 How Do You Build Your Own Lake? (voiced explainer, 10M + 8M dam-topic replica, 40.2 s, Kokoro voice, pro chain, a valley, dam and town) | 9.3 / 0.8 s / 7.43 / 0.2 s / 161 / 0.24 / 3.6: misses warm (kept cool on purpose, no cream); every second 141 or brighter, 0 dark frames after an encode toe lift; 9 h 54 min render | 6.5 / 5 | | |
| V14 How a Pile of Snow Becomes a Warm Little House (voiced explainer, 27M-view format replica, 41.4 s, Kokoro voice, pro chain, whole igloo room) | 10.3 / 1.0 s / 5.33 / 0.2 s / 172 / 0.18 / 3.2: misses warm (kept cool on snow on purpose); every second 142 or brighter, 0 dark frames | 6 / 6 | | |
| V10 How a Hole in Your Backyard Becomes a Secret Bunker (voiced explainer, top-viewed format replica, 42.0 s, Kokoro voice, pro chain, whole hidden room) | 10.3 / 1.4 s / 6.63 / 0.2 s / 169 / 0.25 / 38.9: all pass; every second 147 or brighter, 0 black frames; 11 h 54 min render | 8 / 6 | | |
| V11 Why Does This Cabin Have a Door Three Metres Up the Wall? (voiced explainer, fastest-rising replica, 41.0 s, Kokoro voice, pro chain, whole cabin + snow) | 11.3 / 0.6 s / 9.46 / 0.2 s / 171 / 0.19 / 10.3: misses warm (kept cool on snow on purpose); every second 146 or brighter after an encode lift at 23 s; 6 h 33 min render | 6 / 6 | | |
| V9 What's Hidden Above First Class? (voiced explainer, top-viewed replica, 43.0 s, Kokoro voice, pro chain, hidden room cutaway) | 11.5 / 2.0 s / 8.23 / 0.2 s / 168 / 0.19 / 27.9: all pass (calm within the 2.2 explainer allowance); every second 141 or brighter after an encode lift at 27 s; 8 h 02 min render | 6.5 / 6 | | |
| V8 How Does This House Breathe Through Its Garden? (voiced explainer, top-viewed replica, 39.2 s, Kokoro voice, pro chain, room + cut-block garden) | 10.0 / 0.4 s / 9.52 / 0.2 s / 169 / 0.21 / 24.8: all pass after the hook re-render; every second 145 or brighter; about 14 h render + 25 min hook fix | 6 / 6.5 | | |
| V6 How Does a Bookshelf Become the Door to a Secret Room? (voiced explainer, top-viewed replica, 39.4 s, Kokoro voice, pro chain, whole room) | 9.7 / 1.6 s / 11.17 / 0.2 s / 163 / 0.23 / 33.2: all pass; every second 141 or brighter; 14 h 02 min render + 1 h 54 min black-frame fix | 8 / 6.5 | | |
| V5 How Do You Fit One Million People in One Building? (voiced explainer, top-viewed replica, 42.6 s, Kokoro voice, pro chain, outdoors) | 9.2 / 0.8 s / 5.86 / 0.2 s / 169 / 0.21 / 16.4: misses warm (kept pale); every second 142 or brighter except 133 at 29 s (farm corridor cut); 8 h 52 min render | 6.5 / 6 | | |
| V7 How a Hole in Your Yard Becomes a Swimming Pool (voiced explainer, top-viewed replica, 40.0 s, Kokoro voice, pro chain, outdoors) | 9.8 / 1.0 s / 7.28 / 1.0 s / 170 / 0.25 / 26.9: misses fb only (hook first second at 25 fps); every second 151 or brighter; about 8.5 h render | 8 / 6 | | |
| V4 How a Nail Becomes an Airplane Rivet (voiced explainer, top-viewed replica, 42.2 s, Kokoro voice) | 6.3 / 1.8 s / 3.75 / 0.2 s / 168 / 0.11 / -7.4: misses dmed, s10 (0.37), sat and warm; 8-14 s at 119-152 (colour tray, machine close-ups); 9.2 h render | 5 / 5 | | |
| V3 How Do You Build a Bridge Pillar Underwater? (voiced explainer, top-viewed replica, 41.0 s, Kokoro voice, outdoors) | 7.7 / 0.8 s / 5.26 / 0.2 s / 157 / 0.28 / -6.6: misses s10 (0.35) and warm (blue river); every second 143 or brighter; about 9 h render | 6 / 6 | | |
| V1 Why Build 60 Gardens on Top of a Car Park? (voiced explainer, top-viewed replica, 45.2 s, Kokoro voice, outdoors) | 7.7 / 2.0 s / 5.63 / 0.2 s / 173 / 0.18 / 19.1: misses s10 (0.38) and warm (19.1, just under); every second 148 or brighter; about 10 h render | 6 / 6 | | |
