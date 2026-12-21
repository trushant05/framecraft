"""Core smoke and safety-gate unit tests for FrameCraft."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from framecraft.core import execute_workflow, get_status, list_skills_result


class TestSmoke(unittest.TestCase):
    """End-to-end smoke checks covering sim status, skills discovery, and hardware gates."""

    def test_sim_status_ok(self) -> None:
        res = get_status(mode="sim")
        self.assertEqual(res.status, "ok")
        self.assertEqual(res.mode, "sim")
        self.assertTrue(res.metrics["ffmpeg_available"])
        self.assertEqual(res.metrics["cloud_credits_used"], 0)

    def test_list_skills_discovers_six_skills(self) -> None:
        res = list_skills_result()
        self.assertEqual(res.status, "ok")
        slugs = {s["slug"] for s in res.metrics["skills"]}
        expected = {
            "framecraft",
            "editorial-director",
            "kinetic-typography",
            "motion-graphics",
            "color-and-sound",
            "adobe-bridge",
        }
        self.assertTrue(expected.issubset(slugs))

    def test_hardware_requires_confirm(self) -> None:
        res = execute_workflow(mode="hardware", confirm=False)
        self.assertEqual(res.status, "blocked")
        self.assertEqual(res.metrics["safety_gate"], "active")

    def test_sim_end_to_end_run(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            res = execute_workflow(mode="sim", backend="open", output_dir=Path(tmp))
            self.assertEqual(res.status, "ok")
            self.assertTrue(res.metrics["safe_zones_16x9"])
            self.assertTrue(res.metrics["safe_zones_9x16"])
            self.assertTrue(Path(res.metrics["render_16x9_mp4"]).exists())
            self.assertTrue(Path(res.metrics["render_9x16_mp4"]).exists())
            self.assertTrue(Path(res.metrics["premiere_xml"]).exists())
            self.assertTrue(Path(res.metrics["after_effects_jsx"]).exists())


if __name__ == "__main__":
    unittest.main()
