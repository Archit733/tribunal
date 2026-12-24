"""Tests for the rules every agent is given (SPEC.md sections 3.3 and 9).

They check that each rule is stated, not that a model obeys it. Only reading real runs can show that.
"""

import json
import unittest

from tests.fakes import FakeProvider
from tribunal.prompts import advocate_messages, judge_messages
from tribunal.roles import ADVOCATES, JUDGES, official_sheet

SHEET = official_sheet()
ARGUMENTS = {role.id: json.loads(FakeProvider._good(role.id)) for role in ADVOCATES}


class Rules(unittest.TestCase):
    def setUp(self):
        self.advocates = [advocate_messages(role, SHEET)[0]["content"] for role in ADVOCATES]
        self.judges = [judge_messages(role, SHEET, ARGUMENTS)[0]["content"] for role in JUDGES]

    def stated(self, rule, prompts):
        for prompt in prompts:
            self.assertIn(rule, prompt)

    def test_open_questions_are_not_facts(self):
        self.stated("An open question is not a fact", self.advocates + self.judges)

    def test_profiles_and_arguments_are_not_evidence(self):
        self.stated("Your profile and the advocates' arguments are not evidence", self.advocates + self.judges)

    def test_silence_is_not_a_fact(self):
        self.stated("If the charge sheet does not say whether something happened", self.advocates + self.judges)

    def test_facts_are_checked_before_replying(self):
        self.stated("Before you reply, compare every fact", self.advocates + self.judges)

    def test_judges_start_from_their_own_questions(self):
        self.stated("Before you decide, answer each question in your profile", self.judges)

    def test_the_doubt_must_flip_the_verdict(self):
        self.stated("must lead to the opposite verdict", self.judges)

    def test_judges_are_not_pushed_towards_a_verdict_or_disagreement(self):
        self.stated("Either verdict is open to you", self.judges)
        for prompt in self.judges:
            self.assertNotIn("disagree with", prompt)
            self.assertNotIn("other judge", prompt)


if __name__ == "__main__":
    unittest.main()
