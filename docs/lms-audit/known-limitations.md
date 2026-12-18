# Known limitations and open decisions (LMS 2.1.0 candidate)

## Decisions taken for the owner (record only; no question asked)

| ID | Decision | Default | Where to change it |
|---|---|---|---|
| LMS-D1 | A voided attempt does not count toward the attempt limit | off ("does not use up an attempt") | Course setup › Voided quiz attempts |
| LMS-D2 | A voided attempt is excluded from the grade | on | same |
| LMS-D3 | A reason is required to void | on | same |
| LMS-D4 | Every void and undo is in the audit log | always (not configurable) | — |
| LMS-D5 | The student sees the status "Voided" but not the staff note | note hidden | same |
| LMS-D6 | TAs may not void unless the faculty allow it | off | same |
| LMS-D7 | A void can be undone; the attempt and its answers are never deleted | — | — |
| LMS-D8 | The term's dates are the course's dates; course-level date overrides are ignored | — | Admin › Terms |
| LMS-D9 | Teachers remove a student from their course; only admins deactivate a whole account | — | — |
| LMS-D10 | Students form their own teams by default (1–6 members, no deadline) | self-formation on | Teams › Rules |

## Needs the owner's decision

- **LMS-053: reflections and Stream A exercises are handed in by team-repo pull request.**
  - Today the commits count toward the "Git record" part of the individual grade.
  - Moving them to an LMS assignment would remove an ordinary GitHub dependency, but it changes how that part of the grade is assessed.
- **LMS-019: the quiz time limit is not enforced.** Going over the limit only flags the attempt. The options are to auto-submit, to apply a penalty, or to keep the flag as it is.
- **LMS-042: a course becomes read-only the day after its term ends.** Work handed in on the last day cannot be graded until the admin moves the term's end date. A "grading until" date on the term would fix this.

## Not fixed in this release (lower severity)

- LMS-026: grading a student who has no submission creates a "submission" stamped with the grading time.
- LMS-030, LMS-031, LMS-032: small differences in what the record, the week overview and My courses count.
- LMS-034, LMS-035, LMS-036: AI-review feedback cannot be cleared; a rare race on the first submission; one misleading message.
- LMS-039, LMS-040, LMS-041: renaming a team does not move its announcements; export names are hard-coded; the past-term switch uses the server's date.
- LMS-044: rollover can fail half-way when the next term already has the course.
- LMS-046: N+1 queries on large classes; acceptable at the current class size of about 60.
- LMS-048, LMS-049, LMS-056: orphaned 1.x templates; the admin "view as" record page; a two-tab case with a past course.
- No autosave while a quiz is open. A student who loses the connection loses answers they have not yet submitted.
- No per-student extensions or time accommodations for assignments or quizzes.
- No shared team submission. Team assignments are still handed in by each student.
- Discussions send no email notifications. Teachers see unanswered questions on their dashboard, and students see replies when they open the thread.
- Materials exist only for the course that syncs from the repository (course 1). Other courses show a clear empty state and their Course info.

## Test limitations

- **Browsers:** Chromium only, through the app's built-in browser. Firefox and WebKit were not run.
- **Widths:** checked at desktop width and at 375 px. 768 px was not measured on its own.
- **Accessibility:** no automated scan (axe or similar). Checked by hand: skip link, focus outline, labels, heading order, current-page marker.
- **Not tested:** Redis cache isolation (LMS-013), because the test suite runs without Redis. Load testing and email delivery were not run either.
- **Production:** none of this was tested on the production server. The server still runs 2.0.2.
