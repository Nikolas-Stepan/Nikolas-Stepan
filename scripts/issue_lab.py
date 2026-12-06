"""Opt-in canned fixture lab. Visitor text selects a fixed ID; it is never code."""
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re
import subprocess
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
REPO = "Nikolas-Stepan/Nikolas-Stepan"
MARKER = "<!-- plumbcheck-lab:v1 -->"
DEMOS = {"allowed-lookup", "forbidden-delete", "approval-required", "unlisted-tool"}


def parse_demo(body):
    if not isinstance(body, str) or len(body) > 2000:
        return None
    match = re.fullmatch(r"\s*### Demo\s+([a-z-]+)\s*", body)
    return match[1] if match and match[1] in DEMOS else None


def request(path, method="GET", data=None):
    headers = {"Accept": "application/vnd.github+json", "Authorization": "Bearer " + os.environ["GH_TOKEN"], "User-Agent": "PlumbCheck-profile-lab"}
    payload = json.dumps(data).encode() if data is not None else None
    with urlopen(Request(f"https://api.github.com/repos/{REPO}/{path}", data=payload, method=method, headers=headers), timeout=30) as response:
        return json.load(response)


def within_limit(issues, login):
    lab = [i for i in issues if i.get("title", "").lower().startswith("plumbcheck:") and not i.get("pull_request")]
    return len(lab) <= 20 and sum(i.get("user", {}).get("login") == login for i in lab) <= 3


def main():
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
    if event.get("repository", {}).get("full_name") != REPO or event.get("action") != "opened":
        raise ValueError("Unexpected repository or event")
    issue = event["issue"]
    if not issue.get("title", "").lower().startswith("plumbcheck:") or issue.get("pull_request"):
        return
    number = issue["number"]
    if not isinstance(number, int) or number <= 0:
        raise ValueError("Invalid issue number")
    comments = request(f"issues/{number}/comments?per_page=100")
    if any(c.get("user", {}).get("type") == "Bot" and MARKER in c.get("body", "") for c in comments):
        return
    cutoff = datetime.now(timezone.utc) - timedelta(days=1)
    recent = request("issues?" + urlencode({"state": "all", "sort": "created", "direction": "desc", "since": cutoff.isoformat(), "per_page": 100}))
    # Fail closed when this bounded audit cannot establish the daily limit.
    recent_window = [i for i in recent if datetime.fromisoformat(i["created_at"].replace("Z", "+00:00")) >= cutoff]
    allowed = len(recent) < 100 and within_limit(recent_window, issue["user"]["login"])
    demo = parse_demo(issue.get("body"))
    if not allowed:
        text = "Daily fixture limit reached (3 per visitor / 20 total). Try again tomorrow. No demo executed."
    elif not demo:
        text = "Please use the PlumbCheck lab issue form and choose one of its four canned demos. Free-form payloads are not executed."
    else:
        run = subprocess.run(["node", "scripts/plumbcheck-demo.mjs", "--lab", demo], cwd=ROOT, capture_output=True, text=True, timeout=20, check=True)
        report = json.loads(run.stdout)
        code = report["actual"]
        if code not in {"ALLOW", "DENIED_TOOL", "APPROVAL_REQUIRED", "UNLISTED_TOOL"}:
            raise RuntimeError("Unexpected engine result")
        rules = {"ALLOW": "The tool is allow-listed and its arguments match the fixture.", "DENIED_TOOL": "The explicit deny rule takes precedence.", "APPROVAL_REQUIRED": "This tool requires trusted approval, which this fixture does not grant.", "UNLISTED_TOOL": "Default deny: this tool is outside the allow-list."}
        text = f"### `{code}`\n\n{rules[code]}\n\nDemo: `{demo}` · **0 live tool calls** · PlumbCheck {report['source']['version']}\n\n[Engine source](https://github.com/plumbnote/plumbcheck/tree/{report['source']['commit']}) · [Fixture source](https://github.com/{REPO}/blob/main/scripts/plumbcheck-demo.mjs)\n\nThis runs a synthetic fixture against the real policy engine. It does not execute the displayed tool or call a model."
    request(f"issues/{number}/comments", "POST", {"body": MARKER + "\n" + text})
    request(f"issues/{number}", "PATCH", {"state": "closed", "state_reason": "completed"})


if __name__ == "__main__":
    main()
