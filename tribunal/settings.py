"""Every model choice, price and limit, in one place (SPEC.md section 6)."""

from collections.abc import Mapping
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Price:
    """US dollars per token."""

    prompt: float
    completion: float


# OpenRouter list prices, checked on 24 December 2026.
PRICES: Mapping[str, Price] = {
    "anthropic/claude-haiku-5.5": Price(0.10e-6, 0.50e-6),
    "anthropic/claude-sonnet-5.5": Price(2e-6, 10e-6),
}


@dataclass(frozen=True)
class Settings:
    advocate_model: str = "anthropic/claude-haiku-5.5"
    judge_model: str = "anthropic/claude-haiku-5.5"
    run_cost_limit: float = 0.40
    call_timeout_seconds: float = 120
    max_reply_tokens: int = 6000
    prices: Mapping[str, Price] = field(default_factory=lambda: PRICES)
