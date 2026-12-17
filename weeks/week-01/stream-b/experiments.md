# Week 1 experiments

[← Stream B lab](README.md)

In this course **agents do the labour**. You brainstorm with them, understand what they produced, explain it, and decide what to keep.
No step here asks you to type boilerplate by hand: if you are typing code yourself, ask the agent instead, then check it.
Every experiment follows the same five steps:

| Step | What you do |
|---|---|
| 1. **Ask** | Give the agent a clear goal, context and limits. |
| 2. **Inspect** | Read everything it produced: every line of the diff, every command it ran. |
| 3. **Explain** | Explain the result in your own words, to a teammate or in a short note. |
| 4. **Challenge and improve** | Find at least one weakness, get it fixed, and **decide** what to keep, reject or redirect. |
| 5. **Log** | Add a row to `AI_USAGE_LOG.md`. |

Each experiment ends with an **explain-back** and a **log row**. Marks go to understanding, not typing.

**Agent safety rules** (from the [course toolchain guide](../../../docs/agentic-toolchain.md)):

1. Agents work on a **branch**, never on `main`.
2. **Read every diff** before you accept it. If you cannot explain a change, do not keep it.
3. **Approve commands one at a time.** Never turn on auto-approve.
4. **No secrets** in prompts or files.
5. **Sensitive data stays local** (Track 2 only).
6. **Log it.**

Before you start: finish the setup guide for your system ([macOS](setup/macos.md), [Windows](setup/windows.md), [Linux](setup/linux.md)), including Track 1 (Copilot) and Track 2 (Ollama and Aider).
Commands are the same on macOS, Linux and Windows (PowerShell or Git Bash), unless a note says otherwise. On Windows, type `python` instead of `python3`.
**Using the course image (Path A)?** Run every command inside the container. The course files are at `/course`, so the setup check is `bash /course/weeks/week-01/stream-b/scripts/check-setup.sh` and the starter files are in `/course/weeks/week-01/stream-b/examples/team-repo-starter/`.

**How to write a log row.** Add one line to the table in `AI_USAGE_LOG.md`:

| Date | Who | Tool | Purpose | What we accepted | What we changed | How we checked it |
|---|---|---|---|---|---|---|
| 2027-01-08 | Rahim | Copilot agent (VS Code) | Write hello.py and its test | Both files | Renamed a function; removed an unused import | Ran the program and the tests; read the diff |

---

## Experiment 1. Check your setup, and let the agent explain it (individual, 10 min)

**Goal.** Your computer is ready for both agent tracks, and you understand the check.

1. Set your Git identity (skip if you did it in the setup guide):

   ```bash
   git config --global user.name "Your Name"
   git config --global user.email "you@example.com"
   git config --global init.defaultBranch main
   ```

2. Run the setup check from the course repository folder.

   macOS / Linux:

   ```bash
   bash weeks/week-01/stream-b/scripts/check-setup.sh
   ```

   Windows (PowerShell):

   ```powershell
   powershell -ExecutionPolicy Bypass -File .\weeks\week-01\stream-b\scripts\check-setup.ps1
   ```

3. **Ask.** Start Copilot CLI in the course repository folder (`copilot`) and ask:

   ```text
   Read weeks/week-01/stream-b/scripts/check-setup.sh.
   Explain in plain English how it decides PASS, WARN or FAIL.
   How does it check that the Ollama server is running?
   ```

4. **Inspect.** Open the script and check two of the agent's claims against the real code.

**Expected result.** The last line of the check is `RESULT: PASS`. The agent's explanation matches the code.

**Explain-back.** Tell a teammate how the script checks for the coding model. Point to the lines.
**Log.** One row: Copilot CLI, "explain setup-check script", what was right or wrong.

**If it fails.**
- A `FAIL` line names the tool. Go back to that step of your setup guide.
- `ollama server not running`: start the Ollama app (or `ollama serve`) and run the check again.
- `coding model missing`: run `ollama pull qwen2.5-coder:3b` (or `:7b` on 16 GB laptops).
- `copilot` says you have no access: sign in to Copilot in VS Code first (setup guide, Track 1).

