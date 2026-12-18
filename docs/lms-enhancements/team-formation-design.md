# Team formation: design and concurrency results

## What students see

/student/team (menu: **Team**), when the student is not in a team:
- **Rules:** the state ("Open: choose a free place in a team"), the team size, the deadline (course time), and the student's own status ("not in a team yet").
- **The matrix:** one row per team, one box per place, up to the maximum size.
  - Free places are green boxes with **+**. Taken places are grey with **●**. Locked places are hatched. The student's chosen place is navy with **✓**.
  - Every box has a text label for screen readers, for example "Team 02, place 3, free". Colour is never the only signal.
  - "Show only teams with free places" hides full and locked rows.
- **Choosing and confirming:** choosing a free place shows "Selected team: Team 02 · 3 free places", and **Confirm and join team** sends it.
- **Live updates:** the page refreshes seat states from /student/team/matrix.json every 8 s while it is visible. The server re-checks everything on Confirm.
- **Privacy:** taken places are anonymous unless the teacher turns on "Show who is in each team". Teammates always see each other.
- **After joining:** the same page becomes the team's overview, with members and roles, the next meeting, open tasks, team documents and the repository link, plus the team menu (Members · Tasks · Meetings · Documents and reflections · Feedback · Discussion).
- **Leaving:** a student can leave only while formation is open, after ticking a confirmation box.

Steps for a student: **Team → choose a place → Confirm and join team** (3). Before 2.2 the team was registered by pull request in the team repository README, and the teacher typed teams into the LMS by hand.

## What teachers set (Teams page)

- **Mode:**
  - **Open** (default, as the brief recommends for this course): students pick a free place.
  - **Invitation:** students create teams and invite or ask to join.
  - **Teachers assign:** students cannot change anything.
- **Team rules:**
  - Smallest and largest team. The course says 4–5 (docs/course-overview.md); the teacher enters it, the LMS does not assume it.
  - Opening time and deadline.
  - Whether students may start a new team, and whether they may invite classmates.
  - Name visibility.
  - Team roles students can pick, for example the course's five starting roles.
  - Lock all teams, or lock one team.
- **Create N empty teams:** "Team 01…" pre-filled with the smallest count that fits everyone.
- **Place unassigned students:** puts the students without a team into the teams with the most free places. It never goes over the maximum, never uses locked teams, and reports anyone left over. This is the hybrid mode.
- **Feasibility:** a check runs whenever the page loads. "10 students cannot all be placed in teams of 4–4 … options: …" is shown as a warning. The LMS never changes the sizes itself.
- **Overview:** students, in a team, without a team (with a link to the list), complete teams, below the minimum (link), and empty teams.
- **Remind:** sends a reminder to the students without a team (in the LMS, and by email if email is set up). Each student gets at most one per day from this button.
- **Assign or move:** works even when formation is closed or locked, so the teacher can handle exceptions.

## How allocation stays correct

All team changes go through one function per action in `lms/app/teams.py`: join, create, invite, answer, leave, assign and place.

1. **Lock first.** Each change begins with `SELECT … FROM courses WHERE id = :course FOR UPDATE`. Changes in one course therefore queue one at a time, while other courses are not blocked. At the scale here (one course, about 200 students) the wait is milliseconds. Scenario B measured 200 joins in 1.7 s of test time, including 268 retries.
2. **Re-check after the lock.** The function re-reads the student's membership, the team list, the lock state and the member count. Only then does it set `course_members.team`. The page's view of free places is never trusted.
3. **Idempotent.** Joining the team you are already in succeeds without a change ("You are already in …"). A second confirm from a double-click or another tab is therefore harmless.
4. **One team per student.** The team is a single column on the student's course membership (`course_members.team`). A student cannot be in two teams; joining a second team is refused with "Leave it first."
5. **A clear loss.** When a team fills up between choosing and confirming, the student is told why ("Sorry, "Team 02" is full: its last place was just taken") and shown the teams that still have places, with the free counts.
6. **Rules on the server.** The deadline, opening time, mode and locks are all checked after the lock. When formation closes, any open invitations expire.
7. **No reservations.** There are no "held" places. A confirm is immediate and atomic, so nothing has to expire, and a lost connection leaves either a full membership or none. Reloading the page shows which.

The team's identity is still the team name stored on each membership. This is the same value assignments and announcements already target, so no existing record changed.

## Concurrency test results

These are real parallel tests against PostgreSQL 17, in `lms/tests/test_v22.py`. Each simulated student runs in its own thread with its own database connection and calls the same function the web route uses. In Scenario C, a barrier releases both racing threads at the same instant.

| Scenario | Set-up | Result |
|---|---|---|
| **B: large class** | 200 students, 50 empty teams of exactly 4. All 200 start at once; each tries random teams until one accepts. | 200 of 200 placed. All 50 teams have exactly 4. No team over capacity, no student in two teams, nobody unassigned. The teacher overview reports 200 assigned, 0 unassigned, 50 complete, 0 incomplete. 268 joins lost a race and retried another team (varies per run: 252, 268). Time 1.7 s. |
| **C: last place** | One team with 3 of 4 places taken; two students confirm the last place at the same instant. Repeated 25 times. | Every round: exactly one success. The other student gets "Sorry, "Team 01" is full: its last place was just taken…". The team ends with exactly 4. |
| Double confirm / two tabs | The same student confirms Team 01 and Team 02 at the same instant. | One membership. The other request is refused: "already in team …". |
| Double click | The same team, twice. | One membership; the second reply is "already in". |
| Full / locked / deadline | HTTP tests | Refused, each with its reason and the alternatives. |

**Not tested:** a true multi-process load test over HTTP, for example 200 browsers. The tests drive the business function directly in parallel. The HTTP route is a thin wrapper around it with one commit, and its single-request behaviour is covered separately.

## Gaps the course does not settle

- **Team size:** the course says 4–5, but the LMS does not enforce it until a teacher sets it.
- **Exceptions and deadline:** what happens to students left over at the deadline? The options are "Place unassigned students" or by hand.
- **Teams of 3:** whether a team of 3 is allowed when the numbers do not divide.
- **Names in the matrix:** whether team members' names should be visible to the class. The default is no.
