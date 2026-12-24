# Day 3 — Destination & Homestay Data QA Report

Generated: 2026-12-24 13:12 UTC

## Executive summary

- Destinations checked: **1723**.
- Destination duplicate name/district/province groups: **0**.
- Destinations with at least one image: **302**; missing images: **1421**.
- Invalid/orphan category or activity mappings: **0**.
- Homestays checked: **273** (owned: 13, ownerless: 260).
- Duplicate homestay name/district groups: **1**.
- Ratings provenance: destination stars are imported seed scores (3.60–5.00 with 15–12800 seeded review counts), while the live `reviews` table has **4** actual review rows across **3** destinations. Homestay ratings are also imported seed scores (0 actual homestay reviews).

## Checks and evidence

| Check | Result |
|---|---|
| Destination duplicate names (name + district + province) | 0 groups |
| Destinations with images | 302 / 1723 |
| Destination image rows / blank URLs / duplicate URLs | 306 / 0 / 0 |
| Destinations missing images | 1421 |
| Destinations with blank required text fields | 0 |
| Destinations with invalid coordinates | 0 |
| Destination coordinate clusters sharing same point | 13 groups |
| Destination ratings with zero seeded review count | 0 |
| Categories / blank / duplicates | 44 / 0 / 0 |
| Activities / blank / duplicates | 119 / 0 / 0 |
| Orphan destination-category / destination-activity links | 0 / 0 |
| Destinations without categories / activities | 0 / 0 |
| Actual rows in `reviews` table | 4 reviews, 3 destinations |
| Homestays / owned / ownerless | 273 / 13 / 260 |
| Active homestays | 272 |
| Homestay duplicate name/district groups | 1 |
| Homestays with invalid coordinates | 0 |
| Homestay coordinate clusters sharing same point | 50 groups |
| Homestay images / homestays linked to a destination | 0 / 272 |

## Duplicate homestay details

| Homestay ID | Name | District | Owner | Rating | Active | Status | Reason |
|---|---|---|---|---|---|---|---|
| GDK003 | Ashish Aama Homestay | Kaski | 3 | 4.1 | True | unverified | — |
| GDK031 | Ashish Aama Homestay | Kaski | — | 4.3 | False | rejected | Quarantined duplicate of GDK003 (same name, district and coordinates) |

## Invalid tags / categories / activities

- Categories: 44 rows, 0 blank, 0 duplicate names.
- Activities: 119 rows, 0 blank, 0 duplicate names.
- Orphan mappings: 0 category links, 0 activity links.
- Destinations without any category mapping: 0; without any activity mapping: 0.
- No invalid tag/category/activity links were found. Structural checks passed.

## Rating provenance

- Destination ratings range 3.60–5.00 with seeded review counts 15–12800.
- Homestay ratings range 3.80–5.00 with seeded review counts 1–322.
- The real `reviews` table has only 4 rows covering 3 destinations, and no homestay review rows.
- Conclusion: the displayed star ratings and counts are imported initial scores, not verified GhumAntey traveler reviews. The UI wording is updated so public cards label these as **initial scores**, and destination/homestay detail pages explain that traveler reviews are listed separately.

## Actions taken / handling decisions

- Duplicate homestay pair `GDK031` / `GDK003` (same name, district and coordinates): kept the owner-linked row `GDK003`; quarantined `GDK031` with `is_active = false`, `verification_status = 'rejected'` and a duplicate reason. Public homestay queries now exclude inactive rows.
- 1,421 destinations without images: kept available with the existing branded placeholder; missing destination media remains a pilot content task (no fake photos added).
- Homestays without owners/images: recorded as imported legacy rows (`unverified`). Direction: owner-managed onboarding with required owner photos and admin approval (Day 11–14), rather than admin hand-curating every listing. Public homestay queries show approved and legacy unverified active rows, while pending and rejected rows stay hidden.
- Homestays linked to the nearest destination (within 50 km) using coordinates so destination pages can surface nearby properties as new owner listings are approved.

## Fixes applied in this run

- Quarantined duplicate homestay GDK031 (kept owner-linked GDK003).
- Linked 272 active homestays to their nearest destination within 50 km.

## Remaining known content gaps

- Destination photos: 1,421 destinations still use placeholders until real photos are sourced.
- Homestay photos: 0 rows in `homestay_images` until Cloudinary credentials are added and pilot owners upload real cover/gallery photos.
- Seeded ratings/review counts should eventually be replaced or clearly marked as imported baseline scores as real GhumAntey reviews accumulate.
