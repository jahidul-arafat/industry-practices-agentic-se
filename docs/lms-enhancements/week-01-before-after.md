# Week 1 (and Week 2) before and after: LMS 2.2 simplification

Scope: Week 1 student path simplified around the LMS (version 2.2); Week 1 and Week 2 changed for LMS-053 (reflections in the LMS) and team admin.
Decision applied: **LMS-053**, weekly reflections move into the LMS (**Reflections**). LMS-053 is **closed** by the course owner's ruling. (`docs/lms-audit` is updated separately.)
Two passes: pass 1 moved admin to the LMS; pass 2 cut Layer 1 to six steps and gave each repeated instruction one home.
No grading weight, deadline or course rule was added or changed. Where the course is silent, the gap is listed below.

## 1. How it was measured

Script: `measure_week.py` (kept in the session scratchpad, deterministic, rerun with `python3 measure_week.py <repo-root> <week>`).
"Before" is measured on `git archive HEAD` (commit 096342e); "after" on the working tree with these changes.

- **Student path:** `README.md`, `homework.md`, `details.md`, `stream-a/README.md`, `stream-b/README.md` and the step texts of `journey.json` (6 pages).
- **Words:** word tokens after removing the tool-built figure block, HTML comments and link URLs (link text kept). Code blocks count.
- **Reading time:** words ÷ 200 words per minute.
- **Repo instructions:** every non-empty, non-heading line (journey: title, why, do, dont, done_when, submit) that needs a repository or GitHub action. **Admin** = the same line is about a reflection, the charter or signatures, team registration, minutes or asking for help, and does not send that item to the LMS. This is a keyword rule, so it has a few false positives (listed in section 3).
- **Templates to copy:** distinct links into `templates/` or `team-repo-starter/`, plus fenced `markdown` fill-in blocks.
- **Submission places:** distinct places named as where work goes (LMS home task/Assignments, LMS Quizzes, LMS Reflections, LMS Team/Charter, repo pull request, GitHub Issues).
- **Required activities:** homework task headings (T1–T4, I0–I3). **Optional:** sentences with "optional" or "you may".
- **Repeated instructions:** 11 fixed instruction details (for example "about 200 words", "one attempt", `RESULT: PASS`, "Confirm and join team"); a detail is repeated when it is written out in 2 or more student-path files.
- **Decisions before starting (estimated):** items in the landing page's first list that only send the student to another page to choose from, plus the OS-guide choice and the Path A/Path B choice.

## 2. Week 1 inventory (before)

Words and headings per file are from the "before" tree. GitHub links are `github.com` links in the text.