---

## Experiment 2. Create the team repository and let the agent explain it (team, 15 min)

**Goal.** One shared repository for the team, and everyone understands what is in it.

**The quality and release lead** does steps 1 to 3 on GitHub and shares the screen:

1. Create a new **private** repository named `team-NN-<short-name>`, for example `team-03-trade-licence`. Tick **Add a README file**.
2. Go to **Settings → Collaborators** and invite every teammate and your mentor(s).
3. Clone it, copy everything inside [`examples/team-repo-starter/`](examples/team-repo-starter/) into it (including the hidden files `.gitignore`, `.gitattributes` and `.vscode/`), and push:

   ```bash
   git clone https://github.com/<owner>/<repo>.git
   cd <repo>
   # copy the starter files here, replacing README.md
   git add .
   git commit -m "Add course starter layout"
   git push
   ```

   This first commit goes straight to `main`, because the repository is empty. From now on, everything goes through a branch and a pull request.

**Every member:**

4. Accept the invitation, then clone the repository and open it in VS Code:

   ```bash
   git clone https://github.com/<owner>/<repo>.git
   cd <repo>
   code .
   ```

5. **Ask.** In Copilot Chat (agent mode), ask:

   ```text
   Explain this repository to a new team member.
   What is each folder and file for? What should we do first?
   Are there any problems in the code?
   ```

6. **Inspect.** Compare the answer with the repository README. Did it notice the bug in `fees/fee.py`? Did it invent anything that is not there?

**Expected result.** Everyone has the repository. The agent gives a mostly correct tour. It may or may not spot the bug.

**Explain-back.** Each member explains one folder to the team without looking at the agent's answer.
**Log.** One row per member.

**If it fails.**
- `Repository not found`: accept the invitation first. Private repositories look "not found" to people without access.
- No browser window for sign-in (HTTPS): check Git Credential Manager (setup guide, sign-in step).
- Copilot cannot see the files: make sure you opened the repository folder itself in VS Code (`code .`).

---

## Experiment 3. Your first pull request, made with the agent (every member, 10 min)

**Goal.** Everyone changes the repository through a branch and a reviewed pull request.

1. Create your own branch:

   ```bash
   git switch main
   git pull
   git switch -c add-<your-username>
   ```

2. **Ask.** In Copilot Chat (agent mode): `In README.md, fill in one row of the Team table for me: name <your name>, GitHub username <username>, role <your role>. Change nothing else.`
3. **Inspect.** Run `git diff`. Exactly one line should change. If the agent changed more, ask it to undo the extra changes.
4. Commit and push yourself:

   ```bash
   git add README.md
   git commit -m "Add <your name> to team table"
   git push -u origin add-<your-username>
   ```

5. On GitHub, open a pull request and choose a teammate as reviewer. The reviewer reads **Files changed**, then **Approve** or **Request changes**. Then merge and delete the branch.

**Expected result.** One merged pull request per member, each with an approving review.

**Explain-back.** The reviewer says in the review comment what they checked.
**Log.** One row: Copilot agent, "edit README team table".

**If it fails.**
- `This branch has conflicts`: two people changed the same line. Pull `main` into your branch and see Experiment 7.
- You cannot choose a reviewer: they have not accepted the invitation yet.

---

## Experiment 4. The agent writes the hello checks and a test (pairs, 20 min)

**Goal.** Let the agent write small, working code with tests, and review it like a professional.

One pair writes the Python version and another pair the Node.js version. Each pair works on its own branch.

1. Create a branch: `git switch -c hello-python` (or `hello-node`).
2. **Ask.** Give Copilot (agent mode) this specification. Use the one for your language.

   Python:

   ```text
   Create hello/hello.py. It prints "Hello from Python <version> on <OS>." and then "OK".
   If Python is older than 3.10 it prints a FAIL message and exits with code 1.
   Put the version check in a function is_supported(version) that takes a (major, minor) tuple.
   Create hello/test_hello.py with unittest tests for is_supported: (3, 9) is False, (3, 10) is True, (4, 0) is True.
   Use only the standard library. Then run the program and the tests.
   ```

   Node.js:

   ```text
   Create hello/hello.js. It prints "Hello from Node.js <version> on <platform>." and then "OK".
   If Node.js is older than 20 it prints a FAIL message and sets exit code 1.
   Put the check in a function isSupported(major) and export it. Only run the main code when the file is run directly.
   Create hello/hello.test.js using the built-in node:test runner: 18 is false, 20 is true, 26 is true.
   No npm packages. Then run the program and the tests.
   ```

