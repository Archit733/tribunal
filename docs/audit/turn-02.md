# Turn 2: running the seven agents

**Date:** 24 December 2026 · **Agent:** Claude Code · **Spec:** 3.2, 3.4, 5, 6, 7 · **Serves:** S2, and parts of S5, S7, S8 and S9

## Instruction

The agent proposed this turn and the owner replied "Start turn 2":

1. Build the prompt for each role from its profile and the charge sheet, with the sheet-only evidence rule taking priority.
2. Run the four advocates, then the three judges, each in a separate call so no judge sees another's ruling.
3. Retry a failed call once, then follow the spec's failure rules.
4. Log each call's cost and stop at the $0.40 run limit.

Tests first, with fake replies. The real OpenRouter connection is left for turn 3. During the turn the owner reported that the final deadline is now 29 December.

## Commits

- `5f3413c` Add workflow, failure, cost and isolation tests, written from the spec before the code
- `8769c0d` Run the seven roles as isolated calls with one retry and a cost limit per run
- `6189572` Test that side-by-side calls cannot pass the cost limit together, a gap found by adding faults
- `28b366a` Record the new final deadline and update what works in the README

## Checks run

| Check | Result |
|---|---|
| Tests run before the code existed | Failed, as expected: no module to import |
| All tests after the code was written | 49 passed (22 from turn 1, 27 new) |
| 13 faults put into copies of the code, one at a time | 12 caught at first. The missed one, ignoring calls already in progress when checking the limit, led to a new test; then all 13 caught |
| The whole suite repeated 30 times, because calls run side by side | No failures |
| Tests on GitHub | Not yet run when this was written |

No model was called and nothing was spent. How real models behave with these prompts is not known yet.

## Choices the agent made

- **Side by side.** The advocates run at the same time, then the judges. This is faster and shares nothing between calls.
- **Cautious cost check.** Before each call the code reserves the most it could cost, counting every byte of the prompt as a token. A run may stop slightly early, but should not pass the limit.
- **Unknown cost.** A call that times out or errors counts at its largest cost, because the provider may still charge for it.
- **Judges write the verdict last**, after their reasons, to match the order in which the user reads it.
- **Marked blocks.** Untrusted text sits between random marks that its author cannot guess, and never in the instructions.
- **Reply limit of 6,000 tokens** per call, a new setting the spec did not name.
- **No new packages.**

## Not done in this turn

- Access code, daily cap, saving runs and spotting a restart: these need the database and web pages.
- Injection can be limited but not prevented. The tests show that an edited sheet cannot change the instructions or the workflow, not that a model will always ignore it.

## Owner's decision

**Approved on 24 December 2026.** The owner approved the turn and told the agent to recheck it before pushing. The recheck found:

- All 49 tests pass, all 13 faults are caught, and 30 repeats of the suite show no failures.
- No keys or passwords are in the repository, and `.env` is ignored by Git.
- The tests used very short arguments, so the cost limit was worked out again with arguments of realistic length. With Sonnet as the judges, a run on the official sheet reserves at most about $0.34 of the $0.40 limit. An edited sheet of 12,000 characters reserves about $0.39.

**Known limitation.** If judge calls time out, each counts at its largest cost, about $0.11, so a retry may be refused and the run left Incomplete. Review the limit once real runs give measured costs.
