# Week 2, Stream B: From interviews to a tracked problem

**Lead:** Orangebd subject-matter expert (SME), with each team's mentor
**Length:** 1 hour lab + mentor check-in (about 20 minutes per team, same week)
**Format:** hands-on, in teams, laptops open

[← Week 2 overview](../README.md) · [Experiments](experiments.md) · [Examples](examples/README.md)

## Why this lab matters

In Stream A students learned to ask good questions and look for root causes.
This lab turns that thinking into evidence the whole team can see and track.
By the end of the week every team has real interview notes, a problem canvas v1, and a GitHub board of findings and open questions.
This is the start of the evidence for **Gate 1** in Week 5.

## Learning goals

By the end of the lab students can:

1. Plan a stakeholder interview with the mentor, using an interview guide.
2. Turn raw notes into anonymised, tagged findings.
3. Fill the [problem canvas](../../../templates/problem-canvas.md) v1 from evidence.
4. Track findings and open questions as GitHub Issues with labels, from the web and with `gh`.
5. Organise those issues on a GitHub Projects board with Status columns.
6. Draw a stakeholder map as a Mermaid diagram in Markdown.
7. Use an AI assistant to help group notes, following the [AI tools policy](../../../policies/ai-tools-policy.md), and log it.

## Before the lab

**SME**

- Check that every team has a GitHub repo from Week 1 and that the SME and mentor are collaborators.
- Run [`scripts/check-setup.sh`](scripts/check-setup.sh) on your own laptop.
- Agree with mentors which stakeholders each team can interview this week, and how contact is arranged.

**Students** (sent with the Week 1 homework)

- Install and log in to `gh` with the `project` scope: [macOS](setup/macos.md), [Windows](setup/windows.md), [Linux](setup/linux.md).
- Run the setup check: `bash weeks/week-02/stream-b/scripts/check-setup.sh` (macOS/Linux) or the [PowerShell version](scripts/check-setup.ps1) on Windows.

## Lab plan (60 minutes)

