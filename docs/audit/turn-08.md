# Turn 8: two versions, and getting ready to deploy

**Dates:** 26 and 27 December 2026 · **Agent:** Claude Code · **Spec:** 3.1, 3.7, 5, 6 · **Serves:** S13, and part of S12

## Instruction

On 26 December the owner asked the agent to set up Render and Neon by following their published guides, and to link the app to the owner's Neon project. On 27 December the owner passed on a message from the teacher and wrote: "Updated instructions please follow and continue from where we left off".

The teacher's new requirement: build the Tribunal in 2 versions. In version 1 the same LLM plays all 7 participants. In version 2 each is played by a different LLM. Everything else stays the same, in the same repository and the same deployed app.

## Commits

- `61712b8` Prepare for Render, and stop the trial database when the terminal closes
- `cb5431f` Build the Tribunal in two versions: one model for all seven roles, or seven different ones
- `3e9c0ef` Add the first real version 2 run as its public example, and record the owner's approval

## Checked against the source

The agent read the updated asset pack on the course site and compared it with the pack used so far, paragraph by paragraph. The only change is one new paragraph, which states the two versions. The charge sheet and the seven profiles are unchanged, so the files in `case/` did not need to change.

## What changed

- `render.yaml` describes the deployment. The three secrets are typed into Render and are not in the file.
- The app is linked to a Neon database in Singapore. Its address is only in `.env`, which Git ignores.
- One table in `tribunal/settings.py` says which model plays each role in each version.
- The form asks for the version, with no default. Every run shows its version and the model behind each role.
- OpenRouter is told the highest price we accept for each model. Hosts charge different prices for the same model, and the cost limit is only true if none charges more than we count with.
- The longest reply went from 6,000 to 16,000 tokens in both versions, because some models think at length first.
- An example's version is worked out from the models its calls really used. The mixed run from turn 5 is therefore refused as an example. It stays in `docs/runs/` as a record.
- The trial app now also stops its database when its terminal is closed.

## Checks run

| Check | Result |
|---|---|
| All tests | 139 passed. The new ones were written first and failed without the code |
| Linter and type checker | Clean |
| Deliberate faults | 50 of 50 caught, 9 of them about the two versions |
| In a browser, with stand-in replies | A version 2 run with a failed judge on a wide screen; the form on a wide and a narrow one |
| `render.yaml` against Render's published format | Valid |
| The app on the owner's computer with the Neon database | Pages and the example open. Checked before the two versions were added |
| Real model calls | One version 2 run: complete, $0.0140, 85.1 seconds, no retries |

One new test failed at first through its own fault: it compared the full prompts, but each call marks its data with a new random number.

## The first real version 2 run

Saved in `docs/runs/fourth-real-run.json` and used as the public example of version 2. All seven models kept to the output format at the first attempt. All three judges ruled NOT JUSTIFIED, as they did in the one version 1 run made with the same prompts. One run of each version proves nothing about the difference.

Read by the agent against the charge sheet. These faults were left in the run, not hidden:

- Jon and Grey Worm both say Daenerys was "unarmed". The sheet does not say so.
- Tyrion says the city was burned "on the same day" and that he "betrayed Varys". The sheet says neither.
- Judge C gives the shortest and thinnest ruling, and its doubt says only that the killing "could be seen as" limited, not that the verdict would flip.
- Daenerys's model took 73.9 seconds, against a limit of 120 for a call. A slower day could cost it a retry.

The owner's own checklists are separate from these notes.

## Not done

- Deployment, and the live prompt injection test.
- The reviewer has not read this change.

## Owner's decision

**Approved on 27 December 2026.** The owner was asked to approve spec 1.3, the seven models, one real run, and the push and merge if it succeeded, and replied: "Approve and run".
