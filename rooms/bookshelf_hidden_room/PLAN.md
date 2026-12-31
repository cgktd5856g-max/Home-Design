<!-- id: V6 | one_line: A narrated explainer in a home. How a plain bookshelf becomes the door to a secret room: an x-ray shows the wasted closet behind the wall, the old door comes out, a steel frame and a floor pivot hinge go in, the shelf is built as a light door, one book is a lever that trips a hidden latch, and the secret room fills with a packed reading and gaming den. About 40 s, voiceover, realism kit, indoors. -->

## V6 How a Bookshelf Becomes a Hidden Room

**Why this one.** In GroundNUp's "How a X Becomes a Y" secret-room format, "How a Bookshelf Becomes a Hidden Room" has 17M views and "How a Painting Becomes a Secret Door" 16M (research/trends_dec31_2026_voiced.md). It's a room, which is our home ground. Pivoting bookcase doors are a common carpentry idea. Our room, mechanism and wording are original.

Visual style target (never commit it): https://i.ytimg.com/vi/lS_y1YZgiTY/oar2.jpg (subject only; ours is brighter, cleaner and fuller).

### Narration (voice.json; original wording; speed 1.1, gap 0.22, chain "pro"; the hook line has "gain": 1.5)
1. "How does a plain bookshelf… become the door to a secret room?"
2. "Behind this wall, there's a closet nobody uses. Wasted space."
3. "The old door comes out, and a steel frame goes in."
4. "At the bottom, a heavy pivot hinge. That's what lets the whole shelf swing."
5. "The shelf is built as a door: strong, but light enough to open with one finger."
6. "And the trick? One book is a lever. Pull it, and a hidden latch lets go."
7. "Behind it, the room fills up: a reading nook, a desk, and shelves for everything."
8. "Lights on. And when it closes, nobody can tell it's there."
9. "From outside, it's just a bookshelf. Would you build one?"

### Space
- A bright living room: white walls, pale oak floor, a sofa in dusty sage (the one muted accent), and a big built-in bookshelf of light oak, full of books with plain coloured spines (no letters) and a few plants.
- The x-ray cut is a clean section through the wall, showing the shelf on one side and the narrow wasted closet (about 1.6 x 2.4 m) on the other.
- The hidden den is packed smart storage:
  - a cushioned reading nook with drawers under it;
  - a wall desk with a monitor (a plain screen, no text) and a pegboard;
  - cubbies full of coloured boxes, games and folded blankets;
  - shelves to the ceiling and a warm-white LED strip (the light stays white, not orange).

### Beat sheet (about 40 s; the voice timing decides the exact seconds)
| Line | Picture |
|---|---|
| 1 | HOOK, mid-action by 0.3 s: a hand tips one book ('click'), and the whole shelf swings open on its pivot towards the lens, light spilling out from the glowing den ('hit'). A hard cut back to the closed shelf. |
| 2 | X-ray: the wall fades into a section and reveals the empty closet, dusty and dim but still above the brightness floor. A slow push in. |
| 3 | The old door pops out of its frame ('pop' and 'thud'). The steel frame drops in and bolts click on. |
| 4 | Close-up, slow motion: the pivot hinge seats into the floor plate ('clunk'), then a quick test swing of the bare frame. |
| 5 | The shelf door assembles: the box, the shelves, then the books filling in a fast cascade ('riffle', 'pop'). A finger pushes it and it glides. |
| 6 | Money shot, x-ray slow motion at about 0.5x: the lever book tilts, a cable pulls, the latch bolt slides back ('click', then 'ding'). |
| 7 | The den fills piece by piece with packed storage, each landing with a sound. The person is reading in the nook by the end. |
| 8 | The LED strips come on ('chime'). The shelf swings shut flush; the x-ray fades out and the seam vanishes. |
| 9 | Final wide of the living room with the shelf closed, and one book slightly out. A 2 s drift that loops to the hook. |

### Caption (in the post, never on screen)
"This bookshelf hides a whole room 🤫📚 Would you build one? #secretroom #homedesign #howitworks #satisfying #3danimation"

---

## Build notes (render session, 31 Dec)

### Layout as built
- Living room x 0..3.6, y 0..4.2, 2.7 m high. The east wall is a floor-to-ceiling light-oak bookshelf (x 3.30..3.60, y 0.40..3.95): a fixed south run, the pivot door (y 1.85..2.95, 1.10 wide, 2.25 high) with a fixed header above it, and a fixed north run.
- The sage sofa faces the shelf; a round marble coffee table (the stone surface), a sage-striped rug, a west window with a stone sill and slatted blinds casting slatted sun onto the floor and shelf.
- A 12 cm stud wall (x 3.60..3.72), then the closet/den: x 3.72..5.40, y 0.40..3.70 (1.7 x 3.3 m).
- Pivot: a floor plate and a head plate at (3.555, 2.80), 15 cm in from the door's north edge, 4 cm in from its den face. The long side swings into the den (80 degrees open), the short side into the living room. The swing zone in the den (x 3.72..4.55, y 1.85..2.85) is kept clear.
- Latch: the lever book (sage spine) at the free (south) end of the 5th bay; a cable from its back runs over a pulley and up the hollow free stile to a spring bolt that sits in a steel strike in the header. Pull the book and the bolt drops out of the strike.
- The den: a reading nook (bench with two drawers of blankets and games, cushions) on the east wall with three shelves above; a desk with a drawer pedestal, a monitor (abstract landscape, no text), a pegboard and two shelves on the north wall; a tall 3 x 7 cubby unit in the north-west corner; a pouf, a basket of blankets, a floor lamp and a rug in the south end; LED coves under the ceiling.

### X-ray: change from the plan
The x-ray is a hole in the stud wall (y 0.45..1.79, z 0.10..2.55) seen from inside the living room's south-east corner: the drywall and the whole south shelf run fade away (Blender: an object attribute "xa" mixed into every material), leaving the studs and cut plates, with pale cut faces top and bottom. The closet is seen through it. A side section was tried on paper first; from inside the room no single section angle shows both the shelf face and the den, so the "hole" reads better and keeps the camera inside for the fade out.

### Shot list
The final shot list, with the times as rendered, is in REPORT.md.