3. **Inspect.** Approve each command the agent wants to run, one at a time. Then read the full diff (`git diff`, or the **Source Control** view in VS Code). Run it yourself:

   ```bash
   python3 hello/hello.py
   python3 -m unittest discover -s hello -v
   node hello/hello.js
   node --test hello/hello.test.js
   ```

4. **Challenge and improve.** Find at least one thing to improve: a missing test (for example `(2, 7)`), an unclear name, or an unused import. Ask the agent to fix it, and check again.
5. Commit, push, and open a pull request. The other pair reviews it. Merge when approved.
6. Afterwards, compare with the [reference answer](examples/hello-reference/). It is one correct answer, not the only one.

**Expected result.** Each program prints `OK`. All tests pass (`OK` from unittest, `pass 3` from node:test). Both pull requests are merged.

**Explain-back.** Each member explains one function and one test to the other pair: what it checks and why.
**Log.** One row per pair, including what you changed in step 4.

**If it fails.**
- `ModuleNotFoundError: No module named 'hello'`: run the tests with `-s hello` exactly as shown, from the top folder.
- The agent wrote files somewhere else: ask it to move them into `hello/`, or move them yourself.
- The agent used a library you must install: ask it to use only the standard library, as the specification says.

---

## Experiment 5. Fix a planted bug with the local agent (pairs, 15 min)

**Goal.** Use the Track 2 local agent (Aider) to find and fix a real bug, and prove the fix with tests.

`fees/fee.py` calculates a trade licence renewal fee. It has a deliberate bug.

1. Create a branch and run the tests:

   ```bash
   git switch main
   git pull
   git switch -c fix-fee-bug
   python3 -m unittest discover -s fees -v
   ```

   You should see `FAILED (failures=3)`.

2. **Ask.** Start Aider with the local model (use `:7b` on 16 GB laptops):

   ```bash
   aider --model ollama_chat/qwen2.5-coder:3b --no-auto-commits fees/fee.py fees/test_fee.py
   ```

   Type:

   ```text
   The tests in fees/test_fee.py fail. Find the bug in fees/fee.py and fix it.
   Change as little as possible. Do not change the tests.
   ```

   Type `/exit` when it has finished.

3. **Inspect.** Run `git diff`. Exactly one line should change. Run the tests again.
4. **Challenge.** If the agent changed the tests, or changed more than one line, undo it (`git restore fees/`) and ask again with a clearer prompt.
5. Commit, push, and open a pull request. A teammate reviews it.

**Expected result.** One changed line in `fee.py`. The tests print `OK` (4 tests).

**Explain-back.** Write two or three sentences in the pull request description: what the bug was, why the tests caught it, and why the fix is correct.
**Log.** One row: Aider + `qwen2.5-coder`, "fix fee bug".

**If it fails.**
- Aider cannot reach the model: check `ollama list` works and `OLLAMA_API_BASE` is set (setup guide, Track 2).
- The answer is cut off or confused: the context window is too small. See setup guide, Track 2 step 3.
- The small model cannot find the bug after two tries: that is a result too. Note it for Experiment 6, then ask Copilot.

---

## Experiment 6. Same task, two agents: compare (pairs, 20 min, can finish at home)

**Goal.** Learn when a small local model is enough, and when you need a stronger cloud agent.

Both members of the pair do the **same** task, one with each agent, on two branches.

**The task:**

```text
In fees/fee.py, make renewal_fee raise ValueError if base_fee is negative.
Add a test for it in fees/test_fee.py. Keep all existing tests passing.
```

