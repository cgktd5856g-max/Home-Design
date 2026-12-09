<!-- id: L2 | one_line: The Teenager's Hidden Attic Room: a 16.8 m² white attic under a 45° roof (ridge 3.70 m, snow on 5 roof windows) builds around a teenager in heather lilac. One knee-wall bay of drawers swings 90° out into the room and she ducks into a bright den in the eaves. Her little brother then searches the bed drawer, the eaves drawer and at last a drawer in the secret bay itself, while she freezes 50 cm away on the other side. The gable cut-away mirror shot at 31.05-32.25 s (67-70%) is the cover still. 46.0 s, 17 stations (19 camera holds), 12 storage moments. Post Fri 1 Jan (fallback Mon 4 Jan). -->

## The Teenager's Hidden Attic Room

**Pitch**: An empty white attic, with snow on its roof windows and a floor hatch, builds into a 14-year-old's room: oak floor, drawers in both knee walls, a bed in the eaves and a stepped collection wall. In frame 1 a section of the west wall twitches open and snaps shut on a two-note latch: the wall has a secret. At 21 s the teen presses that edge, and a whole bay of drawers swings out like a door onto a bright den in the eaves. She ducks in and it swings shut. Then her little brother climbs up through the hatch and searches: the bed drawer, the eaves drawer, and at last a drawer in the secret bay itself. A gable cut-away then shows them pressed to the same panel from opposite sides, head to head.

**Post caption** (in the post, never on screen): "She's 14, he's 8, and the attic was empty. 16.8 m² under the roof and one wall that isn't a wall. Plan pinned. Would you let a 14-year-old have a room nobody can find? Send this to your little brother."
- Title for YouTube Shorts: "This Attic Gives a Teenager a Room Her Little Brother Can't Find".
- Pin three things:
  1. "Modelled and rendered from code: no AI video, no design app."
  2. The safety answer: the bay opens from inside with one push and has no lock, a damper closes it, there is a smoke alarm on the ridge, and the den window is escape-sized.
  3. The plan: room 3.9 × 4.3 m, 1.75 m knee walls, 3.7 m ridge; den 2.1 × 1.15 m, 1.45 m high at its tallest.

**Posting date**: Fri 1 Jan 2027. Fallback: Mon 4 Jan.
- Use the fallback if the slate's alternative moves #2 Same Bed's 15 s cut to Fri 1 Jan, or if #6 Pull One Book moves to mid-December.
- 4 Jan is also the first day of the trends file's "winter attic, snow on the roof window" window (4-25 Jan).

**Revision of 6 Dec** (independent critique: 6/10 as written). All 10 ranked fixes and the cut list are applied. Where I checked a point numerically and kept a different option, the decision is one line here:
- **Crouch-walk path.** The critique's path ((2.25, 0.90) at 22.05) puts her forward-leaning head and arms inside the swinging bay at 21.80-21.95 (FK every 0.01 s). The new path via (2.30, 1.30) and (2.02, 0.86), starting at 21.65, clears the bay by 8.3 cm and the wall by 7.6 cm.
- **Run stride is 1.5× the walk (0.63 m), not 1.3×.** A hip swing of ±38° on the brother's 0.60 m leg moves a planted foot 0.63-0.74 m per step, so a 0.55 m stride would slip. At 2.4 m/s he takes 3.8 steps a second.
- **The wardrobe (E1) leaves the search.** The critique's two stances, (5.15, 1.90) and (5.10, 1.15), are 0.75 m apart with at most 0.2 s between E2 closing and E1's tap, which is a 3.7 m/s sidestep. The rule of three becomes bed drawer, eaves drawer, then the secret bay's own drawer.
- **S12a pushes in from P(1.75, −2.30)** rather than pulling back from (1.70, −1.70). This avoids a reversal at the lock, and her feet and his entrance (he crosses the right edge at about 29.63) stay in frame. The critique's lock framing is kept exactly.
- **The peek has no body-turn look.** In FK, a yaw or spine_twist of 25-30° swings her head (0.42 m ahead of the waist) into the pilaster (0 cm). She cranes out in two stages instead.
- **The muffle is cut.** It was audio only. The headphones flying to her head carry the beat in both mixes, and music.py gets no new key.
- **No drawers in the den platform.** Its front sits 15 mm from the bay backs, so they could not open. The den's colour goes into 5 partition cubbies and 4 pillows, and the crate is the S15 opening (storage moment 12).
- **The desk chair becomes a round stool** that lands pulled out. A chair back would cross her legs as she sat. With a stool, she steps between the desk and the stool and sits back onto it.
- **Framing fixes.** All found by projecting every station:
  - S1 ends at yaw 220: with frame 1 at 201, W2's north cubbies left the frame while the books landed.
  - S8 starts at yaw 220: the free edge's top is then in frame at 20.25-21.15.
  - S9 starts at x 1.90: the ridge is then in frame.
  - S14 splits at 35.40: a single crane would tilt off the hatch while he hops down.
  - S17 starts at yaw 198: the gable window stays in frame.

**Build changes (render session, 6 Dec)**. Each one was found by a probe or a numeric check:
- **Sound logo is `att_latch`**, not `latch2`: the coordinator asked for the `att_` prefix on every new shared name.
- **E1 wardrobe rail and garments are lower** (rail z 1.14, x 5.69-6.16; garments 0.46-0.62 long, 0.10 apart). The roof-parallel top is at z 1.21 over x 6.10, so a rail at 1.50 would pierce it. The folded stacks sit on a short shelf at the low end (x 6.22-6.53).
- **The den book ledge moves up** to z 0.70 and 1.02: at 0.45 and 0.80 it ran through the propped pillows.
- **The skateboard deck is cut**: the north gable above rows 3-4 is behind the shelves, and higher up is the north window.
- **E2's false bottom is at z 0.70**, so the sweaters sit near the rim and read from the S4 camera.
- **The hook twitch is 18 degrees** (not 14): at 14 the free edge barely registered in the 1.62 s probe.
- **S9 opens closer**, P(1.85, -3.40, 1.45, 0, -4) to P(1.50, -2.20, 1.00, 2, -2), vfov 72 to 64: from -4.35 the den was a small figure in a frame that was 40% grey studio and plinth.
- **The peek's arms reach forward** (sh 105-115, elbows 70-80): with sh 60 and spine 65 her arm hung to the floor.
- **Light slot 22, an east-eaves fill** (a fill light, 4.0) over E1 and E2: the open wardrobe's cavity read black.

**Gate 1, round 1 (independent reviewer 5/10), changes**:
- **Frame 1 moves to P(2.95, 2.85, 0.45, 203, +9)**, 2.6 m from the secret bay, so the bay is about a third of the frame and the whole floor is the grey subfloor that the planks slam onto. The gable window is traded away for this. S1 now ends at P(3.30, 2.60, 1.35, 238, -8) on W2's books, and S17 still lands exactly on F1, so the loop holds.
- **The twitch moves to 0.40-0.82 s (20 degrees)**; the latch is at 0.81 s.
- **The wow is shot telephoto, on the slab's centre line**: S12a P(1.80, -3.60, 1.05, 358, -1) to P(1.611, -3.20, 1.00, 0, 0) at vfov 44 to 42, then the lock creeps 0.30 m to y -2.90 (vfov 40). The narrow lens stops her looking twice his size.
- **The brother is a deeper peach**, `att_peach` (226, 176, 150), so he separates from the white shell.
- **The studio box glows a little** (emission 0.62), so no grey wedge sits behind the section shots.
- **S2 looks down into the drawers** from z 1.8 at pitch -36; every W3 and W4 drawer stays open until 5.45-5.90.
- **S4 looks down into E1 and E2** from z 1.8.
- **S7 sits off the pedestal corner**, looking north-west, so the teen and the bumping hatch lid share the frame. Her swivel turns east and over her left shoulder (yaw 115, spine twist 40), toward the hatch.
- **The cameras move more**: S5's crane is bigger, S10 is lower and closer to the brother, S14a starts 0.75 m further back, S16 pulls back to show the peek whole, and S17 starts high over the bed and cranes down into F1.

---

## 1. Why it should work

**The evidence** (research/trends_dec2026.md):
- [measured] **The household premise is the strongest lever in renders.**
  - In the 60-day render sample, titles naming who lives there have a median of 764K (n=28), against 106K (n=69).
  - They are higher in 7 of 10 channels: Dreamy Interior 3.2x, Flopperap 11.4x, Factz Findz 3.0x, Minimal space designs 26x, HomeCraft 5.6x.
  - [inference] Our caption names her age and his, and the title names the teenager.
- [measured] **The single biggest render in the sample is a teenager's room**: "This Bedroom Renovation Gives A Teenager His Own Private World", with 24.8M views and 824K likes. The virality judge puts the median for teen titles at 2.6M.
- [measured] **Secret rooms beat the same channel's other titles in 7 of 7 explainer channels.**
  - Examples: The Gmod Player 6.95M against 186K; Wait, How? 1.75M against 31K.
  - Relevant hits:
    - "How an Attic Becomes a Secret Room": 16.5M at 916K/day;
    - "How a Dresser Becomes a Lil Bro Proof Fortress": 8.8M in 7 days;
    - a real attic playroom: 15.7M.
- [measured, then inference] **The combination is an open lane.** The trends file says, quote: "Nobody combines the two... A clean, bright, physically buildable whole-room build with a hidden den, told as hide-and-seek with no words, is an open lane for us." This video is that sentence.
- [measured] **The room type fits.** Bedrooms and kids' rooms are 17 of the top 20 render makeovers.
- [measured] **The look fits.** The top 20 renders have warmth 41 against 28 and saturation 0.29 against 0.21. Warmth here comes from oak, birch and the sun; saturation comes from the filled storage.
- [judgement] **One accent: heather lilac**, worn by the teen and repeated on three den textiles.
  - It is cool against the brother's warm peach, so the two-shot separates even at thumbnail size.
  - It is light (luminance about 160), so close-ups stay bright.
  - It reads as a teen's room, and it stays distinct from L3's aqua on the profile grid.
- [measured, then inference] **Sizes in titles did not help** (n=9, 81K against 153K), so the size sits mid-caption, after the household.
- [measured, then inference] **The timing.**
  - "Secret room" titles are crowding: 55 in 35 days from 29 channels, and 19 of those channels never passed 1M.
  - Saturation is expected mid-to-late January. 1 Jan lands 2-3 weeks before that.
  - It also sits in the trends file's windows for sibling hideouts (19 Dec-4 Jan) and teen and kids' rooms (27 Dec-20 Jan).
- [judges] The wordless judge scored this concept 9, the highest of the eight: "the strongest wordless device in the set: we know where the teen is and the brother doesn't". The virality judge also scored it 9. The production judge scored it 5 for a complex, dark shell, and this plan is built around that score (see Risks).

**How it stands apart from the 20 scheduled posts** (research/top10_ideas.md):
- **Nothing on the slate has a sloped room, a roof window or a floor hatch.** Frame 1 is the only attic in the feed.
- **Two scheduled posts have hidden spaces.**
  - #6 Pull One Book (6/11 Jan) has a kids' loft whose bookcase slides open.
  - #7 Not One Handle (9/14 Jan) has a flush door into a walk-in.
  - Neither has a hider and a seeker, and neither is an attic. 1 Jan keeps us 5 days ahead of #6.
- **#1's wardrobe pivots on a post as a room divider.** Ours is a knee-wall bay of drawers that swings into the room, and the story belongs to the person behind it.
- **Different camera grammar.** It is the first video that uses gable cut-away shots: three section views of the same house.
- **Spacing from the sibling attic idea.** If the F4 tree-stair attic is also made, post the two at least 2 weeks apart. F4 is wonder; this is sibling suspense.

---

## 2. The story told with no words

