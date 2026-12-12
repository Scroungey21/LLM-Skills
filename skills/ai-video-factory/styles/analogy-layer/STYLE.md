---
id: analogy-layer
status: composer
recipes: []
formats: [documentary-long-form]
---
# Analogy layer (composer)

## What it is
A big-picture metaphor that persists through one documentary and grows as the story goes on:
a chessboard where each chapter moves a piece, a detective board that fills in, or a mosaic
that gains tiles toward a picture. It composes over any style. It returns every two or three
chapters, highlights the newest reveal, and previews one or two items that come next.

## Data
analogy_state.json holds one entry per chapter with: visible, revealed_this_chapter, hidden,
next_preview. Opus writes it during the outline stage.

## Directives
1. One metaphor per film, chosen at the outline stage and recorded in outline.json.
2. One scene component reads analogy_state.json. Nothing is redrawn by hand per chapter.
3. Return every two or three chapters, not every chapter, unless the film is short.
4. Previews show only items the next chapter introduces (no spoilers beyond the next question).

## Gates
- ANALOGY-1: the state matches the chapter list. Bite test: a state that reveals an item before its chapter must fail.
- ANALOGY-2: return cadence within the film's plan.
- ANALOGY-3: the metaphor's items are sourced or labelled as illustration.
