---
name: brand-guidelines
description: >-
  Creates comprehensive brand identity systems including logo concepts, color
  palettes, typography scales, imagery direction, and voice/tone guidelines. Use
  when establishing a new brand, evolving an existing brand identity, or creating
  brand standards documentation. Do NOT use for general graphic design without a
  brand strategy context.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '1b87614ae2490401900808b18c9f74792ac665796dbe3e92ed0887d5911e053d'
  version: '1.9.0'
  author: Knuckles-Team
  domain: creative
  skill_type: skill
  tags: [branding, identity, design-system, typography, color, voice-tone]
---
# Brand Guidelines Creation

Build coherent brand identity systems that express a company's values, personality, and positioning through visual and verbal language.

---

## Brand Identity Components

A complete brand guideline covers:

1. **Brand Foundation** — mission, values, personality, positioning
2. **Logo System** — primary mark, variations, clear space, minimum sizes, misuse
3. **Color Palette** — primary, secondary, neutral, and semantic colors with hex/RGB/CMYK
4. **Typography Scale** — typefaces, weights, sizes, line heights, hierarchy rules
5. **Imagery & Iconography** — photography direction, illustration style, icon system
6. **Voice & Tone** — brand personality, writing principles, do/don't examples
7. **Usage Examples** — applying the system across touchpoints

---

## Process

### Step 1: Brand Discovery

Before creating visual systems, understand the brand foundation:

- **Mission & Values**: What does the brand stand for? What problem does it solve?
- **Audience**: Who is the primary and secondary audience? What do they care about?
- **Personality**: If the brand were a person, how would they speak and act? (e.g., confident but approachable, innovative but trustworthy)
- **Competitive context**: How should this brand differentiate visually and verbally?
- **Existing assets**: Are there any locked assets (logo, colors) that must be preserved?

### Step 2: Color Palette

Build a systematic palette:

```
Primary Color
  - Primary 500 (main brand color): #hex
  - Primary 400 (lighter, hover states): #hex
  - Primary 600 (darker, pressed states): #hex

Secondary Color
  - Secondary 500: #hex
  - Secondary 400: #hex
  - Secondary 600: #hex

Neutrals
  - Gray 50 (backgrounds): #hex
  - Gray 100–900 (body text, borders, surfaces): #hex values

Semantic Colors
  - Success: #hex
  - Warning: #hex
  - Error: #hex
  - Info: #hex
```

Color rules to define:
- Minimum contrast ratios (WCAG AA: 4.5:1 for body text)
- When to use primary vs secondary vs neutral
- Dark mode variants if applicable

### Step 3: Typography Scale

Select 1–2 typefaces and define the complete scale:

```
Display (headings h1–h3):
  Font: [Typeface Name], [Weight]
  Sizes: 48px / 36px / 28px
  Line height: 1.1–1.2

Body:
  Font: [Typeface Name], Regular / Medium
  Sizes: 16px (base), 14px (small), 12px (caption)
  Line height: 1.5–1.6

Monospace (code):
  Font: [Monospace Font]
  Size: 14px
```

### Step 4: Voice & Tone Guidelines

Define the brand's verbal personality:

**Brand personality traits** (pick 3–5):
- e.g., Direct, Warm, Expert, Playful, Trustworthy

**Writing principles:**
- Use active voice
- Keep sentences under 20 words for key messages
- [Brand-specific rules]

**Tone variations by context:**
- Customer support: more warm, empathetic
- Marketing copy: more energetic, aspirational
- Product UI: more direct, helpful, brief

**Do/Don't examples:**
```
✅ "Get started in 5 minutes" (direct, benefit-focused)
❌ "Users are able to begin the onboarding process" (passive, wordy)

✅ "Something went wrong. Let's try again." (warm, collaborative)
❌ "Error 500: Internal Server Error" (cold, technical)
```

### Step 5: Logo System Guidelines

Document logo usage rules:

- **Primary logo**: full color on white/light backgrounds
- **Reversed logo**: white on brand-color or dark backgrounds
- **Monochrome**: single-color version for constrained contexts
- **Clear space**: minimum clear space = [X] height of logo
- **Minimum size**: [X]px digital / [X]mm print
- **Misuse**: show 5–6 common errors (don't stretch, don't rotate, don't add effects)

---

<!-- spec:begin -->
## Goal

Creates comprehensive brand identity systems including logo concepts, color palettes, typography scales, imagery direction, and voice/tone guidelines.

## Steps

1. Gather the brand inputs by listing existing assets with `ls <brand-dir>`.
   - Run: `ls <brand-dir>`
   - Verify: Mission, audience and any existing logo or palette are noted before designing.
2. Define the color palette with hex codes for each role.
   - Run: `grep -c "#[0-9A-Fa-f]\{6\}" brand-guidelines.md`
   - Verify: `grep -c "#[0-9A-Fa-f]\{6\}" brand-guidelines.md` is at least the number of palette entries.
3. Define the typography scale and the voice and tone guide and check with `grep -n "Do\|Don't" brand-guidelines.md`.
   - Run: `grep -n "Do\|Don't" brand-guidelines.md`
   - Verify: Each heading level has a size and weight and the voice section has Do/Don't tables.
4. Define the logo system rules covering clear space, minimum size and misuse and check with `grep -n -i "clear space\|minimum size\|misuse" brand-guidelines.md`.
   - Run: `grep -n -i "clear space\|minimum size\|misuse" brand-guidelines.md`
   - Verify: Each rule is stated concretely.
5. Check the final document structure with `grep -n "^## " brand-guidelines.md`.
   - Run: `grep -n "^## " brand-guidelines.md`
   - Verify: Sections exist for color, typography, voice and tone, and logo usage.

## Outputs

- Sections exist for color, typography, voice and tone, and logo usage.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: Mission, audience and any existing logo or palette are noted before designing | Stop, read the output of `ls <brand-dir>`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: `grep -c "#[0-9A-Fa-f]\{6\}" brand-guidelines.md` is at least the number of palette entries | Return to Step 1 and capture values, audience and positioning, then rewrite the voice section. |
| Step 3 fails | The check did not hold: Each heading level has a size and weight and the voice section has Do/Don't tables | Return to Step 1 and capture values, audience and positioning, then rewrite the voice section. |
| Step 4 fails | The check did not hold: Each rule is stated concretely | Return to Step 1 and capture values, audience and positioning, then rewrite the voice section. |
| Step 5 fails | The check did not hold: Sections exist for color, typography, voice and tone, and logo usage | Return to Step 1 and capture values, audience and positioning, then rewrite the voice section. |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Palette fails accessibility | Text and background pairs lack contrast | Adjust the shades until text pairs reach WCAG AA 4.5:1 and record the ratios. |
| Guidelines read as generic | Brand discovery was skipped | Return to Step 1 and capture values, audience and positioning, then rewrite the voice section. |
| Missing sections in the output | Format checklist not applied | Add the missing sections from the Output Format list and re-run the `grep -n "^## "` check. |

## Output Format

Deliver brand guidelines as a structured markdown document with:
- Section headers for each component
- Color swatches shown with hex codes
- Typography examples with visual hierarchy
- Do/Don't tables for voice/logo usage
- Clear, scannable layout for design and marketing teams
