---
description: Have the read-only reviewer check this branch against the spec
---

1. Save the change for the reviewer: `mkdir -p .review && git diff main...HEAD > .review/diff.txt`
2. Start the `reviewer` agent in a fresh context. Give it only the path `.review/diff.txt` and the spec sections this turn serves. Do not tell it why the code was written as it was.
3. Show the owner its findings as it wrote them. Then say which you can confirm in the code and which you cannot.
4. Change nothing until the owner decides.
