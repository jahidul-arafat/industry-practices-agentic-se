# LLD: the demonstration environment

**Modules**: `demo/content.py`, `demo/seed.py` (Builder), `demo/service.py` (build, clock, snapshots, validation),
`demo/ownership.py` (owned rows, leaks, fingerprint), `demo/guide.py`, `routes/demo.py`.
**Tables**: `demo_envs`, `demo_mail`, `demo_snapshots`, and `demo_env_id` on `users`, `courses`, `terms`.

**Ownership**: explicit ids at the roots; every other row is owned through its foreign keys. Reset and restore delete only
owned ids; `leaks()` must be empty; course 1's fingerprint is compared before and after.

**Flows**: Demo Centre → create or load a stage (Week 1, 3, 6, 10, 12, done) → switch persona (admin only, audited, a real
session as the persona) → DEMO MODE banner → return (re-checks the presenter). The demo clock shifts demo dates only. Demo mail
is captured in the demo inbox.

**Failures**: the Centre's controls refuse a persona session; personas have no password and cannot be given one.
