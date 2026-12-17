# Week 1 experiments

[← Stream B lab](README.md)

Do these in order. Experiments 1 and 6 are individual. Experiments 2 to 5 are done as a team, but **every member types the commands on their own computer**.

Each experiment says what you should see when it works, and what to do if it does not.
Commands are the same on macOS, Linux and Windows (PowerShell or Git Bash), unless a note says otherwise.

Before you start: finish the setup guide for your system ([macOS](setup/macos.md), [Windows](setup/windows.md), [Linux](setup/linux.md)).

---

## Experiment 1. Configure Git and check your setup (individual, 10 min)

**Goal.** Your computer is ready, and Git knows who you are.

1. Set your identity (skip if you did it in the setup guide):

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

**Expected result.** Each tool line says `PASS` (or `WARN` for optional tools). `user.name` and `user.email` say `PASS`. The last line is `RESULT: PASS`.

**If it fails.**
- A `FAIL` line names the tool and the minimum version. Go back to that step of your setup guide.
- "missing" means the command is not on your PATH. Open a **new** terminal window and run the check again.
- If you do not have the course repository yet, download the script from the course page, or ask a teammate to send it.

---

## Experiment 2. Create and clone the team repository (team, 15 min)

**Goal.** One shared repository for the team, on every member's computer.

**One person (the quality and release lead)** does steps 1 to 3 on GitHub:

1. Create a new **private** repository: name it `team-NN-<short-name>`, for example `team-03-trade-licence`. Tick **Add a README file**.
2. Go to **Settings → Collaborators** and invite every teammate and your mentor(s).
3. Copy the starter files from [`examples/team-repo-starter/`](examples/team-repo-starter/) into the repository (see Experiment 3).

**Every member:**

4. Accept the invitation in your email or at <https://github.com/notifications>.
5. Clone the repository. Use the **HTTPS** URL if you set up Git Credential Manager, or the **SSH** URL if you set up an SSH key:

   ```bash
   git clone https://github.com/<owner>/<repo>.git
   cd <repo>
   git log --oneline
   ```

**Expected result.** A new folder with the repository files. `git log --oneline` shows at least one commit, such as `Initial commit`.

**If it fails.**
- `Repository not found`: you have not accepted the invitation, or the URL has a typo. Private repositories look "not found" to people without access.
- A browser window does not open (HTTPS): check that Git Credential Manager is installed (setup guide, sign-in step).
- `Permission denied (publickey)` (SSH): your key is not on GitHub. Run `ssh -T git@github.com` to test.

---

## Experiment 3. First commit: add the starter files (one person, the team watches, 10 min)

**Goal.** The team repository has the course starter layout.

The quality and release lead does this, sharing their screen. Everyone else watches and asks questions.

1. Copy everything inside `weeks/week-01/stream-b/examples/team-repo-starter/` into the top folder of your team repository.
   Include the hidden files `.gitignore`, `.gitattributes` and `.vscode/`. On macOS, press `Cmd+Shift+.` in Finder to see hidden files.
   Replace the README that GitHub created.
2. Look at what Git sees:

   ```bash
   git status
   ```

3. Commit and push:

   ```bash
   git add .
   git commit -m "Add course starter layout"
   git push
   ```

4. Everyone else pulls the change:

   ```bash
   git pull
   ```

**Expected result.** On GitHub you see `CHARTER.md`, `AI_USAGE_LOG.md`, `docs/`, `hello/`, `reflections/` and the other starter files. Every member has them after `git pull`.

**If it fails.**
- `nothing to commit`: the files were copied to the wrong folder. Run `git status` in the folder that contains `.git`.
- `rejected ... fetch first`: someone else pushed first. Run `git pull`, then `git push` again.
- `Author identity unknown`: repeat Experiment 1, step 1.

---

## Experiment 4. Branch, pull request and review (every member, 15 min)

**Goal.** Everyone changes the repository through a pull request, and a teammate reviews it.

Each member adds their own line to the team table in `README.md`.

1. Get the latest `main` and create your own branch. Use your GitHub username:

   ```bash
   git switch main
   git pull
   git switch -c add-<your-username>
   ```

2. Open `README.md` in VS Code (`code README.md`). Fill in your row in the **Team** table: name, GitHub username and role. Save.
3. Commit and push the branch:

   ```bash
   git add README.md
   git commit -m "Add <your name> to team table"
   git push -u origin add-<your-username>
   ```

