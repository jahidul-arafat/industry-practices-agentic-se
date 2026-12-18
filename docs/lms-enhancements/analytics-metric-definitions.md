# Teacher analytics: metric definitions (LMS 2.2)

The teacher page `/teacher/analysis` shows one view at a time. `/teacher/analysis.csv` with the same query string
(`view`, `week`, `team`, `quiz`, `template`) downloads exactly the figures, table rows and list shown on screen.
All calculations live in `lms/app/analytics.py`, one function per view.

## Rules that apply to every view

- **Who counts.** Class students only: a student role in this course with an active membership
  (`User.class_member()`), whose account is active. Staff preview records (`is_preview`) never count.
  Students removed from the course (inactive membership) or with a deactivated account are left out, and so
  are their responses.
- **Course.** Every query is limited to the current course. Another course's quizzes, tasks, forms, meetings
  and students never appear.
- **Team filter.** When a team is chosen, only class students whose team (in this course) is that team count.
- **Missing is not zero.** A value that cannot be computed (nothing set, nobody measured) is shown as `–`
  (no data) in cards, tables, CSV and charts (the chart draws a `–` marker instead of a bar). A real zero is
  shown as `0` and drawn as a hairline bar. Words are used where they say more: "no work set", "no marks yet",
  "not released", "no counted attempt".
- **Medians** use Python's `statistics.median`, rounded to one decimal. Percentages are rounded to whole numbers.

## Overview

- **Active students**: count of class students (team filter applies).
- **Median overall grade to date**: median of each student's overall grade *to date* (see Overall grades) over
  students who have one. Students with no marks are left out; if nobody has marks it shows `–`.
- **Assignments submitted**: numerator = submissions to week-assigned tasks set for the student; denominator =
  week-assigned tasks set for the student (everyone / their team / them). `–` when nothing is set.
- **Students who may need help**: count from the Support view.
- **Weekly trend chart**: per week with any data, the median of students' best counted graded score that week, and
  assignments submitted %. A week without graded scores or without tasks shows `–` for that series.

## Weekly progress

- **Completion (per week)**: numerator = students who have a counted attempt on the week's graded quiz (when the
  week has one) **and** have submitted every assignment of that week set for them; denominator = class students.
- Weeks with no graded quiz and no assignment: "no work set", completion `–`.
- **Median weekly completion**: median over weeks that have set work.
- **Drill-down** (choose a week): students who have not completed it and what is missing.
- Voided attempts do not count (unless the course rule says voided attempts count for grades).

## Quizzes (graded quiz chosen with the Quiz filter)

- **Counted attempt**: the attempt the grade book uses, `logic.best_for_grade` over attempts that pass
  `logic.graded_attempt_filter()` (submitted; voided attempts excluded unless the course rule counts them).
- **Students with a counted attempt**: students with one / class students.
- **Median score**: median of the counted attempts' percentages. Students without one are listed, not counted as 0.
- **Awaiting marking**: counted attempts that are not fully marked yet (the best attempt so far is used).
- **Results to students**: "released" or "not released". This is a teacher view, so it uses submitted attempts
  whether or not results are released to students.
- **Score distribution**: students per 10-point band of their counted attempt (90–100 is one band).
- **Per-question class score**: points earned / points possible over the counted attempts; `–` for a question
  with no answers.

## Assignments (week filter: tasks of that week)

- **Expected**: class students the task is set for (everyone, their team, or them).
- **On time / late**: a submission exists; *late* is the flag set when it was submitted. A mark entered by a
  teacher without a portal submission counts as submitted.
- **Missing**: no submission and the deadline has passed.
- **Not yet due**: no submission, and the deadline is in the future or there is none. Never counted as missing.
- **Submitted %**: (on time + late) / expected; `–` when nothing is expected.
- **Drill-down**: every missing submission (student, assignment, due date).

## Overall grades

- **Overall to date**: the course weighting over marked items only (the same number as the Overall grades page,
  `grades.compute`): each category = earned / possible over marked items, weighted over categories that have marks.
  Unreleased quiz results count (teacher view). Quiz attempts awaiting marking and voided attempts do not.
- **Students with marks**: students with a to-date grade / class students. **No marks yet** is shown separately,
  never as 0%.
- **Drill-down**: students below 50% to date, and students with no marks yet (with their *final* figure, where
  unmarked items count as 0).

## Team formation

- **Places**: the course's maximum team size (team rules).
- **Full**: members = maximum (more than the maximum shows "over the limit" and counts as full).
  **Incomplete**: at least one member but fewer than the maximum (marked "below minimum" under the minimum).
  **Empty**: a team name with no members.
- **Students without a team**: class students with no team / class students. Preview records sitting in a team
  are not drawn and do not fill a place.
- The team filter does not apply to this view.

## Reflections (Reflection and Week filters)

- **Eligible**: individual reflections: class students; team reflections: teams with at least one class student.
- **Submitted**: the response for that template and week has status `submitted`. **Draft**: saved, not submitted
  (drafts never count as submitted). **Not started**: no response.
- **Completion**: submitted / eligible; `–` when nobody is eligible.
- Non-weekly reflections use week 0 ("once"). Without a week filter the latest week with responses is shown.
- Responses from preview records or removed students are ignored because they are not eligible.
- **Drill-down**: students (or teams) who have not submitted for the chosen week, with their status.

## Peer feedback

- **Expected per student**: *peer* = one per teammate (team size − 1, class students only); *team* = one if the
  student is in a team; *course* and *self* = one.
- **Submitted**: submitted responses from the student to that form, capped at what is expected. Drafts do not count.
- **Completion**: submitted / expected; `–` when nothing is expected.
- **Drill-down**: students with responses still to give (submitted x of y).

## Team meetings

- **Meetings**: meetings of the course's teams, cancelled ones excluded. **Held**: status `held`.
- **Minutes submitted for held meetings**: held meetings whose minutes status is `submitted` / held meetings.
  Draft minutes do not count. `–` when none are held.
- **Open action items**: team tasks created from a meeting whose status is not `done`.
- **Drill-down**: held meetings without submitted minutes (team, meeting, date, minutes status).

## Students who may need help (Support)

- The existing rules (`logic.AT_RISK_RULES`): a graded quiz below 50% (fully marked counted attempts; voided
  excluded), two or more assignments missing after their deadline, no login for 7 days (or never).
- **Count**: flagged students / class students; each rule's count (a student may match several rules).
- The list keeps the advisory "AI explain" button. These are prompts for a conversation, not judgements.
