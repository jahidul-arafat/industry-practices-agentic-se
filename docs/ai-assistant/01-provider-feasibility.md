<!-- Research by an independent agent on 2026-12-18 from official documentation only; GitHub Models retirement re-checked by hand the same day (github.blog changelog 2026-07-01). -->
# Provider feasibility for a BYOK AI gateway in STRICT ZERO-COST MODE

Research date: 2026-12-18. Sources are official docs or official changelogs only. Every URL below was fetched on 2026-12-18 ("verified 2026-12-18"). If the official docs are silent on something, this file says "not documented". Quotes are short phrases; everything else is paraphrased.

Headline findings
- **GitHub Models was retired on 30 July 2026.** Its playground, catalog, inference API and BYOK are gone for every customer. It cannot be a provider.
- **OpenRouter is the only hosted provider whose public API lets the gateway check that a model's price is $0** (string `"0"` in `pricing.*`). It also reports `usage.cost` on every response and has a free-only router.
- Gemini, Groq and Copilot have no API that returns a per-model price or says whether a key is on a free plan. Under the strict rule they cannot be used on the hosted server.
- Ollama costs nothing when the model runs locally. A remote server cannot reach it unless the student exposes it. The only sensible route is a connection from the student's browser to their own machine.

---

## 1. OpenRouter

### (a) Models list endpoint
- `GET https://openrouter.ai/api/v1/models`. No auth needed; a Bearer key may be sent. `GET /api/v1/models/user` requires auth. Per-provider endpoints: `GET /api/v1/models/{author}/{slug}/endpoints`, auth optional. Each record has `provider_name`, `tag`, `context_length`, `pricing` (`prompt`, `completion`), `quantization`, `status`, `uptime_last_30m`, `supported_parameters`.
- Model object: `id`, `canonical_slug`, `name`, `created`, `description`, `context_length`, `architecture` (`input_modalities`, `output_modalities`, `tokenizer`, `instruct_type`), `pricing`, `top_provider` (`context_length`, `max_completion_tokens`, `is_moderated`), `per_request_limits` (object or null; sub-fields not documented), `supported_parameters` (string[]), `default_parameters`, `expiration_date`, optional `benchmarks`.
- Pricing object. **Every value is a string**, in USD per unit:
  - `prompt` is USD per input token. `completion` is USD per output token.
  - `request` is a fixed USD charge per API request. `image` is USD per image input. `web_search` is USD per web search operation.
  - `internal_reasoning` is USD per reasoning token.
  - `input_cache_read` and `input_cache_write` are USD per cached input token read or written.
  - `overrides` is an array of conditional prices, applied by `min_prompt_tokens`, `utc_start`/`utc_end` (HHMM) and `utc_days`. A key missing from an override inherits the base price.
  - `"0"` means free. `"-1"` on `prompt`/`completion` means no fixed price (routers such as `openrouter/auto`).
- Unit trap: the `/models` query filters `min_price`/`max_price` and the request-body `provider.max_price` are in **$ per million tokens**. The `pricing.*` strings are **$ per token**.
- URLs: https://openrouter.ai/docs/guides/overview/models ; https://openrouter.ai/docs/api-reference/list-available-models (verified 2026-12-18)

### (b) How free models are identified
- Free variants have IDs ending in `:free` (e.g. `meta-llama/llama-3.2-3b-instruct:free`). A free variant is a separate catalog entry with its own pricing, context length and endpoints. Its pricing values are `"0"`.
- The Free Models Router `openrouter/free` picks a model at random from the free models currently available. It narrows the pool to models that support the request's features (images, tools, structured outputs). The response `model` field names the model that answered.
- Safe test for zero-cost mode: the id ends with `:free` **and** every key in `pricing` equals `"0"` **and** `pricing.overrides` is absent, empty, or all-zero. Reject `"-1"`.
- URLs: https://openrouter.ai/docs/guides/routing/model-variants/free ; https://openrouter.ai/docs/guides/routing/routers/free-router (verified 2026-12-18)

### (c) Free-model rate limits
- 20 requests per minute for every account.
- Requests per day: 50 if all-time credit purchases are below 10, and 1000 if they are at least 10. The docs note that the higher ceiling starts slightly below the threshold.
- The tier depends on all-time credits purchased and is independent of `is_free_tier`.
- A negative credit balance can cause `402` errors, "including for free models". BYOK requests and exempt accounts are not limited by the free-model counter.
- URL: https://openrouter.ai/docs/api-reference/limits (verified 2026-12-18)

