# The two versions compared

Six complete runs on the official charge sheet, three of each version, all with the same prompts. The prompts and case files did not change between them. The first run of each version is also its public example.

## Measured

| Run | Judge A | Judge B | Judge C | Time | Cost | Retries |
|---|---|---|---|---|---|---|
| [Version 1 run 1](version-1-run-1.md) | NOT JUSTIFIED | NOT JUSTIFIED | NOT JUSTIFIED | 32.5 s | $0.0129 | 0 |
| [Version 1 run 2](version-1-run-2.md) | NOT JUSTIFIED | NOT JUSTIFIED | NOT JUSTIFIED | 33.4 s | $0.0122 | 0 |
| [Version 1 run 3](version-1-run-3.md) | NOT JUSTIFIED | NOT JUSTIFIED | NOT JUSTIFIED | 45.5 s | $0.0167 | 3 |
| [Version 2 run 1](version-2-run-1.md) | NOT JUSTIFIED | NOT JUSTIFIED | NOT JUSTIFIED | 85.1 s | $0.0140 | 0 |
| [Version 2 run 2](version-2-run-2.md) | NOT JUSTIFIED | JUSTIFIED | NOT JUSTIFIED | 79.3 s | $0.0124 | 0 |
| [Version 2 run 3](version-2-run-3.md) | NOT JUSTIFIED | JUSTIFIED | NOT JUSTIFIED | 73.3 s | $0.0144 | 0 |

The verdicts are listed to compare the versions. They are not added up, because the Tribunal never combines them.

- **The one difference in verdicts is Judge B.** In version 2 it is played by `openai/gpt-6-luna`, and it ruled JUSTIFIED in two of three runs. The same role in version 1 ruled NOT JUSTIFIED three times.
- **Version 2 is slower, not dearer.** It took 73 to 85 seconds, against 33 to 46 for version 1. Every run cost between one and two cents.
- **All three retries were in one run of version 1.** Three closings were a few words over the limit of 120, and each second attempt was accepted.

## Quality

This part counts the marks in the six checklists. One unsupported statement anywhere in a text fails it for factual grounding, so that check is strict.

| Marks passed | Version 1 | Version 2 |
|---|---|---|
| Factual grounding, judges | 1 of 9 | 7 of 9 |
| Factual grounding, advocates | 1 of 12 | 1 of 12 |
| The judges' other four checks | 36 of 36 | 36 of 36 |

Each failed text is counted once, by the first mistake its note names:

| Kind of mistake | Version 1 | Version 2 |
|---|---|---|
| States why Jon acted; the charge sheet leaves his motive open | 5 | 8 |
| Adds a detail or claim that is not in the charge sheet | 5 | 2 |
| Makes a prediction without calling it a guess | 4 | 0 |
| Says the killing was still going on when Jon struck | 3 | 0 |
| Settles whether other options existed, were tried or could work | 2 | 3 |
| **Total** | **19** | **13** |

- **The judges kept to the record better in version 2.** Judge A passed in 1 run of version 1 and 2 of version 2, Judge B in 0 and 3, and Judge C in 0 and 2. Judge A is the same model in both versions, so its difference does not come from the model.
- **The advocates did not improve.** About half of their failures (11 of 22) repeat something from their own profile, such as Daenerys being unarmed, Tyrion's words influencing Jon, or Tyrion misjudging her many times. The prompt says that a detail found only in the profile is not a fact, and the advocates often used one anyway.
- **Judge B's failures in version 1 are about labels, not reasoning.** Its profile asks it to weigh long-term effects. It did so in all three runs, but stated the prediction as a fact.
- **The other four checks do not separate the versions.** Every ruling passed them. They ask whether a ruling meets a minimum, not how good it is.

## Limits of this comparison

- Three runs of each version are a small sample. They describe these runs and prove nothing general.
- In version 2 the judges also read arguments written by other models. A different verdict can come from the judge's model, from the arguments, or from chance.
- The first run of version 1 was made on 24 December with a limit of 6,000 tokens for a reply. The others had 16,000. Its longest reply used 4,754, so the limit did not cut it short.
- The marks were not made blind: the version was known while marking.
- The building agent checked the notes against the texts and questioned some marks. Five judge marks changed after that: three in version 1 from pass to fail, and two in version 2 from fail to pass. Without those changes the judges' figures would be 4 of 9 and 5 of 9, so most of the gap depends on how strictly the rules are read. The reasons are in the notes.
- The last four runs were made at the same moment, which may have affected their times.
