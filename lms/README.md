# Orangebd LMS: many courses, one login

Courses in terms, each with its own faculty, TAs and students; graded quizzes, practice sets, home tasks, feedback, grades and progress
figures; a local AI assistant for teachers. One account per person, a role in each course. This course is course 1.
It runs at **https://agentic-se.62-171-148-12.sslip.io** and keeps everything in a central database.

## Do this

1. **Students:** sign up with your gmail, orangebd or mbstu email (add your course's join code), then pick a course on *My courses*.
2. **Students:** open a course's dashboard for its quizzes, practice sets, home tasks and feedback; *My record* shows every term.
3. **Admins:** add courses one by one or all at once from the [bulk setup template](samples/bulk-setup-template.xlsx) (Admin → Bulk setup, with a dry run).
4. **Teachers:** set up your course on *Course setup*, write or import quizzes on *Quizzes*, and add students (or give them the join code).
5. **Course 1 quiz authors:** practice sets go in this repo, graded quizzes in the private repo: see [assessments](../docs/assessments.md).
6. **Operators:** run, test and deploy it with the [operations guide](details.md).

More: [2.0: courses and terms](details.md#20-courses-terms-and-one-account) · [Features](details.md#features) · [Local run and tests](details.md#local-run-and-tests) · [Publish quizzes](details.md#content-updates) · [Server and backups](details.md#the-server) · [Turn on email](details.md#email-gmail-app-password)

## Releases

Image `jahidularafat/agentic-se-lms` on Docker Hub (amd64 + arm64); the server runs exactly the newest tag below. [How to release](details.md#release) · [older releases](details.md#release-history).

| Tag | Date | What changed |
|---|---|---|
| 2.2.0-rc.2 | 2026-12-18 | Master Prompt 02 ([report](../docs/lms-enhancements/final-report.md)): team seat matrix with safe parallel joins, team workspace (tasks, meetings, minutes, action items), reflections and team charter in the LMS, peer feedback, one-view analytics, Your next activity, reminders (off by default), per-course feature switches; a much shorter Week 1 |
| 2.1.0-rc.1 | 2026-12-18 | LMS audit ([report](../docs/lms-audit/00-executive-summary.md)): Learning materials in the LMS, Teams and Discussions, voiding quiz attempts with course rules and undo, join codes for students only, one navigation per role, "To do next" and "Needs your attention", term dates as the one source, course-isolation security fixes |
| 2.0.2 | 2026-12-17 | Login, sign-up and password pages full width again (a small-input style no longer hits the page); Orangebd logo and favicon in the header; phones: wide tables scroll inside the page; layout test |
| 2.0.1 | 2026-12-17 | AI marker is now Qwen3-1.7B with the compact prompt: 60 students × 2 written answers in 21 min (was about 40), mean error 0.41 points; the prompt follows the admin's model setting |

Candidate, published but not deployed: **2.2.1-rc.1** (2026-12-18). The login, sign-up, forgot-password and new-password pages get a live pencil sketch of Bangladesh behind the unchanged form: a map with a vibrating graph, ink drifting on a flow field, figures the pointer draws (birds, butterflies, hilsa, rickshaws, boats, buses, elephants, bicycles, herons), click ripples and a gently tilting card. Still sketch under reduced motion, paused in hidden tabs, lighter on phones; one external script, no new dependencies. Map outline: geoBoundaries ADM1 (CC0 1.0).

[← Course home](../README.md)
