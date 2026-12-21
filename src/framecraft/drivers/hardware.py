"""Guarded workstation hardware / Adobe CC live execution driver (--mode hardware)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from framecraft.drivers.adobe_bridge import export_adobe_bundle, probe_adobe_suite
from framecraft.drivers.open_render import detect_nvidia_gpu, probe_ffmpeg_encoders, render_open_mp4
from framecraft.drivers.sim import execute as sim_execute
from framecraft.ingest import find_binary


def probe(backend: str = "adobe") -> dict[str, Any]:
    """Read-only probe of Dell RTX PRO 5000 NVENC GPU and local Adobe Creative Cloud installations."""
    gpu = detect_nvidia_gpu()
    encoders = probe_ffmpeg_encoders(find_binary("ffmpeg"))
    adobe = probe_adobe_suite()
    nvenc_ready = bool(gpu["available"] and "h264_nvenc" in encoders)

    return {
        "status": "ok",
        "summary": (
            f"Hardware probe complete: GPU={gpu['gpu_name'] or 'CPU-only'}, "
            f"NVENC={nvenc_ready}, AdobeCC={adobe['adobe_installed']}."
        ),
        "metrics": {
            "backend": backend,
            "mode": "hardware",
            "gpu_available": gpu["available"],
            "gpu_name": gpu["gpu_name"] or "none",
            "gpu_vram_mb": gpu["vram_mb"],
            "nvenc_ready": nvenc_ready,
            "adobe_installed": adobe["adobe_installed"],
            "premiere_pro_bin": adobe["premiere_pro_bin"] or "not_found",
            "aerender_bin": adobe["aerender_bin"] or "not_found",
            "cloud_credits_used": 0,
        },
    }


def execute(
    output_dir: Path | None = None,
    backend: str = "adobe",
    confirm: bool = False,
) -> dict[str, Any]:
    """Execute guarded workstation pipeline (NVENC GPU render or Adobe CC live dispatch).

    Must only be called after ``confirm=True`` has been validated by ``framecraft.core``.
    """
    if not confirm:
        return {
            "status": "blocked",
            "summary": "Hardware / live Adobe CC execution requires --confirm.",
            "metrics": {"safety_gate": "active", "backend": backend},
        }

    work_dir = Path(output_dir or "outputs/hardware_run").expanduser().resolve()
    result = sim_execute(output_dir=work_dir, backend="open" if backend == "open" else "adobe")
    if backend == "adobe":
        # Re-export with confirmed dispatch queued
        import json

        otio_path = work_dir / "timeline_16x9.otio.json"
        spec_path = work_dir / "motion_spec_16x9.json"
        if otio_path.exists() and spec_path.exists():
            otio = json.loads(otio_path.read_text(encoding="utf-8"))
            spec = json.loads(spec_path.read_text(encoding="utf-8"))
            dispatch_res = export_adobe_bundle(
                otio, spec, work_dir / "adobe", dispatch=True, confirm=True
            )
            result["summary"] = dispatch_res["summary"]
            result["metrics"]["adobe_dispatched"] = dispatch_res["metrics"]["dispatched"]
    elif backend == "open":
        # Verify NVENC attempt if available
        spec_path = work_dir / "motion_spec_16x9.json"
        if spec_path.exists():
            import json

            spec = json.loads(spec_path.read_text(encoding="utf-8"))
            gpu = detect_nvidia_gpu()
            pref = "h264_nvenc" if gpu["available"] else "auto"
            render_res = render_open_mp4(spec, work_dir / "renders" / "framecraft_16x9.mp4", encoder=pref)
            result["metrics"]["encoder_used"] = render_res["encoder_used"]

    result["metrics"]["mode"] = "hardware"
    return result
