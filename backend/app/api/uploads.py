import logging

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status

from app.core.config import settings
from app.core.dependencies import get_current_user
from app.models.user import User
from app.services.storage_service import (
    ImageValidationError,
    StorageConfigurationError,
    upload_image,
    validate_image_upload,
)


logger = logging.getLogger("ghumantey.uploads")

router = APIRouter(
    prefix="/uploads",
    tags=["Uploads"],
)


@router.post(
    "/images",
    status_code=status.HTTP_201_CREATED,
)
async def upload_listing_image(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
):
    """Validate and upload a homestay/listing photo for owners (or admins)."""

    if current_user.role not in {"owner", "admin"}:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Owner or admin access required to upload images.",
        )

    max_bytes = settings.max_image_upload_bytes

    try:
        content = await file.read(max_bytes + 1)
    finally:
        await file.close()

    try:
        image_format = validate_image_upload(content, max_bytes=max_bytes)
    except ImageValidationError as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail=str(exc),
        ) from exc

    try:
        uploaded = upload_image(content)
    except ImageValidationError as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail=str(exc),
        ) from exc
    except StorageConfigurationError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
    except Exception as exc:
        logger.exception("image_upload_failed")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Image upload failed. Please try again.",
        ) from exc

    return {
        "url": uploaded["url"],
        "public_id": uploaded.get("public_id"),
        "format": uploaded.get("format") or image_format,
        "size_bytes": len(content),
        "width": uploaded.get("width"),
        "height": uploaded.get("height"),
    }
