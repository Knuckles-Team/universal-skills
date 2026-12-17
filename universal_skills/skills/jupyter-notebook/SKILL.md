---
name: jupyter-notebook
description: >-
  Create, scaffold and edit Jupyter notebooks (`.ipynb`) for experiments,
  explorations and tutorials. Use when the user asks for a notebook; prefer the
  bundled templates and run the helper script `new_notebook.py` to generate a
  clean starting notebook.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '14157364ecc86c8b5af67223f29f30d32f1cd9886afc4ba2e1e40cd19ea56f2c'
  version: '1.9.0'
  author: Knuckles-Team
  domain: system
  skill_type: skill
  tags: [jupyter, notebook, python, data-science, research]
---
# Jupyter Notebook

## Overview

- Experiments and exploratory analysis
- Tutorials and teaching-oriented walkthroughs

Prefer the bundled templates and the helper script for consistent structure and fewer JSON mistakes.

## When to use
- Create a new `.ipynb` notebook from scratch.
- Convert rough notes or scripts into a structured notebook.
- Refactor an existing notebook to be more reproducible and skimmable.
- Build experiments or tutorials that will be read or re-run by other people.

## Decision tree
- If the request is exploratory, analytical, or hypothesis-driven, choose `experiment`.
- If the request is instructional, step-by-step, or audience-specific, choose `tutorial`.
- If editing an existing notebook, treat it as a refactor: preserve intent and improve structure.

<!-- spec:begin -->
## Goal

Create, scaffold and edit Jupyter notebooks (`.ipynb`) for experiments, explorations and tutorials. Use when the user asks for a notebook; prefer the bundled templates and run the helper script `new_notebook.py` to generate a clean starting notebook.

## Steps

1. Lock the intent by choosing the notebook kind, `experiment` or `tutorial`, and writing down the objective, audience and definition of done.
   - Run: `experiment`
   - Verify: Verify that the kind matches the Decision tree above.
2. Scaffold from the template with the helper script instead of hand-authoring raw notebook JSON.
   - Run: `ls output/jupyter-notebook/`
   - Verify: Verify that `ls output/jupyter-notebook/` lists the new `.ipynb` file.
3. Fill the notebook with small, runnable cells, each focused on one step and preceded by a short markdown cell.
   - Run: `python3 -c "import json,sys; json.load(open(sys.argv[1]))" <notebook>.ipynb`
   - Verify: Verify with `python3 -c "import json,sys; json.load(open(sys.argv[1]))" <notebook>.ipynb` that the file is still valid JSON.
4. Apply the right pattern from `references/experiment-patterns.md` or `references/tutorial-patterns.md`.
   - Run: `references/experiment-patterns.md`
   - Verify: Verify that the notebook follows the section order that reference describes.
5. When editing an existing notebook, make targeted edits and preserve the structure (read `references/notebook-structure.md` before touching raw JSON).
   - Run: `references/notebook-structure.md`
   - Verify: Verify with `git diff --stat <notebook>.ipynb` that only the intended cells changed.
6. Run the notebook top to bottom with `jupyter nbconvert --to notebook --execute <notebook>.ipynb --output /tmp/check.ipynb` and walk the final pass in `references/quality-checklist.md`.
   - Run: `jupyter nbconvert --to notebook --execute <notebook>.ipynb --output /tmp/check.ipynb`
   - Verify: Verify that the command exits 0, or say explicitly that execution was not possible and how to validate locally.

## Outputs

- Verify that the command exits 0, or say explicitly that execution was not possible and how to validate locally.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: Verify that the kind matches the Decision tree above | Stop, read the output of `experiment`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: Verify that `ls output/jupyter-notebook/` lists the new `.ipynb` file | Validate with `python3 -c "import json,sys; json.load(open(sys.argv[1]))" <notebook>.ipynb`, fix the reported line using `references/notebook-structure.md` |
| Step 3 fails | The check did not hold: Verify with `python3 -c "import json,sys; json.load(open(sys.argv[1]))" <notebook>.ipynb` that the file is still valid JSON | Validate with `python3 -c "import json,sys; json.load(open(sys.argv[1]))" <notebook>.ipynb`, fix the reported line using `references/notebook-structure.md` |
| Step 4 fails | The check did not hold: Verify that the notebook follows the section order that reference describes | Validate with `python3 -c "import json,sys; json.load(open(sys.argv[1]))" <notebook>.ipynb`, fix the reported line using `references/notebook-structure.md` |
| Step 5 fails | The check did not hold: Verify with `git diff --stat <notebook>.ipynb` that only the intended cells changed | Validate with `python3 -c "import json,sys; json.load(open(sys.argv[1]))" <notebook>.ipynb`, fix the reported line using `references/notebook-structure.md` |
| Step 6 fails | The check did not hold: Verify that the command exits 0, or say explicitly that execution was not possible and how to validate locally | Stop, read the output of `jupyter nbconvert --to notebook --execute <notebook>.ipynb --output /tmp/check.ipynb`, fix the input it names and run the step again. |
<!-- spec:end -->

```bash
uv run --python 3.12 python scripts/new_notebook.py \
  --kind experiment \
  --title "Compare prompt variants" \
  --out output/jupyter-notebook/compare-prompt-variants.ipynb
```

```bash
uv run --python 3.12 python scripts/new_notebook.py \
  --kind tutorial \
  --title "Intro to embeddings" \
  --out output/jupyter-notebook/intro-to-embeddings.ipynb
```

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| `new_notebook.py` cannot find a template | Run from the wrong directory | Run it from this skill's directory so `assets/experiment-template.ipynb` resolves, or pass the absolute script path |
| `nbconvert` reports a missing kernel or module | `jupyterlab` and `ipykernel` are not installed | Run `uv pip install jupyterlab ipykernel`, then re-run the nbconvert command |
| Notebook fails to open after a raw edit | Invalid JSON from a hand edit | Validate with `python3 -c "import json,sys; json.load(open(sys.argv[1]))" <notebook>.ipynb`, fix the reported line using `references/notebook-structure.md` |

## Templates and helper script
- Templates live in `assets/experiment-template.ipynb` and `assets/tutorial-template.ipynb`.
- The helper script loads a template, updates the title cell, and writes a notebook.

Script path:
- `scripts/new_notebook.py` (relative to this skill's own directory)

## Temp and output conventions
- Use `tmp/jupyter-notebook/` for intermediate files; delete when done.
- Write final artifacts under `output/jupyter-notebook/` when working in this repo.
- Use stable, descriptive filenames (for example, `ablation-temperature.ipynb`).

## Dependencies (install only when needed)
Prefer `uv` for dependency management.

Optional Python packages for local notebook execution:

```bash
uv pip install jupyterlab ipykernel
```

The bundled scaffold script uses only the Python standard library and does not require extra dependencies.

## Environment
No required environment variables.

## Reference map
- `references/experiment-patterns.md`: experiment structure and heuristics.
- `references/tutorial-patterns.md`: tutorial structure and teaching flow.
- `references/notebook-structure.md`: notebook JSON shape and safe editing rules.
- `references/quality-checklist.md`: final validation checklist.
