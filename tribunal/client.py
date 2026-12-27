"""The one way to reach a model. It checks the budget before each call and logs every call after it."""

import threading
import time
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

from tribunal.outputs import Format, InvalidOutput
from tribunal.prompts import Messages
from tribunal.settings import Price, Settings


@dataclass(frozen=True)
class Request:
    role_id: str
    model: str
    messages: Messages
    max_tokens: int
    timeout: float
    format: Format
    price: Price  # the most this call may be charged


@dataclass(frozen=True)
class Reply:
    text: str
    prompt_tokens: int
    completion_tokens: int
    cost: float | None  # None when the provider did not say


@dataclass(frozen=True)
class CallRecord:
    role_id: str
    attempt: int
    model: str
    prompt_tokens: int | None
    completion_tokens: int | None
    cost: float
    latency: float
    outcome: str
    time: str


class ProviderError(Exception):
    """The provider gave no usable reply. The message must be safe to log and show."""


class TurnedAway(ProviderError):
    """The provider refused the call before any model worked on it, so it cost nothing."""


class CallFailed(Exception):
    """The call gave no usable output. The message is safe to show to a user."""


class LimitReached(CallFailed):
    """The call was not made, because it might have passed the run's cost limit."""


class Budget:
    """One run's spending. Calls run side by side, so each reserves its largest cost before it starts."""

    def __init__(self, limit: float, spent: float = 0.0) -> None:
        self.limit = limit
        self.spent = spent
        self._reserved = 0.0
        self._lock = threading.Lock()

    def reserve(self, amount: float) -> None:
        with self._lock:
            if self.spent + self._reserved + amount > self.limit:
                raise LimitReached("the run reached its cost limit")
            self._reserved += amount

    def settle(self, reserved: float, cost: float) -> None:
        with self._lock:
            self._reserved -= reserved
            self.spent += cost


class ModelClient:
    """`provider` sends one request and returns a Reply, or raises any exception if it cannot."""

    def __init__(
        self,
        provider: Callable[[Request], Reply],
        settings: Settings,
        budget: Budget,
        log: Callable[[CallRecord], None],
    ) -> None:
        self.settings = settings
        self._provider = provider
        self._budget = budget
        self._log = log

    def call(
        self, role_id: str, model: str, messages: Messages, attempt: int, output_format: Format
    ) -> dict[str, Any]:
        """Make one call and return its checked output, or raise CallFailed."""
        request = Request(
            role_id, model, messages, self.settings.max_reply_tokens, self.settings.call_timeout_seconds, output_format,
            self.settings.prices[model],
        )
        largest = self._largest_cost(request)
        self._budget.reserve(largest)
        reply, output, outcome, cost = None, None, "ok", largest
        started = time.monotonic()
        try:
            reply = self._provider(request)
            cost = reply.cost if reply.cost is not None else largest
            output = output_format.parse(reply.text)
        except InvalidOutput as error:
            outcome = f"wrong format: {error}"
        except TimeoutError:
            outcome = "the model took too long"
        except TurnedAway as error:
            outcome, cost = str(error), 0.0
        except ProviderError as error:
            outcome = str(error)
        except Exception as error:  # noqa: BLE001 - any provider fault is a failed call
            # Only the kind of error is kept: its message could hold a key.
            outcome = f"the model could not be reached ({type(error).__name__})"
        self._budget.settle(largest, cost)
        self._log(CallRecord(
            role_id=role_id, attempt=attempt, model=model,
            prompt_tokens=reply.prompt_tokens if reply else None,
            completion_tokens=reply.completion_tokens if reply else None,
            cost=cost, latency=time.monotonic() - started, outcome=outcome,
            time=datetime.now(UTC).isoformat(),
        ))
        if output is None:
            raise CallFailed(outcome)
        return output

    def _largest_cost(self, request: Request) -> float:
        # A token is at least one byte, so the byte count can never be too low.
        prompt_bytes = sum(len(message["content"].encode()) for message in request.messages)
        return prompt_bytes * request.price.prompt + request.max_tokens * request.price.completion
