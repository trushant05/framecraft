---
name: adobe-bridge
version: "0.1.0"
description: Licensed Adobe Creative Cloud connector driving Premiere Pro (FCP7 XML xmeml v4 + UXP Panel plugin) and After Effects (ExtendScript .jsx + Essential Graphics/MOGRT + headless aerender).
tags:
  - adobe
  - premiere-pro
  - after-effects
  - uxp
  - extendscript
presets:
  - premiere-fcp7-xml
  - ae-essential-graphics-jsx
  - headless-aerender
---

# Adobe Creative Cloud Bridge Skill

Connects FrameCraft's local OpenTimelineIO IR and `motion_spec.json` directly into a creator's licensed desktop **Adobe Premiere Pro** and **Adobe After Effects** installations without uploading media to cloud services.

## 1. Export Pipeline (`--backend adobe`)

1. **Premiere Pro Sequence (`premiere_sequence.xml`)**:
   - Standard Final Cut Pro 7 XML (`xmeml version="4"`) emitted by `framecraft.exporters.premiere_xml`.
   - Includes `V1 A-Roll` trimmed clips, `A1 Dialogue`, `A2 Music`, exact frame rate (`30 fps`), canvas dimensions (`1920x1080` or `1080x1920`), and color-coded editorial + motion-graphics markers.
   - Import manually via **File → Import** in Premiere Pro OR automatically via the bundled UXP plugin (`adobe/premiere-uxp/`).
2. **After Effects Motion Graphics (`apply_motion_spec.jsx`)**:
   - Generated ExtendScript targeting After Effects comps, text layers (`FRAMECRAFT_TITLE`, `FRAMECRAFT_SUBTITLE`, `FRAMECRAFT_STAT`, `FRAMECRAFT_CAPTION`), Essential Graphics / MOGRT parameters, and progress bar expressions.
   - Run via **File → Scripts → Run Script File...** or via headless `aerender`.
3. **Premiere Pro UXP Plugin (`adobe/premiere-uxp/`)**:
   - Load in Adobe UXP Developer Tool (UDT) by pointing to `adobe/premiere-uxp/manifest.json`.
   - Connects to FrameCraft's local Studio HTTP server (`http://127.0.0.1:8090/api/adobe/queue`) to pull queued XML sequences and motion markers in one click.

## 2. Safety Gate (`--confirm`)

- Generating `.xml`, `.jsx`, and queue manifests is read-safe and works in `--mode sim` even on machines without Adobe Creative Cloud installed.
- Launching desktop Premiere Pro / After Effects or executing headless `aerender` (`--dispatch` or `--mode hardware`) is guarded by `--confirm`:

```bash
# Stage Adobe export files safely (works anywhere)
framecraft export-adobe \
  --timeline outputs/demo/timeline_16x9.otio.json \
  --spec outputs/demo/motion_spec_16x9.json \
  --output-dir outputs/demo/adobe

# Live dispatch to local Adobe CC / aerender (requires explicit --confirm)
framecraft export-adobe \
  --timeline outputs/demo/timeline_16x9.otio.json \
  --spec outputs/demo/motion_spec_16x9.json \
  --output-dir outputs/demo/adobe \
  --dispatch --confirm
```
