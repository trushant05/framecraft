# Changelog

## v0.1.0 — Initial Hackathon Release

- Added modular 6-skill **Design & Motion-Graphics Skill Library** under `skills/` (`framecraft`, `editorial-director`, `kinetic-typography`, `motion-graphics`, `color-and-sound`, `adobe-bridge`).
- Implemented **Local Media Intelligence** (`framecraft.ingest`) with `ffprobe`, FFmpeg `silencedetect`, beat extraction, optional `faster-whisper`, and synthetic sample footage generation (`generate-sample`).
- Implemented universal **OpenTimelineIO-compatible Timeline IR** (`framecraft.timeline`) + declarative `motion_spec.json` with deterministic `16:9` YouTube & `9:16` Instagram Reels UI safe-zone validation (`framecraft.motion_spec`).
- Implemented **Adobe Creative Cloud Connector** (`premiere_xml.py`, `ae_jsx.py`, `adobe_bridge.py`, `adobe/premiere-uxp/`, `adobe/after-effects/apply_motion_spec.jsx`).
- Implemented **Open-Source Local Renderer** (`open_render.py`) with NVIDIA `h264_nvenc` auto-detection, `libx264` fallback, kinetic ASS captions, lower thirds, stat callouts, `-14 LUFS` loudness normalization, and sidechain music ducking, plus **Remotion React/TS starter studio** (`remotion/`).
- Built zero-CDN **Obsidian Local Studio Web Editor** (`framecraft.webapp`, `0.0.0.0:8090`), Pixi workspace (`pixi.toml`), multi-target Pixi Dockerfile + Docker Compose, comprehensive unit tests, and pure-black Sphinx documentation.
