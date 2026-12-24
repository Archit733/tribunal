"""Takes one charge sheet through the advocates and then the judges (SPEC.md sections 3.2 and 3.4)."""

from collections.abc import Callable, Mapping
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, replace
from typing import Any

from tribunal.client import CallFailed, LimitReached, ModelClient
from tribunal.outputs import ADVOCATE_FORMAT, JUDGE_FORMAT, Format
from tribunal.prompts import Messages, advocate_messages, judge_messages
from tribunal.roles import ADVOCATES, JUDGES, Role

COMPLETE, INCOMPLETE, FAILED = "Complete", "Incomplete", "Failed"
ATTEMPTS = 2


@dataclass(frozen=True)
class Outcome:
    """What one role returned: a checked output, or the reason there is none."""

    output: dict[str, Any] | None = None
    reason: str = ""

    @property
    def failed(self) -> bool:
        return self.output is None


@dataclass(frozen=True)
class RunResult:
    sheet: str
    arguments: Mapping[str, Outcome]
    rulings: Mapping[str, Outcome]

    @property
    def status(self) -> str:
        if len(self.arguments) < len(ADVOCATES) or any(outcome.failed for outcome in self.arguments.values()):
            return FAILED
        if len(self.rulings) < len(JUDGES) or any(outcome.failed for outcome in self.rulings.values()):
            return INCOMPLETE
        return COMPLETE


OnOutcome = Callable[[str, Outcome], None]


def run_tribunal(sheet: str, client: ModelClient, on_outcome: OnOutcome | None = None) -> RunResult:
    """Run every role once. `on_outcome` receives each result as it arrives."""
    arguments = _side_by_side(ADVOCATES, lambda role: _ask_advocate(role, sheet, client), on_outcome)
    result = RunResult(sheet, arguments, {})
    if result.status == FAILED:
        return result
    rulings = _side_by_side(JUDGES, lambda role: _ask_judge(role, result, client), on_outcome)
    return replace(result, rulings=rulings)


def retry_judge(result: RunResult, role_id: str, client: ModelClient) -> RunResult:
    """Ask one failed judge again and leave the other rulings as they are."""
    role = next((judge for judge in JUDGES if judge.id == role_id), None)
    ruling = result.rulings.get(role_id)
    if role is None or ruling is None or not ruling.failed:
        raise ValueError("only a judge that failed can be asked again")
    return replace(result, rulings={**result.rulings, role_id: _ask_judge(role, result, client)})


def _ask_advocate(role: Role, sheet: str, client: ModelClient) -> Outcome:
    return _ask(role, client, client.settings.advocate_model, lambda: advocate_messages(role, sheet), ADVOCATE_FORMAT)


def _ask_judge(role: Role, result: RunResult, client: ModelClient) -> Outcome:
    # Only the arguments are taken from the result, never its rulings.
    arguments = {role_id: outcome.output for role_id, outcome in result.arguments.items() if outcome.output}
    return _ask(
        role, client, client.settings.judge_model, lambda: judge_messages(role, result.sheet, arguments), JUDGE_FORMAT
    )


def _ask(
    role: Role,
    client: ModelClient,
    model: str,
    build: Callable[[], Messages],
    output_format: Format,
) -> Outcome:
    reason = ""
    for attempt in range(1, ATTEMPTS + 1):
        try:
            return Outcome(output=client.call(role.id, model, build(), attempt, output_format))
        except LimitReached as error:
            return Outcome(reason=f"{reason}; then {error}" if reason else str(error))
        except CallFailed as error:
            reason = str(error)
    return Outcome(reason=reason)


def _side_by_side(
    roles: tuple[Role, ...], ask: Callable[[Role], Outcome], on_outcome: OnOutcome | None
) -> dict[str, Outcome]:
    outcomes: dict[str, Outcome] = {}
    with ThreadPoolExecutor(max_workers=len(roles)) as pool:
        waiting = {pool.submit(ask, role): role for role in roles}
        for done in as_completed(waiting):
            role = waiting[done]
            outcomes[role.id] = done.result()
            if on_outcome:
                on_outcome(role.id, outcomes[role.id])
    return {role.id: outcomes[role.id] for role in roles}
