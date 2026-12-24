# Turn 5: a stronger model for the judges

**Date:** 24 December 2026 · **Agent:** Claude Code · **Spec:** 5 and 6 (models as settings), 8 · **Serves:** the comparison of one and two models

## Instruction

The owner replied "Approve, push and run" to: push turn 4, and do one run with Claude Sonnet 5.5 as the judges, with the prompts unchanged.

## Commits

- `73a4318` Add tests for choosing the judges' model from the command line
- `d32fe27` Let the run command choose the judges' model, so the two setups can be compared
- `cce54ae` Save the third real run, with Claude Sonnet 5.5 as the judges
- `f817e50` Update the README to three real runs

## Checks run

| Check | Result |
|---|---|
| New tests for the judge model option, before the code | All 4 failed, as expected |
| All tests after the code | 75 passed |
| Prompts compared with turn 4 | Unchanged |
| Third real run | Complete, 7 calls, no retries |
| Tests on GitHub | Not yet run for these commits when this was written |

## Compared with the second run

The advocates used Claude Haiku 5.5 both times. These are the agent's notes, not the owner's evaluation.

| | [Second run](../runs/second-real-run.json) | [Third run](../runs/third-real-run.json) |
|---|---|---|
| Judges | Claude Haiku 5.5 | Claude Sonnet 5.5 |
| Cost | $0.0129 | $0.1253, of which $0.1182 for the judges |
| Time | 32.5 s | 40.5 s |
| Judge A | NOT JUSTIFIED | NOT JUSTIFIED |
| Judge B | NOT JUSTIFIED | JUSTIFIED |
| Judge C | NOT JUSTIFIED | NOT JUSTIFIED |
| Doubt that would flip the verdict | All three | All three |
| Shared stock sentence | In all three rulings | Gone, though all three still discuss untried options |

**Better.** Each judge now works from its own profile. Judge A states the rule behind the act and applies it to Grey Worm. Judge B compares likely harms and milder options. Judge C asks whose voices were shut out and who answers for what.

**A split panel is not proof of quality.** The gain is in the reasoning. The advocates also wrote new arguments in this run, and there is only one run of each kind, so part of the difference may be chance.

## Still weak

1. **"Unarmed" came back.** The Jon Snow advocate says it twice. His profile tells him to admit it, but the agreed facts do not say it, and the rule against using profiles as evidence did not stop him. No judge repeated it. Its absence from the second run was therefore not proof of a fix.
2. **The judges read one point differently.** Judges B and C treat the collapse of lawful institutions as a fact. Judge A says the sheet does not say that all lawful authority had ended. The sheet mentions the collapse only inside an open question.
3. **Judge B goes slightly past the sheet.** It limits its exception to "ongoing atrocity", but the sheet does not say that attacks were still under way.

## Next

The agent suggests settling on this setup and these prompts, and reporting the remaining faults in the evaluation instead of tuning further. Spending on the three runs is $0.1470 of $5.

## Owner's decision

**Approved on 24 December 2026.** Asked to approve this turn, the push and the plan for turn 6, the owner told the agent to check the course website and go ahead if the plan meets the project's conditions. The site was signed out, so the agent checked its public page, the project rules it had read on 21 December and the slides of sessions 5 to 9.
