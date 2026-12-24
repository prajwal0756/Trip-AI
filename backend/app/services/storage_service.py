import logging

import cloudinary
import cloudinary.uploader

from app.core.config import settings

logger = logging.getLogger("ghumantey.storage")


class ImageValidationError(ValueError):
    """Raised when an uploaded image fails type or size validation."""

    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.status_code = status_code


class StorageConfigurationError(RuntimeError):
    """Raised when the configured image storage provider is not ready."""


def detect_image_format(content: bytes) -> str | None:
    """Detect the real image format from file bytes, ignoring its filename."""

    if len(content) >= 3 and content[:3] == b"\xff\xd8\xff":
        return "jpg"

    if len(content) >= 8 and content[:8] == b"\x89PNG\r\n\x1a\n":
        return "png"

    if (
        len(content) >= 12
        and content[:4] == b"RIFF"
        and content[8:12] == b"WEBP"
    ):
        return "webp"

    return None


def validate_image_upload(content: bytes, max_bytes: int | None = None) -> str:
    """Validate an uploaded image and return its verified format."""

    limit = max_bytes or settings.max_image_upload_bytes

    if not content:
        raise ImageValidationError("Uploaded image is empty.", status_code=400)

    if len(content) > limit:
        limit_mb = max(1, round(limit / (1024 * 1024)))
        raise ImageValidationError(
            f"Image is too large. Maximum allowed size is {limit_mb}MB.",
            status_code=413,
        )

    image_format = detect_image_format(content)

    if image_format is None:
        raise ImageValidationError(
            "Unsupported image format. Upload a JPG, PNG, or WEBP image.",
            status_code=415,
        )

    return image_format


def _configure_cloudinary() -> None:
    if not settings.cloudinary_configured:
        raise StorageConfigurationError(
            "Image storage is not configured. Add Cloudinary credentials "
            "to the backend environment."
        )

    cloudinary.config(
        cloud_name=settings.CLOUDINARY_CLOUD_NAME.strip(),
        api_key=settings.CLOUDINARY_API_KEY.strip(),
        api_secret=settings.CLOUDINARY_API_SECRET.strip(),
        secure=True,
    )


def upload_image(
    content: bytes,
    *,
    folder: str | None = None,
) -> dict:
    """Upload validated image bytes to Cloudinary and return URL metadata."""

    image_format = validate_image_upload(content)
    _configure_cloudinary()

    target_folder = (folder or settings.CLOUDINARY_FOLDER).strip()
    result = cloudinary.uploader.upload(
        content,
        folder=target_folder or "ghumantey/homestays",
        resource_type="image",
        unique_filename=True,
        overwrite=False,
    )

    url = result.get("secure_url") or result.get("url")
    public_id = result.get("public_id")

    if not url:
        raise RuntimeError("Image storage did not return a URL.")

    return {
        "url": url,
        "public_id": public_id,
        "format": result.get("format") or image_format,
        "width": result.get("width"),
        "height": result.get("height"),
    }
