# tests/test_decision_flow.py

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_review_path_and_agent_trace():
    payload = {
        "customerId": "c_123",
        "amount": 400.00,  # triggers daily threshold review
        "currency": "USD",
        "payeeId": "p_789",
        "idempotencyKey": "uuid-review"
    }
    headers = {"X-API-Key": "testkey"}
    resp = client.post("/payments/decide", json=payload, headers=headers)
    data = resp.json()
    assert data["decision"] == "review"
    assert "amount_above_daily_threshold" in data["reasons"]
    assert any(step["step"] == "plan" for step in data["agentTrace"])
    assert any("tool:getBalance" in step["step"] for step in data["agentTrace"])
    assert any("tool:getRiskSignals" in step["step"] for step in data["agentTrace"])
    assert any("tool:recommend" in step["step"] for step in data["agentTrace"])
    assert any("tool:createCase" in step["step"] for step in data["agentTrace"])