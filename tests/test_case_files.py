"""The charge sheet and profiles match the course's case asset pack word for word (SPEC.md section 5).

Each file was compared with the pack when it was extracted. These fingerprints catch any later edit.
"""

import hashlib
import unittest
from pathlib import Path

CASE = Path(__file__).parent.parent / "case"

FINGERPRINTS = {
    "charge_sheet.md": "3cdd37ca96ed3b2c1fafa82ecff49b3e7d5ea267fdba2374fb4a82073ffe3ef3",
    "profiles/daenerys_targaryen.md": "80268b0042f9022cb8e7aa1d5a493a5ddb4a37db779e8d3adb006d2fb8ac9490",
    "profiles/grey_worm.md": "137bcf39b8698d6a13fdf08a97b15514fed346ea872448ba04542b01786dfe98",
    "profiles/jon_snow.md": "099169a3ef1dca715ce48821518ba42f6e795cb133515032d436de60c7ad422e",
    "profiles/judge_a.md": "8878ea471483dad7326cb41fcf053e927864bbd9a9c30c26c3679c7e70709049",
    "profiles/judge_b.md": "2d33888fe32e0ba24a66aa1293e1b541dfea2a6faf5423710084fc5992b05294",
    "profiles/judge_c.md": "3e3b48d554ad1f8509999839b753a226a900a6f19c3ecb233e344a4c353f79f6",
    "profiles/tyrion_lannister.md": "ff71f14d97042d0cea603ffc7a0a6236faa548931212fd4ec31f5eaf109ca76a",
}


class CaseFiles(unittest.TestCase):
    def test_no_file_is_missing_or_added(self):
        found = {path.relative_to(CASE).as_posix() for path in CASE.rglob("*.md")}
        self.assertEqual(found, set(FINGERPRINTS))

    def test_no_file_has_changed(self):
        for name, expected in FINGERPRINTS.items():
            with self.subTest(file=name):
                self.assertEqual(hashlib.sha256((CASE / name).read_bytes()).hexdigest(), expected)


if __name__ == "__main__":
    unittest.main()
