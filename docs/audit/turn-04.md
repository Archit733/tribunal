# Turn 4: better prompts, tested by a second run

**Date:** 24 December 2026 · **Agent:** Claude Code · **Spec:** 3.3, 8, 9 · **Serves:** S3, and the quality checks in section 8

## Instruction

After asking why the first run's outputs had faults, the owner replied "Yes, go ahead" to: push turn 3, fix the prompts, and do one more run with the same model. Only the prompts changed, so the two runs can be compared.

## Commits

- `2cc229e` Add tests for the prompt rules that the first real run showed were missing
- `7f5f79b` Tell every agent what counts as a fact, and judges to reason from their own profile
- `e083f5f` Save the second real run, made with the improved prompts
- `59def08` Update the README to two real runs

## What changed in the prompts

- An open question is not a fact.
- Profiles and advocates' arguments are not evidence.
- When the sheet is silent, say so.
- Every fact is compared with the sheet before replying.
- Judges answer their own profile's questions first and reason in its terms.
- The judge's doubt must be one that would lead to the opposite verdict.
- Judges are told that either verdict is open. They are not told to disagree.

The correct answers to the first run's faults, such as when the bells rang, were deliberately left out. Naming them would hide the problem, not fix it.

## Checks run

| Check | Result |
|---|---|
| New prompt tests run before the change | All 7 failed, as expected |
| All tests after the change | 71 passed |
| Second real run | Complete, 7 calls, no retries |
| Tests on GitHub | Not yet run for these commits when this was written |

## The two runs compared

Claude Haiku 5.5 in every role. These are the agent's notes, not the owner's evaluation.

| | [First run](../runs/first-real-run.json) | [Second run](../runs/second-real-run.json) |
|---|---|---|
| Cost | $0.0088 | $0.0129 |
| Time | 21.1 s | 32.5 s |
| Verdicts (A, B, C) | NOT JUSTIFIED, all three | NOT JUSTIFIED, all three |
| Attack after the surrender bells | Judge C had it wrong | Correct wherever it appears |
| Open questions used as facts | 2 judges, 2 advocates | None. Some still sit in the "fact" field, but are named as open questions |
| "Unarmed", which is not on the sheet | Grey Worm | Gone |
| Doubt that would flip the verdict | Judge C's would not | All three would |
| Judges reasoning in their own terms | Weak | Better, not solved |

This is one run each, so some of the difference may be chance.

## Still weak

1. **The judges still share one argument.** All three use almost the same sentence, that the sheet lists the other options "only as open questions". It matches the prosecution's wording.
2. **The new silence rule may favour the prosecution.** "The sheet does not say" is easy to use against the defence, which has to show that killing was necessary. The agent wrote that rule, so this is a side effect to watch, not a finding about the case.
3. **Some statements go slightly past the sheet.** Jon Snow says the harm "was continuing". The sheet does not say whether attacks were still under way when he acted.

## Next

Do not keep adjusting the prompts to get a preferred verdict. Test whether stronger judges (Claude Sonnet 5.5) help with point 1, as section 6 of the spec plans.

## Owner's decision

**Approved on 24 December 2026.** The owner told the agent to push this turn and do one run with Claude Sonnet 5.5 as the judges, with the prompts unchanged.
