# LMS assistant: executive summary and readiness (LMS 2.5.0-rc.1)

**Readiness: CONDITIONALLY READY** for demonstration and a controlled pilot of the built-in assistant; the personal-AI
layer is built and tested with recorded replies, but its **live provider test is pending** (04).

## What every user gets, with no AI and no cost

- **✨ Summarise my day** on every dashboard: students see their open work from all their courses, ordered by a
  transparent priority (Do now, Complete first, Next, Coming up, When you can) with the reason, deadline, estimate and
  weight; workload today and this week. Faculty see their marking queue, provisional marks to approve, reflections without
  feedback, team exceptions and quizzes opening, with an estimated review time; teaching assistants the same for their
  tutorial group; administrators their operational exceptions.
- **Assistant chat** that answers common questions (what first, what is due, how much time, team items, feedback) from the
  records, in English or Bengali, and points to open course material for content questions.
- **Plan my week**: the student's open work placed into the hours they say they have, never past a deadline.
- **Explain these results** on analytics: the figures in plain words, without guessing causes.

## Optional: the user's own AI (Layer 2)

A user may connect their own provider in **My AI assistant**: OpenRouter (free models only) or an OpenAI-compatible endpoint
the university approved. The AI only rephrases or explains what the LMS calculated; every reply is checked against a
schema and the LMS's own facts, and anything that fails is replaced by the built-in text. It runs only when the user
presses a ✨ button.

- **Strict zero-cost mode** is always on: the model must be listed at $0 for every price item in OpenRouter's official
  price list before each request; no fallback; a reported charge switches the user's AI off; the usage page never claims
  "$0" without evidence.
- **Privacy**: consent first; no names, IDs, e-mails, marks, submissions, private reflections, peer feedback or staff notes
  leave the LMS (submissions only for grading suggestions, and only if the course turns that on).
- **Keys** are encrypted with a server-only key (`AI_KEY_KEK`), shown masked, deleted on disconnect, used only for their owner.
- **Integrity**: course and per-assessment AI policy; no AI while a graded quiz attempt is open; AI never releases a grade.
- **Outbound requests** go only to approved https hosts with public addresses (SSRF guard).

## Providers (official documentation checked on 18 December 2026, see 01)

| Provider | Official support | Integrated | Live tested | Free eligibility verified | Status |
|---|---|---|---|---|---|
| OpenRouter | Yes (API key) | Yes | **Pending** | Per request, from the official price list | Ready for the live test |
| GitHub Models | **Retired 30 Jul 2026** | No | – | – | Not available |
| GitHub Copilot | Copilot SDK bills the user's plan | No | – | No $0 price API | Not feasible under strict zero cost |
| Gemini | Yes | No | – | No price API; free tier may use data to improve products | Not feasible under strict zero cost |
| Groq | Yes | No | – | No price API | Not feasible under strict zero cost |
| Ollama (laptop) | Local only | No | – | Free, but the server cannot reach a laptop | Browser-side connection would be a separate feature |
| Custom endpoint | OpenAI-compatible | Yes (admin-approved) | No | Administrator states why it is free | Available, none approved |

## Features (§37.2)

| Feature | Without LLM | With LLM | Tested | Status |
|---|---|---|---|---|
| Dashboard summary (student, TA, faculty, admin) | Yes | AI wording | Automated + browser | Built-in done; AI live test pending |
| Pending tasks, deadlines, priority, workload | Yes | – | Automated + browser | Done |
| Study planner | Yes | – | Browser | Done |
| Chat | Yes (common questions, en/bn) | Grounded answers with sources | Automated + browser | Built-in done; AI live test pending |
| Course explanations | Excerpts | Yes | Automated | AI live test pending |
| Analytics explanation | Yes | Yes | Automated + browser | Built-in done; AI live test pending |
| AI grading suggestions | – | Criterion-level, totals by the LMS | Automated + calibration | **Off**: no model has passed calibration (the local 1.5B model failed) |
| AI feedback, quiz generation, reflection review | Existing local-model tools only | Not new in 2.5 | – | Known limitation (05) |

## Release and deployment notes

Published as `jahidularafat/agentic-se-lms:2.5.0-rc.1`; not deployed. Migration 0011 adds tables and one column. Before a
deploy: the usual copy-of-live-database test; then **on the server** generate the key-encryption key
(`docker compose run --rm --no-deps app python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"`),
add `AI_KEY_KEK=…` to `/opt/agentic-se/.env` and make sure the server's compose file passes `AI_KEY_KEK` to the app and worker
(as `lms/deploy/docker-compose.yml` does). Without it the built-in assistant works and nobody can save a personal key.

Documents: 01 provider feasibility · 02 architecture and response schema · 03 zero-cost and privacy policy · 04 test
results (live test steps, calibration, QA) · 05 known limitations · `evidence/` screenshots and raw results.
