"""Adobe Creative Cloud local connector (Premiere Pro XML/UXP queue + After Effects aerender)."""

from __future__ import annotations

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
from typing import Any

from framecraft.exporters.ae_jsx import export_after_effects_jsx
from framecraft.exporters.premiere_xml import export_premiere_xml


def _probe_adobe_binaries() -> dict[str, str | None]:
    """Detect local Adobe Premiere Pro and After Effects / ``aerender`` installations."""
    premiere = os.environ.get("ADOBE_PREMIERE_BIN") or shutil.which("Adobe Premiere Pro")
    aerender = os.environ.get("ADOBE_AERENDER_BIN") or shutil.which("aerender")

    sys_name = platform.system()
    if sys_name == "Darwin":
        apps = Path("/Applications")
        if not premiere and apps.exists():
            matches = sorted(apps.glob("Adobe Premiere Pro */Adobe Premiere Pro *.app"))
            if matches:
                premiere = str(matches[-1])
        if not aerender and apps.exists():
            matches = sorted(apps.glob("Adobe After Effects */aerender"))
            if matches:
                aerender = str(matches[-1])
    elif sys_name == "Windows":
        adobe_root = Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Adobe"
        if not premiere and adobe_root.exists():
            matches = sorted(adobe_root.glob("Adobe Premiere Pro */Adobe Premiere Pro.exe"))
            if matches:
                premiere = str(matches[-1])
        if not aerender and adobe_root.exists():
            matches = sorted(adobe_root.glob("Adobe After Effects */Support Files/aerender.exe"))
            if matches:
                aerender = str(matches[-1])

    return {"premiere_pro": premiere, "aerender": aerender}


def probe_adobe_suite() -> dict[str, Any]:
    """Read-only probe reporting local Adobe Creative Cloud bridge status and plugin paths."""
    bins = _probe_adobe_binaries()
    repo_root = Path(__file__).resolve().parents[3]
    uxp_manifest = repo_root / "adobe" / "premiere-uxp" / "manifest.json"
    ae_runner = repo_root / "adobe" / "after-effects" / "apply_motion_spec.jsx"

    installed = bool(bins["premiere_pro"] or bins["aerender"])
    return {
        "adobe_installed": installed,
        "premiere_pro_bin": bins["premiere_pro"],
        "aerender_bin": bins["aerender"],
        "uxp_plugin_manifest": str(uxp_manifest) if uxp_manifest.exists() else None,
        "ae_starter_script": str(ae_runner) if ae_runner.exists() else None,
        "xml_export_ready": True,
        "jsx_export_ready": True,
        "platform": platform.system(),
    }


def export_adobe_bundle(
    timeline_otio: dict[str, Any],
    motion_spec: dict[str, Any],
    output_dir: Path,
    dispatch: bool = False,
    confirm: bool = False,
) -> dict[str, Any]:
    """Generate Premiere Pro FCP7 XML + After Effects JSX + UXP bridge queue payload.

    When ``dispatch=True``, live invocation of ``aerender`` or desktop Adobe handoff is
    strictly gated by ``confirm=True``.
    """
    if dispatch and not confirm:
        return {
            "status": "blocked",
            "summary": "Live Adobe CC dispatch (--dispatch) requires explicit --confirm.",
            "metrics": {"safety_gate": "active", "backend": "adobe"},
        }

    out = Path(output_dir).expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)
    aspect_tag = str(motion_spec["canvas"]["aspect"]).replace(":", "x")

    xml_info = export_premiere_xml(
        timeline_otio=timeline_otio,
        motion_spec=motion_spec,
        output_path=out / f"premiere_sequence_{aspect_tag}.xml",
    )
    bins = _probe_adobe_binaries()
    jsx_info = export_after_effects_jsx(
        motion_spec=motion_spec,
        output_path=out / f"after_effects_{aspect_tag}.jsx",
        aerender_bin=bins["aerender"] or "aerender",
    )

    queue_path = out / "uxp_bridge_queue.json"
    job = {
        "job_id": f"fc-{aspect_tag}-{int(datetime.now(timezone.utc).timestamp())}",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "aspect": motion_spec["canvas"]["aspect"],
        "sequence_name": xml_info["sequence_name"],
        "premiere_xml": xml_info["xml_path"],
        "after_effects_jsx": jsx_info["jsx_path"],
        "aerender_cmd": jsx_info["aerender_cmd"],
        "status": "queued",
    }
    queue_payload = {"schema_version": "framecraft.adobe_queue.v1", "jobs": [job]}
    queue_path.write_text(json.dumps(queue_payload, indent=2), encoding="utf-8")

    dispatched = False
    dispatch_note = "Staged XML, JSX, and UXP queue locally (no desktop app launched)."
    if dispatch and confirm:
        if bins["aerender"] and Path(jsx_info["aerender_cmd"][2]).exists():
            subprocess.run(jsx_info["aerender_cmd"], check=False)
            dispatched = True
            dispatch_note = f"Dispatched headless aerender via {bins['aerender']}."
        else:
            dispatch_note = (
                "Confirmed dispatch queued in uxp_bridge_queue.json; install Premiere Pro / "
                "After Effects locally and load adobe/premiere-uxp/manifest.json to execute live."
            )

    return {
        "status": "ok",
        "summary": dispatch_note,
        "metrics": {
            "backend": "adobe",
            "premiere_xml": xml_info["xml_path"],
            "after_effects_jsx": jsx_info["jsx_path"],
            "uxp_queue_path": str(queue_path),
            "clip_count": xml_info["clip_count"],
            "marker_count": xml_info["marker_count"],
            "caption_keyframes": jsx_info["caption_keyframes"],
            "adobe_installed": bool(bins["premiere_pro"] or bins["aerender"]),
            "dispatched": dispatched,
            "cloud_credits_used": 0,
        },
    }
