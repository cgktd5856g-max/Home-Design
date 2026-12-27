# N6: The 3 x 3 m Bedroom Full of Surprises (report)

Branch `claude/video-surprises`. Deliverables:
- `out/bedroom_full_of_surprises_long.mp4`: 40.0 s, 1080x1920, original music and sounds
- `out/bedroom_full_of_surprises_long_sfx_only.mp4`
- `out/bedroom_full_of_surprises_still.jpg`
- `rooms/bedroom_full_of_surprises/final_metrics.txt`

## What I built
A 3.0 x 3.2 m bedroom: a white shell, light oak and one sage accent. All the colour comes from what is stored. The room builds from empty, then shows seven pieces of hidden storage, one after another:
1. a lift-up queen bed on gas struts with a packed base;
2. a sliding headboard niche with books and a lamp;
3. a fold-down desk behind a wardrobe door that swings 178° flat, and a stool that rolls out of the window seat;
4. a mirror door over a jewellery and make-up cabinet;
5. a window-seat lid over shoes and bags;
6. a plinth drawer of towels with a step stool that lifts out, then the top flaps over boxes, linen and a hat box;
7. a bedside pull-out holding a laundry basket.

A woman uses each one. Everything closes in a cascade, she lies back on the pillows to read, and the video ends on a slow wide shot of the tidy room that loops. The layout and the paths of every moving part are in `PLAN.md`, under "As built".

## Shot list (40.0 s)
| Time (s) | Shot | What happens |
|---|---|---|
| 0.00-1.70 | Hook: frame 1 close on her back, whipping back by 0.22 s | Bare room; the sage bed base slams in at 0.24, then the mattress and headboard |
| 1.90-3.30 | Bed foot, push-in | Bedding, pillows, throw, book, plant; she sits on the bed edge |
| 3.50-5.60 | Bed side looking west, then the bay | Four wardrobe modules slide in; the hanging bay fills and its doors slam |
| 5.80-7.50 | Aisle, north-west | Window seat, bedside, blinds run down (striped sun), cushion, plant |
| 7.70-9.20 | High south-west corner | Rug unrolls, pendant drops |
| 9.40-12.60 | Level side view, then a higher look in | 1: the bed lifts on hissing struts; the packed base; a deep thud as it shuts |
| 12.80-15.90 | Aisle, then over the bed | 2: headboard panels slide apart; the niche lights up |
| 16.10-20.10 | Side-on, over the bed, then 3/4 from the north | 3: door swings round, the desk folds down, its light comes on; the stool rolls out; she works |
| 20.30-23.15 | Aisle north, two angles (hard cut at 23.15) | 4: mirror opens on the jewellery and make-up cabinet; she browses |
| 23.35-26.90 | Aisle, then straight down | 5: the window-seat lid lifts on shoes and bags |
| 27.10-30.20 | The aisle at floor level, then a hard cut up to the top flaps | 6: towel drawer, step stool out, top flaps over boxes |
| 30.40-32.80 | Aisle, two angles | 7: the bedside pulls out on a laundry basket |
| 33.00-36.80 | Over the bed, two angles | Cascade close; she lies back, the headboard shuts, she picks up the book (3/4 view) |
| 37.00-40.00 | High south-east corner, drifting | Final wide; loops |

## Final hh_metrics (music cut)
All nine pass: dmed 8.6, s10 0.42, calm 1.6 s, camera 7.37, fb 0.2 s, lum 178, sat 0.19, warm 31.0, len 40.0 s.
- Every second is at least 162 grey luma (the darkest is at 32 s), and none is under 140.
- Near-black pixels (luma < 12): at most 1.3% of a frame (frame 756), in ordinary shadows. 37 frames are over 0.5%.
- Sound sync (qa.py): every event within ±94 ms of its frame. Full output is in `final_metrics.txt`.

## Render
- Blender Cycles: 720x1280, 16 samples, adaptive 0.04, bounces 4,2,2, no bevel, upscaled to 1080x1920.
- About 31.7 s a frame, 1000 frames: about 8.8 h of render time and 9.3 h on the clock (21:27-06:43 UTC).
- The container restarted twice, at 03:22 and at about 04:10. Each time I resumed from the frames on disk and lost no frames.
- Grade: saturation 1.55, warmth 0.04, gamma 0.93. The first encode, without gamma, measured lum 182, above the 178 target.

## Honest notes
- Review gates: Gate 1 (preview) reached 7.5/10 after the 3 allowed rounds, not 8. Gate 2 (Blender stills) scored 6/10, and its fixes were applied. The coordinator's four fixes were then applied: a 3/4 reading pose, no head close-up at 12-13 s, no cropped arm in the mirror shot, and all seven surprises clear.
- Two dark spots got through the render and were fixed in 2D, not re-rendered:
  - Frame 445 (17.8 s), in the camera swing between two desk angles, was almost all black, probably because the camera passed through a panel (not traced). I replaced it with its neighbour, 446.
  - In frames 403-426 (16.1-17.0 s), the swinging mirror door reflected the open area behind the camera, which has no wall, as a black wedge of up to 5% of the frame. I inpainted it from the reflected room around it, so the mirror reads as pale wall and wood. The original frames are kept in `.render/`.
- The kit people have plain heads and mitten hands. To hide this, she stays at mid-distance in 3/4 or rear views, and no shot is a frontal face close-up.
- Frame 1 is the empty room with her back to the camera, and it whips back by 0.22 s. That is a judgment call: the format opens on an empty room, and the whip gives the 0.2 s first movement.
- Shared code: `pipeline/music.py` got one new sound, `bs_hiss` (the gas-strut hiss). No existing name was changed.

## Lessons for next time
- hh_metrics measures fb on grey luma, so the frame-1 whip-back needs a mean luma change above 10 in its first 0.2 s, not just a colour change.
- A mirror door reflects whatever is behind the camera. Close the room's open side (or put a backdrop wall there) for every shot where a mirror swings into view, or the mirror shows black.
- Run the black-frame scan on the camera swings between stations as well: a lerp swing can pass through a panel for one frame, and a re-render at more samples does not fix that.
- A waiter's `pgrep -f` pattern must match how the script was launched (a relative path), or the waiter exits at once.
- A container restart kills the render and its waiter but keeps `.render/`. A resumable autopipe that skips finished frames loses nothing: check the last PNGs open, then restart it.
- Previews with `ROOM_SUB=1` take about 8-10 min. Use them for every review round.
- Film a plinth drawer from the aisle at floor level, not from over the bed: the bed edge hides it.
- A prop flown a long way to the hands reads badly. Place it within reach, and have her pick it up.
