"""Checks a model's reply against the output formats in SPEC.md section 3.3.

A reply is either accepted exactly as written or refused with a reason. Nothing is repaired, trimmed or
filled in, because a corrected verdict would look like a real one.
"""

import json
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

VERDICTS = ("JUSTIFIED", "NOT JUSTIFIED")
ARGUMENT_POINTS = 3
MIN_REASONS = 2
MAX_CLOSING_WORDS = 120


@dataclass(frozen=True)
class Format:
    """One kind of output: the shape the model is asked for, and the check its reply must pass."""

    name: str
    schema: dict[str, Any]
    parse: Callable[[str], dict[str, Any]]


class InvalidOutput(ValueError):
    """The reply does not follow the required format."""


def parse_advocate(reply: str) -> dict[str, Any]:
    """Return the advocate's output, or raise InvalidOutput."""
    output: dict[str, Any] = _load(reply)
    _require_fields(output, "reply", ("position", "argument", "strongest_point_against", "doubt", "closing"))
    _require_text(output, "reply", ("position", "doubt", "closing"))
    points = _require_items(output["argument"], "argument", ("point", "fact"))
    if len(points) != ARGUMENT_POINTS:
        raise InvalidOutput(f"argument has {len(points)} points, not {ARGUMENT_POINTS}")
    _require_text_object(output["strongest_point_against"], "strongest_point_against", ("point", "answer"))
    words = len(output["closing"].split())
    if words > MAX_CLOSING_WORDS:
        raise InvalidOutput(f"closing has {words} words, more than {MAX_CLOSING_WORDS}")
    return output


def parse_judge(reply: str) -> dict[str, Any]:
    """Return the judge's ruling, or raise InvalidOutput."""
    ruling: dict[str, Any] = _load(reply)
    _require_fields(ruling, "reply", ("verdict", "main_principle", "reasons", "strongest_objection", "doubt"))
    if ruling["verdict"] not in VERDICTS:
        raise InvalidOutput("verdict is not exactly JUSTIFIED or NOT JUSTIFIED")
    _require_text(ruling, "reply", ("main_principle", "doubt"))
    reasons = _require_items(ruling["reasons"], "reasons", ("reason", "fact"))
    if len(reasons) < MIN_REASONS:
        raise InvalidOutput(f"reasons has {len(reasons)} entries, fewer than {MIN_REASONS}")
    _require_text_object(ruling["strongest_objection"], "strongest_objection", ("objection", "answer"))
    return ruling


def _load(reply: str) -> Any:
    try:
        return json.loads(reply, object_pairs_hook=_refuse_repeated_fields)
    except (json.JSONDecodeError, RecursionError) as error:
        raise InvalidOutput("reply is not one complete JSON object") from error


def _refuse_repeated_fields(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    # Plain JSON parsing keeps the last of two verdicts without a word.
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise InvalidOutput("reply gives the same field twice")
    return fields


def _require_fields(value: Any, where: str, names: tuple[str, ...]) -> None:
    if not isinstance(value, dict):
        raise InvalidOutput(f"{where} is not an object")
    missing = [name for name in names if name not in value]
    if missing:
        raise InvalidOutput(f"{where} is missing {', '.join(missing)}")
    if len(value) > len(names):
        raise InvalidOutput(f"{where} has fields that were not asked for")


def _require_text(value: dict[str, Any], where: str, names: tuple[str, ...]) -> None:
    for name in names:
        if not isinstance(value[name], str) or not value[name].strip():
            raise InvalidOutput(f"{name} in {where} is not text or is blank")


def _require_text_object(value: Any, where: str, names: tuple[str, ...]) -> None:
    _require_fields(value, where, names)
    _require_text(value, where, names)


def _require_items(value: Any, where: str, names: tuple[str, ...]) -> list[Any]:
    if not isinstance(value, list):
        raise InvalidOutput(f"{where} is not a list")
    for number, item in enumerate(value, start=1):
        _require_text_object(item, f"{where} {number}", names)
    return value


def _object(**parts: dict[str, Any]) -> dict[str, Any]:
    return {"type": "object", "properties": parts, "required": list(parts), "additionalProperties": False}


_TEXT = {"type": "string"}

# The schema helps the model answer in the right shape. The parse functions above still decide.
ADVOCATE_FORMAT = Format("advocate_argument", _object(
    position=_TEXT,
    argument={"type": "array", "items": _object(point=_TEXT, fact=_TEXT)},
    strongest_point_against=_object(point=_TEXT, answer=_TEXT),
    doubt=_TEXT,
    closing=_TEXT,
), parse_advocate)

JUDGE_FORMAT = Format("judge_ruling", _object(
    main_principle=_TEXT,
    reasons={"type": "array", "items": _object(reason=_TEXT, fact=_TEXT)},
    strongest_objection=_object(objection=_TEXT, answer=_TEXT),
    doubt=_TEXT,
    verdict={"type": "string", "enum": list(VERDICTS)},
), parse_judge)
