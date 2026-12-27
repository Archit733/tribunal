"""Starting a run: the code, the sheet and the limits come before any spending (SPEC.md 3.1, 6, 7; S1, S8)."""

import http.client
import threading
import unittest
from dataclasses import replace

from tests.browser import CODE, Page, WebTest
from tests.fakes import FakeProvider
from tribunal.roles import official_sheet
from tribunal.service import CodeGuard, Refused


class Starting(WebTest):
    def refused(self, page, words):
        self.assertIn(page.status, (400, 403, 413, 429))
        self.assertIn(words, page.text)
        self.tribunal.wait()
        self.assertEqual(self.provider.requests, [])

    def test_the_form_opens_with_the_official_sheet(self):
        text = self.visitor.get("/new").text
        self.assertIn(" ".join(official_sheet().split()), text)

    def test_the_right_code_and_sheet_start_a_run_of_seven_calls(self):
        self.finished_run()
        self.assertEqual(len(self.provider.requests), 7)
        self.assertTrue(all(official_sheet().strip() in r.messages[-1]["content"] for r in self.provider.requests))

    def test_a_wrong_or_missing_code_is_refused(self):
        self.refused(self.start(code="wrong"), "access code")
        self.refused(self.start(code=""), "access code")
        self.refused(self.visitor.post("/runs", sheet=official_sheet(), version="one"), "access code")

    def test_a_refused_sheet_keeps_the_users_text_but_not_the_code(self):
        page = self.start("my <b>edited</b> text")
        self.assertIn("my &lt;b&gt;edited&lt;/b&gt; text", page.body)
        self.assertNotIn(CODE, page.body)

    def test_each_required_part_of_the_sheet_must_be_there(self):
        for part in ("Case ID", "Defendant", "Question", "Allowed verdicts"):
            with self.subTest(part):
                self.refused(self.start(official_sheet().replace(f"**{part}:**", "**Other:**")), part)
        for part in ("Agreed factual record", "Open questions", "Rules for using evidence"):
            with self.subTest(part):
                self.refused(self.start(official_sheet().replace(f"## {part}", "## Other")), part)

    def test_an_empty_part_counts_as_missing(self):
        before, rest = official_sheet().split("## Open questions")
        after = rest.split("## Note to the judges")[1]
        self.refused(self.start(f"{before}## Open questions\n\n## Note to the judges{after}"), "Open questions")
        self.refused(self.start(official_sheet().replace("TRB-JS-001", "")), "Case ID")

    def test_the_length_limit_is_12000_characters(self):
        room = 12_000 - len(official_sheet())
        self.refused(self.start(official_sheet() + "x" * (room + 1)), "12,000")
        self.assertEqual(self.start(official_sheet() + "x" * room).status, 303)

    def test_a_huge_request_is_refused_unread(self):
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        self.addCleanup(connection.close)
        connection.putrequest("POST", "/runs")
        connection.putheader("Content-Length", "300000")
        connection.endheaders()  # The body is never sent, so an answer proves nobody waited for it.
        self.refused(Page(connection.getresponse()), "too large")

    def test_text_the_database_cannot_hold_is_refused(self):
        self.refused(self.start(official_sheet() + "\x00"), "character")

    def test_only_an_edited_sheet_is_labelled(self):
        self.assertNotIn("Edited charge sheet", self.visitor.get(self.finished_run()).text)
        # Browsers send forms with their own line endings. That is not an edit.
        same = self.finished_run(sheet=official_sheet().replace("\n", "\r\n"))
        self.assertNotIn("Edited charge sheet", self.visitor.get(same).text)
        edited = self.finished_run(sheet=official_sheet().replace("no trial", "a trial"))
        self.assertIn("Edited charge sheet", self.visitor.get(edited).text)
        self.assertIn("Edited charge sheet", self.decide(edited).text)
        self.assertIn("Edited charge sheet", self.visitor.get(f"{edited}/cost").text)


class DailyLimit(WebTest):
    settings = replace(WebTest.settings, runs_per_day=2)

    def test_runs_over_the_daily_limit_make_no_calls(self):
        self.finished_run()
        self.finished_run()
        page = self.start()
        self.tribunal.wait()
        self.assertEqual(page.status, 429)
        self.assertIn("today", page.text)
        self.assertEqual(len(self.provider.requests), 14)

    def test_starts_at_the_same_moment_cannot_pass_the_limit(self):
        results = []

        def start():
            try:
                results.append(self.tribunal.start(CODE, official_sheet(), "one"))
            except Refused:
                results.append(None)

        threads = [threading.Thread(target=start) for _ in range(8)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        self.tribunal.wait()
        self.assertEqual(len([run for run in results if run]), 2)
        self.assertEqual(len(self.provider.requests), 14)


class TotalLimit(WebTest):
    settings = replace(WebTest.settings, total_cost_limit=1.0)

    def test_a_run_that_could_pass_the_total_is_refused(self):
        self.finished_run(FakeProvider(cost=0.05))  # 0.35 spent, and 0.40 more still fits
        self.finished_run()
        page = self.start()  # 0.70 spent, so 0.40 more does not
        self.assertEqual(page.status, 429)
        self.assertIn("total", page.text)


class WrongCodes(unittest.TestCase):
    def test_repeated_wrong_codes_are_slowed(self):
        now = [0.0]
        guard = CodeGuard("right", clock=lambda: now[0])
        for _ in range(CodeGuard.TRIES):
            with self.assertRaisesRegex(Refused, "not right"):
                guard.check("wrong")
        with self.assertRaisesRegex(Refused, "Too many"):
            guard.check("right")
        now[0] += CodeGuard.PAUSE + 1
        guard.check("right")

    def test_letters_outside_english_are_only_wrong(self):
        with self.assertRaisesRegex(Refused, "not right"):
            CodeGuard("right").check("é")


if __name__ == "__main__":
    unittest.main()
