You are one of 3 cloud sessions, each making ONE room-build video for the same owner. Yours is "How Do You Build a Bridge Pillar Underwater", an original video on one of this month's strongest premises. It is one video (about 40 s): no separate 15 s cut. Work fully on your own; the owner wants a finished, excellent video, not questions. Take the time it needs.

Repository: this session has cgktd5856g-max/Home-Design checked out at branch claude/new-session-h1qjkk. Commit and push your work only to your own branch, claude/video-bridgepillar (create it from the checkout). Never push to any other branch, never force-push.

READ FIRST, fully:
0. production/LESSONS.md: everything 10 earlier sessions learned the hard way. Apply all of it. It is the most important file.
1. HANDOFF.md (repo root): the production process, pipeline and conventions (sections 4-8).
2. production/plans/V3_bridge_pillar_underwater.md: your video's full plan. Copy it to rooms/bridge_pillar_underwater/PLAN.md and keep that copy up to date as you make changes.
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

STEPS (work in /home/user/Home-Design/.render/bridge_pillar_underwater, never /tmp)
1. Setup (HANDOFF.md section 4): pip install numpy scipy opencv-python-headless; uv venv /root/bpyenv && uv pip install --python /root/bpyenv/bin/python bpy==5.3.0 numpy.
2. Plan the shots before modelling: from the plan, write a shot list with times for the whole video (every station, its camera move, what lands, the wow). Block out moving parts in a top view, check every swing arc and drop path against walls, ceilings and other pieces.
3. Build rooms/bridge_pillar_underwater/project.py. Probe stills of the finished room from every station (start AND end pose); fix framing, collisions, empty areas, colour and dark corners.
4. Animation probes at the busy moments; fix pops, collisions and pieces landing out of frame.
5. THE PREVIEW PASS (never skip it): a low-res preview with music, then python3 research/hh_metrics.py on it, graded to the final look. Also print the mean brightness of every second and the list of near-still stretches. Targets, all of them: motion 7.5 or more, clear changes 0.39 or more, longest still 1.5 s or less, camera movement 1.8 or more, first movement 0.4 s or less, every second at brightness 140 or more, length 38-42 s. Fix and re-preview until they pass. It is cheap here and very expensive after a 10-hour render.
   REVIEW GATE 1: spawn a fresh reviewer subagent (Agent tool) that has NOT seen your reasoning. Give it only: a contact sheet of preview frames every 0.5 s (ffmpeg), the hh_metrics output, rooms/bridge_pillar_underwater/PLAN.md, and this brief's "What excellent means here". Ask it to act as a tough viral-video editor watching on a phone: would frame 1 stop the scroll with no text? Is there any dull or repeated stretch? Is the wow big, clear and well shot? Is every storage moment readable? Does the flow carry you to the end? Score 1-10 with concrete fixes. Apply them and re-preview until it scores 8 or more (at most 3 rounds).
