# Week 2 homework

[← Week 2 overview](README.md)

**Due:** before the start of the Week 3 Stream A session.
**Where:** team work goes in your team's private GitHub repository. Your reflection and the quiz are in the [LMS](https://orange-lms.62-171-148-12.sslip.io).
**Feeds:** **Gate 1 (Week 5, 15%)**: problem and as-is. Gate 1 needs a problem statement and user research. This homework is the first version of both.

## How to work

Agents do the labour. Your team brainstorms with them, understands and explains what they produced, and decides what to keep.
Work in the course Docker image (see the [setup guides](stream-b/setup/macos.md#easiest-path-use-the-course-image-recommended)); a native install also works.
Every AI-assisted task follows **Ask → Inspect → Explain → Challenge and improve → Log** (see the [learning method](../../docs/agentic-toolchain.md)).

- **Interview notes go only to the local model** (Track 2). Never to Copilot or any cloud tool, even anonymised.
- **Agents work on a branch.** Merge to `main` through a pull request reviewed by a teammate.
- **Approve commands one at a time.** No auto-approve modes.
- The interviews themselves are **human**. No AI in the room.

The steps are the same as in the [experiments](stream-b/experiments.md). Use the [saved prompts](stream-b/examples/prompts/README.md).

## Team tasks

| # | Task | Agent does | Team does | Where it goes | Done when |
|---|---|---|---|---|---|
| 1 | Interview **at least 3 stakeholders**, with at least **2 different roles** | Local model adapts the interview guide | Removes leading questions; mentor approves; runs the interviews; types anonymised notes | `research/interview-guide.md`, `research/interviews/interview-NN-<role>.md` | Each notes file has date, consent, stakeholder code, quotes, observations and follow-up questions. No names or personal numbers. |
| 2 | Themes from the notes | Local model groups `research/quotes.csv` with prompt 01 | Runs `affinity.py --compare`; reads every cited quote; writes verified tags | `research/quotes.csv`, `research/agent-themes.csv`, `research/notes.csv`, `research/themes.md` | Every verified theme cites real note IDs. The compare report is committed. |
| 3 | **At least 8 issues** on the team board: findings and open questions | Copilot CLI runs `gh label create` and `gh issue create` from `research/findings.md` | Approves each command; checks each issue; sets Status columns | GitHub Issues + Projects board | Labels `finding` / `question` used. Each finding names its evidence. Single-source findings carry `needs-evidence`. |
| 4 | Stakeholder map | Aider + local model drafts it with prompt 04, and fixes it on request | Tells the agent what is wrong, renders it, matches every arrow to a note, decides | `docs/stakeholder-map.md` (Mermaid) | Renders on GitHub. Every arrow has a note ID. Roles not yet interviewed are marked. |
| 5 | Problem canvas v1 | Aider + local model drafts it with prompt 05 | Challenges every claim; removes anything without a note | `docs/problem-canvas.md`, from [templates/problem-canvas.md](../../templates/problem-canvas.md) | All nine sections filled. Every pain point cites note IDs. Section 5 shows a 5 Whys with F/G marks. |
| 6 | Explain-back note | — | Two or three sentences per task: what the agent got wrong and what the team learned | `research/week-02-explain-back.md` | One paragraph per task 2–5, written by people. |
| 7 | AI usage log | — | One row per AI-assisted task | `AI_USAGE_LOG.md` | At least 4 rows. "How we checked it" names a concrete check. |
| 8 | Saved prompts | — | Save the prompts you really used | `research/prompts/` | One file per prompt. |

Use the fictional [examples](stream-b/examples/README.md) as a model, not as content.
Read the [real agent runs](stream-b/examples/agent-run/README.md) to see what to look for.

## Individual tasks

| # | Task | Where it goes |
|---|---|---|
| 9 | Weekly reflection (about 200 words) using [templates/weekly-reflection.md](../../templates/weekly-reflection.md). Suggested focus: one thing the agent got wrong about your problem, and how you found out. | The LMS: **Reflections** |
| 10 | Week 2 graded quiz in the [course LMS](https://orange-lms.62-171-148-12.sslip.io), once your teacher unlocks it. Practise first with practice set 1 (`course-portal`, then http://localhost:8080/quiz/week-02) and sets 2–3 in the LMS. Read every explanation. | Results are stored by the LMS |

Every team member should also:

- take part in at least one interview (as lead, note-taker or observer);
- run at least one agent task themselves and write its log row;
- be ready to explain, without notes, any one theme, issue, arrow or canvas cell (the mentor will pick one).

## Suggested team repo layout after Week 2

```text
CHARTER.md                 (Week 1 Git practice copy; the charter itself is in the LMS)
AI_USAGE_LOG.md
.github/ISSUE_TEMPLATE/
  finding.md
  question.md
docs/
  problem-canvas.md
  stakeholder-map.md
research/
  interview-guide.md
  interviews/
    interview-01-<role>.md
    interview-02-<role>.md
    interview-03-<role>.md
  quotes.csv               raw quotes, no tags (input for the local model)
  agent-themes.csv         the local model's grouping, unedited
  compare-report.txt       output of affinity.py --compare
  notes.csv                quotes with the team's verified tags
  themes.md                output of affinity.py --format markdown
  findings.md              titles, labels, note IDs (the only file Copilot sees)
  prompts/
  week-02-explain-back.md
```

## How it is assessed

This homework is not marked on its own.
It is checked in the Week 3 mentor check-in and becomes part of Gate 1.

| What the mentor looks for | Linked to |
|---|---|
| The problem is stated as a problem, not a solution | Gate 1: problem statement; CO2 |
| Findings trace back to real, anonymised quotes | Gate 1: user research |
| At least three stakeholders, more than one role | Gate 1: user research |
| The team found and fixed what the agent got wrong (compare report, explain-back note, diffs) | Gate 1; CO2; AI usage log (5%) |
| Notes went only to the local model; commands were approved one by one | AI tools policy, rule 7 |
| Any student can explain any part, without notes | Individual (10%) |
| Each member has their own Git work (judged on quality, not commit counts) and log rows | Individual (10%); peer-evaluation factor (set by the teacher after reading peer feedback) |
| Reflection (in the LMS) is in your own words | Participation (5%) |

## Ethics reminder

- Keep the repo **private**.
- Never put names, phone numbers, NID numbers or addresses in the repo or in any AI tool.
- Interview notes go only to the local model.
- Do not promise any stakeholder a system, a date or a fix.
- If a stakeholder says something that could harm a colleague, talk to your mentor before writing it down.
