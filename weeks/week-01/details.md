# Week 1 details

[← Week 1 overview](README.md)

Everything about Week 1 in one place: goals, schedule, files, datasets, checklist and what it feeds into.

This week you meet the industry view of software, form your team, see the problems you can choose from, and start working with AI agents.
By the end of the week, your team has a shared GitHub repository, two working AI agents on every laptop, and every member has reviewed and explained an agent's change.

How you learn: see the [learning method and free toolchain](../../docs/agentic-toolchain.md).

## Goals

By the end of Week 1, you can:

1. explain the four parts of an industry project: client, product, team and delivery;
2. describe how a software company takes a project from tender to release and support;
3. give common reasons why projects fail, and explain what ownership means;
4. work in a team of 4 or 5 with a clear starting role;
5. use Git and GitHub to clone a repository, commit, open a pull request and review a teammate's work;
6. use two free AI agents, GitHub Copilot (Track 1) and a local model with Ollama and Aider (Track 2), from the course image;
7. direct an agent to make a change on a branch, read its diff, explain it, decide whether to keep it, and log it;
8. judge agent output: spot what it missed, what it invented, and when to use the local model instead.

## Class schedule

| Part | Length | Led by | What happens |
|---|---|---|---|
| Stream A | 2 hours | Md. Shamim Hossain (Orangebd) | Talk and real Orangebd cases (non-technical, no tool training). Group exercise with an AI chat assistant: the AI maps who does what, groups check, explain and improve it. |
| Stream B lab | 1 hour | Orangebd subject-matter expert | Team formation, problem pack, setup check (both agent tracks), team repository explained by the agent, first agent-made pull request |
| Mentor check-in | about 15 minutes per team | Team mentor(s) | Roles, setup and agent problems, first explain-backs, first questions about the problems |

**Before class:** set up at home. The easiest way is **Path A, the course image**.
Install Docker, then start the image with Codespaces, VS Code Dev Containers or `docker run`. See [the course image guide](../../docker/README.md) and Path A in your setup guide.
Then install Ollama on your own computer and pull the model (1.9 to 4.7 GB). The lab Wi-Fi cannot handle 40 downloads at once.
Path B, the native install, is the alternative for students who cannot run Docker.
**Bring your laptop to both streams.** The Stream A exercise needs one laptop per group with an AI chat assistant.

## Stream A: How industry really works

| File | What it is |
|---|---|
| [stream-a/session-plan.md](stream-a/session-plan.md) | Session plan with timed agenda and key points |
| [stream-a/discussion-questions.md](stream-a/discussion-questions.md) | Questions for class, team or reflection |
| [stream-a/exercise.md](stream-a/exercise.md) | AI-assisted group exercise: who does what when a citizen service goes online |

## Stream B: Team formation, tool setup and first agents

| File | What it is |
|---|---|
| [stream-b/lab-plan.md](stream-b/lab-plan.md) | Lab plan: teams, roles, timings |
| [stream-b/setup/macos.md](stream-b/setup/macos.md) | Setup guide for macOS: tools, Track 1 (Copilot), Track 2 (Ollama + Aider), optional Track 4 |
| [stream-b/setup/windows.md](stream-b/setup/windows.md) | Setup guide for Windows: same tracks |
| [stream-b/setup/linux.md](stream-b/setup/linux.md) | Setup guide for Linux (Ubuntu/Debian, with Fedora notes): same tracks |
| [stream-b/scripts/check-setup.sh](stream-b/scripts/check-setup.sh) | Setup check for macOS and Linux |
| [stream-b/scripts/check-setup.ps1](stream-b/scripts/check-setup.ps1) | Setup check for Windows |
| [stream-b/examples/problem-pack.md](stream-b/examples/problem-pack.md) | Sample problem pack (to be replaced by Orangebd) |
| [stream-b/examples/team-repo-starter/](stream-b/examples/team-repo-starter/) | Starter files for your team repository, with a planted bug to fix |
| [stream-b/examples/hello-reference/](stream-b/examples/hello-reference/) | One correct answer for Experiment 4 (look after you finish) |
| [stream-b/experiments.md](stream-b/experiments.md) | Seven agentic experiments: the agent explains the repo, writes code and tests, fixes a bug; local vs Copilot; a merge conflict |

## Quiz

