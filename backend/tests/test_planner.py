import pytest
from sqlalchemy.orm import Session

import app.api.ai as ai_api
from app.core.database import SessionLocal, engine
from app.models.destination import Destination
from app.models.destination_image import DestinationImage
from app.models.recommendation_log import RecommendationLog


SAMPLE_QUERIES = [
    {
        "query": (
            "3 day cultural trip in Kathmandu Valley under NPR 10000 in October"
        ),
        "prefs": {
            "budget_npr": 10000,
            "duration_days": 3,
            "style": ["cultural"],
            "region": "Kathmandu Valley",
            "activities": [],
            "month": 10,
            "month_name": "October",
        },
        "top_ids": {3, 4},
        "region_only_ids": {3, 4},
    },
    {
        "query": "Adventure and trekking in Everest region for 14 days",
        "prefs": {
            "budget_npr": None,
            "duration_days": 14,
            "style": ["adventure", "trekking"],
            "region": "Solukhumbu",
            "activities": ["trekking"],
            "month": None,
        },
        "top_ids": {7},
        "region_only_ids": {7},
    },
    {
        "query": "Family wildlife safari in Chitwan under 10000 for 3 days",
        "prefs": {
            "budget_npr": 10000,
            "duration_days": 3,
            "style": ["family", "wildlife"],
            "region": "Chitwan",
            "activities": ["safari"],
            "month": None,
        },
        "top_ids": {5},
        "region_only_ids": {5},
    },
    {
        "query": "Peaceful lake trip near Pokhara under 8000 for 2 days in October",
        "prefs": {
            "budget_npr": 8000,
            "duration_days": 2,
            "style": ["relaxation", "lake"],
            "region": "Kaski",
            "activities": [],
            "month": 10,
        },
        "top_ids": {1},
        "region_only_ids": {1, 2, 8},
    },
    {
        "query": "4 day pilgrimage trip to Lumbini under 10000",
        "prefs": {
            "budget_npr": 10000,
            "duration_days": 4,
            "style": ["religious"],
            "region": "Lumbini",
            "activities": ["pilgrimage"],
            "month": None,
        },
        "top_ids": {6},
        "region_only_ids": {6},
    },
    {
        "query": (
            "Village homestay experience in Gandaki in November for 2 days"
        ),
        "prefs": {
            "budget_npr": None,
            "duration_days": 2,
            "style": ["village"],
            "region": "Gandaki",
            "activities": ["village walk"],
            "month": 11,
        },
        "top_ids": {8},
        "region_only_ids": {1, 2, 8},
    },
    {
        "query": "Budget friendly nature trip in March with bird watching",
        "prefs": {
            "budget_npr": None,
            "month": 3,
        },
        "top_ids": {5},
        "region_only_ids": None,
    },
    {
        "query": "October trip to Mustang",
        "prefs": {
            "month": 10,
            "region": "Mustang",
        },
        "top_ids": {10},
        "region_only_ids": {10},
    },
    {
        "query": "7 day trekking trip in Annapurna region",
        "prefs": {
            "duration_days": 7,
            "style": ["trekking"],
            "activities": ["trekking"],
        },
        "top_ids": {11},
        "region_only_ids": None,
    },
    {
        "query": "Relaxing boating trip at Rara Lake in May under 8000",
        "prefs": {
            "budget_npr": 8000,
            "style": ["relaxation", "lake"],
            "region": "Mugu",
            "activities": ["boating"],
            "month": 5,
        },
        "top_ids": {9},
        "region_only_ids": {9},
    },
]


