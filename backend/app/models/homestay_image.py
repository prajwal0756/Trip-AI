from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    func,
)
from sqlalchemy.orm import relationship

from app.database.base import Base


class HomestayImage(Base):
    __tablename__ = "homestay_images"

    image_id = Column(Integer, primary_key=True, index=True)

    homestay_id = Column(
        String(20),
        ForeignKey("homestays.homestay_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    image_url = Column(String(500), nullable=False)

    public_id = Column(String(255), nullable=True)

    is_cover = Column(
        Boolean,
        nullable=False,
        default=False,
        server_default="false",
    )

    sort_order = Column(
        Integer,
        nullable=False,
        default=0,
        server_default="0",
    )

    uploaded_at = Column(DateTime, server_default=func.now())

    homestay = relationship("Homestay", back_populates="images")
