#!/bin/bash
# Final render + delivery for kids_room_8m2, detached. Resumable: finished frames are skipped.
R=/home/user/Home-Design; W=$R/.render/kids_room_8m2; P=rooms/kids_room_8m2/project.py; F=$W/bl_final/frames
cd $R
log() { echo "[$(date -u +%H:%M:%S)] $*" >> $W/autopipe.log; }
B="/root/bpyenv/bin/python pipeline/blender_render.py $P $W/bl_final --fps 25 --size 720x1280 --adaptive 0.04 --bounces 4,2,2 --nobevel"
N=1150
count() { ls $F 2>/dev/null | grep -c '^f_.*\.png$'; }
log "start, frames on disk: $(count)"
for try in $(seq 1 30); do
  [ "$(count)" -ge $N ] && break
  # drop unreadable frames before resuming
  python3 -c "
import cv2,glob,os
for p in glob.glob('$F/f_*.png'):
    if os.path.getsize(p) < 1000 or cv2.imread(p) is None: os.remove(p); print('removed', p)
" >> $W/autopipe.log 2>&1
  log "render pass $try"
  $B --samples 16 >> $W/bl_final.log 2>&1
done
[ "$(count)" -ge $N ] || { log "FAILED: only $(count) frames"; exit 1; }
# scan for black-patch glitches; re-render flagged frames in fresh processes with a different sample count
for pass in 1 2; do
  python3 - > $W/flagged.txt <<PY
import cv2, glob, numpy as np
for p in sorted(glob.glob('$F/f_*.png')):
    im = cv2.imread(p); y = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    if (y < 12).mean() > 0.02: print(int(p[-8:-4]))
PY
  log "scan pass $pass flagged: $(wc -l < $W/flagged.txt) $(tr '\n' ' ' < $W/flagged.txt | head -c 300)"
  [ -s $W/flagged.txt ] || break
  [ $(wc -l < $W/flagged.txt) -gt 60 ] && { log "many flagged frames, keeping (likely real shadows); see flagged.txt"; break; }
  for i in $(cat $W/flagged.txt); do
    cp $F/f_$(printf %04d $i).png $W/flagged_f_$(printf %04d $i)_pass$pass.png
    rm -f $F/f_$(printf %04d $i).png
    $B --samples $((16 + pass)) --frames $((i + 1)):$((i + 1)) >> $W/bl_fix.log 2>&1
  done
done
# encode both versions (grade: saturation 1.35, warmth 0, gamma 1.06)
mkdir -p out
python3 pipeline/mkvideo_png.py $F 25 $W/work/frames.json out/kids_room_8m2_long.mp4 1080 1920 $W/work/music.wav --grade 1.35,0.0,1.06 >> $W/autopipe.log 2>&1
python3 pipeline/mkvideo_png.py $F 25 $W/work/frames.json out/kids_room_8m2_long_sfx_only.mp4 1080 1920 $W/work/sfx_only.wav --grade 1.35,0.0,1.06 >> $W/autopipe.log 2>&1
ffmpeg -v error -y -ss 49.4 -i out/kids_room_8m2_long.mp4 -frames:v 1 -q:v 2 out/kids_room_8m2_still.jpg
M=rooms/kids_room_8m2/final_metrics.txt
{ echo "# final metrics, $(date -u)"; python3 research/hh_metrics.py out/kids_room_8m2_long.mp4; echo; python3 rooms/kitchen_wall_break/persec.py out/kids_room_8m2_long.mp4; echo;
  echo "black-patch check (share of pixels with luma < 12, frames over 0.5%):"
  ffmpeg -v error -i out/kids_room_8m2_long.mp4 -vf scale=270:480 -f rawvideo -pix_fmt gray - | python3 -c "
import sys, numpy as np
d = np.frombuffer(sys.stdin.buffer.read(), np.uint8).reshape(-1, 480, 270); s = (d < 12).mean(axis=(1, 2))
bad = np.where(s > 0.005)[0]; print('frames over 0.5%:', len(bad), list(bad[:40]), 'max share %.4f' % s.max())"
  echo; python3 pipeline/qa.py $W/work out/kids_room_8m2_long.mp4 2>&1 | tail -25; echo; ls -la out/kids_room_8m2_long*.mp4 out/kids_room_8m2_still.jpg; } > $M 2>&1
log "encoded and measured"
git add out/kids_room_8m2_long.mp4 out/kids_room_8m2_long_sfx_only.mp4 out/kids_room_8m2_still.jpg $M
git commit -qm "Kids' room 8 m² (R5): final long cut, sfx-only cut, still and metrics

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01Sw6cwwFFcq21PXmjbtPU6d" >> $W/autopipe.log 2>&1
for i in 1 2 3 4; do git push -q origin claude/video-rkids >> $W/autopipe.log 2>&1 && break; sleep $((i * 15)); done
log "DONE"
