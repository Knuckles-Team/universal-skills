---
name: session-handoff
description: >-
  Create and restore comprehensive context handoff documents for agent session transfers. Use when context is getting full, a major task milestone is complete, work is pausing, or when resuming from a previous session. Do NOT use for project documentation — this is for agent-to-agent context preservation.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '9c49c04dc79a440a1cec3995fdc65e6783932ec05a95a0bab217523f4530e785'
  version: '1.9.0'
  domain: core
  skill_type: skill
  tags: [handoff, context, session, resumption, continuity, memory]
  author: Knuckles-Team
---
# Session Handoff

Scope: Create and restore comprehensive context handoff documents for agent session transfers. Use when context is getting full, a major task milestone is complete, work is pausing, or when resuming from a previous session. Triggers include "create handoff", "save state", "context is full", "I need to pause", "load handoff", "resume where we left off", or proactively after 5+ file edits or complex multi-step work. Do NOT use for project documentation — this is for agent-to-agent context preservation.

Create comprehensive handoff documents that enable a fresh agent to seamlessly continue work with zero ambiguity. Solves the long-running agent context exhaustion problem.

---

## The workstream path first

When arbora is connected (see the `canopy` skill), the handoff lives in the shared workstream of
this workspace, so any coding harness on the same workspace picks it up:

1. **Hand off:** call `write` with `op="workstream.checkpoint"` and params
   `harness_session_id` (this session), `summary` (2000 characters or fewer:
   what was done, what is left, the decisions taken), `run_ids` (open runs) and
   `trigger="manual"`.
2. **Resume:** call `ask` with `op="workstream.get"` and `workspace_root` set to
   the current working directory. Continue from its last checkpoint and note
   the other attached sessions.

Use the local handoff file below only when the door is unreachable.

---

## Capabilities

1.  **Scaffold Generation** — Auto-scaffolds handoff documents with system, git, and file context.
2.  **Handoff Validation** — Performs secret-scanning, placeholder checks, and quality scoring.
3.  **Staleness Scoring** — Calculates divergency metrics based on git timeline and files.
4.  **Episodic Memory Integration** — Double-writes handoffs as markdown and Arbora knowledge nodes.

---

<!-- spec:begin -->
## Goal

Create and restore comprehensive context handoff documents for agent session transfers.

## Steps

1. Pick the mode (create or resume) from the user's request.
   - Run: `generate_scaffold`
   - Verify: Verify that exactly one branch is chosen: `generate_scaffold` for create or `locate_handoffs` for resume.
2. Create the scaffold with `python scripts/create_handoff.py <task-slug>`.
   - Run: `python scripts/create_handoff.py <task-slug>`
   - Verify: Verify that a new `.agent/handoffs/YYYY-MM-DD-HHMMSS-<slug>.md` file exists via `ls .agent/handoffs/`.
3. Fill every section and validate with `python scripts/validate_handoff.py <handoff-file>`.
   - Run: `python scripts/validate_handoff.py <handoff-file>`
   - Verify: Verify that the report shows no secrets and a score of at least 70.
4. Persist the handoff to the graph with the `kg_memory_store` tool and `memory_type=episodic`.
   - Run: `kg_memory_store`
   - Verify: Verify that `kg_memory_recall` with `memory_type=episodic` returns the handoff.
5. In resume mode, list candidates with `python scripts/list_handoffs.py`.
   - Run: `python scripts/list_handoffs.py`
   - Verify: Verify that the intended handoff file appears in the output.
6. Assess freshness with `python scripts/check_staleness.py <handoff-file>`.
   - Run: `python scripts/check_staleness.py <handoff-file>`
   - Verify: Verify that the output states a staleness level (FRESH, SLIGHTLY_STALE, STALE or VERY_STALE).
7. Start work from the Immediate Next Steps list using `references/resume-checklist.md`.
   - Run: `references/resume-checklist.md`
   - Verify: Verify that `git status` matches the branch and files recorded in the handoff.

