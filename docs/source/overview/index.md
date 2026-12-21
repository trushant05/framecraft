# Overview

> Local-first agentic video editing and motion-graphics ecosystem with OpenTimelineIO, composable design skills, Adobe Creative Cloud bridge, and Remotion/NVENC on Dell RTX PRO 5000.

```{margin} Hackathon Target
Built for the **Dell Pro Precision × NVIDIA × Perplexity Portable Computer Hackathon** targeting the **Dell Pro Max Mobile (RTX PRO 5000, 24 GB VRAM)** running `PPLX 27B` completely offline.
```

## Problem Statement

Independent YouTube creators, developer advocates, and technical founders spend **4–8 hours per short video** repeating mechanical post-production work across disconnected tools: trimming dead air, syncing word-level captions, rebuilding lower thirds and metric callouts in After Effects, reframing `16:9` widescreen masters into `9:16` Instagram Reels without colliding with mobile UI buttons, and normalizing loudness to `-14 LUFS`.

Cloud SaaS AI editors (Descript, OpusClip, Runway, CapCut Pro) force creators to:

1. **Upload multi-gigabyte unreleased raw camera footage** to third-party servers,
2. **Pay recurring per-minute cloud rendering credits** and locked SaaS subscriptions, and
3. **Abandon pro NLE timelines** — locking edits inside proprietary browser silos instead of handing off editable sequences to licensed **Adobe Premiere Pro** and **After Effects**.

## How FrameCraft Solves It

**FrameCraft** turns a local **Dell Pro Max Mobile (RTX PRO 5000, 24 GB VRAM)** running **Perplexity Portable Computer (`PPLX 27B`)** into a complete private post-production studio:

- **Composable Design Skill Library (`skills/`):** Six structured Markdown specifications encode editorial story arcs, silence jump-cut thresholds, kinetic typography presets, parameterized motion graphics, `-14 LUFS` sidechain audio mastering, and Adobe Creative Cloud bridge protocols.
- **Universal OpenTimelineIO IR (`timeline.otio.json` + `motion_spec.json`):** Separates creative edit decisions from rendering backends so the same verified timeline drives **Adobe Premiere Pro / After Effects**, **Remotion React/TS**, or **local FFmpeg NVENC/libx264**.
- **Deterministic Reels Safe-Zone Gate:** Mathematically checks every caption and overlay bounding box against Instagram Reels' `9:16` blocked zones (`250 px` top, `380 px` bottom, `140 px` right rail, `60 px` left margin) before a single frame renders.
- **Zero-Cloud Privacy & Safety Gating:** `0` cloud credits, `0` external CDNs in the Obsidian Web Studio (`:8090`), and strict `--confirm` gating before mutating live desktop Adobe CC projects or launching GPU `aerender` jobs.

:::{admonition} Dual Execution Modes
:class: tip

Judges without an Adobe Creative Cloud license can run the full pipeline immediately via `--mode sim --backend open` (`bash scripts/smoke_test.sh`), which synthesizes real sample A-roll, detects silences, exports real Premiere `.xml` + AE `.jsx`, and renders playable `16:9` and `9:16` MP4 masters in under 6 seconds.
:::

## Measured Results & Target Environment

| Metric | Cloud SaaS / Manual Baseline | FrameCraft (Measured) |
| :--- | :--- | :--- |
| **Target Workstation** | Cloud GPU farm + SaaS upload | **Dell Pro Max Mobile — RTX PRO 5000 (24 GB VRAM)** |
| **Local AI Harness** | Remote closed LLM API | **Perplexity Portable Computer (`PPLX 27B`)** |
| **Cloud Credits / Raw Footage Uploads** | \$20–\$80/mo · 100% uploaded | **0 credits · 0 bytes uploaded** |
| **Sample Ingest + Silence Trim (`8.0s` raw)** | Manual timeline razor cuts | **3 silences (`2.15 s`) auto-cut → `6.35 s` (`3` clips, `22` words)** |
| **Safe-Zone Verification (`16:9` & `9:16`)** | Visual guesswork after posting | **12/12 elements verified · 0 IG Reels UI collisions** |
| **Adobe CC Handoff (`export-adobe`)** | Manual project reconstruction | **Valid `xmeml v4` XML (3 clips, 8 markers) + AE `.jsx` (8 keyframes)** |
| **`16:9` YouTube MP4 Render (`1920×1080`)** | Cloud queue wait (`2–5 min`) | **1,722 ms (`3.72×` realtime, `libx264` fallback; `261 KB`)** |
| **`9:16` Reels MP4 Render (`1080×1920`)** | Re-edit from scratch | **1,890 ms (`3.39×` realtime, `libx264` fallback; `283 KB`)** |
| **Audio Mastering** | Manual gain & limiter pass | **Automated `-14 LUFS` `loudnorm` + `-18 dB` sidechain music ducking** |
