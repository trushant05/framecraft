"""Declarative motion_spec.json builder and deterministic platform safe-zone validator."""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any

from framecraft.skills import CAPTION_PRESETS, COLOR_PRESETS, SAFE_ZONE_PROFILES


def _chunk_captions(
    remapped_words: list[dict[str, Any]],
    aspect: str,
    caption_preset: str,
) -> list[dict[str, Any]]:
    """Group remapped word tokens into timed kinetic caption blocks with pixel bounding boxes."""
    preset = CAPTION_PRESETS.get(caption_preset, CAPTION_PRESETS["hormozi-bold"])
    profile = SAFE_ZONE_PROFILES.get(aspect, SAFE_ZONE_PROFILES["16:9"])
    safe = profile["safe_rect"]
    chunk_size = int(preset["words_per_chunk"])
    uppercase = bool(preset["uppercase"])

    box_w = min(safe["width"] - 40, 780 if aspect == "9:16" else 1120)
    box_h = 140 if aspect == "9:16" else 110
    box_x = safe["x"] + (safe["width"] - box_w) // 2
    # Anchor comfortably inside safe rect above Instagram bottom 380px chrome
    box_y = (safe["y"] + safe["height"] - box_h - 140) if aspect == "9:16" else (safe["y"] + safe["height"] - box_h - 42)

    chunks: list[dict[str, Any]] = []
    idx = 0
    cap_num = 1
    while idx < len(remapped_words):
        group = remapped_words[idx : idx + chunk_size]
        # Avoid spanning across a cut boundary when possible
        first_cut = group[0].get("cut_id")
        same_cut = [w for w in group if w.get("cut_id") == first_cut]
        group = same_cut or group
        raw_text = " ".join(str(w["word"]) for w in group)
        text = raw_text.upper() if uppercase else raw_text
        chunks.append(
            {
                "id": f"cap_{cap_num:02d}",
                "text": text,
                "start": round(float(group[0]["start"]), 3),
                "end": round(float(group[-1]["end"]), 3),
                "preset": preset["name"],
                "words": group,
                "bbox": {"x": int(box_x), "y": int(box_y), "width": int(box_w), "height": int(box_h)},
                "style": {
                    "font_family": preset["font_family"],
                    "font_size": preset["font_size_9x16"] if aspect == "9:16" else preset["font_size_16x9"],
                    "primary_hex": preset["primary_hex"],
                    "highlight_hex": preset["highlight_hex"],
                    "outline_hex": preset["outline_hex"],
                    "pop_scale": preset["pop_scale"],
                },
            }
        )
        idx += len(group)
        cap_num += 1
    return chunks


def build_motion_spec(
    ingest_manifest: dict[str, Any],
    segments: list[dict[str, Any]],
    remapped_words: list[dict[str, Any]],
    aspect: str = "16:9",
    caption_preset: str = "hormozi-bold",
    color_preset: str = "obsidian-tech",
    title: str = "FrameCraft Local Studio",
    subtitle: str = "RTX PRO 5000 · PPLX 27B · 0 Cloud Credits",
    stat_label: str = "LOCAL VRAM",
    stat_value: str = "24 GB",
) -> dict[str, Any]:
    """Assemble ``motion_spec.json`` driving FFmpeg, Remotion, and After Effects."""
    profile = SAFE_ZONE_PROFILES.get(aspect, SAFE_ZONE_PROFILES["16:9"])
    color_cfg = COLOR_PRESETS.get(color_preset, COLOR_PRESETS["obsidian-tech"])
    media = ingest_manifest["media"]
    fps = float(media.get("fps") or 30.0)
    edited_duration_s = round(sum(float(s["duration"]) for s in segments), 3)
    safe = profile["safe_rect"]

    captions = _chunk_captions(remapped_words, aspect=aspect, caption_preset=caption_preset)

    # Place every motion-graphics overlay strictly inside platform UI safe zones
    lt_w = min(safe["width"] - 24, 680 if aspect == "16:9" else 760)
    lt_h = 112
    lt_x = safe["x"] + 12
    lt_y = safe["y"] + 28 if aspect == "9:16" else (safe["y"] + safe["height"] - lt_h - 175)

    stat_w = min(safe["width"] - 24, 380 if aspect == "16:9" else 420)
    stat_h = 96
    stat_x = safe["x"] + safe["width"] - stat_w - 12 if aspect == "16:9" else safe["x"] + 12
    stat_y = safe["y"] + 24 if aspect == "16:9" else safe["y"] + 160

    pb_x = safe["x"]
    pb_y = safe["y"]
    pb_w = safe["width"]
    pb_h = 8

    proof_start = segments[1]["timeline_start"] if len(segments) > 1 else round(edited_duration_s * 0.35, 3)

    overlays: list[dict[str, Any]] = [
        {
            "id": "ov_progress_bar",
            "type": "progress_bar",
            "start": 0.0,
            "end": edited_duration_s,
            "bbox": {"x": pb_x, "y": pb_y, "width": pb_w, "height": pb_h},
            "params": {
                "color_hex": "#A78BFA",
                "track_hex": "#1E1E26",
                "height_px": pb_h,
            },
        },
        {
            "id": "ov_lower_third",
            "type": "lower_third",
            "start": 0.25,
            "end": round(min(edited_duration_s, 3.05), 3),
            "bbox": {"x": lt_x, "y": lt_y, "width": lt_w, "height": lt_h},
            "params": {
                "title": title,
                "subtitle": subtitle,
                "accent_hex": "#A78BFA",
                "bg_hex": "#0B0B0E",
            },
        },
        {
            "id": "ov_glass_stat",
            "type": "glass_stat_callout",
            "start": proof_start,
            "end": round(min(edited_duration_s, proof_start + 2.4), 3),
            "bbox": {"x": stat_x, "y": stat_y, "width": stat_w, "height": stat_h},
            "params": {
                "label": stat_label,
                "value": stat_value,
                "accent_hex": "#76B900",
                "bg_hex": "#0B0B0E",
            },
        },
        {
            "id": "ov_punch_zoom",
            "type": "punch_in_zoom",
            "start": proof_start,
            "end": round(min(edited_duration_s, proof_start + 1.4), 3),
            "bbox": {"x": safe["x"], "y": safe["y"], "width": safe["width"], "height": safe["height"]},
            "params": {"scale_factor": 1.07, "ease": "cubic-out"},
        },
        {
            "id": "ov_sfx_whoosh",
            "type": "sfx_cue",
            "start": proof_start,
            "end": round(proof_start + 0.25, 3),
            "bbox": None,
            "params": {"cue_name": "whoosh_soft", "gain_db": -12.0},
        },
    ]

    return {
        "schema_version": "framecraft.motion_spec.v1",
        "title": title,
        "source_media": str(media["path"]),
        "music_path": ingest_manifest.get("music_path"),
        "canvas": {
            "aspect": profile["aspect"],
            "platform": profile["platform"],
            "width": profile["width"],
            "height": profile["height"],
            "fps": fps,
            "duration_s": edited_duration_s,
            "duration_frames": max(1, int(round(edited_duration_s * fps))),
        },
        "safe_zone": profile,
        "cuts": segments,
        "captions": captions,
        "overlays": overlays,
        "audio_mix": {
            "target_lufs": -14.0,
            "true_peak_db": -1.5,
            "lra": 11.0,
            "music_duck_db": -18.0,
            "sidechain_ducking": bool(ingest_manifest.get("music_path")),
        },
        "color_grade": color_cfg,
        "subtitles": {},
    }


