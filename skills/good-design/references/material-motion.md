# Matte material and meaningful activity motion

Use this reference for a requested tactile, frosted, matte or expressive interface, especially a technical desktop application with long operations. Signal Matte is a suitable direction in the deck, but user and brand decisions still take priority.

## Material hierarchy

- Stable content foundation: one nearly opaque surface for forms, tables, chat, and charts. A fine static grain or softly tinted highlight can give the whole product a tactile finish.
- Raised controls: slightly lighter matte treatment, thin translucent rim, restrained shadow. Apply frosted glass selectively to the navigation, command palette, toast, modal or floating toolbar. Keep text and measured data readable against every underlying color.
- Overlays: dim background to separate a focused transient action. Avoid deep stacks of translucent surfaces and variable blur where it obscures text.
- Declare tokens for surface, sheen, grain, edge, shadow, background, accent, text, and solid fallback. Use CSS background layers, static texture and a light backdrop blur when appropriate. Avoid GPU shader backgrounds, animated blur and continually repainting gradients on GPU-intensive work surfaces. Respect high contrast and reduced transparency preferences where available and supply a solid setting where the system does not expose one.

Fluent and Apple document material roles and legibility: [Fluent materials](https://fluent2.microsoft.design/material/), [Apple materials](https://developer.apple.com/design/human-interface-guidelines/materials).

## Motion grammar

| State | Original activity metaphor | Timing and behavior |
|---|---|---|
| Inspecting/searching metadata | Small orbiting circles | Quiet 1.5–2 s loop while work is indeterminate. |
| Preparing, loading, installing | Turning gear | Slow 2–3 s rotation beside the named preparation stage. |
| Downloading/transferring | Falling droplets or flowing packets | 1–1.5 s loop with actual bytes/percent as the reliable progress indication. |
| Thinking/generating | Three softly moving points | 1.2–1.5 s. Use distinguishable prefill and streaming labels. |
| Benchmarking/calibrating | Small moving bars | 1–1.3 s, label sampler, checkpoint or trial. This is activity, not simulated telemetry. |
| Paused, cancelled, error, complete | Static icon, actual text, retry or check | Stop loops and show outcome; never animate a ready/idle CPU or GPU merely for decoration. |

A progress indicator is indeterminate if there is no real total. When a total is known, expose a labeled determinate bar and real counts. Never use ornamental motion to claim speed, a percent, completion or accuracy. Show explicit cancel/pause when supported and keep error recovery visible.

For fast interaction, use 100–160 ms pressed/selection feedback, usually 180–260 ms for popovers and destination transitions, and approximately 180–300 ms for modal entrance. Opacity and transform are the only animated properties in the normal template. Easing should settle quickly: `cubic-bezier(.23,1,.32,1)` on entry, `cubic-bezier(.65,0,.35,1)` for travel, linear for true spins. Use springs only for direct-manipulation interaction when velocity/interruptibility matters.

Use an animation only for an intentional navigation or state change. Updates from polling, streaming or ETA must keep DOM identity and focus and avoid restarting animations every tick. Stop or pause animation off-screen, on inactive windows or when the user turns it off. If movement runs alongside other usable content, provide a reachable motion-off/pause setting. Support `prefers-reduced-motion: reduce` and use static high-clarity status text. Prefer fixed-size indicators to avoid layout shift. Avoid strobing or unpredictable movement.

## Reusable template and interaction audit

Open [activity-and-material-template.html](../assets/activity-and-material-template.html) locally. Its six specimens demonstrate original CSS-only indicators and material controls using fake activity labels, without network or GPU shaders. Adapt tokens and semantic states; copy only the required stage components.

Check the result through actual journeys: start, cancel, pause, resume, completion, error, switching mode, and updating a list in motion. Test reduced motion and solid material, keyboard focus, screen width and visible labels, text and state contrast, and stable row/control dimensions. Record responsiveness under representative GPU/CPU load before enabling a heavier effect.

Related references: [Carbon progress guidance](https://www.carbondesignsystem.com/building-blocks/core/components/progress-bar/guidelines), [Material motion](https://m3.material.io/styles/motion/overview), [W3C pause/stop/hide](https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide.html). Use the installed animate and review-animations skills for detailed motion evaluation.
