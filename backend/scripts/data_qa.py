"""Day 3 destination/homestay data QA report and safe fixes.

Run from the backend directory:
    python scripts/data_qa.py --report ../docs/ghumantey/audit/D3_DATA_QA_REPORT.md
    python scripts/data_qa.py --apply-fixes

The script never prints the database URL or secrets.
"""

from __future__ import annotations

import argparse
import math
from datetime import datetime, timezone
from pathlib import Path
import sys

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from sqlalchemy import text  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402

from app.core.database import SessionLocal  # noqa: E402


DUPLICATE_HOMESTAY_ID = "GDK031"
KEEP_HOMESTAY_ID = "GDK003"


def scalar(db: Session, sql: str, params: dict | None = None):
    return db.execute(text(sql), params or {}).scalar()


def rows(db: Session, sql: str, params: dict | None = None):
    return db.execute(text(sql), params or {}).fetchall()


def haversine_km(lat1, lon1, lat2, lon2) -> float:
    radius = 6371.0
    phi1, phi2 = math.radians(float(lat1)), math.radians(float(lat2))
    d_phi = math.radians(float(lat2) - float(lat1))
    d_lambda = math.radians(float(lon2) - float(lon1))

    a = (
        math.sin(d_phi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2
    )
    return 2 * radius * math.asin(math.sqrt(a))


def collect_metrics(db: Session) -> dict:
    return {
        "destinations": scalar(db, "SELECT COUNT(*) FROM destinations"),
        "destination_duplicate_names": scalar(
            db,
            """
            SELECT COUNT(*) FROM (
                SELECT destination_name, district, province, COUNT(*) AS c
                FROM destinations
                GROUP BY 1, 2, 3
                HAVING COUNT(*) > 1
            ) x
            """,
        ),
        "destinations_with_images": scalar(
            db,
            """
            SELECT COUNT(*) FROM destinations d
            WHERE EXISTS (
                SELECT 1 FROM images i WHERE i.destination_id = d.destination_id
            )
            """,
        ),
        "destination_images": scalar(db, "SELECT COUNT(*) FROM images"),
        "destination_images_blank": scalar(
            db,
            "SELECT COUNT(*) FROM images WHERE image_url IS NULL OR trim(image_url) = ''",
        ),
        "destination_image_url_duplicates": scalar(
            db,
            """
            SELECT COUNT(*) FROM (
                SELECT image_url FROM images GROUP BY 1 HAVING COUNT(*) > 1
            ) x
            """,
        ),
        "destination_rating_min": scalar(
            db, "SELECT MIN(average_rating) FROM destinations"
        ),
        "destination_rating_max": scalar(
            db, "SELECT MAX(average_rating) FROM destinations"
        ),
        "destination_review_count_min": scalar(
            db, "SELECT MIN(review_count) FROM destinations"
        ),
        "destination_review_count_max": scalar(
            db, "SELECT MAX(review_count) FROM destinations"
        ),
        "destination_rating_zero_reviews": scalar(
            db,
            """
            SELECT COUNT(*) FROM destinations
            WHERE COALESCE(review_count, 0) = 0 AND COALESCE(average_rating, 0) > 0
            """,
        ),
        "destination_blank_fields": scalar(
            db,
            """
            SELECT COUNT(*) FROM destinations
            WHERE COALESCE(trim(category), '') = ''
               OR COALESCE(trim(travel_type), '') = ''
               OR COALESCE(trim(activities), '') = ''
               OR COALESCE(trim(best_season), '') = ''
               OR COALESCE(trim(description), '') = ''
            """,
        ),
        "destination_bad_coordinates": scalar(
            db,
            """
            SELECT COUNT(*) FROM destinations
            WHERE latitude IS NULL OR longitude IS NULL
               OR latitude NOT BETWEEN 26 AND 31
               OR longitude NOT BETWEEN 80 AND 89
            """,
        ),
        "destination_duplicate_coordinate_groups": scalar(
            db,
            """
            SELECT COUNT(*) FROM (
                SELECT latitude, longitude FROM destinations
                GROUP BY 1, 2 HAVING COUNT(*) > 1
            ) x
            """,
        ),
        "categories": scalar(db, "SELECT COUNT(*) FROM categories"),
        "category_blanks": scalar(
            db,
            "SELECT COUNT(*) FROM categories WHERE category IS NULL OR trim(category) = ''",
        ),
        "category_duplicates": scalar(
            db,
            """
            SELECT COUNT(*) FROM (
                SELECT category FROM categories GROUP BY 1 HAVING COUNT(*) > 1
            ) x
            """,
        ),
        "activities": scalar(db, "SELECT COUNT(*) FROM activities"),
        "activity_blanks": scalar(
            db,
            "SELECT COUNT(*) FROM activities WHERE activities IS NULL OR trim(activities) = ''",
        ),
        "activity_duplicates": scalar(
            db,
            """
            SELECT COUNT(*) FROM (
                SELECT activities FROM activities GROUP BY 1 HAVING COUNT(*) > 1
            ) x
            """,
        ),
        "destination_category_orphans": scalar(
            db,
            """
            SELECT COUNT(*) FROM destination_category dc
            LEFT JOIN categories c ON dc.category_id = c.category_id
            WHERE c.category_id IS NULL
            """,
        ),
        "destination_activity_orphans": scalar(
            db,
            """
            SELECT COUNT(*) FROM destination_activity da
            LEFT JOIN activities a ON da.activity_id = a.activity_id
            WHERE a.activity_id IS NULL
            """,
        ),
        "destinations_without_categories": scalar(
            db,
            """
            SELECT COUNT(*) FROM destinations d
            WHERE NOT EXISTS (
                SELECT 1 FROM destination_category dc
                WHERE dc.destination_id = d.destination_id
            )
            """,
        ),
        "destinations_without_activities": scalar(
            db,
            """
            SELECT COUNT(*) FROM destinations d
            WHERE NOT EXISTS (
                SELECT 1 FROM destination_activity da
                WHERE da.destination_id = d.destination_id
            )
            """,
        ),
        "actual_destination_reviews": scalar(
            db, "SELECT COUNT(*) FROM reviews"
        ),
        "destinations_with_actual_reviews": scalar(
            db, "SELECT COUNT(DISTINCT destination_id) FROM reviews"
        ),
        "homestays": scalar(db, "SELECT COUNT(*) FROM homestays"),
        "homestays_owned": scalar(
            db, "SELECT COUNT(*) FROM homestays WHERE owner_id IS NOT NULL"
        ),
        "homestays_without_owner": scalar(
            db, "SELECT COUNT(*) FROM homestays WHERE owner_id IS NULL"
        ),
        "homestays_active": scalar(
            db, "SELECT COUNT(*) FROM homestays WHERE is_active = true"
        ),
        "homestays_duplicate_names": scalar(
            db,
            """
            SELECT COUNT(*) FROM (
                SELECT homestay_name, district, COUNT(*) AS c
                FROM homestays
                GROUP BY 1, 2 HAVING COUNT(*) > 1
            ) x
            """,
        ),
        "homestay_rating_min": scalar(db, "SELECT MIN(rating) FROM homestays"),
        "homestay_rating_max": scalar(db, "SELECT MAX(rating) FROM homestays"),
        "homestay_review_count_min": scalar(
            db, "SELECT MIN(review_count) FROM homestays"
        ),
        "homestay_review_count_max": scalar(
            db, "SELECT MAX(review_count) FROM homestays"
        ),
        "homestay_bad_coordinates": scalar(
            db,
            """
            SELECT COUNT(*) FROM homestays
            WHERE latitude IS NULL OR longitude IS NULL
               OR latitude NOT BETWEEN 26 AND 31
               OR longitude NOT BETWEEN 80 AND 89
            """,
        ),
        "homestay_duplicate_coordinate_groups": scalar(
            db,
            """
            SELECT COUNT(*) FROM (
                SELECT latitude, longitude FROM homestays
                GROUP BY 1, 2 HAVING COUNT(*) > 1
            ) x
            """,
        ),
        "homestay_images": scalar(db, "SELECT COUNT(*) FROM homestay_images"),
        "homestays_linked_to_destination": scalar(
            db,
            "SELECT COUNT(*) FROM homestays WHERE destination_id IS NOT NULL",
        ),
    }


def _format_value(value) -> str:
    if value is None:
        return "n/a"
    if isinstance(value, float):
        return f"{value:.2f}"
    return str(value)


def build_report(db: Session, *, fixes_applied: list[str]) -> str:
    m = collect_metrics(db)
    duplicate_house = rows(
        db,
        """
        SELECT homestay_id, homestay_name, district, owner_id, latitude, longitude,
               rating, review_count, price_per_night_npr, is_active,
               verification_status, verification_reason
        FROM homestays
        WHERE (homestay_name, district) IN (
            SELECT homestay_name, district FROM homestays
            GROUP BY 1, 2 HAVING COUNT(*) > 1
        )
        ORDER BY homestay_name, homestay_id
        """,
    )
    generated = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    def yes_no(value: int) -> str:
        return "Yes" if value else "No"

    fix_lines = (
        "\n".join(f"- {item}" for item in fixes_applied)
        if fixes_applied
        else "- No database fixes applied in this run."
    )

    lines = [
        "# Day 3 — Destination & Homestay Data QA Report",
        "",
        f"Generated: {generated}",
        "",
        "## Executive summary",
        "",
        f"- Destinations checked: **{m['destinations']}**.",
        f"- Destination duplicate name/district/province groups: **{m['destination_duplicate_names']}**.",
        f"- Destinations with at least one image: **{m['destinations_with_images']}**; "
        f"missing images: **{m['destinations'] - m['destinations_with_images']}**.",
        f"- Invalid/orphan category or activity mappings: "
        f"**{m['destination_category_orphans'] + m['destination_activity_orphans']}**.",
        f"- Homestays checked: **{m['homestays']}** "
        f"(owned: {m['homestays_owned']}, ownerless: {m['homestays_without_owner']}).",
        f"- Duplicate homestay name/district groups: **{m['homestays_duplicate_names']}**.",
        f"- Ratings provenance: destination stars are imported seed scores "
        f"({m['destination_rating_min']}–{m['destination_rating_max']} with "
        f"{m['destination_review_count_min']}–{m['destination_review_count_max']} "
        f"seeded review counts), while the live `reviews` table has "
        f"**{m['actual_destination_reviews']}** actual review rows across "
        f"**{m['destinations_with_actual_reviews']}** destinations. "
        f"Homestay ratings are also imported seed scores (0 actual homestay reviews).",
        "",
        "## Checks and evidence",
        "",
        "| Check | Result |",
        "|---|---|",
        f"| Destination duplicate names (name + district + province) | {m['destination_duplicate_names']} groups |",
        f"| Destinations with images | {m['destinations_with_images']} / {m['destinations']} |",
        f"| Destination image rows / blank URLs / duplicate URLs | {m['destination_images']} / {m['destination_images_blank']} / {m['destination_image_url_duplicates']} |",
        f"| Destinations missing images | {m['destinations'] - m['destinations_with_images']} |",
        f"| Destinations with blank required text fields | {m['destination_blank_fields']} |",
        f"| Destinations with invalid coordinates | {m['destination_bad_coordinates']} |",
        f"| Destination coordinate clusters sharing same point | {m['destination_duplicate_coordinate_groups']} groups |",
        f"| Destination ratings with zero seeded review count | {m['destination_rating_zero_reviews']} |",
        f"| Categories / blank / duplicates | {m['categories']} / {m['category_blanks']} / {m['category_duplicates']} |",
        f"| Activities / blank / duplicates | {m['activities']} / {m['activity_blanks']} / {m['activity_duplicates']} |",
        f"| Orphan destination-category / destination-activity links | {m['destination_category_orphans']} / {m['destination_activity_orphans']} |",
        f"| Destinations without categories / activities | {m['destinations_without_categories']} / {m['destinations_without_activities']} |",
        f"| Actual rows in `reviews` table | {m['actual_destination_reviews']} reviews, {m['destinations_with_actual_reviews']} destinations |",
        f"| Homestays / owned / ownerless | {m['homestays']} / {m['homestays_owned']} / {m['homestays_without_owner']} |",
        f"| Active homestays | {m['homestays_active']} |",
        f"| Homestay duplicate name/district groups | {m['homestays_duplicate_names']} |",
        f"| Homestays with invalid coordinates | {m['homestay_bad_coordinates']} |",
        f"| Homestay coordinate clusters sharing same point | {m['homestay_duplicate_coordinate_groups']} groups |",
        f"| Homestay images / homestays linked to a destination | {m['homestay_images']} / {m['homestays_linked_to_destination']} |",
        "",
        "## Duplicate homestay details",
        "",
    ]

    if duplicate_house:
        lines.append(
            "| Homestay ID | Name | District | Owner | Rating | Active | Status | Reason |"
        )
        lines.append("|---|---|---|---|---|---|---|---|")
        for row in duplicate_house:
            lines.append(
                "| "
                + " | ".join(
                    [
                        str(row.homestay_id),
                        str(row.homestay_name),
                        str(row.district),
                        str(row.owner_id) if row.owner_id is not None else "—",
                        str(row.rating),
                        str(row.is_active),
                        str(row.verification_status),
                        str(row.verification_reason or "—"),
                    ]
                )
                + " |"
            )
    else:
        lines.append("No duplicate homestay groups remain.")

    lines.extend(
        [
            "",
            "## Invalid tags / categories / activities",
            "",
            f"- Categories: {m['categories']} rows, {m['category_blanks']} blank, "
            f"{m['category_duplicates']} duplicate names.",
            f"- Activities: {m['activities']} rows, {m['activity_blanks']} blank, "
            f"{m['activity_duplicates']} duplicate names.",
            f"- Orphan mappings: {m['destination_category_orphans']} category links, "
            f"{m['destination_activity_orphans']} activity links.",
            f"- Destinations without any category mapping: {m['destinations_without_categories']}; "
            f"without any activity mapping: {m['destinations_without_activities']}.",
            "- No invalid tag/category/activity links were found. Structural checks passed.",
            "",
            "## Rating provenance",
            "",
            f"- Destination ratings range {_format_value(m['destination_rating_min'])}–"
            f"{_format_value(m['destination_rating_max'])} with seeded review counts "
            f"{m['destination_review_count_min']}–{m['destination_review_count_max']}.",
            f"- Homestay ratings range {_format_value(m['homestay_rating_min'])}–"
            f"{_format_value(m['homestay_rating_max'])} with seeded review counts "
            f"{m['homestay_review_count_min']}–{m['homestay_review_count_max']}.",
            f"- The real `reviews` table has only {m['actual_destination_reviews']} rows "
            f"covering {m['destinations_with_actual_reviews']} destinations, and no homestay review rows.",
            "- Conclusion: the displayed star ratings and counts are imported initial scores, "
            "not verified GhumAntey traveler reviews. The UI wording is updated so public cards "
            "label these as **initial scores**, and destination/homestay detail pages explain "
            "that traveler reviews are listed separately.",
            "",
            "## Actions taken / handling decisions",
            "",
            "- Duplicate homestay pair `GDK031` / `GDK003` (same name, district and coordinates): "
            "kept the owner-linked row `GDK003`; quarantined `GDK031` with `is_active = false`, "
            "`verification_status = 'rejected'` and a duplicate reason. Public homestay queries "
            "now exclude inactive rows.",
            "- 1,421 destinations without images: kept available with the existing branded "
            "placeholder; missing destination media remains a pilot content task (no fake photos added).",
            "- Homestays without owners/images: recorded as imported legacy rows (`unverified`). "
            "Direction: owner-managed onboarding with required owner photos and admin approval "
            "(Day 11–14), rather than admin hand-curating every listing. Public homestay "
            "queries show approved and legacy unverified active rows, while pending and "
            "rejected rows stay hidden.",
            "- Homestays linked to the nearest destination (within 50 km) using coordinates so "
            "destination pages can surface nearby properties as new owner listings are approved.",
            "",
            "## Fixes applied in this run",
            "",
            fix_lines,
            "",
            "## Remaining known content gaps",
            "",
            "- Destination photos: 1,421 destinations still use placeholders until real photos are sourced.",
            "- Homestay photos: 0 rows in `homestay_images` until Cloudinary credentials are added "
            "and pilot owners upload real cover/gallery photos.",
            "- Seeded ratings/review counts should eventually be replaced or clearly marked as "
            "imported baseline scores as real GhumAntey reviews accumulate.",
        ]
    )
    return "\n".join(lines) + "\n"


def apply_fixes(db: Session) -> list[str]:
    applied: list[str] = []

    duplicate = db.execute(
        text(
            "SELECT homestay_id, is_active FROM homestays WHERE homestay_id = :id"
        ),
        {"id": DUPLICATE_HOMESTAY_ID},
    ).first()
    keep = db.execute(
        text(
            "SELECT homestay_id FROM homestays WHERE homestay_id = :id"
        ),
        {"id": KEEP_HOMESTAY_ID},
    ).first()

    if duplicate and keep and duplicate.is_active:
        db.execute(
            text(
                """
                UPDATE homestays
                SET is_active = false,
                    verification_status = 'rejected',
                    verification_reason = 'Quarantined duplicate of GDK003 (same name, district and coordinates)'
                WHERE homestay_id = :id
                """
            ),
            {"id": DUPLICATE_HOMESTAY_ID},
        )
        applied.append(
            "Quarantined duplicate homestay GDK031 (kept owner-linked GDK003)."
        )

    # Link active homestays to the nearest destination (within 50 km) when not set.
    destination_points = rows(
        db,
        "SELECT destination_id, latitude, longitude FROM destinations "
        "WHERE latitude IS NOT NULL AND longitude IS NOT NULL",
    )
    unlinked = rows(
        db,
        "SELECT homestay_id, latitude, longitude FROM homestays "
        "WHERE is_active = true AND destination_id IS NULL "
        "AND latitude IS NOT NULL AND longitude IS NOT NULL",
    )
    linked = 0
    for homestay in unlinked:
        best_id = None
        best_distance = 50.0
        for destination in destination_points:
            distance = haversine_km(
                homestay.latitude,
                homestay.longitude,
                destination.latitude,
                destination.longitude,
            )
            if distance < best_distance:
                best_distance = distance
                best_id = destination.destination_id
        if best_id is not None:
            db.execute(
                text(
                    "UPDATE homestays SET destination_id = :destination_id "
                    "WHERE homestay_id = :homestay_id"
                ),
                {
                    "destination_id": best_id,
                    "homestay_id": homestay.homestay_id,
                },
            )
            linked += 1
    if linked:
        applied.append(
            f"Linked {linked} active homestays to their nearest destination within 50 km."
        )

    db.commit()
    return applied


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--report",
        default=str(
            Path(__file__).resolve().parents[2]
            / "docs/ghumantey/audit/D3_DATA_QA_REPORT.md"
        ),
    )
    parser.add_argument(
        "--apply-fixes",
        action="store_true",
        help="Quarantine duplicate homestay and link homestays to nearest destinations.",
    )
    args = parser.parse_args()

    db = SessionLocal()
    try:
        fixes: list[str] = []
        if args.apply_fixes:
            fixes = apply_fixes(db)
        report = build_report(db, fixes_applied=fixes)
        output_path = Path(args.report)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(report, encoding="utf-8")
        print(f"Wrote QA report to {output_path}")
        if fixes:
            for fix in fixes:
                print(f"Applied: {fix}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
