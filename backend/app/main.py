import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text

from app.api.auth import router as auth_router
from app.api.review import router as review_router
from app.api.destination import router as destination_router
from app.api.recommendation import router as recommendation_router
from app.api.ai import router as ai_router
from app.api.homestay import router as homestay_router
from app.api.search_history import router as search_history_router
from app.api.booking import router as booking_router
from app.api.owner import router as owner_router
from app.api.uploads import router as uploads_router
from app.core.config import settings
from app.core.database import engine
from app.core.logging import configure_logging
from app.middleware.request_logging import RequestLoggingMiddleware


configure_logging()

logger = logging.getLogger("ghumantey.app")

app = FastAPI(
    title="Ghumantey API",
    version="1.0.0",
)


# =====================================================
# MIDDLEWARE
# =====================================================

app.add_middleware(RequestLoggingMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =====================================================
# API ROUTERS
# =====================================================

app.include_router(auth_router)
app.include_router(destination_router)
app.include_router(recommendation_router)
app.include_router(ai_router)
app.include_router(homestay_router)

app.include_router(owner_router)
app.include_router(uploads_router)
app.include_router(search_history_router)
app.include_router(booking_router)
app.include_router(review_router)


# =====================================================
# SYSTEM
# =====================================================

@app.get("/health", tags=["System"])
def health():
    """Check that the API process and database connection are healthy."""

    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except Exception:
        logger.exception("health_check_database_failed")
        return JSONResponse(
            status_code=503,
            content={
                "status": "degraded",
                "service": "Ghumantey API",
                "version": app.version,
                "environment": settings.ENVIRONMENT,
                "database": "unavailable",
            },
        )

    return {
        "status": "ok",
        "service": "Ghumantey API",
        "version": app.version,
        "environment": settings.ENVIRONMENT,
        "database": "ok",
    }


# =====================================================
# ROOT
# =====================================================

@app.get("/")
def root():

    return {
        "message": "Ghumantey API is running",
        "health": "/health",
        "docs": "/docs",
    }
