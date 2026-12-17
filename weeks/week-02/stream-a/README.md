# Week 2, Stream A: Thinking before building

<!-- figure:start -->
<a href="https://thinking-automata.github.io/industry-practices-agentic-se/interactive/week-02-stream-a.html"><img src="../../../docs/figures/week-02-stream-a.svg" alt="Week 2 · Stream A: Thinking before building. Click to open the interactive version." width="100%"></a>

*Click the figure to open the interactive version.*
<!-- figure:end -->

**Lead:** Md. Shamim Hossain (Orangebd)
**Length:** 2 hours (120 minutes)
**Format:** talk, discussion, AI-assisted team exercise, role-play. The lead's teaching is non-technical: no code and no tool training.

**How students learn (whole course):** agents do the labour; students brainstorm, understand, explain and decide. The course prepares graduates of 2028 onward, who will work alongside agents every day.
No whiteboards, sticky notes or paper.
In the exercise, teams brainstorm with an AI chat assistant, then discuss, critique and explain what it produced.
Every activity follows five steps: **Ask → Inspect → Explain → Challenge and improve → Log.**
See the [learning method](../../../docs/agentic-toolchain.md).

[← Week 2 overview](../README.md) · [Discussion questions](discussion-questions.md) · [In-class exercise](exercise.md)

## Why this session matters

In Week 1 teams received a real (anonymised) Orangebd problem.
Most students will now want to start designing screens or choosing a database.
This session slows them down on purpose.
Good engineers first make sure they are solving the right problem.
A perfect solution to the wrong problem is still a failure.

## Learning goals

By the end of the session students can:

1. Explain why a client request is not the same as the client's problem.
2. Break a problem down to its basic facts (first principles).
3. Use the iceberg model to look past events to patterns, structures and beliefs.
4. Spot a feedback loop and an unintended consequence in a real service.
5. Use the 5 Whys to move from a symptom to a likely root cause.
6. Tell an open question from a leading question, and rewrite a leading one.
7. Run a short stakeholder interview with consent, good listening and no selling.

These goals support course outcome CO2 (frame the right problem) and prepare teams for their own interviews in Stream B this week.

## Before the session

- Bring two or three real Orangebd stories for the case slots below.
- Share the [exercise](exercise.md) link with every team before class.
- Arrange the room so teams of 4–5 can sit together, with at least one laptop per team.
- Each team needs an AI chat assistant set up in Week 1: Copilot Chat in VS Code, the local model (`ollama run qwen2.5-coder:3b`), or a free cloud assistant. The exercise case is fictional, so any of these may be used.
- Ask a Stream B SME or teaching assistant to drive the projector laptop for the two live AI demos. You lead the discussion; you do not need to operate the tool.
- Make sure the Week 1 problem packs are with each team.

## Timed agenda

| Time | Minutes | Block | Method |
|---|---|---|---|
| 0:00 | 10 | 1. Opening: "What did your client ask for?" | Whole class; answers typed into a shared document |
| 0:10 | 15 | 2. Problem before solution | Talk + **[Orangebd case 1]** |
| 0:25 | 10 | 3. First principles | Talk + quick pair task |
| 0:35 | 20 | 4. Systems thinking: iceberg, loops, side effects | Talk + **[Orangebd case 2]** |
| 0:55 | 5 | Break | |
| 1:00 | 15 | 5. Asking the right questions: 5 Whys; open vs leading | Talk + live AI demo, class critiques |
| 1:15 | 30 | 6. Exercise: AI drafts 5 Whys, iceberg and interview questions; teams critique and explain; human role-play | Teams ([exercise.md](exercise.md)) |
| 1:45 | 10 | 7. Running a stakeholder interview well | Talk + **[Orangebd case 3]** |
| 1:55 | 5 | 8. Close and link to Stream B | Whole class |

## Block 1. Opening (10 min)

Ask each team: "In one sentence, what did your client ask for?"
Each team types its sentence into a shared document shown on the projector (for example a Markdown file in the course repo, or a shared online document).
Then ask: "Is that the problem, or is that a solution someone already picked?"
Leave the question open. You come back to it at the end.

