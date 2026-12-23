# Ghumantey MVP Baseline Audit

**Audit date:** 23 December 2026  
**Branch:** `mvp/20-day-build`  
**Baseline commit:** `a8f43bc` (`chore: snapshot pre-MVP baseline`)  
**Baseline tag:** `pre-mvp-baseline`  
**Parent commit:** `9dda2fa` (`change of website name`, `main` / `origin/main`)

This document records the state of the project before the 20-day MVP build begins. It is the
reference point for what already works, what is broken, what is still a mock, what is included in
the MVP, and what must be true before launch.

---

## 1. Environment Used for the Audit

| Tool | Version / Detail |
|---|---|
| Operating system | macOS 27.3.1 |
| Python | 3.13.1 |
| FastAPI (local runtime) | 0.140.0 (pinned to `0.139.2` in `backend/requirements.txt`) |
| SQLAlchemy | 2.0.51 |
| Pydantic | 2.13.4 |
| Alembic | 1.20.1 (installed during Day 1) |
| pytest | 9.1.1 |
| httpx | 0.28.1 |
| Node.js | v22.13.1 |
| npm | 10.9.2 |
| Vite | 5.4.21 |
| React | 18.3.1 |
| PostgreSQL client tools | 18.4 (Homebrew `pg_dump`, `psql`, `pg_restore`) |
| Local PostgreSQL server | PostgreSQL 18, running on `127.0.0.1:5432` |
| Production database | Neon PostgreSQL, connected through `backend/.env` (not committed) |

---

## 2. Database Snapshot (Neon Production)

The existing production database has **14 tables** and was backed up locally before any Day 1
work. The backup file is stored in the ignored `backups/` folder and was **not** committed.

| Table | Row count |
|---|---:|
| `activities` | 119 |
| `bookings` | 6 |
| `categories` | 44 |
| `destination_activity` | 5,138 |
| `destination_category` | 1,723 |
| `destination_embeddings` | 0 |
| `destinations` | 1,723 |
| `favorites` | 0 |
| `homestays` | 273 (13 with an `owner_id`) |
| `images` | 306 |
| `reviews` | 4 |
| `search_history` | 1 |
| `sentiment_analysis` | 0 |
| `users` | 9 (1 owner, 8 users) |

### Backup and restore proof

- **Backup:** `backups/neon_pre_mvp_20261223_153739.sql` (about 1.0 MB, 14 `CREATE TABLE`
  statements, data for all 14 tables).
- **Restore test:** restored into a temporary local PostgreSQL database and checked all 14 row
  counts. They matched the Neon snapshot above exactly. The temporary database was then dropped.
- **Important:** the existing Neon database was already created before Alembic existed. Do **not**
  run `alembic upgrade head` directly on it. On an existing database, first confirm the schema
  matches the baseline and mark it with `alembic stamp head`; `alembic upgrade head` is for fresh
  databases (local test databases and future staging databases).

---

## 3. What Works Today (Before MVP Work)

- React 18 + Vite + Tailwind frontend with a polished public-facing design.
- FastAPI backend connected to Neon PostgreSQL.
- Public destination browsing and detail pages backed by real data:
  1,723 destinations, 306 images.
- Destination listing, detail, search/filter, and destination review submission.
- JWT register/login with bcrypt password hashing and role normalisation.
- 273 homestays stored in the database with listing/search endpoints.
- Bookings and reviews APIs exist; reviews work on destination detail pages.
- Home page loads real popular destinations and featured homestays.
- Existing cleanup had already removed `.bak` files, notebook checkpoints, and
  `Destinations_backup.jsx`; the baseline commit and Day 1 removed remaining dead files.

---

## 4. What Is Broken or Incomplete

| Area | Current problem |
|---|---|
| Navigation bar | White links on a cream background on non-home pages; mobile menu has the same contrast problem |
| Branding | “TripAI” is mixed with “GhumAntey” in page title, footer, login/register, backend text |
| Registration roles | Owner/traveller toggle is ignored; backend always creates `role=user`; only 1 owner exists |
| Demo login | Fake demo credentials fail with `Incorrect email or password` |
| Traveller profile | Profile edits stay in local React state only; no update API; theme toggle calls a missing `setTheme` and can crash |
| AI planner | `/ai/query` depends on an offline Cloudflare tunnel; `/recommendations` requires an exact destination name and returns 500 for unknown names; most preference controls are ignored |
| Trip planning | No saved trips, no day plan, no printable itinerary |
| Homestay photos | No `homestay_images` table; all listings use gradient placeholders |
| Homestay discovery | 6 per page, count is wrong, sorting only sorts the current page, no district/price/guest filters, no visible booking/enquiry call to action |
| Booking / enquiry | Booking modal is only reachable via `?book=ID`; owner inbox is mock; owners cannot safely update other owners’ bookings |
| Owner dashboard | Add/Edit/Delete only changes React state and is lost on refresh; mock destinations; random Unsplash images; prices shown in `$` instead of NPR; broken SummaryCard markup |
| Admin | No admin role, admin screen, verification queue, or audit log |
| Reviews | “Traveler Reviews” page is local-only; no homestay reviews; ratings look fake (5.0 with 80 reviews) |
| Favorites | Defaults to fake IDs (`d1`, `h1`) and is stored only locally |
| Deploy / QA | About 266 MB of images served raw; no migrations, backend tests, or CI before Day 1; no monitoring; no legal pages |
| Root workspace | Unused cleanup files and pre-existing edits were sitting uncommitted in the working tree |

