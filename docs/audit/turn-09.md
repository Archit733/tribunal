# Turn 9: the app online, and the evaluation

**Started:** 27 December 2026 · **Agent:** Claude Code · **Spec:** 3.7, 5, 7, 8 · **Serves:** S10, S12, and later S7 and S11

## Deployment

The app is at <https://tribunal-3d87.onrender.com>, on Render's free plan in Singapore, with the database at Neon in the same city. It was built from commit `41f0373`.

The owner signed in to Render, typed in the three secret values and started the deployment. The agent filled in the rest of the form and did not see the values. Render reads the repository through its public address and has no access to the owner's GitHub account, so a new version goes online only when someone presses Manual Deploy.

## Checks on the live app

25 checks passed, without an access code and without calling a model:

- The home page offers one example of each version, and both open without a code.
- No argument or ruling is sent before the visitor's own verdict, and one visitor's verdict does not open the run for another.
- After the verdict, all seven outputs and three separate verdicts appear, with no tally. The cost page matches the saved run.
- A wrong or missing access code is refused.
- Plain HTTP is sent to HTTPS, the cookie travels only encrypted, and the security headers are present.

These checks left two test verdicts in the database. They are visible to nobody.

## Not done

- A run started on the live app, the prompt injection test, and the six evaluation runs with their checklists.

## Owner's decision

Pending review.
