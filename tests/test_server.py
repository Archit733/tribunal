"""Starting the real server (SPEC.md section 7)."""

import unittest
from unittest import mock

from tribunal import server


class Server(unittest.TestCase):
    def test_addresses_of_runs_are_not_written_to_the_log(self):
        with mock.patch.object(server, "build"), mock.patch.object(server.uvicorn, "run") as run:
            server.main()
        self.assertIs(run.call_args.kwargs["access_log"], False)


if __name__ == "__main__":
    unittest.main()
