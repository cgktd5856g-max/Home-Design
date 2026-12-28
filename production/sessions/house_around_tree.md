You are one of 3 cloud sessions, each making ONE room-build video for the same owner. Yours is "They Could Not Cut the Tree Down, So They Built Around It", an original video on one of this month's strongest premises. It is one video (about 40 s): no separate 15 s cut. Work fully on your own; the owner wants a finished, excellent video, not questions. Take the time it needs.

Repository: this session has cgktd5856g-max/Home-Design checked out at branch claude/new-session-h1qjkk. Commit and push your work only to your own branch, claude/video-aroundtree (create it from the checkout). Never push to any other branch, never force-push.

READ FIRST, fully:
0. production/LESSONS.md: everything 10 earlier sessions learned the hard way. Apply all of it. It is the most important file.
1. HANDOFF.md (repo root): the production process, pipeline and conventions (sections 4-8).
2. production/plans/E1_house_around_tree.md: your video's full plan. Copy it to rooms/house_around_tree/PLAN.md and keep that copy up to date as you make changes.
3. rooms/bedroom/project.py and the finished replicas (rooms/loft_hidden_closet with its realkit.py, rooms/bedroom_blue_door, rooms/kitchen_wall_break): copy the structure (HOLDS camera from pipeline/camkit.py, fixed light slots, door_z / drawer_fn / appear, cloth / pillow / garment / stack / plant, BLENDER dict, ROOM_REST probes).
4. pipeline/figure.py: use the realism kit's people kinds (see REALISM KIT below).
5. pipeline/music.py: the sound kinds already exist (thud, tick, swish, chime, bonk, clack, scrape, zip, chime2, clunk, deep, tink, riffle, bip, boing, hum, pip, bwomp, roll, clink, ratchet, pluck, bell, rumble, clank, click, creak, pluck_step). Reuse them. If you add a new sound, give it a NEW name and never change what an existing name means.

WHAT EXCELLENT MEANS HERE (an original video on this month's strongest premise, plus our craft):
- THE PREMISE MUST READ WITH NO TEXT. The trend leaders explain theirs with narration captions; we can't. Frame 1 and the people carry it (see the plan's hook). Test that by showing a reviewer frame 1 alone and asking what the video is about.
- Original work: our own room design, models, materials, camera, music and sounds. The plan's style targets are thumbnails for the look only. Never download, trace or reuse anyone's footage, audio, watermark or logo.
- Owner's palette: a white or pale-grey shell, light wood and one muted accent, with the colour coming from filled storage. No cream or orange cast.
- Craft:
  - first movement by 0.4 s, close to the camera;
  - a glide inside every shot (push-in, slide, orbit or crane);
  - never hold more than about 1.5 s;
  - a new zone every 3-6 s;
  - 8-12 storage reveals, each readable on a phone, and each one PACKED.
- Bright the whole way: every second at mean brightness 140 or above, aiming for 150-165, including inside cabinets, nooks, dens and under lofts. Add fill lights where needed.
- The wow, big in frame and filmed from the angle that shows the whole movement. People use the cleverest feature. Never put a figure inside a moving part's path.
- People move naturally, which matters to the owner. No straight T-pose arms, no flying or rubbery jumps. Natural walking, sitting, climbing and lying; hair with a real shape; a slight head turn so a sliver of face shows.
- A sound on every landing, plus a few playful cartoon accents. Original upbeat music.
- End on a 2 s drifting wide of the finished room. A seamless loop is a bonus, not required.
- Owner's rules: NO on-screen text of any kind (no captions, labels, readable letters or numbers on props, no end card); no copyrighted characters, logos or recognisable IP; original music and sounds only.

REALISM KIT (the owner called our last 3 videos "silly": toy-like boxes and faceless mannequins. This is the fix, and it is not optional):
- Read HANDOFF.md "Realism kit", rooms/realism_kit/REPORT.md and the worked example rooms/loft_hidden_closet/realkit.py, and look at rooms/realism_kit/before_after.jpg.
- Use pipeline/polyhaven.py on every major surface: real floor boards, wood veneer on every wood front, plaster walls (detail about 0.18), fabric textures on sofas, bedding and rugs, and stone or marble where the plan has a worktop or sill.
- Add 4-8 Poly Haven models where they fit: plants (at most 2-3 in shot), food, lamps, small decor. Write rooms/<slug>/CREDITS.md with ph.credits.
- Build every person from the kit's people ('woman', 'man', 'boy', 'girl'), dressed in coloured clothes and hair, never the old mannequins.
- Fill storage with the kit's props: printed packets, folded and hanging clothes with prints, books with plain coloured spines, jars. No letters or numbers anywhere.
- Use BLENDER['geo_bevel'] = 0.004 for soft edge highlights.
- The kit review's two biggest remaining gaps were a window with blinds casting slatted sun and a stone surface. Plan both in wherever the room allows.
- Motion: crisp, weighty landings with a small settle, never rubbery or floaty. Pieces arrive from just out of frame, not from the sky.
- Watch the cost: no skin subsurface (use sheen 0.25), BLENDER['transparent_bounces'] = 4, and at most 2-3 alpha-leaf plants in a shot. Test the seconds per frame at 720x1280 in step 6 and keep it under about 45 s.
- Visual target: download the style-target thumbnails named in your plan (i.ytimg.com is allowed) into .render/<slug>/ref/, never commit it, and compare your Blender look test against it side by side. Our look should be at least as real and as bright as theirs.

