from fastapi import APIRouter, Request, Depends, HTTPException, status
from sqlalchemy.orm import Session
from decimal import Decimal
from fastapi.responses import JSONResponse
from app.domain.schemas import PaymentDecisionRequest, PaymentDecisionResponse
from app.db.base import SessionLocal
from app.services.agent import Agent
from app.services.rate_limiter import RateLimiter
from app.services.idempotency import check_idempotency, store_idempotency
from app.services.metrics import metrics
from app.services.repository import get_balance, reserve_on_allow_txn, record_payment, create_case
from app.core.logging import log_structured
from app.domain.models import Customer
from uuid import uuid4
import json

router = APIRouter()
rate_limiter = RateLimiter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/payments/decide", response_model=PaymentDecisionResponse)
async def decide_payment(
    req: PaymentDecisionRequest,
    request: Request,
    db: Session = Depends(get_db)
):
    request_id = request.state.request_id
    # Rate limiting
    if not rate_limiter.check(req.customerId):
        retry_after = rate_limiter.retry_after(req.customerId)
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded",
            headers={"Retry-After": str(retry_after)}
        )
    # Idempotency
    body = req.model_dump()
    idempotency_hit = check_idempotency(db, req.customerId, req.idempotencyKey, body)
    if idempotency_hit == "conflict":
        raise HTTPException(status_code=409, detail="Idempotency key conflict")
    if idempotency_hit:
        return PaymentDecisionResponse(**idempotency_hit)
    # Agent orchestration
    
    customer = db.query(Customer).filter_by(id=req.customerId).first()
    daily_total = customer.daily_total if customer else 0.0
    agent = Agent(req.customerId, float(req.amount), req.currency, req.payeeId, daily_total)
    result = await agent.run()
    # Concurrency safety: reserve-on-allow
    if result["decision"] == "allow":
        reserved = reserve_on_allow_txn(db, req.customerId, float(req.amount))
        if not reserved:
            result["decision"] = "review"
            result["reasons"].append("insufficient_balance")
    # Record payment
    record_payment(db, req.customerId, req.payeeId, float(req.amount), req.currency, result["decision"], result["reasons"])
    # Case is already created by the agent if needed, so we don't need to create it again here
    # The case creation is handled in agent.py
    # Store idempotency
    response = {
        "decision": result["decision"],
        "reasons": result["reasons"],
        "agentTrace": result["agentTrace"],
        "requestId": request_id
    }
    # Convert any Decimal values to float for JSON serialization
    body_serializable = {k: float(v) if isinstance(v, Decimal) else v for k, v in body.items()}
    store_idempotency(db, req.customerId, req.idempotencyKey, body_serializable, response)
    # Emit event
    print(json.dumps({"event": "payment.decided", "requestId": request_id, "decision": result["decision"]}))
    # Log
    log_structured("payment_decision", request_id, body)
    # Set decision header for metrics
    from fastapi.responses import JSONResponse
    resp = JSONResponse(content=response)
    resp.headers["X-Decision"] = result["decision"]
    return resp

@router.get("/metrics")
async def get_metrics():
    # print("Received /metrics request")
    return metrics.get_metrics()