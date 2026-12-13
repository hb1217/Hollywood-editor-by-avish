#!/usr/bin/env bash
# Usage: extract_frames.sh <video> <outdir> [interval_seconds=0.5]
# Writes frames as JPEGs plus contact_sheet.jpg (6 columns, labelled with time).
set -euo pipefail
IN="$1"; OUT="$2"; STEP="${3:-0.5}"
mkdir -p "$OUT"
FPS=$(python3 -c "print(1/float('$STEP'))")
ffmpeg -v error -y -i "$IN" -vf "fps=$FPS,scale=540:-2" -q:v 3 "$OUT/f_%05d.jpg"
N=$(ls "$OUT"/f_*.jpg | wc -l | tr -d ' ')
ROWS=$(( (N + 5) / 6 ))
ffmpeg -v error -y -i "$IN" -vf "fps=$FPS,scale=270:-2,drawtext=text='%{pts\:hms}':x=6:y=6:fontsize=18:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=6x$ROWS" -frames:v 1 "$OUT/contact_sheet.jpg"
echo "$N frames + contact_sheet.jpg in $OUT"
