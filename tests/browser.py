"""Runs the real web app on this computer and visits it as a browser would, with stand-in model replies."""

import http.client
import threading
import time
import unittest
import urllib.parse
from functools import cache
from html.parser import HTMLParser
from http.cookies import SimpleCookie

import psycopg
import uvicorn

from tests.database import database_url
from tests.fakes import FakeProvider
from tribunal.roles import official_sheet
from tribunal.service import Tribunal
from tribunal.settings import Settings
from tribunal.store import Store
from tribunal.web import create_app

CODE = "test-access-code"


class _Current:
    """The app that the shared server passes each request to."""

    app = None


@cache
def one_server():
    """Start one web server for all tests and return its port. Stopping one after each test is slow."""

    async def pass_on(scope, receive, send):
        await _Current.app(scope, receive, send)

    server = uvicorn.Server(uvicorn.Config(pass_on, port=0, log_level="critical", lifespan="off"))
    threading.Thread(target=server.run, daemon=True).start()
    while not server.started:
        time.sleep(0.005)
    return server.servers[0].sockets[0].getsockname()[1]


class Page:
    def __init__(self, response):
        self.status = response.status
        self.headers = response.headers
        self.body = response.read().decode()

    @property
    def text(self):
        parts = []
        parser = HTMLParser()
        parser.handle_data = parts.append
        parser.feed(self.body)
        return " ".join(" ".join(parts).split())


class Browser:
    """One visitor, with their own cookies. It does not follow redirects by itself."""

    def __init__(self, port, host="127.0.0.1"):
        self.port = port
        self.host = host
        self.cookies = {}

    def get(self, path):
        return self._send("GET", path)

    def post(self, path, **fields):
        return self._send("POST", path, urllib.parse.urlencode(fields))

    def _send(self, method, path, body=None):
        headers = {
            "Host": self.host, "Cookie": "; ".join(f"{name}={value}" for name, value in self.cookies.items()),
        }
        if body is not None:
            headers["Content-Type"] = "application/x-www-form-urlencoded"
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        try:
            connection.request(method, path, body, headers)
            page = Page(connection.getresponse())
        finally:
            connection.close()
        for line in page.headers.get_all("Set-Cookie") or []:
            for name, morsel in SimpleCookie(line).items():
                self.cookies[name] = morsel.value
        return page


class WebTest(unittest.TestCase):
    """Each test starts with an empty database. Set `settings` or call `serve` for anything special."""

    settings = Settings()

    def setUp(self):
        self.store = Store(database_url())
        with psycopg.connect(database_url()) as connection:
            connection.execute("DROP SCHEMA public CASCADE")
            connection.execute("CREATE SCHEMA public")
        self.store.create_tables()
        self.serve(FakeProvider())

    def serve(self, provider):
        self.provider = provider
        self.tribunal = Tribunal(self.store, provider, self.settings, CODE)
        self.addCleanup(self.tribunal.wait)
        self.port = one_server()
        _Current.app = create_app(self.tribunal)
        self.visitor = Browser(self.port)

    def start(self, sheet=None, code=CODE, version="one"):
        return self.visitor.post("/runs", code=code, sheet=sheet or official_sheet(), version=version)

    def finished_run(self, provider=None, sheet=None):
        if provider:
            self.serve(provider)
        page = self.start(sheet)
        self.assertEqual(page.status, 303, page.text)
        self.tribunal.wait()
        return page.headers["Location"]

    def decide(self, path, verdict="JUSTIFIED", reason="My own reason."):
        page = self.visitor.post(f"{path}/verdict", verdict=verdict, reason=reason)
        self.assertEqual(page.status, 303, page.text)
        return self.visitor.get(path)