### (d) Current key's usage, limits and credits
- `GET https://openrouter.ai/api/v1/key` with `Authorization: Bearer <key>`. Fields under `data`:
  - `label`
  - `limit` (USD spending limit), `usage` (USD), `usage_daily`, `usage_weekly`, `usage_monthly`
  - `limit_remaining`, `limit_reset`, `include_byok_in_limit`
  - `byok_usage` and its daily, weekly and monthly variants
  - `is_free_tier`, which the spec defines as whether the user "has paid for credits before"
  - `rate_limit`, deprecated, always -1
  - `free_model_daily_requests` with `limit`, `used`, `remaining`
  - `budgets`, `effective_budget`, `data_policy`, `allowed_data_regions`
  - `is_management_key`, `is_provisioning_key` (deprecated), `expires_at`, `creator_user_id`, `organization_id`, `workspace_id`
- `GET /api/v1/credits` returns `total_credits` and `total_usage`. It needs a management or admin key and returns 403 for ordinary inference keys, so a gateway using a student's ordinary key should not rely on it.
- The older path `/api/v1/auth/key` is not documented in the pages fetched. Use `/api/v1/key`.
- URLs: https://openrouter.ai/docs/api/api-reference/api-keys/get-current-key ; https://openrouter.ai/docs/api-reference/limits (verified 2026-12-18)

### (e) Preventing fallback or routing to paid models
- `models` array (fallback list): if the first model fails, OpenRouter tries the next in order. By default **any** error triggers fallback (context length, moderation, rate limit, downtime). You are billed at the price of the model that served the request, named in the response `model`.
  - The docs warn that a `:free` model in a fallback list can fall back to a paid model, billed at the paid rate. To stay free, list **only `:free` models**.
- `route`: not documented in the pages fetched. Do not send it.
- `provider` preferences:
  - `allow_fallbacks` (default `true`): set it to `false`.
  - `require_parameters` (default `false`): set it to `true` so the request only goes to endpoints that support `response_format` and other sent parameters.
  - `data_collection`: `"allow"` (default) or `"deny"`. `"deny"` keeps the request on providers that do not collect user data.
  - `zdr: true` limits routing to Zero Data Retention endpoints.
  - Other fields: `only`, `ignore`, `order`, `sort`, `quantizations`.
  - `max_price` is a **hard** limit: if no endpoint is within it, the request does not run. It takes `prompt` and `completion` in $ per million tokens, plus `request` and `image`. Send `{"prompt":0,"completion":0,"request":0,"image":0}` as defence in depth. The docs say endpoints with no listed per-request price count as 0 for `request`.
- `openrouter/free` used **on its own** falls back only to other free models.
- URLs: https://openrouter.ai/docs/guides/routing/model-fallbacks ; https://openrouter.ai/docs/features/provider-routing ; https://openrouter.ai/docs/features/model-routing (verified 2026-12-18)

### (f) Structured output and streaming
- Chat Completions takes `response_format: {"type":"json_schema","json_schema":{"name":..., "strict":true, "schema":{...}}}`. The Responses API uses `text.format` instead.
  - Support is set **per endpoint**, so pair it with `provider.require_parameters: true`.
  - You can filter the catalog with `supported_parameters` containing `structured_outputs`. Strict enforcement varies by provider, so always validate.
- Streaming: send `stream: true` and you get SSE.
  - Ignore comment lines starting with `:` such as "OPENROUTER PROCESSING".
  - A final chunk carrying `usage` arrives just before `[DONE]`.
  - An error mid-stream arrives as a top-level `error` with `finish_reason: "error"`, even though the HTTP status was 200.
  - The `X-Generation-Id` header carries the generation id.
  - Structured output can be streamed; the partial JSON becomes valid when complete.
- URLs: https://openrouter.ai/docs/features/structured-outputs ; https://openrouter.ai/docs/api/reference/streaming (verified 2026-12-18)

### (g) Usage and cost reporting
- Usage is now **always included** in every response. `usage: {include: true}` and `stream_options.include_usage` are deprecated and have no effect.
- Chat Completions `usage` fields:
  - `prompt_tokens`, `completion_tokens`, `total_tokens`
  - `prompt_tokens_details` (`cached_tokens`, `cache_write_tokens`, `audio_tokens`)
  - `completion_tokens_details.reasoning_tokens`
  - **`cost`** (USD charged) and `cost_details` (`upstream_inference_cost`, `upstream_inference_prompt_cost`, `upstream_inference_completions_cost`)
  - The Responses API also shows `is_byok`.