## Block 2. Problem before solution (15 min)

**Key points**

- A client request often arrives as a solution: "We need an app", "We need a dashboard".
- Behind every request is a problem the client feels. Our first job is to find it.
- The cost of a wrong problem grows over time. A wrong idea is cheap to change in Week 2. It is very expensive to change in Week 12.
- A good problem statement names who is affected, what hurts, and why it matters. It does not name a technology.
- Example: "Build a mobile app for trade licences" is a solution. "Shop owners lose two working days renewing a licence because they must visit the office three times" is a problem.

**[Orangebd case 1: a client asked for one thing, but the real problem was different. For example, a request for a new software system where the real cause was an approval step or a missing form. Say what the client asked for, what the team found, and what was finally built.]**

Ask the class: "What would have happened if the team had built exactly what was asked?"

## Block 3. First principles (10 min)

**Key points**

- First-principles thinking means breaking a problem into basic facts that you know are true.
- Then you build up again from those facts, instead of copying how it was done before.
- Useful questions: "What must be true here?", "What is only a habit?", "Why does this step exist?"
- Many steps in government services exist because of an old rule, an old form or an old technology. Some are still needed. Some are not.
- First principles do not mean "ignore the rules". Laws and policies are real constraints. Write them down.

**Pair task (3 min):** Take one step in your team's problem, for example "the applicant must bring a printed copy". Ask: what is the basic need behind this step? Is there another way to meet that need?

## Block 4. Systems thinking (20 min)

**Key points: the iceberg model**

A visible problem is only the tip of an iceberg.

| Level | Question | Example (a citizen complaint service) |
|---|---|---|
| Event (what we see) | What happened? | A citizen's complaint was not answered for 30 days. |
| Pattern | What keeps happening? | Complaints about drainage are always the slowest. |
| Structure | What causes the pattern? | Drainage complaints go to a department with no named owner. Paper files move by hand. |
| Mental model | What beliefs keep the structure in place? | "Complaints are a nuisance, not a service." "Nobody checks response times." |

Fixing only the event ("answer this one complaint") does not stop the next one.
Lasting change usually needs a change in structure or in beliefs.

**Key points: feedback loops**

- A reinforcing loop makes something grow. Example: slow replies → citizens complain again and again → more complaints in the queue → even slower replies.
- A balancing loop pulls things back to a level. Example: a supervisor sees a long queue → adds staff for a week → queue goes down → staff go back to other work.
- Ask: "Where is the loop? What would break it?"

**Key points: unintended consequences**

- Every change to a system has side effects. Some are bad.
- Example: a rule says "close every complaint within 7 days". Staff start closing complaints without solving them, to meet the target. The number looks good. Citizens are angrier.
- A good engineer asks: "If we do this, who might behave differently? What could get worse?"

**[Orangebd case 2: a change in a real system that had a side effect nobody expected. For example, an online form that moved the queue from the office counter to a phone helpline, or a target that changed staff behaviour. What was the loop? How was it found?]**

## Break (5 min)

## Block 5. Asking the right questions (15 min)

**Key points: the 5 Whys**

- Start from the problem you see. Ask "Why?" Then ask "Why?" about the answer. Repeat about five times.
- Stop when you reach a cause you can act on, or when the answer leaves your system.
- Each answer should be a fact or a reasonable guess you can check, not a person to blame.
- "Because Karim is lazy" is not a root cause. "Because nobody is told when a file reaches their desk" is.
- A real problem often has more than one chain. That is fine. Draw two chains.

**Live AI demo (5 min).** The SME on the projector laptop asks an AI chat assistant:

> "Do a 5 Whys analysis for this symptom: shop owners queue for three hours to renew a trade licence. Mark each answer as fact or guess."

The class does the thinking. Ask:

- "Which step is a guess dressed up as a fact?"
- "Did it blame a person, or name a technology as the cause?"
- "Where would you stop, and why?"