## Outputs

- Verify that `git status` matches the branch and files recorded in the handoff.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: Verify that exactly one branch is chosen: `generate_scaffold` for create or `locate_handoffs` for resume | Stop, read the output of `generate_scaffold`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: Verify that a new `.agent/handoffs/YYYY-MM-DD-HHMMSS-<slug>.md` file exists via `ls .agent/handoffs/` | Use `kg_memory_recall` with `memory_type` `episodic` to find the handoff by context. |
| Step 3 fails | The check did not hold: Verify that the report shows no secrets and a score of at least 70 | Remove the value, reference its location instead, and re-run `python scripts/validate_handoff.py <file>`. |
| Step 4 fails | The check did not hold: Verify that `kg_memory_recall` with `memory_type=episodic` returns the handoff | Stop, read the output of `kg_memory_store`, fix the input it names and run the step again. |
| Step 5 fails | The check did not hold: Verify that the intended handoff file appears in the output | Use `kg_memory_recall` with `memory_type` `episodic` to find the handoff by context. |
| Step 6 fails | The check did not hold: Verify that the output states a staleness level (FRESH, SLIGHTLY_STALE, STALE or VERY_STALE) | Remove the value, reference its location instead, and re-run `python scripts/validate_handoff.py <file>`. |
| Step 7 fails | The check did not hold: Verify that `git status` matches the branch and files recorded in the handoff | Stop, read the output of `references/resume-checklist.md`, fix the input it names and run the step again. |
<!-- spec:end -->

### Step 1: mode_selection
Determine which mode applies to the current session:
- **Creating a handoff?** User wants to save current state, pause work, or context is getting full.
  - Follow branch: `generate_scaffold` -> `complete_and_validate` -> `memory_persistence`.
- **Resuming from a handoff?** User wants to continue previous work or load context.
  - Follow branch: `locate_handoffs` -> `verify_staleness_context` -> `begin_execution`.
- **Proactive suggestion** — After substantial work (5+ file edits, complex debugging, major design decisions), suggest:
  > "We've made significant progress. Consider creating a handoff document to preserve this context for future sessions. Say 'create handoff' when ready."

### Step 2: generate_scaffold [depends_on: mode_selection]
Run the scaffold script to create a pre-filled handoff document if in CREATE mode:
- Requires: primary script `scripts/create_handoff.py [task-slug]`
  - Example: `python scripts/create_handoff.py implementing-user-auth`
  - For continuation handoffs (linking to previous): `python scripts/create_handoff.py "auth-part-2" --continues-from 2024-01-15-143022-auth.md`
- The script will:
  - Create `.agent/handoffs/` directory if needed
  - Generate timestamped filename (`YYYY-MM-DD-HHMMSS-[slug].md`)
  - Pre-fill: project path, git branch, recent commits, modified files
  - Add chain links if continuing from a previous handoff

### Step 3: locate_handoffs [depends_on: mode_selection]
Find available handoffs if in RESUME mode using either local filesystem or the Knowledge Graph:
- **Local Filesystem**:
  ```bash
  python scripts/list_handoffs.py
  ```
- **Knowledge Graph (Recommended)**: Use the `kg_memory_recall` MCP tool with `memory_type` set to `episodic` to semantically search for previous handoff states related to your current task. This is particularly useful if the local `.agent/handoffs/` directory was lost or if you need to find a handoff by context rather than filename.

### Step 4: complete_and_validate [depends_on: generate_scaffold]
Open the generated file, fill in all sections, and run the validation script to verify completeness and security:
- Open the generated file and fill in all `[TODO: ...]` sections. Prioritize:
  - **Current State Summary** — What is happening right now
  - **Important Context** — Critical info the next agent MUST know
  - **Immediate Next Steps** — Clear, actionable first steps (numbered)
  - **Decisions Made** — Choices with rationale, not just outcomes
  Use `references/handoff-template.md` for guidance.
