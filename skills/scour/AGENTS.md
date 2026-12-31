# For agents changing this skill

Scour is a research skill: instructions in `SKILL.md`, standard-library Python under `scripts/`.
Using it is described there. Changing it: read `ARCHITECTURE.md`, then `DECISIONS.md`.

```
python -m unittest discover -s tests
python tools/check_discipline.py          # --map lists every file
python benchmarks/run_benchmarks.py       # about 2 minutes
```

- Put a decision in `scripts/rules`, an outside system in `scripts/connections`, a command in
  `scripts/entrances`.
- No third-party packages. `yt-dlp` and `pdftotext` are optional and their absence is reported.
- Do not weaken the quote gate, the robots and private-address checks, or the untrusted-page markers.
- Do not let saturation, a milestone or a failure end the loop.
- Changing traversal, strategy or parent selection needs a benchmark run on unseen seeds, and an honest
  update of `benchmarks/RESULTS.md`, losses included.
- Before saying done: tests, checker, and use the command you changed.
