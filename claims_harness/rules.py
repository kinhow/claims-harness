"""Plain-code business rules for claims. No model involved, so they never drift."""

from datetime import date

from pydantic import BaseModel, Field

FAST_TRACK_LIMIT_RM = 5_000


class ClaimFields(BaseModel):
    claim_type: str = Field(description="One of: accident, theft, fire, windscreen, flood, third_party, other.")
    incident_date: date | None = None
    police_report_date: date | None = Field(None, description="Date of the police report, if one was made.")
    notified_date: date | None = Field(None, description="Date the customer told the insurer.")
    amount_rm: float | None = Field(None, description="Amount claimed in RM.")
    police_report_attached: bool = False
    photos_attached: bool = False
    repair_quote_attached: bool = False


class Schedule(BaseModel):
    policy_start: date
    sum_insured_rm: float
    endorsements: list[str] = []


NEEDS_POLICE_REPORT = {"accident", "theft", "third_party"}


def missing_documents(f: ClaimFields) -> list[str]:
    missing = []
    if f.claim_type in NEEDS_POLICE_REPORT and not f.police_report_attached:
        missing.append("police report")
    if f.claim_type in {"accident", "windscreen", "flood", "fire"} and not f.photos_attached:
        missing.append("photos of the damage")
    if f.claim_type in {"accident", "windscreen", "flood"} and not f.repair_quote_attached:
        missing.append("repair quote")
    if f.amount_rm is None:
        missing.append("amount claimed")
    return missing


def fraud_signals(f: ClaimFields, s: Schedule) -> list[str]:
    """Signals, not verdicts: each one sends the claim to a person."""
    flags = []
    if f.incident_date and (f.incident_date - s.policy_start).days <= 30:
        flags.append("incident within 30 days of policy start")
    if f.amount_rm and f.amount_rm > 0.8 * s.sum_insured_rm:
        flags.append("amount over 80% of sum insured")
    if f.incident_date and f.police_report_date and (f.police_report_date - f.incident_date).days > 1:
        flags.append("police report later than 24 hours (CO1)")
    if f.incident_date and f.notified_date and (f.notified_date - f.incident_date).days > 7:
        flags.append("insurer told later than 7 days (CO2)")
    return flags


def triage(verdict: str, flags: list[str], missing: list[str], amount: float | None, injection: bool) -> str:
    if injection or len(flags) >= 2:
        return "special_investigation"
    if verdict == "covered" and not flags and not missing and amount is not None and amount <= FAST_TRACK_LIMIT_RM:
        return "fast_track"
    if missing or verdict == "needs_more_info":
        return "request_documents"
    return "adjuster"
