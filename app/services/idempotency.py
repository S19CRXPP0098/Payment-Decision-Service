# app/services/idempotency.py

import hashlib
import json
from sqlalchemy.orm import Session
from app.domain.models import IdempotencyKey
import decimal

def convert_decimal(obj):
    if isinstance(obj, decimal.Decimal):
        return float(obj)
    if isinstance(obj, dict):
        return {k: convert_decimal(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [convert_decimal(v) for v in obj]
    return obj

def hash_request_body(body: dict) -> str:
    normalized = json.dumps(convert_decimal(body), sort_keys=True)
    return hashlib.sha256(normalized.encode()).hexdigest()

def check_idempotency(session: Session, customer_id: str, key: str, body: dict):
    request_hash = hash_request_body(body)
    record = session.query(IdempotencyKey).filter_by(customer_id=customer_id, key=key).first()
    if record:
        if record.request_hash == request_hash:
            return json.loads(record.response_json)
        else:
            return "conflict"
    return None

def store_idempotency(session: Session, customer_id: str, key: str, body: dict, response: dict):
    request_hash = hash_request_body(body)
    record = IdempotencyKey(
        customer_id=customer_id,
        key=key,
        request_hash=request_hash,
        response_json=json.dumps(response)
    )
    session.add(record)
    session.commit()