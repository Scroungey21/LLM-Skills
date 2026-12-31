# Runtimes

Run `report.py probe RUN`, then check what your own runtime offers: subagents, parallel tool calls, web
search, a browser, file access, a shell. Use only what you verified.

| Mode | When | How |
|---|---|---|
| A, several agents | subagents exist and the user accepts the cost | each runs the loop with its own `--worker a`, `b`... Claims are atomic, so no task is done twice |
| B, parallel scripts | a shell | `fetch --queued 20`, several `collect` calls, you analyse one task at a time |
| C, one at a time | anything else | the plain loop |

## Per runtime

These are how each is normally used; only the Python scripts were tested here. Check the runtime's current
documentation for the skill folder and the non-interactive command.

- **Claude Code**: put this folder in `.claude/skills/`. Subagents give mode A and isolated Divergence
  branches. Non-interactive: `claude -p {prompt}`.
- **Codex**: point it at `SKILL.md` from `AGENTS.md`. Non-interactive: `codex exec -` (reads the prompt
  from standard input).
- **Hermes, OMP**: add the folder to the runtime's skills; use its delegation or session commands for A.
- **Local models**: give one task card at a time. Prefer `collect` and `fetch` so the model only reads and
  judges. Keep `show` parts small (`--words 500`). Small models invent quotes; the gate will refuse them.
- **Chat apps without a shell**: the scripts cannot run. Do not pretend the graph or checks exist.

## Unattended running

```
python runner.py RUN --agent "claude -p {prompt}" --hours 8
```

On Windows, leave out `{prompt}` so the text goes to standard input, and write paths with forward slashes.

It calls the agent again and again with a resume instruction. It stops on `scour.py pause RUN`, the hour or
invocation limit, or four invocations in a row that finish nothing (with growing waits between failures).
It never stops because research looks complete. Every call is billed, and the agent command needs its own
permission to run the scripts and reach the web. Ask the user before starting it, and give it the narrowest
permissions that work.
