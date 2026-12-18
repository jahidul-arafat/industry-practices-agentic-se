# Acceptance test results (LMS 2.3.0-rc.1)

Local stack, synthetic course **SE-V3** that copies the live course 1 team set-up (open self-selection, a student-made "Team 2"
with one member, an empty "Test Team", sizes 1–6, no deadline) plus a large class (six Group teams). Every journey starts at
`/login` and reaches the feature by clicking from the role's home page. Mail went to a local capture server only (Mailpit).

Two passes: my own click-through while building, then an **independent QA pass by a fresh agent** that had not seen the code
(40 checks for the acceptance tests, 26 earlier features). Its defects were fixed and re-tested before release.

| Test | Result | Evidence |
|---|---|---|
| 01 New student first login: layout, greeting, tour offered, completed, not restarted after a new sign-in, replay from Help | PASS | evidence/login, evidence/onboarding/tour-student-* |
| 02 Student finds the matrix from Home, chooses a free place, confirms, refresh keeps it, Home updates; a team member still sees all teams | PASS | evidence/student/01, evidence/team-formation |
| 03 Alex creates Team 02, searches Jamie, invites with a message; email captured (recipient, "Alex Rahman via Orangebd LMS", subject, review link); Jamie notified; review from the email link; accept; both see membership; matrix 2 taken; Alex notified; faculty analytics shows Jamie's team | PASS (after fix D1) | evidence/invitations, evidence/email |
| 04 Decline: statuses for both, student stays free | PASS (after fix D9: the inviter now sees the answer) | test_decline_keeps_student_free_and_tells_inviter |
| 05 Last place: invitation vs direct join, and two simultaneous joins | PASS: no over-capacity; the second gets "Sorry, Group 02 is full" with alternatives | test_last_place_goes_to_the_first_and_invitation_explains; test_v22 race tests |
| 06 Faculty individual analytics: no-team student, team student, every category, switch to Team and back | PASS (after fix D6: the team is kept) | evidence/analytics/faculty-* |
| 07 Student My progress: one view, change view and period, no faculty controls, own data only | PASS | evidence/analytics/student-* |
| 08 Faculty tour | PASS | evidence/onboarding/tour-faculty-* |
| 09 Administrator tour | PASS | evidence/onboarding/tour-admin-* |
| 10 Dashboard intelligence (student, faculty, admin: what to do now within ~10 s; accurate counts) | PASS (after fix D2: institution-wide counts) | evidence/student, faculty, administrator |
| 11 Email failure: invitation persists, LMS notice stays, failure recorded, resend works once, no duplicate, never "delivered" | PASS | test_email_failure_keeps_invitation_and_retry_sends_once |
| 12 Cross-device: login and student home at 320×568 to 1920×1080; command palette | PASS (after fix D12: the navigation scrolls sideways on phones) | evidence/login, evidence/responsive |

## Defects found by the independent QA pass, and what happened

| # | Severity | Defect | Status |
|---|---|---|---|
| D1 | major | The invitation email's Reply-To gave the invitee the inviter's address | Fixed: Reply-To only when the inviter ticks "let them reply to my email" (off by default); test added |
| D2 | major | Admin overview counted one course only; People role filter too | Fixed: counts and the filter use the account's roles in every course; test added |
| D6 | minor | Switching Individual ↔ Team lost the context | Fixed: the student's team is carried into Team scope |
| D7 | minor | An invitation to a team that has since filled still said "waiting" on Home | Fixed: labelled "team is now full" and not counted as waiting |
| D8 | minor | The local email link used localhost while testing on 127.0.0.1 | Local set-up only (SITE_URL); the live server uses its own address |
| D9 | minor | The inviter's page did not show declines | Fixed: "Answered recently" list |
| D10 | minor | Esc in a tour left focus on the page body | Fixed: focus returns to Help or the page heading |
| D11 | minor | Period needed "Show" on My progress | Not reproduced: every select applies on change (the Show button stays for keyboard and no-script use) |
| D12 | minor | At 320×568 the header and navigation filled most of the first screen | Fixed: the navigation scrolls sideways on phones |
| D13 | minor | A released mark did not count in "My grade so far" | Seed data had no weighting category; seed fixed and the figure now says "marked work in the course weighting" |
| D14 | minor | "1 no database backup…" wording | Fixed |
| D15 | minor | "Invitation not found" offered "Log in" to a signed-in user | Fixed: "← Home" |

## Automated tests

`docker compose --profile test run --rm test python -m pytest -q`: **274 passed** (252 from earlier releases, 4 for 2.2.2 sign-in,
18 for 2.3 in `tests/test_v23.py`).
