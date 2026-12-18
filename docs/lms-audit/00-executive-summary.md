# LMS audit and remediation: final report (brief §25)

**Candidate:** `jahidularafat/agentic-se-lms:2.1.0-rc.1` (amd64 + arm64, index digest `sha256:3ebd638b7d020174c9f5d352d756b9a396bb017ee68f732a95f519f68bc264cd`). Code commit is on `main`.

**Deployed 2026-12-18 02:41 (server time) after the owner's approval** ("Yes, after DB copy test"). Migration 0006 was first run on a throwaway copy of the production database (counts and checksums unchanged, app started). Backup: `/opt/agentic-se/backups/lms-pre-2.1-2026-12-18_0239.dump`. Live smoke test: 20 of 20 checks passed with a synthetic course, which was deleted afterwards. Course 1's counts are unchanged. `latest` now points to this tag.

The other files in this folder:
- [issue-register.md](issue-register.md) and [.csv](issue-register.csv)
- [checklist.csv](checklist.csv) (items 001–220)
- [role-matrix.md](role-matrix.md)
- [github-dependency-audit.md](github-dependency-audit.md)
- [test-results.md](test-results.md)
- [known-limitations.md](known-limitations.md)

## 25.1 Executive summary

**Condition of the original LMS (2.0.2).** The LMS was functionally rich: multi-course, quizzes, AI marking and grade books. Three kinds of problem were serious.

1. **Course isolation was weaker than the 2.0 design intended.** There were five P0 defects:
   - A teacher could take over any account, admins included, by linking it as a student and then resetting its password.
   - Staff-only actions checked roles in the wrong course.
   - Past-term courses could be changed by object ID.
   - The grading queue, dashboards and two caches showed other courses' students.
2. **Several workflows the course needs did not exist in the LMS.**
   - Course content lived only on the GitHub Pages site, reached through a "Course website" link on every page.
   - Teams were recorded by pull request.
   - Questions went to PR descriptions or chat.
3. **The same thing was done in several places that disagreed.**
   - Course dates came from two sources.
   - Three pages edited course identity.
   - Four different "best attempt" rules fed the grade book, CSV, record and email.
   - Each portal had its own navigation and terms ("Tasks", "Home tasks", "Assignments").

**Voiding a quiz attempt** worked in the backend for faculty, but the workflow was broken around it:
- The button was hidden at the bottom of the script page.
- TAs saw it but got 403.
- Students saw the staff note.
- A second void overwrote the first.
- The success message promised a new attempt even when the quiz was closed.
- There was no undo and no course policy.

**Most significant improvements.**
- Learning materials inside the LMS, with links to the course repository from student pages cut from 148 to 15, all justified.
- LMS-native Teams and Discussions.
- Voiding with per-course rules, confirmation, undo and audit; one counted-attempt rule for every grade view.
- Join codes for students only, in both the page and the backend.
- One navigation per role.
- A "To do next" list for students and a "Needs your attention" list for teachers.
- One source for course dates and identity.
- All five P0 and eleven P1 defects fixed, with regression tests.

**Remaining risks.**
- 15 open P2 and P3 issues and 3 policy decisions (below).
- No autosave in quizzes.
- Only Chromium was tested.
- Migration 0006 has not yet been run on a copy of the production database. Run it on a copy first, as was done for 2.0.

**Release readiness:** CONDITIONALLY READY. Ready for staging validation on a copy of the production database (see 25.8).

## 25.2 Audit statistics

| Metric | Actual result |
|---|---:|
| Applications inspected | 1 web application (FastAPI, 12 route modules), plus the course content (`weeks/`, `docs/`) and the public site output it links to |
| Routes inspected | 208 before; 230 after (22 new: materials, teams, discussions, void undo, void rules) |
| Courses inspected | 4 synthetic local courses (active, current, draft, other term); course 1's content, all 14 weeks; production course 1 not opened (not allowed) |
| Features inspected | not counted as a separate unit; see the checklist |
| User journeys tested | 9 in the browser (student: materials, team forming, invitation accepted, question, voided attempt; teacher: dashboard, answer question, void from attempt list, team page) plus admin and multi-role over HTTP. Brief journeys fully covered: 3 (team formation, without a team submission) and 7 (void). Partly covered: 1, 2, 4, 6, 8, 9 |
| Checklist items assessed | 220 of 220: 176 passed, 24 partial, 6 missing, 1 failed, 13 not applicable |
| Total confirmed issues | 69 (LMS-001 to LMS-069; 12 of them found by the independent QA pass) |
| Critical issues (P0) | 5 |
| High-severity issues (P1) | 11 |
| Medium-severity issues (P2) | 23 |
| Low-severity issues (P3) | 30 |
| Issues implemented | 49 (34 verified by a test plus a browser, HTTP or QA check; 15 implemented and code-reviewed) |
| Issues independently verified | 5 by the fresh QA agent (LMS-004, 006, 007, 009, 012); its other findings were fixed and re-tested |
| Issues remaining | 18 (15 discovered P2/P3 not fixed; 3 needing a policy decision); 2 not applicable |
| Issues blocked | 0 |
| Automated tests added | 53 (27 in `test_v21.py`, 26 in `test_materials.py`) |
| Automated tests passed | 205 of 205 |
| Automated tests failed | 0 |
| Tests not executed | Firefox and WebKit; 768 px; automated accessibility scan; load tests; email delivery; Redis cache isolation; the 0006 downgrade |
| Unnecessary GitHub dependencies removed | the LMS nav link, plus 133 of 148 course-repo links in student materials (now served by the LMS), plus 5 week-1 instruction lines (team registration, help requests) |
| Native LMS workflows implemented | 4: Learning materials, Teams, Discussions, voiding with rules and undo (plus per-course removal of a student) |

