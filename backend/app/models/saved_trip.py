from sqlalchemy import (
    Column,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.orm import relationship

from app.database.base import Base


class SavedTrip(Base):
    __tablename__ = "saved_trips"

    trip_id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.user_id"),
        nullable=False,
        index=True,
    )

    destination_id = Column(
        Integer,
        ForeignKey("destinations.destination_id"),
        nullable=True,
        index=True,
    )

    title = Column(String(200), nullable=False)

    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)
    duration_days = Column(Integer, nullable=True)
    budget_npr = Column(Float, nullable=True)

    notes = Column(Text, nullable=True)

    status = Column(
        String(20),
        nullable=False,
        default="draft",
        server_default="draft",
    )

    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    updated_at = Column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    destination = relationship("Destination")
    user = relationship("User")
    items = relationship(
        "TripItem",
        back_populates="trip",
        cascade="all, delete-orphan",
        order_by="TripItem.day_number, TripItem.position",
    )


class TripItem(Base):
    __tablename__ = "trip_items"

    trip_item_id = Column(Integer, primary_key=True, index=True)

    trip_id = Column(
        Integer,
        ForeignKey("saved_trips.trip_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    destination_id = Column(
        Integer,
        ForeignKey("destinations.destination_id"),
        nullable=True,
        index=True,
    )

    homestay_id = Column(
        String(20),
        ForeignKey("homestays.homestay_id"),
        nullable=True,
        index=True,
    )

    activity_id = Column(
        Integer,
        ForeignKey("activities.activity_id"),
        nullable=True,
    )

    day_number = Column(Integer, nullable=False, default=1, server_default="1")
    position = Column(Integer, nullable=False, default=0, server_default="0")

    item_type = Column(
        String(30),
        nullable=False,
        default="activity",
        server_default="activity",
    )

    title = Column(String(255), nullable=False)
    notes = Column(Text, nullable=True)
    start_time = Column(String(20), nullable=True)

    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    trip = relationship("SavedTrip", back_populates="items")
    destination = relationship("Destination")
    homestay = relationship("Homestay")
    activity = relationship("Activity")