- Execute validation:
  ```bash
  python scripts/validate_handoff.py <handoff-file>
  ```
  - The validator checks: No `[TODO: ...]` placeholders remaining, required sections present and populated, no potential secrets detected (API keys, tokens, passwords), referenced files exist, and a quality score (0–100).
- **Do not finalize a handoff with secrets detected or a score below 70.**
- Report to user: Handoff file location, validation score and any warnings, summary of captured context, and first action item for the next session.

### Step 5: verify_staleness_context [depends_on: locate_handoffs]
Assess if handoff context is still current and analyze divergence:
- Requires: primary script `scripts/check_staleness.py <handoff-file>`
- The script checks: time elapsed, git commits since handoff, files changed, branch divergence, missing referenced files.
- Staleness levels:
  - **FRESH** — Safe to resume; minimal changes since handoff
  - **SLIGHTLY_STALE** — Review changes, then resume
  - **STALE** — Verify context carefully before proceeding
  - **VERY_STALE** — Consider creating a fresh handoff first

### Step 6: memory_persistence [depends_on: complete_and_validate]
Persist the validated handoff to both local markdown and Arbora:
- Markdown local fallback: file is stored in `.agent/handoffs/` following the naming convention `YYYY-MM-DD-HHMMSS-[slug].md`.
- Knowledge Graph global memory store:
  - Invoke `kg_memory_store` MCP tool with `memory_type` set to `episodic`.
  - Pass the full content of the handoff document, and include tags like `handoff`, `session`, and the `[slug]`.
  - This ensures the dual-write strategy: the Markdown file acts as a local fallback, while the KG serves as the global memory store.
- For long-running projects, chain handoffs together to maintain context lineage:
  `handoff-1.md` (initial work) -> `handoff-2.md --continues-from handoff-1.md` -> `handoff-3.md --continues-from handoff-2.md`.

### Step 7: begin_execution [depends_on: verify_staleness_context]
Load the verified context and begin working on the immediate next steps list:
- Follow `references/resume-checklist.md`:
  - Verify project directory and git branch match
  - Check if blockers from the handoff have been resolved
  - Validate assumptions still hold (run a quick `git status`)
  - Review modified files for conflicts
  - Check environment state (services running, env vars set)
- Start with **Immediate Next Steps** item #1 from the handoff document. Reference:
  - "Critical Files" section for important file locations
  - "Key Patterns Discovered" for conventions to follow
  - "Potential Gotchas" to avoid known issues
- As you work: mark completed items in "Pending Work", add new discoveries to relevant sections, and for long sessions create a new handoff with `--continues-from` to chain them.

---

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| `scripts/validate_handoff.py` reports secrets | Token or key pasted into the handoff | Remove the value, reference its location instead, and re-run `python scripts/validate_handoff.py <file>`. |
| Validation score below 70 | `[TODO: ...]` placeholders remain | Run `grep -n "TODO" <file>`, fill each section, then re-validate. |
| `scripts/list_handoffs.py` lists nothing | `.agent/handoffs/` was lost | Use `kg_memory_recall` with `memory_type` `episodic` to find the handoff by context. |

---


## Storage Location

Handoffs are stored in: `.agent/handoffs/`

Naming convention: `YYYY-MM-DD-HHMMSS-[slug].md`

Example: `2024-01-15-143022-implementing-auth.md`

---

## Scripts

| Script | Purpose |
|--------|---------|
| `scripts/create_handoff.py [slug] [--continues-from <file>]` | Generate new handoff with smart scaffolding |
| `scripts/list_handoffs.py [path]` | List available handoffs in a project |
| `scripts/validate_handoff.py <file>` | Check completeness, quality, and security |
| `scripts/check_staleness.py <file>` | Assess if handoff context is still current |

## References

- `references/handoff-template.md` — Complete template structure with guidance
- `references/resume-checklist.md` — Verification checklist for resuming agents
