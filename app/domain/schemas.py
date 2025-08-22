from pydantic import BaseModel, Field, constr, condecimal, ConfigDict
from typing import List, Literal, Optional

model_config = ConfigDict(
    json_schema_extra = {
        "example": {
            "customerId": "c_123",
            "amount": 125.50,
            "currency": "USD",
            "payeeId": "p_789",
            "idempotencyKey": "uuid-1"
        }
    }
)

class PaymentDecisionRequest(BaseModel):
    customerId: constr(strip_whitespace=True, min_length=1)
    amount: condecimal(gt=0)
    currency: constr(strip_whitespace=True, min_length=3, max_length=3)
    payeeId: constr(strip_whitespace=True, min_length=1)
    idempotencyKey: constr(strip_whitespace=True, min_length=1)

    model_config = ConfigDict(
        json_schema_extra = {
            "example": {
                "customerId": "c_123",
                "amount": 125.50,
                "currency": "USD",
                "payeeId": "p_789",
                "idempotencyKey": "uuid-1"
            }
        }
    )

class AgentTraceStep(BaseModel):
    step: str
    detail: str

class PaymentDecisionResponse(BaseModel):
    decision: Literal["allow", "review", "block"]
    reasons: List[str]
    agentTrace: List[AgentTraceStep]
    requestId: str

    model_config = ConfigDict(
        json_schema_extra = {
            "example": {
                "decision": "review",
                "reasons": ["insufficient_balance"],
                "agentTrace": [
                    {"step": "plan", "detail": "Check balance, risk, and limits"},
                    {"step": "tool:getBalance", "detail": "balance=300.00"},
                    {"step": "tool:getRiskSignals", "detail": "recent_disputes=2, device_change=true"},
                    {"step": "tool:recommend", "detail": "route to manual review"},
                    {"step": "tool:createCase", "detail": "caseId=case_123"}
                ],
                "requestId": "req_abc123"
            }
        }
    )