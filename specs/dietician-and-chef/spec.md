# US-DIETICIAN-AND-CHEF — Generate meal plans and shopping lists with Mealie

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `HEALTH-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/dietician-and-chef/`
Part: skills.library — Skill library
Depends-on: data-collector, analyzer-agent (specialist agents with tools).
Code: `tests/test_dietician_and_chef.py`

## User Scanners & Testing

### User Story 1 - Generate meal plan, add recipes to Mealie, compile shopping list (Priority: P1)

A health-wellness-coordinator needs to generate a customized healthy meal plan, add selected recipes to Mealie, and compile an organized, scaled household shopping list using mealie-mcp tools.

**Acceptance Scanners**.

1. **Given** calorie targets and dietary preferences, ** When** the coordinator loads dietician-and-chef, ** Then** it generates the weekly meal plan (data-collector with mealie_recipes and mealie_organizer, mealplan lists every planned day, each recipe found in Mealie), compiles the shopping list (analyzer-agent with mealie_households, shopping_list contains scaled ingredients by category), and persists the plan (graph_write, graph_query returns the meal plan node).

## Edge Cases

- Meal plan generation fails: retry with different calorie target.
- Recipe not found in Mealie: check recipe name and retry.
- graph_write fails: retry with simpler node type.

## Requirements

- **FR-001**: The workflow invokes three steps across two specialist agents in sequential mode. Rows: `US-DIETICIAN-AND-CHEF-R001`, `US-DIETICIAN-AND-CHEF-R001.1` to `.3`.
- **FR-002**: The workflow enforces mealplan lists every planned day. Rows: `US-DIETICIAN-AND-CHEF-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-DIETICIAN-AND-CHEF-R003`.

## Success Criteria

- **SC-001**: The workflow generates meal plan, compiles shopping list, and persists. Rows: `US-DIETICIAN-AND-CHEF-R001.1` through `.3`.
- **SC-002**: Meal plan lists every planned day. Rows: `US-DIETICIAN-AND-CHEF-R002`.

## Assumptions

- The health-wellness-coordinator agent is available.
- Mealie MCP tools (mealie_recipes, mealie_organizer, mealie_households) are accessible.

## Why a new spec

No spec owns the dietician-and-chef skill that generates meal plans and shopping lists with Mealie.

## Scope and interfaces

In scope: the dietician-and-chef skill and its three steps across two specialist agents.

Out of scope: the individual meal plans, the Mealie MCP tools, and the Knowledge Graph.