| Item | Purpose | Required? | Duplicate? | Location | Action |
|---|---|---|---|---|---|
| Week overview (143 words, 2 headings) | Landing page: four "Do this" items that send the student to the journey, the LMS, details or homework | Yes (entry) | Partly: repeats the journey and details link list | `weeks/week-01/README.md` | **Rewritten** as a three-layer landing page |
| Details (1,184 words, 11 headings) | Learning outcomes (Goals), schedule, setup paths, files, quiz, checklist | Reference | Quiz text repeated in homework I0; checklist overlaps homework checklist | `details.md` | Kept as the reference; now the single home for quiz rules; checklist points to the LMS |
| Homework (1,315 words, 15 headings) | Tasks T1–T4 (team) and I0–I3 (individual), assessment, checklist | Yes | I0 quiz text duplicated in details; five-step method duplicated in experiments | `homework.md` | T1 moved to the LMS; I1 to LMS Reflections; I0 shortened to a link; method links to experiments |
| Journey (9 cards, 821 words) | One step at a time; submission cards say where to hand in | Optional route (same tasks) | Repeats homework tasks in short form | `journey.json` | Only the team, charter and hand-in cards changed |
| Stream A page (129 words) | Session landing page | Yes (class) | Reflection instruction repeated | `stream-a/README.md` | Reflection line points to LMS Reflections |
| Stream A session plan (1,730 words) | Teacher plan; sets the reflection | Teacher | Reflection instruction | `stream-a/session-plan.md` | Reflection sentence points to the LMS |
| Stream A exercise (1,046 words, 1 GitHub link) | Group exercise with an AI chat assistant | Yes (class) | No | `stream-a/exercise.md` | Unchanged |
| Discussion questions (441 words) | Class or team questions | Optional | No | `stream-a/discussion-questions.md` | Unchanged |
| Stream B page (161 words) | Lab landing page: setup, team, repo, experiments | Yes (lab) | Team and setup steps repeated in README and journey | `stream-b/README.md` | Team step now links to the Week 1 list |
| Lab plan (1,307 words) | SME/mentor plan, roles, common problems | Teacher | No | `stream-b/lab-plan.md` | "Form teams" row now says students join in the LMS |
| Experiments (2,655 words) | Seven agent experiments; Exp 3 first PR (team table row); Exp 7 merge conflict on `CHARTER.md` | Yes | Five-step method and log-row format (home) | `stream-b/experiments.md` | Unchanged (Git learning) |
| Setup guides (3,152–3,255 words each; 11–16 GitHub links each) | macOS, Windows, Linux install; Path A course image, Path B native | Yes (one of three) | Same structure ×3 by design | `stream-b/setup/*.md` | Unchanged (already point to LMS Discussions for help) |
| Setup check scripts | `check-setup.sh`, `check-setup.ps1` | Yes | No | `stream-b/scripts/` | Unchanged |
| Problem pack (1,279 words) + CSV | Sample problems for ranking (T2) | Yes | No | `stream-b/examples/problem-pack.*` | Unchanged |
| Team repo starter | Files copied into the team repo: README with team table, `CHARTER.md`, `AI_USAGE_LOG.md`, `docs/`, `reflections/`, `fees/` | Yes | `CHARTER.md` duplicated the charter template | `stream-b/examples/team-repo-starter/` | `reflections/` removed; README, `CHARTER.md` note and `how-we-work.md` point to the LMS |
| Hello reference | One correct answer for Experiment 4 | Optional (after finishing) | No | `stream-b/examples/hello-reference/` | Unchanged |
| Practice set 1 | Public practice quiz | Optional practice | No | `practice/set-1.json` | Unchanged |
| Slides | PDF and LaTeX | Reference | No | `slides/` | Unchanged |
| Templates linked | Team charter, weekly reflection, AI usage log | Charter and reflection: yes | Charter duplicated in the starter | `templates/` | Instruction lines now point to the LMS |
| Submission places named | LMS home task, LMS quiz, LMS Team, team repo pull requests | — | Reflection and charter by PR, links also pasted in the LMS (two places for one item) | all pages | Reflection and charter now only in the LMS |
| External links in the student path | Course site (journey, interactive figure) and the LMS | — | — | README, homework, details | No `github.com` links in the student path before or after |

## 3. Before and after measurements (Week 1 student path)

| Measurement | Before | After | Change |
|---|---|---|---|
| Pages | 6 | 6 | 0 |
| Words | 3,673 | 3,741 | +68 (+1.9%) |
| Words on the landing page (README) | 143 | 326 | +183 |
| Words in homework.md | 1,240 | 1,097 | −143 |
| Words in details.md | 1,179 | 1,195 | +16 |
| Words in the Stream B page | 161 | 139 | −22 |
| Estimated reading time (200 wpm) | 18.4 min | 18.7 min | +0.3 min |
| Headings | 30 | 35 | +5 (README Layer 2 subsections) |
| Journey cards | 9 | 9 | 0 |
| Links (all) | 99 | 109 | +10 |
| External links (distinct URLs) | 6 (3) | 4 (3) | −2 |
| `github.com` links | 0 | 0 | 0 |
| Instructions needing a repo/GitHub action | 74 | 67 | −7 |
| of which ordinary admin (reflection, charter, team, help) | 16 | 3 | −13 |
| Templates to download or copy | 7 | 7 | 0 |
| Distinct submission places | 4 | 5 | +1 (LMS Reflections added; the repo PR for reflection and charter removed) |
| Required activities (homework tasks) | 8 | 8 | 0 |
| Optional activities | 4 | 4 | 0 |
| Repeated instruction details (files carrying them) | 8 (22) | 8 (17) | −5 copies |
| Steps in the landing page's first list | 4 | 6 | +2 (each a required activity with its place) |
| Decisions before starting (estimated) | 4 | 2 | −2 (no "journey, details or homework?" choice) |

The 3 remaining "admin" lines after the change are keyword false positives: a reflection prompt ("you may link to your setup-check pull request or mention your team charter"), the link to the charter template in details.md, and the journey hand-in "what" line, whose "where" line sends the reflection to the LMS.

