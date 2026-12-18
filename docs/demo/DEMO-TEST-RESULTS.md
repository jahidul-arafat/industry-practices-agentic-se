# Demo test results (LMS 2.4.0-rc.1)

Local stack (Docker, PostgreSQL 17), 18 December 2026. All data synthetic.

## Counts against the targets (Master Prompt 04, §30), Week 6

| Item | Target | Actual |
|---|---|---|
| Demo course offerings | 1 | 1 |
| Demo administrators | 1 | 1 |
| Faculty members | 2 | 2 |
| Teaching assistants | 3 | 3 |
| Students | 60 | 60 |
| Student enrolments | 60 | 60 |
| Tutorial groups | 3 | 3 |
| Teaching weeks | 12 | 12 |
| Project teams | 15 | 15 |
| Assigned students | 54 | 54 |
| Unassigned students | 6 | 6 |
| Assignments | 5 | 5 |
| Quizzes | 6 | 6 |
| Quiz questions | 60 | 60 |
| Scheduled weekly reflections | 12 | 12 |
| Reflection responses | — | 313 |
| Quiz attempts | — | 133 |
| Assignment submissions | — | 105 |
| Team meetings | — | 69 |
| Peer feedback responses | — | 199 |
| Peer feedback forms | — | 2 |
| Discussion threads | — | 6 |
| Team invitations | — | 6 |
| Notifications | — | 15 |
| Demo inbox messages | — | 2 |

Week 6 holds 2457 records (announcements 8, answers 1320, attempt_grants 1, attempts 133, course_members 65, courses 1, demo_envs 1, demo_mail 2, feedback 3, form_responses 313, form_templates 2, meetings 69, notifications 15, peer_forms 2, peer_responses 199, posts 13, quizzes 6, submissions 105, tasks 5, team_invites 6, team_tasks 54, terms 1, threads 6, tour_progress 61, users 66), built in 0.5 s.

## Every stage

| Stage | Records | Course 1 unchanged | Boundary leaks | Validation checks |
|---|---|---|---|---|
| w06 | 2457 | yes | none | all pass |
| w01 | 244 | yes | none | all pass |
| w03 | 1079 | yes | none | all pass |
| w10 | 3833 | yes | none | all pass |
| w12 | 4593 | yes | none | all pass |
| done | 4888 | yes | none | all pass |

## Isolation proof for course 1

`lms/tools/demo_proof.py` fingerprints every row of course 1 and its people (25 tables, 323 rows on the local copy: md5 of each
table's rows in id order, then one digest), builds the demo, resets it, and fingerprints again.

| When | Digest |
|---|---|
| Before | `889d035c907c54a982b57f3ef8b89055c50eabc2a71a7c056c03db9ebe2b9f9d` |
| After building Week 6 | `889d035c907c54a982b57f3ef8b89055c50eabc2a71a7c056c03db9ebe2b9f9d` |
| After a reset | `889d035c907c54a982b57f3ef8b89055c50eabc2a71a7c056c03db9ebe2b9f9d` |

The same holds for every stage above, and in the automated test for build → snapshot → clock → other stage → restore.
`ownership.leaks()` (real rows pointing at demo rows, or demo rows pointing at real people or courses) is empty in every case.

## Reset proof

Reset deleted 2456 owned rows (by id) and rebuilt 2457; the counts are identical to the first build (`reset_same_counts: true`;
the environment row itself is kept, hence one fewer deleted). The independent QA pass reloaded Week 6 after its own changes and
got a validation report byte-identical to its starting baseline.

## Automated tests

298 tests pass, including 21 for 2.4 in `lms/tests/test_v24.py`: target counts and all stages; course 1 untouched by build,
reset, stage, clock and snapshot; reset deletes only owned rows; snapshot and clock; switching is admin-only, demo-only,
audited, returns and grants no admin rights; personas cannot sign in or be given a password; the presenter's password change
ends "Return"; demo mail is captured and `demo.example` is refused before SMTP; TA marks are provisional until faculty release,
with a notification; no enrolment across the boundary; demo people absent from Admin › People and search; the Centre's controls
refuse a persona session; TA reflection feedback stays a draft; and the course decisions of December 2026 (quiz auto-submit,
grading window, team split, Friday 23:59 rules, verified-only reminder email).

## Independent QA (§29 journeys 1–7)

A separate agent clicked through every journey as a presenter: 10 PASS, 0 FAIL, 4 PARTIAL
([report](evidence/qa04-independent-report.md)). Fixed after the pass:

| QA defect | Fix |
|---|---|
| 1 Reset password on a persona trapped the presenter (major) | Refused for demo accounts; switching clears any forced change |
| 2 A TA could not save reflection feedback (major) | Allowed as marking; a TA's feedback stays a draft until faculty release it |
| 3 "Return to Demo Centre" nearly invisible (major) | High-contrast underlined link in the banner |
| 4 Reset POSTed from a persona session crashed (major) | The Centre's controls work only from the administrator's own session (403 otherwise) |
| 5 Clock and validation reachable from a persona session | as 4 |
| 6 "By" column showed a date | Shows the TA's name and the time |
| 10 A persona's inbox showed all mail | Only the persona's own mail |
| 17 No notice when reflection feedback is released | The student is notified |

Known, minor and left for later: raw Markdown in assignment descriptions (7); past items in "Coming up" (8); "Since your last
visit" always "Welcome!" for personas (9); the day label after "Advance one day" and due times after "Refresh" (11); validation
shows legitimate changes in red (12); a few out-of-stage items in Week 10 and Completed (13); future weeks drawn as 0% (14); one
duplicated seed task and Olivia's invitation outliving the team deadline (15); the demo course listed in Admin › Courses and
Terms (16); a stale reflection reminder (17); snapshot delete without confirmation.

## Evidence

`docs/demo/evidence/`: 01 Demo Centre · 02 validation report · 03 student (Alex) at Week 6 · 04 Week 6 page · 05 team matrix
(Sofia) · 06 TA grading, Tutorial A · 07 faculty "Provisional marks to approve" · 08 faculty individual analytics (Liam) ·
09 team analytics · 10–11 demo inbox (Olivia; the captured invitation) · 12 demo administrator · 13 presenter's inbox.
