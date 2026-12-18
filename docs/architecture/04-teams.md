# LLD: teams, the matrix and invitations

**Modules**: `teams.py` (rules, matrix, seats, invitations, feasibility), `invitations.py` (e-mail copy), `routes/community.py`,
`static/teams.js`, `workspace.py` (tasks, meetings).
**Tables**: `course_members.team`, `team_invites`, `team_tasks`, `meetings`, `form_responses` (charter, problem ranking).

**Rules** (course setting `team_rules`): mode (open seats, invite, teacher), minimum and maximum size (code default 1–6;
course 1 uses 4–5, with a team of 3 proposed only when the numbers do not divide), names hidden until joining, deadline (or a rule such as Week 1 Friday 23:59), locked teams.

**Flows**: join a free seat (row-locked, so two students cannot take the last place) · create a team · invite a classmate →
notification + e-mail (demo: captured in the inbox) → accept or decline → the matrix updates · teacher assigns or places the rest.

**Failures**: a full or locked team refuses; invitations lapse after 7 days or at the deadline; an e-mail failure never
cancels the invitation (resend is offered).
