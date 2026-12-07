# Plain writing for repo pages

Goal: a README that sounds like the person who built the thing, explaining it to someone sitting next to them.

## Rules

1. Every sentence has a subject that is a real thing: "The launcher hashes 156 files and lists the ones that changed."
2. Use the real names: files, flags, versions, platforms, numbers. Not categories.
3. Give a number with its context or give nothing. "Checks 156 files in about 10 seconds on an NVMe drive" or leave speed out.
4. Say what does not work. One honest paragraph is worth more than a feature list that is half unbuilt.
5. Explain each term once, where it first shows up. Assume a smart person who has never seen the project.
6. Short paragraphs. Numbered steps for procedures. Bullets only for parallel items. A table only for parallel facts.
7. Sentence-case headings. No emoji in headings or bullets.
8. If a sentence could appear in any other README, delete it or make it specific.
9. Do not end with a summary of the page.
10. Do not write about the writing ("This README will guide you...").

## Slop tells (clusters matter more than any one)

- Buzzword intro: "A powerful, seamless solution that leverages..."
- Emoji as bullets or at the start of headings.
- Symmetric bold-lead bullets: "**Fast** - ...", "**Flexible** - ...", "**Secure** - ...".
- "Not just X, it's Y" and "more than just a ...".
- Triplets everywhere; every section exactly three bullets.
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
| "Comprehensive test coverage ensures reliability." | "Benchmark: 12 of 100 points. 15 of 328 required items have a passing automated test; the rest are untested, not known broken." |

## When the project has a voice

If the author has a dry, direct way of talking in commit messages and notes, copy that register. If not, stay neutral and plain. Humor only if it is theirs.
