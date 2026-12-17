# Week 2: Thinking before building

[← Course overview](../../README.md) · [← Week 1](../week-01/) · [Week 3 →](../week-03/)

In Week 1 your team received a real (anonymised) Orangebd problem.
You also set up your AI agents: GitHub Copilot (Track 1) and a local model with Ollama and Aider (Track 2).
This week you slow down on purpose.
You learn to find the real problem before you design anything.
Then you talk to the people who live with the problem.
AI agents do the drafting: themes, issues, the stakeholder map and the problem canvas.
Your team checks every claim against what people really said, and explains it.

**How we work:** the AI does, students explain.
No whiteboards, sticky notes or paper.
Every task follows **Ask → Inspect → Explain → Challenge and improve → Log**.
See the [learning method and free toolchain](../../docs/agentic-toolchain.md).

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
- Slides: [PDF](slides/week-02-slides.pdf) · [LaTeX source](slides/week-02-slides.tex)

**Course files used this week**

- [Problem canvas template](../../templates/problem-canvas.md)
- [AI usage log template](../../templates/ai-usage-log.md)
- [Weekly reflection template](../../templates/weekly-reflection.md)
- [AI tools policy](../../policies/ai-tools-policy.md) (rule 7: agents work safely; notes stay local)
- [Learning method and free toolchain](../../docs/agentic-toolchain.md)

## Student checklist

**Before the Stream B lab**

- [ ] Week 1 Tracks 1 and 2 work: `copilot`, `ollama list`, `aider --version`
- [ ] `gh` installed and logged in ([macOS](stream-b/setup/macos.md) · [Windows](stream-b/setup/windows.md) · [Linux](stream-b/setup/linux.md))
- [ ] `project` scope added with `gh auth refresh -s project`
- [ ] Setup check passes (the local model line says `[ OK ]`)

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
- [ ] Reflection committed in `reflections/<github-username>/week-02.md`

## Where this leads

- **Week 3** (Design thinking I) turns these interviews into personas and a journey map.
- **Week 4** turns section 3 of the canvas ("How it is done today") into an as-is BPMN model.
- **Week 5, Gate 1 (15%)** assesses the problem statement, user research, personas, journey map and as-is model.

---

[← Week 1](../week-01/) · [Course overview](../../README.md) · [Week 3 →](../week-03/)
