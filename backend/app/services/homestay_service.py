from sqlalchemy.orm import Session, selectinload
from sqlalchemy import case, or_

from app.models.destination import Destination
from app.models.homestay import Homestay


def _active_homestays_query(db: Session):
    return (
        db.query(Homestay)
        .options(selectinload(Homestay.images))
        .filter(
            Homestay.is_active.is_(True),
            Homestay.verification_status.in_(["approved", "unverified"]),
        )
    )


def get_homestays(
    db: Session,
    district: str | None = None,
    province: str | None = None,
    limit: int = 20,
):
    query = _active_homestays_query(db)

    if district:
        query = query.filter(
            Homestay.district.ilike(district)
        )

    if province:
        query = query.filter(
            Homestay.province.ilike(province)
        )

    return (
        query
        .order_by(
            Homestay.rating.desc().nullslast(),
            Homestay.review_count.desc().nullslast(),
        )
        .limit(limit)
        .all()
    )


# =====================================================
# SEARCH HOMESTAYS
# =====================================================

def search_homestays(
    db: Session,
    query: str,
    limit: int = 50,
):
    search = f"%{query.strip()}%"

    return (
        _active_homestays_query(db)
        .filter(
            or_(
                Homestay.homestay_name.ilike(search),
                Homestay.district.ilike(search),
                Homestay.province.ilike(search),
                Homestay.municipality.ilike(search),
                Homestay.address.ilike(search),
                Homestay.key_feature_vibe.ilike(search),
                Homestay.amenities.ilike(search),
                Homestay.activities.ilike(search),
                Homestay.nearby_attractions.ilike(search),
                Homestay.homestay_type.ilike(search),
                Homestay.description.ilike(search),
            )
        )
        .order_by(
            Homestay.rating.desc().nullslast(),
            Homestay.review_count.desc().nullslast(),
        )
        .limit(limit)
        .all()
    )


def get_homestay(
    db: Session,
    homestay_id: str,
):
    return (
        _active_homestays_query(db)
        .filter(Homestay.homestay_id == homestay_id)
        .first()
    )


def get_nearby_homestays(
    db: Session,
    district: str,
    limit: int = 6,
):
    return (
        _active_homestays_query(db)
        .filter(Homestay.district.ilike(district))
        .order_by(
            Homestay.rating.desc().nullslast(),
            Homestay.review_count.desc().nullslast(),
        )
        .limit(limit)
        .all()
    )


def get_homestays_for_destination(
    db: Session,
    destination_id: int,
    limit: int = 6,
):
    """Return approved active stays linked to a destination first, then same district."""

    destination = (
        db.query(Destination)
        .filter(Destination.destination_id == destination_id)
        .first()
    )
    if destination is None:
        return []

    linked_first = case(
        (Homestay.destination_id == destination_id, 0),
        else_=1,
    )

    return (
        _active_homestays_query(db)
        .filter(
            or_(
                Homestay.destination_id == destination_id,
                Homestay.district.ilike(destination.district),
            )
        )
        .order_by(
            linked_first,
            Homestay.rating.desc().nullslast(),
            Homestay.review_count.desc().nullslast(),
        )
        .limit(limit)
        .all()
    )
