#!/bin/bash
# Final render + scan + encode + metrics + push for million_people_building. Resumable: re-run picks up where it stopped.
cd /home/user/Home-Design
S=million_people_building
P=rooms/$S/project.py
W=.render/$S
F=$W/final
LOG=$W/autopipe.log
BL=/root/bpyenv/bin/python
NFR=1085
echo "autopipe start $(date -u)" >> $LOG
mkdir -p $W/work
python3 $P $W/work > /dev/null 2>&1
python3 pipeline/music.py $W/work >> $LOG 2>&1
cp rooms/$S/voice.wav $W/work/voice.wav
python3 rooms/$S/musicgain.py $W/work 0.72 >> $LOG 2>&1
python3 pipeline/voice.py mix $W/work >> $LOG 2>&1

count() { ls $F/frames 2>/dev/null | grep -c '^f_.*png$'; }
tries=0
while [ "$(count)" -lt $NFR ] && [ $tries -lt 30 ]; do
  tries=$((tries+1))
  echo "render pass $tries ($(count) frames) $(date -u)" >> $LOG
  python3 - <<'PY' >> $LOG 2>&1
import glob, os, cv2
for f in glob.glob('.render/million_people_building/final/frames/f_*.png'):
    if cv2.imread(f) is None:
        os.remove(f); print('removed broken', f)
PY
  $BL pipeline/blender_render.py $P $F --fps 25 --size 720x1280 --samples 16 --adaptive 0.04 --bounces 4,2,2 --nobevel >> $W/bl_final.log 2>&1
  sleep 5
done
echo "render done: $(count) frames $(date -u)" >> $LOG

# black-glitch scan: pixels under 12 over 2% of the frame -> re-render once with 17 samples in a fresh process
python3 - <<'PY' > $W/flagged.txt
import glob, cv2, numpy as np
for f in sorted(glob.glob('.render/million_people_building/final/frames/f_*.png')):
    g = cv2.cvtColor(cv2.imread(f), cv2.COLOR_BGR2GRAY)
    if (g < 12).mean() > 0.02:
        print(int(f[-8:-4]))
PY
echo "flagged: $(wc -l < $W/flagged.txt) frames: $(tr '\n' ' ' < $W/flagged.txt)" >> $LOG
if [ -s $W/flagged.txt ] && [ ! -f $W/fixed.done ]; then
  mkdir -p $W/fix
  for n in $(head -n 120 $W/flagged.txt); do
    rm -rf $W/fix/frames; $BL pipeline/blender_render.py $P $W/fix --fps 25 --size 720x1280 --samples 17 --adaptive 0.04 --bounces 4,2,2 --nobevel --frames $n:$n >> $W/bl_fix.log 2>&1
    f=$(printf "f_%04d.png" $n)
    [ -f $W/fix/frames/$f ] && cp $W/fix/frames/$f $F/frames/$f && echo "re-rendered $n" >> $LOG
  done
  touch $W/fixed.done
fi

# encode both versions (ramped lift on dim seconds, grade, punch), size fallback
mkdir -p out
GRADE=${GRADE:-1.25,0.02,1.05}
for v in long:final_voice.wav long_voice_sfx:final_voice_sfx.wav; do
  name=${v%%:*}; wav=${v##*:}
  python3 rooms/$S/encode.py $F/frames 25 $W/work/frames.json $W/work/$wav out/${S}_$name.mp4 --grade $GRADE --crf 20 --target 150 >> $LOG 2>&1
  for crf in 21 23; do
    sz=$(stat -c %s out/${S}_$name.mp4)
    if [ "$sz" -gt 50000000 ]; then
      ffmpeg -v error -y -i out/${S}_$name.mp4 -c:v libx264 -crf $crf -preset medium -pix_fmt yuv420p -movflags +faststart -c:a copy out/${S}_$name.tmp.mp4 && mv out/${S}_$name.tmp.mp4 out/${S}_$name.mp4
      echo "re-encoded $name at crf $crf" >> $LOG
    fi
  done
done
ffmpeg -v error -y -ss 42.4 -i out/${S}_long.mp4 -frames:v 1 -q:v 2 out/${S}_still.jpg

# metrics
{ echo "== hh_metrics (long)"; python3 research/hh_metrics.py out/${S}_long.mp4
  echo "== brightness / stills / black patches"; python3 rooms/$S/bright.py out/${S}_long.mp4
  echo "== qa"; python3 pipeline/qa.py $W/work out/${S}_long.mp4
  echo "== render"; grep -E "^frame" $W/bl_final.log | tail -n 1
  ls -la out/${S}_*; } > rooms/$S/final_metrics.txt 2>&1

# push
git add out/${S}_long.mp4 out/${S}_long_voice_sfx.mp4 out/${S}_still.jpg rooms/$S/final_metrics.txt >> $LOG 2>&1
git commit -q -m "Million people building: final long cut (voice + music + sfx), voice + sfx cut, still, metrics

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01Sw6cwxUcpuLjx6Mbw6imty" >> $LOG 2>&1
for i in 1 2 3 4 5; do
  if git push -u origin claude/video-millionbuilding >> $LOG 2>&1; then break; fi
  git fetch origin claude/video-millionbuilding >> $LOG 2>&1 && git merge --no-edit FETCH_HEAD >> $LOG 2>&1
  sleep $((i*20))
done
echo "AUTOPIPE DONE $(date -u)" >> $LOG
