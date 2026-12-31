# Scour

A research and invention engine for coding agents. It keeps a growing research graph, refuses claims that
are not in the saved page, attacks its own ideas, and continues until you stop it.

It first asks what you want (money, deadline, skills, limits). Then it measures each idea: proven and
potential demand, competition ratio, uniqueness, audience depth and a target line (little competition,
fast to money, no marketing spend). Unmeasured never counts as passed.

- **Install:** copy this folder into your agent's skill folder (for Claude Code, `.claude/skills/scour`).
- **Needs:** Python 3.9 or newer, a shell, and an agent with web access. Optional: `yt-dlp`, `pdftotext`.
- **Use:** "Use Scour to find ... . Keep going until I stop you." Instructions for the agent: `SKILL.md`.
- **Look at results:** open `notebook.html` in the run folder; `graph.canvas` opens in Obsidian.
- **Check:** `python -m unittest discover -s tests` and `python tools/check_discipline.py`.

## Known limits

- Whether it beats a single prompt or Aggregate Deep Research on real objectives is **not measured**.
- Only the GitHub adapters were tried against the live service; `x-recent` never was.
- Reddit and X cannot be pulled by the scripts for free. The agent reads them by search or your browser,
  so demand counts there are small samples.
- The limits of the target line are chosen, not measured. Edit `assets/measures.json`.
- Demand counts are only as honest as what the agent records. A passed line does not promise income.
- The measuring and interview parts are unit tested; no full live run has used them.
- Tested on Linux with Python only; not on Windows, Codex, Hermes, OMP or local models.
- Gates check that a quote exists, not that it means what the claim says.
- It reads static pages; JavaScript sites, logins and most social platforms need your agent's own tools.
- Research stops when the agent's turn ends unless you start `runner.py`, which costs model usage.

Measurements: `benchmarks/RESULTS.md`. Credits: `NOTICE.md`. Design: `ARCHITECTURE.md`.
