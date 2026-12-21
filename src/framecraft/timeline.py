"""Universal OpenTimelineIO-compatible Timeline IR and subtitle/chapter exporters."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from framecraft.skills import CAPTION_PRESETS, SAFE_ZONE_PROFILES


def _rational_time(seconds: float, rate: float = 30.0) -> dict[str, Any]:
    """Construct an OpenTimelineIO ``RationalTime.1`` JSON object."""
    return {
        "OTIO_SCHEMA": "RationalTime.1",
        "value": round(seconds * rate, 3),
        "rate": float(rate),
    }


def _time_range(start_s: float, duration_s: float, rate: float = 30.0) -> dict[str, Any]:
    """Construct an OpenTimelineIO ``TimeRange.1`` JSON object."""
    return {
        "OTIO_SCHEMA": "TimeRange.1",
        "start_time": _rational_time(start_s, rate),
        "duration": _rational_time(max(0.0, duration_s), rate),
    }


def compute_speech_segments(
    duration_s: float,
    silences: list[dict[str, Any]],
    pad_s: float = 0.10,
    min_clip_s: float = 0.35,
) -> list[dict[str, Any]]:
    """Compute speech-trimmed keep segments by removing detected dead-air spans."""
    sorted_silences = sorted(silences, key=lambda s: float(s["start"]))
    raw_keeps: list[tuple[float, float]] = []
    cursor = 0.0
    for s in sorted_silences:
        s_start = max(0.0, float(s["start"]) + pad_s)
        s_end = min(duration_s, float(s["end"]) - pad_s)
        if s_end <= s_start:
            continue
        if s_start > cursor:
            raw_keeps.append((cursor, s_start))
        cursor = max(cursor, s_end)
    if cursor < duration_s:
        raw_keeps.append((cursor, duration_s))

    if not raw_keeps:
        raw_keeps = [(0.0, duration_s)]

    merged: list[tuple[float, float]] = []
    for start, end in raw_keeps:
        if end - start < min_clip_s:
            continue
        if merged and start <= merged[-1][1] + 0.08:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))

    if not merged:
        merged = [(0.0, duration_s)]

    segments: list[dict[str, Any]] = []
    tl_cursor = 0.0
    for idx, (src_start, src_end) in enumerate(merged, start=1):
        seg_dur = round(src_end - src_start, 3)
        segments.append(
            {
                "id": f"cut_{idx:02d}",
                "source_start": round(src_start, 3),
                "source_end": round(src_end, 3),
                "timeline_start": round(tl_cursor, 3),
                "timeline_end": round(tl_cursor + seg_dur, 3),
                "duration": seg_dur,
            }
        )
        tl_cursor = round(tl_cursor + seg_dur, 3)
    return segments


def remap_words_to_timeline(
    words: list[dict[str, Any]],
    segments: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Project source-time word timestamps onto the compacted silence-trimmed timeline."""
    remapped: list[dict[str, Any]] = []
    for w in words:
        w_start = float(w["start"])
        w_end = float(w["end"])
        w_mid = 0.5 * (w_start + w_end)
        for seg in segments:
            if seg["source_start"] - 0.05 <= w_mid <= seg["source_end"] + 0.05:
                offset = seg["timeline_start"] - seg["source_start"]
                new_start = max(seg["timeline_start"], round(w_start + offset, 3))
                new_end = min(seg["timeline_end"], round(w_end + offset, 3))
                if new_end <= new_start:
                    new_end = round(new_start + 0.12, 3)
                remapped.append(
                    {
                        "word": str(w["word"]),
                        "start": new_start,
                        "end": new_end,
                        "confidence": float(w.get("confidence", 0.98)),
                        "cut_id": seg["id"],
                    }
                )
                break
    return remapped


