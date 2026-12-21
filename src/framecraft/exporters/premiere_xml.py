"""Adobe Premiere Pro Final Cut Pro 7 XML (``xmeml version="4"``) exporter."""

from __future__ import annotations

from pathlib import Path
from typing import Any
from urllib.parse import quote
import xml.etree.ElementTree as ET


def _file_url(path_str: str) -> str:
    """Convert a local filesystem path into a Premiere-compatible ``file://localhost/...`` URL."""
    resolved = Path(path_str).expanduser().resolve()
    posix = resolved.as_posix()
    if not posix.startswith("/"):
        posix = "/" + posix
    return "file://localhost" + quote(posix)


def _frames(seconds: float, fps: int) -> int:
    return max(0, int(round(float(seconds) * fps)))


def _add_rate(parent: ET.Element, fps: int) -> None:
    rate = ET.SubElement(parent, "rate")
    ET.SubElement(rate, "timebase").text = str(fps)
    ET.SubElement(rate, "ntsc").text = "FALSE"


def _indent(elem: ET.Element, level: int = 0) -> None:
    """Pretty-print an XML tree cleanly across Python 3.10+."""
    ET.indent(elem, space="  ", level=level)


def export_premiere_xml(
    timeline_otio: dict[str, Any],
    motion_spec: dict[str, Any],
    output_path: Path,
) -> dict[str, Any]:
    """Generate a valid, importable Adobe Premiere Pro FCP7 XML (``xmeml v4``) sequence.

    Encodes sequence resolution, frame rate, V1 A-Roll trimmed clips, A1 Dialogue,
    optional A2 Music bed, and color-coded narrative + motion-graphics markers.
    """
    canvas = motion_spec["canvas"]
    fps = max(1, int(round(float(canvas.get("fps", 30.0)))))
    width = int(canvas["width"])
    height = int(canvas["height"])
    total_frames = max(1, _frames(float(canvas["duration_s"]), fps))
    seq_name = str(timeline_otio.get("name") or motion_spec.get("title") or "FrameCraft Sequence")
    source_media = str(motion_spec["source_media"])
    music_path = motion_spec.get("music_path")
    cuts = motion_spec.get("cuts", [])
    overlays = motion_spec.get("overlays", [])

    raw_dur_s = float(
        timeline_otio.get("metadata", {})
        .get("framecraft", {})
        .get("raw_duration_s", canvas["duration_s"])
    )
    raw_frames = max(total_frames, _frames(raw_dur_s, fps))

    xmeml = ET.Element("xmeml", version="4")
    sequence = ET.SubElement(xmeml, "sequence", id="framecraft-seq-1")
    ET.SubElement(sequence, "name").text = seq_name
    ET.SubElement(sequence, "duration").text = str(total_frames)
    _add_rate(sequence, fps)

    timecode = ET.SubElement(sequence, "timecode")
    _add_rate(timecode, fps)
    ET.SubElement(timecode, "string").text = "00:00:00:00"
    ET.SubElement(timecode, "frame").text = "0"
    ET.SubElement(timecode, "displayformat").text = "NDF"

    # Sequence-level markers for editorial beats and motion-graphics cues
    marker_count = 0
    for idx, cut in enumerate(cuts, start=1):
        mk = ET.SubElement(sequence, "marker")
        ET.SubElement(mk, "name").text = f"Cut {idx}: {cut['id']}"
        ET.SubElement(mk, "comment").text = (
            f"Trimmed speech segment src=[{cut['source_start']}s..{cut['source_end']}s]"
        )
        ET.SubElement(mk, "in").text = str(_frames(cut["timeline_start"], fps))
        ET.SubElement(mk, "out").text = "-1"
        marker_count += 1

    for ov in overlays:
        mk = ET.SubElement(sequence, "marker")
        ET.SubElement(mk, "name").text = f"MG: {ov['type']} ({ov['id']})"
        ET.SubElement(mk, "comment").text = f"FrameCraft motion overlay [{ov['start']}s..{ov['end']}s]"
        ET.SubElement(mk, "in").text = str(_frames(ov["start"], fps))
        ET.SubElement(mk, "out").text = str(_frames(ov["end"], fps))
        marker_count += 1

    media = ET.SubElement(sequence, "media")

    # Video tracks
    video = ET.SubElement(media, "video")
    vfmt = ET.SubElement(video, "format")
    vsc = ET.SubElement(vfmt, "samplecharacteristics")
    _add_rate(vsc, fps)
    ET.SubElement(vsc, "width").text = str(width)
    ET.SubElement(vsc, "height").text = str(height)
    ET.SubElement(vsc, "anamorphic").text = "FALSE"
    ET.SubElement(vsc, "pixelaspectratio").text = "square"
    ET.SubElement(vsc, "fielddominance").text = "none"

    v1_track = ET.SubElement(video, "track")
    ET.SubElement(v1_track, "enabled").text = "TRUE"
    ET.SubElement(v1_track, "locked").text = "FALSE"

    file_defined = False
    for idx, cut in enumerate(cuts, start=1):
        clip = ET.SubElement(v1_track, "clipitem", id=f"v1-clip-{idx}")
        ET.SubElement(clip, "name").text = f"ARoll_{cut['id']}"
        ET.SubElement(clip, "duration").text = str(raw_frames)
        _add_rate(clip, fps)
        ET.SubElement(clip, "start").text = str(_frames(cut["timeline_start"], fps))
        ET.SubElement(clip, "end").text = str(_frames(cut["timeline_end"], fps))
        ET.SubElement(clip, "in").text = str(_frames(cut["source_start"], fps))
        ET.SubElement(clip, "out").text = str(_frames(cut["source_end"], fps))

        file_elem = ET.SubElement(clip, "file", id="source-aroll-1")
        if not file_defined:
            ET.SubElement(file_elem, "name").text = Path(source_media).name
            ET.SubElement(file_elem, "pathurl").text = _file_url(source_media)
            _add_rate(file_elem, fps)
            ET.SubElement(file_elem, "duration").text = str(raw_frames)
            fmedia = ET.SubElement(file_elem, "media")
            fv = ET.SubElement(fmedia, "video")
            fvsc = ET.SubElement(fv, "samplecharacteristics")
            ET.SubElement(fvsc, "width").text = str(width)
            ET.SubElement(fvsc, "height").text = str(height)
            fa = ET.SubElement(fmedia, "audio")
            fasc = ET.SubElement(fa, "samplecharacteristics")
            ET.SubElement(fasc, "depth").text = "16"
            ET.SubElement(fasc, "samplerate").text = "48000"
            file_defined = True

    # Audio tracks (A1 Dialogue + optional A2 Music)
    audio = ET.SubElement(media, "audio")
    afmt = ET.SubElement(audio, "format")
    asc = ET.SubElement(afmt, "samplecharacteristics")
    ET.SubElement(asc, "depth").text = "16"
    ET.SubElement(asc, "samplerate").text = "48000"

    a1_track = ET.SubElement(audio, "track")
    ET.SubElement(a1_track, "enabled").text = "TRUE"
    ET.SubElement(a1_track, "locked").text = "FALSE"
    for idx, cut in enumerate(cuts, start=1):
        aclip = ET.SubElement(a1_track, "clipitem", id=f"a1-clip-{idx}")
        ET.SubElement(aclip, "name").text = f"Dialogue_{cut['id']}"
        ET.SubElement(aclip, "duration").text = str(raw_frames)
        _add_rate(aclip, fps)
        ET.SubElement(aclip, "start").text = str(_frames(cut["timeline_start"], fps))
        ET.SubElement(aclip, "end").text = str(_frames(cut["timeline_end"], fps))
        ET.SubElement(aclip, "in").text = str(_frames(cut["source_start"], fps))
        ET.SubElement(aclip, "out").text = str(_frames(cut["source_end"], fps))
        ET.SubElement(aclip, "file", id="source-aroll-1")

    track_count = 2
    if music_path:
        a2_track = ET.SubElement(audio, "track")
        ET.SubElement(a2_track, "enabled").text = "TRUE"
        ET.SubElement(a2_track, "locked").text = "FALSE"
        mclip = ET.SubElement(a2_track, "clipitem", id="a2-music-1")
        ET.SubElement(mclip, "name").text = "MusicBed_SidechainDucked"
        ET.SubElement(mclip, "duration").text = str(total_frames)
        _add_rate(mclip, fps)
        ET.SubElement(mclip, "start").text = "0"
        ET.SubElement(mclip, "end").text = str(total_frames)
        ET.SubElement(mclip, "in").text = "0"
        ET.SubElement(mclip, "out").text = str(total_frames)
        mfile = ET.SubElement(mclip, "file", id="source-music-1")
        ET.SubElement(mfile, "name").text = Path(str(music_path)).name
        ET.SubElement(mfile, "pathurl").text = _file_url(str(music_path))
        _add_rate(mfile, fps)
        ET.SubElement(mfile, "duration").text = str(total_frames)
        track_count += 1

    _indent(xmeml)
    xml_body = ET.tostring(xmeml, encoding="unicode")
    full_xml = '<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE xmeml>\n' + xml_body + "\n"

    # Self-verify well-formed XML
    ET.fromstring(xml_body)

    out = Path(output_path).expanduser().resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(full_xml, encoding="utf-8")

    return {
        "xml_path": str(out),
        "sequence_name": seq_name,
        "fps": fps,
        "resolution": f"{width}x{height}",
        "duration_frames": total_frames,
        "clip_count": len(cuts),
        "marker_count": marker_count,
        "track_count": track_count,
    }
