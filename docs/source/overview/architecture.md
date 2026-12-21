# Architecture

## System Dataflow

```{mermaid}
flowchart TD
    USER["Creator / PPLX 27B Harness"] --> SKILL["Modular Skill Library<br/>skills/*/SKILL.md (6 skills)"]
    SKILL --> CLI["Compact JSON CLI<br/>src/framecraft/cli.py"]
    CLI --> CORE["Core Orchestrator + Safety Gate<br/>src/framecraft/core.py"]

    CORE --> INGEST["Local Media Intelligence<br/>src/framecraft/ingest.py"]
    INGEST --> OTIO["OpenTimelineIO IR + ASS/SRT<br/>src/framecraft/timeline.py"]
    OTIO --> MSPEC["Motion Spec + Safe-Zone Validator<br/>src/framecraft/motion_spec.py"]

    MSPEC -->|"--backend open (--mode sim)"| OPEN["FFmpeg NVENC / libx264 Renderer<br/>src/framecraft/drivers/open_render.py"]
    MSPEC -->|"--backend open (React/TS)"| REMOTION["Remotion Starter Studio<br/>remotion/src/FrameCraftComp.tsx"]
    MSPEC -->|"--backend adobe (staged)"| EXPORTERS["Premiere XML + AE JSX Exporters<br/>src/framecraft/exporters/"]
    EXPORTERS -->|"--dispatch --confirm"| BRIDGE["Adobe UXP Plugin + aerender<br/>src/framecraft/drivers/adobe_bridge.py"]

    OPEN --> WEB["Obsidian Local Web Studio :8090<br/>src/framecraft/webapp.py"]
    BRIDGE --> WEB
```

## Five-Layer Pipeline Design

1. **Modular Design Skill Library (`skills/`):** Declarative Markdown playbooks parsed by `framecraft.skills` without third-party YAML dependencies. Both `PPLX 27B` and the Web Studio Skill Browser query the same single source of truth.
2. **Local Media Intelligence (`framecraft.ingest`):** Runs local `ffprobe`, `ffmpeg silencedetect`, energy beat extraction, and word-level timestamps (`faster-whisper` when installed, sidecar JSON, or speech-cadence fallback). Ships with `generate-sample` so `--mode sim` produces authentic multi-segment audio/video fixtures.
3. **Universal Timeline IR (`framecraft.timeline` & `framecraft.motion_spec`):** Emits OpenTimelineIO-compatible 5-track timelines (`V1 A-Roll`, `V2 B-Roll`, `V3 Motion Graphics`, `A1 Dialogue`, `A2 Music`) paired with `motion_spec.json`, `.ass` active-word kinetic subtitles, `.srt`, and YouTube chapter markers. Every visual bounding box is verified by `validate_safe_zones()`.
4. **Dual Execution Backends (`framecraft.exporters` & `framecraft.drivers`):**
   - **Adobe Creative Cloud Connector (`--backend adobe`):** Generates valid Final Cut Pro 7 XML (`xmeml version="4"`) for Premiere Pro, ExtendScript (`.jsx`) for After Effects Essential Graphics / MOGRTs, and a local queue consumed by `adobe/premiere-uxp/`.
   - **Open Local Renderer (`--backend open`):** Probes `nvidia-smi` + `ffmpeg -encoders` to auto-select `h264_nvenc` on RTX PRO 5000 with seamless `libx264` fallback, and probes `ffmpeg -filters` to adapt cleanly to `ass`, `drawtext`, `drawbox`, `sidechaincompress`, and `loudnorm`. Also syncs directly to the `remotion/` React/TypeScript compositions.
5. **Interactive Obsidian Local Studio (`framecraft.webapp`):** Zero-CDN Python `ThreadingHTTPServer` (`0.0.0.0:8090`) providing visual timeline scrubbing, `16:9` / `9:16` live preview, Instagram safe-zone overlays, Skill Library browser, and REST endpoints shared with the Premiere Pro UXP plugin (`/api/adobe/queue`).

## Module Responsibilities

| Component | Path | Responsibility |
| :--- | :--- | :--- |
| **Skill Registry** | `src/framecraft/skills.py` | Discovers `skills/*/SKILL.md` frontmatter and centralizes safe-zone, caption, and color presets. |
| **Local Ingest** | `src/framecraft/ingest.py` | `ffprobe`, `silencedetect`, beat extraction, local Whisper/sidecar transcripts, and sample synthesis. |
| **Timeline IR** | `src/framecraft/timeline.py` | Silence jump-cut remapping, OpenTimelineIO `Timeline.1` JSON, `.ass`, `.srt`, and chapters. |
| **Motion Spec & Validator** | `src/framecraft/motion_spec.py` | Declarative overlay/caption spec builder and pixel-accurate `16:9`/`9:16` safe-zone gate. |
| **Premiere XML Exporter** | `src/framecraft/exporters/premiere_xml.py` | Emits validated `xmeml v4` XML sequences with cuts, audio tracks, and markers. |
| **After Effects Exporter** | `src/framecraft/exporters/ae_jsx.py` | Generates `.jsx` ExtendScript for Essential Graphics/captions + `aerender` commands. |
| **Adobe Bridge Driver** | `src/framecraft/drivers/adobe_bridge.py` | Probes local Adobe CC binaries, manages UXP queue, and gates live dispatch with `--confirm`. |
| **Open FFmpeg Renderer** | `src/framecraft/drivers/open_render.py` | Auto-selects `h264_nvenc` / `libx264`, composites overlays/captions, sidechain ducks, `-14 LUFS`. |
| **Sim / Hardware Drivers** | `src/framecraft/drivers/{sim,hardware}.py` | Zero-hardware `--mode sim` runner and `--confirm`-gated `--mode hardware` runner. |
| **Core & Compact CLI** | `src/framecraft/{core,cli}.py` | Orchestration, safety gating, and `<450`-token deterministic JSON CLI subcommands. |
| **Obsidian Web Studio** | `src/framecraft/webapp.py` | Zero-CDN interactive local web editor (`:8090`) + UXP bridge HTTP API. |
| **Premiere UXP Plugin** | `adobe/premiere-uxp/` | Premiere Pro v25+ UXP panel (`manifest.json`, `index.html`, `bridge.js`). |
| **AE Starter Script** | `adobe/after-effects/apply_motion_spec.jsx` | Standalone ExtendScript applying any `motion_spec.json` directly inside After Effects. |
| **Remotion Studio** | `remotion/src/{Root,FrameCraftComp}.tsx` | React/TypeScript `16:9` and `9:16` compositions driven by `motion_spec.json`. |