def build_otio_timeline(
    ingest_manifest: dict[str, Any],
    aspect: str = "16:9",
    caption_preset: str = "hormozi-bold",
    color_preset: str = "obsidian-tech",
    title: str = "FrameCraft Edit",
    pad_s: float = 0.10,
) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    """Build a multi-track OpenTimelineIO-compatible JSON graph from an ingest manifest.

    Returns ``(timeline_otio, segments, remapped_words)``.
    """
    media = ingest_manifest["media"]
    fps = float(media.get("fps") or 30.0)
    duration_s = float(media["duration_s"])
    media_path = str(media["path"])
    music_path = ingest_manifest.get("music_path")
    profile = SAFE_ZONE_PROFILES.get(aspect, SAFE_ZONE_PROFILES["16:9"])

    segments = compute_speech_segments(
        duration_s=duration_s,
        silences=ingest_manifest.get("silences", []),
        pad_s=pad_s,
    )
    remapped_words = remap_words_to_timeline(ingest_manifest.get("words", []), segments)
    edited_duration_s = round(sum(s["duration"] for s in segments), 3)

    roles = ["Hook", "Proof", "Payoff"]
    v1_children: list[dict[str, Any]] = []
    a1_children: list[dict[str, Any]] = []
    for idx, seg in enumerate(segments):
        role_name = roles[min(idx, len(roles) - 1)]
        marker = {
            "OTIO_SCHEMA": "Marker.1",
            "name": f"{role_name} ({seg['id']})",
            "color": "PURPLE" if idx == 0 else ("CYAN" if idx == 1 else "GREEN"),
            "marked_range": _time_range(seg["source_start"], 0.1, fps),
            "metadata": {"framecraft": {"beat_role": role_name.lower(), "j_cut_prelap_s": 0.18}},
        }
        v1_children.append(
            {
                "OTIO_SCHEMA": "Clip.1",
                "name": f"ARoll_{seg['id']}_{role_name}",
                "source_range": _time_range(seg["source_start"], seg["duration"], fps),
                "media_reference": {
                    "OTIO_SCHEMA": "ExternalReference.1",
                    "target_url": media_path,
                    "available_range": _time_range(0.0, duration_s, fps),
                },
                "markers": [marker],
                "metadata": {
                    "framecraft": {
                        "color_preset": color_preset,
                        "timeline_start": seg["timeline_start"],
                        "timeline_end": seg["timeline_end"],
                    }
                },
            }
        )
        a1_children.append(
            {
                "OTIO_SCHEMA": "Clip.1",
                "name": f"Dialogue_{seg['id']}",
                "source_range": _time_range(seg["source_start"], seg["duration"], fps),
                "media_reference": {
                    "OTIO_SCHEMA": "ExternalReference.1",
                    "target_url": media_path,
                    "available_range": _time_range(0.0, duration_s, fps),
                },
                "metadata": {
                    "framecraft": {
                        "target_lufs": -14.0,
                        "true_peak_db": -1.5,
                        "j_cut_prelap_s": 0.18,
                    }
                },
            }
        )

    # V2 B-Roll synced cutaway placeholder aligned to Proof segment (or mid-timeline)
    broll_start = segments[1]["timeline_start"] if len(segments) > 1 else round(edited_duration_s * 0.35, 3)
    broll_dur = min(1.8, max(0.6, edited_duration_s - broll_start - 0.2))
    v2_children: list[dict[str, Any]] = []
    if broll_start > 0.0:
        v2_children.append(
            {
                "OTIO_SCHEMA": "Gap.1",
                "name": "PreBRollGap",
                "source_range": _time_range(0.0, broll_start, fps),
            }
        )
    v2_children.append(
        {
            "OTIO_SCHEMA": "Clip.1",
            "name": "BRoll_Proof_Overlay",
            "source_range": _time_range(0.0, broll_dur, fps),
            "media_reference": {
                "OTIO_SCHEMA": "MissingReference.1",
                "name": "broll_proof_slot",
            },
            "metadata": {
                "framecraft": {
                    "component": "split_screen",
                    "timeline_start": broll_start,
                    "timeline_end": round(broll_start + broll_dur, 3),
                }
            },
        }
    )

    # V3 Motion Graphics track (Lower Third + Stat Callout + Kinetic Captions + Progress Bar)
    v3_children: list[dict[str, Any]] = [
        {
            "OTIO_SCHEMA": "Clip.1",
            "name": "MG_LowerThird_Host",
            "source_range": _time_range(0.0, min(2.8, edited_duration_s), fps),
            "media_reference": {"OTIO_SCHEMA": "MissingReference.1", "name": "mogrt_lower_third"},
            "metadata": {"framecraft": {"overlay_id": "ov_lower_third", "type": "lower_third"}},
        },
        {
            "OTIO_SCHEMA": "Clip.1",
            "name": "MG_GlassStat_Callout",
            "source_range": _time_range(0.0, max(0.8, edited_duration_s - min(2.8, edited_duration_s)), fps),
            "media_reference": {"OTIO_SCHEMA": "MissingReference.1", "name": "mogrt_glass_stat"},
            "metadata": {"framecraft": {"overlay_id": "ov_glass_stat", "type": "glass_stat_callout"}},
        },
    ]

    a2_children: list[dict[str, Any]] = []
    if music_path:
        a2_children.append(
            {
                "OTIO_SCHEMA": "Clip.1",
                "name": "MusicBed_SidechainDucked",
                "source_range": _time_range(0.0, edited_duration_s, fps),
                "media_reference": {
                    "OTIO_SCHEMA": "ExternalReference.1",
                    "target_url": str(music_path),
                    "available_range": _time_range(0.0, duration_s, fps),
                },
                "metadata": {
                    "framecraft": {
                        "nominal_gain_db": -18.0,
                        "sidechain_duck": True,
                        "sidechain_source": "A1 Dialogue",
                    }
                },
            }
        )

    timeline: dict[str, Any] = {
        "OTIO_SCHEMA": "Timeline.1",
        "name": f"{title} ({aspect})",
        "global_start_time": _rational_time(0.0, fps),
        "metadata": {
            "framecraft": {
                "schema_version": "framecraft.otio.v1",
                "aspect": aspect,
                "platform": profile["platform"],
                "width": profile["width"],
                "height": profile["height"],
                "fps": fps,
                "caption_preset": caption_preset,
                "color_preset": color_preset,
                "raw_duration_s": duration_s,
                "edited_duration_s": edited_duration_s,
                "silence_trimmed_s": round(max(0.0, duration_s - edited_duration_s), 3),
                "cut_count": len(segments),
            }
        },
        "tracks": {
            "OTIO_SCHEMA": "Stack.1",
            "name": "tracks",
            "children": [
                {"OTIO_SCHEMA": "Track.1", "name": "V1 A-Roll", "kind": "Video", "children": v1_children},
                {"OTIO_SCHEMA": "Track.1", "name": "V2 B-Roll", "kind": "Video", "children": v2_children},
                {
                    "OTIO_SCHEMA": "Track.1",
                    "name": "V3 Motion Graphics",
                    "kind": "Video",
                    "children": v3_children,
                },
                {"OTIO_SCHEMA": "Track.1", "name": "A1 Dialogue", "kind": "Audio", "children": a1_children},
                {"OTIO_SCHEMA": "Track.1", "name": "A2 Music", "kind": "Audio", "children": a2_children},
            ],
        },
    }
    return timeline, segments, remapped_words


