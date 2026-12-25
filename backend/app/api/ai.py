import logging
import os

from dotenv import load_dotenv
from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
import requests

# from ml.ai_pipeline import AIPipeline
# from functools import lru_cache

from app.core.database import get_db
from app.core.security import verify_token
from app.models.user import User
from app.schemas.planner import PlannerRequest, PlannerResponse
from app.services.planner_service import (
    log_planner_request,
    plan_trip,
)

router = APIRouter(
    prefix="/ai",
    tags=["AI"],
)

logger = logging.getLogger("ghumantey.ai")

load_dotenv()


AI_SERVICE_URL = os.getenv("AI_SERVICE_URL", "").rstrip("/")
AI_SERVICE_TOKEN = os.getenv("AI_SERVICE_TOKEN", "")


# =====================================================
# LOAD AI PIPELINE ONCE
# =====================================================

# pipeline = AIPipeline()
# Load AI pipeline only when the first recommendation is requested
# @lru_cache(maxsize=1)
# def get_pipeline():
#     from ml.ai_pipeline import AIPipeline
#     return AIPipeline()


# =====================================================
# SENTIMENT SERVICE
# =====================================================

SENTIMENT_SERVICE_URL = (
    "http://127.0.0.1:8001/sentiment/analyze"
)


# =====================================================
# REQUEST SCHEMAS
# =====================================================

class AIQueryRequest(BaseModel):
    query: str


class SentimentRequest(BaseModel):
    text: str
    star_rating: int | None = None
    review_id: str | None = None
    homestay_id: str | None = None


# =====================================================
# OPTIONAL AUTH FOR GUEST PLANNER LOGS
# =====================================================

def _optional_user_id(
    db: Session,
    authorization: str,
) -> int | None:
    if not authorization:
        return None
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token.strip():
        return None
    payload = verify_token(token.strip())
    if not payload:
        return None
    email = payload.get("sub")
    if not email:
        return None
    user = db.query(User).filter(User.email == email).first()
    return user.user_id if user else None


def _planner_log(
    db: Session,
    plan: dict,
    query: str,
    authorization: str,
) -> None:
    log_planner_request(
        db,
        query_text=plan["query"] or query.strip(),
        preferences=plan["preferences"],
        destination_ids=[
            result["destination_id"] for result in plan["results"]
        ],
        model_version=plan["model_version"],
        response_type=plan["response_type"],
        latency_ms=plan["latency_ms"],
        user_id=_optional_user_id(db, authorization),
    )


# =====================================================
# AI RECOMMENDATION
# =====================================================

# @router.post("/query")
# def ai_query(
#     request: AIQueryRequest,
# ):

#     query = request.query.strip()

#     if not query:
#         raise HTTPException(
#             status_code=400,
#             detail="Query cannot be empty",
#         )

#     try:

#         # result = pipeline.process(
#         #     query
#         # )
#         result = get_pipeline().process(query)

#         return result

#     except Exception as exc:

#         raise HTTPException(
#             status_code=500,
#             detail=str(exc),
#         )
# =====================================================
# LOCAL NL TRIP PLANNER (NO TUNNEL REQUIRED)
# =====================================================

@router.post("/planner", response_model=PlannerResponse)
def ai_planner(
    request: PlannerRequest,
    db: Session = Depends(get_db),
    authorization: str = Header(default=""),
):
    plan = plan_trip(db, request.query, request.top_k)
    _planner_log(db, plan, request.query, authorization)
    return plan


def _local_planner_fallback(
    db: Session,
    query: str,
    authorization: str = "",
) -> dict:
    """Return a legacy /ai/query-shaped response from the local planner."""
    plan = plan_trip(db, query, top_k=10)
    _planner_log(db, plan, query, authorization)

    preferences = plan["preferences"]
    nlp = {
        "destination": None,
        "location": preferences.get("region"),
        "district": preferences.get("region"),
        "province": None,
        "category": None,
        "activities": list(preferences.get("activities") or [])
        + [
            style
            for style in (preferences.get("style") or [])
            if style not in (preferences.get("activities") or [])
        ],
        "difficulty_level": None,
        "group_type": None,
        "mood_tags": list(preferences.get("style") or []),
        "duration_days": preferences.get("duration_days"),
        "budget_npr": preferences.get("budget_npr"),
    }

    results = []
    for result in plan["results"]:
        item = dict(result)
        item["final_score"] = result["score"]
        results.append(item)

    return {
        "query": plan["query"],
        "intent": {
            "name": "planner_fallback",
            "confidence": 1.0,
        },
        "response_type": (
            "recommendation" if results else plan["response_type"]
        ),
        "nlp": nlp,
        "results": results,
        "message": plan["message"],
        "model_version": plan["model_version"],
        "latency_ms": plan["latency_ms"],
        "fallback_used": True,
    }


@router.post("/query")
def ai_query(
    request: AIQueryRequest,
    db: Session = Depends(get_db),
    authorization: str = Header(default=""),
):

    query = request.query.strip()

    if not query:
        raise HTTPException(
            status_code=400,
            detail=(
                "Query cannot be empty. Please describe your trip, for "
                "example: a 3-day cultural trip in Kathmandu Valley under "
                "NPR 10,000 in October."
            ),
        )

    if AI_SERVICE_URL and AI_SERVICE_TOKEN:
        try:
            response = requests.post(
                f"{AI_SERVICE_URL}/ai/query",
                json={"query": query},
                headers={
                    "Authorization": f"Bearer {AI_SERVICE_TOKEN}"
                },
                timeout=90,
            )

            response.raise_for_status()
            return response.json()

        except requests.Timeout:
            logger.warning("ai_query_external_timeout_using_local_fallback")
        except requests.RequestException as exc:
            logger.warning(
                "ai_query_external_unavailable_using_local_fallback",
                extra={"error": f"{type(exc).__name__}: {exc}"},
            )
        except ValueError:
            logger.warning("ai_query_external_invalid_json_using_local_fallback")
    else:
        logger.info("ai_query_external_not_configured_using_local_fallback")

    # No external service, tunnel, or healthy response: always use local planner.
    return _local_planner_fallback(db, query, authorization)


# =====================================================
# SENTIMENT ANALYSIS
# =====================================================

@router.post("/sentiment")
def analyze_sentiment(
    request: SentimentRequest,
):

    text = request.text.strip()

    if not text:
        raise HTTPException(
            status_code=400,
            detail="Review text cannot be empty",
        )

    payload = {
        "text": text,
        "star_rating": request.star_rating,
        "review_id": request.review_id,
        "homestay_id": request.homestay_id,
    }

    try:

        response = requests.post(
            SENTIMENT_SERVICE_URL,
            json=payload,
            timeout=60,
        )

    except requests.RequestException as exc:

        raise HTTPException(
            status_code=503,
            detail=(
                "Sentiment analysis service is unavailable. "
                "Please make sure the sentiment service "
                "is running on port 8001."
            ),
        ) from exc

    if response.status_code >= 400:

        try:
            detail = response.json().get(
                "detail",
                "Sentiment analysis failed.",
            )

        except Exception:
            detail = (
                "Sentiment analysis service "
                "returned an error."
            )

        raise HTTPException(
            status_code=response.status_code,
            detail=detail,
        )

    try:

        return response.json()

    except ValueError as exc:

        raise HTTPException(
            status_code=502,
            detail=(
                "Invalid response received from "
                "sentiment analysis service."
            ),
        ) from exc