"""The one home of runs, outputs, the call log and visitors' own verdicts: a Postgres database."""

import json
from collections.abc import Iterable, Mapping
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, LiteralString

import psycopg
from psycopg.rows import dict_row

from tribunal.client import CallRecord
from tribunal.settings import Settings
from tribunal.workflow import INCOMPLETE, Outcome

RUNNING, INTERRUPTED = "Running", "Interrupted"
SCHEMA = Path(__file__).parent / "schema.sql"
_ONE_AT_A_TIME = 7_321  # any fixed number: it names the lock that makes limit checks take turns


class OverDailyLimit(Exception):
    pass


class OverTotalLimit(Exception):
    pass


@dataclass(frozen=True)
class StoredRun:
    id: str
    sheet: str
    edited: bool
    case_version: str
    version: str
    models: Mapping[str, str]  # the model of each role
    cost_limit: float
    status: str
    retrying: str | None
    is_example: bool
    imported: bool
    created_at: datetime
    outcomes: Mapping[str, Outcome]


@dataclass(frozen=True)
class Reading:
    verdict: str
    reason: str


Connection = psycopg.Connection[dict[str, Any]]


class Store:
    def __init__(self, url: str) -> None:
        self._url = url

    def _connect(self) -> Connection:
        """Used with `with`: saves on success, undoes everything on an error, and closes."""
        return psycopg.connect(self._url, row_factory=dict_row, connect_timeout=15)

    def create_tables(self) -> None:
        with self._connect() as connection:
            connection.execute(SCHEMA.read_bytes())

    def start_run(self, run_id: str, sheet: str, edited: bool, case_version: str, settings: Settings) -> None:
        """Save a new run, or raise if it would pass a limit. Starts take turns, so two cannot share one place."""
        with self._connect() as connection:
            connection.execute("SELECT pg_advisory_xact_lock(%s)", (_ONE_AT_A_TIME,))
            today = self._one(connection, """
                SELECT count(*) AS runs FROM runs WHERE NOT imported
                AND (created_at AT TIME ZONE 'Asia/Kolkata')::date = (now() AT TIME ZONE 'Asia/Kolkata')::date""")
            if today["runs"] >= settings.runs_per_day:
                raise OverDailyLimit
            connection.execute("""
                INSERT INTO runs (id, sheet, edited, case_version, version, models, cost_limit, status)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""", (
                run_id, sheet, edited, case_version, settings.version.id,
                json.dumps(dict(settings.version.models)),
                settings.run_cost_limit, RUNNING,
            ))
            self._check_total(connection, settings.total_cost_limit)

    def start_retry(self, run_id: str, role_id: str, settings: Settings) -> bool:
        """Reserve one failed judge for a retry. False if there is no such judge or it is already being asked."""
        with self._connect() as connection:
            connection.execute("SELECT pg_advisory_xact_lock(%s)", (_ONE_AT_A_TIME,))
            changed = connection.execute("""
                UPDATE runs SET status = %s, retrying = %s WHERE id = %s AND status = %s
                AND EXISTS (SELECT 1 FROM outcomes WHERE run_id = runs.id AND role_id = %s AND output IS NULL)""",
                (RUNNING, role_id, run_id, INCOMPLETE, role_id))
            self._check_total(connection, settings.total_cost_limit)
            return changed.rowcount == 1

    def _check_total(self, connection: Connection, limit: float) -> None:
        # A running run counts at its limit, because it may still spend that much.
        total = self._one(connection, """
            SELECT coalesce(sum(CASE WHEN status = %s THEN greatest(cost_limit, spent) ELSE spent END), 0) AS cost
            FROM (SELECT status, cost_limit,
                  (SELECT coalesce(sum(cost), 0) FROM calls WHERE run_id = runs.id) AS spent FROM runs) AS each_run""",
            (RUNNING,))
        if total["cost"] > limit:
            raise OverTotalLimit

    @staticmethod
    def _one(connection: Connection, query: LiteralString, values: tuple[Any, ...] = ()) -> dict[str, Any]:
        row = connection.execute(query, values).fetchone()
        if row is None:
            raise LookupError("the query returned nothing")
        return row

    def save_outcome(self, run_id: str, role_id: str, outcome: Outcome) -> None:
        with self._connect() as connection:
            self._save_outcome(connection, run_id, role_id, outcome)

    @staticmethod
    def _save_outcome(connection: Connection, run_id: str, role_id: str, outcome: Outcome) -> None:
        output = None if outcome.output is None else json.dumps(outcome.output)
        connection.execute("""
            INSERT INTO outcomes (run_id, role_id, output, reason) VALUES (%s, %s, %s, %s)
            ON CONFLICT (run_id, role_id) DO UPDATE SET output = EXCLUDED.output, reason = EXCLUDED.reason
            WHERE outcomes.output IS NULL""", (run_id, role_id, output, outcome.reason))

    def save_call(self, run_id: str, record: CallRecord) -> None:
        with self._connect() as connection:
            self._save_call(connection, run_id, record)

    @staticmethod
    def _save_call(connection: Connection, run_id: str, record: CallRecord) -> None:
        connection.execute("""
            INSERT INTO calls (run_id, role_id, attempt, model, prompt_tokens, completion_tokens, cost, latency,
                               outcome, time)
            VALUES (%(run_id)s, %(role_id)s, %(attempt)s, %(model)s, %(prompt_tokens)s, %(completion_tokens)s,
                    %(cost)s, %(latency)s, %(outcome)s, %(time)s)""", {"run_id": run_id, **asdict(record)})

    def finish(self, run_id: str, status: str) -> None:
        """Set the final status, unless a restart already marked the run as interrupted."""
        with self._connect() as connection:
            connection.execute(
                "UPDATE runs SET status = %s, retrying = NULL WHERE id = %s AND status = %s",
                (status, run_id, RUNNING))

    def interrupt_running(self) -> None:
        """After a restart nothing is running. A run cut off during a retry goes back to what it was."""
        with self._connect() as connection:
            connection.execute("""
                UPDATE runs SET status = CASE WHEN retrying IS NULL THEN %s ELSE %s END, retrying = NULL
                WHERE status = %s""", (INTERRUPTED, INCOMPLETE, RUNNING))

    def run(self, run_id: str) -> StoredRun | None:
        with self._connect() as connection:
            row = connection.execute("SELECT * FROM runs WHERE id = %s", (run_id,)).fetchone()
            if row is None:
                return None
            outcomes = connection.execute("SELECT * FROM outcomes WHERE run_id = %s", (run_id,)).fetchall()
        return StoredRun(**row, outcomes={o["role_id"]: Outcome(o["output"], o["reason"]) for o in outcomes})

    def calls(self, run_id: str) -> list[CallRecord]:
        with self._connect() as connection:
            rows = connection.execute("""
                SELECT role_id, attempt, model, prompt_tokens, completion_tokens, cost, latency, outcome,
                       time::text AS time
                FROM calls WHERE run_id = %s ORDER BY id""", (run_id,)).fetchall()
        return [CallRecord(**row) for row in rows]

    def examples(self) -> list[dict[str, Any]]:
        with self._connect() as connection:
            return connection.execute("""
                SELECT id, edited, version, created_at FROM runs
                WHERE is_example ORDER BY created_at""").fetchall()

    def mark_example(self, run_id: str, complete: str) -> bool:
        with self._connect() as connection:
            changed = connection.execute(
                "UPDATE runs SET is_example = true WHERE id = %s AND status = %s", (run_id, complete))
            return changed.rowcount == 1

    def import_example(self, run: StoredRun, calls: Iterable[CallRecord]) -> None:
        """Save a finished run from a file. Adding the same one again changes nothing."""
        with self._connect() as connection:
            added = connection.execute("""
                INSERT INTO runs (id, sheet, edited, case_version, version, models, cost_limit, status,
                                  is_example, imported, created_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, true, true, %s) ON CONFLICT DO NOTHING""", (
                run.id, run.sheet, run.edited, run.case_version, run.version, json.dumps(dict(run.models)),
                run.cost_limit, run.status, run.created_at,
            ))
            if added.rowcount:
                for role_id, outcome in run.outcomes.items():
                    self._save_outcome(connection, run.id, role_id, outcome)
                for record in calls:
                    self._save_call(connection, run.id, record)

    def save_reading(self, run_id: str, reader: str, reading: Reading) -> None:
        """Keep a visitor's verdict. The first one stands, because it was made before reading the rulings."""
        with self._connect() as connection:
            connection.execute("""
                INSERT INTO readings (run_id, reader, verdict, reason) VALUES (%s, %s, %s, %s)
                ON CONFLICT DO NOTHING""", (run_id, reader, reading.verdict, reading.reason))

    def reading(self, run_id: str, reader: str) -> Reading | None:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT verdict, reason FROM readings WHERE run_id = %s AND reader = %s", (run_id, reader)).fetchone()
        return Reading(**row) if row else None
