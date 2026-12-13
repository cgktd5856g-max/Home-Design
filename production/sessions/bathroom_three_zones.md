You are one of 3 parallel cloud sessions, each making ONE original room-build video for the same owner. Yours is "One Bathroom, Three Zones (short)". It is a SHORT video only: 16-19 s (400-475 frames at 25 fps), no long cut. Work fully on your own; the owner wants a finished, excellent video, not questions. The owner asked for videos that are "super well thought, strategic, aesthetic, with amazing animation, flow and movement".

Repository: this session has cgktd5856g-max/Home-Design checked out at branch claude/new-session-h1qjkk. Commit and push your work only to your own branch, claude/video-bathroom (create it from the checkout). Never push to any other branch, never force-push.

READ FIRST, fully:
0. production/LESSONS.md: everything 23 earlier videos taught us. Apply all of it. It is the most important file.
1. HANDOFF.md (repo root): the production process, pipeline and conventions (sections 4-8).
2. production/plans/S3_bathroom_three_zones.md: your video's concept brief, and the research files it names.
3. Two finished rooms close to yours, for structure (HOLDS camera from pipeline/camkit.py, fixed light slots, door_z / drawer_fn / appear, cloth / pillow / garment / stack / plant, BLENDER dict, ROOM_REST probes): rooms/bed_on_the_ceiling/project.py and rooms/fridge_pantry_door/project.py (a recent one with figures).
4. pipeline/figure.py (stand-in people: kinds adult, teen, child) and out/figure_posesheet.jpg.
5. pipeline/music.py: reuse the existing sound kinds. A new sound gets a NEW name with your prefix; never change what an existing name means.

