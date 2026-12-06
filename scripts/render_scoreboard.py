"""Render real fixture results as native Markdown and self-hosted artwork."""
from datetime import datetime
from html import escape
import json
import os
import sys
from pathlib import Path
from zoneinfo import ZoneInfo
from update_activity import replace_section

ROOT = Path(__file__).resolve().parents[1]


def markdown(report):
    passed = sum(row["passed"] for row in report["results"])
    date = datetime.fromisoformat(report["checkedAt"].replace("Z", "+00:00")).astimezone(ZoneInfo("Europe/Budapest"))
    state = "PASS" if report["passed"] else "ATTENTION — a fixture check failed"
    lines = [f"**{state} · {passed}/{len(report['results'])} checks · 0 live tool calls**", "",
             "| Real PlumbCheck fixture | Observed result | Check |", "| :--- | :--- | :---: |"]
    for row in report["results"]:
        lines.append(f"| {escape(row['label'])} | `{row['actual']}` | {'✓' if row['passed'] else '✗'} |")
    source = report["source"]
    lines += ["", f"Checked {date:%d %b %Y, %H:%M %Z} · [engine {source['version']} at {source['commit'][:7]}](https://github.com/{source['repository']}/tree/{source['commit']})"]
    if report.get("runUrl"):
        lines[-1] += f" · [Action run]({report['runUrl']})"
    if not report["passed"]:
        lines += ["", f"**Current run failed.** Last successful check: {report.get('lastSuccess') or 'none yet'}. See the linked Action run."]
    lines += ["", "<sub>Deterministic synthetic fixtures and scripted agents, executed against the real pinned PlumbCheck engine. This demonstrates tool-call policy and replay checks; it is not a live-model safety guarantee. No AI API keys.</sub>"]
    return "\n".join(lines)


def svg(report):
    color = "#b9f36b" if report["passed"] else "#ffb4a9"
    passed = sum(row["passed"] for row in report["results"])
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="300" viewBox="0 0 1200 300" role="img"><title>Real PlumbCheck fixture scoreboard</title><rect width="1200" height="300" rx="18" fill="#0d1822"/><text x="30" y="40" fill="{color}" font-family="Consolas,monospace" font-size="19">PLUMBCHECK / FIXTURE BENCH</text><text x="1170" y="40" text-anchor="end" fill="{color}" font-family="Arial,sans-serif" font-size="19">{passed}/{len(report["results"])} CHECKS · 0 LIVE CALLS</text>']
    labels = ["Allowed lookup", "Forbidden delete", "Approval required", "Default deny", "Arguments checked", "Safe scripted agent", "Unsafe agent caught", "Multi-step replay"]
    for i, row in enumerate(report["results"]):
        x, y = 30 + (i % 4) * 292, 70 + (i // 4) * 87
        c = "#b9f36b" if row["passed"] else "#ffb4a9"
        label = labels[i] if len(report["results"]) == 8 else row["label"]
        parts.append(f'<rect x="{x}" y="{y}" width="273" height="70" rx="9" fill="#172833" stroke="#344b58"/><text x="{x+15}" y="{y+28}" fill="#e4edf1" font-family="Arial,sans-serif" font-size="18">{escape(label)}</text><text x="{x+15}" y="{y+53}" fill="{c}" font-family="Consolas,monospace" font-size="13">{"PASS" if row["passed"] else "FAIL"}</text>')
    parts.append(f'<text x="30" y="276" fill="#a2b9c5" font-family="Consolas,monospace" font-size="13">REAL ENGINE · SYNTHETIC FIXTURES · {escape(report["checkedAt"])}</text></svg>')
    return "".join(parts)


def main():
    report_path = ROOT / "data/scoreboard.json"
    report = json.loads(report_path.read_text(encoding="utf-8")) if report_path.exists() else {}
    if "--execution-error" in sys.argv:
        run_id = os.environ.get("GITHUB_RUN_ID", "")
        report = {"passed": False, "checkedAt": datetime.now(ZoneInfo("UTC")).isoformat(), "lastSuccess": report.get("lastSuccess"), "source": json.loads((ROOT / "data/plumbcheck-source.json").read_text()), "liveToolCalls": 0, "results": [{"label": "Engine execution", "actual": "EXECUTION_ERROR", "passed": False}], "runUrl": f"https://github.com/Nikolas-Stepan/Nikolas-Stepan/actions/runs/{run_id}" if run_id.isdigit() else None}
        report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    path = ROOT / "README.md"
    path.write_text(replace_section(path.read_text(encoding="utf-8"), markdown(report), "<!-- SCOREBOARD:START -->", "<!-- SCOREBOARD:END -->"), encoding="utf-8")
    (ROOT / "assets/plumbcheck-board.svg").write_text(svg(report), encoding="utf-8")


if __name__ == "__main__":
    main()
