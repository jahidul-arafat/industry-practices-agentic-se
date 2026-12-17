# Week 1 homework

[← Week 1 overview](README.md)

**Due:** before the start of the Week 2 class.
**Where:** everything goes into your team repository on GitHub, through pull requests.
**Feeds:** [Gate 1: Problem and as-is (Week 5, 15%)](../week-05/), plus the AI usage log (5%) and participation (5%).

There are three team tasks and two individual tasks.

---

## Team tasks

### T1. Team charter, merged by pull request

1. Fill in `CHARTER.md` in your team repository. It came from the [starter files](stream-b/examples/team-repo-starter/). The original template is [templates/team-charter.md](../../templates/team-charter.md).
2. Agree every section as a team: goal, roles, working agreements, how you decide, how you handle disagreement and non-contribution.
3. One member opens a pull request. **Every** member reviews it and approves.
4. Each member then signs the charter in their own small commit (name and date under **Signatures**), through a second pull request or directly on that branch before merging.

**Done when:** `CHARTER.md` on `main` is complete, has every member's signature, and came in through a reviewed pull request.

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

Good reasons mention the users, the size of the pain, and what your team can learn. "It looks easy" is not a good reason.
The SME assigns problems before Week 2. You may not get your first choice.

**Done when:** `docs/problem-ranking.md` is on `main`, merged by pull request.

### T3. Every member's setup check, committed

Each member:

1. runs the setup check ([Experiment 1](stream-b/experiments.md#experiment-1-configure-git-and-check-your-setup-individual-10-min)) and saves the output, for example:

   ```bash
   bash weeks/week-01/stream-b/scripts/check-setup.sh > my-setup-check.txt
   ```

   On Windows:

   ```powershell
   powershell -ExecutionPolicy Bypass -File .\weeks\week-01\stream-b\scripts\check-setup.ps1 > my-setup-check.txt
   ```

2. copies the file into the team repository as `docs/setup-checks/<your-github-username>.txt`;
3. commits it on a branch and opens a pull request. A teammate reviews and merges it.

The file must end with `RESULT: PASS`.
If you cannot get a `PASS`, commit what you have, and write in the pull request what fails and what you have tried. Your mentor will help.

The output shows the name and email in your Git settings. If you do not want your email in the team repository, use your GitHub `noreply` email in Git (see the setup guide).

**Done when:** one file per member in `docs/setup-checks/`, each added through a pull request by that member.

---

## Individual tasks

### I1. Weekly reflection

Write about 200 words using the [weekly reflection template](../../templates/weekly-reflection.md).
Save it as `reflections/<your-github-username>/week-01.md` in your team repository, and add it through a pull request.

For this week:

- In question 1, explain **one** idea from the Stream A session in your own words: the four boxes, the project life cycle, why projects fail, or ownership.
- In question 2, you may link to your charter or setup-check pull request.
- In question 5, write one question you would ask a working software engineer.

Write in your own words. If you use an AI tool to help with English, log it (task I2) and make sure the ideas are yours.

### I2. AI usage log

If you used any AI tool this week for course work (for example to fix an install error, or to check your English), add a row to `AI_USAGE_LOG.md`.
Follow the [AI tools policy](../../policies/ai-tools-policy.md). If you did not use one, there is nothing to add.

---

## How it is assessed

Week 1 homework is not marked on its own. It is checked by your mentor and counts toward:

| What | Counts toward |
|---|---|
| Charter, ranking and pull request history | Gate 1 (process evidence) and the individual Git record (Week 13) |
| Setup checks | Readiness for Stream B labs; missing checks are followed up by your mentor |
| Reflection | Participation (5%) |
| AI usage log | AI usage log (5%) |

Your mentor will check that:

- every member has at least two commits of their own (setup check and reflection), made through pull requests;
- every pull request has a review from a teammate;
- no file contains passwords, tokens or real personal data.

## Checklist

- [ ] T1. `CHARTER.md` complete, reviewed, signed by everyone
- [ ] T2. `docs/problem-ranking.md` merged
- [ ] T3. `docs/setup-checks/<username>.txt` for every member
- [ ] I1. `reflections/<username>/week-01.md` for every member
- [ ] I2. `AI_USAGE_LOG.md` updated (if you used AI)
