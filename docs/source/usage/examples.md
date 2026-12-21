# Worked Examples

## Example 1: End-to-End Local Edit & Dual-Format Render (`--mode sim`)

::::{tab-set}
:sync-group: platform

:::{tab-item} Linux
:sync: linux

```bash
pixi run framecraft generate-sample --output-dir outputs/demo
pixi run framecraft ingest --input outputs/demo/sample_aroll.mp4 --output-dir outputs/demo
pixi run framecraft plan-edit \
  --input outputs/demo/ingest_manifest.json \
  --output-dir outputs/demo \
  --aspect both \
  --caption-preset hormozi-bold
pixi run framecraft validate-safe-zones --spec outputs/demo/motion_spec_9x16.json
pixi run framecraft render --spec outputs/demo/motion_spec_16x9.json --backend open
pixi run framecraft render --spec outputs/demo/motion_spec_9x16.json --backend open
```
:::

:::{tab-item} macOS
:sync: macos

```zsh
pixi run framecraft generate-sample --output-dir outputs/demo
pixi run framecraft ingest --input outputs/demo/sample_aroll.mp4 --output-dir outputs/demo
pixi run framecraft plan-edit \
  --input outputs/demo/ingest_manifest.json \
  --output-dir outputs/demo \
  --aspect both \
  --caption-preset hormozi-bold
pixi run framecraft validate-safe-zones --spec outputs/demo/motion_spec_9x16.json
pixi run framecraft render --spec outputs/demo/motion_spec_16x9.json --backend open
pixi run framecraft render --spec outputs/demo/motion_spec_9x16.json --backend open
```
:::

:::{tab-item} Windows
:sync: windows

```powershell
pixi run framecraft generate-sample --output-dir outputs\demo
pixi run framecraft ingest --input outputs\demo\sample_aroll.mp4 --output-dir outputs\demo
pixi run framecraft plan-edit --input outputs\demo\ingest_manifest.json --output-dir outputs\demo --aspect both
pixi run framecraft validate-safe-zones --spec outputs\demo\motion_spec_9x16.json
pixi run framecraft render --spec outputs\demo\motion_spec_16x9.json --backend open
pixi run framecraft render --spec outputs\demo\motion_spec_9x16.json --backend open
```
:::

::::

Captured `validate-safe-zones` JSON output for Instagram Reels (`9:16`):

```json
{
  "project": "framecraft",
  "command": "validate-safe-zones",
  "mode": "sim",
  "status": "ok",
  "summary": "Safe-zone check PASSED for Instagram Reels (9:16): 0 violations across 12 elements.",
  "metrics": {
    "aspect": "9:16",
    "platform": "Instagram Reels",
    "safe_bounds": { "min_x": 60, "max_x": 940, "min_y": 250, "max_y": 1540 },
    "elements_checked": 12,
    "violation_count": 0,
    "passed": true,
    "violations": [],
    "auto_fixed": false
  }
}
```

Captured `render` JSON output (`9:16` Reels master with ASS captions, `-14 LUFS` loudnorm, and sidechain music ducking):

```json
{
  "project": "framecraft",
  "command": "render",
  "mode": "sim",
  "status": "ok",
  "summary": "Rendered 1080x1920 (9:16) MP4 via libx264 in 1890ms (3.39x realtime).",
  "metrics": {
    "aspect": "9:16",
    "resolution": "1080x1920",
    "duration_s": 6.4,
    "video_codec": "h264",
    "audio_codec": "aac",
    "encoder_used": "libx264",
    "loudnorm_applied": true,
    "sidechain_ducking": true,
    "captions_burned": true,
    "file_size_bytes": 283195,
    "elapsed_ms": 1890,
    "realtime_factor": 3.39,
    "cloud_credits_used": 0
  }
}
```

## Example 2: Export to Adobe Premiere Pro & After Effects (`--backend adobe`)

::::{tab-set}
:sync-group: platform

:::{tab-item} Linux
:sync: linux

```bash
pixi run framecraft export-adobe \
  --timeline outputs/demo/timeline_16x9.otio.json \
  --spec outputs/demo/motion_spec_16x9.json \
  --output-dir outputs/demo/adobe
```
:::

:::{tab-item} macOS
:sync: macos

```zsh
pixi run framecraft export-adobe \
  --timeline outputs/demo/timeline_16x9.otio.json \
  --spec outputs/demo/motion_spec_16x9.json \
  --output-dir outputs/demo/adobe
```
:::

:::{tab-item} Windows
:sync: windows

```powershell
pixi run framecraft export-adobe `
  --timeline outputs\demo\timeline_16x9.otio.json `
  --spec outputs\demo\motion_spec_16x9.json `
  --output-dir outputs\demo\adobe
```
:::

::::

Captured `export-adobe` JSON output:

```json
{
  "project": "framecraft",
  "command": "export-adobe",
  "mode": "sim",
  "status": "ok",
  "summary": "Staged XML, JSX, and UXP queue locally (no desktop app launched).",
  "metrics": {
    "backend": "adobe",
    "clip_count": 3,
    "marker_count": 8,
    "caption_keyframes": 8,
    "dispatched": false,
    "cloud_credits_used": 0
  }
}
```
