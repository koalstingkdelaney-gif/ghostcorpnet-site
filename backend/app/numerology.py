"""Symbolic numerology guidance for GhostCorp.

This module is advisory only. It never authorizes, blocks, delays, or executes
business operations. Keep personal birth details out of public repository data.
"""
from datetime import date as Date

CORPORATE_NAME = "GhostCorp"
PLANNED_FOUNDING_DATE = "2027-01-14"
PYTHAGOREAN = {
    letter: value
    for value, letters in enumerate(
        ("", "AJS", "BKT", "CLU", "DMV", "ENW", "FOX", "GPY", "HQZ", "IR"),
        start=0,
    )
    for letter in letters
}
MASTER_NUMBERS = {11, 22, 33}

THEMES = {
    1: ("Leadership and beginnings", "Set priorities, make a clear decision, or start a well-scoped initiative."),
    2: ("Cooperation and listening", "Review partnerships, resolve dependencies, and improve coordination."),
    3: ("Creation and communication", "Develop product concepts, improve UX, publish useful content, and explain value."),
    4: ("Foundations and reliability", "Improve security, documentation, testing, infrastructure, and operational reliability."),
    5: ("Experimentation and expansion", "Run bounded experiments, research new markets, and test integrations safely."),
    6: ("Service and responsibility", "Improve customer support, accessibility, quality, and fulfillment."),
    7: ("Research and understanding", "Investigate customer problems, validate evidence, and improve technical knowledge."),
    8: ("Commercial and financial review", "Review verified revenue, costs, pricing, unit economics, and business performance."),
    9: ("Completion and reflection", "Close finished work, review outcomes, resolve technical debt, and document lessons."),
}


def reduce_number(value: int, preserve_master: bool = True) -> int:
    """Reduce a positive integer using digit sums, preserving 11/22/33."""
    if value < 0:
        raise ValueError("value must be non-negative")
    while value > 9 and not (preserve_master and value in MASTER_NUMBERS):
        value = sum(int(digit) for digit in str(value))
    return value


def name_number(name: str) -> int:
    total = sum(PYTHAGOREAN.get(char.upper(), 0) for char in name if char.isalpha())
    if total == 0:
        raise ValueError("name must contain at least one letter")
    return reduce_number(total)


def date_number(value: str | Date) -> int:
    parsed = Date.fromisoformat(value) if isinstance(value, str) else value
    return reduce_number(sum(int(digit) for digit in parsed.strftime("%Y%m%d")), preserve_master=False)


def corporate_profile() -> dict:
    founding = Date.fromisoformat(PLANNED_FOUNDING_DATE)
    return {
        "name": CORPORATE_NAME,
        "name_number": name_number(CORPORATE_NAME),
        "planned_founding_date": PLANNED_FOUNDING_DATE,
        "founding_date_number": date_number(founding),
        "founding_day_number": reduce_number(founding.day),
        "founding_year_number": reduce_number(founding.year),
        "status": "planned",
        "system": "Pythagorean",
        "disclaimer": "Numerology is symbolic reflection, not a scientifically validated predictor of business outcomes.",
    }


def daily_guidance(value: str | Date) -> dict:
    parsed = Date.fromisoformat(value) if isinstance(value, str) else value
    number = date_number(parsed)
    theme, recommendation = THEMES[number]
    return {
        "date": parsed.isoformat(),
        "daily_number": number,
        "theme": theme,
        "recommendation": recommendation,
        "is_advisory_only": True,
        "operating_rule": (
            "Never pause safety, security, customer commitments, legal duties, "
            "incident response, or a verified valuable opportunity because of numerology."
        ),
        "decision_priority": [
            "safety, law, security, and customer obligations",
            "verified financial evidence and available resources",
            "business goals, deadlines, and operational priorities",
            "numerology as optional reflection",
        ],
    }
