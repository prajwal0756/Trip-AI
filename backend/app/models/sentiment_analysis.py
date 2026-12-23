from sqlalchemy import Column, ForeignKey, Integer, Numeric, String, Text, TIMESTAMP
from sqlalchemy.sql import func

from app.database.base import Base


class SentimentAnalysis(Base):
    __tablename__ = "sentiment_analysis"

    sentiment_id = Column(Integer, primary_key=True, index=True)

    review_id = Column(
        Integer,
        ForeignKey("reviews.review_id"),
        nullable=False,
        index=True,
    )

    sentiment_label = Column(String(30))

    sentiment_score = Column(Numeric(5, 2))

    extracted_keywords = Column(Text)

    analyzed_date = Column(
        TIMESTAMP,
        server_default=func.now(),
    )
