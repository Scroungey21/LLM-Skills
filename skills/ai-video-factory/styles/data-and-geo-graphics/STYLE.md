---
id: data-and-geo-graphics
status: ready
recipes: [07, 22, 23, 24, 25, 26, 27, 37, 43]
formats: [documentary-long-form, short-vertical]
sources: [sources/scenario-remake/references/story-engines.md (engine A, HUD counter), sources/prompt-library]
---
# Data and geography graphics

## Can do
Bar and line charts built as objects, timelines, crowd counts, side-by-side comparisons, map
routes, a globe with a highlighted region, and a planning table driven by sourced positions.

## Directives
1. Data fidelity: heights, positions and counts are computed from the data table. Nothing is
   smoothed or invented (recipe 24: plot exactly; recipe 23: heights proportional to values).
2. Every chart carries a source line on screen: publisher, year, unit.
3. Coastlines and borders come from public data (name the dataset and check its licence).
   Never draw coastlines by hand (recipe 22).
4. War room (37): positions and moves only from sourced data. No invented positions.
5. Money stacks (43): invented currency is allowed only if labelled as an illustration of the amounts.
6. Crowd counts (26): exact numbers. The on-screen sentence is the source's wording.
7. Comparisons (27): no real product brand marks unless the film is about that brand, sourced.

## Gates
- DATA-1: values match the table within a pixel tolerance. Bite test: a value changed by 5% must fail.
- SRC-1: source line on every chart.
- MAP-1: map dataset named and licence logged.

## Render
Blender for 3D bars and globe; Remotion for flat charts with exact text. Check the approval still against the table.
