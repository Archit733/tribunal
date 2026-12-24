"""The seven roles and the case files behind them."""

from dataclasses import dataclass
from pathlib import Path

CASE = Path(__file__).parent.parent / "case"


@dataclass(frozen=True)
class Role:
    id: str
    name: str
    side: str  # the side an advocate argues, or the basis a judge rules on

    def profile(self) -> str:
        return (CASE / "profiles" / f"{self.id}.md").read_text(encoding="utf-8")


ADVOCATES = (
    Role("jon_snow", "Jon Snow", "Defence"),
    Role("tyrion_lannister", "Tyrion Lannister", "Defence"),
    Role("daenerys_targaryen", "Daenerys Targaryen", "Prosecution"),
    Role("grey_worm", "Grey Worm", "Prosecution"),
)

JUDGES = (
    Role("judge_a", "Judge A", "Duty and right"),
    Role("judge_b", "Judge B", "Harm and liberty"),
    Role("judge_c", "Judge C", "Power and responsibility"),
)


def official_sheet() -> str:
    return (CASE / "charge_sheet.md").read_text(encoding="utf-8")