## 25.3 Original issue resolution

| Original problem | Root cause | Resolution | Verification | Status |
|---|---|---|---|---|
| Website and course inconsistency | Each portal had its own link list; shared pages guessed the portal; no shared pattern | One menu per role with fixed order and wording; current page marked; shared pages keep your portal; admin menu cut to 6 | Browser, all roles, desktop and 375 px; QA "partial" items (journey pages, TA buttons) fixed after | VERIFIED |
| Student access to GitHub repository | The LMS served no content; "Course website" (Pages site) on every page | `/materials` serves 176 pages and files with links rewritten; Pages nav removed from journey pages; website link staff-only | Crawl: 148 → 15 course-repo links (all justified); test_materials; journey page check | VERIFIED |
| Inconsistent course details | Dates from course settings and from the term; duplicate admin editor; staff not shown to students | Term is the one date source; one identity editor; staff on Course info; same student-count rule everywhere | Tests; QA checked code, title, term and dates across 8 views | VERIFIED |
| Teacher/admin join-code prompts | No role rule in the page or the endpoint | `courses.join_blocked()` used by both; 403 for admins and staff-only accounts | Test; QA independently verified every role | VERIFIED |
| Quiz attempt voiding failure | One-line status change with no rules, permission alignment or student design | Rules, row lock, confirmation, undo (respecting the attempt limit), audit, one counted-attempt rule, links in attempt lists | 10 tests; browser as faculty and student; QA (undo defect found, then fixed) | VERIFIED |
| GitHub-dependent student activities | No LMS teams, Q&A or content | Teams, Discussions, Materials; week-1 text points to them; reflections by PR left as a policy decision | Tests; browser; QA independently verified Teams and Discussions | VERIFIED (LMS-053 needs a decision) |
| Overcomplicated LMS workflows | Pages grew by adding widgets; mixed terms | "To do next", "Needs your attention", "Assignments" everywhere, fewer menu items, TA-appropriate actions | Browser; QA (terminology and TA items fixed after) | VERIFIED (dashboard still dense: see limitations) |

## 25.4 Before and after

Step counts are clicks from the course home in the local stack.

| Workflow | Previous steps | New steps | Improvement |
|---|---:|---:|---|
| Access course materials | 2, and leaves the LMS (Course website → GitHub Pages → week) | 2 (Materials → week) | Stays in the LMS; nothing on GitHub needed |
| Find an assessment | 2 (Home tasks or week page) | 1 (on Home "To do next") | Due, overdue and open items listed first |
| Submit an assignment | 3 | 3 | Unchanged; labelled "Assignments" |
| Form a team | not possible in the LMS (repo, README row, PR; teacher typed teams in by hand) | 3 (Team → name → Create; Invite), classmate accepts in 2 | Possible without GitHub; teacher sees it at once |
| Ask a course question | not possible in the LMS | 2 (Discussions → post) | Teachers see unanswered questions on their dashboard |
| View feedback | 1 | 1 | New feedback is also listed in "To do next" |
| Publish learning materials | repo commit + image release (unchanged for repo content) | same | Unchanged (course content still lives in the repo; reading moved) |
| Grade a submission | 2 | 2 | Grading queue now limited to the course |
| Void a quiz attempt | 4 (quiz → Script → scroll to the bottom → reason → Void), with no consequences shown and no undo | 3 (quiz → "Void…" → reason + tick → Void), consequences shown, undo available | Findable from the list; safe and reversible |
| Manage enrolments | Admin › Courses (unchanged); teachers could only deactivate a whole account | Teachers remove or restore a student in their own course | Other courses are unaffected |

Screenshots (synthetic data) are in the shared notes folder:
- `lms-2.1-student-home-desktop.jpg` and `lms-2.1-student-home-375.jpg`
- `lms-2.1-materials-week1.jpg`
- `lms-2.1-student-team.jpg`
- `lms-2.1-teacher-dashboard.jpg`
- `lms-2.1-void-panel.jpg` and `lms-2.1-voided-attempt.jpg`

