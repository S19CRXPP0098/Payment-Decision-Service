import logging
import json
from fastapi import Request
from uuid import uuid4
from decimal import Decimal

def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format='%(message)s',
        handlers=[logging.StreamHandler()]
    )

def redact_request(data: dict) -> dict:
    # Redact customerId and payeeId
    redacted = dict(data)
    if "customerId" in redacted:
        redacted["customerId"] = "c_***"
    if "payeeId" in redacted:
        redacted["payeeId"] = "p_***"
    return redacted

class DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        return super().default(obj)

def log_structured(event: str, request_id: str, data: dict):
    logging.info(json.dumps({
        "event": event,
        "requestId": request_id,
        **redact_request(data)
    }, cls=DecimalEncoder))