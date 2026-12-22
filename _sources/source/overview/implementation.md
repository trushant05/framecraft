# Implementation Blueprint & Trilogy Context

This page provides the complete implementation specification, Adobe Creative Cloud connector protocol, and agent handoff details for **FrameCraft** (mirrored for coding agents in root `AGENTS.md`).

## Connected Hackathon Trilogy (100% Standalone Repos)

| Entry | Repository | Dell Workstation & Model | Role in Closed-Loop Story |
| :--- | :--- | :--- | :--- |
| **1** | [ReflexGraph](https://github.com/trushant05/reflexgraph) | **Dell Pro Max T2** · RTX PRO 6000 (96 GB) · `PPLX 27B` | Generates raw robotics lab & live Real→Sim→Real reflex insertion footage. |
| **2** | [RapidPrototyper](https://github.com/trushant05/rapidprototyper) | **Dell Pro Precision GB10** (128 GB Unified) · `Qwen 3.8 27B` | Generates voice-to-CAD timelapse & Bambu Lab P2S 3×SFP + 3×SC print-bed clips. |
| **3 (This Repo)** | [FrameCraft](https://github.com/trushant05/framecraft) | **Dell Pro Max Mobile** · RTX PRO 5000 (24 GB) · `PPLX 27B` | Edits raw footage into polished `16:9` YouTube & `9:16` Instagram Reels videos locally via Adobe CC or Remotion/NVENC. |

:::{admonition} Standalone Guarantee
:class: note

**FrameCraft** requires zero Adobe license, zero external cloud APIs, and zero sibling repositories in `--mode sim --backend open`: `bash scripts/smoke_test.sh` synthesizes sample A-roll, detects silences, validates Reels safe zones, exports valid Premiere XML + AE JSX, and renders real playable `16:9` and `9:16` MP4s.
:::

## Modular 6-Skill Design Library (`skills/*/SKILL.md`)

| Skill | Responsibility | Key Presets & Rules |
| :--- | :--- | :--- |
| **`framecraft`** | Master Perplexity Portable Computer (`PPLX 27B`) orchestrator | Enforces `ingest → plan-edit → validate-safe-zones → export-adobe / render` loop via `pixi run framecraft`. |
| **`editorial-director`** | Narrative pacing & structure | Hook → Problem → Proof → Payoff, silence jump-cutting (`-35 dB` / `>= 0.45 s`), J/L-cut overlaps, safe zones. |
| **`kinetic-typography`** | Word-level caption styling | `hormozi-bold`, `apple-keynote`, `tech-minimal` synced to millisecond `faster-whisper` timestamps. |
| **`motion-graphics`** | Parameterized overlay catalog | `lower_third`, `glass_stat_callout`, `split_screen`, `code_terminal_reveal`, `progress_bar`, `punch_in_zoom`, `sfx_cue`. |
| **`color-and-sound`** | Broadcast finishing | EBU R128 `-14 LUFS` `loudnorm`, `-18 dB` sidechain music ducking, dark technical LUT presets. |
| **`adobe-bridge`** | Licensed Adobe CC handoff | Premiere Pro `xmeml v4` XML + UXP panel polling `/api/adobe/queue`; After Effects `.jsx` + `aerender` MOGRT rendering. |

## Dual Backend Integration Specification

1. **Licensed Adobe Creative Cloud (`--backend adobe`):**
   - **Premiere Pro:** Import generated `premiere_sequence_*.xml` directly (`File → Import`) or load `adobe/premiere-uxp/` via Adobe UXP Developer Tool (Premiere v25+) to stream commands from the local bridge queue.
   - **After Effects:** Execute generated `after_effects_*.jsx` (or standalone `adobe/after-effects/apply_motion_spec.jsx`) to mutate Essential Graphics / text / MOGRT comps, then render headlessly via `aerender` (`ADOBE_AERENDER_BIN` in `.env`, gated behind `--confirm`).
2. **Open Local Renderer & Remotion Studio (`--backend open`):**
   - **FFmpeg NVENC (`drivers/open_render.py`):** Auto-detects `nvidia-smi` + `h264_nvenc` on RTX PRO 5000 with transparent `libx264` fallback and dynamic filter probing (`ass`, `drawtext`, `sidechaincompress`, `loudnorm`).
   - **Remotion v4 (`remotion/`):** `src/Root.tsx` & `src/FrameCraftComp.tsx` read `motion_spec.json` directly for React/TypeScript spring-physics motion graphics.
3. **Instagram Reels Safe-Zone Invariants (`motion_spec.py`):**
   - `9:16` (`1080 × 1920`) blocked margins: `top 250 px`, `bottom 380 px`, `right 140 px`, `left 60 px`. `--auto-fix` clamps any colliding caption or overlay cleanly into the safe region.
4. **Separate Web Studio Polish Track:**
   - Dedicated interactive timeline UI refinements (`src/framecraft/webapp.py`, including stacking concurrent `V3 Motion GFX` clips onto non-overlapping sub-lanes) are documented in `AGENTS.md` for separate implementation.
