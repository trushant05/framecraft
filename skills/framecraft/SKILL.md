---
name: framecraft
version: "0.1.0"
description: Master Perplexity Portable Computer orchestrator skill for local YouTube 16:9 and Instagram Reels 9:16 video editing, motion graphics, licensed Adobe Premiere/AE export, Remotion, and NVENC/FFmpeg rendering.
tags:
  - orchestrator
  - video-editing
  - otio
  - local-first
presets:
  - default-youtube-16x9
  - default-reels-9x16
  - adobe-cc-handoff
---

# FrameCraft: Master Agent Skill (`PPLX 27B`)

Use this skill when editing personal YouTube (`16:9`) or Instagram Reels (`9:16`) videos 100% locally on the **Dell Pro Max 16 / 18 Plus Mobile (NVIDIA RTX PRO 5000, 24 GB VRAM)** running **Perplexity Portable Computer (`PPLX 27B`)**. Zero footage ever leaves the workstation; zero cloud credits are spent.

## Core Architecture

1. **Extensible Design Skill Library (`skills/`):** Load specialized editing rules on demand (`editorial-director`, `kinetic-typography`, `motion-graphics`, `color-and-sound`, `adobe-bridge`, plus any custom creator skills added under `skills/`).
2. **Local Media Intelligence (`ingest`):** Extracts duration, resolution, FPS, FFmpeg silence intervals, scene cuts, energy beats, face/subject auto-reframe tracks, and word-level transcripts (`faster-whisper` on RTX PRO 5000 CUDA or deterministic sidecar JSON).
3. **Universal Timeline IR (`plan-edit`):** Emits `timeline.otio.json` (OpenTimelineIO-compatible multi-track graph) + `motion_spec.json` (parameterized captions, lower thirds, stat callouts, B-roll cutaways, SFX cues, audio ducking).
4. **Safe-Zone Gate (`validate-safe-zones`):** Verifies all `9:16` Reels overlays clear Instagram's bottom `380 px`, right `140 px`, left `60 px`, and top `250 px` UI overlays before rendering or exporting.
5. **Dual Execution Backends:**
   - `--backend open` (default `--mode sim`): Hardware-accelerated FFmpeg (`h264_nvenc` on RTX PRO 5000 with automatic `libx264` fallback) + Remotion v4 React/TS studio (`remotion/`).
   - `--backend adobe`: Generates real Premiere Pro FCP7 XML (`xmeml v4`), Premiere UXP bridge queue payloads, and After Effects ExtendScript (`.jsx`) supporting two-stage `.jsx -> .aep -> aerender` execution (live dispatch strictly gated behind `--confirm`).

## Compact CLI Workflow (`<450`-token JSON per call)

```bash
# 1. Probe local tools, NVIDIA NVENC encoder, and Adobe CC presence (read-only)
pixi run framecraft status --mode sim

# 2. Discover specialized editing & motion-graphics skills
pixi run framecraft list-skills

# 3. Generate deterministic sample A-roll + music bed (when no raw camera clip exists)
pixi run framecraft generate-sample --output-dir outputs/demo

# 4. Ingest local footage (ffprobe + silencedetect + beats + word timestamps)
pixi run framecraft ingest --input outputs/demo/sample_aroll.mp4 --output-dir outputs/demo

# 5. Build multi-track timeline.otio.json + motion_spec.json + .ass/.srt captions
pixi run framecraft plan-edit \
  --input outputs/demo/ingest_manifest.json \
  --output-dir outputs/demo \
  --aspect both \
  --caption-preset hormozi-bold \
  --color-preset obsidian-tech

# 6. Validate 9:16 Instagram Reels and 16:9 YouTube UI safe zones (use --auto-fix if needed)
pixi run framecraft validate-safe-zones --spec outputs/demo/motion_spec_9x16.json

# 7. Export Adobe Premiere Pro XML (.xml) + After Effects ExtendScript (.jsx) + UXP queue
pixi run framecraft export-adobe \
  --timeline outputs/demo/timeline_16x9.otio.json \
  --spec outputs/demo/motion_spec_16x9.json \
  --output-dir outputs/demo/adobe

# 8. Render playable 16:9 YouTube and 9:16 Reels MP4s locally (h264_nvenc or libx264)
pixi run framecraft render \
  --spec outputs/demo/motion_spec_16x9.json \
  --backend open \
  --output-dir outputs/demo/renders

# 9. Launch the interactive Obsidian Studio Web Editor (http://0.0.0.0:8090)
pixi run framecraft serve --host 0.0.0.0 --port 8090 --workspace outputs/demo
```

## Mandatory Agent Safety Rules

- Always check `status` and `validate-safe-zones` before invoking `render` or `export-adobe --dispatch`.
- Never pass `--confirm` on `--mode hardware` or `export-adobe --dispatch` unless the human operator explicitly approves launching Adobe After Effects / `aerender`, mutating desktop Premiere Pro state, or running GPU batch encodes.
- Never upload raw footage, transcripts, or renders to external cloud endpoints; keep all assets under git-ignored local workspace directories (`media/`, `outputs/`).
- Keep all CLI replies concise; every `framecraft` command already outputs bounded `<450`-token JSON tailored for `PPLX 27B`.
