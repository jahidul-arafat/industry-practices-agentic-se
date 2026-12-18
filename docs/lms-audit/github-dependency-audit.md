# GitHub-dependency audit

GitHub is a real subject in this course (Industry Practices in Agentic Software Engineering). Team repositories, issues, pull requests, Copilot and the course container are learning objectives, so they stay. What moved into the LMS is everything ordinary: reading the course, forming and recording teams, asking questions and getting help.

How this was checked:
1. I searched the whole repository and classified 81 places where students are sent to GitHub or the GitHub Pages site.
2. After the changes, I crawled every Learning materials page as a synthetic student and counted the remaining links.

## Result

| | Before | After |
|---|---|---|
| LMS navigation links to GitHub or the Pages site, for students | 1 on every page ("Course website") | 0 (staff see "Public course website") |
| Course content readable inside the LMS | none | 176 pages and files: weeks, figures, journeys, slides, templates, policies, setup scripts |
| Links from student materials to the course repository | 148 | 15 (9 distinct, all justified below) |
| Links to other GitHub sites (account sign-up, Copilot, Git docs, tools) | n/a | 65, all LEARNING-OBJECTIVE or tool documentation |
| Team forming | README table by pull request; teams only in the mentor's notes | LMS Team page (create, invite, accept, ask to join); the README table stays as a PR exercise |
| Questions and help | PR descriptions, a "team channel", mentors in person | LMS Discussions (questions answered by teachers; team-only threads) |

## Classification of what remains

| Link or activity | Class | Why it stays |
|---|---|---|
| Team repository, issues, pull requests, code review (weeks 1–2 experiments, journey) | LEARNING-OBJECTIVE | Doing these is the skill the course teaches |
| GitHub account, Student Developer Pack, Copilot set-up docs (setup guides) | LEARNING-OBJECTIVE | The course's agents run through these accounts |
| `weeks/week-02/stream-b/examples/.github/ISSUE_TEMPLATE/*` (3 links) | LEARNING-OBJECTIVE | Dot-folders are not served; students copy them into their own repo as an exercise |
| `.devcontainer/devcontainer.json`, `docker/Dockerfile`, `docker/docker-compose.yml` (5 links) | LEARNING-OBJECTIVE / INTERNAL | Course container definition, used by "open in container" from a clone |
| The course repository root and `docs` (3 links) | EXTERNAL-REF | Where the Path B setup clones from |
| `lms/README.md` (1 link from the course README) | INTERNAL | Operator documentation for the LMS |
| Weekly reflection and Stream A exercise handed in by pull request (rows 20, 29, 45–60 of the scan) | REQUIRES POLICY DECISION (LMS-053) | The commits count toward the "Git record" part of the individual grade. Moving them to an LMS assignment changes assessment design |

## Changes to course content

The week-01 instruction text needed one change of wording, because the LMS now does the job itself. Five lines changed, one in each of these files:

- `weeks/week-01/stream-b/README.md`: "Form your team" now also says to register it in the LMS on the Team page.
- `weeks/week-01/details.md`: the checklist line now says the team is joined in the LMS.
- `weeks/week-01/stream-b/setup/linux.md`, `macos.md` and `windows.md`: "Still stuck?" now says to post the error as a Question in LMS Discussions, instead of in a team channel.

Nothing in `weeks/week-02` was changed. The week READMEs still link to the GitHub Pages site; the LMS rewrites those links to its own pages when it shows them, so no further edits were needed.

## Repository visibility (recommendation only; nothing was changed)

The course repository and its Pages site are public, by design.
- Graded quizzes and practice sets 2–3 are not in the repository. The only answer keys it contains are synthetic test fixtures in `lms/tests/fixtures`.
- The rendered quiz pages in `docs/quiz` contain practice set 1 only.

Recommendation: if staff notes in `stream-a/session-plan.md` and `stream-b/lab-plan.md` should not be public, move them to the private assessments repository. The LMS already hides them from students.
