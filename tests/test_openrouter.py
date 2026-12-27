"""Tests for the OpenRouter connection (SPEC.md sections 3.4, 5 and 6).

Written before the code. A small server on this computer stands in for OpenRouter.
"""

import json
import os
import socketserver
import tempfile
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock

from tribunal.client import Budget, CallFailed, ModelClient, ProviderError, Request
from tribunal.environment import read_secret
from tribunal.openrouter import OpenRouter
from tribunal.outputs import ADVOCATE_FORMAT, JUDGE_FORMAT
from tribunal.settings import Price, Settings

KEY = "sk-test-not-a-real-key"
HAIKU = "anthropic/claude-haiku-5.5"
GOOD = {
    "choices": [{"message": {"content": "the reply"}}],
    "usage": {"prompt_tokens": 12, "completion_tokens": 34, "cost": 0.0056},
}


class Stub(BaseHTTPRequestHandler):
    status, body, wait, drip = 200, b"", 0.0, 0.0
    seen = []

    def do_POST(self):
        sent = self.rfile.read(int(self.headers["Content-Length"]))
        Stub.seen.append((dict(self.headers), json.loads(sent)))
        try:
            time.sleep(Stub.wait)
            self.send_response(Stub.status)
            self.end_headers()
            for _ in range(20 if Stub.drip else 0):
                self.wfile.write(b" ")
                self.wfile.flush()
                time.sleep(Stub.drip)
            self.wfile.write(Stub.body)
        except OSError:
            pass  # the client hung up first, as the time limit tests intend

    def log_message(self, *args):
        pass


class Server(ThreadingHTTPServer):
    def server_bind(self):
        # The usual version also looks up this computer's name, which can take half a minute.
        socketserver.TCPServer.server_bind(self)
        self.server_name, self.server_port = self.server_address


