from typing import Dict, List, Tuple
from app.core.config import settings

def decide(
    balance: float,
    amount: float,
    risk_signals: Dict,
    daily_total: float,
    currency: str
) -> Tuple[str, List[str]]:
    reasons = []  # User-facing reasons
    internal_reasons = []  # Internal/system reasons
    decision = "allow"

    # Rule: balance < amount → review
    if balance < amount:
        decision = "review"
        reasons.append("insufficient_balance")
        internal_reasons.append("Balance below requested amount; suggest review instead of block for workflow.")

    # Rule: recent_disputes >= 3 or velocity_score very high → block
    if risk_signals.get("recent_disputes", 0) >= 3:
        decision = "block"
        reasons.append("high_risk_disputes")
        internal_reasons.append("Recent disputes >= 3; high risk detected.")
    if risk_signals.get("velocity_score", 0) > 90:
        decision = "block"
        reasons.append("high_velocity")
        internal_reasons.append("Velocity score above threshold; possible fraud.")

    # Rule: amount exceeds daily threshold → review
    if (daily_total + amount) > settings.DAILY_THRESHOLD:
        if decision != "block":
            decision = "review"
        reasons.append("amount_above_daily_threshold")
        internal_reasons.append(f"Amount {amount} + daily_total {daily_total} exceeds threshold {settings.DAILY_THRESHOLD}.")

    # Rule: unknown currency
    if currency not in ("USD", "EUR", "GBP"):
        decision = "block"
        reasons.append("unknown_currency")
        internal_reasons.append(f"Currency {currency} not supported.")

    return decision, reasons, internal_reasons