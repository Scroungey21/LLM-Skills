---
name: game-unslop
description: Audit and improve game art that looks generic, templated, AI-like, mechanically varied, unfinished or inconsistent with its scene. Use for design unslop, visual quality reviews, game style drift, and repair of environments, signs, HUDs, sprites, materials, models and animation at play scale. For wording alone use text-unslop.
---

# Game Unslop

Find the precise choice that makes the scene feel wrong. Make the smallest change that restores its character, or replace the design when its underlying idea fails. Never infer authorship from appearance.

## Establish the standard

Read the current brief, protected decisions and art direction. Name what the player must spot first, what should recede, and what makes this game recognizable. Separate the owner's deliberate choices from accidental habits in the current build. An approved outlier outranks a statistical majority.

Use the nearest approved example with the same job. Compare its silhouette, proportions, value range, edge treatment, material, type and motion to a sibling **and** to its immediate surroundings. Inspect the whole family too. A whole family can look equally generic. Find one concrete outside reference when the project itself has no good answer. Prefer physical construction, observed use or a documented visual tradition. Record the specific mechanism worth adapting. Keep names, protected artwork, controls and game rules intact.

## Review at play scale

1. Establish build, seed, time, camera, field of view, resolution, exposure and UI where relevant. Use existing evidence or capture safely within scope. Match the real player view. Look at a thumbnail, a normal frame, a close view and the approach in motion where possible. State what you could not see.
2. Inventory visible families and comparable roles. Inspect one scene across depths and one family across scenes. Include adjacent failures and one thing worth keeping. For a broad review, track which areas and states remain unseen.
3. For multiple images use the local [screening tool](references/screen.md) if feasible. It suggests comparisons for human review. Always look at the actual images. A clean scan cannot clear a scene. For a single screenshot or missing dependencies, compare visually using the [diagnostic guide](references/diagnosis.md).
4. Try to disprove each suspicion. Does repetition convey a shared manufacturer, wayfinding, rhythm or a gameplay rule? Is the apparent gap deliberate? Could focus, scale, capture compression, scene lighting or a different state explain it? Inspect the source or isolate one layer before asserting a cause.
5. Test the opposite failure. If everything matches, hide the names and colors mentally. Could two unrelated places trade identities without any loss? If everything differs, what should stay shared so the player can read the world? Avoid making everything unique.

## Decide and act

For each material finding give the **location or frame**, **visible symptom**, **comparison**, **effect on play or identity**, **likely cause and confidence**, **repair** and **pass check**. Point to an asset, node, property or drawing decision when known. Distinguish seen defects from plausible causes and taste. Bundle repeats by root cause and list affected instances. Prioritize obstruction or false signals, then repeated loss of identity, then local finish. Drop weak suspicions. Zero findings is valid.

If asked to audit or compare, leave the game alone. If asked to fix, preserve a reversible baseline. Remove noise before adding geometry. Choose a source edit over per-instance patches when the source caused the fault. Keep editable assets, collision, performance, accessibility, localization and game timing in scope. Replace the concept when a local adjustment cannot recover its intended read. Explain the tradeoff and honor any requested approval step.

Repeat the original test under matched conditions, then try the neighboring view or worst relevant state. Check the adjacent family for regressions. Record before, after, what stayed fixed and what still needs testing. Never label a proposal as verified. Use plain language and exact on-screen names. Keep the evidence near each claim.

See [diagnosis and worked examples](references/diagnosis.md) for the reference methods and repair choices.
