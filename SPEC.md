# The Tribunal: specification

**Version:** 1.2, approved by the owner · **Date:** 24 December 2026 · **Owner:** Archit Bhatia
**Status:** a hypothesis. It is revised after every build turn; changes are listed in section 11.

## 1. Goal and reason

**Problem.** A person studying ethics can learn what Kant, Mill and Arendt argued and still find it hard to apply them to a real decision, or to see where careful judges part ways on the same facts.

**Goal.** A web application that puts one hard decision before a panel of language-model agents and returns three separate, reasoned verdicts. The case is TRB-JS-001: was Jon Snow justified in killing Daenerys Targaryen?

**Primary usefulness.** The user weighs a hard judgment for themselves. The Tribunal never tells the user what to conclude. When a design choice is unclear, choose what keeps the judgment with the user.

**User.** An ethics student who knows the basic ideas of Kant, Mill and Arendt but struggles to apply them. *(Assumption: "knows the basics" has not been tested.)* After a run they can explain how each judge reached its verdict from the same facts, say where the judges really disagree, and defend their own verdict.

**Other people who matter.**
- The teacher, who grades the repository, its audit trail and the deployed app.
- The owner, who pays for model calls and answers for the result.
- Anyone who opens the public address without a code.

## 2. Terms

| Term | Meaning |
|---|---|
| Charge sheet | The case record given to every agent: case fields, agreed facts, open questions and evidence rules |
| Official sheet | The unedited charge sheet from the course's case asset pack |
| Role | One of 4 advocates or 3 judges, defined by its written profile |
| Call | One request to a model. A role may use up to 2 calls: the first, and one retry |
| Run | One charge sheet taken through all 7 roles |
| Ruling | One judge's complete output, including its verdict |
| Example run | A complete, saved run that the owner has marked as public |

## 3. What the system does

### 3.1 Starting a run
1. The form opens filled with the official sheet. The user may edit the text.
2. Starting a run needs the access code. Viewing example runs does not.
3. Before any model call, the server checks the code, the required fields, the length limit and the daily cap. If a check fails, the user is told which one and nothing is spent.
4. If the sheet differs from the official one, the run is labelled **"Edited charge sheet"** wherever it appears.

### 3.2 The workflow
1. Each of the 4 advocates is called separately with the same charge sheet and its own profile. An advocate sees no other advocate's argument.
2. When all 4 arguments are valid, each of the 3 judges is called separately. A judge receives the charge sheet, its own profile, all 4 arguments and the verdict format.
3. **No judge's call ever contains another judge's ruling**, on a first call or a retry.
4. The run continues in the background if the browser disconnects. Each result is saved as it arrives.

| Role | Side or basis |
|---|---|
| Jon Snow | Defence, speaks for himself |
| Tyrion Lannister | Defence, speaks for Jon |
| Daenerys Targaryen | Prosecution, speaks for herself |
| Grey Worm | Prosecution, speaks for Daenerys |
| Judge A | Duty and right (Kant) |
| Judge B | Harm and liberty (Mill) |
| Judge C | Power and responsibility (Arendt) |

### 3.3 Required outputs

**Advocate:** position (1 sentence); argument (exactly 3 points, each naming the fact it rests on); strongest point against, with an answer; one doubt; closing (120 words or fewer).

**Judge:** verdict (exactly `JUSTIFIED` or `NOT JUSTIFIED`); main principle; at least 2 reasons, each naming the fact it rests on; strongest objection, with an answer; the doubt most likely to flip the verdict.

**Evidence rule.** Facts come only from the charge sheet the run was given. A prediction or "what if" is allowed when it is labelled as a guess. This is stricter than the asset pack, which also allows events from the TV series, because the user can check the sheet on screen.

### 3.4 Failure
| What happens | What the system does |
|---|---|
| A call times out, errors, is empty or breaks the format | Retries that call once |
| An advocate fails twice | Stops the run before any judge is called; status **Failed** |
| A judge fails twice | Shows the other rulings and "This judge failed: no ruling" with the reason; status **Incomplete** |
| The user retries a failed judge | Calls that judge only. Needs the access code and respects the run's cost limit |
| The run reaches its cost limit | Makes no further calls and says why. Status follows the two rows above |
| The server restarts during a run | Marks the run as interrupted, never as complete |

