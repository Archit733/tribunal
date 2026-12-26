"""Starting the real server: wrong settings stop it before anyone can spend (SPEC.md sections 5 to 7)."""

import os
import unittest
from unittest import mock

from tribunal import server
from tribunal.settings import FINAL_JUDGE_MODEL


class Server(unittest.TestCase):
    def judge_model(self, name):
        with mock.patch.dict(os.environ, {"JUDGE_MODEL": name}):
            return server.chosen_settings().judge_model

    def test_the_judges_model_is_a_setting(self):
        self.assertEqual(self.judge_model(""), FINAL_JUDGE_MODEL)
        self.assertEqual(self.judge_model("anthropic/claude-haiku-5.5"), "anthropic/claude-haiku-5.5")

    def test_an_unknown_model_stops_the_server_at_once(self):
        with self.assertRaisesRegex(SystemExit, "JUDGE_MODEL"):
            self.judge_model("anthropic/no-such-model")

    def test_addresses_of_runs_are_not_written_to_the_log(self):
        with mock.patch.object(server, "build"), mock.patch.object(server.uvicorn, "run") as run:
            server.main()
        self.assertIs(run.call_args.kwargs["access_log"], False)


if __name__ == "__main__":
    unittest.main()
