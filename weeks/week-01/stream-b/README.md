# Week 1, Stream B: team formation, tool setup and first agents

<!-- figure:start -->
<a href="https://thinking-automata.github.io/industry-practices-agentic-se/interactive/week-01-stream-b.html"><img src="../../../docs/figures/week-01-stream-b.svg" alt="Week 1 · Stream B: team formation, tools and first agents. Click to open the interactive version." width="100%"></a>

*Click the figure to open the interactive version.*
<!-- figure:end -->

[← Week 1 overview](../README.md)

**Led by:** Orangebd subject-matter expert (SME), with team mentors
**Length:** 1 hour lab + mentor check-in (about 15 minutes per team)
**Room needs:** projector, Wi-Fi for every student, power sockets

## Goals for the lab

By the end of the lab, every student:

1. is in a team of 4 or 5, with a starting role;
2. has read the problem pack;
3. has Git, VS Code, Python, Node.js and both AI agent tracks working, or a clear plan to fix what is missing. **Track 1** is GitHub Copilot in VS Code and Copilot CLI. **Track 2** is Ollama with `qwen2.5-coder` and Aider;
4. has used an agent to explain the team repository and to make a change, read the diff, and explained it;
5. has made at least one commit through a reviewed pull request, with an AI usage log row.

All tools are free. See the [learning method and free toolchain](../../../docs/agentic-toolchain.md).
Every lab activity follows **Ask → Inspect → Explain → Challenge and improve → Log**: agents do the labour; students brainstorm, understand, explain and decide.

Students can only finish this if they install the tools **before** the lab.
Send the setup guides to students at least three days before Week 1 (see "Before the lab" below).
The model download (1.9 to 4.7 GB) must happen at home, not on the lab Wi-Fi.

## Before the lab (SME and mentors)

- [ ] Send students the three setup guides: [macOS](setup/macos.md), [Windows](setup/windows.md), [Linux](setup/linux.md). Recommend **Path A, the course image** ([guide](../../../docker/README.md)); Path B is the native alternative. Ask them to run the setup check at home.
- [ ] Pull the course image on the classroom computer and run `course-portal`, so you can show the Week 1 quiz at `http://localhost:8080/quiz/week-01`.
- [ ] Prepare the final team list, or the rules for forming teams in class (see below).
- [ ] Replace the [sample problem pack](examples/problem-pack.md) with the real one. Name a mentor for each problem.
- [ ] Ask each mentor to create a GitHub account and share their username.
- [ ] Test the [setup-check scripts](scripts/) and the [team repository starter](examples/team-repo-starter/) on one Windows, one macOS and one Linux laptop.
- [ ] Put the installers and the `qwen2.5-coder:3b` model files on a USB drive in case the network is slow.
- [ ] Remind students to apply for GitHub Education early. Copilot Student needs it; Copilot Free works meanwhile.
- [ ] Read the agent safety rules in the toolchain guide. Enforce them in the lab: branches only, read every diff, no auto-approve.

## Timed plan (60 minutes)

