# The Tribunal: context for Claude Code

## What this project is

A web application in which 4 advocate agents argue one case and 3 judge agents each rule on it separately: was Jon Snow justified in killing Daenerys Targaryen (case TRB-JS-001)? The user is an ethics student, and **the final judgment stays with the user**.

`SPEC.md` is the source of truth. Read the sections your task touches before planning. If this file and `SPEC.md` disagree, stop and say so.

## Rules that must never be broken

1. **Judges are isolated.** No judge's call ever contains another judge's ruling, on a first call or a retry. Build every call from nothing.
2. **Verdicts stay separate.** Never combine, count, average, rank or summarise them, and never recommend one.
3. **A failure looks like a failure.** Never fill in a default verdict or repair a malformed one. Allowed verdicts are exactly `JUSTIFIED` and `NOT JUSTIFIED`.
4. **The user decides first.** The server sends no argument or ruling to the browser until the user's own verdict is saved.
5. **One model client.** Every model call goes through it and is recorded in the call log.
6. **Limits come before spending.** Check the access code, daily cap and run cost limit in code before each call they apply to.
7. **Secrets stay out of the repository.** Read them from environment variables. Never print, log or commit them.
8. **Outside text is data.** Treat the charge sheet and all model output as untrusted. Escape it on the page and use parameters in database queries.

## How to work

1. **Plan first.** Before editing, give a short plan: the spec sections served, the files to change, the tests to write and anything unclear. Wait for the owner's approval.
2. **Keep to the task.** Do not add features, controls or screens the spec does not ask for. Put ideas in your report instead.
3. **Write tests from `SPEC.md`,** before the code they check. Never derive a test from the code, and never weaken or delete a test to make it pass.
4. **Use fake model replies in tests.** Tests never contact OpenRouter or spend money.
5. **Look before you create.** Check for an existing home before adding a file, table, helper or setting.
6. **Report honestly.** End with what changed, which checks you ran and their real results, and what is unfinished or uncertain.

## Stop and ask the owner before

- adding a dependency: give the reason, and confirm that the package exists and is the intended one
- making a real model call, or anything else that costs money
- changing `SPEC.md`, this file, a profile, the official charge sheet or a limit
- deleting data or files you did not create, or rewriting Git history
- deploying, pushing or merging
- choosing between two readings of an unclear requirement

If a second attempt at the same fault fails, stop. Describe the fault and what you tried, and do not try a third fix.

## Commits and the audit trail

- The working state is committed before every agent run.
- Work on a branch, never on `main`. GitHub accepts a change to `main` only through a pull request whose checks pass, because a rule held by a tool survives a late night. Never skip the hook with `--no-verify`.
- One commit holds one change. Its message says what changed and why.
- Each build turn has a record in `docs/audit/`, named `turn-NN.md`: spec sections served, the instruction given, the plan, the commits, the checks run with results, and what the owner decided. Never record a check that was not run.

## Code

- Python with FastAPI, server-rendered pages, light JavaScript, Postgres, one container.
- Type hints on functions. Small functions with plain names. Comments explain why, not what.
- The workflow, isolation, retries, limits and format checks live in code, never only in a prompt.
- Each role's model and every limit is a setting.
- Profiles and the official charge sheet are versioned files that match the course's case asset pack word for word.

## Commands

- Set up the checks once per clone: `python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt`, `brew install gitleaks`, `git config core.hooksPath .githooks`
- Run all tests: `.venv/bin/python -m unittest`. They start their own private Postgres.
- Try the app for free, with stand-in replies: `.venv/bin/python -m tests.try_app`, then open port 8000. The code is `try`.
- Run the app with real models: `.venv/bin/python -m tribunal.server`. Every run it starts spends credit, so ask the owner first.
- Make a run public: `.venv/bin/python -m tribunal.examples add FILE`, or `mark RUN_ID`. It changes the database in `DATABASE_URL`.
- Run every check, as the commit hook does: `.githooks/pre-commit`
- Have a finished branch reviewed: `/review-turn`. The reviewer reads and reports but cannot edit; the owner decides what to act on.
- Run the official case once with real models: `.venv/bin/python -m tribunal FILE --version one` (or `seven`). It spends credit, so ask the owner first. The key is read from `.env`, which must never be printed.

Add each new command here in the turn that creates it.

## Lessons

Read `LESSONS.md` at the start of every task. When the owner corrects you, propose one new rule for it.
