from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import requests

# from ml.ai_pipeline import AIPipeline
# from functools import lru_cache

router = APIRouter(
    prefix="/ai",
    tags=["AI"],
)
import os

from dotenv import load_dotenv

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
@router.post("/query")
def ai_query(request: AIQueryRequest):

    query = request.query.strip()

    if not query:
        raise HTTPException(
            status_code=400,
            detail="Query cannot be empty",
        )

    if not AI_SERVICE_URL or not AI_SERVICE_TOKEN:
        raise HTTPException(
            status_code=503,
            detail="AI recommendation service is not configured.",
        )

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

    except requests.Timeout as exc:
        raise HTTPException(
            status_code=504,
            detail="AI recommendation service timed out.",
        ) from exc

    except requests.RequestException as exc:
        print(f"AI proxy connection error: {type(exc).__name__}: {exc}")
        raise HTTPException(
            status_code=502,
            detail="AI recommendation service is unavailable."
        ) from exc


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