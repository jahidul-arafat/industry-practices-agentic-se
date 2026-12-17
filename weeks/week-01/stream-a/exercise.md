# Group exercise: who does what when a citizen service goes online

[← Stream A session plan](session-plan.md)

**Time:** 35 minutes (Block 4 of the session)
**Groups:** 4 or 5 students
**Tools:** one laptop per group with an AI chat assistant, plus the projector for sharing
**No paper, no whiteboard.** The AI produces the map. Your group's job is to check it, explain it and improve it.

## Which AI assistant to use

Any one of these works. All are free.

- **GitHub Copilot Chat** in VS Code, or at <https://github.com/copilot> in the browser (sign in with your GitHub account).
- **The local model** (`qwen2.5-coder` with Ollama), if someone in the group has already set up Track 2.
- Another free AI chat assistant, if the first two are not ready yet.

Do not paste any real personal data. The scenario below is invented.

## The scenario

A city corporation wants citizens to apply for a **trade licence renewal online**, instead of visiting the office.
A software company has won the contract. The system must go live in six months.

Today, a shop owner fills in a paper form, a clerk checks it, an inspector visits the shop, an officer approves it, and the shop owner pays at a bank.

Your group must produce a map of **who does what** to deliver this project, from the contract to the first month after go-live.

## The five steps

Agents do the labour; your group brainstorms, understands, explains and decides.
Every exercise in this course follows the same five steps: **Ask → Inspect → Explain → Challenge and improve → Log.**

### Step 1. Ask (5 minutes)

One person types. Everyone agrees the prompt first. Start from this prompt and improve it:

```text
A city corporation in Bangladesh is moving trade licence renewal online.
A software company has six months to deliver it.
List every role involved, on the client side, the company side, the users, and others.
Then make a table: roles as rows, and these stages as columns:
Contract, Requirements, Design, Build and test, Acceptance, Go-live and training, First month of support.
In each cell write R (responsible), C (consulted) or leave it empty.
Finally, list the three biggest risks to the project, with one reason each.
```

Save the prompt. You will put it in the AI usage log.

### Step 2. Inspect (8 minutes)

Read the whole answer together. Do not accept it yet. Check:

- **Missing roles.** Are front-desk clerks, field inspectors, the bank, trainers, the help desk and the client's IT team there?
- **Users vs client.** Are citizens and front-line officers separate from the officer who signs the contract?
- **Wrong marks.** Is any R or C clearly wrong? For example, developers "responsible" for user acceptance.
- **Vague risks.** "Technical issues" is vague. "The inspector may resist because the system tracks visits" is specific.
- **Local fit.** Does it fit a Bangladeshi city corporation, or is it a generic Western answer?

Mark every problem you find. Each member must find at least one.

### Step 3. Explain (7 minutes)

Each member takes **one** part of the map and explains it to the group in their own words:

- what that role does in the project;
- why it is marked R or C at each stage;
- what would go wrong if that role were missing.

If nobody can explain a part, it is a sign the part is weak or wrong.

### Step 4. Challenge, improve and decide (7 minutes)

Pick the two most important problems from Step 2. Ask the AI to fix them. For example:

```text
You missed the field inspector and the bank. Add them.
Also, risk 2 is too vague. Rewrite it for the inspector role, with a concrete reason.
```

Read the new answer. Did it really improve? Did it break anything else?
Then answer these three questions **yourselves**, without the AI:

1. Which **one** role, if unavailable or unhappy, could stop the whole project?
2. Where is the **biggest handover** between two people, where information could be lost?
3. Which stage will the company most likely **underestimate**? Why?

### Step 5. Log and share (8 minutes)

1. Save the final map and your three answers as one document (for example a shared Google Doc or a Markdown file).
   Once your team repository exists (Stream B, this week), add it as `docs/week-01-who-does-what.md`.
2. Add one row to the AI usage log: tool, prompt, what you accepted, what you changed, how you checked it.
   Until the repository exists, keep the row in the same document.
3. Two or three groups show their map on the projector and present in **two minutes**:
   - one thing the AI got **wrong** and how you found it;
   - your answer to question 1.

Other groups add one role or risk that the presenting group missed.

## Debrief guide (for the Stream A lead)

Points to draw out:

- What did the AI get wrong, and who noticed? Praise the groups that found mistakes, not the groups with the longest tables.
- AI assistants usually list developers and managers well, but forget **inspectors, front-desk clerks, the bank, trainers, help-desk staff, and the client's own IT team**. These people decide whether the system is used.
- The **client is not the user**. The officer who signs the contract may never use the system. The clerk who uses it every day was perhaps never asked.
- Big **handovers** (business analyst to developer, company to client IT, old paper process to new system) are where projects fail.
- The stages usually underestimated are **requirements**, **acceptance**, and **go-live and training**.
- The lesson of the method: the AI produced a map in seconds. The value came from the group checking it, explaining it and fixing it. That is the job of an engineer in the age of AI.
- Connect to the next weeks: Week 2 (thinking before building), Week 3 (understanding users), and Week 4 (as-is process).

**[Orangebd case: in a real citizen-service project, which role did the team forget to involve at first, and what happened?]**

## What a good result shows

- At least 10 roles, from both the client side and the company side.
- Citizens and front-line officers as separate roles.
- Support and training after go-live, not only building.
- At least two mistakes found in the AI's first answer, and fixed.
- Three clear, specific risk answers written by the group.
- One AI usage log row with the prompt.
