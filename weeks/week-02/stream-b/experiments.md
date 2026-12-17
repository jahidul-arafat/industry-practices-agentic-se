# Week 2, Stream B: Experiments

[← Stream B lab](README.md) · [Examples](examples/README.md)

Do these in order.
Each experiment says what you should see when it works, and what to do if it does not.
Replace `OWNER/REPO` with your team repo (for example `team-07/licence-renewal`) and `OWNER` with the account or organisation that owns it.

Commands are the same on macOS, Linux and Windows unless a note says otherwise.
On Windows, use PowerShell or Git Bash.

---

## Experiment 1. Install and authenticate `gh`

**Goal:** `gh` is installed, logged in, and has the `project` scope.

1. Follow the setup guide for your system: [macOS](setup/macos.md), [Windows](setup/windows.md), [Linux](setup/linux.md).
2. Run the check script from the root of the course repo:

   macOS / Linux:

   ```bash
   bash weeks/week-02/stream-b/scripts/check-setup.sh
   ```

   Windows (PowerShell):

   ```powershell
   powershell -ExecutionPolicy Bypass -File weeks\week-02\stream-b\scripts\check-setup.ps1
   ```

**Expected result:** lines marked `[ OK ]` for Git, GitHub CLI, login and the `project` scope. The last line is `You are ready for the Week 2 lab.`

**If it fails**

- `GitHub CLI (gh) not found`: open a new terminal window, then run the check again. If it still fails, repeat step 1 of the setup guide.
- `gh is not logged in`: run `gh auth login`.
- `Token is missing the 'project' scope`: run `gh auth refresh -s project` and approve in the browser.
- See the troubleshooting table at the end of your setup guide.

---

## Experiment 2. Create labels

**Goal:** your team repo has labels for findings, questions and stakeholders.

1. Look at the sample label set in [examples/labels.tsv](examples/labels.tsv).
2. Create the two core labels:

   ```bash
   gh label create finding --repo OWNER/REPO --color 0E8A16 --description "Something we learned, with evidence"
   gh label create question --repo OWNER/REPO --color 1D76DB --description "Something we do not know yet"
   gh label create needs-evidence --repo OWNER/REPO --color D93F0B --description "Only one source so far"
   ```

3. Add one `stakeholder:...` label for each stakeholder role in your problem (for example `stakeholder:citizen`).
4. List the labels:

   ```bash
   gh label list --repo OWNER/REPO
   ```

**Expected result:** each `create` prints a short confirmation that the label was created. The list shows your new labels next to GitHub's default ones (`bug`, `documentation`, …).

**If it fails**

- An error says the label already exists: someone on your team created it. Add `--force` to update it, or skip it.
- `HTTP 404` or `Could not resolve to a Repository`: check `OWNER/REPO`. Run `gh repo view OWNER/REPO` to test.
- `HTTP 403`: you are not a collaborator with write access. Ask the repo owner to add you.
- Colours are six hex digits **without** `#`.

**Optional:** to create the whole sample label set in a **practice** repo, run `examples/bootstrap_issues.sh --repo YOUR-USERNAME/week2-practice --labels-only --dry-run` first, then without `--dry-run`.

---

## Experiment 3. Create issues from findings

**Goal:** at least one finding and one question are tracked as issues.

1. Copy the issue templates into your team repo. From the root of your **team** repo (adjust the path to where you keep the course repo):

   ```bash
   mkdir -p .github/ISSUE_TEMPLATE
   cp PATH-TO-COURSE-REPO/weeks/week-02/stream-b/examples/.github/ISSUE_TEMPLATE/*.md .github/ISSUE_TEMPLATE/
   git add .github/ISSUE_TEMPLATE
   git commit -m "Add finding and question issue templates"
   git push
   ```

   On Windows PowerShell, use `New-Item -ItemType Directory -Force .github\ISSUE_TEMPLATE` and `Copy-Item` instead of `mkdir -p` and `cp`, or run the commands in Git Bash.

2. On GitHub, open **Issues > New issue**. Choose **Finding**. Fill it in from a real note (or a sample note if you have no interviews yet).
3. Create a question from the terminal:

   ```bash
   gh issue create --repo OWNER/REPO --title "Question: who approves the final step?" --label question --body "Why it matters: ... Who can answer: mentor."
   ```

4. List open findings:

   ```bash
   gh issue list --repo OWNER/REPO --label finding
   ```

**Expected result:** **New issue** shows a chooser with "Finding" and "Open question". `gh issue create` prints the new issue URL, for example `https://github.com/OWNER/REPO/issues/2`. `gh issue list` shows your finding.

**If it fails**

- The chooser does not appear: the templates must be on the **default branch** (usually `main`) in `.github/ISSUE_TEMPLATE/`. Check the folder name; it starts with a dot.
- An error says the label was not found: create the label first (Experiment 2).
- The command waits for input: you left out `--title` or `--body`. Press Ctrl+C and run it again with both.

---

## Experiment 4. Build a Projects board with Status columns

**Goal:** a team board shows every finding and question in a Status column.

1. Create a project. `OWNER` is your username (or `@me`) for a personal project, or the organisation name if your team repo is in an organisation:

   ```bash
   gh project create --owner OWNER --title "Team NN research board"
   ```

   Note the project **number** in the URL it prints (for example `.../projects/3` means number 3).

2. Link the project to your repo, so it appears in the repo's **Projects** tab. `--repo` takes the repo **name** only:

   ```bash
   gh project link 3 --owner OWNER --repo REPO
   ```

