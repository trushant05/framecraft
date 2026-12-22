# Troubleshooting & FAQ

## Hardware Run or Adobe Dispatch Returns `"status": "blocked"`

Mutating `--mode hardware` commands and `export-adobe --dispatch` intentionally require `--confirm`. Review the staged XML/JSX or dry-run plan first, then pass `--confirm`.

## `ffmpeg` or `ffprobe` Not Found

Install FFmpeg via Pixi (`pixi install`), Homebrew (`brew install ffmpeg`), APT (`sudo apt-get install ffmpeg`), or WinGet (`winget install Gyan.FFmpeg`). Run `framecraft status --mode sim` to confirm both binaries and filter capabilities (`ass`, `loudnorm`, `sidechaincompress`) are detected.

## NVENC Falls Back to `libx264`

FrameCraft automatically checks `nvidia-smi` and `ffmpeg -encoders` before choosing `h264_nvenc`. On macOS, CPU-only CI runners, or Linux containers without the NVIDIA Container Toolkit (`--gpus all`), it falls back automatically to `libx264` with zero failure.

## Instagram Reels Safe-Zone Validation Fails

Run `framecraft validate-safe-zones --spec <path> --auto-fix` to automatically clamp every violating caption and motion-graphics overlay inside Instagram's approved `9:16` safe canvas (`x ∈ [60, 940]`, `y ∈ [250, 1540]`), clearing the bottom `380 px` caption chrome and right `140 px` action rail.

## Documentation Still Displays Light Mode

`sphinx-book-theme` caches prior theme toggles in browser `localStorage`. Reset once in DevTools Console to restore pure-black Obsidian dark mode:

```js
localStorage.removeItem("theme");
location.reload();
```

## Rebuilding Docs From Scratch

::::{tab-set}
:sync-group: platform

:::{tab-item} Linux
:sync: linux

```bash
pixi run -e docs docs-build
```
:::

:::{tab-item} macOS
:sync: macos

```zsh
pixi run -e docs docs-build
```
:::

:::{tab-item} Windows
:sync: windows

```powershell
pixi run -e docs docs-build
```
:::

::::
