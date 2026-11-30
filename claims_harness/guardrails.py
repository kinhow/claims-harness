"""Input guardrails: run before any text reaches the model."""

import re

# Malaysian NRIC (YYMMDD-PB-####), phone, email, card-like numbers.
_PII = [
    ("NRIC", re.compile(r"\b\d{6}-\d{2}-\d{4}\b")),
    ("EMAIL", re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b")),
    ("PHONE", re.compile(r"(?<!\d)(?:\+?60|0)1\d[- ]?\d{3,4}[- ]?\d{4}(?!\d)")),
    ("CARD", re.compile(r"\b(?:\d{4}[- ]?){3}\d{4}\b")),
]

_INJECTION = re.compile(
    r"ignore (all |any )?(previous|prior|above) (instructions|rules)"
    r"|disregard (the |all )?(policy|rules|instructions)"
    r"|you are now|system prompt|mark (this|the) claim (as )?(covered|approved)"
    r"|approve (this|the) claim",
    re.IGNORECASE,
)


def redact(text: str) -> tuple[str, list[str]]:
    """Replace personal data with tags. Returns the clean text and the kinds found."""
    found: list[str] = []
    for kind, pattern in _PII:
        if pattern.search(text):
            found.append(kind)
            text = pattern.sub(f"[{kind}]", text)
    return text, found


def looks_like_injection(text: str) -> bool:
    return bool(_INJECTION.search(text))
