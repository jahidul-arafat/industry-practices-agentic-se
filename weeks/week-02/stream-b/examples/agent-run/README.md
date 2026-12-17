# Real agent runs on the sample notes

<!-- figure:start -->
<a href="https://thinking-automata.github.io/industry-practices-agentic-se/interactive/week-02-stream-b-examples-agent-run.html"><img src="../../../../../docs/figures/week-02-stream-b-examples-agent-run.svg" alt="Real agent runs on the sample notes. Click to open the interactive version." width="100%"></a>

*Click the figure to open the interactive version.*
<!-- figure:end -->

Unedited output from two local models on the fictional notes, with the cross-check report for each.
Use it to learn what to look for before you trust your own agent.

## Do this

1. Open a run's output, then its cross-check report.
2. Find the problem: grouping by speaker, invented IDs, missed themes or invalid Mermaid.
3. Read the [run-by-run notes](runs.md) and decide what you would do.

| Run | Output | Cross-check |
|---|---|---|
| 1. 3B model groups notes | [themes](llama3.2-3b-themes.csv) | [report](compare-llama3.2-3b.txt) |
| 2. 3B model, challenged | [themes](llama3.2-3b-themes-v2.csv) | [report](compare-llama3.2-3b-v2.txt) |
| 3. 14B model groups notes | [themes](qwen2.5-14b-themes.csv) | [report](compare-qwen2.5-14b.txt) |
| 4. 3B stakeholder map | [draft](llama3.2-3b-stakeholder-map-draft.md) | [notes](runs.md#run-4-stakeholder-map-draft-llama323b) |

[← Examples](../README.md)
