from sqlalchemy.orm import Session

from app.core.database import engine
from app.models.destination import Destination
from app.models.recommendation_log import RecommendationLog
from app.models.saved_trip import SavedTrip, TripItem


def _seed_destinations():
    with Session(engine) as session:
        session.add_all(
            [
                Destination(
                    destination_id=1,
                    destination_name="Phewa Lake",
                    district="Kaski",
                    province="Gandaki",
                    region="Western",
                    category="Lake",
                    travel_type="Nature,Family",
                    activities_text="Boating,Photography",
                    best_season="Oct-Mar",
                    estimated_budget_npr=3000,
                    average_duration_days=1,
                    difficulty_level="Easy",
                    family_friendly="Yes",
                    average_rating=4.60,
                    review_count=1250,
                    popularity_score=95.00,
                    description="A serene lake in Pokhara.",
                ),
                Destination(
                    destination_id=2,
                    destination_name="Sarangkot",
                    district="Kaski",
                    province="Gandaki",
                    region="Western",
                    category="Hill Station",
                    travel_type="Nature,Adventure",
                    activities_text="Sunrise Viewing,Paragliding,Hiking",
                    best_season="Oct-Apr",
                    estimated_budget_npr=2500,
                    average_duration_days=1,
                    difficulty_level="Moderate",
                    family_friendly="Yes",
                    average_rating=4.70,
                    review_count=980,
                    popularity_score=93.00,
                    description="Popular sunrise viewpoint near Pokhara.",
                ),
            ]
        )
        session.commit()


def _register_and_login(client, email):
    register = client.post(
        "/auth/register",
        json={
            "full_name": "Planner Action User",
            "email": email,
            "password": "testpass123",
        },
    )
    assert register.status_code == 201
    login = client.post(
        "/auth/login",
        json={"email": email, "password": "testpass123"},
    )
    assert login.status_code == 200
    return register.json(), {
        "Authorization": f"Bearer {login.json()['access_token']}"
    }


def test_planner_response_returns_log_id_and_guest_feedback_persists(client):
    _seed_destinations()

    response = client.post(
        "/ai/planner",
        json={"query": "Peaceful lake trip near Pokhara in October"},
    )
    assert response.status_code == 200
    body = response.json()
    assert isinstance(body["log_id"], int)

    with Session(engine) as session:
        log = session.query(RecommendationLog).one()
        assert log.log_id == body["log_id"]
        assert log.feedback is None

    feedback = client.post(
        "/ai/planner/feedback",
        json={"log_id": body["log_id"], "feedback": "helpful"},
    )
    assert feedback.status_code == 200
    assert feedback.json() == {
        "log_id": body["log_id"],
        "feedback": "helpful",
        "message": "Thanks for your feedback.",
    }

    with Session(engine) as session:
        refreshed = session.query(RecommendationLog).one()
        assert refreshed.feedback == "helpful"


def test_planner_feedback_validates_log_and_value(client):
    _seed_destinations()

    missing = client.post(
        "/ai/planner/feedback",
        json={"log_id": 999999, "feedback": "helpful"},
    )
    assert missing.status_code == 404

    planner = client.post(
        "/ai/planner",
        json={"query": "October trip to Pokhara"},
    )
    log_id = planner.json()["log_id"]

    invalid = client.post(
        "/ai/planner/feedback",
        json={"log_id": log_id, "feedback": "maybe"},
    )
    assert invalid.status_code == 422


def test_planner_feedback_for_logged_in_log_requires_owner(client):
    _seed_destinations()
    _, owner_headers = _register_and_login(client, "log-owner@example.com")
    _, other_headers = _register_and_login(client, "log-other@example.com")

    planner = client.post(
        "/ai/planner",
        headers=owner_headers,
        json={"query": "Peaceful lake trip near Pokhara"},
    )
    log_id = planner.json()["log_id"]

    guest = client.post(
        "/ai/planner/feedback",
        json={"log_id": log_id, "feedback": "helpful"},
    )
    assert guest.status_code == 403

    other = client.post(
        "/ai/planner/feedback",
        headers=other_headers,
        json={"log_id": log_id, "feedback": "helpful"},
    )
    assert other.status_code == 403

    owner = client.post(
        "/ai/planner/feedback",
        headers=owner_headers,
        json={"log_id": log_id, "feedback": "not_helpful"},
    )
    assert owner.status_code == 200
    assert owner.json()["feedback"] == "not_helpful"


def test_add_to_trip_requires_login_and_valid_destination(client):
    _seed_destinations()

    unauthorized = client.post(
        "/ai/planner/add-to-trip",
        json={"destination_id": 1},
    )
    assert unauthorized.status_code == 401

    _, headers = _register_and_login(client, "trip-owner@example.com")

    missing = client.post(
        "/ai/planner/add-to-trip",
        headers=headers,
        json={"destination_id": 999999},
    )
    assert missing.status_code == 404


def test_add_to_trip_creates_owned_trip_and_avoids_duplicates(client):
    _seed_destinations()
    user, headers = _register_and_login(client, "add-trip@example.com")

    first = client.post(
        "/ai/planner/add-to-trip",
        headers=headers,
        json={"destination_id": 1},
    )
    assert first.status_code == 201
    first_body = first.json()
    assert first_body["added"] is True
    assert first_body["item_count"] == 1
    assert first_body["trip_title"] == "My Nepal trip"
    assert first_body["destination_name"] == "Phewa Lake"

    second = client.post(
        "/ai/planner/add-to-trip",
        headers=headers,
        json={"destination_id": 1},
    )
    assert second.status_code == 201
    second_body = second.json()
    assert second_body["added"] is False
    assert second_body["item_count"] == 1
    assert second_body["trip_id"] == first_body["trip_id"]
    assert "already in your trip" in second_body["message"].lower()

    third = client.post(
        "/ai/planner/add-to-trip",
        headers=headers,
        json={"destination_id": 2},
    )
    assert third.status_code == 201
    assert third.json()["added"] is True
    assert third.json()["item_count"] == 2

    with Session(engine) as session:
        trip = session.query(SavedTrip).one()
        assert trip.user_id == user["user_id"]
        assert trip.title == "My Nepal trip"
        assert trip.status == "draft"
        items = (
            session.query(TripItem)
            .filter(TripItem.trip_id == trip.trip_id)
            .order_by(TripItem.position.asc())
            .all()
        )
        assert [item.destination_id for item in items] == [1, 2]
        assert [item.position for item in items] == [0, 1]
        assert all(item.item_type == "destination" for item in items)


def test_add_to_trip_is_isolated_per_user(client):
    _seed_destinations()
    _, first_headers = _register_and_login(client, "trip-one@example.com")
    _, second_headers = _register_and_login(client, "trip-two@example.com")

    first = client.post(
        "/ai/planner/add-to-trip",
        headers=first_headers,
        json={"destination_id": 1},
    )
    second = client.post(
        "/ai/planner/add-to-trip",
        headers=second_headers,
        json={"destination_id": 2},
    )

    assert first.status_code == 201
    assert second.status_code == 201
    assert first.json()["trip_id"] != second.json()["trip_id"]

    with Session(engine) as session:
        trips = session.query(SavedTrip).order_by(SavedTrip.trip_id.asc()).all()
        assert len(trips) == 2
        assert trips[0].user_id != trips[1].user_id
