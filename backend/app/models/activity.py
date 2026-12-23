from sqlalchemy import Column, Integer, String, Text, TIMESTAMP
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database.base import Base


class Activity(Base):

    __tablename__ = "activities"

    activity_id = Column(Integer, primary_key=True)

    activities = Column(String(150), nullable=False)

    description = Column(Text)

    difficulty_level = Column(String(50))

    created_at = Column(
        TIMESTAMP,
        server_default=func.now(),
    )

    destinations = relationship(
        "DestinationActivity",
        back_populates="activity"
    )