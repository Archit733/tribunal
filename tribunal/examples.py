"""Makes a run public as an example. It calls no model and costs nothing.

python3 -m tribunal.examples add docs/runs/second-real-run.json
python3 -m tribunal.examples mark RUN_ID
"""

import argparse
import hashlib
import json
from datetime import datetime
from pathlib import Path

from tribunal.client import CallRecord
from tribunal.environment import read_secret
from tribunal.outputs import ADVOCATE_FORMAT, JUDGE_FORMAT
from tribunal.roles import ADVOCATES, JUDGES, case_version, official_sheet
from tribunal.settings import VERSIONS, Settings
from tribunal.store import Store, StoredRun
from tribunal.workflow import COMPLETE, Outcome


def add_example(store: Store, file: str | Path) -> str:
    """Save a run written by `python3 -m tribunal` and return its id."""
    raw = Path(file).read_bytes()
    saved = json.loads(raw)
    if saved["status"] != COMPLETE or saved["charge_sheet"] != "official":
        raise SystemExit("Only a complete run on the official charge sheet can be added.")
    outcomes = {}
    for roles, part, output_format in (
        (ADVOCATES, "arguments", ADVOCATE_FORMAT), (JUDGES, "rulings", JUDGE_FORMAT),
    ):
        for role in roles:
            # The file is checked like a fresh reply, so nothing malformed can enter this way.
            outcomes[role.id] = Outcome(output_format.parse(json.dumps(saved[part][role.id]["output"])))
    calls = [CallRecord(**record) for record in saved["calls"]]
    # What was really called decides the version, not what the file says about itself.
    models = {record.role_id: record.model for record in calls}
    version = next((version for version in VERSIONS.values() if version.models == models), None)
    if version is None:
        raise SystemExit("The models of this run match neither version, so it cannot be an example.")
    run = StoredRun(
        id="example-" + hashlib.sha256(raw).hexdigest()[:12], sheet=official_sheet(), edited=False,
        case_version=case_version(), version=version.id, models=models,
        cost_limit=Settings().run_cost_limit, status=COMPLETE, retrying=None, is_example=True, imported=True,
        created_at=datetime.fromisoformat(saved["started"]), outcomes=outcomes,
    )
    store.import_example(run, calls)
    return run.id


def main() -> None:
    parser = argparse.ArgumentParser(prog="python3 -m tribunal.examples", description=__doc__)
    parser.add_argument("action", choices=("add", "mark"))
    parser.add_argument("run", help="a saved file to add, or the id of a run to mark")
    chosen = parser.parse_args()
    store = Store(read_secret("DATABASE_URL"))
    store.create_tables()
    if chosen.action == "add":
        print(f"Added: /runs/{add_example(store, chosen.run)}")
    elif store.mark_example(chosen.run, COMPLETE):
        print("Marked as an example.")
    else:
        raise SystemExit("There is no complete run with that id.")


if __name__ == "__main__":
    main()
