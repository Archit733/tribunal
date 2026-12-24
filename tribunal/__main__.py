"""Run the official case once with real models and save everything to a file. This spends real credit."""

import argparse
import json
import sys
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

from tribunal.client import Budget, CallRecord, ModelClient
from tribunal.openrouter import OpenRouter, read_key
from tribunal.roles import official_sheet
from tribunal.settings import PRICES, Settings
from tribunal.workflow import Outcome, run_tribunal


def main(arguments: list[str]) -> None:
    parser = argparse.ArgumentParser(prog="python3 -m tribunal", description=__doc__)
    parser.add_argument("file", type=Path, help="where to save the run")
    parser.add_argument("--judges", choices=PRICES, default=Settings.judge_model, help="the model for all 3 judges")
    chosen = parser.parse_args(arguments)
    path = chosen.file
    if path.exists():
        raise SystemExit(f"{path} already exists. Runs are never overwritten.")
    path.parent.mkdir(parents=True, exist_ok=True)

    settings = Settings(judge_model=chosen.judges)
    log: list[CallRecord] = []
    client = ModelClient(OpenRouter(read_key(Path(".env"))), settings, Budget(settings.run_cost_limit), log.append)
    started = datetime.now(timezone.utc)
    result = run_tribunal(official_sheet(), client, _show)
    finished = datetime.now(timezone.utc)

    path.write_text(json.dumps({
        "status": result.status, "charge_sheet": "official",
        "started": started.isoformat(), "seconds": round((finished - started).total_seconds(), 1),
        "cost": sum(record.cost for record in log),
        "arguments": {role_id: asdict(outcome) for role_id, outcome in result.arguments.items()},
        "rulings": {role_id: asdict(outcome) for role_id, outcome in result.rulings.items()},
        "calls": [asdict(record) for record in log],
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{result.status}. Saved to {path}")


def _show(role_id: str, outcome: Outcome) -> None:
    print(f"{role_id}: {'failed: ' + outcome.reason if outcome.failed else 'done'}", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
