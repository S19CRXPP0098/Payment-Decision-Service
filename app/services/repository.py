# app/services/repository.py

from sqlalchemy.orm import Session
from app.domain.models import Customer, Payment, Case
from uuid import uuid4
from datetime import datetime
import threading

customer_locks = {}

def get_customer_lock(customer_id: str):
    if customer_id not in customer_locks:
        customer_locks[customer_id] = threading.Lock()
    return customer_locks[customer_id]

def get_balance(session: Session, customer_id: str) -> float:
    customer = session.query(Customer).filter_by(id=customer_id).first()
    return customer.current_balance if customer else 0.0

def reserve_on_allow_txn(session: Session, customer_id: str, amount: float) -> bool:
    lock = get_customer_lock(customer_id)
    with lock:
        customer = session.query(Customer).filter_by(id=customer_id).with_for_update().first()
        if not customer or customer.current_balance < amount:
            return False
        customer.current_balance -= amount
        customer.daily_total += amount
        customer.updated_at = datetime.utcnow()
        session.commit()
        return True

def record_payment(session: Session, customer_id: str, payee_id: str, amount: float, currency: str, decision: str, reasons: list):
    payment = Payment(
        id=str(uuid4()),
        customer_id=customer_id,
        payee_id=payee_id,
        amount=amount,
        currency=currency,
        decision=decision,
        reasons_json=reasons,
        created_at=datetime.utcnow()
    )
    session.add(payment)
    session.commit()

def create_case(session: Session, customer_id: str, payee_id: str, amount: float, decision: str, reasons: list):
    case = Case(
        id=str(uuid4()),
        customer_id=customer_id,
        payee_id=payee_id,
        amount=amount,
        decision=decision,
        reason_summary=", ".join(reasons),
        created_at=datetime.utcnow()
    )
    session.add(case)
    session.commit()
    return case.id