def validate_safe_zones(
    motion_spec: dict[str, Any],
    auto_fix: bool = False,
) -> dict[str, Any]:
    """Validate every caption and visual overlay bounding box against platform UI safe zones.

    For Instagram Reels (``9:16``, ``1080x1920``), strictly enforces:
    - Top header clear: ``y >= 250``
    - Bottom caption/CTA clear: ``y + height <= 1540`` (bottom ``380 px`` reserved)
    - Right action rail clear: ``x + width <= 940`` (right ``140 px`` reserved)
    - Left margin clear: ``x >= 60``
    """
    spec = copy.deepcopy(motion_spec) if auto_fix else motion_spec
    canvas = spec["canvas"]
    aspect = str(canvas.get("aspect", "16:9"))
    profile = SAFE_ZONE_PROFILES.get(aspect, SAFE_ZONE_PROFILES["16:9"])
    margins = profile["margins"]
    width = int(profile["width"])
    height = int(profile["height"])

    min_x = int(margins["left"])
    max_x = width - int(margins["right"])
    min_y = int(margins["top"])
    max_y = height - int(margins["bottom"])

    elements: list[tuple[str, dict[str, Any]]] = []
    for cap in spec.get("captions", []):
        elements.append(("caption", cap))
    for ov in spec.get("overlays", []):
        if ov.get("bbox"):
            elements.append((str(ov.get("type", "overlay")), ov))

    violations: list[dict[str, Any]] = []
    checked = 0
    for kind, elem in elements:
        bbox = elem.get("bbox")
        if not isinstance(bbox, dict):
            continue
        checked += 1
        x = int(bbox["x"])
        y = int(bbox["y"])
        w = int(bbox["width"])
        h = int(bbox["height"])
        elem_id = str(elem.get("id", kind))

        elem_issues: list[str] = []
        if x < min_x:
            elem_issues.append(f"left_margin_overlap:{min_x - x}px")
        if x + w > max_x:
            elem_issues.append(f"right_ui_rail_overlap:{(x + w) - max_x}px")
        if y < min_y:
            elem_issues.append(f"top_header_overlap:{min_y - y}px")
        if y + h > max_y:
            elem_issues.append(f"bottom_ui_chrome_overlap:{(y + h) - max_y}px")

        if elem_issues:
            violations.append(
                {
                    "id": elem_id,
                    "kind": kind,
                    "bbox": {"x": x, "y": y, "width": w, "height": h},
                    "issues": elem_issues,
                }
            )
            if auto_fix:
                clamped_w = min(w, max_x - min_x)
                clamped_h = min(h, max_y - min_y)
                clamped_x = max(min_x, min(x, max_x - clamped_w))
                clamped_y = max(min_y, min(y, max_y - clamped_h))
                bbox["x"] = clamped_x
                bbox["y"] = clamped_y
                bbox["width"] = clamped_w
                bbox["height"] = clamped_h

    report: dict[str, Any] = {
        "aspect": aspect,
        "platform": profile["platform"],
        "safe_bounds": {"min_x": min_x, "max_x": max_x, "min_y": min_y, "max_y": max_y},
        "elements_checked": checked,
        "violation_count": len(violations),
        "passed": len(violations) == 0,
        "violations": violations,
        "auto_fixed": auto_fix and len(violations) > 0,
    }
    if auto_fix:
        report["fixed_spec"] = spec
    return report


def save_motion_spec(motion_spec: dict[str, Any], output_path: Path) -> str:
    """Write ``motion_spec.json`` to disk."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(motion_spec, indent=2), encoding="utf-8")
    return str(output_path)
