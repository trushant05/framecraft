# FrameCraft — One-Page Hackathon Brief

- **Entry:** Dell Pro Precision × NVIDIA × Perplexity Portable Computer Hackathon — Entry #3
- **Repository:** https://github.com/trushant05/framecraft
- **Target System:** Dell Pro Max Mobile — NVIDIA RTX PRO 5000 (24 GB VRAM)
- **Local AI Stack:** Perplexity Portable Computer (`PPLX 27B`) + local FFmpeg / NVENC / `faster-whisper`
- **Off-Device Execution:** **None** (100% local · **0 cloud credits** · **0 bytes raw footage uploaded**)

## 1. What It Does

**FrameCraft** is a full-fledged, local-first agentic video editing and motion-graphics ecosystem that turns raw talking-head and screen-capture footage into platform-ready **16:9 YouTube** and **9:16 Instagram Reels** masters in seconds. Driven by **Perplexity Portable Computer (`PPLX 27B`)** through a modular 6-skill **Design & Motion-Graphics Skill Library (`skills/`)**, FrameCraft performs local media intelligence (silence detection, beat markers, word-level transcripts), compiles a universal **OpenTimelineIO (`timeline.otio.json`) + `motion_spec.json`** intermediate representation, validates Instagram Reels UI safe zones mathematically, and executes on **both** licensed **Adobe Premiere Pro / After Effects** (`--backend adobe`) and zero-license **NVIDIA NVENC / FFmpeg + Remotion** (`--backend open`) alongside a zero-CDN **Obsidian Web Studio (`:8090`)**.

## 2. The Problem It Solves & Who It's For

- **Target User:** Independent YouTube creators, technical founders, developer advocates, and small video studios shipping weekly long-form (`16:9`) and vertical (`9:16` Reels/Shorts) content.
- **Pain Point:** Creators burn 4–8 hours per video on repetitive razor-cutting of silences, word-by-word caption styling, lower-third/callout keyframing, `-14 LUFS` audio ducking, and fixing captions buried under Instagram Reels' bottom `380 px` caption bar or right `140 px` action buttons. Existing cloud AI SaaS editors charge recurring per-minute credits, require uploading gigabytes of embargoed footage, and trap projects outside pro NLEs.
- **Why Local Workstation Hardware Matters:** The **Dell Pro Max Mobile RTX PRO 5000 (24 GB VRAM)** runs `PPLX 27B`, local Whisper word alignment, and dedicated `h264_nvenc` hardware video encoding completely offline — preserving creator NDA privacy, eliminating cloud egress waits, and keeping pro Adobe Premiere Pro / After Effects projects native on local NVMe storage.

## 3. Technical Overview

1. **Composable Skill Library (`skills/`):** Six structured `SKILL.md` playbooks (`framecraft`, `editorial-director`, `kinetic-typography`, `motion-graphics`, `color-and-sound`, `adobe-bridge`) keep creative grammar extensible without touching Python code.
2. **Local Media Intelligence (`ingest.py`):** Extracts `ffprobe` metadata, `ffmpeg silencedetect` intervals (`-30 dB`, `0.45 s`), narrative beats, and local word timestamps (`faster-whisper` or sidecar JSON); includes `generate-sample` so judges verify real edits in `<10 s` with zero camera setup.
3. **Universal IR & Reels Safe-Zone Gate (`timeline.py`, `motion_spec.py`):** Builds 5-track OpenTimelineIO JSON (`V1 A-Roll`, `V2 B-Roll`, `V3 Motion Graphics`, `A1 Dialogue`, `A2 Music`), `.ass`/`.srt` kinetic captions, and checks every pixel bounding box against Instagram `9:16` blocked zones (`top 250 px`, `bottom 380 px`, `right 140 px`, `left 60 px`) with optional `--auto-fix`.
4. **Dual Execution Backends & Web Studio:**
   - `--backend adobe`: Valid Premiere Pro FCP7 XML (`xmeml v4`), Premiere Pro UXP panel (`adobe/premiere-uxp/`), After Effects ExtendScript (`.jsx` + Essential Graphics / `aerender`), with strict `--confirm` safety gating on live dispatch.
   - `--backend open` (default `--mode sim`): Hardware-accelerated FFmpeg (`h264_nvenc` auto-detect with automatic `libx264` fallback) compositing overlays, kinetic captions, `-18 dB` sidechain music ducking, and `-14 LUFS` mastering + synced **Remotion React/TS Studio** (`remotion/`) + self-contained Obsidian Web Editor (`0.0.0.0:8090`).

## 4. Measured Results (`bash scripts/smoke_test.sh` & `unittest`)

| Metric | Manual / Cloud SaaS Baseline | FrameCraft (Measured) |
| :--- | :--- | :--- |
| **Cloud Credits / Raw Footage Uploaded** | \$20–\$80/mo · 100% uploaded | **0 credits · 0 bytes uploaded** |
| **Automated Silence Trim (`8.0s` sample)** | Manual timeline razor cuts | **3 silences (`2.15 s`) cut → `6.35 s` (`3` clips, `22` words)** |
| **Safe-Zone Gate (`16:9` YT & `9:16` Reels)** | Visual post-upload fixes | **PASS — 0 violations across 12 elements (both formats)** |
| **Adobe CC Export (`export-adobe`)** | Manual Premiere/AE assembly | **Valid `xmeml v4` XML (3 clips, 8 markers) + AE `.jsx` (8 keyframes)** |
| **`16:9` YouTube Master (`1920×1080` MP4)** | Cloud render queue (`2–5 min`) | **`1,722 ms` (`3.72×` realtime, `libx264` fallback; `261 KB`, `-14 LUFS`)** |
| **`9:16` IG Reels Master (`1080×1920` MP4)** | Manual vertical re-edit | **`1,890 ms` (`3.39×` realtime, `libx264` fallback; `283 KB`, `-14 LUFS`)** |
| **Automated Test & Docs Gates** | — | **8/8 unit tests PASS · Smoke test PASS · Sphinx `-W` 0 warnings** |
