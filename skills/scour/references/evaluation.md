# Evaluation

Keep four things apart: creativity (judged), opportunity (judged), evidence confidence (computed from
findings) and fact checks (per finding). Never merge them into one score.

`assets/rubrics.json` lists the dimensions per objective type. Rate 0 to 10, naming the rater:

```
python scour.py rate RUN I3 problem-severity=7 open-space=4 --by critic-a --note "why"
```

A gap of 3 or more between raters is shown as disagreement. Do not average it away; find out what each saw.

## Separating the judge from the author

- `python report.py blind RUN` writes shuffled ideas without ids, origin or generation. Give only
  `blind/review.md` to a subagent, another model or the user.
- When you must judge your own ideas, say so, and prefer pairwise comparison over absolute scores.
- Never call a score a probability of success or a revenue estimate.

## Adversarial pass for anything you will recommend

Existing alternatives (other names, other languages, open source, discontinued, adjacent markets) ·
why people have not solved it already · who pays and how they are reached · platform rules and fees ·
legal and privacy limits · running cost · what failed before · the single fact that would sink it.

Keep rejected ideas with their reasons. Future runs and new evidence may reopen them.
