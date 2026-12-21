# Quickstart

## 1. Zero-Hardware / Zero-License End-to-End Pipeline (`--mode sim`)

Run the complete local editing pipeline (sample A-roll generation, silence jump-cutting, OpenTimelineIO IR generation, `9:16` Instagram Reels safe-zone validation, Adobe Premiere XML + AE JSX staging, and real playable `16:9` + `9:16` MP4 rendering):

::::{tab-set}
:sync-group: platform

:::{tab-item} Linux
:sync: linux

```bash
pixi run smoke-test

# Or step through individual compact JSON commands
pixi run framecraft status --mode sim
pixi run framecraft list-skills
pixi run framecraft run --mode sim --backend open --output-dir outputs/demo
```
:::

:::{tab-item} macOS
:sync: macos

```zsh
pixi run smoke-test

# Or step through individual compact JSON commands
pixi run framecraft status --mode sim
pixi run framecraft list-skills
pixi run framecraft run --mode sim --backend open --output-dir outputs/demo
```
:::

:::{tab-item} Windows
:sync: windows

```powershell
pixi run framecraft status --mode sim
pixi run framecraft list-skills
pixi run framecraft run --mode sim --backend open --output-dir outputs\demo
```
:::

::::

## 2. Launch the Interactive Obsidian Local Studio (`:8090`)

Inspect the 5-track timeline (`V1 A-Roll`, `V2 B-Roll`, `V3 Motion Graphics`, `A1 Dialogue`, `A2 Music`), toggle the `9:16` Instagram Reels UI safe-zone overlay, browse the 6 modular skills, and trigger one-click Adobe export or local MP4 renders:

::::{tab-set}
:sync-group: platform

:::{tab-item} Linux
:sync: linux

```bash
pixi run serve
# Open http://localhost:8090
```
:::

:::{tab-item} macOS
:sync: macos

```zsh
pixi run serve
# Open http://localhost:8090
```
:::

:::{tab-item} Windows
:sync: windows

```powershell
pixi run serve
# Open http://localhost:8090
```
:::

::::

## 3. Connect Licensed Adobe Premiere Pro & After Effects (`--backend adobe`)

FrameCraft works seamlessly with your licensed local Creative Cloud installation without uploading any footage:

1. **Generate Premiere Pro XML & AE ExtendScript:**

::::{tab-set}
:sync-group: platform

:::{tab-item} Linux
:sync: linux

```bash
pixi run framecraft export-adobe \
  --timeline outputs/demo/timeline_16x9.otio.json \
  --spec outputs/demo/motion_spec_16x9.json \
  --output-dir outputs/demo/adobe
```
:::

:::{tab-item} macOS
:sync: macos

```zsh
pixi run framecraft export-adobe \
  --timeline outputs/demo/timeline_16x9.otio.json \
  --spec outputs/demo/motion_spec_16x9.json \
  --output-dir outputs/demo/adobe

# Optional: dispatch live aerender / desktop queue (requires explicit --confirm)
pixi run framecraft export-adobe \
  --timeline outputs/demo/timeline_16x9.otio.json \
  --spec outputs/demo/motion_spec_16x9.json \
  --output-dir outputs/demo/adobe --dispatch --confirm
```
:::

:::{tab-item} Windows
:sync: windows

```powershell
pixi run framecraft export-adobe `
  --timeline outputs\demo\timeline_16x9.otio.json `
  --spec outputs\demo\motion_spec_16x9.json `
  --output-dir outputs\demo\adobe

# Optional: dispatch live aerender / desktop queue (requires explicit --confirm)
pixi run framecraft export-adobe `
  --timeline outputs\demo\timeline_16x9.otio.json `
  --spec outputs\demo\motion_spec_16x9.json `
  --output-dir outputs\demo\adobe --dispatch --confirm
```
:::

::::

2. **Load Premiere Pro UXP Plugin:** Open **Adobe UXP Developer Tool (UDT)** → **Add Plugin** → select `adobe/premiere-uxp/manifest.json` → **Load**. Start `pixi run serve` so the panel syncs queued XML timelines from `http://127.0.0.1:8090/api/adobe/queue`.
3. **Run After Effects Motion Graphics Script:** In After Effects choose **File → Scripts → Run Script File...** and select either the generated `outputs/demo/adobe/after_effects_16x9.jsx` or the standalone `adobe/after-effects/apply_motion_spec.jsx`.

## 4. Drive FrameCraft From Perplexity Portable Computer (`PPLX 27B`)

Point your local Perplexity Portable Computer agent workspace to `skills/framecraft/SKILL.md`. All CLI subcommands emit bounded `<450`-token JSON responses designed for reliable local 27B tool calling.
