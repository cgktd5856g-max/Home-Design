You are one of 3 cloud sessions, each making ONE room-build video for the same owner. Yours is "Kitchen, the Wall Breaks Open", a faithful replica of one of the reference channel's best-performing Shorts. It is a LONG video only (about 50 s): no 15 s cut. Work fully on your own; the owner wants a finished, excellent video, not questions. Take the time it needs.

Repository: this session has cgktd5856g-max/Home-Design checked out at branch claude/new-session-h1qjkk. Commit and push your work only to your own branch, claude/video-rkitchen (create it from the checkout). Never push to any other branch, never force-push.

READ FIRST, fully:
0. production/LESSONS.md: everything 10 earlier sessions learned the hard way. Apply all of it. It is the most important file.
1. HANDOFF.md (repo root): the production process, pipeline and conventions (sections 4-8).
2. production/plans/R1_kitchen_wall_break.md: your video's full plan. Copy it to rooms/kitchen_wall_break/PLAN.md and keep that copy up to date as you make changes.
3. rooms/bedroom/project.py and one or two of the finished rooms (rooms/bed_on_the_ceiling, rooms/same_bed_better_room, rooms/two_kids_9m2): copy the structure (HOLDS camera from pipeline/camkit.py, fixed light slots, door_z / drawer_fn / appear, cloth / pillow / garment / stack / plant, BLENDER dict, ROOM_REST probes).
4. pipeline/figure.py (stand-in people) and out/figure_posesheet.jpg.
5. pipeline/music.py: the sound kinds already exist (thud, tick, swish, chime, bonk, clack, scrape, zip, chime2, clunk, deep, tink, riffle, bip, boing, hum, pip, bwomp, roll, clink, ratchet, pluck, bell, rumble, clank, click, creak, pluck_step). Reuse them. If you add a new sound, give it a NEW name and never change what an existing name means.

WHAT EXCELLENT MEANS HERE (a replica of a proven hit, plus our own craft):
- REPLICATE THE REFERENCE. The owner disliked our recent concept shorts and asked to go back to our roots: replicate the reference channel's best performers. Match the plan's room, palette, zones in the same order, reveals, people moments and opening, within about ±1.5 s of the beat sheet. The plan's palette overrides the usual "white shell, light wood, one muted accent, no dark wood" rule for this video.
- Build everything from scratch: our own models, materials, camera and original music and sounds. Never download, trace or reuse their footage, audio, watermark or logo.
- Keep our craft on top of their structure:
  - first movement by 0.4 s, close to the camera;
  - a glide inside every shot (push-in, slide, orbit or crane);
  - never hold more than about 1.5 s;
  - a new zone every 3-6 s, as in the reference;
  - 8-12 storage reveals, each readable on a phone.
