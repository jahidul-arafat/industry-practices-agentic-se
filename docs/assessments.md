# Assessments: where the weekly quizzes live

For instructors. This page holds no questions.

The **graded weekly quiz** and **practice sets 2 and 3** of each week are private, so students cannot read their answer keys.
They live in the private repo [thinking-automata/agentic-se-assessments](https://github.com/thinking-automata/agentic-se-assessments)
(ask Jahidul Arafat for access), at `weeks/week-NN/quiz.json` and `weeks/week-NN/practice/set-2.json`, `set-3.json`.
Students see them only after logging in to the [course LMS](../lms/README.md).

**Practice set 1** of each week is public and lives in this repo at `weeks/week-NN/practice/set-1.json`.
The LMS, the course website and the course image all offer it.

## Publish a graded quiz or a private practice set

1. Write it in the [quiz format](quiz-format.md) in your clone of the private repo; commit and push it there.
2. From this repo, run `tools/sync_assessments.sh`. It checks every quiz, copies them with rsync over SSH to the LMS server's private folder and imports them.
3. The quiz arrives **locked**. Unlock it in the LMS (Teacher → Quizzes) when the class is ready.

Never put a `quiz.json`, `set-2.json` or `set-3.json` in this repo, a slide, the website or a chat: `tools/check_quiz.py`, `.gitignore` and the image builds refuse them.

[← Quiz format](quiz-format.md) · [Course LMS](../lms/README.md)
