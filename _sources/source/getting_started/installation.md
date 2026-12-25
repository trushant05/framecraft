# Installation

## Prerequisites

- **Recommended (Zero-Config):** [Pixi](https://pixi.sh/) `0.63+` automatically installs Python `3.10–3.12`, `ffmpeg`, `ffprobe`, and optional `remotion` (`nodejs`) / `docs` (`sphinx`) environments across Linux, macOS, and Windows.
- **Alternative:** Python `3.10+` + system `ffmpeg` / `ffprobe` (`>= 6.1`), or **Docker** (`docker compose`).
- **Optional Hardware Acceleration:** NVIDIA RTX GPU (e.g., **Dell Pro Max 16 / 18 Plus, RTX PRO 5000 24 GB**) with NVENC drivers for hardware `h264_nvenc` encoding and local `faster-whisper` GPU inference.
- **Optional Pro NLE Bridge:** Licensed **Adobe Premiere Pro** (`v25+` for UXP panel, any version for FCP7 XML import) and **Adobe After Effects** (`AfterFX` / `aerender` / ExtendScript).

## Perplexity Portable Computer Setup (Dell Pro Max Mobile · RTX PRO 5000)

Install **Perplexity Portable Computer** locally on your Dell Pro Max 16 / 18 Plus Mobile, enable **`PPLX 27B`** (**0 cloud credits**; RTX PRO workstations run `PPLX 27B` only), and point it at `skills/framecraft/SKILL.md`:

::::{tab-set}
:sync-group: platform

:::{tab-item} Linux
:sync: linux

```bash
sudo curl -fsSL https://packages.perplexity.ai/perplexity.gpg -o /usr/share/keyrings/perplexity.gpg
echo "deb [signed-by=/usr/share/keyrings/perplexity.gpg] https://packages.perplexity.ai/deb stable main" \
  | sudo tee /etc/apt/sources.list.d/perplexity.list
sudo apt-get update
sudo apt-get install -y perplexity
```
:::

:::{tab-item} macOS
:sync: macos

```zsh
# For zero-cloud local editing & Adobe CC / Remotion development on macOS, use Pixi below.
# Target hackathon local inference runs on Dell Pro Max Mobile (Windows or Linux) with PPLX 27B.
pixi install
```
:::

:::{tab-item} Windows
:sync: windows

```powershell
# Recommended when combining Perplexity Portable Computer with licensed Adobe Creative Cloud:
# Install the Perplexity app for Windows:
#   https://perplexity.ai/hub/products/computer-for-windows
# Then open Settings -> Local Models and enable PPLX 27B (0 cloud credits).
```
:::

::::

:::{admonition} Synced Platform Selector
:class: tip

Picking **Linux**, **macOS**, or **Windows** on any tab below persists in your browser and updates every command block across the entire documentation site.
:::

## Option A: Pixi Workspace (Recommended)

::::{tab-set}
:sync-group: platform

:::{tab-item} Linux
:sync: linux

```bash
git clone https://github.com/trushant05/framecraft.git
cd framecraft
pixi install
pixi run smoke-test
```
:::

:::{tab-item} macOS
:sync: macos

```zsh
git clone https://github.com/trushant05/framecraft.git
cd framecraft
pixi install
pixi run smoke-test
```
:::

:::{tab-item} Windows
:sync: windows

```powershell
git clone https://github.com/trushant05/framecraft.git
cd framecraft
pixi install
pixi run demo-render
pixi run test
```
:::

::::

## Option B: Standard Python Virtual Environment

::::{tab-set}
:sync-group: platform

:::{tab-item} Linux
:sync: linux

```bash
sudo apt-get update && sudo apt-get install -y ffmpeg
FRAMECRAFT_USE_VENV=1 bash scripts/install.sh
source .venv/bin/activate
bash scripts/smoke_test.sh
```
:::

:::{tab-item} macOS
:sync: macos

```zsh
brew install ffmpeg
FRAMECRAFT_USE_VENV=1 bash scripts/install.sh
source .venv/bin/activate
bash scripts/smoke_test.sh
```
:::

:::{tab-item} Windows
:sync: windows

```powershell
winget install Gyan.FFmpeg
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e .
framecraft status --mode sim
framecraft run --mode sim
```
:::

::::

## Option C: Docker Compose (Studio App + Live Docs)

::::{tab-set}
:sync-group: platform

:::{tab-item} Linux
:sync: linux

```bash
cd docker
docker compose up --build
# Studio Web UI: http://localhost:8090
# Live Docs:     http://localhost:8000
```
:::

:::{tab-item} macOS
:sync: macos

```zsh
cd docker
docker compose up --build
# Studio Web UI: http://localhost:8090
# Live Docs:     http://localhost:8000
```
:::

:::{tab-item} Windows
:sync: windows

```powershell
cd docker
docker compose up --build
# Studio Web UI: http://localhost:8090
# Live Docs:     http://localhost:8000
```
:::

::::

## Optional Environments (`remotion` & `docs`)

::::{tab-set}
:sync-group: platform

:::{tab-item} Linux
:sync: linux

```bash
# Build strict zero-warning Sphinx docs via Pixi
pixi run -e docs docs-build

# Launch Remotion React/TS motion-graphics studio
pixi run -e remotion remotion-install
pixi run -e remotion remotion-studio
```
:::

:::{tab-item} macOS
:sync: macos

```zsh
# Build strict zero-warning Sphinx docs via Pixi
pixi run -e docs docs-build

# Launch Remotion React/TS motion-graphics studio
pixi run -e remotion remotion-install
pixi run -e remotion remotion-studio
```
:::

:::{tab-item} Windows
:sync: windows

```powershell
# Build strict zero-warning Sphinx docs via Pixi
pixi run -e docs docs-build

# Launch Remotion React/TS motion-graphics studio
pixi run -e remotion remotion-install
pixi run -e remotion remotion-studio
```
:::

::::
