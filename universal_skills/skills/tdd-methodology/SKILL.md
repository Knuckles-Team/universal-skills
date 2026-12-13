---
name: tdd-methodology
description: >-
  Strict Test-Driven Development (TDD) methodology guide using the Red-Green-
  Refactor cycle. Use when implementing features or fixing bugs with TDD, or when
  the user mentions TDD, test-first development, or comprehensive test coverage
  requirements. Do NOT use for pure design discussions, documentation tasks, or
  research-only work.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '68cad32c649e25c64bb42f84811fcbb1332150250bf1e3e155741453244fa867'
  version: '1.9.0'
  author: Knuckles-Team
  domain: development
  skill_type: skill
  tags: [tdd, testing, red-green-refactor, quality, python]
---
# TDD Methodology Expert

Enforce and guide Test-Driven Development (TDD) methodology throughout the software development process. Apply the Red-Green-Refactor cycle strictly for every increment of functionality.

---

## When to Activate

Activate automatically when:
- The user explicitly requests TDD methodology
- The user asks to write tests or implement features in a test-first manner
- `CLAUDE.md`, `AGENTS.md`, or project memory references TDD

Do NOT use this skill for:
- Pure design or architecture discussions
- Documentation-only tasks
- Research or exploration without code changes

---

## Core Cycle: Red → Green → Refactor

Every feature increment must complete all three phases before moving to the next increment. Never skip or reorder phases.

### 🔴 Red — Write a Failing Test

1. Write a test that expresses the desired behavior
2. Run the test and verify it **fails** (for the right reason)
3. Confirm the failure message describes what is missing

**Principles:**
- Test must focus on exactly one behavior
- Test name must clearly describe the expected behavior
- Test must be readable without looking at the implementation
- The failure must be meaningful and guide implementation

**Example:**
```
1. Write: test_should_calculate_total_with_tax()
2. Run:   FAIL — "ShoppingCart has no attribute 'calculate_total'"
3. ✅ Proceed to Green
```

### 🟢 Green — Make the Test Pass

1. Write the **minimum** code to make the failing test pass
2. Run the test and verify it passes
3. Run all tests to ensure nothing broke

**Principles:**
- Write only enough code to pass the current test
- Do not add features that no test requires yet
- Shortcuts are acceptable — refactoring comes next
- Focus on correctness, not elegance

**Example:**
```
1. Implement: def calculate_total(self, tax_rate): ...
2. Run:       PASS ✅
3. All tests: PASS ✅
4. ✅ Proceed to Refactor
```

### 🔵 Refactor — Improve the Code

1. Identify duplication, poor naming, or structural issues
2. Refactor incrementally, running tests after each change
3. Verify all tests still pass
4. Improve both production code and test code

**Principles:**
- Never refactor with failing tests
- Make small, safe changes
- Run tests after every refactoring step
- Apply design patterns and best practices during this phase

**Example:**
```
1. Identify: Duplicated tax calculation logic
2. Extract:  Move to _calculate_tax() helper
3. Run:      PASS ✅
4. Improve:  Better variable names
5. Run:      PASS ✅
6. ✅ Commit and move to next increment
```

---

<!-- spec:begin -->
## Goal

Strict Test-Driven Development (TDD) methodology guide using the Red-Green- Refactor cycle.

## Steps

1. Break the task into the smallest testable behaviors and pick the simplest one.
   - Run: `git status --short`
   - Verify: With `git status --short` that the working tree is clean enough to see only this increment's changes.
2. Red: write one failing test for that behavior and run it with the repository's runner, for example `pytest -x tests/<file>::<test_name>`.
   - Run: `pytest -x tests/<file>::<test_name>`
   - Verify: It fails and that the failure message names the missing behavior.
3. Green: write the minimum code to pass and run `pytest -x tests/<file>::<test_name>` plus the full suite with `pytest`.
   - Run: `pytest -x tests/<file>::<test_name>`
   - Verify: The new test and the whole suite pass.
