"""Starts runs and retries in the background, after every check that must come before spending."""

import hmac
import logging
import secrets
import threading
import time
from collections.abc import Callable
from dataclasses import replace

from tribunal.client import Budget, ModelClient, Reply, Request
from tribunal.roles import ADVOCATES, JUDGES, case_version
from tribunal.settings import VERSIONS, Settings, Version
from tribunal.sheet import InvalidSheet, prepare_sheet
from tribunal.store import INTERRUPTED, OverDailyLimit, OverTotalLimit, Store, StoredRun
from tribunal.workflow import INCOMPLETE, RunResult, retry_judge, run_tribunal

log = logging.getLogger(__name__)

# Seconds between attempts to save a run's final status, because the database may be away for a while.
FINISH_DELAYS = (1, 5, 15, 60, 300)


class Refused(Exception):
    """A check failed and nothing was spent. The message is safe to show."""

    def __init__(self, message: str, status: int) -> None:
        super().__init__(message)
        self.status = status


class CodeGuard:
    """Compares the access code. After several wrong ones, nobody can try again until a pause has passed.

    The count is for the whole app, not per visitor, because an address can be faked.
    """

    TRIES = 10
    PAUSE = 60.0  # seconds

    def __init__(self, code: str, clock: Callable[[], float] = time.monotonic) -> None:
        self._code = code.encode()
        self._clock = clock
        self._wrong: list[float] = []
        self._lock = threading.Lock()

    def check(self, code: str) -> None:
        with self._lock:
            now = self._clock()
            self._wrong = [moment for moment in self._wrong if now - moment < self.PAUSE]
            if len(self._wrong) >= self.TRIES:
                raise Refused("Too many wrong access codes were entered. Wait a minute, then try again.", 429)
            if not hmac.compare_digest(code.encode(errors="replace"), self._code):
                self._wrong.append(now)
                raise Refused("That access code is not right.", 403)


class Tribunal:
    def __init__(self, store: Store, provider: Callable[[Request], Reply], settings: Settings, code: str) -> None:
        self.store = store
        self.settings = settings
        self._provider = provider
        self._guard = CodeGuard(code)
        self._working: set[threading.Thread] = set()
        store.interrupt_running()

    def start(self, code: str, sheet: str, version_id: str) -> str:
        """Check everything, save the run, begin it in the background and return its id."""
        self._guard.check(code)
        if version_id not in VERSIONS:
            raise Refused("Choose which version to run.", 400)
        settings = replace(self.settings, version=VERSIONS[version_id])
        try:
            sheet, edited = prepare_sheet(sheet, self.settings.max_sheet_characters)
        except InvalidSheet as error:
            raise Refused(str(error), 400) from None
        run_id = secrets.token_urlsafe(16)
        try:
            self.store.start_run(run_id, sheet, edited, case_version(), settings)
        except OverDailyLimit:
            raise Refused(
                f"The limit of {self.settings.runs_per_day} runs today has been reached. Try again tomorrow, "
                "or open an example run.", 429) from None
        except OverTotalLimit:
            raise self._over_total() from None

        def work() -> str:
            client = self._client(run_id, settings, spent=0.0)
            result = run_tribunal(sheet, client, lambda role, outcome: self.store.save_outcome(run_id, role, outcome))
            return result.status

        self._in_background(run_id, work, if_broken=INTERRUPTED)
        return run_id

    def retry(self, code: str, run_id: str, role_id: str) -> None:
        """Ask one failed judge again, within what is left of the run's cost limit."""
        self._guard.check(code)
        try:
            started = self.store.start_retry(run_id, role_id, self.settings)
        except OverTotalLimit:
            raise self._over_total() from None
        if not started:
            raise Refused("Only a judge that failed can be asked again.", 400)

        def work() -> str:
            run = self.store.run(run_id)
            if run is None:
                raise LookupError("the run is gone")
            # The models the run began with, even if the table of versions has changed since.
            used = Version(run.version, "", run.models)
            settings = replace(self.settings, version=used, run_cost_limit=run.cost_limit)
            spent = sum(record.cost for record in self.store.calls(run_id))
            result = retry_judge(_result(run), role_id, self._client(run_id, settings, spent))
            self.store.save_outcome(run_id, role_id, result.rulings[role_id])
            return result.status

        self._in_background(run_id, work, if_broken=INCOMPLETE)

    def wait(self) -> None:
        """Wait until nothing is running. Tests use it."""
        for thread in list(self._working):
            thread.join()

    def _client(self, run_id: str, settings: Settings, spent: float) -> ModelClient:
        budget = Budget(settings.run_cost_limit, spent)
        return ModelClient(self._provider, settings, budget, lambda record: self.store.save_call(run_id, record))

    def _in_background(self, run_id: str, work: Callable[[], str], if_broken: str) -> None:
        def run() -> None:
            try:
                status = work()
            except Exception:
                log.exception("run stopped by a fault in the app or the database")
                status = if_broken
            self._finish(run_id, status)
            self._working.discard(threading.current_thread())

        thread = threading.Thread(target=run, name="tribunal-run")
        self._working.add(thread)
        thread.start()

    def _finish(self, run_id: str, status: str) -> None:
        for delay in FINISH_DELAYS:
            try:
                return self.store.finish(run_id, status)
            except Exception:
                log.exception("the final status could not be saved; trying again in %s seconds", delay)
                time.sleep(delay)
        log.error("the final status was not saved; the next restart marks the run as interrupted")

    @staticmethod
    def _over_total() -> Refused:
        return Refused("The project's total spending limit has been reached. Example runs are still open.", 429)


def _result(run: StoredRun) -> RunResult:
    return RunResult(
        run.sheet,
        {role.id: run.outcomes[role.id] for role in ADVOCATES if role.id in run.outcomes},
        {role.id: run.outcomes[role.id] for role in JUDGES if role.id in run.outcomes},
    )