4. On GitHub, click **Compare & pull request**. Write one line about what you changed. Under **Reviewers**, choose one teammate.
5. The reviewer opens **Files changed**, checks the row, and clicks **Review changes → Approve**. If something is wrong, choose **Request changes** and say what.
6. After approval, the author clicks **Merge pull request**, then **Delete branch**.
7. Go back to `main` locally:

   ```bash
   git switch main
   git pull
   ```

**Expected result.** One merged pull request per member, each with an approving review. The team table on GitHub has every member's row.

**If it fails.**
- `fatal: a branch named ... already exists`: use `git switch add-<your-username>` without `-c`.
- The pull request says **This branch has conflicts**: someone merged a change to the same lines first. This is Experiment 5. Do it now.
- You cannot choose a reviewer: they have not accepted the collaborator invitation yet.

---

## Experiment 5. A deliberate merge conflict (pairs, 15 min)

**Goal.** See a conflict happen, understand it, and fix it calmly.

Work in pairs: **A** and **B**. Both start from the same `main`.

1. Both run:

   ```bash
   git switch main
   git pull
   ```

2. **A** creates a branch, changes the first line of `CHARTER.md` to `# Team charter: <team name> (A's version)`, commits and pushes:

   ```bash
   git switch -c conflict-a
   # edit line 1 of CHARTER.md, then:
   git commit -am "A: change charter title"
   git push -u origin conflict-a
   ```

   A opens a pull request, and B approves it. A merges it.

3. **B**, still on the **old** `main`, does the same on another branch but writes `(B's version)`:

   ```bash
   git switch -c conflict-b
   # edit line 1 of CHARTER.md, then:
   git commit -am "B: change charter title"
   ```

4. B brings in the new `main`:

   ```bash
   git pull origin main
   ```

   Git stops and says `CONFLICT (content): Merge conflict in CHARTER.md`.
   If Git asks how to reconcile divergent branches, run `git config --global pull.rebase false` and run the pull again.

5. B opens `CHARTER.md` in VS Code. The conflict looks like this:

   ```text
   <<<<<<< HEAD
   # Team charter: Team Delta (B's version)
   =======
   # Team charter: Team Delta (A's version)
   >>>>>>> 1a2b3c4...
   ```

   Talk with A. Agree on one title. Keep that line and delete the three marker lines (`<<<<<<<`, `=======`, `>>>>>>>`).
   VS Code also offers buttons: **Accept Current**, **Accept Incoming**, **Accept Both**.

6. B finishes the merge and pushes:

   ```bash
   git add CHARTER.md
   git commit -m "Merge main; agree charter title with A"
   git push -u origin conflict-b
   ```

7. B opens a pull request. A reviews and approves. B merges.
8. Swap roles if you have time.

**Expected result.** Both pull requests are merged. `CHARTER.md` has the agreed title and no `<<<<<<<` markers. `git log --oneline --graph` shows the two branches joining.

**If it fails.**
- No conflict appeared: A and B changed different lines, or B pulled before editing. Start again from step 1 and edit the **same** line.
- You are lost in the middle of a merge: run `git merge --abort` to go back to before step 4, and try again.
- Markers are still in the file after the commit: fix the file, then `git commit -am "Remove conflict markers"`.

**Lesson.** Conflicts are normal when people work in parallel. They are solved by talking, not by deleting someone else's work.

---

## Experiment 6. Run the hello checks (individual, 5 min)

**Goal.** Python and Node.js run code from your team repository.

From the top folder of your team repository:

macOS / Linux:

```bash
python3 hello/hello.py
node hello/hello.js
npm run hello
```

Windows (PowerShell):

```powershell
python hello/hello.py
node hello/hello.js
npm run hello
```

**Expected result.** Each program prints a line like `Hello from Python 3.12.3 on Linux.` and then `OK`. `npm run hello` prints the Node.js lines again.

**If it fails.**
- `FAIL: Python ... is too old`: install a newer Python (setup guide).
- `No such file or directory`: you are in the wrong folder. Run `ls` (or `dir`) and check that you can see `hello/`.
- `python` opens the Microsoft Store (Windows): see the Windows guide troubleshooting.
- `npm ERR! Missing script: "hello"`: `package.json` was not copied in Experiment 3.

---

## When you are done

- Commit your setup-check output to `docs/setup-checks/<your-username>.txt` through a pull request. This is part of the [homework](../homework.md).
- Tell your mentor in the check-in which experiments failed and how you fixed them.
