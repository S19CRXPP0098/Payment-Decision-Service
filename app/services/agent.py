from typing import List, Dict, Any
from app.services.tools import get_balance, get_risk_signals, create_case
from app.domain.decisions import decide
from app.domain.schemas import AgentTraceStep

class Agent:
    def __init__(self, customer_id: str, amount: float, currency: str, payee_id: str, daily_total: float):
        self.customer_id = customer_id
        self.amount = amount
        self.currency = currency
        self.payee_id = payee_id
        self.daily_total = daily_total
        self.trace: List[AgentTraceStep] = []

    async def run(self) -> Dict[str, Any]:
        self.trace.append(AgentTraceStep(step="plan", detail="Check balance, risk, and limits"))
        # getBalance with retry
        for attempt in range(2):
            try:
                balance = await get_balance(self.customer_id)
                self.trace.append(AgentTraceStep(step=f"tool:getBalance", detail=f"balance={balance}" + (f" retry={attempt}" if attempt else "")))
                break
            except Exception as e:
                self.trace.append(AgentTraceStep(step="tool:getBalance", detail=f"error={str(e)} retry={attempt}"))
                if attempt == 1:
                    balance = 0.0  # fallback
        # getRiskSignals with retry
        for attempt in range(2):
            try:
                risk_signals = await get_risk_signals(self.customer_id)
                self.trace.append(AgentTraceStep(step=f"tool:getRiskSignals", detail=f"{risk_signals}" + (f" retry={attempt}" if attempt else "")))
                break
            except Exception as e:
                self.trace.append(AgentTraceStep(step="tool:getRiskSignals", detail=f"error={str(e)} retry={attempt}"))
                if attempt == 1:
                    risk_signals = {"recent_disputes": 0, "velocity_score": 0, "device_change": False, "daily_total": self.daily_total}
        # recommend
        decision, reasons, internal_reasons = decide(balance, self.amount, risk_signals, self.daily_total, self.currency)
        self.trace.append(AgentTraceStep(step="tool:recommend", detail=f"decision={decision}, reasons={reasons}, internal_reasons={internal_reasons}"))
        case_id = None
        if decision in ("review", "block"):
            case_id = await create_case(self.customer_id, self.payee_id, self.amount, decision, reasons)
            self.trace.append(AgentTraceStep(step="tool:createCase", detail=f"caseId={case_id}"))
        return {
            "decision": decision,
            "reasons": reasons,
            "internalReasons": internal_reasons,  # Internal/system reasons, not for UI
            "agentTrace": [step.dict() for step in self.trace],
            "caseId": case_id
        }