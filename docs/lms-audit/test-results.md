# Test results (LMS 2.1.0-rc.1, 18 Dec 2026)

## Automated tests

The suite runs in the test container: `docker compose --profile test build -q test && docker compose --profile test run --rm test python -m pytest -q` from `lms/`.

| | Before the audit (2.0.2) | After (2.1.0-rc.1) |
|---|---|---|
| Tests | 152 | 205 |
| Passed | 152 | 205 |
| Failed | 0 | 0 |
| Skipped / not run | 0 | 0 |

53 tests are new: 27 in `tests/test_v21.py` and 26 in `tests/test_materials.py` (some parametrised). They cover voiding and attempts (10), join codes, course isolation and roles (4), answer key and reseal, teams (3), discussions (2), navigation, course dates and the course editor, the QA findings, learning materials, path safety, link rewriting and scripts served as text. I ran the suite three times in a row with no failures. One test was order-dependent; the cause was the order of quizzes in the grade list, and the test was fixed.

Four existing tests were changed. Each now describes a deliberate behaviour change:

- `test_auth`: a teacher now removes a student from the course instead of deactivating the whole account (LMS-009, LMS-016).
- `test_v12` (2 tests): course dates now come from the term (LMS-003).
- `test_v20`: the team list is no longer edited in Course setup (LMS-051).
- `test_materials` (1 assertion): scripts are now served by the LMS instead of linking to GitHub (LMS-052).

No test was disabled.

## Migration

Migration `0006` adds only tables and nullable columns. It ran on the local copy of the database, which holds synthetic data with existing voided attempts, and it filled `void_prev_status` for them. It also runs on every test run, because conftest builds the database through all the migrations. The downgrade was not run.

## Browser checks (Chromium, local stack at 127.0.0.1:8110, synthetic accounts)

| Role | Flows | Desktop | 375 px |
|---|---|---|---|
| Student (walk1, walk2, walk3) | Home "To do next", Materials (week 1 page, journey page), create a team, invite, accept, ask a question, see a voided attempt, start again | ✓ | ✓ every student page: scrollWidth = 375 |
| Faculty (rina) | Dashboard "Needs your attention", answer the question, void from the quiz attempt list (reason + confirm), undo, Teams, Course setup | ✓ | ✓ every teacher page = 375 |
| Admin only (audit.admin) | No join form; POST join → 403; admin menu; /admin/course → the course editor | HTTP | — |
| Multi-role (localadmin = admin + faculty + student; tanvir = TA + student) | Portal switcher; join form only where allowed; TA void refused by default | HTTP | — |

Crawl as a student: 176 materials pages and files. Non-200 responses were 4, all teacher-only notes, which now show as text instead of links. Links to the course repository dropped from 148 to 15, and all 15 are justified (see github-dependency-audit.md).

## Independent QA (fresh agent, did not see my conclusions)

The QA agent read the code and drove the running app over HTTP and in the browser, as student, TA, faculty, admin and multi-role users.

**Verdicts on the seven issues:**
- Independently verified: 4 (join codes) and 6 (teams and discussions).
- Partially resolved: 1, 2, 3, 5 and 7.

**New defects:** 10 in total, D1 to D10.
- D1 (P1): undoing a void after the student made a new attempt exceeded the attempt limit.
- D2 to D5 (P2): the class median differed between teacher and student views; read-only courses still showed action forms; journey pages showed the public site's navigation; TAs saw actions they cannot use.
- D6 to D10 (P3): smaller issues.

All 10 were fixed afterwards and are recorded as LMS-058 to LMS-069. Regression tests cover D1, D2, D3 and D4 (the journey pages). I re-checked the journey page and every student page at 375 px in the browser after the fixes. The QA agent's release opinion was CONDITIONALLY READY, provided D1 and D2 were fixed, then staging validation. Both are now fixed.

## Not executed

- Firefox and WebKit.
- 768 px and the other tablet or desktop widths in the brief.
- An automated accessibility scan.
- Load tests.
- Email delivery.
- Redis-backed cache isolation (LMS-013), because the tests run without Redis; it was code-reviewed only.
- Anything on the production server, which still runs 2.0.2.
