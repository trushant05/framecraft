"""Unit tests for ingest, OTIO IR, safe-zone validator, Adobe XML/JSX exporters, and Web Studio."""

from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET

from framecraft.core import (
    export_adobe_result,
    generate_sample_result,
    ingest_result,
    plan_edit_result,
    validate_safe_zones_result,
)
from framecraft.motion_spec import validate_safe_zones
from framecraft.timeline import compute_speech_segments, remap_words_to_timeline
from framecraft.webapp import dispatch_request


class TestFrameCraftModules(unittest.TestCase):
    """Focused verification of FrameCraft timeline IR, safe-zone math, exporters, and API."""

    def test_compute_speech_segments_trims_silences_and_remaps_words(self) -> None:
        silences = [
            {"start": 1.75, "end": 2.55, "duration": 0.80},
            {"start": 4.65, "end": 5.45, "duration": 0.80},
        ]
        segments = compute_speech_segments(duration_s=7.5, silences=silences, pad_s=0.10)
        self.assertEqual(len(segments), 3)
        self.assertLess(segments[-1]["timeline_end"], 7.0)

        words = [
            {"word": "Hook", "start": 0.2, "end": 0.5},
            {"word": "Proof", "start": 2.7, "end": 3.1},
            {"word": "Payoff", "start": 5.6, "end": 6.0},
        ]
        remapped = remap_words_to_timeline(words, segments)
        self.assertEqual(len(remapped), 3)
        self.assertLess(remapped[1]["start"], 2.7)
        self.assertLess(remapped[2]["start"], 5.6)

    def test_safe_zone_validator_catches_instagram_bottom_and_right_overlap(self) -> None:
        bad_spec = {
            "canvas": {"aspect": "9:16", "width": 1080, "height": 1920, "fps": 30, "duration_s": 5.0},
            "captions": [
                {
                    "id": "cap_bad_bottom",
                    "text": "BLOCKED BY REELS UI",
                    "start": 0.0,
                    "end": 1.0,
                    "bbox": {"x": 120, "y": 1600, "width": 700, "height": 120},
                }
            ],
            "overlays": [
                {
                    "id": "ov_bad_right",
                    "type": "glass_stat_callout",
                    "start": 0.0,
                    "end": 1.0,
                    "bbox": {"x": 700, "y": 400, "width": 320, "height": 90},
                }
            ],
        }
        report = validate_safe_zones(bad_spec, auto_fix=False)
        self.assertFalse(report["passed"])
        self.assertEqual(report["violation_count"], 2)
        issues_flat = [iss for v in report["violations"] for iss in v["issues"]]
        self.assertTrue(any("bottom_ui_chrome_overlap" in s for s in issues_flat))
        self.assertTrue(any("right_ui_rail_overlap" in s for s in issues_flat))

        fixed_report = validate_safe_zones(bad_spec, auto_fix=True)
        self.assertTrue(fixed_report["auto_fixed"])
        recheck = validate_safe_zones(fixed_report["fixed_spec"], auto_fix=False)
        self.assertTrue(recheck["passed"])
        self.assertEqual(recheck["violation_count"], 0)

    def test_premiere_xml_and_ae_jsx_export_and_dispatch_gate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            gen = generate_sample_result(output_dir=work)
            self.assertEqual(gen.status, "ok")

            ing = ingest_result(gen.metrics["media_path"], output_dir=work)
            self.assertEqual(ing.status, "ok")
            self.assertGreaterEqual(ing.metrics["silences_count"], 2)

            plan = plan_edit_result(ing.metrics["manifest_path"], output_dir=work, aspect="both")
            self.assertEqual(plan.status, "ok")

            # Verify valid OTIO JSON structure
            otio = json.loads((work / "timeline_16x9.otio.json").read_text(encoding="utf-8"))
            self.assertEqual(otio["OTIO_SCHEMA"], "Timeline.1")
            track_names = [t["name"] for t in otio["tracks"]["children"]]
            self.assertEqual(
                track_names,
                ["V1 A-Roll", "V2 B-Roll", "V3 Motion Graphics", "A1 Dialogue", "A2 Music"],
            )

            # Verify safe zones pass for both 16:9 and 9:16
            self.assertEqual(validate_safe_zones_result(work / "motion_spec_16x9.json").status, "ok")
            self.assertEqual(validate_safe_zones_result(work / "motion_spec_9x16.json").status, "ok")

            # Export Premiere XML + AE JSX
            exp = export_adobe_result(
                timeline_path=work / "timeline_16x9.otio.json",
                spec_path=work / "motion_spec_16x9.json",
                output_dir=work / "adobe",
            )
            self.assertEqual(exp.status, "ok")
            xml_text = Path(exp.metrics["premiere_xml"]).read_text(encoding="utf-8")
            self.assertIn('<xmeml version="4">', xml_text)
            # Strip DOCTYPE before parsing via ElementTree
            root = ET.fromstring(xml_text.split("<!DOCTYPE xmeml>\n", 1)[1])
            self.assertEqual(root.tag, "xmeml")
            self.assertGreaterEqual(len(root.findall(".//clipitem")), 2)

            jsx_text = Path(exp.metrics["after_effects_jsx"]).read_text(encoding="utf-8")
            self.assertIn("FRAMECRAFT_CAPTION", jsx_text)
            self.assertIn("FRAMECRAFT_PROGRESS_BAR", jsx_text)

            # Dispatch without --confirm must block
            blocked = export_adobe_result(
                timeline_path=work / "timeline_16x9.otio.json",
                spec_path=work / "motion_spec_16x9.json",
                output_dir=work / "adobe",
                dispatch=True,
                confirm=False,
            )
            self.assertEqual(blocked.status, "blocked")

    def test_studio_web_server_serves_obsidian_ui_and_api(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            status, ctype, body = dispatch_request("GET", "/", ws)
            html = body.decode("utf-8")
            self.assertEqual(status, 200)
            self.assertIn("text/html", ctype)
            self.assertIn("FrameCraft Studio", html)
            self.assertIn("Safe-Zone Overlay", html)
            self.assertNotIn("https://cdn", html)

            status, _, body = dispatch_request("GET", "/api/skills", ws)
            self.assertEqual(status, 200)
            payload = json.loads(body.decode("utf-8"))
            self.assertGreaterEqual(len(payload["skills"]), 6)

            status, _, body = dispatch_request("GET", "/api/adobe/queue", ws)
            self.assertEqual(status, 200)
            q_payload = json.loads(body.decode("utf-8"))
            self.assertEqual(q_payload["schema_version"], "framecraft.adobe_queue.v1")

            # Exercise full POST /api/plan -> /api/validate -> /api/export-adobe endpoints
            status, _, body = dispatch_request("POST", "/api/plan", ws, {"caption_preset": "tech-minimal"})
            self.assertEqual(status, 200)
            self.assertEqual(json.loads(body.decode("utf-8"))["status"], "ok")

            status, _, body = dispatch_request("POST", "/api/validate", ws, {"aspect": "9:16"})
            self.assertEqual(status, 200)
            self.assertTrue(json.loads(body.decode("utf-8"))["metrics"]["passed"])

            status, _, body = dispatch_request("POST", "/api/export-adobe", ws, {"aspect": "16:9"})
            self.assertEqual(status, 200)
            self.assertEqual(json.loads(body.decode("utf-8"))["status"], "ok")


if __name__ == "__main__":
    unittest.main()
