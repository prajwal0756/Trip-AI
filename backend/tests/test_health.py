def test_root_returns_api_info(client):
    response = client.get("/")

    assert response.status_code == 200
    body = response.json()
    assert body["message"] == "Ghumantey API is running"
    assert body["health"] == "/health"


def test_health_reports_api_and_database_ok(client):
    response = client.get("/health")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["service"] == "Ghumantey API"
    assert body["database"] == "ok"
    assert body["environment"] == "test"
    assert response.headers.get("X-Request-ID")


def test_cors_preflight_allows_configured_frontend(client):
    response = client.options(
        "/health",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert response.status_code == 200
    assert (
        response.headers.get("access-control-allow-origin")
        == "http://localhost:5173"
    )
