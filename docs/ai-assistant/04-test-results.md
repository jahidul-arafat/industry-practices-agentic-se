# Test results (LMS 2.5.0-rc.1)

Local stack, 18 December 2026, synthetic data only (the DEMO-SE301 demo course).

## Live provider test: **LIVE PROVIDER TEST PENDING**

No personal provider key has been connected yet, so **no live request has been made** and no zero-cost result is claimed.
What remains, in order:

1. Jahidul signs in to a local or demo instance **with his own account** (not a demo persona), opens **Assistant › AI
   settings** (`/assistant/settings`), chooses OpenRouter, pastes his own OpenRouter key there (never in a chat), ticks the
   notice and presses **Check key and connect**; then chooses one of the listed free models and saves with "Use my AI" ticked.
   (The instance needs `AI_KEY_KEK`; locally: `export AI_KEY_KEK=…` before `docker compose up`.)
2. The operator runs, inside the app container: `python tools/ai_live_test.py <his username> [a second :free model id]`.
   The script reads the key only from his encrypted connection, checks again that each model is listed at $0 for every
   price item, then sends at most 3 requests per model (6 with a second model) with synthetic data:
   **A** connection and model discovery (no inference), **B** structured summary of two synthetic tasks,
   **C** a course question with one synthetic excerpt, **D** rubric scoring of a synthetic submission;
   **E** repeats B–D on the second model for consistency; **F** compares the key's free-allowance counters
   (`free_model_daily_requests`) before and after and lists the provider-reported `usage.cost` of each request.
3. The results go into this section (the 37.3 table below), and the AI-wording screenshots are added.

| Measurement (§37.3) | Result |
|---|---|
| Provider tested | pending |
| Model tested | pending |
| Authentication method | personal OpenRouter key entered by its owner in the LMS |
| Live requests completed | 0 |
| Input / output tokens | – |
| Provider-reported cost | – |
| Free allowance consumed | – |
| Paid fallback enabled | No (no fallback list; `allow_fallbacks=false`; `max_price` 0) |
| Billing activation required | No |
| Central GPU required | No |
| Central paid subscription required | No |

## Automated tests

326 tests pass (`python -m pytest`), 31 of them new in `lms/tests/test_v25.py`. CI never calls a provider: OpenRouter
is replaced by recorded replies (`tests/fixtures/ai/`), and `AI_OUTBOUND=off` blocks real requests.

| Area (§35) | Covered by |
|---|---|
| Provider configuration | connect lists only verified-free models; key stored encrypted, bound to the owner, shown masked; bad key and missing consent refused; no `AI_KEY_KEK` = nothing saved; disconnect deletes the key; per-user isolation; a paid model cannot be chosen |
| Cost controls | no request on page load; a model gone from the $0 list is never called; `:free` + every price item 0 (routers `-1`, extra priced items and missing prices refused); no fallback list, `allow_fallbacks=false`, `max_price` 0; a reported charge switches AI off; 429 handled with the built-in text; cached answers reused; "Verified $0" only with evidence |
| Academic correctness | engine tasks exclude done work; priority order and rules; staff counts equal the database; TA scoped to the tutorial group; admin summary excludes demo; invented numbers, unknown ids, links and markup dropped |
| AI scoring | criterion bounds, repeated criteria, unknown criteria; total recalculated; nothing saved; uncalibrated models refused; no names or IDs sent; students refused |
| Roles and policy | student, TA, faculty, admin summaries; course switch off; per-assessment "prohibited" left out of the context; another course's AI-off tasks left out; graded quiz attempt blocks AI (backend) |
| SSRF guard | private, loopback, link-local, CGNAT, IPv6 and mapped addresses; http, IP literals, credentials, other hosts, other ports, invalid ports; DNS answers pointing inside; outbound switch; admin endpoint approval (https, public addresses) |

## Rubric calibration (§19.6)

`tools/ai_calibrate.py`: 8 synthetic responses (excellent, good, average, incomplete, irrelevant, ambiguous, partially correct,
formatting problems) to a 20-point, 3-criterion requirements rubric with reference marks, run twice on the institution's
local model (qwen2.5-1.5b-instruct, llama.cpp, CPU). Raw results: `evidence/calibration-qwen2.5-1.5b-2026-12-18.jsonl`.

| Measure | Result | Pass rule |
|---|---|---|
| Valid criterion suggestions | 43 of 48 (5 rejected: marks above the maximum) | – |
| Mean absolute deviation per criterion | **2.43 points** | ≤ 1.5 |
| Irrelevant answer (reference 1/20) | 13/20 and 8/20 | ≤ 20% (4/20) |
| Ambiguous answer (reference 6/20) | 18/20 both runs | – |
| Repeatability (largest difference between runs) | 2 points | ≤ 1 |

**Verdict: unsuitable.** The model gives near-full marks regardless of quality. Grading suggestions are therefore switched
off for it (and for every model not yet calibrated); the page says why (`evidence/08b-…`). `evidence/08a-…` shows the
suggestion it produced before the gate: full marks with generic evidence. The existing "AI Assessment" of written quiz
answers is unchanged (it was benchmarked separately in 2.0).

## Independent QA

A separate agent checked 45 requirements (cost controls, SSRF guard, key handling, per-user isolation, role scoping, output
handling, UX): 31 PASS, 10 PARTIAL, 4 FAIL ([report](evidence/qa05-independent-report.md)). All 17 defects were fixed
and have regression tests:

| Defect | Fix |
|---|---|
| D1 provider-echoed key could reach the settings page | every provider error is passed through `vault.redact` |
| D2 teammates' names in peer-feedback task titles | every name of a person in the user's courses is replaced by "a classmate" before sending |
| D3 per-assessment "prohibited" not enforced | such assessments are left out of AI context |
| D4 another course's AI-off setting bypassed | each task's own course policy is applied |
| D5 repeated criterion inflated the total | one suggestion per criterion; total capped per criterion |
| D6 one student's analytics sent without the restricted-data rule | individual-student explanations need the course's outside-provider switch |
| D7 TA counts course-wide | scripts and reflections filtered to the TA's group |
| D8 overall feedback not validated | validated like every other field |
| D9 link check too narrow | schemes, bare domains, markdown links and `//` refused; stored links must be local |
| D10 other ports and cross-host redirects | port 443 only; redirects only to the same host |
| D11 invalid port gave HTTP 500 | refused with a message |
| D12 timeout per read | one deadline for the whole request |
| D13 repeated rubric jobs | one queued request per submission |
| D14 TA saw an Explain button that refused | shown to faculty only |
| D15 admin summary showed a course summary | admin dashboard opens the administrative summary |
| D16 "how much time" answered with a list; overdue items in "today" | intent order fixed; "today/this week" are upcoming only |
| D17 non-object provider reply could crash | defensive parsing |

## Demo scenarios (§33) on DEMO-SE301

| Scenario | Result |
|---|---|
| Demo 01 student summary | built-in: PASS (`evidence/02-…`); AI wording: pending the live test |
| Demo 02 faculty summary | PASS, counts equal the database (`evidence/07-…`); TA: `evidence/06-…` |
| Demo 03 AI-assisted grading | runs end to end; refused for the uncalibrated local model by design (`evidence/08a/08b`) |
| Demo 04 analytics explanation | built-in: PASS (`evidence/09-…`); AI wording: pending the live test |
| Demo 05 AI-disabled experience | PASS: everything works with no provider (`evidence/01–05, 09`) |
