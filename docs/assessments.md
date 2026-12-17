# Assessments: where the weekly quizzes live

For instructors. This page holds no questions.

The **graded weekly quiz** of each week is private, so students cannot read the answer key before they sit it.
It lives in the private repo [thinking-automata/agentic-se-assessments](https://github.com/thinking-automata/agentic-se-assessments)
(ask Jahidul Arafat for access), at `weeks/week-NN/quiz.json`. Students take it only in the [course LMS](../lms/README.md).

**Practice sets** are public and live in this repo at `weeks/week-NN/practice/set-K.json` (up to 3 per week).
The LMS, the course website and the course image all offer them.

## Publish a graded quiz

1. Write it in the [quiz format](quiz-format.md) in your clone of the private repo; commit and push it there.
2. From this repo, run `tools/sync_assessments.sh`. It checks every quiz, copies them with rsync over SSH to the LMS server's private folder and imports them.
3. The quiz arrives **locked**. Unlock it in the LMS (Teacher → Quizzes) when the class is ready.

Never put a `quiz.json` in this repo, a slide, the website or a chat: `tools/check_quiz.py` and the image builds refuse it.

[← Quiz format](quiz-format.md) · [Course LMS](../lms/README.md)
