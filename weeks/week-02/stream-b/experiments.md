# Week 2, Stream B: Experiments

[← Stream B lab](README.md) · [Examples](examples/README.md) · [Saved prompts](examples/prompts/README.md)

Agents do the labour. Your job is to brainstorm with them, understand and explain what they produced, and decide what to keep.
Every experiment follows the five steps of the [learning method](../../../docs/agentic-toolchain.md):

**Ask → Inspect → Explain → Challenge and improve → Log**

Every experiment ends with an **explain-back** (people explain, not the AI) and **one row in `AI_USAGE_LOG.md`**.

**Where to work.** The easiest place is the course Docker image (see the setup guide, "Easiest path"). Copy the examples somewhere you can write: `cp -r /course/weeks/week-02/stream-b/examples /workspace/week2-examples`. A native install works too.

**Rules for every experiment**

- **Interview notes go only to the local model** (Track 2: Ollama). Never paste notes into Copilot or any cloud tool, even when anonymised.
- **Agents work on a branch**, never on `main`: `git switch -c week2-agent-drafts`.
- **Approve commands one at a time.** Never use `--allow-all-tools`, `--allow-all`, `--yolo` or "approve for the session".
- **GitHub write commands go to a practice repo first** (for example `YOUR-USERNAME/week2-practice`), then to your team repo once you trust them.

Replace `OWNER/REPO` with the repo you are using.
Replace `qwen2.5-coder:3b` with `qwen2.5-coder:7b` if your laptop has 16 GB of memory or more.
Commands work on macOS, Linux and Windows unless a note says otherwise. On Windows, use PowerShell or Git Bash as shown.

---

## Experiment 1. Install and authenticate `gh`

**Goal:** `gh` is installed, logged in and has the `project` scope. Your local model answers.

1. Follow the setup guide for your system: [macOS](setup/macos.md), [Windows](setup/windows.md), [Linux](setup/linux.md).
2. Run the checks.

   In the course image:

   ```bash
   course-check
   bash /course/weeks/week-02/stream-b/scripts/check-setup.sh
   ```

   Native, from the root of the course repo, macOS / Linux:

   ```bash
   bash weeks/week-02/stream-b/scripts/check-setup.sh
   ```

   Windows (PowerShell):

   ```powershell
   powershell -ExecutionPolicy Bypass -File weeks\week-02\stream-b\scripts\check-setup.ps1
   ```

3. **Explain-back:** each member says, in one sentence, why `gh` needs the `project` scope and why the notes must go to the local model.
4. **Log:** no AI was used yet, so no log row is needed for this experiment.

**Expected result:** `[ OK ]` for Git, GitHub CLI, login and the `project` scope. The local model line is `[ OK ]` or a `[WARN]`. The last line is `You are ready for the Week 2 lab.`

**If it fails**

