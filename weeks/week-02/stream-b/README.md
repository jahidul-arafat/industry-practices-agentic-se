# Week 2, Stream B: From interviews to a tracked problem

<!-- figure:start -->
<a href="https://thinking-automata.github.io/industry-practices-agentic-se/interactive/week-02-stream-b.html"><img src="../../../docs/figures/week-02-stream-b.svg" alt="Week 2 · Stream B: from interviews to a tracked problem. Click to open the interactive version." width="100%"></a>

*Click the figure to open the interactive version.*
<!-- figure:end -->

**Lead:** Orangebd subject-matter expert (SME), with each team's mentor
**Length:** 1 hour lab + mentor check-in (about 20 minutes per team, same week)
**Format:** hands-on, in teams, laptops open, inside the course Docker image. Agents do the labour; students brainstorm, understand, explain and decide.

[← Week 2 overview](../README.md) · [Experiments](experiments.md) · [Examples](examples/README.md) · [Saved prompts](examples/prompts/README.md)

## Why this lab matters

In Stream A students learned to ask good questions and look for root causes.
This lab turns interviews into evidence the whole team can see and track.
AI agents do most of the work: a local model groups the notes, Copilot CLI creates the GitHub issues, and an agent drafts the stakeholder map and the problem canvas.
The students' job is the part an agent cannot do: check every claim against what stakeholders really said, and explain it.
This is the start of the evidence for **Gate 1** in Week 5.

## The learning method

Every task follows the five steps of the [learning method](../../../docs/agentic-toolchain.md):

| Step | In this lab |
|---|---|
| **Ask** | Use a saved prompt from [examples/prompts/](examples/prompts/README.md) |
| **Inspect** | Read every theme, command, arrow and canvas cell; run the cross-check script |
| **Explain** | Each member explains one part, with the note that proves it |
| **Challenge, improve and decide** | Find what the agent got wrong, tell it exactly what to fix, and decide what to keep |
| **Log** | One row in `AI_USAGE_LOG.md` per AI-assisted task |

## Which tool for which data

| Task | Tool | Why |
|---|---|---|
| Group interview notes into themes | Local model: Ollama + `qwen2.5-coder` (Track 2) | Notes never leave the laptop |
| Cross-check the grouping | [`affinity.py`](examples/affinity.py) (no AI) | Deterministic; same answer every time |
| Labels, issues, project board | Copilot CLI with `gh` (Track 1) | Sees only finding titles, labels and note IDs |
| Stakeholder map, problem canvas | Aider + local model (Track 2) | Drafts from notes, so it stays local |
| Stream A exercise (fictional case) | Any AI chat assistant | No real data involved |

**Privacy rule (AI tools policy, rule 7):** interview notes never go to a cloud tool, even when anonymised.

