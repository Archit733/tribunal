"""Starts the web app with real models: python3 -m tribunal.server"""

import os

import uvicorn
from fastapi import FastAPI

from tribunal.environment import read_secret
from tribunal.openrouter import OpenRouter
from tribunal.service import Tribunal
from tribunal.settings import FINAL_JUDGE_MODEL, Settings
from tribunal.store import Store
from tribunal.web import create_app


def build() -> FastAPI:
    store = Store(read_secret("DATABASE_URL"))
    store.create_tables()
    provider = OpenRouter(read_secret("OPENROUTER_API_KEY"))
    settings = Settings(judge_model=os.environ.get("JUDGE_MODEL") or FINAL_JUDGE_MODEL)
    return create_app(Tribunal(store, provider, settings, read_secret("ACCESS_CODE")))


if __name__ == "__main__":
    uvicorn.run(build(), host=os.environ.get("HOST", "127.0.0.1"), port=int(os.environ.get("PORT", "8000")))