## 25.5 Technical changes

- **New modules:**
  - `app/materials.py`, `app/routes/materials.py`: learning materials.
  - `app/teams.py`, `app/discussions.py`, `app/routes/community.py`: teams and discussions.
  - Templates `materials/*`, `discussions/*`, `student/team.html`, `teacher/teams.html`.
- **Business rules, now in one place each:**
  - `logic.void_attempt`, `restore_attempt`, `attempts_used`, `counts_for_grade`, `best_for_grade`, `may_void`
  - `courses.join_blocked`
  - `teacher.account_control`
  - `security.enter_course` (staff role and read-only check in the object's course)
- **Database:** migration `0006`. It adds three nullable `attempts` columns (`voided_by`, `voided_at`, `void_prev_status`, back-filled for old voids) and the `team_invites`, `threads` and `posts` tables. Nothing is dropped or rewritten. New course settings `attempt_rules` and `team_rules` have safe defaults.
- **Permissions:** see [role-matrix.md](role-matrix.md). `with_role` now honours membership `active`. Teachers remove students per course; only admins deactivate accounts.
- **Consolidated:**
  - Course dates: the term only.
  - Course identity: Admin › Courses only (`/admin/course` redirects there).
  - Team list: the Teams page only.
  - Best attempt: one rule.
  - Median: one rule.
  - Navigation: one per role.
- **Removed:** the duplicate admin course page (now a redirect) and the team text box in Course setup.
- **Image:** also carries `templates/`, `policies/`, docker docs and the Pages figures and journeys, so the LMS can serve them. The `markdown` dependency was added.
- **Performance:** the grade book CSV no longer loads every attempt and submission in the database. N+1 hot spots remain (LMS-046).
- **Content:** five instruction lines in `weeks/week-01` (listed in the GitHub audit). Nothing in week 2 changed.

## 25.6 Verification evidence

- **Commands:** `docker compose --profile test run --rm test python -m pytest -q` gives 205 passed (run 3× without failures). Local stack rebuilt with `docker compose -p agentic-se-lms-local build app && up -d app worker`; migration 0006 applied to the local copy.
- **Browser:** Chromium, desktop and 375 px. Every student and teacher page checked had `scrollWidth` equal to the viewport.
- **Crawl:** 176 materials pages.
- **Independent QA:** a fresh agent worked from the requirements, not from my conclusions. Report summary in [test-results.md](test-results.md).
- **Build:** `docker buildx build --platform linux/amd64,linux/arm64 --target base` pushed `2.1.0-rc.1` only. `latest` was not moved. The image holds no test fixtures; the only quiz file in it is practice set 1, which is public.
- **Limits:** see [test-results.md](test-results.md#not-executed) and [known-limitations.md](known-limitations.md).

## 25.7 Remaining issues

| Issue | Severity | User impact | Why not resolved | Needed | Next action | Blocks release? |
|---|---|---|---|---|---|---|
| LMS-053 | P2 | Reflections and Stream A exercises still go through team-repo PRs | Changes how the individual grade (Git record) is assessed | Course owner's decision | Decide: keep as a Git exercise, or add an LMS assignment | No |
| LMS-019 | P2 | Quiz time limit only flagged | Policy (auto-submit vs penalty vs flag) | Decision | Choose a policy; about half a day of work | No |
| LMS-042 | P2 | Last-day work cannot be graded after the term ends | Policy (grading window) | Decision | Add a "grading until" date to Term | No |
| LMS-026 | P2 | Mark-only grades appear as a submission | Needs a schema flag | — | 2.1.x | No |
| LMS-044 | P2 | Rollover can stop half-way if the next term already has the course | Not reached | — | Check the clash before archiving | No |
| No autosave in quizzes (G-101, G-103) | P2 | A lost connection loses typed answers | New feature | — | 2.2 | No |
| LMS-030, 031, 032, 034, 035, 036, 039, 040, 041, 046, 048, 049, 056 | P3 | Small inconsistencies, races, wording, performance | Low value for this release | — | 2.1.x | No |

## 25.8 Release readiness

**CONDITIONALLY READY.**

Ready for staging validation now. Ready for release after these three conditions are met:
1. Migration 0006 is run on a fresh copy of the production database, with counts compared, as was done for 2.0.
2. A short smoke test of the seven issues is run on that copy, and the course owner looks at the Materials, Team and Discussions pages.
3. Jahidul approves the deployment.

Why not READY FOR RELEASE:
- Only Chromium and two widths were tested.
- There was no automated accessibility scan.
- The migration has not met real data.
- Three policy questions are open.

Why not NOT READY:
- Every P0 and P1 is fixed, with tests.
- All 205 tests pass.
- The independent QA found no data-risk defect that is still open.
