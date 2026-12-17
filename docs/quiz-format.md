# Quiz format (v2)

Every complete week has one public **practice set** in this repo, and two more practice sets plus the **graded quiz** in a private repo:

```
weeks/week-NN/practice/set-1.json    practice set 1: the ONLY quiz file in this public repo
weeks/week-NN/practice/figures/      images used by its questions (any folder next to the file works)
weeks/week-NN/practice/set-2.json    practice sets 2 and 3: ONLY in the private repo agentic-se-assessments (LMS only)
weeks/week-NN/quiz.json              graded quiz: ONLY in the private repo
```

**Graded quizzes and practice sets 2–3 never go in this repo.** See [assessments](assessments.md) for where they live and how they reach the LMS.
`tools/check_quiz.py` fails if it finds one here.

The [course LMS](../lms/README.md) imports both kinds. New quizzes arrive **locked**; a teacher unlocks them.
In LMS 2.0 a teacher can also write a quiz in the portal or import a format-2 file (or the .xlsx question bank) into any course.
Graded quizzes allow 1 attempt (the teacher can allow 2, or give one student an extra attempt).
Practice sets allow 5 attempts and show the score and explanations straight away.
The course website and the course image also show the single-choice and true/false questions of practice set 1, checked in the browser.

## The file

```json
{
  "format": 2,
  "kind": "practice",
  "set": 1,
  "week": 1,
  "title": "Week 1 practice set 1: How industry really works",
  "time_limit_minutes": 15,
  "pass_mark": 60,
  "questions": [
    {
      "id": "q01",
      "type": "single",
      "co": "CO1",
      "topic": "Stream A · ownership",
      "question": "A teammate's AI agent changed a file nobody on the team can explain. What should happen before merging?",
      "options": ["Merge it: the tests pass", "Someone reads the diff and explains it, or the change is rejected", "Ask the agent to merge it", "Merge it and fix it later"],
      "answer": 1,
      "explanation": "Nothing is merged that nobody can explain. Passing tests is not enough."
    }
  ]
}
```

| Top-level field | Rule |
|---|---|
| `format` | `2`. Files without it are format 1 and still valid. |
| `kind` | `practice` (in `practice/set-K.json`; set 1 public, sets 2–3 private) or `graded` (in `quiz.json`, private) |
| `set` | Practice sets only: `1`, `2` or `3`, matching the file name |
| `sample` | Optional `true`: marks a sample set (shown with a "sample" label) |
| `week`, `title` | Week number (1–14 for this course; up to 52 in the LMS) and the title students see |
| `time_limit_minutes`, `pass_mark` | Optional. Over-time submissions are accepted but flagged to the teacher. |

Every question has `id` (unique in the file), `type`, `question` and `explanation`.
Optional on every question: `co` (CO1–CO7), `topic`, `points` (default 1) and `figure`.
A question without `type` is a single-choice question, so format 1 files still work.

## Question types

| `type` | Extra fields | Marked |
|---|---|---|
| `single` | `options` (2+ texts), `answer`: index from 0 | automatically |
| `multiple` | `options`, `answer`: list of indexes; `partial_credit`: true/false | automatically; with partial credit, wrong ticks cancel right ones |
| `true_false` | `answer`: `true` or `false` | automatically |
| `matching` | `pairs`: `[["left", "right"], …]` (2+); optional `distractors`: extra right items | automatically, credit per pair (set `partial_credit: false` for all-or-nothing) |
| `ordering` | `items`: 3+ texts **in the correct order** (students see them shuffled) | automatically, all-or-nothing (or `partial_credit: true`) |
| `short_answer` | `accepted`: list of accepted answers; optional `case_sensitive` | automatically; case, extra spaces and end punctuation are ignored |
| `fill_blank` | `question` with `___` for each blank; `blanks`: one list of accepted answers per blank | automatically, credit per blank |
| `open` | `rubric` for the teacher; optional `sample_answer` | by the teacher, in the LMS |

Examples of every type: the LMS test set [lms/tests/fixtures/…/set-1.json](../lms/tests/fixtures/content/weeks/week-01/practice/set-1.json) (made-up questions).

## Figures

Any question can show an image: `"figure": {"src": "figures/chart.svg", "alt": "What the image shows, in words"}`.
`src` is relative to the quiz file and must stay inside its folder. Use PNG, JPG, GIF, SVG or WebP.
`alt` is required. It is read by screen readers and printed in downloaded scripts.
For a figure-based question, ask about something the student must read from the image.

## Writing good questions

- Graded quiz: 12–15 questions, about half Stream A and half Stream B. Practice set: 5–15.
- Mix the types. Use `open` for one or two judgement questions, not more: a teacher marks each one.
- Test understanding and judgement, not memory. Prefer short scenarios ("A teammate…", "The agent produced…").
- Many questions should be about **judging agent output**: what to check, what to decide, when to use the local model.
- Wrong options must be believable. Avoid "all of the above" and "none of the above".
- Spread the correct single-choice answers across positions.
- Plain English, sentences under 30 words. The explanation says why the answer is right and why the most tempting wrong option is wrong.

## Checking a quiz

```bash
python3 tools/check_quiz.py
```

With no arguments it checks every practice set in this repo. Pass file names to check graded quizzes in your clone of the private repo.
It uses the same engine as the LMS, so a file that passes here imports cleanly.
