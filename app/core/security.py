from fastapi import Request, HTTPException, status
from app.core.config import settings
from uuid import uuid4

async def api_key_dependency(request: Request):
    api_key = request.headers.get("X-API-Key")
    print(f"headers API Key: {api_key}")
    print(f"settings API Key: {settings.API_KEY}")
    if api_key != settings.API_KEY:
        # print(f"Inside Invalid API Key: {settings.API_KEY}")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid API key")

async def request_id_middleware(request: Request, call_next):
    request_id = request.headers.get("X-Request-Id") or str(uuid4())
    request.state.request_id = request_id
    response = await call_next(request)
    response.headers["X-Request-Id"] = request_id
    return response