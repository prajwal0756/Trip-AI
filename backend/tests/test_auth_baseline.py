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
