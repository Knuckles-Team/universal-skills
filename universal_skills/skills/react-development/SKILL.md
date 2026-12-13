---
name: react-development
description: >-
  Type-safe React development with TypeScript covering components, hooks, events, Server Components, routing, performance optimization, and architectural best practices. Use when building React applications, optimizing rendering/bundle size, refactoring component APIs, or working with React 18/19 features. Do NOT use for non-React TypeScript or vanilla JavaScript projects.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '0cc4c0b6828f69c6efa9bd9be6728ddcc28ed453291cde2b31ac204d7300f635'
  version: '1.9.0'
  author: Knuckles-Team
  domain: web-development
  skill_type: skill
  tags: [react, typescript, hooks, components, server-components, frontend, react-19, performance, architecture, nextjs]
---
# React Development (TypeScript)

Scope: Type-safe React development with TypeScript covering components, hooks, events, Server Components, routing, performance optimization, and architectural best practices. Use when building React applications, optimizing rendering/bundle size, refactoring component APIs, or working with React 18/19 features. Triggers include "React component", "React performance", "Next.js optimization", "composition patterns", "Server Components", "React 19". Do NOT use for non-React TypeScript or vanilla JavaScript projects.

Type-safe React patterns for React 18 and 19. Compile-time guarantees enable confident refactoring.

---

<!-- spec:begin -->
## Goal

Type-safe React development with TypeScript covering components, hooks, events, Server Components, routing, performance optimization, and architectural best practices.

## Steps

1. Locate the relevant guidance.
   - Run: `ls references/ rules/ | head`
   - Verify: With `ls references/ rules/ | head` that the topic file exists (hooks, events, React 19, or a rule prefix such as `async-` or `rerender-`).
2. Read the matching rule or reference file, for example `sed -n 1,60p rules/async-parallel.md`.
   - Run: `sed -n 1,60p rules/async-parallel.md`
   - Verify: You can state its incorrect and correct code patterns.
3. Implement the change in typed TypeScript following the rule.
   - Run: `npx tsc --noEmit`
   - Verify: With `npx tsc --noEmit` that there are no type errors.
4. Run the project tests and linter with `npm test` and `npm run lint`.
   - Run: `npm test`
   - Verify: Both exit with status 0.
5. Check performance-sensitive changes against the CRITICAL rules with `grep -n "CRITICAL" SKILL.md`.
   - Run: `grep -n "CRITICAL" SKILL.md`
   - Verify: No CRITICAL rule from the Quick Reference is violated.

## Outputs

- No CRITICAL rule from the Quick Reference is violated.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: With `ls references/ rules/ | head` that the topic file exists (hooks, events, React 19, or a rule prefix such as `async-` or `rerender-`) | Stop, read the output of `ls references/ rules/ | head`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: You can state its incorrect and correct code patterns | Stop, read the output of `sed -n 1,60p rules/async-parallel.md`, fix the input it names and run the step again. |
| Step 3 fails | The check did not hold: With `npx tsc --noEmit` that there are no type errors | Stop, read the output of `npx tsc --noEmit`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: Both exit with status 0 | Stop, read the output of `npm test`, fix the input it names and run the step again. |
| Step 5 fails | The check did not hold: No CRITICAL rule from the Quick Reference is violated | Stop, read the output of `grep -n "CRITICAL" SKILL.md`, fix the input it names and run the step again. |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| `tsc` reports implicit any in handlers | Event types not specified | Apply the typings from `references/event-handlers.md` and rerun `npx tsc --noEmit` |
| Hydration mismatch warnings | Server and client render different output | Apply `rules/rendering-hydration-no-flicker.md` or the suppress-warning rule and rebuild |
| `forwardRef` errors on React 19 | Using the removed pattern | Follow `rules/react19-no-forwardref.md` and pass `ref` as a prop |

## Key Patterns & Documentation

