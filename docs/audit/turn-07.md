# Turn 7: the web app

**Date:** 26 December 2026 · **Agent:** Claude Code · **Spec:** 3.1, 3.4, 3.5, 3.6, 5, 6, 7 · **Serves:** S1, S4, S6, S8, S9, S10, and more of S5 and S7

## Instruction

The owner replied "Approve turn 7" to a plan for the database, the start page, the verdict-first page, the results page, a public example, five packages, Postgres on the owner's computer, and one run of the reviewer agent. After reading the reviewer's findings, the owner replied "Fix and open PR".

## Commits

- `d2a1f4a` Add the five approved packages for the web app, with fixed versions
- `a698dd4` Read every secret in one place, now that there are three
- `90e1043` Save runs, outputs, the call log and visitors' verdicts in Postgres, with limits checked in turn
- `1a89733` Start runs and retries in the background, only after the code, sheet and limits are checked
- `0295cae` Add the pages; no argument or ruling is sent before the visitor's own verdict is saved
- `0a48255` Let the owner publish an example run, so the app can be read without a code or a model
- `53938ad` Test the web app over real HTTP with a private Postgres; tests written from the spec before the code
- `1335aef` Explain how to set up, try and run the web app
- `5f237e7` Count a call that was turned away as free, so a short outage cannot use up a run's limit
- `b915fc5` Fix the reviewer's faults: stuck runs, unknown models, hidden rulings, cookie and log
- `1eed43a` Fix the version of every package, so each build gets what was tested
- `3aba021` Give the app an ice-and-fire look with original artwork; both verdicts keep one colour

**On the order of the tests.** The tests were written before the web app, but the history does not show it. The gate from turn 6 refuses a commit with failing tests, so they could only be committed after the code.

## New packages

`fastapi`, `uvicorn`, `jinja2`, `python-multipart` and `psycopg`, each checked against its official project page. The packages they bring along have fixed versions too. Postgres 17 is used by the tests, which start a private copy and delete it afterwards.

## Checks run

| Check | Result |
|---|---|
| All tests | 129 passed, 54 of them new in this turn |
| Tests for the reviewer's faults, before the fixes | 8 failed, as expected |
| Linter, type checker and key scan | Clean |
| Deliberate faults, first attempt | 27 of 30 caught. Tests were added for the other 3 |
| Deliberate faults, after all fixes | 41 of 41 caught |
| In a browser, with stand-in replies | A full run, a failed judge, a retry and the real example, on a wide screen. After the new look: the start page, a working run and the real example on a wide screen; the first two on a narrow one |
| Real model calls | None. Nothing was spent |

## The reviewer's findings

The reviewer read the branch and the spec, without the author's reasons. It found nothing that breaks a rule in "Rules that must never be broken".

| # | Finding | What was done |
|---|---|---|
| 1 | After a database outage a run could show "Running" until a restart | Reproduced and fixed: the final status is tried again for about 6 minutes |
| 2 | Calls that OpenRouter turned away counted at full price and could block retries | Fixed: they count as free. Timeouts and server faults still count in full |
| 3 | If the server is killed during a call, its cost is missing from the log | Accepted. The key's own $5 limit still holds |
| 4 | An unknown `JUDGE_MODEL` failed only after the advocates were paid for | Reproduced and fixed: the server does not start |
| 5 | The history does not show that the tests came first | Explained above |
| 6 | Ten wrong codes in a minute block the right code too, for up to a minute | Accepted: counting per visitor could be dodged with false addresses |
| 7 | No test for the total limit on a retry | Confirmed and added |
| 8 | An example records the case version when it is added, not when it ran | Accepted: the case files have not changed since the runs |
| 9 | The cookie might lack `Secure` behind a proxy, and run addresses went to the server log | Fixed |
| 10 | A zero byte in an address gave a server error | Reproduced and fixed |
| 11 | Indirect packages had no fixed version | Fixed |
| 12 | All rulings were hidden while one judge was asked again | Fixed |

## Choices made where the spec is open

- "Runs per day" means a calendar day in India.
- A visitor's verdict belongs to one browser, through a random cookie, and cannot be changed once saved.
- A run that is still working counts at its full $0.40 towards the $5 total.
- Runs made from the command line are not in the database, so the app's total does not include them unless they are added as examples.

## The look, added at the owner's request

After trying the app, the owner asked for a *Game of Thrones* theme that stays simple and understandable. Only the appearance changed: ice on the left, fire on the right, a throne of blades under a dragon's wings, a city on the skyline, and parchment for long texts.

- The artwork was drawn for this app as two small SVG files. Nothing was copied from the series.
- Both verdicts have the same colour, and the three rulings keep equal size and weight, so the design hints at no answer (S4).
- Text contrast was measured for ten colour pairs. The lowest is 5.6 to 1.
- The moving snow stops for visitors who ask their device for less motion.
- The security policy now allows images, but only from the app itself.

## Not done

- Deployment, and the live prompt injection test. Both are planned for turn 8.
- The reviewer did not read the fixes made after its report.

## Owner's decision

**Approved on 26 December 2026.** The owner tried the app, asked for the new look, and then replied: "Yes happy with it. Approve and merge."
