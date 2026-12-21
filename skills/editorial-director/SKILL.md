---
name: editorial-director
version: "0.1.0"
description: Story arc structure (Hook, Problem, Proof, Payoff), automated silence jump-cutting, J/L-cut pacing rules, and 16:9 YouTube vs 9:16 Instagram Reels UI safe-zone geometry.
tags:
  - editorial
  - pacing
  - safe-zones
  - story-arc
presets:
  - youtube-16x9-hook
  - reels-9x16-retention
  - fast-tech-explainer
---

# Editorial Director Skill

Governs narrative pacing, dead-air removal, multi-track cut cadence, and platform UI safe zones inside `timeline.otio.json`.

## 1. Four-Beat Story Arc

| Beat | Target Window | Editorial Goal | Track Cue |
| :--- | :--- | :--- | :--- |
| **Hook** | `0.0s – 3.0s` | Pattern-interrupt statement + immediate visual stake | `V3` Kinetic Title + `punch_in_zoom` (`1.06x`) |
| **Problem** | `3.0s – 25%` | Frame the creator bottleneck with brisk jump cuts | `V1` Tight silence trims (`-30 dB`, `0.45s`) |
| **Proof** | `25% – 80%` | Show screen recording, telemetry, or real build result | `V2` B-Roll cutaway every `3.5s – 5.0s` + `glass_stat_callout` |
| **Payoff** | `80% – 100%` | Crisp result reveal + single call-to-action | `V3` Lower Third + audio resolve |

## 2. Automated Silence Jump-Cut Rules

- **Silence threshold:** `-30 dB` RMS (`--noise-db -30`).
- **Minimum silence length:** `0.45 s` (`--min-silence 0.45`) to remove breath pauses without clipping natural plosives.
- **Head/Tail breathing pad:** `0.12 s` before and after every kept speech span.
- **Minimum kept clip:** `0.35 s` (prevents micro-stutter fragments).
- **J/L-Cut Overlap:** Pre-lap `A1 Dialogue` by `0.20 s` across B-roll cutaways (`V2`) so transitions feel seamless instead of robotic.

## 3. Platform Safe-Zone Pixel Geometry

### Instagram Reels (`9:16`, `1080 × 1920`)

| UI Chrome Zone | Blocked Region | Pixel Margin | Reason |
| :--- | :--- | :--- | :--- |
| **Top Header** | `y: 0 .. 250` | `250 px` | Status bar, Reels badge, camera icon |
| **Bottom Caption / CTA** | `y: 1540 .. 1920` | `380 px` | Creator handle, caption lines, audio marquee |
| **Right Action Rail** | `x: 940 .. 1080` | `140 px` | Like, comment, share, save, overflow icons |
| **Left Breathing Margin** | `x: 0 .. 60` | `60 px` | Rounded phone bezel / swipe-back gesture |

**Approved `9:16` Safe Canvas:** `x ∈ [60, 940]` (`880 px` wide), `y ∈ [250, 1540]` (`1290 px` tall).

### YouTube (`16:9`, `1920 × 1080`)

- **Approved `16:9` Action/Title Safe Canvas:** `x ∈ [96, 1824]`, `y ∈ [54, 972]` (keeps bottom `108 px` clear of YouTube scrubber bar and chapter preview strip).

## 4. Verification Command

```bash
framecraft validate-safe-zones --spec outputs/demo/motion_spec_9x16.json
```
