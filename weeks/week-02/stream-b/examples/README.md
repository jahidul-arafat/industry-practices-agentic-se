# Week 2 examples: trade licence renewal (fictional)

> **Everything in this folder is fictional.** Nodipar City Corporation, the people (S1, O1, A1), the quotes and the numbers are invented for teaching. They are not Orangebd client data. Use them to practise, then do the same steps on your own team's problem.

<!-- figure:start -->
<a href="https://thinking-automata.github.io/industry-practices-agentic-se/interactive/week-02-stream-b-examples.html"><img src="../../../../docs/figures/week-02-stream-b-examples.svg" alt="Week 2 examples: trade licence renewal (fictional). Click to open the interactive version." width="100%"></a>

*Click the figure to open the interactive version.*
<!-- figure:end -->

[← Stream B lab](../README.md) · [Experiments](../experiments.md)

## What is here

| File | What it shows |
|---|---|
| [interview-guide.md](interview-guide.md) | A one-page plan for a stakeholder interview: consent script, open questions, roles |
| [interviews/interview-01-shop-owner.md](interviews/interview-01-shop-owner.md) | Anonymised notes from a shop owner |
| [interviews/interview-02-licence-officer.md](interviews/interview-02-licence-officer.md) | Anonymised notes from a licence officer |
| [interviews/interview-03-accounts-clerk.md](interviews/interview-03-accounts-clerk.md) | Anonymised notes from a bank booth clerk |
| [interview-quotes.csv](interview-quotes.csv) | The same quotes, one per row, **without** tags: the input for the local model |
| [prompts/](prompts/README.md) | Saved prompts for every agent step this week |
| [agent-run/](agent-run/README.md) | Real, unedited local-model output on these notes, with what was wrong |
| [interview-notes.csv](interview-notes.csv) | The quotes with the team's **verified** theme tags |
| [affinity.py](affinity.py) | Counts verified themes, and cross-checks an agent's themes (`--compare`) |
| [affinity-output.txt](affinity-output.txt) | The real output of `affinity.py` on the sample CSV |
| [problem-canvas.md](problem-canvas.md) | A filled problem canvas v1, built from the notes |
| [stakeholder-map.md](stakeholder-map.md) | A Mermaid stakeholder map and a power/interest chart |
| [.github/ISSUE_TEMPLATE/finding.md](.github/ISSUE_TEMPLATE/finding.md) | Issue template for a finding |
| [.github/ISSUE_TEMPLATE/question.md](.github/ISSUE_TEMPLATE/question.md) | Issue template for an open question |
| [findings.md](findings.md) | Finding titles, labels and note IDs, no quotes: the only research file a cloud agent may see |
| [labels.tsv](labels.tsv) | The label set: name, colour, description |
| [sample-issues.tsv](sample-issues.tsv) | Eight sample issues (five findings, three questions) |
| [ask_local.py](ask_local.py) | Sends a saved prompt and data files to the local model (Ollama); works natively and in the course image |
| [bootstrap_issues.sh](bootstrap_issues.sh) | A fixed script that creates the same labels and issues; used to check what the agent did |

## How the pieces fit

```mermaid
flowchart LR
    G[Interview guide<br/>AI draft, team checks] --> I[Interview notes<br/>human interviews]
    I --> Q[interview-quotes.csv]
    Q --> L[Local model<br/>proposes themes]
    L --> X[affinity.py --compare<br/>cross-check]
    X --> V[Team verifies<br/>interview-notes.csv]
    V --> F[findings.md]
    F --> C[Copilot CLI + gh<br/>issues and board]
    V --> M[Aider + local model<br/>stakeholder map draft]
    V --> P[Aider + local model<br/>problem canvas draft]
    M --> R[Team fixes and explains]
    P --> R
```

Every arrow into a box marked "AI" or "model" is followed by **Inspect, Explain, Challenge and improve, Log**.

## 1. Read the interview guide and notes

Read [interview-guide.md](interview-guide.md) first.
Then read the three interview files.
Notice three things:

- Names are replaced by codes (S1, O1, A1). No phone numbers, NID numbers or shop names.
- **Quotes** (their words), **observations** (what we saw) and **guesses** (marked `[G]`) are kept apart.
- Each file ends with follow-up questions. Those become `question` issues.

