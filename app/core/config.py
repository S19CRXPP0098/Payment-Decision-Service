# app/core/config.py

import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    API_KEY: str = os.getenv("API_KEY", "testkey")
    DAILY_THRESHOLD: float = float(os.getenv("DAILY_THRESHOLD", "500.00"))
    DB_PATH: str = os.getenv("DB_PATH", "./data/app.db")

settings = Settings()