# AI tools policy

AI tools are part of how software is built today. This course teaches you to use them well and honestly.

## Rules

1. **AI first.** AI assistants and agents are the main way of working in this course, from Week 1, in both streams. Brainstorming, diagrams, documents and code are made with AI, not on paper or whiteboards. Your job is to direct, check and explain the work. See the [learning method and free toolchain](../docs/agentic-toolchain.md). All required tools are free (GitHub Copilot, a local Ollama model with Aider; Lovable's free plan in Week 7).
2. **You are responsible.** You own anything you submit, whoever or whatever produced it. "The AI wrote it" is never an excuse for a bug, a wrong fact or a security hole.
3. **Log it.** Record AI use every week in your team's [AI usage log](../templates/ai-usage-log.md): tool, purpose, what you accepted, what you changed, and how you checked it.
4. **Verify it.** AI output goes through the same review and tests as any other work. Check facts against a source. Run the code. Read the diff.
5. **Protect data.** Never paste passwords, API keys, tokens or real personal data into an AI tool. Use the anonymised data your mentor provides.
6. **Understand it.** In the viva you will explain your own contribution. Work you cannot explain counts against you.
7. **Agents work safely.** Agents work on a branch, never on `main`. Read every diff before accepting it. Approve commands one at a time; never use auto-approve modes. Interview notes and client documents go only to the local model.

## What a good log entry looks like

| Date | Who | Tool | Purpose | Accepted | Changed | How checked |
|---|---|---|---|---|---|---|
| 2027-01-12 | Rahim | Claude (chat) | Group interview notes into themes | 4 of 6 themes | Merged two overlapping themes; removed one with no evidence | Matched every theme to at least two quotes in our notes |
