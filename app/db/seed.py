# app/db/seed.py

import asyncio
from app.db.base import engine
from app.domain.models import Base, Customer
from sqlalchemy.orm import Session

async def seed_demo_data():
    Base.metadata.create_all(bind=engine)
    session = Session(bind=engine)
    # Seed demo customers
    demo_customers = [
        {"id": "c_123", "current_balance": 300.00, "daily_total": 125.50},
        {"id": "c_456", "current_balance": 100.00, "daily_total": 200.00}
    ]
    for cust in demo_customers:
        if not session.query(Customer).filter_by(id=cust["id"]).first():
            session.add(Customer(**cust))
    session.commit()
    session.close()