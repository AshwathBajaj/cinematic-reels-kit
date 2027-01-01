#!/usr/bin/env bash
# Normalize a reel's loudness and copy the video stream untouched.
# Usage: tools/master_audio.sh input.mp4 output.mp4
# Target comes from config/reel.config.json (-14 LUFS, -3 dBTP before encoding so the AAC file lands near -1.5, LRA 9).
# Two-pass loudnorm: measure first, then apply, so levels are accurate.
set -euo pipefail
in="$1"; out="$2"
cfg="$(dirname "$0")/../config/reel.config.json"
read -r I TP LRA < <("${PYTHON:-python}" -c 'import sys,json; d=json.load(open(sys.argv[1]))["audio"];print(d["target_lufs"],d["true_peak_dbfs"]-1.5,d["loudness_range"])' "$cfg")
stats=$(ffmpeg -hide_banner -nostats -i "$in" -vn -af "loudnorm=I=$I:TP=$TP:LRA=$LRA:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
mi=$(echo "$stats" | grep input_i | sed 's/[^-0-9.]//g')
mtp=$(echo "$stats" | grep input_tp | sed 's/[^-0-9.]//g')
mlra=$(echo "$stats" | grep input_lra | sed 's/[^-0-9.]//g')
mth=$(echo "$stats" | grep input_thresh | sed 's/[^-0-9.]//g')
off=$(echo "$stats" | grep target_offset | sed 's/[^-0-9.]//g')
ffmpeg -hide_banner -loglevel error -y -i "$in" -c:v copy \
  -af "loudnorm=I=$I:TP=$TP:LRA=$LRA:measured_I=$mi:measured_TP=$mtp:measured_LRA=$mlra:measured_thresh=$mth:offset=$off:linear=true" \
  -ar 48000 -c:a aac -b:a 192k -movflags +faststart "$out"
echo "Wrote $out"
