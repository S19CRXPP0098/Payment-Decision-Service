import os
import sys
import logging
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.logging import setup_logging, redact_request
from app.core.security import api_key_dependency, request_id_middleware
from app.services.metrics import metrics_middleware
from app.api.routes import router
from contextlib import asynccontextmanager

setup_logging()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    from app.db.seed import seed_demo_data
    await seed_demo_data()
    yield
    # Shutdown
    pass

app = FastAPI(
    title="Payments Decision Service",
    description="Tiny payments decision service with agent orchestration, idempotency, rate limiting, and observability.",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*", "X-API-Key", "Content-Type"],
    expose_headers=["X-API-Key"]
)
app.middleware("http")(request_id_middleware)
app.middleware("http")(metrics_middleware)

app.include_router(router)

@app.middleware("http")
async def api_key_middleware(request: Request, call_next):
    # Skip API key check for OPTIONS requests (CORS preflight)
    if request.method != "OPTIONS":
        await api_key_dependency(request)
    response = await call_next(request)
    return response