# LLD: analytics

**Modules**: `analytics.py` (course and team views, CSV), `learner.py` (individual student), `grades.py` (weighted totals),
`static/analytics.js`, `static/charts.js`.
**Tables**: read-only over attempts, submissions, form responses, peer responses, teams.

**Flows**: Analytics → scope (course, team, individual student) → category → period; every number is computed from the
records at request time (no cache), with a CSV of the same view; students see one view at a time of their own data.
"Explain these results" phrases the same figures (built-in, or a user's own AI with the figures only).

**Limits**: staff preview records are left out of statistics; demo data never appears in a real course.
