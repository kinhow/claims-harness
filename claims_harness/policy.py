"""A synthetic Malaysian-style private car policy, written for this demo.

Not any real insurer's wording. Real wordings (linked in README) follow the
same shape: insuring sections, endorsements, exclusions and conditions.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Clause:
    id: str
    kind: str  # "cover" | "endorsement" | "exclusion" | "condition"
    title: str
    text: str
    needs_endorsement: str | None = None
    lifted_by: str | None = None  # an endorsement that switches this exclusion off


CLAUSES: list[Clause] = [
    Clause("A1", "cover", "Accidental damage",
           "We pay for loss or damage to your car caused by an accident, such as a collision or overturning."),
    Clause("A2", "cover", "Fire, explosion and lightning",
           "We pay for loss or damage to your car caused by fire, explosion or lightning."),
    Clause("A3", "cover", "Theft",
           "We pay if your whole car is stolen and not recovered, or is damaged during theft or attempted theft."),
    Clause("A4", "cover", "Excess",
           "You pay the first RM 400 of every own-damage claim (the excess). It does not apply to fire or theft of the whole car."),
    Clause("B1", "cover", "Third party injury",
           "We cover your legal liability for death or bodily injury to other people caused by the use of your car."),
    Clause("B2", "cover", "Third party property",
           "We cover your legal liability for damage to other people's property caused by the use of your car, up to RM 3,000,000."),
    Clause("C1", "endorsement", "Windscreen",
           "We pay to repair or replace broken windscreen or window glass, up to the sum shown in the schedule, "
           "without affecting your no-claim discount. Only applies if the Windscreen endorsement (E-WS) is in your schedule.",
           needs_endorsement="E-WS"),
    Clause("D1", "endorsement", "Special perils (flood and natural disaster)",
           "We pay for loss or damage caused by flood, storm, landslide or other natural disaster. "
           "Only applies if the Special Perils endorsement (E-SP) is in your schedule.",
           needs_endorsement="E-SP"),
    Clause("D2", "endorsement", "E-hailing use",
           "Your car is covered while used for e-hailing (carrying paying passengers through an app). "
           "Only applies if the E-hailing endorsement (E-EH) is in your schedule.",
           needs_endorsement="E-EH"),
    Clause("EX1", "exclusion", "Alcohol and drugs",
           "We do not pay for any loss while the driver is under the influence of alcohol or drugs beyond the legal limit."),
    Clause("EX2", "exclusion", "Unlicensed driver",
           "We do not pay for any loss while the car is driven by a person who does not hold a valid driving licence."),
    Clause("EX3", "exclusion", "Racing",
           "We do not pay for any loss while the car is used for racing, rallies, pace-making or speed testing."),
    Clause("EX4", "exclusion", "Wear and tear",
           "We do not pay for wear and tear, rust, mechanical or electrical breakdown, or tyre damage unless the car is damaged at the same time."),
    Clause("EX5", "exclusion", "Use for hire or reward",
           "We do not pay for any loss while the car is used to carry passengers for payment, unless the E-hailing endorsement (E-EH) applies.",
           lifted_by="E-EH"),
    Clause("EX6", "exclusion", "Geographical area",
           "We do not pay for any loss outside West Malaysia, East Malaysia, Singapore and Brunei."),
    Clause("CO1", "condition", "Police report",
           "For accident or theft, you must make a police report within 24 hours of the incident."),
    Clause("CO2", "condition", "Tell us quickly",
           "You must tell us about any incident as soon as possible and within 7 days."),
    Clause("CO3", "condition", "No admission of liability",
           "You must not admit liability or offer payment to anyone without our written consent."),
    Clause("CO4", "condition", "Honest disclosure",
           "If you gave us false or incomplete information when buying or renewing the policy, we may refuse a claim."),
]

BY_ID: dict[str, Clause] = {c.id: c for c in CLAUSES}
ENDORSEMENTS = {"E-WS": "Windscreen", "E-SP": "Special perils (flood)", "E-EH": "E-hailing"}


def policy_text() -> str:
    """The whole policy as the model sees it: one clause per line, ID first."""
    return "\n".join(f"[{c.id}] ({c.kind}) {c.title}: {c.text}" for c in CLAUSES)
