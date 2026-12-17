# Reference hello checks

<!-- figure:start -->
<a href="https://thinking-automata.github.io/industry-practices-agentic-se/interactive/week-01-stream-b-examples-hello-reference.html"><img src="../../../../../docs/figures/week-01-stream-b-examples-hello-reference.svg" alt="Week 1 · Reference hello checks (Experiment 4). Click to open the interactive version." width="100%"></a>

*Click the figure to open the interactive version.*
<!-- figure:end -->

One correct answer for [Experiment 4](../../experiments.md#experiment-4-the-agent-writes-the-hello-checks-and-a-test-pairs-20-min), for mentors and for comparing after you finish.
Your agent's version does not need to match line by line.

## Do this

1. Finish Experiment 4 with your agent first.
2. Copy the four files below into a `hello/` folder.
3. Run them: `python3 -m unittest discover -s hello -v` and `node --test hello/hello.test.js`.
4. Compare with your agent's version, and explain each difference.

| File | What it does |
|---|---|
| [hello.py](hello.py) | Prints the Python version and `OK`; fails on Python older than 3.10 |
| [test_hello.py](test_hello.py) | Three unit tests for `is_supported()` |
| [hello.js](hello.js) | Prints the Node.js version and `OK`; fails on Node.js older than 20 |
| [hello.test.js](hello.test.js) | Three tests for `isSupported()` with the built-in `node:test` runner |

[← Experiments](../../experiments.md) · [Stream B](../../README.md)
