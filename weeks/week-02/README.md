# Week 2: Thinking before building

[← Course overview](../../README.md) · [← Week 1](../week-01/) · [Week 3 →](../week-03/)

In Week 1 your team received a real (anonymised) Orangebd problem and set up its tools.
This week you slow down on purpose.
You learn to find the real problem before you design anything.
Then you talk to the people who live with the problem, and you record what you learn so the whole team can see it.

## Goals for this week

By the end of the week you can:

1. Tell a client's request apart from the client's real problem.
2. Use first principles, the iceberg model and the 5 Whys to move from symptoms to root causes.
3. Ask open questions and run a respectful stakeholder interview.
4. Turn interview notes into tagged, anonymised findings.
5. Fill a problem canvas v1 from evidence.
6. Track findings and open questions as GitHub Issues on a Projects board.
7. Draw a stakeholder map in Mermaid.
8. Use an AI assistant to help group notes, and log and check it.

## Class schedule

| Session | Length | Lead | Topic |
|---|---|---|---|
| Stream A | 2 hours | Md. Shamim Hossain (Orangebd) | Thinking before building: problem before solution, first principles, systems thinking, asking the right questions, stakeholder interviews |
| Stream B | 1 hour lab | Orangebd SME | From interviews to a tracked problem: interview planning, GitHub Issues and Projects, Mermaid stakeholder map, `affinity.py`, responsible AI use |
| Mentor check-in | about 20 minutes per team | Team mentor | Approve the interview guide, agree stakeholders, check the board |
| Interviews | during the week | Team + mentor | At least three stakeholders |

## Files

**Stream A: Thinking before building** (non-technical)

- [Session plan](stream-a/README.md)
- [Discussion questions](stream-a/discussion-questions.md)
- [In-class exercise: 5 Whys, iceberg, interview role-play](stream-a/exercise.md)

**Stream B: From interviews to a tracked problem** (hands-on)

- [Lab plan](stream-b/README.md)
- Setup guides: [macOS](stream-b/setup/macos.md) · [Windows](stream-b/setup/windows.md) · [Linux](stream-b/setup/linux.md)
- Setup checks: [check-setup.sh](stream-b/scripts/check-setup.sh) (macOS/Linux) · [check-setup.ps1](stream-b/scripts/check-setup.ps1) (Windows)
- [Experiments](stream-b/experiments.md) (seven, numbered)
- [Examples](stream-b/examples/README.md): a fictional trade licence renewal case
  - [Interview guide](stream-b/examples/interview-guide.md)
  - Interview notes: [01 shop owner](stream-b/examples/interviews/interview-01-shop-owner.md) · [02 licence officer](stream-b/examples/interviews/interview-02-licence-officer.md) · [03 accounts clerk](stream-b/examples/interviews/interview-03-accounts-clerk.md)
  - [Tagged notes (CSV)](stream-b/examples/interview-notes.csv) · [affinity.py](stream-b/examples/affinity.py) · [its output](stream-b/examples/affinity-output.txt)
  - [Filled problem canvas](stream-b/examples/problem-canvas.md)
  - [Stakeholder map (Mermaid)](stream-b/examples/stakeholder-map.md)
  - Issue templates: [finding](stream-b/examples/.github/ISSUE_TEMPLATE/finding.md) · [question](stream-b/examples/.github/ISSUE_TEMPLATE/question.md)
  - [Labels](stream-b/examples/labels.tsv) · [Sample issues](stream-b/examples/sample-issues.tsv) · [bootstrap_issues.sh](stream-b/examples/bootstrap_issues.sh)

**Both streams**

- [Homework](homework.md) (due before Week 3; feeds Gate 1)
- Slides: [PDF](slides/week-02-slides.pdf) · [LaTeX source](slides/week-02-slides.tex)

**Course files used this week**

- [Problem canvas template](../../templates/problem-canvas.md)
- [AI usage log template](../../templates/ai-usage-log.md)
- [Weekly reflection template](../../templates/weekly-reflection.md)
- [AI tools policy](../../policies/ai-tools-policy.md)

## Student checklist

**Before the Stream B lab**

- [ ] `gh` installed and logged in ([macOS](stream-b/setup/macos.md) · [Windows](stream-b/setup/windows.md) · [Linux](stream-b/setup/linux.md))
- [ ] `project` scope added with `gh auth refresh -s project`
- [ ] Setup check passes

**By the end of the week (team)**

- [ ] Interview guide approved by the mentor
- [ ] At least 3 stakeholders interviewed (2 or more roles), notes anonymised and committed
- [ ] `research/notes.csv` tagged
- [ ] Problem canvas v1 committed in `docs/problem-canvas.md`
- [ ] At least 8 finding and question issues on the team board
- [ ] Stakeholder map in `docs/stakeholder-map.md` renders on GitHub
- [ ] First AI usage log entry

**By the end of the week (individual)**

- [ ] Took part in at least one interview
- [ ] Opened or updated at least one issue
- [ ] Reflection committed in `reflections/<github-username>/week-02.md`

## Where this leads

- **Week 3** (Design thinking I) turns these interviews into personas and a journey map.
- **Week 4** turns section 3 of the canvas ("How it is done today") into an as-is BPMN model.
- **Week 5, Gate 1 (15%)** assesses the problem statement, user research, personas, journey map and as-is model.

---

[← Week 1](../week-01/) · [Course overview](../../README.md) · [Week 3 →](../week-03/)
