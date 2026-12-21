# Turn 1: case files and output checks

**Date:** 21 December 2026 · **Agent:** Claude Code · **Spec:** 3.3, 5 (profiles as versioned files), 8, 9 · **Serves:** S3, and part of S5

## Instruction

The agent proposed this turn and the owner replied "Approve the plan":

1. Add the official charge sheet and the seven profiles, word for word from the case pack.
2. Write tests from section 3.3 of the spec.
3. Write the code that checks advocate and judge outputs until those tests pass.
4. Set up the tests to run on every push, and write the audit record.

## Commits

- `a93ae3f` Add the official charge sheet and seven profiles word for word from the case pack
- `5beb1a0` Add tests for the output formats, written from spec 3.3 before the code
- `f7c9cbf` Check model replies against spec 3.3 and refuse, never repair, anything malformed
- `2d33e0c` Run the tests on every push so a failing change is visible

The commit that adds this record also adds the test command to `CLAUDE.md`.

## Checks run

| Check | Result |
|---|---|
| Text of all 8 case files compared by script with the asset pack, ignoring spacing and Markdown marks | All match |
| Tests run before the code existed | Failed, as expected: no module to import |
| Tests run after the code was written | 22 passed |
| Seven faults put into the code on purpose, one at a time | All 7 caught |
| Tests on GitHub | Not yet run when this was written |

No model was called and nothing was spent.

## Choices the agent made

- **No new packages.** The checks and tests use only Python's standard library.
- **Strict replies.** A reply must be one JSON object with exactly the requested fields. Text around it, a repeated field or an extra field is refused, so it counts as a failed call and is retried once.
- **Case files as Markdown.** The wording is unchanged. Page labels such as "ASSET 02" and the two table header rows were left out.

## Not checked by code

- That the position is one sentence. Counting sentences reliably is hard, and a wrong count would stop a good run.
- That a named fact is really in the charge sheet, or that a guess is labelled. The owner's evaluation covers both.

## Found on the way

The official charge sheet accepts evidence from the TV series, but section 3.3 of the spec allows only the sheet. The prompts, built in a later turn, must say that the stricter rule wins.

## Owner's decision

**Approved on 21 December 2026.** The owner told the agent to check the turn against what the course asks and, if it was correct, to approve and push it. That check found:

- All 3,271 words of the case files match the asset pack, in order, by a second comparison written separately from the extraction script.
- All 22 tests pass, and the code covers section 3.3 except for the two gaps listed above.
- No keys or passwords are in the repository.
