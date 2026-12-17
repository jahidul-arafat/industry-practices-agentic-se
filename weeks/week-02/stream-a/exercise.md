# Week 2, Stream A: In-class exercise

**From symptom to root cause with an AI assistant, then practise the interview**

[← Stream A](README.md) · [Session plan](session-plan.md)

- **Time:** 30 minutes
- **Groups:** your project team (4–5 students), at least one laptop
- **AI tool:** any AI chat assistant set up in Week 1: Copilot Chat in VS Code, the local model (`ollama run qwen2.5-coder:3b`), or a free cloud assistant. The case below is fictional, so a cloud tool is allowed.
- **No paper, no whiteboard.** Agents do the labour. Your team brainstorms with them, understands and explains what they produced, and decides what to keep.
- **Output:** one Markdown file in your team repo: `research/week-02-class-exercise.md`. It holds the prompts, the AI's answers, your corrections, and your observer notes.

## The method

Every part uses the same five steps.

| Step | What your team does |
|---|---|
| 1. **Ask** | Give the AI the prompt below. Paste its answer into your file. |
| 2. **Inspect** | Read every line. Mark each line **OK**, **WRONG** or **GUESS**. |
| 3. **Explain** | Each member explains one line to the team: what it says, why it might be true, what could be wrong. |
| 4. **Challenge, improve and decide** | Find at least one weakness. Tell the AI exactly what is wrong and let it redo the work. Decide what to keep, reject or redirect. Keep the before and after. |
| 5. **Log** | Add one row to `AI_USAGE_LOG.md` at the end of the exercise. |

The AI is fast, but it does not know the case better than you.
You get credit for spotting what it got wrong, not for its answer.

## The case (fictional)

Copy this into your file and into every prompt.

> A citizen posts this on the city corporation's Facebook page:
>
> "I complained about the broken drain on my road 45 days ago. I got a tracking number. Nobody came. I called the hotline three times. Each time they said the complaint is 'under process'. Now the water comes into my shop when it rains. What is the point of complaining?"
>
> The city corporation has a complaint desk, a hotline and a paper register.
> Complaints are written in the register, then sent to the right department by file.
> The engineering department has a monthly target for "complaints closed".

## Part 1. 5 Whys (10 minutes)

**Ask.** Paste the case, then this prompt:

```text
Do a 5 Whys analysis for this symptom: "A drainage complaint got no action for 45 days."
Use only the facts in the case. Mark each answer F (fact stated in the case) or G (guess).
If two causes are likely at one step, show two chains.
Do not blame a person. Do not name a missing technology as a cause.
```

**Inspect.** Check every line against the case text.

- Is each **F** really stated in the case? If not, change it to **G**.
- Does any step blame a person ("the officer is lazy")?
- Does any step name a technology ("there is no app")?
- Does any step jump too far from the step before it?

**Explain.** Each member explains one "why" to the team in their own words.

**Challenge and improve.** Pick the weakest step. Tell the AI what is wrong, for example:

```text
Step 3 is a guess, not a fact. Step 4 names a missing app as the cause; ask why the work stalls instead.
Redo the chain from step 3.
```

Keep both versions in your file.
Then decide, as a team, which cause the city corporation could act on. Write one sentence on why.

## Part 2. Iceberg and feedback loop (8 minutes)

**Ask.**

```text
Using the same case, fill an iceberg model as a table with four rows:
Event, Pattern, Structure, Mental model.
Then describe one reinforcing feedback loop as a chain: A -> B -> C -> A.
Then name one unintended consequence of the "complaints closed" target.
```

**Inspect and explain.**

- Is the "Pattern" really a pattern, or just the same event again?
- Is the "Structure" a rule, flow or incentive? Or is it a person?
- Does the loop really return to its start?
- Each member explains one row of the iceberg.

**Challenge and improve.** Ask the AI one hard question, for example:

```text
Your mental model row says "staff do not care". That blames people.
What belief in the organisation would explain the structure instead?
```

Record what changed.

## Part 3. Interview questions and role-play (12 minutes)

Interviewing is a people skill.
The AI helps you prepare and review, but the role-play itself is between humans, face to face.

**Ask (2 minutes).** Two prompts:

```text
Write 8 questions for a 15-minute interview with the shopkeeper in this case.
We want to understand what happened, not test a solution.
```

```text
Write a short persona brief for a student who will play this shopkeeper in a role-play.
Include 3 facts the shopkeeper only shares if asked a good follow-up question.
Keep it under 120 words.
```

**Inspect and improve the questions (2 minutes).**
Mark each question **open** or **leading**.
Tell the AI which questions are leading and why, and let it rewrite them. Decide which version to keep.
Typical problems: "Would you use an app…?", "Isn't the hotline the worst part?", questions about the future.

**Role-play (6 minutes).** Work in threes. If you have five people, two observers share one role.

| Role | What you do |
|---|---|
| Interviewer | Run a 2-minute interview with your improved questions. Ask for consent first. |
| Stakeholder | Read the AI persona brief only. Answer honestly. Share the hidden facts only if asked a good follow-up. |
| Observer | Watch, do not write an essay: list the questions asked in short phrases (the AI cleans them up), and note tone, silences and who talked more. |

Swap roles and run up to three rounds of 2 minutes, so each of you gets a turn as interviewer.

Use this consent opening:

> "Hello, I am a student working with Orangebd. We are learning how the complaint process works. Your name will not be written anywhere. Is it all right if I take notes?"

**AI critique (2 minutes).** Paste the observer's list of questions:

```text
Here are the questions an interviewer actually asked in a practice interview.
For each one, say if it was open or leading, and suggest a better follow-up.
Which question was most likely to reveal the hidden facts?
```

**Challenge.** Do you agree with the AI's critique? Find one point where the observer saw something the AI could not (tone, silence, body language). Write it down.

## Log (at the end)

Add one row to your team's `AI_USAGE_LOG.md`, for example:

| Date | Who | Tool | Purpose | What we accepted | What we changed | How we checked it |
|---|---|---|---|---|---|---|
| 2027-01-10 | Team 0 | Copilot Chat | 5 Whys, iceberg, interview questions (Stream A exercise) | Chain 1 steps 1–2; iceberg structure row | Step 3 was a guess marked as fact; removed "no app" cause; rewrote 3 leading questions | Checked every F against the case text; observer notes |

## Debrief (in the main session, 3–5 minutes)

- What did the AI get wrong most often? (Guesses marked as facts? Blame? Technology as a cause?)
- Did any interviewer uncover a hidden fact? Which question did it?
- Where did a human see something the AI could not?

## What to keep

Commit `research/week-02-class-exercise.md` to your team repo.
Your team uses the same method on its own problem this week.
The 5 Whys for your own problem goes in section 5 of the [problem canvas](../../../templates/problem-canvas.md).
For your real problem, use only the **local model** for anything that includes interview notes (see the [AI tools policy](../../../policies/ai-tools-policy.md), rule 7).
