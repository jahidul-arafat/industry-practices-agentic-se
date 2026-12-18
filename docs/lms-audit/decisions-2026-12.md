# Course decisions, 18 December 2026 (course 1, CSE-AgenticSE)

Decided under Jahidul Arafat's delegation ("for deployment and any other decision dont need my approval"), recorded here with
the reason for each, and applied in LMS 2.4.0 (migration `0010_course_decisions`, code and the Week 1–2 text).

| # | Decision | Reason | Where it is applied |
|---|---|---|---|
| a | The individual grade text no longer asks for "at least three commits". Real Git work stays on GitHub and is assessed by its quality, never by counting commits. | A commit count rewards splitting work into many small commits and says nothing about the contribution; the course itself says counts must not measure individuals. | Week 1 homework ("How it is assessed"), Week 2 homework |
| b | The LMS team charter, signed by every member, counts as the Gate 1 charter evidence. | The charter moved into the LMS in 2.2; signatures there replace signing in the repository. | Week 1 homework T1 and assessment table; Week 1 details "Feeds into" |
| c | Problem ranking (Week 1 T2) is a team document in the LMS (Team › Problem ranking, signed by every member), due Saturday 12:00 of Week 1. The SME assigns problems after the rankings and before the Week 2 class. | Fixes the order problem a fresh reader found: rankings were due "before the Week 2 class" yet the SME was to assign "before Week 2", so assignment could come before the rankings. | `templates/problem-ranking.md` (created in the course at the next sync), Week 1 homework, details and lab plan |
| d | Teams of 4–5. A team of 3 only when the numbers do not divide evenly, with the LMS proposing the split. Names hidden in the matrix until the student joins. Formation closes at the end of Week 1, Friday 23:59 Asia/Dhaka. | The course works in teams of 4–5 (five starting roles); small classes or late changes can leave a remainder. | Course setting `team_rules` (min 4, max 5, `smaller_if_uneven`, `show_names` off, `deadline_rule` Week 1 Friday 23:59); the teacher's Teams page shows the proposed split |
| e | Peer feedback: communication, reliability, contribution to the work, collaboration, respect (1–5 each), plus "one thing they did well" and "one thing to improve". Ratings inform the 0.8–1.1 individual factor only through the teacher's review, never automatically. | Short, behavioural questions; the LMS has never turned ratings into marks, and this keeps it so. | An inactive "Peer feedback" form in course 1: a teacher sets its dates and opens it; Week 2 homework wording |
| f | Weekly reflections are due Friday 23:59 Asia/Dhaka. | One fixed weekly rhythm, aligned with the team deadline. | Course setting `reflection_due` (Friday 23:59); Week 1 homework and details |
| g | LMS-019: when a quiz time limit runs out the attempt is submitted automatically, with a 30-second network grace. Answers already saved count. | A flag after the fact left the teacher to decide case by case; auto-submit is predictable for students. | Autosave while answering, countdown, automatic submission, and a server rule: after the limit + 30 s only saved answers count; a sweep submits abandoned attempts |
| h | LMS-042: each term has "grading until" = term end + 14 days. Staff may still mark until then; the course is read-only after it. Students are read-only from the day after the term ends. | Work handed in on the last day must be markable without moving the term end. | `terms.grading_until` (set for existing terms with an end date; editable in Admin › Terms); only marking actions are allowed in the window |
| — | Reminders ON for course 1, in the LMS and by email; email only to verified addresses. | Students asked for reminders; unverified addresses may be wrong. | Course setting `features.reminders`; reminder email requires a verified address on every course |

**Dates.** Course 1's term (2026-27) has no start date in the LMS yet. The Friday 23:59 rules are stored as rules ("Week 1,
Friday 23:59"; "Friday of each week, 23:59") and become real dates as soon as an administrator enters the term start date in
Admin › Terms. Until then no team deadline or reflection due time is shown.

**Not changed.** Marks, attempts, submissions, people and enrolments of course 1. The peer feedback form is created switched
off. LMS-019 and LMS-042 move from REQUIRES_POLICY_DECISION to FIXED in 2.4.0.
