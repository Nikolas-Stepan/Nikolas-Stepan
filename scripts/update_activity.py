"""Refresh a public-only Monday–Saturday work log as native Markdown."""
from collections import Counter
from datetime import datetime, time, timedelta, timezone
from html import escape
import json
import os
from pathlib import Path
import re
import time as clock
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
USERNAME = "Nikolas-Stepan"
USER_ID = 59897014
TZ = ZoneInfo("Europe/Budapest")
START = "<!-- ACTIVITY:START -->"
END = "<!-- ACTIVITY:END -->"
COLLAB_START = "<!-- COLLABORATION:START -->"
COLLAB_END = "<!-- COLLABORATION:END -->"
PUBLIC_PLUMB_REPOS = {"plumbcheck", "plumbcode", "plumbgate", "plumbdoctor", "plumbscout", "plumbstudio", "plumbcenter"}
WORK_TYPES = {"PushEvent", "PullRequestEvent", "PullRequestReviewEvent", "PullRequestReviewCommentEvent", "IssuesEvent", "IssueCommentEvent", "ReleaseEvent"}


def parse_date(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def canonical_repo(name):
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", name):
        return None
    owner, repo = name.split("/")
    if owner.lower() == "stepan4002":
        owner = "plumbnote" if repo.lower() in PUBLIC_PLUMB_REPOS else USERNAME
    return f"{owner}/{repo}"


def fetch_events():
    events = []
    for page in range(1, 4):
        headers = {"Accept": "application/vnd.github+json", "User-Agent": "Nikolas-Stepan-profile", "X-GitHub-Api-Version": "2026-03-10"}
        if os.environ.get("GH_TOKEN"):
            headers["Authorization"] = f"Bearer {os.environ['GH_TOKEN']}"
        request = Request(f"https://api.github.com/users/{USERNAME}/events/public?per_page=100&page={page}", headers=headers)
        for attempt in range(3):
            try:
                with urlopen(request, timeout=30) as response:
                    batch = json.load(response)
                break
            except HTTPError as error:
                if attempt == 2 or (error.code not in {429, 500, 502, 503, 504}):
                    raise RuntimeError(f"GitHub public event request failed (HTTP {error.code}); keeping the previous board.") from None
                clock.sleep(2 ** attempt)
        if not isinstance(batch, list):
            raise RuntimeError("Unexpected GitHub event response; keeping the previous board.")
        events.extend(batch)
        if len(batch) < 100:
            break
    return events


def summarise(events, now):
    now = now.astimezone(TZ)
    first_day = now.date() - timedelta(days=now.weekday())
    start = datetime.combine(first_day, time.min, tzinfo=TZ)
    end = datetime.combine(first_day + timedelta(days=6), time.min, tzinfo=TZ)
    selected, seen = [], set()
    for event in events:
        if event.get("public") is not True or event.get("actor", {}).get("id") != USER_ID:
            continue
        if event.get("type") not in WORK_TYPES:
            continue
        repo = canonical_repo(event.get("repo", {}).get("name", ""))
        if not repo or repo.lower() in {f"{USERNAME}/{USERNAME}".lower(), f"{USERNAME}/stepan4002".lower()}:
            continue
        try:
            date = parse_date(event["created_at"])
        except (ValueError, KeyError, TypeError):
            continue
        if date.tzinfo is None or not (start <= date <= now and date < end) or not event.get("id"):
            continue
        payload = event.get("payload", {})
        number = payload.get("number") or payload.get("pull_request", {}).get("number")
        key = event["id"]
        if event["type"] == "PullRequestEvent" and number:
            key = (repo.lower(), number, "merged" if is_merged(payload) else payload.get("action"))
        elif event["type"] == "PullRequestReviewEvent" and number:
            key = (repo.lower(), number, event["type"], event["created_at"])
        elif event["type"] == "ReleaseEvent":
            key = (repo.lower(), event["type"], event["created_at"])
        # A push to somebody else's fork is not a personal shipping highlight.
        if event["type"] == "PushEvent" and repo.split("/")[0].lower() not in {USERNAME.lower(), "plumbnote"}:
            continue
        if key in seen:
            continue
        seen.add(key)
        selected.append({**event, "canonical_repo": repo, "date": date})
    selected.sort(key=lambda event: event["date"], reverse=True)
    counts = Counter()
    daily = Counter()
    for event in selected:
        kind, payload = event["type"], event.get("payload", {})
        daily[event["date"].astimezone(TZ).date()] += 1
        if kind == "PushEvent":
            counts["pushes"] += 1
        if kind == "PullRequestEvent" and payload.get("action") == "opened":
            counts["opened"] += 1
        if kind == "PullRequestEvent" and is_merged(payload):
            counts["merged"] += 1
    counts["repos"] = len({event["canonical_repo"] for event in selected})
    # The API window is capped. Be conservative if any returned event is in-window
    # and there is no evidence that the full working week fits in the feed.
    dates = []
    for event in events:
        try:
            date = parse_date(event["created_at"])
            if date.tzinfo is not None:
                dates.append(date)
        except (ValueError, KeyError, TypeError):
            pass
    limited = len(events) >= 300 and bool(dates) and min(dates) >= start
    return {"events": selected, "counts": counts, "daily": daily, "first_day": first_day, "last_day": first_day + timedelta(days=5), "now": now, "limited": limited}


def is_merged(payload):
    # Current compact public feeds use action=merged; older payloads use closed.
    return payload.get("action") == "merged" or (payload.get("action") == "closed" and payload.get("pull_request", {}).get("merged") is True)


def md_text(value):
    text = " ".join(str(value).split())[:110]
    text = escape(text, quote=False)
    return re.sub(r"([\\`*_\[\]|])", r"\\\1", text)


def event_line(event):
    repo = event["canonical_repo"]
    base = f"https://github.com/{repo}"
    payload = event.get("payload", {})
    label, url = f"Pushed work to **{repo}**", base
    kind = event["type"]
    if kind == "PullRequestEvent":
        pr = payload.get("pull_request", {})
        action = "Merged" if is_merged(payload) else payload.get("action", "Updated").capitalize()
        number = pr.get("number") or payload.get("number")
        label = f"{md_text(action)} PR in **{repo}**"
        if isinstance(number, int) and not isinstance(number, bool) and number > 0:
            url = f"{base}/pull/{number}"
            label = f"{md_text(action)} PR **#{number}** in **{repo}**"
        detail = pr.get("title") or pr.get("head", {}).get("ref")
        if detail:
            label += f": {md_text(detail)}"
    elif kind == "ReleaseEvent":
        label = f"Published release in **{repo}**" if payload.get("action") == "published" else f"Updated release in **{repo}**"
        url = f"{base}/releases"
    elif kind == "IssuesEvent":
        label = f"{md_text(payload.get('action', 'Updated').capitalize())} issue in **{repo}**"
        url = f"{base}/issues"
    elif kind in {"PullRequestReviewEvent", "PullRequestReviewCommentEvent"}:
        label = f"Reviewed code in **{repo}**"
        url = f"{base}/pulls"
    elif kind == "IssueCommentEvent":
        label = f"Joined the discussion in **{repo}**"
        url = f"{base}/issues"
    date = event["date"].astimezone(TZ).strftime("%d %b")
    return f"- {date} — {label} [↗]({url})"


def render_markdown(summary):
    c, now, first = summary["counts"], summary["now"], summary["first_day"]
    last = summary["last_day"]
    lines = [f"**Week of {first:%d %b} – {last:%d %b %Y}** · Monday–Saturday · Europe/Budapest", "",
             "| Pushes | PRs opened | PRs merged | Repositories |",
             "| :---: | :---: | :---: | :---: |",
             f"| **{c['pushes']}** | **{c['opened']}** | **{c['merged']}** | **{c['repos']}** |", "",
             "| Day | Pushes | PRs opened | PRs merged | Reviews & comments |",
             "| :--- | ---: | ---: | ---: | ---: |"]
    for i in range(6):
        day = first + timedelta(days=i)
        label = f"{day:%A} · {day:%d %b}"
        if day > now.date():
            lines.append(f"| {label} | — | — | — | — |")
            continue
        events = [e for e in summary["events"] if e["date"].astimezone(TZ).date() == day]
        pushes = sum(e["type"] == "PushEvent" for e in events)
        opened = sum(e["type"] == "PullRequestEvent" and e.get("payload", {}).get("action") == "opened" for e in events)
        merged = sum(e["type"] == "PullRequestEvent" and is_merged(e.get("payload", {})) for e in events)
        reviews = sum(e["type"] in {"PullRequestReviewEvent", "PullRequestReviewCommentEvent", "IssueCommentEvent"} for e in events)
        lines.append(f"| {label} | {pushes} | {opened} | {merged} | {reviews} |")
    releases = sum(e["type"] == "ReleaseEvent" for e in summary["events"])
    external = len({(e["canonical_repo"], e.get("payload", {}).get("number") or e.get("payload", {}).get("pull_request", {}).get("number")) for e in summary["events"] if e["type"] == "PullRequestEvent" and e["canonical_repo"].split("/")[0].lower() not in {USERNAME.lower(), "plumbnote"}})
    lines += ["", f"This week I opened **{c['opened']} public PRs**, had **{c['merged']} merged**, and published **{releases} releases**. My public work touched **{c['repos']} repositories**, including **{external} upstream PRs**. Counts describe observed activity, not hours worked.", "", "**Recent public work**", ""]
    chosen, seen, per_repo = [], set(), Counter()
    for event in summary["events"]:
        # External PRs/reviews have their own section below; avoid repeating them.
        if event["canonical_repo"].split("/")[0].lower() not in {USERNAME.lower(), "plumbnote"} and event["type"] in {"PullRequestEvent", "PullRequestReviewEvent", "PullRequestReviewCommentEvent"}:
            continue
        if event["type"] == "PushEvent" and summary.get("original_repos") is not None and event["canonical_repo"].lower() not in summary["original_repos"]:
            continue
        line = event_line(event)
        # Collapse repeated push events in one repo, but retain distinct PRs.
        key = (event["type"], event["canonical_repo"]) if event["type"] == "PushEvent" else line
        if key not in seen and per_repo[event["canonical_repo"]] < 2:
            chosen.append(line)
            seen.add(key)
            per_repo[event["canonical_repo"]] += 1
        if len(chosen) == 5:
            break
    lines.extend(chosen or ["A quiet week in the public feed. Some work happens away from public repositories."])
    if summary["limited"]:
        lines += ["", "*Coverage is partial: GitHub's 300-event feed cap was reached, or a supplementary search was incomplete. Explicitly public PR/review searches and release history supplement the feed; pushes and comments can still be undercounted. Zero means none observed.*"]
    lines += ["", f"<sub>Last refreshed: {now:%d %B %Y, %H:%M %Z} · [Public activity feed](https://github.com/{USERNAME}?tab=activity)</sub>"]
    return "\n".join(lines)


def render_collaboration(summary):
    lines, seen = [], set()
    for event in summary["events"]:
        owner = event["canonical_repo"].split("/")[0].lower()
        if owner in {USERNAME.lower(), "plumbnote"} or event["type"] not in {"PullRequestEvent", "PullRequestReviewEvent", "PullRequestReviewCommentEvent"}:
            continue
        payload = event.get("payload", {})
        number = payload.get("number") or payload.get("pull_request", {}).get("number")
        key = (event["canonical_repo"], number, event["type"])
        if key in seen:
            continue
        seen.add(key)
        lines.append(event_line(event))
        if len(lines) == 4:
            break
    return "\n".join(lines or ["Recent public PRs and reviews in other people's projects will appear here as I contribute."])


def cache_event(event):
    """Store only fields needed for public rendering, never the full API payload."""
    payload = event.get("payload", {})
    pr = payload.get("pull_request", {})
    minimal_payload = {"action": payload.get("action"), "number": payload.get("number"), "review_id": payload.get("review_id"),
                       "pull_request": {"number": pr.get("number"), "merged": pr.get("merged"),
                                        "title": pr.get("title"), "head": {"ref": pr.get("head", {}).get("ref")}}}
    return {"id": event["id"], "public": True, "type": event["type"], "actor": {"id": USER_ID},
            "repo": {"name": event["canonical_repo"]}, "created_at": event["created_at"], "payload": minimal_payload}


def combine_week(events, cached, now):
    fresh = summarise(events, now)
    if cached.get("week_start") == fresh["first_day"].isoformat():
        summary = summarise(cached.get("events", []) + events, now)
        summary["limited"] = fresh["limited"] or cached.get("limited", False)
    else:
        summary = fresh
    return summary


def replace_section(readme, content, start=START, end=END):
    if readme.count(start) != 1 or readme.count(end) != 1 or readme.index(end) < readme.index(start):
        raise ValueError("README must have one ordered activity marker pair; refusing to overwrite it.")
    before, remainder = readme.split(start, 1)
    _, after = remainder.split(end, 1)
    return f"{before}{start}\n{content}\n{end}{after}"


def main():
    events = fetch_events()
    from public_search import supplement
    now = datetime.now(timezone.utc)
    extra, search_limited, original_repos = supplement(now, TZ)
    cache_path = ROOT / "data" / "activity-week.json"
    cached = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}
    summary = combine_week(events, cached, now)
    feed_limited = summary["limited"]
    # Prefer supplementary records with full PR titles over compact feed records.
    summary = summarise(extra + [cache_event(e) for e in summary["events"]], now)
    summary["limited"] = feed_limited or search_limited
    summary["original_repos"] = original_repos
    path = ROOT / "README.md"
    readme = replace_section(path.read_text(encoding="utf-8"), render_markdown(summary))
    readme = replace_section(readme, render_collaboration(summary), COLLAB_START, COLLAB_END)
    cache = {"week_start": summary["first_day"].isoformat(), "limited": summary["limited"],
             "events": [cache_event(event) for event in summary["events"]]}
    cache_path.parent.mkdir(exist_ok=True)
    path.write_text(readme, encoding="utf-8")
    cache_path.write_text(json.dumps(cache, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Refreshed public activity: {len(summary['events'])} work events across {summary['counts']['repos']} repositories.")


if __name__ == "__main__":
    main()
