import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from database import Base, engine
import models
from routers.api import router, public
from mcp_server import mcp, mcp_app, SecretMiddleware

@asynccontextmanager
async def lifespan(app):
    Base.metadata.create_all(engine)
    async with mcp.session_manager.run():
        yield

app = FastAPI(title="CommissionDesk API", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:5173").split(","),
                   allow_methods=["*"], allow_headers=["*"])
app.include_router(router)
app.include_router(public)

@app.get("/health")
def health():
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except Exception:
        raise HTTPException(503, "Database unavailable") from None
    return {"status": "ok", "database": "connected"}

app.mount("/mcp", SecretMiddleware(mcp_app))
if os.getenv("MCP_SECRET"):
    app.mount("/connect/" + os.environ["MCP_SECRET"] + "/mcp", mcp_app)


