#!/bin/bash
# 出成片：四片并行渲染 → 拼接 → 两遍压到 100 MB 以内 → 合上母带音轨
#   WORK=/home/user/work bash build.sh [render|encode|all]
# 先要有 $WORK/build/timings.json（assemble.py）、master.wav（mix.py）、cover.png（cover.py）
set -e
WORK=${WORK:-/home/user/work}; PY=$WORK/venv/bin/python; B=$WORK/build; cd "$(dirname "$0")"
STEP=${1:-all}; N=4
if [ "$STEP" = render ] || [ "$STEP" = all ]; then
  rm -f $B/part_*.mp4 $B/render_*.log
  for i in $(seq 0 $((N-1))); do WORK=$WORK nice -n 3 $PY render.py $B/part_$i.mp4 --shard $i/$N > $B/render_$i.log 2>&1 & done
  wait
  for i in $(seq 0 $((N-1))); do tail -1 $B/render_$i.log; echo "file '$B/part_$i.mp4'"; done | grep "^file" > $B/parts.txt
  ffmpeg -v error -y -f concat -safe 0 -i $B/parts.txt -c copy $B/video_hi.mp4
fi
if [ "$STEP" = encode ] || [ "$STEP" = all ]; then
  D=$($PY -c "import json;print(json.load(open('$B/timings.json'))['total'])")
  # 总码率按 94 MB 算，音轨 128k，剩下的给画面
  VB=$($PY -c "print(int(94e6*8/$D/1000-128-8))")
  echo "duration $D s, video ${VB}k"
  X="keyint=300:min-keyint=30:aq-mode=3:aq-strength=0.9:deblock=0,0"
  ffmpeg -v error -y -i $B/video_hi.mp4 -c:v libx264 -preset slow -b:v ${VB}k -x264-params $X -pass 1 -passlogfile $B/x264pass -pix_fmt yuv420p -an -f null /dev/null
  ffmpeg -v error -y -i $B/video_hi.mp4 -i $B/master.wav -map 0:v -map 1:a -c:v libx264 -preset slow -b:v ${VB}k -x264-params $X -pass 2 -passlogfile $B/x264pass \
    -pix_fmt yuv420p -profile:v high -r 30 -c:a aac -b:a 128k -ar 48000 -ac 2 -t $D -movflags +faststart $B/final.mp4
  ls -la $B/final.mp4
fi
