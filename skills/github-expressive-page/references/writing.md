# Plain writing for repo pages

Goal: a README that sounds like the person who built the thing, explaining it to someone sitting next to them.

These rules apply to every line a visitor reads: the README, the About text, alt text, captions, the social preview, release notes and pages in `docs/`.

They are plain English from ASD-STE100 Simplified Technical English (STE), with the owner's conditions on top. Where the two disagree, the conditions win.

## The owner's conditions, in order

1. **Clear first.** A short or merged line that can be misread is not finished. For that part, follow the STE rules below, even if it gets longer.
2. **One sentence rather than two or more.** Merge them ("Tap the map to zoom in, or hold it to move it around"), unless two read better.
3. **No repeated words.** Use a synonym wherever one is needed. Names are the exception (see "One name for one thing").
4. **Short explanations first.** Say it in as few words as still make sense.
5. **Human and straightforward.** No marketing tone, no business tone, no slogans, no praise that states no fact.

Two limits keep those honest:

- A button, menu or item keeps the exact name that is on screen, so that the reader can find it.
- A line the owner wrote or edited stays as it is, unless they ask for a change.

Instructions, rules, errors and anything where a wrong reading costs the reader something get the STE rules in full. A story or a joke in the owner's voice gets the conditions and the sentence shape, and keeps its voice.

## STE rules

### Sentences

- Use the active voice: say who does what. Passive is fine in a description only when the actor is unknown or does not matter.
- Use at most 20 words in an instruction and 25 in a description. Split a merged sentence that passes the limit.
- In a procedure, give one instruction in each sentence, in the command form ("Run the installer").
- Keep subjects, articles and verbs. Do not drop words to save room.
- Do not use semicolons.

### Words

- Use a plain verb, never a two-word one ("remove", not "take off").
- Use a verb for an action, not a noun made from it ("inspect", not "perform an inspection").
- Use simple tenses. Keep a compound form when it carries something the simple one loses ("may have failed").
- Prefer the common word to the formal or rare one, and use a word in one meaning.
- Put at most three nouns in a row.
- Cut words that claim quality ("seamless", "powerful", "amazing").
- Explain a technical term once, where it first shows up.

### One name for one thing

Files, commands, features, screen labels and technical terms keep one name on the whole page. If it is a "board", do not also call it a "canvas" or a "sheet". The third condition covers ordinary words only.

### Paragraphs and lists

- Keep one topic in each paragraph, in at most 6 sentences.
- Use a list for 3 or more steps or conditions. Number the steps that happen in order.
- Start a warning with the command or the condition: "Back up `save.dat` before you run the patcher."

### Facts

- Keep every hedge, number, condition and exception. "May fail" does not become "fails".
- Add no fact that the project did not show you.

## Repo page rules

1. Every sentence has a subject that is a real thing: "The launcher hashes 156 files and lists the ones that changed."
2. Use the real names: files, flags, versions, platforms, numbers. Not categories.
3. Give a number with its context or give nothing. "Checks 156 files in about 10 seconds on an NVMe drive" or leave speed out.
4. Say what does not work. One honest paragraph is worth more than a feature list that is half unbuilt.
5. Assume a smart person who has never seen the project.
6. Keep paragraphs short. Use bullets only for parallel items, and a table only for parallel facts.
7. Sentence-case headings. No emoji in headings or bullets.
8. If a sentence could appear in any other README, delete it or make it specific.
9. Do not end with a summary of the page.
10. Do not write about the writing ("This README will guide you...").

## Rewriting a page that exists

1. Read the whole text for what it must still say afterwards.
2. Rewrite line by line: conditions first, then the STE rules.
3. Check each result for lost facts, changed certainty and repeated words.
4. In a box of fixed size (About, social preview, badge), count characters too.

Leave these as they are: licence and legal text, quotes, credits, file names, identifiers, log messages and the owner's own lines.

## Slop tells (clusters matter more than any one)

- Buzzword intro: "A powerful, seamless solution that leverages..."
- Emoji as bullets or at the start of headings.
- Symmetric bold-lead bullets: "**Fast** - ...", "**Flexible** - ...", "**Secure** - ...".
- "Not just X, it's Y" and "more than just a ...".
- Triplets everywhere, or every section with exactly three bullets.
- Claims with no source, number or example: "blazing fast", "enterprise-grade", "highly extensible".
- Marketing taglines: "Unleash the power of...", "Your all-in-one...".
- Sections that exist for completeness: Vision, Philosophy, Why X?, Key Highlights, Future Outlook.
- A header with more than one row of badges.
- A directory tree annotated line by line, or an "Architecture Overview" nobody asked for.
- Fake social proof: "trusted by thousands", a star-history chart on a 3-star repo.
- Title Case Every Heading.
- Inflated verbs: showcases, boasts, serves as a testament, pivotal, crucial, vibrant, delve.
- Closing line like "Happy coding!" or "Feel free to contribute!" at the end of every section.

## Banned phrases (the linter flags these)

seamless, seamlessly, robust, powerful, leverage, cutting-edge, state-of-the-art, next-generation, revolutionary, game-changing, blazing fast, lightning-fast, unleash, unlock the power, elevate, empower, supercharge, harnessing / "harness the", delve, tapestry, testament, pivotal, crucial, vibrant, dive into, "in today's", "whether you're a beginner", "not just", "more than just", "at its core", "one-stop", "all-in-one", "enterprise-grade", "best-in-class", comprehensive, holistic, ecosystem (unless it has a plugin ecosystem), journey, "built with ❤", "happy coding".

"Intuitive" and "user-friendly" are also out: show it with a screenshot instead of saying it.

Em dashes as a habit are a tell. Use a period or a comma.

## Before and after

| Slop | Plain |
|---|---|
| "A powerful, seamless launcher that elevates your gaming experience." | "A Windows launcher for a game's community patch. It finds the game, checks the patch, and starts it." |
| "**Smart Save Protection** - Never lose progress again!" | "Backs up your save before anything touches it, and restores it if a test run crashes." |
| "Robust architecture built on cutting-edge .NET." | "Written in C# on .NET 10 with Avalonia for the window." |
| "Get started in seconds! 🚀" | "Install: 1. Install the .NET 10 SDK. 2. Run `dotnet build`. 3. ..." |
| "Comprehensive test coverage ensures reliability." | "15 of 328 required items have a passing test. The rest are untested, not known broken." |

## When the project has a voice

If the author has a dry, direct way of talking in commit messages and notes, copy that register. If not, stay neutral and plain. Humor only if it is theirs.

## Source

The STE rules are summarised from [danyuchn/asd-ste100-skill](https://github.com/danyuchn/asd-ste100-skill) (MIT licence), by way of the `text-unslop` skill. This is a summary, not the standard, and it does not include ASD's dictionary of approved words. Do not call a page STE-compliant. ASD gives out the standard itself at asd-ste100.org.
