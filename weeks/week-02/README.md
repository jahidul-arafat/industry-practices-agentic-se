# Week 2: Thinking before building

<!-- figure:start -->
<a href="https://thinking-automata.github.io/industry-practices-agentic-se/interactive/week-02.html"><img src="../../docs/figures/week-02.svg" alt="Week 2: Thinking before building. Click to open the interactive version." width="100%"></a>

*Click the figure to open the interactive version.*
<!-- figure:end -->

[← Course overview](../../README.md) · [← Week 1](../week-01/) · [Week 3 →](../week-03/)

In Week 1 your team received a real (anonymised) Orangebd problem.
You also set up your AI agents: GitHub Copilot (Track 1) and a local model with Ollama and Aider (Track 2).
This week you slow down on purpose.
You learn to find the real problem before you design anything.
Then you talk to the people who live with the problem.
Agents do the labour: themes, GitHub issues, the stakeholder map and the problem canvas.
You brainstorm with them, understand and explain what they produced, and decide what to keep.
Every claim is checked against what people really said.

**How we work:** agents do the labour; students brainstorm, understand, explain and decide.
This course prepares graduates of 2028 onward, who will work alongside agents every day.
Nothing is done the old way by hand: no whiteboards, sticky notes, paper or hand-typed boilerplate.
Every task follows **Ask → Inspect → Explain → Challenge, improve and decide → Log**.
See the [learning method and free toolchain](../../docs/agentic-toolchain.md).

## Start here: the course image

The easiest way to do this week is the course Docker image. It has `gh`, Copilot CLI, Aider, Python 3.12 and every Week 2 file at `/course/weeks/week-02`.

