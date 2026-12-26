"""Checks that a charge sheet is in the agreed format, before anything is spent (SPEC.md section 3.1)."""

import re

from tribunal.roles import official_sheet

FIELDS = (
    "Case ID", "Source", "Defendant", "Deceased", "What happened", "Question", "Allowed verdicts", "Type of judgment",
)
SECTIONS = ("Agreed factual record", "Open questions", "Rules for using evidence")


class InvalidSheet(ValueError):
    """The message says what to change and is safe to show."""


def prepare_sheet(text: str, max_characters: int) -> tuple[str, bool]:
    """Return the sheet to use and whether it was edited, or raise InvalidSheet."""
    text = text.replace("\r\n", "\n")
    if text.strip() == official_sheet().strip():
        return official_sheet(), False
    if len(text) > max_characters:
        raise InvalidSheet(f"The charge sheet has {len(text):,} characters. The limit is {max_characters:,}.")
    if "\0" in text:
        raise InvalidSheet("The charge sheet holds a character that cannot be saved. Paste it again as plain text.")
    missing = [name for name in FIELDS if not re.search(rf"^- \*\*{name}:\*\*[ \t]*\S", text, re.M)]
    missing += [name for name in SECTIONS if not re.search(rf"^## {name}[ \t]*\n\s*(?!#)\S", text, re.M)]
    if missing:
        raise InvalidSheet(f"These parts of the charge sheet are missing or empty: {', '.join(missing)}.")
    return text, True
