# Week 1 details

[← Week 1 overview](README.md)

Week 1 reference: goals, schedule, files, quiz, and how to do each task. Method: [learning method and free toolchain](../../docs/agentic-toolchain.md).

## Goals

By the end of Week 1, you can:

1. explain the four parts of an industry project: client, product, team and delivery;
2. describe how a software company takes a project from tender to release and support;
3. give common reasons why projects fail, and explain what ownership means;
4. work in a team of 4 or 5 with a clear starting role (a team of 3 only when the class numbers do not divide; the LMS proposes it);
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

**Before class:** set up at home with Path A, the [course image](../../docker/README.md), and pull the Ollama model (1.9 to 4.7 GB) there: the lab Wi-Fi cannot handle 40 downloads at once. Path B (native install) is optional: only for students who cannot run Docker.
**Bring your laptop to both streams.**

## Files

In the course image this folder is `/course/weeks/week-01/`.

| File | What it is |
|---|---|
| Setup: [macOS](stream-b/setup/macos.md) · [Windows](stream-b/setup/windows.md) · [Linux](stream-b/setup/linux.md) | Track 1 (Copilot), Track 2 (Ollama + Aider), optional Track 4 |
| [check-setup.sh](stream-b/scripts/check-setup.sh) · [check-setup.ps1](stream-b/scripts/check-setup.ps1) | Setup check (Experiment 1, task T3) |
| [problem-pack.md](stream-b/examples/problem-pack.md) · [.csv](stream-b/examples/problem-pack.csv) | Sample problem pack (Orangebd gives the real one), task T2 |
| [team-repo-starter/](stream-b/examples/team-repo-starter/) | Starter files for your team repository, with a planted bug in `fees/` |
| [Slides](slides/week-01-slides.pdf) · [LaTeX](slides/week-01-slides.tex) | Week 1 slides |

Course files: [team charter template](../../templates/team-charter.md) · [AI usage log template](../../templates/ai-usage-log.md) · [weekly reflection template](../../templates/weekly-reflection.md) · [AI tools policy](../../policies/ai-tools-policy.md).

## Quiz

The graded Week 1 quiz is in **Quizzes** in the [course LMS](https://agentic-se.62-171-148-12.sslip.io) (25 minutes). It mixes question types, half Stream A and half Stream B, and most questions ask you to judge agent output. One or two ask you to explain a decision in your own words.
It opens when the teacher unlocks it. Each student gets one attempt.

Three practice sets give your score and an explanation for every answer at once. Set 1 is public ([set-1.json](practice/set-1.json)): take it in the LMS, or run `course-portal` in the course image and open <http://localhost:8080/quiz/week-01> (instructors can project it this way). Sets 2 and 3 are in the LMS only.

## Task reference

How to do each [homework](homework.md) task. Every agent task follows the five steps at the top of the [experiments](stream-b/experiments.md).

### T1. Charter

In **Team › Charter** in the LMS ([template](../../templates/team-charter.md)), let an agent draft each section from your notes; fix anything generic or wrong.
Agree every section: goal, roles, working agreements, how you decide, disagreement and non-contribution. Add one working agreement about AI agents (for example: "we read every diff before we merge").
**Every** member reads the whole charter and adds their name and the date under **Signatures**. One member submits it.

### T2. Problem ranking

Fill it in as a team in the LMS (**Team › Problem ranking**; every member signs it) by **Saturday 12:00** of Week 1. It follows this structure:

```markdown
# Problem ranking

| Rank | Problem | Why we want it (2-3 sentences) | What worries us about it |
|---|---|---|---|
| 1 |  |  |  |
| 2 |  |  |  |
| 3 |  |  |  |

**How we decided:** (one or two sentences: discussion, vote, ...)
```

An agent may summarise [problem-pack.csv](stream-b/examples/problem-pack.csv) or list risks; check it is faithful to the pack. The ranking and reasons must be the team's own.
Good reasons mention the users, the size of the pain, and what your team can learn. "It looks easy" is not a good reason.
The SME assigns problems after the rankings are in (Saturday noon) and before the Week 2 class. You may not get your first choice.

### T3 and T4. Setup check and agent proof

Save the output of the setup check ([Experiment 1](stream-b/experiments.md#experiment-1-check-your-setup-and-let-the-agent-explain-it-individual-10-min)) as `docs/setup-checks/<your-github-username>.txt`, then commit it on a branch; a teammate reviews and merges it.
`RESULT: PASS` means Git, Python, Node.js, **Track 1** (Copilot CLI) and **Track 2** (Ollama running, a `qwen2.5-coder` model, Aider) all work.
No `PASS`? Commit what you have, say in the pull request what fails and what you tried, and ask in **Discussions** in the LMS.
The output shows your Git name and email; to keep your email out of the repository, use your GitHub `noreply` email (see the setup guide).

In the same pull request, end the file with two lines:

```text
Track 1: <one-line summary of what Copilot did for you in Experiment 1, 3 or 4>
Track 2: <one-line summary of what Aider + qwen2.5-coder did for you in Experiment 5 or 6>
```

### I1. Reflection prompts

Answer the questions of the [weekly reflection template](../../templates/weekly-reflection.md). In question 1, explain **one** Stream A idea in your own words: the four boxes, the project life cycle, why projects fail, or ownership. In question 2, you may link to your setup-check pull request or mention your team charter. In question 5, write one question you would ask a working software engineer.
If an AI tool helps with your English, log it (I3); the ideas must be yours. Due Friday 23:59 (Asia/Dhaka).

### I2. Explain-back template

Choose **one** agent change you accepted (Experiments 3 to 7):

```markdown
# Explain-back: <short title>

**Pull request:** <link>
**Agent and model:** <for example Copilot agent mode, or Aider + qwen2.5-coder:3b>
**What I asked:** <your prompt, short>
**What the agent changed:** <in your own words, file by file>
**Why it works:** <the reasoning, in your own words>
**What I checked:** <tests run, diff read, anything you compared>
**One weakness I found and what we did about it:**
```

Your mentor may ask you to explain it out loud. If you cannot, the change does not count.

### I3. AI usage log

Include the experiments, the charter draft and the Stream A exercise. Row format: [experiments](stream-b/experiments.md); rules: [AI tools policy](../../policies/ai-tools-policy.md).

## Words you will meet

- **Pull request (PR):** a proposed change to the team repo that a teammate reviews before it is **merged** (added). A **branch** is your own copy to work on.
- **SME:** subject matter expert from Orangebd; your **mentor** guides your team.
- **Explain-back:** you explain an agent's change in your own words; if you cannot, the change does not count.
- **Gate 1:** the first project checkpoint (Week 5).
- **Track 1 / Track 2:** the two AI agent set-ups (Copilot; Ollama + Aider). Track 4 is optional.
- **Path A / Path B:** set up with the course image (Path A, recommended) or a native install (Path B, optional).
- **Home task:** the Week 1 item in LMS **Assignments** where you paste your pull-request links.

## Feeds into

- **Gate 1 (Week 5, 15%):** your signed LMS charter, your ranking and your Git history are the start of your Gate 1 evidence.
- **AI usage log (5%)** and **participation (5%)** start this week.

[← Week 1 overview](README.md) · [Week 2 →](../week-02/)
