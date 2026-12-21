---
name: color-and-sound
version: "0.1.0"
description: Broadcast loudness normalization (-14 LUFS EBU R128), dialogue-driven sidechain music ducking, and Obsidian technical LUT / FFmpeg color-grading presets.
tags:
  - audio
  - lufs
  - color-grading
  - mastering
presets:
  - obsidian-tech
  - clean-studio
  - high-contrast-reel
---

# Color & Sound Mastering Skill

Ensures every exported YouTube and Instagram Reels master meets platform loudness specifications and cohesive dark-studio visual grading without cloud plugins.

## 1. Loudness & Mix Standard (`-14 LUFS`)

- **Integrated Loudness Target:** `-14.0 LUFS` (`loudnorm=I=-14:TP=-1.5:LRA=11`) — prevents YouTube and Instagram platform limiters from crushing dynamics.
- **True Peak Ceiling:** `-1.5 dBTP`.
- **Dialogue Cleanup:** Gentle high-pass at `80 Hz` (`highpass=f=80`) to cut desk rumble.
- **Sidechain Music Ducking:** When `A2 Music` is present, attenuate background bed to `-18 dB` nominal and apply FFmpeg `sidechaincompress=threshold=0.03:ratio=6:attack=15:release=250` keyed by `A1 Dialogue`, automatically ducking music whenever speech resumes.

## 2. Color Grading Presets

| Preset | Visual Character | FFmpeg Grade Chain |
| :--- | :--- | :--- |
| `obsidian-tech` | Deep neutral blacks, crisp midtone contrast, subtle cool-violet shadow rolloff | `eq=contrast=1.08:brightness=-0.02:saturation=1.10,colorbalance=bs=0.04:bm=0.02` |
| `clean-studio` | Balanced skin tones, broadcast neutral daylight | `eq=contrast=1.04:brightness=0.01:saturation=1.05` |
| `high-contrast-reel` | Punchy mobile-OLED saturation and contrast for 9:16 feeds | `eq=contrast=1.14:brightness=-0.01:saturation=1.18` |

## 3. Hardware Encoding Targets (Dell RTX PRO 5000)

- **Primary GPU Codec:** `h264_nvenc -preset p4 -rc vbr -cq 19 -b:v 12M -maxrate 18M -pix_fmt yuv420p` (`24 GB VRAM` dedicated NVENC silicon).
- **Universal CPU Fallback:** `libx264 -preset veryfast -crf 20 -pix_fmt yuv420p` (automatically selected on macOS/CPU/CI).
- **Audio Master:** `aac -b:a 192k -ar 48000 -ac 2`.
