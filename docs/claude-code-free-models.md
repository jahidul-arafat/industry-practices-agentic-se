# Claude Code with free models (Track 4, optional)

The **Claude Code** agent can run without a paid Claude plan. You point it at a provider that offers an Anthropic-compatible endpoint, and use that provider's free models.

This guide gives two free routes:

| Route | Free amount | Needs | Best for |
|---|---|---|---|
| **A. OpenRouter free models** | 50 requests a day, 20 a minute. (1,000 a day after a one-time purchase of 10 credits, which is optional and not free.) | Internet and a free OpenRouter account | Trying Claude Code on short tasks |
| **B. Ollama on your laptop** | Unlimited | Ollama **0.32.3 or later**, about 16 GB RAM, a 64k context window | Private work, no internet |

> **Read first.** Anthropic's documentation says it does not support routing Claude Code to non-Claude models. OpenRouter also warns that Claude Code is optimised for Anthropic models and may not work correctly with others. So this track is for exploring and comparing agents. Your team's required tools are still Track 1 (GitHub Copilot) and Track 2 (Ollama + Aider). See [agentic-toolchain.md](agentic-toolchain.md).

Facts and commands were checked against the official pages on 17 December 2026. Sources are at the end.

---

## Step 1. Install Claude Code

| System | Command |
|---|---|
| macOS, Linux, WSL | `curl -fsSL https://claude.ai/install.sh \| bash` |
| Windows (PowerShell) | `irm https://claude.ai/install.ps1 \| iex` |
| Windows (winget) | `winget install Anthropic.ClaudeCode` |
| macOS (Homebrew) | `brew install --cask claude-code` |

Check it: `claude --version`.

If you ever signed in to Claude Code with a Claude account, start `claude` once and type `/logout`. Otherwise it may keep using that account.

---

## Route A. OpenRouter free models

### A1. Get a free key

1. Create a free account at https://openrouter.ai (no card needed for free models).
2. Open **Keys** and create a key. It starts with `sk-or-`.
3. Do **not** buy credits. With a zero balance you can only use free models, so nothing can be charged.

### A2. Pick a free model

Open https://openrouter.ai/models?q=free and pick a model whose id ends in `:free` and that supports **tools** (Claude Code needs tool calling). On 17 Dec 2026 these were listed:

- `z-ai/glm-5.3:free`
- `google/gemma-4-31b-it:free`
- `google/gemma-4-26b-a4b-it:free`

Free models change often. Check the list each semester.

### A3. Configure Claude Code (same on every system)

Put the settings in your **user** settings file. Never put your key in a project file that is committed to Git.

| System | File |
|---|---|
| macOS, Linux | `~/.claude/settings.json` |
| Windows | `%USERPROFILE%\.claude\settings.json` |

If the file already exists, add only the `env` block. Replace the key and model:

```json
{
  "env": {
    "ANTHROPIC_BASE_URL": "https://openrouter.ai/api",
    "ANTHROPIC_AUTH_TOKEN": "sk-or-REPLACE-WITH-YOUR-KEY",
    "ANTHROPIC_API_KEY": "",
    "ANTHROPIC_MODEL": "z-ai/glm-5.3:free",
    "ANTHROPIC_DEFAULT_OPUS_MODEL": "z-ai/glm-5.3:free",
    "ANTHROPIC_DEFAULT_SONNET_MODEL": "z-ai/glm-5.3:free",
    "ANTHROPIC_DEFAULT_HAIKU_MODEL": "z-ai/glm-5.3:free",
    "CLAUDE_CODE_SUBAGENT_MODEL": "z-ai/glm-5.3:free",
    "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1"
  }
}
```

Why every model line points to the same free model: Claude Code switches between "opus", "sonnet" and "haiku" models for different jobs. Mapping all of them to a `:free` model makes sure nothing is ever sent to a paid model.

The base URL is `https://openrouter.ai/api`, **not** `.../api/v1`.

### A4. Test the key before starting Claude Code

macOS / Linux:

```bash
curl https://openrouter.ai/api/v1/messages \
  -H "Authorization: Bearer sk-or-REPLACE-WITH-YOUR-KEY" \
  -H "content-type: application/json" \
  -H "anthropic-version: 2023-06-01" \
  -d '{"model":"z-ai/glm-5.3:free","max_tokens":20,"messages":[{"role":"user","content":"Reply with OK"}]}'
```

Windows (PowerShell):

```powershell
$headers = @{ "Authorization" = "Bearer sk-or-REPLACE-WITH-YOUR-KEY"; "anthropic-version" = "2023-06-01" }
$body = '{"model":"z-ai/glm-5.3:free","max_tokens":20,"messages":[{"role":"user","content":"Reply with OK"}]}'
Invoke-RestMethod -Uri "https://openrouter.ai/api/v1/messages" -Method Post -Headers $headers -ContentType "application/json" -Body $body
```

