# Course LMS: student and teacher portals

Graded quizzes, practice sets, home tasks, feedback, grades and progress figures for the course, with one login per person and a local AI assistant for teachers.
It runs at **https://agentic-se.62-171-148-12.sslip.io** and keeps everything in a central database.

## Do this

1. **Students:** sign up with your gmail, orangebd or mbstu email, or log in with the first password from your teacher.
2. **Students:** open your dashboard to see each week's quiz, practice sets, home tasks and feedback.
3. **Teachers:** add students on the Students page (one at a time or a CSV file).
4. **Teachers:** unlock a week's quiz on the Quizzes page when the class is ready.
5. **Quiz authors:** practice sets go in this repo, graded quizzes in the private repo: see [assessments](../docs/assessments.md).
6. **Operators:** run, test and deploy it with the [operations guide](details.md).

More: [Features](details.md#features) · [Local run and tests](details.md#local-run-and-tests) · [Publish quizzes](details.md#content-updates) · [Server and backups](details.md#the-server) · [Turn on email](details.md#email-gmail-app-password)

## Releases

Image `jahidularafat/agentic-se-lms` on Docker Hub (amd64 + arm64); the server runs exactly the newest tag below. [How to release](details.md#release) · [older releases](details.md#release-history).

| Tag | Date | What changed |
|---|---|---|
| 1.3.3 | 2026-12-17 | Release waits until written answers are marked; mark fields accept any decimal; plain-text email fixed |
| 1.3.2 | 2026-12-17 | AI feedback no longer cut short on long quizzes; "Quick" AI Assessment (written answers only) |
| 1.3.1 | 2026-12-17 | Graded results only after the teacher releases them; one-click AI Assessment with review before release; worker without forking |
| 1.3.0 | 2026-12-17 | Admin portal: course setup, people, access, email, content, AI and system pages; semester rollover |
| 1.2.0 | 2026-12-17 | Sign-up by email, several roles, weighting and .xlsx grades, announcements, daily digest, figures, local AI |

[← Course home](../README.md)
