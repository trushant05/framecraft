# AGENTS.md — FrameCraft Complete Engineering & Agent Implementation Guide

**FrameCraft** (Entry #3 — Dell Pro Precision × NVIDIA × Perplexity Portable Computer Hackathon) is a **local-first agentic YouTube & Instagram Reels video editing and motion-graphics ecosystem** combining a **6-skill modular Design Library**, **OpenTimelineIO IR**, **licensed Adobe Creative Cloud connectors (Premiere Pro + After Effects)**, **Remotion React/TS studio**, and **FFmpeg NVIDIA NVENC rendering**.

---

## 1. Mission, Hardware Target & Trilogy Context

| Dimension | Specification |
| :--- | :--- |
| **Target Dell Workstation** | **Dell Pro Max Mobile** · NVIDIA RTX PRO 5000 (**24 GB VRAM**) |
| **Local AI Harness (Mandatory)** | **Perplexity Portable Computer** running **`PPLX 27B`** 100% locally (**0 cloud credits**, **0 cloud SaaS video uploads**) |
| **Dual Rendering / NLE Backends** | `--backend adobe` (Licensed **Adobe Premiere Pro** FCP7 XML + UXP panel & **After Effects** `.jsx` + headless `aerender`) **AND** `--backend open` (**FFmpeg `h264_nvenc`/`libx264`** + **Remotion v4** React/TS studio) |
| **Connected Trilogy Role** | Standalone repo #3. Takes raw lab & print footage from [ReflexGraph](https://github.com/trushant05/reflexgraph) and [RapidPrototyper](https://github.com/trushant05/rapidprototyper) (or any creator footage) to produce finished `16:9` YouTube & `9:16` Instagram Reels videos locally. **Must remain 100% runnable standalone without Adobe CC or the other repos.** |

---

## 2. Repository Map & Implementation Contracts

```text
framecraft/
├── pixi.toml                             # Pixi 0.63 workspace (linux-64, linux-aarch64, osx-arm64, win-64; default/adobe/remotion/docs envs)
├── pyproject.toml                        # Console entrypoint `framecraft = "framecraft.cli:main"`
├── docker/{Dockerfile,docker-compose.yml} # Multi-target `ghcr.io/prefix-dev/pixi:latest` (`runtime` `:8090` + `docs` `:8000`)
├── skills/                               # Centralized Modular Design & Motion-Graphics Skill Library (6 skills)
│   ├── framecraft/SKILL.md               # Master PPLX 27B orchestrator playbook
│   ├── editorial-director/SKILL.md       # Story arcs (Hook→Problem→Proof→Payoff), silence jump-cuts, J/L cuts, safe zones
│   ├── kinetic-typography/SKILL.md       # Word-synced caption presets (`hormozi-bold`, `apple-keynote`, `tech-minimal`)
│   ├── motion-graphics/SKILL.md          # Lower thirds, glass stat cards, split-screen, code reveals, progress bars, punch-in zooms, SFX
│   ├── color-and-sound/SKILL.md          # `-14 LUFS` EBU R128 mastering, `-18 dB` sidechain music ducking, dark LUTs
│   └── adobe-bridge/SKILL.md             # Premiere Pro FCP7 XML + UXP bridge + After Effects `.jsx`/MOGRT/`aerender`
├── adobe/
│   ├── premiere-uxp/{manifest.json,index.html,bridge.js} # Premiere Pro v25+ UXP panel polling local `/api/adobe/queue`
│   └── after-effects/apply_motion_spec.jsx # Standalone ExtendScript applying `motion_spec.json` directly to AE comps
├── remotion/                             # Remotion v4 React/TypeScript starter studio (`src/Root.tsx`, `src/FrameCraftComp.tsx`)
├── src/framecraft/
│   ├── skills.py                         # Frontmatter skill registry + centralized safe-zone, caption, and color presets
│   ├── ingest.py                         # `ffprobe`, `ffmpeg silencedetect`, energy beats, `faster-whisper`/sidecar words, `generate-sample`
│   ├── timeline.py                       # Silence jump-cut remapping, OpenTimelineIO `Timeline.1` 5-track JSON, `.ass`, `.srt`, YT chapters
│   ├── motion_spec.py                    # Declarative `motion_spec.json` builder & pixel-accurate `16:9`/`9:16` safe-zone validator (`--auto-fix`)
│   ├── exporters/
│   │   ├── premiere_xml.py               # Validated Final Cut Pro 7 XML (`xmeml version="4"`) for Premiere Pro
│   │   └── ae_jsx.py                     # Parameterized After Effects ExtendScript generator + `aerender` CLI builder
│   ├── drivers/
│   │   ├── adobe_bridge.py               # Local Adobe CC binary probe, UXP queue writer, `--confirm`-gated live dispatch
│   │   ├── open_render.py                # Auto `h264_nvenc`/`libx264` + FFmpeg filter prober (`ass`/`drawtext`/`sidechaincompress`/`loudnorm`)
│   │   ├── sim.py                        # Zero-Adobe deterministic `--mode sim` driver
│   │   └── hardware.py                   # `--confirm`-gated GPU/Adobe `--mode hardware` driver
│   ├── core.py & cli.py                  # Orchestrator & 10 compact JSON CLI subcommands (<450 tokens/call)
│   └── webapp.py                         # Zero-CDN Obsidian Timeline Web Studio (`0.0.0.0:8090` — separate polish track)
├── tests/                                # 8 unit tests (ingest, safe-zone overlap + auto-fix, Premiere XML, AE JSX, real MP4 render, UI routes)
├── scripts/{install.sh,smoke_test.sh}    # 1-command install & end-to-end sample→ingest→export→render smoke test
├── brief/one_page_brief.{md,html}        # Contest 1-page brief (Markdown + print-ready Letter HTML)
└── docs/                                 # Pure-black Obsidian Sphinx Book Theme docs (violet `#a78bfa`)
```

### Compact CLI Contract (`framecraft`)
Every command MUST emit strict JSON under `450` estimated tokens:
`status` · `list-skills` · `generate-sample` · `ingest` · `plan-edit` · `validate-safe-zones` · `export-adobe` · `render` · `run` · `serve`.

### Safe-Zone & Mastering Invariants (DO NOT RELAX)
- **Instagram Reels `9:16` (`1080 × 1920`) blocked UI margins:** `top 250 px`, `bottom 380 px`, `right 140 px`, `left 60 px`. Every caption and motion-graphics bounding box MUST pass `validate_safe_zones()` before rendering.
- **Audio Mastering:** Broadcast `-14 LUFS` loudness normalization + `-18 dB` sidechain music ducking under dialogue.
- **Safety Gate:** `--mode hardware` and `export-adobe --dispatch` MUST block (exit code `2`, `"status": "blocked"`) without `--confirm`.

---

## 3. Adobe Suite & Hardware Integration Details (For Separate On-Machine Sessions)

When extending the live Adobe Creative Cloud ecosystem on the **Dell Pro Max Mobile (RTX PRO 5000, 24 GB)**:

1. **Environment Variables (`.env`, never committed):**
   - `ADOBE_AERENDER_BIN` — Path to After Effects `aerender` / `aerender.exe` executable.
   - `ADOBE_PREMIERE_BIN` — Path to Adobe Premiere Pro executable.
   - `FRAMECRAFT_MOGRT_DIR` — Local directory of custom `.mogrt` Essential Graphics templates referenced by `skills/motion-graphics/SKILL.md`.
   - `FRAMECRAFT_LUT_DIR` — Local directory of `.cube` Lumetri / FFmpeg LUT files referenced by `skills/color-and-sound/SKILL.md`.
2. **Premiere Pro UXP & After Effects Integration:**
   - Load `adobe/premiere-uxp/` via Adobe UXP Developer Tool (UDT) in Premiere Pro v25+; panel polls local `/api/adobe/queue` or imports generated `premiere_sequence_*.xml` directly (`File → Import`).
   - Run `adobe/after-effects/apply_motion_spec.jsx` (or generated `after_effects_*.jsx`) in After Effects and execute headless GPU renders via `aerender`.
3. **Remotion + NVIDIA NVENC Acceleration:**
   - `open_render.py` automatically selects `h264_nvenc` when `nvidia-smi` and FFmpeg NVENC are present, falling back to `libx264` on CPU/macOS.
   - `remotion/` reads the exact same `motion_spec.json` (`npm install && npx remotion studio`) for interactive React/TypeScript spring-physics previews.
4. **Deferred Web Studio Polish Track (`src/framecraft/webapp.py`):**
   - Web app implementation/refinement is handled separately. Known minor visual item when revisiting `webapp.py`: stack overlapping concurrent items on `V3 Motion GFX` (`progress_bar`, `lower_third`, `glass_stat_callout`, `punch_in_zoom`) into non-overlapping sub-lanes so clip labels never collide.

---

## 4. Theme, Docs, Verification & Git Rules

1. **Accent Color:** Electric Violet (`--brand-accent: #a78bfa`) in `docs/source/_static/css/custom.css`.
2. **Sphinx Book Hygiene:** Use `:::{card-footer}`, quote Mermaid edge labels containing `--`, maintain `:sync-group: platform` (`linux`/`macos`/`windows`) tabs across all instruction blocks, and enforce zero-warning builds (`-W`).
3. **Git Conventions:** Present-tense verbs (`Add`, `Update`, `Fix`, `Remove`), logical multi-commit history, never commit `.env`/`outputs/`/`.pixi/`/`remotion/node_modules/`/`docs/_build/`, and never push unprompted.
4. **Mandatory Verification Before Every Commit:**

```bash
# 1. End-to-end zero-Adobe smoke test (sample -> ingest -> plan -> safe-zone -> Premiere XML/AE JSX -> 16:9 & 9:16 MP4)
bash scripts/smoke_test.sh

# 2. Full unit test suite (8 tests including safe-zone collision detection & auto-fix)
PYTHONPATH=src python3 -m unittest discover -s tests -v

# 3. Strict zero-warning Sphinx HTML build
sphinx-build -b html -E -a -W --keep-going docs docs/_build/html
```
