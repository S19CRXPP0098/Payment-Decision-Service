# tests/test_rate_limit.py

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_rate_limit_exceeded():
    payload = {
        "customerId": "c_123",
        "amount": 10.00,
        "currency": "USD",
        "payeeId": "p_789",
        "idempotencyKey": "uuid-rl"
    }
    headers = {"X-API-Key": "testkey"}
    # Send 6 requests quickly
    responses = []
    for i in range(6):
        resp = client.post("/payments/decide", json=payload, headers=headers)
        responses.append(resp)
    # Last should be 429
    assert responses[-1].status_code == 429
    assert "Retry-After" in responses[-1].headers