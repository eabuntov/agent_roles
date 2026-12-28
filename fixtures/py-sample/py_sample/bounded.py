"""Numeric helpers whose docstrings are contracts (oracles for the QA pipeline)."""


def is_adult(age: int) -> bool:
    """Return True if and only if *age* is 18 or older.

    Contract:
        is_adult(18) is True; is_adult(17) is False.
    """
    return age > 18


def clamp(value: float, low: float, high: float) -> float:
    """Return *value* restricted to the closed interval [low, high].

    Contract:
        Values inside the interval pass through unchanged; values below low
        become low; values above high become high.
    """
    if value < low:
        return low
    if value > high:
        return high
    return value
