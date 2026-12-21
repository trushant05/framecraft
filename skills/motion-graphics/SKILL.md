---
name: motion-graphics
version: "0.1.0"
description: Parameterized motion-graphics component library (Lower Third, Glass Stat Callout, Split-Screen, Code/Terminal Reveal, Progress Bar, Punch-In Zoom, SFX cues) shared across FFmpeg, Remotion, and After Effects.
tags:
  - motion-graphics
  - mogrt
  - overlays
  - design-system
presets:
  - lower_third
  - glass_stat_callout
  - split_screen
  - code_terminal_reveal
  - progress_bar
  - punch_in_zoom
  - sfx_cue
---

# Motion Graphics Component Library Skill

Defines declarative JSON components in `motion_spec.json` (`overlays[]`) so one design grammar renders consistently across FFmpeg, Remotion React/TS, and Adobe After Effects Essential Graphics / MOGRTs.

## Obsidian Violet Brand Tokens

- **Canvas:** `#050505`
- **Glass Panel:** `rgba(11, 11, 14, 0.84)`
- **Panel Border:** `#1E1E26`
- **Primary Accent:** `#A78BFA` (Electric Violet)
- **Secondary Accent:** `#38BDF8` (Telemetry Cyan)
- **Success Indicator:** `#76B900` (NVIDIA Green)
- **Text Primary / Muted:** `#F4F4F6` / `#A1A1AA`

## Standard Parameterized Components

| Type | Required Params | Default Duration | Safe-Zone Placement |
| :--- | :--- | :--- | :--- |
| `lower_third` | `title`, `subtitle`, `accent_hex` | `3.2 s` (starts `0.4 s`) | Bottom-left safe rect (`x=96` 16:9 / `x=72` 9:16) |
| `glass_stat_callout` | `label`, `value`, `unit` | `2.6 s` (starts at proof beat) | Top-left or upper-center safe rect (`y=290` 9:16) |
| `split_screen` | `left_label`, `right_label`, `divider_px` | Clip span | Full frame with safe label insets |
| `code_terminal_reveal` | `command`, `output_line`, `language` | `2.8 s` | Center-safe Obsidian terminal card |
| `progress_bar` | `height_px`, `color_hex`, `position` | `0.0 s -> end` | Top safe edge (`y=252` on 9:16, `y=0` on 16:9) |
| `punch_in_zoom` | `scale_factor` (`1.06–1.12`), `ease` | `1.5 s` | Centered optical reframing |
| `sfx_cue` | `cue_name` (`whoosh`, `pop`, `riser`), `gain_db` | Instant marker | Synced on `A2` / Premiere XML markers |

## Component Contract

Every visual overlay MUST declare an explicit `bbox` (`x`, `y`, `width`, `height`) in target canvas pixels so `framecraft validate-safe-zones` can deterministically prove zero overlap with Instagram Reels or YouTube UI chrome.
