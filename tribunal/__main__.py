"""Run the official case once with real models and save everything to a file. This spends real credit."""

import argparse
import json
import sys
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path

from tribunal.client import Budget, CallRecord, ModelClient
from tribunal.environment import read_secret
from tribunal.openrouter import OpenRouter
from tribunal.roles import official_sheet
from tribunal.settings import VERSIONS, Settings
from tribunal.workflow import Outcome, run_tribunal


def main(arguments: list[str]) -> None:
    parser = argparse.ArgumentParser(prog="python3 -m tribunal", description=__doc__)
    parser.add_argument("file", type=Path, help="where to save the run")
    parser.add_argument("--version", choices=VERSIONS, required=True, help="one model for all roles, or seven")
    chosen = parser.parse_args(arguments)
    path = chosen.file
    if path.exists():
        raise SystemExit(f"{path} already exists. Runs are never overwritten.")
    path.parent.mkdir(parents=True, exist_ok=True)

    settings = Settings(version=VERSIONS[chosen.version])
    log: list[CallRecord] = []
    provider = OpenRouter(read_secret("OPENROUTER_API_KEY"))
    client = ModelClient(provider, settings, Budget(settings.run_cost_limit), log.append)
    started = datetime.now(UTC)
    result = run_tribunal(official_sheet(), client, _show)
    finished = datetime.now(UTC)

    path.write_text(json.dumps({
        "status": result.status, "charge_sheet": "official", "version": chosen.version,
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
