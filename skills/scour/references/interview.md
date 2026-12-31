# The interview

Scour aims its searches at this user. Without their answers it assumes everything is open, which wastes
work on things they would never do.

## How to run it

1. Read what the user already said, their files and the run so far. Answer what you can yourself with
   `interview.py answer`, and show those as assumptions they can correct.
2. `interview.py questions RUN --count 4` gives the next batch. Ask it with your question tool if you have
   one, with the suggested answers and free text. Global questions come first.
3. Record each reply: `interview.py answer RUN <id> "their words"`. `skip` closes a question.
4. Keep asking in batches while they are willing. Never hold research back for an answer.
5. Add your own questions whenever an answer or a finding raises one:
   `interview.py ask RUN <id> "question" --option "..." --effect context|constraint|lead|must_have`.
   Good ones are narrow: the clinic they know, the app they gave up on, the hour of the week they have.
6. `interview.py summary RUN` shows what is assumed and which limits the answers set. Confirm it with them.

## What an answer changes

| effect | change |
|---|---|
| limit | moves a limit on the target line (deadline, build days, marketing money) |
| competition | how crowded a market may be |
| categories | which kinds of thing may be proposed; "any" keeps all |
| lead, languages | opens searches |
| must_have | adds a criterion every idea must meet |
| constraint, context | shown with every task |

"skip" and unanswered mean open, not "no". If they give no type, explore all of them. If they give no
audience, research several per idea (`audiences.md`).

Questions live in `assets/questions.json`.
