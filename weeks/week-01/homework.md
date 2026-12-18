# Week 1 homework

[← Week 1 overview](README.md)

**Due:** before the start of the Week 2 class.
**Where:** see [what goes where](README.md#hand-in-what-goes-where).
**Feeds:** [Gate 1: Problem and as-is (Week 5, 15%)](../week-05/), plus the AI usage log (5%) and participation (5%).

There are four team tasks and three individual tasks.
You are marked on what you understand and can explain, not on how much you typed.

---

## Team tasks

### T1. Team charter, filled in in the LMS

1. Open **Team › Charter** in the LMS. It has the same sections as the [charter template](../../templates/team-charter.md).
2. Ask an agent (Copilot, or the local model) to draft each section from your team's discussion notes. Then inspect the draft together. Every agreement must be one the team really accepts. Change anything that is generic or wrong.
3. Agree every section as a team: goal, roles, working agreements, how you decide, how you handle disagreement and non-contribution. Add one working agreement about AI agents (for example: "we read every diff before we merge").
4. **Every** member reads the whole charter in the LMS and adds their name and the date under **Signatures**.
5. One member submits it.

**Done when:** the charter in the LMS is complete, has every member's name under **Signatures**, and is submitted.

### T2. Problem choice, ranked with reasons

Read the problem pack (the [sample pack](stream-b/examples/problem-pack.md) shows the format; your SME gives you the real one).
Create `docs/problem-ranking.md` with this structure:

```markdown
# Problem ranking

| Rank | Problem | Why we want it (2-3 sentences) | What worries us about it |
|---|---|---|---|
| 1 |  |  |  |
| 2 |  |  |  |
| 3 |  |  |  |

**How we decided:** (one or two sentences: discussion, vote, ...)
```

You may give [problem-pack.csv](stream-b/examples/problem-pack.csv) to an agent and ask it to summarise each problem or list its risks. Then challenge it: is the summary faithful to the pack? The ranking and the reasons must be the team's own.
Good reasons mention the users, the size of the pain, and what your team can learn. "It looks easy" is not a good reason.
The SME assigns problems before Week 2. You may not get your first choice.

**Done when:** `docs/problem-ranking.md` is on `main`, merged by pull request.

### T3. Every member's setup check, committed

Each member:

1. runs the setup check ([Experiment 1](stream-b/experiments.md#experiment-1-check-your-setup-and-let-the-agent-explain-it-individual-10-min)) and saves the output, for example:

   ```bash
   bash weeks/week-01/stream-b/scripts/check-setup.sh > my-setup-check.txt
   ```

   On Windows:

   ```powershell
   powershell -ExecutionPolicy Bypass -File .\weeks\week-01\stream-b\scripts\check-setup.ps1 > my-setup-check.txt
   ```

2. copies the file into the team repository as `docs/setup-checks/<your-github-username>.txt`;
3. commits it on a branch and opens a pull request. A teammate reviews and merges it.

The file must end with `RESULT: PASS`. That means Git, Python, Node.js, **Track 1** (Copilot CLI) and **Track 2** (Ollama running, a `qwen2.5-coder` model, Aider) all work.
If you cannot get a `PASS`, commit what you have, and write in the pull request what fails and what you have tried. Ask for help in **Discussions** in the LMS, with the exact error, and tell your mentor.

The output shows the name and email in your Git settings. If you do not want your email in the team repository, use your GitHub `noreply` email in Git (see the setup guide).

**Done when:** one file per member in `docs/setup-checks/`, each added through a pull request by that member.

### T4. Agent setup proof and lab evidence (both tracks)

The setup check proves the tools are installed. This task proves they **work** for you.
In the same setup-check pull request, each member adds two short lines to the end of their `docs/setup-checks/<username>.txt`:

```text
Track 1: <one-line summary of what Copilot did for you in Experiment 1, 3 or 4>
Track 2: <one-line summary of what Aider + qwen2.5-coder did for you in Experiment 5 or 6>
```

As a team, also make sure these are on `main`, each merged by a reviewed pull request:

- `hello/` with the hello checks and their tests (Experiment 4);
- the fixed `fees/fee.py` (Experiment 5);
- `docs/agent-comparison.md` (Experiment 6);
- `docs/week-01-who-does-what.md` from the Stream A exercise.

**Done when:** every member's two lines are in, and all four items are merged.

---

## Individual tasks

### I0. Week 1 quiz (in the LMS, 25 minutes)

Take the graded quiz in **Quizzes** in the LMS when your teacher opens it.
Practise first with the three practice sets. How the quiz works and where the practice sets are: [Week 1 details, Quiz](details.md#quiz).

### I1. Weekly reflection

Write about 200 words and submit it in **Reflections** in the LMS. The questions are the ones in the [weekly reflection template](../../templates/weekly-reflection.md).

For this week:

- In question 1, explain **one** idea from the Stream A session in your own words: the four boxes, the project life cycle, why projects fail, or ownership.
- In question 2, you may link to your setup-check pull request or mention your team charter.
- In question 5, write one question you would ask a working software engineer.

Write in your own words. If you use an AI tool to help with English, log it (task I3) and make sure the ideas are yours.

### I2. Explain-back note on one agent change

Choose **one** change an agent made this week that you accepted (from Experiments 3 to 7).
Write `docs/explain-back/<your-github-username>-week-01.md`, about 150 words, **without** AI help:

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

Every agent session you used for course work this week needs a row in `AI_USAGE_LOG.md`. This includes the experiments, the charter draft and the Stream A exercise.
Follow the [AI tools policy](../../policies/ai-tools-policy.md) and the [learning method](../../docs/agentic-toolchain.md).

---

## How it is assessed

Week 1 homework is not marked on its own. It is checked by your mentor and counts toward:

| What | Counts toward |
|---|---|
| Charter (in the LMS), ranking and pull request history | Gate 1 (process evidence) and the individual Git record (Week 13) |
| Setup checks and agent proof | Readiness for Stream B labs; missing checks are followed up by your mentor |
| Explain-back note | Individual mark (viva and Git record, Week 13) |
| Reflection (in the LMS) | Participation (5%) |
| AI usage log | AI usage log (5%) |
| Hello checks, fee fix, comparison | Gate 1 (process evidence) |

Your mentor will check that:

- every member has at least three commits of their own, made through pull requests (the setup check and the explain-back note are two of them);
- every agent change was made on a branch and reviewed by a person;
- every pull request has a review from a teammate;
- no file contains passwords, tokens or real personal data.

## Checklist

Each task above says when it is done. The Week 1 page in the LMS shows your progress.