def _fmt_srt_time(seconds: float) -> str:
    ms_total = max(0, int(round(seconds * 1000)))
    hrs, rem = divmod(ms_total, 3_600_000)
    mins, rem = divmod(rem, 60_000)
    secs, ms = divmod(rem, 1000)
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{ms:03d}"


def _fmt_ass_time(seconds: float) -> str:
    cs_total = max(0, int(round(seconds * 100)))
    hrs, rem = divmod(cs_total, 360_000)
    mins, rem = divmod(rem, 6000)
    secs, cs = divmod(rem, 100)
    return f"{hrs:d}:{mins:02d}:{secs:02d}.{cs:02d}"


def _hex_to_ass_bgr(hex_color: str) -> str:
    cleaned = hex_color.lstrip("#")
    if len(cleaned) != 6:
        return "&H00FFFFFF"
    rr, gg, bb = cleaned[0:2], cleaned[2:4], cleaned[4:6]
    return f"&H00{bb}{gg}{rr}".upper()


def export_srt(captions: list[dict[str, Any]], output_path: Path) -> str:
    """Write standard SubRip (``.srt``) subtitle file from caption chunks."""
    lines: list[str] = []
    for idx, cap in enumerate(captions, start=1):
        lines.append(str(idx))
        lines.append(f"{_fmt_srt_time(cap['start'])} --> {_fmt_srt_time(cap['end'])}")
        lines.append(str(cap["text"]))
        lines.append("")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines), encoding="utf-8")
    return str(output_path)