- After the fact: `GET https://openrouter.ai/api/v1/generation?id=gen-...` with Bearer auth. Fields under `data`:
  - cost: `total_cost`, `usage`, `cache_discount`, `upstream_inference_cost`
  - tokens: `tokens_prompt`, `tokens_completion`, `native_tokens_*`
  - routing: `model`, `provider_name`, `router`, `is_byok`, `provider_responses` (fallback attempts)
  - other: `finish_reason`, `streamed`, `cancelled`, `latency`, and more
- Cancellation: aborting a stream stops billing only on providers that support it. Non-streaming requests are always billed in full. For free models this doesn't matter.
- URLs: https://openrouter.ai/docs/use-cases/usage-accounting ; https://openrouter.ai/docs/api/api-reference/generations/get-generation (verified 2026-12-18)

### (h) Error codes
- **429**: `error.metadata.error_type` is `rate_limit_exceeded`. Free-model 429s carry `X-RateLimit-Limit`, `X-RateLimit-Remaining` and `X-RateLimit-Reset`. `Retry-After` appears when providers send a hint. A 429 mid-stream arrives as an SSE event with `finish_reason: "error"`. `error.metadata.provider_code` may hold the upstream code.
- **402**: check `error.metadata.limit_source`, which is one of:
  - `openrouter_credits`; if `reason` is `weight_exceeds_budget`, retrying won't help
  - `openrouter_key_limit`
  - `openrouter_in_flight_budget`, with reason `in_flight_budget_exhausted`; honour `Retry-After`
- A 402 can occur on free models if the balance is negative.
- URL: https://openrouter.ai/docs/api-reference/limits (verified 2026-12-18)

### (i) Privacy and data policy for free models
- OpenRouter does not store prompts or responses by default. Exceptions: opt-in logging, content flagged as potential CSAM, and Safety Retention endpoints. It always stores metadata such as token counts and latency.
- It samples a small number of prompts for categorization, stored anonymously unless the user opted in to training. There is an opt-in training use with a 1% discount, off by default.
- Each provider has its own policy, shown per endpoint. The account privacy settings have "separate settings for paid and free models".
- If the user opts out of training, OpenRouter will not route to providers that train.
- The docs do not say that all free models train on prompts. They do say policies vary and that "there are exceptions" to non-training. Some free-model listings state that the creator or provider logs prompts. The free-variant page itself does not cover data policy.
- Gateway rule: send `provider.data_collection: "deny"` (and optionally `zdr: true`). Tell students that some free endpoints may then be unavailable and that the request fails rather than falling back.
- URLs: https://openrouter.ai/docs/guides/privacy/provider-logging ; https://openrouter.ai/docs/guides/privacy/data-collection (verified 2026-12-18)

---

## 2. GitHub Models: retired, not usable

- The official docs say that as of 30 July 2026 GitHub Models "has been fully retired". The playground, model catalog, inference API and BYOK are "no longer available to any customer". The docs point to Azure/Microsoft AI Foundry and GitHub Copilot instead.
- The changelog of 1 July 2026 announced the retirement, with brownouts on 16 and 23 July. The changelog of 30 July 2026 confirmed it.
- The REST reference pages for inference and catalog now show only the retirement notice. Endpoint, token permission, rate-limit tiers, structured output, streaming and data retention are **not documented** any more. Those questions are moot.
- Verdict: **not feasible.** Remove it from the gateway.
- URLs (verified 2026-12-18):
  - https://docs.github.com/en/github-models
  - https://docs.github.com/en/github-models/use-github-models/prototyping-with-ai-models
  - https://docs.github.com/en/rest/models/inference
  - https://docs.github.com/en/rest/models/catalog
  - https://blog.github.com/changelog/2026-07-30-github-models-is-now-retired/
  - https://github.blog/changelog/2026-07-01-github-models-is-being-fully-retired-on-july-30-2026/ (seen in search results)

---

## 3. GitHub Copilot

