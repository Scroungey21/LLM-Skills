---
name: good-design
description: Design and build UI that looks made by a designer, not generated, for a web page, app screen, desktop tool, launcher, dashboard, game interface, in-world cue or concept mock-up. Picks one deliberate direction from a deck instead of defaults, builds from tokens, uses material and purposeful interaction states, holds a floor (contrast, focus, motion, touch targets, no invented facts), checks the result in a real browser with a linter and screenshots at three widths, and routes detail work to the specialist skills installed on the machine (typography, colour, layout, motion, accessibility, writing). Use whenever the user asks to design, build, mock up, restyle, polish or review a UI, or says it looks generic, templated or AI-made. Not for backend work or non-visual scripts.
---

# Good design

Method for UI that has a point of view. It is a thin layer over the specialist design skills: it decides direction, order of work and what must hold, then hands each detail to the skill that owns it. It carries its own deck of directions, a linter and a screenshot script.

Informed by four MIT-licensed skill sets (Hallmark, Taste Skill, UI/UX Pro Max, Jakub Krehel's interface skills). Their text is not bundled here. See `references/sources.md` for what was taken from each and what was left out.

## 0. Ground rules

1. **Order of authority.** The user's words, then the project's own design system (`DESIGN.md`, tokens, brand spec), then this skill's floor, then the specialist skills. A specialist never overrides the floor; the floor never overrides the project's brand.
2. **Show, never invent.** No made-up metrics, testimonials, logos or screenshots. A missing fact is an honest empty slot, named as one.
3. **Look at it.** Every claim about how it looks comes from a screenshot you took of the real page. Say so when you could not.
4. **Do not redesign what was not asked.** An existing design gets edits in its own system. A full redesign needs the user to say so.

**For a game interface or an in-world explanation**, use [gameplay cues](references/gameplay-cues.md). Check the actual game or captured frames at delivery size. The web headline, browser linter and page-width checks below apply only to web surfaces. For game marketing, leave the game, copies and settings untouched. Exclude GUI only by cropping existing footage in postproduction. Retain an essential cue only for its beat.

## 1. Read the room (5 minutes, before any pixels)

Collect, from the prompt and the project, in this order: a locked system (`DESIGN.md`, brand file, existing tokens, fonts in use); what the product really shows (a running app you can screenshot beats any illustration); who uses it and the one action the screen drives; the platform (web page, desktop app, game launcher, mobile).

Ask the user once, only about what you cannot infer: material (real screenshots, photos, numbers), audience, the one action, and a tone from the deck (`python scripts/deal.py --list`). Skipped answers are opt-outs: infer, and say what you picked in one line.

## 2. Choose a direction, do not default to one

Models drift to the same look: purple-blue gradient, rounded cards, centred hero, Inter. Break that by dealing a direction:

```
python scripts/deal.py --prompt "<the brief>" --tags launcher,game,dark --log .design/log.json
```

It scores the deck in `references/directions.json` against your tags, skips directions used in the last three builds recorded in the log, and prints the direction with a ready `:root` token block. Take the first result unless the product refuses it (say which pick you swapped and why). `--list` shows the deck. A user-named tone beats the deal. A custom direction is allowed when the user asks for one; write it in the same shape as a deck entry. For matte glass, tactile materials, expressive loading or technical desktop interfaces, use the Signal Matte direction and read [material and motion](references/material-motion.md).

## 3. Tokens first

Write the token block before any component: colours, two font families at most, a type scale, a spacing scale, radii, shadows, motion durations. Every colour and font in the page goes through a token. Components use tokens only. If texture is used, declare surface tint, grain, edge, shadow, and solid fallbacks as tokens. Treat material and animation as communication of hierarchy or lifecycle. For the type scale, spacing and colour maths, use the specialist skills (section 7) instead of inventing values.

## 4. Build the first screen first

One idea per screen, set large. The first screen shows the product's real thing, a headline in seven words or fewer, one sentence, one primary action. Build that, check it (section 5), then the rest. For app and tool screens (launchers, dashboards, settings) read `references/app-screens.md`: density, panels, states and keyboard rules differ from marketing pages.

**Concept GUI or mock-up?** Read `references/concept-standards.md` first. In short: it must be interactive the first time (every described feature reachable, with labelled mock data), it reuses one token set everywhere, it is verified before you show it (`scripts/lint.py` checks ids, handlers and script syntax; then click every control), and the build notes call it the literal implementation reference. A new design reference later means a full re-skin of the tokens.

## 5. The floor (does not bend)

Full list with the reason for each is in `references/floor.md`. Short form:

- Colour and font only from tokens. Text contrast 4.5:1 at least, large text 3:1.
- Visible `:focus-visible` on everything interactive. Targets 44 px for touch, never hover-only.
- Animate `transform` and `opacity` only. No `transition: all`. Every animation has a `prefers-reduced-motion` fallback. Long-running activity loops use adjacent text, a real lifecycle state, cancellation or pause where appropriate, and an app-level motion option when displayed alongside other work. Content is visible with scripting off.
- No `overflow-x: hidden` or `100vw` to hide a layout bug; fix the layout.
- No emoji as icons, no hand-drawn browser or OS windows, no card inside a card, no purple-to-blue gradient.
- About 80 words on any one screen. No eyebrow labels in tracked capitals.
- Eight control states exist: default, hover, focus, active, disabled, loading, error, selected (where they apply).

## 6. Check, fix, check once more

```
python scripts/lint.py path/to/page.html            # floor rules on the source
python scripts/shoot.py path/to/page.html --out shots   # 1440, 768 and 390 px screenshots
```

Look at all three screenshots. The 390 px shot from `shoot.py` is not a true phone layout (headless Chrome will not go below about 500 px): check phone width in a real browser tab with the viewport emulated at 390 px, and read `scrollWidth` and the bounding boxes of anything near the edge. Run the critique in `references/review.md`: list concrete findings (a measurement, not "feels tight"), fix them in one batch, shoot again. Two rounds at most; then report what is still open. Hand accessibility, type and layout findings you cannot judge to the matching specialist skill.

## 7. Which skill owns which detail

These are skills installed on this machine (names as listed by the harness). Load only the one the current detail needs.

| Detail | Skill |
|---|---|
| Type scale, font loading, truncation, wrapping, OpenType | `better-typography` |
| Palette, semantic tokens, contrast maths, dark mode | `better-colors` |
| Spacing, grouping, alignment, responsive structure | `better-layout` |
| Keyboard, focus, ARIA, forms, screen readers | `better-accessibility` |
| Radius, shadows, optical alignment, icons | `better-ui`, `emil-design-eng` |
| What to animate, durations, easing, springs, gestures | `animate`, `review-animations`, `emil-design-eng`, `apple-design` |
| Activity indicators, matte materials, transition specimens | [Material and motion](references/material-motion.md), `micro-interaction-spec`, [activity material template](assets/activity-and-material-template.html) |
| Real product styles, navigation and component examples | [Inspiration library](references/inspiration-library.md), `design-critique`, `tastemaker` |
| Naming a motion effect you can only describe | `animation-vocabulary` |
| Interface copy: labels, errors, empty states | `better-writing` |
| Whole-screen critique and ranked review | `better-interface`, `design-critique` |
| Build from a Figma file or an image | `build-design` |
| Variants of one component, its states, stress tests | `variant`, `state-machine`, `break` |
| Page-level looks and anti-slop floors, themes | `hallmark`, `design-taste-frontend`, `tastemaker` |
| Searchable styles, palettes, font pairings, UX guidelines | `ui-ux-pro-max` |
| Design systems, brand, slides, banners, UI styling | `design-system`, `brand`, `slides`, `banner-design`, `ui-styling` |
| Charts and dashboards | `dataviz` |
| Heavy motion and scroll sites | `cinematic-scroll-storytelling`, `build-awwwards-quality-sites` |
| Interaction laws (Fitts, closure, similarity), micro-interactions | `fitts-law`, `law-of-closure`, `law-of-similarity`, `micro-interaction-spec` |

Use the [inspiration library](references/inspiration-library.md) for a reference-led brief or design iteration. Study two or three relevant examples and distill the transferable interaction or token decisions. Choose a reference for its job and platform, check its terms before reuse, and avoid importing premium components or proprietary visual identities.

When two of them disagree (for example, one asks for a hero effect and another bans it), apply section 0 rule 1, say which you followed, and move on.

## 8. Report

Say in plain words, with concrete names and numbers: the direction and why; what the page shows that is real and what is a named empty slot (and which data is mock); the lint result as printed; the screenshots you looked at; findings fixed and findings still open; anything uncertain or possibly out of sync between the design and its notes; what the user must supply to improve it most (the one piece of real material). If an earlier pass of yours left a mistake, say what it was. For a reported visual bug, say what was actually wrong in one sentence.

## Files

- `references/directions.json`: the deck of directions (palette, fonts, radius, motion, density, signature, avoid). `python scripts/deal.py --list` prints it.
- `references/concept-standards.md`: standards for concept GUIs and build notes, adapted from `app-idea-to-build-prompt`.
- `references/floor.md`: the floor with reasons.
- `references/app-screens.md`: rules for launchers, dashboards, settings and tool windows.
- `references/review.md`: the critique round.
- `references/sources.md`: what came from the source skill sets and external guidance.
- `references/material-motion.md`: material hierarchy, functional state animation and verification.
- `references/inspiration-library.md`: vetted component, navigation, style and template references, with selection guidance.
- `assets/activity-and-material-template.html`: original, dependency-free interactive specimen for matte surfaces and six activity states.
- `assets/design-brief-template.md`: reusable template for capturing source references, original tokens, workflows and design review.
- `scripts/deal.py`: deals a direction and prints tokens. `--list`, `--check` (contrast of every deck entry).
- `scripts/lint.py`: static floor checks on HTML and CSS.
- `scripts/shoot.py`: headless Chrome or Edge screenshots at 1440, 768 and 390 px.
