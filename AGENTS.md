# AGENTS.md: FrameCraft Complete Dell Pro Max Mobile Build & Agent Guide

**FrameCraft** (Entry #3, Dell Pro Precision x NVIDIA x Perplexity Portable Computer Hackathon) is a **local-first agentic YouTube (`16:9`) & Instagram Reels (`9:16`) video editing and motion-graphics ecosystem** uniting a **centralized modular Design Skill Library**, **OpenTimelineIO IR**, **licensed Adobe Creative Cloud connectors (Premiere Pro + After Effects)**, **Remotion v4 React/TS studio**, and **NVIDIA NVENC / FFmpeg local rendering** on a **Dell Pro Max 16 / 18 Plus Mobile (NVIDIA RTX PRO 5000, 24 GB VRAM)**.

Any Gemini / Antigravity agent starting on the **Dell Pro Max Mobile** workstation should read this file end-to-end before touching code. It contains the exact hackathon rules, judging rubric, current working v0.1 baseline, Adobe CC two-stage automation gotchas, personal skill-library extension contract, safe-zone & audio invariants, and the phased 7-milestone production build roadmap.

---

## 1. Hackathon Rules, Judging Rubric & Submission Contract

| Field | Exact Requirement |
| :--- | :--- |
| **Contest** | Dell Pro Precision Ambassador Hackathon: Build with Perplexity (Individual entries only) |
| **Mandatory Harness** | **Perplexity Portable Computer**, running locally on the Dell workstation (**0 cloud credits**) |
| **Target System Branding** | **Dell Pro Max 16 / 18 Plus, RTX PRO 5000 (24 GB VRAM)**. Always use official Dell Pro Max Mobile branding in docs and briefs. |
| **Supported Local Model** | **`PPLX 27B`** (RTX PRO systems run `PPLX 27B` only; only one local model runs at a time). |
| **Final Deadline** | **Fri, Jan 15, 2027, 5:00 PM CST** (public GitHub repo must stay public through **Fri, Jan 29, 2027, 5:00 PM CST**) |
| **Submission Email** | Send from Perplexity seat email to BOTH `logan.lawler@dell.com` and `dppambassadors@gmail.com` with subject `Contest Entry`, public GitHub URL, and 1-page PDF brief (`brief/one_page_brief.html` -> Print to PDF) |
| **License & Repo Rules** | Apache 2.0 (`LICENSE`), all demo code in repo, working install/run instructions in `README.md`, zero proprietary/confidential data, zero security risks |
| **Connected Trilogy Role** | Standalone Entry #3. Edits raw lab & print footage from Entry #1 [ReflexGraph](https://github.com/trushant05/reflexgraph) and Entry #2 [RapidPrototyper](https://github.com/trushant05/rapidprototyper) (or any personal creator footage) into finished `16:9` YouTube & `9:16` Instagram Reels videos locally. **Must remain 100% runnable standalone without Adobe CC or the other two repos.** |

### Judging Criteria (5 x 20% = 100%)

1. **Creativity (20%):** Turns a single workstation into a complete personal creator studio where all motion-graphics, typography, pacing, color, and sound design skills live in one local library driving BOTH licensed Adobe Premiere Pro / After Effects AND open Remotion / NVENC pipelines.
2. **Technical Execution (20%):** Clean install from `README.md` (`pixi install` / `docker compose` / `venv`), deterministic `--mode sim` end-to-end sample rendering for judges without Adobe CC, plus real GPU Whisper + NVENC + Remotion + live Adobe Premiere/AE connectors on the RTX PRO 5000 workstation.
3. **Use of Local Inference (20%):** Runs **Perplexity Portable Computer (`PPLX 27B`)**, GPU `faster-whisper` word-level transcription, local face/subject auto-reframing, declarative `motion_spec.json` planning, and `h264_nvenc` / `aerender` rendering 100% locally (**0 cloud credits, 0 cloud SaaS video uploads, 0 external web CDNs**).
4. **Real-World Usefulness (20%):** Built as a permanent full-fledged personal YouTube/Instagram editing ecosystem reusing an existing licensed Adobe Creative Cloud suite (`.mogrt`, `.cube` LUTs, Premiere Pro UXP, After Effects `aerender`) while enforcing Instagram Reels safe zones and `-14 LUFS` mastering automatically.
5. **Quality of Brief (20%):** Clear, verifiable 1-page PDF (`brief/one_page_brief.md` + `brief/one_page_brief.html`) with real RTX PRO 5000 NVENC + Adobe + Whisper timings and zero-cloud proof.

---

## 2. Current Repository Map & Working v0.1 Baseline

```text
framecraft/
├── pixi.toml                              # Pixi 0.63 workspace (linux-64, linux-aarch64, osx-arm64, win-64; default/adobe/remotion/docs envs)
├── pyproject.toml                         # Console entrypoint `framecraft = "framecraft.cli:main"`
├── .env.example                           # Adobe CC, MOGRT/LUT/SFX paths, Whisper CUDA, NVENC, and Remotion config (never commit `.env`)
├── docker/{Dockerfile,docker-compose.yml} # Multi-target `ghcr.io/prefix-dev/pixi:latest` (`runtime` :8090 + `docs` :8000)
├── skills/                                # Centralized Modular Design & Motion-Graphics Skill Library (6 skills, extensible!)
│   ├── framecraft/SKILL.md                # Master PPLX 27B orchestrator playbook
│   ├── editorial-director/SKILL.md        # Story arcs (Hook->Problem->Proof->Payoff), silence jump-cuts, J/L cuts, safe zones
│   ├── kinetic-typography/SKILL.md        # Word-synced caption presets (`hormozi-bold`, `apple-keynote`, `tech-minimal`)
│   ├── motion-graphics/SKILL.md           # Lower thirds, glass stat cards, split-screen, code reveals, progress bars, zooms, SFX
│   ├── color-and-sound/SKILL.md           # `-14 LUFS` EBU R128 mastering, `-18 dB` sidechain music ducking, dark LUTs
│   └── adobe-bridge/SKILL.md              # Premiere Pro FCP7 XML + UXP bridge + After Effects `.jsx`/MOGRT/`aerender`
├── adobe/
│   ├── premiere-uxp/{manifest.json,index.html,bridge.js} # Premiere Pro v25+ UXP panel polling local `/api/adobe/queue`
│   └── after-effects/apply_motion_spec.jsx # Standalone ExtendScript applying `motion_spec.json` directly to AE comps
├── remotion/                              # Remotion v4 React/TypeScript starter studio (`src/Root.tsx`, `src/FrameCraftComp.tsx`)
├── src/framecraft/
│   ├── skills.py                          # Frontmatter skill registry + centralized safe-zone, caption, and color presets
│   ├── ingest.py                          # `ffprobe`, `ffmpeg silencedetect`, energy beats, `faster-whisper`/sidecar words, `generate-sample`
│   ├── timeline.py                        # Silence jump-cut remapping, OpenTimelineIO `Timeline.1` 5-track JSON, `.ass`, `.srt`, YT chapters
│   ├── motion_spec.py                     # Declarative `motion_spec.json` builder & pixel-accurate `16:9`/`9:16` safe-zone validator (`--auto-fix`)
│   ├── exporters/
│   │   ├── premiere_xml.py                # Validated Final Cut Pro 7 XML (`xmeml version="4"`) for Premiere Pro
│   │   └── ae_jsx.py                      # Parameterized After Effects ExtendScript generator + `aerender` CLI builder
│   ├── drivers/
│   │   ├── adobe_bridge.py                # Local Adobe CC binary probe, UXP queue writer, `--confirm`-gated dispatch
│   │   ├── open_render.py                 # Auto `h264_nvenc`/`libx264` + FFmpeg filter prober (`ass`/`drawtext`/`sidechaincompress`/`loudnorm`)
│   │   ├── sim.py                         # Zero-Adobe deterministic `--mode sim` driver
│   │   └── hardware.py                    # `--confirm`-gated GPU/Adobe `--mode hardware` driver
│   ├── core.py & cli.py                   # Orchestrator & 10 compact JSON CLI subcommands (<450 tokens/call)
│   └── webapp.py                          # Zero-CDN Obsidian Timeline Web Studio (`0.0.0.0:8090` prototype)
├── tests/                                 # 8 unit tests (ingest, safe-zone overlap + auto-fix, Premiere XML, AE JSX, real MP4 render, UI routes)
├── scripts/{install.sh,smoke_test.sh}     # 1-command install & end-to-end sample->ingest->export->render smoke test
├── brief/one_page_brief.{md,html}         # Contest 1-page brief (Markdown + print-ready Letter HTML)
└── docs/                                  # Pure-black Obsidian Sphinx Book Theme docs (violet `#a78bfa`, interactive Mermaid)
```

### What Already Works in v0.1 vs What Needs Production Build on Dell Pro Max Mobile

| Subsystem | Current v0.1 Baseline | Production Upgrade Needed on Dell Pro Max Mobile |
| :--- | :--- | :--- |
| **Core IR, Safe Zones & CLI** | Working (10 subcommands, `<450`-token JSON, 8 unit tests, real `16:9` & `9:16` MP4 smoke test) | Preserve 100% standalone `--mode sim` compatibility, Reels safe-zone gate, and `<450`-token CLI budget |
| **Media Intelligence (`ingest.py`)** | `ffprobe`, `silencedetect`, synthetic sample, basic Whisper hook | GPU CUDA `faster-whisper` (`large-v3-turbo` / `small`, `word_timestamps=True`), filler-word flagging (`um`/`uh`/false starts), scene-cut detection (`scdet`), local face/subject tracking for smart `16:9 -> 9:16` auto-reframe (replacing static center-crop), and multi-clip B-roll ingest |
| **Design Skill Library (`skills/`)** | 6 structured `SKILL.md` playbooks + preset dicts in `skills.py` | Expand into a full personal creator ecosystem: dynamic asset discovery (`assets/mogrt/`, `assets/luts/`, `assets/sfx/`), additional modular skills (`b-roll-director`, `sfx-foley`, `camera-reframe`, `brand-kit`, `youtube-thumbnails`), and hot-reload in Web Studio |
| **Adobe CC Connector (`adobe/`, `adobe_bridge.py`, `exporters/`)** | Valid Premiere `xmeml v4` XML + AE `.jsx`; `bridge.js` markers & `aerender` `.aep` build step are stubs | Real **two-stage After Effects automation** (`AfterFX -r script.jsx` -> builds comp + binds `.mogrt`/`.cube` -> saves `.aep` -> headless `aerender` H.264 or ProRes 4444 alpha overlay); upgrade Premiere UXP `bridge.js` with real Premiere v25+ DOM sequence/marker/MOGRT/Lumetri actions + `POST /api/adobe/status` callback |
| **Open Motion Graphics (`open_render.py` + `remotion/`)** | Portable FFmpeg `drawbox`/`drawtext`/ASS renderer + Remotion v4 starter | Wire `framecraft render --backend remotion` (60 fps spring-physics React/TS motion graphics + transparent alpha overlay composited via FFmpeg `h264_nvenc`), real B-roll `V2` cutaways, `A3` SFX hits (`whoosh`/`pop`/`riser`), `.cube` `lut3d` color grading, and replace hardcoded `#76B900` in `open_render.py` with Obsidian accent tokens |
| **Obsidian Web Studio (`webapp.py`)** | Zero-CDN timeline prototype (concurrent `V3 Motion GFX` clips overlap horizontally) | Stack concurrent `V3 Motion GFX` overlays onto non-overlapping sub-lanes; add synced HTML5 `<video>` player with live `16:9` / `9:16` safe-zone mask toggle, drag-to-trim clip handles, Media Bin multi-clip uploader, interactive Skill/Preset drawer, SSE render progress (`/api/render/progress`), and two-step `--confirm` Adobe/GPU dispatch modal |

---

## 3. Platform & Licensed Adobe Creative Cloud Architecture Notes

- **OS Reality on Dell Pro Max 16 / 18 Plus (RTX PRO 5000, 24 GB):**
  - **Windows 11 (Recommended for `--backend adobe`):** Runs BOTH **Perplexity app for Windows (`PPLX 27B`)** AND native licensed **Adobe Premiere Pro** (`C:\Program Files\Adobe\Adobe Premiere Pro *\Adobe Premiere Pro.exe`) + **Adobe After Effects** (`AfterFX.exe` & `aerender.exe`) + native CUDA `h264_nvenc` + `faster-whisper` + Remotion!
  - **Linux / WSL2 / Docker:** Runs Perplexity Linux `PPLX 27B`, CUDA `faster-whisper`, FFmpeg `h264_nvenc`, and Remotion v4 (`--backend open`), while `--backend adobe` stages portable `premiere_sequence_*.xml`, `after_effects_*.jsx`, and `uxp_bridge_queue.json` ready for import on Windows/macOS.
- **Two-Stage After Effects Automation Gotcha (CRITICAL):**
  - `aerender` renders an existing `.aep` project file — it does NOT directly execute a `.jsx` file to build a comp from scratch.
  - Therefore, live `--backend adobe --dispatch --confirm` MUST execute:
    1. **Stage 1 (Build & Save `.aep`):** Invoke `ADOBE_AFTERFX_BIN` (`AfterFX.exe -noui -r <after_effects_script.jsx>` on Windows, or macOS AppleScript `DoScriptFile`) where the generated `.jsx` creates the comp, imports A-roll/B-roll, binds `.mogrt` templates from `FRAMECRAFT_MOGRT_DIR`, applies `.cube` LUTs from `FRAMECRAFT_LUT_DIR`, sets word-synced kinetic text keyframes, and calls `app.project.save(new File(aepOutPath))`.
    2. **Stage 2 (Headless Render):** Invoke `ADOBE_AERENDER_BIN -project <aepOutPath> -comp <compName> -RStemplate "Best Settings" -OMtemplate "H.264" -output <mp4OutPath>` (or ProRes 4444 RGBA overlay for compositing in Premiere Pro / FFmpeg NVENC).

---

## 4. Phased 7-Milestone Build Plan for Dell Pro Max Mobile

Execute these milestones in order on the **Dell Pro Max Mobile (RTX PRO 5000, 24 GB)**, testing each stage before advancing:

### Milestone 1: Dell Pro Max Mobile Bring-Up & Perplexity Portable Computer (`PPLX 27B`)
1. Verify GPU, FFmpeg NVENC, Pixi, and zero-Adobe baseline:
   ```bash
   nvidia-smi
   pixi install && pixi install -e docs
   pixi run smoke-test && pixi run test
   ```
2. Install **Perplexity Portable Computer** (official Dell/NVIDIA/Perplexity setup):
   - **Windows (recommended for licensed Adobe CC):** Install Perplexity app for Windows (`perplexity.ai/hub/products/computer-for-windows`), open **Settings -> Local Models**, and turn on **`PPLX 27B`**.
   - **Linux:**
     ```bash
     sudo curl -fsSL https://packages.perplexity.ai/perplexity.gpg -o /usr/share/keyrings/perplexity.gpg
     echo "deb [signed-by=/usr/share/keyrings/perplexity.gpg] https://packages.perplexity.ai/deb stable main" \
       | sudo tee /etc/apt/sources.list.d/perplexity.list
     sudo apt-get update && sudo apt-get install -y perplexity
     ```
3. Point Perplexity Portable Computer (`PPLX 27B`) at `skills/framecraft/SKILL.md`, run `pixi run framecraft status --mode sim` to confirm `h264_nvenc` + local Adobe CC detection, and verify a complete local 27B tool-calling pass (**0 cloud credits**).

### Milestone 2: GPU Media Intelligence, Filler Detection & Smart `9:16` Auto-Reframe (`ingest.py`)
1. Enable GPU `faster-whisper` (`FRAMECRAFT_WHISPER_MODEL=large-v3-turbo` or `small`, `device=cuda`, `compute_type=float16`) with true `word_timestamps=True` and deterministic sidecar fallback when GPU/Whisper is absent.
2. Add local **filler-word & false-start detection** (marking `um`, `uh`, repeated stutters for optional jump-cut removal in `timeline.py`) and **FFmpeg scene-cut detection** (`scdet`) to align B-roll cutaways cleanly on natural shot boundaries.
3. Implement **local face/subject auto-reframe tracking** (lightweight OpenCV YuNet/Haar or MediaPipe face tracker smoothed with Savitzky-Golay/EMA keyframes stored in `ingest_manifest.json`) so `16:9` camera clips reframe dynamically into `9:16` Instagram Reels keeping the speaker or robot centered instead of static center-cropping!
4. Add multi-clip workspace ingestion (`--broll <clip1.mp4> <clip2.mp4>` + `--music <bed.mp3>`).

### Milestone 3: Extensible Personal Design Skill & Asset Ecosystem (`skills/` + `assets/`)
1. Standardize a local asset directory convention (`assets/mogrt/`, `assets/luts/`, `assets/sfx/` — sample lightweight placeholders/synthesized WAV SFX included, heavy proprietary packs git-ignored or referenced via `.env`).
2. Add 4 new modular creator skills under `skills/` (automatically discovered by `skills.py` & `framecraft list-skills`):
   - `skills/b-roll-director/SKILL.md` (B-roll cutaway rules, L-cut audio bridges, split-screen lab comparisons)
   - `skills/sfx-foley/SKILL.md` (timed whoosh/pop/riser/chime cues synced to overlay entrances & punch-in zooms)
   - `skills/camera-reframe/SKILL.md` (speaker/subject auto-reframe rules, zoom-in cadence every 4-6 s, vertical crop easing)
   - `skills/brand-kit/SKILL.md` (creator font stack, Obsidian palette tokens, intro/outro bumper rules, YouTube thumbnail frame selector)
3. Expose `POST /api/skills/reload` in `webapp.py` so editing or adding a `SKILL.md` updates the Studio immediately.

### Milestone 4: Production Licensed Adobe Creative Cloud Connector (`adobe/`, `exporters/`, `adobe_bridge.py`)
1. **After Effects Two-Stage Pipeline (`exporters/ae_jsx.py` + `adobe/after-effects/apply_motion_spec.jsx` + `drivers/adobe_bridge.py`):**
   - Update generated `.jsx` scripts to import real footage, load `.mogrt` Essential Graphics templates (`FRAMECRAFT_MOGRT_DIR`) when present (falling back to native AE shape/text layers with ease-out keyframes), apply Lumetri `.cube` LUTs (`FRAMECRAFT_LUT_DIR`), build word-synced kinetic captions + lower thirds + glass stat callouts, and save `framecraft_<aspect>.aep`.
   - Wire `--dispatch --confirm` in `adobe_bridge.py` to execute Stage 1 (`ADOBE_AFTERFX_BIN -noui -r <jsx>`) followed by Stage 2 (`ADOBE_AERENDER_BIN -project <aep> ...`), logging stdout/stderr and verifying the rendered output file with `ffprobe`.
2. **Premiere Pro v25+ UXP Panel (`adobe/premiere-uxp/`):**
   - Upgrade `bridge.js` to import `premiere_sequence_*.xml`, open the target sequence, add color-coded editorial beat markers (`Hook`, `Problem`, `Proof`, `Payoff`), insert staged `.mogrt` / AE alpha renders onto `V3`, apply `-14 LUFS` loudness metadata, and POST job completion back to `/api/adobe/status` (authenticated with optional `ADOBE_BRIDGE_TOKEN`).
   - Add a **Premiere XML + FCPXML round-trip validator** unit test confirming tracks `V1-V3` & `A1-A3` parse cleanly.

### Milestone 5: Studio-Quality Open Motion Graphics (`remotion/` + FFmpeg NVENC `open_render.py`)
1. Upgrade `remotion/src/FrameCraftComp.tsx` to render broadcast-grade 60 fps spring-physics motion graphics driven directly by `motion_spec.json`: word-by-word active-word highlight captions (`hormozi-bold`, `apple-keynote`, `tech-minimal`), frosted glass stat callouts, animated lower thirds, split-screen comparisons, terminal code typing reveals, animated progress bar, and punch-in zooms.
2. Add `--backend remotion` (and hybrid mode: render transparent Remotion overlay pass + composite over NVENC-reframed A-roll/B-roll with `lut3d`, `A3` SFX cues, `-18 dB` sidechain music ducking, and `-14 LUFS` `loudnorm`!).
3. Update `open_render.py` to:
   - Use Obsidian palette tokens (`#A78BFA` violet / `#52A65A` shaded emerald, replacing hardcoded `#76B900`).
   - Composite real `V2` B-roll cutaways, dynamic `crop` auto-reframe expressions, `lut3d` `.cube` grading when configured, and `A3` SFX cues.
   - Benchmark and log real RTX PRO 5000 `h264_nvenc` encode speed (`x realtime`).

### Milestone 6: Production Obsidian Creator NLE Web Studio (`webapp.py`)
1. Fix the known `V3 Motion GFX` timeline overlap by stacking concurrent overlay clips onto non-overlapping sub-lanes (`V3a`, `V3b`, `V3c`).
2. Upgrade `src/framecraft/webapp.py` (strictly **zero external CDNs**):
   - Synced inline HTML5 `<video>` preview player with clickable `16:9` YouTube & `9:16` Instagram Reels safe-zone HUD mask overlay + live playhead scrubbing on the multi-track timeline (`V1 A-Roll`, `V2 B-Roll`, `V3a-c Motion GFX`, `A1 Dialogue`, `A2 Music`, `A3 SFX`).
   - Interactive drag-to-trim cut/overlay handles that write directly back to `motion_spec.json` + trigger instant safe-zone re-validation.
   - Local Media Bin (select/upload A-roll, B-roll, music bed, LUT, or MOGRT) + interactive Design Skill Library & Preset switcher.
   - Live SSE render progress bar (`/api/render/progress`) + two-step `--confirm` dispatch modal for Adobe CC / GPU batch rendering.

### Milestone 7: Flagship Trilogy Edit, Docs Refresh & Hackathon Submission Pack
1. Run FrameCraft end-to-end on real raw footage from Entry #2 (**RapidPrototyper** Bambu P2S 3xSFP+3xSC print) and Entry #1 (**ReflexGraph** Seeed reBot Arm insertion) to produce BOTH a polished `16:9` YouTube edit AND a `9:16` Instagram Reel using **Perplexity Portable Computer (`PPLX 27B`)** (**0 cloud credits**).
2. Capture screenshots of the Obsidian NLE Studio, `9:16` safe-zone verification, Premiere Pro UXP panel / After Effects comp, and Remotion preview into `docs/source/_static/images/`.
3. Update `README.md`, `docs/`, and `brief/one_page_brief.{md,html}` with real RTX PRO 5000 NVENC + Whisper + Adobe timings and export `brief/one_page_brief.pdf`.

---

## 5. Non-Negotiable Safety, Mastering, Theme & Hygiene Rules

1. **Instagram Reels `9:16` Safe-Zone Lock (`1080 x 1920`):** Blocked margins MUST remain `top 250 px`, `bottom 380 px`, `right 140 px`, `left 60 px`. Every caption and overlay MUST pass `validate_safe_zones()` before rendering or Adobe export.
2. **Audio Mastering Lock:** Broadcast `-14 LUFS` EBU R128 loudness normalization (`TP=-1.5`, `LRA=11`) + `-18 dB` dialogue sidechain music ducking.
3. **Hardware / Adobe Safety Gate:** `--mode hardware` and `export-adobe --dispatch` MUST block (exit code `2`, `"status": "blocked"`) unless `--confirm` is explicitly passed.
4. **Zero Cloud & 27B Token Budget:** **0 cloud credits**, **0 raw footage uploaded**, **0 external CDNs** in `webapp.py`, and every `framecraft` CLI command MUST emit compact JSON under `450` tokens.
5. **Accent Color Lock:** Electric Violet (`--brand-accent: #a78bfa`) in `docs/source/_static/css/custom.css`.
6. **Sphinx Docs Hygiene:** **Zero em-dashes** (`—` or `&mdash;`) anywhere inside `docs/`; use `:::{card-footer}`, quote Mermaid edge labels containing `--`, keep `:sync-group: platform` (`linux`/`macos`/`windows`) tabs, and keep `js/mermaid-interactive.js` + `js/responsive-nav.js` registered in `docs/conf.py`.
7. **Git Conventions:** Present-tense commit messages (`Add`, `Update`, `Fix`, `Remove`), logical multi-commit history, never commit `.env`, `.certs/`, `models/`, `media/`, `outputs/`, `remotion/node_modules/`, `*.mp4`, `*.mov`, `*.mkv`, `*.wav`, `*.aep`, `*.prproj`, `.pixi/`, or `docs/_build/`, and never push unprompted.

---

## 6. Mandatory Verification Commands (Run Before Every Commit)

```bash
# 1. End-to-end zero-Adobe smoke test (sample -> ingest -> plan -> safe-zone -> Premiere XML/AE JSX -> 16:9 & 9:16 MP4)
bash scripts/smoke_test.sh

# 2. Full unit test suite (8+ tests including safe-zone collision detection & auto-fix)
PYTHONPATH=src python3 -m unittest discover -s tests -v

# 3. Strict zero-warning Sphinx HTML build
pixi run -e docs docs-build
# (or: sphinx-build -b html -E -a -W --keep-going docs docs/_build/html)
```
