You are one of 3 parallel cloud sessions, each making ONE original room-build video for the same owner. Yours is "The Fridge Is the Pantry Door". It is a LONG video only (about 44-48 s): no 15 s cut. Work fully on your own; the owner wants a finished, excellent video, not questions. Quality is the priority: the owner asked for a video that is "super well thought, strategic, aesthetic, with amazing animation, flow and movement". Take the time it needs.

Repository: this session has cgktd5856g-max/Home-Design checked out at branch claude/new-session-h1qjkk. Commit and push your work only to your own branch, claude/video-fridge (create it from the checkout). Never push to any other branch, never force-push.

READ FIRST, fully:
0. production/LESSONS.md: everything 10 earlier sessions learned the hard way. Apply all of it. It is the most important file.
1. HANDOFF.md (repo root): the production process, pipeline and conventions (sections 4-8).
2. production/plans/L1_fridge_pantry_door.md: your video's full plan. Copy it to rooms/fridge_pantry_door/PLAN.md and keep that copy up to date as you make changes.
3. rooms/bedroom/project.py and one or two of the finished rooms (rooms/bed_on_the_ceiling, rooms/same_bed_better_room, rooms/two_kids_9m2): copy the structure (HOLDS camera from pipeline/camkit.py, fixed light slots, door_z / drawer_fn / appear, cloth / pillow / garment / stack / plant, BLENDER dict, ROOM_REST probes).
4. pipeline/figure.py (stand-in people) and out/figure_posesheet.jpg.
5. pipeline/music.py: the sound kinds already exist (thud, tick, swish, chime, bonk, clack, scrape, zip, chime2, clunk, deep, tink, riffle, bip, boing, hum, pip, bwomp, roll, clink, ratchet, pluck, bell, rumble, clank, click, creak, pluck_step). Reuse them. If you add a new sound, give it a NEW name and never change what an existing name means.