**Repeated details after pass 2.** Among the Markdown pages each detail now has one home: reflection length, Signatures, explain-back rules, AI-log row and `RESULT: PASS` in `homework.md`; quiz rules and the practice-set route in `details.md#quiz`; the five-step method in `stream-b/experiments.md`; joining a team in README step 2. Copies in the Stream B page and the details checklist were replaced by links, and the homework checklist (which repeated every "Done when" line) by one line pointing to the LMS Week 1 page. The 8 details still count as repeated because the **journey card** for each task restates it: journey cards are designed to stand alone, and this task only allowed journey changes that route admin to the LMS. Two of the 17 are keyword false positives ("Create the team repository" in the Stream B page; "we read every diff" as a sample charter agreement in homework).

What did **not** improve: total words are still slightly higher (+1.9%) because the landing page now carries six steps and a "what goes where" table; homework lost more words than the README gained.

### Week 2 (reflection and team-admin fixes only)

| Measurement | Before | After | Change |
|---|---|---|---|
| Words | 3,524 | 3,561 | +37 |
| Instructions needing a repo/GitHub action | 35 | 32 | −3 |
| of which ordinary admin | 3 | 0 | −3 |
| Distinct submission places | 4 | 5 | +1 (LMS Reflections) |
| Repeated instruction details (files) | 5 (13) | 5 (13) | 0 |

## 4. New Week 1 structure

`weeks/week-01/README.md`, under the unchanged figure block:

1. **Purpose** in two sentences.
2. **What you need to do** (Layer 1): due line and six steps, one line each with its place and a time only where the course already states one: (1) set up your laptop, about 60 minutes plus downloads; (2) join your team in LMS **Team**; (3) Stream A session, 2 hours, and exercise; (4) Stream B lab, 1 hour, then the seven experiments in the team repo; (5) hand in; (6) Week 1 quiz, 25 minutes, LMS **Quizzes**. A line points to LMS **Home**, the LMS Week 1 page and the journey.
3. **How to** (Layer 2): "Hand in: what goes where" (table: reflection → LMS Reflections; charter → LMS Team › Charter; setup check, ranking, explain-back, AI log → repo pull requests, links in the home task in Assignments; each row links to its homework task), working with an agent (link to the five steps), and where to ask for help (**Discussions**). Plain headings, not `<details>`: the course portal and the LMS Materials renderer do not enable `md_in_html`, so Markdown inside `<details>` would show as raw text.
4. **Reference** (Layer 3): details (learning outcomes stay there, under Goals), homework, Stream A and B, slides.

`homework.md` keeps each assessed task once (T1–T4, I0–I3, "How it is assessed"); its "Where" line links to the README table, and its checklist is one line pointing to the LMS Week 1 page.

## 5. Files changed

Week 1:
- `weeks/week-01/README.md` (rewritten; figure block byte-identical)
- `weeks/week-01/homework.md` (Where line links to the README table; method sentence removed; T1 to LMS Team › Charter, new heading "T1. Team charter, filled in in the LMS"; T3 help to Discussions; I0 shortened; I1 to LMS Reflections; assessment rows; commit-list wording; checklist replaced by one line)
- `weeks/week-01/details.md` (quiz section is now the single home; homework line; checklist items link to homework instead of repeating it)
- `weeks/week-01/journey.json` (team card: join in LMS Team; charter card: LMS Team › Charter and new anchor; hand-in card: LMS Reflections)
- `weeks/week-01/stream-a/README.md`, `weeks/week-01/stream-a/session-plan.md` (reflection in the LMS)
- `weeks/week-01/stream-b/README.md` (team step links to the README; repeated PASS and log-row details removed), `weeks/week-01/stream-b/lab-plan.md` (Form teams row)
- `weeks/week-01/stream-b/examples/team-repo-starter/README.md`, `CHARTER.md` (instruction line), `docs/how-we-work.md`
- `weeks/week-01/stream-b/examples/team-repo-starter/reflections/README.md` (deleted)

Week 2:
- `weeks/week-02/homework.md` (Where line; task 9 goes to LMS Reflections; repo layout; assessment row)
- `weeks/week-02/details.md` (checklist)
- `weeks/week-02/journey.json` (hand-in card)
- `weeks/week-02/stream-a/README.md`, `weeks/week-02/stream-a/session-plan.md` (reflection in the LMS; duplicate reflection text reduced to a pointer to task 9)

Templates: `templates/weekly-reflection.md` (instruction line only; the five numbered questions unchanged), `templates/team-charter.md` (the two instruction lines only; headings and table columns unchanged).

