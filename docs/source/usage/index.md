# Usage & Examples

Complete CLI reference, modular Skill Library presets, and worked outputs for **FrameCraft**.

## Compact JSON CLI Reference (`<450` Tokens per Call)

| Command | Key Flags | Behavior |
| :--- | :--- | :--- |
| `framecraft status` | `--mode sim\|hardware`, `--backend open\|adobe` | Read-only probe of FFmpeg, NVENC GPU, skills, and Adobe CC binaries. |
| `framecraft list-skills` | `--skill <slug>` | Lists all 6 modular `skills/*/SKILL.md` entries or inspects one skill. |
| `framecraft generate-sample` | `--output-dir`, `--duration`, `--fps` | Synthesizes 1920×1080 sample A-roll MP4 + ambient music bed + word transcript. |
| `framecraft ingest` | `--input`, `--noise-db`, `--min-silence`, `--transcript` | Extracts `ffprobe` metadata, silence spans, energy beats, and local transcript. |
| `framecraft plan-edit` | `--input`, `--aspect 16:9\|9:16\|both`, `--caption-preset`, `--color-preset` | Emits `timeline_*.otio.json`, `motion_spec_*.json`, `.ass`, `.srt`, and chapters. |
| `framecraft validate-safe-zones` | `--spec`, `--auto-fix` | Validates pixel bounding boxes against YouTube `16:9` and Instagram Reels `9:16` UI zones. |
| `framecraft export-adobe` | `--timeline`, `--spec`, `--output-dir`, `--dispatch`, `--confirm` | Generates Premiere Pro `xmeml v4` XML, AE `.jsx`, and UXP bridge queue (`--confirm` for live dispatch). |
| `framecraft render` | `--spec`, `--backend open\|adobe`, `--encoder auto\|h264_nvenc\|libx264` | Renders playable MP4 locally with captions, overlays, sidechain ducking, and `-14 LUFS`. |
| `framecraft run` | `--mode sim\|hardware`, `--backend open\|adobe`, `--confirm` | Executes full end-to-end sample ingest → plan → validate → export → render workflow. |
| `framecraft serve` | `--host 0.0.0.0`, `--port 8090`, `--workspace` | Launches the zero-CDN Obsidian Local Studio Web Editor + Premiere UXP HTTP bridge. |

## Modular Design Skill Library (`skills/`)

| Skill Slug | Presets | Scope |
| :--- | :--- | :--- |
| `framecraft` | `default-youtube-16x9`, `default-reels-9x16`, `adobe-cc-handoff` | Master `PPLX 27B` orchestrator workflow & safety rules. |
| `editorial-director` | `youtube-16x9-hook`, `reels-9x16-retention`, `fast-tech-explainer` | Hook → Problem → Proof → Payoff arc, silence cuts, UI safe zones. |
| `kinetic-typography` | `hormozi-bold`, `apple-keynote`, `tech-minimal` | Word-synced ASS, Remotion, and After Effects caption styles. |
| `motion-graphics` | `lower_third`, `glass_stat_callout`, `split_screen`, `code_terminal_reveal`, `progress_bar`, `punch_in_zoom`, `sfx_cue` | Parameterized Obsidian Violet motion-graphics components. |
| `color-and-sound` | `obsidian-tech`, `clean-studio`, `high-contrast-reel` | `-14 LUFS` EBU R128 loudness, sidechain music ducking, FFmpeg grades. |
| `adobe-bridge` | `premiere-fcp7-xml`, `ae-essential-graphics-jsx`, `headless-aerender` | Premiere Pro XML/UXP + After Effects ExtendScript/`aerender` pipeline. |

```{toctree}
:maxdepth: 2

examples
components
```
