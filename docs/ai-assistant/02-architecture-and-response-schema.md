# Architecture and response schema (LMS 2.5)

## Two layers

```text
 Student / TA / Faculty / Admin
            │
     LMS assistant pages  (routes/assist.py: summary, chat, planner, explain, grading suggestion, AI settings, usage)
            │
 ┌──────────┴──────────────────────────┐
 Layer 1: built-in engine (always on)   Layer 2: personal AI (optional, per user, on click only)
 assist/engine.py   tasks, priorities,  assist/gateway.py  the only way out:
                    estimates, counts      policy → quiz lock → privacy → cache → in-flight guard
 assist/planner.py  study plan              → zero-cost preflight → one request → JSON parse
 assist/answers.py  chat answers (en/bn)    → schema + fact validation → cost post-check → usage
 assist/knowledge.py course excerpts      assist/providers.py  OpenRouter, approved OpenAI-compatible endpoint
                                          assist/netguard.py   outbound HTTPS guard (SSRF)
                                          assist/vault.py      encrypted keys (AI_KEY_KEK)
                                          assist/prompts.py    versioned prompt templates
                                          assist/schemas.py    response schemas + validator
```

Layer 1 is the single source of every fact: tasks, deadlines, statuses, priorities, estimates, counts, marks and links.
Layer 2 may only phrase or explain what Layer 1 computed. Pages never talk to a provider; they call the gateway.

The institution's own model (the existing local Qwen3 used for AI Assessment) is unchanged. It is used for grading
suggestions by default (§ Grading), through the existing job queue.

## Layer 1 rules (engine.py)

**Tasks** come from the personal timeline (assignments, quizzes, reflections and documents, peer feedback, meetings, team
formation, invitations) of every course the student is enrolled in. Done work, closed quizzes, used-up attempts and
closed windows are left out; nothing from a course the student does not take can appear.

**Priority** (CRITICAL, HIGH, MEDIUM, LOW, OPTIONAL) with a one-sentence reason:

| Rule | Priority |
|---|---|
| A graded attempt is open and its time is running | CRITICAL |
| Overdue and late work is still accepted | CRITICAL |
| Due within 3 hours, or within 1.5 × its estimate | CRITICAL |
| Due within 24 hours | HIGH |
| Due within 3 days: HIGH if it counts ≥ 15% of the course or needs ≥ 2 hours, else MEDIUM | HIGH/MEDIUM |
| Due within 7 days: MEDIUM if ≥ 15% or ≥ 2 hours, else LOW | MEDIUM/LOW |
| Later | LOW |
| No deadline | OPTIONAL |

**Estimates** prefer the quiz time limit, else transparent defaults shown as ranges: assignment 90–180 min, quiz 20–25,
reflection 15–20 (10–15 if a draft exists), peer feedback 10–15, meeting preparation 15–30, team action 5–10.

**Staff summaries** (one course): submissions to mark (TAs: their tutorial group only), provisional marks to approve
(faculty), quiz scripts with written answers, reflections without feedback, students without a team, graded quizzes
opening this week, and an estimated review workload (12 min per submission, 5 per script, 4 per reflection, 3 per
approval). **Admin summary**: active courses with no faculty, terms without dates, e-mail failures in 7 days (demo
courses and terms are excluded).

## The gateway (gateway.py), in order

1. The user's own connection, with consent, a chosen verified-free model and AI switched on; and the feature ticked.
2. Course and assessment AI policy (Course setup › AI in this course; per assessment: prohibited, clarify, brainstorm,
   language, disclose, open).
3. Student with an open graded quiz attempt: refused (backend).
4. Restricted data (submissions) only if the course allows outside-provider grading.
5. Cache: the same facts, request, language, model and prompt version reuse the earlier answer (no request).
6. In-flight guard: an identical request already running is not repeated.
7. Zero-cost preflight against the provider's current official price list (see 03).
8. One request: temperature 0.2, small output limit, JSON schema where supported.
9. Parse and validate (below). Invalid → the built-in text is shown, and the attempt is recorded.
10. Post-check: a reported cost above zero switches the user's AI off.
11. Usage record (never the key, the prompt or the answer).

Prompts are composed in one place, in a fixed order: system rules, role, academic integrity, feature instruction,
language, CONTEXT (JSON), SCHEMA, REQUEST. Version `prompts-2.5.0`.

## Response schema 1.0 and validation (schemas.py)

```json
{"headline": "…", "summary": "…", "items": [{"taskId": "T1", "explanation": "…"}], "warnings": []}   // summary
{"headline": "…", "points": ["…"]}                                                                   // analytics explanation
{"answer": "…", "sourceIds": ["S1"], "uncertain": false}                                            // chat
{"criteria": [{"id": "C1", "mark": 8, "evidence": "…", "feedback": "…"}], "overallFeedback": "…", "uncertainties": []}  // rubric
```

The validator keeps a text field only if it is a string within its length limit, contains no link or markup, and every
number in it (Bengali digits included) is a number the LMS supplied in CONTEXT. Unknown task, source or criterion ids
are dropped. Rubric marks outside 0..max are rejected; the total is recalculated by the LMS and scaled to the
assignment's maximum. Deadlines, statuses, links and counts on the page always come from Layer 1, so a different model
can change the wording, never the facts.

## Grading suggestions (grading.py)

Criteria are read from the assignment's rubric table (`| criterion | points | descriptor |`). The submission text is sent
without the student's name, ID or e-mail. By default the institution's own model on the server answers (nothing leaves
the server); a teacher's personal provider is used only when the course turns on outside-provider grading. The result is
a page of suggestions with evidence; "Apply to the marking form" fills the form, and nothing is saved until the teacher
saves (a TA's save stays provisional; faculty release). Every request is audited with model, rubric version and total.

## Data

Migration 0011: `ai_connections` (one per user; encrypted key, masked hint, model, language, features, consent time,
status, the verified free-model list), `ai_endpoints` (administrator-approved, with the reason they are free),
`ai_usage`, `ai_cache`, `ai_messages`, `study_plans`, and `tasks.ai_policy`. Course setting `ai_assistant`.