| Time | Activity | Who | Output |
|---|---|---|---|
| 0:00–0:05 | Welcome. How Stream B works: one lab a week, then mentor check-in. | SME | — |
| 0:05–0:15 | **Form teams.** 4 or 5 students each. Mix skills and backgrounds. Agree starting roles (see table below). | Students, SME | Team list with roles |
| 0:15–0:25 | **Release the problem pack.** Walk through it. Teams start ranking their top three. | SME | Draft ranking |
| 0:25–0:32 | **Setup check.** Everyone runs the check script and asks Copilot CLI to explain it ([Experiment 1](experiments.md#experiment-1-check-your-setup-and-let-the-agent-explain-it-individual-10-min)). Mentors help anyone with a `FAIL`. | All | Setup-check output |
| 0:32–0:47 | **Team repository.** Create the repo, add starter files, clone; the agent explains the repo, students check its answer ([Experiment 2](experiments.md#experiment-2-create-the-team-repository-and-let-the-agent-explain-it-team-15-min)). | Release lead, team | Repo with starter layout |
| 0:47–0:57 | **First pull request with the agent.** Each member asks the agent to add their row to the team table, reads the diff, opens a pull request ([Experiment 3](experiments.md#experiment-3-your-first-pull-request-made-with-the-agent-every-member-10-min)). | All | At least one merged pull request |
| 0:57–1:00 | Explain the [homework](../homework.md) and the [quiz](../README.md#quiz). Experiments 4 to 7 are done at home or in the mentor check-in. | SME | — |

**Mentor check-in (after the lab, about 15 minutes per team).**
Meet each team at its table. Check the team list and roles. Note anyone whose setup still fails, and agree a fix by Week 2. Answer first questions about the problems. Record in your notes who was present.

## Forming teams

- 4 or 5 students per team. Avoid teams of 3; they struggle when one member is absent.
- Mix skills: each team should have at least one confident programmer and at least one confident writer or presenter.
- Avoid teams made only of close friends. In industry you do not choose your colleagues.
- Option: let students form teams for 5 minutes, then the SME adjusts sizes and balance.

## Starting roles

Roles help the team share work. They rotate after each gate, so everyone tries several roles.
Every role still writes code and documents. A role is a responsibility, not a limit.

| Role | Main responsibility until Gate 1 |
|---|---|
| Product owner (client voice) | Speaks for the client and users. Keeps the problem statement clear. Ranks the work. |
| Scrum master / facilitator | Runs team meetings. Tracks actions. Raises blockers with the mentor. |
| Process analyst | Leads the as-is study: interviews, process notes, later the BPMN model. |
| Designer | Leads personas, journey maps and, later, the prototype. |
| Quality and release lead | Owns the repository: settings, reviews, setup checks, and the gate submission. |

A team of 4 merges designer and process analyst, or the product owner takes the designer role.

## Files for this lab

| File | Purpose |
|---|---|
| [setup/macos.md](setup/macos.md) | Step-by-step setup for macOS |
| [setup/windows.md](setup/windows.md) | Step-by-step setup for Windows |
| [setup/linux.md](setup/linux.md) | Step-by-step setup for Ubuntu/Debian, with Fedora notes |
| [scripts/check-setup.sh](scripts/check-setup.sh) | Setup check for macOS and Linux |
| [scripts/check-setup.ps1](scripts/check-setup.ps1) | Setup check for Windows (PowerShell) |
| [examples/problem-pack.md](examples/problem-pack.md) | Sample problem pack (Orangebd replaces it with the real one) |
| [examples/team-repo-starter/](examples/team-repo-starter/) | Starter files for each team repository, including practice code with a planted bug (`fees/`) |
| [examples/hello-reference/](examples/hello-reference/) | One correct answer for Experiment 4, for mentors and comparison |
| [experiments.md](experiments.md) | Seven agentic experiments, each with expected result, explain-back and log row |

## What the setup check tests

| Check | Minimum | Required |
|---|---|---|
| Git | 2.28 (needed for `init.defaultBranch`) | Yes |
| Python | 3.10 | Yes |
| Node.js | 20 | Yes |
| npm | 9 | Yes |
| VS Code `code` command | 1.80 | No (warning only) |
| GitHub CLI `gh` | 2.0 | No (needed from Week 2) |
| GitHub Copilot CLI (`copilot`) | installed | Yes (Track 1) |
| Ollama (`ollama`) | installed | Yes (Track 2) |
| Ollama server reachable at `http://127.0.0.1:11434` (or `OLLAMA_API_BASE`) | running | Yes (Track 2) |
| A `qwen2.5-coder` model pulled | any size | Yes (Track 2) |
| Aider (`aider`) | installed | Yes (Track 2) |
| Claude Code (`claude`) | 1.0 | No (optional Track 4) |
| `git config user.name` and `user.email` | set | Yes |
| `init.defaultBranch` | `main` | No (warning only) |
| `core.autocrlf` (Windows only) | `true` | No (warning only) |

The script exits with code 0 when all required checks pass, and 1 otherwise.
It reads settings only. It does not install or change anything.
The script cannot check that you are signed in to Copilot. Experiment 1 checks that.

## Common problems in the lab

- **Slow Wi-Fi.** Do not let 40 students download installers at once in the lab. Setup should be done at home. Use the USB drive for the few who could not.
- **Windows "not recognized" after install.** Students must open a new terminal window.
- **Wrong email in Git.** Commits will not link to the student's GitHub profile. Fix with `git config --global user.email` and use the GitHub email.
- **Model download not done.** Copy `qwen2.5-coder:3b` from the USB drive, or pair the student with a teammate for Track 2 today.
- **Copilot "no access".** The student has not signed in to Copilot in VS Code yet. Signing in once starts Copilot Free.
- **Slow local model.** On 8 GB laptops, use `qwen2.5-coder:3b` (or `:1.5b`) and close the browser.
- **Students accepting agent changes without reading them.** Stop and ask them to explain the diff. This is the core skill of the course.
- **Students who cannot finish setup.** Pair them with a teammate for today. Record their name and agree a fix before Week 2. Nobody should fall behind in silence.

## Link to later weeks

- Week 2 uses this repository for interview notes (grouped by the local model only), the problem canvas, and GitHub Issues and a project board created through the agent.
- The setup-check output, charter and problem ranking are part of the [Week 1 homework](../homework.md), which feeds Gate 1 (Week 5).
