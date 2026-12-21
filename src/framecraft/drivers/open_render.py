"""Open-source FFmpeg local renderer with NVIDIA h264_nvenc auto-detection and libx264 fallback."""

from __future__ import annotations

from pathlib import Path
import shutil
import subprocess
import time
from typing import Any

from framecraft.ingest import find_binary, probe_ffmpeg_filters, probe_media


def probe_ffmpeg_encoders(ffmpeg_bin: str | None = None) -> set[str]:
    """Return available video/audio encoder names supported by local ``ffmpeg``."""
    exe = ffmpeg_bin or find_binary("ffmpeg")
    if not exe:
        return set()
    proc = subprocess.run(
        [exe, "-hide_banner", "-encoders"],
        capture_output=True,
        text=True,
        check=False,
    )
    encoders: set[str] = set()
    for line in proc.stdout.splitlines():
        parts = line.split()
        if len(parts) >= 2 and len(parts[0]) == 6 and parts[0][0] in ("V", "A"):
            encoders.add(parts[1])
    return encoders


def detect_nvidia_gpu() -> dict[str, Any]:
    """Probe NVIDIA GPU presence (e.g., Dell Pro Max Mobile RTX PRO 5000 24GB)."""
    smi = shutil.which("nvidia-smi")
    if not smi:
        return {"available": False, "gpu_name": None, "vram_mb": 0}
    proc = subprocess.run(
        [smi, "--query-gpu=name,memory.total", "--format=csv,noheader,nounits"],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0 or not proc.stdout.strip():
        return {"available": False, "gpu_name": None, "vram_mb": 0}
    first = proc.stdout.strip().splitlines()[0]
    parts = [p.strip() for p in first.split(",")]
    name = parts[0] if parts else "NVIDIA GPU"
    vram_mb = int(float(parts[1])) if len(parts) > 1 and parts[1].replace(".", "", 1).isdigit() else 0
    return {"available": True, "gpu_name": name, "vram_mb": vram_mb}


def select_video_encoder(preferred: str = "auto") -> tuple[str, list[str]]:
    """Select ``h264_nvenc`` when an NVIDIA GPU + NVENC encoder exist, else ``libx264``."""
    encoders = probe_ffmpeg_encoders()
    gpu = detect_nvidia_gpu()

    if preferred == "h264_nvenc" or (preferred == "auto" and gpu["available"] and "h264_nvenc" in encoders):
        return (
            "h264_nvenc",
            ["-c:v", "h264_nvenc", "-preset", "p4", "-rc", "vbr", "-cq", "20", "-b:v", "10M"],
        )

    return (
        "libx264",
        ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20"],
    )


def _escape_drawtext(value: str) -> str:
    """Escape characters special to FFmpeg ``drawtext`` expressions."""
    return (
        value.replace("\\", r"\\")
        .replace(":", r"\:")
        .replace("'", r"\'")
        .replace("%", r"\%")
        .replace(",", r"\,")
    )


def _escape_filter_path(path_str: str) -> str:
    """Escape a filesystem path for FFmpeg ``ass=...`` filter arguments."""
    return path_str.replace("\\", "/").replace(":", r"\:").replace("'", r"\'")


def _build_overlay_filters(
    motion_spec: dict[str, Any],
    filters_available: set[str],
) -> list[str]:
    """Translate ``motion_spec.json`` overlays and subtitles into a portable FFmpeg filter chain."""
    chain: list[str] = []
    canvas = motion_spec["canvas"]
    width = int(canvas["width"])
    height = int(canvas["height"])
    total_dur = max(0.5, float(canvas["duration_s"]))

    # 1. Aspect-aware scale & center punch-crop (16:9 YouTube or 9:16 Instagram Reels)
    chain.append(
        f"scale={width}:{height}:force_original_aspect_ratio=increase,"
        f"crop={width}:{height},setsar=1"
    )

    # 2. Color grade preset
    grade_vf = str(motion_spec.get("color_grade", {}).get("ffmpeg_vf", ""))
    if grade_vf and "eq" in filters_available:
        if "colorbalance" not in filters_available and ",colorbalance=" in grade_vf:
            grade_vf = grade_vf.split(",colorbalance=", 1)[0]
        chain.append(grade_vf)

    has_drawbox = "drawbox" in filters_available
    has_drawtext = "drawtext" in filters_available

    # 3. Declarative motion graphics overlays
    for ov in motion_spec.get("overlays", []):
        bbox = ov.get("bbox")
        if not bbox:
            continue
        ov_type = str(ov.get("type", ""))
        start_s = float(ov.get("start", 0.0))
        end_s = float(ov.get("end", total_dur))
        x, y, w, h = int(bbox["x"]), int(bbox["y"]), int(bbox["width"]), int(bbox["height"])
        params = ov.get("params", {})

        if ov_type == "progress_bar" and has_drawbox:
            # Track background + 10-step animated violet fill (portable across all FFmpeg builds)
            chain.append(f"drawbox=x={x}:y={y}:w={w}:h={h}:color=#1E1E26@0.9:t=fill")
            steps = 10
            seg_w = max(4, w // steps)
            for step in range(steps):
                t_on = round((step / steps) * total_dur, 3)
                sx = x + step * seg_w
                sw = (w - step * seg_w) if step == steps - 1 else seg_w
                chain.append(
                    f"drawbox=x={sx}:y={y}:w={sw}:h={h}:color=#A78BFA@0.95:t=fill:enable='gte(t,{t_on})'"
                )

        elif ov_type == "lower_third" and has_drawbox:
            en = f"between(t,{start_s},{end_s})"
            chain.append(f"drawbox=x={x}:y={y}:w={w}:h={h}:color=#0B0B0E@0.88:t=fill:enable='{en}'")
            chain.append(f"drawbox=x={x}:y={y}:w=8:h={h}:color=#A78BFA@1.0:t=fill:enable='{en}'")
            if has_drawtext:
                title_txt = _escape_drawtext(str(params.get("title", "FrameCraft")))
                sub_txt = _escape_drawtext(str(params.get("subtitle", "")))
                chain.append(
                    f"drawtext=text='{title_txt}':x={x + 24}:y={y + 22}:fontsize=32:"
                    f"fontcolor=#FFFFFF:enable='{en}'"
                )
                if sub_txt:
                    chain.append(
                        f"drawtext=text='{sub_txt}':x={x + 24}:y={y + 66}:fontsize=20:"
                        f"fontcolor=#C4B5FD:enable='{en}'"
                    )

        elif ov_type == "glass_stat_callout" and has_drawbox:
            en = f"between(t,{start_s},{end_s})"
            chain.append(f"drawbox=x={x}:y={y}:w={w}:h={h}:color=#0B0B0E@0.86:t=fill:enable='{en}'")
            chain.append(f"drawbox=x={x}:y={y}:w={w}:h=5:color=#76B900@1.0:t=fill:enable='{en}'")
            if has_drawtext:
                lbl = _escape_drawtext(str(params.get("label", "VRAM")))
                val = _escape_drawtext(str(params.get("value", "24 GB")))
                chain.append(
                    f"drawtext=text='{lbl}':x={x + 20}:y={y + 18}:fontsize=18:"
                    f"fontcolor=#A1A1AA:enable='{en}'"
                )
                chain.append(
                    f"drawtext=text='{val}':x={x + 20}:y={y + 46}:fontsize=34:"
                    f"fontcolor=#76B900:enable='{en}'"
                )

    # 4. Burn kinetic captions via libass (.ass) when compiled in, else drawtext fallback
    ass_path = motion_spec.get("subtitles", {}).get("ass")
    if ass_path and Path(str(ass_path)).exists() and "ass" in filters_available:
        escaped_ass = _escape_filter_path(str(Path(str(ass_path)).resolve()))
        chain.append(f"ass='{escaped_ass}'")
    elif has_drawtext:
        for cap in motion_spec.get("captions", []):
            bbox = cap["bbox"]
            en = f"between(t,{cap['start']},{cap['end']})"
            txt = _escape_drawtext(str(cap["text"]))
            chain.append(
                f"drawtext=text='{txt}':x=(w-text_w)/2:y={bbox['y'] + 24}:"
                f"fontsize={cap['style']['font_size']}:fontcolor=#FFFFFF:borderw=3:bordercolor=#050505:"
                f"enable='{en}'"
            )

    return chain


def render_open_mp4(
    motion_spec: dict[str, Any],
    output_path: Path,
    encoder: str = "auto",
) -> dict[str, Any]:
    """Render a real playable MP4 from ``motion_spec.json`` using local FFmpeg.

    Performs multi-cut silence-trimmed concatenation, aspect reframing (16:9 or 9:16),
    motion-graphics overlays, kinetic captions, sidechain music ducking, and ``-14 LUFS``
    loudness normalization. Automatically uses ``h264_nvenc`` on NVIDIA RTX GPUs with
    automatic ``libx264`` fallback.
    """
    ffmpeg_bin = find_binary("ffmpeg")
    if not ffmpeg_bin:
        raise RuntimeError("ffmpeg not found on PATH; install ffmpeg or run via pixi.")

    source_media = Path(str(motion_spec["source_media"])).expanduser().resolve()
    if not source_media.exists():
        raise FileNotFoundError(f"Source media missing: {source_media}")

    out_file = Path(output_path).expanduser().resolve()
    out_file.parent.mkdir(parents=True, exist_ok=True)

    filters_available = probe_ffmpeg_filters(ffmpeg_bin)
    cuts = motion_spec.get("cuts") or [
        {"source_start": 0.0, "source_end": float(motion_spec["canvas"]["duration_s"])}
    ]
    total_dur = max(0.5, float(motion_spec["canvas"]["duration_s"]))

    music_path_raw = motion_spec.get("music_path")
    has_music = bool(music_path_raw and Path(str(music_path_raw)).exists())

    fc_parts: list[str] = []
    concat_inputs: list[str] = []
    for idx, cut in enumerate(cuts):
        s_start = float(cut["source_start"])
        s_end = float(cut["source_end"])
        fc_parts.append(f"[0:v]trim=start={s_start}:end={s_end},setpts=PTS-STARTPTS[v{idx}]")
        fc_parts.append(f"[0:a]atrim=start={s_start}:end={s_end},asetpts=PTS-STARTPTS[a{idx}]")
        concat_inputs.append(f"[v{idx}][a{idx}]")

    fc_parts.append(f"{''.join(concat_inputs)}concat=n={len(cuts)}:v=1:a=1[vcat][acat]")

    v_overlay_chain = _build_overlay_filters(motion_spec, filters_available)
    fc_parts.append(f"[vcat]{','.join(v_overlay_chain)}[vout]")

    # Audio chain: dialogue sidechain ducking + -14 LUFS loudness normalization
    use_loudnorm = "loudnorm" in filters_available
    use_sidechain = has_music and ("sidechaincompress" in filters_available) and bool(
        motion_spec.get("audio_mix", {}).get("sidechain_ducking", True)
    )
    if use_sidechain:
        fc_parts.append("[acat]asplit=2[dlg_main][dlg_sc]")
        fc_parts.append(f"[1:a]atrim=start=0:end={total_dur},asetpts=PTS-STARTPTS,volume=-18dB[mus]")
        fc_parts.append(
            "[mus][dlg_sc]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=250[mus_duck]"
        )
        fc_parts.append("[dlg_main][mus_duck]amix=inputs=2:duration=first:dropout_transition=0.2[amix]")
        audio_tail = "[amix]loudnorm=I=-14:TP=-1.5:LRA=11[aout]" if use_loudnorm else "[amix]anull[aout]"
        fc_parts.append(audio_tail)
    else:
        audio_tail = "[acat]loudnorm=I=-14:TP=-1.5:LRA=11[aout]" if use_loudnorm else "[acat]anull[aout]"
        fc_parts.append(audio_tail)

    filter_complex = ";".join(fc_parts)

    chosen_encoder, enc_args = select_video_encoder(preferred=encoder)

    def _run_ffmpeg(v_enc_args: list[str]) -> subprocess.CompletedProcess[str]:
        cmd = [ffmpeg_bin, "-y", "-hide_banner", "-loglevel", "error", "-i", str(source_media)]
        if use_sidechain and music_path_raw:
            cmd.extend(["-i", str(Path(str(music_path_raw)).resolve())])
        cmd.extend(
            [
                "-filter_complex",
                filter_complex,
                "-map",
                "[vout]",
                "-map",
                "[aout]",
                *v_enc_args,
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                "-ar",
                "48000",
                "-movflags",
                "+faststart",
                str(out_file),
            ]
        )
        return subprocess.run(cmd, capture_output=True, text=True, check=False)

    t0 = time.perf_counter()
    proc = _run_ffmpeg(enc_args)
    if proc.returncode != 0 and chosen_encoder == "h264_nvenc":
        # Graceful fallback if NVENC initialization fails on host driver
        chosen_encoder = "libx264"
        proc = _run_ffmpeg(["-c:v", "libx264", "-preset", "veryfast", "-crf", "20"])

    elapsed_ms = int((time.perf_counter() - t0) * 1000)
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg render failed ({proc.returncode}): {proc.stderr.strip()}")

    probe = probe_media(out_file)
    rt_factor = round((probe.duration_s / max(0.001, elapsed_ms / 1000.0)), 2)

    return {
        "output_path": str(out_file),
        "aspect": motion_spec["canvas"]["aspect"],
        "resolution": f"{probe.width}x{probe.height}",
        "duration_s": probe.duration_s,
        "video_codec": probe.video_codec,
        "audio_codec": probe.audio_codec,
        "encoder_used": chosen_encoder,
        "loudnorm_applied": use_loudnorm,
        "sidechain_ducking": use_sidechain,
        "captions_burned": "ass" in filters_available or "drawtext" in filters_available,
        "file_size_bytes": probe.file_size_bytes,
        "elapsed_ms": elapsed_ms,
        "realtime_factor": rt_factor,
        "cloud_credits_used": 0,
    }
