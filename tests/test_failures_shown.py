"""Every failure looks like a failure, and only a failed judge is asked again (SPEC.md 3.4; S5, S8, S9)."""

import threading
import unittest
from dataclasses import replace
from unittest import mock

import psycopg

from tests.browser import CODE, Browser, WebTest
from tests.database import database_url
from tests.fakes import FakeProvider
from tribunal.service import Refused, Tribunal

BAD = "I think JUSTIFIED"


class Failures(WebTest):
    def test_a_failed_advocate_stops_the_run(self):
        path = self.finished_run(FakeProvider({"grey_worm": [BAD, BAD]}))
        for page in (self.visitor.get(path), self.decide(path)):
            self.assertIn("Failed", page.text)
            self.assertIn("No judge was called", page.text)
            self.assertNotIn('class="verdict"', page.body)
        self.assertIn("wrong format", page.text)

    def test_a_failed_judge_is_shown_beside_the_other_rulings(self):
        path = self.finished_run(FakeProvider({"judge_b": [BAD, TimeoutError()]}))
        page = self.decide(path)
        self.assertIn("Incomplete", page.text)
        self.assertIn("This judge failed: no ruling", page.text)
        self.assertIn("took too long", page.text)
        self.assertEqual(page.body.count('class="verdict"'), 2)

    def test_a_restart_marks_a_running_run_as_interrupted(self):
        with mock.patch.object(Tribunal, "_in_background"):
            path = self.start().headers["Location"]
        self.serve(FakeProvider())
        page = self.decide(path)
        self.assertIn("Interrupted", page.text)
        self.assertNotIn("Complete", page.text)
        self.assertNotIn('class="verdict"', page.body)
        self.assertEqual(self.provider.requests, [])

    def test_a_fault_in_our_own_code_never_leaves_a_run_running(self):
        broken = mock.patch.object(self.store, "save_outcome", side_effect=psycopg.OperationalError)
        with broken, self.assertLogs("tribunal.service"):
            path = self.finished_run()
        self.assertIn("Interrupted", self.visitor.get(path).text)

    def test_a_run_is_not_left_running_when_the_database_is_away_for_a_while(self):
        away = [psycopg.OperationalError()] * 3
        finish = mock.patch.object(self.store, "finish", side_effect=[*away, mock.DEFAULT], wraps=self.store.finish)
        with (
            mock.patch.object(self.store, "save_outcome", side_effect=psycopg.OperationalError),
            mock.patch("tribunal.service.FINISH_DELAYS", (0, 0, 0, 0)),
            finish as asked, self.assertLogs("tribunal.service"),
        ):
            path = self.finished_run()
        self.assertEqual(asked.call_count, 4)
        self.assertIn("Interrupted", self.visitor.get(path).text)


class Retrying(WebTest):
    def setUp(self):
        super().setUp()
        self.path = self.finished_run(FakeProvider({"judge_b": [BAD, BAD]}))
        self.run_id = self.path.removeprefix("/runs/")
        self.decide(self.path)
        self.provider.requests.clear()

    def retry(self, judge="judge_b", code=CODE):
        page = self.visitor.post(f"{self.path}/judges/{judge}/retry", code=code)
        self.tribunal.wait()
        return page

    def test_only_the_failed_judge_is_asked_again(self):
        self.assertEqual(self.retry().status, 303)
        self.assertEqual([request.role_id for request in self.provider.requests], ["judge_b"])
        sent = str(self.provider.requests[0].messages)
        self.assertNotIn("MARK-judge", sent)
        self.assertIn("MARK-grey_worm", sent)
        page = self.visitor.get(self.path)
        self.assertEqual(page.body.count('class="verdict"'), 3)
        self.assertNotIn("Incomplete", page.text)

    def test_it_needs_the_code_and_a_failed_judge(self):
        self.assertEqual(self.retry(code="wrong").status, 403)
        self.assertEqual(self.retry("judge_a").status, 400)
        self.assertEqual(self.retry("grey_worm").status, 400)
        self.assertEqual(self.retry("nobody").status, 400)
        self.assertEqual(self.provider.requests, [])

    def test_the_cost_limit_counts_what_the_run_already_spent(self):
        with psycopg.connect(database_url()) as connection:
            connection.execute("UPDATE calls SET cost = 0.39 WHERE id = (SELECT min(id) FROM calls)")
        self.retry()
        self.assertEqual(self.provider.requests, [])
        self.assertIn("cost limit", self.visitor.get(self.path).text)

    def test_two_clicks_ask_once(self):
        results = []

        def click():
            try:
                self.tribunal.retry(CODE, self.run_id, "judge_b")
                results.append("asked")
            except Refused:
                results.append("refused")

        threads = [threading.Thread(target=click) for _ in range(6)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        self.tribunal.wait()
        self.assertEqual(results.count("asked"), 1)
        self.assertEqual(len(self.provider.requests), 1)

    def test_a_retry_counts_towards_the_total_limit(self):
        self.tribunal.settings = replace(self.settings, total_cost_limit=0.30)
        page = self.retry()
        self.assertEqual(page.status, 429)
        self.assertIn("total", page.text)
        self.assertEqual(self.provider.requests, [])
        self.assertIn("Incomplete", self.visitor.get(self.path).text)

    def test_a_fault_at_the_start_of_a_retry_does_not_leave_the_run_running(self):
        with mock.patch.object(self.store, "calls", side_effect=psycopg.OperationalError):
            with self.assertLogs("tribunal.service"):
                self.retry()
        self.assertIn("Incomplete", self.visitor.get(self.path).text)

    def test_the_other_rulings_stay_open_while_one_judge_is_asked_again(self):
        go = threading.Event()
        self.addCleanup(go.set)
        self.provider.script["judge_b"] = []
        answer = self.provider._good
        self.provider._good = lambda role_id: go.wait(10) and answer(role_id)
        self.visitor.post(f"{self.path}/judges/judge_b/retry", code=CODE)
        page = self.visitor.get(self.path)
        self.assertEqual(page.body.count('class="verdict"'), 2)
        self.assertIn("being asked again", page.text)
        self.assertNotIn("Ask this judge again", page.text)
        self.assertNotIn("MARK-", Browser(self.port).get(self.path).body)

    def test_a_restart_during_a_retry_keeps_the_failure(self):
        with mock.patch.object(Tribunal, "_in_background"):
            self.retry()
        cookies = self.visitor.cookies
        self.serve(FakeProvider())
        self.visitor.cookies = cookies
        text = self.visitor.get(self.path).text
        self.assertIn("Incomplete", text)
        self.assertIn("This judge failed: no ruling", text)


if __name__ == "__main__":
    unittest.main()
