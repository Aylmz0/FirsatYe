from fastapi import FastAPI
from app.routers import campaigns
from app.core.config import settings

app = FastAPI(title="FırsatYe API", version="1.0.0")

app.include_router(campaigns.router, prefix="/api/v1", tags=["campaigns"])

@app.get("/")
async def root():
    return {"message": "Welcome to FırsatYe API"}
