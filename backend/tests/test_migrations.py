from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect

BACKEND_DIR = Path(__file__).resolve().parents[1]

EXPECTED_TABLES = {
    "activities",
    "bookings",
    "categories",
    "destination_activity",
    "destination_category",
    "destination_embeddings",
    "destinations",
    "favorites",
    "homestays",
    "homestay_images",
    "images",
    "inquiries",
    "recommendation_logs",
    "reviews",
    "saved_trips",
    "search_history",
    "sentiment_analysis",
    "trip_items",
    "users",
}


def test_baseline_migration_upgrades_and_downgrades_on_empty_db(tmp_path):
    db_path = tmp_path / "migration_test.db"
    url = f"sqlite:///{db_path}"

    config = Config(str(BACKEND_DIR / "alembic.ini"))
    config.set_main_option("sqlalchemy.url", url)

    command.upgrade(config, "head")

    engine = create_engine(url)
    inspector = inspect(engine)
    tables = set(inspector.get_table_names())
    assert EXPECTED_TABLES.issubset(tables)
    assert "alembic_version" in tables

    homestay_columns = {
        column["name"] for column in inspector.get_columns("homestays")
    }
    assert {
        "destination_id",
        "business_type",
        "verification_status",
        "verification_reason",
        "verified_at",
        "verified_by",
        "is_active",
    }.issubset(homestay_columns)

    command.downgrade(config, "base")
    tables_after = set(inspect(engine).get_table_names())
    assert not EXPECTED_TABLES.intersection(tables_after)
    engine.dispose()
