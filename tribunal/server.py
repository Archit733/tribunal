"""Starts the web app with real models: python3 -m tribunal.server"""

import os

import uvicorn
from fastapi import FastAPI

from tribunal.environment import read_secret
from tribunal.openrouter import OpenRouter
from tribunal.service import Tribunal
from tribunal.settings import Settings
from tribunal.store import Store
from tribunal.web import create_app


def build() -> FastAPI:
    store = Store(read_secret("DATABASE_URL"))
    store.create_tables()
    provider = OpenRouter(read_secret("OPENROUTER_API_KEY"))
    return create_app(Tribunal(store, provider, Settings(), read_secret("ACCESS_CODE")))


def main() -> None:
    host, port = os.environ.get("HOST", "127.0.0.1"), int(os.environ.get("PORT", "8000"))
    # No access log: a run's address is its only lock, and the log would keep every one.
    uvicorn.run(build(), host=host, port=port, access_log=False)


if __name__ == "__main__":
    main()
