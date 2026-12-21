"""Core orchestration workflows and safety gates for FrameCraft."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import json
from pathlib import Path
from typing import Any, Literal

from framecraft.drivers import adobe_bridge, hardware, open_render, sim
from framecraft.ingest import generate_sample_footage, ingest_media
from framecraft.motion_spec import build_motion_spec, save_motion_spec, validate_safe_zones
from framecraft.skills import discover_skills, get_skill
from framecraft.timeline import (
    build_otio_timeline,
    export_ass,
    export_srt,
    export_youtube_chapters,
    save_timeline_otio,
)

Mode = Literal["sim", "hardware"]
Backend = Literal["open", "adobe"]


@dataclass(frozen=True)
class RunResult:
    """Compact structured outcome serialized to JSON for humans and local AI harnesses."""

    project: str
    command: str
    mode: Mode
    status: str
    summary: str
    metrics: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        """Serialize the result into a JSON-compatible dictionary."""
        return asdict(self)


def get_status(mode: Mode = "sim", backend: Backend = "open") -> RunResult:
    """Check read-only readiness of local FFmpeg/NVENC, Skill Library, and Adobe CC bridge."""
    driver = sim if mode == "sim" else hardware
    probe = driver.probe(backend=backend)
    return RunResult(
        project="framecraft",
        command="status",
        mode=mode,
        status=probe["status"],
        summary=probe["summary"],
        metrics=probe["metrics"],
    )


def list_skills_result(skill_slug: str | None = None) -> RunResult:
    """Return compact index of modular design skills or full details for one skill slug."""
    if skill_slug:
        skill = get_skill(skill_slug)
        if not skill:
            return RunResult(
                project="framecraft",
                command="list-skills",
                mode="sim",
                status="error",
                summary=f"Skill '{skill_slug}' not found.",
                metrics={"available": [s.slug for s in discover_skills()]},
            )
        return RunResult(
            project="framecraft",
            command="list-skills",
            mode="sim",
            status="ok",
            summary=f"Loaded skill '{skill['slug']}' (v{skill['version']}).",
            metrics={
                "slug": skill["slug"],
                "description": skill["description"],
                "presets": skill["presets"],
                "tags": skill["tags"],
                "path": skill["path"],
            },
        )

    skills = discover_skills()
    return RunResult(
        project="framecraft",
        command="list-skills",
        mode="sim",
        status="ok",
        summary=f"Discovered {len(skills)} modular design & motion-graphics skills.",
        metrics={
            "count": len(skills),
            "skills": [
                {"slug": s.slug, "presets": s.presets, "tags": s.tags}
                for s in skills
            ],
        },
    )


def generate_sample_result(
    output_dir: Path | str = "outputs/demo",
    duration_s: float = 8.0,
    fps: int = 30,
) -> RunResult:
    """Generate deterministic local sample A-roll MP4, music bed, and word transcript."""
    out = Path(output_dir)
    info = generate_sample_footage(out, duration_s=duration_s, fps=fps)
    return RunResult(
        project="framecraft",
        command="generate-sample",
        mode="sim",
        status="ok",
        summary=f"Generated {info['resolution']} {info['duration_s']}s sample A-roll + music + transcript.",
        metrics=info,
    )


def ingest_result(
    input_path: Path | str,
    output_dir: Path | str | None = None,
    noise_db: float = -30.0,
    min_silence_s: float = 0.45,
    transcript_path: Path | str | None = None,
) -> RunResult:
    """Run FFprobe metadata, FFmpeg silence detection, beat extraction, and local transcription."""
    manifest = ingest_media(
        media_path=Path(input_path),
        output_dir=Path(output_dir) if output_dir else None,
        noise_db=noise_db,
        min_silence_s=min_silence_s,
        transcript_path=Path(transcript_path) if transcript_path else None,
    )
    media = manifest["media"]
    return RunResult(
        project="framecraft",
        command="ingest",
        mode="sim",
        status="ok",
        summary=(
            f"Ingested {media['width']}x{media['height']} ({media['duration_s']}s): "
            f"{len(manifest['silences'])} silences ({manifest['total_silence_s']}s), "
            f"{len(manifest['words'])} words via {manifest['transcript_engine']}."
        ),
        metrics={
            "manifest_path": manifest["manifest_path"],
            "duration_s": media["duration_s"],
            "resolution": f"{media['width']}x{media['height']}",
            "fps": media["fps"],
            "silences_count": len(manifest["silences"]),
            "total_silence_s": manifest["total_silence_s"],
            "beats_count": len(manifest["beats"]),
            "words_count": len(manifest["words"]),
            "transcript_engine": manifest["transcript_engine"],
            "cloud_credits_used": 0,
        },
    )


def plan_edit_result(
    input_path: Path | str,
    output_dir: Path | str = "outputs/demo",
    aspect: str = "both",
    caption_preset: str = "hormozi-bold",
    color_preset: str = "obsidian-tech",
    title: str = "FrameCraft Local Studio",
) -> RunResult:
    """Build multi-track ``timeline.otio.json``, ``motion_spec.json``, and ASS/SRT captions."""
    src = Path(input_path).expanduser().resolve()
    out = Path(output_dir).expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)

    if src.suffix.lower() == ".json":
        manifest = json.loads(src.read_text(encoding="utf-8"))
    else:
        manifest = ingest_media(src, output_dir=out)

    aspects = ("16:9", "9:16") if aspect == "both" else (aspect,)
    planned: dict[str, Any] = {}
    all_safe = True
    for asp in aspects:
        tag = asp.replace(":", "x")
        otio, segments, remapped = build_otio_timeline(
            manifest,
            aspect=asp,
            caption_preset=caption_preset,
            color_preset=color_preset,
            title=title,
        )
        spec = build_motion_spec(
            manifest,
            segments=segments,
            remapped_words=remapped,
            aspect=asp,
            caption_preset=caption_preset,
            color_preset=color_preset,
            title=title,
        )
        ass_p = export_ass(spec["captions"], out / f"captions_{tag}.ass", asp, caption_preset)
        srt_p = export_srt(spec["captions"], out / f"captions_{tag}.srt")
        chap_p = export_youtube_chapters(otio, out / f"chapters_{tag}.txt")
        spec["subtitles"] = {"ass": ass_p, "srt": srt_p, "chapters": chap_p}

        otio_p = save_timeline_otio(otio, out / f"timeline_{tag}.otio.json")
        spec_p = save_motion_spec(spec, out / f"motion_spec_{tag}.json")
        sz = validate_safe_zones(spec)
        all_safe = all_safe and bool(sz["passed"])
        planned[tag] = {
            "timeline_otio": otio_p,
            "motion_spec": spec_p,
            "edited_duration_s": spec["canvas"]["duration_s"],
            "cuts": len(segments),
            "captions": len(spec["captions"]),
            "safe_zone_passed": sz["passed"],
        }

    return RunResult(
        project="framecraft",
        command="plan-edit",
        mode="sim",
        status="ok" if all_safe else "error",
        summary=f"Planned {', '.join(aspects)} edit ({caption_preset} / {color_preset}); safe_zones={all_safe}.",
        metrics={
            "output_dir": str(out),
            "caption_preset": caption_preset,
            "color_preset": color_preset,
            "plans": planned,
            "cloud_credits_used": 0,
        },
    )


def validate_safe_zones_result(
    spec_path: Path | str,
    auto_fix: bool = False,
) -> RunResult:
    """Validate (and optionally auto-clamp) all overlays/captions against platform UI safe zones."""
    p = Path(spec_path).expanduser().resolve()
    spec = json.loads(p.read_text(encoding="utf-8"))
    report = validate_safe_zones(spec, auto_fix=auto_fix)

    if auto_fix and report.get("auto_fixed") and "fixed_spec" in report:
        save_motion_spec(report["fixed_spec"], p)
        # Re-verify after clamping
        post = validate_safe_zones(report["fixed_spec"], auto_fix=False)
        report["passed"] = post["passed"]
        report["violation_count"] = post["violation_count"]
        report["violations"] = post["violations"]
    report.pop("fixed_spec", None)

    return RunResult(
        project="framecraft",
        command="validate-safe-zones",
        mode="sim",
        status="ok" if report["passed"] else "error",
        summary=(
            f"Safe-zone check {'PASSED' if report['passed'] else 'FAILED'} for "
            f"{report['platform']} ({report['aspect']}): {report['violation_count']} violations across "
            f"{report['elements_checked']} elements."
        ),
        metrics=report,
    )


def export_adobe_result(
    timeline_path: Path | str,
    spec_path: Path | str,
    output_dir: Path | str = "outputs/demo/adobe",
    dispatch: bool = False,
    confirm: bool = False,
) -> RunResult:
    """Export Premiere Pro FCP7 XML + After Effects ExtendScript + UXP bridge queue."""
    otio = json.loads(Path(timeline_path).expanduser().resolve().read_text(encoding="utf-8"))
    spec = json.loads(Path(spec_path).expanduser().resolve().read_text(encoding="utf-8"))
    outcome = adobe_bridge.export_adobe_bundle(
        timeline_otio=otio,
        motion_spec=spec,
        output_dir=Path(output_dir),
        dispatch=dispatch,
        confirm=confirm,
    )
    return RunResult(
        project="framecraft",
        command="export-adobe",
        mode="hardware" if dispatch else "sim",
        status=outcome["status"],
        summary=outcome["summary"],
        metrics=outcome["metrics"],
    )


def render_result(
    spec_path: Path | str,
    backend: Backend = "open",
    mode: Mode = "sim",
    output_dir: Path | str | None = None,
    encoder: str = "auto",
    confirm: bool = False,
) -> RunResult:
    """Render playable MP4 via open FFmpeg/NVENC or dispatch Adobe CC render queue."""
    if mode == "hardware" and not confirm:
        return RunResult(
            project="framecraft",
            command="render",
            mode=mode,
            status="blocked",
            summary="Hardware / live Adobe CC render requires explicit --confirm.",
            metrics={"safety_gate": "active", "backend": backend},
        )

    p = Path(spec_path).expanduser().resolve()
    spec = json.loads(p.read_text(encoding="utf-8"))
    tag = str(spec["canvas"]["aspect"]).replace(":", "x")
    out_dir = Path(output_dir).expanduser().resolve() if output_dir else (p.parent / "renders")

    if backend == "adobe":
        otio_guess = p.parent / f"timeline_{tag}.otio.json"
        otio = (
            json.loads(otio_guess.read_text(encoding="utf-8"))
            if otio_guess.exists()
            else {"name": spec.get("title", "FrameCraft"), "metadata": {"framecraft": {}}}
        )
        outcome = adobe_bridge.export_adobe_bundle(
            timeline_otio=otio,
            motion_spec=spec,
            output_dir=out_dir / "adobe",
            dispatch=(mode == "hardware"),
            confirm=confirm,
        )
        return RunResult(
            project="framecraft",
            command="render",
            mode=mode,
            status=outcome["status"],
            summary=outcome["summary"],
            metrics=outcome["metrics"],
        )

    out_mp4 = out_dir / f"framecraft_{tag}.mp4"
    info = open_render.render_open_mp4(spec, out_mp4, encoder=encoder)
    return RunResult(
        project="framecraft",
        command="render",
        mode=mode,
        status="ok",
        summary=(
            f"Rendered {info['resolution']} ({info['aspect']}) MP4 via {info['encoder_used']} "
            f"in {info['elapsed_ms']}ms ({info['realtime_factor']}x realtime)."
        ),
        metrics=info,
    )


def execute_workflow(
    mode: Mode = "sim",
    backend: Backend = "open",
    output_dir: Path | str | None = None,
    confirm: bool = False,
) -> RunResult:
    """Run the complete end-to-end FrameCraft workflow with explicit ``--confirm`` hardware gate."""
    if mode == "hardware" and not confirm:
        return RunResult(
            project="framecraft",
            command="run",
            mode=mode,
            status="blocked",
            summary="Hardware execution requires --confirm after reviewing the dry-run plan.",
            metrics={"safety_gate": "active", "backend": backend},
        )

    out = Path(output_dir) if output_dir else None
    if mode == "sim":
        outcome = sim.execute(output_dir=out, backend=backend)
    else:
        outcome = hardware.execute(output_dir=out, backend=backend, confirm=confirm)

    return RunResult(
        project="framecraft",
        command="run",
        mode=mode,
        status=outcome["status"],
        summary=outcome["summary"],
        metrics=outcome["metrics"],
    )
