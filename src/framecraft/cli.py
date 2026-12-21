"""Compact JSON CLI for FrameCraft tuned for humans and local 27B AI harnesses."""

from __future__ import annotations

import argparse
import json

from framecraft.core import (
    execute_workflow,
    export_adobe_result,
    generate_sample_result,
    get_status,
    ingest_result,
    list_skills_result,
    plan_edit_result,
    render_result,
    validate_safe_zones_result,
)
from framecraft.webapp import run_studio_server


def build_parser() -> argparse.ArgumentParser:
    """Construct the top-level ``framecraft`` CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="framecraft",
        description=(
            "FrameCraft: local-first agentic video editing & motion-graphics ecosystem "
            "(OpenTimelineIO, Design Skill Library, Adobe CC Bridge, NVENC/FFmpeg)."
        ),
    )
    sub = parser.add_subparsers(dest="command", required=True)

    status_p = sub.add_parser("status", help="Inspect local toolchain, NVENC GPU, skills, and Adobe CC.")
    status_p.add_argument("--mode", choices=("sim", "hardware"), default="sim")
    status_p.add_argument("--backend", choices=("open", "adobe"), default="open")

    skills_p = sub.add_parser("list-skills", help="List modular Design & Motion-Graphics skills.")
    skills_p.add_argument("--skill", default=None, help="Optional single skill slug to inspect.")

    gen_p = sub.add_parser("generate-sample", help="Synthesize local sample A-roll MP4, music, and transcript.")
    gen_p.add_argument("--output-dir", default="outputs/demo")
    gen_p.add_argument("--duration", type=float, default=8.0)
    gen_p.add_argument("--fps", type=int, default=30)

    ingest_p = sub.add_parser("ingest", help="Run FFprobe, silence detection, beats, and local transcript.")
    ingest_p.add_argument("--input", required=True, help="Path to local video/audio file.")
    ingest_p.add_argument("--output-dir", default=None)
    ingest_p.add_argument("--noise-db", type=float, default=-30.0)
    ingest_p.add_argument("--min-silence", type=float, default=0.45)
    ingest_p.add_argument("--transcript", default=None, help="Optional word-level transcript JSON path.")

    plan_p = sub.add_parser("plan-edit", help="Generate timeline.otio.json, motion_spec.json, and captions.")
    plan_p.add_argument("--input", required=True, help="Path to media file or ingest_manifest.json.")
    plan_p.add_argument("--output-dir", default="outputs/demo")
    plan_p.add_argument("--aspect", choices=("16:9", "9:16", "both"), default="both")
    plan_p.add_argument(
        "--caption-preset",
        choices=("hormozi-bold", "apple-keynote", "tech-minimal"),
        default="hormozi-bold",
    )
    plan_p.add_argument(
        "--color-preset",
        choices=("obsidian-tech", "clean-studio", "high-contrast-reel"),
        default="obsidian-tech",
    )
    plan_p.add_argument("--title", default="FrameCraft Local Studio")

    sz_p = sub.add_parser("validate-safe-zones", help="Verify YouTube 16:9 / Instagram Reels 9:16 safe zones.")
    sz_p.add_argument("--spec", required=True, help="Path to motion_spec_*.json.")
    sz_p.add_argument("--auto-fix", action="store_true", help="Clamp any violating bounding boxes inside safe rect.")

    adobe_p = sub.add_parser("export-adobe", help="Emit Premiere Pro XML (.xml), AE JSX (.jsx), and UXP queue.")
    adobe_p.add_argument("--timeline", required=True, help="Path to timeline_*.otio.json.")
    adobe_p.add_argument("--spec", required=True, help="Path to motion_spec_*.json.")
    adobe_p.add_argument("--output-dir", default="outputs/demo/adobe")
    adobe_p.add_argument("--dispatch", action="store_true", help="Dispatch live to local Adobe CC / aerender.")
    adobe_p.add_argument("--confirm", action="store_true", help="Explicit confirmation for live Adobe dispatch.")

    render_p = sub.add_parser("render", help="Render playable MP4 via open FFmpeg/NVENC or Adobe bridge.")
    render_p.add_argument("--spec", required=True, help="Path to motion_spec_*.json.")
    render_p.add_argument("--backend", choices=("open", "adobe"), default="open")
    render_p.add_argument("--mode", choices=("sim", "hardware"), default="sim")
    render_p.add_argument("--output-dir", default=None)
    render_p.add_argument("--encoder", choices=("auto", "h264_nvenc", "libx264"), default="auto")
    render_p.add_argument("--confirm", action="store_true", help="Explicit confirmation for --mode hardware.")

    run_p = sub.add_parser("run", help="Run full end-to-end sample edit, Adobe export, and MP4 render.")
    run_p.add_argument("--mode", choices=("sim", "hardware"), default="sim")
    run_p.add_argument("--backend", choices=("open", "adobe"), default="open")
    run_p.add_argument("--output-dir", default="outputs/demo")
    run_p.add_argument(
        "--confirm",
        action="store_true",
        help="Explicit confirmation required for mutating --mode hardware actions.",
    )

    serve_p = sub.add_parser("serve", help="Launch the interactive Obsidian Local Studio Web Editor.")
    serve_p.add_argument("--host", default="0.0.0.0")
    serve_p.add_argument("--port", type=int, default=8090)
    serve_p.add_argument("--workspace", default="outputs/demo")

    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint emitting compact, deterministic JSON (<450 tokens per response)."""
    args = build_parser().parse_args(argv)

    if args.command == "serve":
        run_studio_server(host=args.host, port=args.port, workspace=args.workspace)
        return 0

    if args.command == "status":
        result = get_status(mode=args.mode, backend=args.backend)
    elif args.command == "list-skills":
        result = list_skills_result(skill_slug=args.skill)
    elif args.command == "generate-sample":
        result = generate_sample_result(
            output_dir=args.output_dir, duration_s=args.duration, fps=args.fps
        )
    elif args.command == "ingest":
        result = ingest_result(
            input_path=args.input,
            output_dir=args.output_dir,
            noise_db=args.noise_db,
            min_silence_s=args.min_silence,
            transcript_path=args.transcript,
        )
    elif args.command == "plan-edit":
        result = plan_edit_result(
            input_path=args.input,
            output_dir=args.output_dir,
            aspect=args.aspect,
            caption_preset=args.caption_preset,
            color_preset=args.color_preset,
            title=args.title,
        )
    elif args.command == "validate-safe-zones":
        result = validate_safe_zones_result(spec_path=args.spec, auto_fix=args.auto_fix)
    elif args.command == "export-adobe":
        result = export_adobe_result(
            timeline_path=args.timeline,
            spec_path=args.spec,
            output_dir=args.output_dir,
            dispatch=args.dispatch,
            confirm=args.confirm,
        )
    elif args.command == "render":
        result = render_result(
            spec_path=args.spec,
            backend=args.backend,
            mode=args.mode,
            output_dir=args.output_dir,
            encoder=args.encoder,
            confirm=args.confirm,
        )
    else:
        result = execute_workflow(
            mode=args.mode,
            backend=args.backend,
            output_dir=args.output_dir,
            confirm=args.confirm,
        )

    print(json.dumps(result.to_dict(), indent=2))
    return 0 if result.status == "ok" else 2


if __name__ == "__main__":
    raise SystemExit(main())
