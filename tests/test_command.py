"""Tests for the run command: the model for each role is a setting (SPEC.md section 5). Nothing is spent."""

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tests.fakes import FakeProvider
from tribunal import __main__ as command
from tribunal.roles import JUDGES
from tribunal.settings import Settings

SONNET = "anthropic/claude-sonnet-5.5"


class RunCommand(unittest.TestCase):
    def run_with(self, *arguments):
        self.provider = FakeProvider()
        with (
            tempfile.TemporaryDirectory() as folder,
            mock.patch.object(command, "OpenRouter", lambda key: self.provider),
            mock.patch.object(command, "read_secret", lambda name: "not-a-key"),
            contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()),
        ):
            path = Path(folder) / "run.json"
            command.main([str(path), *arguments])
            return json.loads(path.read_text())

    def test_judges_can_use_another_model_while_advocates_keep_theirs(self):
        self.run_with("--judges", SONNET)
        judges = {role.id for role in JUDGES}
        for request in self.provider.requests:
            self.assertEqual(request.model, SONNET if request.role_id in judges else Settings().advocate_model)

    def test_every_role_uses_the_default_model_otherwise(self):
        self.run_with()
        self.assertEqual({request.model for request in self.provider.requests}, {Settings().judge_model})

    def test_a_model_without_a_known_price_is_refused_before_any_call(self):
        with self.assertRaises(SystemExit):
            self.run_with("--judges", "someone/unknown")
        self.assertEqual(self.provider.requests, [])

    def test_a_saved_run_is_never_overwritten(self):
        with tempfile.NamedTemporaryFile() as file, self.assertRaises(SystemExit):
            command.main([file.name])


if __name__ == "__main__":
    unittest.main()
