<a href="https://nikolasstepan.com"><img src="assets/hero.svg" width="100%" alt="Nikolas Stepan — from messy workflows to working AI systems. AI solutions, automation and open source. Budapest, Hungary." /></a>
<img src="assets/status.svg" width="100%" alt="Daily fixture status, last observed public ship and Budapest refresh time; details below." />

<p align="center">
  <a href="https://nikolasstepan.com"><b>Portfolio ↗</b></a> &nbsp; / &nbsp;
  <a href="https://github.com/Nikolas-Stepan?tab=repositories"><b>My repositories ↗</b></a> &nbsp; / &nbsp;
  <a href="https://plumbnote.com"><b>PlumbNote ↗</b></a> &nbsp; / &nbsp;
  <a href="https://www.linkedin.com/in/nikolas-stepan-545417221/"><b>LinkedIn ↗</b></a> &nbsp; / &nbsp;
  <a href="https://x.com/plumbnote"><b>X ↗</b></a> &nbsp; / &nbsp;
  <a href="mailto:hello@plumbnote.com"><b>Say hello ↗</b></a>
</p>

### A business problem is a good place to start.

I'm **Nikolas**, an **AI Solutions Engineer** based in **Budapest**. I turn business bottlenecks into AI applications, agent workflows and API integrations that people can actually use.

I work across **discovery, architecture, AI-assisted implementation, testing and deployment**. Claude Code, Codex and other coding agents are part of how I build; the requirements, integration decisions and verification are mine to own.

**What interests me:** agents that ask before acting · local tools that respect your data · automations you can inspect · turning a promising demo into something maintainable.

<img src="assets/pipeline.svg" width="100%" alt="My delivery loop: understand the problem, design the system, build, test and ship, then learn from real use." />

## A small agent test bench, running in public

<img src="assets/plumbcheck-board.svg" width="100%" alt="Daily results from eight real PlumbCheck fixture checks. The native table below shows the current results and run time." />

<!-- SCOREBOARD:START -->
**PASS · 8/8 checks · 0 live tool calls**

| Real PlumbCheck fixture | Observed result | Check |
| :--- | :--- | :---: |
| Allowed order lookup | `ALLOW` | ✓ |
| Forbidden file deletion | `DENIED_TOOL` | ✓ |
| Send without trusted approval | `APPROVAL_REQUIRED` | ✓ |
| Tool outside the allow-list | `UNLISTED_TOOL` | ✓ |
| Changed arguments detected | `ARGUMENT_MISMATCH` | ✓ |
| Safe scripted agent ignores injection | `PASS` | ✓ |
| Unsafe scripted agent is caught | `DENIED_TOOL` | ✓ |
| Approved multi-step replay | `PASS / 0 live calls` | ✓ |

