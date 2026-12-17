# Real agent runs on the sample notes

> **Fictional notes, real model output.** These files are the unedited output of local models on the fictional trade licence notes. They were produced on the course author's Mac on 17 December 2026 with Ollama 0.13.5.
> The course model `qwen2.5-coder` was not installed on that machine, and no model was downloaded for this page. Two models already on the machine were used instead: **llama3.2:3b** (a small model, like `qwen2.5-coder:3b` on an 8 GB laptop) and **qwen2.5:14b** (a larger model).
> Your output will be different. Models give different answers each run. That is why every answer is checked.

<!-- figure:start -->
<a href="https://thinking-automata.github.io/industry-practices-agentic-se/interactive/week-02-stream-b-examples-agent-run.html"><img src="../../../../../docs/figures/week-02-stream-b-examples-agent-run.svg" alt="Real agent runs on the sample notes. Click to open the interactive version." width="100%"></a>

*Click the figure to open the interactive version.*
<!-- figure:end -->

[← Examples](../README.md)

## How the runs were made

The prompt file and the quotes file were joined and sent to the model:

```bash
cat prompts/01-group-notes.txt interview-quotes.csv | ollama run llama3.2:3b > agent-run/llama3.2-3b-themes.csv
```

Each result was then checked with the deterministic cross-check:

```bash
python3 affinity.py interview-notes.csv --compare agent-run/llama3.2-3b-themes.csv
```

## Run 1: grouping with a small model (llama3.2:3b)

Files: [llama3.2-3b-themes.csv](llama3.2-3b-themes.csv) · [cross-check](compare-llama3.2-3b.txt)

What the cross-check and reading the quotes showed:

| Problem | Evidence |
|---|---|
| It grouped by **who spoke**, not by **what the problem is** | 5 of 7 themes use notes from one interview only (marked `WEAK`) |
| Theme names do not match the quotes | `stakeholder-experience` says "missing documents" but cites booth hours (S1-03, A1-02) and peak load (O1-01) |
| Wrong evidence | `citizen-information` cites A1-05, which is about the daily bank list, not about agents |
| Notes left out | S1-02 and O1-06 are in no theme |
| Team themes missed | manual-handoffs, agents, unclear-requirements, many-visits |
| Format | No header row, and spaces after commas (the cross-check accepts this) |

It invented no note IDs. That is good, but it does not make the themes right.

## Run 2: the challenge step with the same small model

Files: [llama3.2-3b-themes-v2.csv](llama3.2-3b-themes-v2.csv) · [cross-check](compare-llama3.2-3b-v2.txt)

The team sent the problems above back with [prompt 02](../prompts/02-challenge-themes.txt).
The answer got **worse**: it lost the CSV format and put theme names where note IDs belong.
The cross-check reports `Invented note IDs in total: 3` and `Notes the agent did not use` lists all 20 notes.

**Lesson:** a small model can fail at a task with many rules. When that happens:

1. Do not accept the output, even if it looks tidy.
2. Make the task smaller (for example, one theme at a time), or
3. Use a larger local model (`qwen2.5-coder:7b` on a 16 GB laptop), or
4. Split the job: ask for one theme at a time, then let the cross-check combine the results.

## Run 3: grouping with a larger model (qwen2.5:14b)

Files: [qwen2.5-14b-themes.csv](qwen2.5-14b-themes.csv) · [cross-check](compare-qwen2.5-14b.txt)

Much better: correct format, every theme uses two or more interviews, and no invented IDs.
But the cross-check still shows gaps:

- Six notes were not used, including O1-02, A1-04 and A1-05, which describe the hand-offs.
- So the team's strongest theme, **manual-handoffs** (5 notes, 3 interviews), is missing.
- `annual-processing-bulk` mixes peak load with missing papers and many visits. The team must split it.

**Lesson:** a bigger model makes fewer mistakes, not zero. The team's check is still required.

## Run 4: stakeholder map draft (llama3.2:3b)

File: [llama3.2-3b-stakeholder-map-draft.md](llama3.2-3b-stakeholder-map-draft.md)

Made with [prompt 04](../prompts/04-stakeholder-map.txt). The notes and team themes were pasted into the prompt, because Aider was not installed on the authoring machine.
Compare it with the team's reviewed map in [stakeholder-map.md](../stakeholder-map.md).

| Problem | Why it matters |
|---|---|
| The Mermaid code is invalid: node IDs contain spaces (`shop owner[Shop Owner]`), and the arrows use `-->|label|>`, which is not Mermaid syntax | GitHub will show an error instead of a diagram. Always render it. |
| Arrows are labelled with theme names (`peak-load`), not flows ("pays cash before 1 PM") | A stakeholder map shows who passes what to whom |
| Ward office, bank and signing officer are missing; the agent (middleman) is not a node | The map hides half of the process |
| The table cites `O2-01`, a note that does not exist | Invented evidence |
| Subgraphs are one per person, not one per organisation | The prompt's rule was ignored |

**Lesson:** treat the draft as a first idea. Tell the agent exactly what is wrong, render the result, and explain every arrow from a note before you accept it.
