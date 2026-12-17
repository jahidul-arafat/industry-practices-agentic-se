"""Trade licence renewal fee (practice code for Week 1, Experiment 5).

This file has a deliberate bug. Do not fix it by hand.
Use the local agent (Aider) to find and fix it, then explain the fix.
"""

MAX_SURCHARGE = 0.50  # at most 50% extra
RATE_PER_MONTH = 0.10  # 10% extra for each full month late


def renewal_fee(base_fee: int, months_late: int) -> int:
    """Return the renewal fee in taka.

    The fee is the base fee plus a late surcharge:
    10% of the base fee for each full month late, but never more than 50%.
    """
    if months_late < 0:
        raise ValueError("months_late cannot be negative")
    surcharge = max(months_late * RATE_PER_MONTH, MAX_SURCHARGE)
    return round(base_fee * (1 + surcharge))
