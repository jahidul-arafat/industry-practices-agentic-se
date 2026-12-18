# Reset, seeding, stages and isolation (how the demo works)

## Where the data lives

Everything is in the application's own PostgreSQL database, written through the application's models: users, the course and
its term, enrolments, teams, invitations, assignments, submissions, quizzes and marked attempts (marked by the real marking
engine), reflections, peer feedback, meetings, tasks, discussions, announcements, notifications and tour progress. Nothing is
hard-coded in pages; every chart and count is computed from these rows. The content definitions are version-controlled in
`lms/app/demo/content.py`; the generator is `lms/app/demo/seed.py` (deterministic: dataset version 1 + stage → the same data).

Migration **0009** adds: `demo_envs` (the environment: code, dataset version, stage, clock anchor), a nullable
`demo_env_id` on `users`, `courses` and `terms`, `demo_mail` (the inbox), `demo_snapshots`, and provisional-mark columns
on `submissions`. No existing data changes.

## Ownership and isolation

- **Explicit ids at the roots.** A demo user, course or term carries `demo_env_id`; the inbox and snapshots carry it too.
- **Everything else is owned through its foreign keys** (course_id, user_id, quiz_id, attempt_id, thread_id …), computed by
  `lms/app/demo/ownership.py`. "Actor" columns (who graded, who created) never confer ownership.
- **Destructive operations select only by that id**: reset and snapshot restore delete exactly the owned id sets, table by
  table, children first. Never by name or e-mail pattern, never by truncating a table. Audit records are kept.
- **The boundary is checked**: `ownership.leaks()` lists any real row that references a demo row and any demo row that
  references a real person or course. It must be empty (it is, after every stage, reset, clock move and restore).
- **Guards in the application**: enrolment refuses to mix demo and real (both ways); invitations and classmate search are
  per course, so they never cross; Admin › People, institution figures and search leave demo people and courses out; the
  demo course has no join code and its digest is off; demo personas cannot sign in at the login page.

## E-mail

Demo mail never reaches a mail server. The mail layer stores any message to a demo account in the demo inbox and records it
as "captured"; any address at `demo.example` is refused before SMTP (second guard). The inviter's page says "email captured
in the demo inbox (not sent)".

## Persona switching (security)

Only an administrator of the real system can switch, and only to accounts of the demo environment (checked on the server).
The switch issues an ordinary session for the persona, so the persona has exactly its own permissions; nothing of the
administrator's carries over. The presenter's id is kept in the signed session; "Return to Demo Centre" re-checks that the
presenter is still an active administrator whose session version has not changed (a password change or "log out
everywhere" ends it) and expires after 12 hours. Every switch and return is written to the audit log. The demo
administrator persona is not a platform administrator: it sees a demo-only page.

## Stages and the clock

| Stage | Week | Character |
|---|---|---|
| w01 | 1 | Teams forming (a third placed), first reflection, nothing graded |
| w03 | 3 | Most teams formed, first submissions and quiz results |
| w06 (default) | 6 | Established teams, marked and provisional work, open quiz, pending reflections and peer feedback |
| w10 | 10 | Several assessments, trends, late work, peer evaluation |
| w12 | 12 | Final submissions and evaluations |
| done | after 12 | Everything released; the term has ended so the course is read-only |

Dates are **rebased**: a stage is generated around today (today is the Wednesday of the stage's week). As days pass the demo
moves forward naturally. **Refresh dates to today** moves every demo date so the stage is current again; **Advance one
day/week** moves demo dates earlier, so the demo appears later. Only demo rows (and the demo course's team-rule dates) move;
real time and real data are never changed.

## Reset and snapshots

Loading a stage replaces the demo's rows with a fresh copy (tick the confirm box; optionally save a snapshot first).
Snapshots store every owned row as compressed JSON in `demo_snapshots` (Week 6: about 2,500 rows); restoring deletes the
owned rows and re-inserts the snapshot's rows with their original ids.

## Operations

| Task | How |
|---|---|
| Create / reset / change stage | Demo Centre, or `docker compose exec -T app python tools/demo_proof.py w06` (also prints the proof) |
| Verify | Demo Centre → Data validation report |
| Remove entirely | Not built as a button (a reset replaces the demo; it never deletes anything real). A developer can delete the environment's owned rows with ownership.delete_owned. |
| Size | Week 6 ≈ 2,460 rows, Completed ≈ 4,900 rows; built in under a second; no files |
