# Week 1, Stream B: team formation and tool setup

[← Week 1 overview](../README.md)

**Led by:** Orangebd subject-matter expert (SME), with team mentors
**Length:** 1 hour lab + mentor check-in (about 15 minutes per team)
**Room needs:** projector, Wi-Fi for every student, power sockets

## Goals for the lab

By the end of the lab, every student:

1. is in a team of 4 or 5, with a starting role;
2. has read the problem pack;
3. has Git, VS Code, Python and Node.js working, or a clear plan to fix what is missing;
4. has cloned the team repository and made at least one commit through a pull request.

Students can only finish this if they install the tools **before** the lab.
Send the setup guides to students at least three days before Week 1 (see "Before the lab" below).

## Before the lab (SME and mentors)

- [ ] Send students the three setup guides: [macOS](setup/macos.md), [Windows](setup/windows.md), [Linux](setup/linux.md). Ask them to run the setup check at home.
- [ ] Prepare the final team list, or the rules for forming teams in class (see below).
- [ ] Replace the [sample problem pack](examples/problem-pack.md) with the real one. Name a mentor for each problem.
- [ ] Ask each mentor to create a GitHub account and share their username.
- [ ] Test the [setup-check scripts](scripts/) and the [team repository starter](examples/team-repo-starter/) on one Windows, one macOS and one Linux laptop.
- [ ] Put the installers on a USB drive in case the network is slow.

## Timed plan (60 minutes)

| Time | Activity | Who | Output |
|---|---|---|---|
| 0:00–0:05 | Welcome. How Stream B works: one lab a week, then mentor check-in. | SME | — |
| 0:05–0:15 | **Form teams.** 4 or 5 students each. Mix skills and backgrounds. Agree starting roles (see table below). | Students, SME | Team list with roles |
| 0:15–0:25 | **Release the problem pack.** Walk through it. Teams start ranking their top three. | SME | Draft ranking |
| 0:25–0:35 | **Setup check.** Everyone runs the check script ([Experiment 1](experiments.md#experiment-1-configure-git-and-check-your-setup-individual-10-min)). Mentors help anyone with a `FAIL`. | All | Setup-check output |
| 0:35–0:50 | **Team repository.** Create the repo, add starter files, clone ([Experiments 2 and 3](experiments.md#experiment-2-create-and-clone-the-team-repository-team-15-min)). | Release lead, team | Repo with starter layout |
| 0:50–0:58 | **First pull request.** Each member adds their row to the team table ([Experiment 4](experiments.md#experiment-4-branch-pull-request-and-review-every-member-15-min)). Finish at home if needed. | All | At least one merged pull request |
| 0:58–1:00 | Explain the [homework](../homework.md). Experiments 5 and 6 are done at home. | SME | — |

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
| [examples/team-repo-starter/](examples/team-repo-starter/) | Starter files for each team repository |
| [experiments.md](experiments.md) | Six hands-on experiments with expected results |

## What the setup check tests

| Check | Minimum | Required |
|---|---|---|
| Git | 2.28 (needed for `init.defaultBranch`) | Yes |
| Python | 3.10 | Yes |
| Node.js | 20 | Yes |
| npm | 9 | Yes |
| VS Code `code` command | 1.80 | No (warning only) |
| GitHub CLI `gh` | 2.0 | No (needed from Week 2) |
| `git config user.name` and `user.email` | set | Yes |
| `init.defaultBranch` | `main` | No (warning only) |
| `core.autocrlf` (Windows only) | `true` | No (warning only) |

The script exits with code 0 when all required checks pass, and 1 otherwise.
It reads settings only. It does not install or change anything.

## Common problems in the lab

- **Slow Wi-Fi.** Do not let 40 students download installers at once in the lab. Setup should be done at home. Use the USB drive for the few who could not.
- **Windows "not recognized" after install.** Students must open a new terminal window.
- **Wrong email in Git.** Commits will not link to the student's GitHub profile. Fix with `git config --global user.email` and use the GitHub email.
- **Students who cannot finish setup.** Pair them with a teammate for today. Record their name and agree a fix before Week 2. Nobody should fall behind in silence.

## Link to later weeks

- Week 2 uses this repository for interview notes, the problem canvas, GitHub Issues and a project board.
- The setup-check output, charter and problem ranking are part of the [Week 1 homework](../homework.md), which feeds Gate 1 (Week 5).