- **An official API exists: the Copilot SDK.**
  - It was announced in public preview on 2 April 2026. A changelog index lists it as generally available from 2 June. Its docs cover deploying to production.
  - Languages: TypeScript, Python, Go, .NET, Java, Rust.
  - For backend services, you run the Copilot CLI in headless server mode (`copilot --headless --port ...`), loopback only by default, and the SDK connects to it.
  - For shared servers, the multi-tenancy docs recommend `mode: "empty"` and warn against the default `copilot-cli` mode.
- **Authentication options:**
  - **GitHub OAuth App or GitHub App, per user.** The server exchanges the code for a user token (`gho_` / `ghu_`, or fine-grained `github_pat_`; classic `ghp_` is unsupported). It passes a per-session token, so requests run under that user's identity and are charged to **that user's Copilot plan**. "Copilot subscription required." Rate limits are per user. The app must store and refresh tokens.
  - **Server-to-server.** A GitHub App installation token, billed to the organization. GA per a changelog of 3 December 2026.
  - **BYOK.** Billed by the model provider.
- **Billing:**
  - Since 1 June 2026 Copilot uses usage-based billing with GitHub AI Credits. Plans: Free, Student, Pro, Pro+, Max, Business and Enterprise.
  - Free and Student include an allowance with auto model selection only; the amount is not stated on the plans page.
  - After the allowance, individuals can set a budget, charged at $0.01 per AI credit. Whether a budget exists by default is not documented, and neither is whether Free or Student users can buy extra usage.
  - Annual Pro and Pro+ subscribers stay on legacy premium requests ($0.04 per extra request) until renewal.
  - Whether SDK usage consumes AI credits is not documented on the individual billing page. The SDK docs only say a subscription is required.
  - **No API returns a per-request price or confirms that a call cost $0.** Not documented.
- **Terms:**
  - The Copilot section of the Additional Products terms only points to the governing terms: the Generative AI Services Terms, or Section J of the GitHub Terms of Service.
  - The pages fetched contain no explicit clause on using Copilot tokens outside supported clients (not documented there).
  - The general ToS lets GitHub suspend API access for abuse or excessive use, at its sole discretion.
  - Unofficial "Copilot as an OpenAI API" proxies are not supported by GitHub. Community threads report suspensions, but those threads are not policy text.
- **Verdict for a hosted LMS:**
  - Technically feasible **only** through the official SDK with per-user OAuth.
  - **Not feasible under STRICT ZERO-COST:** the cost lands on the student's plan, it cannot be shown to be $0 through an API, and overage is possible if a budget is set.
  - Do not use any reverse-engineered Copilot token proxy.
- URLs (verified 2026-12-18):
  - https://docs.github.com/en/copilot/how-tos/copilot-sdk
  - https://docs.github.com/en/copilot/how-tos/copilot-sdk/auth/authenticate
  - https://docs.github.com/en/copilot/how-tos/copilot-sdk/setup/github-oauth
  - https://docs.github.com/en/copilot/get-started/plans
  - https://docs.github.com/en/copilot/concepts/billing-and-usage/individuals/billing
  - https://docs.github.com/en/copilot/concepts/billing/copilot-requests
  - https://docs.github.com/en/site-policy/github-terms/github-terms-for-additional-products-and-features
  - Seen in search results: https://docs.github.com/en/copilot/how-tos/copilot-sdk/set-up-copilot-sdk/backend-services ; https://docs.github.com/en/copilot/how-tos/copilot-sdk/setup/multi-tenancy ; https://blog.github.com/changelog/2026-04-02-copilot-sdk-in-public-preview/ ; https://blog.github.com/changelog/2026-12-03-github-copilot-server-to-server-authentication-is-now-generally-available/ ; https://blog.github.com/changelog/2026-06-01-updates-to-github-copilot-billing-and-plans/

---

## 4. Google Gemini API