## 2. Let the local model group the notes, then verify

Raw quotes go in [interview-quotes.csv](interview-quotes.csv): one quote per row, with a `note_id`.
The local model proposes themes with [prompt 01](prompts/01-group-notes.txt):

```bash
python3 ask_local.py prompts/01-group-notes.txt interview-quotes.csv > agent-themes.csv
```

[ask_local.py](ask_local.py) sends the prompt and the notes to Ollama on your own computer, natively or from the course image. It never downloads a model and never calls a cloud service.

Then the team checks every theme against the quotes and writes the **verified** tags into [interview-notes.csv](interview-notes.csv):

```text
note_id,interview,stakeholder,tags,quote
S1-03,01,shop owner,payment-limits,"The bank booth closes at 1 o'clock. If you reach after that, you come again tomorrow."
```

- `note_id` lets anyone trace a theme back to the exact quote.
- `tags` holds one or more short theme names, separated by `;`.
- Put quotes inside double quotes, because they often contain commas.
- Notes go **only** to the local model, never to a cloud tool.

Read the [real agent runs](agent-run/README.md) first: they show the mistakes to look for.

## 3. Turn findings into issues

A **finding** is something you learned, with evidence.
A **question** is something you do not know yet.
Use the two templates in [.github/ISSUE_TEMPLATE/](.github/ISSUE_TEMPLATE/).
Copy that folder into the root of your team repository (so the path is `.github/ISSUE_TEMPLATE/finding.md`).
GitHub then offers "Finding" and "Open question" when anyone clicks **New issue**.

In the lab, **Copilot CLI** creates the labels and issues from [findings.md](findings.md), one approved command at a time ([prompt 03](prompts/03-gh-issues-copilot.md)).
Copilot sees only titles, labels and note IDs, never quotes.

The fixed script below does the same job. Use its dry run to check the agent's commands.
To see what the script would do in a **practice** repository:

```bash
./bootstrap_issues.sh --repo YOUR-USERNAME/week2-practice --dry-run
```

Then run it for real, without `--dry-run`.
Use a practice repo, not your team repo, so the fictional issues do not mix with your real findings.
On Windows, run it in Git Bash.

> **Course team note:** this script was tested with `--dry-run` only. It was not run against any real repository while preparing the course.

The start of the dry-run output looks like this (real output, shortened):

```text
# DRY RUN: nothing will be sent to GitHub.
# Labels for team-0/licence-renewal
+ gh label create finding --repo team-0/licence-renewal --color 0E8A16 --description Something\ we\ learned\,\ with\ evidence --force
...
# Issues for team-0/licence-renewal
+ gh issue create --repo team-0/licence-renewal --title Finding:\ shop\ owners\ visit\ three\ or\ four\ desks\ to\ renew --label finding\,stakeholder:shop-owner --body $'**Evidence:** S1-01, S1-02, A1-03\n\n...'
...
# Done (dry run): 10 labels and 8 issues would be created.
```

The backslashes (`\ `) are only how the dry run shows spaces safely. The real command sends normal text.

## 4. Count and cross-check with affinity.py

[affinity.py](affinity.py) is a tiny "affinity map" helper. It uses no AI, so it gives the same answer every time.
It does two jobs:

1. **Cross-check an agent** (`--compare`): finds invented note IDs, weak themes, unused notes and team themes the agent missed.

   ```bash
   python3 affinity.py interview-notes.csv --compare agent-themes.csv
   ```

   Real reports: [small model](agent-run/compare-llama3.2-3b.txt) · [larger model](agent-run/compare-qwen2.5-14b.txt).

2. **Count the verified themes** (below).
It counts how often each tag appears, in how many different interviews, and shows example quotes.
It needs only Python 3.10+ (no extra packages).

```bash
python3 affinity.py interview-notes.csv
```

On Windows use `py affinity.py interview-notes.csv`.

Options:

| Option | Meaning |
|---|---|
| `--quotes 3` | Show 3 example quotes per theme (default 2) |
| `--min-interviews 2` | Mark a theme `WEAK` if it comes from fewer interviews (default 2) |
| `--format markdown` | Print a Markdown table you can paste into an issue or the canvas |
| `--compare FILE` | Check an agent's `theme,note_ids,why` CSV against the notes |

