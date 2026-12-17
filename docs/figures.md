# Interactive figures in every README

Every `README.md` in the course starts with a figure. The figure is a static image in the README. Clicking it opens an **interactive** version on GitHub Pages, where each box can be clicked to show details and a link to the right file.

GitHub does not run scripts inside a README, so the interactive version lives on GitHub Pages:
https://thinking-automata.github.io/industry-practices-agentic-se/

## How it works

`tools/figures/build_figures.py` (Python standard library only) builds every figure:

| Output | Purpose |
|---|---|
| `docs/interactive/<slug>.html` | Interactive page: clickable boxes, detail panel, keyboard support, light and dark mode |
| `docs/figures/<slug>.svg` | Static preview shown in the README |
| The README itself | A clickable preview between `<!-- figure:start -->` and `<!-- figure:end -->` |

The course map and the outline weeks (3–14) are built from data inside the script.

## Adding a figure to a README

Put a `figure.json` file next to the `README.md`, then run:

```bash
python3 tools/figures/build_figures.py
```

`figure.json` format:

```json
{
  "title": "Week 1 · Stream B: team formation and agent setup",
  "subtitle": "Click any step.",
  "lanes": ["Setup", "Agent work", "Evidence"],
  "nodes": [
    {"id": "s1", "lane": 0, "col": 0, "kind": "b", "label": "Install Track 1",
     "detail": "GitHub Copilot in VS Code and Copilot CLI.", "link": "setup/macos.md"}
  ],
  "edges": [["s1", "s2"], ["s2", "s3", "optional label"]]
}
```

- `lane` is the row (0 = top); `col` is the column (0 = left).
- `kind` sets the colour: `a` Stream A, `b` Stream B, `ai` AI does the work, `gate`, `evidence`.
- `label` is short (about 45 characters at most). Put the explanation in `detail`.
- `link` is relative to the README; the interactive page turns it into a GitHub link.
- Keep figures to 3–4 lanes and up to 6 columns so the README image stays readable.

Commit `figure.json`, the README, and the generated files in `docs/interactive/` and `docs/figures/` together.
