<!-- id: E1 | one_line: An explainer told without words. A big tree stands on the plot and can't be cut down, so a bright modern home is built around it. X-ray ground shows the piles placed between the roots, a ghost slab shows why a normal slab fails, and a flexible collar lets the trunk sway through the roof. Then a living room with a round storage bench is built around the trunk. About 40 s, realism kit, outdoors. -->

## E1 They Couldn't Cut the Tree Down, So They Built Around It

**Why this one.** "You can't cut the tree down, so you have to build around it" got 845K in 1 day, the fastest-rising home explainer this month (`research/trends_dec28_2026_explainers.md`). It's a new kind of space for us: a tree through the middle of a living room.

Visual style target (never commit it): https://i.ytimg.com/vi/uTA0DR0vC3s/oar2.jpg

### How we explain without words
- **X-ray ground.** The lawn becomes a clean cutaway section (a pale sandy soil face, roots in warm brown) so the viewer sees underground.
- **Wrong-way ghost.** A translucent pale slab drops straight over the roots. The roots flash a soft red, the slab cracks and the tree leans. Then everything rewinds (a reverse whoosh), and the right way follows.
- **Demonstration.** A gust of wind (leaves rustle, grass ripples) makes the trunk sway, and the rubber collar at the floor and roof flexes with it.

### Space
- A bright lawn with a mature leafy tree (a Poly Haven `island_tree_0x` or `jacaranda_tree`, CC0, kept in green leaf) and a soft blue HDRI sky.
- A single-storey modern home, about 8 × 6 m: white render and walls, light oak floor and ceiling, big glass. One muted accent: sage.
- The trunk rises through a round glass atrium in the living room and out through a round roof opening.

### Beat sheet (about 40 s, no end card, no text)
| Time | Beat |
|---|---|
| 0-1 s | **Hook.** Frame 1: the big tree alone on the lawn, a man at mid-distance (rear 3/4) looking up at it. By 0.3 s a large white floor-slab section slams down close to the lens. It stops short of the trunk and leaves a neat ring of space. |
| 1-8 s | **Why the gap (x-ray).** The ground turns to a cutaway and shows the roots spreading wide. The ghost solid slab drops over them: the roots flash soft red, a crack runs through the slab and the tree tilts. Rewind. Slim screw piles then twist down BETWEEN the roots, one by one with thunks, and the slab settles on the piles, floating clear of the roots. |
| 8-15 s | **Build around it.** Walls, big glass and a flat roof land. Around the trunk, curved glass atrium panes slot in, a black rubber collar rings the trunk at the floor, and the roof's round opening gets a flexible collar. |
| 15-19 s | **Sway demo.** Wind gusts: the crown sways, the trunk moves a little, and the collars flex. A close, clean look at the floor collar (the gap gives room). |
| 19-31 s | **The room.** A living room builds around the tree: a round oak bench circling the atrium with deep drawers that pull out PACKED (blankets, books, board games), a full storage wall of packed cubbies and baskets, a sofa, a rug, plants, and a kitchen run with open shelves filling. |
| 31-36 s | The man walks in and sits on the round bench (3/4, mid-distance), leaning back and looking up the trunk to the leaves through the roof. Warm-white lights come on (keep it BRIGHT). |
| 36-40 s | Final drifting wide, outside: the white house with the tree crown rising from the middle, lights glowing. |

### Caption (in the post, never on screen)
"They couldn't cut the tree down… so they built the house around it 🌳🏠 Did you catch why the floor has a gap? 👇 #architecture #howitworks #homedesign #3danimation #satisfying"

---

## Session build notes (claude/video-aroundtree)

### Changes from the plan, and why
- **The tree.** Poly Haven `island_tree_01` (CC0, pale bark, green leaf), scaled 2.5x across and 3.6x up (about 18 m tall,
  12 m wide), so its crown starts above the roof. Faces of the crown that still hang below the roof inside the footprint
  are pruned in `world_hook`. The jacaranda was rejected: its dark trunk forks at 2.5 m, below any roof.
- **The x-ray is a scan, seen from a 3/4 overhead.** A glowing ring sweeps out from the trunk and peels the lawn away in
  rings, showing the roots spreading radially across a pale sand pit. A section view could not show piles going *between*
  roots (in 2D every pile crosses a root); from above the piles land in the gaps between the radial roots.
- **The hook slab lifts aside** (an exploded-view move) for the x-ray, then settles back with the other three quadrants.
- **Collars.** Floor collar = a clamp ring on the slab edge, two soft bellows rings and a skirt hugging the trunk; roof
  collar = a clamp ring and a bellows ring at the round opening. The inner rings follow the trunk's sway (the sway pivot
  is 1 m below ground, so the collar moves a few cm while the crown moves about half a metre).
- **The man** watches from the lawn in the first 9 s (rear 3/4), is hidden while the walls are up, and walks in through
  the opened glass slider at 31.7 s, sits on the bench and leans back to look up the trunk.

### Shot list (40.0 s)
| # | Time (s) | Camera | What happens |
|---|---|---|---|
| 0 | 0.00-1.10 | low from the SW, push-in, looking up the tree | Hook: tree, man in rear 3/4; the SW slab quadrant slams down by the lens at 0.28 s, stopping short of the trunk |
| 1 | 1.25-2.45 | 3/4 overhead from the SE | The slab lifts aside; the x-ray ring sweeps out (1.45-2.05) and peels the lawn: roots spread wide |
| 2 | 2.60-4.70 | same side, closer | Ghost slab drops (2.98), roots flash coral, crack (3.18), the tree leans; rewind (3.95-4.50) |
| 3 | 4.85-7.40 | low over the pit from the SSE | 16 screw piles spin down between the roots, one every 0.13 s |
| 4 | 7.55-9.35 | at pit level under the slab edge | The four quadrants settle on the piles (7.70-8.36), floating clear of the roots; the lawn scans back (8.70-9.20) |
| 5 | 9.50-11.40 | wide from the SE | Walls slide in (W, N, E), window, blind, the south glass frames and panes |
| 6 | 11.55-13.40 | inside, no roof yet | Six curved atrium panes slide down; the floor collar rings land (12.68-13.16) |
| 7 | 13.55-15.20 | high from the SE | Roof halves slide in from E and W; opening ring; roof collar rings |
| 8 | 15.35-16.70 | low from the S, looking up | The gust: wisps streak past, the crown sways |
| 9 | 16.85-19.00 | inside, close on the trunk, drifting | The floor collar squashes and stretches as the trunk sways (hard cut out) |
| 10 | 19.15-21.40 | from the N looking SW | Oak floor sectors cascade round the trunk, rug unrolls, sofa, cushions, coffee table, lamp, plant (hard cut out) |
| 11 | 21.55-24.00 | high from the SE | 12 bench facets land round the atrium, then the cushions |
| 12 | 24.15-26.80 | low from the S | Four bench drawers pull out packed (blankets, books, games, toys) |
| 13 | 26.95-29.20 | from the NW, sliding E | Storage wall: carcass, five rows of packed cubbies fill, two baskets pull out (hard cut out) |
| 14 | 29.35-31.30 | facing the E wall | Kitchen run, marble top, sink, open shelves fill, pantry door opens on packed shelves, two drawers open |
| 15 | 31.45-35.90 | 3/4 from the SW inside | The slider opens; the man walks in, sits on the bench, leans back and looks up the trunk; lights on (34.6) |
| 16 | 36.05-40.00 | wide from the S, craning up | The house with the crown rising from its middle, lights glowing, crown in a light breeze |
