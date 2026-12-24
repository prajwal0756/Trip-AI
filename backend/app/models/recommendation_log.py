from sqlalchemy import (
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
    func,
)
from sqlalchemy.orm import relationship

from app.database.base import Base


class RecommendationLog(Base):
    __tablename__ = "recommendation_logs"

    log_id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.user_id"),
        nullable=True,
        index=True,
    )

    query_text = Column(String(500), nullable=False)

    preferences = Column(JSON, nullable=True)

    destination_ids = Column(JSON, nullable=True)

    model_version = Column(String(100), nullable=True)
    response_type = Column(String(50), nullable=True)
    latency_ms = Column(Float, nullable=True)
    feedback = Column(String(20), nullable=True)

    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    user = relationship("User")