The graded Week 1 quiz is in **Quizzes** in the [course LMS](https://agentic-se.62-171-148-12.sslip.io) (25 minutes). It mixes question types, half Stream A and half Stream B, and most questions ask you to judge agent output. One or two ask you to explain a decision in your own words.
It opens when the teacher unlocks it. Each student gets one attempt.

Three practice sets help you prepare. Each shows your score and an explanation for every answer straight away.

- Practice set 1 is public: [practice/set-1.json](practice/set-1.json). Take it in the LMS, or in the course image: run `course-portal` and open <http://localhost:8080/quiz/week-01>.
- Practice sets 2 and 3 are in the LMS only.
- Instructors can show practice set 1 on the projector with `course-portal`.

## Files and datasets

Everything you need this week is in this folder. In the course image it is at `/course/weeks/week-01/`.
In the course portal (`course-portal`), follow the links on this page, or open **All datasets** for the data files.

| File | What it is | Used in |
|---|---|---|
| [stream-b/examples/problem-pack.md](stream-b/examples/problem-pack.md) | Sample problem pack: six anonymised problems | Stream B lab, homework T2 |
| [stream-b/examples/problem-pack.csv](stream-b/examples/problem-pack.csv) | The same six problems as a table, for agents to summarise and compare | Homework T2 |
| [stream-b/examples/team-repo-starter/](stream-b/examples/team-repo-starter/) | Starter files for your team repository: charter, AI usage log, folders | Experiment 2 |
| [stream-b/examples/team-repo-starter/fees/](stream-b/examples/team-repo-starter/fees/) | Practice code with a planted bug, and its tests | Experiments 5 and 6 |
| [stream-b/examples/hello-reference/](stream-b/examples/hello-reference/) | One correct answer for the hello checks (look after you finish) | Experiment 4 |
| [stream-b/scripts/check-setup.sh](stream-b/scripts/check-setup.sh) and [check-setup.ps1](stream-b/scripts/check-setup.ps1) | Setup check scripts | Experiment 1, homework T3 |
| [stream-a/exercise.md](stream-a/exercise.md) | Starting prompt and checklist for the AI-assisted "who does what" map | Stream A exercise |
| [stream-b/experiments.md](stream-b/experiments.md) | Every prompt and specification for the seven experiments | Stream B lab and homework |
| [practice/set-1.json](practice/set-1.json) | Practice set 1 (the graded quiz and sets 2–3 are in the LMS) | Quiz |

## Homework and slides

- [Homework](homework.md): team charter (LMS), problem ranking, setup checks with agent proof, explain-back note, quiz (LMS), reflection (LMS), AI usage log. Due before the Week 2 class.
- [Slides (PDF)](slides/week-01-slides.pdf) and [LaTeX source](slides/week-01-slides.tex)

## Course files used this week

- [Team charter template](../../templates/team-charter.md)
- [AI usage log template](../../templates/ai-usage-log.md)
- [Weekly reflection template](../../templates/weekly-reflection.md)
- [AI tools policy](../../policies/ai-tools-policy.md)
- [Learning method and free toolchain](../../docs/agentic-toolchain.md)

## Student checklist

Before the lab:

- [ ] GitHub account created, two-factor authentication on
- [ ] Student Developer Pack applied for
- [ ] Git, VS Code, Python 3.10+ and Node.js 20+ installed with your setup guide
- [ ] Git configured with your name and GitHub email
- [ ] Course image running (Path A), or every tool installed natively (Path B)
- [ ] Track 1: signed in to Copilot in VS Code (agent mode works) and Copilot CLI installed
- [ ] Track 2: Ollama installed on your computer, `qwen2.5-coder` model pulled, context set to 8192; Aider ready (in the image, or installed)
- [ ] Setup check run and passing ([task T3](homework.md#t3-every-members-setup-check-committed))

In class:

- [ ] Stream A: mapped "who does what" with an AI assistant, found its mistakes and explained one part
- [ ] Joined a team of 4 or 5 in the LMS (**Team**) and agreed a starting role
- [ ] Read the problem pack with your team
- [ ] Cloned the team repository and asked the agent to explain it
- [ ] Opened your first agent-made pull request, read the diff, and reviewed a teammate's

Before Week 2:

- [ ] Experiments 1 to 7 and every [homework](homework.md) task done (the Week 1 page in the LMS ticks them off)

## Feeds into

- **Gate 1 (Week 5, 15%):** your charter, problem choice and Git history are the start of your Gate 1 evidence.
- **AI usage log (5%)** and **participation (5%)** start this week.

[← Week 1 overview](README.md) · [Week 2 →](../week-02/)
