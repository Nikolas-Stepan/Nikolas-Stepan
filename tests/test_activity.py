from datetime import datetime, timezone
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from update_activity import USER_ID, summarise, render_markdown, render_collaboration, replace_section, combine_week, cache_event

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

    def test_cap_notice_and_native_tables(self):
        summary = summarise([event(str(i)) for i in range(300)], NOW)
        self.assertTrue(summary["limited"])
        self.assertIn("partial", render_markdown(summary))
        text = render_markdown(summarise([], NOW))
        self.assertIn("| Pushes | PRs opened |", text)
        self.assertIn("| Saturday", text)
        self.assertNotIn("| Sunday", text)
        self.assertNotIn("<img", text)

    def test_midweek_does_not_include_previous_week(self):
        wednesday = datetime(2026, 12, 9, 12, tzinfo=timezone.utc)
        summary = summarise([event("previous", created_at="2026-12-05T12:00:00Z"), event("monday", created_at="2026-12-07T08:00:00Z")], wednesday)
        self.assertEqual(summary["first_day"].isoformat(), "2026-12-07")
        self.assertEqual(summary["counts"]["pushes"], 1)
        self.assertIn("| Thursday · 10 Dec | —", render_markdown(summary))

    def test_sunday_is_excluded_but_saturday_is_preserved(self):
        summary = summarise([event("sat", created_at="2026-12-05T22:59:59Z"), event("sun", created_at="2026-12-05T23:00:00Z")], NOW)
        self.assertEqual(summary["counts"]["pushes"], 1)
        self.assertEqual(summary["last_day"].isoformat(), "2026-12-05")

    def test_monday_midnight_resets_the_week(self):
        monday_midnight = datetime(2026, 12, 6, 23, tzinfo=timezone.utc)
        summary = summarise([event("sat"), event("new", created_at="2026-12-06T23:00:00Z")], monday_midnight)
        self.assertEqual(summary["first_day"].isoformat(), "2026-12-07")
        self.assertEqual([e["id"] for e in summary["events"]], ["new"])

    def test_week_cache_retains_observed_events_and_resets(self):
        first = summarise([event("saved")], NOW)
        cached = {"week_start": "2026-11-30", "events": [cache_event(e) for e in first["events"]]}
        same_week = combine_week([event("fresh")], cached, NOW)
        self.assertEqual(same_week["counts"]["pushes"], 2)
        next_week = combine_week([], cached, datetime(2026, 12, 7, 12, tzinfo=timezone.utc))
        self.assertEqual(next_week["counts"]["pushes"], 0)

    def test_collaboration_uses_external_prs_and_reviews_only(self):
        events = [event("own", type="PullRequestEvent", payload={"action": "opened"}), event("outside", type="PullRequestEvent", repo={"name": "external/project"}, payload={"action": "opened", "number": 5}), event("private", type="PullRequestEvent", public=False, repo={"name": "client/private"})]
        text = render_collaboration(summarise(events, NOW))
        self.assertIn("external/project", text)
        self.assertNotIn("plumbnote/plumbcheck", text)
        self.assertNotIn("client/private", text)

    def test_only_marked_section_is_replaced(self):
        original = "Keep intro\n<!-- ACTIVITY:START -->old<!-- ACTIVITY:END -->\nKeep footer"
        result = replace_section(original, "new")
        self.assertTrue(result.startswith("Keep intro\n"))
        self.assertTrue(result.endswith("\nKeep footer"))
        with self.assertRaises(ValueError):
            replace_section("no markers", "new")

    def test_search_and_feed_pr_overlap_count_once(self):
        opened = event("feed", type="PullRequestEvent", payload={"action": "opened", "number": 7})
        search = event("search:7", type="PullRequestEvent", payload={"action": "opened", "pull_request": {"number": 7, "title": "Full title"}})
        merged = event("merged", type="PullRequestEvent", payload={"action": "closed", "pull_request": {"number": 7, "merged": True}})
        summary = summarise([search, opened, merged], NOW)
        self.assertEqual(summary["counts"]["opened"], 1)
        self.assertEqual(summary["counts"]["merged"], 1)

    def test_third_party_pushes_removed_and_external_prs_not_repeated(self):
        push = event("fork", repo={"name": "someone/plumbcheck"})
        pr = event("upstream", type="PullRequestEvent", repo={"name": "external/project"}, payload={"action": "opened", "number": 8})
        summary = summarise([push, pr], NOW)
        self.assertEqual(summary["counts"]["pushes"], 0)
        self.assertNotIn("someone/plumbcheck", render_markdown(summary))
        self.assertNotIn("external/project", render_markdown(summary))
        self.assertIn("external/project", render_collaboration(summary))

    def test_campaign_fork_pushes_are_not_featured(self):
        summary = summarise([event("own-fork", repo={"name": "Nikolas-Stepan/awesome-example"}), event("original")], NOW)
        summary["original_repos"] = {"plumbnote/plumbcheck"}
        text = render_markdown(summary)
        self.assertNotIn("awesome-example", text)
        self.assertIn("plumbnote/plumbcheck", text)


if __name__ == "__main__":
    unittest.main()