---

## 5. What Is Still a Mock or Local-Only

- **AI assistant chat widget (`TripAIAssistant`)**: returns a fake reply after a timeout. It is
  intentionally kept installed until Day 5, when the real planner UI replaces it.
- **Traveller dashboard, favorites, profile, and reviews**: local React state / fake seed data.
- **Owner dashboard and owner bookings inbox**: mock data and local state.
- **Demo accounts shown on the login form**: not real accounts in the database.
- **Booking flow**: the API exists, but the frontend entry point and owner inbox are not fully
  wired.

---

## 6. Dead Files Reviewed

### Removed in the baseline snapshot commit (`a8f43bc`)

- `backend/app/main.py.bak`
- `backend/ml/.ipynb_checkpoints/embeddings-checkpoint.ipynb`
- `backend/ml/embeddings/.ipynb_checkpoints/embeddings-checkpoint.ipynb`
- `backend/ml/embeddings/.ipynb_checkpoints/test_embedding-checkpoint.py`
- `backend/ml/embeddings/embedding_service.py.bak`
- `backend/requirements.txt.bak`
- `destination_similarity.pkl` (unused copy at repo root; the real model file at
  `backend/app/ai/recommendation/destination_similarity.pkl` is kept)
- `nlp/layers/layer2_semantic.py.bak`
- `src/api/client.js.bak`
- `src/pages/public/Destinations_backup.jsx`

### Removed on Day 1

- `backend/test.py` — unreferenced manual script; replaced by proper pytest tests.
- Seven empty, unreferenced placeholder files:
  - `backend/app/models/ recommendation_history.py` (filename had an accidental leading space)
  - `backend/app/models/homestay_image.py`
  - `backend/app/middleware/auth.py`
  - `backend/app/ai/embedding.py`
  - `backend/app/ai/recommendation_utils.py`
  - `backend/app/ai/sentiment.py`
  - `backend/app/ai/similarity.py`

No destination images, SQL backups, `trip_ai`, or the real
`backend/app/ai/recommendation/destination_similarity.pkl` were deleted.

---

## 7. MVP Scope Cut (Approved for the 20 Days)

### In Scope (P0)

1. Guest AI planner without login, with natural-language preference extraction and a local
   fallback that does not depend on the Cloudflare tunnel.
2. Saved trips with day-by-day plan, budget estimate, and printable view.
3. Destination browsing/detail polish, pagination/filter correctness, nearby homestays.
4. Homestay discovery with photos, filters, server-side sort/pagination, detail page, and an
   enquiry call to action.
5. Enquiry workflow: traveller sends, owner sees and updates status.
6. Authentication with traveller/owner roles, working demo accounts, persisted profiles, and an
   admin seed account.
7. Owner business onboarding plus admin verification (pending / approved / rejected).
8. Real owner dashboard and homestay create/edit/delete with image upload and owner isolation.
9. Real reviews for destinations and homestays with realistic seed data.
10. Security/QA, staging deployment, monitoring, legal pages, pilot onboarding, and soft launch.

### Out of Scope (Moved to the 6-Month Plan)

- Subscriptions, payments, and eSewa/Khalti checkout.
- Agency package marketplace and lead pipeline.
- Full multi-tenant team memberships (`businesses`, `business_members`).
- Advanced drag-and-drop itinerary, map routing, weather API, and Nepali localisation.
- Native mobile apps or full offline PWA.
- White-label SaaS and international expansion.

The full task list is in `docs/ghumantey/notion_import/02_MVP_20_Day_Tasks.csv`
(82 tasks, 67 P0). The post-MVP plan is in `03_Post_MVP_6_Month_Tasks.csv` (72 tasks).

---

## 8. Launch Gate

### One-sentence MVP

> Any visitor can describe a Nepal trip in plain language, get relevant destination
> recommendations with reasons, save a day-by-day trip, discover pilot homestays with real photos
> and send an enquiry; owners can register, get verified by an admin, manage real listings, and
> reply to enquiries.

### Minimum launch gate if time slips

- Working guest planner with local fallback.
- Saved trip that survives refresh and can be printed.
- Pilot homestay discovery with photos and an enquiry flow.
- Owner onboarding, admin approval, and owner listing management.
- Real authentication and persisted traveller profile.
- Staging deployment and security basics.

If time slips, reviews, favorites, moderation, and password reset may be documented as known
limitations instead of being rushed unfinished.

---

## 9. Day 1 Exit Result

- Branch `mvp/20-day-build` created from `main`.
- Baseline commit `a8f43bc` created and tagged `pre-mvp-baseline` before Day 1 work.
- Full local backup created and restore-tested against local PostgreSQL.
- `/health` returns `200` with `status=ok` and `database=ok`.
- CORS is configurable and defaults to known local/production frontend origins.
- Secrets scan found no committed credentials; `backend/.env` and `backups/` are ignored.
- Structured JSON request logging and `X-Request-ID` work.
- Alembic baseline migration applies cleanly on a fresh SQLite test database and can downgrade
  cleanly; offline PostgreSQL SQL generation also succeeds.
- Backend pytest suite passes (7 tests) on an isolated SQLite database.
- Frontend production build succeeds.
- GitHub Actions CI added for backend tests and frontend build.
- README and `backend/README.md` rewritten with verified local setup steps.
- Workflow log started at `docs/ghumantey/ghumantey-workflow.md`.
- Mock AI assistant intentionally retained until Day 5 as approved.