Ask the SME to type one correction from the class and let the AI redo the chain.
Then compare it with this chain:

1. They come in person.
2. Payment can only be made at the counter.
3. The office has no online payment link.
4. The payment system and the licence system are separate.
5. Nobody owns joining them.

Show that the root cause (no owner for joining two systems) is very different from the symptom (long queue).
Make the point of the method: the AI produced a chain in seconds, but only the people in the room could judge it.

**Key points: open vs leading questions**

| Leading (avoid) | Open (use) |
|---|---|
| "Wouldn't an app make this easier?" | "Tell me about the last time you renewed your licence." |
| "Is the waiting time your biggest problem?" | "What is the hardest part of this process for you?" |
| "You use the online form, right?" | "How did you submit your application?" |
| "Don't you think the officers are slow?" | "What happens after you hand in your file?" |

- A leading question puts the answer in the person's mouth. You learn your own idea back.
- Ask about real past events ("the last time…"), not opinions about the future ("would you use…?").
- Follow up with "Why?", "Can you show me?", "What happened next?"
- Silence is a tool. Wait three seconds after an answer. People often add the most useful detail then.

## Block 6. Exercise (30 min)

Teams run the in-class [exercise](exercise.md):

- Part 1 (10 min): the AI drafts a 5 Whys chain for a citizen-service complaint; the team inspects, explains and corrects it.
- Part 2 (8 min): the AI drafts an iceberg and a feedback loop; the team challenges it.
- Part 3 (12 min): the AI drafts interview questions and a persona brief; students run a **human** role-play in threes; the AI then critiques the questions that were asked.

Walk between teams. Ask any student to explain one line of the AI's answer in their own words.
Stop any team that accepts the AI's first answer without a change.
Stop any team that keeps a technology as a root cause.

## Block 7. Running a stakeholder interview well (10 min)

**Key points**

1. **Prepare.** Know who you are meeting and why. Bring 6–8 open questions. Your mentor arranges the contact.
2. **Ask for consent.** Say who you are, why you are asking, how notes will be used, and that names will not appear. Ask: "Is it all right if I take notes?" Do not record audio without clear permission.
3. **Listen more than you talk.** Aim for the stakeholder talking 80% of the time.
4. **Do not sell.** You are there to learn, not to pitch an idea. Do not promise a system, a date or a fix.
5. **Ask for stories and examples.** "Show me the form you use." "Walk me through yesterday."
6. **Write down their words.** Quote exactly where you can. Mark your own guesses separately.
7. **Close well.** Thank them. Ask: "Is there anything I should have asked?" and "Who else should we talk to?"
8. **Respect people.** Government officers and citizens may worry about blame. Protect their identity. Never share raw notes outside the team and mentor.

**[Orangebd case 3: an interview at a government office that went well or badly. What did the team learn that no document showed? What mistake did a junior engineer make, and how was it fixed?]**

## Block 8. Close (5 min)

Go back to the shared document from Block 1.
Ask each team to restate their sentence as a problem, not a solution. They may ask the AI for three alternative wordings and must decide which one is right, and why.
Tell them:

- This week in Stream B they will plan and run real interviews with their mentor.
- They will record findings and questions as GitHub Issues and fill problem canvas v1.
- Their individual reflection is due before Week 3 (template: [weekly reflection](../../../templates/weekly-reflection.md)).

## Individual reflection

Every student writes a short reflection (about 200 words) using the [weekly reflection template](../../../templates/weekly-reflection.md).
Suggested focus for this week: "One thing I believed about our problem on Monday that I now doubt."
Save it in the team repo as `reflections/<github-username>/week-02.md`.
See [homework](../homework.md).

## Further reading (optional)

- Donella Meadows, *Thinking in Systems: A Primer*, Chelsea Green, 2008.
- Rob Fitzpatrick, *The Mom Test*, 2013 (how to ask questions people cannot lie to you about).
- Tim Brown, *Change by Design*, revised ed., Harper Business, 2019 (course reading list).
