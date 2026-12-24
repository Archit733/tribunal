"""A stand-in for the model provider. It never uses the network and costs nothing."""

import json
import threading

from tribunal.client import Reply
from tribunal.roles import ADVOCATES


def advocate_reply(mark: str) -> str:
    point = {"point": f"point {mark}", "fact": "a fact"}
    return json.dumps({
        "position": f"position {mark}", "argument": [point] * 3,
        "strongest_point_against": {"point": "p", "answer": "a"}, "doubt": "d", "closing": "c",
    })


def judge_reply(mark: str, verdict: str = "JUSTIFIED") -> str:
    reason = {"reason": f"reason {mark}", "fact": "a fact"}
    return json.dumps({
        "verdict": verdict, "main_principle": f"principle {mark}", "reasons": [reason] * 2,
        "strongest_objection": {"objection": "o", "answer": "a"}, "doubt": "d",
    })


class FakeProvider:
    """Answers each role correctly unless told otherwise.

    `script` maps a role id to its replies in order. An exception in the list is raised.
    """

    def __init__(self, script=None, cost=0.001):
        self.script = {role: list(replies) for role, replies in (script or {}).items()}
        self.cost = cost
        self.requests = []
        self._lock = threading.Lock()

    def __call__(self, request):
        with self._lock:
            self.requests.append(request)
            planned = self.script.get(request.role_id)
            answer = planned.pop(0) if planned else self._good(request.role_id)
        if isinstance(answer, Exception):
            raise answer
        return Reply(text=answer, prompt_tokens=100, completion_tokens=50, cost=self.cost)

    @staticmethod
    def _good(role_id):
        mark = f"MARK-{role_id}"
        return advocate_reply(mark) if role_id in {role.id for role in ADVOCATES} else judge_reply(mark)

    def sent_to(self, role_id):
        return [request for request in self.requests if request.role_id == role_id]
