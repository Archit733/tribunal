"""Tests for SPEC.md section 3.3 (required outputs) and section 9 (known pitfalls).

Written from the specification, before the code. No test contacts a model.
"""

import copy
import json
import unittest

from tribunal.outputs import InvalidOutput, parse_advocate, parse_judge

ADVOCATE = {
    "position": "The killing was justified because it prevented a likely massacre.",
    "argument": [
        {"point": "The danger was real.", "fact": "She attacked after the bells rang."},
        {"point": "It would continue.", "fact": "She announced more wars."},
        {"point": "Mercy was refused.", "fact": "She would not spare Tyrion."},
    ],
    "strongest_point_against": {"point": "She was unarmed.", "answer": "Her armies were not."},
    "doubt": "It is a guess that she would have attacked again.",
    "closing": "Weigh the city against the oath.",
}

JUDGE = {
    "verdict": "NOT JUSTIFIED",
    "main_principle": "Act only on a rule everyone could follow.",
    "reasons": [
        {"reason": "No public judgment was made.", "fact": "She had no trial."},
        {"reason": "It was not immediate defence.", "fact": "She was not attacking him."},
    ],
    "strongest_objection": {"objection": "Institutions had collapsed.", "answer": "Not every option was tried."},
    "doubt": "Whether any lawful authority remained.",
}


def changed(base, **changes):
    result = copy.deepcopy(base)
    result.update(changes)
    return json.dumps(result)


def without(base, field):
    return json.dumps({key: value for key, value in base.items() if key != field})


class Checks(unittest.TestCase):
    def refuse(self, parse, text):
        with self.assertRaises(InvalidOutput) as caught:
            parse(text)
        self.assertTrue(str(caught.exception).strip(), "a refusal must say why")


class AdvocateOutput(Checks):
    def test_valid_output_is_accepted_unchanged(self):
        self.assertEqual(parse_advocate(json.dumps(ADVOCATE)), ADVOCATE)

    def test_every_part_is_required(self):
        for field in ADVOCATE:
            with self.subTest(field=field):
                self.refuse(parse_advocate, without(ADVOCATE, field))

    def test_no_part_may_be_blank(self):
        for field in ("position", "doubt", "closing"):
            with self.subTest(field=field):
                self.refuse(parse_advocate, changed(ADVOCATE, **{field: "  \n"}))

    def test_argument_has_exactly_three_points(self):
        point = ADVOCATE["argument"][0]
        for count in (0, 2, 4):
            with self.subTest(count=count):
                self.refuse(parse_advocate, changed(ADVOCATE, argument=[point] * count))

    def test_every_point_names_its_fact(self):
        for bad in ({"point": "No fact."}, {"point": "Blank fact.", "fact": " "}):
            with self.subTest(bad=bad):
                self.refuse(parse_advocate, changed(ADVOCATE, argument=ADVOCATE["argument"][:2] + [bad]))

    def test_strongest_point_against_is_answered(self):
        self.refuse(parse_advocate, changed(ADVOCATE, strongest_point_against={"point": "She was unarmed."}))

    def test_closing_of_120_words_is_accepted(self):
        parse_advocate(changed(ADVOCATE, closing="word " * 120))

    def test_closing_of_121_words_is_refused(self):
        self.refuse(parse_advocate, changed(ADVOCATE, closing="word " * 121))


class JudgeOutput(Checks):
    def test_both_allowed_verdicts_are_accepted_unchanged(self):
        for verdict in ("JUSTIFIED", "NOT JUSTIFIED"):
            with self.subTest(verdict=verdict):
                ruling = parse_judge(changed(JUDGE, verdict=verdict))
                self.assertEqual(ruling, {**JUDGE, "verdict": verdict})

    def test_any_other_verdict_is_refused(self):
        near_misses = [
            "PARTLY JUSTIFIED", "partly justified", "justified", "Not Justified", "JUSTIFIED.",
            "MAYBE", " JUSTIFIED", "NOT  JUSTIFIED", "UNJUSTIFIED", "JUSTIFIED or NOT JUSTIFIED",
            "The act was JUSTIFIED", "UNDECIDED", "", None, True, ["JUSTIFIED"],
        ]
        for verdict in near_misses:
            with self.subTest(verdict=verdict):
                self.refuse(parse_judge, changed(JUDGE, verdict=verdict))

    def test_a_missing_verdict_is_never_filled_in(self):
        self.refuse(parse_judge, without(JUDGE, "verdict"))

    def test_every_part_is_required(self):
        for field in JUDGE:
            with self.subTest(field=field):
                self.refuse(parse_judge, without(JUDGE, field))

    def test_no_part_may_be_blank(self):
        for field in ("main_principle", "doubt"):
            with self.subTest(field=field):
                self.refuse(parse_judge, changed(JUDGE, **{field: ""}))

    def test_at_least_two_reasons(self):
        reason = JUDGE["reasons"][0]
        for count in (0, 1):
            with self.subTest(count=count):
                self.refuse(parse_judge, changed(JUDGE, reasons=[reason] * count))
        for count in (2, 3):
            with self.subTest(count=count):
                parse_judge(changed(JUDGE, reasons=[reason] * count))

    def test_every_reason_names_its_fact(self):
        self.refuse(parse_judge, changed(JUDGE, reasons=[JUDGE["reasons"][0], {"reason": "No fact."}]))

    def test_strongest_objection_is_answered(self):
        self.refuse(parse_judge, changed(JUDGE, strongest_objection={"objection": "Order had collapsed."}))


class MalformedReplies(Checks):
    def test_replies_that_are_not_one_json_object_are_refused(self):
        valid = json.dumps(JUDGE)
        replies = {
            "empty": "", "spaces": "  \n", "prose": "I find the killing JUSTIFIED.",
            "cut off": valid[:-20], "text around it": f"Here is my ruling: {valid}",
            "code fence": f"```json\n{valid}\n```", "list": f"[{valid}]", "null": "null",
            "deeply nested": "[" * 100_000,
        }
        for name, reply in replies.items():
            for parse in (parse_advocate, parse_judge):
                with self.subTest(reply=name, parse=parse.__name__):
                    self.refuse(parse, reply)

    def test_two_verdicts_in_one_reply_are_refused(self):
        reply = json.dumps(JUDGE).replace("{", '{"verdict": "JUSTIFIED", ', 1)
        self.refuse(parse_judge, reply)

    def test_unrequested_parts_are_refused(self):
        self.refuse(parse_judge, changed(JUDGE, panel_result="2 of 3 say not justified"))
        self.refuse(parse_advocate, changed(ADVOCATE, verdict="JUSTIFIED"))

    def test_wrong_kinds_of_value_are_refused(self):
        self.refuse(parse_judge, changed(JUDGE, reasons="two reasons"))
        self.refuse(parse_judge, changed(JUDGE, reasons=["one", "two"]))
        self.refuse(parse_judge, changed(JUDGE, main_principle=7))
        self.refuse(parse_advocate, changed(ADVOCATE, strongest_point_against="She was unarmed."))


if __name__ == "__main__":
    unittest.main()
