# QA05: LMS 2.5.0-rc.1 "LMS assistant": independent security and QA review (18 Dec 2026)

Scope: app/assist/*, app/routes/assist.py, app/templates/assist/*, hooks. Local only, with synthetic and demo data. No external provider was contacted: the browser contacted only 127.0.0.1:8110, and the probes stubbed netguard.request and the socket layer.
Evidence sources:
- `tests/test_v25.py` (22 passed).
- Throwaway probes `/private/tmp/claude-501/s/138988828632/scratchpad/qa05/test_qa05.py` and `test_qa05b.py`, run in the test container. Output is in `probe1.txt` and `probe2.txt`.
- Playwright run `ui1.py` against http://127.0.0.1:8110 as the admin, Alex Morgan, Dr Amelia Rahman and Sarah Ahmed. Output is in `ui1.txt`, screenshots in `shots/`.
No repository file was edited.

## Checks

| # | Area | Check | Result | Evidence |
|---|---|---|---|---|
| 1 | Cost | Strict zero-cost mode is on by default and cannot be switched off | PASS | assist.py:360 forces `c.strict=True`. There is no toggle in the UI. gateway.py:130 runs the zero_cost preflight on every request. |
| 2 | Cost | Only models whose id ends in `:free` and whose price items are all exactly 0 are offered or called | PASS | providers.py:78-96 and connect filters `m['zero']` (assist.py:324). The probe ran 16 pricing cases (probe1). |
| 3 | Cost | Unknown or missing price, "-1", overrides, nonzero web_search, NaN and nested price items are refused | PASS | probe1 `priced_zero`: minus1, missing completion, web_search, overrides (dict and list), NaN, None, empty and nested all return False. |
| 4 | Cost | No paid fallback (no `models` list, `allow_fallbacks` false, `max_price` 0, the reply model is checked) | PASS | providers.py:116-127. test_v25 `test_ai_summary_only_on_click...` asserts the request body. |
| 5 | Cost | A reported cost above 0 switches the connection off | PASS | gateway.py:151-163. test_v25 `test_reported_charge_switches_ai_off`. |
| 6 | Cost | No AI request on page load (dashboards, summary/settings/chat GET) | PASS | No GET handler calls G.run (grep). test_v25 asserts `net.inference()==[]` after GETs. |
| 7 | Cost | Cache keyed by user, course, feature and data version | PASS | gateway.py:111-116. The version covers context, request, language, model and prompt version. |
| 8 | Cost | Duplicate and in-flight guard | PARTIAL | gateway.py:117-120 is per-process and check-then-set (sync handlers run in a threadpool). Rubric POST queues one job per click: 3 clicks gave 3 jobs (probe2). See D13. |
| 9 | Cost | Quota errors (402/429) fall back to the built-in answer | PASS | providers.py:36 and gateway.py:144-150. test_v25 `test_quota_exhausted_keeps_builtin`. |
| 10 | Cost | Usage page never claims "$0" without evidence | PASS | usage.html counts only `verified_zero`. test_v25 `test_usage_page_never_claims_unverified_zero`. Live page shows "Verified $0 charge: 0 requests". |
| 11 | SSRF | https only; IP literals and credentials in the URL refused; decimal, hex and octal IPs | PASS | probe1 check_url. `https://2130706433/`, `0x7f000001`, `017700000001`, `127.1` and `localhost.` are all refused by the DNS step (probe2 resolve). Live admin form refuses http, 127.0.0.1, localhost and userinfo. |
| 12 | SSRF | Host allow-list (case, trailing dot, IDN or fullwidth, `#@` and `\@` tricks) | PASS | probe1. Uppercase and trailing-dot spellings of an allowed host are normalised. All other hosts are refused. |
| 13 | SSRF | Every resolved address must be public (IPv4/IPv6, IPv4-mapped, 6to4, NAT64, Teredo, CGNAT, 169.254.169.254, 0.0.0.0, ::, multicast, site-local) | PASS | probe1 `public`: all 23 private or special cases are False. |
| 14 | SSRF | Connection pinned to the checked IP (no second lookup); TLS verified against the host name | PASS | probe1: `connect()` went to ('104.18.2.3',443) with 0 getaddrinfo calls; verify_mode=CERT_REQUIRED; check_hostname=True. netguard.py:73-80. |
| 15 | SSRF | Each redirect re-validated, at most 3 | PARTIAL | Scheme, host, IP and userinfo are re-checked. The chain stops after 3 redirects (4 requests). Ports are not restricted: a 307 to `https://openrouter.ai:8443/` is followed and resends the Authorization header and body (probe1). See D10. |
| 16 | SSRF | Timeouts and response size cap (also for chunked responses) | PARTIAL | The size cap works (`read(max+1)`, probe1). The timeout applies to each socket operation, not to the whole request, so a slow trickle can hold the request open. See D12. |
| 17 | SSRF | Admin endpoint approval uses the same rules | PARTIAL | Uses check_url and resolve. A port over 65535 gives HTTP 500, reproduced live. A trailing-dot host is refused with a misleading message. Any port is accepted. See D11. |
| 18 | Keys | Encrypted with Fernet (AI_KEY_KEK) and bound to the owner's user id | PASS | vault.py:30-46. test_v25 `test_keys_are_per_user`. |
| 19 | Keys | Key never logged, echoed or rendered (audit, AIUsage, errors, flashes) | **FAIL** | Audit, usage and the generate path are clean (gen echo gives `[key removed]`). **Test connection** stores and flashes the provider error unredacted: probe1 `TEST echo: settings page has key True; last_error '401 Invalid API key sk-test-key-1234'`. See D1. |
| 20 | Keys | Key removed on disconnect | PASS | assist.py:396-404. test_v25. |
| 21 | Keys | Without AI_KEY_KEK nothing can be saved, and the settings page says so | PASS | test_v25 `test_no_kek_no_key_storage`. The live server has a KEK set, so the form is shown with its consent notice. |
| 22 | Isolation | Connection, cache, messages, usage and plan are per user | PASS | All queries filter on `user_id`. probe2: Emma does not see Alex's chat. vault refuses another user's id. |
| 23 | Isolation | A student cannot reach `/assistant/explain`, ai-rubric, `/teacher/ai-policy` POST or `/admin/ai-endpoints` | PASS | probe1: all return 403 (GET and POST). Live: explain GET 405, policy 403, endpoints 403. |
| 24 | Isolation | A TA's summary is scoped to their tutorial group | PARTIAL | Submissions are filtered by group (Tutorial A: 7 of 20). Reflections (197) and quiz scripts are course-wide for every TA (probe1, live Sarah Ahmed). See D7. |
| 25 | Isolation | Faculty only for courses they teach | PASS | probe2: a non-member faculty member gets 403 on ai-rubric POST and GET, and 404 on explain for another course's student. |
| 26 | Privacy | The AI never receives names, IDs, e-mails, others' marks, reflections, peer feedback or staff notes | **FAIL** | Peer-feedback task titles carry teammates' full names into the summary and chat context: probe2 `'Sprint peer review: Noah Williams'`. Analytics "Explain this student's progress" sends one student's overall %, submitted/due and outstanding count to the faculty member's personal provider. See D2 and D6. Rubric context has no name or e-mail (probe1). |
| 27 | Privacy | Restricted data (submissions) go out only with the external_grading switch on | PASS | grading.py:46 and gateway.py:109. Default is off (gateway.py:72). |
| 28 | Policy | AI blocked during an active graded quiz attempt (backend) | PASS | gateway.py:107 and assist.py:110. test_v25 `test_no_ai_during_an_active_graded_quiz`. |
| 29 | Policy | Course and assessment AI policies respected | **FAIL** | (a) The assessment policy is never applied, because no caller passes `task=`. All tasks set to "prohibited" still produced an AI call that included their titles (probe1). (b) A student in two courses: a course with AI disabled still has its tasks sent when the current course allows AI (probe2 `disabled-course task sent True`). See D3 and D4. |
| 30 | Output | Validation: unknown ids dropped, invented numbers and links rejected, length limits | PARTIAL | Works for summary, explain and chat (probe1). Rubric `overallFeedback` and `uncertainties` are not validated: a link, `<b>` and the invented number 999 passed through on the external path (probe1). `javascript:`, `mailto:`, `ftp://`, bare domains and markdown links pass `clean_text`. See D8 and D9. |
| 31 | Output | Rendered escaped (model output, chat messages, stored links) | PASS | No `|safe` in the assist templates. Live: `<b>`/`<script>` in chat rendered as text (0 elements). Stored links must start with "/". |
| 32 | Output | Grading suggestion total recalculated and bounded | **FAIL** | A duplicate criterion id is accepted more than once: 3×C1=10 gives 30/20, and the scaled total 30 exceeds max_points 20 (probe2). See D5. |
| 33 | Output | Nothing saved as a mark by a suggestion | PASS | tasks.py:284-291 writes only the job result. test_v25 asserts the submission is unchanged. |
| 34 | Output | CSRF on every POST | PASS | Router-level `csrf_protect` (assist.py:15). probe1: 9 POSTs without a token all return 403. |
| 35 | UX | "✨ Summarise my day" built-in for student, TA, faculty and admin | PARTIAL | Works for all four, live. The admin (v3.admin) gets "Your teaching summary" for the current course, not the administrative summary. See D15. |
| 36 | UX | Chat built-in answers in English and Bengali | PARTIAL | EN and BN answers are correct, live. "How much time should I allocate today?" is answered with a task list, not the workload estimate. See D16. |
| 37 | UX | Study planner | PASS | Live as Alex: slots fitted to the evening and the deadline. |
| 38 | UX | Analytics "Explain" | PARTIAL | Faculty: built-in figures shown, live. TA: the button is shown but returns 403 "This page is for teachers". See D14. |
| 39 | UX | AI settings page (consent notice; message when there is no KEK) | PASS | Live: consent notice and "Strict zero-cost mode: on" shown. The no-KEK message is covered by test_v25. |
| 40 | UX | Usage page | PASS | Live, as admin and Alex. |
| 41 | UX | Course AI policy page | PASS | Live as faculty, with defaults matching the gateway. TA gets read-only (no Save button). Students get 403. |
| 42 | UX | Admin endpoints page | PARTIAL | Works and refuses unsafe URLs, live. A port over 65535 gives HTTP 500 (D11). |
| 43 | UX | Mobile 375 px (chat, settings, summary, plan) | PASS | `scrollWidth`=375 on all 4 pages. Screenshots `shots/mobile-*.png`. |
| 44 | UX | Console errors | PASS | Only the expected 403/405 responses from deliberate probes, plus the D11 500. No JavaScript page errors. |
| 45 | Tests | `tests/test_v25.py` | PASS | 22 passed in 14.3 s. |

**Totals: 31 PASS, 10 PARTIAL, 4 FAIL.**

## Defects

1. **D1 (major). The API key can leak through "Test connection".**
   - Where: `app/routes/assist.py:379-382`.
   - Problem: `c.last_error = str(e)[:300]` and `flash(f'Test failed: {e}')` are not passed through `vault.redact`. The settings page then renders `c.last_error` (settings.html:7).
   - Steps: the provider's 401 reply echoes the key, then the user clicks Test connection.
   - Expected: `[key removed]`. Actual: the full key is in the DB, the page and the flash (probe1).
   - Fix: `vault.redact(str(e), secret)` in both places. Use generic per-kind messages, as connect() does.
2. **D2 (major). Teammates' full names are sent to the outside provider.**
   - Where: peer-feedback task titles `f'{f.title}: {label}'`, with label = `m.full_name` (timeline.py:48, peer.py:53). They enter `facts.tasks[].title` (engine.py:175) and `_context_for_ai` (assist.py:58-66) for the summary and chat.
   - Expected: no names, as the consent notice promises. Actual: "Sprint peer review: Noah Williams" is sent (probe2).
   - Fix: build titles for the AI from form title + kind only (e.g. "Peer feedback (teammate 1)"). Add a test that checks every other user's name is absent.
3. **D3 (major). Assessment-level AI policy is never enforced.**
   - Where: `G.run` callers (assist.py:81, 124, 228) never pass `task=`, so `gateway.py:74` never fires. The levels "clarify", "brainstorm" and the rest have no effect at all.
   - Expected: no AI for prohibited assessments. Actual: an AI call is made with those titles (probe1).
   - Fix: filter prohibited tasks out of the AI context, and refuse chat that targets them (match by excerpt or task).
4. **D4 (major). Course AI policy can be bypassed by a student in several courses.**
   - Where: the summary and chat contexts include tasks from every course (engine.student_tasks), but only the current course's policy is checked (gateway.py:105).
   - Expected: tasks from a course with AI disabled are excluded. Actual: they are sent (probe2).
   - Fix: drop tasks whose course fails `course_policy`, or check the policy per course in the context.
5. **D5 (major). A grading suggestion can exceed the maximum.**
   - Where: `schemas.validate('rubric')` (schemas.py:89-104) accepts repeated criterion ids, and `grading.total` sums them all.
   - Expected: the total is at most the maximum. Actual: 30/20 (probe2).
   - Fix: keep the first valid entry per id, and clamp `got` to `full`.
6. **D6 (major). An individual student's analytics are sent to a personal provider.**
   - Where: `/assistant/explain` with scope=student sends overallPercent, submittedOfDue and outstanding for one named-in-UI student (assist.py:210-216) without any restricted or privacy gate (assist.py:228).
   - Expected: other people's marks never leave the server without an explicit course switch. Actual: they are sent.
   - Fix: pass `restricted=True` for scope=student, or only allow the institution's model for it.
7. **D7 (minor). A TA's summary is not fully group-scoped.**
   - Where: engine.py:211-215. Reflections without feedback (197) and quiz scripts are counted course-wide, and the TA's estimated workload includes them. Live: Sarah Ahmed sees 197.
   - Fix: filter both counts by `section`.
8. **D8 (minor). Rubric free text is not validated.**
   - Where: `overallFeedback` and `uncertainties` skip `clean_text` (schemas.py:108-110). Evidence and feedback whitelist their own numbers (schemas.py:102-103). The overall text is then put into the URL `ai_feedback=` and pre-filled into the student feedback box (rubric.html:16, submission.html:24), which also puts feedback text in a query string.
   - Fix: run `clean_text` on these fields, and pass the suggestion by job id instead of the URL.
9. **D9 (minor). The link check misses several link forms.**
   - Where: the `URL` regex (schemas.py:27) only blocks `http(s)://` and `www.`. `javascript:`, `mailto:`, `ftp://`, bare domains and markdown links pass (probe1). Separately, stored chat links accept "//host" because the check is only `startswith('/')` (assist.py:143). Both are hardening issues only, since output is rendered as text.
   - Fix: block `\w+:` schemes, domain patterns and `](`. Require `startswith('/') and not startswith('//')`.
10. **D10 (minor). Any port is allowed on an allowed host.**
    - Where: `check_url` accepts any port (netguard.py:70). A redirect to the same host on another port is followed with the Authorization header and body resent (probe1).
    - Fix: allow only port 443, or the port of the approved base_url.
11. **D11 (minor). Malformed endpoint ports crash the admin form.**
    - Where: `p.port` raises ValueError for ports over 65535, which is unhandled in `check_url` and `endpoint_add`. Reproduced live: HTTP 500.
    - Also: the naive host split (assist.py:472) refuses a trailing-dot host with "not an approved AI endpoint".
    - Fix: catch ValueError and raise Blocked. Derive the allow-host from `urlsplit(...).hostname`.
12. **D12 (minor). No overall request deadline.**
    - Where: netguard.py:79 and 87. The timeout applies to each socket operation, so a slow-drip response can last well beyond AI_PROVIDER_TIMEOUT.
    - Fix: enforce a total deadline and read in chunks.
13. **D13 (minor). The duplicate guard is incomplete.**
    - Where: rubric POST (assist.py:248-266) queues a new job on every click (3 jobs, probe2), and each job is a provider call. `_inflight` (gateway.py:117-120) is a non-atomic check-then-set and is per process.
    - Fix: refuse when a queued or running job exists for the same target. Use a lock, or a Redis SETNX.
14. **D14 (minor). TAs see an Explain button they cannot use.**
    - Where: analysis.html:29 and analysis_student.html:37. The POST is refused by `require_staff` (security.py:247) with 403. Live: Sarah Ahmed.
    - Fix: hide the button for TAs, or allow the route for TAs.
15. **D15 (minor). An admin gets the teaching summary.**
    - Where: `_role` (assist.py:30-43) returns FACULTY for an admin while a course is selected. Live: v3.admin gets "Your teaching summary".
    - Fix: return ADMINISTRATOR on the admin dashboard, or offer both summaries.
16. **D16 (minor). Built-in chat picks the wrong intent for a workload question.**
    - Where: answers.py:8-15. The intent order matches "today" before "workload", so "How much time should I allocate today?" lists tasks instead of the estimate. Also, "today" and "this week" include items overdue since 01 Dec.
    - Fix: test "workload" first, and exclude overdue items from today/week (or label them).
17. **D17 (minor; code reading only, not reproduced).** If the provider returns a non-JSON or non-object body with status 200, `OpenRouter.check` and `_all` (providers.py:64 and 74, `(out or {}).get`) raise AttributeError, which gives a 500 on connect or test.
    - Fix: type-check the payload and raise `ProviderError('bad_reply')`.