- [references/react-19-patterns.md](references/react-19-patterns.md) — React 19 forwardRef removal, useActionState, use()
- [references/hooks.md](references/hooks.md) — Type-safe useState, useRef, useReducer, useContext
- [references/event-handlers.md](references/event-handlers.md) — Typed event handlers (Mouse, Form, Keyboard)
- `examples/generic-components.md` — Generic Table and Component Patterns
- `examples/server-components.md` — Server Components, Actions, and async patterns
---

## Vercel React Best Practices

Comprehensive performance optimization guide for React and Next.js applications, maintained by Vercel. Contains 58 rules across 8 categories, prioritized by impact to guide automated refactoring and code generation.

## When to Apply

Reference these guidelines when:
- Writing new React components or Next.js pages
- Implementing data fetching (client or server-side)
- Reviewing code for performance issues
- Refactoring existing React/Next.js code
- Optimizing bundle size or load times

## Rule Categories by Priority

| Priority | Category | Impact | Prefix |
|----------|----------|--------|--------|
| 1 | Eliminating Waterfalls | CRITICAL | `async-` |
| 2 | Bundle Size Optimization | CRITICAL | `bundle-` |
| 3 | Server-Side Performance | HIGH | `server-` |
| 4 | Client-Side Data Fetching | MEDIUM-HIGH | `client-` |
| 5 | Re-render Optimization | MEDIUM | `rerender-` |
| 6 | Rendering Performance | MEDIUM | `rendering-` |
| 7 | JavaScript Performance | LOW-MEDIUM | `js-` |
| 8 | Advanced Patterns | LOW | `advanced-` |

## Quick Reference

### 1. Eliminating Waterfalls (CRITICAL)

- `async-defer-await` - Move await into branches where actually used
- `async-parallel` - Use Promise.all() for independent operations
- `async-dependencies` - Use better-all for partial dependencies
- `async-api-routes` - Start promises early, await late in API routes
- `async-suspense-boundaries` - Use Suspense to stream content

### 2. Bundle Size Optimization (CRITICAL)

- `bundle-barrel-imports` - Import directly, avoid barrel files
- `bundle-dynamic-imports` - Use next/dynamic for heavy components
- `bundle-defer-third-party` - Load analytics/logging after hydration
- `bundle-conditional` - Load modules only when feature is activated
- `bundle-preload` - Preload on hover/focus for perceived speed

### 3. Server-Side Performance (HIGH)

- `server-auth-actions` - Authenticate server actions like API routes
- `server-cache-react` - Use React.cache() for per-request deduplication
- `server-cache-lru` - Use LRU cache for cross-request caching
- `server-dedup-props` - Avoid duplicate serialization in RSC props
- `server-hoist-static-io` - Hoist static I/O (fonts, logos) to module level
- `server-serialization` - Minimize data passed to client components
- `server-parallel-fetching` - Restructure components to parallelize fetches
- `server-after-nonblocking` - Use after() for non-blocking operations

### 4. Client-Side Data Fetching (MEDIUM-HIGH)

- `client-swr-dedup` - Use SWR for automatic request deduplication
- `client-event-listeners` - Deduplicate global event listeners
- `client-passive-event-listeners` - Use passive listeners for scroll
- `client-localstorage-schema` - Version and minimize localStorage data

### 5. Re-render Optimization (MEDIUM)

- `rerender-defer-reads` - Don't subscribe to state only used in callbacks
- `rerender-memo` - Extract expensive work into memoized components
- `rerender-memo-with-default-value` - Hoist default non-primitive props
- `rerender-dependencies` - Use primitive dependencies in effects
- `rerender-derived-state` - Subscribe to derived booleans, not raw values
- `rerender-derived-state-no-effect` - Derive state during render, not effects
- `rerender-functional-setstate` - Use functional setState for stable callbacks
- `rerender-lazy-state-init` - Pass function to useState for expensive values
- `rerender-simple-expression-in-memo` - Avoid memo for simple primitives
- `rerender-move-effect-to-event` - Put interaction logic in event handlers
- `rerender-transitions` - Use startTransition for non-urgent updates
- `rerender-use-ref-transient-values` - Use refs for transient frequent values

### 6. Rendering Performance (MEDIUM)