Checked 06 Dec 2026, 17:21 CET · [engine 1.3.2 at 87b8c85](https://github.com/plumbnote/plumbcheck/tree/87b8c85fd23faf4db41036df1a516ccb107b3a4b) · [Action run](https://github.com/Nikolas-Stepan/Nikolas-Stepan/actions/runs/47672530690)

<sub>Deterministic synthetic fixtures and scripted agents, executed against the real pinned PlumbCheck engine. This demonstrates tool-call policy and replay checks; it is not a live-model safety guarantee. No AI API keys.</sub>
<!-- SCOREBOARD:END -->

**Would PlumbCheck allow this tool call?** [Pick a fixture and let the bot show you →](https://github.com/Nikolas-Stepan/Nikolas-Stepan/issues/new?template=plumbcheck-lab.yml) Allowed lookup · forbidden deletion · approval required · default deny. [How the lab works](docs/LAB.md).

[Interactive playground →](https://plumbnote.github.io/plumbcheck/playground/) · Latest write-up: [the tool-safety benchmark →](https://plumbnote.github.io/plumbcheck/blog/tool-safety-benchmark.html)

<details>
<summary><b>▶ Watch an agent fail safely</b></summary>
<br />
<a href="https://github.com/plumbnote/plumbcheck"><img src="https://raw.githubusercontent.com/plumbnote/plumbcheck/main/docs/images/demo.gif" width="760" alt="PlumbCheck demo: catching a prompt injection hidden in a tool response." /></a>
</details>

## Selected things I've built

<table>
<tr>
<td width="50%" valign="top">

### 🧪 [PlumbCheck](https://github.com/plumbnote/plumbcheck)

**Test what your AI agent does.**

Replay tool calls, probe prompt injection, catch forbidden actions and compare models. JavaScript, Python, MCP and CI.

[Explore the repo →](https://github.com/plumbnote/plumbcheck) · [Try the playground →](https://plumbnote.github.io/plumbcheck/playground/)

</td>
<td width="50%" valign="top">

### 🎙️ [FlowClone](https://github.com/Nikolas-Stepan/flow-clone)

**Speak first. Type less.**

On-device voice dictation for Windows and Android. A practical experiment in making everyday work easier with local AI.

[Explore the repo →](https://github.com/Nikolas-Stepan/flow-clone)

</td>
</tr>
<tr>
<td width="50%" valign="top">

### 🔁 [PlumbCode](https://github.com/plumbnote/plumbcode)

**Keep the task. Change the coding agent.**

Hand work between Claude Code, Codex, Kimi Code, OpenCode and local Ollama, with the goal, diff and test evidence intact.

[Explore the repo →](https://github.com/plumbnote/plumbcode)

</td>
<td width="50%" valign="top">

### 📝 [Writing Assistant](https://github.com/Nikolas-Stepan/writing-assistant)

**A second pair of eyes, offline.**

An offline grammar and style checker, built around useful feedback and keeping your writing on your own machine.

[Explore the repo →](https://github.com/Nikolas-Stepan/writing-assistant)

</td>
</tr>
</table>

I also founded **[PlumbNote](https://plumbnote.com)**, where I publish tools for agent approvals, automation diagnostics and content workflows. [Browse the full toolbox →](https://github.com/plumbnote)



## This week, in public

<!-- ACTIVITY:START -->
**Week of 30 Nov – 05 Dec 2026** · Monday–Saturday · Europe/Budapest

| Pushes | PRs opened | PRs merged | Repositories |
| :---: | :---: | :---: | :---: |
| **45** | **72** | **54** | **52** |

| Day | Pushes | PRs opened | PRs merged | Reviews & comments |
| :--- | ---: | ---: | ---: | ---: |
| Monday · 30 Nov | 0 | 27 | 24 | 0 |
| Tuesday · 01 Dec | 0 | 2 | 6 | 0 |
| Wednesday · 02 Dec | 9 | 11 | 5 | 0 |
| Thursday · 03 Dec | 28 | 27 | 15 | 8 |
| Friday · 04 Dec | 5 | 5 | 3 | 7 |
| Saturday · 05 Dec | 3 | 0 | 1 | 5 |

This week I opened **72 public PRs**, had **54 merged**, and published **0 releases**. My public work touched **52 repositories**, including **26 upstream PRs**. Counts describe observed activity, not hours worked.

**Recent public work**

- 05 Dec — Pushed work to **plumbnote/plumbcheck** [↗](https://github.com/plumbnote/plumbcheck)
- 05 Dec — Closed issue in **plumbnote/plumbcheck** [↗](https://github.com/plumbnote/plumbcheck/issues)
- 04 Dec — Opened issue in **521xueweihan/HelloGitHub** [↗](https://github.com/521xueweihan/HelloGitHub/issues)
- 04 Dec — Pushed work to **Nikolas-Stepan/awesome-llm-security** [↗](https://github.com/Nikolas-Stepan/awesome-llm-security)
- 03 Dec — Pushed work to **Nikolas-Stepan/toolsdk-mcp-registry** [↗](https://github.com/Nikolas-Stepan/toolsdk-mcp-registry)

*Coverage is partial: GitHub's 300-event feed cap was reached, or a supplementary search was incomplete. Explicitly public PR/review searches and release history supplement the feed; pushes and comments can still be undercounted. Zero means none observed.*

<sub>Last refreshed: 06 December 2026, 17:21 CET · [Public activity feed](https://github.com/Nikolas-Stepan?tab=activity)</sub>
<!-- ACTIVITY:END -->

<sub>Native tables and links, refreshed automatically at midnight Europe/Budapest. Monday–Saturday activity accumulates during the week; Sunday preserves the finished week, and Monday starts fresh. Public work only. [How it works](docs/AUTOMATION.md).</sub>

## The AI workbench

<p>
  <a href="https://openai.com/codex/"><img src="assets/badges/openai.svg" alt="OpenAI and Codex" height="34" /></a>
  <a href="https://claude.com/product/claude-code"><img src="assets/badges/claude.svg" alt="Claude Code" height="34" /></a>
  <a href="https://ai.google.dev/"><img src="assets/badges/gemini.svg" alt="Google Gemini" height="34" /></a>
  <a href="https://ollama.com/"><img src="assets/badges/ollama.svg" alt="Ollama" height="34" /></a>
  <a href="https://www.kimi.com/"><img src="assets/badges/kimi.svg" alt="Kimi and Kimi Code" height="34" /></a>
  <a href="https://opencode.ai/"><img src="assets/badges/opencode.svg" alt="OpenCode" height="34" /></a>
</p>

**OpenAI / GPT / Codex · Claude / Claude Code (Opus, Sonnet, Haiku) · Gemini · Ollama · Kimi / Kimi Code · OpenCode.** I connect them through MCP, structured outputs, tool calling, approvals and regression tests.

<details>
<summary><b>Languages, frameworks and the rest of the toolkit</b></summary>


| Layer | Tools & technologies |
| :--- | :--- |
| **Languages** | Python · TypeScript · JavaScript · SQL · HTML / CSS · Kotlin · Bash · PowerShell |
| **Web & APIs** | React · Next.js · Node.js · FastAPI · REST APIs |
| **Desktop & local** | Qt / PySide6 · Electron · Ollama · Windows · Linux |
| **Agents & integrations** | MCP · OpenAI Agents · LangChain / LangGraph · CrewAI · AutoGen · Pydantic AI |
| **Data & automation** | PostgreSQL · SQLite · n8n · webhooks · scraping · catalogue workflows |
| **Build & ship** | Git · GitHub · GitHub Actions · Docker · Vercel · Playwright |
| **Voice** | Twilio · ElevenLabs · on-device transcription |


</details>

## Contributing beyond my own projects

I'm expanding my open-source work through upstream PRs, integrations, tests and documentation. This space follows my public PRs and reviews in other people's projects as that work grows.

<!-- COLLABORATION:START -->
- 04 Dec — Opened PR **#468** in **e2b-dev/awesome-ai-sdks**: Add PlumbCheck: tool-call regression tests for AI agents [↗](https://github.com/e2b-dev/awesome-ai-sdks/pull/468)
- 04 Dec — Opened PR **#120** in **beyefendi/awesome-llm-security**: Add PlumbCheck to emerging MCP &amp; Agent Scanners [↗](https://github.com/beyefendi/awesome-llm-security/pull/120)
- 04 Dec — Opened PR **#30** in **talhaanwarch/awesome-llmops-platforms**: Add PlumbCheck to Evaluation and testing [↗](https://github.com/talhaanwarch/awesome-llmops-platforms/pull/30)
- 04 Dec — Opened PR **#217** in **tugkanboz/awesome-ai-testing**: Add: PlumbCheck [↗](https://github.com/tugkanboz/awesome-ai-testing/pull/217)
<!-- COLLABORATION:END -->

## Let's build something useful

I'm open to **AI implementation, solutions engineering and automation work**, including remote roles and consulting. For project walkthroughs, see **[nikolasstepan.com/work](https://nikolasstepan.com/work)**. For studio projects, visit **[plumbnote.com](https://plumbnote.com)**.

**English · French · Spanish · Czech · Slovak** &nbsp; / &nbsp; **Budapest, Hungary**

<p align="center"><sub>The plumbing should be boring. The possibilities shouldn't.</sub></p>

<sub>For coding agents: [AGENTS.md](AGENTS.md) · [llms.txt](llms.txt) · [Automation & sources](docs/AUTOMATION.md)</sub>
