"""Tests for the run command: it runs either version (SPEC.md section 3.7). Nothing is spent."""

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tests.fakes import FakeProvider
from tribunal import __main__ as command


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

    def models_used(self):
        return {request.model for request in self.provider.requests}

    def test_the_version_decides_the_models_and_is_saved(self):
        self.assertEqual(self.run_with("--version", "one")["version"], "one")
        self.assertEqual(self.models_used(), {"anthropic/claude-haiku-5.5"})
        self.assertEqual(self.run_with("--version", "seven")["version"], "seven")
        self.assertEqual(len(self.models_used()), 7)

    def test_a_missing_or_unknown_version_is_refused_before_any_call(self):
        for arguments in ((), ("--version", "three")):
            with self.assertRaises(SystemExit):
                self.run_with(*arguments)
            self.assertEqual(self.provider.requests, [])

    def test_a_saved_run_is_never_overwritten(self):
        with tempfile.NamedTemporaryFile() as file, self.assertRaises(SystemExit):
            command.main([file.name, "--version", "one"])


if __name__ == "__main__":
    unittest.main()
