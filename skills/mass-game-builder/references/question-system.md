# The Question System

Ask enough that nothing important is guessed, and never more than that. Every question arrives with a recommended answer.

## Contents
1. Opening
2. Choosing a job
3. Choosing how
4. Classifying a new game
5. Speccing the vision
6. Between jobs
7. Rules for every question

## 1. Opening
Read the message and any project files first. Then one of two:

**The request is clear** ("fix the jump in my Godot platformer"): read it back with one tappable confirmation.
> Job: fix, then verify by running. Platform: Godot. Involvement: I check in when it works.
> **Go (recommended)** / Change the job / Ask me more first

**The request is loose** ("make me a game"): ask the job (section 2), in one card.

## 2. Choosing a job
Offer at most 4 options that fit the situation. When more fit, ask the family first, then the job.

| Family | Jobs |
|---|---|
| **Find the game** | pitch ideas from a game they like (R1-R2) · spec their own idea (R3) |
| **Build it** | build the standard way · step-by-step loop (L) · Minecraft modpack · port to Roblox (B) |
| **Improve it** | audit, remaster or remake (A) · juice and polish (P) · art direction pass |
| **Check and ship** | playtest (T) · QA and handover · Minecraft quality gate or spikes · tools and toolchain |

## 3. Choosing how
One card, asked once per job:
- **Involvement:** approve each step / **approve each phase (recommended)** / only at gates.
- **Depth:** quick pass / thorough.
- **Anything to include or avoid** (free text, skippable).

## 4. Classifying a new game
Only what is still missing, at most 3 per message:

| Question | Recommend from |
|---|---|
| Engine or platform: Godot, Roblox, Minecraft modpack, other | existing project, else Godot |
| Game type | the pitch (`genres.md`, that section only) |
| Players: solo, local, LAN, online | the pitch; solo if unsaid |
| Look: 2D or 3D, and the direction they want | their references. Offer 2-3 different directions; no default style |
| Target: PC, web, mobile | where they play |

These are expensive to reverse. Colours, keys, timers and prop placement are yours to decide and log in `_project/DECISIONS.md`.

## 5. Speccing the vision
Offered after research or when the idea is thin, never forced. Three ways (details in `optional-modules.md` R3):
- **Fill-in:** they edit `assets/templates/VISION_SPEC_TEMPLATE.md`, you ask only about gaps and clashes. Pre-write your suggestions into it so they correct instead of compose.
- **Interview:** one question at a time, each with 2-4 options and a recommendation, or open when the answer must be theirs. Recap after each topic.
- **Hybrid:** they fill what they know, you interview for the rest.

## 6. Between jobs
When a job ends, report in a few lines and name the one or two sensible next jobs in a single sentence or card. Do not replay the whole menu.

## 7. Rules for every question
- Recommended option first, with a reason tied to their game.
- Ask about what they will see or feel, not about implementation.
- Never ask what they already said, what a file in the project answers, or what you can cheaply decide.
- "You decide" and "skip" are complete answers.
- Use the ask-user tool when there is one; otherwise numbered questions with lettered options.
- Outside the vision interview, at most 3 questions per message.
