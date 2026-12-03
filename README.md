<div align="center">

# Hi, I'm Nikolas 👋

### Founder of **[Plumbnote](https://plumbnote.com)**: an online-first AI & automation studio

<a href="https://plumbnote.com"><img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=20&duration=3200&pause=900&color=3024FF&center=true&vCenter=true&width=640&lines=I+build+AI+agents+and+automations;Local-first%2C+open-source+tools+for+agent+builders;Unit+tests+for+what+your+AI+agent+does;We+find+the+true+line+of+your+brand." alt="Typing intro: I build AI agents and automations, open-source tools for agent builders" /></a>

[![Website](https://img.shields.io/badge/plumbnote.com-111111?style=for-the-badge&logo=googlechrome&logoColor=white)](https://plumbnote.com)
[![X](https://img.shields.io/badge/@plumbnote-000000?style=for-the-badge&logo=x&logoColor=white)](https://x.com/plumbnote)
[![LinkedIn](https://img.shields.io/badge/Plumbnote-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/company/plumbnote)
[![Bluesky](https://img.shields.io/badge/Bluesky-0285FF?style=for-the-badge&logo=bluesky&logoColor=white)](https://bsky.app/profile/plumbnote.bsky.social)
[![Email](https://img.shields.io/badge/hello@plumbnote.com-EA4335?style=for-the-badge&logo=gmail&logoColor=white)](mailto:hello@plumbnote.com)

</div>

---

## 🧭 What I do

I run **Plumbnote**, a small studio that builds the boring, reliable plumbing behind AI:

- 🤖 **AI agents and multi-agent systems** that take repetitive work off a team, with approvals where it matters
- ⚙️ **Workflow automation** and **API / e-commerce integrations** that keep running when nobody is watching
- 🕸️ **Web scraping and data enrichment** pipelines
- 🧪 **Testing and guardrails for agents**: if an agent can send, refund or delete, it should have tests
- 📣 **Content that keeps a brand visible**, from social posts to generative-engine optimization

Everything I open-source follows the same rules: **local-first · no account · no telemetry · MIT**.

---

## ⭐ Flagship: PlumbCheck

<a href="https://github.com/stepan4002/plumbcheck"><img src="https://raw.githubusercontent.com/stepan4002/plumbcheck/main/docs/images/demo.gif" alt="PlumbCheck catching an agent that obeys a prompt injection hidden in a tool reply" width="720"></a>

**[PlumbCheck](https://github.com/stepan4002/plumbcheck)** is unit tests for what your AI agent *does*: replay tool calls from fixtures, block forbidden or unapproved actions, attack the agent with prompt injection, and compare models, with zero live tool calls.

[![Stars](https://img.shields.io/github/stars/stepan4002/plumbcheck?style=flat-square&logo=github&label=stars)](https://github.com/stepan4002/plumbcheck)
[![npm](https://img.shields.io/npm/v/plumbcheck?style=flat-square&logo=npm)](https://www.npmjs.com/package/plumbcheck)
[![PyPI](https://img.shields.io/pypi/v/plumbcheck?style=flat-square&logo=pypi&logoColor=white)](https://pypi.org/project/plumbcheck/)
[![MCP Registry](https://img.shields.io/badge/MCP_Registry-io.github.stepan4002%2Fplumbcheck-6E56CF?style=flat-square)](https://registry.modelcontextprotocol.io/v0/servers?search=plumbcheck)
[![GitHub Action](https://img.shields.io/badge/GitHub_Action-stepan4002%2Fplumbcheck@v1-2088FF?style=flat-square&logo=githubactions&logoColor=white)](https://github.com/marketplace/actions/plumbcheck)

```sh
npx plumbcheck init        # JS / TS agents
pip install plumbcheck     # Python agents
npx -y plumbcheck control  # let Claude or another assistant write and run the tests (MCP)
```

📊 Read the benchmark: [**The bigger model failed our prompt-injection tests by refusing to work**](https://stepan4002.github.io/plumbcheck/blog/tool-safety-benchmark.html) · ▶️ [Try it in your browser](https://stepan4002.github.io/plumbcheck/playground/)

---

## 🧰 The Plumbnote open-source toolbox

| | Project | What it does | Stack |
|:-:|---|---|---|
| 🧪 | **[PlumbCheck](https://github.com/stepan4002/plumbcheck)** | Regression tests for AI agents' tool calls, prompt-injection attacks, model comparison | ![JS](https://img.shields.io/badge/-JavaScript-F7DF1E?style=flat-square&logo=javascript&logoColor=black) ![Python](https://img.shields.io/badge/-Python-3776AB?style=flat-square&logo=python&logoColor=white) |
| 🚦 | **[PlumbGate](https://github.com/stepan4002/plumbgate)** | Default-deny approval policies, one-time human approvals and an audit log for agent tool calls | ![Python](https://img.shields.io/badge/-Python-3776AB?style=flat-square&logo=python&logoColor=white) |
| 🩺 | **[PlumbDoctor](https://github.com/stepan4002/plumbdoctor)** | Find the first broken handoff in a failed automation run, rank fixes, replay against regressions | ![Python](https://img.shields.io/badge/-Python-3776AB?style=flat-square&logo=python&logoColor=white) ![Qt](https://img.shields.io/badge/-Qt-41CD52?style=flat-square&logo=qt&logoColor=white) |
| 🔁 | **[PlumbCode](https://github.com/stepan4002/plumbcode)** | Hand a coding task between Claude Code, Codex, Kimi Code, OpenCode and local Ollama without losing it | ![Python](https://img.shields.io/badge/-Python-3776AB?style=flat-square&logo=python&logoColor=white) |
| 🔎 | **[PlumbScout](https://github.com/stepan4002/plumbscout)** | Catch every supplier price change: row-level diffs, alerts, scheduled scans, webhooks | ![Python](https://img.shields.io/badge/-Python-3776AB?style=flat-square&logo=python&logoColor=white) ![Qt](https://img.shields.io/badge/-Qt-41CD52?style=flat-square&logo=qt&logoColor=white) |
| ✍️ | **[PlumbStudio](https://github.com/stepan4002/plumbstudio)** | One product brief → reviewed, on-brand copy for email, social, LinkedIn and blog | ![Python](https://img.shields.io/badge/-Python-3776AB?style=flat-square&logo=python&logoColor=white) |
| 🏠 | **[PlumbCenter](https://github.com/stepan4002/plumbcenter)** | One hub to install, update and control every Plumbnote app | ![Python](https://img.shields.io/badge/-Python-3776AB?style=flat-square&logo=python&logoColor=white) |

**Also open source:** 🎙️ [FlowClone](https://github.com/stepan4002/flow-clone): free, on-device voice dictation for Windows and Android · 📝 [Writing Assistant](https://github.com/stepan4002/writing-assistant): private, offline grammar and style checker

---

## 🛠️ Tools I build with

<p align="center">
  <img src="https://skillicons.dev/icons?i=py,js,ts,nodejs,kotlin,qt,electron,react,nextjs,githubactions,git,linux,windows,vscode&perline=14" alt="Python, JavaScript, TypeScript, Node.js, Kotlin, Qt, Electron, React, Next.js, GitHub Actions, Git, Linux, Windows, VS Code" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Claude-D97757?style=for-the-badge&logo=anthropic&logoColor=white" alt="Claude" />
  <img src="https://img.shields.io/badge/Ollama-000000?style=for-the-badge&logo=ollama&logoColor=white" alt="Ollama" />
  <img src="https://img.shields.io/badge/MCP-6E56CF?style=for-the-badge&logoColor=white" alt="Model Context Protocol" />
  <img src="https://img.shields.io/badge/LangChain-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white" alt="LangChain" />
  <img src="https://img.shields.io/badge/OpenAI-412991?style=for-the-badge&logo=openai&logoColor=white" alt="OpenAI" />
</p>

---

## 📈 On GitHub

<p align="center">
  <img src="https://streak-stats.demolab.com?user=stepan4002&hide_border=true&background=00000000&ring=3024FF&fire=3024FF&currStreakLabel=3024FF&sideLabels=6B7280&dates=6B7280&sideNums=6B7280&currStreakNum=6B7280" alt="GitHub contribution streak" />
</p>

---

## 🤝 Work with Plumbnote

Need an agent, an automation or an integration that just works? **[Start a project on plumbnote.com](https://plumbnote.com)** or write to **[hello@plumbnote.com](mailto:hello@plumbnote.com)**. The studio works in English, French, Spanish, Czech, Slovak, Hungarian and Polish.

Want to contribute? Every Plumbnote repo has **good first issues**, and I reply quickly. Say hi in [PlumbCheck's Discussions](https://github.com/stepan4002/plumbcheck/discussions).

<div align="center">

<sub>⭐ If one of these tools saves you time, a star helps other people find it.</sub>

</div>
