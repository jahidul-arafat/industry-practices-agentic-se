# Team NN: <project name>

> Replace `NN` and `<project name>`. Then delete this line.

**Course:** Industry Practices in Agentic Software Engineering (MBSTU CSE, with Orangebd)
**Problem:** <one sentence from the problem pack>
**Mentor(s):** <names>

## Team

| Name | GitHub username | Role until Gate 1 |
|---|---|---|
|  |  | Product owner (client voice) |
|  |  | Scrum master / facilitator |
|  |  | Process analyst |
|  |  | Designer |
|  |  | Quality and release lead |

## What is in this repository

| Path | What it holds |
|---|---|
| `CHARTER.md` | Our team charter: goal, roles and working agreements |
| `AI_USAGE_LOG.md` | Every use of an AI tool for project work (5% of the mark) |
| `docs/` | Problem canvas, interview notes, process models, decisions |
| `docs/setup-checks/` | Each member's setup-check output from Week 1 |
| `reflections/<github-username>/` | Each member's weekly reflection |
| `hello/` | Hello checks and their tests, written by your AI agent in Week 1 (Experiment 4) |
| `fees/` | Practice code with a deliberate bug, fixed with the local agent (Experiment 5) |

## Quick check

After Experiment 4, run these from the top folder of this repository:

```bash
python3 hello/hello.py
python3 -m unittest discover -s hello -v
node hello/hello.js
node --test hello/hello.test.js
```

On Windows, use `python` (or `py`) instead of `python3`.
The hello programs print `OK` and all tests pass when your setup is good.

## How we work

- Agents do the labour; we brainstorm, understand, explain and decide. Every task follows **Ask → Inspect → Explain → Challenge and improve → Log**.
- All work goes through a branch and a pull request. Nobody, and no agent, pushes straight to `main`.
- We read every diff an agent makes before we accept it. If we cannot explain a change, we do not keep it.
- We approve agent commands one at a time. No auto-approve modes.
- Interview notes and client documents go only to the local model (Track 2).
- Every agent session for project work gets a row in `AI_USAGE_LOG.md`.
- Every pull request is reviewed by at least one teammate before it is merged.
- Never commit passwords, API keys, tokens or real personal data.
