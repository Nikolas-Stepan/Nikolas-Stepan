from datetime import datetime, timezone
from pathlib import Path
import sys
import unittest
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from update_activity import USER_ID, summarise, render_markdown, render_svg, replace_section

NOW = datetime(2026, 12, 6, 12, tzinfo=timezone.utc)


def event(id="1", **changes):
    data = {"id": id, "public": True, "type": "PushEvent", "actor": {"id": USER_ID}, "repo": {"name": "plumbnote/plumbcheck"}, "created_at": "2026-12-05T12:00:00Z", "payload": {}}
    data.update(changes)
    return data


class ActivityTests(unittest.TestCase):
    def test_excludes_private_other_actor_self_and_future(self):
        events = [event(), event("private", public=False, repo={"name": "client/secret-project"}), event("other", actor={"id": 99}), event("self", repo={"name": "Nikolas-Stepan/Nikolas-Stepan"}), event("future", created_at="2027-01-01T00:00:00Z")]
        summary = summarise(events, NOW)
        self.assertEqual(len(summary["events"]), 1)
        self.assertNotIn("secret-project", render_markdown(summary))

    def test_calendar_boundary_uses_budapest_and_deduplicates(self):
        # Nov 29 23:00 UTC is Nov 30 00:00 in Budapest: first included instant.
        summary = summarise([event(), event(), event("edge", created_at="2026-11-29T23:00:00Z"), event("old", created_at="2026-11-29T22:59:59Z")], NOW)
        self.assertEqual(summary["counts"]["pushes"], 2)

    def test_closed_pr_is_not_a_merge_without_merged_flag(self):
        events = [event("a", type="PullRequestEvent", payload={"action": "closed", "pull_request": {"merged": False}}), event("b", type="PullRequestEvent", payload={"action": "closed", "pull_request": {"merged": True}}), event("c", type="PullRequestEvent", payload={"action": "opened"})]
        summary = summarise(events, NOW)
        self.assertEqual(summary["counts"]["merged"], 1)
        self.assertEqual(summary["counts"]["opened"], 1)

    def test_compact_merged_event_is_counted(self):
        compact = event(type="PullRequestEvent", payload={"action": "merged", "number": 85, "pull_request": {"head": {"ref": "docs/product-hunt-launch"}}})
        summary = summarise([compact], NOW)
        self.assertEqual(summary["counts"]["merged"], 1)
        text = render_markdown(summary)
        self.assertIn("docs/product-hunt-launch", text)
        self.assertIn("/pull/85", text)

    def test_renamed_account_and_untrusted_markdown(self):
        e = event(type="PullRequestEvent", repo={"name": "stepan4002/plumbcheck"}, payload={"action": "opened", "pull_request": {"number": 5, "title": "<img src=x> [click](javascript:bad) | test"}})
        text = render_markdown(summarise([e], NOW))
        self.assertIn("https://github.com/plumbnote/plumbcheck/pull/5", text)
        self.assertNotIn("<img", text)
        self.assertIn(r"\[click\]", text)

    def test_cap_notice_and_zero_activity_svg(self):
        summary = summarise([event(str(i)) for i in range(300)], NOW)
        self.assertTrue(summary["limited"])
        self.assertIn("partial", render_markdown(summary))
        ET.fromstring(render_svg(summarise([], NOW)))

    def test_only_marked_section_is_replaced(self):
        original = "Keep intro\n<!-- ACTIVITY:START -->old<!-- ACTIVITY:END -->\nKeep footer"
        result = replace_section(original, "new")
        self.assertTrue(result.startswith("Keep intro\n"))
        self.assertTrue(result.endswith("\nKeep footer"))
        with self.assertRaises(ValueError):
            replace_section("no markers", "new")


if __name__ == "__main__":
    unittest.main()