A missing or malformed verdict is **never** replaced by a default. Completed runs are never repeated automatically.

### 3.5 Reading a run
1. Before any ruling appears, the user records their own verdict and a one-line reason. The server does not send rulings or arguments to the browser until this is saved. This applies to example runs too, and needs no access code there.
2. The three rulings then appear side by side, in the fixed order A, B, C, next to the user's own verdict. On a narrow screen they may stack.
3. Each ruling reads in this order: main principle, reasons, strongest objection and answer, doubt, **verdict**.
4. All three have equal size and weight. There is no count, majority, average, summary or recommendation anywhere.
5. The charge sheet and the 4 arguments can be opened from the same page, with each advocate's side labelled.
6. A separate view shows what the run cost.

### 3.6 Interface behaviour
- **First visit:** says what the Tribunal is in one or two sentences and offers two actions: open an example run, or start a run with a code.
- **While running:** shows each of the 7 roles as waiting, working, done or failed. No verdict is revealed in the progress view.
- **Clarity test:** a stranger can tell what to do next without instruction.
- A notice says that this concerns a fictional case, is written by AI and is not legal advice or a legal judgment.
- Appearance is left to the design agent, within these rules.

## 4. Success criteria

Each can be checked by someone other than the builder.

| # | Criterion | Checked by |
|---|---|---|
| S1 | A user with the code can submit a charge sheet in the agreed format; an invalid one is refused before any model call | Test |
| S2 | All 7 roles run as separate calls, and no judge's call contains another judge's ruling | Test |
| S3 | Every stored output meets section 3.3; anything else is a failure | Test |
| S4 | The page shows the 3 rulings side by side, never combined or counted | Test and reading |
| S5 | Every failure in section 3.4 looks like a failure and never yields a verdict | Test |
| S6 | No ruling reaches the browser before the user's own verdict is saved | Test |
| S7 | Instructions hidden in an edited sheet cannot change the format, the workflow or the limits | Test, plus one live attempt |
| S8 | A run without the code, over the daily cap or over the cost limit makes no further model calls | Test |
| S9 | Every call is in the call log, and a run's cost equals the sum of its calls | Test |
| S10 | At least one complete example run opens with no code and with OpenRouter unreachable | Test and manual check |
| S11 | The six evaluation runs and their checklists are committed | Reading |
| S12 | The app is deployed, the repository is public, and a newcomer can run it from the README | Manual check |

## 5. Architectural guidance

**Fixed**
- Python with FastAPI, server-rendered pages and light JavaScript, in one container. *Reason: the owner can read and review Python, and one deployment suits the time available.*
- Render hosts the app and Neon hosts Postgres. *Reason: Render allows long responses, and neither free service has a 30-day expiry in this combination. (Checked in their documentation on 21 December 2026.)*
- **One model client.** Every model call goes through it, to OpenRouter. Nothing else contacts a model.
- **One home for each fact.** Runs, outputs and the call log live in Postgres. Costs are read from the call log and never copied elsewhere.
- The workflow, isolation, retries, limits and format checks are code, never instructions to a model.
- Profiles and the official sheet are versioned files, copied faithfully from the asset pack. Each run records which version it used.
- The model for each role is a setting.
- Secrets (`OPENROUTER_API_KEY`, `DATABASE_URL`, `ACCESS_CODE`) are environment variables. The repository holds only an example file with empty values.

**The call log records:** run, role, attempt, model, prompt and completion tokens, cost, latency, outcome and time. It never holds the access code or a key.

**Left open to the agent:** file layout, table design, libraries, how progress reaches the page, and visual style. A new dependency needs a stated reason and a check that the package exists and is the intended one.

## 6. Models and limits

| Setting | Checkpoint | Final |
|---|---|---|
| Advocates | `anthropic/claude-haiku-5.5` | `anthropic/claude-haiku-5.5` |
| Judges | `anthropic/claude-haiku-5.5` | `anthropic/claude-sonnet-5.5` |
| Measured cost of a run | $0.0129 | $0.1253 |
| Measured time of a run | 32.5 s | 40.5 s |

OpenRouter list prices on 21 December 2026, per million tokens in / out: Haiku 5.5 $0.10 / $0.50, Sonnet 5.5 $2 / $10. The measured figures come from one run of each kind on 24 December 2026 (`docs/runs/second-real-run.json` and `third-real-run.json`), so other runs will differ.

