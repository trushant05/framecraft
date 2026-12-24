# Implementation Blueprint & Dell Pro Max Mobile Build Plan

This page provides the complete engineering specification, modular Design Skill Library contract, licensed Adobe Creative Cloud connector protocol, open Remotion/NVENC pipeline, and 7-milestone production build roadmap for **FrameCraft** on a **Dell Pro Max 16 / 18 Plus Mobile (NVIDIA RTX PRO 5000, 24 GB VRAM)** (mirrored for coding agents in root `AGENTS.md`).

## Connected Hackathon Trilogy (100% Standalone Repos)

| Entry | Repository | Dell Workstation & Local Model | Role in Closed-Loop Story |
| :--- | :--- | :--- | :--- |
| **1** | [ReflexGraph](https://github.com/trushant05/reflexgraph) | **Dell Pro Max T2** · RTX PRO 6000 (96 GB) · `PPLX 27B` | Generates raw robotics lab & live Real→Sim→Real reflex insertion footage. |
| **2** | [RapidPrototyper](https://github.com/trushant05/rapidprototyper) | **Dell Pro Precision with GB10** (128 GB Unified) · `Qwen 3.8 27B` | Generates voice-to-CAD timelapse & Bambu Lab P2S 3×SFP + 3×SC print-bed clips. |
| **3 (This Repo)** | [FrameCraft](https://github.com/trushant05/framecraft) | **Dell Pro Max 16 / 18 Plus** · RTX PRO 5000 (24 GB) · `PPLX 27B` | Edits raw footage into polished `16:9` YouTube & `9:16` Instagram Reels videos locally via licensed Adobe CC or Remotion/NVENC. |

:::{admonition} Standalone & Judging Compliance
:class: note

**FrameCraft** requires zero Adobe license, zero external cloud APIs, and zero sibling repositories in `--mode sim --backend open`: `bash scripts/smoke_test.sh` synthesizes sample A-roll, detects silences, validates Reels safe zones, exports valid Premiere XML + AE JSX, and renders real playable `16:9` and `9:16` MP4s. On the **Dell Pro Max Mobile**, **Perplexity Portable Computer (`PPLX 27B`)** drives the full local studio at **0 cloud credits**.
:::

## Extensible Modular Design Skill Library (`skills/*/SKILL.md`)

| Skill | Responsibility | Key Presets & Rules |
| :--- | :--- | :--- |
| **`framecraft`** | Master Perplexity Portable Computer (`PPLX 27B`) orchestrator | Enforces `ingest → plan-edit → validate-safe-zones → export-adobe / render` loop via `pixi run framecraft`. |
| **`editorial-director`** | Narrative pacing & structure | Hook → Problem → Proof → Payoff, silence jump-cutting (`-30 dB` / `>= 0.45 s`), J/L-cut overlaps, safe zones. |
| **`kinetic-typography`** | Word-level caption styling | `hormozi-bold`, `apple-keynote`, `tech-minimal` synced to millisecond `faster-whisper` timestamps. |
| **`motion-graphics`** | Parameterized overlay catalog | `lower_third`, `glass_stat_callout`, `split_screen`, `code_terminal_reveal`, `progress_bar`, `punch_in_zoom`, `sfx_cue`. |
| **`color-and-sound`** | Broadcast finishing | EBU R128 `-14 LUFS` `loudnorm`, `-18 dB` sidechain music ducking, `.cube` LUT & dark technical grades. |
| **`adobe-bridge`** | Licensed Adobe CC handoff | Premiere Pro `xmeml v4` XML + UXP v25+ panel; two-stage After Effects `.jsx -> .aep -> aerender` pipeline. |
| **Planned Personal Skills** *(Milestone 3)* | Full personal creator studio | `b-roll-director`, `sfx-foley`, `camera-reframe`, `brand-kit`, plus local `assets/{mogrt,luts,sfx}/` discovery. |

## Dual Backend Protocol & Safe-Zone Matrix

| Layer | Target / Interface | Engineering & Safety Requirement |
| :--- | :--- | :--- |
| **Licensed Adobe Premiere Pro** | `premiere_sequence_*.xml` (`xmeml v4`) + `adobe/premiere-uxp/` | Runs natively on Windows 11 (Dell Pro Max Mobile) or macOS; UXP panel polls `/api/adobe/queue`, imports XML, writes color-coded beat markers, places `.mogrt` templates on `V3`, and posts status to `/api/adobe/status`. |
| **Licensed Adobe After Effects** | Two-stage `AfterFX -r <jsx>` → `aerender -project <aep>` | Stage 1 builds comp, binds `FRAMECRAFT_MOGRT_DIR` & `FRAMECRAFT_LUT_DIR`, and saves `.aep`; Stage 2 invokes headless `aerender` strictly behind `--confirm`. |
| **Open FFmpeg NVENC & Remotion** | `drivers/open_render.py` + `remotion/` | Auto-selects `h264_nvenc` on RTX PRO 5000 (`libx264` fallback), composites Remotion 60 fps spring-physics overlays, `V2` B-roll, `A3` SFX, and `.cube` `lut3d` grading. |
| **Safe-Zone & Mastering Gate** | `motion_spec.py` | Enforces `9:16` (`1080 × 1920`) Instagram Reels blocked margins (`top 250 px`, `bottom 380 px`, `right 140 px`, `left 60 px`) with `--auto-fix`, `-14 LUFS` loudness, and `-18 dB` sidechain ducking. |

## 7-Milestone Dell Pro Max Mobile Build Roadmap

1. **Dell Pro Max Mobile Bring-Up & Perplexity Portable Computer:** Verify RTX PRO 5000 (`24 GB`, `h264_nvenc`), Pixi (`default`, `adobe`, `remotion`, `docs`), install Perplexity Portable Computer (`PPLX 27B`), and test `skills/framecraft/SKILL.md`.
2. **GPU Media Intelligence & Smart `9:16` Auto-Reframe (`ingest.py`):** Add CUDA `faster-whisper` (`large-v3-turbo`, `word_timestamps=True`), filler-word flagging, FFmpeg `scdet` scene cuts, OpenCV/MediaPipe subject auto-reframe tracking, and multi-clip B-roll ingest.
3. **Personal Design Skill & Asset Ecosystem (`skills/`, `assets/`):** Add `b-roll-director`, `sfx-foley`, `camera-reframe`, and `brand-kit` skills plus local `assets/{mogrt,luts,sfx}/` discovery and `/api/skills/reload`.
4. **Full Licensed Adobe CC Connector (`adobe/`, `exporters/`, `adobe_bridge.py`):** Implement two-stage After Effects `.jsx -> .aep -> aerender` automation and real Premiere Pro v25+ UXP DOM actions + status callbacks.
5. **Studio-Quality Open Renderer (`remotion/` + `open_render.py`):** Wire `--backend remotion` hybrid alpha compositing over NVENC video with `V2` B-roll, `A3` SFX cues, `lut3d` `.cube` grading, and Obsidian palette tokens.
6. **Production Obsidian Creator NLE Web Studio (`webapp.py`):** Stack concurrent `V3 Motion GFX` clips onto non-overlapping sub-lanes, add synced HTML5 `<video>` player with live safe-zone mask overlay, drag-to-trim handles, Media Bin, Skill switcher, SSE render progress, and two-step `--confirm` dispatch modal (zero CDNs).
7. **Flagship Trilogy Edit, Docs & Submission Pack:** Cut real `16:9` YouTube & `9:16` Reels edits from RapidPrototyper + ReflexGraph raw clips at **0 cloud credits**, capture screenshots & NVENC metrics into `docs/`, and export `brief/one_page_brief.pdf`.
