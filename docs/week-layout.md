# Week folder layout

Every week lives in `weeks/week-NN/`. An outline week has only `README.md`. A complete week uses the layout below, so students and instructors always know where to look.

```
weeks/week-NN/
  README.md                 week overview: goals, schedule, links, checklist
  stream-a/
    README.md               session plan for the Stream A lead (about 2 hours)
    discussion-questions.md
    exercise.md             in-class exercise with timings
  stream-b/
    README.md               lab plan for the Orangebd SME (about 1 hour + mentor time)
    setup/
      macos.md              step-by-step setup, copy-paste commands
      windows.md
      linux.md              Ubuntu/Debian first; Fedora notes where different
    scripts/                setup checks or helpers (bash for macOS/Linux, PowerShell for Windows)
    examples/               small worked examples students can run
    experiments.md          numbered hands-on experiments, each with expected result
  homework.md               team and individual tasks, due date, how it is assessed
  slides/
    week-NN-slides.tex      Beamer source
    week-NN-slides.pdf      compiled slides for the class
```

## Writing rules

- Plain English for second-language readers. One idea per sentence. Split sentences over 30 words.
- Follow the learning method in [agentic-toolchain.md](agentic-toolchain.md): the AI does the work, students explain it. No whiteboard, sticky-note or paper activities. Every exercise uses the five steps Ask → Inspect → Explain → Challenge and improve → Log.
- Stream A teaching stays non-technical: no code, no tool training. Its exercises use an AI chat assistant for brainstorming and mapping, then students discuss and critique the output.
- Stream B uses only the free toolchain (GitHub Copilot, local Ollama + Aider). Claude Code may appear only as an optional, sponsored extra.
- Stream B is technical and every command must work on macOS, Windows and Linux. Test commands before committing.
- Every experiment states what students should see when it works, and what to do if it does not.
- Homework links to the Gate it feeds and to the templates in `/templates`.
- Real Orangebd case slots in Stream A are marked **[Orangebd case: …]** for the Stream A lead to fill.
- Write "Orangebd" (not OrangeBD).
- Slides: about 10–15 frames, Beamer `metropolis` theme, compiled to PDF and committed with the source.
