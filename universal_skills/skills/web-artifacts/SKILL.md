---
name: web-artifacts
description: >-
  Consolidated skill for frontend design, UI building, and artifact generation.
  Use when building React/Tailwind/shadcn web applications, creating Figma-based
  implementations, or adhering to brand guidelines.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '9b017cde742610f9a8a0de583572d222d07f998dbe3f020ad2fc7c63082da2c5'
  version: '1.9.0'
  author: Knuckles-Team
  domain: web-development
  skill_type: skill
  tags: [frontend, ui, react, tailwind, figma, brand, design, web-builder]
---
# Web & UI Artifacts

## Overview

This skill unifies guidelines and tooling for building frontend web artifacts.

---

## Design Discovery (Phase 1)
Before scaffolding, identify:
- **Core Narrative**: What story does this artifact tell?
- **Interactive Depth**: Does the user need to filter, drill-down, or just observe?
- **Visual Aesthetic**: Map to a preset (see `website-builder` Presets A-D).

## Artifact Design Principles
1. **Self-Contained**: Artifacts must be portable. Use CDNs for heavy libraries (React, D3, GSAP).
2. **Interactive Data Visualization**: Use D3.js or SVG for complex data representations.
3. **Motion for Meaning**: Use GSAP to reveal relationships between data points, not just for decoration.
4. **Accessibility**: Maintain high contrast and keyboard navigability.

---

## Capabilities/Tools
We provide scripts to scaffold and bundle interactive React components using shadcn/ui and Tailwind.
- `scripts/init-artifact.sh`: Initializes a new frontend project structure.
- `scripts/bundle-artifact.sh`: Bundles the React project into a single interactive HTML file.

```bash
# Example
bash scripts/init-artifact.sh my-new-component
bash scripts/bundle-artifact.sh my-new-component
```

<!-- spec:begin -->
## Goal

Consolidated skill for frontend design, UI building, and artifact generation.

## Steps

1. Record the design discovery answers (narrative, interactive depth, preset) in `DESIGN.md` at the project root.
   - Run: `DESIGN.md`
   - Verify: `grep -c -E "Core Narrative|Interactive Depth|Visual Aesthetic" DESIGN.md` prints 3.
2. Scaffold the project with `bash scripts/init-artifact.sh my-new-component`.
   - Run: `bash scripts/init-artifact.sh my-new-component`
   - Verify: `ls my-new-component/package.json my-new-component/index.html` lists both files.
3. Build the component from the design principles, keeping dependencies CDN-friendly.
   - Run: `cd my-new-component && pnpm exec tsc --noEmit`
   - Verify: `cd my-new-component && pnpm exec tsc --noEmit` exits 0.
4. Bundle the project from its root with `cd my-new-component && bash ../scripts/bundle-artifact.sh`.
   - Run: `cd my-new-component && bash ../scripts/bundle-artifact.sh`
   - Verify: `ls -l bundle.html` shows a non-empty single HTML file.
5. Open the bundle and check contrast and keyboard navigation.
   - Run: `grep -c "<script src=\"\\./" bundle.html`
   - Verify: `grep -c "<script src=\"\\./" bundle.html` prints 0, so no external local assets remain.

## Outputs

- `grep -c "<script src=\"\\./" bundle.html` prints 0, so no external local assets remain.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: `grep -c -E "Core Narrative|Interactive Depth|Visual Aesthetic" DESIGN.md` prints 3 | `cd my-new-component` and run `bash ../scripts/bundle-artifact.sh` from there. |
| Step 2 fails | The check did not hold: `ls my-new-component/package.json my-new-component/index.html` lists both files | `cd my-new-component` and run `bash ../scripts/bundle-artifact.sh` from there. |
| Step 3 fails | The check did not hold: `cd my-new-component && pnpm exec tsc --noEmit` exits 0 | Stop, read the output of `cd my-new-component && pnpm exec tsc --noEmit`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: `ls -l bundle.html` shows a non-empty single HTML file | `cd my-new-component` and run `bash ../scripts/bundle-artifact.sh` from there. |
| Step 5 fails | The check did not hold: `grep -c "<script src=\"\\./" bundle.html` prints 0, so no external local assets remain | Stop, read the output of `grep -c "<script src=\"\\./" bundle.html`, fix the input it names and run the step again. |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| `Node.js 18 or higher is required` | `init-artifact.sh` found an old Node | Install Node 18 or newer (for example with `nvm install 20`) and rerun `bash scripts/init-artifact.sh my-new-component`. |
| `No package.json found` | `bundle-artifact.sh` was run outside the project root | `cd my-new-component` and run `bash ../scripts/bundle-artifact.sh` from there. |
| `No index.html found` | The entry point was deleted or moved | Restore `index.html` in the project root with a `<div id="root">` and the module script, then rebundle. |
| Bundle renders blank | A dependency was imported but not installed | Run `pnpm install` in the project, read the browser console error, and rebuild. |

## Design Guidelines & Workflows
The `docs/` folder contains reference materials and standard operating procedures for achieving high-quality design outcomes:

1. **Brand Guidelines**: Always consult brand requirements when selecting colors, typography, or component styles.
2. **Figma Implementation**: When given a Figma design or mock, refer to the documentation to correctly map tokens to Tailwind classes.
3. **Frontend Architecture**: Ensure functional components are used, React hooks are managed properly, and the design is mobile-responsive.
4. **Agent UI Capabilities**: Make sure to use single-file HTML/JS bundles generated by the builder scripts to ensure compatibility with agentic browser tools.

## Related skill

- `web-artifacts-frontend-design` — the frontend-design sub-skill, served as its own skill.
