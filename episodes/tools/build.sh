#!/usr/bin/env bash
# Build one episode: ./build.sh ../day-03 "Rough Panna Day 3.mp4"
set -e
HERE=$(cd "$(dirname "$0")" && pwd); EP=$(cd "$1" && pwd); OUT=${2:-$EP/reel.mp4}
node "$HERE/render.js" "$EP/reel.html" full | ffmpeg -y -v error -f image2pipe -framerate 30 -c:v mjpeg -i - -c:v libx264 -crf 19 -preset veryfast -pix_fmt yuv420p "$EP/video.mp4"
python3 "$HERE/audio.py" "$EP" "$EP/audio.wav"
ffmpeg -y -v error -i "$EP/video.mp4" -i "$EP/audio.wav" -map 0:v -map 1:a -c:v copy -af alimiter=limit=0.89 -c:a aac -b:a 192k -ac 2 -shortest -movflags +faststart "$OUT"
echo "done: $OUT"
