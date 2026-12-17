# Weekly MCQ quiz format

Every complete week has a `quiz.json` next to its `README.md` (for example `weeks/week-01/quiz.json`).
The course portal in the Docker image turns it into a quiz page at `http://localhost:8080/quiz/week-01`.
Students enter their name and student ID, answer, and see their score with an explanation for every question.
Answers are marked on the server, so the answer key is never sent to the browser.

## Format

```json
{
  "week": 1,
  "title": "Week 1 quiz: How industry really works",
  "time_limit_minutes": 15,
  "pass_mark": 60,
  "questions": [
    {
      "id": "q01",
      "co": "CO1",
      "topic": "Stream A · ownership",
      "question": "A teammate's AI agent changed a file nobody on the team can explain. What should happen before merging?",
      "options": [
        "Merge it: the tests pass",
        "Someone reads the diff and explains it, or the change is rejected",
        "Ask the agent to merge it",
        "Merge it and fix it later if a user complains"
      ],
      "answer": 1,
      "explanation": "In this course nothing is merged that nobody can explain. Passing tests is not enough: a team member must read the diff, explain it and decide."
    }
  ]
}
```

| Field | Rule |
|---|---|
| `id` | Unique in the file: `q01`, `q02`, … |
| `co` | The course outcome it checks (CO1–CO7, see the course README) |
| `topic` | `Stream A · …` or `Stream B · …` |
| `options` | 4 options; exactly one is correct |
| `answer` | Index of the correct option, counting from 0 |
| `explanation` | 1–3 plain sentences: why the answer is right and the most tempting wrong option is wrong |

## Writing good questions

- 12–15 questions per week: about half Stream A, half Stream B.
- Test understanding and judgement, not memory. Prefer short scenarios ("A teammate…", "The agent produced…").
- Many questions should be about **judging agent output**: what to check, what to decide, when to use the local model.
- Wrong options must be believable. Avoid "all of the above" and "none of the above".
- Spread the correct answer across positions 0–3.
- Plain English, sentences under 30 words.

## Checking a quiz

```bash
python3 tools/check_quiz.py weeks/week-01/quiz.json
```

It checks the structure, unique ids, one valid answer per question, and how the correct answers are spread.
