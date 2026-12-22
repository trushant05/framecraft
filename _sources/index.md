# FrameCraft

```{raw} html
<div class="portfolio-hero">
  <div class="hero-eyebrow">
    <span class="hero-dot"></span>
    Dell Pro Max Mobile · NVIDIA RTX PRO 5000 (24 GB) · PPLX 27B Local · Apache 2.0
  </div>
  <div class="hero-title">FrameCraft</div>
  <p class="hero-subtitle">
    Local-first agentic video editing &amp; motion-graphics ecosystem uniting a modular Design Skill Library,
    OpenTimelineIO IR, licensed Adobe Premiere Pro / After Effects connectors, Remotion React studio, and
    NVENC/FFmpeg local rendering: 0 cloud credits, 0 footage uploaded.
  </p>
  <div class="hero-actions">
    <a class="btn-modern-primary" href="source/getting_started/quickstart.html">60s Quickstart &rarr;</a>
    <a class="btn-modern-ghost" href="source/overview/architecture.html">Architecture</a>
    <a class="btn-modern-ghost" href="source/usage/index.html">CLI &amp; Studio UI</a>
    <a class="btn-modern-ghost" href="source/api/index.html">API Reference</a>
  </div>
</div>
```

## Key Capabilities

:::::{grid} 1 1 3 3
:gutter: 3

::::{grid-item-card} Modular Design Skill Library
:class-card: project-card

Six extensible `SKILL.md` specifications govern story-arc pacing, silence jump-cuts, kinetic caption presets (`hormozi-bold`, `apple-keynote`, `tech-minimal`), parameterized motion overlays, `-14 LUFS` mastering, and Instagram Reels `9:16` UI safe-zone enforcement.

:::{card-footer}
{bdg-primary}`6 Skills` {bdg-success}`Reels Safe`
:::
::::

::::{grid-item-card} Dual Adobe CC & Open Backends
:class-card: project-card

Compile one universal `timeline.otio.json` + `motion_spec.json` directly into **Adobe Premiere Pro** (`xmeml v4` XML + UXP plugin) and **After Effects** (`.jsx` + `aerender`), or render playable `16:9` & `9:16` MP4s locally via **NVIDIA NVENC / FFmpeg** and **Remotion**.

:::{card-footer}
{bdg-primary}`Premiere + AE` {bdg-secondary}`NVENC / libx264`
:::
::::

::::{grid-item-card} Interactive Obsidian Local Studio
:class-card: project-card

Self-contained zero-CDN Web Editor (`0.0.0.0:8090`) with 5-track timeline scrubbing (`V1`–`V3`, `A1`–`A2`), toggleable `9:16` Instagram safe-zone overlays, Design Skill Library browser, live `motion_spec.json` inspection, and one-click export/render.

:::{card-footer}
{bdg-primary}`0 Cloud Credits` {bdg-secondary}`PPLX 27B Ready`
:::
::::

:::::

## 60-Second Quickstart (`--mode sim`)

Select your operating system once, and every command block across the documentation updates automatically.

::::{tab-set}
:sync-group: platform

:::{tab-item} Linux
:sync: linux

```bash
git clone https://github.com/trushant05/framecraft.git
cd framecraft
pixi install
pixi run smoke-test
pixi run serve   # Open http://localhost:8090
```
:::

:::{tab-item} macOS
:sync: macos

```zsh
git clone https://github.com/trushant05/framecraft.git
cd framecraft
pixi install
pixi run smoke-test
pixi run serve   # Open http://localhost:8090
```
:::

:::{tab-item} Windows
:sync: windows

```powershell
git clone https://github.com/trushant05/framecraft.git
cd framecraft
pixi install
pixi run demo-render
pixi run serve   # Open http://localhost:8090
```
:::

::::

## End-to-End Architecture

```{mermaid}
flowchart TD
    PPLX["Perplexity Portable Computer<br/>PPLX 27B Local Harness"] --> SKILLS["Design Skill Library<br/>skills/*/SKILL.md (6 skills)"]
    SKILLS --> CLI["framecraft CLI<br/>Compact JSON (<450 tok)"]
    CLI --> INGEST["Local Media Intelligence<br/>ffprobe · silencedetect · Whisper"]
    INGEST --> IR["Universal Timeline IR<br/>timeline.otio.json + motion_spec.json"]
    IR --> GATE["Safe-Zone Validator<br/>16:9 YT & 9:16 IG Reels"]
    GATE -->|"--backend open"| OPEN["FFmpeg NVENC / libx264<br/>+ Remotion Studio"]
    GATE -->|"--backend adobe"| ADOBE["Premiere XML + UXP<br/>+ After Effects JSX / aerender"]
    OPEN --> UI["Obsidian Web Studio<br/>0.0.0.0:8090"]
    ADOBE --> UI
```

```{toctree}
:maxdepth: 2
:caption: Overview
:hidden:

source/overview/index
source/overview/architecture
source/overview/implementation
source/overview/changelog
```

```{toctree}
:maxdepth: 2
:caption: Getting Started
:hidden:

source/getting_started/index
```

```{toctree}
:maxdepth: 2
:caption: Usage & Examples
:hidden:

source/usage/index
```

```{toctree}
:maxdepth: 2
:caption: API & References
:hidden:

source/api/index
source/references/index
```