- `rendering-animate-svg-wrapper` - Animate div wrapper, not SVG element
- `rendering-content-visibility` - Use content-visibility for long lists
- `rendering-hoist-jsx` - Extract static JSX outside components
- `rendering-svg-precision` - Reduce SVG coordinate precision
- `rendering-hydration-no-flicker` - Use inline script for client-only data
- `rendering-hydration-suppress-warning` - Suppress expected mismatches
- `rendering-activity` - Use Activity component for show/hide
- `rendering-conditional-render` - Use ternary, not && for conditionals
- `rendering-usetransition-loading` - Prefer useTransition for loading state

### 7. JavaScript Performance (LOW-MEDIUM)

- `js-batch-dom-css` - Group CSS changes via classes or cssText
- `js-index-maps` - Build Map for repeated lookups
- `js-cache-property-access` - Cache object properties in loops
- `js-cache-function-results` - Cache function results in module-level Map
- `js-cache-storage` - Cache localStorage/sessionStorage reads
- `js-combine-iterations` - Combine multiple filter/map into one loop
- `js-length-check-first` - Check array length before expensive comparison
- `js-early-exit` - Return early from functions
- `js-hoist-regexp` - Hoist RegExp creation outside loops
- `js-min-max-loop` - Use loop for min/max instead of sort
- `js-set-map-lookups` - Use Set/Map for O(1) lookups
- `js-tosorted-immutable` - Use toSorted() for immutability

### 8. Advanced Patterns (LOW)

- `advanced-event-handler-refs` - Store event handlers in refs
- `advanced-init-once` - Initialize app once per app load
- `advanced-use-latest` - useLatest for stable callback refs

## How to Use

Read individual rule files for detailed explanations and code examples:

```
rules/async-parallel.md
rules/bundle-barrel-imports.md
```

Each rule file contains:
- Brief explanation of why it matters
- Incorrect code example with explanation
- Correct code example with explanation
- Additional context and references

## Full Compiled Document

For the complete guide with all rules expanded: `AGENTS.md`
## React Composition Patterns

Composition patterns for building flexible, maintainable React components. Avoid
boolean prop proliferation by using compound components, lifting state, and
composing internals. These patterns make codebases easier for both humans and AI
agents to work with as they scale.

## When to Apply

Reference these guidelines when:

- Refactoring components with many boolean props
- Building reusable component libraries
- Designing flexible component APIs
- Reviewing component architecture
- Working with compound components or context providers

## Rule Categories by Priority

| Priority | Category                | Impact | Prefix          |
| -------- | ----------------------- | ------ | --------------- |
| 1        | Component Architecture  | HIGH   | `architecture-` |
| 2        | State Management        | MEDIUM | `state-`        |
| 3        | Implementation Patterns | MEDIUM | `patterns-`     |
| 4        | React 19 APIs           | MEDIUM | `react19-`      |

## Quick Reference

### 1. Component Architecture (HIGH)

- `architecture-avoid-boolean-props` - Don't add boolean props to customize
  behavior; use composition
- `architecture-compound-components` - Structure complex components with shared
  context

### 2. State Management (MEDIUM)

- `state-decouple-implementation` - Provider is the only place that knows how
  state is managed
- `state-context-interface` - Define generic interface with state, actions, meta
  for dependency injection
- `state-lift-state` - Move state into provider components for sibling access

### 3. Implementation Patterns (MEDIUM)

- `patterns-explicit-variants` - Create explicit variant components instead of
  boolean modes
- `patterns-children-over-render-props` - Use children for composition instead
  of renderX props

### 4. React 19 APIs (MEDIUM)

> **⚠️ React 19+ only.** Skip this section if using React 18 or earlier.

- `react19-no-forwardref` - Don't use `forwardRef`; use `use()` instead of `useContext()`

## How to Use

Read individual rule files for detailed explanations and code examples:

```
rules/architecture-avoid-boolean-props.md
rules/state-context-interface.md
```

Each rule file contains:

- Brief explanation of why it matters
- Incorrect code example with explanation
- Correct code example with explanation
- Additional context and references

## Full Compiled Document

For the complete guide with all rules expanded: `AGENTS.md`
