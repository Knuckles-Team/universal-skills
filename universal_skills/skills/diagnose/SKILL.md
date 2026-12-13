---
name: diagnose
description: >-
  Disciplined diagnosis loop for hard bugs and performance regressions. Reproduce
  → minimise → hypothesise → instrument → fix → regression-test. Use when user
  says "diagnose this" / "debug this", reports a bug, says something is
  broken/throwing/failing, or describes a performance regression.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '2515181f2b3fd5d99639f002811a7b4ee805edcf7956da2a18c8289c4a06f7f5'
  version: '1.9.0'
  author: Knuckles-Team
  domain: development
  skill_type: skill
  tags: [debugging, diagnose, troubleshooting, bugfix]
---

# Diagnose

A discipline for hard bugs. Skip phases only when explicitly justified.

When exploring the codebase, use the project's domain glossary to get a clear mental model of the relevant modules, and check ADRs in the area you're touching.

## Phase 1 — Build a feedback loop

**This is the skill.** Everything else is mechanical. If you have a fast, deterministic, agent-runnable pass/fail signal for the bug, you will find the cause — bisection, hypothesis-testing, and instrumentation all just consume that signal. If you don't have one, no amount of staring at code will save you.

Spend disproportionate effort here. **Be aggressive. Be creative. Refuse to give up.**

### Ways to construct one — try them in roughly this order

1. **Failing test** at whatever seam reaches the bug — unit, integration, e2e.
2. **Curl / HTTP script** against a running dev server.
3. **CLI invocation** with a fixture input, diffing stdout against a known-good snapshot.
4. **Headless browser script** (Playwright / Puppeteer) — drives the UI, asserts on DOM/console/network.
5. **Replay a captured trace.** Save a real network request / payload / event log to disk; replay it through the code path in isolation.
6. **Throwaway harness.** Spin up a minimal subset of the system (one service, mocked deps) that exercises the bug code path with a single function call.
7. **Property / fuzz loop.** If the bug is "sometimes wrong output", run 1000 random inputs and look for the failure mode.
8. **Bisection harness.** If the bug appeared between two known states (commit, dataset, version), automate "boot at state X, check, repeat" so you can `git bisect run` it.
9. **Differential loop.** Run the same input through old-version vs new-version (or two configs) and diff outputs.
10. **HITL bash script.** Last resort. If a human must click, drive _them_ with `scripts/hitl-loop.template.sh` so the loop is still structured. Captured output feeds back to you.

Build the right feedback loop, and the bug is 90% fixed.

### Iterate on the loop itself

Treat the loop as a product. Once you have _a_ loop, ask:

- Can I make it faster? (Cache setup, skip unrelated init, narrow the test scope.)
- Can I make the signal sharper? (Assert on the specific symptom, not "didn't crash".)
- Can I make it more deterministic? (Pin time, seed RNG, isolate filesystem, freeze network.)

A 30-second flaky loop is barely better than no loop. A 2-second deterministic loop is a debugging superpower.

### Non-deterministic bugs

The goal is not a clean repro but a **higher reproduction rate**. Loop the trigger 100×, parallelise, add stress, narrow timing windows, inject sleeps. A 50%-flake bug is debuggable; 1% is not — keep raising the rate until it's debuggable.

### When you genuinely cannot build a loop

Stop and say so explicitly. List what you tried. Ask the user for: (a) access to whatever environment reproduces it, (b) a captured artifact (HAR file, log dump, core dump, screen recording with timestamps), or (c) permission to add temporary production instrumentation. Do **not** proceed to hypothesise without a loop.

Do not proceed to Phase 2 until you have a loop you believe in.

## Phase 2 — Reproduce

Run the loop. Watch the bug appear.

Confirm:

- [ ] The loop produces the failure mode the **user** described — not a different failure that happens to be nearby. Wrong bug = wrong fix.
- [ ] The failure is reproducible across multiple runs (or, for non-deterministic bugs, reproducible at a high enough rate to debug against).
- [ ] You have captured the exact symptom (error message, wrong output, slow timing) so later phases can verify the fix actually addresses it.

Do not proceed until you reproduce the bug.

## Phase 2.5 — KG Context & Blast Radius

Before formulating hypotheses, leverage the Knowledge Graph to understand the blast radius and historical context:

1. **Impact Analysis (`kg_blast_radius`)**: Use the `kg_blast_radius` MCP tool on the specific component/file where the bug occurs to map out all transitive dependencies. This helps identify hidden downstream impacts or upstream triggers.
2. **Historical Context (`kg_memory_recall`)**: Use the `kg_memory_recall` MCP tool (searching Episodic Memory) to check if similar bugs have been triaged or diagnosed in the past.

## Phase 3 — Hypothesise

Generate **3–5 ranked hypotheses** before testing any of them. Single-hypothesis generation anchors on the first plausible idea.

Each hypothesis must be **falsifiable**: state the prediction it makes.

> Format: "If <X> is the cause, then <changing Y> will make the bug disappear / <changing Z> will make it worse."

If you cannot state the prediction, the hypothesis is a vibe — discard or sharpen it.

**Show the ranked list to the user before testing.** They often have domain knowledge that re-ranks instantly ("we just deployed a change to #3"), or know hypotheses they've already ruled out. Cheap checkpoint, big time saver. Don't block on it — proceed with your ranking if the user is AFK.

## Phase 4 — Instrument

Each probe must map to a specific prediction from Phase 3. **Change one variable at a time.**

Tool preference:

