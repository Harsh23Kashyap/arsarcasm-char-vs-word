# website

Static site for the char against word comparison on ArSarcasm. It shows 10 redacted test tweets (4 where only the char model is right, 2 where only the word model is right, 2 char false alarms, 2 both right), marks character pieces and word boxes, compares the two arms against the evidence, and exports a case as JSON.

- `npm ci`, then `npm run build` (runs build/project_data.py, then vite; output in dist/).
- `npm run check`: build/check_projection.py compares dist/data.json with claims.json, results/evaluation/primary.json and build/cases.json.
- `python3 tools/check_export.py <export.json>`: checks an exported case against the site data.
- build/make_cases.py refits both sealed arms and rewrites build/cases.json; it needs the dataset and is not part of the normal build.
- Base path: SITE_BASE (default "./").