- `GitHub CLI (gh) not found`: open a new terminal window. If it still fails, repeat step 1 of the setup guide.
- `gh is not logged in`: run `gh auth login`.
- `Token is missing the 'project' scope`: run `gh auth refresh -s project`.
- `[WARN] Ollama is not running`: start the Ollama app, or run `ollama serve` in another terminal.
- `[WARN] No qwen2.5-coder model`: the Week 1 setup was not finished. See the [Week 1 lab](../../week-01/stream-b/README.md) and the [toolchain guide](../../../docs/agentic-toolchain.md#which-model-on-which-laptop-track-2).

---

## Experiment 2. Local model groups the notes into themes

**Goal:** the local agent proposes themes from the anonymised quotes. You find what it got wrong.

Work in the examples folder (`/workspace/week2-examples` in the course image) first. Then repeat with your team's own notes.

1. **Ask.** Send the saved prompt and the quotes to the local model with `ask_local.py`. It works in the course image and on every system:

   ```bash
   python3 ask_local.py prompts/01-group-notes.txt interview-quotes.csv > agent-themes.csv
   ```

   Add `--model qwen2.5-coder:7b` on a 16 GB laptop. On Windows use `py` instead of `python3`.

   On a native install you can also pipe into `ollama run`. macOS / Linux / Git Bash:

   ```bash
   cd weeks/week-02/stream-b/examples
   cat prompts/01-group-notes.txt interview-quotes.csv | ollama run qwen2.5-coder:3b > agent-themes.csv
   ```

   Windows PowerShell:

   ```powershell
   cd weeks\week-02\stream-b\examples
   Get-Content prompts\01-group-notes.txt, interview-quotes.csv | ollama run qwen2.5-coder:3b | Out-File -Encoding utf8 agent-themes.csv
   ```

2. Open `agent-themes.csv`. It should be a CSV with the header `theme,note_ids,why`.
3. **Inspect.** For every theme, read every cited quote in [interview-quotes.csv](examples/interview-quotes.csv). Does each quote really say what the theme name says? Mark each theme **keep**, **rename**, **merge** or **drop**.
4. **Explain.** Each member explains one theme to the team: what it means and which quote proves it.
5. **Challenge and improve.** Copy [prompt 02](examples/prompts/02-challenge-themes.txt), replace the example problems with the ones you found, and send it the same way. Compare the new answer with the old one.
6. **Log:** add a row (see Experiment 8 for the format).

**Expected result:** a CSV of five to eight themes with note IDs. Some themes will be weak or wrong. Compare with the real runs in [examples/agent-run/](examples/agent-run/README.md): a 3B model often groups notes by *who spoke* instead of *what the problem is*.

**If it fails**

- `error: model qwen2.5-coder:3b is not in Ollama`: `ask_local.py` lists the models you have. Use `--model` with one of them. It never downloads a model.
- `error: cannot reach Ollama`: start Ollama on your computer. In the course image, keep the `--add-host=host.docker.internal:host-gateway` flag.
- With `ollama run`, it starts downloading a model: the model is not on your laptop, so `ollama run` fetches it (1.9 GB for the 3B model). Press Ctrl+C if you are on mobile data. Run `ollama list` to see which models you have, and use that name.
- `could not connect to ollama`: start the Ollama app, or run `ollama serve` in another terminal.
- The answer has extra text or a code fence around the CSV: ask the model again with "Output only the CSV", or move on. The cross-check in Experiment 3 accepts code fences.
- Very long notes: Ollama's default context is 4,096 tokens and longer input is silently cut. `ask_local.py` asks for 8,192 (change it with `--num-ctx`). With `ollama run`, send at most about 40 notes at a time.
- The challenge makes it worse: this happens with small models (see agent-run, run 2). Make the task smaller (one theme at a time), or use the 7B model. Never patch the output to make it look right.

---

## Experiment 3. Cross-check the agent with `affinity.py`

**Goal:** a deterministic script checks the agent's evidence. You compare the two groupings.

[affinity.py](examples/affinity.py) does not use AI. It only counts and looks things up, so it gives the same answer every time.

1. **Ask (the script).** Check the agent's themes against the notes:

   ```bash
   python3 affinity.py interview-notes.csv --compare agent-themes.csv
   ```

   On Windows use `py` instead of `python3`.

2. **Inspect.** Read the report. Look for these lines:
   - `INVENTED note IDs`: the agent cited a note that does not exist.
   - `WEAK`: the theme comes from only one interview.
   - `closest team theme`: how the agent's theme matches the team's own tags.
   - `Notes the agent did not use` and `Team themes the agent missed`.
3. **Improve.** Write your team's final, checked tags in the `tags` column of your notes CSV (the sample's final version is [interview-notes.csv](examples/interview-notes.csv)). Then count the verified themes:

   ```bash
   python3 affinity.py interview-notes.csv
   python3 affinity.py interview-notes.csv --format markdown > themes.md
   ```

4. **Explain.** Each member explains one difference between the agent's grouping and the team's grouping, and who was right.
5. **Log:** one row.

**Expected result:** on the sample, `python3 affinity.py interview-notes.csv` starts with `20 notes, 10 themes` and lists `manual-handoffs  (5 notes, 3 interviews)` first. The full output is in [affinity-output.txt](examples/affinity-output.txt). Compare reports for real agent runs are in [agent-run/](examples/agent-run/README.md).

**If it fails**

- `error: ... missing column(s)`: the first line of the notes CSV must be `note_id,interview,stakeholder,tags,quote`.
- `error: ... no themes found`: the agent's file has no usable rows. Open it and check that it has lines like `theme,S1-01;O1-02,why`.
- `warning: line N ... has no tags; skipped`: add at least one tag to that row.
- `SyntaxError` or `python3: command not found`: you need Python 3.10+ (Week 1). On Windows use `py`.

---

## Experiment 4. The agent creates labels and issues with `gh`

**Goal:** Copilot CLI turns your findings into labels and issues. You approve every command.

Copilot is a cloud tool. It sees only [findings.md](examples/findings.md) and [labels.tsv](examples/labels.tsv): titles, labels and note IDs. **No quotes. No notes.**

1. Create a practice repo and clone it:

   ```bash
   gh repo create week2-practice --private --clone
   cd week2-practice
   ```

