You are one cloud session building a REALISM KIT for this repository's room-build videos. Work fully on your own; don't ask questions.

**Why.** The owner looked at our latest videos and called them "silly". Our renders look toy-like:
- the people are faceless mannequins;
- the furniture is plain boxes with flat colours;
- the props are simple shapes.

The reference channel's hits look like real interior renders, in the style of Coohom/Kujiale output:
- real wood grain, marble and stone, plaster, and fabric with a weave;
- soft daylight through windows with blinds;
- real-looking products: snack packets with colourful printed patterns, boxed goods, folded clothes, hanging T-shirts with prints, books with coloured spines;
- plants;
- people who read as people, for example a woman with dark hair in a purple top sitting at a desk.

Your kit is what the next 3 video sessions will build with. Quality matters, and so does speed: aim to finish in about 4 hours.

**Repository.** cgktd5856g-max/Home-Design is checked out at branch claude/new-session-h1qjkk. Commit and push only to your own branch, claude/video-realkit (create it from the checkout). Never force-push.

READ FIRST: production/LESSONS.md, HANDOFF.md (sections 4-6), pipeline/blender_render.py, pipeline/figure.py, pipeline/textures.py, and rooms/loft_hidden_closet/project.py (the room you will use for the look test).

SETUP: HANDOFF.md section 4 (numpy, scipy, opencv-python-headless; bpy 5.3.0 in /root/bpyenv). Also install scipy into /root/bpyenv.

TASKS
1. **Poly Haven assets.** Write pipeline/polyhaven.py. Poly Haven is CC0, and this environment now allows api.polyhaven.com and dl.polyhaven.org.
   - Search and list assets through the API (https://api.polyhaven.com/assets?t=models or ?t=textures, and /files/<id>).
   - Download a model (blend or gltf, 1k textures) or a texture set (diffuse, rough, normal; 1k or 2k) into /home/user/Home-Design/.render/assets/, with a cache. Never commit the assets.
   - Add Blender-side helpers so a project.py can:
     - place a Poly Haven model by id at a position, rotation and target size, animated like our other pieces (appear, drop, slide);
     - put a Poly Haven PBR texture on any of our boxes (floor boards, wood fronts, marble worktop, plaster walls, fabric), with real-world UV scale.
   - The code-renderer preview never sees the models: give each one a bounding-box proxy in the preview, so previews and metrics still work.
   - Record every asset id used in rooms/<slug>/CREDITS.md.
2. **People who look like people.** Add NEW figure kinds to pipeline/figure.py, for example 'woman', 'man', 'boy' and 'girl'.
   - Never change what an existing kind or pose means.
   - Give them human proportions and a smooth body: a head with a simple sculpted hair shape (long, bun or short), skin tone, and clothing as separate materials (top, trousers or skirt, shoes), with a fabric texture on the clothes.
   - Use the same pose and animation API (stand, walk, sit, reach and the rest), so the existing timelines just work.
   - No face details are needed, but at phone size it must read as a person in a 3D render, not a mannequin.
3. **Props with no readable text** (the owner's rule: no letters or numbers anywhere):
   - packaging with colourful abstract printed patterns (generated textures in pipeline/textures.py);
   - folded clothes and hanging T-shirts with fabric texture and abstract prints;
   - books with coloured spines and no letters;
   - jars with contents;
   - Poly Haven plants, food and kitchen items where they fit.
4. **Look test.** Re-render 3 stills from rooms/loft_hidden_closet at 540x960 in Blender with the kit: the filled closet, the loft with the boy, and the fold-down desk with the woman. Use:
   - Poly Haven floor, wood and fabric textures;
   - a few Poly Haven props;
   - the new people;
   - the kit's props.
   Keep the room otherwise the same, and put the change behind a switch (for example REALKIT=1), so the delivered video is untouched. Push rooms/realism_kit/before_after.jpg (old frame left, new frame right, for each still). Measure the seconds per frame at 720x1280 with the usual final settings (16 samples, adaptive 0.04, bounces 4,2,2): it must stay under about 45 s.
   REVIEW: a fresh reviewer subagent that has NOT seen your reasoning looks at before_after.jpg and the 6 reference descriptions above. Ask it: "On a phone, does the right side look like a real interior render from a top home-design channel, or still toy-like? List the 5 biggest gaps." Fix the top gaps and repeat once.
5. **Document.** Add a short "Realism kit" section to HANDOFF.md (how to use polyhaven.py, the new figure kinds and the props). Write rooms/realism_kit/REPORT.md, ending with "Lessons for next time", one concrete line each. Commit and push. Then send the coordinator one message (send_message, session_id "@parent"): "KIT READY: <branch>@<commit>, s/frame, reviewer score".

USAGE: all sessions share one account usage limit. Use one subagent at a time, keep briefs short, and don't re-read big files. If you hit a usage limit, stop; the coordinator will nudge you.
