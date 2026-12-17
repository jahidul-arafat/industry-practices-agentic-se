# Reference hello checks

<!-- figure:start -->
<a href="https://thinking-automata.github.io/industry-practices-agentic-se/interactive/week-01-stream-b-examples-hello-reference.html"><img src="../../../../../docs/figures/week-01-stream-b-examples-hello-reference.svg" alt="Week 1 · Reference hello checks (Experiment 4). Click to open the interactive version." width="100%"></a>

*Click the figure to open the interactive version.*
<!-- figure:end -->

In [Experiment 4](../../experiments.md#experiment-4-the-agent-writes-the-hello-checks-and-a-test-pairs-20-min), the agent writes the hello checks and their tests for you.
These files are **one** correct answer, for mentors and for comparison afterwards.
Do not copy them into your team repository before you have done the experiment.

| File | What it does |
|---|---|
| `hello.py` | Prints the Python version and `OK`; fails on Python older than 3.10 |
| `test_hello.py` | Three unit tests for `is_supported()` |
| `hello.js` | Prints the Node.js version and `OK`; fails on Node.js older than 20 |
| `hello.test.js` | Three tests for `isSupported()` using the built-in `node:test` runner |

Run them from a folder that contains `hello/` with these files:

```bash
python3 hello/hello.py
python3 -m unittest discover -s hello -v
node hello/hello.js
node --test hello/hello.test.js
```

Your agent's version does not need to match these files line by line.
It must meet the same specification and pass the same kind of tests.