1. Member A: `git switch -c compare-local` and use Aider with the local model (as in Experiment 5).
2. Member B: `git switch -c compare-copilot` and use Copilot (agent mode or Copilot CLI).
3. **Inspect.** Both run the tests and read the diff.
4. Fill in a table together in `docs/agent-comparison.md`:

   | Question | Local (Aider + qwen2.5-coder) | Copilot |
   |---|---|---|
   | Did the tests pass first time? |  |  |
   | How many lines changed? |  |  |
   | Anything wrong or unnecessary in the diff? |  |  |
   | Time taken (minutes) |  |  |
   | Which would you use for this task, and why? |  |  |

5. Merge **one** of the two branches through a reviewed pull request. Close the other pull request with a comment explaining why. Add `docs/agent-comparison.md` in the merged pull request.

**Expected result.** A filled comparison table. One merged change with a new test. All tests pass.

**Explain-back.** In the comparison file, each member writes one sentence: when they would use the local model instead of Copilot.
**Log.** One row per agent.

**If it fails.**
- Both branches change the same lines: that is expected. Only merge one.
- Copilot says you reached your monthly limit: use the local model for both, with two different prompts, and compare the prompts.

---

## Experiment 7. A merge conflict, resolved with the agent's help (pairs, 15 min)

**Goal.** See a conflict happen, let the agent explain it, and resolve it yourselves.

Work in pairs: **A** and **B**. Both start from the same `main`.

1. Both run `git switch main` and `git pull`.
2. **A** creates a branch, changes the first line of `CHARTER.md` to `# Team charter: <team name> (A's version)`, commits, pushes, opens a pull request, gets B's approval and merges:

   ```bash
   git switch -c conflict-a
   # edit line 1 of CHARTER.md, then:
   git commit -am "A: change charter title"
   git push -u origin conflict-a
   ```

3. **B**, still on the **old** `main`, does the same on another branch, but writes `(B's version)`:

   ```bash
   git switch -c conflict-b
   # edit line 1 of CHARTER.md, then:
   git commit -am "B: change charter title"
   git pull origin main
   ```

   Git stops with `CONFLICT (content): Merge conflict in CHARTER.md`.
   If Git asks how to reconcile divergent branches, run `git config --global pull.rebase false` and pull again.

4. **Ask.** B asks Copilot (Chat or CLI):

   ```text
   I have a merge conflict in CHARTER.md. Explain what each side of the conflict is,
   where it came from, and suggest a resolution. Do not run any git commands.
   ```

5. **Inspect and decide.** B and A read the explanation and the conflict markers together:

   ```text
   <<<<<<< HEAD
   # Team charter: Team Delta (B's version)
   =======
   # Team charter: Team Delta (A's version)
   >>>>>>> 1a2b3c4...
   ```

   Agree on one title. **You** decide, not the agent. Edit the file so the markers (`<<<<<<<`, `=======`, `>>>>>>>`) are gone.

6. Finish the merge and push:

   ```bash
   git add CHARTER.md
   git commit -m "Merge main; agree charter title with A"
   git push -u origin conflict-b
   ```

7. B opens a pull request. A reviews and approves. B merges.

**Expected result.** Both pull requests merged. `CHARTER.md` has the agreed title and no conflict markers. `git log --oneline --graph` shows the two branches joining.

**Explain-back.** B explains to A, without the agent: what `HEAD` means in the conflict, and why Git could not merge on its own.
**Log.** One row: Copilot, "explain merge conflict".

**If it fails.**
- No conflict appeared: A and B changed different lines, or B pulled before editing. Start again and edit the **same** line.
- You are lost in the middle of a merge: `git merge --abort` takes you back to before the pull.
- The agent ran Git commands without asking: stop it, check `git status`, and remember rule 3.

**Lesson.** Conflicts are normal when people work in parallel. The agent can explain them. People decide what the right result is.

---

## When you are done

- Commit your setup-check output to `docs/setup-checks/<your-username>.txt` through a pull request.
- Write one explain-back note (see the [homework](../homework.md)).
- Check that `AI_USAGE_LOG.md` has a row for every agent session.
- Tell your mentor in the check-in which experiments failed and how you fixed them.