3. Add an issue to the project:

   ```bash
   gh project item-add 3 --owner OWNER --url https://github.com/OWNER/REPO/issues/1
   ```

   Repeat for each issue, or add them on the web: open the project, click **+ Add item**, type `#` and choose issues.

4. On the web, open the project. Click the view menu and choose **Board** layout. The board groups items by the **Status** field.
5. Set up the Status columns for research: **Inbox**, **To verify**, **Confirmed**, **Answered**. Rename or add options in the Status field (column menu, or **+** at the right of the board, or **Settings > Status** in the project).
6. Drag each issue into the right column.
7. Check from the terminal:

   ```bash
   gh project item-list 3 --owner OWNER
   ```

**Expected result:** the board shows four columns with your issues as cards. `gh project item-list` lists the same issues.

**If it fails**

- An error about missing scopes: run `gh auth refresh -s project`.
- The owner or project is not found: check that `OWNER` is the account that owns the project. For an organisation, you need permission to create projects there; ask your mentor.
- New issues do not appear on the board by themselves: add them with `item-add` or **+ Add item**. (Projects can also auto-add items with built-in workflows; ask your SME if you want to try.)

---

## Experiment 5. Render the Mermaid stakeholder map

**Goal:** a stakeholder map that GitHub and VS Code draw from text.

1. Open [examples/stakeholder-map.md](examples/stakeholder-map.md) in VS Code and press the preview shortcut (**⇧⌘V** on macOS, **Ctrl+Shift+V** on Windows/Linux).
2. In your team repo, create `docs/stakeholder-map.md` with a small map:

   ````markdown
   ```mermaid
   flowchart LR
       C[Citizen] -- "submits application" --> O[Front desk]
       O -- "forwards file" --> A[Approving officer]
       A -- "decision" --> C
   ```
   ````

3. Add your real stakeholders and the flows between them. Save and watch the preview.
4. Commit and push. Open the file on GitHub.

**Expected result:** VS Code preview and GitHub both show boxes and arrows, not code.

**If it fails**

- The preview shows code: update VS Code to 1.121 or later (see the setup guide, step 5).
- GitHub shows an error box instead of the diagram: a label with brackets, quotes or `#` may need to be inside double quotes. Paste the block into [mermaid.live](https://mermaid.live) to find the line.
- The fence must be exactly three backticks followed by `mermaid`, on its own line.

---

## Experiment 6. Run `affinity.py`

**Goal:** see how tagged notes become themes with evidence counts.

1. Go to the examples folder and run the script on the sample notes:

   macOS / Linux:

   ```bash
   cd weeks/week-02/stream-b/examples
   python3 affinity.py interview-notes.csv
   ```

   Windows:

   ```powershell
   cd weeks\week-02\stream-b\examples
   py affinity.py interview-notes.csv
   ```

2. Try the options:

   ```bash
   python3 affinity.py interview-notes.csv --quotes 3
   python3 affinity.py interview-notes.csv --format markdown
   ```

3. Make your own CSV with the same five columns from your team's notes, and run the script on it.

**Expected result:** the first line is `20 notes, 10 themes`. The first theme is `manual-handoffs  (5 notes, 3 interviews)`. The last two themes are marked `WEAK: check with more interviews`. The full expected output is in [examples/affinity-output.txt](examples/affinity-output.txt).

**If it fails**

- `error: ... missing column(s)`: the first line of your CSV must be exactly `note_id,interview,stakeholder,tags,quote`.
- `warning: line N ... has no tags; skipped`: add at least one tag to that row.
- Strange characters: save the CSV as **CSV UTF-8**. In Excel use **File > Save As > CSV UTF-8**.
- `python3: command not found` on Windows: use `py` instead.
- `SyntaxError`: your Python is too old. Run `python3 --version`; you need 3.10 or newer (see Week 1 setup).

---

## Experiment 7. Write one AI usage log entry

**Goal:** practise using an AI assistant responsibly on interview notes, and record it.

1. If your team repo has no `AI_USAGE_LOG.md` yet, copy it from [templates/ai-usage-log.md](../../../templates/ai-usage-log.md).
2. Take five to ten **anonymised** notes (codes only; no names, numbers or office names). Use the sample notes if your interviews have not happened yet.
3. Ask an AI assistant to suggest themes. Use the safe prompt from the [lab plan](README.md#block-6-from-notes-to-themes-with-ai-used-responsibly-9-min).
4. For each suggested theme, find at least two note IDs that really support it. Cross out any theme you cannot support.
5. Add one row to the log:

   | Date | Who | Tool | Purpose | What we accepted | What we changed | How we checked it |
   |---|---|---|---|---|---|---|
   | 2027-01-14 | Your name | (tool name) | Suggest themes for 10 anonymised interview notes | 3 of 5 themes | Merged "queues" into "peak load"; dropped "staff attitude" (no quote) | Matched every kept theme to 2+ note IDs in `research/notes.csv` |

6. Commit and push the log.

**Expected result:** `AI_USAGE_LOG.md` has a new row that says what was accepted, what was changed and **how it was checked**.

**If it fails**

- The AI returns quotes you cannot find in your notes: do not use them. Note this in "What we changed".
- You are not sure whether a note is anonymous: ask your mentor before pasting it anywhere.
- See the [AI tools policy](../../../policies/ai-tools-policy.md) for the full rules.
