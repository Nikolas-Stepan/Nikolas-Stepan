from datetime import datetime, timezone
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
from zoneinfo import ZoneInfo
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from public_search import supplement, USER_ID


class PublicSearchTests(unittest.TestCase):
    def test_explicit_public_queries_review_dates_and_release_privacy(self):
        queries = []
        def fake(path, params=None):
            if path == "search/issues":
                queries.append(params["q"])
                return {"total_count": 1, "incomplete_results": False, "items": [{"repository_url": "https://api.github.com/repos/public/project", "number": 7, "title": "A PR", "created_at": "2026-12-01T10:00:00Z", "pull_request": {"merged_at": "2026-12-05T10:00:00Z"}}]}
            if path.endswith("/reviews"):
                return [{"id": 1, "user": {"id": USER_ID}, "submitted_at": "2026-12-05T10:00:00Z"}, {"id": 2, "user": {"id": USER_ID}, "submitted_at": "2026-12-06T10:00:00Z"}, {"id": 3, "user": {"id": 99}, "submitted_at": "2026-12-05T10:00:00Z"}]
            if path.endswith("/repos"):
                return [{"private": True, "full_name": "secret/client"}, {"private": False, "fork": True, "full_name": "someone/fork"}]
            raise AssertionError(f"Unexpected request: {path}")
        with patch("public_search.get", side_effect=fake):
            records, limited, originals = supplement(datetime(2026, 12, 6, 12, tzinfo=timezone.utc), ZoneInfo("Europe/Budapest"))
        self.assertFalse(limited)
        self.assertEqual(originals, set())
        self.assertEqual(len(records), 3)
        self.assertEqual(len([r for r in records if r["type"] == "PullRequestReviewEvent"]), 1)
        self.assertTrue(all("is:public" in q for q in queries))
        self.assertTrue(all(r["public"] and r["actor"]["id"] == USER_ID for r in records))
