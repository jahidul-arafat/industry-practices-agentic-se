# LMS 2.3.0-rc.1: executive summary and release readiness (Master Prompt 03)

**Status:** release candidate, published to Docker Hub as `jahidularafat/agentic-se-lms:2.3.0-rc.1`, **not deployed**. Deploying
needs Jahidul's yes and, because migration 0008 changes the database, a test on a copy of the live database first.
It includes 2.2.2-rc.1 (the new sign-in page).

## What the owner saw, and why

Signed in as a student he could not find the Team Selection Matrix. The click-through audit (synthetic accounts, a course that
copies the live course's team set-up) found the cause: the matrix was on the team page only **until the student was in a team**.
On the live course he had created "Team 2", so from then on the page showed only his team. Inviting a classmate was also
effectively impossible there: the list leaves out staff preview records, and the live course's only other student is one.

## What 2.3 changes

| Area | Now |
|---|---|
| Team formation | Home card "Project team required" (teams with free places, free places, deadline) with Choose a team / Create a team; one matrix for every entry point, kept visible (read-only, your place marked) once you are in a team; search, free-only filter, pending invitations per team; every state explained (no teams, not open, closed, teacher-assigned) |
| Invitations | Search classmates by name (no addresses, no IDs), statuses, confirmation with a message, review page `/invite/{id}` (opening it changes nothing), explicit Accept/Decline, expiry, cancel, answers visible to the inviter, notifications both ways |
| Invitation email | Queued after the invitation is saved; "<Inviter> via Orangebd LMS" from the LMS account; states queued / sent / failed / skipped (never "delivered"); resend of the same invitation; failures never touch the invitation; Reply-To only if the inviter opts in |
| Analytics | Faculty: scope first (Course / Individual student / Team / Assessment); any student, with or without a team; eight categories; one view at a time; CSV. Students: "My progress", one view from a dropdown, own released results only |
| Home pages | Student: greeting, next activity, team card, Coming up (14 days, all courses), Since your last visit. Faculty: Requires attention with reasons and buttons, Next 7 days, Quick actions. Admin: lands on Academic operations (alerts, institution overview, quick actions, recent activity) |
| Everyone | Notification centre (read never completes work), personal timeline, guided tour per role (resumable, replayable, keyboard, reduced motion), Ctrl/Cmd+K search limited to what you may open |
| Sign-in | 2.2.2: frosted panel lower left, floating labels, banner flush at the top, author footer; the map in measured free space |

## Verification in numbers

| Measure | Result |
|---|---|
| Features in the verification matrix | 22 core + 9 regression groups ([csv](feature-verification-matrix.csv)) |
| Earlier "done" features that **failed** the click-through before 2.3 | **3 of 13** (team matrix once in a team; student analytics; admin home not reached), and **5 more partial** (team creation hidden, invitations unusable on the live course, student and faculty homes, login map placement) |
| Missing features found | 9 (classmate search, invitation email, individual analytics, three tours, notification centre, timeline, search) |
| Earlier features failing the independent click-through **after** 2.3 | **0 of 26** (1 not applicable: every quiz locked in the synthetic course) |
| Independent QA defects | 2 major, 10 minor, 0 blockers: all major and 8 minor fixed; 1 local-only, 1 not reproduced |
| Reported defects LMS-V3-001…016 | 15 fixed, 1 partly (014 visual: dark mode is the owner's decision) |
| Automated tests | 274 passed |
| Browser checks | 12 acceptance tests; login at 9 sizes and 6 sizes × reduced motion; 33 evidence screenshots |

## Release readiness

| Check | State |
|---|---|
| Tests | 274 passed |
| Independent QA | done; fixes re-tested |
| Database | migration 0008: adds columns to team_invites and users, one table (tour_progress); no data changed |
| Privacy | students never see a classmate's address or ID (pages, search, email unless the inviter opts in to Reply-To) |
| Email | live server has no mail allow list: after a deploy, invitations email students' registered addresses (the requested feature); live smoke tests must use synthetic accounts with the test inbox |
| Open decisions | dark mode, invitation place-holding, Reply-To default, names on the matrix ([remaining issues](remaining-issues.md)) |
| Deploy | not done; needs Jahidul's yes and the DB-copy test |

Files: [issue register](issue-register.csv) · [feature verification matrix](feature-verification-matrix.csv) ·
[acceptance tests](acceptance-test-results.md) · [metric definitions](analytics-metric-definitions.md) ·
[remaining issues](remaining-issues.md) · [evidence](evidence/)
