# Weekly journey format

A **journey** is a week's front door for students: a colourful spiral of 4–10 steps, opened one card at a time.
It replaces "everything at once" with "do this one thing next". The full week pages stay one click away ("More detail").

To add one, write `weeks/week-NN/journey.json`. The shared renderer (`portal/journey.js`, `portal/journey.css`) does the rest.
It appears at `/journey/week-NN` in the course image (`course-portal`) and at `journey/week-NN.html` on the course website.

## Do this

1. Copy [weeks/week-01/journey.json](../weeks/week-01/journey.json) into your week folder and change the steps.
2. Check it: `python3 tools/check_journey.py`.
3. Rebuild the site: `bash tools/build_site.sh`.
4. Put "Start here → Week NN journey" at the top of the week README's **Do this** list,
   linking to `https://thinking-automata.github.io/industry-practices-agentic-se/journey/week-NN.html`.

## The file

```json
{
  "format": 1,
  "week": 1,
  "title": "Week 1 journey",
  "intro": "Nine small steps. Click the glowing step, do it, then press Mark done.",
  "more_detail": "README.md",
  "milestones": [
    {
      "id": "setup", "label": "Set up", "title": "Set up your laptop", "kind": "step", "minutes": 45,
      "why": "The free AI agents must run on your laptop before the lab.",
      "do": ["Install Docker Desktop.", "Follow the guide for your computer.", "Run the setup check."],
      "dont": ["Don't ignore a FAIL line."],
      "done_when": "The setup check shows no FAIL lines.",
      "tabs": [{"text": "macOS", "href": "stream-b/setup/macos.md"}, {"text": "Windows", "href": "stream-b/setup/windows.md"}]
    },
    {
      "id": "quiz", "label": "Quiz", "title": "Take the quiz", "kind": "submission", "minutes": 25,
      "why": "...", "do": ["..."], "done_when": "...",
      "submit": {"what": "The graded Week 1 quiz", "where": "The course LMS"},
      "links": [{"text": "Practice set 1", "href": "practice:1"}, {"text": "Course LMS", "href": "lms:"}]
    }
  ]
}
```

| Field | Rule (checked by `tools/check_journey.py`) |
|---|---|
| `format`, `week`, `title` | `1`; the week number of the folder; title up to 60 characters |
| `intro`, `more_detail` | Optional. One or two sentences (up to 200 characters); the page "More detail" opens (default `README.md`) |
| `milestones` | 4 to 10 steps, in the order students do them |
| `id`, `label` | Unique id (lowercase, digits, dashes); `label` is the short name on the spiral, up to 18 characters |
| `title`, `kind`, `minutes` | Card title up to 48 characters; `step` or `submission` (something students hand in); time estimate 1–180 |
| `why` | One sentence, up to 120 characters |
| `do` | 1 to 3 short steps, each up to 100 characters |
| `dont` | Optional, at most 2 items, each up to 90 characters |
| `done_when` | One line, up to 90 characters: how students know they finished |
| `submit` | Submissions only: `what` (up to 90) and `where` (up to 100). Say where: usually the LMS |
| `links`, `tabs` | At most 2 links; a set of up to 3 tabs (for example macOS, Windows, Linux) counts as one |

Every text has sentences of at most 20 words. Links are paths relative to the week folder (an `#anchor` must match a heading),
`https://…` addresses, `practice:1` (the week's public practice set) or `lms:` (the course LMS).

## Writing good cards

- Write for a first-year student who reads English as a second language. Short words, short sentences.
- Explain any jargon in a few words the first time, for example "pull request (a change for review)".
- One card is one sitting. If a card needs more than 3 steps, split it into two milestones.
- "You're done when" must be something students can check themselves.
- Mark a step `submission` only when something is handed in, and say exactly what and where.

## How the page behaves

- Each step is **coming up** (white), **do this now** (a gently pulsing ring) or **done** (a tick). Circles are steps; diamonds with a flag are hand-ins.
- Colours come from a colour-blind-safe palette with no orange. Every step also has a number and a text label, so colour is never the only cue.
- "Mark done → Next" moves a dot along the spiral to the next step and opens its card. Only one card is open at a time.
- Progress is saved in the browser (`localStorage`), so it survives a reload. "Reset my progress" clears it. Nothing is sent anywhere.
- It works with the keyboard (Tab, arrow keys, Enter) and screen readers, and with no animation when the system asks for reduced motion.
- It has no external files or libraries, so it works offline in the course image.

[← Week layout](week-layout.md) · [Quiz format](quiz-format.md)
