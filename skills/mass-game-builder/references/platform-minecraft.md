# Minecraft Path: start here

A modpack is judged on three things the other paths barely touch: **de-risking spikes before building**, **an enforced art contract**, and **performance and quality as release blockers**. The path is project-neutral: genre, device and world systems come from the user's vision, never from an example.

## What to read, by job

| Job | Read | Skip unless needed |
|---|---|---|
| New modpack | `minecraft-modpack.md`, then `minecraft-quality-standards.md` | the rest |
| Choosing version, loader, mods | `minecraft-toolchain.md` | |
| Spikes (de-risk first) | `minecraft-modpack.md` section 3, `_project/SPIKES.md` | |
| Art direction pass, or adding any building, texture, sound, prop, UI | `minecraft-art-direction.md` | |
| Quality or performance gate | `minecraft-quality-standards.md`, `_project/PERF_BUDGET.md`, `_project/QUALITY_BAR.md` | |
| Procedurally generated places | `minecraft-worldgen.md` | only for packs that have them |
| Survival-horde systems | `minecraft-systems.md` | only for that genre |
| Vision spec | `optional-modules.md` R3 plus `assets/templates/minecraft/VISION_SPEC_MODPACK_ADDENDUM.md` | |

**Project-specific files, only if the user says the project is Ruined City:** `minecraft-kickoff-ruined-city.md` and `assets/examples/RUINED_CITY_GAME_VISION.md` (very long). Never read them for another pack: their choices would leak into it.

## Where this path differs from the shared standard
- Java caps (about 20 lines per method, 300 per file) from `minecraft-modpack.md` section 5 apply and are enforced by `check_modpack.py`, overriding `standard.md` section 8.
- Gates are the M-gates, not G1-G5.
- Survival-horde, hordes and procedural cities: loop, feel, scope cap, fun test and edge cases come from `minecraft-systems.md`; the vertical slice is **one district type end to end**.
- Performance is written as numbers against a named reference device (`PERF_BUDGET.md`): streaming generation, entity budgets, event-driven AI, gates M-P1 to M-P4.

## Scripts
`scripts/scaffold_modpack.py` creates the repo. Checks: `check_modpack.py`, `check_palette.py`, `check_structures.py`, `check_frametimes.py`, `check_logs.py`; art helpers: `gen_lineup.py`, `palette_from_refs.py`. Python needs `Pillow` and `nbtlib`. None of them has been run against a live Minecraft: the lineup function and every in-game gate need the user's machine.
