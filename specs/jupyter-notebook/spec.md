# US-JUPYTER-NOTEBOOK — Create and scaffold Jupyter notebooks

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `SYSTEM-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/jupyter-notebook/`
Part: skills.library — Skill library
Depends-on: new_notebook.py helper script, bundled templates.
Code: `tests/test_jupyter_notebook.py`

## User Scanners & Testing

### User Story 1 - Scaffold Jupyter notebooks from templates (Priority: P1)

A developer needs to create, scaffold, or edit Jupyter notebooks (.ipynb) for experiments, explorations, or tutorials using bundled templates and the helper script new_notebook.py for consistent structure.

**Acceptance Scenarios**.

1. **Given** a notebook intent, **When** the developer loads jupyter-notebook, ** Then** it locks the intent by choosing the notebook kind (experiment or tutorial) per the decision tree, writes down the objective/audience/definition-of-done, and scaffolds from the template with new_notebook.py (ls output/jupyter-notebook/ lists the new .ipynb file).

## Edge Cases

- new_notebook.py not found: check scripts/ directory.
- Template missing: ask user to provide one.
- Output directory missing: create it and retry.

## Requirements

- **FR-001**: The workflow invokes two steps: lock intent, scaffold from template. Rows: `US-JUPYTER-NOTEBOOK-R001`, `US-JUPYTER-NOTEBOOK-R001.1` to `.2`.
- **FR-002**: The workflow enforces the decision tree (experiment/tutorial/refactor). Rows: `US-JUPYTER-NOTEBOOK-R002`.
- **FR-003**: The workflow uses bundled templates. Rows: `US-JUPYTER-NOTEBOOK-R003`.

## Success Criteria

- **SC-001**: The workflow locks intent and scaffolds from template. Rows: `US-JUPYTER-NOTEBOOK-R001.1` through `.2`.
- **SC-002**: Notebook kind matches the decision tree. Rows: `US-JUPYTER-NOTEBOOK-R002`.

## Assumptions

- new_notebook.py script and bundled templates are available.

## Why a new spec

No spec owns the jupyter-notebook skill that creates and scaffolds Jupyter notebooks.

## Scope and interfaces

In scope: the jupyter-notebook skill and its two steps.

Out of scope: the individual notebook content, the new_notebook.py script, and the bundled templates.
