# FrameCraft

> Local-first agentic video editing & motion-graphics ecosystem uniting a modular Design Skill Library, OpenTimelineIO IR, licensed Adobe Premiere Pro / After Effects connectors, Remotion React studio, and NVIDIA NVENC / FFmpeg local rendering on **Dell Pro Max Mobile (RTX PRO 5000, 24 GB VRAM)** with **Perplexity Portable Computer (`PPLX 27B`)**.

[![Docs](https://img.shields.io/badge/docs-Sphinx%20Book%20Dark-a78bfa?style=flat-square)](https://trushant05.github.io/framecraft/)
[![Pixi](https://img.shields.io/badge/pixi-0.63%2B-38bdf8?style=flat-square)](pixi.toml)
[![Python](https://img.shields.io/badge/python-3.10%2B-e4e4e7?style=flat-square)](pyproject.toml)
[![License](https://img.shields.io/badge/license-Apache%202.0-76b900?style=flat-square)](LICENSE)

**Zero cloud credits · Zero SaaS video subscriptions · Zero raw footage uploaded.**

---

## 60-Second Quickstart (Pixi or Docker)

### Option A: Pixi (Recommended — Linux, macOS, Windows)

```bash
git clone https://github.com/trushant05/framecraft.git
cd framecraft
pixi install
pixi run smoke-test   # Generates sample A-roll, trims silence, validates Reels safe zones, exports XML/JSX & renders 16:9 + 9:16 MP4s
pixi run serve        # Launches Obsidian Local Studio Web Editor at http://localhost:8090
```

### Option B: Docker Compose (App `:8090` + Live Docs `:8000`)

```bash
cd docker
docker compose up --build
```

### Option C: Standard Python + System FFmpeg

```bash
FRAMECRAFT_USE_VENV=1 bash scripts/install.sh
bash scripts/smoke_test.sh
```

---

## Core Architecture

1. **Modular Design & Motion-Graphics Skill Library (`skills/`):**
   - `skills/framecraft/SKILL.md` — Master `PPLX 27B` orchestrator skill.
   - `skills/editorial-director/SKILL.md` — Hook → Problem → Proof → Payoff story arc, `-30 dB` silence jump-cuts, J/L-cut pacing, and `16:9` / `9:16` UI safe-zone pixel rules.
   - `skills/kinetic-typography/SKILL.md` — Word-synced caption presets (`hormozi-bold`, `apple-keynote`, `tech-minimal`) compiled to `.ass`, Remotion, and After Effects.
   - `skills/motion-graphics/SKILL.md` — Parameterized components (`lower_third`, `glass_stat_callout`, `split_screen`, `code_terminal_reveal`, `progress_bar`, `punch_in_zoom`, `sfx_cue`).
   - `skills/color-and-sound/SKILL.md` — `-14 LUFS` EBU R128 loudness normalization, `-18 dB` dialogue sidechain music ducking, and dark technical FFmpeg color grades.
   - `skills/adobe-bridge/SKILL.md` — Licensed Premiere Pro (`xmeml v4` XML + UXP plugin) and After Effects (`.jsx` + headless `aerender`) automation.
2. **Local Media Intelligence (`src/framecraft/ingest.py`):** Runs local `ffprobe`, `ffmpeg silencedetect`, energy beat detection, optional local `faster-whisper`, and deterministic synthetic sample generation (`framecraft generate-sample`).
3. **Universal Timeline IR & Safe-Zone Gate (`timeline.py`, `motion_spec.py`):** Emits OpenTimelineIO-compatible 5-track `timeline.otio.json` + `motion_spec.json` + `.ass`/`.srt`/chapters and mathematically enforces Instagram Reels (`9:16`) safe bounds (`250 px` top, `380 px` bottom, `140 px` right rail, `60 px` left margin).
4. **Dual Execution Backends:**
   - **`--backend open` (Default `--mode sim`):** Local FFmpeg hardware renderer auto-selecting NVIDIA `h264_nvenc` on RTX PRO 5000 with automatic `libx264` fallback + synced **Remotion React/TypeScript Studio** (`remotion/`).
   - **`--backend adobe` (Licensed Adobe Creative Cloud):** Real Premiere Pro FCP7 XML (`xmeml v4`), Premiere Pro UXP panel (`adobe/premiere-uxp/`), After Effects ExtendScript (`adobe/after-effects/apply_motion_spec.jsx`), and `--confirm`-gated `aerender` bridge.
5. **Obsidian Local Studio Web Editor (`src/framecraft/webapp.py`, `0.0.0.0:8090`):** Zero external CDNs; multi-track visual scrubber (`V1`–`V3`, `A1`–`A2`), `16:9` / `9:16` Instagram safe-zone overlay toggle, Design Skill Library browser, live `motion_spec.json` viewer, and one-click Adobe export / MP4 render.

---

## Perplexity Portable Computer Setup (Dell Pro Max Mobile · RTX PRO 5000)

Install **Perplexity Portable Computer** locally on your **Dell Pro Max 16 / 18 Plus (NVIDIA RTX PRO 5000, 24 GB VRAM)**, enable **`PPLX 27B`** (0 cloud credits), and point it at [skills/framecraft/SKILL.md](skills/framecraft/SKILL.md):

- **Windows (recommended when using licensed Adobe Premiere Pro & After Effects):** Install the Perplexity app for Windows (`perplexity.ai/hub/products/computer-for-windows`) and enable **`PPLX 27B`** under Settings.
- **Linux (`PPLX 27B`):**
  ```bash
  sudo curl -fsSL https://packages.perplexity.ai/perplexity.gpg -o /usr/share/keyrings/perplexity.gpg
  echo "deb [signed-by=/usr/share/keyrings/perplexity.gpg] https://packages.perplexity.ai/deb stable main" \
    | sudo tee /etc/apt/sources.list.d/perplexity.list
  sudo apt-get update && sudo apt-get install -y perplexity
  ```

For the full Dell Pro Max Mobile production engineering checklist, two-stage Adobe After Effects / UXP connector spec, Remotion + NVENC roadmap, and agent handoff guide, see [AGENTS.md](AGENTS.md).

---

## Adobe Creative Cloud Setup Guide (`--backend adobe`)

```bash
# 1. Stage Premiere Pro FCP7 XML + After Effects ExtendScript + UXP bridge queue
pixi run framecraft export-adobe \
  --timeline outputs/demo/timeline_16x9.otio.json \
  --spec outputs/demo/motion_spec_16x9.json \
  --output-dir outputs/demo/adobe

# 2. Optional: live dispatch to local aerender / desktop queue (requires explicit --confirm)
pixi run framecraft export-adobe \
  --timeline outputs/demo/timeline_16x9.otio.json \
  --spec outputs/demo/motion_spec_16x9.json \
  --output-dir outputs/demo/adobe --dispatch --confirm
```

- **Premiere Pro UXP Plugin:** Load `adobe/premiere-uxp/manifest.json` in Adobe UXP Developer Tool while `pixi run serve` is running (`http://127.0.0.1:8090/api/adobe/queue`).
- **After Effects:** Run `outputs/demo/adobe/after_effects_16x9.jsx` or `adobe/after-effects/apply_motion_spec.jsx` via **File → Scripts → Run Script File...** (or headless `aerender`).

---

## Measured Verification Metrics (`--mode sim`)

| Check | Measured Output |
| :--- | :--- |
| Silence Detection (`8.0s` sample A-roll) | `3` silences detected (`2.15 s` trimmed → `6.35 s` edit, `3` cuts, `22` words) |
| Safe-Zone Validation (`16:9` & `9:16`) | **PASS** — `0` violations across `12` elements (both YouTube & IG Reels) |
| Premiere Pro XML + AE JSX Export | Valid `xmeml v4` (`3` clips, `8` markers) + AE `.jsx` (`8` keyframes) |
| `16:9` YouTube MP4 (`1920×1080`, `h264`/`aac`) | **`1,722 ms`** (`3.72×` realtime, `libx264`, `-14 LUFS`, sidechain ducking, ASS captions) |
| `9:16` IG Reels MP4 (`1080×1920`, `h264`/`aac`) | **`1,890 ms`** (`3.39×` realtime, `libx264`, `-14 LUFS`, sidechain ducking, ASS captions) |
| Cloud Credits Used | **`0`** |

---

## Repository Structure

```text
.
├── pixi.toml                              # Pixi 0.63 workspace (default, adobe, remotion, docs)
├── pyproject.toml                         # Package metadata & `framecraft` console script
├── skills/                                # 6 modular Design & Motion-Graphics SKILL.md files
├── src/framecraft/
│   ├── cli.py / core.py                   # Compact <450-token JSON CLI & safety-gated orchestrator
│   ├── skills.py                          # Modular skill parser & safe-zone/caption/color registries
│   ├── ingest.py                          # ffprobe, silencedetect, beats, Whisper & sample synth
│   ├── timeline.py / motion_spec.py       # OpenTimelineIO IR, ASS/SRT/chapters & safe-zone gate
│   ├── exporters/{premiere_xml,ae_jsx}.py # Premiere Pro xmeml v4 & After Effects ExtendScript
│   ├── drivers/{open_render,adobe_bridge,sim,hardware}.py
│   └── webapp.py                          # Zero-CDN Obsidian Studio Web Editor (:8090)
├── adobe/
│   ├── premiere-uxp/                      # Premiere Pro v25+ UXP plugin (manifest, UI, bridge.js)
│   └── after-effects/apply_motion_spec.jsx
├── remotion/                              # Remotion v4 React/TypeScript starter studio
├── docker/                                # Multi-target Pixi Dockerfile + docker-compose.yml
├── brief/                                 # 1-page hackathon brief (Markdown + print-ready HTML)
├── tests/                                 # Unit & end-to-end verification tests
└── docs/                                  # Pure-black Obsidian Sphinx Book documentation
```

## License

Released under the [Apache License 2.0](LICENSE).