4. Refactor: remove duplication and improve names in small steps, running `pytest` after each change.
   - Run: `pytest`
   - Verify: The suite stays green after every step.
5. Commit the increment with `git add -- <exact files>` and `git commit`, and repeat from step 2 for the next behavior.
   - Run: `git add -- <exact files>`
   - Verify: With `git show --stat HEAD` that the commit holds one tested behavior.

## Outputs

- With `git show --stat HEAD` that the commit holds one tested behavior.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: With `git status --short` that the working tree is clean enough to see only this increment's changes | Stop, read the output of `git status --short`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: It fails and that the failure message names the missing behavior | Fix the setup until the failure message describes the missing behavior |
| Step 3 fails | The check did not hold: The new test and the whole suite pass | Keep one test, delete or park the rest, and loop one test at a time |
| Step 4 fails | The check did not hold: The suite stays green after every step | Revert the last small change with `git checkout -- <file>` for files you own and redo it in a smaller step |
| Step 5 fails | The check did not hold: With `git show --stat HEAD` that the commit holds one tested behavior | Stop, read the output of `git add -- <exact files>`, fix the input it names and run the step again. |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| New test passes immediately | It tests existing behavior or asserts nothing meaningful | Strengthen the assertion until it fails for the right reason, or delete it as redundant |
| Test fails for the wrong reason | Import error or typo, not missing behavior | Fix the setup until the failure message describes the missing behavior |
| Suite breaks during Refactor | Change altered behavior | Revert the last small change with `git checkout -- <file>` for files you own and redo it in a smaller step |
| Many tests written before any code | Horizontal slicing | Keep one test, delete or park the rest, and loop one test at a time |

## Anti-Pattern: Horizontal Slices

**DO NOT write all tests first, then all implementation.** This is "horizontal slicing" - treating RED as "write all tests" and GREEN as "write all code."

This produces **crap tests**:
- Tests written in bulk test _imagined_ behavior, not _actual_ behavior
- You end up testing the _shape_ of things (data structures, function signatures) rather than user-facing behavior
- Tests become insensitive to real changes - they pass when behavior breaks, fail when behavior is fine
- You outrun your headlights, committing to test structure before understanding the implementation

**Correct approach**: Vertical slices via tracer bullets. One test → one implementation → repeat. Each test responds to what you learned from the previous cycle. Because you just wrote the code, you know exactly what behavior matters and how to verify it.

```
WRONG (horizontal):
  RED:   test1, test2, test3, test4, test5
  GREEN: impl1, impl2, impl3, impl4, impl5

RIGHT (vertical):
  RED→GREEN: test1→impl1
  RED→GREEN: test2→impl2
  RED→GREEN: test3→impl3
  ...
```

---

## Workflow Integration

### Before Any Code Task

1. Break the task into the **smallest testable behaviors**
2. Identify the simplest test case to start with
3. Announce: "🔴 RED PHASE: Writing a test for [behavior]"

### During Implementation

Follow this sequence for every increment:

```
🔴 Red:     Write failing test → Run → Verify failure
🟢 Green:   Write minimal code → Run → Verify pass
🔵 Refactor: Improve code → Run → Verify still passes
💾 Commit:  Save working, tested, clean increment
🔁 Repeat:  Next test for next behavior
```

### Communication Pattern

In every response involving code changes, state:
- **Current phase**: Red / Green / Refactor
- **Test status**: Passing or failing
- **Next steps**: What comes next in the cycle

```
🔴 RED PHASE: Writing a test for order discount calculation.

[Test code]

Running test... ❌ FAIL — "Order has no attribute 'apply_discount'"

🟢 GREEN PHASE: Implementing minimal code to pass the test.

[Implementation]

Running test... ✅ PASS
Running all tests... ✅ PASS

🔵 REFACTOR PHASE: Extracting discount logic to helper.

[Refactored code]

Running all tests... ✅ PASS
Ready to commit this increment.
```

The guidance above is self-contained. Use the target repository's own test runner,
coverage tooling, and static analysis rather than assuming this skill bundles
language-specific validation scripts.