1. **Debugger / REPL inspection** if the env supports it. One breakpoint beats ten logs.
2. **Targeted logs** at the boundaries that distinguish hypotheses.
3. Never "log everything and grep".

**Tag every debug log** with a unique prefix, e.g. `[DEBUG-a4f2]`. Cleanup at the end becomes a single grep. Untagged logs survive; tagged logs die.

**Perf branch.** For performance regressions, logs are usually wrong. Instead: establish a baseline measurement (timing harness, `performance.now()`, profiler, query plan), then bisect. Measure first, fix second.

## Phase 5 — Fix + regression test

Write the regression test **before the fix** — but only if there is a **correct seam** for it.

A correct seam is one where the test exercises the **real bug pattern** as it occurs at the call site. If the only available seam is too shallow (single-caller test when the bug needs multiple callers, unit test that can't replicate the chain that triggered the bug), a regression test there gives false confidence.

**If no correct seam exists, that itself is the finding.** Note it. The codebase architecture is preventing the bug from being locked down. Flag this for the next phase.

If a correct seam exists:

1. Turn the minimised repro into a failing test at that seam.
2. Watch it fail.
3. Apply the fix.
4. Watch it pass.
5. Re-run the Phase 1 feedback loop against the original (un-minimised) scenario.

## Phase 6 — Cleanup + post-mortem

Required before declaring done:

- [ ] Original repro no longer reproduces (re-run the Phase 1 loop)
- [ ] Regression test passes (or absence of seam is documented)
- [ ] All `[DEBUG-...]` instrumentation removed (`grep` the prefix)
- [ ] Throwaway prototypes deleted (or moved to a clearly-marked debug location)
- [ ] The hypothesis that turned out correct is stated in the commit / PR message — so the next debugger learns

**Then ask: what would have prevented this bug?** If the answer involves architectural change (no good test seam, tangled callers, hidden coupling) hand off to the `/improve-codebase-architecture` skill with the specifics. Make the recommendation **after** the fix is in, not before — you have more information now than when you started.

<!-- spec:begin -->
## Goal

Disciplined diagnosis loop for hard bugs and performance regressions.

## Steps

1. Build a fast, deterministic pass/fail feedback loop for the bug. Example: `pytest -x tests/path::test_name`.
   - Run: `pytest -x tests/path::test_name`
   - Verify: It fails the same way on repeated runs.
2. Reproduce the user's exact symptom. Run the loop three times, for example `for i in 1 2 3; do pytest -x tests/path::test_name; done`, and record the error message.
   - Run: `for i in 1 2 3; do pytest -x tests/path::test_name; done`
   - Verify: The symptom matches the user's report.
3. Gather KG context and blast radius. Call the `kg_blast_radius` and `kg_memory_recall` MCP tools.
   - Run: `kg_blast_radius`
   - Verify: Downstream dependents and prior incidents are listed.
4. List 3 to 5 ranked, falsifiable hypotheses and show them to the user. Write them to `hypotheses.md` and run `grep -c "If " hypotheses.md`.
   - Run: `hypotheses.md`
   - Verify: Each one states a prediction of the form "if X then changing Y".
5. Instrument with tagged probes, one variable at a time. Use a prefix like `[DEBUG-a4f2]` and locate with `grep -rn "DEBUG-a4f2" .`.
   - Run: `[DEBUG-a4f2]`
   - Verify: Each probe maps to a hypothesis.
6. Write the regression test, apply the fix, and rerun the loop. Run the test command from step 1, for example `pytest -x tests/path::test_name`.
   - Run: `pytest -x tests/path::test_name`
   - Verify: The test fails before the fix and passes after, and that the original scenario no longer reproduces.
7. Clean up and write the post-mortem. Run `grep -rn "DEBUG-" .`.
   - Run: `grep -rn "DEBUG-" .`
   - Verify: It returns nothing and the commit message names the correct hypothesis.

## Outputs

- It returns nothing and the commit message names the correct hypothesis.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: It fails the same way on repeated runs | Stop, list what was tried, and ask the user for access, a captured artifact, or permission for temporary instrumentation |
| Step 2 fails | The check did not hold: The symptom matches the user's report | Stop, read the output of `for i in 1 2 3; do pytest -x tests/path::test_name; done`, fix the input it names and run the step again. |
| Step 3 fails | The check did not hold: Downstream dependents and prior incidents are listed | Stop, read the output of `kg_blast_radius`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: Each one states a prediction of the form "if X then changing Y" | Stop, read the output of `hypotheses.md`, fix the input it names and run the step again. |
| Step 5 fails | The check did not hold: Each probe maps to a hypothesis | Stop, read the output of `[DEBUG-a4f2]`, fix the input it names and run the step again. |
| Step 6 fails | The check did not hold: The test fails before the fix and passes after, and that the original scenario no longer reproduces | Move to a seam that reproduces the real call pattern, or record the missing seam as a finding |
| Step 7 fails | The check did not hold: It returns nothing and the commit message names the correct hypothesis | Stop, read the output of `grep -rn "DEBUG-" .`, fix the input it names and run the step again. |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| No feedback loop can be built | Environment or data not accessible | Stop, list what was tried, and ask the user for access, a captured artifact, or permission for temporary instrumentation |
| Bug fails only intermittently | Non-deterministic trigger | Loop the trigger 100 times or add stress until the failure rate is debuggable |
| Regression test passes before the fix | Test sits at the wrong seam | Move to a seam that reproduces the real call pattern, or record the missing seam as a finding |
| Debug logs remain after the fix | Cleanup skipped | Run `grep -rn "DEBUG-" .` and delete each hit |
