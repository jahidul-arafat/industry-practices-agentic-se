# LLD: quizzes, attempts and voiding

**Modules**: `quizfmt.py` (format, validation, deterministic marking), `logic.py` (states, attempts, voiding, the time limit),
`routes/student.py`, `routes/teacher.py`, `authoring.py`, `static/quiz.js`.
**Tables**: `quizzes` (content JSON), `attempts` (snapshot, draft, status), `answers`, `attempt_grants`.

**States**: not open → open → closed or locked; graded quizzes from the private assessments folder only; practice sets public.

**Attempt flow**: start (snapshot of the quiz, seeded shuffling) → answers autosaved by `quiz.js` (`/attempt/{id}/save`) →
submit → `quizfmt.grade` (deterministic) → written answers wait for a teacher or the AI Assessment (draft or final mode).
**Time limit (LMS-019)**: when it runs out the page submits; the server accepts up to 30 s late, after that only the saved
answers count; a worker sweep finalises abandoned attempts.

**Voiding**: a teacher voids an attempt with a reason; it is kept for the record, leaves the grade, and (by default) does not
use up an attempt; it can be restored.

**Failures**: two submits at once are serialised with a row lock; a closed quiz refuses a late start; AI help is blocked
while a graded attempt is open.
