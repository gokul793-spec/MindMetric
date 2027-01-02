import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.database import engine
from app.routers.auth import router as auth_router
from app.routers.assessment import router as assessment_router
from app.routers.analytics import router as analytics_router
from app.routers.learning import router as learning_router
from app.services.ml_service import ml_service


@asynccontextmanager
async def lifespan(app: FastAPI):
    ml_service.load_models()
    yield


app = FastAPI(
    title="MindMetric API",
    version="1.0.0",
    lifespan=lifespan,
)

raw_origins = os.getenv(
    "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
)
allowed_origins = [
    origin.strip() for origin in raw_origins.split(",") if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/api/v1")
app.include_router(assessment_router, prefix="/api/v1")
app.include_router(analytics_router, prefix="/api/v1")
app.include_router(learning_router, prefix="/api/v1")

@app.get("/api/v1/health", tags=["Health"])
def health_check():
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    return {
        "status": "ok",
        "database": "connected",
        "ml_models_loaded": ml_service.is_loaded,
        "model_version": ml_service.model_version,
    }