STEPS (work in /home/user/Home-Design/.render/house_around_tree, never /tmp)
1. Setup (HANDOFF.md section 4): pip install numpy scipy opencv-python-headless; uv venv /root/bpyenv && uv pip install --python /root/bpyenv/bin/python bpy==5.3.0 numpy.
2. Plan the shots before modelling: from the plan, write a shot list with times for the whole video (every station, its camera move, what lands, the wow). Block out moving parts in a top view, check every swing arc and drop path against walls, ceilings and other pieces.
3. Build rooms/house_around_tree/project.py. Probe stills of the finished room from every station (start AND end pose); fix framing, collisions, empty areas, colour and dark corners.
4. Animation probes at the busy moments; fix pops, collisions and pieces landing out of frame.
5. THE PREVIEW PASS (never skip it): a low-res preview with music, then python3 research/hh_metrics.py on it, graded to the final look. Also print the mean brightness of every second and the list of near-still stretches. Targets, all of them: motion 7.5 or more, clear changes 0.39 or more, longest still 1.5 s or less, camera movement 1.8 or more, first movement 0.4 s or less, every second at brightness 140 or more, length 38-42 s. Fix and re-preview until they pass. It is cheap here and very expensive after a 10-hour render.
   REVIEW GATE 1: spawn a fresh reviewer subagent (Agent tool) that has NOT seen your reasoning. Give it only: a contact sheet of preview frames every 0.5 s (ffmpeg), the hh_metrics output, rooms/house_around_tree/PLAN.md, and this brief's "What excellent means here". Ask it to act as a tough viral-video editor watching on a phone: would frame 1 stop the scroll with no text? Is there any dull or repeated stretch? Is the wow big, clear and well shot? Is every storage moment readable? Does the flow carry you to the end? Score 1-10 with concrete fixes. Apply them and re-preview until it scores 8 or more (at most 3 rounds).
6. Blender look test at 4-5 moments (540x960), including the darkest nook and the wow. REVIEW GATE 2: a fresh reviewer subagent judges the stills as a phone viewer: premium, real, clean and bright, with colour from filled storage? Fix what it flags.
7. COORDINATOR CHECK before the final render: make a small animatic of the tuned preview (270x480, with music; name it rooms/house_around_tree/progress/animatic.mp4, under 4 MB), plus progress/contact.jpg, progress/preview_metrics.txt and progress/blender_test.jpg. Commit and push them, then send the coordinator one message (send_message, session_id "@parent"): "READY FOR FINAL: <slug>, metrics line, gate scores". Then wait for the reply with a background waiter (sleep, up to 60 minutes). Apply any fixes it sends. If there's no reply after 60 minutes, go ahead.
8. FINAL RENDER: set 'persistent': False in the BLENDER dict. Put the render and everything after it into one detached script, .render/house_around_tree/autopipe.sh (setsid nohup):
   - the Blender render at 720x1280, --samples 16 --adaptive 0.04 --bounces 4,2,2 --nobevel, restarted if it dies, until every frame exists;
   - scan every frame (pixels under 12 over more than 2% of the frame); look at flagged frames once by eye, since dark fabric is fine; re-render real glitches in a fresh process with a slightly different sample count;
   - encode both versions with pipeline/mkvideo_png.py at 1080x1920 (music and sfx_only), with the grade (gamma above 1 brightens);
   - run qa.py and hh_metrics into a text file;
   - git add, commit and push out/house_around_tree_long.mp4, out/house_around_tree_long_sfx_only.mp4, out/house_around_tree_still.jpg and the metrics.
   Then arm ONE background waiter (run_in_background, timeout 7200000) that exits only when autopipe finishes or dies, and end your turn. Each time it fires: if autopipe is still running, re-arm the waiter at once with no other work. NEVER leave the waiter un-armed: an idle container sleeps and kills the render (it cost one session 15 hours). Keep each wake-up to 1-2 tool calls.
