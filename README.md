# The Tribunal

Was Jon Snow justified in killing Daenerys Targaryen?

The Tribunal is a web application, now being built, that puts this one hard decision before a panel of AI agents. Four advocates argue the case, two on each side. Three judges, with profiles based on Kant, Mill and Arendt, then rule separately. Their verdicts appear side by side and are never combined, because **the final judgment stays with the user**.

It is made for ethics students who want to see how different principles handle the same facts.

## What works today

| Part | Status |
|---|---|
| Official charge sheet and the seven agent profiles | Done |
| Checks that refuse any advocate or judge reply in the wrong format | Done |
| Running the seven agents in order, kept apart, with retries and a cost limit | Done |
| Connection to real AI models through OpenRouter | Done, with [three real runs](docs/runs/) so far |
| Web pages, saved runs, access code, spending limits and an example run | Done |
| The deployed app | Not done yet |

## Set it up

You need Git, Python 3.12 and Postgres. On a Mac, `brew install postgresql@17` installs Postgres. It does not need to be running.

```bash
git clone https://github.com/Archit733/tribunal.git
cd tribunal
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Try the app for free

```bash
.venv/bin/python -m tests.try_app
```

Open <http://127.0.0.1:8000>. The example is a real saved run. A run you start yourself, with the access code `try`, uses stand-in sentences in place of AI replies, and in the first one a judge fails so you can see how that looks. Everything is thrown away when you stop it with Ctrl+C.

## Run the tests

```bash
.venv/bin/python -m unittest
```

The last line should read `OK`. No key is needed and no AI model is called. The tests start their own private Postgres and remove it afterwards. The same tests run on GitHub after every push.

## Before you change the code

Every commit is checked for leaked keys, careless patterns, wrong types and failing tests. Set this up once:

```bash
.venv/bin/pip install -r requirements-dev.txt
brew install gitleaks
git config core.hooksPath .githooks
```

Work on a branch and open a pull request. GitHub runs the same checks and refuses the merge if one fails.

## Run the case once from the command line

This spends a little OpenRouter credit: the first run cost under one cent. A run cannot pass $0.40.

1. Create a key at [openrouter.ai](https://openrouter.ai), with a credit limit on it.
2. Put it in a file named `.env` in this folder, as `OPENROUTER_API_KEY=your-key`. Git ignores this file.
3. Run:

```bash
.venv/bin/python -m tribunal my-run.json
```

To give the judges a stronger model, add `--judges anthropic/claude-sonnet-5.5`.

The four arguments, three rulings and the cost of every call are saved in `my-run.json`.

## Run the app with real models

Put two more lines in `.env`: `DATABASE_URL`, the address of a Postgres database, and `ACCESS_CODE`, a long code of your own that lets people start runs. [`.env.example`](.env.example) shows all three names. Then:

```bash
.venv/bin/python -m tribunal.examples add docs/runs/third-real-run.json
.venv/bin/python -m tribunal.server
```

Three optional settings are read from the environment: `JUDGE_MODEL`, `HOST` and `PORT`.

The judges use Claude Sonnet 5.5, so a run costs about $0.13. The app allows 5 runs a day and $5 in total.

## Find your way around

| Where | What it holds |
|---|---|
| [`SPEC.md`](SPEC.md) | What is being built and why, and how it is judged finished |
| [`CLAUDE.md`](CLAUDE.md) | The rules the coding agent, Claude Code, must follow |
| [`docs/audit/`](docs/audit/) | One record per build turn: the instruction, the commits, the checks and the owner's decision |
| [`LESSONS.md`](LESSONS.md) | Rules added when the agent has to be corrected |
| [`.claude/`](.claude/) | A reviewer agent that reads a finished branch and reports, but cannot edit |
| [`docs/runs/`](docs/runs/) | Saved real runs, exactly as the models returned them |
| [`case/`](case/) | The charge sheet and the seven profiles |
| [`tribunal/`](tribunal/) | The application code |
| [`tests/`](tests/) | Tests written from the specification |

## About this project

Built by Archit Bhatia for the Agentic Software Engineering course at Plaksha University, taught by Mikael Gorsky, by directing Claude Code. The charge sheet and profiles come from the course's case asset pack.

The case is fictional, based on the HBO series *Game of Thrones*. The verdicts are written by AI and are not legal advice or legal judgments.
