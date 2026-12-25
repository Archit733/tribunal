# Turn 6: a gate before the web app

**Date:** 24 December 2026 · **Agent:** Claude Code · **Spec:** 6, 7, 8 · **Serves:** S3, and every later turn

## Instruction

The owner shared the slides of sessions 5 to 9. The agent compared them with the repository and proposed this turn. The owner replied: "check the website and if it satisifites the condition of the project then do it."

The site was signed out, so only its public checks could be read again. The plan fits those, the project rules read on 21 December, and the slides.

## Plan

Work on a branch from now on. Add a linter, a type checker and a key scanner, run them before each commit and on GitHub, and have GitHub refuse a merge while they fail. Add a read-only reviewer and the first lessons. Put the measured costs and exact deadline in the spec.

## Commits

- `5c7e5eb` Test that no third verdict can be added
- `8ac48af` Add a linter and a type checker, and fix what they found
- `544b5de` Refuse a commit that holds a key or fails a check
- `fb6308c` Run the same checks on GitHub
- `b92024b` Add a read-only reviewer
- `c582684` Record the first four lessons
- `415c37a` Put measured costs, the merge gate and the exact deadline in the spec
- `e992dd7` Tell the agent and contributors how to work behind the gate

## New tools

All are for development only; the app does not need them. Each was checked against its official project page, and its version is fixed on GitHub: `ruff` 0.17.8, `mypy` 2.5.0, `gitleaks` 8.30.1.

## Checks run

| Check | Result |
|---|---|
| All tests | 75 passed |
| Linter and type checker, first run | Style points and two loose type hints; no bug found. Fixed |
| Key scan of the whole history | No key found |
| Six bad commits tried in a throwaway copy, first attempt | **Three got through:** an OpenRouter key in plain text, one inside code, and a third verdict, "MAYBE" |
| The same six after the fixes | All refused |
| Prompts | Unchanged since turn 4 |

**Why the three got through.** The scanner's standard rules do not know OpenRouter keys, so `.gitleaks.toml` adds one. The third verdict passed because one test took the allowed verdicts from the code it was checking. Session 7 names this fault: a test written from the code proves only that the code agrees with itself. The test now holds the two verdicts from the spec.

## Not done

- The reviewer has not been run yet. Its first use will be on turn 7.
- The live prompt injection test from session 9 is planned for turn 8.

## Owner's decision

**Approved on 25 December 2026,** with the four lessons. The owner told the agent to recheck the turn, then approve and merge it. The recheck found nothing to fix:

- In a fresh copy from GitHub, the README's setup steps work and every check passes.
- All six bad commits are still refused.
- Of 19 faults put into copies of the code, 18 were caught. The other, "leak provider message", was harmless as written, as in turn 3: it read the message after the connection had closed. A version that really leaks was caught.
- GitHub's rule on `main` is active and applies to the owner too.
