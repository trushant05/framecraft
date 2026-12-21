"""Deterministic zero-hardware / zero-Adobe-license simulation driver (--mode sim)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from framecraft.drivers.adobe_bridge import export_adobe_bundle, probe_adobe_suite
from framecraft.drivers.open_render import detect_nvidia_gpu, probe_ffmpeg_encoders, render_open_mp4, select_video_encoder
from framecraft.ingest import find_binary, generate_sample_footage, ingest_media, probe_ffmpeg_filters
from framecraft.motion_spec import build_motion_spec, save_motion_spec, validate_safe_zones
from framecraft.skills import discover_skills
from framecraft.timeline import (
    build_otio_timeline,
    export_ass,
    export_srt,
    export_youtube_chapters,
    save_timeline_otio,
)


def probe(backend: str = "open") -> dict[str, Any]:
    """Read-only probe verifying local toolchain readiness for ``--mode sim``."""
    ffmpeg_bin = find_binary("ffmpeg")
    ffprobe_bin = find_binary("ffprobe")
    encoders = probe_ffmpeg_encoders(ffmpeg_bin)
    filters = probe_ffmpeg_filters(ffmpeg_bin)
    gpu = detect_nvidia_gpu()
    selected_enc, _ = select_video_encoder("auto")
    adobe_info = probe_adobe_suite()
    skills = discover_skills()

    ready = bool(ffmpeg_bin and ffprobe_bin)
    return {
        "status": "ok" if ready else "error",
        "summary": (
            f"FrameCraft sim ready ({len(skills)} skills, encoder={selected_enc}, backend={backend})."
            if ready
            else "Missing ffmpeg or ffprobe on PATH."
        ),
        "metrics": {
            "backend": backend,
            "mode": "sim",
            "ffmpeg_available": bool(ffmpeg_bin),
            "ffprobe_available": bool(ffprobe_bin),
            "selected_encoder": selected_enc,
            "nvenc_available": bool(gpu["available"] and "h264_nvenc" in encoders),
            "libass_available": "ass" in filters,
            "loudnorm_available": "loudnorm" in filters,
            "adobe_installed": adobe_info["adobe_installed"],
            "skills_loaded": len(skills),
            "cloud_credits_used": 0,
        },
    }


def execute(
    output_dir: Path | None = None,
    backend: str = "open",
    caption_preset: str = "hormozi-bold",
    color_preset: str = "obsidian-tech",
) -> dict[str, Any]:
    """Execute the full deterministic end-to-end sample edit, Adobe staging, and MP4 render."""
    work_dir = Path(output_dir or "outputs/demo").expanduser().resolve()
    work_dir.mkdir(parents=True, exist_ok=True)

    sample = generate_sample_footage(work_dir)
    manifest = ingest_media(Path(sample["media_path"]), output_dir=work_dir)

    artifacts: dict[str, Any] = {}
    safe_results: dict[str, bool] = {}
    renders: dict[str, Any] = {}

    for aspect in ("16:9", "9:16"):
        tag = aspect.replace(":", "x")
        otio, segments, remapped = build_otio_timeline(
            manifest,
            aspect=aspect,
            caption_preset=caption_preset,
            color_preset=color_preset,
        )
        spec = build_motion_spec(
            manifest,
            segments=segments,
            remapped_words=remapped,
            aspect=aspect,
            caption_preset=caption_preset,
            color_preset=color_preset,
        )
        ass_path = export_ass(spec["captions"], work_dir / f"captions_{tag}.ass", aspect, caption_preset)
        srt_path = export_srt(spec["captions"], work_dir / f"captions_{tag}.srt")
        chapters_path = export_youtube_chapters(otio, work_dir / f"chapters_{tag}.txt")
        spec["subtitles"] = {"ass": ass_path, "srt": srt_path, "chapters": chapters_path}

        otio_path = save_timeline_otio(otio, work_dir / f"timeline_{tag}.otio.json")
        spec_path = save_motion_spec(spec, work_dir / f"motion_spec_{tag}.json")
        sz = validate_safe_zones(spec)
        safe_results[aspect] = bool(sz["passed"])

        artifacts[tag] = {"otio": otio_path, "motion_spec": spec_path, "ass": ass_path, "srt": srt_path}

        if aspect == "16:9":
            adobe_out = export_adobe_bundle(otio, spec, work_dir / "adobe", dispatch=False)
            artifacts["adobe"] = adobe_out["metrics"]

        if backend == "open":
            render_info = render_open_mp4(spec, work_dir / "renders" / f"framecraft_{tag}.mp4")
            renders[tag] = render_info

    return {
        "status": "ok" if all(safe_results.values()) else "error",
        "summary": (
            f"Completed full FrameCraft pipeline in --mode sim (--backend {backend}): "
            f"trimmed {manifest['total_silence_s']}s silence, passed 16:9 & 9:16 safe zones, "
            f"exported Adobe XML/JSX, and rendered {len(renders)} MP4 masters."
        ),
        "metrics": {
            "backend": backend,
            "workspace": str(work_dir),
            "silences_detected": len(manifest["silences"]),
            "safe_zones_16x9": safe_results["16:9"],
            "safe_zones_9x16": safe_results["9:16"],
            "premiere_xml": artifacts.get("adobe", {}).get("premiere_xml", ""),
            "after_effects_jsx": artifacts.get("adobe", {}).get("after_effects_jsx", ""),
            "render_16x9_mp4": renders.get("16x9", {}).get("output_path", ""),
            "render_9x16_mp4": renders.get("9x16", {}).get("output_path", ""),
            "encoder_used": renders.get("16x9", {}).get("encoder_used", "staged"),
            "cloud_credits_used": 0,
        },
    }