**Expected:** a JSON reply containing the model's text. Each test uses one of your 50 daily requests.

### A5. Run it

```bash
cd your-team-repo
git switch -c agent/try-claude-code
claude
```

Inside Claude Code, type `/status`. It should show the OpenRouter base URL and your free model. Then give it a small task, for example: "Explain what this repository contains."

---

## Route B. Ollama on your laptop

### B1. Update Ollama

You need **Ollama 0.32.3 or later**. Older versions (for example 0.13.x) do not have the Claude-compatible endpoint or the `ollama launch` command.

- macOS / Linux: `curl -fsSL https://ollama.com/install.sh | sh`
- Windows (PowerShell): `irm https://ollama.com/install.ps1 | iex`

Check: `ollama --version`.

### B2. Give it a large enough context

Claude Code needs a context window of **at least 64,000 tokens**. Ollama's default is much smaller, and it silently drops anything longer. A large context uses a lot of memory, so this route suits laptops with 16 GB or more.

- macOS / Linux: quit the Ollama app, then run `OLLAMA_CONTEXT_LENGTH=64000 ollama serve`
- Windows (PowerShell): quit Ollama from the system tray, then run `$env:OLLAMA_CONTEXT_LENGTH="64000"; ollama serve`
- Or use the context slider in the Ollama app settings.

### B3. Start Claude Code through Ollama

The simplest way:

```bash
ollama launch claude
```

It asks you to pick a local model and starts Claude Code connected to it.

The manual way (macOS / Linux):

```bash
export ANTHROPIC_BASE_URL=http://localhost:11434
export ANTHROPIC_AUTH_TOKEN=ollama
export ANTHROPIC_API_KEY=""
claude --model qwen3.5
```

Windows (PowerShell):

```powershell
$env:ANTHROPIC_BASE_URL = "http://localhost:11434"
$env:ANTHROPIC_AUTH_TOKEN = "ollama"
$env:ANTHROPIC_API_KEY = ""
claude --model qwen3.5
```

Use a model that supports tools. Pull it first, for example `ollama pull qwen3.5`. Ollama's library shows a **tools** tag on suitable models. Small models are slower and make more mistakes in multi-step agent work; compare them with Track 1 as part of the lab.

Do not use Ollama's **cloud** models for course work. They need an Ollama account and their free limits are not published.

---

## Safety rules (same as every agent)

1. Work on a branch, never on `main`.
2. Read every diff before you accept it.
3. Approve commands one by one. Do not use auto-approve or "dangerously skip permissions" modes.
4. Keep keys in your user settings file only.
5. Interview notes and client documents go only to Route B (local), never to OpenRouter.
6. Log every session in the team's AI usage log.

## Troubleshooting

| Problem | Likely cause | Fix |
|---|---|---|
| `402` error from OpenRouter | Negative balance, or a paid model was requested | Use only `:free` model ids; map all model variables as in A3 |
| `429` error | Daily (50) or per-minute (20) limit reached | Wait, or switch to Route B or Track 1 |
| Claude Code asks you to log in | Base URL or token not loaded | Check the `env` block in your user settings file; restart `claude`; run `/status` |
| Claude Code still uses your Claude account | Old login | Type `/logout` in Claude Code |
| `404` from `localhost:11434/v1/messages` | Ollama is older than 0.32.3 | Update Ollama (B1) |
| Answers cut off or the agent forgets files | Context too small | Start Ollama with `OLLAMA_CONTEXT_LENGTH=64000` (B2) |
| Very slow on a laptop | Model too big for the memory | Use a smaller tools-capable model, or Route A / Track 1 |

## Sources (checked 17 December 2026)

- Claude Code setup: https://code.claude.com/docs/en/setup
- Claude Code LLM gateways: https://code.claude.com/docs/en/llm-gateway and https://code.claude.com/docs/en/llm-gateway-connect
- OpenRouter with Claude Code: https://openrouter.ai/docs/guides/claude-code
- OpenRouter free-model limits: https://openrouter.ai/docs/api-reference/limits
- OpenRouter free models: https://openrouter.ai/models?q=free
- Ollama with Claude Code: https://docs.ollama.com/integrations/claude-code
- Ollama Anthropic compatibility: https://docs.ollama.com/api/anthropic-compatibility
- Ollama context length: https://docs.ollama.com/context-length.md
- Ollama releases (0.32.3 notes mention both features): https://github.com/ollama/ollama/releases