1. Start the image ([how](stream-b/setup/macos.md#easiest-path-use-the-course-image-recommended); Windows and Linux guides have the same section).
2. Run `course-check`, then `gh auth refresh -s project` (new this week).
3. Copy the examples somewhere you can write: `cp -r /course/weeks/week-02/stream-b/examples /workspace/week2-examples`.
4. Take the quiz: run `course-portal`, then open http://localhost:8080/quiz/week-02.

Ollama (the local model) runs on your own computer; the container reaches it at `host.docker.internal:11434`.
No Docker? Each setup guide also has a native install.

## Goals for this week

By the end of the week you can:

1. Tell a client's request apart from the client's real problem.
2. Use first principles, the iceberg model and the 5 Whys to move from symptoms to root causes, and judge an AI's version of them.
3. Ask open questions and run a respectful, human stakeholder interview.
4. Use a local model to group anonymised notes into themes, and check every theme against real quotes.
5. Cross-check an AI's grouping with a deterministic script, and explain the differences.
6. Direct Copilot CLI to track findings and questions as GitHub Issues on a Projects board, approving each command.
7. Get an agent to draft a Mermaid stakeholder map and a problem canvas v1, then correct them.
8. Explain any part of your team's work and log every AI use.

## Class schedule

| Session | Length | Lead | Topic |
|---|---|---|---|
| Stream A | 2 hours | Md. Shamim Hossain (Orangebd) | Thinking before building: problem before solution, first principles, systems thinking, asking the right questions, stakeholder interviews. Exercise: an AI chat assistant drafts the 5 Whys, iceberg and interview questions; teams critique and explain; human interview role-play. |
| Stream B | 1 hour lab | Orangebd SME | From interviews to a tracked problem: the local model groups notes, `affinity.py` cross-checks it, Copilot CLI creates issues and the board, Aider drafts the stakeholder map; students verify, explain and log |
| Mentor check-in | about 20 minutes per team | Team mentor | Approve the interview guide, agree stakeholders, check the privacy rule and the board |
| Interviews | during the week | Team + mentor | At least three stakeholders, face to face; no AI in the room |

## Files

**Stream A: Thinking before building** (non-technical)

- [Session plan](stream-a/README.md)
- [Discussion questions](stream-a/discussion-questions.md)
- [In-class exercise: 5 Whys, iceberg, interview role-play](stream-a/exercise.md)

**Stream B: From interviews to a tracked problem** (hands-on)

- [Lab plan](stream-b/README.md)
- Setup guides: [macOS](stream-b/setup/macos.md) · [Windows](stream-b/setup/windows.md) · [Linux](stream-b/setup/linux.md)
- Setup checks: [check-setup.sh](stream-b/scripts/check-setup.sh) (macOS/Linux) · [check-setup.ps1](stream-b/scripts/check-setup.ps1) (Windows)
- [Experiments](stream-b/experiments.md) (eight, numbered, each ending in an explain-back and a log row)
- [Examples](stream-b/examples/README.md): a fictional trade licence renewal case
  - [Saved prompts](stream-b/examples/prompts/README.md) · [Real agent runs and what went wrong](stream-b/examples/agent-run/README.md)
  - [Interview guide](stream-b/examples/interview-guide.md)
  - Interview notes: [01 shop owner](stream-b/examples/interviews/interview-01-shop-owner.md) · [02 licence officer](stream-b/examples/interviews/interview-02-licence-officer.md) · [03 accounts clerk](stream-b/examples/interviews/interview-03-accounts-clerk.md)
  - [Raw quotes (CSV)](stream-b/examples/interview-quotes.csv) · [Verified notes (CSV)](stream-b/examples/interview-notes.csv) · [affinity.py](stream-b/examples/affinity.py) · [its output](stream-b/examples/affinity-output.txt)
  - [Filled problem canvas](stream-b/examples/problem-canvas.md)
  - [Stakeholder map (Mermaid)](stream-b/examples/stakeholder-map.md)
  - Issue templates: [finding](stream-b/examples/.github/ISSUE_TEMPLATE/finding.md) · [question](stream-b/examples/.github/ISSUE_TEMPLATE/question.md)
  - [Findings for Copilot](stream-b/examples/findings.md) · [Labels](stream-b/examples/labels.tsv) · [Sample issues](stream-b/examples/sample-issues.tsv) · [bootstrap_issues.sh](stream-b/examples/bootstrap_issues.sh)

**Both streams**

- [Homework](homework.md) (due before Week 3; feeds Gate 1)
- [Quiz](quiz.json): 15 MCQs on judging agent output. In the image: `course-portal`, then http://localhost:8080/quiz/week-02
- Slides: [PDF](slides/week-02-slides.pdf) · [LaTeX source](slides/week-02-slides.tex)

**Course files used this week**

- [Problem canvas template](../../templates/problem-canvas.md)
- [AI usage log template](../../templates/ai-usage-log.md)
- [Weekly reflection template](../../templates/weekly-reflection.md)
- [AI tools policy](../../policies/ai-tools-policy.md) (rule 7: agents work safely; notes stay local)
- [Learning method and free toolchain](../../docs/agentic-toolchain.md)

## Files and datasets

Everything students need is in this folder, so it is also in the course image at `/course/weeks/week-02/`.
The portal lists every dataset at http://localhost:8080/datasets.

| File | Kind | What it is |
|---|---|---|
| [stream-b/examples/interview-quotes.csv](stream-b/examples/interview-quotes.csv) | Dataset | 20 anonymised quotes, no tags: input for the local model |
| [stream-b/examples/interview-notes.csv](stream-b/examples/interview-notes.csv) | Dataset | The same quotes with the team's verified theme tags |
| [stream-b/examples/findings.md](stream-b/examples/findings.md) | Dataset | Finding titles, labels and note IDs: the only research file Copilot may see |
| [stream-b/examples/labels.tsv](stream-b/examples/labels.tsv) | Dataset | 10 labels for findings, questions, stakeholders and themes |
| [stream-b/examples/sample-issues.tsv](stream-b/examples/sample-issues.tsv) | Dataset | 8 sample issues (5 findings, 3 questions) |
| [stream-b/examples/interviews/interview-01-shop-owner.md](stream-b/examples/interviews/interview-01-shop-owner.md) | Dataset | Interview notes 01 (02 and 03 are in the same folder) |
| [stream-b/examples/agent-run/README.md](stream-b/examples/agent-run/README.md) | Dataset | Real local-model outputs and cross-check reports |
| [stream-b/examples/affinity-output.txt](stream-b/examples/affinity-output.txt) | Expected output | What affinity.py prints on the sample |
| [stream-b/examples/prompts/README.md](stream-b/examples/prompts/README.md) | Prompts | Six saved prompts for this week's agent tasks |
| [stream-b/examples/ask_local.py](stream-b/examples/ask_local.py) | Script | Sends a prompt and data files to the local model |
| [stream-b/examples/affinity.py](stream-b/examples/affinity.py) | Script | Counts verified themes; --compare cross-checks an agent |
| [stream-b/examples/bootstrap_issues.sh](stream-b/examples/bootstrap_issues.sh) | Script | Fixed script that creates the labels and issues; --dry-run to compare with the agent |
| [stream-b/scripts/check-setup.sh](stream-b/scripts/check-setup.sh) | Script | Week 2 check: gh, project scope, local model (PowerShell version next to it) |
| [stream-b/examples/.github/ISSUE_TEMPLATE/finding.md](stream-b/examples/.github/ISSUE_TEMPLATE/finding.md) | Template | Issue templates: finding and question |
| [quiz.json](quiz.json) | Quiz | 15 MCQs, served by course-portal at /quiz/week-02 |

## Student checklist

**Before the Stream B lab**

- [ ] The course image starts and `course-check` passes (or a native install works)
- [ ] Ollama runs on your computer and `python3 ask_local.py --list` shows your model
- [ ] `gh` installed and logged in ([macOS](stream-b/setup/macos.md) · [Windows](stream-b/setup/windows.md) · [Linux](stream-b/setup/linux.md))
- [ ] `project` scope added with `gh auth refresh -s project`
- [ ] Week 2 setup check passes (the local model line says `[ OK ]`)

**By the end of the week (team)**

- [ ] Interview guide drafted by the local model, checked by the team, approved by the mentor
- [ ] At least 3 stakeholders interviewed (2 or more roles), notes anonymised and committed
- [ ] Local model grouped the quotes; `affinity.py --compare` report committed; verified tags in `research/notes.csv`
- [ ] At least 8 finding and question issues on the team board, created by Copilot CLI with every command approved
- [ ] Stakeholder map in `docs/stakeholder-map.md`: agent draft fixed by the team; renders on GitHub
- [ ] Problem canvas v1 in `docs/problem-canvas.md`: agent draft challenged; every pain point cites notes
- [ ] Explain-back note and saved prompts in `research/`
- [ ] AI usage log has a row for every AI-assisted task

**By the end of the week (individual)**

- [ ] Took part in at least one interview
- [ ] Ran at least one agent task and wrote its log row
- [ ] Can explain any one theme, issue, arrow or canvas cell without notes
- [ ] Took the [Week 2 quiz](quiz.json) in the course portal and read every explanation
- [ ] Reflection committed in `reflections/<github-username>/week-02.md`

## Where this leads

- **Week 3** (Design thinking I) turns these interviews into personas and a journey map.
- **Week 4** turns section 3 of the canvas ("How it is done today") into an as-is BPMN model.
- **Week 5, Gate 1 (15%)** assesses the problem statement, user research, personas, journey map and as-is model.

---

[← Week 1](../week-01/) · [Course overview](../../README.md) · [Week 3 →](../week-03/)
