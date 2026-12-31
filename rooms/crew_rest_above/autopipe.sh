#!/bin/bash
# Final render + scan + encode + metrics + push for crew_rest_above. Resumable: re-run picks up where it stopped.
cd /home/user/Home-Design
S=crew_rest_above
P=rooms/$S/project.py
W=.render/$S
F=$W/final
LOG=$W/autopipe.log
BL=/root/bpyenv/bin/python
NFR=1075
SAT=1.65
echo "autopipe start $(date -u)" >> $LOG
python3 $P $W/work > /dev/null 2>&1
python3 pipeline/music.py $W/work >> $LOG 2>&1
cp rooms/$S/voice.wav rooms/$S/voice_timing.json $W/work/; python3 pipeline/voice.py mix $W/work >> $LOG 2>&1

count() { ls $F/frames 2>/dev/null | grep -c '^f_.*png$'; }
tries=0
while [ "$(count)" -lt $NFR ] && [ $tries -lt 40 ]; do
  tries=$((tries+1))
  echo "render pass $tries ($(count) frames) $(date -u)" >> $LOG
  python3 - <<'PY' >> $LOG 2>&1
import glob, os, cv2
for f in glob.glob('.render/crew_rest_above/final/frames/f_*.png'):
    if cv2.imread(f) is None:
        os.remove(f); print('removed broken', f)
PY
  $BL pipeline/blender_render.py $P $F --fps 25 --size 720x1280 --samples 16 --adaptive 0.04 --bounces 4,2,2 --nobevel >> $W/bl_final.log 2>&1
  sleep 5
done
echo "render done: $(count) frames $(date -u)" >> $LOG

# black-glitch scan: pixels under 12 over 2% of the frame -> re-render once with 17 samples in a fresh process
python3 - <<'PY' > $W/flagged.txt
import glob, cv2
for f in sorted(glob.glob('.render/crew_rest_above/final/frames/f_*.png')):
    g = cv2.cvtColor(cv2.imread(f), cv2.COLOR_BGR2GRAY)
    if (g < 12).mean() > 0.02:
        print(int(f[-8:-4]))
PY
echo "flagged: $(wc -l < $W/flagged.txt) frames: $(tr '\n' ' ' < $W/flagged.txt)" >> $LOG
if [ -s $W/flagged.txt ] && [ ! -f $W/fixed.done ]; then
  mkdir -p $W/fix
  for n in $(cat $W/flagged.txt); do
    rm -rf $W/fix/frames; $BL pipeline/blender_render.py $P $W/fix --fps 25 --size 720x1280 --samples 17 --adaptive 0.04 --bounces 4,2,2 --nobevel --frames $n:$n >> $W/bl_fix.log 2>&1
    f=$(printf "f_%04d.png" $n)
    [ -f $W/fix/frames/$f ] && cp $W/fix/frames/$f $F/frames/$f && echo "re-rendered $n" >> $LOG
  done
  touch $W/fixed.done
fi

# grade: match the tuned preview's warmth (finals read cooler), then encode both versions
WARM=$(python3 rooms/$S/grade_pick.py $F/frames $W/prev/frames $SAT 0.08 2>> $LOG)
[ -z "$WARM" ] && WARM=0.08
echo "grade $SAT,$WARM,0.88" >> $LOG
mkdir -p out
for v in long:final_voice.wav long_voice_sfx:final_voice_sfx.wav; do
  name=${v%%:*}; wav=${v##*:}
  python3 rooms/$S/encode.py $F/frames 25 $W/work/frames.json $W/work/$wav out/${S}_$name.mp4 --grade $SAT,$WARM,0.88 --crf 20 --target 150 >> $LOG 2>&1
  sz=$(stat -c %s out/${S}_$name.mp4)
  if [ "$sz" -gt 50000000 ]; then
    ffmpeg -v error -y -i out/${S}_$name.mp4 -c:v libx264 -crf 21 -preset medium -pix_fmt yuv420p -movflags +faststart -c:a copy out/${S}_$name.tmp.mp4 && mv out/${S}_$name.tmp.mp4 out/${S}_$name.mp4
    echo "re-encoded $name at crf 21" >> $LOG
  fi
done
ffmpeg -v error -y -ss 41.6 -i out/${S}_long.mp4 -frames:v 1 -q:v 2 out/${S}_still.jpg

{ echo "== hh_metrics (long)"; python3 research/hh_metrics.py out/${S}_long.mp4
  echo "== brightness / stills / black patches"; python3 rooms/$S/bright.py out/${S}_long.mp4
  echo "== qa"; python3 pipeline/qa.py $W/work out/${S}_long.mp4
  echo "== grade $SAT,$WARM,0.88"; ls -la out/${S}_*; } > rooms/$S/final_metrics.txt 2>&1

git add out/${S}_long.mp4 out/${S}_long_voice_sfx.mp4 out/${S}_still.jpg rooms/$S/final_metrics.txt >> $LOG 2>&1
git commit -q -m "crew_rest_above: final long cut (voice + music + sfx), voice + sfx cut, still, metrics

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01Sw6cwx6MNPQah4mmGFMHsE" >> $LOG 2>&1
for i in 1 2 3 4 5; do
  if git push -u origin claude/video-crewrest >> $LOG 2>&1; then break; fi
  git fetch origin claude/video-crewrest >> $LOG 2>&1 && git merge --no-edit FETCH_HEAD >> $LOG 2>&1
  sleep $((i*20))
done
echo "AUTOPIPE DONE $(date -u)" >> $LOG
