# Feature discovery and implementation matrix (LMS 2.2.0-rc.1)

The starting point was LMS 2.1.0-rc.1, which is live now. Each feature was classified before any work started, using the brief's §2 categories. The table records what was found and what was done.

"Verified" means at least one automated test plus a check in a real browser or over HTTP with synthetic accounts. Results are in [acceptance-test-results.md](acceptance-test-results.md).

| Feature | Existed before 2.2? | Condition found | Action | Now | Verified |
|---|---|---|---|---|---|
| Interactive team formation | Partly (2.1 Teams page: create, invite, ask to join) | Implemented but complicated: no overview of free places, every join needed an invitation or request | Added "open" mode with a seat matrix (default); invitation mode kept as an option; teacher-only mode | Working | Yes |
| Team position matrix | No | Missing | Teams × places grid. Places are free, taken, locked or yours, shown by shape, symbol and label as well as colour. "Show only teams with free places". "Confirm and join team" | Working | Yes (375 px) |
| Concurrent allocation protection | Partly (2.1 checked capacity, but not under a lock) | Implemented but unsafe under concurrency | Every team change takes a lock on the course row first, then checks capacity again; joins are idempotent | Working | Yes: parallel tests (200 students, last-place race ×25) |
| Team formation configuration | Partly (on/off, size, deadline, lock) | Partial | Added mode, opening time, create and invite permissions, name visibility, per-team lock, team roles, creating N empty teams, placing unassigned students, feasibility check | Working | Yes |
| Teacher team monitoring | Partly (list of teams) | Partial | Overview figures, "below the minimum" filter, unassigned list, reminder button; analytics view "Team formation" | Working | Yes |
| Team workspace | No | Missing | /student/team became the team overview (members, next meeting, open tasks, team documents, repository link) with a team sub-menu | Working | Yes |
| Team responsibilities (roles) | No (only in the repo charter) | External dependency | Each student picks their own team role from the course's list (or free text if the list is empty) | Working | Yes (tests) |
| Team task management | No | Missing | Team tasks with assignee, due date, statuses To do / In progress / Under review / Done, reopen | Working | Yes |
| Meeting management | No | External (charter "meeting times", repo files) | Schedule, agenda, facilitator and recorder, cancel, reschedule | Working | Yes |
| Meeting minutes | No | Missing | Attendance (present, absent, apology), summary, decisions, issues, next meeting; save draft or submit; read-only after submit; version check | Working | Yes (375 px) |
| Meeting action items → tasks | No | Missing | Action-item rows in the minutes create or update team tasks; no double entry | Working | Yes |
| Individual reflection | No (repo PR, then pasted link) | External dependency (LMS-053) | Forms engine; weekly reflection built from templates/weekly-reflection.md (its 5 questions unchanged) | Working | Yes |
| Team reflection / shared documents | No | External dependency | Same engine with "answered by each team"; team charter built from templates/team-charter.md; optimistic version check | Working | Yes |
| Recurring reflections | No | Missing | "Opens in weeks 1-14"; opens only up to the current teaching week; optional "due N days after the week starts" | Working | Yes |
| Autosave / draft / resume / history | No | Missing | Autosave 15 s after typing and when leaving the page; drafts kept; every submitted version kept | Working | Yes (browser) |
| Teacher feedback on reflections | No | Missing | Feedback and optional mark per response; private until released; "release all" | Working | Yes |
| Peer feedback | No | Missing | Peer, team, course and self forms; items, scale and prompts set by the teacher; anonymous to the recipient; summary only after release and only when ≥2 answered | Working | Yes |
| Feedback dashboard (student) | Partly (/student/feedback: teacher notes and marks) | Inconsistent | One Feedback page: asked of you, from teammates, from teachers, plus a link to marks | Working | Yes |
| Fillable templates | No | External (copy into repo) | Any course template file can become a form ("Make one from a course template"); charter done; problem canvas and AI usage log stay in the repo (repo artefacts graded at gates) | Partial (by design) | Yes |
| Handouts | Yes (2.1 Learning materials) | Fully implemented | Kept; the week page links to them | Working | Yes |
| Week 1 simplification | — | Implemented but complicated | README with 3 layers and 6 steps; duplicates in the Markdown pages removed; LMS week page "What you need to do" with live ticks and a progress bar | Working (see limits) | Yes |
| GitHub dependency reduction | Partly (2.1) | Partial | Reflections, charter, team registration and help moved to the LMS; Git work kept on GitHub | Working | Yes |
| Analytics dropdown | No (one page with every chart) | Implemented but complicated | One chosen view; 10 views; views hidden when the feature is off or there is no data | Working | Yes |
| Animated charts | No | Missing | Inline SVG: bars grow, lines draw, cells fade in (≤0.4 s), off under prefers-reduced-motion; final numbers in the HTML | Working | Yes |
| Analytics filters | No | Missing | Week, team, quiz, reflection; kept when switching view; reset | Working | Yes |
| Analytics drill-down | No | Missing | Lists of who is missing or below, linked to student pages; table alternative; CSV of the current view | Working | Yes |
| Teacher attention dashboard | Partly (2.1 "Needs your attention") | Partial | Added teams below the minimum, unsubmitted reflections after the due date, feedback waiting, peer forms not finished, meetings with no minutes; each links to a filtered list | Working | Yes |
| Student next action | Partly (2.1 "To do next") | Partial | "Your next activity" panel with the reason; the list also covers reflections, peer feedback, team tasks and meetings | Working | Yes |
| Course feature configuration | No | Missing | Course setup › What this course uses: 13 switches; turning one off hides it from menus, dashboards and reminders, refuses its pages, and keeps the records | Working | Yes (Scenario F, 3 configurations) |
| Academic automation (reminders) | No (digest only) | Missing | Reminders for team deadline, reflection or document due, and peer form closing; stored once per student and item; in the LMS, plus email if configured; off by default | Working | Yes (idempotence test) |
| Attendance (course-wide) | No | Missing | Not built: only meeting attendance | Not done | — |
| Notification centre / preferences | No | Missing | Reminders show on Home; there is no per-user preferences page | Partial | — |
| Admin analytics | No | Missing | Not built (P3) | Not done | — |
| PDF export of forms and minutes | No | Missing | Not built (browser print works) | Not done | — |

## Answers to the brief's §18 questions (short)

**Student independence (1–15).**
- Yes for joining a team (3 steps), seeing free places, completing reflections, documents and feedback, organising meetings, seeing tasks and deadlines, recovering drafts, and working on a phone.
- A student can now tell required from optional work on the LMS week page, and the Week 1 README lists the steps first.

**Teacher workload (16–30).**
- Teachers no longer allocate teams by hand; empty teams can be generated and leftover students placed automatically.
- Weekly reflections are set up once; completion and missing lists are computed; reminders are automatic when turned on.
- One page per activity shows everyone's status.
- No GitHub visits are needed for team or reflection admin.

**Course complexity (31–40).** Week 1 still has about as many words as before (+1.9%). The landing page and the LMS week page now put the required steps first. Repeated rules remain only inside the self-contained journey cards (see the Week 1 doc).

**Analytics (41–55).**
- One chart at a time instead of 6 on the old page (2 + 2 per graded quiz).
- Filters, drill-down, a table alternative and CSV are in place.
- Missing data is shown as "–", not 0.

**Flexibility (56–65).** Features can be switched per course; the course can run without teams, GitHub or reflections; team sizes, reflection questions and peer items are configurable; any template file can become a form; terms like "Week" follow the course's unit setting.

What is still hardcoded:
- the seat-matrix team naming "Team NN" (a teacher can create teams with any name);
- the English interface.
