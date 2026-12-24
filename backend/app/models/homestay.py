from app.database.base import Base

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.orm import relationship


class Homestay(Base):
    __tablename__ = "homestays"

    homestay_id = Column(String(20), primary_key=True)

    owner_id = Column(
        Integer,
        ForeignKey("users.user_id"),
        nullable=True,
        index=True,
    )

    destination_id = Column(
        Integer,
        ForeignKey("destinations.destination_id"),
        nullable=True,
        index=True,
    )

    homestay_name = Column(String(255), nullable=False)

    district = Column(String(100), nullable=False)
    province = Column(String(100))

    municipality = Column(String(150))
    address = Column(String(255))

    latitude = Column(Float)
    longitude = Column(Float)

    price_per_night_npr = Column(Float)

    key_feature_vibe = Column(Text)

    max_guests = Column(Integer)
    room_count = Column(Integer)

    meals_available = Column(String(20))
    meal_types = Column(Text)

    amenities = Column(Text)
    activities = Column(Text)
    nearby_attractions = Column(Text)

    homestay_type = Column(String(100))

    family_friendly = Column(String(20))

    rating = Column(Float)
    review_count = Column(Integer)

    description = Column(Text)

    # Owner onboarding + admin verification workflow
    business_type = Column(
        String(30),
        nullable=False,
        default="homestay",
        server_default="homestay",
    )

    verification_status = Column(
        String(20),
        nullable=False,
        default="pending",
        server_default="pending",
        index=True,
    )

    verification_reason = Column(Text)

    verified_at = Column(DateTime, nullable=True)

    verified_by = Column(
        Integer,
        ForeignKey("users.user_id"),
        nullable=True,
    )

    is_active = Column(
        Boolean,
        nullable=False,
        default=True,
        server_default="true",
        index=True,
    )

    created_at = Column(DateTime, server_default=func.now())

    updated_at = Column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now(),
    )

    images = relationship(
        "HomestayImage",
        back_populates="homestay",
        cascade="all, delete-orphan",
        order_by="HomestayImage.sort_order",
    )

    @property
    def cover_image_url(self) -> str | None:
        """Return the cover image, falling back to the first gallery image."""

        cover = next((image for image in self.images if image.is_cover), None)
        if cover is not None:
            return cover.image_url

        if self.images:
            return self.images[0].image_url

        return None
