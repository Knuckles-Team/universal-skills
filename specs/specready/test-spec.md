# Test contract — US-SPECREADY

Each test reads the committed skill text. None renders or runs a model.

| Test ID | Requirement | Level | Setup and input | Expected observation |
|---|---|---|---|---|
| T-001 | US-SPECREADY-R001 | Unit | `universal_skills/skills/spec-red-team/SKILL.md` and `AGENTS.md` | `test_red_team_skill_has_review_sections` finds the frontmatter, four headings and six attacks. It also finds the four scopes, both closure forms and the flow table entry. |
| T-002 | US-SPECREADY-R002 | Unit | The `speckit-plan` overlay and the rendered `SKILL.md` | `test_plan_step_states_readiness_formula` finds the nine steps and `spec-red-team` in both files. It finds no "only when Phase 0 lists unknowns" text. |

## Negative and boundary cases

The overlay drift check (`US-CONTENT-R002.7`) fails when the rendered `speckit-plan` skill differs from its overlay. The compile check (`US-CONTENT-R009`) fails when `spec-red-team/SKILL.md` differs from its `skill.spec.yml`.

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `US-SPECREADY-R001` | n/a: the skill is static text; the reviewer records a malformed spec as a finding | n/a: the skill text has no runtime dependency; steps 5 and 7 need `pipelines-hook`, which every gated repository installs | n/a: one reviewer edits one spec directory and never stages or commits | n/a: an unfinished review leaves a `pending` or open line, which step 7 of the skill reports | n/a: the skill stores no state; the gate reads only the final `## Review` text | n/a: the skill body stays under the 500-line budget that `check-skill-budgets` enforces | n/a: the skill grants nothing; independence is attested by the `Reviewer:` line | n/a: a new skill folder; rollback deletes the folder, its bumpversion stanza and its `AGENTS.md` flow row |
| `US-SPECREADY-R002` | n/a: the overlay is static text with no input | n/a: the overlay merge is offline from the pinned snapshot | n/a: the render is a pure function of the snapshot and overlays | n/a: the offline overlay drift check fails a half-rendered skill | n/a: a re-render writes the same bytes | n/a: the skill body stays under the 500-line budget that `check-skill-budgets` enforces | n/a: guidance text grants nothing | n/a: an upstream pin update re-merges the overlay; rollback reverts the overlay and re-renders |
| `US-SPECREADY-R003` | n/a: the overlay is static text with no input | n/a: the overlay merge is offline from the pinned snapshot | n/a: the render is a pure function of its inputs | n/a: a failed render writes nothing the drift check accepts | n/a: rendering twice gives the same bytes | n/a: no limit applies to a text merge | n/a: skills hold no credentials | n/a: an installed skill is replaced whole on update |

## Row test entries

- `US-SPECREADY-R003`: `tests/test_spec_red_team.py::test_specify_and_tasks_call_the_spec_generator` finds both generator commands in the rendered skills and no hand-written format step.
