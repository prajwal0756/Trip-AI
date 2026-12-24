"""Seed real homestay cover/gallery photos through the image storage service.

Only use real photos supplied/approved by the homestay owner. No stock or
placeholder photos are inserted by this script.

Usage (from backend/):
    python scripts/seed_homestay_images.py --manifest pilot_photos.json
    python scripts/seed_homestay_images.py --manifest pilot_photos.json --replace

Manifest format:
{
  "GDK003": {
    "cover": "/absolute/path/to/cover.jpg",
    "gallery": ["/absolute/path/to/room.jpg", "/absolute/path/to/food.png"]
  }
}

Requires Cloudinary credentials in backend/.env:
CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY, CLOUDINARY_API_SECRET
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.core.database import SessionLocal  # noqa: E402
from app.models.homestay import Homestay  # noqa: E402
from app.models.homestay_image import HomestayImage  # noqa: E402
from app.services.storage_service import (  # noqa: E402
    ImageValidationError,
    StorageConfigurationError,
    upload_image,
)


def _read_photo(path_value: str, label: str) -> bytes:
    path = Path(path_value)
    if not path.is_file():
        raise FileNotFoundError(f"{label} file not found: {path}")
    return path.read_bytes()


def seed_manifest(manifest: dict, *, replace: bool = False) -> int:
    uploaded_count = 0

    with SessionLocal() as db:
        for homestay_id, photo_spec in manifest.items():
            homestay = (
                db.query(Homestay)
                .filter(Homestay.homestay_id == homestay_id)
                .first()
            )
            if homestay is None:
                raise ValueError(f"Homestay not found: {homestay_id}")

            cover_path = photo_spec.get("cover")
            gallery_paths = photo_spec.get("gallery") or []
            if not cover_path:
                raise ValueError(
                    f"Manifest entry {homestay_id} needs a cover photo path."
                )

            uploads: list[dict] = []

            cover_bytes = _read_photo(cover_path, f"{homestay_id} cover")
            cover_result = upload_image(
                cover_bytes,
                folder=f"ghumantey/homestays/{homestay_id}",
            )
            uploads.append({**cover_result, "is_cover": True, "sort_order": 0})

            for index, gallery_path in enumerate(gallery_paths, start=1):
                gallery_bytes = _read_photo(
                    gallery_path, f"{homestay_id} gallery #{index}"
                )
                gallery_result = upload_image(
                    gallery_bytes,
                    folder=f"ghumantey/homestays/{homestay_id}",
                )
                uploads.append(
                    {
                        **gallery_result,
                        "is_cover": False,
                        "sort_order": index,
                    }
                )

            if replace:
                db.query(HomestayImage).filter(
                    HomestayImage.homestay_id == homestay_id
                ).delete(synchronize_session=False)

            has_cover = (
                db.query(HomestayImage)
                .filter(
                    HomestayImage.homestay_id == homestay_id,
                    HomestayImage.is_cover.is_(True),
                )
                .first()
                is not None
            )

            for uploaded in uploads:
                is_cover = uploaded["is_cover"] and not has_cover
                if is_cover:
                    has_cover = True
                db.add(
                    HomestayImage(
                        homestay_id=homestay_id,
                        image_url=uploaded["url"],
                        public_id=uploaded.get("public_id"),
                        is_cover=is_cover,
                        sort_order=uploaded["sort_order"],
                    )
                )
                uploaded_count += 1

            # Newly uploaded photos move a legacy listing to pending review,
            # so an admin still approves what travellers see.
            if homestay.verification_status == "unverified":
                homestay.verification_status = "pending"

        db.commit()

    return uploaded_count


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--manifest",
        required=True,
        help="JSON file mapping homestay_id -> cover/gallery file paths.",
    )
    parser.add_argument(
        "--replace",
        action="store_true",
        help="Replace existing homestay_images rows for each homestay in the manifest.",
    )
    args = parser.parse_args()

    manifest_path = Path(args.manifest)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if not isinstance(manifest, dict) or not manifest:
        raise SystemExit("Manifest must be a non-empty JSON object.")

    try:
        count = seed_manifest(manifest, replace=args.replace)
    except StorageConfigurationError as exc:
        print(f"Storage not configured: {exc}")
        raise SystemExit(2) from exc
    except (ImageValidationError, FileNotFoundError, ValueError) as exc:
        print(f"Seed failed: {exc}")
        raise SystemExit(1) from exc

    print(f"Uploaded and saved {count} homestay photo(s).")


if __name__ == "__main__":
    main()