| Beat | Time (s) | What must be understood | How it reads on a muted phone |
|---|---|---|---|
| Hook | 0.0-2.0 | "This attic has a secret." | Frame 1 is an empty white attic seen from low down, with the snowy gable window and its peak fully in frame. Planks slap down from 0.25 s. At 1.50 s a section of the west wall pops open 14°: its free edge jumps out about 50 px and its end face glows cool. It holds, then snaps shut on a two-note latch (TOK on 2.00). |
| Whole-room build | 2.0-14.6 | "It's a packed, bright teen room." | Books, tees, games, yarn, a desk, a pull-out wardrobe, a sweater drawer, a bed and its drawers all land and fill in colour. A new angle every 2.6 s. |
| She arrives | 14.9-17.5 | "It's hers." | The floor hatch flips open and a box flies up out of it and thuds down. A teen in lilac (hair in a bun) climbs up after it. As she walks to her desk, the box unpacks itself onto the stepped collection wall. |
| The threat | 17.8-20.25 | "Someone's coming." | She sits sketching at the desk, facing us. Behind her the hatch lid bumps up 12°, then 25°, with light under it. She swivels her whole body round on the stool toward it, then jumps up and leaves. |
| The secret | 20.25-23.0 | "The wall is a door." | Seen from high above, she presses that edge and the whole bay of drawers swings 90° into the room (1.3 s). Light floods the floor, and she crouches and scuttles into the eaves. |
| The hideout | 23.0-24.7 | "There's a whole room in there, and someone's coming." | Hard cut to a wide gable cut-away: the west half of the house, eaves to ridge. The camera pushes in as the bay closes. She sits in a bright, colourful den under the roof, with its own window, and opens her sketchbook. Far behind her, the hatch lid swings open and she freezes. |
| The search | 24.7-29.05 | "He's looking for her." | A small figure (1.15 m, peach) scrambles up out of the hatch and turns his whole body toward the west wall. Then he pulls the bed drawer slowly and the eaves drawer faster. Then he runs west. |
| **The wow** | 29.05-32.35 | "He's right there. She's right there." | Cut-away again, pushing in. He runs up to the secret bay and yanks a drawer in it: socks, and a coiled sock springs out. She clamps a hand over her mouth. He shuts it, then presses his ear and palm to the drawer fronts. On the other side of the same 32 cm panel, she presses her palm to it and leans her head against it, at the same height. The drums drop out, and the camera creeps in on the panel's centre line. |
| Release | 32.35-35.35 | "He gave up." | He shrugs (bwomp), jogs to the hatch and hops down, and the lid thuds shut. |
| Payoff | 35.4-37.1 | "Her world lights up." | The LEDs light up in sequence as the camera cranes up: collection shelves row by row, the purlins, the ridge and the lamps. |
| Her world | 37.1-39.9 | "This is why she hides." | Den close-up from the cut-away. She exhales. As her arms rise, the headphones fly off their hook onto her head. A snack crate pops open, and a pack arcs into her lap. |
| Coast clear | 39.9-42.4 | "Is he gone?" | The bay cracks open 40°. Her head and shoulders lean out into the gap, then crane further, then pull back. It shuts on the latch logo. |
| Loop | 42.7-46.0 | Back to frame 1 | A slow drift down into the exact frame-1 pose, with the room full and lit. The bay twitches 8° once more just before the loop. |

**The wow, and why people send it**:
- **The mirror frame (31.05-32.25 s) tells the whole video in one still.**
  - Two figures lean into the same white panel from opposite sides. Their palms are at 0.97 m and their heads at 1.00 m.
  - One room is bright and cool, the other warm and wooden.
  - Lilac against peach separates them even at thumbnail size.
  - The wordless judge: without the matched pose they read as "two people in a dollhouse", with it they read as "nearly caught".
- **Rewatch.** The twitch in frame 1 and the bay's glowing edge in every face-on shot (S2, S13, S16) send people back to find the door. "Where is the door?" is the comment the virality judge asks us to watch for. The coiled sock is the near-miss they replay.
- **Comment.** "Would you let a 14-year-old have a room nobody can find?" splits parents from teens. The safety answer is pinned, which keeps the argument friendly.
- **Send.** Every viewer with a sibling knows both roles. The caption asks for it: "Send this to your little brother."

---

## 3. The room, exactly

Axes: x east, y north, z up, in metres. The floor's top face is z = 0. The room is 3.90 × 4.30 m between the knee walls (16.8 m² of floor), and the whole attic is 7.40 × 4.30 m.

### 3.1 Shell
- **Roof.** A symmetric 45° pitch.
  - The roof undersides are z = x on the west and z = 7.40 − x on the east, meeting at the ridge (x 3.70, z 3.70).
  - Slope coordinates: u runs up the slope from the eaves line, w along the outward normal (w = 0 is the underside, w < 0 hangs into the room), and y runs along the ridge.
  - On the west, x = √½ (u − w) and z = √½ (u + w). The east is the 180° rotation about the vertical line (3.70, 2.15), never a mirror (see 3.9).
- **Roof slabs**, both slopes, y −0.20 to 4.50.
  - Three layers separated by 0.5 mm gaps:
    - lining: w 0 to 0.0195, white (247,246,243);
    - core: w 0.020 to 0.2195, pale section grey (214,216,220);
    - snow: w 0.220 to 0.300, (250,251,253).
  - Each slab ends at the ridge with a vertical cut, at x 3.69975 on the west and 3.70025 on the east.
  - The slab is built as prism_y pieces per u-band, leaving gaps for the windows (3.9).
  - The south overhang (y −0.20 to −0.0005) is a separate piece in the section group.
- **Knee walls** are at x 1.75 (west) and x 5.65 (east), 1.75 m high (the roof meets them at z 1.75).
  - A seated teen fits behind the west wall: the den's ceiling is z = x, so it is 1.14 m at her seat and 1.45 m at the bay backs.
