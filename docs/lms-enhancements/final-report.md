# LMS 2.2: final report (Master Prompt 02)

**Candidate:** `jahidularafat/agentic-se-lms:2.2.0-rc.1` (amd64 + arm64, index digest `sha256:e460c1aacb1badefe577b402a53f11702da1faeee354dce2befa8dfcf8c6cc4a`), built from commit d888244. It is **deployed as 2.2.0-rc.2 on 2026-12-18** (owner's yes; see the Deployment section below): the server keeps 2.1.0-rc.1 until Jahidul approves. `latest` was not moved.

Other documents in this folder:
- [feature-matrix.md](feature-matrix.md): discovery and implementation matrix, plus the §18 answers
- [week-01-before-after.md](week-01-before-after.md): Week 1–2 inventory, measurements, GitHub policy, gaps
- [team-formation-design.md](team-formation-design.md): design and concurrency results
- [analytics-metric-definitions.md](analytics-metric-definitions.md): every metric and its treatment of missing data
- [acceptance-test-results.md](acceptance-test-results.md): scenarios A–F, layout, independent QA

## Summary

Students can now do the ordinary course work inside the LMS:
- **Join a team:** pick a free place in a team matrix and press **Confirm and join team**.
- **Run the team:** schedule meetings, record minutes and attendance; action items become team tasks.
- **Write reflections and the team charter:** autosave, submission history, signatures.
- **Give and receive peer feedback:** anonymous to the recipient; released as a summary.
- **See what comes next:** **Your next activity** panel and a live Week checklist.

Teachers work by exception:
- They set rules once, generate teams, let students form them, and see only what needs them: teams below the minimum, unsubmitted work after a due date, feedback waiting, minutes missing.
- Analytics shows **one chosen view at a time**, with filters, drill-down, a table and CSV.
- Every feature can be switched off per course, so a course without teams, GitHub or reflections looks like one.

What did **not** get simpler: Week 1 has about as many words as before. The landing page and the LMS week page now put the required steps first, but the full text is +1.9% (details below).

## Measurements

| Measurement | Before | After | Note |
|---|---:|---:|---|
| Week 1 words (6 student-path pages) | 3,673 | 3,741 | +1.9%, measured (script in week doc) |
| Week 1 landing-page words | 143 | 326 | Now lists the 6 required steps and where each happens |
| Week 1 required navigation to know what to do | README → journey / details / homework (3 places) | LMS Week 1 page: one checklist with live ticks | Measured by page count |
| Week 1 external dependencies (distinct URLs) | 3 | 3 | Same; no github.com links before or after |
| Duplicate instructions (copies of repeated details) | 22 | 17 | Remaining copies are in the self-contained journey cards |
| Ordinary admin instructions needing GitHub (Week 1) | 16 | 3 | The 3 are keyword false positives; measured |
| Ordinary admin instructions needing GitHub (Week 2) | 3 | 0 | Measured |
| Student steps to form a team | repo + README row by PR, then the teacher types it into the LMS | 3 (Team → place → Confirm) | |
| Routine teacher interventions per team | 1 per student (manual entry) | 0 (exceptions only) | Scenario B: 200 students placed with no teacher action |
| Reflection submission steps | about 7 (copy template, write file, commit, push, PR, merge, paste link) | 3 (Reflections → write → Submit) | Estimated before; measured after |
| Feedback submission steps | not possible in the LMS | 3 (Feedback → form → Submit) | |
| Meeting documentation steps | no defined place | 3 (Meetings → minutes → Submit); action items become tasks in the same step | |
| Templates requiring download or copy (Week 1) | 7 | 7 in the text, but the charter and weekly reflection are now LMS forms | The other repo templates are real Git artefacts |
| Analytics charts shown at once | 6 (2 + 2 per graded quiz; up to 30 with 14 quizzes) | 1 | Measured on the old template |
| Steps to find students without a team | open each team's repository or ask mentors | 1 (Dashboard → "N students without a team. See who") | |
| Steps to find missing reflections | not possible | 1 (attention item or Analytics › Reflections › week) | |
| Recurring teacher operations | create each week's reflection; chase students | 0 routine (set once; reminders optional) | |
| Routes | 230 | 274 | +44 |
| Automated tests | 205 | 246 | 0 failures |

## Concurrency (Scenarios B and C)

These are real parallel tests against PostgreSQL. Each thread has its own database connection and calls the same function the web route uses.

- **Scenario B:** 200 students and 50 teams of 4.
  - All 200 placed; every team has exactly 4.
  - No duplicates, nothing over capacity; the teacher counts are exact.
  - 252–268 lost races were retried; 1.7 s.
- **Scenario C:** the last place, 25 rounds.
  - Exactly one winner each round.
  - The loser is told why and shown the teams with free places.
- **Independent QA:** a further 8 rounds of 4 simultaneous HTTP joins; one winner each time.

**Mechanism:** a row lock on the course, then capacity and rules are re-checked; joining again is idempotent. Details in [team-formation-design.md](team-formation-design.md).

## Independent QA

A fresh agent got the requirements, not our conclusions.

| Pass | Opinion | What it found |
|---|---|---|
| First | NOT READY | 5 P1, 5 P2, 4 P3 (see the list below) |
| After fixes | READY FOR STAGING VALIDATION | 3 new P3 items (R1–R3), all fixed since, with tests |

**The five P1 defects in the first pass:**
- a student could delete a teacher's empty team;
- locked teams could be joined through invitations;
- autosave changed a submitted reflection;
- the charter had no signatures although the homework requires them;
- switched-off features still accepted actions.

**After the fixes:** QA confirmed each one fixed on the running app and found three P3 items:
- signatures surviving a text change;
- signing an empty charter;
- the repository link ignoring the Teams switch.

All three are fixed, with tests. The suite passes: 246.

## Decisions recorded

**LMS-053 (reflections by pull request): CLOSED** by Jahidul's ruling in this brief.
- Weekly reflections and the team charter are LMS activities, built from the course's own `templates/weekly-reflection.md` (five questions unchanged) and `templates/team-charter.md`.
- Weeks 1–2 point to them.
- Real Git work stays on GitHub. No grading weight was changed.

**LMS-019 and LMS-042:** still open. Not implemented.

## Decisions Jahidul must make

1. **Deploy 2.2.0-rc.1?** It needs a fresh yes. The migration plan is below.
2. **Git record, Week 1.** The reflection is no longer one of the "at least three commits"; the named evidence is now the setup check and the explain-back note. Keep "at least N commits", or drop the count? The brief says commit counts should not measure an individual's contribution.
3. **Charter as Gate 1 evidence.** Moving the charter to the LMS removes the charter PR and signature commits from the Gate 1 and Git-record evidence. Confirm that the LMS charter, with every member's signature, counts.
4. **Problem ranking (Week 1 T2).** It is still handed in by pull request. It is a team decision document rather than Git practice. Keep it on GitHub, or make it an LMS document?
5. **Starter `CHARTER.md`.** It is kept only for the Experiment 7 merge-conflict exercise. Keep it, or switch the experiment to another file?
6. **Peer feedback questions.** The course has a peer-evaluation factor (0.8–1.1) but no questions. Write them (Feedback forms), and decide whether ratings feed the factor. The LMS never turns ratings into marks by itself.
7. **Team rules for this course.** Set the size (the course says 4–5), the deadline, and whether a team of 3 is allowed when numbers don't divide. Also decide whether names are visible in the matrix (default: anonymous).
8. **Reminders.** Off by default. Turn them on (Course setup › What this course uses) once email is set up. Until then they show only in the LMS.
9. **Due times.** Weekly reflections have no due time in the course text; reminders and lateness need one.
10. **Week 1 length.** Shorten homework.md and details.md further, and should journey cards keep restating rules?

## Database plan for the 2.1 → 2.2 migration (as for 2.1)

Migration `0007` adds 9 tables and one nullable column (`course_members.team_role`). It does not change or drop any existing data.

1. On the server, take a fresh `pg_dump -Fc` of production. Restore it into a throwaway Postgres 17 container on its own Docker network.
2. Run `alembic upgrade head` with the 2.2.0-rc.1 image against the copy. Expect 0006 → 0007.
3. Compare the counts and checksums before and after (users, courses, memberships, quizzes, attempts, answers, submissions, tasks, announcements, feedback, per-attempt status and score, quiz lock and release state, the user checksum). They must be identical.
4. Start the 2.2 app against the copy with the private assessments mounted read-only. Check /healthz and /login.
   - The startup sync will create "Weekly reflection" (weeks 1–14) and "Team charter" for course 1 from the image's templates.
   - Check that this is the only change.
5. Remove the copy.
6. Back up production (`backups/lms-pre-2.2-<time>.dump`) and save `.env`.
7. Set `LMS_VERSION=2.2.0-rc.1`. Recreate only app and worker (`docker compose up -d --no-deps app worker`).
8. Smoke test with a synthetic course and synthetic users, then delete them:
   - /healthz, /login at desktop and 375 px;
   - the seat matrix and Confirm;
   - a reflection with autosave and submit;
   - the charter, peer feedback and analytics views;
   - course 1's counts unchanged.
9. Rollback if anything fails: set `LMS_VERSION=2.1.0-rc.1` and restore the backup. The 2.1 code does not read the new tables, so a restore is needed only if data must be reverted.

**Teacher actions after the deploy** (decisions, not automatic):
- set course 1's team rules and generate the teams;
- check the weekly reflection's weeks and due time;
- create the peer form.

Existing teams (if any) keep working; the matrix shows them.

## Known limitations

**Hardcoded wording in the engine:**
- The AI marking prompt says "software engineering course".
- The default grading weights come from this course.
- New teams are named "Team NN".

**Browsers and checks:**
- Chromium only.
- 768 px was not checked.
- No automated accessibility scan.

**Not built:** course-wide attendance, a notification-preferences page, admin analytics, PDF export of forms and minutes.

**Scheduled reminders:** the reminder worker pass ran in tests, not live with real email.

**Content:**
- `docs/course-overview.md` still says teams copy the templates into their repository (outside the Week 1–2 scope).
- Weeks 3–14 were not rewritten; only the structure carries over.

## Release readiness: READY FOR STAGING VALIDATION

**What supports this:**
- All P1 items work end to end in the browser at desktop and 375 px. All P2 items work, apart from those listed above.
- The test suite passes.
- Concurrency is proven under real parallel load.
- An independent QA pass moved from NOT READY to READY FOR STAGING VALIDATION after its defects were fixed.

**Why not READY FOR RELEASE:**
- The migration has not met a copy of the real database yet.
- The reminder worker has not run live with email.
- Several course decisions above (Git record, charter evidence, team rules, peer questions) change what students are told to do. They need Jahidul before students see 2.2.

## Deployment (2026-12-18, 2.2.0-rc.2)

- **Database-copy test:** a fresh dump was restored into a throwaway Postgres on its own network. Migration 0006 → 0007 ran with the rc.2 image. Every count and checksum was identical before and after, and identical to production. The rc.2 app started against the copy in about 12 s and served /healthz, /login and the footer version 2.2.0-rc.2. Its startup sync added only "Weekly reflection" (weeks 1–14) and "Team charter" for course 1. The throwaway pieces were then removed.
- **Backup:** `/opt/agentic-se/backups/lms-pre-2.2-2026-12-18_0421.dump`; it restores, listing 24 tables. `.env` was saved as `/root/env-pre-2.2-2026-12-18_0421.bak`.
- **Deploy:** only `LMS_VERSION` was changed, and only app and worker were recreated. `nginx -t` passed and nginx was not reloaded. `latest` now points to rc.2 (`sha256:9235a62e…`).
- **Live smoke test (synthetic course and accounts, all deleted afterwards): 21 of 21 checks passed.** The checks covered:
  - /healthz and the footer version;
  - /login at desktop width and at 375 px;
  - the team matrix: joining, and a two-student race for the last place (one joined; the other was told the team is full);
  - a meeting whose minutes turned an action item into a team task;
  - a reflection: autosaved draft, reload, submit;
  - a peer-feedback form;
  - the analytics Team formation view and its CSV;
  - turning Team formation off (the page returned 404) and back on (the membership was kept);
  - reminders still off.
- **After the test:** course 1's counts are unchanged. The other 27 containers have the same health as before; `dscc-ai-capacity-planner` and `onechat-opensearch-1` were already unhealthy. No rollback was needed.
- **Not set (owner's decisions):** course 1's team rules, the reflection due time and the peer questions. Reminders stay off.
