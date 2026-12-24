# The Tribunal

Was Jon Snow justified in killing Daenerys Targaryen?

The Tribunal is a web application, now being built, that puts this one hard decision before a panel of AI agents. Four advocates argue the case, two on each side. Three judges, with profiles based on Kant, Mill and Arendt, then rule separately. Their verdicts appear side by side and are never combined, because **the final judgment stays with the user**.

It is made for ethics students who want to see how different principles handle the same facts.

## What works today

| Part | Status |
|---|---|
| Official charge sheet and the seven agent profiles | Done |
| Checks that refuse any advocate or judge reply in the wrong format | Done |
| Running the seven agents in order, kept apart, with retries and a cost limit | Done, tested with stand-in replies only |
| Connection to real AI models | Not built yet |
| Web pages, saved runs and the deployed app | Not built yet |

There is no application to start yet. What you can run now is the test suite.

## Run the tests

You need Git and Python 3.12. There is nothing to install, no key is needed, and no AI model is called.

```bash
git clone https://github.com/Archit733/tribunal.git
cd tribunal
python3 -m unittest
```

The last line should read `OK`. The same tests run on GitHub after every push.

## Find your way around

| Where | What it holds |
|---|---|
| [`SPEC.md`](SPEC.md) | What is being built and why, and how it is judged finished |
| [`CLAUDE.md`](CLAUDE.md) | The rules the coding agent, Claude Code, must follow |
| [`docs/audit/`](docs/audit/) | One record per build turn: the instruction, the commits, the checks and the owner's decision |
| [`LESSONS.md`](LESSONS.md) | Rules added when the agent has to be corrected |
| [`case/`](case/) | The charge sheet and the seven profiles |
| [`tribunal/`](tribunal/) | The application code |
| [`tests/`](tests/) | Tests written from the specification |

## About this project

Built by Archit Bhatia for the Agentic Software Engineering course at Plaksha University, taught by Mikael Gorsky, by directing Claude Code. The charge sheet and profiles come from the course's case asset pack.

The case is fictional, based on the HBO series *Game of Thrones*. The verdicts are written by AI and are not legal advice or legal judgments.
