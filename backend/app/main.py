from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.database import init_db
from app.routes import analysis, health, history, model

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("mailguard")


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    from app.services.predictor import predictor

    if not predictor.is_available:
        logger.warning(
            "Starting with NO trained model loaded. "
            "Train one with: cd backend && python -m ml.train"
        )
    else:
        logger.info("MailGuard backend ready. Active model: %s", predictor.model_name)
    yield


app = FastAPI(
    title="MailGuard API",
    description="NLP + Machine Learning email spam detection backend.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    # Never leak stack traces to the client.
    logger.exception("Unhandled error on %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=500,
        content={"detail": "Something went wrong on the server. Please try again."},
    )


app.include_router(health.router)
app.include_router(analysis.router)
app.include_router(history.router)
app.include_router(model.router)


@app.get("/")
def root():
    return {
        "service": "MailGuard API",
        "docs": "/docs",
        "health": "/api/health",
    }
