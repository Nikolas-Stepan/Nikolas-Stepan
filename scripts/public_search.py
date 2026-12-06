"""Supplement the capped event feed with explicitly public PR/review searches."""
import json
import os
from datetime import datetime, time, timedelta, timezone
from urllib.parse import urlencode
from urllib.request import Request, urlopen

USER = "Nikolas-Stepan"
USER_ID = 59897014


def get(path, params=None):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "Nikolas-profile"}
    if os.environ.get("GH_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
    url = "https://api.github.com/" + path
    if params:
        url += "?" + urlencode(params)
    with urlopen(Request(url, headers=headers), timeout=30) as response:
        return json.load(response)


def supplement(now, tz):
    local = now.astimezone(tz)
    first = local.date() - timedelta(days=local.weekday())
    start = datetime.combine(first, time.min, tzinfo=tz)
    end = min(now, datetime.combine(first + timedelta(days=6), time.min, tzinfo=tz))
    dates = f"{start.astimezone(timezone.utc):%Y-%m-%dT%H:%M:%SZ}..{end.astimezone(timezone.utc):%Y-%m-%dT%H:%M:%SZ}"
    result, limited, original_repos = [], False, set()
    for action, qualifier in [("opened", "created"), ("merged", "merged"), ("reviewed", "updated")]:
        who = f"reviewed-by:{USER}" if action == "reviewed" else f"author:{USER}"
        window = f">={start.astimezone(timezone.utc):%Y-%m-%dT%H:%M:%SZ}" if action == "reviewed" else dates
        query = f"is:pr is:public {who} {qualifier}:{window}"
        for page in range(1, 11):
            data = get("search/issues", {"q": query, "per_page": 100, "page": page})
            limited |= data.get("incomplete_results", False) or data.get("total_count", 0) > 1000
            for item in data.get("items", []):
                # Construct links only from a GitHub repository API URL, never user text.
                prefix = "https://api.github.com/repos/"
                if not item.get("repository_url", "").startswith(prefix):
                    continue
                repo = item["repository_url"][len(prefix):]
                number = item["number"]
                base = {"public": True, "actor": {"id": USER_ID}, "repo": {"name": repo}}
                if action == "reviewed":
                    # Search identifies candidate PRs; actual submitted review times count.
                    for review_page in range(1, 11):
                        reviews = get(f"repos/{repo}/pulls/{number}/reviews", {"per_page": 100, "page": review_page})
                        for review in reviews:
                            stamp = review.get("submitted_at")
                            if review.get("user", {}).get("id") == USER_ID and stamp and start <= datetime.fromisoformat(stamp.replace("Z", "+00:00")) < end:
                                result.append({**base, "id": f"review:{review['id']}", "type": "PullRequestReviewEvent", "created_at": stamp, "payload": {"action": "submitted", "number": number, "review_id": review["id"]}})
                        if len(reviews) < 100:
                            break
                        if review_page == 10:
                            limited = True
                else:
                    stamp = item["created_at"] if action == "opened" else item.get("pull_request", {}).get("merged_at")
                    if stamp:
                        result.append({**base, "id": f"search:{repo}:{number}:{action}", "type": "PullRequestEvent", "created_at": stamp, "payload": {"action": action, "number": number, "pull_request": {"number": number, "title": item["title"], "merged": action == "merged"}}})
            if len(data.get("items", [])) < 100:
                break
    # Releases are queried only from known public repositories owned by this user/org.
    for owner in [USER, "plumbnote"]:
        repos = get(f"users/{owner}/repos", {"type": "owner", "per_page": 100}) if owner == USER else get(f"orgs/{owner}/repos", {"type": "public", "per_page": 100})
        limited |= len(repos) == 100
        for repo in repos:
            if repo.get("private") is not False or repo.get("fork") or repo.get("archived"):
                continue
            original_repos.add(repo["full_name"].lower())
            releases = get(f"repos/{repo['full_name']}/releases", {"per_page": 100})
            limited |= len(releases) == 100
            for release in releases:
                stamp = release.get("published_at")
                if not release.get("draft") and release.get("author", {}).get("id") == USER_ID and stamp:
                    result.append({"public": True, "actor": {"id": USER_ID}, "repo": {"name": repo["full_name"]}, "id": f"release:{release['id']}", "type": "ReleaseEvent", "created_at": stamp, "payload": {"action": "published", "release_id": release["id"]}})
    return result, limited, original_repos
