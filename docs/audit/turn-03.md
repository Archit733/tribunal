# Turn 3: the first real run

**Date:** 24 December 2026 · **Agent:** Claude Code · **Spec:** 3.3, 3.4, 5, 6 · **Serves:** S3, S5 and S9

## Instruction

The agent proposed this turn and the owner replied "done start 3", after putting the key in `.env`:

1. Write the OpenRouter connection, tested first with stand-in replies.
2. Do one real run with Claude Haiku 5.5 in all seven roles.
3. Read the seven outputs with the owner, and fix the prompts if needed.
4. Save the measured cost and time.

## Commits

- `35c79a5` Add tests for the OpenRouter connection before the code: time limits, errors, cost and key safety
- `176b739` Connect to OpenRouter with a total time limit, and count an unknown cost at its largest
- `5c3ee17` Add a command that runs the official case once and saves every output and call
- `2ed631a` Save the first real run exactly as the models returned it
- `2885483` Explain how to run the case with real models

## Checks run

| Check | Result |
|---|---|
| New tests run before the code existed | Failed, as expected |
| All tests after the code was written | 64 passed (15 new) |
| 19 faults put into copies of the code | All caught. One first looked missed because the fault itself was harmless; it was caught once corrected |
| Key and its limit | Works, limited to $5 |
| Key in the repository or the saved run | Not found |
| Tests on GitHub | Not yet run when this was written |

## The real run

[`first-real-run.json`](../runs/first-real-run.json): status Complete, 7 calls, no retries, 21.1 seconds, **$0.0088**. All seven outputs passed the format checks. The spec had estimated about $0.02.

All three judges ruled NOT JUSTIFIED. This is one run of one model, so it says little about the case.

## What the agent noticed in the outputs

These are the agent's notes, not the owner's evaluation.

1. **A judge got a key fact wrong.** Judge C says the attack "ended after surrender". The charge sheet says Daenerys kept attacking after the surrender bells.
2. **Open questions were used as facts.** Judges A and C cite "Jon could have arrested or restrained her" as a fact. On the sheet it is part of an open question. Two advocates do the same.
3. **A fact came from outside the sheet.** Grey Worm calls Daenerys "unarmed". The agreed facts do not say so; Jon Snow's profile does.
4. **One doubt does not do its job.** Judge C's doubt would confirm the verdict, not flip it.
5. **The judges sound alike.** All three rest mainly on no trial, no imminent attack and untried options. Judge B compares the likely results only briefly, although its profile asks for that first.

The format checks cannot see any of this, as the turn 1 record warned.

## Choices the agent made

- **The requested shape is sent as a schema,** so models rarely break the format. The checks in `outputs.py` still decide.
- **The time limit covers the whole call.** OpenRouter sends blanks while a model works, so a limit on silence alone would never end.
- **The key file is read by the app,** which trims stray spaces around the key.
- **No new packages.**

## Next

Improve the prompts for points 1 to 5, then run again. This run stays in the repository, so the change can be compared. It was made before the prompts were settled, so the agent suggests not counting it among the six evaluation runs.

## Owner's decision

**Approved on 24 December 2026.** After discussing the faults and their likely causes, the owner told the agent to push this turn, fix the prompts and do one more run with the same model.
