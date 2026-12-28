# The Tribunal

Was Jon Snow justified in killing Daenerys Targaryen?

The Tribunal is a web application that puts this one hard decision before a panel of AI agents. Four advocates argue the case, two on each side. Three judges, with profiles based on Kant, Mill and Arendt, then rule separately. Their verdicts appear side by side and are never combined, because **the final judgment stays with the user**.

The Tribunal comes in **two versions**. In version 1, one AI model plays all seven roles. In version 2, seven different models play them. Everything else is the same, so the two can be compared. [`SPEC.md`](SPEC.md#6-models-and-limits) lists the models.

**Open it here: <https://tribunal-3d87.onrender.com>**. The free host sleeps when nobody uses it, so the first page can take about a minute. The example runs need no code. Starting a new run needs an access code, because it costs money.

It is made for ethics students who want to see how different principles handle the same facts.

## What works today

| Part | Status |
|---|---|
| Official charge sheet and the seven agent profiles | Done |
| Checks that refuse any advocate or judge reply in the wrong format | Done |
| Running the seven agents in order, kept apart, with retries and a cost limit | Done |
| Connection to real AI models through OpenRouter | Done, with [nine real runs](docs/runs/) |
| Web pages, saved runs, access code, spending limits and an example run | Done |
| Two versions: one model for all roles, or seven different ones | Done, with three real runs of each to compare |
| The deployed app | Done: <https://tribunal-3d87.onrender.com> |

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

This spends a little OpenRouter credit: a run of either version cost about one cent. A run cannot pass $0.40.

1. Create a key at [openrouter.ai](https://openrouter.ai), with a credit limit on it.
2. Put it in a file named `.env` in this folder, as `OPENROUTER_API_KEY=your-key`. Git ignores this file.
3. Run:

```bash
.venv/bin/python -m tribunal my-run.json --version one
```

For seven different models, use `--version seven`.

The four arguments, three rulings and the cost of every call are saved in `my-run.json`.

## Run the app with real models

Put two more lines in `.env`: `DATABASE_URL`, the address of a Postgres database, and `ACCESS_CODE`, a long code of your own that lets people start runs. [`.env.example`](.env.example) shows all three names. Then:

```bash
.venv/bin/python -m tribunal.examples add docs/runs/second-real-run.json
.venv/bin/python -m tribunal.examples add docs/runs/fourth-real-run.json
.venv/bin/python -m tribunal.server
```

Two optional settings are read from the environment: `HOST` and `PORT`.

A run cannot pass $0.40, whichever version you choose. The app allows 5 runs a day and $5 in total.

## Find your way around

| Where | What it holds |
|---|---|
| [`SPEC.md`](SPEC.md) | What is being built and why, and how it is judged finished |
| [`CLAUDE.md`](CLAUDE.md) | The rules the coding agent, Claude Code, must follow |
| [`docs/audit/`](docs/audit/) | One record per build turn: the instruction, the commits, the checks and the owner's decision |
| [`LESSONS.md`](LESSONS.md) | Rules added when the agent has to be corrected |
| [`.claude/`](.claude/) | A reviewer agent that reads a finished branch and reports, but cannot edit |
| [`docs/evaluation/`](docs/evaluation/) | Checklists for the six evaluation runs, and the two versions compared |
| [`docs/runs/`](docs/runs/) | Saved real runs, exactly as the models returned them |
| [`case/`](case/) | The charge sheet and the seven profiles |
| [`tribunal/`](tribunal/) | The application code |
| [`tests/`](tests/) | Tests written from the specification |

## About this project

Built by Archit Bhatia for the Agentic Software Engineering course at Plaksha University, taught by Mikael Gorsky, by directing Claude Code. The charge sheet and profiles come from the course's case asset pack.

The case is fictional, based on the HBO series *Game of Thrones*. The verdicts are written by AI and are not legal advice or legal judgments.