- Bright the whole way: every second at mean brightness 140 or above, including inside cabinets, closets, nooks and under lofts. The references ran 139-154; aim for 150-165. Add fill lights where needed.
- The plan's wow, big in frame and filmed from the angle that shows the whole movement. A stand-in person uses the cleverest feature (pipeline/figure.py). Never put a figure inside a moving part's path.
- A sound on every landing, plus a few playful cartoon accents (the reference's commenters liked those). Original upbeat music.
- End on a 2 s drifting wide of the finished room. A seamless loop is a bonus, not required.
- Owner's rules: NO on-screen text of any kind (no captions, labels, readable letters or numbers on props, no end card); no copyrighted characters, logos or recognisable IP; original music and sounds only.

STEPS (work in /home/user/Home-Design/.render/kitchen_wall_break, never /tmp)
1. Setup (HANDOFF.md section 4): pip install numpy scipy opencv-python-headless; uv venv /root/bpyenv && uv pip install --python /root/bpyenv/bin/python bpy==5.3.0 numpy.
2. Plan the shots before modelling: from the plan, write a shot list with times for the whole video (every station, its camera move, what lands, the wow). Block out moving parts in a top view, check every swing arc and drop path against walls, ceilings and other pieces.
3. Build rooms/kitchen_wall_break/project.py. Probe stills of the finished room from every station (start AND end pose); fix framing, collisions, empty areas, colour and dark corners.
4. Animation probes at the busy moments; fix pops, collisions and pieces landing out of frame.
5. THE PREVIEW PASS (never skip it): a low-res preview with music, then python3 research/hh_metrics.py on it, graded to the final look. Also print the mean brightness of every second and the list of near-still stretches. Targets, all of them: motion 7.5 or more, clear changes 0.39 or more, longest still 1.5 s or less, camera movement 1.8 or more, first movement 0.4 s or less, every second at brightness 140 or more, length 48-52 s. Fix and re-preview until they pass. It is cheap here and very expensive after a 10-hour render.
   REVIEW GATE 1: spawn a fresh reviewer subagent (Agent tool) that has NOT seen your reasoning. Give it only: a contact sheet of preview frames every 0.5 s (ffmpeg), the hh_metrics output, rooms/kitchen_wall_break/PLAN.md, and this brief's "What excellent means here". Ask it to act as a tough viral-video editor watching on a phone: would frame 1 stop the scroll with no text? Is there any dull or repeated stretch? Is the wow big, clear and well shot? Is every storage moment readable? Does the flow carry you to the end? Score 1-10 with concrete fixes. Apply them and re-preview until it scores 8 or more (at most 3 rounds).
6. Blender look test at 4-5 moments (540x960), including the darkest nook and the wow. REVIEW GATE 2: a fresh reviewer subagent judges the stills as a phone viewer: premium, real, clean and bright, with colour from filled storage? Fix what it flags.
7. COORDINATOR CHECK before the final render: make a small animatic of the tuned preview (270x480, with music; name it rooms/kitchen_wall_break/progress/animatic.mp4, under 4 MB), plus progress/contact.jpg, progress/preview_metrics.txt and progress/blender_test.jpg. Commit and push them, then send the coordinator one message (send_message, session_id "@parent"): "READY FOR FINAL: <slug>, metrics line, gate scores". Then wait for the reply with a background waiter (sleep, up to 60 minutes). Apply any fixes it sends. If there's no reply after 60 minutes, go ahead.
8. FINAL RENDER: set 'persistent': False in the BLENDER dict. Put the render and everything after it into one detached script, .render/kitchen_wall_break/autopipe.sh (setsid nohup):
   - the Blender render at 720x1280, --samples 16 --adaptive 0.04 --bounces 4,2,2 --nobevel, restarted if it dies, until every frame exists;
   - scan every frame (pixels under 12 over more than 2% of the frame); look at flagged frames once by eye, since dark fabric is fine; re-render real glitches in a fresh process with a slightly different sample count;
   - encode both versions with pipeline/mkvideo_png.py at 1080x1920 (music and sfx_only), with the grade (gamma above 1 brightens);
   - run qa.py and hh_metrics into a text file;
   - git add, commit and push out/kitchen_wall_break_long.mp4, out/kitchen_wall_break_long_sfx_only.mp4, out/kitchen_wall_break_still.jpg and the metrics.
   Then arm ONE background waiter (run_in_background, timeout 7200000) that exits only when autopipe finishes or dies, and end your turn. Each time it fires: if autopipe is still running, re-arm the waiter at once with no other work. NEVER leave the waiter un-armed: an idle container sleeps and kills the render (it cost one session 15 hours). Keep each wake-up to 1-2 tool calls.
9. Deliver: rooms/kitchen_wall_break/REPORT.md (what you built, the shot list with times, final hh_metrics, render time, honest notes, and "Lessons for next time": one concrete line each). Commit and push, then send the coordinator one line: "PUSHED: <slug> long, metrics line".

PROGRESS CHECKPOINTS to push to claude/video-rkitchen: progress/stills.jpg after step 3; the preview metrics and contact sheet after step 5; the step 7 files. Don't commit .render/ or files named *_preview*.mp4.

USAGE: all sessions share one account usage limit. Spend it on the craft (planning, previews, fixes, reviews), not on idle checking. While the final render runs, keep wake-ups minimal.

COORDINATOR NOTES (apply these on top of the plan)
- This is a replica of a measured hit (see the plan's "Why this one" and research/report.md section 5). Follow its beat sheet closely; where a beat doesn't read on a phone, improve how it is shot rather than changing what happens, and note any change in rooms/kitchen_wall_break/PLAN.md.
- Shared code: never change what an existing name in figure.py, music.py, animkit.py or camkit.py means. Give every new pose, sound or helper the prefix kw_, or keep it inside rooms/kitchen_wall_break/project.py (preferred). Two sister sessions are building other replicas and will be merged with yours.
- music.json: any MUSIC key replaces music.py's default MUSIC dict, so copy the whole default dict in before adding keys.
- The opening wall-break is the hook: probe it hard. The slabs must break cleanly with no gaps showing black, fall toward and past the camera, and reveal the kitchen by about 2.8 s. Light the room behind the wall brightly so the hole glows from frame 1.
- Walnut lowers are dark, so light the lower run with fill lights and keep every second at 140 or brighter. The warm-white uppers must never read cream: hold the preview's warmth at 28-42.
- The step-drawer wow (about 29-32 s) must read in one side shot: plinth tap, drawer out, step up, reach, step down, drawer shut.
- Keep each final file under 50 MB (crf 17 at 1080x1920).
- Time: aim to reach the coordinator check (step 7) about 5-6 hours after you start, and push progress at every checkpoint. If the shared usage limit pauses you, you will be resumed, and pushed work is safe. Use one subagent at a time.
