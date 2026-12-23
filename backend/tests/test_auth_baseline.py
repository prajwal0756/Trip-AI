def test_register_login_and_me_flow(client):
    register_response = client.post(
        "/auth/register",
        json={
            "full_name": "Baseline Test User",
            "email": "baseline@example.com",
            "password": "testpass123",
            "phone_number": "9800000000",
        },
    )

    assert register_response.status_code == 201
    user = register_response.json()
    assert user["email"] == "baseline@example.com"
    assert user["role"] == "user"
    assert "password" not in user

    login_response = client.post(
        "/auth/login",
        json={
            "email": "baseline@example.com",
            "password": "testpass123",
        },
    )

    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    me_response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert me_response.status_code == 200
    assert me_response.json()["email"] == "baseline@example.com"


def test_register_rejects_invalid_email_and_duplicate(client):
    invalid = client.post(
        "/auth/register",
        json={
            "full_name": "Invalid Email",
            "email": "not-an-email",
            "password": "testpass123",
        },
    )
    assert invalid.status_code == 422

    payload = {
        "full_name": "Duplicate User",
        "email": "duplicate@example.com",
        "password": "testpass123",
    }

    first = client.post("/auth/register", json=payload)
    assert first.status_code == 201

    second = client.post("/auth/register", json=payload)
    assert second.status_code == 400
    assert second.json()["detail"] == "Email already registered"


def test_login_rejects_wrong_password(client):
    response = client.post(
        "/auth/login",
        json={
            "email": "missing@example.com",
            "password": "wrongpass",
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect email or password"


def _register_and_login(client, email, role="traveler"):
    register = client.post(
        "/auth/register",
        json={
            "full_name": "Role Test User",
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

    token = login.json()["access_token"]
    return register.json(), {"Authorization": f"Bearer {token}"}


def test_register_owner_role_is_saved(client):
    user, headers = _register_and_login(client, "owner@example.com", "owner")

    assert user["role"] == "owner"
    me = client.get("/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["role"] == "owner"


def test_register_traveler_role_is_saved_as_user(client):
    user, _ = _register_and_login(client, "traveler@example.com", "traveler")

    assert user["role"] == "user"


def test_register_rejects_invalid_role(client):
    response = client.post(
        "/auth/register",
        json={
            "full_name": "Invalid Role",
            "email": "admin@example.com",
            "password": "testpass123",
            "role": "admin",
        },
    )

    assert response.status_code == 422


def test_profile_update_persists_name_phone_and_avatar(client):
    user, headers = _register_and_login(client, "profile@example.com")

    patch = client.patch(
        "/auth/me",
        headers=headers,
        json={
            "full_name": "Updated Name",
            "phone_number": "+977 9800000000",
            "profile_image": "https://example.com/avatar.jpg",
        },
    )

    assert patch.status_code == 200
    body = patch.json()
    assert body["user_id"] == user["user_id"]
    assert body["full_name"] == "Updated Name"
    assert body["phone_number"] == "+977 9800000000"
    assert body["profile_image"] == "https://example.com/avatar.jpg"
    assert body["role"] == "user"

    # Simulate refresh/relogin: a new login and /auth/me must return saved data.
    login = client.post(
        "/auth/login",
        json={"email": "profile@example.com", "password": "testpass123"},
    )
    assert login.status_code == 200
    me = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {login.json()['access_token']}"},
    )
    assert me.status_code == 200
    assert me.json()["full_name"] == "Updated Name"
    assert me.json()["phone_number"] == "+977 9800000000"
    assert me.json()["profile_image"] == "https://example.com/avatar.jpg"


def test_profile_update_is_partial_and_avatar_can_be_cleared(client):
    _, headers = _register_and_login(client, "partial@example.com")

    first = client.patch(
        "/auth/me",
        headers=headers,
        json={
            "full_name": "Partial User",
            "phone_number": "9811111111",
            "profile_image": "https://example.com/a.png",
        },
    )
    assert first.status_code == 200

    second = client.patch(
        "/auth/me",
        headers=headers,
        json={"profile_image": None},
    )
    assert second.status_code == 200
    body = second.json()
    assert body["full_name"] == "Partial User"
    assert body["phone_number"] == "9811111111"
    assert body["profile_image"] is None


def test_profile_update_requires_login_and_valid_values(client):
    unauthorized = client.patch(
        "/auth/me",
        json={"full_name": "No Token"},
    )
    assert unauthorized.status_code == 401

    _, headers = _register_and_login(client, "validation@example.com")

    blank_name = client.patch(
        "/auth/me",
        headers=headers,
        json={"full_name": " "},
    )
    assert blank_name.status_code == 422

    too_long_phone = client.patch(
        "/auth/me",
        headers=headers,
        json={"phone_number": "1" * 31},
    )
    assert too_long_phone.status_code == 422
