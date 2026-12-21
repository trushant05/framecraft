#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON_BIN="${PYTHON_BIN:-$ROOT_DIR/.venv/bin/python}"
if [ ! -x "$PYTHON_BIN" ]; then
  PYTHON_BIN="python3"
fi

SMOKE_DIR="$ROOT_DIR/outputs/smoke_test"
rm -rf "$SMOKE_DIR"
mkdir -p "$SMOKE_DIR"

run_cli() {
  PYTHONPATH="$ROOT_DIR/src" "$PYTHON_BIN" -m framecraft.cli "$@"
}

echo "==> 1. Checking status (--mode sim) & modular Skill Library"
run_cli status --mode sim
run_cli list-skills

echo "==> 2. Generating real sample A-roll MP4 + music bed + word transcript"
run_cli generate-sample --output-dir "$SMOKE_DIR"

echo "==> 3. Running local media ingest (ffprobe + silencedetect + beats)"
run_cli ingest --input "$SMOKE_DIR/sample_aroll.mp4" --output-dir "$SMOKE_DIR"

echo "==> 4. Planning 16:9 YouTube & 9:16 Instagram Reels edits (OTIO + motion_spec + ASS/SRT)"
run_cli plan-edit \
  --input "$SMOKE_DIR/ingest_manifest.json" \
  --output-dir "$SMOKE_DIR" \
  --aspect both \
  --caption-preset hormozi-bold \
  --color-preset obsidian-tech

echo "==> 5. Validating 16:9 YouTube and 9:16 Instagram Reels UI safe zones"
run_cli validate-safe-zones --spec "$SMOKE_DIR/motion_spec_16x9.json"
run_cli validate-safe-zones --spec "$SMOKE_DIR/motion_spec_9x16.json"

echo "==> 6. Exporting Adobe Premiere Pro XML (.xml) + After Effects JSX (.jsx)"
run_cli export-adobe \
  --timeline "$SMOKE_DIR/timeline_16x9.otio.json" \
  --spec "$SMOKE_DIR/motion_spec_16x9.json" \
  --output-dir "$SMOKE_DIR/adobe"

echo "==> 7. Rendering real playable 16:9 YouTube and 9:16 Reels MP4 masters"
run_cli render \
  --spec "$SMOKE_DIR/motion_spec_16x9.json" \
  --backend open \
  --output-dir "$SMOKE_DIR/renders"
run_cli render \
  --spec "$SMOKE_DIR/motion_spec_9x16.json" \
  --backend open \
  --output-dir "$SMOKE_DIR/renders"

echo "==> 8. Verifying rendered MP4 streams with ffprobe"
for target in "framecraft_16x9.mp4:1920x1080" "framecraft_9x16.mp4:1080x1920"; do
  file="${target%%:*}"
  expected="${target##*:}"
  mp4="$SMOKE_DIR/renders/$file"
  if [ ! -s "$mp4" ]; then
    echo "ERROR: Missing or empty render: $mp4" >&2
    exit 1
  fi
  actual="$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=s=x:p=0 "$mp4")"
  dur="$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$mp4")"
  echo "    Verified $file -> ${actual}, duration=${dur}s"
  if [ "$actual" != "$expected" ]; then
    echo "ERROR: Expected $expected for $file, got $actual" >&2
    exit 1
  fi
done

echo "==> 9. Verifying hardware & Adobe live-dispatch safety gates block without --confirm"
if run_cli run --mode hardware >/dev/null 2>&1; then
  echo "ERROR: expected safety gate to block unconfirmed --mode hardware run" >&2
  exit 1
fi
if run_cli export-adobe \
  --timeline "$SMOKE_DIR/timeline_16x9.otio.json" \
  --spec "$SMOKE_DIR/motion_spec_16x9.json" \
  --output-dir "$SMOKE_DIR/adobe" \
  --dispatch >/dev/null 2>&1; then
  echo "ERROR: expected safety gate to block unconfirmed --dispatch Adobe export" >&2
  exit 1
fi

echo "All FrameCraft smoke tests passed."
