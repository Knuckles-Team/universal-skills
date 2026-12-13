# US-SKILL-EVAL-AUTHOR — Requirements quality checklist

Fill this before landing. Check an item only when the spec text satisfies it; an unchecked item blocks landing.

## Content quality

- [x] No implementation detail leaks into the user stories
- [x] Every story states a user, an outcome and a reason
- [x] Every mandatory section is complete

## Requirement completeness

- [x] No `[NEEDS CLARIFICATION: ...]` marker remains
- [x] Each row is testable and unambiguous
- [x] Each `SC-` criterion is measurable and technology-agnostic
- [x] Each row names its file, caller chain, shape and proving test

## Boundaries and interfaces

- [x] The spec names no third-party product as a requirement
- [x] Cross-repo seams are listed or declared none
- [x] The rollback path is stated in research.md

## Tests

- [x] Every row binds at least one test in test-spec.md
- [x] No test needs the network, a browser or a voice engine
- [x] The hot-path row reads the committed skill folder and case entries;
      the served-side journey belongs to the owning repositories
