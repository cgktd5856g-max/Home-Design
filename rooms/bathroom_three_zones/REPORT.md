# One Bathroom, Three Zones (short): report

## What was built
A 2.80 x 3.40 m family bathroom split into three zones by a round oak towel tower, with two 3-leaf telescoping oak doors that slide out of a spine:
- **NW (teen):** a walk-in shower, a round mirror and a blush tiled niche.
- **NE (adult):** a basin on the east wall, a WC on the north wall and a window.
- **S (child):** a double vanity on the west wall with a toe-kick step, plus the entry door.

The tower turns 90 degrees and the doors dock leaf by leaf, closing the room into a T. Each zone then gets its own lit moment. The doors retract and the shot slides back to the opening frame for the loop.

The look is a white and pale-grey shell with light-oak wood. The blush accent is on the towels, the mats and one niche. The rest of the colour comes from the filled towel shelves and baskets.

- Video: 18.0 s, 1080x1920, 25 fps.
- Files:
  - `out/bathroom_three_zones_short.mp4` (19.3 MB)
  - `out/bathroom_three_zones_short_sfx_only.mp4` (19.3 MB)
  - `out/bathroom_three_zones_still.jpg` (frame at 17.6 s)

## Shot list
| Time (s) | Shot | What happens |
|---|---|---|
| 0.00-2.00 | S1, wide from the entry, high | Empty room; pieces fly in and land (first move at 0.2 s) |
| 2.25-4.20 | S2, push-in | Tower, spine, vanity and shower build |
| 4.45-6.40 | S3 | Storage fills: towels and baskets |
| 6.60-7.85 | S4, cabinet close | Cabinet opens at 6.70; bottles land at 6.80, 7.00 and 7.25 on beats; shuts at 7.50 |
| 7.85-9.45 | S5, from the entry | Door opens and the family walks in; shoulder bump at 8.28 |
| 9.70-12.95 | S6, crane to top-down | Tower turns at 11.50; W doors dock at 11.75/11.875/12.00, E doors at 12.25/12.375/12.50; hold on the finished T with all three people visible |
| 12.95-13.70 | S7 | Shower zone (teen) |
| 13.70-14.55 | S8 | Vanity and step zone (child) |
| 14.55-15.40 | S9 | Basin and WC zone (adult) |
| 15.40-18.00 | S10, wide | Doors retract at 16.55-17.00; tower lights at 17.15; slide back to S1 for the loop |

## Final metrics (`final_metrics.txt`, on the final mp4)
| Metric | Value | Target | Result |
|---|---|---|---|
| dmed (motion) | 9.7 | ≥7.5 | ok |
| s10 (clear-change share) | 0.46 | ≥0.39 | ok |
| calm (longest near-still stretch) | 0.0 s | ≤1.8 | ok |
| camera | 9.44 | ≥1.8 | ok |
| fb (first clear move) | 0.2 s | ≤0.4 | ok |
| lum | 160 | 138-178 | ok |
| sat | 0.20 | 0.17-0.38 | ok |
| warm | 30.2 | 22-57 | ok |
| len | 18.0 s | 34-46 | OFF; that target is for the long cut, and this is the short |

Per-second brightness: 162 157 162 156 154 158 168 167 170 163 156 165 162 149 152 157 152 166. The lowest second is 149, at 13 s in the shower shot; the coordinator asked for 150+, so it is about 1 under. There are no near-still stretches.

Black-patch check: no frame has more than 0.5% of pixels under luma 12. The worst frame (frame 317) is 0.16%.

## Render
- Blender Cycles at 720x1280, 16 samples, adaptive 0.04, bounces 4,2,2, upscaled and graded `1.35,0.02` in the encode.
- Started 14:13:46 and finished 17:55:14: 3 h 41 min for 450 frames, at about 29.8 s a frame. All on CPU, at no cost.
- No dark frames needed a re-render.

## Honest notes
- **Gate scores** were modest: plan critic 5 then 6; preview review 6 then 6; Blender review 6. Every fix those reviews asked for was applied, but no reviewer saw the final cut.
- **Two sound events land off their visible moment** (`qa.py`):
  - `nw_towel` lands 0.64 s late and `kcup` 0.36 s early. Both fall inside the short S7/S8 zone shots, so the visible change is the cut at 13.84 s.
  - The ripple chimes after 17.15 are spaced 0.1 s apart against a single light change. This is by design.
- **A tiny dark speck** (under 0.1% of pixels) shows near the bottom centre of the top-down shot at about 12.4-12.8 s. I didn't find its cause.
- **Shower shot brightness** (13 s) is 149, against the coordinator's 150+.

## Lessons for next time
- Knit texture 5 needs `p=(axis, period)`. A single value divides by zero and fills the frame with yellow-green garbage.
- When a turning piece blocks the camera path between closed zones, use hard cuts, not swings: a camera swing through the tower always clipped it.
- In this white room, the code preview read about 30 brighter than Blender. Judge brightness from a Blender look test, not the preview.
- In an all-white bathroom, a light-oak floor plus striped accent mats is what lifts saturation into range. White tile alone sat at about 0.05.
- A sound event that lands inside a shot of 1 s or less gets swallowed by the cut. Keep landings at least 0.3 s from a hard cut.
