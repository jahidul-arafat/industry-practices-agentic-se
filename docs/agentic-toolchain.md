# Agentic toolchain (free for every student)

This is an agentic software engineering course. Students work **with an AI coding agent from the first lab**, not only from Week 9.

Every required tool below is **free**. No student pays anything and no credit card is needed.
Prices and free limits change often. The facts here were checked against the official pages on **17 December 2026**. Check them again before each semester.

## The learning method: the AI does, students explain

The course is fully agentic and aimed at graduates of 2028 and later. It does not teach the traditional, by-hand way of software engineering. No whiteboards, sticky notes, paper or hand-typed boilerplate. Brainstorming, mapping, diagrams, documents, tests and code are all produced with an AI assistant or agent. Agents do most of the labour; students **brainstorm** with them, **understand** and **explain** what was produced, and **decide** what to keep.

Every task in both streams follows the same five steps:

| Step | What students do | Evidence |
|---|---|---|
| 1. **Ask** | Give the AI a clear goal, context and constraints. | The prompt, saved in the repo or the usage log |
| 2. **Inspect** | Read everything it produced: every idea, diagram, diff and test. | Review comments |
| 3. **Explain** | In the team, each member explains one part in their own words: what it does, why, and what could be wrong. | Short explanation note or discussion summary |
| 4. **Challenge and improve** | Find at least one weakness (wrong fact, missing case, bad design), get the AI to fix it, and **decide** what to keep, reject or redirect. | The before/after change and the decision |
| 5. **Log** | Record it in the AI usage log. | Log row |

Marks go to **understanding and judgement**, not to typing. In vivas, gate reviews and code reviews, students must explain any part of their work. Work nobody can explain counts against the team.

In Stream A this applies to exercises only. The Stream A lead's teaching stays non-technical, with no tool training and no coding. During exercises, groups brainstorm with an AI chat assistant (Copilot Chat, a free cloud assistant, or the local model), then discuss and critique what it produced.

## The three tracks

Every student sets up **Track 1 and Track 2** in Week 1. Track 3 is optional.

| Track | What | Why | Cost |
|---|---|---|---|
| **1. Cloud agent (main)** | **GitHub Copilot** in VS Code (agent mode) and **GitHub Copilot CLI** in the terminal | Strongest free agent; works in the editor and the terminal; built into GitHub, which the course uses for everything | Free. Copilot Free needs no credit card. Verified students get **Copilot Student** free through GitHub Education. |
| **2. Local agent (offline)** | **Ollama** running a small coding model (**Qwen2.5-Coder**) on the laptop, driven by the **Aider** terminal agent | No limits, works without internet, and data never leaves the laptop. Use it for anything sensitive. | Free and open source |
| **3. Optional extras** | Google **Antigravity** (agent IDE and CLI), OpenAI **Codex CLI** | Compare agents; keep working if Copilot's monthly allowance runs out | Free plans exist; their limits are not published in detail |

**Claude Code** needs a paid Claude plan when used with Claude models. Orangebd may sponsor seats for some teams. All labs must work with Tracks 1 and 2.

### Track 4 (optional): Claude Code with free models

The Claude Code CLI can also be pointed at another provider's Anthropic-compatible endpoint. Then no Claude plan is needed, and the provider's free models are used. Two free routes were confirmed:

| Route | Free amount | Setup | Notes |
|---|---|---|---|
| **OpenRouter free models** (e.g. `z-ai/glm-5.3:free`) | 50 requests/day; 1,000/day after a one-time purchase of 10 credits | `ANTHROPIC_BASE_URL=https://openrouter.ai/api`, `ANTHROPIC_AUTH_TOKEN=<OpenRouter key>`, `ANTHROPIC_API_KEY=""`, `ANTHROPIC_MODEL=<free model id>` | One agent task uses several requests, so 50/day runs out fast |
| **Ollama on the laptop** | Unlimited | `ollama launch claude` (or `ANTHROPIC_BASE_URL=http://localhost:11434`, `ANTHROPIC_AUTH_TOKEN=ollama`, `ANTHROPIC_API_KEY=""`) | Needs a 64k+ context window; too heavy for most 8 GB laptops |

Put keys in `~/.claude/settings.json` (under `env`) or shell variables, never in a project file that is committed.

