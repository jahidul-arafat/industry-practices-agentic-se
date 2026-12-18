# AI feature audit (LMS 2.6.1 / 2.6.2, 18 December 2026)

Every AI feature was exercised on the **live** site (https://orange-lms.62-171-148-12.sslip.io) with the demonstration course
DEMO-SE301 and its personas, in a real browser (Chromium, Playwright) as the right role, plus one server-side harness for the
personal-AI wording (the owner's own OpenRouter connection, **pinned to one free model so each feature cost exactly one
request**). Failures were fixed at the root with regression tests; the fixes are in 2.6.1 and 2.6.2.

**Live AI requests used: 10 of the 20 allowed**, all to `nvidia/nemotron-3.5-super-vl:free`; **provider-reported cost $0 on
every one** (total $0.00, verified per request); OpenRouter key usage 0 before and after; free daily requests 12 → 16 used of
50 (the counter updates with a delay). The institution's own model (Qwen on the server) ran 3 jobs (question drafts, a
reflection draft, one AI Assessment); it costs nothing per request.

## Matrix

| # | Feature | Role | Route | Built-in result | AI result (model, cost) | Validation | Status | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | Summarise my day | student (Alex) | `/assistant/summary` | 8 activities, 1 overdue, with reasons | "One overdue task needs your attention today" · nemotron · $0 · 1 388/197 tokens | passed | **PASS** | [built-in](audit/01-summary-student.png) |
| 1 | Summarise my day | TA (Sarah Ahmed) | `/assistant/summary` | 3 responsibilities (Tutorial A) | "Tutorial A: marking and feedback backlog" · $0 | passed | **PASS** | [built-in](audit/01-summary-TA.png) |
| 1 | Summarise my day | faculty | `/assistant/summary` | 4 responsibilities | "DEMO-SE301 faculty workload summary" · $0 | passed, but the model called the total estimate "today" | **FIXED** (fact renamed `estimatedReviewMinutesForAllItems`) | [built-in](audit/01-summary-faculty.png) |
| 1 | Summarise my day | admin | `/assistant/summary?scope=admin` | 1 item: term 2026-27 has no dates | "One term lacks dates, blocking week-dependent deadlines" · $0 | passed | **PASS** | [built-in](audit/01-summary-admin.png) |
| 2 | Chat, course question (EN) | student | `/assistant` | links to Week 5 architecture sections | grounded answer citing S1–S3 · $0 | passed | **PASS** | [built-in](audit/02-chat-builtin.png) |
| 2 | Chat, Bengali | student | `/assistant` | Bengali list of what is due | Bengali answer citing S1–S3 · $0 | passed | **PASS** | same |
| 2 | Chat, general knowledge | student | `/assistant` | "could not find that in your course" | `uncertain: true`, no sources, says to check the course · $0 | passed | **PASS** | – |
| 2 | Chat during a graded quiz | student (Liam) | `/assistant` | refused ("paused while you have a graded quiz attempt open") | not sent (backend refusal) | – | **PASS** | [refusal](audit/02-chat-quiz-refusal.png) |
| 3 | Study planner | student | `/assistant/plan` | 15 sessions; an overdue but still-accepted assignment was left **unplanned** | planner wording did not exist | – | **FIXED**: AI wording built (`/assistant/plan/ai`, via the gateway, course policy per task, names scrubbed); overdue late-ok work planned first | [planner](audit/03-planner.png) |
| 3 | Planner wording | student | `/assistant/plan/ai` | – | "Your study plan for the coming weeks", 5 points · $0 | passed | **PASS** (after the fix) | – |
| 4 | Explain these results, course | faculty | `/assistant/explain` | figures listed | "Course analytics summary" (60 students, median 74.9%, 35% submitted) · $0 | passed (only LMS numbers) | **PASS** | [course](audit/04-explain-course.png) |
| 4 | Explain, team | faculty | `/assistant/explain` | figures listed | "Team 02 weekly completion overview" · $0 | passed | **PASS** | – |
| 4 | Explain, individual student | faculty | `/assistant/explain` | figures listed | not sent: one student's marks are restricted; the course switch is off | – | **PASS** | [student](audit/04-explain-student.png) |
| 5 | Course content explanation | student | `/assistant` | matching week sections linked | via chat (above) | – | **PASS**; the separate "content" setting controlled nothing → **FIXED** (merged into chat, honest label) | [content](audit/05-content-builtin.png) |
| 6 | AI question drafts | faculty | `/teacher/ai/questions` | – | 6 drafts in 243 s on the server's model (qwen3-1.7b); 2 left out (invalid true/false, a type not asked for); 2 flagged for checking | well-formed after validation | **PARTIAL → FIXED** (see below) | [form](audit/06-drafts-form.png) · [result](audit/06-drafts-result.png) |
| 6 | Drafts → locked practice set | faculty | `/teacher/ai/questions/{id}/create` | – | locked set opened in the editor | – | **PASS** (new in 2.6.1) | [editor](audit/06-drafts-locked-set-editor.png) |
| 6 | Student before unlock | student | `/student/quiz/{id}` | locked; no questions, no answers | – | – | **PASS** | [locked](audit/06-drafts-student-locked.png) |
| 6 | Unlock → student takes it | faculty → student | `/teacher/quiz/{id}` → student | practice taken, score shown | – | – | **PASS** | [taken](audit/06-drafts-student-took.png) |
| 7 | Reflection feedback draft | TA | `/teacher/forms/response/{id}` | – | draft in 55 s on the server's model; filled into the form, **not saved, not released** | – | **FIXED → PASS** (the feature did not exist; built on the institution's model only, because reflections are restricted) | [draft](audit/07-reflection-draft.png) |
| 8 | Grading suggestions | faculty | `/teacher/submission/{id}/ai-rubric` | refused: "switched off for the institution's model: has not been calibrated" | – | – | **PASS** (correct refusal, clear message) | [refused](audit/08-grading-refused.png) |
| 9 | AI Assessment (orange, server model) | faculty | `/teacher/submission/{id}` | one assignment answer, draft mode: result in 66 s, held for the teacher ("Accept the AI score"), nothing released | – | – | **PASS** | [assessment](audit/09-ai-assessment.png) |
| 10 | Orchestrator under failure | – | fixtures | – | busy → next model; data policy → next; empty → next; invalid → next; all fail → built-in with a calm note; paid model never chosen; budget respected; breaker cools a busy model | – | **PASS** (recorded fixtures: `test_253_upstream_rate_limit_is_explained`, `test_254_busy_or_empty_moves_to_another_free_model_never_paid`, `test_256_*`) | – |
| 11 | Settings: invalid key | student (Emma) | `/assistant/settings` | refused, nothing stored, key not echoed | – | – | **PASS** | [settings](audit/11-settings-invalid-key.png) |
| 11 | Usage page | student | `/assistant/usage` | "Verified $0 charge: 0 requests" (no false claims) | – | – | **PASS** | [usage](audit/11-usage.png) |
| 11 | Consent flow, disconnect deletes the key | – | fixtures | – | – | – | **PASS** in tests (`test_254_old_consent_must_be_confirmed`, `test_disconnect_deletes_the_key`); **live pending** (needs a valid synthetic key) | – |