def _seed_destinations():
    rows = [
        Destination(
            destination_id=1,
            destination_name="Phewa Lake",
            district="Kaski",
            province="Gandaki",
            region="Western",
            category="Lake",
            travel_type="Nature,Family,Adventure",
            activities_text="Boating,Photography,Lakeside Walk",
            best_season="Oct-Mar",
            estimated_budget_npr=3000,
            average_duration_days=1,
            difficulty_level="Easy",
            family_friendly="Yes",
            average_rating=4.60,
            review_count=12500,
            popularity_score=95.00,
            description=(
                "A serene lake in Pokhara offering boating and stunning "
                "reflections of the Annapurna range at sunrise."
            ),
        ),
        Destination(
            destination_id=2,
            destination_name="Sarangkot",
            district="Kaski",
            province="Gandaki",
            region="Western",
            category="Hill Station",
            travel_type="Nature,Adventure,Family",
            activities_text="Sunrise Viewing,Paragliding,Hiking",
            best_season="Oct-Apr",
            estimated_budget_npr=2500,
            average_duration_days=1,
            difficulty_level="Moderate",
            family_friendly="Yes",
            average_rating=4.70,
            review_count=9800,
            popularity_score=93.00,
            description=(
                "Popular viewpoint near Pokhara known for spectacular "
                "sunrise views over the Annapurna and Machhapuchhre peaks."
            ),
        ),
        Destination(
            destination_id=3,
            destination_name="Pashupatinath Temple",
            district="Kathmandu",
            province="Bagmati",
            region="Kathmandu Valley",
            category="Religious",
            travel_type="Religious,Cultural",
            activities_text="Pilgrimage,Cultural Observation,Photography",
            best_season="Sep-Mar",
            estimated_budget_npr=1000,
            average_duration_days=1,
            difficulty_level="Easy",
            family_friendly="Yes",
            average_rating=4.70,
            review_count=12800,
            popularity_score=94.00,
            description="Sacred Hindu temple complex on the Bagmati River",
        ),
        Destination(
            destination_id=4,
            destination_name="Boudhanath Stupa",
            district="Kathmandu",
            province="Bagmati",
            region="Kathmandu Valley",
            category="Religious",
            travel_type="Religious,Cultural,Family",
            activities_text="Pilgrimage,Shopping,Photography",
            best_season="Sep-Apr",
            estimated_budget_npr=1500,
            average_duration_days=1,
            difficulty_level="Easy",
            family_friendly="Yes",
            average_rating=4.70,
            review_count=10900,
            popularity_score=93.00,
            description="One of the largest Buddhist stupas in the world",
        ),
        Destination(
            destination_id=5,
            destination_name="Chitwan National Park",
            district="Chitwan",
            province="Bagmati",
            region="Central",
            category="National Park",
            travel_type="Nature,Adventure,Family",
            activities_text="Jungle Safari,Canoeing,Bird Watching",
            best_season="Oct-Mar",
            estimated_budget_npr=8000,
            average_duration_days=3,
            difficulty_level="Easy",
            family_friendly="Yes",
            average_rating=4.70,
            review_count=11200,
            popularity_score=94.00,
            description=(
                "UNESCO World Heritage jungle reserve famous for "
                "one-horned rhinos."
            ),
        ),
        Destination(
            destination_id=6,
            destination_name="Lumbini",
            district="Rupandehi",
            province="Lumbini",
            region="Western",
            category="Religious",
            travel_type="Religious,Cultural,Family",
            activities_text="Pilgrimage,Monastery Tour,Meditation",
            best_season="Oct-Mar",
            estimated_budget_npr=5000,
            average_duration_days=2,
            difficulty_level="Easy",
            family_friendly="Yes",
            average_rating=4.80,
            review_count=9700,
            popularity_score=93.00,
            description=(
                "Birthplace of Lord Buddha and UNESCO World Heritage Site "
                "featuring ancient monasteries and the sacred Maya Devi Temple."
            ),
        ),
        Destination(
            destination_id=7,
            destination_name="Sagarmatha National Park",
            district="Solukhumbu",
            province="Koshi",
            region="Eastern",
            category="National Park",
            travel_type="Adventure,Nature",
            activities_text="Trekking,Mountain Viewing,Photography",
            best_season="Mar-May",
            estimated_budget_npr=85000,
            average_duration_days=14,
            difficulty_level="Difficult",
            family_friendly="No",
            average_rating=5.00,
            review_count=12000,
            popularity_score=100.00,
            description=(
                "UNESCO World Heritage Site home to Mount Everest, glaciers, "
                "Sherpa culture, and the famous Everest Base Camp trail."
            ),
        ),
        Destination(
            destination_id=8,
            destination_name="Ghandruk Village",
            district="Kaski",
            province="Gandaki",
            region="Western",
            category="Village",
            travel_type="Cultural,Nature,Family",
            activities_text=(
                "Village walks, Cultural performances, Local cuisine tasting, "
                "Homestay experience"
            ),
            best_season="Oct-Mar",
            estimated_budget_npr=2500,
            average_duration_days=2,
            difficulty_level="Moderate",
            family_friendly="Yes",
            average_rating=4.50,
            review_count=5000,
            popularity_score=80.00,
            description=(
                "Traditional Gurung village with mountain views and homestay "
                "experiences near Pokhara."
            ),
        ),
        Destination(
            destination_id=9,
            destination_name="Rara Lake",
            district="Mugu",
            province="Karnali",
            region="Mountain",
            category="Lake",
            travel_type="Nature,Adventure",
            activities_text="Boating,Nature walks,Photography",
            best_season="May-Oct",
            estimated_budget_npr=7000,
            average_duration_days=3,
            difficulty_level="Moderate",
            family_friendly="Yes",
            average_rating=4.80,
            review_count=6000,
            popularity_score=88.00,
            description=(
                "Nepal's largest lake surrounded by pine forests and "
                "Himalayan views."
            ),
        ),
        Destination(
            destination_id=10,
            destination_name="Lo Manthang",
            district="Mustang",
            province="Gandaki",
            region="Western",
            category="Cultural Landscape",
            travel_type="Cultural,Heritage",
            activities_text="Sightseeing,Photography,Local cuisine tasting",
            best_season="Mar-Nov",
            estimated_budget_npr=15000,
            average_duration_days=4,
            difficulty_level="Moderate",
            family_friendly="Yes",
            average_rating=4.70,
            review_count=3000,
            popularity_score=82.00,
            description=(
                "Walled Himalayan city in Upper Mustang with Tibetan "
                "Buddhist heritage."
            ),
        ),
        Destination(
            destination_id=11,
            destination_name="Annapurna Base Camp",
            district="Kaski",
            province="Gandaki",
            region="Western",
            category="Trekking",
            travel_type="Adventure,Nature,Trekking",
            activities_text=(
                "Trekking,Camping,Mountain photography,Village homestay"
            ),
            best_season="Mar-May,Sep-Nov",
            estimated_budget_npr=30000,
            average_duration_days=7,
            difficulty_level="Difficult",
            family_friendly="No",
            average_rating=4.90,
            review_count=7500,
            popularity_score=90.00,
            description=(
                "Classic Himalayan trek to Annapurna Base Camp through "
                "forests and Gurung villages."
            ),
        ),
    ]
    with Session(engine) as session:
        session.add_all(rows)
        session.flush()
        session.add(
            DestinationImage(
                destination_id=1,
                image_url="/destination-images/phewa-lake.jpg",
                image_type="jpg",
            )
        )
        session.commit()


