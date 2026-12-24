from sqlalchemy import (
    Column,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.orm import relationship

from app.database.base import Base


class Inquiry(Base):
    __tablename__ = "inquiries"

    inquiry_id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.user_id"),
        nullable=True,
        index=True,
    )

    homestay_id = Column(
        String(20),
        ForeignKey("homestays.homestay_id"),
        nullable=True,
        index=True,
    )

    owner_id = Column(
        Integer,
        ForeignKey("users.user_id"),
        nullable=True,
        index=True,
    )

    name = Column(String(150), nullable=True)
    email = Column(String(150), nullable=True)
    phone = Column(String(30), nullable=True)

    message = Column(Text, nullable=False)

    check_in = Column(Date, nullable=True)
    check_out = Column(Date, nullable=True)
    guests = Column(Integer, nullable=True)

    status = Column(
        String(20),
        nullable=False,
        default="new",
        server_default="new",
        index=True,
    )

    reply_message = Column(Text, nullable=True)
    replied_at = Column(DateTime, nullable=True)

    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    homestay = relationship("Homestay")
    user = relationship("User", foreign_keys=[user_id])
    owner = relationship("User", foreign_keys=[owner_id])
