from sqlalchemy.orm import Session

from app.core.database import engine
from app.models.destination import Destination
from app.models.homestay import Homestay
from app.models.homestay_image import HomestayImage


def _seed_destination_and_stays():
    with Session(engine) as session:
        destination = Destination(
            destination_id=1,
            destination_name="Phewa Lake",
            district="Kaski",
            province="Gandaki",
            category="Lake",
            travel_type="Nature",
            activities_text="Boating",
            best_season="All year",
            description="A lake in Pokhara.",
        )
        other_destination = Destination(
            destination_id=2,
            destination_name="Sarangkot",
            district="Kaski",
            province="Gandaki",
            category="Viewpoint",
            travel_type="Nature",
            activities_text="Paragliding",
            best_season="Autumn",
            description="A hill viewpoint.",
        )
        linked_stay = Homestay(
            homestay_id="H1",
            homestay_name="New Owner Homestay",
            district="Kaski",
            province="Gandaki",
            destination_id=1,
            rating=4.0,
            review_count=1,
            is_active=True,
            verification_status="approved",
        )
        district_stay = Homestay(
            homestay_id="H2",
            homestay_name="Other Lakeside Stay",
            district="Kaski",
            province="Gandaki",
            destination_id=2,
            rating=5.0,
            review_count=10,
            is_active=True,
            verification_status="approved",
        )
        inactive_stay = Homestay(
            homestay_id="H3",
            homestay_name="Quarantined Duplicate",
            district="Kaski",
            province="Gandaki",
            destination_id=1,
            rating=5.0,
            review_count=100,
            is_active=False,
            verification_status="rejected",
        )
        pending_stay = Homestay(
            homestay_id="H4",
            homestay_name="Awaiting Admin Approval",
            district="Kaski",
            province="Gandaki",
            destination_id=1,
            rating=5.0,
            review_count=0,
            is_active=True,
            verification_status="pending",
        )
        legacy_stay = Homestay(
            homestay_id="H5",
            homestay_name="Legacy Unverified Stay",
            district="Kaski",
            province="Gandaki",
            destination_id=None,
            rating=3.0,
            review_count=1,
            is_active=True,
            verification_status="unverified",
        )
        session.add_all(
            [
                destination,
                other_destination,
                linked_stay,
                district_stay,
                inactive_stay,
                pending_stay,
                legacy_stay,
            ]
        )
        session.flush()

        session.add(
            HomestayImage(
                homestay_id="H1",
                image_url="https://res.cloudinary.com/demo/image/upload/h1.jpg",
                is_cover=True,
                sort_order=0,
            )
        )
        session.commit()


def test_destination_homestays_prioritize_linked_and_hide_inactive(client):
    _seed_destination_and_stays()

    response = client.get("/homestays/destination/1")

    assert response.status_code == 200
    stays = response.json()
    assert [stay["homestay_id"] for stay in stays] == ["H1", "H2", "H5"]
    assert stays[0]["cover_image_url"] == (
        "https://res.cloudinary.com/demo/image/upload/h1.jpg"
    )
    assert stays[0]["images"][0]["is_cover"] is True

    inactive = client.get("/homestays/H3")
    assert inactive.status_code == 404

    pending = client.get("/homestays/H4")
    assert pending.status_code == 404