def _extract(query):
    with Session(engine) as session:
        destinations = session.query(Destination).all()
    from app.services.planner_service import extract_query_preferences

    return extract_query_preferences(query, destinations).public_dict()


@pytest.mark.parametrize("sample", SAMPLE_QUERIES, ids=[item["query"] for item in SAMPLE_QUERIES])
def test_planner_extracts_preferences_and_ranks_ten_sample_queries(client, sample):
    _seed_destinations()

    preferences = _extract(sample["query"])
    for key, expected in sample["prefs"].items():
        if key == "style":
            assert expected == preferences["style"]
        else:
            assert preferences[key] == expected, (
                f"{key}: expected {expected!r}, got {preferences[key]!r}"
            )

    response = client.post(
        "/ai/planner",
        json={"query": sample["query"], "top_k": 5},
    )
    assert response.status_code == 200
    body = response.json()

    assert body["query"] == sample["query"]
    assert body["preferences"] == preferences
    assert body["response_type"] == "recommendation"
    assert body["model_version"] == "ghumantey-local-planner-v1"
    assert isinstance(body["latency_ms"], (int, float))
    assert body["latency_ms"] >= 0
    assert 1 <= len(body["results"]) <= 5

    top_id = body["results"][0]["destination_id"]
    assert top_id in sample["top_ids"]

    if sample["region_only_ids"] is not None:
        returned_ids = {item["destination_id"] for item in body["results"]}
        assert returned_ids.issubset(sample["region_only_ids"])

    for result in body["results"]:
        assert result["destination_name"]
        assert isinstance(result["activities"], list)
        assert isinstance(result["reasons"], list)
        assert result["reasons"]
        assert 0 <= result["score"] <= 1