**Caveats, from the official docs:** Anthropic states that it does not support routing Claude Code to non-Claude models through a gateway. OpenRouter warns that Claude Code is optimised for Anthropic models and may not work correctly with other providers. So Track 4 is for exploring and comparing agent tools, not for work a team depends on. Full step-by-step setup: [Claude Code with free models](claude-code-free-models.md). Paid providers with Anthropic-compatible endpoints (DeepSeek, Z.ai GLM Coding Plan, Kimi) are out of scope because they are not free.

Sources: https://code.claude.com/docs/en/llm-gateway , https://code.claude.com/docs/en/llm-gateway-connect , https://openrouter.ai/docs/guides/claude-code , https://openrouter.ai/docs/api-reference/limits , https://docs.ollama.com/integrations/claude-code

## Which model on which laptop (Track 2)

| Laptop memory | Model | Download size |
|---|---|---|
| 8 GB | `qwen2.5-coder:3b` | 1.9 GB |
| 16 GB or more | `qwen2.5-coder:7b` | 4.7 GB |
| Very old or slow laptop | `qwen2.5-coder:1.5b` | 1.0 GB |

A GPU is not needed. Ollama uses the CPU if there is no GPU; it is slower but works.
Ollama's default context is 4,096 tokens and it silently drops anything longer. Start it with a larger context for agent work: `OLLAMA_CONTEXT_LENGTH=8192 ollama serve`.
Small models are weaker than cloud models at multi-step agent work. Students compare both on purpose: knowing when a small local model is enough is an industry skill.

## Which track to use when

| Situation | Use |
|---|---|
| Normal coding, docs, tests, Git work | Track 1 (Copilot) |
| Interview notes, client documents, anything with personal or confidential data (even anonymised) | Track 2 (local model only) |
| No internet, or Copilot allowance used up | Track 2 |
| Comparing agents for a lab report | Track 1 vs Track 2 vs Track 3 |

## How agents are used each week

| Weeks | Agent work in Stream B |
|---|---|
| 1 | Set up Tracks 1 and 2. Ask the agent to explain the team repo, write and run the hello checks, and fix a deliberate bug. Review every change it makes. |
| 2 | Local agent groups interview notes into themes. Copilot CLI creates labels and issues with `gh`. Agent drafts the stakeholder map. Every theme is checked against real quotes. |
| 3–8 | Agents help draft personas, journey maps, BPMN descriptions and user stories; students verify against evidence. Week 7 adds Lovable (free plan: 5 build credits per day). |
| 9–11 | Build the product with the agent: specification first, small steps, review every diff, tests before merge, AI usage log. |
| 12–14 | Agent-assisted accessibility checks, documentation and demo preparation. |

## Safety rules for agents

These add to the [AI tools policy](../policies/ai-tools-policy.md).

1. **Work on a branch.** Never let an agent work directly on `main`.
2. **Read every diff** before you accept it. If you cannot explain a change, do not keep it.
3. **Approve commands one by one.** Do not turn on "auto-approve" or "yolo" modes in this course.
4. **No secrets in prompts or files.** Keep keys and passwords out of the repo (`.env` is in `.gitignore`).
5. **Sensitive data stays local.** Interview notes and client documents go only to the Track 2 local model.
6. **Log it.** Every agent session used for project work gets a row in the AI usage log.

## Official sources (checked 17 Dec 2026)

- GitHub Copilot plans: https://github.com/features/copilot/plans and https://docs.github.com/en/copilot/about-github-copilot/plans-for-github-copilot
- Copilot for students: https://docs.github.com/en/copilot/how-tos/copilot-on-github/set-up-copilot/enable-copilot/set-up-for-students
- Copilot CLI install: https://docs.github.com/en/copilot/how-tos/set-up/install-copilot-cli
- Ollama download: https://ollama.com/download ; context length: https://docs.ollama.com/faq.md
- Qwen2.5-Coder models: https://ollama.com/library/qwen2.5-coder
- Aider install: https://aider.chat/docs/install.html ; Aider with Ollama: https://aider.chat/docs/llms/ollama.html
- Google Antigravity pricing: https://antigravity.google/pricing/
- OpenAI Codex CLI: https://github.com/openai/codex
- Claude Code (paid plans only): https://code.claude.com/docs/en/setup
- Lovable pricing: https://lovable.dev/pricing
