# Week 2 homework

[← Week 2 overview](README.md)

**Due:** before the start of the Week 3 Stream A session.
**Where:** everything goes in your team's private GitHub repository.
**Feeds:** **Gate 1 (Week 5, 15%)**: problem and as-is. Gate 1 needs a problem statement and user research. This homework is the first version of both.

## Team tasks

| # | Task | Where it goes | Done when |
|---|---|---|---|
| 1 | Interview **at least 3 stakeholders**, with at least **2 different roles**. Your mentor approves the guide and arranges contact. | `research/interview-guide.md`, `research/interviews/interview-NN-<role>.md` | Each notes file has date, consent, stakeholder code, quotes, observations and follow-up questions. No names or personal numbers. |
| 2 | Tag your notes | `research/notes.csv` (columns: `note_id,interview,stakeholder,tags,quote`) | Every useful quote is one row with at least one tag. |
| 3 | Problem canvas v1 | `docs/problem-canvas.md`, copied from [templates/problem-canvas.md](../../templates/problem-canvas.md) | All nine sections filled. Every pain point cites note IDs. Section 5 shows a 5 Whys. |
| 4 | **At least 8 issues** on the team board: findings and open questions | GitHub Issues + Projects board | Labels `finding` / `question` used. Each finding names its evidence. Single-source findings carry `needs-evidence`. Board has Status columns. |
| 5 | Stakeholder map | `docs/stakeholder-map.md` (Mermaid) | Renders on GitHub. Shows every stakeholder you know of, the main flows, and who is not interviewed yet. |
| 6 | First AI usage log entry | `AI_USAGE_LOG.md`, copied from [templates/ai-usage-log.md](../../templates/ai-usage-log.md) | At least one row that says what was accepted, changed, and **how it was checked**. If you used no AI, add a row saying so. |

Use the fictional [examples](stream-b/examples/README.md) as a model, not as content.

## Individual task

| # | Task | Where it goes |
|---|---|---|
| 7 | Weekly reflection (about 200 words) using [templates/weekly-reflection.md](../../templates/weekly-reflection.md). Suggested focus: one thing you believed about your problem before the interviews that you now doubt. | `reflections/<your-github-username>/week-02.md` |

Every team member should also:

- take part in at least one interview (as lead, note-taker or observer);
- open or update at least one issue themselves (it shows in the Git record used for the individual mark).

## Suggested team repo layout after Week 2

```text
CHARTER.md                 (Week 1)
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
  notes.csv
reflections/
  <github-username>/
    week-02.md
```

## How it is assessed

This homework is not marked on its own.
It is checked in the Week 3 mentor check-in and becomes part of Gate 1.

| What the mentor looks for | Linked to |
|---|---|
| The problem is stated as a problem, not a solution | Gate 1: problem statement; CO2 |
| Findings trace back to real, anonymised quotes | Gate 1: user research |
| At least three stakeholders, more than one role | Gate 1: user research |
| Weak findings are marked and turned into questions | Gate 1; CO2 |
| AI use is logged and checked | AI usage log (5%) |
| Each member took part and has their own commits | Individual (10%); peer-evaluation factor |
| Reflection is in your own words | Participation (5%) |

## Ethics reminder

- Keep the repo **private**.
- Never put names, phone numbers, NID numbers or addresses in the repo or in an AI tool.
- Do not promise any stakeholder a system, a date or a fix.
- If a stakeholder says something that could harm a colleague, talk to your mentor before writing it down.