**Counts:** 26 checks · 19 PASS as found · 6 found failing or partial and **fixed** (faculty wording, planner overdue,
planner wording, content setting, question drafts, reflection drafts) · 1 live-pending (disconnect on a real key).

## Quiz question drafts: verdict

The pipeline is sound and safe: drafts are validated (malformed questions and unrequested types are left out), duplicates
are removed, a warning appears when an answer's key words are not in the source, and a draft becomes a **locked** practice
set in the normal editor; students see nothing until a teacher unlocks it, and never see answers before submitting. Editing,
unlocking and taking the set work end to end.

The **quality of the answer keys from the server's small model is not reliable enough to publish without review**. In the
live run, 1 of the 4 usable questions had a wrong key ("Which pattern encapsulates data and behaviour?" → "Factory Pattern")
and 1 was debatable. The grounding check missed the wrong key because the generic word "pattern" appeared in the source;
2.6.2 ignores generic subject words, so that key is now flagged. Recommendation: keep the teacher's review mandatory (it
is), and, if better drafts are wanted, offer drafting through a teacher's own free model as a later option.

## Root causes found and fixed

| Problem | Root cause | Fix (release) |
|---|---|---|
| Drafts in another course used course 1's material | `tasks.week_material` read only the repository weeks | `manage._course_week_material` uses the course's own week content first (2.6.1) |
| Drafts: duplicates, no review path except a JSON download | no dedupe; no link to authoring | dedupe, grounding warning, "Create a locked practice set" (2.6.1); generic words ignored (2.6.2) |
| No reflection feedback draft | not built | `tasks._reflection_feedback` on the institution's model, draft only (2.6.1) |
| Planner had no AI wording | listed as a feature, never built | `/assistant/plan/ai` via the gateway (2.6.1) |
| Planner left overdue late-ok work unplanned | it skipped anything past its deadline | overdue work that still accepts late submissions is planned first (2.6.2) |
| Faculty summary said "today" for a total | ambiguous fact name | `estimatedReviewMinutesForAllItems` (2.6.2) |
| "Course content explanation" setting did nothing | content questions go through chat | merged into chat with an honest label (2.6.1) |

Raw results: the harness output is in the session notes; screenshots are in `audit/`.