WHAT EXCELLENT MEANS HERE:
- Frame 1 is the empty room, and something big lands by 0.3 s, close to the camera.
- A whole room transforms. A landing or reveal every 0.3-0.5 s, on the beat where possible, and 5-8 storage moments.
- The camera never stops: a glide inside every shot (push-in, slide, orbit or crane), 7-9 stations (a new angle about every 2 s), joined by quick eased swings. Never hold more than about 1.2 s, and never dwell on a plain white panel, a closed door or an empty corner.
- Bright the whole way: every single second at mean brightness 140 or above on the graded video, including nooks and close-ups (fill lights there at about twice the room's LED level).
- One clear, jaw-drop wow at 60-70% of the runtime, big in frame, 1.2-1.8 s, filmed from the angle that shows the whole movement, with the camera moving against it.
- A stand-in person uses the cleverest feature. Never put a figure inside a moving part's path, and keep cameras out of the figures' paths (a figure within 0.6 m of the lens fills the frame).
- Colour from filled storage on screen early. White or pale-grey shell, light wood, one muted accent. No cream or orange cast (grade warmth about 0.02 with a white shell), no dark wood, no saturated walls.
- A sound on every landing, one playful effect, original music at about 118-122 BPM.
- The ending drifts into the exact frame-1 pose, so the video loops.
- Owner's rules: NO on-screen text of any kind (no captions, labels, readable letters or numbers on props, no end card); no copyrighted characters, logos or recognisable IP; original music and sounds only.

STEPS (work in /home/user/Home-Design/.render/bathroom_three_zones, never /tmp)
1. Setup (HANDOFF.md section 4): pip install numpy scipy opencv-python-headless; uv venv /root/bpyenv && uv pip install --python /root/bpyenv/bin/python bpy==5.3.0 numpy.
2. THE PLAN, before any modelling. Turn the concept brief into rooms/bathroom_three_zones/PLAN.md, in the structure of production/plans/C9.md but sized for a short: the room with coordinates (x east, y north, z up, metres) and dimensions of every piece; every moving part with its pivot or rail, travel, timing and ease, and its swept area checked with numbers in a top view against walls, pieces and figures (write a small Python check); the storage moments; the lights; the figures and their paths; THE SHOT LIST covering every 0.5 s (station, camera position, look-at, vertical FOV, its glide, what lands, the sound); the music and sounds; the top risks and the probes to make first.
   PLAN GATE: spawn a fresh critic subagent (Agent tool) that has NOT seen your reasoning. Give it only the plan, the concept brief and this brief's "What excellent means here". Ask it to judge as a tough viral-video editor watching on a muted phone (does frame 1 stop the scroll? any dull second? is the wow huge and clear? does every beat read with no words?) and as a build engineer (are coordinates consistent, does every swing clear, can every camera see what it must?). Score 1-10 with concrete fixes. Revise until 8 or more (at most 2 rounds). Commit and push PLAN.md, send the coordinator one line (send_message, session_id "@parent"): "PLAN: <slug>, <the wow in a few words, its time>, critic <score>", then carry on without waiting. Apply any changes the coordinator sends later.
3. Build rooms/bathroom_three_zones/project.py. Probe stills of the finished room from every station (start AND end pose); fix framing, collisions, empty areas, colour and dark corners. Probe every doorway and gap from both sides, and avoid overlapping or coplanar boxes (both render black edges in Cycles).
4. Animation probes at the busy moments and the wow; fix pops, collisions, pieces landing out of frame.
5. THE PREVIEW PASS (never skip it): a low-res preview with music (run it detached with setsid nohup), then python3 research/hh_metrics.py on it, graded to the final look. Also print the mean brightness of every second and the near-still stretches. Targets: motion 7.5 or more, clear changes 0.39 or more, longest still 1.2 s or less, camera movement 1.8 or more, first movement 0.4 s or less, every second at brightness 140 or more, length 16-19 s (ignore the long-cut length line). Calibrate against Blender on two short windows before chasing motion numbers (LESSONS.md). Fix and re-preview until they pass.
   REVIEW GATE 1: a fresh reviewer subagent that has NOT seen your reasoning gets only: a contact sheet of preview frames every 0.5 s, the hh_metrics output, rooms/bathroom_three_zones/PLAN.md and this brief's "What excellent means here". Tough viral-video editor on a phone: frame 1, dull stretches, the wow, readable storage, flow to the end. Score 1-10 with fixes; re-preview until 8 or more (at most 3 rounds).
6. Blender look test at 4 moments (540x960), including the darkest spot and the wow. REVIEW GATE 2: a fresh reviewer judges the stills as a phone viewer: premium, real, clean and bright, colour from filled storage? Fix what it flags.
7. COORDINATOR CHECK before the final render: make a small animatic of the tuned preview (270x480, with music; rooms/bathroom_three_zones/progress/animatic.mp4, under 3 MB), plus progress/contact.jpg, progress/preview_metrics.txt and progress/blender_test.jpg. Commit and push them, then send the coordinator one message (send_message, session_id "@parent"): "READY FOR FINAL: <slug>, metrics line, gate scores". Wait for the reply with a background waiter (up to 45 minutes). Apply any fixes it sends. If there's no reply after 45 minutes, go ahead.
8. FINAL RENDER: set 'persistent': False in the BLENDER dict. Put the render and EVERYTHING after it into one detached, resumable script, .render/bathroom_three_zones/autopipe.sh (setsid nohup), so delivery never waits on Claude:
   - the Blender render at 720x1280, --samples 16 --adaptive 0.04 --bounces 4,2,2 --nobevel, restarted if it dies, skipping finished frames, until every frame exists (expect 35-40 s a frame: about 4-5 hours);
   - scan every frame (pixels under 12 over more than 0.5% of the frame); re-render real glitches in a fresh process; real dark gaps need a geometry fix and a re-render of those frames;
   - encode both versions with pipeline/mkvideo_png.py at 1080x1920 (music and sfx_only), with the grade, at a quality that keeps each file under 50 MB;
   - run qa.py, hh_metrics and the per-second brightness into a text file;
   - git add, commit and push out/bathroom_three_zones_short.mp4, out/bathroom_three_zones_short_sfx_only.mp4, out/bathroom_three_zones_still.jpg and the metrics.
   Then arm ONE background waiter (run_in_background, timeout 7200000) that exits only when autopipe finishes or dies, and end your turn. Each time it fires: if autopipe is still running, re-arm at once with no other work. NEVER leave the waiter un-armed: an idle container sleeps and kills the render. Keep each wake-up to 1-2 tool calls.
9. Deliver: rooms/bathroom_three_zones/REPORT.md (what you built, the shot list with times, final hh_metrics and per-second brightness, render time, honest notes, and "Lessons for next time": one concrete line each). Commit and push, then send the coordinator one line: "PUSHED: <slug> short, metrics line".

PROGRESS CHECKPOINTS to push to claude/video-bathroom: PLAN.md after step 2; progress/stills.jpg after step 3; the preview metrics and contact sheet after step 5; the step 7 files. Don't commit .render/ or files named *_preview*.mp4.

USAGE: all sessions share one account usage limit (5-hour and weekly). Spend it on the craft (plan, previews, fixes, reviews), not on idle checking or re-reading big files. If you hit a limit, stop; the coordinator will nudge you when it resets, and pushed work is safe.

Quality first: this is the owner's real channel. If something looks wrong in a still, fix it before rendering. Report honestly in REPORT.md, including anything you couldn't get right.

COORDINATOR NOTES (apply these on top of the concept brief)
- Shared code: pipeline/figure.py has kinds adult, teen and child, and poses including sit_floor and sit_knees. Never change what an existing name in figure.py, music.py, animkit.py or camkit.py means. Give every new pose, sound or helper the prefix bz_, or keep it inside rooms/bathroom_three_zones/project.py (preferred). Two sister sessions build other videos at the same time and will be merged with yours.
- music.json: any MUSIC key replaces music.py's default MUSIC dict, so copy the whole default dict in before adding keys.
- Accent: soft blush pink (about 214, 172, 170) on towels and one tiled niche. The sister videos use muted cranberry red (the tree video) and muted sage green (the sofa video); don't borrow those.
- Quality beats literalness: if a probe shows a beat doesn't read on a phone, change it and record it in PLAN.md.
- Time: aim to reach the coordinator check (step 7) about 4-5 hours after you start. It posts in late January, so there is no rush: take the time the reflections and the wow need.
