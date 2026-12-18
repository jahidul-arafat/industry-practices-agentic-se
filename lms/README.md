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

Candidates, published but not deployed: **2.4.0-rc.1** (2026-12-18, Master Prompt 04, [demo docs](../docs/demo/DEMO-QUICK-START.md)): a permanent, isolated demonstration course DEMO-SE301 (60 students, 2 faculty, 3 teaching assistants, 15 teams, 5 assignments, 6 quizzes, weekly reflections, meetings, peer feedback, discussions) with a Demo Experience Centre for administrators: persona switching (server-side, audited, demo accounts only), a DEMO MODE banner, semester stages (Weeks 1, 3, 6, 10, 12, Completed), a demo clock, one-click reset, snapshots, a demo inbox (demo email is never sent) and a 16-step guided demonstration; a course-level teaching-assistant role whose marks are provisional until faculty release them; and the course decisions of December 2026 ([record](../docs/lms-audit/decisions-2026-12.md)): quiz time limits auto-submit with a 30-second grace and autosaved answers (LMS-019), a grading window of term end + 14 days (LMS-042), teams of 4–5 with a proposed team of 3 only when the numbers do not divide, Friday 23:59 team and reflection deadlines, a five-question peer feedback form, the problem ranking as an LMS team document, and reminder email only to verified addresses. Migrations 0009 (demo tables and nullable columns) and 0010 (columns; course 1 settings and one inactive peer form). It includes **2.3.2-rc.1** (2026-12-18): on the sign-in pages the drawings that follow the pointer take random colours, the map shows the whole country (no capital label or hub), and an "Across the country" card at the bottom right (a Bangladesh disc and the Orangebd globe slide together) shows each division's primary schools, secondary schools, colleges, madrasahs, students and private universities when you click it on the map or in the division bar (BANBEIS Bangladesh Education Statistics 2025; UGC 2022); placed only where there is room (wide screens). It includes **2.3.0-rc.1** (2026-12-18, Master Prompt 03, [report](../docs/lms-v3/00-executive-summary.md)): the team matrix reachable from Home and kept visible to team members, student-to-student invitations with email (review page, honest delivery states, resend), a notification centre and personal timeline, individual student analytics for faculty and one-view "My progress" for students, role home pages (student, faculty, academic operations), guided tours per role, Ctrl/Cmd+K search, and the login map placed in measured free space. Migration 0008 adds columns and one table. It includes **2.2.2-rc.1** (2026-12-18). The sign-in pages (login, sign-up, forgot and new password) have a live pencil sketch of Bangladesh (2.2.1-rc.1: map, vibrating graph, pointer drawings, ripples; geoBoundaries ADM1, CC0 1.0) and, new in 2.2.2, a frosted sign-in panel anchored lower left on screens from 600 px (form first on phones), floating-label fields, the banner flush at the top, the map placed in measured free space, and the footer "Developed by Jahidul Arafat". Still sketch under reduced motion; one external script; no new dependencies.

[← Course home](../README.md)