- **Gables**, made with prism_y.
  - South: y −0.20 to −0.0005. North: y 4.3005 to 4.50.
  - Their outline is the triangle under the roof underside, lowered 0.7 mm so it never touches the slab: z ≤ min(x, 7.40 − x) − 0.0007 and z ≥ −0.025 (standing 0.5 mm above the floor slab's strip).
  - White (244,243,240).
- **Header wedge** over the west bays: prism_y with polygon (1.4505,1.4005) (1.7495,1.4005) (1.7495,1.7488) (1.4505,1.4498), over y 0.0005 to 4.2995, white.
- **East knee wall**: a white panel at x 5.6505-5.67, z 0.0005-1.7495, built in pieces around the openings for E1, E2, the niche and E3. Its units' fronts sit flush in those openings, at x 5.628-5.65.
- **Floor**.
  - Structural slab: z −0.30 to −0.0255, pale grey (226,228,231), x 0-7.40, in three pieces. The south strip (y −0.20 to −0.0005) is in the section group, the main slab runs y 0-4.30, and the north strip y 4.3005-4.50.
  - Subfloor sheet: z −0.025 to −0.0205, x 1.7725-5.6275, y 0.0005-4.2995 with the hatch hole, mid grey (128,128,131). This is the darker ground the planks land on (LESSONS: make the hook register).
  - East eaves floor sheet: white, x 5.628-7.3995, y 0.0005-4.2995, z −0.0205 to −0.0005, for the units' rails.
  - Planks: z −0.02 to 0, x 1.7725-5.6275, pale oak, alternating (218,196,164) and (206,182,148), 0.18 m wide and running east-west, butted with 0.5 mm gaps. The floor has a hole for the hatch at x 3.35-4.05, y 3.15-4.25.
  - Plank bands:
    - A band present at t = 0 (the floor nearest the frame-1 camera): y 3.15-4.2995, around the hatch.
    - Six bands that land near to far: y 2.60-3.15, 2.05-2.60, 1.50-2.05, 0.95-1.50, 0.40-0.95 and 0.0005-0.40.
- **Lower storey**: a pale block (226,228,231), x 0-7.40, y 0-4.30, z −2.70 to −0.3005, in four pieces around a white hatch shaft (x 3.35-4.05, y 3.15-4.25). The shaft has a light at its foot (slot 11).
- **Ladder** (oak) in the shaft.
  - Rails at x 3.52 and 3.88 run from (y 3.17, z −0.03), just under the closed lid, down to (y 3.90, z −2.70). Rungs are 0.28 m apart.
  - Climbers face south, 0.20 m north of the rails: root y = 3.37 + 0.27·d, where d is the depth of their feet below the floor.
  - They step off onto the floor at (3.70, 2.95).
- **Hatch lid** (oak): x 3.353-4.047, y 3.153-4.247, z −0.025 to −0.0005 (0.5 mm under the plank tops, so it looks flush but is not coplanar).
- **Ridge beam**, oak: x 3.63-3.77, z 3.48-3.6245.
  - It runs y 0.0005-4.2995, between the gables, never into them (LESSONS: overlapping volumes render black dots).
  - Its top corners sit 5.5 mm below both slab undersides.
  - It carries a white smoke-alarm disc (r 0.06) at y 2.15 and an LED strip underneath (slot 16).
- **Purlins**, oak, made with slope_box: w −0.14 to −0.0005, over y 0.0005 to 4.2995.
  - P1 at u 2.75-2.87 (z about 2.0), on both slopes.
  - P2 at u 4.68-4.80 (z about 3.35), on both slopes.
  - Each has an LED strip on its underside (w −0.142 to −0.1405, emissive when on; slots 12-15).
- **Roof windows**: holes through all three slab layers (no glass), lined with white reveal boards 15 mm thick.
  - West: W-R1 at y 0.55-1.30 and W-R2 at y 2.60-3.35, both u 3.25-4.24 (z 2.30-3.00).
  - East: E-R1 and E-R2 at the same y and u.
  - Den window: W-D on the west slope, y 1.25-1.95, u 1.131-1.838 (z 0.80-1.30).
  - Each has a soft snow drift along its lower outside edge: a squashed ellipsoid 0.10 tall and 0.18 deep, the length of the window, (250,251,253).
  - Above each hole, at w 0.55, sits an emissive sky panel mesh (232,240,250). It is visible only through the hole in room shots, and hidden in the section stations, where it would float above the snow.
- **Gable windows**.
  - South: x 3.25-4.15, z 0.90-2.40, with a white sill board. Behind it, at y −1.60 and behind the sun emitter, stands an overexposed soft sky: a near-white gradient (250,251,253) to (228,236,246) with one faint, low, snowy horizon line. It is procedural and textless, with no hills and no trees.
  - North: x 3.45-3.95, z 2.00-2.80, with the same kind of sky card at y 5.60 (backdrop_n).
- **Studio box**: pale grey (236,237,239), matte, x −3.0 to 10.4, y −4.5 to 8.0, z −3.0 to 6.5. It is needed for the section views (LESSONS: surround cut-aways with a pale ground).

### 3.2 West knee wall (looks like one plain white wall at frame 1)
White flush lacquer fronts (244,243,240) with 5 mm reveals and no handles. The drawer fronts have a finger lip on their top edge. Carcass x 1.45-1.75, backs birch (232,220,200). The pieces, south to north:
- **Filler**: x 1.45-1.772, y 0.0005-0.0695.
- **W1, the secret bay.**
  - Carcass: x 1.45-1.75, y 0.07-1.012, z 0.0005-1.40.
  - Fronts: x 1.752-1.772, y 0.075-1.062. The fronts overhang the carcass end by 5 cm, like a chamfer, so the swing clears the pilaster.
  - Four drawers, d1 to d4, with fronts at z 0.06-0.39, 0.40-0.73, 0.74-1.07 and 1.08-1.40. d2 holds socks and slides +x by 0.22 (front out to x 1.992).
  - Birch back, carrying a headphones hook at (1.44, 0.35, 1.18) on the den side.
  - Hinge: a vertical axis at (1.772, 0.07), the front-south corner. It swings 90° clockwise seen from above.
  - Open, it fills x 1.777-2.7675 and y 0.07-0.392, with its drawer fronts facing south.
  - **Channel card (the hook's glow)**: an emissive card w1_card, cool white (200,225,255), on the pilaster's south face at x 1.46-1.74, y 1.0695, z 0.10-1.35, facing −y. It is always on.
    - When the bay twitches 14° in frame 1, the bay's exposed north end face is lit by it and glows cool. It is about 68 × 330 px at 720 wide, facing the camera (cos 0.92).
    - Start its strength at the LED strips' level and tune it in P2.
  - **Hairline**: one emissive strip w1_hairline, (200,225,255), at x 1.7695-1.770, y 1.063-1.069, z 0.06-1.38, inside the 8 mm reveal.
    - It is visible only while W1's angle is under 0.5° either way (the 8 mm press is −0.46°).
    - It reads in the face-on shots (S2, S13, S16) and stays faint in frame 1. The hook does not depend on it, and there is no fallback chain.
- **Pilaster**: x 1.45-1.772, y 1.07-1.12.
- **W2, open book cubbies**: y 1.12-2.12, 3 × 3 cubbies.
  - Rows: z 0.04-0.46, 0.48-0.92 and 0.94-1.38.
  - Columns: y 1.13-1.45, 1.46-1.78 and 1.79-2.11.
  - The birch back carries the den's book ledge.
- **Pilaster**: y 2.12-2.17.
- **W3, drawers**, y 2.17-3.17. Four drawers with the same z split as W1; d1 to d3 slide +x 0.22.
- **Pilaster**: y 3.17-3.22.
- **W4, drawers**, y 3.22-3.92, with the same z split; d2 and d3 slide +x 0.22.
- **Filler**: y 3.92-4.2995.

### 3.3 The den (behind W1 and W2, in the west eaves)
It is fully furnished from t = 0, hidden behind W1, and revealed at 21.15 and 23.00 (storage moment 10).
- **Space**: x 0.30-1.45, y 0.0005-2.10. A white upstand at x 0.30-0.32 (z 0-0.30) closes the low edge. The den is 1.45 m high at the bay backs.
- **Floor sheet**: white, x 0.3205-1.7720, y 0.0005-4.2995, z −0.0205 to −0.0005, under the den and all the west bays. The bays stand on it at z 0.0005, and W1 swings 0.5 mm above the planks.
- **Lining**: all white. Roof lining (247,246,243); upstand, header and partition (244,243,240).
- **Partition**: prism_y at y 2.10-2.12, polygon (0.3205,0) (1.4495,0) (1.4495,1.4488) (0.3205,0.3198), with 5 cubby openings.
- **Partition cubbies** (the den's colour), white-lined boxes recessed north into the empty eaves behind W3, at y 2.12-2.38:
  - Columns: c1 x 0.64-0.88, c2 x 0.90-1.14, c3 x 1.16-1.40.
  - Rows: r1 z 0.27-0.55 and r2 z 0.57-0.85. c1 has r1 only (the roof is at 0.64 there).
  - Each top stays at least 2 cm under the roof, z < x − 0.02.
  - Contents:
    - c1r1: yarn balls in mustard and rose;
    - c2r1: a round mint plush;
    - c2r2: books in slate, sky and terracotta;
    - c3r1: a sky plush;
    - c3r2: yarn in sage, plus two books in mustard and white.
  - All are original shapes with no text.
- **Platform**: birch (232,220,200), x 0.55-1.435, y 0.03-2.09, z 0-0.25.
- **Seat cushion**: pale grey (226,227,229), x 0.95-1.43, y 0.05-2.07, z 0.25-0.33, rounded (rbox r 0.02). Her lilac figure stands clear of it.
- **Pillows** (rbox 0.30 × 0.12 × 0.22, r 0.04), propped against the bay backs at x 1.28-1.40:
  - sky (150,190,222) behind her back, at y 0.86-1.08;
  - mint (164,206,190) at y 1.15-1.37;
  - mustard (226,182,74) at y 1.45-1.67;
  - the lilac den pillow (172,158,198) at y 1.78-2.00, away from her figure.
- **Den panel**: an emissive light panel on the slope at u 0.45-1.05 (x and z about 0.32-0.74), y 0.12-1.12, w −0.012 to −0.006, neutral white (246,246,246). It is on from t = 0 (light slot 7).
  - It lights the platform, the crate and her legs. It sits out of frame in S12 and S15 (x −5 px in S15), so it never blows out her head.
- **Den fill**: a light strip at x 1.44, y 0.10-2.05, z 1.30-1.40, facing −x. Slot 8, a fill light.
- **Den window**: W-D, with snow and its own sky light (slot 6).
- **Book ledge** on W2's back: x 1.33-1.448, y 1.15-2.05, shelves at z 0.45 and 0.80, with 14 books in colour.
- **Headphones** on the hook (1.44, 0.35, 1.18). Matte light-grey band, lilac ear cups (172,158,198).
  - They are parented to W1's transform until 37.75.
  - They then fly to her head (37.75-38.00, an eased arc) and are parented to her head after that.
- **Snack crate**, birch: x 0.68-0.90, y 0.15-0.35, z 0.25-0.40, on the bare platform.
  - Its lid is hinged on the south edge (an axis along x at y 0.15, z 0.40) and flips 90° toward the camera. Open, its top is at z 0.62.
  - Clearances: the den panel's surface at x 0.68 is at z 0.663, so 4 cm. The teen's feet (x ≥ 0.984) are 8 cm away.
  - Inside: three plain pillow packs, mustard (226,182,74), rose (224,150,156) and mint (164,206,190), with no print.
- **Sketchbook**: 0.21 × 0.15 m, sage cover (150,178,142), blank white pages.
  - When she carries it, it is parented to her left hand. On her lap, it is parented to her pelvis.

### 3.4 East wall
- **E1, pull-out wardrobe**, on floor rails.
  - A prism_y over y 0.12-0.82 with the profile (5.65,0.02) (6.55,0.02) (6.55,0.78) (5.65,1.68). Its top runs parallel to the roof, 7 cm below it.
  - Front: x 5.628-5.65, white, 1.68 tall.
  - Rolls −x 0.85, so the front reaches x 4.778.
  - Contents:
    - a matte metal rail along x at z 1.50;
    - 5 short garments hanging parallel to the front, 0.12 m apart, 0.55-0.80 m long: sage, sky (150,190,222), rose, mustard and denim (84,110,150);
    - folded stacks on a shelf at z 0.45: sky, white and charcoal (70,72,78);
    - two pairs of plain shoes on the base.
- **Filler**: y 0.82-0.95.
- **E2, eaves drawer**: a box at x 5.65-6.45, y 0.95-1.60, z 0.03-0.88. It rolls −x 0.78 (front to x 4.848) on a push latch, so a tap springs it out.
  - It holds 9 folded sweaters in a 3 × 3 grid: terracotta (196,112,88), slate blue (98,124,158), sage, mustard, rose, sky, denim, white and mint.
- **Niche** above E2: x 5.65-5.80, y 0.98-1.57, z 1.00-1.55, lined white. It holds a plant, a plain fabric speaker (pale grey) and a small globe lamp (slot 21).
- **Free strip**: y 1.60-2.20, where the brother stands at E2. Standing at (5.30, 1.90), his body spans y 1.74-2.02: 14 cm to E2 and 18 cm to the bed.
- **Bed**: x 4.60-5.60, y 2.20-4.10.
  - Oak platform 0.36 m high, mattress top 0.54, white duvet, two white pillows, and the lilac throw (172,158,198) folded across the foot.
  - Under-bed drawers facing west, z 0.03-0.33:
    - A: y 2.30-3.15, travels 0.50 (front to x 4.10). Holds blankets (sky, mint) and three round plush shapes in mint, rose and mustard, all original and textless.
    - B: y 3.20-4.05, travels 0.40 (front to x 4.20). Holds four pairs of logo-free shoes (white, charcoal, sage, terracotta).
- **Headboard cubbies**: x 4.60-5.65, y 4.10-4.2995, z 0-1.10. Three open cubbies with books and a plant, and a lamp on top (slot 18).
- **E3, cubbies** recessed in the knee wall above the bed: x 5.65-5.82, y 2.30-4.00, z 0.80-1.40. Five cubbies, 0.32 m wide, with books, plush and a small plant.
- **Cavity sleeves**: white liners behind E1 and E2, so an open slot is white, not black.

### 3.5 South: the desk under the gable window
- **Desk**: oak, x 2.90-4.50, y 0.0005-0.60, top at z 0.72-0.75. Knee space x 2.90-4.06.
- **Pedestal**: x 4.06-4.50, white. Two drawers slide +y 0.38 (fronts out to y 0.98): d1 holds pens and pads, d2 holds craft-paper rolls.
- **Pegboard**: x 2.94-3.21, y 0.0005-0.02, z 1.00-1.85, white. Items: a tape roll, a pencil cup, a small basket and scissors in matte metal.
- **Desk lamp**: a clamp lamp at (2.98, 0.20), head at z 1.18, white (slot 17).
- **On the desk**: a closed laptop (pale grey) at (3.65, 0.30), a plant at (4.00, 0.15), and the sketchbook at (3.55, 0.45).
- **Stool**: a white round stool, r 0.20, seat 0.46.
  - It lands at 7.00 already pulled out, centred at (3.55, 1.10) (y 0.90-1.30), and never moves.
  - She stands between the desk and the stool (body y 0.57-0.85: 3 cm to the desk edge, 5 cm to the stool) and sits back onto it.
- **Rug**: pale grey (222,224,226), x 2.40-4.40, y 1.40-2.90.

### 3.6 North: hatch and collection wall
- **Hatch** (3.1).
- **Lid**: hinged on an axis along x at y 4.25, z 0. Open, it stands at 88° on a stay arm, over y 4.21-4.275 and z 0-1.10.
  - Never take it past 90°: at 95° its top edge would reach y 4.35, inside the north gable (y ≥ 4.3005).
- **Collection wall**: x 1.80-3.30, y 4.02-4.2995, white. Eight stepped shelves, 0.35 m apart.
  - Rows 1-4 at z 0.30, 0.65, 1.00 and 1.35 start at x 1.80.
  - Rows 5-8 at z 1.70, 2.05, 2.40 and 2.75 start at x 2.05, 2.40, 2.75 and 3.10, so each row clears the roof.
  - Each row has an LED strip under its front edge (emissive mesh, plus slots 19-20).
  - A blank skateboard deck (slate-blue top, oak edge) hangs on the gable above rows 3-4.
  - Under row 1 (z 0-0.28), a slot at x 2.60-3.10 takes the teen's empty box.
  - The 16 items she unpacks:
    - small ceramics (mint, rose and sky);
    - two plain vinyl sleeves (mustard and sky);
    - an instant camera in matte grey;
    - three small plants;
    - two logo-free sneakers (white, sage);
    - a stack of comics with plain coloured covers;
    - four plush or clay shapes (original, faceless).

### 3.7 Moving parts: travel, sweep and clearances (top view checked numerically)

| Part | Pivot or rail | Travel, ease | Swept area | Clearances (checked) | Times (s) |
|---|---|---|---|---|---|
| **W1 secret bay** | Vertical hinge at (1.772, 0.07) | 90° clockwise, smootherstep, 1.5° overshoot settling over 0.15 s. Press: −0.46° (free edge 8 mm in) | Quarter disc r ≤ 0.9955 (the carcass's far back corner), x 1.45-2.7675, y 0.07-1.0655 | Pilaster (y ≥ 1.07): 4.5 mm. Desk (x ≥ 2.90): 13 cm. Den platform (x ≤ 1.435): 15 mm. Teen seated: 13 mm (att_den_sit) and 12 mm (att_hide). Gable (y 0): 7 cm. Her crouch-walk: ≥ 8.3 cm (FK every 0.01 s) | Twitch: open 1.50-1.62 (14°), hold to 1.82, shut 1.82-1.92. Press 20.88-20.98. Open 21.15-22.45. Close 23.05-23.75. Peek: open 40.10-40.50 (40°), close 41.65-42.05. Final twitch 45.20-45.45 (8°) |
| W1 d2 | +x rail | 0.22, out with ease-out cubic, in with smooth | x 1.772-1.992, y 0.09-1.05, z 0.40-0.73 | Brother's body front at x ≥ 2.08: 9 cm | Out 30.00-30.20, in 30.62-30.75 |
| W3 and W4 drawers | +x rails | 0.22 each | x ≤ 1.992 | Nothing in that strip during S2 | 3.35-5.75 |
| E1 wardrobe | −x floor rails | 0.85, ease-out with a settle bump | x 4.778-5.65, y 0.12-0.82 | Desk east end (x 4.50): 27.8 cm. Not searched | Out 9.15-9.75, in 11.30-11.50 |
| E2 eaves drawer | −x rails, push latch | 0.78 | x 4.848-5.65, y 0.95-1.60 | Brother at (5.30, 1.90): body y 1.74-2.02, so 14 cm to E2 and 18 cm to the bed. His tapping hand is back by 27.84, before E2 moves | Out 10.05-10.50, in 11.45-11.625; out 27.84-28.05, in 28.15-28.30 |
| Under-bed A | −x | 0.50 | x 4.10-4.60, y 2.30-3.15 | Brother crouched at (3.78, 2.72), body x ≤ 3.96: 14 cm | 13.20-13.70 / 14.375; 26.10-26.50 / 26.80-26.95 |
| Under-bed B | −x | 0.40 | x 4.20-4.60, y 3.20-4.05 | Hatch edge (x 4.05): 15 cm (B is shut whenever the lid moves) | 13.40-13.85 / 14.50 |
| Pedestal d1, d2 | +y | 0.38 | x 4.06-4.50, y 0.60-0.98 | Stool (x ≤ 3.75): 31 cm | 7.60-8.625 |
| Stool | None | Lands pulled out at 7.00 | x 3.35-3.75, y 0.90-1.30 | Teen standing at (3.55, 0.75): 5 cm. Teen stepping off at (3.15, 0.85): 7 cm. Brother's run: ≥ 14 cm | Lands 7.00 |
| Hatch lid | Axis along x at y 4.25, z 0 | 88° on a stay, smooth. Bumps of 12° and 25° (edge up 0.23 m and 0.46 m), each down again in 0.15 s | x 3.353-4.047, y 3.15-4.275, z 0-1.10 | Collection wall (x ≤ 3.30): 5 cm. Headboard (x ≥ 4.60) and drawer B (x ≥ 4.20): 15 cm. North gable: 2.5 cm. It moves only while no climber is above the hole | Open 14.95-15.15, shut 17.00-17.25. Bumps 19.375, 19.75. Open 24.15-24.45, shut 35.15-35.35 |
| Crate lid | Axis along x at y 0.15, z 0.40 | 90°, ease-out back | y 0.15-0.37, z 0.40-0.62 | Den panel at x 0.68: 4 cm. Teen's feet: 8 cm | 38.25 |
| Ridge beam, purlins | Slide south along y | 3.5 m and 3.0 m, ease-out cubic with a settle | Their own final volume, extended north | Nothing under them during 0.30-1.50 | 0.30-1.00; 1.125-1.50 |

**The W1 swing, step by step** (smootherstep s(u) = 6u⁵ − 15u⁴ + 10u³, with u = (t − 21.15) / 1.30):
- **The press.** She presses from (2.431, 1.275), 1.373 m from the hinge, so her body is 12 cm outside the sweep. Her arm is withdrawn by 21.12, before the bay starts moving.
- **The wait.** She steps back to (2.60, 1.65) (r 1.78) by 21.35 and crouches by 21.65.
- **The crouch-walk.** 21.65-22.60 via (2.30, 1.30) at 21.94 and (2.02, 0.86) at 22.27, to (1.50, 0.76).
  - The keys are timed by length, so the speed is constant at 1.59 m/s, with 0.12 s ramps at the two ends only.
  - Checked with FK every 0.01 s, using the leaning body with its head and arms ahead of the feet:
    - at least 8.3 cm from the bay (closest at 22.20, θ 85°);
    - at least 7.6 cm from the pilaster and W2's fronts.
- **Sitting down.** 22.60-22.95: she steps up onto the platform and sits, mostly hidden behind the header.
- **Closing.** At 23.05 she is seated at x ≤ 1.437. The returning carcass's minimum x is 1.45.

### 3.8 Materials and palette
- **Shell**: walls and fronts (244,243,240); roof lining (247,246,243); section core (214,216,220); snow (250,251,253); studio (236,237,239).
- **Wood**:
  - oak (212,184,146), via `wood_mats('oak', ...)` with grain along the longest side;
  - floor oak (218,196,164) and (206,182,148);
  - birch (232,220,200).
- **Accent, heather lilac**: the teen's figure material `fig_lilac` (166,152,192), rough 0.5, and her bun. The throw, the headphone cups and one den pillow are (172,158,198). Lilac is never used in storage.
- **Brother**: `fig_child` (238,214,196), soft peach.
- **Storage colours**:
  - mustard (226,182,74), sage (150,178,142), mint (164,206,190), slate blue (98,124,158), sky (150,190,222);
  - terracotta (196,112,88), rose (224,150,156), denim (84,110,150);
  - white (240,238,234), charcoal (70,72,78).
- **Den**: pale-grey cushion (226,227,229), and pillows in sky, mint, mustard and lilac.
- **Glows**: the channel card and hairline (200,225,255), and the den panel neutral (246,246,246).
- **Metal**: matte light grey (200,202,206), rough 0.45 (LESSONS).
- **No text anywhere**: book spines are plain colour blocks, and vinyl sleeves, game boxes, packs and the speaker are blank.
- **No cream or orange**: lamps are near neutral (150,140,124: red over blue 1.21), and the shell is white and pale grey.

### 3.9 Build helpers (new code in the room's project.py; nothing shared changes)
```python
SQ, XE, L = math.sqrt(0.5), 7.40, 4.30

def prism_y(poly, y0, y1):
    """Convex polygon [(x, z), ...], counter-clockwise looking north (x right, z up), extruded y0..y1.
    Returns roomkit (P, N) with outward winding (caps face -y / +y, sides outward)."""
    P, N = [], []
    def tri(a, b, c):
        n = np.cross(np.subtract(b, a), np.subtract(c, a)); n = n / np.linalg.norm(n)
        P.append((a, b, c)); N.append((n, n, n))
    v0 = [(x, y0, z) for x, z in poly]; v1 = [(x, y1, z) for x, z in poly]; k = len(poly)
    for i in range(1, k - 1):
        tri(v0[0], v0[i], v0[i + 1]); tri(v1[0], v1[i + 1], v1[i])
    for i in range(k):
        j = (i + 1) % k
        tri(v0[i], v1[i], v1[j]); tri(v0[i], v1[j], v0[j])
    return np.array(P, float), np.array(N, float)

def uw(u, w):                                    # west slope: slope coordinates -> (x, z)
    return (SQ * (u - w), SQ * (u + w))

def slope_box(side, u0, u1, w0, w1, y0, y1):
    """Box in slope coordinates (west: u up the slope from x=0, w outward). The east piece is the west piece
    rotated 180 degrees about the vertical line (3.70, 2.15) (a rotation, so the winding stays right), with its
    world y range given directly."""
    if side == 'w':
        return prism_y([uw(u0, w0), uw(u1, w0), uw(u1, w1), uw(u0, w1)], y0, y1)
    PN = slope_box('w', u0, u1, w0, w1, L - y1, L - y0)
    return rk.xform(PN, rk.about((3.70, 2.15, 0.0), rk.R('z', math.pi)))

def ridge_band(side, u0, w0, w1, y0, y1):
    """Top slab band from u0 to the vertical ridge cut at x = 3.69975."""
    ur = 3.69975 / SQ
    PN = prism_y([uw(u0, w0), uw(ur + w0, w0), uw(ur + w1, w1), uw(u0, w1)], y0, y1)
    return PN if side == 'w' else rk.xform(prism_y([uw(u0, w0), uw(ur + w0, w0), uw(ur + w1, w1), uw(u0, w1)],
                                                   L - y1, L - y0), rk.about((3.70, 2.15, 0.0), rk.R('z', math.pi)))
```

- **Slab tiling.** For each side and each of the three layers, the u-bands are:
  - [0.0007, 1.131], with a gap at y 1.25-1.95 on the west only (the den window);
  - [1.1315, 1.838], west den window band;
  - [1.8385, 3.25];
  - [3.2505, 4.24], with gaps at y 0.55-1.30 and 2.60-3.35;
  - [4.2405, ridge].
  - Leave 0.5 mm between pieces. Where a band is split around a hole, the pieces end at the hole's y edges.
- **Purlins** are `slope_box(side, 2.75, 2.87, -0.14, -0.0005, 0.0005, 4.2995)` and the same with u 4.68-4.80. Add them with material 'oak_y' so the grain runs along y.
- **Run a mesh sanity check once, before any render** (static geometry only):
  - every triangle normal must point away from its piece's centroid;
  - no two pieces may share a face plane over an overlapping area. Check this with bounding planes, and expect only the planned 0.5 mm gaps.

**The section group ("south_skin")**:
- What it holds:
  - every piece at y < 0: the south gable, the slab overhangs (all three layers, both slopes) and the floor slab's south strip;
  - the south window's sill and sky card.
- It is visible except during the section stations S9, S12a, S12b and S15. Every visibility change happens on a hard cut (S12a to S12b is continuous and needs no change).
- The same stations also hide all five sky-panel meshes (W-D's included) and backdrop_n, so the surround is the plain 236 studio.
- In those stations the cut faces at y = 0 show the clean section: the white lining, the pale grey core with the snow layer, the floor slab, and the pale plinth of the lower storey.

---

## 4. Storage moments (12)

| # | What opens | What's inside (colour, no text) | Time (s) | Station |
|---|---|---|---|---|
| 1 | W2 open cubbies (3 × 3) | Books in blocks of slate, sage, mustard, rose, sky, mint, white and terracotta, flying in cubby by cubby | 2.05-2.75 | S1 |
| 2 | W4 d2 and d3 | 8 rolled tees (sky, rose, mint, white, mustard, slate, sage, charcoal); jeans rolls in denim | 3.35-4.375 | S2 |
| 3 | W3 d1, d2, d3 | A rainbow tray of markers; plain coloured game boxes; balls of yarn | 4.40-5.75 | S2 |
| 4 | Desk pedestal d1 and d2, plus the pegboard | Pens and coloured pads; craft-paper rolls in mustard, rose and sky; tape, pencil cup, basket | 7.25-8.625 | S3 |
| 5 | E1 pull-out wardrobe | 5 hanging garments, folded stacks, shoes | 9.15-11.50 | S4 |
| 6 | E2 eaves drawer, plus the niche | 9 folded sweaters in a 3 × 3 grid; plant, speaker, globe lamp | 10.05-11.625 | S4 |
| 7 | Under-bed A and B | Blankets and plush; four pairs of shoes | 13.20-14.50 | S5 |
| 8 | Headboard and E3 cubbies | Books, plush, plants, filling cubby by cubby | 13.875-14.375 | S5 |
| 9 | Collection wall | Shelves land row by row, then 16 items fly from her box onto them | 15.06-17.50 | S6 |
| 10 | The den, revealed | 5 partition cubbies (yarn, plush, books), the book ledge, 4 pillows | 21.15-24.70 | S8, S9 |
| 11 | W1 d2 in the secret bay | A grid of rolled socks (mustard, rose, mint, sky, white, sage); one coiled sock springs up | 30.00-30.75 | S12a |
| 12 | The den crate | The lid flips, three snack packs pop up, one arcs into her lap | 38.25-38.75 | S15 |

The search re-opens 7 (A) and 6 (E2), so the viewer recognises each drawer as he opens it. Moment 11 is the third search and the wow's near miss.

---

## 5. Lighting

**Day level**:
- `day(t)` is 1.0 until 35.40, then smoothsteps to 0.88 at 36.20 and holds. Daylight never drops below 85%.
- The lamps add on top of it.
- The last frame is brighter than frame 1 (lamps and LEDs on), never darker.

**Light slots** (fixed order, the way `lights(mats4, vis)` is built in pull_one_book):

| Slot | Light | Where, facing | Radiance (start values; tune by probe) | On |
|---|---|---|---|---|
| 0 | South window sky | rect_light at the window aperture (x 3.25-4.15, z 0.90-2.40, y −0.16), facing +y, always=1 | (11.0, 11.6, 12.6) × day | always |
| 1 | Sun | spot_rect 1.2 m outside the south window, at (3.52, −0.96, 2.35), along SUN_DIR = (0.15, 0.80, −0.58), size 0.06, spot 0. The sky card must stand behind it (y −1.60), or it blocks the sun | (70000, 66000, 59000) × day; **0 in S9, S12a, S12b and S15**, where it would hit the whole cut face and both figures with hard shadows | room stations |
| 2-5 | Roof window skies W-R1, W-R2, E-R1, E-R2 | rect_light over each aperture at w 0.31, facing inward along (√½, 0, −√½) (west) or (−√½, 0, −√½) (east), always=1 | (9.0, 9.6, 10.6) × day | always |
| 6 | Den window sky W-D | Same, over W-D | (9.0, 9.6, 10.6) × day | always |
| 7 | Den panel | rect_light on the den panel (u 0.45-1.05, y 0.12-1.12), facing (√½, 0, −√½) | LDEN (46, 46, 46), neutral: 2× the LED strips | always |
| 8 | Den fill | rect at x 1.44, y 0.10-2.05, z 1.30-1.40, facing −x (a **fill light**) | (3.0, 3.1, 3.3) | always |
| 9 | Studio key | rect at y −4.0, x −0.5 to 4.0, z 0.2-2.8, facing +y (a **fill light**) | (5.0, 5.0, 5.1) | only in S9, S12a, S12b, S15 |
| 10 | Room fill | rect on the north gable's inside, x 2.0-5.4, z 0.3-1.9, facing −y (a **fill light**) | LFILL (1.9, 1.86, 1.80) | always |
| 11 | Hatch shaft | rect at z −1.20 in the shaft, facing +z (a **fill light**). It makes the light under the bumping lid | (2.6, 2.6, 2.7) | always |
| 12-15 | Purlin LEDs P1w, P1e, P2w, P2e | rect on each purlin underside, facing down along the slope normal | (22, 22, 21) | from 36.50 |
| 16 | Ridge LED | rect under the ridge beam, facing −z | (22, 22, 21) | from 36.625 |
| 17 | Desk lamp | sphere_light r 0.02 at (2.98, 0.24, 1.15) | (150, 140, 124) | from 36.875 |
| 18 | Headboard lamp | sphere_light at (5.10, 4.20, 1.30) | (150, 140, 124) | from 36.75 |
| 19-20 | Collection LEDs: rows 1-4 and rows 5-8 | rect strips under the row fronts, facing −z | (18, 18, 17), each slot ramping up with its rows | 35.50-36.375 |
| 21 | Niche lamp | sphere_light at (5.73, 1.32, 1.12) | (110, 103, 91) | from 37.00 |

**Emissive meshes** (looks, keyed per frame with visibility pairs such as led_off / led_on):
- LED strips, lamp shades and the den panel.
- The sky-panel meshes, hidden in the section stations.
- w1_card, always on.
- w1_hairline, on while |W1| < 0.5°.

**Brightness plan**:
- **Every nook has its own light at about 2× the room's LED level.** The den has its panel (46) against the strips (22), plus its fill and its own window. The shaft has slot 11. The niche and the cubbies are white-lined and lit by the lamps.
- **Section stations** see a lit set against the plain pale studio. The sun is off, the studio key is at 5, and no sky panels or sky cards are visible.
- **The lights-on payoff (35.50-37.00).**
  - The collection rows light one by one, every 1/8 beat, bottom to top.
  - The purlins follow (chime2), then the ridge, the headboard lamp, the desk lamp and the niche lamp.
  - The camera cranes up with the cascade to pitch +30, so the purlin and ridge LEDs light in frame (checked), then cuts into the den (already the brightest place).
- **Targets**:
  - graded brightness 138-178 overall, with every second at 140 or more;
  - warmth aim 35-45. Warmth comes from the oak, the birch, the sun and the lamps, never from tinting the shell or the den.
- **If warmth reads under 30 on the preview:**
  - first move the sun to pull_one_book's (70000, 64000, 54000);
  - then lift the floor oak's saturation slightly;
  - never warm the walls, the den or the lamps past (150,140,124).

**BLENDER dict** (start from pull_one_book's; tune exposure by probe):
```python
BLENDER = dict(
    exposure=-0.40,
    shutter=0.3,
    persistent=False,
    look='AgX - Medium High Contrast',
    separate=['backdrop', 'backdrop_n'],
    fill_lights=[8, 9, 10, 11],
    wood_scale=(55.0, 1.6),
    bake_rect={'backdrop': (-3.0, 7.0, -2.0, 6.0), 'backdrop_n': (0.0, 7.4, 0.0, 5.0)},
    bake_px={'backdrop': 0.006, 'backdrop_n': 0.006, 'floor': 0.0015},
)
```
- Mark the sun's spot_rect always-sampled (LESSONS: a small bright light hidden from most points speckles).

---

## 6. The figures

**Who**:
- **The teen** is an `AttTeen('teen', 'teen', mat='fig_lilac')`. Kind 'teen' is about 1.58 m. Register the material first with `rk.mat('fig_lilac', col=rk.srgb(166, 152, 192), rough=0.5, f0=0.04)`.
  - AttTeen adds a bun to her head mesh, which gives the faceless head a direction and tells her apart from her brother at any size.
- **The brother** is `fg.Figure('kid', 'child')`: kind 'child', about 1.15 m, the default `fig_child` peach.
- figure.py already has kind 'teen', so no new kind is needed. This was checked: `Figure('teen', 'teen')` builds and poses in the planning FK scripts.
- **Ages read through:**
  - the 0.43 m height difference, side by side in S12;
  - his behaviour: he scrambles, runs, yanks drawers and shrugs with his whole body;
  - hers: she sketches, wears headphones, has her own collection and wears her hair up.
- **Every look is a body move.** Faceless heads don't read a neck_turn, so there are no head-only turns:
  - her stool swivel (yaw +50 and spine_twist 35);
  - his turn toward the west wall (yaw +60 and spine_twist 30);
  - her straightening freezes;
  - her two-stage lean in the peek.

**Motion helpers** (new names, in rooms/teen_attic_room/project.py; figure.py and `fg.walk` stay unchanged for every other room):
```python
class AttTeen(fg.Figure):
    """The teen plus a bun (r 0.045, up and back on the head), built into the head segment's mesh."""
    def _meshes(self):
        out = super()._meshes(); p = self.p; hx, hy, hz = p['head']
        bun = rk.ellipsoid((0.0, -0.8 * hy, p['neck'] + 1.15 * hz), (0.045, 0.045, 0.045), 12)
        out['head'] = (np.concatenate([out['head'][0], bun[0]]), np.concatenate([out['head'][1], bun[1]]))
        return out

def att_trap(t, t0, t1, r=0.12):
    """Time warp for a path: constant speed between t0 + r and t1 - r, eased in and out over r s at the ends only."""
    T = t1 - t0; k = T / (T - r); x = min(max(t - t0, 0.0), T)
    if x < r: return t0 + k * x * x / (2 * r)
    if x > T - r: return t1 - k * (T - x) ** 2 / (2 * r)
    return t0 + k * (x - r / 2)

def att_path(keys, gait, stride, r=0.12):
    """keys [(t, (x, y)), ...], timed by length (constant speed through every key: no stop at the middle keys).
    Returns (pose_fn, at_fn) for Figure.animate. Yaw follows the travel direction; the legs cycle with distance via
    gait(phase, amount), opening over the first half step and closing over the last."""
    ts = np.array([k[0] for k in keys], float); P = np.array([k[1] for k in keys], float)
    cum = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    def pos(t):
        w = att_trap(t, ts[0], ts[-1], r)
        return np.array([np.interp(w, ts, P[:, 0]), np.interp(w, ts, P[:, 1])]), float(np.interp(w, ts, cum))
    def at_fn(t):
        p = pos(t)[0]; d = pos(min(ts[-1], t + 0.08))[0] - pos(max(ts[0], t - 0.08))[0]
        if np.linalg.norm(d) < 1e-5:
            d = P[-1] - P[-2] if t >= ts[-1] else P[1] - P[0]
        return (float(p[0]), float(p[1]), math.degrees(math.atan2(d[0], d[1])))
    def pose_fn(t):
        d = pos(t)[1]
        return gait(d / (2 * stride), fg.c01(min(d, cum[-1] - d) / (0.5 * stride)))
    return pose_fn, at_fn

def att_run_pose(phase, amount=1.0):
    """Running: spine 14, hips +-38, knees to 95, elbows 85, arms +-40 (figure.walk_pose's structure, bigger)."""
    a = 2 * math.pi * phase; p = {'spine': 14.0, 'neck': -6.0, 'spine_twist': 6.0 * math.sin(a)}
    for side, aa in (('r', a), ('l', a + math.pi)):
        s = math.sin(aa); hip = 38 * s; knee = 12 + 83 * max(0.0, math.cos(aa + 0.5)) ** 1.2
        p[f'hip_{side}'], p[f'knee_{side}'] = hip, knee
        p[f'ankle_{side}'] = fg._gait_foot(math.degrees(aa) - 90) - (hip - knee)
        p[f'sh_{side}'], p[f'sh_{side}_out'], p[f'elbow_{side}'] = -40 * s, 8.0, 85.0
    return fg.lerp_pose('stand', p, fg.c01(amount))

def att_crouch_walk(phase, amount=1.0):
    """att_duck plus 0.6 x the walk's leg motion (hips, knees, ankles)."""
    w, s, q = fg.walk_pose(phase), fg.pose_of('stand'), dict(ATT['att_duck'])
    for k in ('hip_l', 'hip_r', 'knee_l', 'knee_r', 'ankle_l', 'ankle_r'):
        q[k] = q.get(k, 0.0) + 0.6 * amount * (w.get(k, 0.0) - s.get(k, 0.0))
    return q

def att_root(fig, pose_fn, at_fn, w_fn, seat, floor=0.0):
    """Pelvis 4x4 that blends the standing root (feet on `floor`) into the seated root (on `seat`) by w_fn(t) in 0..1,
    using the same ease as the pose blend, so a sit or a stand never pops. Pass as Figure.animate(M=...)."""
    def M(t):
        q = pose_fn(t) if callable(pose_fn) else pose_fn; a = at_fn(t) if callable(at_fn) else at_fn; w = w_fn(t)
        Mf, Ms = fig.root(q, a, floor), fig.root(q, a, floor, seat)
        out = Mf.copy(); out[2, 3] = (1 - w) * Mf[2, 3] + w * Ms[2, 3]; return out
    return M
```
- **Gaits and strides**:
  - teen walk: `fg.walk_pose`, stride 0.61;
  - teen crouch-walk: `att_crouch_walk`, stride 0.45;
  - brother run: `att_run_pose`, stride 0.63 (1.5× his 0.42 walk stride; see the revision note);
  - brother jog: `lambda ph, a: att_run_pose(ph, 0.6 * a)`, stride 0.50.
- **Turning in place** (for example to 270 at the secret bay): wrap at_fn and blend its yaw to the target over 0.05-0.25 s.
- **Climbing**:
  - alternate `step_up` and `mirror(step_up)` (every 0.20 s for the teen, every 0.12 s for the brother) with att_climb_out's arms reaching for the floor edge;
  - the floor follows the rungs (`floor = -d(t)`), with the root y on the ladder line (3.1).

**Poses** (14 dicts, all new names, nothing existing changes). The joints are figure.py's. spine_side leans toward the figure's right; for a figure facing south (yaw 180), its right is west. Positive spine_twist turns toward the figure's left; check each sign on the pose sheet.

```python
ATT_DEN_SIT = dict(hip_l=140, hip_r=140, knee_l=120, knee_r=120, ankle_l=-20, ankle_r=-20, spine=8, neck=10,
                   spine_side=-18, sh_l=62, sh_r=62, sh_l_out=10, sh_r_out=10, elbow_l=34, elbow_r=34)
ATT_PEEK = dict(hip_l=12, hip_r=12, knee_l=140, knee_r=140, ankle_l=-45, ankle_r=-45, spine=65, neck=-30,
                sh_l=60, sh_r=60, sh_l_out=12, sh_r_out=12, elbow_l=30, elbow_r=30)
ATT = dict(
  att_den_sit=ATT_DEN_SIT,
  # at (1.142, 0.72, 180), seat 0.37 (cushion 0.33 + 0.04): body x 0.984-1.437, y 0.08-0.82; roof margin 0.082
  att_hide=dict(hip_l=140, hip_r=140, knee_l=120, knee_r=120, ankle_l=-20, ankle_r=-20, spine=4, neck=2,
                spine_side=-30, sh_l=60, sh_l_out=20, elbow_l=130, sh_r=70, sh_r_out=40, elbow_r=130),
  # at (1.096, 0.72, 180), seat 0.37: head centre (1.348, 0.670, 0.995); body and head x <= 1.438 (12 mm to the bay
  # back); left palm on the bay back, right hand over the mouth
  att_gasp=dict(ATT_DEN_SIT, sh_r=70, sh_r_out=40, elbow_r=130),          # the hand flies to the mouth (30.30)
  att_listen=dict(spine_side=26, spine=4, neck=4, hip_l_out=8, sh_l_out=14, elbow_l=20, sh_r=60, sh_r_out=15,
                  elbow_r=115),
  # child at (2.030, 0.70, 180): head centre (1.867, 0.659, 1.003); body x >= 1.784, head x >= 1.786, palm x >= 1.785
  # (12-14 mm to the fronts at 1.772). Heads 0.52 m apart across the 0.32 m bay, both at 1.00 m
  att_press=dict(sh_r=80, sh_r_out=4, elbow_r=10, sh_l_out=6, elbow_l=10, spine=14, neck=4),
  # teen at (2.431, 1.275, 232): right fingertip (1.785, 0.98, 1.073) on W1's free edge
  att_duck=dict(hip_l=75, hip_r=75, knee_l=85, knee_r=85, ankle_l=8, ankle_r=8, spine=42, neck=-12,
                sh_l=35, sh_r=35, elbow_l=30, elbow_r=30),                  # top 1.162 (under the 1.40 opening)
  att_peek=ATT_PEEK,
  # kneeling at (1.26, 0.82, 90), floor 0.33: head centre (1.684, 0.82, 1.116); 9 cm to the 40-degree bay,
  # 2.9 cm to the pilaster; roof margin 0.139
  att_peek_far=dict(ATT_PEEK, spine=85, neck=-50),
  # at (1.30, 0.82, 90): head out to x 1.86 (0.15 m further); legs x <= 1.43 (on the cushion)
  att_pull_low=dict(fg.POSES['crouch'], sh_l=70, sh_r=70, sh_l_out=6, sh_r_out=6, elbow_l=15, elbow_r=15),
  att_pull_mid=dict(sh_r=55, sh_r_out=8, elbow_r=15, sh_l=20, elbow_l=20, spine=18, neck=14,
                    hip_l=8, hip_r=8, knee_l=10, knee_r=10),          # child at (2.20, 0.72, 270) yanking d2
  att_peer=dict(spine=32, neck=28, sh_l=35, sh_r=35, elbow_l=40, elbow_r=40, hip_l=12, hip_r=12),
  att_flinch=dict(spine=-12, neck=-15, sh_l=40, sh_r=40, sh_l_out=25, sh_r_out=25, elbow_l=70, elbow_r=70),
  att_shrug=dict(sh_l=25, sh_r=25, sh_l_out=38, sh_r_out=38, elbow_l=75, elbow_r=75, spine=-4, neck=-8),
  att_sketch=dict(fg.POSES['sit_desk'], sh_l=55, sh_r=60, elbow_l=95, elbow_r=90, neck=22),   # pad held up at chest
  att_phones=dict(ATT_DEN_SIT, sh_l=130, sh_r=130, sh_l_out=35, sh_r_out=35, elbow_l=110, elbow_r=110),
  att_climb_out=dict(sh_l=60, sh_r=60, sh_l_out=10, sh_r_out=10, elbow_l=30, elbow_r=30, spine=20, neck=-10),
)
```
- Check every pose, and the run, crouch-walk and jog cycles at 8 phases, on an FK pose sheet before use (P4). The numbers in the comments were checked with figure.py's FK.
- att_sketch, att_phones and att_climb_out are starting values: probe them.

**Paths and beats**:
- **Teen**.
  - **Arrival.**
    - Hidden until 15.25.
    - Rises up the ladder 15.25-16.05: her head breaks the floor at 15.25, and her feet climb from −1.58 to 0.
    - Steps off to (3.70, 2.95) 16.05-16.20.
    - Walks 16.20-17.95 via (3.95, 1.10) and (3.85, 0.75) to (3.55, 0.75), at 1.45 m/s. The box unpacks behind her. She passes 0.7 m east of the S6 camera, out of frame right, and the stool by 5 cm.
    - Turns to face south (180) 17.95-18.10.
  - **The desk.**
    - Sits back onto the stool 18.10-18.40: sit_desk at (3.55, 1.05, 180), seat 0.50, through att_root.
    - att_sketch from 18.45. Sketching strokes 18.55-19.30 (right elbow ±12° at 3 Hz).
    - Swivels on the stool 19.45-19.60: yaw 180 → 230 and spine_twist 0 → 35, toward the hatch. Her knees stay north of the desk edge.
    - Jumps up 19.80-20.05 (att_root, seat to floor) and steps west to (3.15, 0.85), turning to 300. The sketchbook is in her left hand.
  - **The secret bay.**
    - Walks to the press spot (2.431, 1.275, 232) 20.05-20.80.
    - att_press 20.80-20.95, arm down by 21.12.
    - Steps back to (2.60, 1.65) 21.05-21.35 and crouches 21.35-21.65.
    - Crouch-walks 21.65-22.60 (3.7).
    - Steps up and sits into att_den_sit at (1.142, 0.72, 180) 22.60-22.95 (att_root: floor 0 to seat 0.37).
  - **In the den.**
    - Opens the sketchbook 24.00. Freezes at 24.45, straightening (spine 8 → 0, neck 10 → −4).
    - Sketches again 29.05-29.50, then freezes at 29.50 as his steps come close.
    - att_gasp 30.30-30.55.
    - Leans into att_hide 30.85-31.05, shifting the pelvis to (1.096, 0.72). Held 31.05-32.25.
    - Exhales back into att_den_sit 37.15-37.45; her shoulders drop.
    - Arms rise into att_phones 37.55-37.80, as the headphones fly onto her head at 37.75-38.00. Hands down 38.00-38.25.
    - Leans back (spine −6) and sketches 39.00-39.90.
  - **The peek.**
    - Moves to a low kneel at (1.26, 0.82, 90) (att_peek with spine 20) 39.90-40.40, hidden by the closed bay until 40.10.
    - Leans out into att_peek 40.45-40.75 and holds to 41.05.
    - Cranes further into att_peek_far, the root sliding to (1.30, 0.82), 41.05-41.35.
    - Pulls back into att_den_sit (body x ≤ 1.437) 41.35-41.65, clear before the bay starts closing at 41.65.
- **Brother.**
  - **Arrival and drawer A.**
    - Hidden until 24.70.
    - Scrambles up 24.70-25.15: his head breaks the floor at 24.70, and his feet climb from −1.15 to 0.
    - Climbs out to (3.85, 2.90) 25.15-25.40.
    - **The look** 25.40-25.65: his whole body turns from yaw 180 to 240, with spine_twist 30, toward the west wall where she hides. Held to 25.72.
    - Walks to (4.20, 2.72), turning to 90, 25.72-25.97. Crouches (att_pull_low) 25.97-26.10.
    - Pulls A while shuffling back to (3.78, 2.72) 26.10-26.50. att_peer 26.50-26.80. Pushes A shut 26.80-26.95.
  - **The eaves drawer.**
    - Runs 26.95-27.75 via (4.40, 1.95), clear of the bed corner by 11 cm, to (5.30, 1.90), ending at yaw 120.
    - Taps E2's front with his right hand at 27.78, back by 27.84. E2 springs out 27.84-28.05.
    - att_peer, turned to 160, 28.05-28.20. E2 rolls back 28.15-28.30.
    - Turns west (250) 28.25-28.40.
  - **The run.**
    - Runs 28.40-29.95 via (3.40, 1.55) to (2.20, 0.72): 3.39 m, plateau 2.37 m/s, 3.8 steps a second.
    - The path stays ≥ 14 cm from the stool and well north of the desk.
    - Turns to 270 by 30.00.
  - **The secret bay.**
    - att_pull_mid; yanks d2 30.00-30.20.
    - att_flinch 30.30-30.50 as the sock springs.
    - Pushes d2 shut 30.62-30.75.
    - Steps to (2.030, 0.70), turning to 180, 30.75-30.95, and leans into att_listen 30.85-31.05.
    - Held 31.05-32.25. Straightens 32.25-32.35, then att_shrug 32.45-32.75.
  - **Exit.**
    - Jogs 32.80-34.50 to (3.70, 2.95). Turns to face north 34.50-34.75.
    - **Hops down** 34.75-35.10 with no climb cycle: crouching, his root moves to (3.70, 3.70) and his floor drops from 0 to −1.2, with an ease-in.
    - Hidden from 35.10.
- **Rules that hold throughout**:
  - Neither figure is ever inside a moving part's swept area while it moves (3.7).
  - The only contacts are the lock's 12-14 mm "touches" on the bay. The slab hides about 4-5 cm on each side of them anyway.
  - Hide each figure before its first appearance and after its exit (no figure under the floor in shot).

---

## 7. The shot list

- **Timing**: 25 fps, frame = round(t × 25), and frame 0 is the first frame. DUR = 46.00 s (1,150 frames).
- **Station poses**: P(x, y, z, yaw, pitch), with yaw in degrees east of north and pitch up.
- **Glide**: every station glides linearly from start to end (camkit). Its vertical FOV interpolates from vfov0 to vfov1, which only S1, S9 and S17 use (the wrapper is below).
- **Joins**: "swing" is camkit's 0.30 s smoothstep swing; "CUT" is a hard cut (next t0 = previous t1). S12a to S12b and S14a to S14b are continuous joins (same pose).
- **Pace**: every story station travels at least 0.35 m with 6-26° of yaw, except the S12b lock (0.15 m, deliberate).
- **Section stations** (S9, S12a, S12b, S15) hide the south skin, the sky panels and backdrop_n, set the sun to 0 and switch the studio key on.
- **Framing**: every "IN" claim below was projected through camkit at 720 × 1280 at the listed moments.

| St | Time (frames) | Camera: start → end, vfov | Glide | What lands or moves (s) | Sounds | Purpose |
|---|---|---|---|---|---|---|
| **S1** | 0.00-3.00 (0-75) | P(3.95, 3.85, 0.38, **201**, +12) → P(3.80, 3.40, 1.30, **220**, 0). vfov 80 → 74 | Rising crane, push-in and pan from floor level near the hatch toward the west wall | **0.00**: empty attic, grey subfloor, sun patch, snowy windows; the gable window and peak fully in frame (x 24-226 px, peak at (156, 199)). **0.25-1.50**: plank bands 1-6 drop 0.5 m every 0.25 s, near to far (eob). **0.30-1.00**: the ridge beam slides 3.5 m south from behind the camera (eoc); it shows at the top of the frame from about 0.5 s. **1.125 / 1.25 / 1.375 / 1.50**: P2w, P2e, P1w and P1e slide 3 m south. **1.50-1.62: W1 pops open 14°**: its free edge jumps about 55 px into the room, and its end face, lit by the channel card, glows cool. Held to 1.82, then **1.82-1.92 it snaps shut**. **2.05-2.75**: books fly into W2's 9 cubbies (all in frame). **2.55-2.75**: rug drops flat | Band 1 thud 0.9 at 0.25, clack ×5; scrape (len 0.7) ending 1.00 + clunk 1.00; tick ×4 (purlins); swish (soft) 1.50; **latch2 at 1.91 (TOK 2.00)**; riffle 2.25; pluck_step 0-8 (books); swish + soft thud 2.75 | Hook: something big lands by 0.25 s close to the camera, and the wall moves by itself. Storage 1 |
| swing | 3.00-3.30 | | | | | |
| **S2** | 3.30-5.90 (82-148) | P(2.95, 3.70, 1.00, 258, −12) → P(2.90, 2.45, 0.95, 272, −12). vfov 70 | Truck south along the west wall | 3.35-3.60 W4 d2 out, 3.50-3.875 8 tees drop in; 3.70-3.95 W4 d3 out, 3.95-4.15 jeans; 4.25 / 4.375 both shut. 4.40-4.60 W3 d1 out, 4.60-4.85 markers; 4.70-4.95 d2 out, 4.85-5.10 game boxes; 5.00-5.25 d3 out, 5.10-5.35 yarn; 5.50 d1+d2 shut, 5.75 d3 shut. The hairline reads face-on | swish per drawer; pluck_step 0-7 (tees, on 1/16); tink ×3 (markers); clack ×3 (games); pip ×3 (yarn); thud on each shut | Storage 2-3. The flush wall is drawers, so "which one is the door?" |
| swing | 5.90-6.20 | | | | | |
| **S3** | 6.20-8.80 (155-220) | P(4.05, 2.75, 1.55, 192, −17) → P(3.85, 2.35, 1.40, 186, −16). vfov 74 | Push-in toward the desk and gable window | 6.50 desk top drops 0.8 m; 6.75 pedestal slides in; **7.00 the stool drops, pulled out at (3.55, 1.10)**; 7.125 lamp; 7.25-7.44 4 pegboard items; 7.50 laptop; 7.625 plant. 7.60-7.85 pedestal d1 out (+y), 7.85-8.05 pens and pads fill; 8.00-8.25 d2 out + paper rolls; 8.50 d1 shut, 8.625 d2 shut. The soft white sky fills the window | deep 6.50; thud 6.75, 7.00; tick 7.125; tink ×4; clack 7.50; tick 7.625; swish ×2; pluck_step 0-3; thud ×2 | The workspace. Storage 4. (Checked: the whole desk and both drawers stay in frame) |
| swing | 8.80-9.10 | | | | | |
| **S4** | 9.10-11.70 (228-292) | P(2.75, 1.95, 1.30, 114, −12) → P(3.20, 1.35, 1.20, 104, −10). vfov 70 | Diagonal push toward the east wall | 9.15-9.75 E1 rolls out 0.85 m; 9.625-10.125 5 garments drop onto the rail (1/8) and stacks fill. 10.05-10.50 E2 rolls out 0.78 m; 10.50-11.00 9 sweaters drop into the 3 × 3 grid (1/16). 10.75-11.10 niche: plant, speaker, lamp. 11.30-11.50 E1 rolls in; 11.45-11.625 E2 in | roll 9.15 + clunk 9.75; swish ×5; roll 10.05 + clunk 10.50; pluck_step 0-8; tink ×3; roll + thud 11.50; thud 11.625 | Storage 5-6, the eaves used. E2 will be searched later |
| swing | 11.70-12.00 | | | | | |
| **S5** | 12.00-14.60 (300-365) | P(3.05, 1.35, 0.95, 48, −8) → P(3.25, 1.55, 1.70, 46, −22). vfov 70 | Crane up over the bed | 12.25 platform drops; 12.50 mattress; 12.75 duvet; 12.875 lilac throw; 13.00 and 13.125 pillows. 13.20-13.70 A out, 13.45-13.70 blankets and plush; 13.40-13.85 B out, 13.65-13.85 shoes. 13.875-14.375 headboard and E3 cubbies fill (1/16). 14.375 A shut, 14.50 B shut | deep 12.25; thud 12.50; swish 12.75, 12.875; thud 13.0, 13.125; swish ×2; pluck_step 0-3; clack ×2; pluck_step 4-11; thud ×2 | Storage 7-8. The bed in the eaves |
| swing | 14.60-14.90 | | | | | |
| **S6** | 14.90-17.50 (372-438) | P(3.30, 0.90, 1.20, 2, +4) → P(3.00, 1.25, 1.30, 352, +6). vfov 72 | Push north and pan left with the unpacking | **14.95-15.15 the hatch lid flips open**, and the shaft glows. **15.05-15.25 her box flies up out of the hatch in an arc and thuds down at (2.85, 3.55).** 15.0625-15.50 collection shelves 1-8 slide in row by row (1/16). **15.25-16.05 the teen climbs up**, her hands reaching for the floor edge. 16.05-16.20 she steps off. 16.20 she walks south, out of frame right. 16.625-17.50 16 items fly from the box onto the shelves in 8 pairs (1/8). 17.00-17.25 lid shuts. 17.40 the empty box slides into the slot under row 1 | creak (dur 0.2) 14.95; **thud 15.25 (box)**; clack ×8; tick 15.45, 15.65, 15.85 (rungs); thud (soft) 16.20; pluck_step 0-7; thud 17.25; swish 17.40 | The owner arrives: the room is hers. Storage 9 |
| swing | 17.50-17.80 | | | | | |
| **S7** | 17.80-20.25 (445-506) | P(3.05, 0.16, 1.55, 18, −24) → P(3.40, 0.22, 1.45, 6, −20). vfov 76 | Push north over the desk with a 12° pan (0.36 m) | 17.80-17.95 she walks in from frame right and steps between the desk and the stool; 18.10-18.40 sits back onto it, facing us; 18.45 lifts the sketchbook; 18.55-19.30 sketches. **19.375 the hatch lid behind her bumps up 12° (its edge up 0.23 m, light under it)**; **19.45-19.60 she swivels her whole body toward it** (yaw +50, twist 35); **19.75 a second, bigger bump: 25° (0.46 m, a brighter shaft)**, now beside her head in frame; 19.80-20.05 she jumps up and steps west; 20.05-20.25 hurries out of frame left | thud (soft) 18.40; riffle 18.50; **bonk 19.375, bonk 19.75 (stronger)**; swish 19.50 (swivel) | The threat, readable with no sound: her whole body turns to the moving lid. (Checked: her head seated, swivelled and standing, the 12° and 25° lid edges and the pad are all in frame) |
| CUT | 20.25 | | | | | |
| **S8** | 20.25-23.00 (506-575) | P(3.10, 1.70, 2.78, **220**, −52) → P(2.80, 2.15, 2.55, 200, −54). vfov 66 | High orbit **counter-clockwise** (yaw 220 → 200) while the bay swings clockwise, and descending | 20.25-20.80 she walks to the press spot; 20.80-20.95 presses the bay's free edge; 20.88-20.98 W1 sinks 8 mm. **21.15-22.45 W1 swings 90° into the room** (smootherstep, 1.5° settle), and light floods the floor. 21.05-21.35 she steps back; 21.35-21.65 crouches, watching; **21.65-22.60 crouch-walks behind the bay and through the opening**; 22.60-22.95 sits in the den, mostly hidden by the header | **click 21.00**; hum (dur 1.3) 21.15 + creak (dur 1.3) 21.15; clunk (soft) 22.50 | The secret's big clear moment: the whole arc seen near-overhead, given 1.3 s (LESSONS). Bay rule of three, #2. (Checked: the free edge's top is in frame from 20.25, the bay's far end at 22.0 and 22.45, and her whole path) |
| CUT | 23.00 | | | | | |
| **S9** (section) | 23.00-24.70 (575-618) | P(**1.90, −4.35, 1.80, 0, −5**) → P(**1.50, −2.30, 1.05, 2, −2**). vfov **76 → 66** | Wide cut-away of the west half, pushing in (2.2 m) | **23.00 the establishing view**: the gable is gone, and we see the whole west half from the eaves (x 13 px) to the ridge (x 714 px), floor slab and lower storey below. The den is bright and colourful on the left, and the open bay's drawer fronts face us. 23.05-23.75 W1 swings shut on its damper. 24.00 she opens her sketchbook. **24.15-24.45 the far hatch lid swings open** (x 583-679 px, 6.9 m away, with sound); 24.45 she freezes | **latch2 23.66 (TOK 23.75)**; riffle 24.00; creak (dur 0.3) 24.15 + thud 24.45 (both carry over the cut) | Hideout and threat in one frame: we know, he doesn't. Section rule of three, #1. Storage 10 |
| CUT | 24.70 | | | | | |
| **S10** | 24.70-27.35 (618-684) | P(2.50, 2.20, 1.15, **50**, −12) → P(2.80, 1.98, 1.10, 74, −10). vfov 70 | Pan right following him (0.37 m, 24°) | **24.70-25.15 he scrambles up out of the hatch** (his head enters at x 270 px); 25.15-25.40 climbs out; **25.40-25.65 turns his whole body toward the west wall (toward us)**; 25.72-25.97 walks to bed drawer A; 25.97-26.10 crouches; **26.10-26.50 pulls A out (slow)**; 26.50-26.80 peers; 26.80-26.95 pushes it shut; 26.95 runs off right | tick 24.80, 24.95, 25.10 (rungs); thud (soft) 25.40; swish 26.10; thud 26.95 | The seeker arrives in close-up. Search #1, slow. (Checked: the rise, the step-off, the crouch and drawer A all in frame) |
| swing | 27.35-27.65 | | | | | |
| **S11** | 27.65-29.05 (691-726) | P(**3.00, 2.80, 1.40, 110, −15**) → P(**3.30, 2.55, 1.30, 136, −13**). vfov 70 | Pan right with the search, then with his run | 27.75 he arrives at E2; 27.78 taps it; **27.84-28.05 E2 springs out (faster)**; 28.05-28.20 peers in; 28.15-28.30 E2 rolls back; 28.25-28.40 turns west; **28.40 he sprints west**, crossing the frame left to right | tick 27.78; roll 27.84 + clunk 28.05; thud 28.30; swish 28.45 | Search #2, faster. He's running somewhere. (Checked: he is in frame at E2 and through 29.0) |
| CUT | 29.05 | | | | | |
| **S12a WOW** (section) | 29.05-30.75 (726-769) | P(**1.75, −2.30, 1.05, 358, −2**) → P(1.611, −1.95, 1.00, 2, −1.5). vfov 60 | Push-in (0.37 m) that settles onto the slab's centre line | 29.05 she sketches in the den (left); the bay's white end slab sits centre-left. 29.50 she freezes. **~29.62 he runs in from frame right**; 29.95 stops at (2.20, 0.72) and turns to the bay by 30.00. **30.00-30.20 he yanks d2 in the secret bay: socks**; **30.30 a coiled sock springs up 0.25 m** and he flinches; 30.30-30.55 her hand flies to her mouth; 30.62-30.75 he shuts d2 as the sock drops back | swish 30.00; **boing 30.30**; tick (soft) 30.30 (book to lap); pip 30.65; thud (soft) 30.75 | Search #3 and the near miss. Storage 11. Section #2. (Checked: her head and feet, his entry, d2 and the sock all in frame) |
| join | 30.75 | | | | | |
| **S12b LOCK** (section) | 30.75-32.35 (769-809) | P(1.611, −1.95, 1.00, 2, −1.5) → P(1.611, −1.80, 1.00, 2, −1.5). vfov 60 | A slow push (0.15 m) exactly on the slab's centre line, so the slab hides equal strips of both | 30.75-30.95 he steps to the panel and turns to face us. **30.85-31.05 both lean in: his ear and palm on the fronts, her palm on the back, heads level at 1.00 m (x 212 and 427 px), 0.52 m apart across the 0.32 m bay. LOCK 31.05-32.25**, held dead still. 32.25-32.35 he straightens | **music hush 30.95-32.30**; deep (0.25) 31.50 and 32.00 (heartbeat on the beat) | **THE WOW and the cover still**: the lock is frames 776-806 (67.5-70.1%), and the wow spans 30.00-32.35 (65-70%). Cover still: frame 790 (31.60 s) |
| CUT | 32.35 | | | | | |
| **S13** | 32.35-33.65 (809-841) | P(**3.75, 1.15**, 0.95, 256, −10) → P(**3.50, 1.45**, 1.00, 266, −10). vfov 66 | Pan right as he leaves (0.39 m, 10°) | The closed bay and its hairline fill the frame. 32.45-32.75 he shrugs; 32.80 jogs off toward the hatch, crossing out of frame right | Drums back 32.30; **bwomp 32.50** | Release and comedy. The hairline: she's still in there |
| swing | 33.65-33.95 | | | | | |
| **S14a** | 33.95-35.40 (849-885) | P(3.40, 1.30, 1.30, 358, −9) → P(3.38, 1.55, 1.35, 357, −7). vfov 74 | Push toward the hatch | 33.95-34.50 he reaches the hatch; 34.50-34.75 turns to it; **34.75-35.10 hops down into it**; 35.15-35.35 lid shuts | thud (soft) 35.10; thud 35.35 | Coast clear. (Checked: the hatch, his hop and the lid stay in frame) |
| join | 35.40 | | | | | |
| **S14b** | 35.40-37.10 (885-928) | P(3.38, 1.55, 1.35, 357, −7) → P(3.30, 1.40, 1.70, 352, **+30**). vfov 74 | Crane up the collection wall to the ridge | 35.40-36.20 daylight eases to 0.88. **35.50-36.375 collection rows 1-8 light one by one, bottom to top (1/8)**; 36.50 purlin LEDs; 36.625 ridge LED; 36.75 headboard lamp; 36.875 desk lamp; 37.00 niche lamp (the lamps show as light on the walls) | chime 35.50; pluck_step 0-6 (rows 2-8); chime2 36.50; pluck_step 7, 8, 9, 10 | The lights-on payoff. (Checked: row 8, purlin P2w and the ridge LED are in frame when they light) |
| CUT | 37.10 | | | | | |
| **S15** (section) | 37.10-39.90 (928-998) | P(**0.80, −1.45, 0.70, 12**, +5) → P(**1.10, −1.05, 0.62, 2**, +5). vfov 64 | Low push-in to the den (0.50 m, 10°) | 37.15-37.45 she exhales, shoulders drop; 37.55-37.80 her arms rise; **37.75-38.00 the headphones fly off the hook onto her head**. **38.25 crate lid flips open**; 38.375 / 38.50 / 38.625 three snack packs pop up 0.10; 38.75 one arcs into her lap. 39.00 opens the sketchbook; 39.00-39.90 leans back and sketches | tick 37.75; click 38.00; click 38.25; pluck_step 2, 3, 4; pip 38.75; riffle 39.00 | Her world, and why she hides. Storage 12. Section #3. (Checked: her head, hook, crate, den window, cubbies and pillows in frame; the den panel just out) |
| CUT | 39.90 | | | | | |
| **S16** | 39.90-42.40 (998-1060) | P(**2.80, 2.20, 1.08, 204**, −6) → P(**2.55, 1.85**, 1.00, **210**, −6). vfov 64 | Push toward the bay (0.44 m, 6°) | 39.90 closed bay and hairline. **40.10-40.50 W1 cracks open 40°** (pushed from inside); 40.45-40.75 her head and shoulders lean out into the gap; **41.05-41.35 she cranes further out** (head +0.15 m); 41.35-41.65 pulls back; 41.65-42.05 W1 shuts | **latch2 40.00**; creak (dur 0.4) 40.10; **latch2 41.91 (TOK 42.00)** | Bay rule of three, #3: the peek. (Checked: both lean positions and the bay's free edge stay in frame until the close) |
| swing (final, ease-out) | 42.40-42.70 | | | | | |
| **S17** | 42.70-46.00 (1068-1150) | P(4.15, 3.98, 1.00, **198**, +2) → **exactly P(3.95, 3.85, 0.38, 201, +12)** = frame 1. vfov 76 → 80 | Descending drift into the frame-1 pose (0.67 m down and in) | The full, lit room, with the gable window in frame throughout. **45.20-45.45 W1 twitches 8° and settles** (its free edge moves about 30 px) | latch2 (strength 0.3) 45.36; music resolves on the bar at 46.0 | Loop: the last frame matches frame 1's camera (the room full and lit, against frame 1's empty one) |

**Rule of three**:
- The bay: twitch at 1.50, swing at 21.15, peek at 40.10.
- The search: A slow (0.40 s), E2 faster (0.21 s), then the secret bay's d2 fastest (0.20 s, with the sock).
- The cut-away: S9 (setup), S12 (wow), S15 (reward).
- The latch2 logo is heard at 1.91, 23.66, 40.00, 41.91 and 45.36.

**Change at least every 1.5 s (checked against the timeline).**
- The longest stretches without a landing or a big figure move are 0.75 s (18.55-19.30, with her sketching arm moving) and 0.9 s (39.0-39.9, leaning back).
- The 1.2 s lock is deliberately still, and the camera creeps in under the heartbeat.
- S17 drifts for 2.5 s (42.70-45.20) without an event. This is the loop's settle, and the camera falls 0.62 m and tilts 10° in that time.

**The camera code** (per-station vfov, used by S1, S9 and S17; everything else is camkit's):
```python
def P(x, y, z, yaw, pitch): return dict(pos=(x, y, z), yaw=yaw, pitch=pitch)
F1 = P(3.95, 3.85, 0.38, 201.0, 12.0)
S12_LOCK = P(1.611, -1.95, 1.00, 2, -1.5)
S14_JOIN = P(3.38, 1.55, 1.35, 357, -7)
HOLDS = [  # (t0, t1, (start, end), (vfov0, vfov1))
    (0.00, 3.00, (F1, P(3.80, 3.40, 1.30, 220, 0)), (80, 74)),                                # S1
    (3.30, 5.90, (P(2.95, 3.70, 1.00, 258, -12), P(2.90, 2.45, 0.95, 272, -12)), (70, 70)),   # S2
    (6.20, 8.80, (P(4.05, 2.75, 1.55, 192, -17), P(3.85, 2.35, 1.40, 186, -16)), (74, 74)),   # S3
    (9.10, 11.70, (P(2.75, 1.95, 1.30, 114, -12), P(3.20, 1.35, 1.20, 104, -10)), (70, 70)),  # S4
    (12.00, 14.60, (P(3.05, 1.35, 0.95, 48, -8), P(3.25, 1.55, 1.70, 46, -22)), (70, 70)),    # S5
    (14.90, 17.50, (P(3.30, 0.90, 1.20, 2, 4), P(3.00, 1.25, 1.30, 352, 6)), (72, 72)),       # S6
    (17.80, 20.25, (P(3.05, 0.16, 1.55, 18, -24), P(3.40, 0.22, 1.45, 6, -20)), (76, 76)),    # S7
    (20.25, 23.00, (P(3.10, 1.70, 2.78, 220, -52), P(2.80, 2.15, 2.55, 200, -54)), (66, 66)), # S8
    (23.00, 24.70, (P(1.90, -4.35, 1.80, 0, -5), P(1.50, -2.30, 1.05, 2, -2)), (76, 66)),     # S9 section
    (24.70, 27.35, (P(2.50, 2.20, 1.15, 50, -12), P(2.80, 1.98, 1.10, 74, -10)), (70, 70)),   # S10
    (27.65, 29.05, (P(3.00, 2.80, 1.40, 110, -15), P(3.30, 2.55, 1.30, 136, -13)), (70, 70)), # S11
    (29.05, 30.75, (P(1.75, -2.30, 1.05, 358, -2), S12_LOCK), (60, 60)),                      # S12a section
    (30.75, 32.35, (S12_LOCK, P(1.611, -1.80, 1.00, 2, -1.5)), (60, 60)),                     # S12b section, lock
    (32.35, 33.65, (P(3.75, 1.15, 0.95, 256, -10), P(3.50, 1.45, 1.00, 266, -10)), (66, 66)), # S13
    (33.95, 35.40, (P(3.40, 1.30, 1.30, 358, -9), S14_JOIN), (74, 74)),                       # S14a
    (35.40, 37.10, (S14_JOIN, P(3.30, 1.40, 1.70, 352, 30)), (74, 74)),                       # S14b
    (37.10, 39.90, (P(0.80, -1.45, 0.70, 12, 5), P(1.10, -1.05, 0.62, 2, 5)), (64, 64)),      # S15 section
    (39.90, 42.40, (P(2.80, 2.20, 1.08, 204, -6), P(2.55, 1.85, 1.00, 210, -6)), (64, 64)),   # S16
    (42.70, 46.00, (P(4.15, 3.98, 1.00, 198, 2), F1), (76, 80)),                              # S17
]
SECTION = [(23.00, 24.70), (29.05, 32.35), (37.10, 39.90)]

def hold_camera_v(holds, lift=2.0, final_lift=4.0, rest=False):
    """camkit.hold_camera plus a per-station vfov that glides linearly in a hold and follows the swing's ease."""
    base = ck.hold_camera([h[:3] for h in holds], vfov=70.0, lift=lift, final_lift=final_lift, rest=rest)
    def vfov(t):
        if rest:
            return holds[min(len(holds) - 1, int(t))][3][0]
        for i, (t0, t1, st, (v0, v1)) in enumerate(holds):
            if t < t1 or i == len(holds) - 1:
                return v0 + (v1 - v0) * min(1.0, max(0.0, (t - t0) / (t1 - t0)))
            n0 = holds[i + 1][0]
            if t < n0:
                u = (t - t1) / (n0 - t1)
                w = 1 - (1 - u) ** 3 if i + 1 == len(holds) - 1 else smooth(u)
                return v1 + (holds[i + 1][3][0] - v1) * w
        return holds[-1][3][1]
    def camera(t):
        c = base(t); c['vfov'] = vfov(t); return c
    return camera
```
- `cam_record` carries vfov in every record and blender_render keys the lens per frame, so per-station vfov needs nothing else.
- ROOM_REST probes step through 19 holds (probe 0.5, 1.5, ... 18.5).

---

## 8. Sound and music

**Music**: `music.json` in the work dir. Any MUSIC key replaces all of load_cfg's defaults, so the default loop is copied in:
```json
{"bpm": 120, "MUSIC": {"drop_at": 0, "hush": [[30.95, 32.30]],
  "chords": [[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62]],
  "roots": [45, 41, 43, 40], "pluck_bars": [0, 1], "riser": false}}
```
- 120 BPM puts a beat every 0.5 s and a bar every 2 s. The minor-seventh loop suits playful suspense.
- Big landings sit on beats or 1/8s:
  - planks every 0.25;
  - the ridge clunk at 1.00;
  - the latch TOKs at 2.00, 23.75 and 42.00;
  - the box thud at 15.25;
  - the swing's click at 21.00;
  - the heartbeat at 31.50 and 32.00;
  - the LED rows every 0.125.

**New sound kind: `latch2`**, a two-note latch and the hidden bay's sound logo. It is a new name; no existing name changes. In music.py, add the function, a `build()` branch and a `load_cfg` branch:
```python
def latch2():
    """Two-note latch: a bright 'tk', then 0.09 s later a lower woody 'TOK' (the hidden bay's sound logo)."""
    r = np.random.default_rng(11); n = int(0.30 * SR); t = t_arr(n); out = np.zeros(n)
    out += hp(r.standard_normal(n), 2200, 2) * np.exp(-t / 0.002) * 0.6 + np.sin(2 * np.pi * 2400 * t) * np.exp(-t / 0.008) * 0.5
    i = int(0.09 * SR); tt = t[:n - i]
    tok = (np.sin(2 * np.pi * 420 * tt) * np.exp(-tt / 0.04) + 0.5 * np.sin(2 * np.pi * 1100 * tt) * np.exp(-tt / 0.012)
           + bp(r.standard_normal(n - i), 300, 1800) * np.exp(-tt / 0.006) * 0.4)
    out[i:] += tok * 0.9
    return out * 0.8
# build():     elif k == 'latch2': add(sfx, latch2(), t, g)
# load_cfg():  elif k == 'latch2': sfx = dict(kind='latch2', gain=0.40 + 0.35 * a)
```
- Its event time is the "tk", and the TOK lands 0.09 s later. So place the events at 1.91, 23.66, 40.00, 41.91 and 45.36.
- An unknown kind falls back to 'tick' in load_cfg, so check that latch2 is mapped.

**Events**:
- Every landing has a kind: see the shot list's Sounds column. All of them are existing kinds except latch2.
- **Playful effects**:
  - `boing` for the springing sock (30.30);
  - `bwomp` for the shrug (32.50);
  - `bonk` for the two lid bumps (19.375, 19.75).
- **The swing** layers `hum` (dur 1.3, which dips the music 4.5 dB, so the swing owns the moment) and `creak` (dur 1.3).
- **The hush** (an existing MUSIC key) drops the drums under the lock, so the room goes quiet and the two `deep` heartbeats carry it. The drums come back hard at 32.30, just before the bwomp.
- **pluck_step** notes rise through each fill (books 0-8, tees 0-7, sweaters 0-8, collection pairs 0-7, LED rows 0-10, snack packs 2-4), so every storage moment climbs the scale.
- Set extra keys with `tl.events.append(dict(t=..., name=..., strength=..., kind='pluck_step', note=k))` and `dict(..., kind='creak', dur=1.3)`, as in pull_one_book.
- Render both mixes, music and `sfx_only`. Every story beat is visual, so both mixes tell the same story.

---

## 9. Risks and fixes

| # | Risk | Fix |
|---|---|---|
| 1 | **The cut-away reads poorly or dark** (the production judge's 5/10). A section seen from outside can look like an empty dollhouse, and the den is low and enclosed. | S9 opens wide on the whole west half before pushing in. The den is lit at 2× the LED level by its panel, with a fill and its own window, and it now holds colour (cubbies and pillows). In section stations the sun is off, the key is at 5, and no sky panel or sky card floats in the surround. P1 probes the stills on day 1; the target is den region mean ≥ 150 and frame mean ≥ 145 before grading. If the den reads under 140, raise LDEN to (55, 55, 55) and the den fill to (4.5, 4.6, 4.9). |
| 2 | **The mirror contact is hidden by parallax.** The bay's 32 cm end hides about 4-5 cm behind each of its edges. | The camera sits on the slab's centre line (x 1.611) for the whole lock, so the hidden strips are equal. The heads (16 cm, about 68 px) and palms stay mostly visible, and the 12-14 mm gaps are inside the hidden strips. Check P1's lock still at 270 × 480: if a head reads as not touching, move both figures 6 mm toward the bay (to about 6 mm gaps). |
| 3 | **Complexity against a 4-5 h build.** A sloped shell, 17 stations, two figures and section toggles. | Build in this order, with time boxes: (a) shell, W1 with its card, the den and the section cameras S9, S12 and S15, then P1-P3 (1.5 h); (b) the rest of the room and its storage (1 h); (c) figures, with the helpers in 6 and P4 (1.5 h); (d) timing, sound and the preview (0.5-1 h). Reuse pull_one_book's light slots, visibility pairs, BLENDER dict and autopipe. All coordinates here were checked numerically, so building is transcription. |
| 4 | **Figures sliding or popping.** | Multi-key paths use att_path, at constant speed with ramps only at the ends. Runs use att_run_pose with a stride matched to the leg swing (3.8 steps/s). Sits and stands blend the root with att_root. Probe frames 540-575 (crouch-walk), 710-750 (run) and 452-462 (sit) at low res. |
| 5 | **The hook reads weakly.** | The 14° pop moves the edge about 50 px, and the lit end face is about 68 × 330 px facing the camera. P2 checks it at 270 × 480. If it doesn't pop, raise w1_card's emission; nothing else changes. |
| 6 | **Warmth comes in low**: white shell, neutral den, snow. | Oak floor, birch, sun and lamps carry the warmth (see Lighting). Measure on the preview: aim 35-45, and accept 30 or more. Never warm the shell or the den. |
| 7 | **Ages read only through height.** | Lilac against peach, her bun, and contrasting behaviour: he scrambles, runs, yanks and shrugs; she sketches and wears headphones. They are side by side in S12, and the caption states 14 and 8. |
| 8 | **The section toggle shows up** (the sun, the sky panels or the fill change when the gable vanishes). | Toggles happen only on hard cuts. Section stations get their own exposure check (P1). |
| 9 | **The secret-room trend saturates and a twin attic idea lands** (F4). | Post 1 Jan, 2-3 weeks before the expected saturation. Post F4, if made, at least 2 weeks away. Lead the caption with the household, not the secret. |
| 10 | **Render time**: 1,150 frames of a daylit interior with three section setups. | No glass anywhere (holes and sky panels). Fill lights get no glossy. persistent False. Expect 10-14 h at 720 × 1280 with 16 samples. Use the autopipe and an armed waiter (LESSONS). |

**Day-1 probes, before modelling anything else** (shell, W1, the den and blocking figures only):
- **P1**: Blender stills at 540 × 960 of the section stations: S9 at 23.0 and 24.6, S12a at 29.1, the lock at 31.5, and S15 at 37.2 and 39.8. Read the den mean and the frame mean, and check that the contact reads at 270 × 480.
- **P2**: frame 1, 1.62 s (the 14° pop) and S1's end, graded. The lit end face must read at phone size, and the first plank band must register in hh_metrics' first-move test (subfloor 128 against planks 210).
- **P3**: a low-res animation of S8 (frames 506-575) plus a top-view plot of the W1 sweep at 21.15-22.45, with the teen's crouch-walk footprint and the pilaster.
- **P4**: an FK pose sheet of every ATT pose, plus the run, jog and crouch-walk cycles at 8 phases, for both figures. Place the den poses at their real positions.
- **P5**: a numeric check of W1's maximum radius (0.9955) against the pilaster (y 1.07), and of the crate lid against the den panel (4 cm).
- **P6**: S16 at 40.6 and 41.2 (the peek at 40°), checking her head clear of the carcass and the pilaster and in frame.
- **Then**: ROOM_REST probes of all 19 holds at start and end, the preview, and hh_metrics.

**Fallback (Plan B, the only one) if P1 fails on day 1**: the cut-away is unreadable or under 140, and the fixes in risks 1-2 don't recover it in one round. Plan B keeps the story with no section shots. Its poses are starting values: probe them at start and end like any station.
- S9 becomes an in-room shot looking through the open bay into the den as it closes, with the camera at (2.55, 0.95, 1.10, 262, −6). The lid opening is heard, not seen.
- S15 becomes a high dollhouse view with the west roof slab over the den hidden, with the camera at (1.40, 0.80, 2.60, 250, −60). The slab pieces at u ≤ 2.47 are hidden for that station only.
- S12's mirror becomes a matched cut.
  - At 31.05 the brother is at the panel (S12a, from the room: (2.70, 0.40, 1.00, 300, −2), vfov 56).
  - At 31.65 there is a hard cut to the teen in the same framing mirrored, from the den side through the hidden slab ((0.80, 0.40, 1.00, 60, −2), vfov 56).
  - Heads sit at the same frame height, the hush runs across the cut, and the cover is a side-by-side of the two frames.
- Tell the coordinator the same day if Plan B is used.

---

## 10. Checklist: "What excellent means here"

| Item | Where this plan delivers it |
|---|---|
| Frame 1 is the empty room; something big lands by 0.3 s, close to the camera | S1. An empty attic with snowy windows, the gable window fully in frame, a sun patch and a dark subfloor. Plank band 1 slams down at 0.25 s right in front of the low camera, and the ridge beam slides over from behind it at 0.30. The wall pops 14° at 1.50 |
| A whole room transforms; a landing or reveal every 0.3-0.6 s; 8-12 storage moments | Floor, ridge, purlins, both knee walls, desk, wardrobe, eaves drawer, bed, hatch and collection wall all land or fill by 17.5 s, at 1/16-1/8-beat spacing. 12 storage moments (section 4), including the den itself |
| The camera never stops; a new angle every 2-4 s; quick eased swings; no hold over 1.5 s; never dwell on a blank panel | 17 gliding stations (19 holds) of 1.3-3.3 s, each travelling at least 0.35 m in the story half, with 0.30 s swings or hard cuts. The closed bay is never alone in frame: it always has the hairline and a figure or a landing (S13, S16) |
| Bright the whole way: every second ≥ 140, including nooks | Daylight ≥ 0.88. Den panel at 2× the LEDs, plus a fill and its own window. Shaft light, white-lined cavities and niche, and in sections the sun off, a key at 5 and a plain pale studio. P1 and P2 measure it first |
| One clear jaw-drop wow at 60-70%, big, 1.2-2 s, from the angle that shows it all | S12. The mirror lock at 31.05-32.25 (67.5-70.1%) inside the wow at 30.00-32.35, from the only angle that sees both sides of the panel, on the slab's centre line. The bay's own swing gets its moment at 21.15-22.45 (1.3 s, near-overhead, orbiting against it) |
| A stand-in uses the cleverest feature; no figure in a moving path | The teen presses, swings and enters the bay, and later peeks out. All sweeps were checked against both figures with FK, every 0.01 s for the crouch-walk (3.7, 6) |
| Colour from filled storage early; white or pale-grey shell, light wood, one muted accent; no cream, orange, dark wood or saturated walls | Books at 2.05 s, then tees, games and yarn by 5.3 s. White and pale-grey shell, oak and birch. Heather lilac only on the teen and three den textiles; near-neutral lamps |
| A sound on every landing; one or two playful effects; original music at about 120 BPM | The shot list's Sounds column. boing, bwomp and bonk. 120 BPM in music.json with the default loop copied in. latch2 as the new sound logo; the existing hush shapes the lock |
| The ending drifts into the exact frame-1 pose | S17 glides to P(3.95, 3.85, 0.38, 201, 12) at vfov 80, the S1 start pose, with an ease-out final swing |
| No on-screen text; no IP or logos; original music and sounds | Blank spines, sleeves and packs, logo-free shoes, a closed laptop, original plush shapes, a textless sky card. Music and sounds come from music.py, plus the new latch2 |
