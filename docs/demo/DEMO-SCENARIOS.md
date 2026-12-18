# Demo scenarios and presentation scripts

Every scenario uses the real pages and the real rules; nothing is a slide. Start each from the Demo Centre (`/admin/demo`).

## Guided demonstration (19 steps, in the Centre)

Each step switches to the persona and opens the page; the banner shows "Next: …".

| # | Persona | Page | What to show |
|---|---|---|---|
| 1 | Ava Rahman | Home | First sign-in: the welcome dialog and guided tour |
| 2 | Alex Morgan | Home | Next activity, Coming up, Since your last visit |
| 3 | Alex Morgan | Week 6 | Objectives, materials, the week's quiz, what is still to do |
| 4 | Sofia Ahmed | Team matrix | Free, taken and locked places; choose and confirm |
| 5 | Noah Williams | Invite classmates | Team 02 and its invitations; invite another classmate |
| 6 | Olivia Hassan | Notifications | Review the invitation (also in the demo inbox) and accept |
| 7 | Alex Morgan | Team meetings | Minutes, decisions, action items, the next sprint review |
| 8 | Alex Morgan | Reflections | Finish and submit the Week 6 draft |
| 9 | Emma Chen | Assignments | Submit Assignment 03 early; open graded work with feedback |
| 10 | Ethan Lee | Week 6 | His submitted Quiz 03 attempt |
| 11 | Sarah Ahmed (TA) | Grading | Her tutorial group; save a provisional mark |
| 12 | Dr Amelia Rahman | Grading | Provisional marks to approve → approve and release |
| 13 | Dr Amelia Rahman | Analytics, Individual student | Any student, with or without a team |
| 14 | Dr Amelia Rahman | Analytics, Team | Formation and progress per team |
| 15 | Dr Amelia Rahman | Analytics, Course | One view at a time |
| 16 | Morgan Ellis | Demo administration | Enrolments, staff, groups, course information |
| 17 | Alex Morgan | Summarise my day | Built-in priorities, deadlines, estimates and reasons (2.5, no AI) |
| 18 | Alex Morgan | Assistant | Ask in English or Bengali; personal AI is optional |
| 19 | Dr Amelia Rahman | Faculty summary | Marking, approvals, reflections, teams, quizzes opening |

## Featured scenarios (one click each)

New student onboarding (Ava) · Student without a team (Sofia) · Student receiving an invitation (Olivia) · Student needing
support (Liam) · Faculty grading submissions · Teaching assistant reviewing work · Individual student analytics · Team
formation matrix (Noah) · Quiz attempt management · Reflection and feedback (Alex) · 2.5 assistant (Master Prompt 05 §33): student summary,
faculty summary, grading suggestion, analytics explanation, and the experience without any AI provider.

## Where things are (Week 6)

| Looking for | Where |
|---|---|
| A team with free places | Team 02 (2 of 4), Team 04, 07, 10, 15 (3 of 4); Team 06 is locked |
| A pending invitation | Olivia Hassan (from Noah, Team 02); one student has two (Team 04, Team 07) |
| An assignment waiting for marking | Assignment 02: about a third not marked, a third provisional (TA), a third released |
| A quiz attempt to void | Ethan Lee, Quiz 03 (Students → Ethan Lee → Quiz attempts → Void…); after voiding he may try again |
| An attempt in progress | Olivia Hassan, Quiz 03 |
| Meaningful individual analytics | Emma Chen (strong), Liam Patel (missing work), Alex Morgan (typical) |
| Overdue peer feedback | "Early team check-in" (closed); "Mid-semester peer feedback" is open |
| Demo emails | Demo inbox (banner or Centre): Olivia's invitation, Emma's feedback notice; new invitations land here |

## Journeys (Master Prompt 04, §29)

1. **Student → TA → faculty → student**: a Tutorial A student submits Assignment 03; Sarah Ahmed saves a provisional mark
   (the student sees nothing); Dr Rahman approves and releases; the student sees mark, feedback and a notification;
   analytics update.
2. **Team invitation**: Noah invites Sofia; the email is captured in the demo inbox; Sofia accepts; the matrix and faculty
   pages update.
3. **Quiz attempt management**: void Ethan's Quiz 03 attempt with a reason; it no longer counts; he takes a new attempt.
4. **Reflection lifecycle**: Alex edits his draft, leaves, returns (draft kept), submits; a TA gives feedback; Alex reads it.
5. **Persistence**: everything above survives sign-out, a browser restart and an application restart.
6. **Reset**: load Week 6 again: the original counts come back; real courses are untouched.
7. **Stages**: Week 1 (teams forming, nothing graded), 3, 6, 10, 12 and Completed (all marks released, course read-only).

## 15-minute script

| Min | Role | Show |
|---|---|---|
| 0–1 | Admin | Demo Centre: populated course, 60 students, staff |
| 1–2 | Student (Ava) | First sign-in and guided tour |
| 2–3 | Student (Alex) | Home: next action |
| 3–4 | Student (Alex) | Week 6 learning page |
| 4–5 | Student (Sofia) | Team matrix |
| 5–6 | Student (Noah) | Invitation and the demo inbox |
| 6–7 | Student (Olivia) | Accept the invitation |
| 7–8 | Student (Emma/Alex) | Assignment and reflection submission |
| 8–9 | TA (Sarah) | Provisional marking |
| 9–10 | Faculty (Dr Rahman) | Approve and release feedback |
| 10–11 | Student | Grade and feedback, notification |
| 11–12 | Faculty | Void Ethan's attempt |
| 12–13 | Faculty | Individual student analytics |
| 13–14 | Faculty | Team and course analytics |
| 14–15 | Admin | Stage switching and reset |

## 30-minute version

The 15-minute script, plus: My progress (one view at a time), Timeline, Notifications and Search (Ctrl/Cmd+K); peer
feedback and team meetings; the demo administrator page; a snapshot saved before and restored after; the demo clock
("advance one week") to show deadlines passing; and the validation report.