6. Blender look test at 4-5 moments (540x960), including the darkest nook and the wow. REVIEW GATE 2: a fresh reviewer subagent judges the stills as a phone viewer: premium, real, clean and bright, with colour from filled storage? Fix what it flags.
7. COORDINATOR CHECK before the final render: make a small animatic of the tuned preview (270x480, with music; name it rooms/bridge_pillar_underwater/progress/animatic.mp4, under 4 MB), plus progress/contact.jpg, progress/preview_metrics.txt and progress/blender_test.jpg. Commit and push them, then send the coordinator one message (send_message, session_id "@parent"): "READY FOR FINAL: <slug>, metrics line, gate scores". Then wait for the reply with a background waiter (sleep, up to 60 minutes). Apply any fixes it sends. If there's no reply after 60 minutes, go ahead.
8. FINAL RENDER: set 'persistent': False in the BLENDER dict. Put the render and everything after it into one detached script, .render/bridge_pillar_underwater/autopipe.sh (setsid nohup):
   - the Blender render at 720x1280, --samples 16 --adaptive 0.04 --bounces 4,2,2 --nobevel, restarted if it dies, until every frame exists;
   - scan every frame (pixels under 12 over more than 2% of the frame); look at flagged frames once by eye, since dark fabric is fine; re-render real glitches in a fresh process with a slightly different sample count;
   - encode both versions with pipeline/mkvideo_png.py at 1080x1920 (final_voice.wav and final_voice_sfx.wav), with the grade (gamma above 1 brightens);
   - run qa.py and hh_metrics into a text file;
   - git add, commit and push out/bridge_pillar_underwater_long.mp4, out/bridge_pillar_underwater_long_voice_sfx.mp4, out/bridge_pillar_underwater_still.jpg and the metrics.
   Then arm ONE background waiter (run_in_background, timeout 7200000) that exits only when autopipe finishes or dies, and end your turn. Each time it fires: if autopipe is still running, re-arm the waiter at once with no other work. NEVER leave the waiter un-armed: an idle container sleeps and kills the render (it cost one session 15 hours). Keep each wake-up to 1-2 tool calls.
9. Deliver: rooms/bridge_pillar_underwater/REPORT.md (what you built, the shot list with times, final hh_metrics, render time, honest notes, and "Lessons for next time": one concrete line each). Commit and push, then send the coordinator one line: "PUSHED: <slug> long, metrics line".

PROGRESS CHECKPOINTS to push to claude/video-bridgepillar: progress/stills.jpg after step 3; the preview metrics and contact sheet after step 5; the step 7 files. Don't commit .render/ or files named *_preview*.mp4.

USAGE: all sessions share one account usage limit. Spend it on the craft (planning, previews, fixes, reviews), not on idle checking. While the final render runs, keep wake-ups minimal.

