# LLD: the LMS assistant (built-in engine and personal AI)

**Modules**: `assist/engine.py` (tasks, priorities, estimates, summaries), `assist/answers.py`, `assist/knowledge.py`,
`assist/planner.py`, `assist/gateway.py` (the only way out), `assist/orchestrator.py` (free-model choice),
`assist/providers.py` (OpenRouter, approved endpoints), `assist/netguard.py` (outbound HTTPS guard), `assist/vault.py` (keys),
`assist/schemas.py` + `prompts.py` (versioned prompts, response validation), `assist/grading.py` (rubric suggestions).
**Tables**: `ai_connections`, `ai_endpoints`, `ai_usage`, `ai_cache`, `ai_messages`, `study_plans`, `ai_model_health`.

**Layer 1** (always on, no AI): every fact. **Layer 2** (optional, per user, on click): phrasing only.

**Request flow** (✨ button): policy (course, assessment) → no open graded quiz → consent → cache by data version → in-flight
guard → orchestrator: candidates = OpenRouter models priced $0 for every item, ranked by shared health, cooled-down ones skipped
→ for each (max 3, 25 s): re-check $0 → request (max_price 0, no fallbacks, JSON mode, reasoning off) → parse → validate
(schema; ids; every number must be one the LMS supplied; no links or markup) → a reported charge switches AI off → record usage.

**Failures**: busy, empty, data-policy and invalid replies move to the next model; auth, quota and charges stop; all failing
shows the built-in answer. Keys: Fernet with `AI_KEY_KEK`, bound to the owner, masked, never logged.
**Outbound guard**: allow-listed host, https, port 443, DNS resolved and every address public, connection pinned to the checked
address, redirects only to the same host, 25 s budget, 2 MB cap.
