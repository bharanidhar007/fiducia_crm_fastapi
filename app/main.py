from fastapi import FastAPI, Depends, Header, HTTPException
from app.api.v1.routers.crm import router as crm_router
from app.api.v1.routers.chats import router as chats_router
from app.api.v1.routers.stats import router as stats_router
from app.core.config import settings

app = FastAPI(title="Fiducia CRM API", version="1.0.0")

API_KEY_HEADER = "x-api-key"

def api_key_guard(x_api_key: str | None = Header(default=None, alias=API_KEY_HEADER)):
    if settings.API_KEY and x_api_key != settings.API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return True

@app.get("/healthz")
async def healthz():
    return {"status": "ok"}

app.include_router(crm_router, prefix="/api/v1", dependencies=[Depends(api_key_guard)])
app.include_router(chats_router, prefix="/api/v1", dependencies=[Depends(api_key_guard)])
app.include_router(stats_router, prefix="/api/v1", dependencies=[Depends(api_key_guard)])