class Connection(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = Server(("127.0.0.1", 0), Stub)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.url = f"http://127.0.0.1:{cls.server.server_port}/"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def ask(self, body=GOOD, status=200, wait=0.0, drip=0.0, timeout=5.0):
        Stub.seen = []
        Stub.status, Stub.wait, Stub.drip = status, wait, drip
        Stub.body = body if isinstance(body, bytes) else json.dumps(body).encode()
        messages = [{"role": "user", "content": "“King’s Landing”"}]
        request = Request("judge_a", "maker/model", messages, 77, timeout, JUDGE_FORMAT, Price(0.15e-6, 0.47e-6))
        return OpenRouter(KEY, self.url)(request)

    def test_sends_what_the_role_was_given(self):
        self.ask()
        headers, body = Stub.seen[0]
        self.assertEqual(headers["Authorization"], f"Bearer {KEY}")
        self.assertEqual((body["model"], body["max_tokens"]), ("maker/model", 77))
        self.assertEqual(body["messages"], [{"role": "user", "content": "“King’s Landing”"}])
        self.assertEqual(body["response_format"]["json_schema"]["schema"], JUDGE_FORMAT.schema)

    def test_no_host_may_charge_more_than_the_price_we_count_with(self):
        self.ask()
        provider = Stub.seen[0][1]["provider"]
        self.assertEqual(provider, {"require_parameters": True, "max_price": {"prompt": 0.15, "completion": 0.47}})

    def test_returns_text_tokens_and_cost(self):
        reply = self.ask()
        self.assertEqual((reply.text, reply.prompt_tokens, reply.completion_tokens, reply.cost),
                         ("the reply", 12, 34, 0.0056))

    def test_an_empty_answer_is_empty_text(self):
        self.assertEqual(self.ask({**GOOD, "choices": [{"message": {"content": None}}]}).text, "")

    def test_a_missing_cost_is_unknown_not_free(self):
        self.assertIsNone(self.ask({**GOOD, "usage": {"prompt_tokens": 1, "completion_tokens": 1}}).cost)

    def test_refusals_and_broken_answers_are_errors(self):
        for name, body, status in (
            ("no credit", {"error": {"message": KEY}}, 402), ("busy", b"", 429), ("server fault", b"", 500),
            ("error inside a success", {"error": {"code": 502, "message": KEY}}, 200),
            ("not JSON", b"<html>", 200), ("no choices", {"choices": []}, 200),
        ):
            with self.subTest(name), self.assertRaises(ProviderError) as caught:
                self.ask(body, status)
            self.assertNotIn(KEY, str(caught.exception))

    def test_status_is_named_so_the_cause_can_be_found(self):
        with self.assertRaises(ProviderError) as caught:
            self.ask(b"", 402)
        self.assertIn("402", str(caught.exception))

    def test_a_silent_server_times_out(self):
        with self.assertRaises(TimeoutError):
            self.ask(wait=1.0, timeout=0.2)

    def test_a_server_that_only_drips_also_times_out(self):
        with self.assertRaises(TimeoutError):
            self.ask(drip=0.05, timeout=0.3)

    def test_the_key_is_not_shown_when_the_connection_is_printed(self):
        self.assertNotIn(KEY, repr(OpenRouter(KEY)))

    def test_a_call_that_was_turned_away_costs_nothing(self):
        for status, free in ((402, True), (429, True), (503, True), (500, False), (504, False)):
            Stub.status, Stub.wait, Stub.drip, Stub.seen, Stub.body = status, 0, 0, [], b""
            log = []
            client = ModelClient(OpenRouter(KEY, self.url), Settings(), Budget(1.0), log.append)
            with self.subTest(status), self.assertRaises(CallFailed):
                client.call("judge_a", HAIKU, [{"role": "user", "content": "x"}], 1, JUDGE_FORMAT)
            self.assertEqual(log[0].cost == 0, free)

    def test_the_client_counts_an_unknown_cost_at_its_largest(self):
        Stub.status, Stub.wait, Stub.drip, Stub.seen = 200, 0, 0, []
        Stub.body = json.dumps({"choices": [{"message": {"content": "not a ruling"}}]}).encode()
        log = []
        client = ModelClient(OpenRouter(KEY, self.url), Settings(), Budget(1.0), log.append)
        with self.assertRaises(CallFailed):
            client.call("judge_a", HAIKU, [{"role": "user", "content": "x"}], 1, JUDGE_FORMAT)
        self.assertGreater(log[0].cost, 0)


class TheKey(unittest.TestCase):
    def read(self, text, environment=None):
        with tempfile.TemporaryDirectory() as folder, mock.patch.dict(os.environ, environment or {}, clear=True):
            path = Path(folder) / ".env"
            if text is not None:
                path.write_text(text)
            return read_secret("OPENROUTER_API_KEY", path)

    def test_spaces_and_quotes_around_the_key_are_ignored(self):
        for text in ("OPENROUTER_API_KEY=abc", "OPENROUTER_API_KEY= abc \n", 'X=1\nOPENROUTER_API_KEY="abc"\n'):
            with self.subTest(text):
                self.assertEqual(self.read(text), "abc")

    def test_the_environment_comes_first(self):
        self.assertEqual(self.read("OPENROUTER_API_KEY=file", {"OPENROUTER_API_KEY": "environment"}), "environment")

    def test_a_missing_key_is_a_clear_error(self):
        for text in (None, "", "OPENROUTER_API_KEY=\n"):
            with self.subTest(text), self.assertRaisesRegex(SystemExit, "OPENROUTER_API_KEY"):
                self.read(text)


class TheFormats(unittest.TestCase):
    def objects(self, schema):
        if schema["type"] == "object":
            yield schema
            for part in schema["properties"].values():
                yield from self.objects(part)
        elif schema["type"] == "array":
            yield from self.objects(schema["items"])

    def test_every_part_is_required_and_nothing_else_is_allowed(self):
        for output in (ADVOCATE_FORMAT, JUDGE_FORMAT):
            for part in self.objects(output.schema):
                self.assertEqual(part["required"], list(part["properties"]))
                self.assertIs(part["additionalProperties"], False)

    def test_the_judge_may_only_answer_with_an_allowed_verdict(self):
        self.assertEqual(JUDGE_FORMAT.schema["properties"]["verdict"]["enum"], ["JUSTIFIED", "NOT JUSTIFIED"])


if __name__ == "__main__":
    unittest.main()
