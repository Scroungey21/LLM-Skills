---
name: text-unslop
description: Write or rewrite text that people read so that it is plain, clear and human, never padded or salesy. Use when the user says "unslop the text" or "unslop this", or says that text sounds like AI, like marketing or like business writing. Covers game text, UI labels, hints, buttons, dialogs, error messages, instructions, READMEs, reports and store listings, including every line a player can read in a game or app project. Based on ASD-STE100 Simplified Technical English with the owner's own conditions on top.
---

# Text unslop

Plain English from ASD-STE100 Simplified Technical English, adjusted by the owner's conditions. Where the two disagree, the conditions win.

## What "unslop the text" means

The words alone are a full request: do not ask what is meant. Find the target, then use the rules below.

| What is in front of you | What to rewrite |
|---|---|
| Text in the message, or a file or page the user named | That text |
| A game or app project | Every line a player or user can read ("In a game or app", below) |
| Nothing to work on | Ask for the text |

## The owner's conditions, in order

1. **Clear first.** A short or merged line that can be misread is not finished. For that part, follow the STE100 rules below, even if it gets longer.
2. **One sentence rather than two or more.** Merge them ("Tap the map to zoom in, or hold it to move it around"), unless two read better.
3. **No repeated words.** Use a synonym wherever one is needed.
4. **Short explanations first.** Say it in as few words as still make sense.
5. **Human and straightforward.** No marketing tone, no business tone, no slogans, no praise that states no fact.

Two limits that keep those honest:

- A button, menu or item keeps the exact name that is on screen, so that the reader can find it.
- A line the owner wrote or edited stays as it is, unless they ask for a change.

## STE100 rules (for whatever the conditions leave open)

- Active voice: say who does what.
- A plain verb, never a two-word one ("remove", not "take off"; "start", not "kick off").
- A verb for an action, not a noun made from it ("inspect", not "perform an inspection").
- Keep subjects, articles and verbs: do not drop words to save room.
- Simple tenses. Keep a compound form when it carries something the simple one loses ("may have failed").
- At most 20 words in an instruction and 25 in a description. When a merged sentence would pass that, split it.
- No semicolons. At most three nouns in a row.
- A list for three or more steps or conditions.
- Keep every hedge, number, condition and exception. Add no fact that the source did not state.
- Cut words that claim quality ("seamless", "powerful", "trusty", "amazing").

Instructions, rules, errors and anything where a wrong reading costs the reader something get these in full. Flavour text, stories and jokes get the conditions and the sentence shape, and keep their voice.

## Working method

1. Read the whole text for what it must still say afterwards.
2. Rewrite line by line: conditions first, then the STE100 rules.
3. Check each result for lost facts, changed certainty and repeated words.
4. In a box of fixed size (a button, a card, a bubble), count characters too, and check the longest translation if there are any.
5. For text in a message, give the rewritten text alone. Show a before and after only when asked. In a project, keep the record below.

## In a game or app

1. **Collect** every line a person can read: translation files, the text, placeholder and tooltip fields of screens, strings that scripts put on screen, and the store listing or README if the user means those too. Search the code: do not work from memory.
2. **Leave alone** identifiers, file names, log messages, credits, licence and legal text, quotes, names that players already know, and the owner's own lines (look in the decisions log and the history).
3. **Write a sheet** with one row for each changed line: where it is, the old text, the new text. It lets the owner put any line back. When the user asks for a demo or a comparison, show the sheet and wait before you change a file.
4. **Apply** the new lines to the source text, then to each language that has the line. Say which translations no native speaker has read.
5. **Check the fit.** New words can be longer: look at each changed screen, in the longest language and on the smallest and widest screen. Rebuild the fonts if they hold only the characters in use.
6. **Run the tests**, update the ones that quote old lines, and report how many lines changed, where the sheet is and what you left alone.

## Source

The STE100 rule summary is adapted from [danyuchn/asd-ste100-skill](https://github.com/danyuchn/asd-ste100-skill) (MIT licence). ASD's own dictionary of approved words is not included; ASD gives out the standard itself at asd-ste100.org.
