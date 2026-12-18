# LLD: the AI orchestrator (how a free model is chosen)

Code: `assist/gateway.py` (`run`, `ready`, `course_policy`, `quiz_active`), `assist/orchestrator.py` (`candidates`, `score`,
`note`, `run`), `assist/providers.py` (`OpenRouter.priced_zero`, `zero_cost`, `models`, `capabilities`, `generate`, `_call`),
`assist/schemas.py` (`validate`, `clean_text`, `fact_numbers`), `assist/netguard.py` (`request`, `check_url`, `resolve`),
`assist/vault.py` (`open_`, `redact`). Tables: `ai_connections`, `ai_model_health`, `ai_usage`, `ai_cache`.

## 1. Request lifecycle

```text
✨ click (POST)
 │
 ├─ gateway.ready            connection + key + model ("auto" or pinned) + consent version 3 + AI switched on + feature ticked
 ├─ gateway.course_policy    course switches (Course setup › AI in this course); assessment "prohibited" blocks chat/content
 ├─ gateway.quiz_active      a student's open graded attempt → refused (backend)
 ├─ restricted data?         only if the course allows outside-provider grading (off by default)
 ├─ engine (Layer 1)         the facts: tasks, priorities, dates, counts (no AI)
 ├─ cache                    same user + course + feature + data version (facts, request, language, model, prompt version) → reuse, no request
 ├─ in-flight guard          an identical request already running → refused
 ├─ orchestrator.candidates  pool → ranking → at most 3 (1 if ≤3 free requests left)
 ├─ orchestrator.run         for each candidate: $0 re-check → request → parse → validate; stop at the first valid reply
 │      ├─ valid reply       → charge check → render: AI wording next to the LMS's own facts; footer names the model
 │      └─ all fail          → the built-in answer with "Free AI models are busy right now"
 └─ ai_usage                 one row per attempt (model, outcome, tokens, reported cost) and one for the result
```

## 2. Candidate pool

| Rule | Where |
|---|---|
| OpenRouter's official model list `GET /api/v1/models`, cached 10 minutes | `providers.OpenRouter._all` |
| Free only if the id ends in `:free` **and** every price item is exactly 0 (prompt, completion, request, image, web search, reasoning, cache …); missing price, `-1` (routers) and any override → not free | `OpenRouter.priced_zero` |
| Routers and aliases (`~…`, `…/auto`, `openrouter/free`) only if nothing else is free | `orchestrator._router`, `candidates` |
| Output capability: `structured_outputs` or `response_format` → JSON mode; otherwise the prompt asks for JSON (the LMS validates either way) | `OpenRouter.capabilities`, `generate` |
| Models cooling down (circuit breaker) are skipped | `candidates` |
| Pinned model ("Advanced"): tried first; then the ranked pool unless "fall back to other free models" is off | `candidates` |
| At most 3 candidates; only 1 when the provider reports 3 or fewer free requests left today | `candidates(free_left)` |

## 3. Ranking

```text
score = success_rate × speed − empty_penalty + format_bonus
  success_rate  = (ok + 1) / (ok + fail + 2)              (a new model starts at 0.5)
  speed         = 1 / (1 + latency_ms / 10 000)           (latency: moving average 0.7·old + 0.3·new; unknown → 5 000 ms; new model → 1.0)
  empty_penalty = min(0.3, 0.1 × empty_replies)
  format_bonus  = 0.10 structured output · 0.05 JSON mode · 0 otherwise
```

A recent success raises the success rate and clears any cool-down; there is no separate "recency" term.

**Worked example**

| Model | ok / fail / empty | latency | format | success × speed | − empty + bonus | score |
|---|---|---|---|---|---|---|
| A | 18 / 2 / 0 | 2 100 ms | structured | 0.864 × 0.826 = 0.714 | +0.10 | **0.814** |
| C (never used) | – | – | structured | 0.5 × 1.0 = 0.5 | +0.10 | **0.600** |
| B | 5 / 5 / 1 | 1 500 ms | JSON | 0.500 × 0.870 = 0.435 | −0.10 +0.05 | **0.385** |

Order A, C, B. If A answered 429 a moment ago it is cooling down, so the order is C, B.

