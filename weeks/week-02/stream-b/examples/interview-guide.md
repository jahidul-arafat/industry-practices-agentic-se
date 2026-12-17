# Interview guide (sample): trade licence renewal

> **Fictional example.** The city corporation, people and numbers are invented for teaching. Use this file as a model for your own team's guide.
>
> **How to use it this week:** ask the **local model** to adapt it to your problem (your problem pack is a client document, so it stays local). Then inspect the draft: remove leading or future-tense questions, keep the consent script word for word, and get your mentor's approval. The interview itself is human: no AI in the room.

[← Examples](README.md)

**Problem area:** renewing a trade licence at Nodipar City Corporation (fictional)
**Team:** Team 0 (sample)
**Mentor:** sample mentor
**Interviews planned:** 3 (one shop owner, one licence officer, one accounts clerk)

## Goal of these interviews

Understand how a shop owner renews a trade licence today, step by step.
Find where time and money are lost, and why.
We are **not** testing a solution idea.

## Roles in each interview

| Role | Job |
|---|---|
| Lead | Asks the questions. Keeps time. |
| Note-taker | Types exact quotes on a laptop. Marks guesses with "[G]". |
| Observer (optional) | Watches body language, documents and the place. |

Never send more than three students to one interview.

## Opening script (2 minutes)

> "Thank you for meeting us. We are final-year students at MBSTU working with Orangebd.
> We want to learn how trade licence renewal works today, from your point of view.
> There are no right or wrong answers. We are not selling anything, and we cannot promise any change.
> We will take written notes. Your name will not appear in our notes or reports.
> You can stop at any time or skip any question.
> Is it all right if we continue and take notes?"

Write "consent: yes" and the time at the top of your notes.
If the person says no, thank them and leave.
Do not record audio unless the person clearly agrees and your mentor has approved it.

## Questions (about 25 minutes)

Use open questions. Ask about real past events.
You do not need to ask every question. Follow the person's story.

**Warm-up**

1. Can you tell me a little about your work and how long you have done it?

**The last real event**

2. Tell me about the last time you renewed (or handled) a trade licence. Where did it start?
3. What happened next? (Repeat until the story ends.)
4. Which documents did you need? Can you show me one?
5. How long did the whole process take, from start to finish?

**Pain and workarounds**

6. What was the hardest or slowest part?
7. What did you do when something went wrong?
8. Do you know anyone who does it differently? How?

**Wider view**

9. Who else is involved that we have not talked about?
10. If you could change one thing, what would it be? (Ask this last. Treat the answer as a clue, not a requirement.)

**Follow-up prompts to use any time**

- "Why is that?"
- "Can you give me an example?"
- "What happened after that?"
- "How did that make you feel?"
- (Silence: wait three seconds.)

## Closing (2 minutes)

- "Is there anything we should have asked but did not?"
- "Who else should we talk to?"
- "May we contact you again if we have a short question?"
- Thank the person.

## Questions we must NOT ask

| Leading question | Why it is bad |
|---|---|
| "Would you use a mobile app for this?" | Asks about the future and suggests our idea. |
| "Isn't the queue the worst part?" | Puts the answer in their mouth. |
| "The officers are slow, right?" | Invites blame and makes officers defensive. |

## After the interview (within 24 hours)

1. Give the note-taker's raw notes to the **local model** and ask it to structure them into `research/interviews/interview-NN-<role>.md`: quotes, observations, guesses (marked `[G]`), follow-up questions.
2. Ask it to replace names, phone numbers, NID numbers and shop names with codes such as S1, O1, A1. Then check every line yourselves: nothing personal may remain.
3. The interviewers read the result and decide: is every quote really what the person said?
4. Add one row per useful quote to `research/quotes.csv` (columns `note_id,interview,stakeholder,quote`).
5. Let the local model propose themes, cross-check them with `affinity.py --compare`, and write the verified tags into `research/notes.csv` (see [section 2](README.md#2-let-the-local-model-group-the-notes-then-verify)).
6. Put findings in `research/findings.md` (titles, labels, note IDs, no quotes) and let Copilot CLI open the GitHub Issues, one approved command at a time.
