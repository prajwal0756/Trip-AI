from sqlalchemy import Column, Integer, String, Text, TIMESTAMP
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database.base import Base


class Category(Base):

    __tablename__ = "categories"

    category_id = Column(Integer, primary_key=True)

    category = Column(String(100), nullable=False)

    description = Column(Text)

    created_at = Column(
        TIMESTAMP,
        server_default=func.now(),
    )

    destinations = relationship(
        "DestinationCategory",
        back_populates="category"
    )