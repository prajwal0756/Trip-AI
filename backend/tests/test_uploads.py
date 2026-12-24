from app.services.storage_service import (
    ImageValidationError,
    detect_image_format,
    validate_image_upload,
)

PNG_BYTES = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
JPG_BYTES = b"\xff\xd8\xff\xe0" + b"\x00" * 32
WEBP_BYTES = b"RIFF" + b"\x00\x00\x00\x00" + b"WEBP" + b"\x00" * 32


def _register_and_login(client, email, role):
    register = client.post(
        "/auth/register",
        json={
            "full_name": "Upload Test User",
            "email": email,
            "password": "testpass123",
            "role": role,
        },
    )
    assert register.status_code == 201

    login = client.post(
        "/auth/login",
        json={"email": email, "password": "testpass123"},
    )
    assert login.status_code == 200
    return login.json()["access_token"]


def test_detect_and_validate_image_formats():
    assert detect_image_format(PNG_BYTES) == "png"
    assert detect_image_format(JPG_BYTES) == "jpg"
    assert detect_image_format(WEBP_BYTES) == "webp"
    assert detect_image_format(b"not-an-image") is None

    assert validate_image_upload(PNG_BYTES) == "png"

    try:
        validate_image_upload(b"not-an-image")
    except ImageValidationError as exc:
        assert exc.status_code == 415
    else:
        raise AssertionError("invalid image should have been rejected")


def test_upload_requires_owner_role(client):
    token = _register_and_login(client, "uploader-traveler@example.com", "traveler")

    response = client.post(
        "/uploads/images",
        headers={"Authorization": f"Bearer {token}"},
        files={"file": ("photo.png", PNG_BYTES, "image/png")},
    )

    assert response.status_code == 403


def test_owner_upload_returns_stored_url(client, monkeypatch):
    token = _register_and_login(client, "uploader-owner@example.com", "owner")

    def fake_upload(content, *, folder=None):
        assert content == PNG_BYTES
        return {
            "url": "https://res.cloudinary.com/demo/image/upload/homestay.png",
            "public_id": "ghumantey/homestays/homestay",
            "format": "png",
            "width": 1,
            "height": 1,
        }

    monkeypatch.setattr("app.api.uploads.upload_image", fake_upload)

    response = client.post(
        "/uploads/images",
        headers={"Authorization": f"Bearer {token}"},
        files={"file": ("photo.png", PNG_BYTES, "image/png")},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["url"].startswith("https://res.cloudinary.com/")
    assert body["public_id"] == "ghumantey/homestays/homestay"
    assert body["format"] == "png"
    assert body["size_bytes"] == len(PNG_BYTES)


def test_upload_rejects_bad_type_and_oversized_file(client, monkeypatch):
    token = _register_and_login(client, "uploader-owner2@example.com", "owner")
    headers = {"Authorization": f"Bearer {token}"}

    def should_not_run(*args, **kwargs):
        raise AssertionError("upload_image should not be called for invalid files")

    monkeypatch.setattr("app.api.uploads.upload_image", should_not_run)

    bad_type = client.post(
        "/uploads/images",
        headers=headers,
        files={"file": ("fake.png", b"definitely not a png", "image/png")},
    )
    assert bad_type.status_code == 415

    oversized = client.post(
        "/uploads/images",
        headers=headers,
        files={
            "file": (
                "huge.png",
                PNG_BYTES + b"\x00" * (5 * 1024 * 1024),
                "image/png",
            )
        },
    )
    assert oversized.status_code == 413


def test_upload_returns_503_when_storage_not_configured(client, monkeypatch):
    from app.core.config import settings

    monkeypatch.setattr(settings, "CLOUDINARY_CLOUD_NAME", "")
    monkeypatch.setattr(settings, "CLOUDINARY_API_KEY", "")
    monkeypatch.setattr(settings, "CLOUDINARY_API_SECRET", "")

    token = _register_and_login(client, "uploader-owner3@example.com", "owner")

    response = client.post(
        "/uploads/images",
        headers={"Authorization": f"Bearer {token}"},
        files={"file": ("photo.png", PNG_BYTES, "image/png")},
    )

    assert response.status_code == 503
    assert "Cloudinary" in response.json()["detail"]
