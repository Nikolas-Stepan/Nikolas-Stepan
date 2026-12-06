import copy
import json
from pathlib import Path
import sys
import unittest
import xml.etree.ElementTree as ET
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from render_scoreboard import markdown, svg
from issue_lab import parse_demo, within_limit


class ScoreboardTests(unittest.TestCase):
    def test_failure_is_visible_in_both_formats(self):
        report = {"passed": False, "checkedAt": "2026-12-06T16:00:00Z", "lastSuccess": "2026-12-05T16:00:00Z", "source": {"repository": "plumbnote/plumbcheck", "commit": "a" * 40, "version": "1.3.2"}, "results": [{"label": "Fixture <test>", "actual": "FAIL", "passed": False}]}
        self.assertIn("Current run failed", markdown(report))
        self.assertIn("Last successful check", markdown(report))
        self.assertIn("FAIL", svg(report))
        ET.fromstring(svg(report))
        report["passed"] = True
        report["results"][0]["passed"] = True
        self.assertNotIn("Current run failed", markdown(report))

    def test_lab_rejects_freeform_and_command_injection(self):
        self.assertEqual(parse_demo("### Demo\r\n\r\nforbidden-delete\r\n"), "forbidden-delete")
        for value in [None, "### Demo\n\n$(curl bad)", "### Demo\n\nallowed-lookup\nextra", "x" * 3000, "### Demo\n\nconstructor"]:
            self.assertIsNone(parse_demo(value))

    def test_lab_daily_limit(self):
        issue = {"title": "plumbcheck: demo", "user": {"login": "visitor"}}
        self.assertTrue(within_limit([issue] * 3, "visitor"))
        self.assertFalse(within_limit([issue] * 4, "visitor"))
        self.assertFalse(within_limit([issue] * 21, "another"))