def test_planner_returns_image_and_budget_duration_reasons(client):
    _seed_destinations()

    response = client.post(
        "/ai/planner",
        json={
            "query": "Peaceful lake trip near Pokhara under 8000 for 2 days in October",
            "top_k": 5,
        },
    )
    assert response.status_code == 200
    body = response.json()
    top = body["results"][0]

    assert top["destination_id"] == 1
    assert top["image_url"] == "/destination-images/phewa-lake.jpg"
    assert any("NPR 8,000" in reason for reason in top["reasons"])
    assert any("2-day" in reason for reason in top["reasons"])


def test_month_name_may_requires_month_context(client):
    _seed_destinations()

    preferences = _extract("I may want a relaxing trip")
    assert preferences["month"] is None

    may_preferences = _extract("Relaxing boating trip at Rara Lake in May under 8000")
    assert may_preferences["month"] == 5
    assert may_preferences["month_name"] == "May"


def test_planner_handles_empty_unknown_and_impossible_queries(client):
    _seed_destinations()

    empty = client.post("/ai/planner", json={"query": "   "})
    assert empty.status_code == 200
    empty_body = empty.json()
    assert empty_body["response_type"] == "empty_query"
    assert empty_body["results"] == []
    assert "describe your trip" in empty_body["message"].lower()
    assert empty_body["preferences"]["budget_npr"] is None
    assert empty_body["preferences"]["style"] == []

    unknown = client.post("/ai/planner", json={"query": "zzzz qqqq blorf"})
    assert unknown.status_code == 200
    unknown_body = unknown.json()
    assert unknown_body["response_type"] == "popular_fallback"
    assert len(unknown_body["results"]) >= 1
    assert "could not find specific preferences" in unknown_body["message"].lower()

    too_low = client.post(
        "/ai/planner",
        json={"query": "trip under 100"},
    )
    assert too_low.status_code == 200
    low_body = too_low.json()
    assert low_body["response_type"] == "no_matches"
    assert low_body["results"] == []
    assert low_body["preferences"]["budget_npr"] == 100
    assert "no destinations match" in low_body["message"].lower()


def test_planner_works_without_external_ai_service_configuration(client, monkeypatch):
    _seed_destinations()
    monkeypatch.setattr(ai_api, "AI_SERVICE_URL", "")
    monkeypatch.setattr(ai_api, "AI_SERVICE_TOKEN", "")

    response = client.post(
        "/ai/planner",
        json={"query": "Family wildlife safari in Chitwan under 10000 for 3 days"},
    )
    assert response.status_code == 200
    assert response.json()["results"][0]["destination_id"] == 5


