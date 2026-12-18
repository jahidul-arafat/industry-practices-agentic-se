# Acceptance test results (LMS 2.2.0-rc.1, 18 Dec 2026)

**Environment:** a local Docker stack (PostgreSQL 17, the same image layout as production) with synthetic accounts only. No real course data was touched, the server was not touched, and no real email was sent: the mailer has a test sink and the email allowlist.

## Automated tests

Command (from `lms/`):

```
docker compose --profile test run --rm -e DATABASE_URL=…/lms_test_lead test python -m pytest -q
```

| | 2.1.0-rc.1 | 2.2.0-rc.1 |
|---|---|---|
| Tests | 205 | **246** |
| Passed | 205 | **246** |
| Failed | 0 | 0 |

**41 new tests:**
- `test_v22.py` (23, including the 3 Scenario F configurations)
- `test_analytics.py` (11)
- `test_workspace.py` (7)

**Existing tests changed:**
- `test_v21::test_team_limits_lock_and_teacher_override` now sets invitation mode explicitly, because the new default is open mode.
- `test_analytics` checks "complete" as min–max, the same rule as the Teams page.

The suite was run on its own database name. Two runs on one name drop each other's database (`conftest` recreates it); this is noted for anyone running tests in parallel.

## The brief's scenarios

| Scenario | How it was run | Result |
|---|---|---|
| **A: Week 1 without unnecessary GitHub** | Browser at 375 px as walk3 (synthetic). | Passed. All steps ran in the LMS with no GitHub visit: Home ("Your next activity: Join a team") → Team (seat matrix, choose a place, **Confirm and join team**) → team overview → Meetings (schedule, then minutes with attendance and an action item) → Tasks (the action item appeared) → Reflections (Week 1 weekly reflection: typed, autosaved "Saved 08:10", reloaded with the text kept, submitted) → Week 1 page ("3 of 5 done", ticks updated) → Team charter (filled and signed in the LMS) → Feedback (peer form, over HTTP). Git work (setup check, first PR, experiments) stays on GitHub as course content. |
| **B: large class** | 200 students and 50 teams of 4, joined by 200 parallel threads against PostgreSQL (`test_scenario_b_…`). | Passed. All 200 placed; every team exactly 4; no duplicates; no team over capacity; teacher counts exact (200 / 0 / 50 complete / 0 below the minimum); 252–268 lost races retried correctly; 1.7 s. |
| **C: concurrent selection** | Two threads released by a barrier on the last place, 25 rounds (`test_scenario_c_…`). Independent QA also raced 4 HTTP requests (2 students × 2 tabs) for 5 rounds. | Passed. Exactly one success per round; the other student got "Sorry, "Team 01" is full… Teams with free places now: …"; the team ended with exactly 4. |
| **D: recurring weekly reflection** | Weekly reflection created from the course's own template for weeks 1–n; draft, leave, return, submit; teacher completion view, feedback, release; student sees the feedback (`test_weekly_reflection_…`, browser). | Passed. Feedback stays private until released. A teacher can also create a recurring reflection (`test_teacher_sets_up_a_recurring_reflection`). |
| **E: analytics** | Analytics Team formation view (desktop): occupancy matrix 4 teams, "students without a team"; Reflections view (375 px): Week 1 "1 of 10 submitted, 10%, not started 9"; table alternative, CSV (`test_analytics.py`). | Passed. Figures match the records in tests ("2 of 3", occupancy, missing lists) and in the browser (1 submission made, 1 shown). |
| **F: course flexibility** | Three configurations in `test_scenario_f_…`: quiz-based (no teams, reflections or discussions), reflection-based (no teams or assignments), team project without GitHub. Feature switches off for teams and reflections in `test_features_off_…`. | Passed. Menus and pages for switched-off features disappear (404); records are kept; the remaining features work. |

## Layout (desktop and 375 px)

`document.documentElement.scrollWidth` was checked against the viewport.

**Student pages at 375 px:**
- Home, Team (matrix), team overview, Members, Tasks
- Meetings, meeting page (after the fix below)
- Reflections list, reflection form, charter
- Week 1 page, Feedback

**Teacher pages at 375 px:**
- Dashboard, Teams, Course setup
- Reflections review, Feedback form detail, Meetings summary
- Analytics (Reflections view)

Every one of them came out at exactly 375. The independent QA pass checked 16 pages at 1280 px and 375 px with the same result.

**Fixed during testing:** the meeting page was 428 px wide on phones. A fieldset's default min-content width caused it; the global CSS now sets `fieldset{min-width:0}`.

## Independent QA (a fresh agent, given the requirements rather than our conclusions)

**First pass: NOT READY.** Thirteen defects were found:
- five P1:
  - D1: a student could delete a teacher's empty team by joining and leaving
  - D3: locked teams could be joined through an invitation or request
  - D4: autosave changed a submitted reflection
  - D5: the charter had no signatures, while the homework requires them
  - D6: switched-off features still accepted actions
- five P2: D2, D7, D8, D10, and engine wording
- four P3: D9, D11–D13

All were fixed, each with a regression test (`test_qa_d1…d13` in `test_v22.py`, plus the analytics CSV test). The QA agent then re-verified them on the running stack; see "Re-verification" in the final report.

**Not tested:**
- Firefox or WebKit (Chromium only).
- 768 px.
- An automated accessibility scan.
- A multi-process HTTP load test (Scenario B drives the same function the route calls, in parallel).
- Email delivery (test sink only).
- Anything on the production server.