**Optional Track 4.** Teams that want to compare agents may try Claude Code pointed at free OpenRouter models or local Ollama. Anthropic does not support routing Claude Code to non-Claude models, and the free OpenRouter quota is small. Use it only for comparison, never for work the team depends on, and never with interview notes through OpenRouter. See the [toolchain guide](../../../docs/agentic-toolchain.md#track-4-optional-claude-code-with-free-models).

## Learning goals

By the end of the lab students can:

1. Plan a stakeholder interview with the mentor, using an interview guide.
2. Use a local model to group anonymised notes into themes, and check every theme against real quotes.
3. Use a deterministic script to cross-check an AI's grouping, and explain the differences.
4. Direct Copilot CLI to create labels and issues with `gh`, approving each command.
5. Organise issues on a GitHub Projects board with Status columns.
6. Get an agent to draft a Mermaid stakeholder map and a problem canvas v1, then correct them.
7. Explain any part of the result and log the AI use.

## Before the lab

**SME**

- Check that every team has a GitHub repo from Week 1 and that the SME and mentor are collaborators.
- Check that most students can start the course image and that `course-check` passes. Ollama runs on each laptop, outside the container.
- Run `course-portal` in the image on the projector laptop to show this week's quiz at http://localhost:8080/quiz/week-02.
- Run [`scripts/check-setup.sh`](scripts/check-setup.sh) on your own laptop.
- Read the real agent runs in [examples/agent-run/](examples/agent-run/README.md). Use them to show what goes wrong.
- Agree with mentors which stakeholders each team can interview this week, and how contact is arranged.

**Students** (sent with the Week 1 homework)

- **Easiest:** start the course Docker image, run `course-check`, then `gh auth refresh -s project` and `bash /course/weeks/week-02/stream-b/scripts/check-setup.sh`. See the "Easiest path" in the setup guides: [macOS](setup/macos.md), [Windows](setup/windows.md), [Linux](setup/linux.md).
- **Alternative:** a native install, from the same guides. Run `bash weeks/week-02/stream-b/scripts/check-setup.sh` (macOS/Linux) or the [PowerShell version](scripts/check-setup.ps1) on Windows.

## Lab plan (60 minutes)

| Time | Minutes | Block | Experiments |
|---|---|---|---|
| 0:00 | 5 | Setup check; helpers fix FAILs | [1](experiments.md#experiment-1-install-and-authenticate-gh) |
| 0:05 | 7 | Plan the interviews with the AI; mentor reviews | — |
| 0:12 | 15 | Local model groups the sample notes; cross-check with `affinity.py`; explain the differences | [2](experiments.md#experiment-2-local-model-groups-the-notes-into-themes), [3](experiments.md#experiment-3-cross-check-the-agent-with-affinitypy) |
| 0:27 | 13 | Copilot CLI creates labels and issues; project board | [4](experiments.md#experiment-4-the-agent-creates-labels-and-issues-with-gh), [5](experiments.md#experiment-5-build-a-projects-board-with-status-columns) |
| 0:40 | 12 | Agent drafts the stakeholder map; teams fix and render it | [6](experiments.md#experiment-6-the-agent-drafts-the-stakeholder-map-you-fix-and-render-it) |
| 0:52 | 5 | Log and explain-back | [8](experiments.md#experiment-8-write-the-ai-usage-log-rows-and-the-explain-back-note) |
| 0:57 | 3 | Wrap-up and homework | [homework](../homework.md) |

Experiment 7 (problem canvas) is done after the real interviews, as homework.

### Block 1. Setup check (5 min)

Everyone runs the check script.
Pair a student whose check passes with one whose check fails.
Most failures are "open a new terminal", "run `gh auth refresh -s project`" or "start Ollama".

### Block 2. Plan the interviews with the AI (7 min)

Show the sample [interview guide](examples/interview-guide.md).
Each team asks an AI assistant to adapt it to their problem.
The problem pack is a client document, so use the **local model** for this.

> "Here is our interview guide template and a short description of our problem. Adapt the goal and write 8 open questions about how the process works today. Do not suggest a solution. Mark any question that could be leading."

Then the team **inspects**: removes leading and future-tense questions, and checks the consent script is unchanged.
The mentor reviews the guide before any interview.

**Interview rules for this course**

- The mentor arranges every contact with a client organisation. Students do not contact officials on their own.
- Interviews are human: no AI in the room. Ask for consent and write "consent: yes" in the notes. No audio recording unless the person agrees and the mentor approves.
- Remove names, phone numbers, NID numbers, addresses and shop or office names before notes go into the repo.
- Keep the repo **private**.

### Block 3. From notes to themes (15 min)

1. Teams send the sample quotes to the local model with [prompt 01](examples/prompts/01-group-notes.txt) and [`ask_local.py`](examples/ask_local.py) (Experiment 2).
2. They run the cross-check: `python3 affinity.py interview-notes.csv --compare agent-themes.csv` (Experiment 3).
3. Show the real runs in [agent-run/](examples/agent-run/README.md): the 3B model grouped notes by speaker, the challenge made it worse, and the 14B model still missed the strongest theme.
4. Ask each team: "Which agent theme would you keep? Show me the quote."

Key message: the agent is fast at a first draft. The script is exact at counting. Only people can judge meaning.

### Block 4. Issues and the board, by agent (13 min)

Demo on the projector, then teams repeat in a **practice repo**:

1. Start `copilot` in the practice repo folder with `findings.md` and `labels.tsv` (Experiment 4, [prompt 03](examples/prompts/03-gh-issues-copilot.md)).
2. Approve each `gh` command one at a time. Read it aloud before approving.
3. Compare with `bootstrap_issues.sh --dry-run`. Ask: "What does `--force` do? What happens if we run this twice?"
4. Ask Copilot to create the project and add the issues (Experiment 5). Set up the Status columns on the web.

Suggested Status columns for the research phase:

| Column | Meaning |
|---|---|
| Inbox | New finding or question, not yet discussed |
| To verify | Needs another source, or an answer from the mentor or client |
| Confirmed | Finding with at least two sources |
| Answered | Question with an answer recorded in the issue |

### Block 5. Stakeholder map (12 min)

1. Teams create a branch and start Aider with the local model and [prompt 04](examples/prompts/04-stakeholder-map.txt) (Experiment 6).
2. They render the draft in VS Code, tell Aider exactly what is wrong, and decide when it is right.
3. Show the real 3B draft in [agent-run/](examples/agent-run/README.md#run-4-stakeholder-map-draft-llama323b): invalid Mermaid, theme names as arrows, an invented note ID.
4. Each student explains two arrows of their fixed map.

### Block 6. Log and explain-back (5 min)

Each team adds one log row per AI-assisted task (Experiment 8).
Pick one student per team at random to explain one theme, one issue and one arrow to the SME.

### Block 7. Wrap-up (3 min)

Walk through the [homework](../homework.md).
Interviews happen this week with the mentor. After the interviews, teams repeat the same agent workflow on their real notes.

## Mentor check-in (about 20 minutes per team)

- [ ] Interview guide reviewed and approved (AI draft checked by the team)
- [ ] Three or more stakeholders agreed, with at least two different roles, and dates set
- [ ] Consent script ready; team knows the anonymisation rules
- [ ] Team knows that notes go only to the local model
- [ ] Repo is private; mentor and SME are collaborators
- [ ] Labels and issue templates in the repo; project board linked
- [ ] Agents work on branches; commands approved one by one
- [ ] AI usage log has this week's rows

After the interviews, the mentor spends five minutes on the board: is every finding backed by a quote? Ask one student to explain one agent-drafted part without notes.

## Files for this lab

- Setup: [macOS](setup/macos.md) · [Windows](setup/windows.md) · [Linux](setup/linux.md)
- Scripts: [check-setup.sh](scripts/check-setup.sh) · [check-setup.ps1](scripts/check-setup.ps1)
- [Examples](examples/README.md) (fictional trade licence renewal) and [saved prompts](examples/prompts/README.md)
- [Real agent runs](examples/agent-run/README.md)
- [Experiments](experiments.md)
- [Homework](../homework.md)