def test_planner_logs_every_request_with_query_preferences_results_and_latency(client):
    _seed_destinations()

    first = client.post(
        "/ai/planner",
        json={
            "query": "Peaceful lake trip near Pokhara under 8000 for 2 days in October",
            "top_k": 3,
        },
    )
    assert first.status_code == 200
    first_body = first.json()

    second = client.post("/ai/planner", json={"query": ""})
    assert second.status_code == 200
    second_body = second.json()

    third = client.post("/ai/planner", json={"query": "zzzz qqqq"})
    assert third.status_code == 200
    third_body = third.json()

    with SessionLocal() as session:
        logs = (
            session.query(RecommendationLog)
            .order_by(RecommendationLog.log_id.asc())
            .all()
        )

    assert len(logs) == 3

    for log, body in zip(logs, [first_body, second_body, third_body]):
        assert log.query_text == body["query"]
        assert log.preferences == body["preferences"]
        assert log.destination_ids == [
            item["destination_id"] for item in body["results"]
        ]
        assert log.model_version == body["model_version"] == "ghumantey-local-planner-v1"
        assert log.response_type == body["response_type"]
        assert log.latency_ms == body["latency_ms"]
        assert log.latency_ms >= 0
        assert log.user_id is None

    assert logs[0].destination_ids[0] == 1
    assert logs[0].query_text.startswith("Peaceful lake trip")
    assert logs[0].preferences["region"] == "Kaski"
    assert logs[0].preferences["budget_npr"] == 8000
    assert logs[2].destination_ids


def test_planner_log_attaches_logged_in_user_but_allows_guests(client):
    _seed_destinations()

    register = client.post(
        "/auth/register",
        json={
            "full_name": "Planner User",
            "email": "planner@example.com",
            "password": "testpass123",
        },
    )
    assert register.status_code == 201
    user_id = register.json()["user_id"]

    login = client.post(
        "/auth/login",
        json={"email": "planner@example.com", "password": "testpass123"},
    )
    assert login.status_code == 200
    token = login.json()["access_token"]

    response = client.post(
        "/ai/planner",
        headers={"Authorization": f"Bearer {token}"},
        json={"query": "October trip to Mustang"},
    )
    assert response.status_code == 200
    assert response.json()["results"][0]["destination_id"] == 10

    with SessionLocal() as session:
        log = session.query(RecommendationLog).one()
        assert log.user_id == user_id
        assert log.destination_ids == [10]


def test_legacy_ai_query_uses_local_fallback_when_unconfigured(client, monkeypatch):
    _seed_destinations()
    monkeypatch.setattr(ai_api, "AI_SERVICE_URL", "")
    monkeypatch.setattr(ai_api, "AI_SERVICE_TOKEN", "")

    response = client.post(
        "/ai/query",
        json={
            "query": "Peaceful lake trip near Pokhara under 8000 for 2 days in October"
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["fallback_used"] is True
    assert body["response_type"] == "recommendation"
    assert body["model_version"] == "ghumantey-local-planner-v1"
    assert body["results"][0]["destination_id"] == 1
    assert body["results"][0]["final_score"] == body["results"][0]["score"]
    assert body["nlp"]["budget_npr"] == 8000
    assert body["nlp"]["duration_days"] == 2
    assert body["nlp"]["location"] == "Kaski"

    with SessionLocal() as session:
        logs = session.query(RecommendationLog).all()
        assert len(logs) == 1
        assert logs[0].response_type == "recommendation"


def test_legacy_ai_query_uses_local_fallback_when_service_unreachable(client, monkeypatch):
    _seed_destinations()
    monkeypatch.setattr(ai_api, "AI_SERVICE_URL", "http://127.0.0.1:9")
    monkeypatch.setattr(ai_api, "AI_SERVICE_TOKEN", "unused-token")

    response = client.post(
        "/ai/query",
        json={"query": "Family wildlife safari in Chitwan under 10000 for 3 days"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["fallback_used"] is True
    assert body["results"][0]["destination_id"] == 5
    assert "message" in body


def test_legacy_ai_query_empty_still_returns_helpful_validation(client):
    response = client.post("/ai/query", json={"query": "   "})
    assert response.status_code == 400
    assert "describe your trip" in response.json()["detail"].lower()
