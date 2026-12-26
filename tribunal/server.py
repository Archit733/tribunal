"""Starts the web app with real models: python3 -m tribunal.server"""

import os

import uvicorn
from fastapi import FastAPI

from tribunal.environment import read_secret
from tribunal.openrouter import OpenRouter
from tribunal.service import Tribunal
from tribunal.settings import FINAL_JUDGE_MODEL, PRICES, Settings
from tribunal.store import Store
from tribunal.web import create_app


def chosen_settings() -> Settings:
    """Checked at the start: a wrong name would otherwise fail only after the advocates were paid for."""
    model = os.environ.get("JUDGE_MODEL") or FINAL_JUDGE_MODEL
    if model not in PRICES:
        raise SystemExit(f"JUDGE_MODEL must be one of: {', '.join(PRICES)}")
    return Settings(judge_model=model)


def build() -> FastAPI:
    settings = chosen_settings()
    store = Store(read_secret("DATABASE_URL"))
    store.create_tables()
    provider = OpenRouter(read_secret("OPENROUTER_API_KEY"))
    return create_app(Tribunal(store, provider, settings, read_secret("ACCESS_CODE")))


def main() -> None:
    host, port = os.environ.get("HOST", "127.0.0.1"), int(os.environ.get("PORT", "8000"))
    # No access log: a run's address is its only lock, and the log would keep every one.
    uvicorn.run(build(), host=host, port=port, access_log=False)


if __name__ == "__main__":
    main()
