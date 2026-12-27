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

To be written from the owner's marks in the six checklists.

## Limits of this comparison

- Three runs of each version are a small sample. They describe these runs and prove nothing general.
- In version 2 the judges also read arguments written by other models. A different verdict can come from the judge's model, from the arguments, or from chance.
- The first run of version 1 was made on 24 December with a limit of 6,000 tokens for a reply. The others had 16,000. Its longest reply used 4,754, so the limit did not cut it short.
- The last four runs were made at the same moment, which may have affected their times.
