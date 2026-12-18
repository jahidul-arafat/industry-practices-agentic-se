# Known limitations (LMS 2.5.0-rc.1)

| Area | Limitation | Why / what would change it |
|---|---|---|
| Live provider test | **LIVE PROVIDER TEST PENDING** (see 04): no personal OpenRouter key has been connected yet, so no live request has been made. | The account owner enters their own key in the LMS settings page; the operator then runs `tools/ai_live_test.py`. |
| Providers | Only OpenRouter (free models) and administrator-approved OpenAI-compatible endpoints. | GitHub Models was retired on 30 July 2026; Copilot bills the user's plan with no $0 price API; Gemini and Groq have no price API (strict mode fails closed). |
| Ollama on a laptop | Not supported. | The server cannot reach a student's `localhost`; a browser-side connection (with `OLLAMA_ORIGINS`) would be a separate feature. |
| Grading suggestions | Switched off for every model until it passes rubric calibration. The institution's local 1.5B model failed (mean deviation 2.43 points per criterion; an irrelevant answer scored 13 of 20). No outside model is calibrated yet. | Run `tools/ai_calibrate.py` with a stronger model and record a pass in `app/assist/grading.py` `CALIBRATION`. The existing "AI Assessment" (orange) is unchanged. |
| Reflection review, quiz generation, content rewriting (§20, §21) | Not new in 2.5. The existing local-model tools remain (draft feedback, AI practice-set drafts); the brief's personal-provider versions are not built. | Next iteration, behind the same gateway, calibration and privacy rules (reflections are restricted data). |
| Chat | One question and answer at a time; no streaming, no "stop generation"; history keeps the last 30 messages; no floating panel (a page, linked from every page's header). | Streaming is supported by OpenRouter but would add JavaScript; kept simple for the release candidate. |
| Knowledge retrieval | Keyword overlap over open weeks' published material (no embeddings). | Adequate for a course of this size; PostgreSQL full-text search is the next step. |
| Workload estimates | Transparent defaults (assignment 90–180 min, …); teachers cannot yet set an estimate per assignment. | A per-assignment "expected time" field. |
| Extensions | The LMS has no individual-extension feature, so priorities cannot account for one. | Same gap as noted in 2.4. |
| Session-only keys | Not offered; keys are stored encrypted (secure persistent mode) or not at all. | If `AI_KEY_KEK` is not set, nobody can save a key (fail closed). |
| Provider privacy | `data_collection: deny` asks OpenRouter to exclude providers that store or train on prompts; some free models may then refuse. The provider's own terms still apply. | Users are told this before connecting. |
| Usage counters | The free daily allowance is shown only as OpenRouter reports it (`free_model_daily_requests`); otherwise "Remaining provider allowance unavailable". | By design: no invented quota. |
| Deployment | The server's compose file must pass `AI_KEY_KEK` (`lms/deploy/docker-compose.yml` does) and the key must be generated on the server. | See the release steps in 00. |
