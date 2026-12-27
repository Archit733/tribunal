"""Try the web app for free: python3 -m tests.try_app

The replies are stand-ins, not real arguments. Everything is thrown away when you stop it with Ctrl+C
or close the terminal.
"""

import json
import random
import signal
import sys
import time

import uvicorn

from tests.database import database_url
from tests.fakes import FakeProvider, advocate_reply, judge_reply
from tribunal.examples import add_example
from tribunal.service import Tribunal
from tribunal.settings import Settings
from tribunal.store import Store
from tribunal.web import create_app

CODE = "try"


class Pretend(FakeProvider):
    """Takes a few seconds, like a real model. The first run has a failing Judge B, to show what that looks like."""

    def __call__(self, request):
        time.sleep(random.uniform(1, 4))
        return super().__call__(request)

    @staticmethod
    def _good(role_id):
        words = f"A stand-in sentence for {role_id}, about as long as one that a real model might write here."
        reply = judge_reply if role_id.startswith("judge") else advocate_reply
        return json.dumps({**json.loads(reply(words)), "doubt": words})


def main():
    # A closing terminal would otherwise end the app at once and leave its database running.
    signal.signal(signal.SIGHUP, lambda *_: sys.exit(0))
    store = Store(database_url())
    store.create_tables()
    add_example(store, "docs/runs/second-real-run.json")
    add_example(store, "docs/runs/fourth-real-run.json")
    provider = Pretend({"judge_b": ["not the agreed format", "still not"]})
    app = create_app(Tribunal(store, provider, Settings(), CODE))
    print(f"Open http://127.0.0.1:8000 and use the access code: {CODE}", flush=True)
    uvicorn.run(app, port=8000, log_level="warning")


if __name__ == "__main__":
    main()
