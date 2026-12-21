---
name: kinetic-typography
version: "0.1.0"
description: Word-synced kinetic caption presets (hormozi-bold, apple-keynote, tech-minimal) driven by millisecond timestamps and compiled to ASS subtitles, Remotion React, and AE keyframes.
tags:
  - typography
  - captions
  - ass
  - remotion
presets:
  - hormozi-bold
  - apple-keynote
  - tech-minimal
---

# Kinetic Typography Skill

Generates rhythm-synced caption chunks from local word timestamps (`faster-whisper` or sidecar JSON) and guarantees legibility across both `16:9` YouTube and `9:16` Instagram Reels safe zones.

## Caption Presets

### 1. `hormozi-bold` (High-Retention Reels & Shorts)
- **Chunking:** 2–3 words per beat, UPPERCASE transformation.
- **Font:** Extra-bold geometric sans (`Inter Black` / `DejaVu Sans Bold`), `68 px` (`9:16`) or `62 px` (`16:9`).
- **Active-Word Highlight:** Electric Violet `#A78BFA` (or `#FACC15` emphasis on numeric tokens) with `4 px` pure-black `#050505` stroke + subtle shadow.
- **Anchor:** Centered horizontally inside safe rect (`x=500` on `9:16`, `x=960` on `16:9`), vertical center `y=1240` (`9:16`) or `y=860` (`16:9`) — strictly above the `380 px` Reels bottom chrome.
- **Motion:** `100% -> 110%` spring pop on active word onset (`120 ms` settle).

### 2. `apple-keynote` (Executive & Product Demos)
- **Chunking:** 4–6 words per phrase, natural sentence case.
- **Font:** Clean medium sans (`SF Pro Display` / `Inter Medium`), `48 px`.
- **Backdrop:** Translucent obsidian pill (`rgba(5, 5, 5, 0.74)`), `1 px` subtle border (`#1E1E26`), `#F4F4F6` crisp foreground.
- **Motion:** `120 ms` opacity fade with zero jitter.

### 3. `tech-minimal` (Developer & Hardware Deep-Dives)
- **Chunking:** 3–5 words per line, preserves camelCase/flags (`--mode sim`, `NVENC`).
- **Font:** Monospace (`JetBrains Mono` / `DejaVu Sans Mono`), `44 px`.
- **Palette:** `#E4E4EC` base text, `#A78BFA` accent highlight on CLI flags, model names, and numbers.
- **Backdrop:** Compact obsidian terminal strip anchored safely above lower-third zone.

## Subtitle Compilation Targets

| Backend | Artifact | How Words Sync |
| :--- | :--- | :--- |
| **Open FFmpeg** | `captions_<aspect>.ass` + `.srt` | Exact `hh:mm:ss.cc` events with `{\c&HFA8BA7&}` active-word highlight |
| **Remotion Studio** | `motion_spec_<aspect>.json` | Frame-accurate `spring()` highlight per `word.start` / `word.end` |
| **Adobe After Effects** | `apply_motion_spec.jsx` | Keyframed `Source Text` + Essential Graphics style expressions |
