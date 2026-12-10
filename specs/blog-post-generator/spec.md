# US-BLOG-POST-GENERATOR — Research and draft a review-ready blog post

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `SOCIAL-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/blog-post-generator/`
Part: skills.library — Skill library
Depends-on: web-search, content-outline-builder, content-draft-writer, citation-auditor, copy-editor, publication-preflight (specialist agents with tools).
Code: `tests/test_blog_post_generator.py`

## User Scenarios & Testing

### User Story 1 - Research, outline, draft, verify, edit, and preflight a blog post (Priority: P1)

A content orchestrator needs to produce a sourced blog post that is review-ready, composed from the catalog's atomic research and content skills. This workflow never publishes the post.

**Acceptance Scenarios**.

1. **Given** a topic, audience, objective, and publication requirements, **When** the orchestrator loads blog-post-generator, **Then** it composes the atomic skills (web-search → content-outline-builder → content-draft-writer → citation-auditor → copy-editor → publication-preflight) without adding editorial or publication logic, and produces a review-ready draft.

## Edge Cases

- No topics provided: ask user for a topic.
- Draft generation fails: retry with different parameters.
- Citation audit fails: note and continue.

## Requirements

- **FR-001**: The workflow composes six specialist skills in sequential mode. Rows: `US-BLOG-POST-GENERATOR-R001`, `US-BLOG-POST-GENERATOR-R001.1` to `.6`.
- **FR-002**: The workflow never publishes content. Rows: `US-BLOG-POST-GENERATOR-R002`.
- **FR-003**: The workflow uses approved sources or exclusions. Rows: `US-BLOG-POST-GENERATOR-R003`.

## Success Criteria

- **SC-001**: The workflow researches, outlines, drafts, verifies, edits, and prefights. Rows: `US-BLOG-POST-GENERATOR-R001.1` through `.6`.
- **SC-002**: Content is never published by this workflow. Rows: `US-BLOG-POST-GENERATOR-R002`.

## Assumptions

- The content-orchestrator agent is available.
- All six specialist skills are accessible.

## Why a new spec

No spec owns the blog-post-generator skill that produces review-ready blog posts.

## Scope and interfaces

In scope: the blog-post-generator skill and its six composed steps.

Out of scope: the individual blog topics, the specialist skills, and the publication systems.
