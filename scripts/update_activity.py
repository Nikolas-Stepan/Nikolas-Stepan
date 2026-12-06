"""Refresh a public-only seven-day work log. Python standard library only."""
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
    first_day = now.date() - timedelta(days=6)
    start = datetime.combine(first_day, time.min, tzinfo=TZ)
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
        if date.tzinfo is None or not start <= date <= now or not event.get("id"):
            continue
        if event["id"] in seen:
            continue
        seen.add(event["id"])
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
    # and there is no evidence that the full seven days fit in the returned feed.
    dates = []
    for event in events:
        try:
            date = parse_date(event["created_at"])
            if date.tzinfo is not None:
                dates.append(date)
        except (ValueError, KeyError, TypeError):
            pass
    limited = len(events) >= 300 and bool(dates) and min(dates) >= start
    return {"events": selected, "counts": counts, "daily": daily, "first_day": first_day, "now": now, "limited": limited}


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
    lines = [f"**{first:%d %b} – {now:%d %b %Y}** · {c['pushes']} pushes · {c['opened']} PRs opened · {c['merged']} PRs merged · {c['repos']} repositories", ""]
    chosen, seen, per_repo = [], set(), Counter()
    for event in summary["events"]:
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
        lines += ["", "*GitHub's 300-event feed cap was reached inside this window; counts may be partial.*"]
    lines += ["", f"<sub>Last refreshed: {now:%d %B %Y} · Europe/Budapest · [Public activity feed](https://github.com/{USERNAME}?tab=activity)</sub>"]
    return "\n".join(lines)


def render_svg(summary):
    c, now = summary["counts"], summary["now"]
    font = "Segoe UI,Arial,sans-serif"
    mono = "Consolas,monospace"
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="266" viewBox="0 0 1200 266" role="img"><title>Public work, last seven days</title><desc>{c["pushes"]} pushes, {c["opened"]} pull requests opened, {c["merged"]} merged and {c["repos"]} repositories.</desc><rect width="1200" height="266" rx="18" fill="#0d1822"/><text x="32" y="39" fill="#b9f36b" font-family="{mono}" font-size="14" letter-spacing="2">THIS WEEK, IN PUBLIC</text><text x="32" y="63" fill="#9fb3c1" font-family="{font}" font-size="13">{summary["first_day"]:%d %b} – {now:%d %b %Y} / Europe/Budapest</text>']
    for i, (key, label) in enumerate([("pushes", "PUSHES"), ("opened", "PRS OPENED"), ("merged", "PRS MERGED"), ("repos", "REPOSITORIES")]):
        x = 32 + 170 * i
        parts.append(f'<rect x="{x}" y="88" width="151" height="121" rx="12" fill="#172833" stroke="#314956"/><text x="{x+17}" y="149" fill="#eef4eb" font-family="{font}" font-size="42" font-weight="700">{c[key]}</text><text x="{x+17}" y="182" fill="#b1c6d1" font-family="{mono}" font-size="11">{label}</text>')
    dates = [summary["first_day"] + timedelta(days=i) for i in range(7)]
    peak = max([summary["daily"][day] for day in dates] + [1])
    parts.append(f'<text x="775" y="67" fill="#acc4cf" font-family="{mono}" font-size="12">PUBLIC WORK EVENTS / DAY</text>')
    for i, day in enumerate(dates):
        x, value = 778 + i * 54, summary["daily"][day]
        height = 100 * value / peak if value else 3
        parts.append(f'<rect x="{x}" y="{192-height:.1f}" width="31" height="{height:.1f}" rx="4" fill="{"#b9f36b" if i == 6 else "#65b9b8"}"/><text x="{x+15}" y="{181-height:.1f}" text-anchor="middle" fill="#d5e3e9" font-family="{mono}" font-size="12">{value}</text><text x="{x+15}" y="215" text-anchor="middle" fill="#9fb3c1" font-family="{mono}" font-size="11">{day:%a}</text>')
    note = "Feed cap reached: counts may be partial." if summary["limited"] else "Public activity only. A work log, not a productivity score."
    parts.append(f'<text x="32" y="245" fill="#95aebc" font-family="{font}" font-size="12">{escape(note)}</text></svg>')
    return "".join(parts)


def replace_section(readme, content):
    if readme.count(START) != 1 or readme.count(END) != 1 or readme.index(END) < readme.index(START):
        raise ValueError("README must have one ordered activity marker pair; refusing to overwrite it.")
    before, remainder = readme.split(START, 1)
    _, after = remainder.split(END, 1)
    return f"{before}{START}\n{content}\n{END}{after}"


def main():
    events = fetch_events()
    summary = summarise(events, datetime.now(timezone.utc))
    path = ROOT / "README.md"
    readme = replace_section(path.read_text(encoding="utf-8"), render_markdown(summary))
    svg = render_svg(summary)
    (ROOT / "assets").mkdir(exist_ok=True)
    path.write_text(readme, encoding="utf-8")
    (ROOT / "assets" / "activity.svg").write_text(svg, encoding="utf-8")
    print(f"Refreshed public activity: {len(summary['events'])} work events across {summary['counts']['repos']} repositories.")


if __name__ == "__main__":
    main()
