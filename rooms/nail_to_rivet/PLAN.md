<!-- id: V4 | one_line: A narrated explainer. How a nail-shaped pin holds an airplane together: aluminium wire is cut and headed into a rivet in a machine, a hole is drilled through two wing sheets, and a rivet gun and bucking bar squash the tail into a second head (an x-ray section shows it mushroom). Rows of rivets zip across the wing, then a pull-back reveals a whole airliner. About 40 s, voiceover, realism kit. -->

## V4 How a Nail Becomes an Airplane Rivet

**Why this one.** The owner sent it: "How a Nail Becomes an Airplane Rivet" (Aviontra), 40M, the second most-viewed of every example. The idea is standard aircraft riveting (a cold-headed aluminium rivet, then a bucked tail), and our version is an original design.

Visual style target (never commit it): https://i.ytimg.com/vi/LuIEW21RW0Q/oar2.jpg

### Narration (voice.json; original wording; keep the facts)
1. "How does a tiny metal pin… hold an entire airplane together?"
2. "It starts as a coil of aluminium wire."
3. "A machine snips off a short piece, and slams one end flat into a head. Now it looks like a nail, without the point."
4. "On the wing, a hole is drilled through two sheets of metal, and the rivet slides in."
5. "Then a rivet gun hammers the head, while a heavy steel bar pushes back from the other side."
6. "The tail squashes flat into a second head. Now it can't come out either way."
7. "It clamps the sheets together so tightly, they act like one piece of metal."
8. "And a big airliner is held together by hundreds of thousands of them."

### Space
- A bright, clean factory corner: white walls, pale-grey machine, daylight. A heading machine with a wire coil feeding in.
- A bright hangar: white floor, big daylight doors, a wing section on stands, and a technician in a plain light-blue overall (no text or logos) at mid-distance with a rivet gun. A second person behind the wing holds the bucking bar (seen side-on).
- X-ray section views: two brushed-aluminium sheets cut in half, the rivet cut in half, so the tail visibly mushrooms.
- Final: a generic original airliner (white, one muted dusty-blue cheat line, NO text, logos, registration or flags) on a bright apron.

### Beat sheet (about 40 s: the narration's timing decides the exact seconds)
| Line | Picture |
|---|---|
| 1 | Hook: an extreme close-up of a shiny rivet spinning in the air. By 0.3 s it slams down into a hole in a wing panel close to the lens (a crisp metallic clink). Then pull back to show the wing. |
| 2 | A coil of bright aluminium wire unrolls and feeds into the machine. |
| 3 | Snip (a crisp cut), then the header punches: the head forms in one satisfying blow, with x-ray clarity. Rivets tumble out into a tray, PACKED, a satisfying pile. |
| 4 | The drill bites through two sheets (swarf curls); the rivet slides in. |
| 5 | The gun hammers in rapid bursts (rat-a-tat), and the bucking bar presses from behind. |
| 6 | X-ray section close-up: the tail squashes flat into a second head in slow motion. This is the money shot. |
| 7 | The sheets are shown as one: a subtle light sweep across the joined panel. |
| 8 | Rows of rivets zip across the wing in fast cascades (pluck ticks). Pull back through the hangar doors to the whole airliner on the apron; final drifting wide. |

### Caption (in the post, never on screen)
"How a tiny pin holds a whole airplane together ✈️🔩 #engineering #howitworks #aviation #satisfying #3danimation"

---

## Build notes (render session, 29 Dec)

**Voice** (`voice.json`, am_michael, speed 1.05, gap 0.35): the plan's 8 lines, with lines 3 and 6 split at the sentence
break so each sentence has its own timing. Spoken "aluminum" (US voice). Voice ends at 40.12 s; DUR = 42.2 s.

**Layout** (metres; x east, y north, z up). One set, real scale.
- Apron outdoors (HDRI sky, sun from the south-east): an original twin-engine airliner, nose west, centre (0, 0).
  White, one dusty-blue tail fin and cheat line, no text/logos/registration.
- Hangar north of it (south wall y = 25, door opening x -25..25), white inside, pale epoxy floor, skylights.
  - Factory corner (south-west, behind the wall, a window with blinds -> slatted sun): wire coil on a reel, a pale-grey
    heading machine with a dusty-blue band, an x-ray front window, a tray of rivets.
  - Wing workstation (inside the door, east): an open wing-skin panel on stands (skin top z = 1.75), technician on a
    step platform with the rivet gun, a second technician under the panel with the bucking bar.
