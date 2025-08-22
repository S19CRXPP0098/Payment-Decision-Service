# app/domain/models.py

from sqlalchemy import Column, String, Float, Integer, DateTime, JSON, UniqueConstraint
from sqlalchemy.orm import declarative_base
from datetime import datetime

Base = declarative_base()

class Customer(Base):
    __tablename__ = "customers"
    id = Column(String, primary_key=True)
    current_balance = Column(Float, nullable=False)
    daily_total = Column(Float, nullable=False, default=0.0)
    updated_at = Column(DateTime, default=datetime.utcnow)

class IdempotencyKey(Base):
    __tablename__ = "idempotency_keys"
    customer_id = Column(String, primary_key=True)
    key = Column(String, primary_key=True)
    request_hash = Column(String, nullable=False)
    response_json = Column(JSON, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    __table_args__ = (UniqueConstraint('customer_id', 'key', name='_customer_key_uc'),)

class Payment(Base):
    __tablename__ = "payments"
    id = Column(String, primary_key=True)
    customer_id = Column(String, nullable=False)
    payee_id = Column(String, nullable=False)
    amount = Column(Float, nullable=False)
    currency = Column(String, nullable=False)
    decision = Column(String, nullable=False)
    reasons_json = Column(JSON, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class Case(Base):
    __tablename__ = "cases"
    id = Column(String, primary_key=True)
    customer_id = Column(String, nullable=False)
    payee_id = Column(String, nullable=False)
    amount = Column(Float, nullable=False)
    decision = Column(String, nullable=False)
    reason_summary = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)