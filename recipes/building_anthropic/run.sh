#!/usr/bin/env bash
# Recipe: "Building Anthropic | A conversation with our co-founders" -> speaker-attributed book.
# Usage: ./run.sh [--stage N] [--stop-stage M] [--url URL]
#   0 transcript        3 turns + first-pass diarization   6 context check (fusion)
#   1 audio + timings   4 speaker embeddings               7 book
#   2 word-level ASR    5 speaker clustering               8 ASR evaluation (WER/CER)
set -euo pipefail
stage=0; stop_stage=8; url=https://youtu.be/om2lIWXLLN4
while [ $# -gt 0 ]; do
  case "$1" in
    --stage) stage=$2; shift 2 ;;
    --stop-stage) stop_stage=$2; shift 2 ;;
    --url) url=$2; shift 2 ;;
    *) echo "unknown option $1" >&2; exit 1 ;;
  esac
done
recipe="$(cd "$(dirname "$0")" && pwd)"; root="$(cd "$recipe/../.." && pwd)"; src="$root/src"
export CONF="$recipe/conf/speakers.json" LOCAL="$recipe/local"
data="$recipe/data"; exp="$recipe/exp"; mkdir -p "$data" "$exp"
run() { [ "$stage" -le "$1" ] && [ "$1" -le "$stop_stage" ]; }

if run 0; then echo "stage 0: transcript"
  python "$root/skills/learn-from-video/scripts/transcript.py" read "$url" --dir "$data" | sed -n 's/^FILE //p' | head -1 > "$data/transcript.path"
  [ -s "$data/transcript.path" ] || { echo "no transcript (see NO_TRANSCRIPT above)" >&2; exit 1; }
fi
if run 1; then echo "stage 1: audio + timed subtitles"
  ( cd "$data" && python -m yt_dlp -f "bestaudio[ext=m4a]/bestaudio" --write-subs --sub-langs "en.*" \
      --sub-format json3 -o "building.%(ext)s" "$url" )
  ffmpeg -y -v error -i "$data/building.m4a" -ac 1 -ar 16000 "$exp/building.wav"
fi
cd "$exp"
if run 2; then echo "stage 2: word-level ASR";            python "$src/asr/words.py"; fi
if run 3; then echo "stage 3: turns + first pass";        python "$src/diarization/diarize.py" "$data/building.m4a" "$data/building.en.json3" voices.json; fi
if run 4; then echo "stage 4: speaker embeddings";        python "$src/diarization/embeddings.py"; fi
if run 5; then echo "stage 5: speaker clustering";        python "$src/diarization/cluster.py"; fi
if run 6; then echo "stage 6: context check";             python "$src/diarization/fusion.py"; fi
if run 7; then echo "stage 7: book";                      python "$src/render/book.py" "$(cat "$data/transcript.path")" "$exp/book.pdf"; fi
if run 8; then echo "stage 8: ASR evaluation";            python "$src/asr/evaluate.py" "$data/building.en.json3" words.json metrics.json; fi