- Rivet at real scale: 6.4 mm shank, 2 + 2 mm sheets, 9.6 mm tail -> bucked to a 10.4 mm x 3.4 mm button.
  The squash is a true deformation (Blender shape keys from an analytic mapping; the preview scales the tail piece).

**Shot list** (voice lines in quotes; times in s)
| Time | Line | Shot |
|---|---|---|
| 0.00-1.75 | 1 "How does a tiny metal pin..." | Macro on the airliner's left wing skin, rows of rivets receding to the fuselage. A shiny rivet spins down and slams into its hole at 0.28 s close to the lens (clink + thud). Slow push. |
| 1.75-4.30 | 1 "...hold an entire airplane together?" | One continuous crane up and back from the wing to a high 3/4 wide of the whole airliner on the apron, hangar behind. |
| 4.30-7.10 | 2 "It starts as a coil of aluminum wire." | Factory corner, slatted sun. The coil spins on its reel, wire runs over the guide pulley into the machine. Slide along the wire. |
| 7.10-9.30 | 3a "A machine snips off a short piece," | Close on the machine: the front window fades to x-ray; the wire feeds down; the cutter snips (8.55); the slug drops into the die. |
| 9.30-12.00 | 3a "...and slams one end flat into a head." | Macro of the die: the punch slams (10.40), the head forms in one blow; the punch lifts and the rivet pops out. |
| 12.00-13.45 | 3b "Now it looks like a nail, without the point." | The rivet stands on the plate; a translucent ghost nail overlaps it; the ghost's point blushes coral and dissolves. |
| 13.45-15.00 | (3b tail) | Rivets pour down the chute into the tray: the PACKED moment. |
| 15.00-16.00 | 4 "On the wing," | The wing workstation, both technicians, the airliner through the door. |
| 16.00-18.40 | 4 "a hole is drilled through two sheets of metal," | X-ray section: the drill bites through sheet 1 then sheet 2; swarf curls fly. |
| 18.40-20.20 | 4 "and the rivet slides in." | Section: the rivet slides into the hole and seats (tink). |
| 20.20-22.55 | 5 "Then a rivet gun hammers the head," | Mid 3/4 of the technician on the platform, both hands on the gun; rat-a-tat bursts. |
| 22.55-24.10 | 5 "while a heavy steel bar..." | Side-on under the panel: the second technician holds the bar up to the tail. |
| 24.10-25.85 | 5 "...pushes back from the other side." | Section: amber pulses from the gun above, a blue push from the bar below. |
| 25.85-28.85 | 6a "The tail squashes flat into a second head." | MONEY SHOT: section macro, slow orbit; the tail mushrooms at about 0.4x speed, then snaps back to normal speed. |
| 28.85-31.10 | 6b "Now it can't come out either way." | A ghost rivet tries up (blocked by the new head, coral flash, rewinds), then down (blocked by the factory head). |
| 31.10-33.70 | 7 "It clamps the sheets together so tightly," | Section: the small gap between the sheets closes; a cool-blue pressure glow spreads along the joint. |
| 33.70-36.00 | 7 "they act like one piece of metal." | The line between the sheets fades, both cut faces turn one colour, a light sweep runs across the joined panel, x-ray closes. |
| 36.00-38.20 | 8 "And a big airliner is held together..." | Close along the fuselage side: rows of rivets zip across the panels in cascades (pluck ticks). |
| 38.20-40.20 | 8 "...by hundreds of thousands of them." | Fast pull back and up to the whole airliner; glint cascades sweep over the wing and fuselage. |
| 40.20-42.20 | (end) | Final drifting wide of the airliner and hangar. |

**Changes after the coordinator check (29 Dec):** zinc-chromate primer green on the ribs, spar and doubler (sheet 2) with its
cut face; anodised gold/blue/violet rivets in the tray and bins; a dusty-blue header machine with bevelled edges and
satin steel tooling; a feed close-up (7.10-8.40) and a snip close-up (8.40-9.30) before the punch; brushed-grey metal
cut faces on the rivet and skin; the bucking-bar shot (22.55-24.10) is a side-on macro between the ribs with the hands
out of frame; a gun-tip close-up at 21.40; the hook camera 6.5 cm from the hole with the rivet spinning at the lens.