Note: the ai.google.dev/gemini-api/docs/* URLs now redirect (301) to aistudio.google.com/docs/*.

- **Free tier exists.** It needs an active project or a free trial; some projects need verification.
  - The pricing page lists many Flash, Flash-Lite, Live, TTS and Transcribe models with free input and output on the Free Tier. Pro-class, image and Batch/Flex/Priority options are not free.
  - The model list changes, so check it at the time you use it.
- **Rate limits:**
  - Measured in RPM, TPM (input) and RPD, and sometimes IPM or TPD. Limits apply **per project**, not per key. RPD resets at midnight Pacific.
  - Tiers: Free, then Tier 1, 2 and 3 (automatic upgrade).
  - Actual limits appear in the AI Studio dashboard and are "not guaranteed".
  - Exceeding a limit returns HTTP 429 `RESOURCE_EXHAUSTED`. Prepaid credits at $0 return 402.
- **Billing:**
  - The tier is set per billing account. A key in a billing-linked project is on the **paid** tier and is charged. Unlinking returns the project to free.
  - **There is no documented API to tell whether a key is free-tier**; the AI Studio UI shows it.
- **Price via API:** no.
  - The native `GET /v1beta/models` returns `name`, `baseModelId`, `version`, `displayName`, `description`, `inputTokenLimit`, `outputTokenLimit`, `supportedGenerationMethods`, `temperature`, `maxTemperature`, `topP`, `topK` and `thinking`. There is no price or free-tier field.
  - The OpenAI-compatible `/models` has no pricing either.
- **OpenAI-compatible endpoint:** base URL `https://generativelanguage.googleapis.com/v1beta/openai/` with the API key as Bearer. It supports `chat/completions`, `stream: true`, `response_format` with a schema via `parse`, and `GET /models`.
- **Structured output:** JSON Schema supported, a subset only, and it can be streamed.
- **Data use:**
  - Unpaid Services: prompts and responses are used to improve products, human reviewers may read them, and "Do not submit sensitive, confidential, or personal information".
  - Paid: not used to improve products.
  - **Users must be 18+.** Apps aimed at or likely used by under-18s are prohibited.
  - Serving users in the EEA, Switzerland or UK requires Paid Services.
  - These matter for a university LMS: minors, FERPA-style data, and international students.
- Verdict: free tier exists, but the price **cannot be verified via API** and the key's tier cannot be detected. A student key from a billed project would be charged silently. **Not allowed under strict zero-cost.**
- URLs (verified 2026-12-18):
  - https://aistudio.google.com/docs/rate-limits
  - https://aistudio.google.com/docs/pricing
  - https://aistudio.google.com/docs/billing
  - https://aistudio.google.com/docs/openai
  - https://aistudio.google.com/docs/structured-output
  - https://aistudio.google.com/api-reference/models
  - https://aistudio.google.com/docs/terms
  - Original ai.google.dev URLs, which redirect: https://ai.google.dev/gemini-api/docs/rate-limits ; https://ai.google.dev/gemini-api/docs/pricing ; https://ai.google.dev/gemini-api/terms

---

## 5. Groq

- **Free tier:** a "Free Plan" with its own limits table. Upgrading to the Developer plan needs a valid payment method, which implies Free needs none; the docs don't say so outright. Charges apply to Developer-tier usage.
- **Rate limits:**
  - Measured in RPM, RPD, TPM, TPD (plus ASH and ASD for audio), per model, **per organization**.
  - Headers: `x-ratelimit-limit-requests` and `x-ratelimit-remaining-requests` (RPD), `x-ratelimit-limit-tokens` and `x-ratelimit-remaining-tokens` (TPM), `x-ratelimit-reset-*`.
  - Exceeding a limit returns 429 with `retry-after` in seconds.
  - The extracted table did not clearly separate Free from Developer numbers, so the exact free numbers are unconfirmed; check the account limits page.
- **OpenAI-compatible base URL:** `https://api.groq.com/openai/v1`.
  - These fields return 400: `logprobs`, `logit_bias`, `top_logprobs`, `messages[].name`, and `n` other than 1.
  - A Responses API is also available.
- **Models endpoint:** `GET https://api.groq.com/openai/v1/models` with Bearer auth. Response fields are not documented. **Pricing is not exposed via the API**; it appears only on the docs Models page as "PRICE PER 1M TOKENS".
- **Structured output:** `response_format` `json_schema`. `strict: true` (constrained decoding) works only on a few models, e.g. `openai/gpt-oss-20b` and `openai/gpt-oss-120b`. Other models get JSON Object mode. **Streaming is not supported with Structured Outputs**, and neither is tool use.
- **Data:**
  - By default Groq does not retain inference data. It may log temporarily for troubleshooting or abuse investigations, up to 30 days.
  - ZDR is available to all customers in Data Controls. Data is stored in US GCP.
  - Training use is not documented on that page.
- **Billing or plan via API:** not documented; the Dashboard only.
- Verdict: free plan exists, but the price and plan **cannot be verified via API**. **Not allowed under strict zero-cost.**
- URLs (verified 2026-12-18):
  - https://console.groq.com/docs/rate-limits
  - https://console.groq.com/docs/openai
  - https://console.groq.com/docs/models
  - https://console.groq.com/docs/structured-outputs
  - https://console.groq.com/docs/your-data
  - https://console.groq.com/docs/billing-faqs

---

## 6. Ollama

- **OpenAI-compatible API** at `http://localhost:11434/v1/`.
  - Endpoints: `/v1/chat/completions`, `/v1/completions`, `/v1/models`, `/v1/embeddings`, `/v1/responses` (non-stateful), and audio.
  - Streaming is supported, with `stream_options.include_usage`.
  - An API key must be sent but is ignored locally.
- **Structured output:** native `format` (JSON schema) on `/api/chat`. The docs say `response_format` also works via the OpenAI API but give no example of the type. Ollama's cloud does not support structured outputs.
- **Network reach:**
  - By default Ollama binds to `127.0.0.1:11434`, so a remote LMS server cannot reach it.
  - Exposing it requires the user to act: set `OLLAMA_HOST` (e.g. `0.0.0.0:11434`), or put it behind a proxy or tunnel. The docs give examples for Nginx, ngrok (`--host-header="localhost:11434"`) and Cloudflare Tunnel.
  - Built-in authentication is not documented, so exposure is risky.
- **CORS:** by default Ollama allows cross-origin requests from `127.0.0.1` and `0.0.0.0`. Other origins, such as the LMS web origin or `chrome-extension://*`, must be added to `OLLAMA_ORIGINS`.
- **Implication:**
  - The only practical zero-cost route is **browser-side**. The LMS page, running on the student's machine, calls `http://localhost:11434`, after the student adds the LMS origin to `OLLAMA_ORIGINS`.
  - Browser limits on an HTTPS page calling an HTTP localhost (mixed content, local-network-access prompts) are **not documented by Ollama**. Test this in the target browsers.
- **Ollama Cloud models** (signed-in, or `https://ollama.com/v1` with `OLLAMA_API_KEY`):
  - Free or paid status and free-plan limits are not documented on the cloud page, which points to a Usage page for "balances, plans".
  - Ollama says "We do not use them to train models".
  - **Treat cloud models as excluded under strict zero-cost.**
- URLs (verified 2026-12-18): https://docs.ollama.com/faq ; https://docs.ollama.com/api/openai-compatibility ; https://docs.ollama.com/capabilities/structured-outputs ; https://docs.ollama.com/cloud

---

## Matrix

| Provider | Official API | Auth | Free usage | Price verifiable via API | Structured output | Streaming | Data/training note | Billing risk | Verdict for strict zero-cost |
|---|---|---|---|---|---|---|---|---|---|
| OpenRouter | Yes, OpenAI-style `https://openrouter.ai/api/v1/chat/completions` | Bearer API key (student's) | `:free` variants and `openrouter/free`; 20 RPM; 50 RPD (<10 credits bought) or 1000 RPD (≥10) | **Yes.** `GET /api/v1/models` `pricing.*` strings `"0"`; response `usage.cost`; `GET /api/v1/generation?id=` `total_cost` | Yes, `response_format` `json_schema` (per endpoint; use `require_parameters`) | Yes (SSE, final usage chunk) | No storage by default; provider policies vary, some free endpoints log or train; use `data_collection:"deny"` / `zdr:true` | Low if you send only `:free` ids (or `openrouter/free`), no paid models in `models`, `allow_fallbacks:false`, `max_price` 0; 402 possible if balance is negative | **Feasible (primary)** |
| GitHub Models | **Retired 30 Jul 2026** | n/a | n/a | n/a | n/a | n/a | n/a | n/a | **Not feasible (service gone)** |
| GitHub Copilot | Copilot SDK (GA per changelog), per-user OAuth or server-to-server | `gho_`/`ghu_`/fine-grained `github_pat_` per user; GitHub App installation token | Free and Student plans have an AI-credit allowance (amount not stated) | **No** (no per-call price API) | Not documented for SDK | Not documented in pages read | Governed by GitHub AI terms (not detailed here) | Charges the student's plan; overage at $0.01/credit if budget set; org billing for server-to-server | **Not feasible for strict zero-cost** (possible only as an opt-in "user pays" mode) |
| Google Gemini | Yes, native + OpenAI-compatible `.../v1beta/openai/` | API key (Bearer for OpenAI-compatible) | Free tier on many Flash/Lite models, per-project RPM/TPM/RPD | **No** (no price field; key tier not detectable via API) | Yes (JSON Schema subset) | Yes | Free tier: used to improve products, human review; 18+ only; EEA/UK/CH users need Paid | High: a key from a billed project is charged silently | **Not feasible under strict rule** |
| Groq | Yes, OpenAI-compatible `https://api.groq.com/openai/v1` | Bearer API key | Free Plan, per-org limits | **No** (pricing only on docs page) | Yes (`strict` on few models); **not with streaming** | Yes (not with structured output) | No retention by default; up to 30 days for abuse/troubleshooting; ZDR option; training not documented | Developer plan is pay-as-you-go; plan not detectable via API | **Not feasible under strict rule** |
| Ollama (local) | Yes, OpenAI-compatible `http://localhost:11434/v1` | None (dummy key) | Free (student's own hardware) | n/a (no provider charge for local models; cloud models excluded) | Yes (`format` schema; `response_format`) | Yes | Stays on the student's machine | None for local models; Ollama Cloud models unverified | **Feasible only browser-side** (LMS origin in `OLLAMA_ORIGINS`); not reachable from the server |

---

## Implementation facts

### OpenRouter
1. **Catalog check before every call (cached):** `GET https://openrouter.ai/api/v1/models`, no auth. Allow a model only if `id` ends with `:free` and every `pricing` key (`prompt`, `completion`, `request`, `image`, `web_search`, `internal_reasoning`, `input_cache_read`, `input_cache_write`) is the string `"0"` and `overrides` is absent or all-zero. Reject `"-1"`. Prices are $ per token.
2. **Request body guard:** `model` set to one free id (or `openrouter/free`). Never send a `models` array containing a non-`:free` id. Send `provider: {"allow_fallbacks": false, "require_parameters": true, "data_collection": "deny", "max_price": {"prompt":0, "completion":0, "request":0, "image":0}}` (`max_price` is a hard limit in $ per million tokens). Optionally add `"zdr": true`. Don't send `route`, which is not documented.
3. **Verify after the call:** check the response `model` (it must be the allowed free id) and `usage.cost == 0` (usage is always returned; `usage.include` is deprecated). For an audit, `GET /api/v1/generation?id=<gen-id>` returns `data.total_cost`, `model`, `provider_name`, `is_byok`, `provider_responses`. The id is in `X-Generation-Id` or the response `id`. If the cost is ever non-zero, raise an alert and disable the key.
4. **Key status:** `GET https://openrouter.ai/api/v1/key` returns `data.usage`, `limit`, `limit_remaining`, `is_free_tier` ("has paid for credits before"), and `free_model_daily_requests.{limit,used,remaining}`. `rate_limit` is deprecated and always -1.
5. **Errors and limits:** 429 has `error.metadata.error_type = "rate_limit_exceeded"` and the headers `X-RateLimit-Limit`/`-Remaining`/`-Reset`. 402 has `error.metadata.limit_source` (`openrouter_credits` | `openrouter_key_limit` | `openrouter_in_flight_budget`), and a negative balance gives 402 even on free models. Limits are 20 RPM and 50 or 1000 RPD. In a stream, an error arrives as `finish_reason: "error"` with HTTP 200. Structured output uses `response_format: {"type":"json_schema","json_schema":{"name","strict":true,"schema"}}`.

### GitHub Models
1. The service was **retired on 30 July 2026**. The playground, catalog, inference API and BYOK are unavailable to everyone. Remove the provider and any `models.github.ai` code paths.
2. No official endpoint, token permission, rate-limit tier or data statement is documented any more. Every such question is "not documented / service retired".
3. GitHub's suggested alternatives are Microsoft/Azure AI Foundry (paid) and GitHub Copilot. The Copilot route is the Copilot SDK, per-user OAuth, charged to the user's plan, with no API to verify a $0 price.
4. Any LMS course material that tells students to use GitHub Models tokens is out of date and should be changed.
5. The Copilot SDK is the only official GitHub inference route for third-party servers. It needs a Copilot subscription per user (or org billing via server-to-server), and the docs warn against the default `copilot-cli` mode on shared servers. It fails the strict zero-cost rule.
