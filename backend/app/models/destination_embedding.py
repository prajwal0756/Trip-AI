from sqlalchemy import Column, ForeignKey, Integer, String, Text, TIMESTAMP
from sqlalchemy.sql import func

from app.database.base import Base


class DestinationEmbedding(Base):
    __tablename__ = "destination_embeddings"

    embedding_id = Column(Integer, primary_key=True, index=True)

    destination_id = Column(
        Integer,
        ForeignKey("destinations.destination_id"),
        nullable=False,
        index=True,
    )

    tag_embedding = Column(Text)

    ranking_embedding = Column(Text)

    model_name = Column(String(100))

    created_at = Column(
        TIMESTAMP,
        server_default=func.now(),
    )