2. Copy `findings.md` and `labels.tsv` from the course examples into this folder.
3. **Ask.** Start `copilot` in the folder. Trust the folder for this session only. Paste the prompt from [prompt 03](examples/prompts/03-gh-issues-copilot.md).
4. **Inspect.** Before you approve each command, read it. Is the repo right? Is the label right? Choose **Yes** once per command. Choose **No** and tell Copilot what is wrong if anything looks odd.
5. **Explain.** After the run, ask the explain-back prompt in prompt 03. Then each member explains one command in their own words without reading Copilot's answer.
6. **Challenge and improve.** Compare with the course script's dry run:

   ```bash
   bash PATH-TO-COURSE-REPO/weeks/week-02/stream-b/examples/bootstrap_issues.sh --repo OWNER/week2-practice --dry-run
   ```

   Which flags differ? What happens if each version runs twice (look for `--force`)?

7. Check the result:

   ```bash
   gh label list --repo OWNER/week2-practice
   gh issue list --repo OWNER/week2-practice --label finding
   ```

8. **Log:** one row. Once you trust the process, repeat it for your **team** repo with your **own** findings.

**Expected result:** about 10 labels and 8 issues in the practice repo. Each issue body names its evidence (note IDs).

**If it fails**

- `copilot: command not found`: finish the Week 1 Track 1 setup ([toolchain guide](../../../docs/agentic-toolchain.md#the-three-tracks)).
- Copilot wants to use the GitHub MCP server instead of `gh`: choose **No** and say "use the gh command so I can see it".
- An error says the label already exists: add `--force`, or skip it.
- An error says the label was not found: create the labels before the issues.
- `HTTP 404` or `Could not resolve to a Repository`: check `OWNER/REPO` with `gh repo view OWNER/REPO`.
- Your Copilot allowance has run out: run `bootstrap_issues.sh` (a fixed script, no AI) after checking its `--dry-run` output.

---

## Experiment 5. Build a Projects board with Status columns

**Goal:** every finding and question sits in a Status column on a team board.

1. **Ask.** In `copilot` (Track 1), ask:

   ```text
   Using gh, create a project called "Team NN research board" owned by OWNER, link it to the repo REPO,
   and add every open issue in OWNER/REPO to it. Show me each command and wait for my approval.
   ```

2. **Inspect.** Check each command before approving it. You should see `gh project create`, `gh project link` and `gh project item-add`. Note the project number (for example `.../projects/3` means 3).
3. On the web, open the project, choose the **Board** layout, and set up the Status columns: **Inbox**, **To verify**, **Confirmed**, **Answered** (rename or add options in the Status field).
4. Move each issue into the right column. A finding with one source goes to **To verify**.
5. **Explain.** Each member explains why one card is in its column.
6. Check from the terminal: `gh project item-list 3 --owner OWNER`.
7. **Log:** one row.

**Expected result:** a board with four columns and all your issues as cards.

**If it fails**

- An error about missing scopes: run `gh auth refresh -s project`.
- The owner or project is not found: `OWNER` must be the account or organisation that owns the project. Ask your mentor about organisation permissions.
- `gh project link` fails: `--repo` takes the repo **name** only (for example `--repo week2-practice`), not `OWNER/REPO`.

---

## Experiment 6. The agent drafts the stakeholder map; you fix and render it

**Goal:** the local agent drafts a Mermaid map. You make it correct and explain every arrow.

1. In your team repo, create a branch: `git switch -c week2-agent-drafts`.
2. Make sure your notes are in `research/notes.csv` and your verified themes are in `research/themes.md` (from Experiment 3).
3. **Ask.** Start Aider with the local model. The notes are read-only; only the map file can change.

   In the course image, `OLLAMA_API_BASE` is already set, so run only the `aider` line. Native macOS / Linux:

   ```bash
   export OLLAMA_API_BASE=http://127.0.0.1:11434
   aider --model ollama_chat/qwen2.5-coder:3b --no-auto-commits --read research/notes.csv --read research/themes.md docs/stakeholder-map.md
   ```

   Windows (run `setx` once, then open a new terminal):

   ```powershell
   setx OLLAMA_API_BASE http://127.0.0.1:11434
   aider --model ollama_chat/qwen2.5-coder:3b --no-auto-commits --read research/notes.csv --read research/themes.md docs/stakeholder-map.md
   ```

   Paste the text of [prompt 04](examples/prompts/04-stakeholder-map.txt). Leave Aider with `/exit`.

4. **Inspect.** Run `git diff`. Open the file in the VS Code preview (**⇧⌘V** on macOS, **Ctrl+Shift+V** on Windows/Linux). Does it render? Is every arrow backed by a note ID? Is any role missing?
5. **Challenge, improve and decide.** Tell Aider exactly what is wrong (for example "node IDs must not contain spaces") and let it fix the file. Decide when it is right. Compare with the real 3B draft in [agent-run/](examples/agent-run/README.md#run-4-stakeholder-map-draft-llama323b) and the reviewed sample [stakeholder-map.md](examples/stakeholder-map.md).
6. **Explain.** Each member explains two arrows: who passes what to whom, and which note shows it.
7. Commit, push the branch, and open a pull request. Merge after one teammate reviews it.
8. **Log:** one row.

**Expected result:** GitHub shows a diagram, not code or an error box. Every arrow has a note ID in the table under it.

**If it fails**

- `aider: command not found`: finish the Week 1 Track 2 setup.
- Aider cannot reach the model: check that `OLLAMA_API_BASE` is set in **this** terminal, and that `ollama list` shows the model.
- The preview shows code, not a diagram: the Mermaid is invalid or VS Code is too old (see the setup guide, step 5). Node IDs must not contain spaces: write `SO[Shop owner]`, not `shop owner[Shop owner]`.
- GitHub shows an error box: paste the block into [mermaid.live](https://mermaid.live) to find the bad line.

---

## Experiment 7. The agent drafts problem canvas v1; you challenge it

**Goal:** a problem canvas v1 where every claim traces to a note.

1. Copy the template: `cp PATH-TO-COURSE-REPO/templates/problem-canvas.md docs/problem-canvas.md` (Windows PowerShell: `Copy-Item`).
2. **Ask.** On the same branch, start Aider as in Experiment 6, but with `docs/problem-canvas.md` as the editable file. Paste [prompt 05](examples/prompts/05-problem-canvas.txt).
3. **Inspect.** Run `git diff`. For every pain point, open the cited notes. Delete or mark every claim without a real note.
4. **Challenge and improve.** Use a challenge prompt from [prompt 06](examples/prompts/06-explain-back.md). For example: "Which of your statements are guesses rather than facts?" Then check the 5 Whys: no blame, no technology as a cause, F and G marked correctly.
5. **Explain.** Each member presents one section of the canvas to the team and the mentor, without reading it.
6. Compare with the reviewed sample [problem-canvas.md](examples/problem-canvas.md). Commit, open a pull request, and ask a teammate to review it.
7. **Log:** one row.

**Expected result:** all nine sections filled, every pain point with note IDs, unknowns written as "Unknown - ask the mentor" rather than invented.

**If it fails**

- Aider rewrites the whole template badly: run `git checkout -- docs/problem-canvas.md` and ask for one section at a time.
- The model invents numbers (for example "70% of files"): delete them. Use only numbers from notes, or write "baseline unknown".

---

## Experiment 8. Write the AI usage log rows and the explain-back note

**Goal:** a record of what the agents did, what you changed, and how you checked it.

1. Open `AI_USAGE_LOG.md` in your team repo (from Week 1, or copy [templates/ai-usage-log.md](../../../templates/ai-usage-log.md)).
2. Add one row per experiment where an AI was used. Example rows:

   | Date | Who | Tool | Purpose | What we accepted | What we changed | How we checked it |
   |---|---|---|---|---|---|---|
   | 2027-01-14 | Rahim | Ollama qwen2.5-coder:3b (local) | Group 20 anonymised notes into themes (prompt 01) | 3 of 7 themes | Split one mixed theme; dropped 2 themes grouped by speaker; fixed 1 wrong citation | `affinity.py --compare`; read every cited quote |
   | 2027-01-14 | Nadia | Copilot CLI | Create 10 labels and 8 issues from findings.md (prompt 03) | All commands, approved one by one | Asked it to use `gh` instead of MCP | Compared with `bootstrap_issues.sh --dry-run`; `gh issue list` |
   | 2027-01-15 | Tanvir | Aider + qwen2.5-coder:3b | Draft stakeholder map (prompt 04) | Node list | Rewrote invalid Mermaid; replaced theme labels with flows; added 3 missing roles | Rendered on GitHub; every arrow matched to a note ID |

3. Write a short explain-back note in `research/week-02-explain-back.md`: for each experiment, two or three sentences on what the agent did wrong and what the team learned.
4. Save the prompts you really used in `research/prompts/`.
5. Commit and push.

**Expected result:** at least one log row per AI-assisted experiment. The "How we checked it" column names a concrete check, not "looked fine".

**If it fails**

- You cannot remember what changed: compare the agent's output file with your final file (`git diff`), then write the row.
- See the [AI tools policy](../../../policies/ai-tools-policy.md) for the full rules.
