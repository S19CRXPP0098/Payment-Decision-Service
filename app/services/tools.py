# app/services/tools.py

import random
from typing import Dict, Any

async def get_balance(customer_id: str) -> float:
    # Stub: deterministic, seeded by customer_id
    return 300.00 if customer_id == "c_123" else 100.00

async def get_risk_signals(customer_id: str) -> Dict[str, Any]:
    # Stub: deterministic, seeded by customer_id
    if customer_id == "c_123":
        return {
            "recent_disputes": 2,
            "device_change": True,
            "velocity_score": 50,
            "daily_total": 125.50
        }
    else:
        return {
            "recent_disputes": 4,
            "device_change": False,
            "velocity_score": 95,
            "daily_total": 200.00
        }

async def create_case(customer_id: str, payee_id: str, amount: float, decision: str, reasons: list) -> str:
    # Stub: deterministic
    return f"case_{customer_id}_{payee_id}"