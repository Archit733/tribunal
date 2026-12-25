"""Sends one request to OpenRouter. Only the model client uses it."""

import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from tribunal.client import ProviderError, Reply, Request

URL = "https://openrouter.ai/api/v1/chat/completions"
KEY_NAME = "OPENROUTER_API_KEY"


def read_key(env_file: Path) -> str:
    """Take the key from the environment, or else from a local file that Git ignores."""
    key = os.environ.get(KEY_NAME, "")
    if not key and env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            name, _, value = line.partition("=")
            if name.strip() == KEY_NAME:
                key = value
    key = key.strip().strip("\"'").strip()
    if not key:
        raise SystemExit(f"{KEY_NAME} is missing. Set it in the environment or in {env_file.name}.")
    return key


class OpenRouter:
    def __init__(self, key: str, url: str = URL) -> None:
        self._key = key
        self._url = url

    def __call__(self, request: Request) -> Reply:
        body = {
            "model": request.model,
            "messages": request.messages,
            "max_tokens": request.max_tokens,
            "response_format": {
                "type": "json_schema",
                "json_schema": {"name": request.format.name, "strict": True, "schema": request.format.schema},
            },
            "provider": {"require_parameters": True},
            "usage": {"include": True},
        }
        return _reply(self._send(json.dumps(body).encode(), request.timeout))

    def _send(self, body: bytes, timeout: float) -> bytes:
        headers = {"Authorization": f"Bearer {self._key}", "Content-Type": "application/json"}
        # S310 warns about addresses that others can choose. This one is set in code, never by a user.
        http_request = urllib.request.Request(self._url, body, headers)  # noqa: S310
        deadline = time.monotonic() + timeout
        try:
            with urllib.request.urlopen(http_request, timeout=timeout) as response:  # noqa: S310
                parts = []
                # OpenRouter sends blanks while a model works, so a limit on silence alone would never end.
                while part := response.read1(65536):
                    parts.append(part)
                    if time.monotonic() > deadline:
                        raise TimeoutError
                return b"".join(parts)
        except urllib.error.HTTPError as error:
            error.close()
            raise ProviderError(f"OpenRouter refused the call (status {error.code})") from None
        except urllib.error.URLError as error:
            if isinstance(error.reason, TimeoutError):
                raise TimeoutError from None
            raise ProviderError("OpenRouter could not be reached") from None


def _reply(raw: bytes) -> Reply:
    try:
        answer: Any = json.loads(raw)
        usage = answer.get("usage") or {}
        return Reply(
            text=answer["choices"][0]["message"]["content"] or "",
            prompt_tokens=usage.get("prompt_tokens", 0),
            completion_tokens=usage.get("completion_tokens", 0),
            cost=usage.get("cost"),
        )
    except (ValueError, KeyError, IndexError, TypeError, AttributeError):
        raise ProviderError("OpenRouter sent an answer that could not be read") from None
