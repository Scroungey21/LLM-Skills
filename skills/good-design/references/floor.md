# The floor

Rules that hold on every screen. `scripts/lint.py` checks the ones marked (lint). Each has its reason, so you can tell a real exception from an excuse. An exception is written down in the page's top comment with the reason; silence is not an exception.

## Colour and type
1. **Every colour and font comes from a token declared once** at `:root`. (lint) A page with ten literal hexes cannot be re-themed or audited, and is the first sign of generated work.
2. **Text contrast 4.5:1, large text (24 px or 19 px bold) 3:1,** UI boundaries and focus rings 3:1. Measure with `better-colors`; do not eyeball dark themes.
3. **Two font families at most** (three if one is mono). Body 16 px or more for comfortable layouts. Dense desktop tools may use the 13–14 px body scale defined in app-screens.md. Labels are the body face a step smaller, in sentence case, untracked: no eyebrow labels in tracked capitals. (lint warns)
4. **One heading weight and colour.** Never one italic word inside a roman heading.

## Motion
5. **Animate `transform` and `opacity` only.** No `transition: all`; no transitions or keyframes on width, height, top, left or margins. (lint) Layout animation janks and shifts content.
6. **Every animation has a `prefers-reduced-motion: reduce` fallback,** and content is visible with scripting off. (lint)
7. **Motion says something:** an entrance orients, a state change confirms, a transition keeps spatial continuity. Use distinct activity loops for meaningful ongoing stages and stop them on completed, paused, failed, cancelled or hidden work. Keep labels and measured progress available independently. Long-running motion alongside other content has a pause/off option. Durations 120 to 240 ms for controls, usually 180 to 300 ms for panels. Never 0 ms state changes on a thing the user just pressed without some feedback.

## Interaction
8. **Visible `:focus-visible` on everything interactive, shown instantly.** Never remove an outline without replacing it. (lint)
9. **Targets 44 px for touch, 32 px minimum in dense desktop tools,** with 8 px or more between neighbours. Nothing is hover-only.
10. **The eight states exist** where they apply: default, hover, focus, active, disabled, loading, error, selected. A disabled control says why (a title or helper line).
11. **Forms:** visible labels (never placeholder-only), the error beside its field, helper text before the error, no data lost on a failed submit.

## Layout
12. **No horizontal scroll at 320 px.** Use `overflow-x: clip` on `html` and `body`; never `hidden` or `100vw` to mask a bug. (lint) Grid tracks that hold images use `minmax(0, 1fr)`.
13. **One container width, centred and capped;** at wide sizes the gutters grow, the measure does not. One column gap, one radius per nesting level, one primary button style.
14. **The first screen at 1280x800 shows the headline, one sentence and the primary action** with no scrolling. About 80 words on any one screen.

## Honesty
15. **No invented metrics, testimonials, logos, reviews or screenshots.** A missing fact is a labelled empty slot ("add a screenshot here, 1600x900"). Placeholder photographs are marked as stand-ins in the report.
16. **Product screens are the real product** (screenshot it) or a faithful, working HTML of it. No hand-drawn fake browser or OS window chrome.

## Taste floor (the usual tells of generated UI)
17. No purple-to-blue gradient, no card inside a card, no emoji as icons, no glow on everything, no centred-everything layout, no three-icon feature grid unless the product really has three equal things. Icons come from one set, one stroke weight.
18. Decorative status dots, arrows glued to link text and middle-dot-joined meta strings are cut. Dots may communicate processing when accompanied by an explicit state label.
19. Glass and texture are intentional material choices: stable readable content surfaces, lightly frosted navigation or overlays, contrast tested on the worst underlying color, and solid and reduced-motion alternatives. Avoid animated blur, nested transparency and shader-heavy effects in a work surface.
