from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, selectinload

from app.core.database import get_db
from app.models.homestay import Homestay
from app.schemas.homestay import HomestayResponse
from app.services.homestay_service import (
    get_homestay,
    get_homestays_for_destination,
    search_homestays,
)


router = APIRouter(
    prefix="/homestays",
    tags=["Homestays"],
)


def _active_query(db: Session):
    return (
        db.query(Homestay)
        .options(selectinload(Homestay.images))
        .filter(
            Homestay.is_active.is_(True),
            Homestay.verification_status.in_(["approved", "unverified"]),
        )
    )


# =====================================================
# SEARCH HOMESTAYS
# =====================================================

@router.get(
    "/search",
    response_model=list[HomestayResponse],
)
def search(
    q: str,
    limit: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return search_homestays(
        db,
        q,
        limit,
    )


# =====================================================
# ALL HOMESTAYS
# =====================================================

@router.get(
    "/",
    response_model=list[HomestayResponse],
)
def get_homestays(
    district: str | None = Query(default=None),
    province: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = _active_query(db)

    if district:
        query = query.filter(
            Homestay.district.ilike(
                district.strip()
            )
        )

    if province:
        query = query.filter(
            Homestay.province.ilike(
                province.strip()
            )
        )

    return (
        query
        .order_by(
            Homestay.rating.desc().nullslast(),
            Homestay.review_count.desc().nullslast(),
        )
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )


# =====================================================
# HOMESTAYS BY DISTRICT
# =====================================================

@router.get(
    "/district/{district}",
    response_model=list[HomestayResponse],
)
def get_homestays_by_district(
    district: str,
    limit: int = Query(default=6, ge=1, le=20),
    db: Session = Depends(get_db),
):
    return (
        _active_query(db)
        .filter(
            Homestay.district.ilike(
                district.strip()
            )
        )
        .order_by(
            Homestay.rating.desc().nullslast(),
            Homestay.review_count.desc().nullslast(),
        )
        .limit(limit)
        .all()
    )

# =====================================================
# HOMESTAYS NEAR A DESTINATION
# =====================================================

@router.get(
    "/destination/{destination_id}",
    response_model=list[HomestayResponse],
)
def get_homestays_by_destination(
    destination_id: int,
    limit: int = Query(default=6, ge=1, le=20),
    db: Session = Depends(get_db),
):
    return get_homestays_for_destination(
        db,
        destination_id,
        limit,
    )


# =====================================================
# HOMESTAY DETAILS
# =====================================================

@router.get(
    "/{homestay_id}",
    response_model=HomestayResponse,
)
def get_homestay_details(
    homestay_id: str,
    db: Session = Depends(get_db),
):
    homestay = get_homestay(db, homestay_id)

    if homestay is None:
        raise HTTPException(
            status_code=404,
            detail="Homestay not found",
        )

    return homestay
