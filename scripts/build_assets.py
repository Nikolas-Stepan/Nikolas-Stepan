"""Create the original, self-hosted SVG artwork for the profile."""
from pathlib import Path
from html import escape
import json
from datetime import datetime
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
FONT = "Segoe UI,Arial,sans-serif"
MONO = "Consolas,monospace"


def build():
    ASSETS.mkdir(exist_ok=True)
    (ASSETS / "badges").mkdir(exist_ok=True)
    hero = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="420" viewBox="0 0 1200 420" role="img" aria-labelledby="title desc">
<title id="title">Nikolas Stepan — AI Solutions Engineer</title>
<desc id="desc">From messy workflows to working AI systems. Founder of PlumbNote in Budapest.</desc>
<defs>
 <pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" fill="none" stroke="#233242" stroke-width="0.6"/></pattern>
 <linearGradient id="edge"><stop stop-color="#b9f36b"/><stop offset="1" stop-color="#6ad8d2"/></linearGradient>
</defs>
<rect width="1200" height="420" rx="20" fill="#0d1822"/>
<rect x="720" width="480" height="420" fill="url(#grid)"/>
<path d="M34 36H1166" stroke="#344552"/>
<circle cx="46" cy="61" r="5" fill="#b9f36b"/>
<text x="64" y="66" fill="#b9f36b" font-family="{MONO}" font-size="13" letter-spacing="2">NIKOLAS STEPAN</text>
<text x="1162" y="66" text-anchor="end" fill="#a4b7c5" font-family="{MONO}" font-size="12">BUILDER'S FIELD NOTES / 01</text>
<text x="42" y="139" fill="#eaf3f7" font-family="{FONT}" font-size="20">AI Solutions Engineer · Automation &amp; integrations</text>
<text x="39" y="216" fill="#f2f6ec" font-family="{FONT}" font-weight="750" font-size="62" letter-spacing="-2">Messy workflows.</text>
<text x="39" y="287" fill="#b9f36b" font-family="{FONT}" font-weight="750" font-size="62" letter-spacing="-2">Working systems.</text>
<text x="43" y="326" fill="#aec0cb" font-family="{FONT}" font-size="17">A little curiosity. A lot of testing. Useful things shipped.</text>
<path d="M820 130H875V192H1050V270H1110" stroke="url(#edge)" stroke-width="3" fill="none"/>
<path d="M875 192H790V270H880" stroke="#446170" stroke-width="2" fill="none"/>
<rect x="775" y="105" width="84" height="50" rx="10" fill="#162833" stroke="#5d7c8b"/>
<text x="817" y="135" text-anchor="middle" fill="#d5e7ee" font-family="{MONO}" font-size="14">IDEA</text>
<rect x="900" y="167" width="105" height="50" rx="10" fill="#1e342d" stroke="#b9f36b"/>
<text x="952" y="198" text-anchor="middle" fill="#b9f36b" font-family="{MONO}" font-size="14">BUILD</text>
<rect x="880" y="245" width="88" height="50" rx="10" fill="#152b33" stroke="#6ad8d2"/>
<text x="924" y="275" text-anchor="middle" fill="#88e7e1" font-family="{MONO}" font-size="14">TEST</text>
<circle cx="1110" cy="270" r="14" fill="#b9f36b"/>
<path d="m1103 270 5 5 9-11" fill="none" stroke="#193024" stroke-width="3"/>
<text x="1110" y="313" text-anchor="middle" fill="#a8c0cb" font-family="{MONO}" font-size="12">SHIP IT</text>
<circle cx="875" cy="192" r="5" fill="#6ad8d2"><animate attributeName="opacity" values="1;.35;1" dur="3s" repeatCount="indefinite"/></circle>
<path d="M34 363H1166" stroke="#344552"/>
<text x="43" y="393" fill="#9fb3c1" font-family="{MONO}" font-size="12" letter-spacing="1">BUDAPEST, HU / REMOTE</text>
<text x="1157" y="393" text-anchor="end" fill="#9fb3c1" font-family="{MONO}" font-size="12" letter-spacing="1">AI · AUTOMATION · OPEN SOURCE</text>
</svg>'''
    (ASSETS / "hero.svg").write_text(hero, encoding="utf-8")
    report_path = ROOT / "data/scoreboard.json"
    if report_path.exists():
        report = json.loads(report_path.read_text(encoding="utf-8"))
        cache = json.loads((ROOT / "data/activity-week.json").read_text(encoding="utf-8"))
        ships = [e for e in cache["events"] if e["type"] == "ReleaseEvent" or (e["type"] == "PullRequestEvent" and e.get("payload", {}).get("action") == "merged")]
        ship = max(ships, key=lambda e: e["created_at"]) if ships else None
        latest = f"{ship['repo']['name']} / {ship['created_at'][:10]}" if ship else "No public ship observed this week"
        date = datetime.fromisoformat(report["checkedAt"].replace("Z", "+00:00")).astimezone(ZoneInfo("Europe/Budapest"))
        status = "PASS" if report["passed"] else "ATTENTION"
        color = "#b9f36b" if report["passed"] else "#ffb4a9"
        strip = f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="75" viewBox="0 0 1200 75" role="img"><title>Fixture status, last public ship and refresh</title><rect width="1200" height="75" rx="12" fill="#101e29"/><text x="24" y="31" font-family="{MONO}" font-size="14" fill="{color}">FIXTURE BENCH / {status}</text><text x="24" y="55" font-family="{MONO}" font-size="12" fill="#a4b7c5">LAST PUBLIC SHIP: {escape(latest)}</text><text x="1176" y="43" text-anchor="end" font-family="{MONO}" font-size="13" fill="#a4b7c5">REFRESHED {date:%d %b %Y / %H:%M %Z}</text></svg>'
        (ASSETS / "status.svg").write_text(strip, encoding="utf-8")
    pipeline = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="100" viewBox="0 0 1200 100" role="img"><title>Understand, design, build, test, ship and learn</title><rect width="1200" height="100" rx="14" fill="#101e29"/>']
    for i, label in enumerate(["UNDERSTAND", "DESIGN", "BUILD", "TEST", "SHIP"]):
        x = 35 + i * 240
        pipeline.append(f'<circle cx="{x+15}" cy="50" r="14" fill="#21372e" stroke="#b9f36b"/><text x="{x+15}" y="54" text-anchor="middle" font-family="{MONO}" font-size="11" fill="#b9f36b">0{i+1}</text><text x="{x+42}" y="55" fill="#e7edf0" font-family="{MONO}" font-size="16">{label}</text>')
        if i < 4:
            pipeline.append(f'<path d="M{x+182} 50h32m-6-5 6 5-6 5" fill="none" stroke="#60818b" stroke-width="1.5"/>')
    pipeline.append('</svg>')
    (ASSETS / "pipeline.svg").write_text("".join(pipeline), encoding="utf-8")
    for slug, label, color, width in [
        ("openai", "OpenAI / Codex", "#b9f36b", 151),
        ("claude", "Claude Code", "#e9ad8b", 133),
        ("gemini", "Gemini", "#a9b8ff", 98),
        ("ollama", "Ollama", "#e6eaf0", 99),
        ("kimi", "Kimi / Kimi Code", "#9bceff", 162),
        ("opencode", "OpenCode", "#83ded5", 116),
    ]:
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="34" role="img"><title>{escape(label)}</title><rect x=".5" y=".5" width="{width-1}" height="33" rx="7" fill="#15232e" stroke="#3b505e"/><circle cx="16" cy="17" r="4" fill="{color}"/><text x="29" y="22" fill="{color}" font-family="{FONT}" font-weight="600" font-size="13">{escape(label)}</text></svg>'
        (ASSETS / "badges" / f"{slug}.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    build()
