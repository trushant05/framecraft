/*
 * FrameCraft — Standalone After Effects ExtendScript Runner
 * Reads a FrameCraft `motion_spec_*.json` file and updates composition text layers,
 * Essential Graphics / MOGRT properties, kinetic captions, and violet progress bars.
 *
 * Usage:
 *   File -> Scripts -> Run Script File... -> adobe/after-effects/apply_motion_spec.jsx
 *   (or set environment variable FRAMECRAFT_SPEC_PATH before invoking After Effects).
 */
(function framecraftRunStandalone() {
    var envPath = $.getenv("FRAMECRAFT_SPEC_PATH");
    var specFile = envPath ? new File(envPath) : File.openDialog("Select FrameCraft motion_spec.json", "*.json");
    if (!specFile || !specFile.exists) {
        alert("FrameCraft: No motion_spec.json selected.");
        return;
    }

    specFile.open("r");
    var raw = specFile.read();
    specFile.close();
    var spec = eval("(" + raw + ")"); // ExtendScript ES3-compatible JSON parse

    var canvas = spec.canvas;
    var compName = "FrameCraft_" + canvas.aspect.replace(":", "x");
    app.beginUndoGroup("FrameCraft Apply motion_spec.json");
    try {
        var proj = app.project || app.newProject();
        var comp = null;
        for (var i = 1; i <= proj.numItems; i++) {
            if (proj.item(i) instanceof CompItem && proj.item(i).name === compName) {
                comp = proj.item(i);
                break;
            }
        }
        if (!comp) {
            comp = proj.items.addComp(compName, canvas.width, canvas.height, 1.0, canvas.duration_s, canvas.fps);
        }

        function setText(name, textVal, xy, size, rgb) {
            var layer = comp.layer(name);
            if (!layer) {
                layer = comp.layers.addText(textVal);
                layer.name = name;
            }
            var prop = layer.property("Source Text");
            var doc = prop.value;
            doc.text = textVal;
            doc.fontSize = size;
            doc.fillColor = rgb;
            prop.setValue(doc);
            layer.property("Position").setValue(xy);
            return layer;
        }

        var overlays = spec.overlays || [];
        for (var o = 0; o < overlays.length; o++) {
            var ov = overlays[o];
            if (ov.type === "lower_third") {
                setText("FRAMECRAFT_TITLE", ov.params.title, [ov.bbox.x + 24, ov.bbox.y + 42], 42, [0.96, 0.96, 0.97]);
                setText("FRAMECRAFT_SUBTITLE", ov.params.subtitle, [ov.bbox.x + 24, ov.bbox.y + 86], 24, [0.655, 0.545, 0.980]);
            } else if (ov.type === "glass_stat_callout") {
                setText("FRAMECRAFT_STAT", ov.params.label + "  " + ov.params.value, [ov.bbox.x + 20, ov.bbox.y + 56], 30, [0.463, 0.725, 0.0]);
            }
        }

        var captions = spec.captions || [];
        var capLayer = setText("FRAMECRAFT_CAPTION", "", [canvas.width * 0.5, canvas.height * 0.68], 56, [1.0, 1.0, 1.0]);
        var capProp = capLayer.property("Source Text");
        for (var c = 0; c < captions.length; c++) {
            var cap = captions[c];
            var doc = capProp.value;
            doc.text = cap.text;
            capProp.setValueAtTime(cap.start, doc);
        }
    } finally {
        app.endUndoGroup();
    }
})();
