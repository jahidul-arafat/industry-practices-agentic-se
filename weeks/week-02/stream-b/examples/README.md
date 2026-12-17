# Week 2 examples: trade licence renewal (fictional)

<!-- figure:start -->
<a href="https://thinking-automata.github.io/industry-practices-agentic-se/interactive/week-02-stream-b-examples.html"><img src="../../../../docs/figures/week-02-stream-b-examples.svg" alt="Week 2 examples: trade licence renewal (fictional). Click to open the interactive version." width="100%"></a>

*Click the figure to open the interactive version.*
<!-- figure:end -->

A complete, fictional sample: three interviews, the agent's grouping, the cross-check, and the reviewed results.
Everything here is invented for teaching; it is not Orangebd client data.

## Do this

1. Copy this folder somewhere you can write (in the image: `cp -r /course/weeks/week-02/stream-b/examples /workspace/week2-examples`).
2. Ask the local model: `python3 ask_local.py prompts/01-group-notes.txt interview-quotes.csv > agent-themes.csv`.
3. Cross-check it: `python3 affinity.py interview-notes.csv --compare agent-themes.csv`.
4. Compare with the [real agent runs](agent-run/README.md) and decide what to keep.

| Page | What it is |
|---|---|
| [Files and walkthrough](files.md) | Every file, step by step, with real output |
| [Saved prompts](prompts/README.md) | The six prompts for this week |
| [Real agent runs](agent-run/README.md) | What small and large local models got wrong |
| [Problem canvas](problem-canvas.md) · [Stakeholder map](stakeholder-map.md) | The reviewed results |

[← Stream B](../README.md) · [Experiments →](../experiments.md)