COORDINATOR NOTES (apply these on top of the plan)
- Read research/trends_dec29_2026_voiced.md for why this premise was chosen. Follow the plan's beat sheet. Where a beat doesn't read on a phone, improve how it is shot, and note any change in rooms/bridge_pillar_underwater/PLAN.md.
- Shared code: never change what an existing name in figure.py, music.py, animkit.py, camkit.py, polyhaven.py or kitprops.py means. Give every new pose, sound or helper the prefix bp_, or keep it inside rooms/bridge_pillar_underwater/project.py (preferred). Two sister sessions are building other videos and will be merged with yours.
- music.json: any MUSIC key replaces music.py's default MUSIC dict, so copy the whole default dict in before adding keys.
- BETTER THAN THE ORIGINAL (the owner's words: "replicate them but better"). The original proved the idea. We beat it on:
  - clarity: one idea per line, with the picture showing exactly that;
  - satisfaction: a crisp close-up and a sound for every mechanical step, plus a slow-motion money shot;
  - pace: something new every 1-2 s and no dead air;
  - look: brighter and cleaner, a smoother camera;
  - the ending: a payoff wide that could loop.
  Look at the style-target thumbnail only for the subject, and make ours prettier.
- Not a room: the owner asked for explainers like the ones they sent, so the "whole room" and "packed storage" rules don't apply here. Keep the clean, bright look: bright blue-green water, pale concrete, a white-blue sky, dusty blue steel and green banks. It must never be grey or murky.
- Water is the hard part.
  - River surface: a principled BSDF with low roughness and slight transmission, and gentle animated ripples (a displaced noise texture moving downstream).
  - X-ray section: a clean vertical cut where the water is a pale, transparent blue tint, so the riverbed layers show.
  - Keep render time sane with no caustics and transparent_bounces of 8.
- Line 4 (the pump-out) is the shareable moment. The water inside the ring drops in about 2 s while the river keeps flowing outside, shown in a high 3/4 view that sees both.
- Workers: hi-vis vests with no text or logos, at mid-distance; they are a scale reference, not the focus.
- THIS IS A NARRATED EXPLAINER: a voiceover carries the explanation, like the viral 3D explainer channels (research/trends_dec29_2026_voiced.md). Still NO on-screen text of any kind (no captions, labels or numbers). The voice explains, and the picture shows exactly what the voice is saying at that moment.
- VOICE FIRST. Do this before the animatic:
  - `pip install kokoro-onnx soundfile` (free and open-source; the models download from GitHub);
  - write rooms/bridge_pillar_underwater/voice.json from the plan's narration (voice am_michael, speed about 1.05, gap about 0.35 s);
  - run `python3 pipeline/voice.py make rooms/bridge_pillar_underwater`;
  - time every beat from voice_timing.json: each picture beat starts with its line (within about 0.2 s) and lasts until the next line.
  The video length is the voice length plus about 2 s for the final wide (aim for 38-46 s). If it's too long, tighten the wording, not the speed.
- Listen to the result in your head: short sentences, natural pauses. Re-run voice.py after any script change. Don't put a line on top of a big landing sound: duck or shift the sfx so the words stay clear.
- Audio: music.py writes music.wav and sfx_only.wav as usual, keeping the music calm and light under a voice. Then run `python3 pipeline/voice.py mix rooms/bridge_pillar_underwater`. It writes final_voice.wav (voice + music + sfx) and final_voice_sfx.wav (voice + sfx, no music). Encode with those two in place of music.wav and sfx_only.wav. The deliverables become out/bridge_pillar_underwater_long.mp4 (voice + music + sfx) and out/bridge_pillar_underwater_long_voice_sfx.mp4 (voice + sfx, no music), plus the still.
- Keep pipeline/voice.py's existing behaviour. If you need more, add an option with a NEW name.
- hh_metrics still applies, but an explainer may hold a little longer on a beat while the voice explains (calm up to about 2.2 s is fine if the camera keeps drifting).
- Explain with pictures as well:
  - x-ray cutaways that fade in smoothly;
  - a translucent "wrong way" ghost that fails and rewinds;
  - colour for temperature or flow (cool blue, warm amber; no numbers);
  - each part landing with its own sound.
- Outdoors (see rooms/container_home, rooms/house_around_tree and rooms/hillside_house, and their REPORT.md lessons):
  - use `world_hook(bpy, scene, world)` for a bright Poly Haven HDRI sky, and raise `scene.camera.data.clip_end` for distant geometry;
  - glass: single-surface panes, or a Fresnel mix of Transparent and Glossy, with transparent_bounces of 8 or more;
  - make dust, snow or dirt puffs from soft alpha cards, never volumes;
  - big Poly Haven trees (0.5-0.9 GB) can run out of memory, so prefer saplings scaled up, or the island_tree models.
- People:
  - keep people at mid-distance in 3/4 or rear views, with no frontal face close-ups;
  - never use straight T-pose arms, a hand over the face or arms over the head;
  - a straight arm only when the hand touches something;
  - check every pose in a Blender still.
- First movement: land something big, close to the lens, in the first 0.3 s.
- Black patches: run the black-patch scan on your Blender look-test stills.
- Containers restart during long renders. Make the final render resume from the frames on disk, and check the autopipe log after any fix pass (blender_render.py --frames takes a:b).
- Put a ramped-gamma lift for any dim seconds into the encode script from the start, and use crf 20-23.
- Render time: budget about 10-16 h.
- Walls must read white, not cream: hold the preview's warmth at 28-42.
- Render budget: this host takes about 50 s a frame with the kit. Keep the video at 38-46 s (set by the narration). Use 2 transparent bounces and at most one or two alpha plants.
- Keep each final file under 50 MB: encode at crf 19 if crf 17 is over.
- Time: the owner is waiting. Aim to reach the coordinator check (step 7) about 4 hours after you start, and push progress at every checkpoint. If the shared usage limit pauses you, you will be resumed, and pushed work is safe. Use one subagent at a time.
