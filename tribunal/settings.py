"""Every model choice, price and limit, in one place (SPEC.md section 6)."""

from collections.abc import Mapping
from dataclasses import dataclass, field

from tribunal.roles import ADVOCATES, JUDGES


@dataclass(frozen=True)
class Price:
    """US dollars per token."""

    prompt: float
    completion: float


# The most we accept to pay for each model. Hosts charge different prices for the same model, and OpenRouter is told
# to skip any that asks for more. Checked against OpenRouter's list on 27 December 2026.
PRICES: Mapping[str, Price] = {
    "anthropic/claude-haiku-5.5": Price(0.10e-6, 0.50e-6),
    "deepseek/deepseek-v4.1-flash": Price(0.30e-6, 1.20e-6),
    "google/gemini-3.5-flash-lite": Price(0.30e-6, 2.50e-6),
    "mistralai/mistral-5-flash": Price(0.105e-6, 0.30e-6),
    "openai/gpt-6-luna": Price(0.20e-6, 1.00e-6),
    "qwen/qwen3.8-flash": Price(0.15e-6, 0.47e-6),
    "z-ai/glm-5.3-flash": Price(0.15e-6, 0.50e-6),
}


@dataclass(frozen=True)
class Version:
    """Which model plays each role. The versions differ in nothing else."""

    id: str
    name: str
    models: Mapping[str, str]


ONE_MODEL = Version("one", "Version 1: one model for all", {
    role.id: "anthropic/claude-haiku-5.5" for role in ADVOCATES + JUDGES
})
SEVEN_MODELS = Version("seven", "Version 2: seven different models", {
    "jon_snow": "mistralai/mistral-5-flash",
    "tyrion_lannister": "deepseek/deepseek-v4.1-flash",
    "daenerys_targaryen": "qwen/qwen3.8-flash",
    "grey_worm": "z-ai/glm-5.3-flash",
    "judge_a": "anthropic/claude-haiku-5.5",
    "judge_b": "openai/gpt-6-luna",
    "judge_c": "google/gemini-3.5-flash-lite",
})
VERSIONS: Mapping[str, Version] = {version.id: version for version in (ONE_MODEL, SEVEN_MODELS)}


@dataclass(frozen=True)
class Settings:
    version: Version = ONE_MODEL
    run_cost_limit: float = 0.40
    total_cost_limit: float = 5.00
    runs_per_day: int = 5
    max_sheet_characters: int = 12_000
    call_timeout_seconds: float = 120
    max_reply_tokens: int = 16_000  # room for models that think at length before they answer
    prices: Mapping[str, Price] = field(default_factory=lambda: PRICES)