def export_ass(
    captions: list[dict[str, Any]],
    output_path: Path,
    aspect: str = "16:9",
    caption_preset: str = "hormozi-bold",
) -> str:
    """Write styled Advanced SubStation Alpha (``.ass``) kinetic subtitles with word highlights."""
    profile = SAFE_ZONE_PROFILES.get(aspect, SAFE_ZONE_PROFILES["16:9"])
    preset = CAPTION_PRESETS.get(caption_preset, CAPTION_PRESETS["hormozi-bold"])

    width = int(profile["width"])
    height = int(profile["height"])
    font_size = int(preset["font_size_9x16"] if aspect == "9:16" else preset["font_size_16x9"])
    primary_bgr = _hex_to_ass_bgr(str(preset["primary_hex"]))
    highlight_bgr = _hex_to_ass_bgr(str(preset["highlight_hex"]))
    outline_bgr = _hex_to_ass_bgr(str(preset["outline_hex"]))
    bold_flag = -1 if preset["bold"] else 0
    outline_px = int(preset["outline_px"])

    # Anchor vertically strictly inside safe canvas (above 380px Reels chrome / 108px YouTube bar)
    margin_l = int(profile["margins"]["left"]) + 20
    margin_r = int(profile["margins"]["right"]) + 20
    margin_v = 480 if aspect == "9:16" else 155

    header = [
        "[Script Info]",
        "Title: FrameCraft Kinetic Captions",
        "ScriptType: v4.00+",
        f"PlayResX: {width}",
        f"PlayResY: {height}",
        "WrapStyle: 2",
        "ScaledBorderAndShadow: yes",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, "
        "BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, "
        "BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        f"Style: Default,{preset['font_family']},{font_size},{primary_bgr},{highlight_bgr},"
        f"{outline_bgr},&H80050505,{bold_flag},0,0,0,100,100,0,0,1,{outline_px},2,2,"
        f"{margin_l},{margin_r},{margin_v},1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]

    events: list[str] = []
    for cap in captions:
        words = cap.get("words") or []
        if not words:
            events.append(
                f"Dialogue: 0,{_fmt_ass_time(cap['start'])},{_fmt_ass_time(cap['end'])},"
                f"Default,,0,0,0,,{cap['text']}"
            )
            continue
        # Emit per-word active highlight slices for kinetic emphasis
        for active_idx, active_w in enumerate(words):
            w_start = float(active_w["start"])
            w_end = float(active_w["end"])
            if active_idx + 1 < len(words):
                w_end = max(w_end, float(words[active_idx + 1]["start"]))
            rendered_tokens: list[str] = []
            for j, tok in enumerate(words):
                label = str(tok["word"]).upper() if preset["uppercase"] else str(tok["word"])
                if j == active_idx:
                    rendered_tokens.append(f"{{\\c{highlight_bgr}&\\fscx108\\fscy108}}{label}{{\\r}}")
                else:
                    rendered_tokens.append(label)
            line_text = " ".join(rendered_tokens)
            events.append(
                f"Dialogue: 0,{_fmt_ass_time(w_start)},{_fmt_ass_time(w_end)},Default,,0,0,0,,{line_text}"
            )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(header + events) + "\n", encoding="utf-8")
    return str(output_path)


def export_youtube_chapters(timeline_otio: dict[str, Any], output_path: Path) -> str:
    """Export YouTube timestamp chapter markers derived from V1 A-Roll clips."""
    tracks = timeline_otio.get("tracks", {}).get("children", [])
    v1 = next((t for t in tracks if t.get("name") == "V1 A-Roll"), {})
    lines: list[str] = []
    for clip in v1.get("children", []):
        meta = clip.get("metadata", {}).get("framecraft", {})
        t_start = int(round(float(meta.get("timeline_start", 0.0))))
        mins, secs = divmod(t_start, 60)
        label = str(clip.get("name", "Chapter")).replace("ARoll_", "").replace("_", " ")
        lines.append(f"{mins:02d}:{secs:02d} {label}")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return str(output_path)


def save_timeline_otio(timeline_otio: dict[str, Any], output_path: Path) -> str:
    """Persist ``timeline.otio.json`` cleanly formatted."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(timeline_otio, indent=2), encoding="utf-8")
    return str(output_path)
