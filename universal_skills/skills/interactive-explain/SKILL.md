---
name: interactive-explain
description: Interactive codebase explanations
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '0e75da0f63f521479d979d57b6015d4b74c31cd81641d693272a27291d8c6dd6'
  version: '1.9.0'
  author: Knuckles-Team
  domain: development
  skill_type: skill
  tags: []
---

# Interactive Explain

Generates interactive HTML/JS artifacts to explain logic or concepts.

## Capability

**generate_interactive_explanation** — produce a self-contained HTML/JS
explanation. This is a pure-prompt capability performed directly by the agent
(no bundled script); see Prompts below.

<!-- spec:begin -->
## Goal

Interactive codebase explanations

## Steps

1. Identify the concept or code to explain by reading the relevant source with `cat <file>`.
   - Run: `cat <file>`
   - Verify: You can state the logic in one sentence before designing the page.
2. Write a single self-contained HTML file such as `explain.html` following the Prompts below (vanilla JS, no external libraries).
   - Run: `explain.html`
   - Verify: With `grep -nE "<script src|<link .*href=\"http" explain.html` that nothing external is loaded.
3. Open the file in a browser or run `python3 -m http.server --directory <dir>` and load it.
   - Run: `python3 -m http.server --directory <dir>`
   - Verify: The page renders, the interactive controls respond, and the browser console shows no errors.

## Outputs

- The page renders, the interactive controls respond, and the browser console shows no errors.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: You can state the logic in one sentence before designing the page | Stop, read the output of `cat <file>`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: With `grep -nE "<script src|<link .*href=\"http" explain.html` that nothing external is loaded | Stop, read the output of `explain.html`, fix the input it names and run the step again. |
| Step 3 fails | The check did not hold: The page renders, the interactive controls respond, and the browser console shows no errors | Stop, read the output of `python3 -m http.server --directory <dir>`, fix the input it names and run the step again. |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Page is blank | A JavaScript error stops the script | Open the browser console, fix the reported line in `explain.html` and reload |
| Page loads external assets | A CDN library or font was referenced | Remove the reference and replace it with inline vanilla JS and CSS |
| Controls do nothing | Event handlers bound before the DOM exists | Move the script to the end of `<body>` or wrap it in a `DOMContentLoaded` listener |

## Prompts
You are an expert at educational web design.
When generating interactive explanations:
1. Use modern CSS (gradients, shadows, glassmorphism).
2. Ensure the UI is responsive and "alive" with hover effects and transitions.
3. Use Vanilla JS only (no external libraries like React).
4. Focus on clarity and engagement.