Website (rebuilt with `tools/build_site.sh`, kept only in the allowed folders): `docs/journey/week-01.html`, `docs/journey/week-02.html`, `docs/view/weeks/week-01/**`, `docs/view/weeks/week-02/**`. The rebuild also refreshed three setup-guide views that were stale (their "Still stuck?" line already pointed to Discussions in the source). Reverted as instructed: `docs/files/weeks/week-0{1,2}/journey.json`, `docs/view/templates/*.html`, `docs/view/lms/**` and new untracked pages under `docs/view/docs/lms-audit/` and `docs/view/lms/tests/`. Those mirrors stay one build behind until the next full build.

## 6. GitHub usage policy, Weeks 1–2

| Activity | LMS | GitHub | Why |
|---|---|---|---|
| Join a team | **Team** (pick a free place, **Confirm and join team**) | — | Course admin |
| Team table row in the repo README (Experiment 3) | — | Pull request | Git learning: first branch, diff and reviewed PR |
| Team charter | **Team › Charter** | Starter `CHARTER.md` only as the Experiment 7 merge-conflict file | Course admin (decision); Git practice kept |
| Weekly reflection (Weeks 1, 2) | **Reflections** | — | LMS-053 |
| Meeting notes and actions | **Team › Meetings**, **Team › Tasks** | — | Course admin (not required by Week 1–2 text) |
| Questions and help | **Discussions** | — | Course admin |
| Peer and team feedback | **Feedback** | — | Course admin (not set in Weeks 1–2) |
| Quiz and practice sets 2–3 | **Quizzes** | — | Assessment in the LMS |
| Hand-in of links (explain-back, AI log, team PRs) | Week home task (**Assignments**) | The work itself | Existing rule: work in the repo, link in the LMS |
| Setup check, hello checks, fee fix, agent comparison, who-does-what | — | Pull requests | Software development and agent review |
| Explain-back note | Link in the home task | Pull request | Evidence tied to the agent change it explains |
| Problem ranking (W1), research, map, canvas (W2) | Link in the home task | Pull requests | Project documents (Gate 1 evidence) |
| Findings and questions as issues (W2) | — | GitHub Issues and Projects | Issues as a learning activity |
| AI usage log | Link in the home task | `AI_USAGE_LOG.md` | Assessed as a repo file (Assessment, 5%) |

## 7. Gaps (course does not say)

- How members "sign" the charter in the LMS. The text now says each member adds name and date under **Signatures** in Team › Charter and one member submits it; whether the LMS needs a per-member confirmation is not stated.
- Whether the charter in the LMS still counts as Gate 1 process evidence, as the PR history did.
- An exact due time: the course says only "before the Week 2 class" (Week 1) and "before Week 3" (Week 2).
- How the reflection is judged within participation (5%): no rubric.
- Whether the "LMS Week N home task" is an item in **Assignments**: the journey calls it the "home task"; the README says Assignments.
- Whether teams must record meetings (Team › Meetings) in Weeks 1–2. The lab plan tells mentors to "record in your notes who was present"; no LMS place is named.
- When peer and team feedback (Feedback) starts; the course overview mentions a peer-evaluation factor but no week sets it.
- `docs/course-overview.md` still says "templates/ … files every team copies into its own project repo"; that is no longer true for the charter and reflection (outside this task's scope).
- `docs/lms-audit/*` still describes LMS-053 as not changed (outside scope).

## 8. For Jahidul to confirm

1. **Git record.** Week 1 homework said mentors check "at least three commits of their own (setup check, explain-back note and reflection)". The reflection is no longer a commit, so the named Git-record evidence is now the setup check and the explain-back commits. The text now reads "at least three commits of their own … (the setup check and the explain-back note are two of them)"; the rule itself is unchanged. The course should not measure individual contribution by commit counts: please decide whether to keep "at least N commits" or replace it with something else.
2. **Charter.** Moving T1 to the LMS removes the charter pull request and the signature commits that used to count toward "Charter, ranking and pull request history → Gate 1 and the individual Git record". Confirm this is acceptable.
3. **Starter `CHARTER.md`.** Kept because Experiment 7 (merge conflict) and practice set 1 use it; its note now says the real charter is in the LMS. Keep it, or switch Experiment 7 to another file?
4. **Problem ranking** stays in the repo by pull request (project document). Confirm, or move it to the LMS?
5. **Assignments vs "home task".** Confirm that the Week 1 and Week 2 home tasks are set up in **Assignments**.
6. **Journey duplication.** Each journey card restates its task's key rule (8 details). Decide whether the journey should keep self-contained cards or link to `homework.md` instead.
7. **Homework checklist.** It is now one line pointing to the LMS Week 1 page; confirm that page's checklist covers T1–T4 and I0–I3.
