# Zero-cost and privacy policy (LMS 2.5)

## Strict zero-cost mode: on, and it cannot be switched off

- No GPU, no central AI subscription, no paid API key, no paid vector database or gateway. The server stays CPU-only.
  (Hosting, database, storage and network still cost what they cost; this policy is about AI inference.)
- Nothing runs on its own: an AI request is sent only when the user presses a ✨ button. Dashboards, the summary page,
  settings and chat history never call a provider. A summary is reused until the facts behind it change.
- **OpenRouter** (the only hosted provider whose price can be verified through its own API, see 01): a model is offered and
  used only if its id ends in `:free` **and** every price item in OpenRouter's current model list
  (`GET https://openrouter.ai/api/v1/models`, refreshed every 10 minutes) is exactly zero; missing or unknown prices,
  `-1` (routers) and any price override are refused. Each request names one model, sends no fallback list, and sets
  `provider.allow_fallbacks=false`, `max_price` 0 for prompt, completion, request and image, and
  `data_collection="deny"`. (2.5.3: `require_parameters` is not sent: with a JSON schema it excluded every endpoint serving
  free models, so the live test on 18 Dec 2026 got "No endpoints found". The strict JSON schema is sent only to models that
  list structured outputs, `json_object` to models with JSON mode, otherwise the prompt asks for JSON; the LMS validates
  every reply against the schema either way.) After the call, the answering model must be the requested one, and the reported
  `usage.cost` must be 0; anything above zero switches that user's AI off and nothing more is sent.
- **Approved endpoint** (administrator list): https only, public addresses only, and the administrator records why it costs
  users nothing (for example, hosted by the university). Its requests are labelled "approved as free", never "verified $0".
- **Free allowance used up** (402, or OpenRouter's own free-request limit): no retry, no other model, a clear message; the
  built-in assistant stays.
- **Automatic model choice (2.5.6, the orchestrator)**: users need not pick a model. For each click the LMS takes the models
  OpenRouter currently lists at $0 for every price item, ranks them by a shared health record (success rate, speed, empty
  replies; built from real requests only, no user data or keys), skips models cooling down (2 to 30 minutes after a 429,
  6 hours after a data-policy refusal) and tries at most 3 within 25 seconds (1 when the user has 3 or fewer free requests
  left today), stopping at the first reply that passes the LMS checks. Every hop is checked as free first; never a paid model;
  each attempt is recorded. If all fail, the built-in answer is shown with a calm note. A user may pin a model under
  "Advanced", with or without falling back to Automatic.
- The usage page says "Verified $0" only when the price list said free **and** the provider reported $0 for that request.
- Not offered: GitHub Models (retired 30 July 2026), GitHub Copilot (bills the user's plan; no $0 price), Gemini and Groq
  (no price API; a billing-linked key is charged silently), Ollama on a laptop (the server cannot reach it; a browser-side
  connection is a possible later feature).

## Privacy

| Data | Sent to a personal provider? |
|---|---|
| Published course material excerpts (open weeks only) | Yes, when relevant to the question (at most 3 short excerpts) |
| Your task titles, course codes, deadlines, priorities, estimates, statuses | Yes, minimised, after consent |
| Counts for staff (to mark, without a team …) and analytics figures | Yes, as numbers, without names |
| Names, student IDs, e-mails, passwords | Never |
| Marks, submissions, private reflections, peer feedback, staff notes | Never, except: a submission for a grading suggestion, only if the course turned on outside-provider grading (off by default), without the student's name, ID or e-mail |
| Quiz questions during a graded attempt | Never: AI is blocked while the attempt is open |
| Answer keys, unreleased marks, other students' records | Never |

Connecting needs explicit consent on the settings page, which says what is shared; the provider's own terms still apply.

**Decisions, 18 December 2026, after the live test.** Many OpenRouter free models are served only by providers that may log
or train on prompts; with `data_collection: deny` almost none could answer ("No endpoints found matching your data policy").
Jahidul Arafat decided: "if this is causing issues, then avoid this rule". Since 2.5.6 the LMS sends **no** data-collection
filter; the account's own OpenRouter privacy setting still applies. The notice says plainly: "Free models may be run by
providers that log prompts; the LMS never sends marks, submissions, private reflections, peer feedback or staff notes",
with the one exception of a teacher's grading suggestion where a course explicitly allows outside-provider grading (off by
default, and gated by calibration). Users confirm the updated notice once (consent version 3) before their AI runs again.

## Keys

Personal keys are encrypted with Fernet using `AI_KEY_KEK`, which is generated **on the server** and kept only in
`/opt/agentic-se/.env` (never in git or the image); the owner's user id is bound into the ciphertext. Without
`AI_KEY_KEK`, nobody can save a key (the built-in assistant still works). Keys are never logged, never shown again (only
`••••••••` and the last 4 characters), stripped from provider error texts, and deleted on Disconnect. They are used only
for their owner's own requests.

## Academic integrity

Course and assessment AI policies (Course setup › AI in this course) apply on the server; a personal key never overrides
them. The AI drafts and explains; it never releases a grade, changes a deadline, voids an attempt, sends a message or
changes a team. AI marks are suggestions with evidence; totals are recalculated by the LMS; the teacher saves and releases.

## Outbound connections (SSRF guard)

Only allow-listed hosts (openrouter.ai and approved endpoints), https only, no IP literals or credentials in URLs. The host
is resolved by the LMS and every address must be public (private, loopback, link-local such as 169.254.169.254, CGNAT,
multicast, reserved and IPv4-mapped forms are refused); the connection goes to that checked address with TLS verified for
the host name. Each redirect is checked again (at most 3). 30-second timeout, 2 MB response cap. `AI_OUTBOUND=off` blocks
everything (used in CI).
