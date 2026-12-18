# LLD: courses, terms and settings

**Modules**: `courses.py`, `settings.py` (course settings with defaults), `policy.py` (cached reads), `routes/admin_courses.py`,
`routes/course_settings.py`, `rollover.py`, `sync.py` (course content from the repository).
**Tables**: `terms`, `courses` (JSON `settings`), `course_members`, `settings` (site-wide).

**Course settings** (per course, JSON with code defaults): weights, semester, weeks and titles, team rules, features, reminders,
reflection due rule, attempt rules, AI policy (`course_ai` for the institution's model, `ai_assistant` for personal AI).

**Terms**: `phase()` = upcoming, current or past; `grading_until` (LMS-042). Week dates derive from the term start; rules such
as "Week 1, Friday 23:59" become dates only when the term has a start date.

**Flows**: admin creates a term and a course offering → staff enrol → content sync (`sync.py`) imports week pages, the default
reflection, charter and problem ranking templates → students join with a code or by enrolment.

**Failures**: a course without a term start date shows no week-based deadlines (the admin summary flags it); demo and real
courses never mix (enrolment refuses across the boundary).