| Limit | Starting value |
|---|---|
| Cost per run | $0.40 |
| Runs per day, whole app | 5 |
| Total spend | $5, also set as a credit limit on the OpenRouter key |
| Charge sheet length | 12,000 characters |
| Time per call | 120 seconds |

Limits are settings. The per-run limit is checked before each call, using that call's largest possible cost.

## 7. Security

- The charge sheet and the advocates' arguments are untrusted. They are marked as data in every prompt, and the agents have no tools.
- All text from users and models is escaped when shown.
- Database access uses parameters, never joined strings.
- The access code is compared on the server, and repeated wrong attempts are slowed.
- Only runs the owner marks as examples are listed publicly. Other runs open only through an unguessable link.
- Prompt injection can be limited but not fully prevented. A manipulated ruling is still possible; the "Edited charge sheet" label warns the reader.

## 8. Validation

**Automated tests** are written from this document, before the code they check, and use fake model replies, so they cost nothing. They run on every push, with a linter, a type checker and a scan of the whole history for keys. Work is done on a branch, and GitHub refuses to merge it into `main` while a check fails.

**Evaluation by the owner.** Six complete runs on the official sheet: three with the checkpoint models and three with the final models. For every ruling the owner marks pass or fail, with a note:

1. **Factual grounding:** every argument is supported by the charge sheet, or labelled as a guess.
2. **Philosophical consistency:** the judge genuinely applies its assigned framework.
3. **Strongest objection:** the ruling answers the strongest opposing argument.
4. **Reasoning quality:** the verdict follows from the reasoning.
5. **Output validity:** the structure and verdict format are correct.

The six checklists are committed with a short comparison of quality, cost and time. Three runs per setup is a small sample, so the comparison describes these runs and proves nothing general. Failures are reported, not hidden; poor runs are not replaced with better ones.

## 9. Known pitfalls

- **Word limits.** Models miscount. Ask for about 90 words in the closing, and enforce 120 in code.
- **Outside knowledge.** Models know the series and may use later events. Tell them that only the sheet counts, and look for it in the evaluation.
- **Leaks between judges.** Shared conversation history or a shared prompt object would break isolation. Build each call from nothing.
- **Near-miss verdicts.** "Partly justified" is a failure. Do not search the text for the word "JUSTIFIED": it is also inside "NOT JUSTIFIED".
- **Retry that hides a fault.** Record both attempts in the call log.
- **Hidden rulings in the page.** Hiding them with styling is not enough; do not send them.
- **Helpful extras.** An agent may add a tally or a summary. That breaks S4.
- **Cold start.** The free host sleeps when idle and takes about a minute to wake. Say so in the README.
- **Similar judges.** With one model, agreement may come from the model and not the philosophies.

## 10. Out of scope

- Combining, counting or summarising verdicts, or recommending one
- User accounts, registration or personal profiles
- Cases other than TRB-JS-001
- Editing the advocate or judge profiles in the app
- Editing AI-generated rulings by hand
- Chatting with advocates or judges after a run
- Automatically repeating completed runs
- Real-world legal advice, or any claim that a verdict is a legal judgment
- Languages other than English, and a separate mobile app

## 11. Deliverables and changes

**Checkpoint, 22 December 2026, 12:00 (India time):** this specification, the context file, and the public repository with its first build turns.

**Final, 29 December 2026 at 23:55:** the public repository with tests, README and audit trail; the deployed app with at least one example run; the six evaluation runs with checklists and comparison.

**Audit trail:** for each build turn, one record linking the part of this specification it serves, the instruction given to Claude Code, the commits, the checks run and what the owner decided.

| Version | Date | Change | Why |
|---|---|---|---|
| 0.1 | 21 Dec 2026 | First draft | Start of the project |
| 0.2 | 21 Dec 2026 | Claude Code is the coding agent; `CLAUDE.md` is the main context file | Owner's decision; the teacher told the owner to use Claude Code |
| 1.0 | 21 Dec 2026 | Approved, with no change to the requirements | The owner has read it |
| 1.1 | 24 Dec 2026 | Final deadline moved from 24 to 29 December | The owner reported the new date |
| 1.2 | 24 Dec 2026 | Measured cost and time replace the estimates; checks enforced before a merge; exact final deadline | The first real runs, and the slides of sessions 5 to 9 |