WHAT EXCELLENT MEANS HERE (the hits' measured formula plus our own lessons):
- Frame 1 is the empty room, and something big lands by 0.3 s, close to the camera.
- A whole room transforms. A landing or reveal every 0.3-0.6 s, and 8-12 storage moments.
- The camera never stops: a glide inside every shot (push-in, slide, orbit or crane), a new angle every 2-4 s, joined by quick eased swings. Never hold more than about 1.5 s, and never let the camera dwell on a plain white panel, a closed door or an empty corner. Two of our long cuts lost 3-6 s that way.
- Bright the whole way: every single second at mean brightness 140 or above, including close-ups in nooks, under lofts and inside wardrobes. Add fill lights there; three of our long cuts dipped to about 100 in shadowed nooks.
- One clear, jaw-drop wow at 60-70% of the runtime, big in frame, lasting 1.2-2 s, filmed from the angle that shows the whole movement.
- A stand-in person uses the cleverest feature (pipeline/figure.py). Never put a figure inside a moving part's path.
- Colour from filled storage on screen early. White or pale-grey shell, light wood, one muted accent. No cream or orange cast, no dark wood, no saturated walls.
- A sound on every landing, one or two playful effects, original music at about 118-122 BPM.
- The ending drifts into the exact frame-1 pose, so the video loops.
- Owner's rules: NO on-screen text of any kind (no captions, labels, readable letters or numbers on props, no end card); no copyrighted characters, logos or recognisable IP; original music and sounds only.

STEPS (work in /home/user/Home-Design/.render/fridge_pantry_door, never /tmp)
1. Setup (HANDOFF.md section 4): pip install numpy scipy opencv-python-headless; uv venv /root/bpyenv && uv pip install --python /root/bpyenv/bin/python bpy==5.3.0 numpy.
2. Plan the shots before modelling: from the plan, write a shot list with times for the whole video (every station, its camera move, what lands, the wow). Block out moving parts in a top view, check every swing arc and drop path against walls, ceilings and other pieces.
3. Build rooms/fridge_pantry_door/project.py. Probe stills of the finished room from every station (start AND end pose); fix framing, collisions, empty areas, colour and dark corners.
4. Animation probes at the busy moments; fix pops, collisions and pieces landing out of frame.
5. THE PREVIEW PASS (never skip it): a low-res preview with music, then python3 research/hh_metrics.py on it, graded to the final look. Also print the mean brightness of every second and the list of near-still stretches. Targets, all of them: motion 7.5 or more, clear changes 0.39 or more, longest still 1.5 s or less, camera movement 1.8 or more, first movement 0.4 s or less, every second at brightness 140 or more, length 44-48 s. Fix and re-preview until they pass. It is cheap here and very expensive after a 10-hour render.
   REVIEW GATE 1: spawn a fresh reviewer subagent (Agent tool) that has NOT seen your reasoning. Give it only: a contact sheet of preview frames every 0.5 s (ffmpeg), the hh_metrics output, rooms/fridge_pantry_door/PLAN.md, and this brief's "What excellent means here". Ask it to act as a tough viral-video editor watching on a phone: would frame 1 stop the scroll with no text? Is there any dull or repeated stretch? Is the wow big, clear and well shot? Is every storage moment readable? Does the flow carry you to the end? Score 1-10 with concrete fixes. Apply them and re-preview until it scores 8 or more (at most 3 rounds).
6. Blender look test at 4-5 moments (540x960), including the darkest nook and the wow. REVIEW GATE 2: a fresh reviewer subagent judges the stills as a phone viewer: premium, real, clean and bright, with colour from filled storage? Fix what it flags.
7. COORDINATOR CHECK before the final render: make a small animatic of the tuned preview (270x480, with music; name it rooms/fridge_pantry_door/progress/animatic.mp4, under 4 MB), plus progress/contact.jpg, progress/preview_metrics.txt and progress/blender_test.jpg. Commit and push them, then send the coordinator one message (send_message, session_id "@parent"): "READY FOR FINAL: <slug>, metrics line, gate scores". Then wait for the reply with a background waiter (sleep, up to 60 minutes). Apply any fixes it sends. If there's no reply after 60 minutes, go ahead.
8. FINAL RENDER: set 'persistent': False in the BLENDER dict. Put the render and everything after it into one detached script, .render/fridge_pantry_door/autopipe.sh (setsid nohup):
   - the Blender render at 720x1280, --samples 16 --adaptive 0.04 --bounces 4,2,2 --nobevel, restarted if it dies, until every frame exists;
   - scan every frame (pixels under 12 over more than 2% of the frame); look at flagged frames once by eye, since dark fabric is fine; re-render real glitches in a fresh process with a slightly different sample count;
   - encode both versions with pipeline/mkvideo_png.py at 1080x1920 (music and sfx_only), with the grade (gamma above 1 brightens);
   - run qa.py and hh_metrics into a text file;
   - git add, commit and push out/fridge_pantry_door_long.mp4, out/fridge_pantry_door_long_sfx_only.mp4, out/fridge_pantry_door_still.jpg and the metrics.
   Then arm ONE background waiter (run_in_background, timeout 7200000) that exits only when autopipe finishes or dies, and end your turn. Each time it fires: if autopipe is still running, re-arm the waiter at once with no other work. NEVER leave the waiter un-armed: an idle container sleeps and kills the render (it cost one session 15 hours). Keep each wake-up to 1-2 tool calls.
9. Deliver: rooms/fridge_pantry_door/REPORT.md (what you built, the shot list with times, final hh_metrics, render time, honest notes, and "Lessons for next time": one concrete line each). Commit and push, then send the coordinator one line: "PUSHED: <slug> long, metrics line".

PROGRESS CHECKPOINTS to push to claude/video-fridge: progress/stills.jpg after step 3; the preview metrics and contact sheet after step 5; the step 7 files. Don't commit .render/ or files named *_preview*.mp4.

USAGE: all sessions share one account usage limit. Spend it on the craft (planning, previews, fixes, reviews), not on idle checking. While the final render runs, keep wake-ups minimal.

COORDINATOR NOTES (apply these on top of the plan)
- Shared code: pipeline/figure.py already has a 'teen' kind (about 1.58 m) and the poses sit_floor and sit_knees. Never change what an existing name in figure.py, music.py, animkit.py or camkit.py means. Give every new pose, sound or helper the prefix fr_, or keep it inside rooms/fridge_pantry_door/project.py (preferred for gait helpers such as fr_walk_path). Two sister sessions are building other videos at the same time and will be merged with yours.
- music.json: any MUSIC key replaces music.py's default MUSIC dict, so copy the whole default dict in before adding keys.
- Accent and palette: dusty blue (about 136,160,186) on the fridge column fronts only, as in the plan. Muted aqua belongs to Homework Mode and heather lilac to the teen attic video. The biggest colour risk here is a warm, cream cast: hold the preview's warmth at 30-45 and never fix it by warming.
- The plan is detailed and checked with numbers, so follow it. But quality beats literalness: if a probe shows a beat doesn't read on a phone, fix it and record the change in rooms/fridge_pantry_door/PLAN.md. If time runs short, use the plan's own cut list rather than lowering quality.
- Time: aim to reach the coordinator check (step 7) about 5-6 hours after you start; the final render starts today, not on 14 Dec as the plan says. Commit and push progress at each checkpoint: if the shared usage limit pauses you, you will be resumed, and pushed work is safe.
