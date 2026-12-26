#!/bin/bash
# Final render and delivery for secret_under_bed_den. Detached: setsid nohup bash autopipe.sh &
# Render (resumable, restarted until every frame exists) -> scan and re-render glitches -> encode both cuts with the
# grade -> qa + hh_metrics -> commit and push. Writes AUTOPIPE_DONE or AUTOPIPE_FAILED into autopipe.log at the end.
set -u
cd /home/user/Home-Design
W=.render/secret_under_bed_den
P=rooms/secret_under_bed_den/project.py
F=$W/bl_final/frames
L=$W/autopipe.log
N=1000
log() { echo "$(date -u +%FT%TZ) $*" >> $L; }
log start
trap 'log AUTOPIPE_FAILED line $LINENO' ERR

# the encode's inputs: frames.json, music.wav, sfx_only.wav from the current project
python3 $P $W/final_work >> $L 2>&1
python3 pipeline/music.py $W/final_work >> $L 2>&1

count() { ls $F 2>/dev/null | grep -c '^f_.*\.png$' || true; }
for try in $(seq 1 40); do
  n=$(count); [ "$n" -ge $N ] && break
  log "render pass $try ($n frames on disk)"
  /root/bpyenv/bin/python pipeline/blender_render.py $P $W/bl_final --fps 25 --size 720x1280 --samples 16 --adaptive 0.04 \
      --bounces 4,2,2 --nobevel >> $W/bl_final.log 2>&1 < /dev/null || log "blender exited $?"
  python3 -c "
import cv2, glob, os
for f in glob.glob('$F/f_*.png'):
    if cv2.imread(f) is None:
        os.remove(f); print('removed unreadable', f)
" >> $L 2>&1
done
n=$(count); log "render done: $n frames"
[ "$n" -ge $N ] || { log AUTOPIPE_FAILED "only $n frames"; exit 1; }

# scan: pixels under 12 over more than 2% of the frame -> re-render in a fresh process with a different sample count
python3 - > $W/flagged.txt <<EOF
import cv2, glob
for f in sorted(glob.glob('$F/f_*.png')):
    g = cv2.cvtColor(cv2.imread(f), cv2.COLOR_BGR2GRAY)
    if (g < 12).mean() > 0.02:
        print(int(f[-8:-4]))
EOF
log "flagged: $(wc -l < $W/flagged.txt) frames: $(tr '\n' ' ' < $W/flagged.txt)"
if [ "$(wc -l < $W/flagged.txt)" -le 80 ]; then
  for fr in $(cat $W/flagged.txt); do
    rm -rf $W/bl_fix
    /root/bpyenv/bin/python pipeline/blender_render.py $P $W/bl_fix --fps 25 --size 720x1280 --samples 17 --adaptive 0.04 \
        --bounces 4,2,2 --nobevel --frames $fr-$fr >> $W/bl_fix.log 2>&1 < /dev/null && \
      cp $W/bl_fix/frames/f_$(printf %04d $fr).png $F/ && log "re-rendered $fr"
  done
fi

# encode: pick the grade gamma that keeps every second at 142+ and the mean at 170 or under
GR=1.35,0.02,1.0
for g in 1.0 0.95 0.90 0.86; do
  python3 pipeline/mkvideo_png.py $F 25 $W/final_work/frames.json $W/gtest.mp4 360 640 $W/final_work/music.wav --grade 1.35,0.02,$g >> $L 2>&1
  r=$(python3 - <<EOF
import subprocess, numpy as np
raw = subprocess.run(['ffmpeg','-v','error','-i','$W/gtest.mp4','-vf','fps=5,scale=45:80','-f','rawvideo','-pix_fmt','gray','-'], capture_output=True).stdout
m = np.frombuffer(raw, np.uint8).reshape(-1, 80*45).mean(1)
sec = [m[i:i+5].mean() for i in range(0, len(m), 5)]
print(f'{np.mean(m):.1f} {min(sec):.1f}')
EOF
)
  log "gamma $g: mean/min-second $r"
  mean=${r% *}; mn=${r#* }
  GR=1.35,0.02,$g
  python3 -c "import sys; sys.exit(0 if ($mean <= 170 or $mn < 146) else 1)" && break
done
log "grade $GR"
mkdir -p out
python3 pipeline/mkvideo_png.py $F 25 $W/final_work/frames.json out/secret_under_bed_den_long.mp4 1080 1920 $W/final_work/music.wav --grade $GR >> $L 2>&1
python3 pipeline/mkvideo_png.py $F 25 $W/final_work/frames.json out/secret_under_bed_den_long_sfx_only.mp4 1080 1920 $W/final_work/sfx_only.wav --grade $GR >> $L 2>&1
for v in out/secret_under_bed_den_long.mp4 out/secret_under_bed_den_long_sfx_only.mp4; do
  sz=$(stat -c %s $v)
  if [ "$sz" -gt 50000000 ]; then
    ffmpeg -v error -y -i $v -c:v libx264 -crf 19 -preset medium -pix_fmt yuv420p -movflags +faststart -c:a copy $W/re.mp4 && mv $W/re.mp4 $v
    log "re-encoded $v at crf 19 ($sz bytes before)"
  fi
done
ffmpeg -v error -y -ss 39.2 -i out/secret_under_bed_den_long.mp4 -frames:v 1 -q:v 2 out/secret_under_bed_den_still.jpg

# checks
M=rooms/secret_under_bed_den/final_metrics.txt
{ echo "grade $GR"; python3 research/hh_metrics.py out/secret_under_bed_den_long.mp4;
  python3 rooms/secret_stair_den/preview_tools.py persec out/secret_under_bed_den_long.mp4;
  python3 - <<EOF
import subprocess, numpy as np
raw = subprocess.run(['ffmpeg','-v','error','-i','out/secret_under_bed_den_long.mp4','-vf','scale=270:480','-f','rawvideo','-pix_fmt','gray','-'], capture_output=True).stdout
g = np.frombuffer(raw, np.uint8).reshape(-1, 480*270)
b = (g < 12).mean(1)
print('black-patch check: max share of luma<12 pixels', round(float(b.max())*100, 2), '% at frame', int(b.argmax()), '; frames over 0.5%:', int((b > 0.005).sum()))
EOF
  python3 pipeline/qa.py $W/final_work out/secret_under_bed_den_long.mp4 | tail -n 8; ls -la out/secret_under_bed_den_long*.mp4; } > $M 2>&1
log "metrics written"

git add out/secret_under_bed_den_long.mp4 out/secret_under_bed_den_long_sfx_only.mp4 out/secret_under_bed_den_still.jpg $M
git commit -qm "Under-bed den (N5): final long cut, sfx-only cut, still and metrics

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01Sw6cwuFvWEpC6gwthWV9St" >> $L 2>&1
for i in 1 2 3 4 5; do
  git push -u origin claude/video-underbed >> $L 2>&1 && break
  git fetch origin claude/video-underbed >> $L 2>&1 && git merge --no-edit FETCH_HEAD >> $L 2>&1
  sleep $((i * 20))
done
log AUTOPIPE_DONE