9. Deliver: rooms/house_around_tree/REPORT.md (what you built, the shot list with times, final hh_metrics, render time, honest notes, and "Lessons for next time": one concrete line each). Commit and push, then send the coordinator one line: "PUSHED: <slug> long, metrics line".

PROGRESS CHECKPOINTS to push to claude/video-aroundtree: progress/stills.jpg after step 3; the preview metrics and contact sheet after step 5; the step 7 files. Don't commit .render/ or files named *_preview*.mp4.

USAGE: all sessions share one account usage limit. Spend it on the craft (planning, previews, fixes, reviews), not on idle checking. While the final render runs, keep wake-ups minimal.

COORDINATOR NOTES (apply these on top of the plan)
- Read research/trends_dec28_2026_explainers.md for why this premise was chosen. Follow the plan's beat sheet. Where a beat doesn't read on a phone, improve how it is shot, and note any change in rooms/house_around_tree/PLAN.md.
- Shared code: never change what an existing name in figure.py, music.py, animkit.py, camkit.py, polyhaven.py or kitprops.py means. Give every new pose, sound or helper the prefix tr_, or keep it inside rooms/house_around_tree/project.py (preferred). Two sister sessions are building other videos and will be merged with yours.
- music.json: any MUSIC key replaces music.py's default MUSIC dict, so copy the whole default dict in before adding keys.
- The tree is the star. Use a Poly Haven CC0 tree (island_tree_01/02/03 or jacaranda_tree) in full green leaf with pale bark. Scale it so the crown clearly towers over the single-storey house, and make sure the trunk is straight enough to pass through a round atrium.
- X-ray ground: cut the lawn along a clean plane in front of the tree. Show the soil face in pale sand with brown roots spreading wide, and keep it bright (not a dark hole).
- The wrong-way ghost slab is pale translucent white. The roots flash a soft red (a muted coral, not a pure red), then a crack, a tilt and a rewind. Keep it to about 3 s total.
- Wind sway: a small amplitude (a few degrees on the crown, centimetres at the collar), so it reads as a gentle flex, not damage.
- EXPLAINER WITHOUT WORDS: this format usually relies on a voiceover and captions. We have NEITHER (no text of any kind, no voice). The engineering must read from pictures alone:
  - x-ray cutaways that fade in smoothly;
  - a translucent "wrong way" ghost that fails, then a rewind;
  - piece-by-piece engineering, each part with its own sound;
  - soft particle flows for water or wind.
  Hold each explanation beat long enough to read, about 1.5-2.5 s, while the camera keeps moving. Test it: show the contact sheet to someone with no context. They must be able to say why it's built this way.
- No arrows with letters, no measurements, no labels. Plain 3D arrows are allowed only if really needed; prefer motion.
- Outdoors (see rooms/container_home/project.py and its REPORT.md lessons):
  - use `world_hook(bpy, scene, world)` in project.py to load a bright Poly Haven HDRI sky, keyframing exposure per frame if the indoor and outdoor shots differ;
  - use single-surface glass panes with transparent_bounces of 8 or more;
  - make dust and dirt puffs from soft alpha cards, never volumes.
- People:
  - keep faces off frontal close-ups, and keep people at mid-distance in 3/4 or rear views;
  - never use straight T-pose arms, a hand over the face or arms crossed over the head;
  - a straight arm only when the hand is touching something;
  - check every pose in a Blender still.
- First movement: land something big, close to the lens, in the first 0.3 s.
- Black patches: geo_bevel can turn the inside of joined butting boxes pure black. Run the black-patch scan on your Blender look-test stills.
- Containers restart during long renders. Make the final render resume from the frames on disk, and check the autopipe log after any fix pass (blender_render.py --frames takes a:b).
- Render time: budget about 12-16 h. If the tree or foliage pushes a frame past about 50 s, simplify the leaves (fewer, larger leaf cards) rather than cutting samples.
- Walls must read white, not cream: hold the preview's warmth at 28-42.
- Render budget: this host takes about 50 s a frame with the kit. Keep the video at 38-42 s (about 1,000 frames). Use 2 transparent bounces and at most one or two alpha plants.
- Keep each final file under 50 MB: encode at crf 19 if crf 17 is over.
- Time: the owner is waiting. Aim to reach the coordinator check (step 7) about 4 hours after you start, and push progress at every checkpoint. If the shared usage limit pauses you, you will be resumed, and pushed work is safe. Use one subagent at a time.
