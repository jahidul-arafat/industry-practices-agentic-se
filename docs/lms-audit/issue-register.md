# Issue register (LMS 2.1.0-rc.1)

Full detail for each issue (observed, root cause, resolution, tests, verification) is in [issue-register.csv](issue-register.csv). Severity: P0 means unauthorised access to academic data or a wrong academic record; P1 blocks a core workflow; P2 is an inconsistency or confusion; P3 is low impact. Status uses the values from the brief. VERIFIED means a test plus a browser, HTTP or QA check.

| ID | Severity | Status | Title | Resolution |
|---|---|---|---|---|
| LMS-001 | P2 | VERIFIED | Navigation differs between portals and pages | One navigation per role with fixed order and wording; current page marked (aria-current); shared pages (Materials, Discussions) keep the portal you came from; admin menu cut to 6 (the rest on Admin home cards). |
| LMS-002 | P1 | VERIFIED | Students reach the GitHub repo from the LMS | New Learning materials (/materials) render the week pages, figures, journeys, slides, templates, policies and setup scripts inside the LMS, rewriting site/repo links to LMS paths; the website link is shown to teaching staff only ('Public course website'). Links to the course repo in materials fell from 148 to 15, all justified (see github-dependency-audit.md). |
| LMS-003 | P2 | VERIFIED | Same course shows different dates and details | The term is the one source of dates (course override ignored, forms show them read-only); Admin > Courses > course is the one identity editor (partner added); /admin/course redirects there; team list editing moved to Teams. |
| LMS-004 | P1 | VERIFIED | Teachers and admins are offered the student join code | One rule courses.join_blocked() used by the page and the endpoint: admins and staff-only accounts are refused (403); a teacher who is also a student elsewhere may join other courses but never one they teach; a student removed by a teacher cannot rejoin by code. |
| LMS-005 | P1 | VERIFIED | Voiding a quiz attempt does not work properly | logic.void_attempt/restore_attempt with row lock, state checks and voided_by/at/prev status (migration 0006); per-course rules (defaults: not counted toward the limit, excluded from the grade, reason required, student sees 'Voided' only, TAs not allowed) in Course setup; 'Void…' link in every attempt list; panel explains consequences, needs a reason and 'I understand'; accurate result message; undo; grade, CSV, record and release email use one counted-attempt rule; voids blocked in read-only courses. |
| LMS-006 | P1 | VERIFIED | No LMS-native team forming | Teams: students create, invite, accept/decline, ask to join, leave; size limits, deadline, lock; teachers create, assign, move, see unassigned students and open invitations; every change audited; invitations expire when formation closes. |
| LMS-007 | P1 | VERIFIED | No LMS-native questions and discussions | Discussions: questions and discussions per course, optional week, team-only threads, replies, teacher answer marks the question answered, edit own posts, pin/close/hide/answered moderation, unanswered count on the teacher dashboard; per-course isolation. |
| LMS-008 | P2 | VERIFIED | Student and teacher pages too complicated | Student Home starts with 'To do next' (team invitations, overdue, open quizzes with attempts left, deadlines, new feedback) and buttons for continue, materials and asking a question; teacher dashboard starts with 'Needs your attention' (marking, unanswered questions, students without a team) and four quick actions; 'Assignments' everywhere. |
| LMS-009 | P0 | VERIFIED | A teacher could take over any account, admins included | teacher.account_control(): faculty may change password/name/email only of student-only accounts whose every course they teach; 'deactivate' became 'remove from this course' (membership-level), restorable. |
| LMS-010 | P0 | VERIFIED | Faculty in course A with a TA role in course B had faculty powers in B | For non-marking POSTs, enter_course requires faculty in the object's course. |
| LMS-011 | P0 | VERIFIED | Past/archived courses could be changed by object ID | enter_course re-runs the guard after switching course. |
| LMS-012 | P0 | VERIFIED | Grading queue and dashboard counts showed every course | Filtered by the current course. |
| LMS-013 | P0 | IMPLEMENTED | Analysis and class-median caches shared between courses | Course id in both keys. |
| LMS-014 | P1 | VERIFIED | Any faculty member could approve or delete any pending sign-up | Only sign-ups of the current course; reject removes only the membership when the account is in another course. |
| LMS-015 | P1 | VERIFIED | A grader could mark their own attempt or submission | 403 when the grader is the student. |
| LMS-016 | P2 | VERIFIED | Teacher 'deactivate' was global; course membership 'active' ignored | with_role/in_team honour CourseMember.active; teacher action is per course. |
| LMS-017 | P1 | VERIFIED | Locking a quiz lost students' unsubmitted answers | Attempts started before the lock may be handed in for the 5-minute grace period after it. No autosave yet (limitation). |
| LMS-018 | P1 | VERIFIED | 'Show results immediately' revealed the answer key while another attempt was allowed | Answers stay hidden while the student may still attempt an open quiz. |
| LMS-019 | P2 | FIXED (2.4.0) | Quiz time limit not enforced | Decided 18 Dec 2026 (decisions-2026-12.md g): autosave, auto-submit at the limit with a 30-second grace; saved answers count. |
| LMS-020 | P1 | VERIFIED | Reseal left a scheduled release in place | Reseal clears release_at, notify flag and immediate mode. |
| LMS-021 | P3 | IMPLEMENTED | Double submit of an attempt could race | Row lock before the check. |
| LMS-022 | P3 | VERIFIED | Practice attempt numbers repeated after a void | max(number)+1. |
| LMS-023 | P2 | VERIFIED | Three different 'best attempt' rules | logic.best_for_grade() used by grades, CSV, record and release email. The week overview still shows the best attempt with '(marking)' while marking is pending (labelled). |
| LMS-024 | P2 | IMPLEMENTED | Release email reported the latest attempt, not the counted one | Uses best_for_grade(). |
| LMS-025 | P2 | IMPLEMENTED | An assignment in the 'quizzes' category never counted | 'quizzes' removed from assignment categories. |
| LMS-026 | P2 | DISCOVERED | Grading without a submission creates a fake submission | Not changed (needs a schema flag); documented. |
| LMS-027 | P2 | VERIFIED | Student Home showed graded work from other courses | Scoped to the course. |
| LMS-028 | P2 | VERIFIED | Digest counted activity in other courses | Scoped; recipients unchanged (Shamim only for course 1). |
| LMS-029 | P3 | VERIFIED | Grade book CSV loaded every attempt and submission | Filtered by course quizzes, tasks and students. |
| LMS-030 | P3 | DISCOVERED | Record lists inactive assignments that grades ignore | Not changed. |
| LMS-031 | P3 | DISCOVERED | Week progress counts hidden weeks | Not changed. |
| LMS-032 | P3 | DISCOVERED | 'Waiting to be marked' on My courses uses a different rule | Not changed. |
| LMS-033 | P2 | IMPLEMENTED | 500 error on the assignment AI-review page for a non-number | Readable error, nothing saved, comma accepted as decimal. |
| LMS-034 | P3 | DISCOVERED | AI-review save cannot clear feedback | Not changed. |
| LMS-035 | P3 | DISCOVERED | First submission race can give a 500 | Not changed. |
| LMS-036 | P3 | DISCOVERED | Misleading flash on AI review for immediate quizzes | Not changed. |
| LMS-037 | P3 | VERIFIED | Admin and faculty allowed different week counts | Resolved by LMS-003 (admin editor removed). |
| LMS-038 | P3 | NOT_APPLICABLE | Course settings cache is per process | Accepted (single worker in production). |
| LMS-039 | P3 | DISCOVERED | Team rename leaves team announcements behind | Not changed. |
| LMS-040 | P3 | DISCOVERED | Hard-coded 'agentic-se' export names for every course | Not changed. |
| LMS-041 | P3 | DISCOVERED | Past-term switch uses the server date (UTC), not course time | Not changed. |
| LMS-042 | P2 | FIXED (2.4.0) | Course is read-only the day after the term ends (no grading window) | Decided 18 Dec 2026 (decisions-2026-12.md h): terms.grading_until = end + 14 days; only marking is allowed in the window. |
| LMS-043 | P2 | IMPLEMENTED | Admin student-ID edit could crash on a clash | Checks the account-level ID too. |
| LMS-044 | P2 | DISCOVERED | Rollover can fail half-way and leave an orphan ZIP | Not changed. |
| LMS-045 | P3 | IMPLEMENTED | Form type errors returned raw JSON | Readable error page. |
| LMS-046 | P3 | DISCOVERED | N+1 queries on large classes | Not changed. |
| LMS-047 | P3 | IMPLEMENTED | Sign-up with a join code could enter a past-term course | Checked. |
| LMS-048 | P3 | DISCOVERED | Orphaned teacher templates and legacy redirects | Not removed (low value). |
| LMS-049 | P3 | DISCOVERED | Admin 'view as' My record shows the admin's own record | Link removed from the nav; route unchanged. |
| LMS-050 | P3 | IMPLEMENTED | Draft courses could be entered by direct link | Students refused until the course is opened. |
| LMS-051 | P3 | VERIFIED | Course setup 'Teams' text box could erase student-made teams | Removed; Teams page is the one editor. |
| LMS-052 | P2 | VERIFIED | Setup scripts, templates and policies only on GitHub | Image carries templates/, policies/, docker docs; scripts served as plain text. |
| LMS-053 | P2 | CLOSED | Weekly reflections and Stream A exercises handed in by team-repo pull request | Owner ruling 2026-12-18: reflections moved into the LMS in 2.2 (Reflections; team charter as a team document). Git-record weights unchanged; effect listed for confirmation. |
| LMS-054 | P2 | VERIFIED | Week 1 told students to register teams and ask for help outside the LMS | Instruction text now points to Team and Discussions (5 lines in 5 files). |
| LMS-055 | P2 | VERIFIED | No skip link, weak focus outline, no current-page marker | Skip link, visible focus outline, aria-current, reduced-motion rule. |
| LMS-056 | P3 | DISCOVERED | POST refused when the session course is a past course but the object is in a current one | Not changed. |
| LMS-057 | P3 | NOT_APPLICABLE | Course repository and Pages site are public | Recommendation only; visibility not changed. |
| LMS-058 | P1 | VERIFIED | Undoing a void after the student re-attempted exceeded the attempt limit | Restore refused when it would exceed the allowance, with advice (grant an extra attempt or void the newer one). |
| LMS-059 | P2 | VERIFIED | Class median differs between teacher and student views | statistics.median everywhere. |
| LMS-060 | P2 | VERIFIED | Read-only courses still showed action forms | Forms hidden with a short explanation; teams shown as locked. |
| LMS-061 | P2 | VERIFIED | Journey and interactive pages showed the public site's nav and GitHub links | Site nav and footer removed, a bar back to Learning materials added, links rewritten to the LMS. |
| LMS-062 | P2 | IMPLEMENTED | TAs saw faculty-only quick actions | Quick actions for faculty only; TAs see a one-line explanation. 'Course setup' stays in the TA nav as a read-only page. |
| LMS-063 | P3 | IMPLEMENTED | Students saw links to teacher-only notes (404) and a localhost link turned into a broken LMS link | Teacher-note links shown as text '(teacher notes)' to students; LMS host matched with its port. |
| LMS-064 | P3 | IMPLEMENTED | Quiz results CSV showed a voided attempt's old score | Score columns blank for attempts that do not count. |
| LMS-065 | P3 | IMPLEMENTED | Discussion links did not switch course | Switches course like quiz links when the user belongs to the thread's course. |
| LMS-066 | P3 | VERIFIED | Voiding cleared 'needs grading' | Kept as it was. |
| LMS-067 | P3 | IMPLEMENTED | Mixed wording: 'Task' vs 'Assignment', 'semester' vs 'term', '1 submissions' | Assignment and term in visible text; plurals fixed. The CSV column header 'Task N' is kept for spreadsheets already in use. |
| LMS-068 | P3 | IMPLEMENTED | Student count differed between teacher and admin pages (10 vs 11) | Same rule everywhere: active, non-preview student memberships. |
| LMS-069 | P3 | VERIFIED | Students could not see who teaches the course | Course info lists faculty and TAs from course memberships. |