## 4. Circuit breaker (shared, no user data)

```text
            success                      429 (busy upstream)
   ┌──────────────────────┐        ┌─────────────────────────────┐
   ▼                      │        │                             ▼
 CLOSED ──── 429 ────► COOLING (cooldown_s = max(120, 2 × previous), at most 1 800 s) ── time passes ──► eligible again (half-open: next real request decides)
   │                      ▲
   └── 404 data policy / "no endpoints" ──► COOLING 6 h
```

`ai_model_health` keeps per model: ok, fail, empty, latency (ms, moving average), last success, last busy, last policy
refusal, cooldown seconds and "cooling until". It is shared across users and built only from real requests; it holds no user
data, prompts or keys. `orchestrator.note` updates it after every attempt.

## 5. The try loop

| Setting | Value |
|---|---|
| Candidates per click | at most 3 (1 when ≤ 3 free requests are left) |
| Total budget | 25 s; a try is not started with under 3 s left |
| Per try | at most 15 s (one deadline for the whole request, redirects included: `netguard.request`) |
| Before each hop | `OpenRouter.zero_cost` re-checks the model against the price list |
| Request body | one model, no `models` list, `provider.allow_fallbacks = false`, `max_price` 0 (prompt, completion, request, image), temperature 0.2, `reasoning.enabled = false`, no `require_parameters`, no data-collection filter |
| Moves on | busy (429 upstream), empty reply, data-policy 404, model unavailable, timeout, provider error, invalid reply |
| Stops at once | key refused (401/403), OpenRouter's own free limit (402, `rate_limit_exceeded`), blocked destination, **a reported charge** (switches the user's AI off) |

## 6. Validation and safety

- **Schema** per feature (summary, chat, explanation, rubric) with length limits; unknown task, source or criterion ids dropped.
- **No invented numbers**: every number in an AI text must be one the LMS supplied (digits or spelled out, e.g. "four" → 4;
  Bengali digits included); list numbering ("1.", "2)") is ignored; links, markup and schemes are refused.
- **Rubric**: one mark per criterion, within 0..max; the total is recalculated by the LMS; suggestions only, and only for a
  calibrated model.
- **Keys**: Fernet (`AI_KEY_KEK` in the server `.env` only), bound to the owner; `vault.redact` removes a key echoed in errors.
- **Outbound**: `netguard` — allow-listed host, https, port 443, DNS resolved and every address public, connection pinned to the
  checked address with TLS for the host name, redirects only to the same host, 2 MB cap.
- **Data per feature**: summaries and chat send titles, course codes, dates, priorities, estimates and excerpts of published
  material, with people's names replaced by "a classmate"; never marks, submissions, private reflections, peer feedback or
  staff notes (exception: a grading suggestion where the course explicitly allows it).

## 7. Observability

`ai_usage`: one row per attempt and per result (user, course, provider, model, feature, outcome, tokens, cost status, reported
cost, duration) — never the key, prompt or answer; shown to each user on **My AI usage**. `ai_model_health`: the shared ranking
and breaker state; shown on **Admin › Live grid** (AI gateway node: click it for the recent attempts and the current ranking).

## 8. Why the AI never costs money

| Guard | Code |
|---|---|
| Only `:free` models with every price item 0, from the official list | `providers.OpenRouter.priced_zero`, `models` |
| Re-checked before every hop | `orchestrator.run` → `OpenRouter.zero_cost` |
| No OpenRouter-side fallback; `max_price` 0 | `providers.OpenRouter.generate` (request body) |
| The LMS chooses each next model itself, never a paid one | `orchestrator.candidates` (pool from `models()` with `zero`) |
| The answering model must be the requested one | `OpenRouter.generate` |
| A reported cost above 0 switches the user's AI off | `gateway.run` → `charged_stop` |
| OpenRouter's own free limit stops at once (no retry elsewhere) | `providers._call` (402 / `rate_limit_exceeded` → quota), `orchestrator.run` |
| Nothing runs on page load; identical facts reuse the cached answer | routes (`POST` only), `gateway.run` cache |
| No key encryption key → no key can be saved at all | `vault._fernet` |
