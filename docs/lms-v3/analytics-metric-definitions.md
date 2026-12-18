# Analytics metric definitions (LMS 2.3)

Every number below is computed from the same records the grade book, the student pages and the CSV exports use. Missing data is
shown as "–" (no data), never as 0. Nothing is predicted, ranked or inferred. The course-wide views of 2.2 keep their definitions
([2.2 definitions](../lms-enhancements/analytics-metric-definitions.md)); this file adds what 2.3 introduced.

## Who counts

- **Class students**: people with the student role in this course offering, an active membership and an active account, who are
  not a staff preview record. The Individual-student list shows every class student, **whether or not they are in a team**.
- A student sees **only their own** record, and only marked work whose results the teacher has released.

## The explorer (faculty: Analytics)

| Scope | What you choose next | Views |
|---|---|---|
| Course | a view | Overview, Weekly progress, Overall grades, Reflections, Peer feedback, Students who may need help |
| Individual student | a student (search by name or student ID; no team needed), then a category and a period | the eight categories below |
| Team | a view and (optionally) a team | Team formation, Weekly progress, Overall grades, Reflections, Team meetings, Peer feedback |
| Assessment | a view and a quiz | Quizzes, Assignments |

One view is shown at a time: one primary chart, a few figures, a "How this is calculated" line and a table of the same numbers.
Views of a feature that is switched off, or with no data source at all, are not offered.

## Individual student and "My progress": the eight categories

Faculty see the staff wording; the student sees "My …". The header figures are the same for every category.

| Figure | Definition |
|---|---|
| Overall so far | The weighted course grade computed from **marked** work only (the same function as Overall grades). For a student: only released results. |
| Submitted x/y | Assignments with a due date already passed that the student submitted (x) out of all such assignments visible to them (y). |
| Outstanding | Observable open items: assignments past their due date without a submission; reflections/documents past their due time not submitted; "not in a team" while self-formation is open. Listed by name, described neutrally. |

| Category | Primary chart | Figures | Table |
|---|---|---|---|
| Learning progress | line per week: best counted graded-quiz %, and assignments submitted as % of that week's assignments | weeks with activity; assignments submitted x of y | week by week: graded quiz (or "awaiting release"), best practice % and attempts, assignments |
| Assessment results | bar per marked assessment: result as % of maximum (late penalty applied) | marked results; missing | each assignment (due, status: submitted / submitted late / missing / not due yet, result) and graded quiz (best counted attempt) |
| Quiz attempts | line: score % of each submitted, marked attempt in time order | attempts; voided; attempts left in open quizzes; being marked | attempt history: quiz, number, status (counted / voided / in progress), score, submitted |
| Submission history | cumulative submissions by week | submitted; late | every submission: when, on time or late, marked or waiting |
| Reflections | bar per weekly reflection: submitted (100) or not (0) | submitted x of y; drafts | item, week, due, status (Not started / Draft saved / Submitted), teacher feedback (released; staff also see "written, not released") |
| Team participation | bar: the student's own assigned team tasks by status | team; tasks done x of y | team, size, tasks assigned and done, meetings with attendance recorded, present / apologies / absent |
| Feedback | teacher notes per month | teacher notes; unread; assignments with feedback | notes (first 120 characters) and marked assignments with feedback |
| Outstanding and upcoming work | items due per day for the next 14 days | overdue; next 14 days | every open dated item (assignments, quiz windows, reflections, peer feedback, meetings, team deadline) |

**Period**: "Whole term" or "Last 4 weeks" (the four course weeks up to the current one) for the week-based categories.

**Individual and team are kept apart**: the Team participation category uses only the student's own records (tasks assigned to
them, their attendance). Team results are never used to describe an individual, and an individual is never used to describe a
team.

**Class median (student view only)**: the Learning progress chart may add the anonymised class median of graded-quiz scores,
but only when the class has at least 5 students (small cohorts are never compared).

## Home pages

| Item | Definition |
|---|---|
| Student: "things on your list" | open quizzes with attempts left, overdue and upcoming assignments, open reflections/documents (current week), peer feedback asked of the student, own open team tasks, the next team meeting, unread teacher feedback, team needed, invitations |
| Student: Project team required | shown while self-formation is open and the student has no team: teams with a free place out of all teams, free places in total, the deadline and days left |
| Student: Coming up | timeline items not done, due within 14 days, all the student's courses |
| Student: Since your last visit | notifications, announcements (respecting team targeting) and teacher feedback created after the previous sign-in |
| Faculty: Requires attention | quiz scripts to mark; submissions to grade; unanswered questions; students without a team (while formation is used); teams below the minimum; reflections missing after their due time; reflections waiting for feedback; peer feedback not finished after closing; meetings without minutes after 3 days |
| Faculty: Next 7 days | assignments due, quizzes closing, reflections due, peer feedback closing, the team deadline in this course |
| Admin: Requires attention | sign-ups waiting; current offerings without faculty; draft offerings in the current term; emails failed in the last 7 days; open team invitations whose email failed; failed background jobs; no backup in 2 days |

## Notifications and email

- A notification is a pointer. Marking it read never completes the activity; "Action required" lists those whose activity is still
  open (an invitation still pending, a team still missing, a reflection or feedback still not submitted).
- Invitation email states: **queued** (waiting for the worker), **sent** (handed to the mail server; Gmail gives no delivery
  confirmation, so the LMS never says "delivered"), **failed** (with the error), **skipped** (email not set up, no address, or the
  address is outside the server's allow list). The invitation itself does not depend on the email.
