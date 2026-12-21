"""Adobe After Effects ExtendScript (``.jsx``) and headless ``aerender`` exporter."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def build_aerender_command(
    project_path: str,
    comp_name: str,
    output_path: str,
    aerender_bin: str = "aerender",
) -> list[str]:
    """Construct a reproducible headless ``aerender`` CLI invocation."""
    return [
        aerender_bin,
        "-project",
        project_path,
        "-comp",
        comp_name,
        "-RStemplate",
        "Best Settings",
        "-OMtemplate",
        "H.264 - Match Render Settings - 15 Mbps",
        "-output",
        output_path,
    ]


def export_after_effects_jsx(
    motion_spec: dict[str, Any],
    output_path: Path,
    template_aep: str | None = None,
    output_render: str | None = None,
    aerender_bin: str = "aerender",
) -> dict[str, Any]:
    """Emit an executable After Effects ExtendScript (``.jsx``) driven by ``motion_spec.json``.

    Updates existing Essential Graphics / MOGRT text layers (``FRAMECRAFT_TITLE``,
    ``FRAMECRAFT_SUBTITLE``, ``FRAMECRAFT_STAT``, ``FRAMECRAFT_CAPTION``) or creates a
    new composition with keyframes, Obsidian accent bars, and progress bar expressions.
    """
    canvas = motion_spec["canvas"]
    aspect_tag = str(canvas["aspect"]).replace(":", "x")
    comp_name = f"FrameCraft_{aspect_tag}"
    width = int(canvas["width"])
    height = int(canvas["height"])
    fps = float(canvas["fps"])
    duration_s = float(canvas["duration_s"])

    lower_third = next(
        (o for o in motion_spec.get("overlays", []) if o.get("type") == "lower_third"),
        {"params": {"title": motion_spec.get("title", "FrameCraft"), "subtitle": ""}},
    )
    stat_ov = next(
        (o for o in motion_spec.get("overlays", []) if o.get("type") == "glass_stat_callout"),
        {"params": {"label": "LOCAL VRAM", "value": "24 GB"}},
    )
    captions = motion_spec.get("captions", [])

    embedded_payload = {
        "comp_name": comp_name,
        "width": width,
        "height": height,
        "fps": fps,
        "duration_s": duration_s,
        "title": lower_third.get("params", {}).get("title", "FrameCraft Studio"),
        "subtitle": lower_third.get("params", {}).get("subtitle", "Local RTX PRO 5000"),
        "stat_label": stat_ov.get("params", {}).get("label", "LOCAL VRAM"),
        "stat_value": stat_ov.get("params", {}).get("value", "24 GB"),
        "captions": [
            {"start": c["start"], "end": c["end"], "text": c["text"], "bbox": c["bbox"]}
            for c in captions
        ],
    }

    spec_json_literal = json.dumps(embedded_payload, indent=2)
    out = Path(output_path).expanduser().resolve()
    out.parent.mkdir(parents=True, exist_ok=True)

    receipt_path = str((out.parent / f"ae_receipt_{aspect_tag}.json").as_posix())
    project_file = template_aep or str((out.parent / f"{comp_name}.aep").as_posix())
    render_file = output_render or str((out.parent / f"{comp_name}_ae.mp4").as_posix())

    jsx_source = f"""/*
 * FrameCraft Auto-Generated After Effects ExtendScript
 * Target Composition: {comp_name} ({width}x{height} @ {fps} fps, {duration_s}s)
 * Generated 100% locally — zero cloud credits.
 */
(function framecraftApplyMotionSpec() {{
    var SPEC = {spec_json_literal};

    app.beginUndoGroup("FrameCraft Apply Motion Spec");
    try {{
        var proj = app.project || app.newProject();
        var comp = null;
        for (var i = 1; i <= proj.numItems; i++) {{
            if (proj.item(i) instanceof CompItem && proj.item(i).name === SPEC.comp_name) {{
                comp = proj.item(i);
                break;
            }}
        }}
        if (!comp) {{
            comp = proj.items.addComp(SPEC.comp_name, SPEC.width, SPEC.height, 1.0, SPEC.duration_s, SPEC.fps);
        }}

        function upsertTextLayer(layerName, initialText, posXY, fontSize, hexRGB) {{
            var lyr = comp.layer(layerName);
            if (!lyr) {{
                lyr = comp.layers.addText(initialText);
                lyr.name = layerName;
            }}
            var textProp = lyr.property("Source Text");
            var doc = textProp.value;
            doc.text = initialText;
            doc.fontSize = fontSize;
            doc.fillColor = hexRGB;
            textProp.setValue(doc);
            lyr.property("Position").setValue(posXY);
            return lyr;
        }}

        // 1. Update Lower Third & Essential Graphics / MOGRT controllers
        upsertTextLayer("FRAMECRAFT_TITLE", SPEC.title, [SPEC.width * 0.12, SPEC.height * 0.72], 44, [0.96, 0.96, 0.97]);
        upsertTextLayer("FRAMECRAFT_SUBTITLE", SPEC.subtitle, [SPEC.width * 0.12, SPEC.height * 0.76], 26, [0.65, 0.55, 0.98]);
        upsertTextLayer("FRAMECRAFT_STAT", SPEC.stat_label + ": " + SPEC.stat_value, [SPEC.width * 0.72, SPEC.height * 0.12], 32, [0.46, 0.73, 0.0]);

        // 2. Keyframe word-synced kinetic caption layer
        var capLayer = upsertTextLayer("FRAMECRAFT_CAPTION", "", [SPEC.width * 0.50, SPEC.height * 0.68], 58, [1.0, 1.0, 1.0]);
        var capProp = capLayer.property("Source Text");
        for (var c = 0; c < SPEC.captions.length; c++) {{
            var item = SPEC.captions[c];
            var capDoc = capProp.value;
            capDoc.text = item.text;
            capProp.setValueAtTime(item.start, capDoc);
        }}

        // 3. Add Violet Progress Bar solid with linear width expression
        var bar = comp.layer("FRAMECRAFT_PROGRESS_BAR");
        if (!bar) {{
            bar = comp.layers.addSolid([0.655, 0.545, 0.980], "FRAMECRAFT_PROGRESS_BAR", SPEC.width, 8, 1.0, SPEC.duration_s);
            bar.property("Anchor Point").setValue([0, 0]);
            bar.property("Position").setValue([0, 0]);
            bar.property("Scale").expression = "[linear(time, 0, thisComp.duration, 0, 100), 100]";
        }}

        // 4. Write bridge completion receipt
        var receipt = new File("{receipt_path}");
        if (receipt.open("w")) {{
            receipt.write('{{"status":"ok","comp":"' + SPEC.comp_name + '","captions":' + SPEC.captions.length + '}}');
            receipt.close();
        }}
    }} finally {{
        app.endUndoGroup();
    }}
}})();
"""
    out.write_text(jsx_source, encoding="utf-8")

    aerender_cmd = build_aerender_command(
        project_path=project_file,
        comp_name=comp_name,
        output_path=render_file,
        aerender_bin=aerender_bin,
    )
    return {
        "jsx_path": str(out),
        "comp_name": comp_name,
        "resolution": f"{width}x{height}",
        "caption_keyframes": len(captions),
        "layers_updated": [
            "FRAMECRAFT_TITLE",
            "FRAMECRAFT_SUBTITLE",
            "FRAMECRAFT_STAT",
            "FRAMECRAFT_CAPTION",
            "FRAMECRAFT_PROGRESS_BAR",
        ],
        "aerender_cmd": aerender_cmd,
    }
