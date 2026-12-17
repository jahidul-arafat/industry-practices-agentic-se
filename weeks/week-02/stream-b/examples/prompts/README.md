# Saved prompts for Week 2

<!-- figure:start -->
<a href="https://thinking-automata.github.io/industry-practices-agentic-se/interactive/week-02-stream-b-examples-prompts.html"><img src="../../../../../docs/figures/week-02-stream-b-examples-prompts.svg" alt="Week 2 saved prompts. Click to open the interactive version." width="100%"></a>

*Click the figure to open the interactive version.*
<!-- figure:end -->

[← Examples](../README.md)

Save your team's real prompts in your repo too (for example `research/prompts/`).
A saved prompt is evidence for the AI usage log and lets anyone repeat the step.

| # | Prompt | Tool (track) | Data it sees | Used in |
|---|---|---|---|---|
| 01 | [Group notes into themes](01-group-notes.txt) | Local model, Ollama (Track 2) | Anonymised quotes | [Experiment 2](../../experiments.md#experiment-2-local-model-groups-the-notes-into-themes) |
| 02 | [Challenge the themes](02-challenge-themes.txt) | Local model (Track 2) | Anonymised quotes | Experiment 2 |
| 03 | [Labels and issues with gh](03-gh-issues-copilot.md) | Copilot CLI (Track 1) | Finding titles, labels, note IDs only | [Experiment 4](../../experiments.md#experiment-4-the-agent-creates-labels-and-issues-with-gh) |
| 04 | [Draft the stakeholder map](04-stakeholder-map.txt) | Aider + local model (Track 2) | Anonymised notes and themes | [Experiment 6](../../experiments.md#experiment-6-the-agent-drafts-the-stakeholder-map-you-fix-and-render-it) |
| 05 | [Draft the problem canvas v1](05-problem-canvas.txt) | Aider + local model (Track 2) | Anonymised notes and themes | [Experiment 7](../../experiments.md#experiment-7-the-agent-drafts-problem-canvas-v1-you-challenge-it) |
| 06 | [Explain-back and challenge](06-explain-back.md) | People first; local model for challenges | Depends on the step | Every experiment |

## How to send a prompt to the local model

```bash
python3 ask_local.py prompts/01-group-notes.txt interview-quotes.csv > agent-themes.csv
```

Run it from the examples folder. It works natively and inside the course image (see [ask_local.py](../ask_local.py)).
For prompts 04 and 05, Aider reads the files itself; paste the prompt text into Aider.

## The privacy rule

Interview notes never go to a cloud tool, even when anonymised.
Prompts 01, 02, 04 and 05 include notes, so they run **only** on the local model.
Prompt 03 goes to Copilot, so it sees only [findings.md](../findings.md): titles, labels and note IDs, with no quotes.
See the [AI tools policy](../../../../../policies/ai-tools-policy.md), rule 7.

## Tips for small local models

- Give one task at a time. A 3B model follows three rules better than ten.
- Ask for a fixed format (a CSV header, a Markdown table) so you can check it with a script.
- Real runs on the sample notes are in [agent-run/](../agent-run/README.md). Read them before you trust your own.