This is the real output on the sample CSV (also saved in [affinity-output.txt](affinity-output.txt)):

```text
20 notes, 10 themes

## manual-handoffs  (5 notes, 3 interviews)
   stakeholders: accounts clerk, licence officer, shop owner
   - [S1-04] "Last year they said my holding tax receipt was missing. It was in the file, but they could not find it."
   - [O1-02] "We check the bank receipt by hand against the bank's daily list. The list comes the next day."

## payment-limits  (4 notes, 3 interviews)
   stakeholders: accounts clerk, licence officer, shop owner
   - [S1-03] "The bank booth closes at 1 o'clock. If you reach after that, you come again tomorrow."
   - [O1-02] "We check the bank receipt by hand against the bank's daily list. The list comes the next day."

## agents  (3 notes, 3 interviews)
   stakeholders: accounts clerk, licence officer, shop owner
   - [S1-05] "Some people pay a man outside, five hundred taka, and he does everything. I did that once when I was sick."
   - [O1-05] "The agents outside know the process better than the citizens. Sometimes their files are more complete."

## unclear-requirements  (3 notes, 3 interviews)
   stakeholders: accounts clerk, licence officer, shop owner
   - [S1-07] "I don't need anything fancy. I just want to know what papers to bring, once."
   - [O1-03] "Half the files are incomplete. People don't know they need the holding tax receipt."

## many-visits  (3 notes, 2 interviews)
   stakeholders: accounts clerk, shop owner
   - [S1-01] "Every July I lose two working days to this. I close the shop or my nephew sits here."
   - [S1-02] "First you go to the ward office for a paper. Then to the city office. Then to the bank booth. Then back to the city office."

## missing-documents  (2 notes, 2 interviews)
   stakeholders: licence officer, shop owner
   - [S1-04] "Last year they said my holding tax receipt was missing. It was in the file, but they could not find it."
   - [O1-03] "Half the files are incomplete. People don't know they need the holding tax receipt."

## peak-load  (2 notes, 2 interviews)
   stakeholders: accounts clerk, licence officer
   - [O1-01] "In June and July we get three times the normal files. Everyone's licence ends on 30 June."
   - [A1-06] "In July the line goes outside the building. Some days I see the same agent ten times."

## unclear-fees  (2 notes, 2 interviews)
   stakeholders: licence officer, shop owner
   - [S1-06] "Nobody tells you the fee before you reach the counter. One year it went up and I did not have enough cash."
   - [O1-06] "If the fee changes, we get a circular. We put it on the notice board inside."

## approval-wait  (1 note, 1 interview)  WEAK: check with more interviews
   stakeholders: licence officer
   - [O1-07] "I can't approve anything. I prepare the file and it waits for the signature."

## lost-time  (1 note, 1 interview)  WEAK: check with more interviews
   stakeholders: shop owner
   - [S1-01] "Every July I lose two working days to this. I close the shop or my nephew sits here."
```

**How to read it**

- `manual-handoffs` and `payment-limits` appear in all three interviews. They are strong findings.
- `approval-wait` has one source. It becomes a `question` issue with the `needs-evidence` label, not a finding.
- The script only counts tags **you** chose. It does not understand the quotes. The thinking is still your team's job.
- Compare this with the agent's grouping. Every difference is a question for the team: who is right, and which quote proves it?

## 5. Stakeholder map and problem canvas: agent drafts, team fixes

The local agent (Aider) drafts both from the verified notes with [prompt 04](prompts/04-stakeholder-map.txt) and [prompt 05](prompts/05-problem-canvas.txt).
The team then fixes them.
[stakeholder-map.md](stakeholder-map.md) and [problem-canvas.md](problem-canvas.md) are the reviewed results.
Compare them with the real 3B draft in [agent-run/](agent-run/README.md#run-4-stakeholder-map-draft-llama323b) to see how much the team changed.

Open [stakeholder-map.md](stakeholder-map.md) on GitHub or in the VS Code preview.
Change one arrow, save, and watch the diagram update.