| Time | Minutes | Block | Experiments |
|---|---|---|---|
| 0:00 | 5 | Setup check: everyone runs the check script; helpers fix FAILs | [1](experiments.md#experiment-1-install-and-authenticate-gh) |
| 0:05 | 10 | Plan the interviews: adapt the sample guide to your problem | — |
| 0:15 | 15 | Labels, issue templates and first issues | [2](experiments.md#experiment-2-create-labels), [3](experiments.md#experiment-3-create-issues-from-findings) |
| 0:30 | 10 | Build the Projects board | [4](experiments.md#experiment-4-build-a-projects-board-with-status-columns) |
| 0:40 | 8 | Stakeholder map in Mermaid | [5](experiments.md#experiment-5-render-the-mermaid-stakeholder-map) |
| 0:48 | 9 | From notes to themes: `affinity.py` and responsible AI use | [6](experiments.md#experiment-6-run-affinitypy), [7](experiments.md#experiment-7-write-one-ai-usage-log-entry) |
| 0:57 | 3 | Wrap-up and homework | [homework](../homework.md) |

### Block 1. Setup check (5 min)

Everyone runs the check script.
Pair a student whose check passes with one whose check fails.
Most failures are "open a new terminal" or "run `gh auth refresh -s project`".

### Block 2. Plan the interviews (10 min)

Show the sample [interview guide](examples/interview-guide.md).
Each team copies it into `research/interview-guide.md` in its repo and changes:

- the problem area and goal;
- the list of stakeholders (at least three different roles);
- six to eight open questions about **their** process.

The mentor reviews the guide before any interview.
Remind teams of the Stream A rules: consent first, no selling, no promises, ask about real past events.

**Interview rules for this course**

- The mentor arranges every contact with a client organisation. Students do not contact officials on their own.
- Ask for consent and write "consent: yes" in the notes. No audio recording unless the person agrees and the mentor approves.
- Remove names, phone numbers, NID numbers, addresses and shop or office names before notes go into the repo.
- Keep the repo **private**.

### Block 3. Labels, templates and issues (15 min)

Explain the two kinds of issue:

| Type | Label | Example |
|---|---|---|
| Finding | `finding` | "Payment is cash only and the booth closes at 1 PM" (evidence: S1-03, A1-01) |
| Question | `question` | "Who sets the 30 June renewal date?" |

Every finding names its evidence (note IDs or quotes).
A finding with only one source also gets `needs-evidence`.

Demo, then students repeat:

1. Copy the issue templates from [`examples/.github/ISSUE_TEMPLATE/`](examples/.github/ISSUE_TEMPLATE/) into the team repo.
2. Create labels with `gh label create` (Experiment 2).
3. Create one finding on the web using the template, and one question with `gh issue create` (Experiment 3).

### Block 4. Projects board (10 min)

Demo: create a project, link it to the team repo, and add issues (Experiment 4).
Suggested Status columns for the research phase:

| Column | Meaning |
|---|---|
| Inbox | New finding or question, not yet discussed |
| To verify | Needs another source, or an answer from the mentor or client |
| Confirmed | Finding with at least two sources |
| Answered | Question with an answer recorded in the issue |

From Week 9 the same board is used for sprints with different columns.

### Block 5. Stakeholder map (8 min)

Show [examples/stakeholder-map.md](examples/stakeholder-map.md) on GitHub and in VS Code.
Teams create `docs/stakeholder-map.md` with at least their known stakeholders and the main flows between them.
Mark stakeholders not yet interviewed with a dashed style.

### Block 6. From notes to themes, with AI used responsibly (9 min)

1. Show the sample [interview-notes.csv](examples/interview-notes.csv) and run `affinity.py` (Experiment 6).
2. Explain that the script only counts tags people chose. A theme from one interview is a question, not a finding.
3. Show how an AI assistant can help suggest tags or group notes, **with these rules** from the [AI tools policy](../../../policies/ai-tools-policy.md):
   - **Anonymise first.** Only paste notes that already use codes like S1, O1. No names, phone numbers, NID numbers or office names.
   - **Verify every theme.** For each theme the AI suggests, find at least two quotes in your notes that support it. Drop or mark any theme you cannot support.
   - **Do not let the AI invent quotes.** Every quote in an issue or the canvas must exist in your notes file.
   - **Log it.** Add a row to `AI_USAGE_LOG.md` (Experiment 7).

A safe prompt to show:

> "Here are anonymised interview notes, one per line with an ID. Suggest up to 6 themes. For each theme, list the note IDs that support it. Do not invent notes. Say if a theme has only one supporting note."

Ask: "What would you check before you trust this answer?"

### Block 7. Wrap-up (3 min)

Walk through the [homework](../homework.md).
Interviews happen this week with the mentor; findings and questions go on the board as soon as they are typed up.

## Mentor check-in (about 20 minutes per team)

Use this checklist in the team's check-in this week:

- [ ] Interview guide reviewed and approved
- [ ] Three or more stakeholders agreed, with at least two different roles, and dates set
- [ ] Consent script ready; team knows the anonymisation rules
- [ ] Repo is private; mentor and SME are collaborators
- [ ] Labels and issue templates in the repo
- [ ] Project board exists and is linked to the repo
- [ ] Team knows how to log AI use

After the interviews, the mentor spends five minutes on the board: is every finding backed by a quote?

## Files for this lab

- Setup: [macOS](setup/macos.md) · [Windows](setup/windows.md) · [Linux](setup/linux.md)
- Scripts: [check-setup.sh](scripts/check-setup.sh) · [check-setup.ps1](scripts/check-setup.ps1)
- [Examples](examples/README.md) (fictional trade licence renewal)
- [Experiments](experiments.md)
- [Homework](../homework.md)
